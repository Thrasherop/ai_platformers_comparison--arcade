"""Short-lived cosmetic particles."""
import random

from pygame import Vector3


class Effects:
    LIMIT = 240

    def __init__(self):
        self.parts = []

    def burst(self, pos, color, count, speed):
        for _ in range(min(count, self.LIMIT - len(self.parts))):
            v = Vector3(random.uniform(-1, 1), random.uniform(-.2, 1.2), random.uniform(-1, 1)) * speed
            life = random.uniform(.35, .8)
            self.parts.append([Vector3(pos), v, life, life, color, random.uniform(.08, .2)])

    def update(self, dt):
        for p in self.parts:
            p[1].y -= 14 * dt
            p[0] += p[1] * dt
            p[2] -= dt
        self.parts = [p for p in self.parts if p[2] > 0]

    def draw(self, r):
        for pos, _, left, life, color, size in self.parts:
            r.add("cube", pos, size * left / life, color, rot=(left * 8, left * 6, 0), emit=.7)
