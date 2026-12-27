from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np


Color = Tuple[float, float, float]


@dataclass
class AABB:
    min_corner: np.ndarray
    max_corner: np.ndarray

    def intersects_point(self, x: float, y: float, z: float) -> bool:
        return (
            self.min_corner[0] <= x <= self.max_corner[0]
            and self.min_corner[1] <= y <= self.max_corner[1]
            and self.min_corner[2] <= z <= self.max_corner[2]
        )

    def contains_point(self, x: float, y: float, z: float) -> bool:
        return self.intersects_point(x, y, z)


@dataclass
class Platform(AABB):
    color: Color


@dataclass
class Hazard(AABB):
    color: Color


@dataclass
class Pickup(AABB):
    color: Color


@dataclass
class ExitGate(AABB):
    color: Color


