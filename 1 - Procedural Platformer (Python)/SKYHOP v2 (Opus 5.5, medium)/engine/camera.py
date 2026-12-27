"""First-person camera controller."""
import math

from engine.glmath import look_at, perspective


class Camera:
    MAX_PITCH = math.radians(89.0)

    def __init__(self, aspect, fov=75.0, near=0.05, far=400.0):
        self.position = [0.0, 1.6, 0.0]
        self.yaw = 0.0      # 0 = looking down +Z
        self.pitch = 0.0
        self.fov = fov
        self.aspect = aspect
        self.near = near
        self.far = far
        self.sensitivity = 0.0022

    # --- orientation -------------------------------------------------------
    def apply_mouse(self, dx, dy):
        self.yaw -= dx * self.sensitivity
        self.pitch -= dy * self.sensitivity
        self.pitch = max(-self.MAX_PITCH, min(self.MAX_PITCH, self.pitch))

    def forward(self):
        cp = math.cos(self.pitch)
        return (math.sin(self.yaw) * cp, math.sin(self.pitch), math.cos(self.yaw) * cp)

    def flat_forward(self):
        return (math.sin(self.yaw), 0.0, math.cos(self.yaw))

    def flat_right(self):
        fx, _, fz = self.flat_forward()
        return (-fz, 0.0, fx)

    # --- matrices ----------------------------------------------------------
    def view_matrix(self):
        fx, fy, fz = self.forward()
        p = self.position
        return look_at(p, (p[0] + fx, p[1] + fy, p[2] + fz))

    def projection_matrix(self):
        return perspective(self.fov, self.aspect, self.near, self.far)

    def view_projection(self):
        return self.projection_matrix() @ self.view_matrix()
