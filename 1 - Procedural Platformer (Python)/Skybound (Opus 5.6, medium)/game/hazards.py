"""Environmental hazards and traps. Each is avoidable by jumping or timing."""
import math

from pygame import Vector3


class Hazard:
    def __init__(self, platform, along):
        self.home, self.along = platform, along
        self.time = 0.0

    def update(self, dt, world):
        self.time += dt
        if self.touching(world.player):
            world.hurt_player(1, self.source())

    def source(self):
        """Where the damage comes from; the player is knocked away from it."""
        return self.home.local(self.along, 0)

    def touching(self, player):
        return False

    def box(self, along_size, height, side_size):
        s = self.home.heading * along_size + self.home.side * side_size
        return (abs(s.x), height, abs(s.z))


class Spikes(Hazard):
    """A strip of spikes across the path. Timed ones retract."""
    LENGTH = 1.3

    def __init__(self, platform, along, timed=False, phase=0.0):
        super().__init__(platform, along)
        self.timed = timed
        self.time = phase * 2.8

    @property
    def up(self):
        """0 = hidden, 1 = fully out."""
        if not self.timed:
            return 1.0
        t = self.time % 2.8
        if t < 1.3:
            return .12 if t > .8 else 0.0      # the tips give a warning
        return min(1.0, (t - 1.3) * 12) if t < 2.6 else (2.8 - t) * 5

    def touching(self, player):
        return self.up > .5 and player.touches_box(
            self.home.local(self.along, 0, .2), self.box(self.LENGTH - .4, .4, self.home.width))

    def draw(self, r, t, biome):
        r.add("cube", self.home.local(self.along, 0, .02), self.box(self.LENGTH, .06, self.home.width),
              (.55, .5, .55), top="metal")
        up = self.up
        if up <= 0:
            return
        n = max(2, int(self.home.width / .55))
        for row in (-.35, .35):
            for i in range(n):
                side = (i + .5) / n * self.home.width - self.home.width / 2
                r.add("cone", self.home.local(self.along + row, side, .4 * up), (.34, .8 * up, .34), (.95, .92, .95))


class FlameJet(Hazard):
    """Bursts of fire from a vent covering one part of the path."""
    ON, OFF = 1.3, 1.7

    def __init__(self, platform, along, side, phase=0.0):
        super().__init__(platform, along)
        self.offset = side
        self.time = phase * (self.ON + self.OFF)

    @property
    def cycle(self):
        return self.time % (self.ON + self.OFF)

    def source(self):
        return self.home.local(self.along, self.offset)

    def touching(self, player):
        return self.cycle > self.OFF and player.touches_box(
            self.home.local(self.along, self.offset, 1.6), (1.1, 3.2, 1.1))

    def draw(self, r, t, biome):
        p = self.home.local(self.along, self.offset)
        warn = self.cycle > self.OFF - .6
        r.add("cylinder", p + Vector3(0, .05, 0), (1.5, .16, 1.5), (.45, .4, .42), top="metal")
        r.add("cylinder", p + Vector3(0, .08, 0), (.9, .16, .9), (1, .4, .1) if warn else (.25, .12, .1),
              emit=1 if warn else 0)
        if self.cycle > self.OFF:
            for i in range(7):
                k = (i / 7 + t * 2.2) % 1
                wobble = Vector3(math.sin(t * 17 + i * 2) * .15, .2 + k * 3, math.cos(t * 15 + i * 3) * .15)
                r.add("sphere", p + wobble, 1.15 - .6 * k, (1, .75 - .5 * k, .15), emit=1, alpha=.75 - .4 * k)


class Saw(Hazard):
    """A blade sliding from side to side across the path."""
    RADIUS = .75

    def __init__(self, platform, along, speed=1.6, phase=0.0):
        super().__init__(platform, along)
        self.speed = speed
        self.time = phase * math.tau / speed

    @property
    def center(self):
        span = self.home.width / 2 - .4
        return self.home.local(self.along, math.sin(self.time * self.speed) * span, .35)

    def source(self):
        return self.center

    def touching(self, player):
        return player.touches_sphere(self.center, self.RADIUS)

    def draw(self, r, t, biome):
        c = self.center
        yaw = math.atan2(self.home.heading.x, -self.home.heading.z)
        r.add("cube", self.home.local(self.along, 0, .01), self.box(.18, .05, self.home.width), (.15, .15, .18))
        r.add("cylinder", c, (self.RADIUS * 2, .1, self.RADIUS * 2), (.85, .87, .92),
              rot=(math.pi / 2, yaw, 0), top="metal")
        for i in range(8):
            a = t * 12 + i * math.tau / 8
            p = c + self.home.side * math.cos(a) * self.RADIUS + Vector3(0, math.sin(a) * self.RADIUS, 0)
            r.add("gem", p, (.28, .28, .14), (1, .35, .3), rot=(0, yaw, a))


class LaserArm(Hazard):
    """A low beam sweeping in circles: jump over it."""

    def __init__(self, platform, along, length, speed=1.5, phase=0.0):
        super().__init__(platform, along)
        self.length, self.speed = length, speed
        self.angle = phase * math.tau

    def update(self, dt, world):
        self.angle += self.speed * dt
        super().update(dt, world)

    def touching(self, player):
        c = self.home.local(self.along, 0)
        if not c.y - .5 < player.pos.y < c.y + .55:
            return False
        dx, dz = player.pos.x - c.x, player.pos.z - c.z
        ux, uz = math.sin(self.angle), -math.cos(self.angle)
        return -.3 < dx * ux + dz * uz < self.length and abs(dx * uz - dz * ux) < .3

    def draw(self, r, t, biome):
        c = self.home.local(self.along, 0)
        r.add("cylinder", c + Vector3(0, .35, 0), (.5, .7, .5), (.4, .4, .48), top="metal")
        r.add("sphere", c + Vector3(0, .75, 0), .5, (1, .2, .3), emit=1)
        mid = c + Vector3(math.sin(self.angle), 0, -math.cos(self.angle)) * (self.length / 2) + Vector3(0, .42, 0)
        r.add("cube", mid, (.12, .12, self.length), (1, .55, .6), rot=(0, self.angle, 0), emit=1)
        r.add("cube", mid, (.32, .32, self.length), (1, .15, .25), rot=(0, self.angle, 0), emit=1, alpha=.4)


class Crusher(Hazard):
    """A heavy block that slams down on a rhythm."""
    PERIOD, UP = 3.4, 4.2

    def __init__(self, platform, along, phase=0.0):
        super().__init__(platform, along)
        self.time = phase * self.PERIOD
        self.slammed = False

    @property
    def height(self):
        """Gap between the block and the floor."""
        t = self.time % self.PERIOD
        if t < 1.6:
            return self.UP
        if t < 1.8:
            return self.UP * (1 - ((t - 1.6) / .2) ** 2)
        if t < 2.3:
            return 0.0
        return self.UP * (t - 2.3) / (self.PERIOD - 2.3)

    def update(self, dt, world):
        super().update(dt, world)
        down = self.height <= 0
        if down and not self.slammed and (world.player.pos - self.home.pos).length() < 22:
            world.sfx("slam")
            world.fx.burst(self.home.local(self.along, 0, .1), (.7, .65, .6), 10, 4)
        self.slammed = down

    def touching(self, player):
        # Only the fall and the pause are dangerous, not the slow way up.
        return 1.6 < self.time % self.PERIOD < 2.35 and player.touches_box(
            self.home.local(self.along, 0, self.height + .8), self.box(1.7, 1.6, self.home.width - .4))

    def draw(self, r, t, biome):
        shake = .05 * math.sin(t * 60) if 1.0 < self.time % self.PERIOD < 1.6 else 0
        r.add("cube", self.home.local(self.along, shake, self.height + .8),
              self.box(1.8, 1.6, self.home.width - .3), (.85, .82, .88), top="metal", side="stripes")
        r.add("cube", self.home.local(self.along, 0, .015), self.box(1.9, .03, self.home.width), (1, 1, 1), top="stripes")
        for k in (-1, 1):       # guide rails
            r.add("cube", self.home.local(self.along, k * self.home.width / 2, 2.9), (.18, 5.8, .18),
                  (.4, .4, .46), top="metal")
