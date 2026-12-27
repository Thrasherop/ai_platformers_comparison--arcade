from OpenGL.GL import *

class Platform:
    def __init__(self, x, y, z, w=4.0, d=4.0, h=0.5, color=(0.2, 0.8, 0.2)):
        self.x, self.y, self.z = x, y, z
        self.w, self.d, self.h = w, d, h
        self.color = color

def draw_platform(plat):
    x, y, z = plat.x, plat.y, plat.z
    w = plat.w / 2
    d = plat.d / 2
    h = plat.h

    glColor3f(*plat.color)
    glBegin(GL_QUADS)
    # Top face
    glVertex3f(x - w, y, z - d)
    glVertex3f(x + w, y, z - d)
    glVertex3f(x + w, y, z + d)
    glVertex3f(x - w, y, z + d)
    glEnd()
