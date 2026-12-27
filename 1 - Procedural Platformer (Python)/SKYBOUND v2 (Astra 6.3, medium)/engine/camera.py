import math


class Camera:
    def __init__(self):
        self.yaw, self.pitch = 0, -.25

    def look(self, dx, dy):
        self.yaw += dx*.0026
        self.pitch = max(-1.52, min(1.52, self.pitch-dy*.0026))

    def aim(self):
        c = math.cos(self.pitch)
        return math.sin(self.yaw)*c, math.sin(self.pitch), -math.cos(self.yaw)*c
