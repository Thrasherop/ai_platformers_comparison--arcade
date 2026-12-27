"""Procedural level generation.

Levels are a linear chain of platforms heading along +Z from the start platform
to the exit portal. Every gap is generated inside the player's proven jump
envelope (see tests/test_levels.py), so there is always a clear path:

  * single-jump gaps:  up to ~4.2 m with height changes of -1.6 .. +1.2 m
  * double-jump gaps:  up to ~6.0 m with height changes of at most +0.3 m
  * bounce pads:       next platform is 3-3.8 m higher, close by

Difficulty grows with the level number: wider gaps, smaller platforms, more
special platforms, hazards and enemies.
"""
import random
from dataclasses import dataclass, field

from game.enemies import Grunt, Sentry, Wisp
from game.platforms import KIND_TINT, LaserGate, Platform, Spikes, make_aabb, shade


@dataclass
class Biome:
    name: str
    sky: tuple
    platform: tuple
    platform_alt: tuple
    floor: tuple
    floor_emissive: float
    floor_name: str
    decor: tuple
    friction: float = 1.0
    ambient: float = 0.45
    light_dir: tuple = (-0.4, -1.0, 0.3)
    fog_start: float = 35.0
    fog_end: float = 110.0


BIOMES = [
    Biome("Verdant Meadows", (0.55, 0.78, 0.98), (0.40, 0.70, 0.32), (0.55, 0.42, 0.28),
          (0.15, 0.40, 0.75), 0.25, "water", (0.30, 0.55, 0.30)),
    Biome("Scorched Dunes", (0.96, 0.80, 0.56), (0.88, 0.74, 0.47), (0.75, 0.55, 0.35),
          (0.62, 0.46, 0.25), 0.15, "quicksand", (0.80, 0.60, 0.40), ambient=0.5,
          light_dir=(0.3, -1.0, 0.5)),
    Biome("Frozen Peaks", (0.80, 0.88, 0.96), (0.88, 0.94, 1.00), (0.62, 0.78, 0.92),
          (0.30, 0.50, 0.72), 0.3, "freezing water", (0.75, 0.85, 0.95), friction=0.18,
          fog_start=25.0, fog_end=90.0),
    Biome("Molten Core", (0.28, 0.09, 0.06), (0.32, 0.29, 0.31), (0.45, 0.25, 0.20),
          (1.00, 0.42, 0.05), 0.9, "lava", (0.25, 0.12, 0.10), ambient=0.4,
          light_dir=(0.2, -1.0, -0.3), fog_start=25.0, fog_end=95.0),
    Biome("Void Sanctum", (0.06, 0.04, 0.12), (0.45, 0.40, 0.68), (0.30, 0.55, 0.62),
          (0.25, 0.05, 0.40), 0.6, "the void", (0.35, 0.20, 0.55), ambient=0.38,
          fog_start=30.0, fog_end=100.0),
]

# Physics-derived limits (validated in tests/test_levels.py)
MAX_SINGLE_GAP = 4.2
MAX_DOUBLE_GAP = 6.0


@dataclass
class Coin:
    pos: tuple
    collected: bool = False
    value: int = 10


@dataclass
class Level:
    number: int
    seed: int
    biome: Biome
    difficulty: float
    platforms: list = field(default_factory=list)
    hazards: list = field(default_factory=list)
    enemies: list = field(default_factory=list)
    coins: list = field(default_factory=list)
    decor: list = field(default_factory=list)       # (center, size, color, emissive)
    spawn: tuple = (0.0, 0.0, 0.0)
    spawn_yaw: float = 0.0
    exit_trigger: tuple = (0, 0, 0, 0, 0, 0)
    exit_center: tuple = (0.0, 0.0, 0.0)
    death_y: float = -10.0
    floor_y: float = -9.0
    start_z: float = 0.0
    end_z: float = 0.0
    par_time: float = 60.0

    def static_platforms(self):
        return [p for p in self.platforms if p.is_static]

    def dynamic_platforms(self):
        return [p for p in self.platforms if not p.is_static]


def biome_for_level(number):
    return BIOMES[((number - 1) // 2) % len(BIOMES)]


def _choose_kind(rng, number, d, prev_kind):
    weights = {"static": 1.0}
    if number >= 2:
        weights["moving"] = 0.15 + 0.30 * d
        weights["crumble"] = 0.12 + 0.25 * d
    if number >= 3:
        weights["vertical"] = 0.10 + 0.20 * d
        if prev_kind != "bounce":
            weights["bounce"] = 0.10
    total = sum(weights.values())
    r = rng.uniform(0, total)
    for kind, w in weights.items():
        r -= w
        if r <= 0:
            return kind
    return "static"


def generate_level(number, seed):
    rng = random.Random(seed)
    biome = biome_for_level(number)
    d = min(1.0, (number - 1) / 10.0)
    level = Level(number=number, seed=seed, biome=biome, difficulty=d)

    segments = min(12 + 2 * number, 40)
    gap_min = 1.5 + 1.2 * d
    gap_max = min(MAX_DOUBLE_GAP, 3.2 + 2.8 * d)
    if biome.friction < 0.5:
        gap_max *= 0.9   # ice is hard enough already
    size_min = 4.0 - 1.6 * d
    size_max = 6.0 - 2.2 * d

    # --- start platform --------------------------------------------------
    start = Platform("start", (0.0, -0.5, 0.0), (7.0, 1.0, 9.0), shade(biome.platform_alt, 1.1))
    level.platforms.append(start)
    level.spawn = (0.0, 0.0, -3.0)
    level.start_z = -3.0

    prev = start
    prev_x = 0.0
    prev_top = 0.0
    prev_front = 4.5
    prev_kind = "start"
    path = []   # (platform, gap before it)

    for i in range(segments):
        kind = _choose_kind(rng, number, d, prev_kind) if i >= 1 else "static"
        if prev_kind == "bounce":
            gap = rng.uniform(1.2, 2.2)
            dh = rng.uniform(3.0, 3.8)
            kind = "static"
        else:
            gap = rng.uniform(gap_min, gap_max)
            if gap > MAX_SINGLE_GAP:
                dh = rng.uniform(-1.6, 0.3)
            else:
                dh = rng.uniform(-1.6, 1.2)
            if kind == "bounce":
                dh = min(dh, 0.5)
                gap = min(gap, MAX_SINGLE_GAP)
        width = rng.uniform(size_min, size_max)
        depth = rng.uniform(size_min, size_max)
        thickness = 1.0
        amplitude, speed = 0.0, 1.0
        if kind == "moving":
            amplitude = rng.uniform(1.5, 2.5 + d)
            speed = rng.uniform(0.8, 1.2 + 0.8 * d)
            dx = 0.0
        else:
            max_dx = max(0.0, min(3.0, (prev.size[0] + width) / 2.0 - 1.2))
            dx = rng.uniform(-max_dx, max_dx)
        if kind == "vertical":
            amplitude = rng.uniform(0.8, 1.4)
            speed = rng.uniform(0.9, 1.5)
        if kind in ("crumble", "bounce"):
            thickness = 0.6
            width = max(width, 3.0)
            depth = max(depth, 3.0)

        base_x = prev_x + dx
        top = prev_top + dh
        cz = prev_front + gap + depth / 2.0
        if kind in KIND_TINT:
            color = shade(KIND_TINT[kind], 0.75) if kind != "crumble" else KIND_TINT[kind]
            color = tuple(0.5 * a + 0.5 * b for a, b in zip(color, biome.platform))
        else:
            color = biome.platform if i % 2 == 0 else shade(biome.platform, 0.88)
        plat = Platform(kind, (base_x, top - thickness / 2.0, cz), (width, thickness, depth), color,
                        amplitude=amplitude, speed=speed, phase=rng.uniform(0, 6.28))
        level.platforms.append(plat)
        path.append((plat, gap, prev))
        prev, prev_x, prev_top, prev_front, prev_kind = plat, base_x, top, cz + depth / 2.0, kind

    # --- exit platform ---------------------------------------------------
    gap = rng.uniform(gap_min, min(gap_max, MAX_SINGLE_GAP))
    if prev_kind == "bounce":
        gap, dh = 1.8, 3.2
    else:
        dh = rng.uniform(-1.0, 0.8)
    exit_top = prev_top + dh
    exit_z = prev_front + gap + 4.0
    exit_plat = Platform("exit", (prev_x, exit_top - 0.5, exit_z), (8.0, 1.0, 8.0),
                         shade(biome.platform_alt, 1.1))
    level.platforms.append(exit_plat)
    level.exit_center = (prev_x, exit_top, exit_z + 1.0)
    level.exit_trigger = make_aabb((prev_x, exit_top + 1.5, exit_z + 1.0), (2.4, 3.0, 1.0))
    level.end_z = exit_z + 1.0

    _populate(level, rng, path, d, number)

    lowest = min(p.base[1] - p.size[1] / 2 - p.amplitude for p in level.platforms)
    level.floor_y = lowest - 7.0
    level.death_y = level.floor_y - 0.5
    _add_decor(level, rng)
    level.par_time = 15.0 + segments * 3.0
    return level


def _populate(level, rng, path, d, number):
    """Add hazards, enemies and coins along the path. At most one threat per platform."""
    for idx, (plat, gap, prev) in enumerate(path):
        a = plat.aabb()
        top = plat.top
        cx, cz = (a[0] + a[3]) / 2, (a[2] + a[5]) / 2
        w, dpt = plat.size[0], plat.size[2]
        safe = idx < 2
        threat = None
        if not safe and plat.kind == "static":
            roll = rng.random()
            p_grunt = 0.18 + 0.22 * d
            p_sentry = (0.10 + 0.15 * d) if number >= 2 else 0.0
            p_spikes = (0.15 + 0.15 * d) if number >= 2 else 0.0
            p_laser = (0.10 + 0.15 * d) if number >= 4 else 0.0
            if roll < p_grunt and w >= 3.0:
                level.enemies.append(Grunt(plat, d))
                threat = "grunt"
            elif roll < p_grunt + p_sentry:
                sx = a[0] + 0.7 if rng.random() < 0.5 else a[3] - 0.7
                level.enemies.append(Sentry(plat, sx, a[5] - 0.7, d))
                threat = "sentry"
            elif roll < p_grunt + p_sentry + p_spikes and dpt >= 3.0:
                if dpt >= 4.0 and rng.random() < 0.5:
                    # strip across the whole platform: jump over it
                    level.hazards.append(Spikes(plat, a[0], a[3], cz - 0.5, cz + 0.5))
                elif w >= 3.0:
                    # spikes on one half, walk around them
                    if rng.random() < 0.5:
                        level.hazards.append(Spikes(plat, a[0], cx - 0.2, a[2] + 0.8, a[5] - 0.8))
                    else:
                        level.hazards.append(Spikes(plat, cx + 0.2, a[3], a[2] + 0.8, a[5] - 0.8))
                threat = "spikes"
            elif roll < p_grunt + p_sentry + p_spikes + p_laser and dpt >= 2.5:
                period = rng.uniform(2.6, 3.4)
                level.hazards.append(LaserGate(plat, cz, period, period * (0.4 + 0.15 * d),
                                               rng.uniform(0, period)))
                threat = "laser"

        # wisps hover over the gap before this platform
        if number >= 3 and not safe and rng.random() < 0.10 + 0.15 * d:
            wz = a[2] - gap / 2.0
            level.enemies.append(Wisp((cx, max(top, prev.top) + 2.5, wz), d))

        # coins: a row on the platform, sometimes an arc through the gap
        if threat is None and rng.random() < 0.55:
            n = rng.randint(1, 3)
            for k in range(n):
                z = cz + (k - (n - 1) / 2.0) * 1.2
                level.coins.append(Coin((cx, top + 1.0, z)))
        if rng.random() < 0.35 and plat.kind != "moving":
            mid_top = max(top, prev.top)
            level.coins.append(Coin(((cx + prev.center[0]) / 2, mid_top + 1.6, a[2] - gap / 2.0),
                                    value=25))


def _add_decor(level, rng):
    """Non-solid scenery far from the path to give a sense of place and scale."""
    b = level.biome
    z0, z1 = level.start_z - 20, level.end_z + 20
    z = z0
    while z < z1:
        for side in (-1, 1):
            if rng.random() < 0.7:
                # pillars rise out of the hazard floor, well away from the path
                x = side * rng.uniform(28, 55)
                top = rng.uniform(-6.0, 12.0)
                h = top - level.floor_y
                w = rng.uniform(2, 6)
                level.decor.append(((x, level.floor_y + h / 2, z + rng.uniform(-4, 4)), (w, h, w),
                                    shade(b.decor, rng.uniform(0.6, 0.85)), 0.0))
        z += rng.uniform(8, 14)
