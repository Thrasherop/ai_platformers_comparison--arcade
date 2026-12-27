"""Procedural level generation: a sprawling 3D cloud of platforms.

Every level is a cloud of floating platforms. The exit portal sits on the
highest point of the main route, high above the start, so the job is to climb
up to it through the cloud.

How a level is built:
  1. The main route: starting from the spawn pad, platforms are placed one
     after another, wandering in any horizontal direction and gaining height
     as they go. When the route drifts too far from the centre it turns back,
     so it winds and spirals around and up the cloud instead of running in a
     straight line. Every step is placed inside the player's proven jump
     envelope (JUMP_LIMITS below, measured with the real physics), so the
     exit can always be reached.
  2. Branches: side routes split off the main route, going up, down or
     sideways. They lead to bonus gems, alternate routes and shortcuts, and
     they make the cloud a real 3D space rather than a single path.
  3. Spacing rules keep enough headroom between stacked platforms, so you
     never get stuck under a ceiling and bounce pads always have open sky.
  4. Enemies, hazards, coins and checkpoint flags are added along the way.

tests/test_levels.py checks every generated level by searching the platform
graph with the real player physics until it reaches the exit.

Difficulty grows with the level number: a higher goal, a wider cloud, longer
gaps, steeper climbs, smaller platforms, and more moving, crumbling and
bounce platforms, hazards and enemies.
"""
import math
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
    fog_start: float = 45.0
    fog_end: float = 150.0


BIOMES = [
    Biome("Verdant Meadows", (0.55, 0.78, 0.98), (0.40, 0.70, 0.32), (0.55, 0.42, 0.28),
          (0.15, 0.40, 0.75), 0.25, "water", (0.30, 0.55, 0.30)),
    Biome("Scorched Dunes", (0.96, 0.80, 0.56), (0.88, 0.74, 0.47), (0.75, 0.55, 0.35),
          (0.62, 0.46, 0.25), 0.15, "quicksand", (0.80, 0.60, 0.40), ambient=0.5,
          light_dir=(0.3, -1.0, 0.5)),
    Biome("Frozen Peaks", (0.80, 0.88, 0.96), (0.88, 0.94, 1.00), (0.62, 0.78, 0.92),
          (0.30, 0.50, 0.72), 0.3, "freezing water", (0.75, 0.85, 0.95), friction=0.18,
          fog_start=35.0, fog_end=125.0),
    Biome("Molten Core", (0.28, 0.09, 0.06), (0.32, 0.29, 0.31), (0.45, 0.25, 0.20),
          (1.00, 0.42, 0.05), 0.9, "lava", (0.25, 0.12, 0.10), ambient=0.4,
          light_dir=(0.2, -1.0, -0.3), fog_start=35.0, fog_end=130.0),
    Biome("Void Sanctum", (0.06, 0.04, 0.12), (0.45, 0.40, 0.68), (0.30, 0.55, 0.62),
          (0.25, 0.05, 0.40), 0.6, "the void", (0.35, 0.20, 0.55), ambient=0.38,
          fog_start=40.0, fog_end=140.0),
]

# Largest horizontal edge-to-edge gap the generator will use for a given rise
# (dh = target top - source top). Measured physical limits with run + double
# jump are much higher (dh 0.5: 7.8 m, 1.2: 7.4, 2.0: 6.8, 2.4: 6.4, 2.8: 5.6),
# which leaves room for human error.
JUMP_LIMITS = ((0.5, 5.5), (1.2, 5.0), (2.0, 4.2), (2.4, 3.4))
MAX_CLIMB = 2.4
# Bounce pads: next platform 3.5-5.5 m higher, up to 4 m away (physical: 8.8 m at +5).
BOUNCE_RISE = (3.5, 5.5)
BOUNCE_MAX_GAP = 4.0
HEADROOM = 3.6          # vertical space required between stacked platforms
BOUNCE_HEADROOM = 9.0   # open sky above bounce pads


def gap_limit(dh):
    for max_dh, gap in JUMP_LIMITS:
        if dh <= max_dh:
            return gap
    return 0.0


def _boxes_overlap(a, b):
    return a[0] < b[3] and a[3] > b[0] and a[1] < b[4] and a[4] > b[1] and a[2] < b[5] and a[5] > b[2]


def jump_corridor(src, dst):
    """Air space the player flies through when jumping from src to dst.
    Nothing else may be placed inside it, so jumps are never blocked."""
    sa, da = src.swept_aabb(), dst.swept_aabb()
    dcx, dcz = (da[0] + da[3]) / 2, (da[2] + da[5]) / 2
    tx, tz = max(sa[0], min(sa[3], dcx)), max(sa[2], min(sa[5], dcz))      # take-off
    lx, lz = max(da[0], min(da[3], tx)), max(da[2], min(da[5], tz))        # landing
    m = 1.0
    lo_y = min(src.min_top, dst.min_top) - 0.3
    hi_y = max(src.max_top, dst.max_top) + 5.4
    return (min(tx, lx) - m, lo_y, min(tz, lz) - m, max(tx, lx) + m, hi_y, max(tz, lz) + m)


def rect_gap(a, b):
    """Horizontal edge-to-edge distance between two AABB footprints."""
    dx = max(0.0, a[0] - b[3], b[0] - a[3])
    dz = max(0.0, a[2] - b[5], b[2] - a[5])
    return math.hypot(dx, dz)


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
    route: list = field(default_factory=list)       # main route, start .. exit
    hazards: list = field(default_factory=list)
    enemies: list = field(default_factory=list)
    coins: list = field(default_factory=list)
    decor: list = field(default_factory=list)       # (center, size, color, emissive)
    spawn: tuple = (0.0, 0.0, 0.0)
    spawn_yaw: float = 0.0
    exit_platform: Platform = None
    exit_trigger: tuple = (0, 0, 0, 0, 0, 0)
    exit_center: tuple = (0.0, 0.0, 0.0)
    exit_yaw: float = 0.0
    goal_height: float = 10.0
    radius: float = 20.0
    death_y: float = -10.0
    floor_y: float = -9.0
    par_time: float = 60.0

    def static_platforms(self):
        return [p for p in self.platforms if p.is_static]

    def dynamic_platforms(self):
        return [p for p in self.platforms if not p.is_static]

    def checkpoints(self):
        return [p for p in self.platforms if p.checkpoint]


def biome_for_level(number):
    return BIOMES[((number - 1) // 2) % len(BIOMES)]


def _weighted(rng, weights):
    total = sum(weights.values())
    r = rng.uniform(0, total)
    for k, w in weights.items():
        r -= w
        if r <= 0:
            return k
    return next(iter(weights))


def _choose_kind(rng, number, d):
    weights = {"static": 1.0}
    if number >= 2:
        weights["moving"] = 0.12 + 0.25 * d
        weights["crumble"] = 0.10 + 0.20 * d
        weights["bounce"] = 0.12
    if number >= 3:
        weights["vertical"] = 0.12 + 0.15 * d
    return _weighted(rng, weights)


class _Builder:
    def __init__(self, level, rng, number, d):
        self.level = level
        self.rng = rng
        self.number = number
        self.d = d
        self.gscale = 0.6 + 0.4 * d
        self.climb_max = min(MAX_CLIMB, 1.3 + 1.1 * d)
        self.size_min = 4.0 - 1.5 * d
        self.size_max = 6.0 - 2.0 * d
        self.corridors = []     # (src, dst, box) for every placed jump

    # -------------------------------------------------------------- spacing
    def corridors_clear(self, src, plat):
        """New platform must stay out of existing jump paths, and the new
        jump's path must be empty."""
        a = plat.swept_aabb()
        for s_, d_, box in self.corridors:
            if plat is not s_ and plat is not d_ and _boxes_overlap(a, box):
                return False
        box = jump_corridor(src, plat)
        for other in self.level.platforms:
            if other is not src and _boxes_overlap(other.swept_aabb(), box):
                return False
        return True

    def clear_of_others(self, plat, ignore=()):
        a = plat.swept_aabb()
        m = 0.5
        for other in self.level.platforms:
            if other in ignore:
                continue
            b = other.swept_aabb()
            if a[0] - m < b[3] and a[3] + m > b[0] and a[2] - m < b[5] and a[5] + m > b[2]:
                # footprints overlap: need headroom between them
                if a[1] >= b[4]:
                    need = BOUNCE_HEADROOM if other.kind == "bounce" else HEADROOM
                    if a[1] < b[4] + need:
                        return False
                elif b[1] >= a[4]:
                    need = BOUNCE_HEADROOM if plat.kind == "bounce" else HEADROOM
                    if b[1] < a[4] + need:
                        return False
                else:
                    return False
        return True

    # ----------------------------------------------------------------- step
    def step(self, src, heading, kind, mode, size=None, attempts=60):
        """Place a platform reachable from src. Returns the platform or None."""
        rng = self.rng
        src_top = src.max_top
        src_box = make_aabb(src.base, src.size)
        for attempt in range(attempts):
            h = heading + rng.gauss(0.0, 0.3 + attempt * 0.06)
            if mode == "bounce_up":
                dh = rng.uniform(*BOUNCE_RISE)
                gap = rng.uniform(1.0, BOUNCE_MAX_GAP - 0.5)
            elif mode == "climb":
                dh = rng.uniform(0.8, self.climb_max)
                gap = rng.uniform(1.0, max(1.3, gap_limit(dh) * self.gscale))
            elif mode == "drop":
                dh = rng.uniform(-3.5, -1.0)
                gap = rng.uniform(1.5, max(2.0, gap_limit(dh) * self.gscale))
            else:  # flat
                dh = rng.uniform(-0.8, 0.5)
                gap = rng.uniform(1.6, max(2.0, gap_limit(dh) * self.gscale))

            if size is not None:
                w, dpt = size
            else:
                w = rng.uniform(self.size_min, self.size_max)
                dpt = rng.uniform(self.size_min, self.size_max)
            thickness = 1.0
            amplitude, speed, axis = 0.0, 1.0, 0
            if kind in ("crumble", "bounce"):
                thickness = 0.6
                w, dpt = max(w, 3.0), max(dpt, 3.0)
            dirx, dirz = math.sin(h), math.cos(h)
            if kind == "moving":
                amplitude = rng.uniform(1.5, 2.2 + 0.8 * self.d)
                speed = rng.uniform(0.7, 1.1 + 0.6 * self.d)
                axis = 0 if abs(dirz) >= abs(dirx) else 2   # slide across the direction of travel
            arrive_top = src_top + dh
            base_top = arrive_top
            if kind == "vertical":
                amplitude = rng.uniform(1.5, 2.5)
                speed = rng.uniform(0.7, 1.1)
                base_top = arrive_top + amplitude           # you board it at its lowest point

            sup_src = src.size[0] / 2 * abs(dirx) + src.size[2] / 2 * abs(dirz)
            sup_dst = w / 2 * abs(dirx) + dpt / 2 * abs(dirz)
            dist = sup_src + gap + sup_dst
            center = (src.base[0] + dirx * dist, base_top - thickness / 2, src.base[2] + dirz * dist)
            plat = Platform(kind, center, (w, thickness, dpt), (1, 1, 1), amplitude=amplitude,
                            speed=speed, phase=rng.uniform(0, 6.28), axis=axis)

            g_act = rect_gap(src_box, make_aabb(plat.base, plat.size))
            if g_act < 0.8 or rect_gap(src.swept_aabb(), plat.swept_aabb()) < 0.5:
                continue
            if mode == "bounce_up":
                if g_act > BOUNCE_MAX_GAP:
                    continue
            elif g_act > gap_limit(plat.min_top - src_top):
                continue
            if not self.clear_of_others(plat) or not self.corridors_clear(src, plat):
                continue
            plat.src = src
            return plat
        return None

    def color_for(self, plat, idx):
        b = self.level.biome
        if plat.kind in KIND_TINT:
            color = shade(KIND_TINT[plat.kind], 0.75) if plat.kind != "crumble" else KIND_TINT[plat.kind]
            return tuple(0.5 * a + 0.5 * c for a, c in zip(color, b.platform))
        if plat.kind == "exit":
            return shade(b.platform_alt, 1.1)
        return b.platform if idx % 2 == 0 else shade(b.platform, 0.86)

    def add(self, plat):
        plat.color = self.color_for(plat, len(self.level.platforms))
        src = getattr(plat, "src", None)
        if src is not None:
            self.corridors.append((src, plat, jump_corridor(src, plat)))
        self.level.platforms.append(plat)
        return plat


def _heading_to(a, b):
    return math.atan2(b.base[0] - a.base[0], b.base[2] - a.base[2])


class GenerationStuck(RuntimeError):
    pass


def generate_level(number, seed):
    """Deterministic for a given (number, seed). In the rare case the layout
    paints itself into a corner, retry with a derived seed."""
    for attempt in range(20):
        try:
            return _generate(number, seed, random.Random(seed * 31 + attempt if attempt else seed))
        except GenerationStuck:
            continue
    raise RuntimeError("level generation failed (level %d seed %d)" % (number, seed))


def _generate(number, seed, rng):
    biome = biome_for_level(number)
    d = min(1.0, (number - 1) / 10.0)
    level = Level(number=number, seed=seed, biome=biome, difficulty=d)
    level.goal_height = min(14.0 + 4.0 * (number - 1), 56.0)
    level.radius = min(12.0 + 1.5 * number, 30.0)
    bld = _Builder(level, rng, number, d)

    start = bld.add(Platform("start", (0.0, -0.5, 0.0), (8.0, 1.0, 8.0), (1, 1, 1)))
    start.color = shade(biome.platform_alt, 1.1)
    level.route = [start]

    # ---------------------------------------------------------- main route
    heading = rng.uniform(0, 2 * math.pi)
    since_checkpoint = 0
    while level.route[-1].max_top < level.goal_height:
        src = level.route[-1]
        r = math.hypot(src.base[0], src.base[2])
        if r > level.radius:
            heading = math.atan2(-src.base[0], -src.base[2]) + rng.uniform(-0.9, 0.9)
        else:
            heading += rng.uniform(-0.9, 0.9)
        if src.kind == "bounce":
            kind, mode = "static", "bounce_up"
        else:
            kind = _choose_kind(rng, number, d) if len(level.route) > 2 else "static"
            mode = "climb" if rng.random() < 0.7 else "flat"
            if kind in ("bounce", "vertical"):
                mode = "flat"
        plat = bld.step(src, heading, kind, mode)
        if plat is None:
            # could not fit: fall back to a plain platform, any direction
            for _ in range(40):
                plat = bld.step(src, rng.uniform(0, 2 * math.pi), "static",
                                "bounce_up" if src.kind == "bounce" else "climb")
                if plat:
                    break
        if plat is None:
            raise GenerationStuck()
        bld.add(plat)
        level.route.append(plat)
        heading = _heading_to(src, plat)
        since_checkpoint += 1
        if since_checkpoint >= 7 and plat.kind == "static" and min(plat.size[0], plat.size[2]) >= 2.5:
            plat.checkpoint = True
            since_checkpoint = 0
        if len(level.route) > 200:
            raise GenerationStuck()

    # ---------------------------------------------------------- exit
    src = level.route[-1]
    exit_plat = None
    for i in range(80):
        mode = "bounce_up" if src.kind == "bounce" else ("flat" if i < 40 else "climb")
        exit_plat = bld.step(src, rng.uniform(0, 2 * math.pi), "exit", mode,
                             size=(7.0, 7.0) if i < 60 else (5.0, 5.0))
        if exit_plat:
            break
    if exit_plat is None:
        raise GenerationStuck()
    bld.add(exit_plat)
    level.route.append(exit_plat)
    level.exit_platform = exit_plat
    level.exit_yaw = _heading_to(src, exit_plat)
    ex, ez = exit_plat.base[0], exit_plat.base[2]
    level.exit_center = (ex, exit_plat.top, ez)
    level.exit_trigger = make_aabb((ex, exit_plat.top + 1.5, ez), (2.6, 3.0, 2.6))
    level.goal_height = exit_plat.top

    # ---------------------------------------------------------- branches
    branch_steps = []   # (platform, previous platform)
    n_branches = min(5 + number, 16)
    candidates = level.route[:-1]
    for _ in range(n_branches):
        src = rng.choice(candidates)
        if src.kind == "bounce":
            continue
        heading = rng.uniform(0, 2 * math.pi)
        last = None
        for k in range(rng.randint(1, 4)):
            kind = rng.choice(["static", "static", "static", "crumble", "moving"]) if number >= 2 else "static"
            mode = _weighted(rng, {"climb": 0.45, "flat": 0.35, "drop": 0.2})
            plat = bld.step(src, heading + rng.uniform(-0.7, 0.7), kind, mode, attempts=25)
            if plat is None:
                break
            bld.add(plat)
            branch_steps.append((plat, src))
            heading = _heading_to(src, plat)
            src = last = plat
        if last is not None:
            # a gem rewards exploring each branch
            level.coins.append(Coin((last.base[0], last.top + 1.2, last.base[2]), value=50))

    # ---------------------------------------------------------- spawn
    first = level.route[1]
    level.spawn_yaw = _heading_to(start, first)
    level.spawn = (-math.sin(level.spawn_yaw) * 2.0, 0.0, -math.cos(level.spawn_yaw) * 2.0)
    for i, p in enumerate(level.route):
        if p.checkpoint:
            p.respawn_yaw = _heading_to(p, level.route[i + 1])

    route_steps = list(zip(level.route[1:-1], level.route[:-2]))
    _populate(level, rng, route_steps, branch_steps, d, number)

    lowest = min(p.swept_aabb()[1] for p in level.platforms)
    level.floor_y = lowest - 8.0
    level.death_y = level.floor_y - 0.5
    _add_decor(level, rng)
    level.par_time = 20.0 + len(level.route) * 3.0
    return level


def _populate(level, rng, route_steps, branch_steps, d, number):
    """Hazards, enemies and coins. At most one threat per platform."""
    steps = [(p, prev, i, True) for i, (p, prev) in enumerate(route_steps)]
    steps += [(p, prev, 99, False) for p, prev in branch_steps]
    for plat, prev, idx, on_route in steps:
        a = plat.aabb()
        top = plat.top
        cx, cz = (a[0] + a[3]) / 2, (a[2] + a[5]) / 2
        w, dpt = plat.size[0], plat.size[2]
        safe = idx < 2
        threat = None
        if not safe and plat.kind == "static":
            roll = rng.random()
            p_grunt = 0.15 + 0.20 * d
            p_sentry = (0.08 + 0.12 * d) if number >= 2 else 0.0
            p_spikes = (0.12 + 0.13 * d) if number >= 2 else 0.0
            p_laser = (0.08 + 0.12 * d) if number >= 4 else 0.0
            if plat.checkpoint:
                roll = 1.0       # checkpoints are always safe to land on
            if roll < p_grunt and w >= 3.0:
                level.enemies.append(Grunt(plat, d))
                threat = "grunt"
            elif roll < p_grunt + p_sentry:
                sx = a[0] + 0.7 if rng.random() < 0.5 else a[3] - 0.7
                sz = a[2] + 0.7 if rng.random() < 0.5 else a[5] - 0.7
                level.enemies.append(Sentry(plat, sx, sz, d))
                threat = "sentry"
            elif roll < p_grunt + p_sentry + p_spikes and dpt >= 3.0 and w >= 3.0:
                if rng.random() < 0.5:
                    if rng.random() < 0.5:
                        level.hazards.append(Spikes(plat, a[0] + 0.2, cx - 0.3, a[2] + 0.2, a[5] - 0.2))
                    else:
                        level.hazards.append(Spikes(plat, cx + 0.3, a[3] - 0.2, a[2] + 0.2, a[5] - 0.2))
                else:
                    if rng.random() < 0.5:
                        level.hazards.append(Spikes(plat, a[0] + 0.2, a[3] - 0.2, a[2] + 0.2, cz - 0.3))
                    else:
                        level.hazards.append(Spikes(plat, a[0] + 0.2, a[3] - 0.2, cz + 0.3, a[5] - 0.2))
                threat = "spikes"
            elif roll < p_grunt + p_sentry + p_spikes + p_laser and dpt >= 2.5:
                period = rng.uniform(2.6, 3.4)
                level.hazards.append(LaserGate(plat, cz, period, period * (0.4 + 0.15 * d),
                                               rng.uniform(0, period)))
                threat = "laser"

        # wisps patrol the air between platforms
        if number >= 3 and not safe and rng.random() < 0.08 + 0.12 * d:
            level.enemies.append(Wisp(((cx + prev.base[0]) / 2, max(top, prev.top) + 2.5,
                                       (cz + prev.base[2]) / 2), d))

        if on_route and threat is None and rng.random() < 0.5:
            n = rng.randint(1, 3)
            for k in range(n):
                level.coins.append(Coin((cx + (k - (n - 1) / 2.0) * 1.0, top + 1.0, cz)))
        if on_route and rng.random() < 0.3 and plat.kind not in ("moving", "vertical") \
                and prev.kind not in ("moving", "vertical"):
            level.coins.append(Coin(((cx + prev.base[0]) / 2, max(top, prev.top) + 1.6,
                                     (cz + prev.base[2]) / 2), value=25))


def _add_decor(level, rng):
    """Non-solid spires in a ring around the cloud: scenery and a height reference."""
    b = level.biome
    extent = max(max(abs(c) for c in (p.swept_aabb()[0], p.swept_aabb()[2],
                                         p.swept_aabb()[3], p.swept_aabb()[5]))
                 for p in level.platforms)
    ring = extent * 1.42 + 12.0     # safely outside every platform
    angle = 0.0
    while angle < 2 * math.pi:
        r = ring + rng.uniform(0, 25)
        x, z = math.sin(angle) * r, math.cos(angle) * r
        top = rng.uniform(-4.0, level.goal_height * 0.9 + 4.0)
        h = top - level.floor_y
        w = rng.uniform(2, 6)
        level.decor.append(((x, level.floor_y + h / 2, z), (w, h, w),
                            shade(b.decor, rng.uniform(0.6, 0.85)), 0.0))
        angle += rng.uniform(0.15, 0.35)
