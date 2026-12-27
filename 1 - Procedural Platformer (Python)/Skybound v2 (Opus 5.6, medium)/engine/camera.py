"""First-person camera: mouse look and view/projection matrices."""
import math

import numpy as np
from pygame import Vector3

PITCH_LIMIT = math.radians(88)


class Camera:
    """yaw 0 looks along -Z; positive yaw turns right, positive pitch looks up."""

    def __init__(self):
        self.pos = Vector3()
        self.yaw = 0.0
        self.pitch = 0.0
        self.roll = 0.0
        self.fov = 85.0

    def look(self, dx, dy, sensitivity, invert_y=False):
        self.yaw = (self.yaw + dx * sensitivity + math.pi) % math.tau - math.pi
        self.pitch -= dy * sensitivity * (-1 if invert_y else 1)
        self.pitch = max(-PITCH_LIMIT, min(PITCH_LIMIT, self.pitch))

    @property
    def forward(self):
        cp = math.cos(self.pitch)
        return Vector3(math.sin(self.yaw) * cp, math.sin(self.pitch), -math.cos(self.yaw) * cp)

    def rotation(self):
        """4x4 world-to-view rotation."""
        f = self.forward
        right = Vector3(math.cos(self.yaw), 0, math.sin(self.yaw))
        up = right.cross(f)
        c, s = math.cos(self.roll), math.sin(self.roll)
        right, up = right * c + up * s, up * c - right * s
        m = np.eye(4)
        m[0, :3], m[1, :3], m[2, :3] = tuple(right), tuple(up), tuple(-f)
        return m

    def view(self):
        t = np.eye(4)
        t[:3, 3] = -np.array(tuple(self.pos))
        return self.rotation() @ t


def perspective(fov_deg, aspect, near=0.05, far=600.0):
    """`fov_deg` is horizontal at 16:9 (the usual meaning of FOV in shooters)."""
    f = (16 / 9) / math.tan(math.radians(fov_deg) / 2)
    m = np.zeros((4, 4))
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = 2 * far * near / (near - far)
    m[3, 2] = -1
    return m
