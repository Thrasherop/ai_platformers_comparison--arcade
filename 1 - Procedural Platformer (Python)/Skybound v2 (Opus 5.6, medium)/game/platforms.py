"""Platform types and their behaviour. Every platform is an axis-aligned box."""
import math
from functools import cached_property

from pygame import Vector3


def zone(p):
    """The box something sweeps through while it moves: x0, x1, z0, z1, bottom, top."""
    a, s, c = p.amplitude, p.size / 2, p.rest
    return (c.x - s.x - abs(a.x), c.x + s.x + abs(a.x), c.z - s.z - abs(a.z), c.z + s.z + abs(a.z),
            c.y - s.y - abs(a.y), c.y + s.y + abs(a.y))


class Box:
    """Something solid."""
    solid = True
    slippery = False

    def __init__(self, center, size):
        self.pos = Vector3(center)
        self.size = Vector3(size)
        self.delta = Vector3()       # movement during the last step; riders inherit it

    @property
    def top(self):
        return self.pos.y + self.size.y / 2

    @property
    def bottom(self):
        return self.pos.y - self.size.y / 2

    def update(self, dt, world):
        pass

    def on_stand(self, world):
        """Called on every step that the player stands on this."""


class Platform(Box):
    """A static platform. Subclasses move, vanish or launch the player."""
    kind = "static"
    host = True                 # may carry enemies, hazards and pickups
    amplitude = Vector3()       # how far the centre travels either side of `rest`

    def __init__(self, center, size, heading=(0, -1), slippery=False):
        super().__init__(center, size)
        self.heading = Vector3(heading[0], 0, heading[1])
        self.side = Vector3(-heading[1], 0, heading[0])      # to the right of the heading
        self.slippery = slippery
        self.role = "path"          # start / path / pillar / checkpoint / exit / perch
        self.exit_dir = None        # long pieces are only continued from their far end
        self.busy = False           # already carries a hazard or an enemy

    @property
    def rest(self):
        return self.pos

    @cached_property
    def zone(self):
        return zone(self)

    def half(self, axis):
        """Half extent along a horizontal unit axis."""
        return (abs(axis.x) * self.size.x + abs(axis.z) * self.size.z) / 2

    @property
    def length(self):
        return 2 * self.half(self.heading)

    @property
    def width(self):
        return 2 * self.half(self.side)

    def local(self, along, side, up=0.0):
        """World point on the top surface, relative to the centre and heading."""
        p = self.pos + self.heading * along + self.side * side
        p.y = self.top + up
        return p

    def contains_xz(self, p, margin=0.0):
        return (abs(p.x - self.pos.x) <= self.size.x / 2 + margin
                and abs(p.z - self.pos.z) <= self.size.z / 2 + margin)

    def draw(self, r, t, biome):
        r.add("cube", self.pos, self.size, (.8, .95, 1.1) if self.slippery else biome.tint,
              top="ice" if self.slippery else biome.top, side=biome.side)


class MovingPlatform(Platform):
    kind = "moving"
    host = False

    def __init__(self, center, size, heading, amplitude, period, phase=0.0):
        super().__init__(center, size, heading)
        self.base = Vector3(center)
        self.amplitude = Vector3(amplitude)
        self.period = period
        self.time = phase * period
        self.pos = self.at(self.time)

    @property
    def rest(self):
        return self.base

    def at(self, t):
        return self.base + self.amplitude * math.sin(math.tau * t / self.period)

    def update(self, dt, world):
        self.time += dt
        new = self.at(self.time)
        self.delta = new - self.pos
        self.pos = new

    def draw(self, r, t, biome):
        r.add("cube", self.pos, self.size, (.55, .75, 1.05), top="metal")
        r.add("cube", self.pos, (self.size.x + .08, .14, self.size.z + .08), (.25, .75, 1), emit=1)


class CrumblingPlatform(Platform):
    """Gives way shortly after being stepped on, then comes back."""
    kind = "crumble"
    host = False
    HOLD, GONE = 0.85, 2.6

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.state, self.timer = "idle", 0.0

    @property
    def solid(self):
        return self.state != "gone"

    def on_stand(self, world):
        if self.state == "idle":
            self.state, self.timer = "shaking", self.HOLD
            world.sfx("crumble")

    def update(self, dt, world):
        if self.state == "idle":
            return
        self.timer -= dt
        if self.timer <= 0:
            if self.state == "shaking":
                self.state, self.timer = "gone", self.GONE
                world.fx.burst(self.pos, (.8, .6, .4), 14, 4)
            else:
                self.state = "idle"

    def draw(self, r, t, biome):
        if self.state == "gone":
            fall = self.GONE - self.timer
            if fall < 1:
                r.add("cube", self.pos - Vector3(0, 12 * fall * fall, 0), self.size, (.9, .85, .8),
                      rot=(fall * .5, 0, fall * .3), top="cracked", alpha=max(.01, .99 - fall))
            elif self.timer < .5:      # about to return
                r.add("cube", self.pos, self.size, (1, 1, 1), top="cracked", alpha=.35)
            return
        pos = Vector3(self.pos)
        if self.state == "shaking":
            pos.x += math.sin(t * 70) * .04
            pos.z += math.cos(t * 83) * .04
        r.add("cube", pos, self.size, (1, .95, .9), top="cracked")


class BlinkPlatform(Platform):
    """Phases in and out on a fixed rhythm; it flickers just before vanishing."""
    kind = "blink"
    host = False
    PERIOD, ON = 3.8, 2.8
    LAG = 0.42          # each one in a chain trails the last by about one hop (1.6 s)

    def __init__(self, *args, phase=0.0, **kw):
        super().__init__(*args, **kw)
        self.time = phase * self.PERIOD

    @property
    def remaining(self):
        """Seconds of solidity left, or 0 while it is phased out."""
        return max(0.0, self.ON - self.time % self.PERIOD)

    @property
    def solid(self):
        return self.remaining > 0

    def update(self, dt, world):
        self.time += dt

    def draw(self, r, t, biome):
        left = self.remaining
        if left <= 0:
            r.add("cube", self.pos, self.size, (.6, .3, 1), emit=.8, alpha=.14)
        elif left < .7 and int(t * 14) % 2:
            r.add("cube", self.pos, self.size, (.8, .5, 1), emit=1, alpha=.5)
        else:
            r.add("cube", self.pos, self.size, (.72, .45, 1), emit=.35, top="metal")


class BouncePad(Platform):
    """Launches the player high into the air."""
    kind = "bounce"
    host = False
    SPEED = 19.0

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.squash = 0.0

    def on_stand(self, world):
        world.player.launch(self.SPEED)
        self.squash = 1.0
        world.sfx("bounce")

    def update(self, dt, world):
        self.squash = max(0.0, self.squash - dt * 3)

    def draw(self, r, t, biome):
        r.add("cube", self.pos, self.size, biome.tint, top="metal")
        pad = self.local(0, 0, .06)
        size = self.size.x * (.8 + .06 * math.sin(t * 5) + .15 * self.squash)
        r.add("cylinder", pad, (size, .16, size), (.35, 1, .45), emit=.9)
        r.add("cylinder", pad + Vector3(0, .02, 0), (size * .55, .18, size * .55), (.9, 1, .5), emit=1)


class FanPlatform(Platform):
    """Its updraft carries the player up and holds them at the top until they steer out."""
    kind = "fan"
    host = False
    RADIUS = 1.5

    def __init__(self, *args, lift=10.0, **kw):
        super().__init__(*args, **kw)
        self.lift = lift          # how high the player's feet are carried

    def updraft(self, pos):
        """The upward speed the air gives a player here, or None outside the column."""
        height = pos.y - self.top
        if not -.1 < height < self.lift + 1.5 or math.hypot(pos.x - self.pos.x, pos.z - self.pos.z) > self.RADIUS:
            return None
        return max(-3.0, min(12.0, (self.lift - height) * 5))

    def draw(self, r, t, biome):
        r.add("cube", self.pos, self.size, biome.tint, top="metal", side=biome.side)
        hub = self.local(0, 0, .08)
        r.add("cylinder", hub, (3.2, .14, 3.2), (.16, .2, .26))
        for i in range(2):
            r.add("cube", hub + Vector3(0, .08, 0), (2.9, .06, .45), (.7, .95, 1), rot=(0, t * 9 + i * math.pi / 2, 0), emit=.5)
        r.add("cylinder", hub + Vector3(0, self.lift / 2, 0), (3, self.lift, 3), (.6, .95, 1), emit=1, alpha=.10)
        for i in range(12):       # streaks of rising air
            k = (i / 12 + t * .55) % 1
            a = i * 2.4 + t
            r.add("cube", hub + Vector3(math.cos(a) * 1.2, k * self.lift, math.sin(a) * 1.2), (.07, .9, .07),
                  (.85, 1, 1), emit=1, alpha=.55 * (1 - k * .6))


class Barrier(Box):
    """An energy wall, opened by hitting its crystal switch."""

    def __init__(self, platform, along, switch_pos):
        extent = platform.side * (platform.width + 5) + platform.heading * .4
        super().__init__(platform.local(along, 0, 3.0), (abs(extent.x), 6.0, abs(extent.z)))
        self.platform = platform
        self.amplitude, self.rest = Vector3(), self.pos
        self.switch = Vector3(switch_pos)
        self.open = False

    @property
    def solid(self):
        return not self.open

    def interact(self, world):
        self.open = True
        world.sfx("switch")
        world.fx.burst(self.switch, (.3, 1, .9), 20, 5)
        world.toast("Barrier down")

    def draw(self, r, t, biome):
        color = (.3, 1, .5) if self.open else (1, .35, .3)
        r.add("cylinder", self.switch - Vector3(0, .85, 0), (.5, .7, .5), (.6, .6, .7), top="metal")
        r.add("gem", self.switch + Vector3(0, .08 * math.sin(t * 3), 0), (.7, 1.0, .7), color,
              rot=(0, t * 1.5, 0), emit=.8)
        if not self.open:
            r.add("cube", self.pos, self.size, (1, .3, .3), emit=1, alpha=.30 + .06 * math.sin(t * 6))
            for k in (-1, 1):
                r.add("cube", self.pos + Vector3(0, k * self.size.y / 2, 0),
                      (self.size.x + .1, .2, self.size.z + .1), (1, .45, .35), emit=1)
