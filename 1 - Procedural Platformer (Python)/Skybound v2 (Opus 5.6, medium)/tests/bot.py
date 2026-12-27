"""A simple bot that plays levels through the same inputs a person has.

It plans a way through the level's jump graph and then really makes the jumps:
walking, double-jumping, riding updrafts, waiting for moving and blinking
platforms and clicking barrier switches. It ignores enemies and traps, so it
runs with damage switched off (falling still counts): it proves that the
platforms themselves can be crossed. If it lands somewhere unplanned it finds a
new way from there, like a person would.
"""
import heapq
import math

from pygame import Vector3

from game.game_state import GameState, Mode
from game.jumps import good_moment

COST = {"moving": 3, "blink": 2.5, "crumble": 1.5}


def nearest_point(p, pos, inset):
    hx, hz = max(p.size.x / 2 - inset, 0), max(p.size.z / 2 - inset, 0)
    return Vector3(max(p.pos.x - hx, min(p.pos.x + hx, pos.x)), p.top,
                   max(p.pos.z - hz, min(p.pos.z + hz, pos.z)))


class Bot:
    def __init__(self, state, waypoints=()):
        self.state = state
        self.waypoints = [*waypoints, state.level.exit]
        self.here, self.next = state.level.platforms[0], None
        self.falls = 0
        self.left_fan = False
        self.visited = {self.here}
        self.missed = {}         # (from, to) -> how often that jump went wrong
        self.log = []

    # -- planning ----------------------------------------------------------------
    def plan(self):
        """Dijkstra to the next waypoint; returns the first platform on the way."""
        while len(self.waypoints) > 1 and self.waypoints[0] in self.visited:
            self.waypoints.pop(0)
        goal, edges = self.waypoints[0], self.state.level.edges
        best, queue, n = {self.here: 0}, [(0, 0, self.here, None)], 0
        while queue:
            cost, _, p, first = heapq.heappop(queue)
            if p is goal:
                return first
            if cost > best[p]:
                continue
            for q in edges[p]:
                c = cost + 1 + COST.get(q.kind, 0) + 6 * self.missed.get((p, q), 0)
                if c < best.get(q, 1e9):
                    best[q] = c
                    n += 1
                    heapq.heappush(queue, (c, n, q, first or q))
        return None

    def arrive(self, p):
        if self.next is not None and p is not self.next and p is not self.here:
            key = (self.here, self.next)
            self.missed[key] = self.missed.get(key, 0) + 1
            self.log.append(f"{self.here.kind}>{self.next.kind}")
        if p is not self.here or self.next is None:
            self.here = p
            self.visited.add(p)
            self.next = self.plan()
        self.left_fan = False

    # -- playing -------------------------------------------------------------------
    def act(self):
        """Inputs for one simulation step: (move, yaw, jump)."""
        g, p = self.state, self.state.player
        if g.falls != self.falls:
            self.falls = g.falls
            if self.next is not None:
                key = (self.here, self.next)
                self.missed[key] = self.missed.get(key, 0) + 1
                self.log.append(f"{self.here.kind}>{self.next.kind} (void)")
            self.here = min(g.level.platforms, key=lambda q: (q.pos - p.pos).length_squared())
            self.next = self.plan()
        if p.ground in g.level.edges:
            self.arrive(p.ground)
        elif self.next is not None and self.next.kind == "bounce" and p.vel.y > 17:
            self.arrive(self.next)      # a pad launches at once, so it is never "stood on"
        elif self.next is not None and self.next.kind == "fan" and self.next.updraft(p.pos) is not None:
            self.arrive(self.next)      # caught by the updraft before touching the ground
        here, nxt = self.here, self.next

        if here is g.level.exit and len(self.waypoints) == 1:
            portal = next(i for i in g.level.items if type(i).__name__ == "Portal")
            return self.go(portal.pos, False)
        if nxt is None:
            return (0, 0), 0.0, False

        if here.kind == "fan" and not self.left_fan:
            if p.pos.y < here.top + here.lift - .8 or not self.ready(here, nxt):
                return self.go(here.pos, False, stop=.2)
            self.left_fan = True

        if p.ground in g.level.perches:      # knocked off course: hop down again
            return self.go(nxt.pos, True)

        if p.ground is not None:
            gate = next((b for b in g.level.barriers if not b.open and b.platform is here), None)
            if gate:
                d = gate.switch - p.eye
                if d.length() < 3.4:
                    g.attack(d.normalize())
                return self.go(gate.switch, False)
            takeoff = nearest_point(here, nxt.pos, .15)
            away = Vector3(takeoff.x - p.pos.x, 0, takeoff.z - p.pos.z).length()
            landing = nearest_point(nxt, p.pos, .3)
            ready = self.ready(here, nxt)
            if away < .5 and ready:
                return self.go(landing, True)
            if ready or here.kind in ("crumble", "blink") or away > 1.6:
                return self.go(takeoff, False, stop=.05)
            return self.go(p.pos, False)

        # In the air: steer to the target, and jump again when dropping towards its height.
        landing = nearest_point(nxt, p.pos, min(1.0, nxt.size.x / 2, nxt.size.z / 2))
        gap = Vector3(landing.x - p.pos.x, 0, landing.z - p.pos.z).length()
        drop = p.pos.y - landing.y
        fall_time = (p.vel.y + math.sqrt(max(p.vel.y ** 2 + 52 * drop, 0))) / 26 if drop > 0 else 0
        jump = bool(p.vel.y < 0 and p.air_jumps and gap > .1 and drop < 1.2 and (drop < .5 or fall_time * 8 < gap - .6))
        return self.go(landing, jump, stop=.15)

    def ready(self, here, nxt):
        """Is this a good moment to jump?"""
        if nxt.kind == "blink":
            return (1.25 if here.kind == "blink" else 2.0) < nxt.remaining or nxt.PERIOD - nxt.time % nxt.PERIOD < .45
        if nxt.kind == "crumble":
            return nxt.state == "idle"
        return "moving" not in (here.kind, nxt.kind) or good_moment(here, nxt)

    def go(self, target, jump, stop=.3):
        p = self.state.player
        d = Vector3(target.x - p.pos.x, 0, target.z - p.pos.z)
        if d.length() < stop:
            return (0, 0), 0.0, jump
        return (0, 1), math.atan2(d.x, -d.z), jump


def play(level, seed, tour=None, limit=400.0):
    """Plays one level. Returns the finished GameState and the bot.

    tour None: the shortest way up. A number: that route between every two hubs.
    "all": visit every single platform first. Mode LEVEL_COMPLETE means success.
    """
    g = GameState()
    g.new_run(level, seed)
    g.player.god = True
    g.lives = 99
    lv = g.level
    waypoints = []
    if tour == "all":
        waypoints = sorted(lv.platforms[1:], key=lambda p: p.top)
        waypoints.remove(lv.exit)
        limit = 4000.0
    elif tour is not None:
        for low, high in zip(lv.hubs, lv.hubs[1:]):
            options = [middle for a, b, middle in lv.routes if a is low]
            waypoints += [*options[tour % len(options)], high]
        waypoints.pop()
    bot = Bot(g, waypoints)
    if tour == "all":       # the portal must not end the tour early
        finish = g.complete_level
        g.complete_level = lambda: finish() if len(bot.waypoints) == 1 else None
    while g.time < limit and g.mode is Mode.PLAYING:
        g.step(*bot.act())
        g.player.hearts = 3      # falls are counted, not punished
    return g, bot
