# renderer.py
import numpy as np
from OpenGL.GL import *
from OpenGL.GLU import gluPerspective, gluLookAt


class Renderer:
    """
    Very small rendering helper that uses the compatibility profile.
    It can draw coloured cubes and textured quads.
    """

    def __init__(self, width, height):
        self.width  = width
        self.height = height

        # Enable depth test & back face culling
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)

        # For text textures
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    @staticmethod
    def perspective(fovy, aspect, near, far):
        f = 1.0 / np.tan(np.radians(fovy) / 2.0)
        mat = np.zeros((4, 4), dtype=np.float32)
        mat[0, 0] = f / aspect
        mat[1, 1] = f
        mat[2, 2] = (far + near) / (near - far)
        mat[2, 3] = (2 * far * near) / (near - far)
        mat[3, 2] = -1.0
        return mat

    @staticmethod
    def orthographic(left, right, bottom, top, near, far):
        mat = np.zeros((4, 4), dtype=np.float32)
        mat[0, 0] = 2.0 / (right - left)
        mat[1, 1] = 2.0 / (top - bottom)
        mat[2, 2] = -2.0 / (far - near)
        mat[3, 3] = 1.0
        mat[0, 3] = -(right + left) / (right - left)
        mat[1, 3] = -(top + bottom) / (top - bottom)
        mat[2, 3] = -(far + near) / (far - near)
        return mat

    def set_view_projection(self, view_matrix, proj_matrix):
        """
        Load the provided matrices into OpenGL.
        Matrices are expected in row‑major order; they will be transposed
        because glLoadMatrixf expects column‑major data.
        """
        glMatrixMode(GL_PROJECTION)
        glLoadMatrixf(proj_matrix.T)

        glMatrixMode(GL_MODELVIEW)
        glLoadMatrixf(view_matrix.T)

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------
    def draw_cube(self, pos, scale, color):
        """Draw a coloured cube centred at `pos` with the given `scale`."""
        glPushMatrix()
        glTranslatef(pos[0], pos[1], pos[2])
        glScalef(scale[0], scale[1], scale[2])

        glColor4fv(color)

        # Cube vertices
        v = [
            (-0.5, -0.5, -0.5),
            ( 0.5, -0.5, -0.5),
            ( 0.5,  0.5, -0.5),
            (-0.5,  0.5, -0.5),
            (-0.5, -0.5,  0.5),
            ( 0.5, -0.5,  0.5),
            ( 0.5,  0.5,  0.5),
            (-0.5,  0.5,  0.5),
        ]

        faces = [
            [0, 1, 2, 3],  # back
            [4, 5, 6, 7],  # front
            [0, 1, 5, 4],  # bottom
            [2, 3, 7, 6],  # top
            [0, 3, 7, 4],  # left
            [1, 2, 6, 5],  # right
        ]

        glBegin(GL_QUADS)
        for face in faces:
            for idx in face:
                glVertex3fv(v[idx])
        glEnd()

        glPopMatrix()

    def draw_textured_quad(self, tex_id, x, y, width, height):
        """Draw a textured quad at the given screen coordinates."""
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, tex_id)

        # White colour so texture shows correctly
        glColor4f(1.0, 1.0, 1.0, 1.0)

        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0)
        glVertex3f(x,          y,           0.0)

        glTexCoord2f(1.0, 0.0)
        glVertex3f(x + width,  y,           0.0)

        glTexCoord2f(1.0, 1.0)
        glVertex3f(x + width,  y + height,  0.0)

        glTexCoord2f(0.0, 1.0)
        glVertex3f(x,          y + height,  0.0)
        glEnd()

        glDisable(GL_TEXTURE_2D)
