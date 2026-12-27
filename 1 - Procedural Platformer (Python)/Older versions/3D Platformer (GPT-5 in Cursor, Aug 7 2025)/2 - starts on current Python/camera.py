from __future__ import annotations

import math
from typing import Tuple

import numpy as np
from pyglet.gl import glRotatef, glTranslatef


class FirstPersonCamera:
    def __init__(self):
        self.position: np.ndarray = np.array([0.0, 2.0, 0.0], dtype=float)
        self.yaw_degrees: float = 0.0
        self.pitch_degrees: float = 0.0
        self.mouse_sensitivity: float = 0.15

    def apply_gl(self):
        # Inverse transform: rotate then translate negative position
        glRotatef(-self.pitch_degrees, 1.0, 0.0, 0.0)
        glRotatef(-self.yaw_degrees, 0.0, 1.0, 0.0)
        glTranslatef(-float(self.position[0]), -float(self.position[1]), -float(self.position[2]))

    def forward_vector(self) -> np.ndarray:
        yaw_rad = math.radians(self.yaw_degrees)
        pitch_rad = math.radians(self.pitch_degrees)
        x = math.cos(pitch_rad) * math.sin(yaw_rad)
        y = -math.sin(pitch_rad)
        z = -math.cos(pitch_rad) * math.cos(yaw_rad)
        v = np.array([x, y, z], dtype=float)
        norm = np.linalg.norm(v)
        return v / (norm if norm > 1e-6 else 1.0)

    def right_vector(self) -> np.ndarray:
        yaw_rad = math.radians(self.yaw_degrees + 90.0)
        x = math.sin(yaw_rad)
        z = -math.cos(yaw_rad)
        v = np.array([x, 0.0, z], dtype=float)
        norm = np.linalg.norm(v)
        return v / (norm if norm > 1e-6 else 1.0)


