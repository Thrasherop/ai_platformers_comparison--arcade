"""Procedural levels.

A level is a cloud of platforms that has to be climbed. Checkpoint hubs sit at
rising heights with the exit above them all, and between two hubs run several
separate routes, each with its own character. Treasure islands branch off to
the sides. Any jump that happens to be possible is allowed, so routes can be
mixed freely, and a fall may land on something further down.

Each new platform is only placed where it leaves the planned jumps clear. At the
end `validate` works out every possible jump and checks that the exit can be
reached from every platform, with more than one way up. The same seed always
gives the same level.
"""
import itertools
import math
import random

from pygame import Vector3

from game import jumps
from game.biomes import biome_for
from game.enemies import Charger, Crawler, Flyer, Hopper, Turret
from game.hazards import Crusher, FlameJet, LaserArm, Saw, Spikes
from game.items import Checkpoint, Chest, Coin, Heart, Portal
from game.jumps import blocks, flight, gap, high_top, low_top
from game.platforms import (Barrier, BlinkPlatform, BouncePad, CrumblingPlatform,
                            FanPlatform, MovingPlatform, Platform, zone)
from game.player import SPEED, reach

HEADROOM = 6.6           # vertical space between platforms that overlap seen from above
AXES = ((0, -1), (1, 0), (0, 1), (-1, 0))

# name: (weight, first level it appears in, climb it needs to have left)
BEATS = {"stones": (3, 1, 0), "arena": (1.5, 1, 0), "corridor": (1.5, 1, 0), "slider": (1.5, 1, 0),
         "elevator": (1.5, 1, 5), "bounce": (1.5, 1, 5), "fan": (1.2, 1, 8), "tower": (1.3, 1, 8),
         "crumble": (1.5, 2, 0), "gate": (.7, 2, 0), "beam": (1, 2, 0), "blink": (1.5, 3, 0)}
# Each route between two hubs gets one of these characters.
THEMES = {"skyward": {"fan": 4, "bounce": 4, "elevator": 1}, "spiral": {"tower": 6, "stones": 2},
          "machine": {"slider": 4, "elevator": 4, "blink": 3}, "guarded": {"arena": 4, "corridor": 4, "gate": 2},
          "fragile": {"crumble": 5, "beam": 3, "stones": 2}}
HAZARDS = {"spikes": (2, 1), "timed": (2, 2), "flame": (1.5, 2), "saw": (1.5, 3), "laser": (1.5, 3), "crusher": (1.5, 4)}
ENEMIES = {"crawler": (3, 1), "hopper": (2.5, 2), "turret": (.8, 3), "charger": (1.5, 4)}


def difficulty(level):
    """0 on the first level, approaching 1 around level 15."""
    return 1 - math.exp(-(level - 1) / 5)


class Level:
    """Everything in one level. platforms[0] is the start."""

    def __init__(self, number, seed):
        self.number, self.seed = number, seed
        self.biome = biome_for(number)
        self.platforms, self.perches, self.barriers = [], [], []
        self.enemies, self.hazards, self.items, self.chests, self.projectiles = [], [], [], [], []
        self.fans = []
        self.hubs = []             # start, checkpoints and exit, from low to high
        self.routes = []           # planned ways up, as (lower hub, upper hub, platforms between)
        self.edges = {}            # platform -> platforms that can be jumped to
        self.next_hop = {}         # platform -> next one on the shortest way to the exit
        self.decor = []            # (kind, position, size, variation)
        self.center = Vector3()
        self.radius = 0.0
        self.spawn, self.spawn_yaw = Vector3(), 0.0
        self.par_time = 0.0

    @property
    def exit(self):
        return self.hubs[-1]

    @property
    def climb(self):
        return self.exit.top - self.platforms[0].top

    def solids(self):
        return itertools.chain(self.platforms, self.perches, self.barriers)

    def interactables(self):
        """(object, position) for everything a click can use."""
        for b in self.barriers:
            if not b.open:
                yield b, b.switch
        for c in self.chests:
            if not c.open:
                yield c, c.pos

    def nothing_below(self, pos):
        """True once a falling player has no platform left to land on."""
        here = (pos.x, pos.x, pos.z, pos.z)
        return not any(high_top(p) > pos.y - 60 and low_top(p) < pos.y + 2.5 and gap(p.zone, here) < 16
                       for p in self.platforms)

    def clear_line(self, a, b):
        """Can something fly straight from a to b?"""
        line = (a.x, a.z, b.x, b.z, min(a.y, b.y), max(a.y, b.y))
        steps = max(2, int((b - a).length() / .6))
        for s in self.solids():
            if s.solid and blocks(zone(s), line):
                for i in range(1, steps):
                    p = a.lerp(b, i / steps)
                    if all(abs(p[k] - s.pos[k]) < s.size[k] / 2 for k in range(3)):
                        return False
        return True

    @property
    def sea_y(self):
        return min(low_top(p) for p in self.platforms) - 22

    def update(self, dt, world):
        for s in self.platforms:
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
        builder = _Builder(number, seed, random.Random(f"{seed}:{number}:{attempt}"))
        if not builder.build():
            continue
        level = builder.level
        level.edges = jumps.build_edges(level)
        if not validate(level):
            _finish(level)
            level.attempts = attempt + 1
            return level


def validate(level):
    """Returns a list of problems; an empty list means the level can always be finished."""
    problems = []
    start, end, everything = level.platforms[0], level.exit, set(level.platforms)
    for low, high, middle in level.routes:
        chain = [low, *middle, high]
        for a, b in zip(chain, chain[1:]):
            if b not in level.edges[a]:
                problems.append(f"a planned {a.kind} to {b.kind} jump is not possible")
    if max(high_top(p) for p in level.platforms) > end.top + 1:
        problems.append("the exit is not at the top")
    found = jumps.distances(level.edges, start)
    if len(found) < len(everything):
        problems.append(f"{len(everything) - len(found)} platforms cannot be reached")
    leads_out = jumps.distances(jumps.reverse(level.edges), end)
    if len(leads_out) < len(everything):
        problems.append(f"{len(everything) - len(leads_out)} platforms are dead ends")
    # Losing any one platform between the hubs must leave another way up.
    for p in level.platforms:
        if p not in level.hubs and end not in jumps.distances(level.edges, start, banned=p):
            problems.append(f"there is only one way past a {p.kind} platform")
    return problems


def _finish(level):
    back = jumps.reverse(level.edges)
    to_exit = jumps.distances(back, level.exit)
    for p in level.platforms:
        if p is not level.exit:
            level.next_hop[p] = min(level.edges[p], key=lambda q: to_exit[q])
    walk, p = 0.0, level.platforms[0]
    while p is not level.exit:
        walk += (level.next_hop[p].rest - p.rest).length()
        p = level.next_hop[p]
    level.par_time = round(walk / SPEED * 3.2 + 15)
    d = level.next_hop[level.platforms[0]].rest - level.platforms[0].rest
    level.spawn_yaw = math.atan2(d.x, -d.z)


# -- building --------------------------------------------------------------------

class _Builder:
    def __init__(self, number, seed, rng):
        self.level = Level(number, seed)
        self.number, self.rng = number, rng
        self.diff = difficulty(number)
        self.biome = self.level.biome
        self.flights = []          # (from, to, flight) of planned jumps, kept clear
        self.reserved = []         # (owner, zone) of open air above fans and bounce pads
        self.radius = 24 + 10 * self.diff      # how far the cloud spreads
        self.target = None         # hub the current route leads to, if it already stands
        self.ceiling = math.inf    # nothing may stand higher than the exit
        self.goal_top = 0.0        # height the current route climbs to
        self.angle = self.spin = 0.0
        self.others = []           # (x, top, z) of the routes already standing in this tier

    # helpers ---------------------------------------------------------------
    def lerp(self, easy, hard):
        return easy + (hard - easy) * self.diff

    def pick(self, table, bonus):
        names = [n for n, (_, first) in table.items() if first <= self.number]
        return self.rng.choices(names, [table[n][0] + bonus.get(n, 0) for n in names])[0]

    def _tracked(self):
        v = self.level
        return (v.platforms, v.barriers, v.enemies, v.hazards, v.items, v.chests, v.fans, self.flights, self.reserved)

    def snapshot(self):
        return [len(x) for x in self._tracked()]

    def rollback(self, snapshot):
        for things, count in zip(self._tracked(), snapshot):
            del things[count:]

    # where things may go -------------------------------------------------------
    def fits(self, z, ignore=(), spacing=1.8):
        """Is there room for a platform here, without spoiling anything that stands?"""
        for p in self.level.platforms:
            if p not in ignore and gap(z, p.zone) < spacing and z[4] - p.zone[5] < HEADROOM and p.zone[4] - z[5] < HEADROOM:
                return False
        for b in self.level.barriers:
            bz = zone(b)
            if b.platform not in ignore and gap(z, bz) < 1.5 and z[4] < bz[5] + 1 and z[5] > bz[4] - 1:
                return False
        for owner, r in self.reserved:
            if owner not in ignore and gap(z, r) < .3 and z[4] < r[5] and z[5] > r[4]:
                return False
        return not any(blocks(z, f) for a, b, f in self.flights if a not in ignore and b not in ignore)

    def air_is_free(self, z, owner):
        return not any(p is not owner and gap(z, p.zone) < .3 and p.zone[4] < z[5] and p.zone[5] > z[4]
                       for p in self.level.platforms) and not any(
            gap(z, zone(b)) < .3 and b.bottom < z[5] and b.top > z[4] for b in self.level.barriers)

    def connect(self, a, b):
        """Plan the jump from a to b if nothing is in its way."""
        f = flight(a, b)
        if f is None or not jumps.comfortable(a, b):
            return False
        for p in self.level.platforms:
            if p is not a and p is not b and blocks(p.zone, f):
                return False
        if any(x.platform is not a and x.platform is not b and blocks(zone(x), f) for x in self.level.barriers):
            return False
        self.flights.append((a, b, f))
        return True

    def climb_left(self, p):
        return self.goal_top - high_top(p)

    def score(self, prev, center, top):
        """Lower is better: how well a spot fits the route being built."""
        rng = self.rng
        d = center - prev.rest
        turn = abs((math.atan2(d.x, -d.z) - self.angle + math.pi) % math.tau - math.pi)
        out = max(0.0, math.hypot(center.x, center.z) - self.radius)
        if self.target is None:
            return turn * 4 + out * 3 + rng.random() * 3
        # Heading for a hub: stay close enough to arrive, but away from the other routes.
        far = math.hypot(center.x - self.target.rest.x, center.z - self.target.rest.z)
        allowed = 7 + max(0.0, self.goal_top - top) * 3.2
        x, z = center.x, center.z
        crowd = min((abs(x - a) + abs(z - c) + abs(top - b) for a, b, c in self.others), default=20)
        return max(0.0, far - allowed) * 4 + turn * 1.5 + out * 2 - min(crowd, 18) * .5 + rng.random() * 4

    def place(self, prev, length, width, cls=Platform, dy=None, effort=None, amplitude=None, thickness=1.0,
              square=True, reserve=0.0, slippery=None, **kw):
        """Add a platform one feasible jump from `prev`, in any direction. None if nothing fits."""
        rng = self.rng
        amplitude = amplitude or (lambda heading: Vector3())
        if dy is None:
            left = self.climb_left(prev)
            if left < .7:
                dy = rng.uniform(-1, .5)
            elif rng.random() < .12:
                dy = rng.uniform(-1.5, 0)
            else:
                dy = min(rng.uniform(.6, self.lerp(1.8, 2.1)), left + .4)
        if effort is None:
            effort = rng.uniform(self.lerp(.36, .48), self.lerp(.50, .70))
        origin = prev.zone
        if prev.kind == "fan":
            dy = prev.lift - rng.uniform(.7, 1.3)
            x, z = prev.rest.x, prev.rest.z
            origin, distance = (x, x, z, z), rng.uniform(3.5, 4.4)
        elif prev.kind == "bounce":
            dy = rng.uniform(4.2, 5.6)
            distance = max(2.6, jumps.launch_reach(dy, BouncePad.SPEED) * min(effort, .42))
        else:
            distance = max(2.0, reach(dy) * effort)

        spots = []
        for i in range(20):
            angle = rng.uniform(-math.pi, math.pi)
            d = Vector3(math.sin(angle), 0, -math.cos(angle))
            heading = max(AXES, key=lambda a: a[0] * d.x + a[1] * d.z)
            h = Vector3(heading[0], 0, heading[1])
            if not square:        # long pieces are entered at their end
                d = h
            if prev.exit_dir is not None and d.dot(prev.exit_dir) < .5:
                continue
            r = Vector3(-heading[1], 0, heading[0])
            amp = amplitude(h)
            size = h * length + r * width
            half = Vector3(abs(size.x) / 2 + abs(amp.x), 0, abs(size.z) / 2 + abs(amp.z))
            low, high = 0.0, 48.0
            for _ in range(12):
                s = (low + high) / 2
                c = prev.rest + d * s
                if gap(origin, (c.x - half.x, c.x + half.x, c.z - half.z, c.z + half.z)) < distance:
                    low = s
                else:
                    high = s
            c = prev.rest + d * high
            top = high_top(prev) + dy + abs(amp.y)
            if top + abs(amp.y) > self.ceiling:
                continue
            c.y = top - thickness / 2
            spots.append((self.score(prev, c, top), i, c, size, heading, amp))
        for _, _, c, size, heading, amp in sorted(spots, key=lambda s: s[:2]):
            size = Vector3(abs(size.x), thickness, abs(size.z))
            p = cls(c, size, heading, amp, **kw) if cls is MovingPlatform else cls(c, size, heading, **kw)
            if not self.fits(p.zone, ignore=(prev,)) or gap(p.zone, prev.zone) < 1:
                continue
            column = None
            if reserve:
                column = (c.x - 2, c.x + 2, c.z - 2, c.z + 2, p.top, p.top + reserve)
                if not self.air_is_free(column, p):
                    continue
            if not self.connect(prev, p):
                continue
            if column:
                self.reserved.append((p, column))
            p.slippery = (rng.random() < self.biome.slippery) if slippery is None and cls is Platform else bool(slippery)
            if not square:
                p.exit_dir = p.heading
            self.level.platforms.append(p)
            d = c - prev.rest
            self.angle = math.atan2(d.x, -d.z) + self.spin
            self.coin_arc(prev, p)
            return p
        return None

    def coin_arc(self, a, b):
        """Coins over a gap show the way."""
        if a.amplitude.length() or b.amplitude.length() or a.kind in ("bounce", "fan") or self.rng.random() > .35:
            return
        f = self.flights[-1][2]
        for k in (.25, .5, .75):
            y = a.top + (b.top - a.top) * k + 1 + 6 * k * (1 - k)
            self.level.items.append(Coin((f[0] + (f[2] - f[0]) * k, y, f[1] + (f[3] - f[1]) * k)))

    def coin_line(self, p, count, side=0.0):
        for i in range(count):
            self.level.items.append(Coin(p.local((i - (count - 1) / 2) * 1.6, side, .9)))

    # the level ---------------------------------------------------------------
    def build(self):
        level, rng = self.level, self.rng
        start = Platform((0, -.5, 0), (8, 1, 8))
        start.role = "start"
        level.platforms.append(start)
        level.hubs.append(start)
        level.spawn = start.local(0, 0)
        tiers = min(2 + (self.number - 1) // 3, 4)
        for tier in range(tiers):
            if not self.build_tier(level.hubs[-1], last=tier == tiers - 1):
                return False
        # Lay the treasure islands only after the routes, so they never get in the way.
        self.target = None
        for _ in range(3 + int(self.diff * 4)):
            self.treasure_island()
        level.center = Vector3(sum((p.rest for p in level.platforms), Vector3()) / len(level.platforms))
        level.radius = max(math.hypot(p.rest.x - level.center.x, p.rest.z - level.center.z) for p in level.platforms)
        self.add_perches()
        self.add_flyers()
        self.add_decor()
        return True

    def build_tier(self, low, last):
        """The next hub, higher up, and two or three routes to it."""
        rng, level = self.rng, self.level
        themes = rng.sample(list(THEMES), len(THEMES))
        base = rng.uniform(-math.pi, math.pi)
        for _ in range(8):
            mark = self.snapshot()
            self.goal_top = low.top + rng.uniform(11, 14)
            self.target = None
            self.angle, self.spin = base, rng.choice((-1, 1)) * rng.uniform(.3, .8)
            middle = self.grow(low, themes[0])
            hub = middle and self.hub(middle[-1], last)
            if hub and last:
                self.ceiling = hub.top
            if hub and self.second_routes(low, hub, middle, themes[1:], base):
                level.hubs.append(hub)
                return True
            self.rollback(mark)
            self.ceiling = math.inf
            level.routes = [r for r in level.routes if r[0] is not low]
        return False

    def second_routes(self, low, hub, first, themes, base):
        rng = self.rng
        self.level.routes.append((low, hub, first))
        self.target, self.goal_top = hub, hub.top
        wanted, built = 2 if self.number < 4 or rng.random() < .5 else 3, 1
        for attempt in range(10):
            if built == wanted or built == 2 and attempt >= 5:
                break
            mark = self.snapshot()
            self.others = [(p.rest.x, p.top, p.rest.z) for _, h, r in self.level.routes if h is hub for p in r]
            self.angle = base + math.pi * (built * 2 / wanted) + rng.uniform(-.7, .7)
            self.spin = rng.uniform(-.4, .4)
            middle = self.grow(low, themes[attempt % len(themes)])
            if middle:
                self.level.routes.append((low, hub, middle))
                built += 1
            else:
                self.rollback(mark)
        return built >= 2

    def hub(self, prev, last):
        size = 9 if last else 6
        p = self.place(prev, size, size, dy=self.rng.uniform(.2, 1), slippery=False)
        if p is None:
            return None
        p.role = "exit" if last else "checkpoint"
        self.level.items.append(Portal(p) if last else Checkpoint(p))
        return p

    def grow(self, start, theme):
        """Climb from `start` to the goal height, or to the target hub. Returns the platforms added."""
        level, first = self.level, len(self.level.platforms)
        here, last = start, None
        for _ in range(18):
            added = [p for p in level.platforms[first:] if p.role != "pillar"]
            if added:
                if self.target is None:
                    if self.climb_left(here) < 1.2:
                        return added
                elif self.connect(here, self.target):
                    return added
                elif self.climb_left(here) < -3 or len(added) > 15:
                    return None
            names = [n for n, (_, since, climb) in BEATS.items()
                     if since <= self.number and climb <= max(0, self.climb_left(here)) and n != last]
            weights = [BEATS[n][0] + THEMES[theme].get(n, 0) + self.biome.beats.get(n, 0) for n in names]
            last = self.rng.choices(names, weights)[0]
            mark = self.snapshot()
            end = getattr(self, "beat_" + last)(here)
            if end is None:
                self.rollback(mark)
            else:
                here = end
        return None

    # beats: each takes the platform to continue from and returns its last one ------------
    def beat_stones(self, p):
        for _ in range(self.rng.randint(1, 3)):
            size = self.rng.uniform(self.lerp(3.2, 2.1), self.lerp(4.4, 3.2))
            p = self.place(p, size, size)
            if p is None:
                return None
            if self.rng.random() < .3:
                self.coin_line(p, 1)
        return p

    def beat_arena(self, p):
        rng = self.rng
        length, width = rng.uniform(7.5, 10), rng.uniform(7.5, 10)
        p = self.place(p, length, width, dy=rng.uniform(0, 1.4), slippery=False)
        if p is None:
            return None
        p.busy = True
        for _ in range(1 + int(rng.random() + self.diff * 1.8)):
            self.enemy(p, p.local(rng.uniform(-.1, .4) * length, rng.uniform(-.4, .4) * width))
        if rng.random() < .3:
            self.chest(p, rng.choice((-1, 1)))
        self.coin_line(p, 3, rng.uniform(-2, 2))
        return p

    def chest(self, p, corner=0):
        side = corner * (p.width / 2 - 1.2)
        self.level.chests.append(Chest(p.local(p.length / 2 - 1.2, side), math.atan2(-p.heading.x, p.heading.z)))

    def enemy(self, p, pos):
        kind = self.pick(ENEMIES, {})
        self.level.enemies.append({
            "crawler": lambda: Crawler(p, pos, self.lerp(1.8, 3.6)),
            "hopper": lambda: Hopper(p, pos, self.lerp(3.6, 5.6)),
            "charger": lambda: Charger(p, pos, self.lerp(9, 13)),
            "turret": lambda: Turret(p, pos, self.lerp(2.8, 1.7), self.lerp(8, 12))}[kind]())

    def beat_corridor(self, p):
        rng, hazards = self.rng, self.level.hazards
        kind = self.pick(HAZARDS, self.biome.hazards)
        dy = rng.uniform(0, 1.2)
        if kind == "laser":
            size = rng.uniform(7.5, 9.5)
            p = self.place(p, size, size, dy=dy, slippery=False)
            if p is None:
                return None
            arms = 1 if self.diff < .55 else 2
            speed = self.lerp(1.2, 1.9) * rng.choice((-1, 1))
            hazards.extend(LaserArm(p, 0, size / 2 - .2, speed, i / arms) for i in range(arms))
        else:
            count = rng.randint(1, 2) + (rng.random() < self.diff - .4)
            spacing = 4.4
            p = self.place(p, spacing * count + 2.6, rng.uniform(3.8, 4.8), dy=dy, square=False, slippery=False)
            if p is None:
                return None
            speed = self.lerp(1.4, 2.4)
            for i in range(count):
                along, phase = (i - (count - 1) / 2) * spacing + .4, i * .37
                if kind == "flame":
                    hazards.extend(FlameJet(p, along, k * p.width / 4, phase + (k > 0) * .5) for k in (-1, 1))
                else:
                    hazards.append({"spikes": lambda: Spikes(p, along),
                                    "timed": lambda: Spikes(p, along, True, phase),
                                    "saw": lambda: Saw(p, along, speed, phase),
                                    "crusher": lambda: Crusher(p, along, phase)}[kind]())
                if rng.random() < .7:
                    self.level.items.append(Coin(p.local(along, 0, 1.9 if kind == "spikes" else 1.0)))
        p.busy = True
        return p

    def mover(self, p, amount, vertical):
        size = self.rng.uniform(self.lerp(3.6, 2.8), self.lerp(4.0, 3.3))
        across = self.rng.random() < .35

        def amplitude(h):
            if vertical:
                return Vector3(0, amount, 0)
            return (Vector3(-h.z, 0, h.x) if across else h) * amount
        peak = self.lerp(3.2, 4.4) if vertical else self.lerp(2.0, 3.6)
        return self.place(p, size, size, MovingPlatform, dy=self.rng.uniform(-.6, .4), effort=self.lerp(.33, .46),
                          amplitude=amplitude, thickness=.6, period=math.tau * amount / peak, phase=self.rng.random())

    def beat_slider(self, p):
        for _ in range(self.rng.randint(1, 1 + int(self.diff * 2))):
            p = self.mover(p, self.rng.uniform(2.0, 3.4), False)
            if p is None:
                return None
        return self.landing(p)

    def beat_elevator(self, p):
        p = self.mover(p, min(self.rng.uniform(2.2, 4), self.climb_left(p) / 2), True)
        return p and self.landing(p)

    def landing(self, p):
        """A calm platform after something that needs timing."""
        size = self.lerp(4.4, 3.4)
        p = self.place(p, size, size, dy=self.rng.uniform(-.5, .8), effort=self.lerp(.35, .50), slippery=False)
        if p and self.rng.random() < .4:
            self.coin_line(p, 2)
        return p

    def beat_crumble(self, p):
        for _ in range(self.rng.randint(2, 3 + int(self.diff * 2))):
            size = self.rng.uniform(self.lerp(3, 2.3), 3.2)
            p = self.place(p, size, size, CrumblingPlatform, thickness=.6, effort=self.lerp(.36, .52))
            if p is None:
                return None
        return self.landing(p)

    def beat_blink(self, p):
        for i in range(self.rng.randint(2, 3 + int(self.diff * 2))):
            size = self.lerp(3.4, 2.7)
            p = self.place(p, size, size, BlinkPlatform, dy=self.rng.uniform(-.3, 1.3), thickness=.6,
                           effort=self.lerp(.36, .48), phase=(-BlinkPlatform.LAG * i) % 1)
            if p is None:
                return None
        return self.landing(p)

    def beat_bounce(self, p):
        p = self.place(p, 2.8, 2.8, BouncePad, dy=self.rng.uniform(-.8, .6), effort=.4, thickness=.7, reserve=10.5)
        if p is None:
            return None
        self.level.items.extend(Coin(p.local(0, 0, 2 + i * 1.5)) for i in range(3))
        size = self.lerp(5, 3.8)
        return self.place(p, size, size, slippery=False)

    def beat_fan(self, p):
        lift = min(self.rng.uniform(8, 13), self.climb_left(p) + 1)
        p = self.place(p, 4.6, 4.6, FanPlatform, dy=self.rng.uniform(-.8, .6), effort=.42, reserve=lift + 4.5, lift=lift)
        if p is None:
            return None
        self.level.fans.append(p)
        self.level.items.extend(Coin(p.local(0, 0, 3 + i * 2.2)) for i in range(int((lift - 2) / 2.2)))
        size = self.lerp(5, 4)
        return self.place(p, size, size, slippery=False)

    def beat_tower(self, p):
        """Stones winding up around a tall pillar, which has coins on its top."""
        rng, level = self.rng, self.level
        ring, size, thick = 6.6, self.lerp(3.2, 2.7), 2.4
        turn = rng.choice((-1, 1)) * math.radians(rng.uniform(54, 62))
        count = min(rng.randint(4, 7), max(4, round(self.climb_left(p) / 1.75)))
        for _ in range(14):
            mark = self.snapshot()
            first = self.place(p, size, size, slippery=False)
            if first is None:
                return None
            out = rng.uniform(-math.pi, math.pi)
            axis = first.rest - Vector3(math.sin(out), 0, math.cos(out)) * ring
            top = first.top + count * 1.75 + 1
            if top > self.ceiling:
                self.rollback(mark)
                return None
            pillar = Platform((axis.x, (first.top - 5 + top) / 2, axis.z), (thick, top - first.top + 5, thick))
            pillar.role = "pillar"
            here, ok = first, self.fits(pillar.zone, ignore=(first,)) and self.radius + 8 > math.hypot(axis.x, axis.z)
            if ok:
                level.platforms.append(pillar)
            for i in range(1, count + 1):
                if not ok:
                    break
                a = out + turn * i
                c = axis + Vector3(math.sin(a), 0, math.cos(a)) * ring
                c.y = first.rest.y + 1.75 * i
                d = c - here.rest
                stone = Platform(c, (size, 1, size), max(AXES, key=lambda x: x[0] * d.x + x[1] * d.z))
                ok = self.fits(stone.zone, ignore=(here,)) and self.connect(here, stone)
                if ok:
                    level.platforms.append(stone)
                    here = stone
            if ok and self.connect(here, pillar):
                level.items.extend(Coin(pillar.local(0, k, .9)) for k in (-.6, .6))
                self.angle = rng.uniform(-math.pi, math.pi)
                return here
            self.rollback(mark)
        return None

    def beat_beam(self, p):
        p = self.place(p, self.rng.uniform(7, 11), self.lerp(1.5, 1.0), dy=self.rng.uniform(0, 1.4), square=False, slippery=False)
        if p:
            self.coin_line(p, 4)
        return p

    def beat_gate(self, p):
        p = self.place(p, 10, 5.5, dy=self.rng.uniform(0, 1.2), square=False, slippery=False)
        if p is None:
            return None
        p.busy = True
        barrier = Barrier(p, 3.2, p.local(1.2, self.rng.choice((-1, 1)) * 1.9, 1.25))
        z = zone(barrier)
        if not self.air_is_free(z, p) or any(blocks(z, f) for a, b, f in self.flights if p not in (a, b)):
            return None
        self.level.barriers.append(barrier)
        if self.number > 2 and self.rng.random() < .3 + self.diff * .5:
            self.level.enemies.append(Crawler(p, p.local(0, 0), self.lerp(1.8, 3)))
        return p

    # beside the routes ------------------------------------------------------------
    def treasure_island(self):
        """A short detour away from the routes, with a chest at its end."""
        rng = self.rng
        hosts = [p for p in self.level.platforms if p.kind == "static" and p.role == "path" and p.exit_dir is None]
        if not hosts:
            return
        for _ in range(6):
            mark = self.snapshot()
            p = rng.choice(hosts)
            out = p.rest - self.level.platforms[0].rest
            self.angle, self.spin, self.goal_top = math.atan2(out.x, -out.z), 0, p.top + 5
            for _ in range(rng.randint(0, 2)):
                p = p and self.place(p, 3, 3, dy=rng.uniform(-1, 1.6))
            size = rng.uniform(5, 6.5)
            p = p and self.place(p, size, size, dy=rng.uniform(-.5, 1.6), slippery=False)
            if p and self.returns(p):
                p.busy = True
                self.chest(p)
                self.coin_line(p, 2, rng.choice((-1.5, 1.5)))
                if rng.random() < .3 + self.diff * .4:
                    self.enemy(p, p.local(0, 0))
                return
            self.rollback(mark)

    def returns(self, p):
        """Can one jump from here to a platform other than the one before it?"""
        a, _, _ = self.flights[-1]
        mark = self.snapshot()
        ok = self.connect(p, a)
        self.rollback(mark)
        return ok

    def add_perches(self):
        """Turrets on their own small platforms beside the routes."""
        rng, level = self.rng, self.level
        if self.number < 3:
            return
        hosts = [p for p in level.platforms if p.role == "path"]
        for p in rng.sample(hosts, min(len(hosts), 1 + int(self.diff * 5))):
            for _ in range(8):
                a, r = rng.uniform(0, math.tau), rng.uniform(8, 13)
                c = p.rest + Vector3(math.cos(a) * r, rng.uniform(0, 3), math.sin(a) * r)
                perch = Platform(c, (2, 1, 2))
                perch.role = "perch"
                if self.fits(perch.zone) and all(gap(perch.zone, o.zone) > 8 for o in level.perches):
                    level.perches.append(perch)
                    level.enemies.append(Turret(perch, perch.local(0, 0), self.lerp(3, 2), self.lerp(8, 12)))
                    break
        for p in level.platforms:       # an extra heart here and there, on quiet platforms
            if p.host and not p.busy and p.role == "path" and rng.random() < .05:
                level.items.append(Heart(p.local(0, 0, 1)))

    def add_flyers(self):
        if self.number < 3:
            return
        chosen = self.rng.sample(self.flights[2:], min(len(self.flights) - 2, 1 + int(self.diff * 5)))
        for a, b, _ in chosen:
            mid = (a.rest + b.rest) / 2 + a.side * self.rng.choice((-3, 3)) + Vector3(0, 3.5, 0)
            self.level.enemies.append(Flyer(a, mid, self.lerp(6, 9)))

    def add_decor(self):
        """Scenery without collision, around the cloud and up its whole height.

        It stays far out of jumping range, so that nobody mistakes it for a platform.
        """
        rng, level = self.rng, self.level
        zones = [p.zone for p in level.platforms + level.perches]
        height = level.climb
        for _ in range(60 + int(height)):
            size, a = rng.uniform(3, 10), rng.uniform(0, math.tau)
            r = rng.uniform(level.radius * .5, level.radius + 60)
            pos = level.center + Vector3(math.cos(a) * r, 0, math.sin(a) * r)
            pos.y = rng.uniform(-14, height + 6)
            area = (pos.x - size, pos.x + size, pos.z - size, pos.z + size)
            if all(gap(area, z) > 20 for z in zones):
                level.decor.append((self.biome.decor, pos, size, rng.random()))
