import numpy as np
from OpenGL.GL import *
from .utils import load_shader, load_texture

# A simple cube – used for player, platforms and enemies
CUBE_VERTICES = np.array([
    # positions        # normals          # texcoords
    -0.5, -0.5, -0.5,  0,  0, -1,  0.0, 0.0,
     0.5, -0.5, -0.5,  0,  0, -1,  1.0, 0.0,
     0.5,  0.5, -0.5,  0,  0, -1,  1.0, 1.0,
     0.5,  0.5, -0.5,  0,  0, -1,  1.0, 1.0,
    -0.5,  0.5, -0.5,  0,  0, -1,  0.0, 1.0,
    -0.5, -0.5, -0.5,  0,  0, -1,  0.0, 0.0,

    -0.5, -0.5,  0.5,  0,  0, 1,   0.0, 0.0,
     0.5, -0.5,  0.5,  0,  0, 1,   1.0, 0.0,
     0.5,  0.5,  0.5,  0,  0, 1,   1.0, 1.0,
     0.5,  0.5,  0.5,  0,  0, 1,   1.0, 1.0,
    -0.5,  0.5,  0.5,  0,  0, 1,   0.0, 1.0,
    -0.5, -0.5,  0.5,  0,  0, 1,   0.0, 0.0,

    -0.5,  0.5,  0.5, -1,  0, 0,   1.0, 0.0,
    -0.5,  0.5, -0.5, -1,  0, 0,   1.0, 1.0,
    -0.5, -0.5, -0.5, -1,  0, 0,   0.0, 1.0,
    -0.5, -0.5, -0.5, -1,  0, 0,   0.0, 1.0,
    -0.5, -0.5,  0.5, -1,  0, 0,   0.0, 0.0,
    -0.5,  0.5,  0.5, -1,  0, 0,   1.0, 0.0,

     0.5,  0.5,  0.5, 1,  0, 0,    1.0, 0.0,
     0.5,  0.5, -0.5, 1,  0, 0,    1.0, 1.0,
     0.5, -0.5, -0.5, 1,  0, 0,    0.0, 1.0,
     0.5, -0.5, -0.5, 1,  0, 0,    0.0, 1.0,
     0.5, -0.5,  0.5, 1,  0, 0,    0.0, 0.0,
     0.5,  0.5,  0.5, 1,  0, 0,    1.0, 0.0,

    -0.5, -0.5, -0.5, 0, -1, 0,    0.0, 1.0,
     0.5, -0.5, -0.5, 0, -1, 0,    1.0, 1.0,
     0.5, -0.5,  0.5, 0, -1, 0,    1.0, 0.0,
     0.5, -0.5,  0.5, 0, -1, 0,    1.0, 0.0,
    -0.5, -0.5,  0.5, 0, -1, 0,    0.0, 0.0,
    -0.5, -0.5, -0.5, 0, -1, 0,    0.0, 1.0,

    -0.5,  0.5, -0.5, 0, 1, 0,     0.0, 1.0,
     0.5,  0.5, -0.5, 0, 1, 0,     1.0, 1.0,
     0.5,  0.5,  0.5, 0, 1, 0,     1.0, 0.0,
     0.5,  0.5,  0.5, 0, 1, 0,     1.0, 0.0,
    -0.5,  0.5,  0.5, 0, 1, 0,     0.0, 0.0,
    -0.5,  0.5, -0.5, 0, 1, 0,     0.0, 1.0,
], dtype=np.float32)

class Renderer:
    def __init__(self, vert_path, frag_path):
        self.shader = load_shader(vert_path, frag_path)
        self._setup_cube()

    def _setup_cube(self):
        self.vao = glGenVertexArrays(1)
        vbo = glGenBuffers(1)

        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER, CUBE_VERTICES.nbytes, CUBE_VERTICES, GL_STATIC_DRAW)

        stride = 8 * CUBE_VERTICES.itemsize
        # positions
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
        # normals
        glEnableVertexAttribArray(1)
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(3 * CUBE_VERTICES.itemsize))
        # texcoords
        glEnableVertexAttribArray(2)
        glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(6 * CUBE_VERTICES.itemsize))

        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindVertexArray(0)

    def draw_cube(self, model):
        glUseProgram(self.shader)
        glUniformMatrix4fv(glGetUniformLocation(self.shader, "model"), 1, GL_FALSE, model)
        glBindVertexArray(self.vao)
        glDrawArrays(GL_TRIANGLES, 0, 36)
        glBindVertexArray(0)

    def cleanup(self):
        glDeleteVertexArrays(1, [self.vao])
        glDeleteProgram(self.shader)