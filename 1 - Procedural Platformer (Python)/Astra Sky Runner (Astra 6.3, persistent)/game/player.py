"""Fixed-step movement with jump buffering, edge forgiveness and air braking."""

from dataclasses import dataclass, field
from math import cos, hypot, sin

from engine.camera import Camera, Point
from game.platforms import Platform

GRAVITY = 23.5
JUMP_SPEED = 9.3
RUN_SPEED = 8.6
EYE_HEIGHT = 1.66
FOOT_RADIUS = 0.22
COYOTE = 0.115
BUFFER = 0.125
MAX_SHIELD = 3
STEP = 1 / 120


@dataclass(slots=True)
class Controls:
    forward: float = 0
    right: float = 0
    jump: bool = False
    fire: bool = False


@dataclass(slots=True)
class Player:
    x: float
    y: float
    z: float
    camera: Camera = field(default_factory=Camera)
    vx: float = 0
    vy: float = 0
    vz: float = 0
    ground: int | None = 0
    last_pad: int = 0
    air_jump: bool = True
    coyote: float = COYOTE
    buffered: float = 0
    shield: int = MAX_SHIELD
    immunity: float = 0
    hurt: float = 0
    cooldown: float = 0
    recoil: float = 0
    landing: float = 0
    stride: float = 0

    @property
    def eye(self) -> Point:
        return self.x, self.y + EYE_HEIGHT, self.z

    @property
    def center(self) -> Point:
        return self.x, self.y + 0.9, self.z

    def hurt_by_hit(self) -> bool:
        if self.immunity > 0:
            return False
        self.shield -= 1
        self.immunity = 1.5
        self.hurt = 0.33
        return True

    def _jump(self) -> str | None:
        if self.ground is not None or self.coyote > 0:
            event = "jump"
        elif self.air_jump:
            event = "double"
            self.air_jump = False
        else:
            return None
        self.vy = JUMP_SPEED
        self.ground = None
        self.coyote = self.buffered = 0.0
        return event

    def step(self, dt: float, controls: Controls, pads: list[Platform]) -> list[str]:
        events = []
        for key in ("immunity", "hurt", "cooldown", "recoil", "landing", "buffered", "coyote"):
            setattr(self, key, max(0, getattr(self, key) - dt))
        if self.ground is not None:
            base = pads[self.ground]
            if base.active:
                self.x += base.dx
                self.coyote = COYOTE
            else:
                self.ground = None

        if controls.jump:
            self.buffered = BUFFER
        if self.buffered > 0:
            event = self._jump()
            if event:
                events.append(event)

        # An acceleration limit on the entire vector avoids faster diagonals.
        f, r = controls.forward, controls.right
        speed = RUN_SPEED / max(1.0, hypot(f, r))
        s, c = sin(self.camera.yaw), cos(self.camera.yaw)
        dx = (s * f + c * r) * speed - self.vx
        dz = (-c * f + s * r) * speed - self.vz
        accel = 64.0 if self.ground is not None else 38.0
        factor = min(1.0, accel * dt / max(0.0001, hypot(dx, dz)))
        self.vx += dx * factor
        self.vz += dz * factor
        self.x += self.vx * dt
        self.z += self.vz * dt

        prev_y = self.y
        self.vy = max(-40, self.vy - GRAVITY * dt)
        self.y += self.vy * dt
        was_on = self.ground
        self.ground = None
        # Pads are one-way decks. A missed jump cannot snap the player
        # upwards through a pad, and an air jump can recover from below.
        if self.vy <= 0:
            for pad in pads:
                if (
                    pad.active
                    and self.y <= pad.top <= prev_y + 1e-5
                    and pad.contains(self.x, self.z, FOOT_RADIUS)
                ):
                    self.y = pad.top
                    if was_on is None:
                        self.landing = min(0.18, abs(self.vy) * 0.012)
                        events.append("land")
                        pad.on_land()
                    self.vy = 0
                    self.ground = self.last_pad = pad.index
                    self.coyote = COYOTE
                    self.air_jump = True
                    self.stride += hypot(self.vx, self.vz) * dt
                    if self.buffered > 0:
                        events.append(self._jump())
                    break
        return events
