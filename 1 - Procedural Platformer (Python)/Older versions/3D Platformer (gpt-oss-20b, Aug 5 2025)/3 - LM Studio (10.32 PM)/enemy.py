# enemy.py
import numpy as np


class Enemy:
    def __init__(self, pos, size, speed, left_bound, right_bound):
        self.pos          = np.array(pos, dtype=np.float32)
        self.size         = np.array(size, dtype=np.float32)
        self.speed        = speed
        self.left_bound   = left_bound
        self.right_bound  = right_bound
        self.direction    = 1   # 1 → right, -1 → left

    def get_aabb(self):
        half = self.size / 2.0
        return self.pos - half, self.pos + half

    def update(self, dt):
        # Simple back‑and‑forth patrol along the X axis
        self.pos[0] += self.speed * self.direction * dt
        if self.pos[0] > self.right_bound:
            self.pos[0] = self.right_bound
            self.direction *= -1
        elif self.pos[0] < self.left_bound:
            self.pos[0] = self.left_bound
            self.direction *= -1
