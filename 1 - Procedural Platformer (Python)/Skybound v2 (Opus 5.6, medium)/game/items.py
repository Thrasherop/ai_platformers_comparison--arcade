"""Pickups, checkpoints and the exit portal."""
import math

from pygame import Vector3

from game.player import MAX_HEARTS


class Coin:
    points = 10

    def __init__(self, pos):
        self.pos = Vector3(pos)
        self.alive = True

    def update(self, dt, world):
        if world.player.touches_sphere(self.pos, .75):
            self.alive = False
            world.coins += 1
            world.add_score(self.points)
            world.sfx("coin")
            world.fx.burst(self.pos, (1, .85, .3), 6, 3)

    def draw(self, r, t, biome):
        bob = .1 * math.sin(t * 3 + self.pos.x + self.pos.z)
        r.add("gem", self.pos + Vector3(0, bob, 0), (.42, .6, .42), (1, .82, .2), rot=(0, t * 2.5, 0), emit=.6)


class Heart:
    def __init__(self, pos):
        self.pos = Vector3(pos)
        self.alive = True

    def update(self, dt, world):
        p = world.player
        if p.hearts < MAX_HEARTS and p.touches_sphere(self.pos, .7):
            p.hearts += 1
            self.alive = False
            world.sfx("chest")
            world.toast("+1 heart")

    def draw(self, r, t, biome):
        p = self.pos + Vector3(0, .1 * math.sin(t * 3), 0)
        a = t * 1.5
        for k in (-1, 1):
            r.add("sphere", p + Vector3(math.cos(a), 0, math.sin(a)) * .15 * k, .38, (1, .2, .35), emit=.6)
        r.add("cone", p - Vector3(0, .25, 0), (.58, .45, .3), (1, .2, .35), rot=(math.pi, a, 0), emit=.6)


class Chest:
    """Opened with an attack; holds points and a heart."""
    points = 200

    def __init__(self, pos, yaw):
        self.pos = Vector3(pos) + Vector3(0, .3, 0)
        self.yaw = yaw
        self.open = False

    def interact(self, world):
        self.open = True
        world.sfx("chest")
        world.add_score(self.points)
        world.fx.burst(self.pos, (1, .85, .3), 24, 5)
        world.level.items.append(Heart(self.pos + Vector3(0, .9, 0)))

    def draw(self, r, t, biome):
        rot = (0, self.yaw, 0)
        r.add("cube", self.pos, (1.0, .6, .7), (1, 1, 1), rot, top="wood")
        lid = self.pos + Vector3(0, .38, 0)
        if self.open:
            lid += Vector3(-math.sin(self.yaw) * .35, .3, math.cos(self.yaw) * .35)
            r.add("cube", self.pos + Vector3(0, .29, 0), (.85, .05, .55), (1, .8, .2), rot, emit=.8)
        else:
            r.add("cube", self.pos + Vector3(0, .15, 0), (.2, .25, .76), (1, .85, .3), rot, emit=.4)
        r.add("cube", lid, (1.05, .2, .75), (.9, .75, .6), (1.2 if self.open else 0, self.yaw, 0), top="wood")


class Checkpoint:
    def __init__(self, platform):
        self.platform = platform
        self.active = False

    def update(self, dt, world):
        if not self.active and world.player.ground is self.platform:
            self.active = True
            world.reach_checkpoint(self.platform)

    def draw(self, r, t, biome):
        color = (.3, 1, .5) if self.active else (1, .9, .4)
        for k in (-1, 1):
            p = self.platform.local(0, k * (self.platform.width / 2 - .3))
            r.add("cylinder", p + Vector3(0, 1.2, 0), (.22, 2.4, .22), (.8, .8, .85), top="metal")
            r.add("gem", p + Vector3(0, 2.75, 0), (.5, .7, .5), color, rot=(0, t * 2, 0), emit=1)
        if not self.active:
            r.add("cube", self.platform.local(0, 0, 14), (.35, 28, .35), color, emit=1, alpha=.22)


class Portal:
    def __init__(self, platform):
        self.platform = platform
        self.pos = platform.local(1.5, 0, 1.7)

    def update(self, dt, world):
        if world.player.touches_sphere(self.pos, 1.2):
            world.complete_level()

    def draw(self, r, t, biome):
        for i in range(12):
            a = i * math.tau / 12 + t * .8
            p = self.pos + self.platform.side * (math.cos(a) * 1.7) + Vector3(0, math.sin(a) * 1.7, 0)
            r.add("gem", p, .55, biome.accent if i % 2 else (1, 1, 1), rot=(0, t * 2, 0), emit=1)
        pulse = 2.6 + .15 * math.sin(t * 4)
        h = self.platform.heading
        r.add("sphere", self.pos, (.3 if h.x else pulse, pulse, .3 if h.z else pulse), (.6, .95, 1), emit=1, alpha=.55)
        r.add("cube", self.pos + Vector3(0, 30, 0), (.7, 60, .7), (.6, .95, 1), emit=1, alpha=.25)
