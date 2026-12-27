from OpenGL.GL import *
from OpenGL.GLU import *
import pygame
import math

class Camera:
    def __init__(self, display):
        # start ABOVE and BEHIND the first platform
        self.pos = [0.0, 4.0, -12.0]     # 4 m high, 12 m back
        self.yaw = 0.0
        self.pitch = -15.0               # slight downward look
        self.sensitivity = 0.15
        self.move_speed = 10.0

        width, height = display
        gluPerspective(70, (width / height), 0.1, 500.0)
        pygame.event.set_grab(True)
        pygame.mouse.set_visible(False)

    def apply(self):
        glLoadIdentity()
        glRotatef(-self.pitch, 1, 0, 0)
        glRotatef(-self.yaw, 0, 1, 0)
        glTranslatef(-self.pos[0], -self.pos[1], -self.pos[2])

    def move(self, dx, dy, dz):
        self.pos[0] += dx
        self.pos[1] += dy
        self.pos[2] += dz
