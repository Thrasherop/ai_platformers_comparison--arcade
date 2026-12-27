"""Three machines with different silhouettes, attacks and counterplay."""

from dataclasses import dataclass
from enum import Enum
from math import dist, hypot, sin

from engine.camera import Point
from game.platforms import Platform
from game.player import Player


class Kind(Enum):
    PATROL = "Patrol drone"
    TURRET = "Sentry"
    HUNTER = "Hunter"


@dataclass(slots=True)
class Bolt:
    x: float
    y: float
    z: float
    vx: float
    vy: float
    vz: float
    life: float = 4.0

    @property
    def pos(self) -> Point:
        return self.x, self.y, self.z

    def move(self, dt: float) -> None:
        self.x += dt * self.vx
        self.y += dt * self.vy
        self.z += dt * self.vz
        self.life -= dt


@dataclass(slots=True)
class Enemy:
    kind: Kind
    platform: int
    x: float
    y: float
    z: float
    hp: int
    phase: float
    difficulty: float
    flash: float = 0
    timer: float = 1.6
    wake: bool = False

    @classmethod
    def spawn(cls, kind: Kind, pad: Platform, phase: float, difficulty: float):
        health = {Kind.PATROL: 2, Kind.TURRET: 3, Kind.HUNTER: 2}[kind]
        return cls(
            kind,
            pad.index,
            pad.cx + pad.side * pad.width * 0.24,
            pad.top + 1.0,
            pad.z - 0.55,
            health,
            phase,
            difficulty,
        )

    @property
    def pos(self) -> Point:
        return self.x, self.y, self.z

    @property
    def value(self) -> int:
        return {Kind.PATROL: 150, Kind.TURRET: 200, Kind.HUNTER: 250}[self.kind]

    @property
    def radius(self) -> float:
        return 0.71 if self.kind == Kind.TURRET else 0.65

    def update(self, t: float, dt: float, pad: Platform, player: Player) -> Bolt | None:
        self.flash = max(0, self.flash - dt)
        d = self.difficulty
        if self.kind == Kind.PATROL:
            self.x = pad.cx + (pad.width / 2 - 0.64) * sin(t * (1.45 + 0.85 * d) + self.phase)
            self.y = pad.top + 0.96 + 0.13 * sin(t * 3.8 + self.phase)
        elif self.kind == Kind.TURRET:
            self.wake = dist(player.center, self.pos) < 17.5 + d * 3
            if self.wake:
                self.timer -= dt
                if self.timer <= 0:
                    self.timer = 2.55 - 0.7 * d
                    speed = 6.6 + d * 3.5
                    scale = speed / max(0.01, dist(player.center, self.pos))
                    delta = zip(self.pos, player.center, strict=True)
                    return Bolt(*self.pos, *((b - a) * scale for a, b in delta))
            else:
                self.timer = 1.6
        else:
            # Hunters are tethered to their pad so a skipped one cannot
            # chase a recovering player all the way to the finish line.
            self.wake = hypot(player.x - pad.cx, player.z - pad.z) < 12
            if self.wake:
                target = player.center
            else:
                target = (pad.cx, pad.top + 1.3 + 0.19 * sin(3 * t), pad.z - 0.6)
            speed = (2.25 + 1.65 * d) if self.wake else 2.0
            amount = min(1.0, dt * speed / max(0.001, dist(self.pos, target)))
            self.x, self.y, self.z = (
                a + (b - a) * amount for a, b in zip(self.pos, target, strict=True)
            )
            self.y = max(self.y, pad.top + 0.62)
        return None
