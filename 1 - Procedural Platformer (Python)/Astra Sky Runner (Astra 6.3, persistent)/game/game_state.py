"""Run progression, combat and interactions. No dependency on the renderer."""

from dataclasses import dataclass
from enum import Enum, auto
from math import sqrt
from random import Random

from engine.camera import Point
from game.enemies import Bolt, Enemy
from game.level_generator import generate_level
from game.player import STEP, Controls, Player

START_LIVES = 3
RANGE = 34.0
FIRE_DELAY = 0.16


class Mode(Enum):
    MENU = auto()
    PLAY = auto()
    PAUSE = auto()
    DEAD = auto()
    OVER = auto()
    CLEAR = auto()


@dataclass(slots=True)
class Particle:
    x: float
    y: float
    z: float
    vx: float
    vy: float
    vz: float
    ttl: float
    color: int
    size: float


def deck_distance(origin: Point, direction: Point, pads, limit: float) -> float:
    """Ray against the solid upper slab of each platform, for weapon occlusion."""
    best = limit
    for pad in pads:
        if not pad.active:
            continue
        low = (pad.cx - pad.width / 2, pad.top - 0.84, pad.front)
        high = (pad.cx + pad.width / 2, pad.top, pad.back)
        near, far = 0.0, best
        for o, d, a, b in zip(origin, direction, low, high, strict=True):
            if abs(d) < 1e-8:
                if not a <= o <= b:
                    far = -1
                    break
            else:
                t1, t2 = (a - o) / d, (b - o) / d
                near = max(near, min(t1, t2))
                far = min(far, max(t1, t2))
                if near > far:
                    break
        if near <= far:
            best = near
    return best


class Game:
    def __init__(self, seed: int, level: int = 1):
        self.seed = seed
        self.lives = START_LIVES
        self.banked = 0
        self.load(level)

    def load(self, level: int) -> None:
        self.level = generate_level(self.seed, level)
        # The opening pad also supports pressing W and Space together,
        # without a run-up. Later courses start with more runway.
        self.player = Player(0, 0, -0.55 if level == 1 else 0.30)
        self.player.camera.pitch = -0.227
        self.player.camera.yaw = self.level.heading(0)
        self.score = self.banked
        self.collected = self.kills = self.furthest = 0
        self.clear_bonus = self.time_bonus = 0
        self.mode = Mode.PLAY
        self.elapsed = 0.0
        self.death_cause = ""
        self.bolts: list[Bolt] = []
        self.particles: list[Particle] = []
        self.events: list[str] = []
        self.fx_rng = Random(747)
        self.hit_marker = 0.0
        self.toast = ""
        self.toast_time = 0.0
        self.shot_end: Point | None = None
        self.shot_time = 0.0
        self.granted_life = False

    def restart(self) -> None:
        if self.mode == Mode.OVER:
            self.lives = START_LIVES
            self.banked = 0
            self.load(1)
        elif self.mode in (Mode.DEAD, Mode.PAUSE):
            self.load(self.level.number)

    def advance(self) -> None:
        if self.mode == Mode.CLEAR:
            self.banked = self.score
            self.load(self.level.number + 1)

    def toggle_pause(self) -> None:
        if self.mode == Mode.PLAY:
            self.mode = Mode.PAUSE
        elif self.mode == Mode.PAUSE:
            self.mode = Mode.PLAY

    def _finish(self) -> None:
        self.mode = Mode.CLEAR
        self.time_bonus = max(0, int(self.level.par_time - self.elapsed)) * 10
        self.clear_bonus = 500 + self.time_bonus
        if self.collected == len(self.level.shards):
            self.clear_bonus += 300
        self.score += self.clear_bonus
        self.granted_life = self.lives < START_LIVES
        self.lives = min(START_LIVES, self.lives + 1)
        self.events.append("clear")

    def _die(self, cause: str) -> None:
        self.death_cause = cause
        self.lives -= 1
        self.mode = Mode.DEAD if self.lives else Mode.OVER
        self.events.append("dead")

    def _damage(self, source: str) -> None:
        if self.mode == Mode.PLAY and self.player.hurt_by_hit():
            self.events.append("damage")
            if self.player.shield == 0:
                self._die(source)

    def _burst(self, pos: Point, color: int, count: int) -> None:
        r = self.fx_rng.uniform
        for _ in range(count):
            start = tuple(v + r(-0.13, 0.13) for v in pos)
            self.particles.append(
                Particle(*start, r(-3, 3), r(-0.2, 4), r(-3, 3), r(0.16, 0.53), color, r(0.035, 0.093))
            )

    def _points(self, label: str, value: int) -> None:
        self.score += value
        self.toast = f"{label}   +{value}"
        self.toast_time = 0.95

    @property
    def near_gate(self) -> bool:
        x, _, z = self.level.exit
        p = self.player
        return p.ground == len(self.level.pads) - 1 and abs(p.x - x) <= 2 and abs(p.z - z) <= 3.65

    def aim(self) -> tuple[Enemy | None, float]:
        p = self.player
        aim = p.camera.forward
        origin = p.eye
        best = deck_distance(origin, aim, self.level.pads, RANGE)
        target = None
        for enemy in self.level.enemies:
            delta = tuple(b - a for a, b in zip(origin, enemy.pos, strict=True))
            along = sum(v * d for v, d in zip(delta, aim, strict=True))
            if along < 0:
                continue
            sq = sum(v * v for v in delta) - along * along
            # Slightly generous hit box for a fast airborne target.
            radius = enemy.radius + min(0.18, along * 0.008)
            if sq <= radius * radius:
                hit = max(0.0, along - sqrt(radius * radius - sq))
                if hit < best:
                    target, best = enemy, hit
        return target, best

    def _shoot(self) -> None:
        p = self.player
        p.cooldown = FIRE_DELAY
        p.recoil = 0.135
        self.events.append("fire")
        target, distance = self.aim()
        self.shot_end = tuple(a + distance * d for a, d in zip(p.eye, p.camera.forward, strict=True))
        self.shot_time = 0.068
        if target:
            self.hit_marker = 0.15
            self.events.append("hit")
            target.hp -= 1
            target.flash = 0.12
            self._burst(self.shot_end, 0xFFF6CA, 5)
            if target.hp <= 0:
                self._points(target.kind.value.upper(), target.value)
                self._burst(target.pos, 0xFF624C, 18)
                self.events.append("destroy")
                self.kills += 1
                self.level.enemies.remove(target)
        elif distance < RANGE:
            self._burst(self.shot_end, 0x65F6FF, 4)

    def _enemies(self, dt: float) -> None:
        p = self.player
        for enemy in self.level.enemies:
            spawned = enemy.update(self.elapsed, dt, self.level.pads[enemy.platform], p)
            if spawned:
                self.bolts.append(spawned)
                self.events.append("bolt")
            if (
                abs(p.y + 0.9 - enemy.y) < 1.2
                and (p.x - enemy.x) ** 2 + (p.z - enemy.z) ** 2 < (enemy.radius + 0.26) ** 2
            ):
                self._damage(enemy.kind.value)
        keep = []
        for bolt in self.bolts:
            bolt.move(dt)
            if abs(bolt.y - p.y - 0.9) < 1.02 and (bolt.x - p.x) ** 2 + (bolt.z - p.z) ** 2 < 0.46**2:
                self._damage("Sentry bolt")
                self._burst(bolt.pos, 0xFF4C4C, 6)
            elif any(
                pad.active and pad.top - 0.84 <= bolt.y <= pad.top and pad.contains(bolt.x, bolt.z)
                for pad in self.level.pads
            ):
                self._burst(bolt.pos, 0xFF7045, 5)
            elif bolt.life > 0:
                keep.append(bolt)
        self.bolts = keep

    def step(self, controls: Controls, dt: float = STEP) -> None:
        if self.mode != Mode.PLAY:
            return
        self.elapsed += dt
        self.toast_time = max(0, self.toast_time - dt)
        self.hit_marker = max(0, self.hit_marker - dt)
        self.shot_time = max(0, self.shot_time - dt)
        pads = self.level.pads
        p = self.player
        for fx in self.particles:
            fx.x += dt * fx.vx
            fx.y += dt * fx.vy
            fx.z += dt * fx.vz
            fx.vy -= dt * 10
            fx.ttl -= dt
        self.particles = [fx for fx in self.particles if fx.ttl > 0]
        for pad in pads:
            pad.update(self.elapsed, dt)
        self.events.extend(p.step(dt, controls, pads))
        if p.y < min(pads[p.last_pad].y, pads[min(p.last_pad + 1, len(pads) - 1)].y) - 7.0:
            self._die("Fell into the void")
            return
        if p.ground is not None and p.ground > self.furthest:
            self.furthest = p.ground
            self.score += 25

        if self.near_gate:
            x, _, z = self.level.exit
            if controls.fire or (abs(p.x - x) < 1.7 and abs(p.z - z) < 0.68):
                self._finish()
                return
        if controls.fire and p.cooldown <= 0:
            self._shoot()
        for shard in self.level.shards:
            if shard.collected:
                continue
            pad = pads[shard.platform]
            if (
                pad.active
                and -0.1 <= p.y - pad.top <= 1.62
                and (p.x - pad.lane_x) ** 2 + (p.z - pad.lane_z) ** 2 <= 1.38**2
            ):
                shard.collected = True
                self.collected += 1
                self._points("SHARD", 100)
                self._burst((pad.lane_x, pad.top + 1, pad.lane_z), 0xFFD452, 14)
                self.events.append("shard")
        for pad in pads:
            danger = pad.hazard_at(p.x, p.y, p.z)
            if danger:
                self._damage(danger)
        self._enemies(dt)
