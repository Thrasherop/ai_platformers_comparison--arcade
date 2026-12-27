import random
from game.platforms import Platform

class LevelGenerator:
    def __init__(self, camera):
        self.camera_ref = camera
        self.platforms = []
        self.generate_initial()

    def generate_initial(self):
        self.platforms.append(Platform(0, 0, 0))
        z = 4
        y = 0
        for _ in range(100):
            x = random.uniform(-4, 4)
            y += random.choice([0, 0.5, -0.5])
            self.platforms.append(Platform(x, y, z))
            z += random.uniform(3, 6)

    def update(self, player_z):
        max_z = max(p.z for p in self.platforms)
        while max_z - player_z < 100:
            self.extend_level()
            max_z = max(p.z for p in self.platforms)

    def extend_level(self):
        last = self.platforms[-1]
        z = last.z + random.uniform(3, 6)
        x = last.x + random.uniform(-4, 4)
        y = max(-5, min(10, last.y + random.choice([0, 0.5, -0.5])))
        self.platforms.append(Platform(x, y, z))
