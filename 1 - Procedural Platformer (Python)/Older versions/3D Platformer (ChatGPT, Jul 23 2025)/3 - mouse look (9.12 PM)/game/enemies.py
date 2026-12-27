"""
enemies.py - Defines Enemy classes with simple movement behaviours.

Enemies patrol back and forth along the platforms they are placed on. They
inherit from CubeObject so that they can be rendered like any other object.
If the player collides with an enemy, they lose a life.
"""

from __future__ import annotations

import numpy as np
import random
from typing import Optional, List

from game.platforms import CubeObject, Platform


class Enemy(CubeObject):
    """A simple patrolling enemy that moves along its parent platform."""

    def __init__(self, position: np.ndarray, size: np.ndarray, color: tuple[int, int, int], platform: Platform, speed: float = 2.0) -> None:
        super().__init__(position, size, color)
        self.platform = platform
        # Random initial direction left (-1) or right (+1)
        self.direction = random.choice([-1, 1])
        self.speed = speed

    def update(self, dt: float) -> None:
        """Move the enemy along its platform, reversing direction at edges."""
        # Move along X axis in platform local coordinates (assume platform oriented along X)
        new_x = self.position[0] + self.direction * self.speed * dt
        # Compute boundaries of platform
        min_x = self.platform.position[0] - (self.platform.size[0] - self.size[0])
        max_x = self.platform.position[0] + (self.platform.size[0] - self.size[0])
        if new_x < min_x:
            new_x = min_x
            self.direction *= -1
        elif new_x > max_x:
            new_x = max_x
            self.direction *= -1
        self.position[0] = new_x