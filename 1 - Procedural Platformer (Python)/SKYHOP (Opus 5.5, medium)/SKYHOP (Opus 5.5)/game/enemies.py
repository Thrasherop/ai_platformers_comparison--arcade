"""Enemy AI and behaviours.

Grunt  - patrols its platform, charges when the player gets close. Stompable.
Wisp   - floats over gaps, hunts the player when near, returns home. Stompable.
Sentry - turret that shoots slow energy orbs at the player. Must be shot.
"""
import math

from game.platforms import make_aabb


def _rot(ox, oz, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return ox * c + oz * s, -ox * s + oz * c


class Projectile:
    def __init__(self, pos, vel, owner, damage, life=3.0, radius=0.15):
        self.pos = list(pos)
        self.vel = list(vel)
        self.owner = owner      # "player" or "enemy"
        self.damage = damage
        self.life = life
        self.radius = radius
        self.alive = True

    def update(self, dt):
        for i in range(3):
            self.pos[i] += self.vel[i] * dt
        self.life -= dt
        if self.life <= 0:
            self.alive = False

    def aabb(self):
        r = self.radius
        return (self.pos[0] - r, self.pos[1] - r, self.pos[2] - r,
                self.pos[0] + r, self.pos[1] + r, self.pos[2] + r)

    def render(self, batch, t):
        d = self.radius * 2
        if self.owner == "player":
            batch.add(tuple(self.pos), (d, d, d), (0.4, 0.9, 1.0), 1.0, t * 10)
        else:
            batch.add(tuple(self.pos), (d, d, d), (1.0, 0.5, 0.1), 1.0, t * 8)


class Enemy:
    kind = "enemy"
    max_hp = 1
    score_value = 50
    contact_damage = 20
    stompable = True
    size = (0.9, 0.9, 0.9)

    def __init__(self, pos):
        self.pos = list(pos)         # bottom center
        self.hp = self.max_hp
        self.alive = True
        self.yaw = 0.0
        self.hurt_flash = 0.0

    def aabb(self):
        sx, sy, sz = self.size
        return make_aabb((self.pos[0], self.pos[1] + sy / 2, self.pos[2]), self.size)

    def center(self):
        return (self.pos[0], self.pos[1] + self.size[1] / 2, self.pos[2])

    def hit(self, damage):
        self.hp -= damage
        self.hurt_flash = 0.15
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def face(self, target):
        self.yaw = math.atan2(target[0] - self.pos[0], target[2] - self.pos[2])

    def update(self, dt, t, player, world):
        self.hurt_flash = max(0.0, self.hurt_flash - dt)

    def body_color(self, base):
        return (1.0, 1.0, 1.0) if self.hurt_flash > 0 else base

    def _eyes(self, batch, height, forward, spread, color=(1, 1, 1)):
        for side in (-spread, spread):
            ox, oz = _rot(side, forward, self.yaw)
            batch.add((self.pos[0] + ox, self.pos[1] + height, self.pos[2] + oz),
                      (0.16, 0.16, 0.06), color, 0.8, self.yaw)


class Grunt(Enemy):
    kind = "grunt"
    max_hp = 2
    score_value = 50
    contact_damage = 25
    size = (0.9, 1.1, 0.9)

    def __init__(self, platform, difficulty):
        top = platform.top
        a = platform.aabb()
        self.platform = platform
        self.x_min = a[0] + 0.5
        self.x_max = a[3] - 0.5
        super().__init__(((a[0] + a[3]) / 2, top, (a[2] + a[5]) / 2))
        self.speed = 1.8 + 1.5 * difficulty
        self.direction = 1.0
        self.yaw = math.pi / 2

    def update(self, dt, t, player, world):
        super().update(dt, t, player, world)
        px, py, pz = player.position
        near = (abs(pz - self.pos[2]) < 4.0 and abs(py - self.pos[1]) < 2.0
                and self.x_min - 1 < px < self.x_max + 1)
        if near:
            target = max(self.x_min, min(self.x_max, px))
            diff = target - self.pos[0]
            self.direction = 1.0 if diff > 0 else -1.0
            speed = self.speed * 1.8
            self.pos[0] += max(-speed * dt, min(speed * dt, diff))
            self.face(player.position)
        else:
            self.pos[0] += self.direction * self.speed * dt
            if self.pos[0] > self.x_max:
                self.pos[0], self.direction = self.x_max, -1.0
            elif self.pos[0] < self.x_min:
                self.pos[0], self.direction = self.x_min, 1.0
            self.yaw = math.pi / 2 if self.direction > 0 else -math.pi / 2

    def render(self, batch, t):
        bob = abs(math.sin(t * 8.0)) * 0.08
        x, y, z = self.pos
        col = self.body_color((0.85, 0.15, 0.12))
        batch.add((x, y + 0.55 + bob, z), (0.9, 0.9, 0.9), col, 0.1, self.yaw)
        for side in (-0.25, 0.25):
            ox, oz = _rot(side, 0, self.yaw)
            batch.add((x + ox, y + 0.06, z + oz), (0.25, 0.12, 0.35), (0.2, 0.1, 0.1), 0.0, self.yaw)
        # little horns
        for side in (-0.3, 0.3):
            ox, oz = _rot(side, 0.1, self.yaw)
            batch.add((x + ox, y + 1.1 + bob, z + oz), (0.12, 0.25, 0.12), (0.95, 0.9, 0.8), 0.0, self.yaw)
        self.pos[1] += bob
        self._eyes(batch, 0.7, 0.46, 0.2)
        self.pos[1] -= bob


class Wisp(Enemy):
    kind = "wisp"
    max_hp = 1
    score_value = 75
    contact_damage = 20
    size = (0.7, 0.7, 0.7)
    AGGRO_RANGE = 13.0
    LEASH_RANGE = 22.0

    def __init__(self, pos, difficulty):
        super().__init__(pos)
        self.home = list(pos)
        self.speed = 2.8 + 2.0 * difficulty
        self.chasing = False

    def update(self, dt, t, player, world):
        super().update(dt, t, player, world)
        c = player.center()
        dx, dy, dz = c[0] - self.pos[0], c[1] - 0.35 - self.pos[1], c[2] - self.pos[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        hx, hz = self.pos[0] - self.home[0], self.pos[2] - self.home[2]
        from_home = math.hypot(hx, hz)
        if dist < self.AGGRO_RANGE and from_home < self.LEASH_RANGE:
            self.chasing = True
        elif dist > self.AGGRO_RANGE * 1.6 or from_home > self.LEASH_RANGE:
            self.chasing = False
        if self.chasing and dist > 0.01:
            s = self.speed * dt / dist
            self.pos[0] += dx * s
            self.pos[1] += dy * s
            self.pos[2] += dz * s
            self.face(player.position)
        else:
            tx = self.home[0] + math.sin(t * 0.8) * 1.5
            ty = self.home[1] + math.sin(t * 2.0) * 0.3
            tz = self.home[2]
            for i, target in enumerate((tx, ty, tz)):
                self.pos[i] += (target - self.pos[i]) * min(1.0, dt * 2.0)

    def render(self, batch, t):
        x, y, z = self.pos
        col = self.body_color((0.65, 0.3, 0.95))
        glow = 0.5 + 0.3 * math.sin(t * 5.0)
        batch.add((x, y + 0.35, z), (0.7, 0.7, 0.7), col, glow, t * 1.5)
        batch.add((x, y + 0.35, z), (0.95, 0.2, 0.2), (0.9, 0.7, 1.0), 0.9, -t * 2.0)
        self._eyes(batch, 0.42, 0.36, 0.14, (1.0, 1.0, 0.4))


class Sentry(Enemy):
    kind = "sentry"
    max_hp = 3
    score_value = 100
    contact_damage = 15
    stompable = False
    size = (1.0, 1.4, 1.0)
    RANGE = 24.0
    SHOT_SPEED = 10.0

    def __init__(self, platform, x, z, difficulty):
        super().__init__((x, platform.top, z))
        self.cooldown_time = max(1.1, 2.6 - 1.4 * difficulty)
        self.cooldown = self.cooldown_time
        self.yaw = math.pi

    def update(self, dt, t, player, world):
        super().update(dt, t, player, world)
        c = player.center()
        dx, dy, dz = c[0] - self.pos[0], c[1] - (self.pos[1] + 1.1), c[2] - self.pos[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        if dist < self.RANGE and player.alive:
            self.face(player.position)
            self.cooldown -= dt
            if self.cooldown <= 0:
                self.cooldown = self.cooldown_time
                s = self.SHOT_SPEED / max(dist, 0.01)
                start = (self.pos[0] + dx / dist * 0.7, self.pos[1] + 1.1, self.pos[2] + dz / dist * 0.7)
                world.spawn_projectile(Projectile(start, (dx * s, dy * s, dz * s), "enemy", 20,
                                                  life=4.0, radius=0.2))
        else:
            self.cooldown = min(self.cooldown + dt, self.cooldown_time)

    def render(self, batch, t):
        x, y, z = self.pos
        col = self.body_color((0.95, 0.55, 0.1))
        batch.add((x, y + 0.35, z), (1.0, 0.7, 1.0), (0.3, 0.3, 0.32))
        batch.add((x, y + 1.05, z), (0.8, 0.7, 0.8), col, 0.15, self.yaw)
        ox, oz = _rot(0, 0.55, self.yaw)
        charging = self.cooldown < 0.4
        batch.add((x + ox, y + 1.05, z + oz), (0.22, 0.22, 0.5), (1.0, 0.9, 0.3) if charging else (0.2, 0.2, 0.2),
                  1.0 if charging else 0.0, self.yaw)
