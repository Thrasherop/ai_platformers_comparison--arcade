"""Right-handed coordinates. Forward at yaw 0 is -Z. Angles in radians."""

from dataclasses import dataclass
from math import atan2, cos, pi, sin

Point = tuple[float, float, float]


@dataclass(slots=True)
class Camera:
    yaw: float = 0.0
    pitch: float = -0.25

    def turn(self, dx: int, dy: int, sensitivity: float, inverted: bool = False) -> None:
        speed = 0.0024 * sensitivity
        self.yaw = (self.yaw + dx * speed + pi) % (2 * pi) - pi
        self.pitch = max(-1.52, min(1.52, self.pitch + dy * speed * (1 if inverted else -1)))

    def aim_at(self, eye: Point, target: Point) -> None:
        x, y, z = (b - a for a, b in zip(eye, target, strict=True))
        self.yaw = atan2(x, -z)
        self.pitch = atan2(y, (x * x + z * z) ** 0.5)

    @property
    def forward(self) -> Point:
        c = cos(self.pitch)
        return sin(self.yaw) * c, sin(self.pitch), -cos(self.yaw) * c

    @property
    def right(self) -> Point:
        return cos(self.yaw), 0.0, sin(self.yaw)

    @property
    def up(self) -> Point:
        return -sin(self.yaw) * sin(self.pitch), cos(self.pitch), cos(self.yaw) * sin(self.pitch)
