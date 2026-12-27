"""
camera.py - Defines the Camera class for the 3D first‑person platformer.

The Camera holds the position and orientation of the player's view in the
world. It exposes a method to transform 3D world coordinates into the
camera's local coordinate system (camera space), taking into account the
current position, yaw and pitch. Yaw rotates the view left/right around the
vertical Y axis, while pitch rotates the view up/down around the horizontal
X axis.

Usage:
    cam = Camera(position=np.array([0.0, 1.6, 0.0]), yaw=0.0, pitch=0.0)
    pts_camera = cam.world_to_camera(points_world)
"""

from __future__ import annotations

import numpy as np
from typing import Iterable


class Camera:
    """Represents a first‑person camera with position, yaw and pitch."""

    def __init__(self, position: np.ndarray, yaw: float = 0.0, pitch: float = 0.0) -> None:
        """
        Initialise a new Camera.

        Args:
            position: A 3‑element numpy array representing the camera's world position.
            yaw: Rotation around the Y axis in radians (0 looks down +Z axis).
            pitch: Rotation around the X axis in radians (0 is level, positive looks up).
        """
        self.position: np.ndarray = position.astype(float)
        self.yaw: float = yaw
        self.pitch: float = pitch

    def world_to_camera(self, points: np.ndarray) -> np.ndarray:
        """
        Transform a batch of points from world space into the camera's local space.

        The transformation consists of a translation by the negative camera
        position followed by a rotation by the negative yaw around Y and the
        negative pitch around X. The rotation order is yaw then pitch.

        Args:
            points: A numpy array of shape (N, 3) representing N 3D points in world
                coordinates.

        Returns:
            A numpy array of shape (N, 3) of the points expressed in camera space.
        """
        # Translate points relative to camera
        rel = points - self.position

        # Precompute trigonometric values for yaw and pitch
        cy = np.cos(-self.yaw)
        sy = np.sin(-self.yaw)
        cp = np.cos(-self.pitch)
        sp = np.sin(-self.pitch)

        # Apply yaw rotation around Y axis
        # Note: yaw rotates world around Y axis so we apply negative yaw to undo rotation
        x = rel[:, 0] * cy + rel[:, 2] * sy
        z = -rel[:, 0] * sy + rel[:, 2] * cy
        y = rel[:, 1]

        # Apply pitch rotation around X axis
        y2 = y * cp - z * sp
        z2 = y * sp + z * cp

        transformed = np.column_stack((x, y2, z2))
        return transformed

    def move(self, delta: np.ndarray) -> None:
        """Translate the camera by the given delta vector in world space."""
        self.position += delta

    def rotate(self, d_yaw: float, d_pitch: float) -> None:
        """Adjust the camera's yaw and pitch by the given deltas."""
        self.yaw += d_yaw
        self.pitch += d_pitch
        # Clamp pitch to avoid flipping. Limit to ±85 degrees (~1.48 rad)
        max_pitch = np.deg2rad(85.0)
        self.pitch = max(-max_pitch, min(max_pitch, self.pitch))