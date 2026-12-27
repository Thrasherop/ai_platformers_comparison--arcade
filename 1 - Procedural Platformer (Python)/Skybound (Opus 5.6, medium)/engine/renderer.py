"""OpenGL renderer: instanced primitives, procedural sky and a small 2D layer."""
from array import array
from collections import OrderedDict
from pathlib import Path

import moderngl
import numpy as np
import pygame

from engine.camera import perspective
from engine.meshes import MESHES

ASSETS = Path(__file__).resolve().parent.parent / "assets"
TEXTURES = ["plain", "grass", "dirt", "stone", "crystal_rock", "basalt", "ice", "snow",
            "neon", "metal", "wood", "cracked", "stripes"]
TEX = {name: i for i, name in enumerate(TEXTURES)}
FLOATS = 16          # per instance
UI_HEIGHT = 720.0    # the 2D layer is always 720 units tall


class Batch:
    """Instance data grouped by mesh, waiting to be uploaded."""

    def __init__(self):
        self.data = {name: array("f") for name in MESHES}

    def add(self, mesh, pos, scale, color, rot=(0, 0, 0), emit=0.0, top="plain", side=None, alpha=1.0):
        if isinstance(scale, (int, float)):
            scale = (scale, scale, scale)
        self.data[mesh].extend((
            pos[0], pos[1], pos[2], scale[0], scale[1], scale[2], rot[0], rot[1], rot[2],
            color[0], color[1], color[2], alpha, emit, TEX[top], TEX[side or top]))

    def clear(self):
        for a in self.data.values():
            del a[:]


class _Layer:
    """GPU buffers for one Batch."""

    def __init__(self, renderer):
        self.r = renderer
        self.bufs, self.vaos, self.counts = {}, {}, {}

    def upload(self, batch):
        for mesh, data in batch.data.items():
            self.counts[mesh] = len(data) // FLOATS
            if not data:
                continue
            raw = data.tobytes()
            buf = self.bufs.get(mesh)
            if buf is None or buf.size < len(raw):
                if buf is not None:
                    self.vaos[mesh].release()
                    buf.release()
                buf = self.bufs[mesh] = self.r.ctx.buffer(reserve=max(len(raw) * 2, 4096), dynamic=True)
                self.vaos[mesh] = self.r.ctx.vertex_array(self.r.world, [
                    (self.r.mesh_vbo[mesh], "3f 3f", "in_pos", "in_norm"),
                    (buf, "3f 3f 3f 4f 3f/i", "i_pos", "i_scale", "i_rot", "i_color", "i_mat")])
            buf.write(raw)

    def draw(self):
        for mesh, count in self.counts.items():
            if count:
                self.vaos[mesh].render(moderngl.TRIANGLES, instances=count)


class Renderer:
    def __init__(self, size, target=None):
        self.ctx = moderngl.create_context(require=330)
        self.target = target(self.ctx) if target else self.ctx.screen
        self.world = self._program("world")
        self.sky = self._program("sky")
        self.ui = self._program("ui")
        self.mesh_vbo = {n: self.ctx.buffer(fn().tobytes()) for n, fn in MESHES.items()}
        tri = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
        self.sky_vao = self.ctx.vertex_array(self.sky, [(tri, "2f", "in_pos")])
        quad = self.ctx.buffer(np.array([0, 0, 1, 0, 0, 1, 1, 1], "f4").tobytes())
        self.ui_vao = self.ctx.vertex_array(self.ui, [(quad, "2f", "in_pos")])
        self.tex_array = self._load_textures()
        self.icons = {n: self._texture(pygame.image.load(str(ASSETS / "textures" / f"{n}.png")))
                      for n in ("heart", "life")}
        self.static, self.opaque, self.blend, self.held = (_Layer(self) for _ in range(4))
        self.static_batch, self.opaque_batch, self.blend_batch, self.held_batch = (Batch() for _ in range(4))
        self.fonts, self.text_cache = {}, OrderedDict()
        self.resize(size)

    # -- setup ---------------------------------------------------------------
    def _program(self, name):
        src = {k: (ASSETS / "shaders" / f"{name}.{e}").read_text(encoding="utf-8")
               for k, e in (("vertex_shader", "vert"), ("fragment_shader", "frag"))}
        return self.ctx.program(**src)

    def _load_textures(self):
        data = b""
        for name in TEXTURES:
            surf = pygame.image.load(str(ASSETS / "textures" / f"{name}.png"))
            data += pygame.image.tobytes(surf, "RGB")
        tex = self.ctx.texture_array((64, 64, len(TEXTURES)), 3, data)
        tex.build_mipmaps()
        tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.NEAREST)
        tex.anisotropy = 8.0
        return tex

    def _texture(self, surf):
        tex = self.ctx.texture(surf.get_size(), 4, pygame.image.tobytes(surf, "RGBA"))
        tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        return tex

    def resize(self, size):
        self.size = (max(size[0], 1), max(size[1], 1))
        self.aspect = self.size[0] / self.size[1]
        self.ui_scale = self.size[1] / UI_HEIGHT
        self.ui_size = (self.size[0] / self.ui_scale, UI_HEIGHT)
        self._clear_text()

    # -- 3D ------------------------------------------------------------------
    def add(self, mesh, pos, scale, color, rot=(0, 0, 0), emit=0.0, top="plain", side=None, alpha=1.0):
        """Queue a primitive for this frame."""
        batch = self.blend_batch if alpha < 1 else self.opaque_batch
        batch.add(mesh, pos, scale, color, rot, emit, top, side, alpha)

    def set_static(self, batch):
        """Geometry that stays until the next call (level scenery)."""
        self.static.upload(batch)

    def draw_world(self, camera, biome, sea_y, time):
        ctx = self.ctx
        self.target.use()
        ctx.viewport = (0, 0, *self.size)
        ctx.disable(moderngl.BLEND | moderngl.CULL_FACE | moderngl.DEPTH_TEST)
        self.target.clear(0, 0, 0, 1, depth=1.0)
        proj = perspective(camera.fov, self.aspect)

        def mat(prog, name, m):
            prog[name].write(m.T.astype("f4").tobytes())

        s = self.sky
        mat(s, "u_inv", np.linalg.inv(proj @ camera.rotation()))
        for name, value in (("u_cam", tuple(camera.pos)), ("u_top", biome.sky_top),
                            ("u_horizon", biome.horizon), ("u_sun_dir", biome.sun_dir),
                            ("u_sun_color", biome.sun_color), ("u_sea_a", biome.sea_a),
                            ("u_sea_b", biome.sea_b), ("u_sea_y", sea_y), ("u_stars", biome.stars),
                            ("u_time", time), ("u_fog", biome.fog)):
            s[name].value = value
        self.sky_vao.render(moderngl.TRIANGLES)

        w = self.world
        self.tex_array.use(0)
        mat(w, "u_view", camera.view())
        mat(w, "u_proj", proj)
        for name, value in (("u_tex", 0), ("u_cam", tuple(camera.pos)), ("u_sun_dir", biome.sun_dir),
                            ("u_sun_color", biome.sun_color), ("u_ambient", biome.ambient),
                            ("u_fog_color", biome.horizon), ("u_fog", biome.fog)):
            w[name].value = value
        ctx.enable(moderngl.DEPTH_TEST)
        self.static.draw()
        self.opaque.upload(self.opaque_batch)
        self.opaque.draw()
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        self.target.depth_mask = False
        self.blend.upload(self.blend_batch)
        self.blend.draw()
        self.target.depth_mask = True
        ctx.disable(moderngl.BLEND)

        # The held weapon is drawn in view space, over everything else.
        if any(self.held_batch.data.values()):
            mat(w, "u_view", np.eye(4))
            near = perspective(75, self.aspect, 0.01, 10)
            near[2] = near[2] * 0.01 - near[3] * 0.99   # squeeze its depth in front of the world
            mat(w, "u_proj", near)
            w["u_fog"].value = 0.0
            self.held.upload(self.held_batch)
            self.held.draw()
        for b in (self.opaque_batch, self.blend_batch, self.held_batch):
            b.clear()

    # -- 2D ------------------------------------------------------------------
    def begin_ui(self):
        self.target.use()
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        self.ui["u_size"].value = self.ui_size
        self.ui["u_tex"].value = 0

    def _quad(self, mode, x, y, w, h, color):
        self.ui["u_mode"].value = mode
        self.ui["u_rect"].value = (x, y, w, h)
        self.ui["u_color"].value = tuple(color) if len(color) == 4 else (*color, 1.0)
        self.ui_vao.render(moderngl.TRIANGLE_STRIP)

    def rect(self, x, y, w, h, color):
        self._quad(0, x, y, w, h, color)

    def vignette(self, color):
        self._quad(2, 0, 0, *self.ui_size, color)

    def icon(self, name, x, y, w, h, color=(1, 1, 1, 1)):
        self.icons[name].use(0)
        self._quad(1, x, y, w, h, color)

    def text(self, text, size, x, y, color=(1, 1, 1), align="left", shadow=True):
        """Draws text with its top at y; returns its width in UI units."""
        if not text:
            return 0
        tex = self._text_texture(str(text), max(6, round(size * self.ui_scale)))
        w, h = tex.width / self.ui_scale, tex.height / self.ui_scale
        x -= {"left": 0, "center": w / 2, "right": w}[align]
        alpha = color[3] if len(color) == 4 else 1.0
        tex.use(0)
        if shadow:
            o = max(1.5, size / 16)
            self._quad(1, x + o, y + o, w, h, (0, 0, 0, 0.6 * alpha))
        self._quad(1, x, y, w, h, (*color[:3], alpha))
        return w

    def _text_texture(self, text, px):
        key = (text, px)
        if key in self.text_cache:
            self.text_cache.move_to_end(key)
            return self.text_cache[key]
        if px not in self.fonts:
            self.fonts[px] = pygame.font.Font(None, px)
        tex = self.text_cache[key] = self._texture(self.fonts[px].render(text, True, (255, 255, 255)).convert_alpha())
        if len(self.text_cache) > 160:
            self.text_cache.popitem(last=False)[1].release()
        return tex

    def _clear_text(self):
        for tex in self.text_cache.values():
            tex.release()
        self.text_cache.clear()
        self.fonts.clear()
