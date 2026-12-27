from OpenGL.GL import *
import math, random

def draw_cube(size=0.5):
    s = size
    vertices = [
        (-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s),
        (-s, -s, s),  (s, -s, s),  (s, s, s),  (-s, s, s)
    ]
    edges = [
        (0,1,2,3), (4,5,6,7),
        (0,1,5,4), (2,3,7,6),
        (1,2,6,5), (0,3,7,4)
    ]
    glBegin(GL_QUADS)
    for face in edges:
        for v in face:
            glVertex3fv(vertices[v])
    glEnd()

class Enemy:
    def __init__(self, x, y, z, move_range=2.0, speed=1.0):
        self.origin = (x, y, z)
        self.move_range = move_range
        self.speed = speed
        self.t = 0.0

    def update(self, dt):
        self.t += dt * self.speed

    @property
    def pos(self):
        ox, oy, oz = self.origin
        x = ox + math.sin(self.t) * self.move_range
        return (x, oy, oz)

    def collides(self, player_pos):
        px, py, pz = player_pos
        ex, ey, ez = self.pos
        return abs(px - ex) < 0.5 and abs(py - ey) < 1.0 and abs(pz - ez) < 0.5

def draw_enemy(enemy):
    ex, ey, ez = enemy.pos
    glPushMatrix()
    glTranslatef(ex, ey + 0.5, ez)
    glColor3f(1.0, 0.2, 0.2)
    draw_cube()
    glPopMatrix()

class EnemyManager:
    def __init__(self, platforms):
        self.enemies = [Enemy(p.x, p.y + 0.5, p.z + 1.0, move_range=1.5, speed=random.uniform(0.5,1.5))
                        for p in platforms if random.random() < 0.1]

    def update(self, dt):
        for e in self.enemies:
            e.update(dt)
