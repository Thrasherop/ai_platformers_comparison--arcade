import numpy as np
from math import sin, cos, radians

class Camera:
    def __init__(self, position, yaw=-90.0, pitch=0.0, speed=5.0, sensitivity=0.1):
        self.pos = np.array(position, dtype=np.float32)
        self.front = np.array([0.0, 0.0, -1.0], dtype=np.float32)
        self.up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        self.right = np.cross(self.front, self.up)

        self.yaw = yaw
        self.pitch = pitch
        self.speed = speed
        self.sensitivity = sensitivity

        self._update_vectors()

    def _update_vectors(self):
        fx = cos(radians(self.yaw)) * cos(radians(self.pitch))
        fy = sin(radians(self.pitch))
        fz = sin(radians(self.yaw)) * cos(radians(self.pitch))
        self.front = np.array([fx, fy, fz], dtype=np.float32)
        self.front /= np.linalg.norm(self.front)

        self.right = np.cross(self.front, np.array([0.0, 1.0, 0.0], dtype=np.float32))
        self.right /= np.linalg.norm(self.right)
        self.up = np.cross(self.right, self.front)
        self.up /= np.linalg.norm(self.up)

    def process_mouse_movement(self, xoffset, yoffset, constrain_pitch=True):
        """Move the camera when the mouse is moved.

        The Y‑offset is inverted so that moving the mouse up looks
        upward in the world (common first‑person convention).
        """
        xoffset *= self.sensitivity
        yoffset *= self.sensitivity

        self.yaw += xoffset
        self.pitch -= yoffset          # ← inverted

        if constrain_pitch:
            self.pitch = max(-89.0, min(89.0, self.pitch))

        self._update_vectors()

    def process_keyboard(self, direction, delta_time):
        velocity = self.speed * delta_time
        if direction == "FORWARD":
            self.pos += self.front * velocity
        if direction == "BACKWARD":
            self.pos -= self.front * velocity
        if direction == "LEFT":
            self.pos -= self.right * velocity
        if direction == "RIGHT":
            self.pos += self.right * velocity

    def get_view_matrix(self):
        target = self.pos + self.front
        return look_at(self.pos, target, self.up)


def look_at(eye, target, up):
    """Return a view matrix using the classic look‑at formula."""
    f = target - eye
    f = f / np.linalg.norm(f)

    s = np.cross(f, up)
    s = s / np.linalg.norm(s)

    u = np.cross(s, f)

    result = np.identity(4, dtype=np.float32)
    result[0, :3] = s
    result[1, :3] = u
    result[2, :3] = -f
    result[0, 3] = -np.dot(s, eye)
    result[1, 3] = -np.dot(u, eye)
    result[2, 3] = np.dot(f, eye)
    return result
