"""Enemy AI. Each type asks for a different answer from the player."""
import math

from pygame import Vector3

WHITE, BLACK = (1, 1, 1), (.05, .05, .08)


def flat(v):
    return Vector3(v.x, 0, v.z)


class Enemy:
    name = "enemy"
    hp = 1
    radius = 0.55
    points = 100

    def __init__(self, platform, pos):
        self.home = platform
        self.pos = Vector3(pos)
        self.spawn = Vector3(pos)
        self.yaw = 0.0
        self.alive = True
        self.flash = 0.0
        self.time = (pos[0] * 7 + pos[2] * 3) % 5     # desynchronises groups

    def update(self, dt, world):
        self.time += dt
        self.flash = max(0.0, self.flash - dt)
        self.think(dt, world)
        p = world.player
        if not self.alive or not p.touches_sphere(self.pos, self.radius):
            return
        if p.vel.y < -1.5 and p.pos.y > self.pos.y + self.radius * .15:
            p.launch(9.5)              # stomped
            self.damage(1, world)
        else:
            world.hurt_player(1, self.pos)

    def think(self, dt, world):
        pass

    def damage(self, amount, world, push=None):
        self.hp -= amount
        self.flash = .18
        if self.hp <= 0:
            self.alive = False
            world.fx.burst(self.pos, world.level.biome.accent, 22, 6)
            world.sfx("kill")
            world.add_score(self.points)
            world.kills += 1
        else:
            world.sfx("hit")
            if push is not None:
                self.pos += flat(push) * .8
                self.clamp()

    def clamp(self):
        """Keep it on its platform; returns True if it was at an edge."""
        hx = max(self.home.size.x / 2 - self.radius, 0)
        hz = max(self.home.size.z / 2 - self.radius, 0)
        x = max(self.home.pos.x - hx, min(self.home.pos.x + hx, self.pos.x))
        z = max(self.home.pos.z - hz, min(self.home.pos.z + hz, self.pos.z))
        hit = x != self.pos.x or z != self.pos.z
        self.pos.x, self.pos.z = x, z
        return hit

    def face(self, d):
        if d.x * d.x + d.z * d.z > 1e-6:
            self.yaw = math.atan2(d.x, -d.z)

    # -- drawing ---------------------------------------------------------------
    def part(self, r, mesh, right, up, fwd, scale, color, rot=(0, 0, 0), emit=0.0, top="plain"):
        """Add a body part positioned relative to the facing direction."""
        s, c = math.sin(self.yaw), math.cos(self.yaw)
        pos = (self.pos.x + c * right + s * fwd, self.pos.y + up, self.pos.z + s * right - c * fwd)
        if self.flash > 0:
            color, emit = WHITE, 1
        r.add(mesh, pos, scale, color, (rot[0], rot[1] + self.yaw, rot[2]), emit, top)

    def eyes(self, r, spread, up, fwd, size):
        for k in (-1, 1):
            self.part(r, "sphere", k * spread, up, fwd, size, WHITE, emit=.5)
            self.part(r, "sphere", k * spread, up, fwd + size * .32, size * .55, BLACK)


class Crawler(Enemy):
    """Walks back and forth along its platform."""
    name = "Crawler"
    points = 50
    radius = .5

    def __init__(self, platform, pos, speed=2.2):
        super().__init__(platform, pos)
        self.pos.y = platform.top + .45
        self.speed = speed
        self.dir = Vector3(platform.side if platform.width >= platform.length else platform.heading)

    def think(self, dt, world):
        self.pos += self.dir * self.speed * dt
        if self.clamp():
            self.dir = -self.dir
            self.pos += self.dir * .02
        self.face(self.dir)

    def draw(self, r, t, biome):
        squash = 1 + .1 * math.sin(self.time * 9)
        self.part(r, "sphere", 0, -.05, 0, (1.05, .85 * squash, 1.05), biome.accent)
        self.eyes(r, .2, .12, .42, .24)
        for k in (-1, 1):
            self.part(r, "sphere", k * .3, -.36, .15 * math.sin(self.time * 9 + k), (.3, .2, .4), BLACK)


class Hopper(Enemy):
    """Leaps towards the player when they come close."""
    name = "Hopper"
    hp = 2
    GRAVITY = 20.0

    def __init__(self, platform, pos, speed=4.2):
        super().__init__(platform, pos)
        self.floor = platform.top + .55
        self.pos.y = self.floor
        self.vel = Vector3()
        self.speed = speed
        self.rest = .6

    def think(self, dt, world):
        d = world.player.pos - self.pos
        if self.pos.y > self.floor or self.vel.y > 0:
            self.vel.y -= self.GRAVITY * dt
            self.pos += self.vel * dt
            self.clamp()
            if self.pos.y <= self.floor:
                self.pos.y = self.floor
                self.vel = Vector3()
                self.rest = .75
            return
        self.rest -= dt
        self.face(d)
        if self.rest <= 0:
            distance = flat(d).length()
            hunting = abs(d.y) < 3 and .1 < distance < 13
            self.vel = Vector3(0, 7.0 if hunting else 4.0, 0)
            if hunting:
                self.vel += flat(d) / distance * min(self.speed, distance / .7)

    def draw(self, r, t, biome):
        crouch = max(0, .3 - self.rest) if self.pos.y <= self.floor else -.15
        self.part(r, "cube", 0, -crouch * .4, 0, (.85, .8 - crouch, .85), (.35, .8, .35))
        self.eyes(r, .22, .2 - crouch * .6, .42, .28)
        for k in (-1, 1):
            self.part(r, "cube", k * .5, -.35, 0, (.22, .3, .6), (.2, .5, .2))


class Charger(Enemy):
    """Winds up, then rushes in a straight line. Tough until it tires itself out."""
    name = "Charger"
    points = 200
    hp = 3
    radius = .75

    def __init__(self, platform, pos, speed=11.0):
        super().__init__(platform, pos)
        self.pos.y = platform.top + .75
        self.speed = speed
        self.state, self.timer = "idle", .5
        self.dir = Vector3(platform.heading)

    def think(self, dt, world):
        self.timer -= dt
        p = world.player.pos
        d = flat(p - self.pos)
        if self.state == "idle":
            self.face(d)
            if self.timer <= 0 and self.home.contains_xz(p, 1.5) and abs(p.y - self.home.top) < 3:
                self.state, self.timer = "windup", .75
        elif self.state == "windup":
            self.face(d)
            if self.timer <= 0 and d.length() > .1:
                self.dir = d.normalize()
                self.state, self.timer = "charge", 1.1
        elif self.state == "charge":
            self.pos += self.dir * self.speed * dt
            if self.clamp() or self.timer <= 0:
                self.state, self.timer = "tired", 1.5
        elif self.timer <= 0:
            self.state, self.timer = "idle", .3

    def damage(self, amount, world, push=None):
        super().damage(amount * (3 if self.state == "tired" else 1), world)

    def draw(self, r, t, biome):
        hot = self.state in ("windup", "charge")
        shake = .06 * math.sin(self.time * 60) if self.state == "windup" else 0
        droop = -.2 if self.state == "tired" else 0
        self.part(r, "cube", shake, 0, -.1, (1.2, 1.1, 1.5), (1, .3, .15) if hot else (.5, .45, .6), emit=.5 if hot else 0)
        self.part(r, "cube", shake, .1 + droop, .75, (.9, .8, .6), (.75, .7, .75))
        for k in (-1, 1):
            self.part(r, "cone", shake + k * .35, .35 + droop, 1.2, (.22, .7, .22), (1, .95, .8), rot=(-1.35, 0, 0))
        self.eyes(r, .22, .3 + droop, 1.02, .2)


class Flyer(Enemy):
    """Hovers over the gaps and swoops at the player."""
    name = "Flyer"
    points = 150
    radius = .5

    def __init__(self, platform, pos, speed=7.0):
        super().__init__(platform, pos)
        self.speed = speed
        self.state, self.timer = "hover", 1.5
        self.dir = Vector3()

    def think(self, dt, world):
        self.timer -= dt
        d = world.player.center - self.pos
        if self.state == "hover":
            orbit = self.spawn + Vector3(math.cos(self.time) * 1.5, math.sin(self.time * 2) * .4,
                                         math.sin(self.time) * 1.5)
            self.pos = self.pos.move_towards(orbit, 4 * dt)
            self.face(d)
            if self.timer <= 0 and d.length() < 11:
                self.state, self.timer = "aim", .55
        elif self.state == "aim":
            self.face(d)
            self.pos.y += dt * .8
            if self.timer <= 0 and d.length() > .1:
                self.dir = d.normalize()
                self.state, self.timer = "swoop", 1.3
        elif self.state == "swoop":
            self.pos += self.dir * self.speed * dt
            if self.timer <= 0:
                self.state = "return"
        else:
            self.pos = self.pos.move_towards(self.spawn, 5 * dt)
            if (self.pos - self.spawn).length() < .3:
                self.state, self.timer = "hover", 1.6

    def draw(self, r, t, biome):
        angry = self.state in ("aim", "swoop")
        flap = math.sin(self.time * (26 if angry else 13)) * .7
        color = (1, .25, .35) if angry else (.5, .35, .7)
        self.part(r, "sphere", 0, 0, 0, (.75, .65, .85), color, emit=.5 if angry else .15)
        for k in (-1, 1):
            self.part(r, "cube", k * .7, flap * .3, -.05, (.9, .07, .55), color, rot=(0, 0, k * flap))
        self.eyes(r, .16, .1, .36, .22)


class Turret(Enemy):
    """Shoots slow orbs. They can be batted back with an attack."""
    name = "Turret"
    points = 150
    hp = 2
    radius = .65

    def __init__(self, platform, pos, cooldown=2.6, shot_speed=9.0):
        super().__init__(platform, pos)
        self.pos.y = platform.top + .7
        self.cooldown, self.shot_speed = cooldown, shot_speed
        self.timer = cooldown

    def think(self, dt, world):
        d = world.player.center - self.pos
        if d.length() > 22 or abs(d.y) > 9:
            self.timer = max(self.timer, 1.0)
            return
        self.face(d)
        self.timer -= dt
        if self.timer <= 0 and d.length() > .1:
            if not world.level.clear_line(self.pos + Vector3(0, .25, 0), world.player.center):
                self.timer = .4
                return
            self.timer = self.cooldown
            aim = d.normalize()
            world.level.projectiles.append(
                Projectile(self.pos + Vector3(0, .25, 0) + aim * .9, aim * self.shot_speed))
            world.sfx("shoot")

    def draw(self, r, t, biome):
        charge = max(0, 1 - self.timer / .8)
        self.part(r, "cylinder", 0, -.4, 0, (1.2, .6, 1.2), (.5, .5, .58), top="metal")
        self.part(r, "sphere", 0, .2, 0, 1.0, (.7, .7, .8))
        self.part(r, "cylinder", 0, .25, .6, (.35, .7, .35), (.35, .35, .4), rot=(math.pi / 2, 0, 0))
        self.part(r, "sphere", 0, .25, .95, .25 + .3 * charge, (1, .55, .15), emit=1)


class Projectile:
    radius = .28

    def __init__(self, pos, vel):
        self.pos, self.vel = Vector3(pos), Vector3(vel)
        self.life = 5.0
        self.friendly = False
        self.alive = True

    def deflect(self, look, world):
        self.friendly = True
        self.life = 3.0
        self.vel = look * 22
        # A little aim assist: home in on an enemy close to the crosshair.
        best = .93
        for e in world.level.enemies:
            d = e.pos - self.pos
            if 0 < d.length() < 35 and d.normalize().dot(look) > best:
                best = d.normalize().dot(look)
                self.vel = d.normalize() * 22
        world.sfx("deflect")

    def update(self, dt, world):
        self.pos += self.vel * dt
        self.life -= dt
        if self.life <= 0:
            self.alive = False
        elif self.friendly:
            for e in world.level.enemies:
                if e.alive and (e.pos - self.pos).length() < e.radius + .45:
                    e.damage(2, world)
                    self.alive = False
                    return
        elif world.player.touches_sphere(self.pos, self.radius):
            world.hurt_player(1, self.pos)
            self.alive = False
        if self.alive and any(s.solid and all(abs(self.pos[i] - s.pos[i]) < s.size[i] / 2 for i in range(3))
                              for s in world.level.solids()):
            self.alive = False
            world.fx.burst(self.pos, (1, .6, .2), 6, 3)

    def draw(self, r, t, biome):
        color = (.4, 1, .9) if self.friendly else (1, .5, .1)
        r.add("sphere", self.pos, .5, color, emit=1)
        r.add("sphere", self.pos, .85, color, emit=1, alpha=.3)
