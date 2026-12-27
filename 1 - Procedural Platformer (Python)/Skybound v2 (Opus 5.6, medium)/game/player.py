"""Player controller: movement, jumping, collision and combat."""
import math

from pygame import Vector3

SPEED = 8.0
GRAVITY = 26.0
JUMP = 9.5
AIR_JUMP = 9.0
MAX_FALL = 38.0
COYOTE = 0.12           # a jump still counts this long after leaving a ledge
BUFFER = 0.13           # ... and when pressed this long before landing
STEP_UP = 0.45          # ledges this low are climbed automatically
MAX_HEARTS = 3
ATTACK_RANGE = 3.4
ATTACK_COOLDOWN = 0.38
EPS = 1e-4


def reach(dy):
    """Horizontal distance a double jump covers when landing `dy` higher.

    Conservative: assumes the second jump happens at the top of the first,
    although pressing it later goes further. Returns 0 if dy is out of reach.
    """
    apex = JUMP * JUMP / (2 * GRAVITY)
    disc = AIR_JUMP * AIR_JUMP + 2 * GRAVITY * (apex - dy)
    if disc <= 0:
        return 0.0
    return SPEED * (JUMP / GRAVITY + (AIR_JUMP + math.sqrt(disc)) / GRAVITY)


class Player:
    HALF = 0.3
    HEIGHT = 1.75
    EYE = 1.55

    def __init__(self, spawn):
        self.hearts = MAX_HEARTS
        self.place(spawn)
        self.invulnerable = 0.0
        self.attack_timer = 0.0
        self.god = False            # used by the automated tests

    def place(self, pos):
        self.pos = Vector3(pos)     # centre of the feet
        self.prev = Vector3(pos)
        self.vel = Vector3()
        self.drift = Vector3()      # momentum inherited from a moving platform
        self.ground = None
        self.air_jumps = 1
        self.coyote = 0.0
        self.buffer = 0.0
        self.step_smooth = 0.0      # hides step-ups from the camera

    @property
    def eye(self):
        return self.pos + Vector3(0, self.EYE, 0)

    @property
    def center(self):
        return self.pos + Vector3(0, self.HEIGHT / 2, 0)

    # -- movement --------------------------------------------------------------
    def step(self, dt, move, yaw, jump, world):
        self.prev = Vector3(self.pos)
        self.invulnerable = max(0.0, self.invulnerable - dt)
        self.attack_timer = max(0.0, self.attack_timer - dt)
        self.step_smooth *= math.exp(-14 * dt)
        self.buffer = BUFFER if jump else self.buffer - dt

        solids = [s for s in world.level.solids() if s.solid
                  and abs(s.pos.x - self.pos.x) < s.size.x / 2 + 2
                  and abs(s.pos.z - self.pos.z) < s.size.z / 2 + 2
                  and abs(s.pos.y - self.pos.y) < s.size.y / 2 + 4]

        if self.ground is not None:
            if self.ground.solid:
                self.pos += self.ground.delta
            else:
                self.ground = None
        self._push_out(solids)

        # Horizontal velocity eases towards where the player wants to go.
        strafe, forward = move
        wish = Vector3(math.sin(yaw) * forward + math.cos(yaw) * strafe, 0,
                       -math.cos(yaw) * forward + math.sin(yaw) * strafe)
        moving = wish.length_squared() > 0
        if moving:
            wish.scale_to_length(SPEED)
        if self.ground is None:
            accel = 34.0 if moving else 14.0
        else:
            accel = 13.0 if self.ground.slippery else 80.0
        flat = Vector3(self.vel.x, 0, self.vel.z).move_towards(wish, accel * dt)
        self.vel.x, self.vel.z = flat.x, flat.z

        if self.ground is not None:
            self.coyote = COYOTE
            self.air_jumps = 1
            self.drift = Vector3(self.ground.delta.x, 0, self.ground.delta.z) / dt
        else:
            self.coyote -= dt
            if self.drift.dot(wish) < 0:      # steering against a platform's momentum sheds it quickly
                self.drift = self.drift.move_towards(Vector3(), 25 * dt)
        if self.buffer > 0:
            if self.coyote > 0:
                self._jump(JUMP, world, "jump")
            elif self.air_jumps > 0:
                self.air_jumps -= 1
                self._jump(AIR_JUMP, world, "double_jump")
                world.fx.burst(self.pos, (1, 1, 1), 8, 2.5)

        self.vel.y = max(self.vel.y - GRAVITY * dt, -MAX_FALL)
        for fan in world.level.fans:
            lift = fan.updraft(self.pos)
            if lift is not None and self.vel.y < lift:
                self.vel.y = min(self.vel.y + 90 * dt, lift)
                self.air_jumps = 1
        airborne, fall_speed = self.ground is None, -self.vel.y
        drift = Vector3(self.drift) if airborne else Vector3()
        self.ground = None
        self._slide(0, (self.vel.x + drift.x) * dt, solids)
        self._slide(2, (self.vel.z + drift.z) * dt, solids)
        self._slide(1, self.vel.y * dt, solids)
        if self.ground is not None:
            if airborne and fall_speed > 6:
                world.sfx("land")
            self.ground.on_stand(world)

    def _jump(self, speed, world, sound):
        self.vel.y = speed
        self.ground = None
        self.coyote = self.buffer = 0.0
        world.sfx(sound)

    def launch(self, speed):
        """Thrown upwards by a bounce pad or a stomped enemy; refreshes the air jump."""
        self.vel.y = speed
        self.ground = None
        self.air_jumps = 1
        self.coyote = self.buffer = 0.0

    def _overlaps(self, s):
        return (abs(s.pos.x - self.pos.x) < s.size.x / 2 + self.HALF - EPS
                and abs(s.pos.z - self.pos.z) < s.size.z / 2 + self.HALF - EPS
                and self.pos.y < s.top - EPS and self.pos.y + self.HEIGHT > s.bottom + EPS)

    def _push_out(self, solids):
        """A platform moved into the player: leave by the shortest way."""
        for s in solids:
            if not self._overlaps(s):
                continue
            dx = self.pos.x - s.pos.x
            dz = self.pos.z - s.pos.z
            px = s.size.x / 2 + self.HALF - abs(dx)
            pz = s.size.z / 2 + self.HALF - abs(dz)
            up = s.top - self.pos.y
            if up <= min(px, pz, .6):
                self.pos.y = s.top
            elif px < pz:
                self.pos.x += math.copysign(px, dx)
            else:
                self.pos.z += math.copysign(pz, dz)

    def _slide(self, axis, amount, solids):
        """Move along one axis and stop at whatever is in the way."""
        self.pos[axis] += amount
        for s in solids:
            if not self._overlaps(s):
                continue
            if axis == 1:
                if amount <= 0:
                    self.pos.y = s.top
                    self.ground = s
                else:
                    self.pos.y = s.bottom - self.HEIGHT
                self.vel.y = 0
                continue
            lift = s.top - self.pos.y
            if lift <= STEP_UP and self.vel.y <= 3:
                old = self.pos.y
                self.pos.y = s.top
                if not any(self._overlaps(o) for o in solids):
                    self.step_smooth += lift
                    self.vel.y = max(self.vel.y, 0)
                    continue
                self.pos.y = old
            self.pos[axis] = s.pos[axis] - math.copysign(s.size[axis] / 2 + self.HALF, amount)
            self.vel[axis] = 0
            self.drift[axis] = 0

    # -- combat ----------------------------------------------------------------
    def in_reach(self, target, radius, look):
        """Is a sphere close enough, and roughly under the crosshair?"""
        d = target - self.eye
        dist = d.length()
        if dist < 0.01:
            return True
        gap = dist - radius
        aim = d.dot(look) / dist
        return gap < ATTACK_RANGE and aim > (0.45 if gap < 1.2 else 0.8)

    def touches_sphere(self, c, radius):
        dx = max(abs(c.x - self.pos.x) - self.HALF, 0)
        dz = max(abs(c.z - self.pos.z) - self.HALF, 0)
        dy = max(self.pos.y - c.y, c.y - self.pos.y - self.HEIGHT, 0)
        return dx * dx + dy * dy + dz * dz < radius * radius

    def touches_box(self, center, size):
        return (abs(center[0] - self.pos.x) < size[0] / 2 + self.HALF
                and abs(center[2] - self.pos.z) < size[2] / 2 + self.HALF
                and self.pos.y < center[1] + size[1] / 2
                and self.pos.y + self.HEIGHT > center[1] - size[1] / 2)

    def knock(self, source, strength=6.0):
        away = Vector3(self.pos.x - source.x, 0, self.pos.z - source.z)
        if away.length_squared() < 1e-6:
            away = Vector3(0, 0, 1)
        away.scale_to_length(strength)
        self.vel = Vector3(away.x, 4.0, away.z)
        self.ground = None
