"""Procedural levels.

A level is a chain of platforms, built from "beats" (stepping stones, an arena,
a trap corridor, a moving platform, ...). Every gap is sized from the player's
real jump physics, and `validate` re-checks the finished chain, so there is
always a way from start to exit. The same seed always gives the same level.
"""
import itertools
import math
import random

from pygame import Vector3

from game.biomes import biome_for
from game.enemies import Charger, Crawler, Flyer, Hopper, Turret
from game.hazards import Crusher, FlameJet, LaserArm, Saw, Spikes
from game.items import Checkpoint, Chest, Coin, Heart, Portal
from game.platforms import (Barrier, BlinkPlatform, BouncePad, CrumblingPlatform,
                            MovingPlatform, Platform)
from game.player import AIR_JUMP, GRAVITY, SPEED, reach

SAFETY = 0.82            # no gap needs more than this share of a full double jump
MAX_WAIT = 6.0           # longest wait for a moving platform, in seconds
CHECKPOINT_EVERY = 6
FORWARD, RIGHT, LEFT = (0, -1), (1, 0), (-1, 0)

# name: (weight, first level it appears in)
BEATS = {"stones": (3, 1), "arena": (3, 1), "corridor": (2.5, 1), "moving": (2, 1), "bounce": (1, 1),
         "crumble": (1.5, 2), "gate": (1, 2), "beam": (1, 2), "blink": (1.5, 3)}
HAZARDS = {"spikes": (2, 1), "timed": (2, 2), "flame": (1.5, 2), "saw": (1.5, 3), "laser": (1.5, 3), "crusher": (1.5, 4)}
ENEMIES = {"crawler": (3, 1), "hopper": (2.5, 2), "turret": (1.2, 3), "charger": (1.5, 4)}


def difficulty(level):
    """0 on the first level, approaching 1 around level 15."""
    return 1 - math.exp(-(level - 1) / 5)


def bounce_reach(dy):
    apex = BouncePad.SPEED ** 2 / (2 * GRAVITY)
    disc = AIR_JUMP ** 2 + 2 * GRAVITY * (apex - dy)
    return SPEED * (BouncePad.SPEED + AIR_JUMP + math.sqrt(disc)) / GRAVITY if disc > 0 else 0.0


class Level:
    """Everything in one level. `path` holds the platforms in the order to cross them."""

    def __init__(self, number, seed):
        self.number, self.seed = number, seed
        self.biome = biome_for(number)
        self.path, self.perches, self.barriers = [], [], []
        self.enemies, self.hazards, self.items, self.chests, self.projectiles = [], [], [], [], []
        self.decor = []            # (kind, position, size, variation)
        self.spawn, self.spawn_yaw = Vector3(), 0.0
        self.par_time = 0.0

    def solids(self):
        return itertools.chain(self.path, self.perches, self.barriers)

    def interactables(self):
        """(object, position) for everything a click can use."""
        for b in self.barriers:
            if not b.open:
                yield b, b.switch
        for c in self.chests:
            if not c.open:
                yield c, c.pos

    def kill_height(self, index):
        """Falling below this near path[index] counts as falling off."""
        near = self.path[max(0, index - 2):index + 4]
        return min(p.rest.y - abs(p.amplitude.y) for p in near) - 11

    @property
    def sea_y(self):
        return min(p.rest.y for p in self.path) - 26

    def update(self, dt, world):
        for s in self.path:
            s.update(dt, world)

    def update_actors(self, dt, world):
        # Lists are copied because chests and turrets add to them.
        for group in (self.hazards, self.enemies, self.items, self.projectiles):
            for thing in list(group):
                thing.update(dt, world)
        self.enemies = [e for e in self.enemies if e.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]
        self.items = [i for i in self.items if getattr(i, "alive", True)]


def generate(number, seed):
    for attempt in itertools.count():
        rng = random.Random(f"{seed}:{number}:{attempt}")
        level = _Builder(number, seed, rng).build()
        if not validate(level):
            level.attempts = attempt + 1
            return level


# -- checking ------------------------------------------------------------------

def _swept(p, margin=0.0):
    """Horizontal rectangle covering a platform's whole movement: x0, x1, z0, z1."""
    ax, az = p.size.x / 2 + abs(p.amplitude.x) + margin, p.size.z / 2 + abs(p.amplitude.z) + margin
    return p.rest.x - ax, p.rest.x + ax, p.rest.z - az, p.rest.z + az


def _gap(a, b):
    """Horizontal distance between two rectangles."""
    dx = max(a[0] - b[1], b[0] - a[1], 0)
    dz = max(a[2] - b[3], b[2] - a[3], 0)
    return math.hypot(dx, dz)


def link(a, b):
    """(distance, height, reach) of the jump from a to b at the best moment to go."""
    up = (b.rest.y - abs(b.amplitude.y) + b.size.y / 2) - (a.rest.y + abs(a.amplitude.y) + a.size.y / 2)
    limit = bounce_reach(up) if a.kind == "bounce" else reach(up)
    return _gap(_swept(a), _swept(b)), up, limit


def longest_wait(a, b):
    """Seconds one may have to wait for a comfortable jump when a or b moves."""
    step, waited, worst = .1, 0.0, 0.0
    for i in range(300):
        pa, pb = (p.at(p.time + i * step) if p.kind == "moving" else p.pos for p in (a, b))
        dx = max(abs(pa.x - pb.x) - (a.size.x + b.size.x) / 2, 0)
        dz = max(abs(pa.z - pb.z) - (a.size.z + b.size.z) / 2, 0)
        up = pb.y + b.size.y / 2 - pa.y - a.size.y / 2
        waited = 0.0 if math.hypot(dx, dz) <= reach(up) * .7 else waited + step
        worst = max(worst, waited)
    return worst


def validate(level):
    """Returns a list of problems; an empty list means the level can be finished."""
    problems = []
    path = level.path
    for i, (a, b) in enumerate(zip(path, path[1:])):
        distance, up, limit = link(a, b)
        if distance > limit * SAFETY:
            problems.append(f"gap {i} too wide: {distance:.1f} of {limit:.1f}")
        if "moving" in (a.kind, b.kind) and longest_wait(a, b) > MAX_WAIT:
            problems.append(f"platforms {i} and {i + 1} rarely line up")
        if distance < 0.8:
            problems.append(f"platforms {i} and {i + 1} touch")
    rects = [_swept(p) for p in path + level.perches]
    for i, a in enumerate(rects):
        for b in rects[i + 2:]:
            if _gap(a, b) < 1.5:
                problems.append(f"platform {i} is crowded")
    return problems


# -- building --------------------------------------------------------------------

class _Builder:
    def __init__(self, number, seed, rng):
        self.level = Level(number, seed)
        self.number, self.rng = number, rng
        self.diff = difficulty(number)
        self.biome = self.level.biome
        self.heading = FORWARD
        self.since_turn = 0
        self.flown = 0

    # helpers ---------------------------------------------------------------
    def pick(self, table, bonus):
        names = [n for n, (_, first) in table.items() if first <= self.number]
        return self.rng.choices(names, [table[n][0] + bonus.get(n, 0) for n in names])[0]

    def lerp(self, easy, hard):
        return easy + (hard - easy) * self.diff

    def place(self, length, width, cls=Platform, dy=None, effort=None, side=None, amplitude=None, thickness=1.0, **kw):
        """Add the next platform of the path, one feasible jump further on."""
        rng, prev = self.rng, self.level.path[-1]
        h = Vector3(self.heading[0], 0, self.heading[1])
        r = Vector3(-self.heading[1], 0, self.heading[0])
        amplitude = amplitude or Vector3()
        if dy is None:
            dy = rng.uniform(-1.8, self.lerp(.8, 2.0))
        if effort is None:
            effort = rng.uniform(self.lerp(.36, .52), self.lerp(.50, .72))
        limit = bounce_reach(dy) if prev.kind == "bounce" else reach(dy)
        if side is None:
            side = rng.uniform(-1, 1) * self.lerp(1.5, 4)
        lateral = max(0, abs(side) - prev.half(r) - width / 2)
        gap = math.sqrt(max((limit * effort) ** 2 - lateral ** 2, 4.0))

        def travel(p, axis):
            return abs(p.amplitude.dot(axis))
        ahead = (prev.half(h) + travel(prev, h)) + gap + length / 2 + abs(amplitude.dot(h))
        center = prev.rest + h * ahead + r * side
        top = prev.rest.y + prev.size.y / 2 + abs(prev.amplitude.y) + dy + abs(amplitude.y)
        center.y = top - thickness / 2
        size = h * length + r * width
        size = Vector3(abs(size.x), thickness, abs(size.z))
        if cls is MovingPlatform:
            p = cls(center, size, self.heading, amplitude, **kw)
        else:
            p = cls(center, size, self.heading, **kw)
        if cls is Platform and not kw and length < 7 and rng.random() < self.biome.slippery:
            p.slippery = True
        self.coin_arc(prev, p)
        self.level.path.append(p)
        self.since_turn += 1
        return p

    def coin_arc(self, a, b):
        """Coins over a gap show the way."""
        if a.amplitude.length() or b.amplitude.length() or a.kind == "bounce" or self.rng.random() > .5:
            return
        ra, rb = _swept(a), _swept(b)
        start = Vector3(max(ra[0], min(ra[1], b.pos.x)), a.top, max(ra[2], min(ra[3], b.pos.z)))
        end = Vector3(max(rb[0], min(rb[1], a.pos.x)), b.top, max(rb[2], min(rb[3], a.pos.z)))
        for k in (.25, .5, .75):
            p = start.lerp(end, k)
            p.y += 1 + 4 * k * (1 - k) * 1.5
            self.level.items.append(Coin(p))

    def coin_line(self, p, count, side=0.0):
        for i in range(count):
            along = (i - (count - 1) / 2) * 1.6
            self.level.items.append(Coin(p.local(along, side, .9)))

    def maybe_turn(self):
        if self.since_turn < 3 or self.rng.random() > .45:
            return
        self.heading = self.rng.choice((LEFT, RIGHT)) if self.heading == FORWARD else FORWARD
        self.since_turn = 0

    # the level ---------------------------------------------------------------
    def build(self):
        level, rng = self.level, self.rng
        start = Platform((0, -.5, 0), (7, 1, 7))
        start.role = "start"
        level.path.append(start)
        level.spawn = start.local(-2, 0)

        target = min(11 + 2 * self.number, 38)
        last, since_checkpoint = None, 0
        while len(level.path) < target:
            before = len(level.path)
            self.maybe_turn()
            if since_checkpoint >= CHECKPOINT_EVERY:
                self.checkpoint()
                since_checkpoint = 0
                continue
            beat = self.pick(BEATS, self.biome.beats)
            if beat == last:
                continue
            last = beat
            getattr(self, "beat_" + beat)()
            since_checkpoint += len(level.path) - before

        self.maybe_turn()
        end = self.place(8, 8, side=0, slippery=False)
        end.role = "exit"
        level.items.append(Portal(end))

        self.add_flyers()
        self.add_perches()
        self.add_decor()
        run = sum((b.rest - a.rest).length() for a, b in zip(level.path, level.path[1:]))
        level.par_time = round(run / SPEED * 2.4 + 10)
        return level

    def checkpoint(self):
        p = self.place(5, 5, side=0, dy=self.rng.uniform(-1, .6), slippery=False)
        p.role = "checkpoint"
        self.level.items.append(Checkpoint(p))

    # beats -------------------------------------------------------------------
    def beat_stones(self):
        for _ in range(self.rng.randint(2, 4)):
            size = self.rng.uniform(self.lerp(3.2, 2.0), self.lerp(4.2, 2.8))
            p = self.place(size, size)
            if self.rng.random() < .4:
                self.coin_line(p, 1)

    def beat_arena(self):
        rng = self.rng
        length, width = rng.uniform(9, 12), rng.uniform(8, 11)
        p = self.place(length, width, slippery=False)
        p.busy = True
        count = 1 + int(rng.random() + self.diff * 2.6)
        for i in range(count):
            self.enemy(p, p.local(rng.uniform(-.1, .4) * length, rng.uniform(-.4, .4) * width))
        if rng.random() < .55:
            corner = rng.choice((-1, 1))
            pos = p.local(length / 2 - 1.2, corner * (width / 2 - 1.2))
            self.level.chests.append(Chest(pos, math.atan2(-p.heading.x, p.heading.z)))
        self.coin_line(p, 4, rng.uniform(-2, 2))

    def enemy(self, p, pos):
        kind = self.pick(ENEMIES, {})
        e = {"crawler": lambda: Crawler(p, pos, self.lerp(1.8, 3.6)),
             "hopper": lambda: Hopper(p, pos, self.lerp(3.6, 5.6)),
             "charger": lambda: Charger(p, pos, self.lerp(9, 13)),
             "turret": lambda: Turret(p, pos, self.lerp(2.8, 1.7), self.lerp(8, 12))}[kind]()
        self.level.enemies.append(e)

    def beat_corridor(self):
        rng = self.rng
        kind = self.pick(HAZARDS, self.biome.hazards)
        if kind == "laser":
            size = rng.uniform(8, 10)
            p = self.place(size, size, slippery=False)
            arms = 1 if self.diff < .55 else 2
            speed = self.lerp(1.2, 1.9) * rng.choice((-1, 1))
            for i in range(arms):
                self.level.hazards.append(LaserArm(p, 0, size / 2 - .2, speed, i / arms))
        else:
            count = rng.randint(1, 2) + int(self.diff * 1.7)
            spacing = 4.4
            p = self.place(spacing * count + 2.6, rng.uniform(3.8, 4.8), slippery=False)
            speed = self.lerp(1.4, 2.4)
            for i in range(count):
                along = (i - (count - 1) / 2) * spacing + .4
                phase = i * .37
                if kind == "flame":
                    for k in (-1, 1):
                        self.level.hazards.append(FlameJet(p, along, k * p.width / 4, phase + (k > 0) * .5))
                else:
                    self.level.hazards.append({
                        "spikes": lambda: Spikes(p, along),
                        "timed": lambda: Spikes(p, along, True, phase),
                        "saw": lambda: Saw(p, along, speed, phase),
                        "crusher": lambda: Crusher(p, along, phase)}[kind]())
                if rng.random() < .7:
                    self.level.items.append(Coin(p.local(along, 0, 1.9 if kind == "spikes" else 1.0)))
        p.busy = True

    def beat_moving(self):
        rng = self.rng
        for _ in range(rng.randint(1, 1 + int(self.diff * 2.5))):
            size = rng.uniform(self.lerp(3.6, 2.6), self.lerp(4.0, 3.2))
            h = Vector3(self.heading[0], 0, self.heading[1])
            r = Vector3(-self.heading[1], 0, self.heading[0])
            mode = rng.choice(("along", "along", "side", "up"))
            amount = rng.uniform(2.0, 3.6) if mode != "up" else rng.uniform(1.2, 2.4)
            amplitude = {"along": h, "side": r, "up": Vector3(0, 1, 0)}[mode] * amount
            peak = self.lerp(2.0, 3.6)
            self.place(size, size, MovingPlatform, dy=rng.uniform(-.8, .5), side=0, effort=self.lerp(.33, .5),
                       amplitude=amplitude, thickness=.6, period=math.tau * amount / peak, phase=rng.random())
        self.landing()

    def landing(self):
        """A calm platform after something that needs timing."""
        size = self.lerp(4.4, 3.2)
        p = self.place(size, size, dy=self.rng.uniform(-1, .5), side=0, effort=self.lerp(.35, .52), slippery=False)
        if self.rng.random() < .5:
            self.coin_line(p, 2)

    def beat_crumble(self):
        for _ in range(self.rng.randint(2, 3 + int(self.diff * 2))):
            size = self.rng.uniform(self.lerp(3, 2.2), 3.2)
            self.place(size, size, CrumblingPlatform, dy=self.rng.uniform(-1.2, .8), thickness=.6,
                       effort=self.lerp(.36, .55), side=self.rng.uniform(-1.5, 1.5))
        self.landing()

    def beat_blink(self):
        for i in range(self.rng.randint(2, 3 + int(self.diff * 2))):
            size = self.lerp(3.4, 2.6)
            self.place(size, size, BlinkPlatform, dy=self.rng.uniform(-.8, .6), thickness=.6,
                       effort=self.lerp(.36, .52), side=self.rng.uniform(-1, 1), phase=(-BlinkPlatform.LAG * i) % 1)
        self.landing()

    def beat_bounce(self):
        pad = self.place(2.8, 2.8, BouncePad, dy=self.rng.uniform(-1, 0), side=0, effort=.4, thickness=.7)
        for i in range(3):
            self.level.items.append(Coin(pad.local(0, 0, 2 + i * 1.3)))
        size = self.lerp(5, 3.6)
        self.place(size, size, dy=self.rng.uniform(3.8, 4.8), side=0, effort=.32, slippery=False)

    def beat_beam(self):
        p = self.place(self.rng.uniform(8, 13), self.lerp(1.5, .9), side=0, dy=self.rng.uniform(-1, .5), slippery=False)
        self.coin_line(p, 4)

    def beat_gate(self):
        p = self.place(10, 5.5, slippery=False)
        p.busy = True
        side = self.rng.choice((-1, 1))
        self.level.barriers.append(Barrier(p, 3.2, p.local(1.2, side * 1.9, 1.25)))
        if self.number > 2 and self.rng.random() < .3 + self.diff * .5:
            self.level.enemies.append(Crawler(p, p.local(0, 0), self.lerp(1.8, 3)))

    # dressing ------------------------------------------------------------------
    def add_flyers(self):
        if self.number < 3:
            return
        gaps = list(zip(self.level.path[2:], self.level.path[3:]))
        for a, b in self.rng.sample(gaps, min(len(gaps), 1 + int(self.diff * 4))):
            mid = (a.rest + b.rest) / 2 + a.side * self.rng.choice((-3, 3)) + Vector3(0, 3.5, 0)
            self.level.enemies.append(Flyer(a, mid, self.lerp(6, 9)))

    def add_perches(self):
        """Turrets on their own pillars beside the path."""
        if self.number < 3:
            return
        hosts = [p for p in self.level.path[3:-1] if p.role == "path"]
        for p in self.rng.sample(hosts, min(len(hosts), 1 + int(self.diff * 3))):
            offset = p.side * self.rng.choice((-1, 1)) * (p.half(p.side) + self.rng.uniform(6, 9))
            perch = Platform(p.rest + offset + Vector3(0, self.rng.uniform(.5, 2.5), 0), (2, 1, 2))
            perch.role = "perch"
            if all(_gap(_swept(perch), _swept(o)) > 2.5 for o in self.level.path + self.level.perches):
                self.level.perches.append(perch)
                self.level.enemies.append(Turret(perch, perch.local(0, 0), self.lerp(3, 2), self.lerp(8, 12)))
        for p in self.level.path:       # an extra heart here and there, on quiet platforms
            if p.host and not p.busy and p.role == "path" and self.rng.random() < .06:
                self.level.items.append(Heart(p.local(0, 0, 1)))

    def add_decor(self):
        """Scenery without collision, kept clear of the path."""
        rng = self.rng
        rects = [_swept(p) for p in self.level.path + self.level.perches]
        for p in self.level.path:
            for _ in range(2):
                size = rng.uniform(3, 9)
                pos = p.rest + p.side * rng.choice((-1, 1)) * rng.uniform(12, 38) + p.heading * rng.uniform(-6, 6)
                pos.y += rng.uniform(-13, 1)
                area = (pos.x - size, pos.x + size, pos.z - size, pos.z + size)
                if all(_gap(area, r) > 3 for r in rects):
                    self.level.decor.append((self.biome.decor, pos, size, rng.random()))
