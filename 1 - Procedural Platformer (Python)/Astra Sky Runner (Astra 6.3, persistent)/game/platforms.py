"""The walkable route and the traps mounted on it. Heights are top faces."""

from dataclasses import dataclass
from enum import Enum
from math import sin


class Tile(Enum):
    SOLID = "solid"
    SLIDER = "slider"
    CRUMBLE = "crumble"


class Trap(Enum):
    NONE = "none"
    SPIKES = "spikes"
    LASER = "laser"


@dataclass(slots=True)
class Platform:
    index: int
    x: float
    y: float
    z: float
    width: float
    depth: float
    kind: Tile = Tile.SOLID
    trap: Trap = Trap.NONE
    side: int = 1
    amplitude: float = 0.0
    frequency: float = 1.0
    phase: float = 0.0
    long_jump: bool = False  # The gap leaving this pad needs the air jump.
    offset: float = 0.0
    dx: float = 0.0
    triggered: float | None = None
    drop: float = 0.0
    laser_phase: float = 0.0

    @property
    def cx(self) -> float:
        return self.x + self.offset

    @property
    def top(self) -> float:
        return self.y - self.drop

    @property
    def active(self) -> bool:
        return self.drop < 0.01

    @property
    def front(self) -> float:
        return self.z - self.depth / 2

    @property
    def back(self) -> float:
        return self.z + self.depth / 2

    @property
    def lane_x(self) -> float:
        # The collectible always floats above a safe lane.
        return self.cx - (self.side * self.width * 0.24 if self.trap == Trap.SPIKES else 0)

    @property
    def lane_z(self) -> float:
        return self.z - (1.18 if self.trap == Trap.LASER else 0)

    @property
    def laser_on(self) -> bool:
        return self.laser_phase < 1.65

    @property
    def laser_warning(self) -> bool:
        return self.laser_phase >= 2.8

    @property
    def fuse(self) -> float:
        return max(0.0, 1.45 - (self.triggered or 0))

    def contains(self, x: float, z: float, margin: float = 0.0) -> bool:
        return abs(x - self.cx) <= self.width / 2 + margin and abs(z - self.z) <= self.depth / 2 + margin

    def on_land(self) -> None:
        if self.kind == Tile.CRUMBLE and self.triggered is None:
            self.triggered = 0

    def update(self, t: float, dt: float) -> None:
        if self.kind == Tile.SLIDER:
            new_offset = self.amplitude * sin(self.frequency * t + self.phase)
            self.dx = new_offset - self.offset
            self.offset = new_offset
        elif self.kind == Tile.CRUMBLE and self.triggered is not None:
            self.triggered += dt
            self.drop = 15 * max(0.0, self.triggered - 1.45) ** 2
        if self.trap == Trap.LASER:
            self.laser_phase = (t + self.phase) % 3.35

    def hazard_at(self, x: float, y: float, z: float) -> str | None:
        if not self.active or not self.contains(x, z) or y < self.top - 0.15:
            return None
        if (
            self.trap == Trap.SPIKES
            and (x - self.cx) * self.side > 0.04
            and abs(z - self.z) < self.depth * 0.29
            and y < self.top + 0.66
        ):
            return "Spikes"
        if self.trap == Trap.LASER and self.laser_on and abs(z - self.z) < 0.32 and y < self.top + 0.81:
            return "Laser barrier"
        return None


@dataclass(slots=True)
class Shard:
    platform: int
    collected: bool = False
