"""A simple bot that plays levels through the same inputs a person has.

It walks and double-jumps from platform to platform, waits for moving and
blinking ones, and clicks barrier switches. It ignores enemies and traps, so it
runs with damage switched off (falling still counts): it proves that the path
itself can be crossed.
"""
import math

from pygame import Vector3

from game.game_state import GameState, Mode


def nearest_point(p, pos, inset):
    hx, hz = max(p.size.x / 2 - inset, 0), max(p.size.z / 2 - inset, 0)
    return Vector3(max(p.pos.x - hx, min(p.pos.x + hx, pos.x)), p.top,
                   max(p.pos.z - hz, min(p.pos.z + hz, pos.z)))


class Bot:
    def __init__(self, state):
        self.state = state
        self.index = 0
        self.falls = 0
        self.fall_log = []

    def act(self):
        """One simulation step."""
        g, p = self.state, self.state.player
        path = g.level.path
        if g.falls != self.falls:       # respawned: work out where we are now
            self.falls = g.falls
            self.fall_log.append(f"{path[self.index].kind}>{path[min(self.index + 1, len(path) - 1)].kind}")
            self.index = g.progress
        elif self.index + 1 < len(path) and path[self.index + 1].kind == "bounce" and p.vel.y > 15:
            self.index += 1             # a pad launches at once, so it is never "stood on"
        if p.ground in path:
            self.index = path.index(p.ground)
        here = path[self.index]
        jump = False

        if self.index == len(path) - 1:
            portal = next(i for i in g.level.items if type(i).__name__ == "Portal")
            return self.go(portal.pos, False)

        nxt = path[self.index + 1]
        gate = next((b for b in g.level.barriers if not b.open and here.contains_xz(b.switch)), None)
        if gate and p.ground is here:
            d = gate.switch - p.eye
            if d.length() < 3:
                g.attack(d.normalize())
            return self.go(gate.switch, False)

        if p.ground is not None:
            takeoff = nearest_point(here, nxt.pos, .15)
            flat = Vector3(takeoff.x - p.pos.x, 0, takeoff.z - p.pos.z)
            landing = nearest_point(nxt, p.pos, .3)
            gap = Vector3(landing.x - p.pos.x, 0, landing.z - p.pos.z).length()
            ready = self.ready(here, nxt)
            if flat.length() < .5 and ready and gap < 9:
                return self.go(landing, True)
            if ready or here.kind in ("crumble", "blink") or flat.length() > 1.6:
                # Run up along the straight line to the target; wait short of the edge otherwise.
                return self.go(takeoff, False, stop=.05)
            return self.go(p.pos, False)

        # In the air: steer to the target, and jump again when dropping towards its height.
        landing = nearest_point(nxt, p.pos, min(1.0, nxt.size.x / 2))
        gap = Vector3(landing.x - p.pos.x, 0, landing.z - p.pos.z).length()
        fall_time = 0
        drop = p.pos.y - landing.y
        if drop > 0:
            fall_time = (p.vel.y + math.sqrt(max(p.vel.y ** 2 + 52 * drop, 0))) / 26
        if p.vel.y < 0 and p.air_jumps and gap > .1 and (drop < .5 or fall_time * 8 < gap - .6) and drop < 1.2:
            jump = True
        return self.go(landing, jump, stop=.15)

    def ready(self, here, nxt):
        if nxt.kind == "blink":
            return (1.25 if here.kind == "blink" else 2.0) < nxt.remaining or nxt.PERIOD - nxt.time % nxt.PERIOD < .45
        if nxt.kind == "crumble":
            return nxt.state == "idle"
        moving = [m for m in (here, nxt) if m.kind == "moving"]
        if not moving:
            return True
        a, b = here, nxt
        dx = max(abs(a.pos.x - b.pos.x) - (a.size.x + b.size.x) / 2, 0)
        dz = max(abs(a.pos.z - b.pos.z) - (a.size.z + b.size.z) / 2, 0)
        return math.hypot(dx, dz) < 5.8 and b.top - a.top < 1.9

    def go(self, target, jump, stop=.3):
        p = self.state.player
        d = Vector3(target.x - p.pos.x, 0, target.z - p.pos.z)
        if d.length() < stop:
            return (0, 0), 0.0, jump
        return (0, 1), math.atan2(d.x, -d.z), jump


def play(level, seed, god=True, limit=400.0):
    """Returns the finished GameState; mode LEVEL_COMPLETE means success."""
    g = GameState()
    g.new_run(level, seed)
    g.player.god = god
    if god:
        g.lives = 99
    bot = Bot(g)
    while g.time < limit and g.mode is Mode.PLAYING:
        move, yaw, jump = bot.act()
        g.step(move, yaw, jump)
        if god:
            g.player.hearts = 3      # falls are counted, not punished
    return g, bot
