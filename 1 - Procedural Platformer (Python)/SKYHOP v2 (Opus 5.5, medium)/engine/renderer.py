"""OpenGL rendering system.

Everything in the world is drawn as boxes. Boxes are collected into a BoxBatch,
turned into one vertex array with numpy, and drawn with a single draw call.
The static level geometry is uploaded once per level; moving things are rebuilt
every frame. 2D UI (HUD, menus) is drawn with pygame onto a surface that is
uploaded as a texture and drawn over the 3D scene.
"""
import ctypes
import math
import os

from OpenGL import GL  # noqa: E402  (main.py disables PyOpenGL error checking for speed)
import numpy as np  # noqa: E402
import pygame  # noqa: E402

FLOATS_PER_VERTEX = 14  # pos3 normal3 color3 face4 emissive1
STRIDE = FLOATS_PER_VERTEX * 4


def _build_cube_template():
    pos, nrm, uax, vax, u01, v01 = [], [], [], [], [], []
    for axis in range(3):
        b, c = [a for a in range(3) if a != axis]
        for sign in (-1.0, 1.0):
            n = [0.0, 0.0, 0.0]
            n[axis] = sign
            corners = [(0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)]
            for cu, cv in corners:
                p = [0.0, 0.0, 0.0]
                p[axis] = 0.5 * sign
                p[b] = cu - 0.5
                p[c] = cv - 0.5
                pos.append(p)
                nrm.append(n)
                uax.append(b)
                vax.append(c)
                u01.append(float(cu))
                v01.append(float(cv))
    return (np.array(pos, np.float32), np.array(nrm, np.float32), np.array(uax),
            np.array(vax), np.array(u01, np.float32), np.array(v01, np.float32))


_T_POS, _T_NRM, _T_UAX, _T_VAX, _T_U01, _T_V01 = _build_cube_template()


class BoxBatch:
    """Collects boxes to draw: center, size, color, emissive amount, yaw rotation."""

    def __init__(self):
        self.centers, self.sizes, self.colors, self.emissive, self.yaw = [], [], [], [], []

    def add(self, center, size, color, emissive=0.0, yaw=0.0):
        self.centers.append(center)
        self.sizes.append(size)
        self.colors.append(color)
        self.emissive.append(emissive)
        self.yaw.append(yaw)

    def __len__(self):
        return len(self.centers)

    def build_vertices(self):
        n = len(self.centers)
        if n == 0:
            return np.zeros((0, FLOATS_PER_VERTEX), np.float32)
        C = np.asarray(self.centers, np.float32)
        S = np.asarray(self.sizes, np.float32)
        col = np.asarray(self.colors, np.float32)
        em = np.asarray(self.emissive, np.float32)
        yaw = np.asarray(self.yaw, np.float32)

        pos = _T_POS[None, :, :] * S[:, None, :]
        nrm = np.broadcast_to(_T_NRM, (n, 36, 3)).copy()
        if np.any(yaw != 0.0):
            c = np.cos(yaw)[:, None]
            s = np.sin(yaw)[:, None]
            px, pz = pos[:, :, 0].copy(), pos[:, :, 2].copy()
            pos[:, :, 0] = px * c + pz * s
            pos[:, :, 2] = -px * s + pz * c
            nx, nz = nrm[:, :, 0].copy(), nrm[:, :, 2].copy()
            nrm[:, :, 0] = nx * c + nz * s
            nrm[:, :, 2] = -nx * s + nz * c
        pos += C[:, None, :]
        su = S[:, _T_UAX]
        sv = S[:, _T_VAX]
        u = _T_U01[None, :] * su
        v = _T_V01[None, :] * sv
        data = np.empty((n, 36, FLOATS_PER_VERTEX), np.float32)
        data[:, :, 0:3] = pos
        data[:, :, 3:6] = nrm
        data[:, :, 6:9] = col[:, None, :]
        data[:, :, 9] = u
        data[:, :, 10] = v
        data[:, :, 11] = su
        data[:, :, 12] = sv
        data[:, :, 13] = em[:, None]
        return data.reshape(-1, FLOATS_PER_VERTEX)


def _compile(src, kind):
    shader = GL.glCreateShader(kind)
    GL.glShaderSource(shader, src)
    GL.glCompileShader(shader)
    if not GL.glGetShaderiv(shader, GL.GL_COMPILE_STATUS):
        raise RuntimeError("Shader compile error: %s" % GL.glGetShaderInfoLog(shader))
    return shader


def _program(vert_path, frag_path, attribs):
    with open(vert_path) as f:
        vs = _compile(f.read(), GL.GL_VERTEX_SHADER)
    with open(frag_path) as f:
        fs = _compile(f.read(), GL.GL_FRAGMENT_SHADER)
    prog = GL.glCreateProgram()
    GL.glAttachShader(prog, vs)
    GL.glAttachShader(prog, fs)
    for i, name in enumerate(attribs):
        GL.glBindAttribLocation(prog, i, name)
    GL.glLinkProgram(prog)
    if not GL.glGetProgramiv(prog, GL.GL_LINK_STATUS):
        raise RuntimeError("Shader link error: %s" % GL.glGetProgramInfoLog(prog))
    return prog


class Renderer:
    WORLD_ATTRIBS = ("a_pos", "a_normal", "a_color", "a_face", "a_emissive")
    WORLD_LAYOUT = ((0, 3, 0), (1, 3, 3), (2, 3, 6), (3, 4, 9), (4, 1, 13))

    def __init__(self, width, height, shader_dir):
        self.width, self.height = width, height
        self.world_prog = _program(os.path.join(shader_dir, "world.vert"),
                                   os.path.join(shader_dir, "world.frag"), self.WORLD_ATTRIBS)
        self.overlay_prog = _program(os.path.join(shader_dir, "overlay.vert"),
                                     os.path.join(shader_dir, "overlay.frag"), ("a_pos", "a_uv"))
        self.u = {name: GL.glGetUniformLocation(self.world_prog, name) for name in
                  ("u_vp", "u_light_dir", "u_ambient", "u_fog_color", "u_fog_start", "u_fog_end", "u_cam")}
        self.static_vbo = GL.glGenBuffers(1)
        self.static_count = 0
        self.dynamic_vbo = GL.glGenBuffers(1)

        # overlay quad + texture
        quad = np.array([-1, -1, 0, 0, 1, -1, 1, 0, 1, 1, 1, 1,
                         -1, -1, 0, 0, 1, 1, 1, 1, -1, 1, 0, 1], np.float32)
        self.quad_vbo = GL.glGenBuffers(1)
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, self.quad_vbo)
        GL.glBufferData(GL.GL_ARRAY_BUFFER, quad.nbytes, quad, GL.GL_STATIC_DRAW)
        self.overlay_tex = GL.glGenTextures(1)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.overlay_tex)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, GL.GL_LINEAR)
        GL.glTexImage2D(GL.GL_TEXTURE_2D, 0, GL.GL_RGBA, width, height, 0, GL.GL_RGBA,
                        GL.GL_UNSIGNED_BYTE, None)
        self.overlay_key = None

        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glDepthFunc(GL.GL_LEQUAL)
        GL.glDisable(GL.GL_CULL_FACE)
        GL.glViewport(0, 0, width, height)

    # ------------------------------------------------------------------ world
    def set_static_scene(self, batch):
        data = batch.build_vertices()
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, self.static_vbo)
        GL.glBufferData(GL.GL_ARRAY_BUFFER, max(data.nbytes, 4), data if len(data) else None,
                        GL.GL_STATIC_DRAW)
        self.static_count = len(data)

    def _bind_world_layout(self, vbo):
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, vbo)
        for loc, size, offset in self.WORLD_LAYOUT:
            GL.glEnableVertexAttribArray(loc)
            GL.glVertexAttribPointer(loc, size, GL.GL_FLOAT, GL.GL_FALSE, STRIDE,
                                     ctypes.c_void_p(offset * 4))

    def draw_world(self, camera, biome, dynamic_batch):
        sky = biome.sky
        GL.glClearColor(sky[0], sky[1], sky[2], 1.0)
        GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glDisable(GL.GL_BLEND)
        GL.glUseProgram(self.world_prog)
        vp = camera.view_projection()
        GL.glUniformMatrix4fv(self.u["u_vp"], 1, GL.GL_TRUE, vp)
        ld = biome.light_dir
        inv = 1.0 / math.sqrt(sum(c * c for c in ld))
        GL.glUniform3f(self.u["u_light_dir"], ld[0] * inv, ld[1] * inv, ld[2] * inv)
        GL.glUniform1f(self.u["u_ambient"], biome.ambient)
        GL.glUniform3f(self.u["u_fog_color"], *sky)
        GL.glUniform1f(self.u["u_fog_start"], biome.fog_start)
        GL.glUniform1f(self.u["u_fog_end"], biome.fog_end)
        GL.glUniform3f(self.u["u_cam"], *camera.position)

        if self.static_count:
            self._bind_world_layout(self.static_vbo)
            GL.glDrawArrays(GL.GL_TRIANGLES, 0, self.static_count)
        data = dynamic_batch.build_vertices()
        if len(data):
            GL.glBindBuffer(GL.GL_ARRAY_BUFFER, self.dynamic_vbo)
            GL.glBufferData(GL.GL_ARRAY_BUFFER, data.nbytes, data, GL.GL_STREAM_DRAW)
            self._bind_world_layout(self.dynamic_vbo)
            GL.glDrawArrays(GL.GL_TRIANGLES, 0, len(data))
        for loc, _, _ in self.WORLD_LAYOUT:
            GL.glDisableVertexAttribArray(loc)

    # ---------------------------------------------------------------- overlay
    def draw_overlay(self, surface, key):
        """Draw a full-window pygame surface. Re-uploads only when key changes."""
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.overlay_tex)
        if key != self.overlay_key:
            pixels = pygame.image.tostring(surface, "RGBA", True)
            GL.glTexSubImage2D(GL.GL_TEXTURE_2D, 0, 0, 0, self.width, self.height,
                               GL.GL_RGBA, GL.GL_UNSIGNED_BYTE, pixels)
            self.overlay_key = key
        GL.glDisable(GL.GL_DEPTH_TEST)
        GL.glEnable(GL.GL_BLEND)
        GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)
        GL.glUseProgram(self.overlay_prog)
        GL.glActiveTexture(GL.GL_TEXTURE0)
        GL.glUniform1i(GL.glGetUniformLocation(self.overlay_prog, "u_tex"), 0)
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, self.quad_vbo)
        GL.glEnableVertexAttribArray(0)
        GL.glEnableVertexAttribArray(1)
        GL.glVertexAttribPointer(0, 2, GL.GL_FLOAT, GL.GL_FALSE, 16, ctypes.c_void_p(0))
        GL.glVertexAttribPointer(1, 2, GL.GL_FLOAT, GL.GL_FALSE, 16, ctypes.c_void_p(8))
        GL.glDrawArrays(GL.GL_TRIANGLES, 0, 6)
        GL.glDisableVertexAttribArray(0)
        GL.glDisableVertexAttribArray(1)
        GL.glEnable(GL.GL_DEPTH_TEST)
