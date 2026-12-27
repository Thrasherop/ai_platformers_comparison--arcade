import numpy as np
from OpenGL.GL import *
from . import menu

class HUD:
    """
    Very small HUD that draws a textured quad.
    It can be extended to render a font atlas.
    """
    def __init__(self, font_tex, shader):
        self.font_tex = font_tex
        self.shader = shader
        self._setup_quad()

    def _setup_quad(self):
        self.vao = glGenVertexArrays(1)
        vbo = glGenBuffers(1)
        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        # position (x,y), texcoord (u,v)
        verts = np.array([
            -0.1,  0.1, 0.0, 0.0,
            -0.1, -0.1, 0.0, 1.0,
             0.1, -0.1, 1.0, 1.0,
             0.1,  0.1, 1.0, 0.0,
        ], dtype=np.float32)
        glBufferData(GL_ARRAY_BUFFER, verts.nbytes, verts, GL_STATIC_DRAW)
        stride = 4 * verts.itemsize
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
        glEnableVertexAttribArray(1)
        glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(2 * verts.itemsize))
        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindVertexArray(0)

        self.indices = np.array([0, 1, 2, 0, 2, 3], dtype=np.uint32)
        self.ebo = glGenBuffers(1)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, self.indices.nbytes, self.indices, GL_STATIC_DRAW)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0)

    def draw_text(self, text, x, y, scale=1.0):
        """
        Very naive implementation – renders one character at a time.
        For real games use a proper font renderer.
        """
        glUseProgram(self.shader)
        glUniform1f(glGetUniformLocation(self.shader, "scale"), scale)
        glUniform2f(glGetUniformLocation(self.shader, "offset"), x, y)
        glBindVertexArray(self.vao)
        glBindTexture(GL_TEXTURE_2D, self.font_tex)
        glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, None)
        glBindVertexArray(0)
