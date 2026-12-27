import numpy as np

class Enemy:
    """Horizontal patrol between two points."""
    def __init__(self, position, patrol_radius=3.0, speed=2.0):
        self.pos = np.array(position, dtype=np.float32)
        self.start = self.pos.copy()
        self.patrol_radius = patrol_radius
        self.speed = speed
        self.direction = 1.0  # 1 or -1

    def update(self, dt):
        self.pos[0] += self.direction * self.speed * dt
        if abs(self.pos[0] - self.start[0]) > self.patrol_radius:
            self.direction *= -1

    def get_aabb(self):
        min_corner = self.pos - np.array([0.5, 0.5, 0.5])
        max_corner = self.pos + np.array([0.5, 0.5, 0.5])
        return min_corner, max_corner
