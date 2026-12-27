import numpy as np
from .platforms import Platform

class LevelGenerator:
    """Linear level – platforms grow tighter as the level number rises."""
    def __init__(self, level: int):
        self.level = level
        self.platforms = []
        self.spawn_point = np.array([0.0, 0.0, 0.0])
        self.exit_point = None
        self.generate()

    def generate(self):
        self.platforms.append(Platform(self.spawn_point, [4.0, 0.5, 4.0]))
        gap = 4.0 + self.level * 0.5
        width = max(1.0, 4.0 - self.level * 0.2)
        height_step = 2.0 + self.level * 0.3

        pos = np.array(self.spawn_point, dtype=np.float32)

        for i in range(10 + self.level * 2):
            pos += np.array([gap, height_step, 0.0])
            self.platforms.append(Platform(pos.copy(), [width, 0.5, width]))

        pos += np.array([gap, height_step, 0.0])
        self.exit_point = Platform(pos, [3.0, 0.5, 3.0])
        self.platforms.append(self.exit_point)
