from __future__ import annotations

from typing import Tuple

import numpy as np
from pyglet.gl import (
    glClearColor, glEnable, glDisable, glMatrixMode, glLoadIdentity, glTranslatef, glRotatef,
    glBegin, glEnd, glVertex3f, glColor3f, glClear, glViewport, gluPerspective, gluLookAt,
    glCullFace, glHint, gluNewQuadric, glOrtho, GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_DEPTH_TEST,
    GL_MODELVIEW, GL_PROJECTION, GL_CULL_FACE, GL_BACK, GL_SMOOTH, GL_QUADS
)


class Renderer:
    def __init__(self, window):
        self.window = window
        self.width = window.width
        self.height = window.height
        self.set_clear_color(0.6, 0.8, 1.0, 1.0)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)

    def set_clear_color(self, r: float, g: float, b: float, a: float):
        glClearColor(r, g, b, a)

    def on_resize(self, width: int, height: int):
        self.width = max(1, width)
        self.height = max(1, height)
        glViewport(0, 0, self.width, self.height)

    def begin_3d(self, camera):
        glEnable(GL_DEPTH_TEST)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        aspect = float(self.width) / float(max(1, self.height))
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(75.0, aspect, 0.1, 1000.0)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        # Apply camera
        camera.apply_gl()

    def end_3d(self):
        pass

    def begin_2d(self):
        glDisable(GL_DEPTH_TEST)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

    def draw_box(self, min_corner: np.ndarray, max_corner: np.ndarray, color: Tuple[float, float, float]):
        r, g, b = color
        glColor3f(r, g, b)
        x1, y1, z1 = float(min_corner[0]), float(min_corner[1]), float(min_corner[2])
        x2, y2, z2 = float(max_corner[0]), float(max_corner[1]), float(max_corner[2])

        glBegin(GL_QUADS)
        # Bottom
        glVertex3f(x1, y1, z1)
        glVertex3f(x2, y1, z1)
        glVertex3f(x2, y1, z2)
        glVertex3f(x1, y1, z2)
        # Top
        glVertex3f(x1, y2, z1)
        glVertex3f(x1, y2, z2)
        glVertex3f(x2, y2, z2)
        glVertex3f(x2, y2, z1)
        # Front (z2)
        glVertex3f(x1, y1, z2)
        glVertex3f(x2, y1, z2)
        glVertex3f(x2, y2, z2)
        glVertex3f(x1, y2, z2)
        # Back (z1)
        glVertex3f(x2, y1, z1)
        glVertex3f(x1, y1, z1)
        glVertex3f(x1, y2, z1)
        glVertex3f(x2, y2, z1)
        # Left (x1)
        glVertex3f(x1, y1, z1)
        glVertex3f(x1, y1, z2)
        glVertex3f(x1, y2, z2)
        glVertex3f(x1, y2, z1)
        # Right (x2)
        glVertex3f(x2, y1, z2)
        glVertex3f(x2, y1, z1)
        glVertex3f(x2, y2, z1)
        glVertex3f(x2, y2, z2)
        glEnd()


