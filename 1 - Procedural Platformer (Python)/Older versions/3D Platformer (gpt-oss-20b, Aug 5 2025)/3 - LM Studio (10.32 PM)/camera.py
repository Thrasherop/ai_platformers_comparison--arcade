# camera.py
import numpy as np
from math import radians, cos, sin


def normalize(v):
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


class Camera:
    def __init__(self, position=np.array([0.0, 1.8, 5.0], dtype=np.float32)):
        self.pos   = np.array(position, dtype=np.float32)
        self.yaw   = -90.0          # look towards negative Z
        self.pitch = 0.0
        self.front = np.array([0.0, 0.0, -1.0], dtype=np.float32)
        self.up    = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        self.right = normalize(np.cross(self.front, self.up))
        self.sensitivity = 0.1
        self.update_camera_vectors()

    def process_mouse_movement(self, dx, dy):
        dx *= self.sensitivity
        dy *= self.sensitivity

        self.yaw   += dx
        self.pitch -= dy     # invert Y

        if self.pitch > 89.9:
            self.pitch = 89.9
        if self.pitch < -89.9:
            self.pitch = -89.9

        self.update_camera_vectors()

    def update_camera_vectors(self):
        front_x = cos(radians(self.yaw)) * cos(radians(self.pitch))
        front_y = sin(radians(self.pitch))
        front_z = sin(radians(self.yaw)) * cos(radians(self.pitch))
        self.front = normalize(np.array([front_x, front_y, front_z], dtype=np.float32))
        self.right = normalize(np.cross(self.front, np.array([0.0, 1.0, 0.0])))
        self.up    = normalize(np.cross(self.right, self.front))

    def get_view_matrix(self):
        """Return a 4×4 view matrix (row‑major)."""
        eye     = self.pos
        center  = self.pos + self.front
        up      = self.up

        f   = normalize(center - eye)
        s   = normalize(np.cross(f, up))
        u   = np.cross(s, f)

        mat = np.identity(4, dtype=np.float32)
        mat[0, :3] = s
        mat[1, :3] = u
        mat[2, :3] = -f
        mat[:3, 3] = -np.dot(mat[:3, :3], eye)
        return mat
