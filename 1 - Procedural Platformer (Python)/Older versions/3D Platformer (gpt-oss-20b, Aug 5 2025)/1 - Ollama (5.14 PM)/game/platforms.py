import numpy as np

class Platform:
    def __init__(self, position, size):
        self.pos = np.array(position, dtype=np.float32)
        self.size = np.array(size, dtype=np.float32)

    def get_aabb(self):
        min_corner = self.pos - self.size * 0.5
        max_corner = self.pos + self.size * 0.5
        return min_corner, max_corner
