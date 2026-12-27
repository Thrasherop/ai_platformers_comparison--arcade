"""OpenGL 3.3 renderer. Geometry is instanced once per shape and layer."""

import sys
from array import array
from math import radians, tan
from pathlib import Path

import moderngl as gl
import pygame

from engine.camera import Camera, Point
from engine.course import dynamic_course, static_course
from engine.mesh import meshes, rgb
from engine.scenery import SUN, THEMES, make_scenery
from engine.weapon import WEAPON_FOV, weapon
from game.game_state import Game

SHADERS = Path(__file__).resolve().parents[1] / "assets" / "shaders"


def shader(name):
    return (SHADERS / name).read_text(encoding="utf-8")


def view_matrix(camera: Camera):
    a, b, c = camera.right, camera.up, camera.forward
    return tuple(k for i in range(3) for k in (a[i], b[i], -c[i]))


def lens(fov, aspect):
    scale = 1 / tan(radians(fov / 2))
    return scale / aspect, scale


class Renderer:
    def __init__(self, size):
        c = self.ctx = gl.create_context(require=330)
        self.scene = c.program(vertex_shader=shader("scene.vert"), fragment_shader=shader("scene.frag"))
        self.sky = c.program(vertex_shader=shader("fullscreen.vert"), fragment_shader=shader("sky.frag"))
        self.overlay = c.program(
            vertex_shader=shader("fullscreen.vert"), fragment_shader=shader("overlay.frag")
        )
        self.sky_vao = c.vertex_array(self.sky, [])
        self.hud_vao = c.vertex_array(self.overlay, [])
        self.shapes = {}
        for name, vertices in meshes().items():
            vbo = c.buffer(array("f", vertices))
            self.shapes[name] = vbo
        self.static = []
        self.streams = {}
        self.level = None
        self.texture = None
        self.resize(size)
        c.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        self.sky["sun"].value = SUN
        self.scene["sun"].value = SUN

    def resize(self, size):
        self.size = size
        self.ctx.viewport = (0, 0, *size)
        if self.texture is not None:
            self.texture.release()
        self.texture = self.ctx.texture(size, 4)
        self.texture.swizzle = "BGRA" if sys.byteorder == "little" else "GBAR"
        self.texture.filter = gl.LINEAR, gl.LINEAR
        self.hud = pygame.Surface(size, pygame.SRCALPHA, 32)

    def _vao(self, name, buffer):
        return self.ctx.vertex_array(
            self.scene,
            [
                (self.shapes[name], "3f 3f 1f", "vertex", "normal", "shade"),
                (buffer, "4f 4f 4f 4f /i", "col_x", "col_y", "col_z", "centre"),
            ],
        )

    def _build_world(self, game):
        for vao, vbo, _ in self.static:
            vao.release()
            vbo.release()
        self.static.clear()
        self.level = game.level
        for batch in (make_scenery(game.level), static_course(game)):
            for name, data in batch.pack().items():
                vbo = self.ctx.buffer(data)
                self.static.append((self._vao(name, vbo), vbo, len(data) // 64))
        theme = THEMES[game.level.biome]
        self.scene["mist"].value = self.sky["mist"].value = rgb(theme.mist)
        self.scene["shadow"].value = rgb(theme.shade)
        self.sky["high_sky"].value = rgb(theme.high)
        self.sky["low_sky"].value = rgb(theme.low)
        self.sky["glow"].value = rgb(theme.sun)
        self.sky["stars"].value = theme.star

    def _draw(self, batch):
        for name, data in batch.pack().items():
            if name not in self.streams:
                buffer = self.ctx.buffer(reserve=max(32768, len(data)), dynamic=True)
                self.streams[name] = self._vao(name, buffer), buffer
            vao, buffer = self.streams[name]
            if len(data) > buffer.size:
                buffer.orphan(len(data) * 2)
            buffer.write(data)
            vao.render(instances=len(data) // 64)

    def render_world(
        self, game: Game, camera: Camera, eye: Point, fov: float, t: float, first_person=True
    ):
        if game.level is not self.level:
            self._build_world(game)
        w, h = self.size
        aspect = w / h
        ctx = self.ctx
        ctx.enable_only(0)
        ctx.clear(0.2, 0.55, 0.7, 1.0)
        for program in (self.scene, self.sky):
            program["eye"].value = eye
            program["view"].value = view_matrix(camera)
            program["lens"].value = lens(fov, aspect)
        self.scene["cockpit"].value = False
        self.sky["time"].value = t
        self.sky_vao.render(vertices=3)
        ctx.enable_only(gl.DEPTH_TEST)
        for vao, _, count in self.static:
            vao.render(instances=count)
        batch = dynamic_course(game, t, eye)
        if first_person:
            gun, tip = weapon(game, t, aspect)
            if game.shot_time > 0 and game.shot_end:
                # Convert the muzzle from the carbine's fixed lens to world space.
                factor = lens(WEAPON_FOV, aspect)[1] / lens(fov, aspect)[1]
                r, u, f = camera.right, camera.up, camera.forward
                start = tuple(
                    eye[i] + (r[i] * tip[0] + u[i] * tip[1]) * factor - f[i] * tip[2] for i in range(3)
                )
                batch.bar(start, game.shot_end, 0.026, 0x60FFF5, 1.34)
        self._draw(batch)
        if first_person:
            self.scene["cockpit"].value = True
            self.scene["lens"].value = lens(WEAPON_FOV, aspect)
            self._draw(gun)
        self.hud.fill((0, 0, 0, 0))

    def composite(self):
        self.ctx.enable_only(gl.BLEND)
        self.texture.write(self.hud.get_view("1"))
        self.texture.use(0)
        self.hud_vao.render(vertices=3)

    def capture(self) -> pygame.Surface:
        # Resolve multisampling into a colour attachment before reading.
        color = self.ctx.renderbuffer(self.size, components=4)
        resolved = self.ctx.framebuffer(color_attachments=[color])
        try:
            self.ctx.copy_framebuffer(resolved, self.ctx.screen)
            pixels = resolved.read(components=3, alignment=1)
        finally:
            resolved.release()
            color.release()
            self.ctx.screen.use()
            self.ctx.viewport = (0, 0, *self.size)
        return pygame.image.frombytes(pixels, self.size, "RGB", True)

    def close(self):
        for vao, vbo, _ in self.static:
            vao.release()
            vbo.release()
        for vao, vbo in self.streams.values():
            vao.release()
            vbo.release()
        for vbo in self.shapes.values():
            vbo.release()
        for obj in (self.texture, self.hud_vao, self.sky_vao, self.overlay, self.sky, self.scene):
            obj.release()
