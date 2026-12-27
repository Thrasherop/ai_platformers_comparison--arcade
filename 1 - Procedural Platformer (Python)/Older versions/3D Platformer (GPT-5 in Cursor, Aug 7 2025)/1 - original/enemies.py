from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np


Color = Tuple[float, float, float]


@dataclass
class Enemy:
    min_corner: np.ndarray
    max_corner: np.ndarray
    color: Color
    kind: str

    patrol_min_x: float = 0.0
    patrol_max_x: float = 0.0
    velocity_x: float = 1.5

    chase_speed: float = 2.5

    def center(self) -> np.ndarray:
        return (self.min_corner + self.max_corner) * 0.5

    def aabb_contains_point(self, x: float, y: float, z: float) -> bool:
        return (
            self.min_corner[0] <= x <= self.max_corner[0]
            and self.min_corner[1] <= y <= self.max_corner[1]
            and self.min_corner[2] <= z <= self.max_corner[2]
        )

    @property
    def min_x(self) -> float:
        return float(self.min_corner[0])

    @property
    def max_x(self) -> float:
        return float(self.max_corner[0])

    def width(self) -> float:
        return float(self.max_corner[0] - self.min_corner[0])

    def intersects_point(self, x: float, y: float, z: float) -> bool:
        return self.aabb_contains_point(x, y, z)

    def update(self, dt: float, player_position: np.ndarray):
        if self.kind == "patroller":
            self._update_patroller(dt)
        elif self.kind == "chaser":
            self._update_chaser(dt, player_position)

    def _update_patroller(self, dt: float):
        dx = self.velocity_x * dt
        self.min_corner[0] += dx
        self.max_corner[0] += dx
        if self.max_corner[0] >= self.patrol_max_x:
            self.max_corner[0] = self.patrol_max_x
            self.min_corner[0] = self.max_corner[0] - self.width()
            self.velocity_x = -abs(self.velocity_x)
        elif self.min_corner[0] <= self.patrol_min_x:
            self.min_corner[0] = self.patrol_min_x
            self.max_corner[0] = self.min_corner[0] + self.width()
            self.velocity_x = abs(self.velocity_x)

    def _update_chaser(self, dt: float, player_position: np.ndarray):
        enemy_center = self.center()
        to_player = player_position - enemy_center
        to_player[1] = 0.0
        distance = float(np.linalg.norm(to_player))
        if distance < 1e-3:
            return
        direction = to_player / distance
        speed = self.chase_speed
        move = direction * (speed * dt)
        # Move without leaving platform bounds (x only for now, z limited to within enemy width in front)
        new_min_x = self.min_corner[0] + move[0]
        new_max_x = self.max_corner[0] + move[0]
        if new_min_x < self.patrol_min_x:
            move[0] += (self.patrol_min_x - new_min_x)
        elif new_max_x > self.patrol_max_x:
            move[0] -= (new_max_x - self.patrol_max_x)
        self.min_corner[0] += move[0]
        self.max_corner[0] += move[0]


