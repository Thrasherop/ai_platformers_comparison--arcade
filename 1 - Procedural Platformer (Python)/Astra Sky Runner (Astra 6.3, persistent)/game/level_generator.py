"""Seeded, single-route courses. All distances and heights are in metres."""

from dataclasses import dataclass
from enum import Enum
from math import atan2, hypot, pi
from random import Random

from game.enemies import Enemy, Kind
from game.platforms import Platform, Shard, Tile, Trap


class Biome(Enum):
    SKY = "Sky Gardens"
    MESA = "Ember Mesa"
    ICE = "Frostline"
    NIGHT = "Neon Rift"


@dataclass(slots=True)
class Level:
    number: int
    seed: int
    biome: Biome
    pads: list[Platform]
    shards: list[Shard]
    enemies: list[Enemy]
    par_time: int

    @property
    def exit(self) -> tuple[float, float, float]:
        p = self.pads[-1]
        return p.x, p.y, p.z - 1.0

    def heading(self, i: int) -> float:
        if i == len(self.pads) - 1:
            return 0
        current, nxt = self.pads[i : i + 2]
        return atan2(nxt.lane_x - current.cx, current.z - nxt.z)


def generate_level(seed: int, number: int) -> Level:
    if number < 1:
        raise ValueError("Level numbers start at 1")
    rng = Random((seed << 32) ^ number)
    difficulty = (number - 1) / (number + 4)
    biome = list(Biome)[(number - 1) % len(Biome)]
    count = min(24, 10 + number)
    pads = [Platform(0, 0, 0, 0, 7.4, 8.4)]
    enemies = []
    shards = []
    # Reserve a few specific encounters to teach the rules in the first run.
    intro = {2: "patrol", 5: "spikes", 6: "slider", 8: "turret", 10: "laser"}
    # Pick critical gaps first. Compress the sample range by two places
    # per interval, then expand to leave two regular jumps between them.
    if number == 1:
        long_starts = {3, 7}
    else:
        total = min(6, 2 + (number - 1) // 4)
        candidates = range(3, count - 1 - 2 * (total - 1))
        choices = sorted(rng.sample(candidates, total))
        long_starts = {start + 2 * i for i, start in enumerate(choices)}
    since_enemy = 0
    for i in range(1, count + 1):
        prev = pads[-1]
        last = i == count
        since_enemy += 1
        feature = "plain"
        if not last:
            if number == 1:
                feature = intro.get(i, "plain")
            elif i == 1:
                feature = "plain"
            elif number == 2 and i in (2, 4):
                feature = "crumble" if i == 2 else "hunter"
            elif since_enemy >= 2 and (since_enemy >= 4 or rng.random() < 0.34 + difficulty * 0.33):
                feature = rng.choice(("patrol", "hunter", "turret"))
            elif rng.random() < 0.52 + 0.38 * difficulty:
                feature = rng.choice(("slider", "spikes", "laser", "crumble"))
                if feature in ("crumble", "slider") and prev.kind != Tile.SOLID:
                    feature = "spikes"
        long_gap = i - 1 in long_starts
        if (long_gap or i in long_starts) and feature in ("spikes", "laser", "slider", "crumble"):
            feature = "plain"
        kind = {"slider": Tile.SLIDER, "crumble": Tile.CRUMBLE}.get(feature, Tile.SOLID)
        trap = {"spikes": Trap.SPIKES, "laser": Trap.LASER}.get(feature, Trap.NONE)
        foe = {"patrol": Kind.PATROL, "turret": Kind.TURRET, "hunter": Kind.HUNTER}.get(feature)
        prev.long_jump = long_gap
        gap = (
            rng.uniform(6.95, 7.45) + difficulty * 0.68
            if long_gap
            else rng.uniform(2.25, 3.05) + 1.34 * difficulty
        )
        width = rng.uniform(5.2, 6.4) - difficulty * 1.45
        depth = rng.uniform(5.0, 6.35) - difficulty * 0.95
        if kind == Tile.SLIDER or trap != Trap.NONE or foe:
            width += 0.55
            depth += 0.5
        if last:
            width, depth = 8, 8
        side = rng.choice((-1, 1))
        phase = rng.uniform(0, 2 * pi)
        dx = rng.uniform(-2.8, 2.8) * (1 + 0.45 * difficulty)
        rise = rng.uniform(-0.85, 0.93) * (1 + 0.45 * difficulty)
        if number == 1 and i <= 3:
            dx = (0.0, 1.9, 1.4)[i - 1] + rng.uniform(-0.35, 0.35)
            rise = (0.18, 0.64, 0.45)[i - 1]
            gap = (1.95, 2.55, 2.9)[i - 1]
            if i == 1:
                depth = max(6.25, depth)
        if long_gap:
            rise = rng.uniform(-0.35, 0.75)
        x = max(-8.0, min(8.0, prev.x + dx))
        y = max(-2.7, min(4.2, prev.y + rise))
        z = prev.front - gap - depth / 2
        pad = Platform(
            i,
            x,
            y,
            z,
            width,
            depth,
            kind,
            trap,
            side,
            1.65 + difficulty * 0.6 if kind == Tile.SLIDER else 0,
            1.15 + 0.62 * difficulty,
            phase,
        )
        # Worst-case travel from the centre of the previous lip to a point
        # 0.9 m inside the next deck, including opposite mover extremes.
        # Always stay inside the double-jump envelope, even with a high step.
        lateral = abs(x - prev.x) + prev.amplitude + pad.amplitude
        if hypot(lateral, gap + 0.9) > 9.9:
            pad.x = prev.x + (x - prev.x) * 0.5
        pad.update(0, 0)
        pad.dx = 0
        pads.append(pad)
        if foe:
            enemies.append(Enemy.spawn(foe, pad, phase, difficulty))
            since_enemy = 0
        if not last:
            shards.append(Shard(i))
    return Level(number, seed, biome, pads, shards, enemies, count * 4 + 10)
