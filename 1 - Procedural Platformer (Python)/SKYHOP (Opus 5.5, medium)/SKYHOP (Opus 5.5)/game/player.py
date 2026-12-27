"""Player controller and physics."""
import math

from game.platforms import aabb_overlap


class Player:
    HALF_WIDTH = 0.3
    HEIGHT = 1.8
    EYE_HEIGHT = 1.6
    SPEED = 7.0
    GROUND_ACCEL = 60.0
    AIR_ACCEL = 20.0
    JUMP_VELOCITY = 9.0
    DOUBLE_JUMP_VELOCITY = 8.5
    GRAVITY = 25.0
    MAX_FALL = 45.0
    COYOTE_TIME = 0.1
    JUMP_BUFFER = 0.12
    MAX_HEALTH = 100
    INVULN_TIME = 1.0
    FIRE_COOLDOWN = 0.3

    def __init__(self, spawn):
        self.position = list(spawn)   # feet (bottom center)
        self.velocity = [0.0, 0.0, 0.0]
        self.on_ground = False
        self.ground = None
        self.air_jumps = 1
        self.coyote = 0.0
        self.jump_buffer = 0.0
        self.health = self.MAX_HEALTH
        self.invuln = 0.0
        self.fire_cooldown = 0.0
        self.alive = True

    # ----------------------------------------------------------------- shape
    def aabb(self):
        x, y, z = self.position
        h = self.HALF_WIDTH
        return (x - h, y, z - h, x + h, y + self.HEIGHT, z + h)

    def eye(self):
        return (self.position[0], self.position[1] + self.EYE_HEIGHT, self.position[2])

    def center(self):
        return (self.position[0], self.position[1] + self.HEIGHT / 2, self.position[2])

    # ---------------------------------------------------------------- damage
    def take_damage(self, amount, knock=None):
        if self.invuln > 0.0 or not self.alive:
            return False
        self.health -= amount
        self.invuln = self.INVULN_TIME
        if knock is not None:
            self.velocity[0] = knock[0]
            self.velocity[1] = max(self.velocity[1], knock[1])
            self.velocity[2] = knock[2]
            self.on_ground = False
            self.ground = None
        if self.health <= 0:
            self.health = 0
            self.alive = False
        return True

    # --------------------------------------------------------------- physics
    def update(self, dt, wish, jump_pressed, solids, friction=1.0):
        """wish: (x, z) desired horizontal direction (length <= 1).
        solids: list of (aabb, platform). Returns list of event names."""
        events = []
        self.invuln = max(0.0, self.invuln - dt)
        self.fire_cooldown = max(0.0, self.fire_cooldown - dt)
        self.coyote -= dt
        self.jump_buffer -= dt
        if jump_pressed:
            self.jump_buffer = self.JUMP_BUFFER

        # ride moving platforms
        if self.on_ground and self.ground is not None:
            d = self.ground.delta
            self.position[0] += d[0]
            self.position[1] += d[1]
            self.position[2] += d[2]

        # horizontal acceleration toward desired velocity
        accel = (self.GROUND_ACCEL * friction) if self.on_ground else self.AIR_ACCEL
        tx, tz = wish[0] * self.SPEED, wish[1] * self.SPEED
        dx, dz = tx - self.velocity[0], tz - self.velocity[2]
        dist = math.hypot(dx, dz)
        step = accel * dt
        if dist <= step or dist == 0.0:
            self.velocity[0], self.velocity[2] = tx, tz
        else:
            self.velocity[0] += dx / dist * step
            self.velocity[2] += dz / dist * step

        # jumping (with coyote time, jump buffering and one air jump)
        if self.jump_buffer > 0.0:
            if self.on_ground or self.coyote > 0.0:
                self.velocity[1] = self.JUMP_VELOCITY
                self.on_ground = False
                self.ground = None
                self.coyote = 0.0
                self.jump_buffer = 0.0
                self.air_jumps = 1
                events.append("jump")
            elif self.air_jumps > 0:
                self.velocity[1] = self.DOUBLE_JUMP_VELOCITY
                self.air_jumps -= 1
                self.jump_buffer = 0.0
                events.append("double_jump")

        self.velocity[1] = max(self.velocity[1] - self.GRAVITY * dt, -self.MAX_FALL)

        # move one axis at a time and resolve collisions
        was_on_ground = self.on_ground
        self.on_ground = False
        h = self.HALF_WIDTH
        for axis in (0, 2):
            move = self.velocity[axis] * dt
            if move == 0.0:
                continue
            self.position[axis] += move
            box = self.aabb()
            for a, plat in solids:
                if aabb_overlap(box, a):
                    if move > 0:
                        self.position[axis] = a[axis] - h - 1e-4
                    else:
                        self.position[axis] = a[axis + 3] + h + 1e-4
                    self.velocity[axis] = 0.0
                    box = self.aabb()

        self.position[1] += self.velocity[1] * dt
        box = self.aabb()
        landed_on = None
        for a, plat in solids:
            if aabb_overlap(box, a):
                if self.velocity[1] <= 0:
                    self.position[1] = a[4]
                    self.velocity[1] = 0.0
                    self.on_ground = True
                    self.ground = plat
                    landed_on = plat
                else:
                    self.position[1] = a[1] - self.HEIGHT - 1e-4
                    self.velocity[1] = 0.0
                box = self.aabb()

        if self.on_ground:
            self.coyote = self.COYOTE_TIME
            self.air_jumps = 1
            if not was_on_ground:
                events.append("land")
            if landed_on is not None:
                result = landed_on.on_player_land(self)
                if result:
                    events.append(result)
        else:
            self.ground = None
        return events
