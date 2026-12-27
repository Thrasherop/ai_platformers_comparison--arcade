from OpenGL.GL import *
from OpenGL.GLU import *
import pygame
import math

class Camera:
    def __init__(self, display):
        self.pos = [0.0, 2.0, 0.0]
        self.yaw = 0.0
        self.pitch = 0.0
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
