import glm

class Camera:
    def __init__(self):
        self.position = glm.vec3(0, 1, 0)
        self.front    = glm.vec3(0, 0, -1)
        self.up       = glm.vec3(0, 1, 0)
        self.yaw      = -90.0
        self.pitch    =   0.0
        self.sensitivity = 0.1

    def update(self, dx, dy):
        self.yaw   += dx * self.sensitivity
        self.pitch += dy * self.sensitivity
        self.pitch = max(-89.0, min(89.0, self.pitch))
        x = glm.cos(glm.radians(self.yaw)) * glm.cos(glm.radians(self.pitch))
        y = glm.sin(glm.radians(self.pitch))
        z = glm.sin(glm.radians(self.yaw)) * glm.cos(glm.radians(self.pitch))
        self.front = glm.normalize(glm.vec3(x, y, z))

    def get_view_matrix(self):
        return glm.lookAt(self.position, self.position + self.front, self.up)