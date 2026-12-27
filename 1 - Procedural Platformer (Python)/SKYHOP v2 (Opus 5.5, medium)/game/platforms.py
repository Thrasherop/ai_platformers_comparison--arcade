"""Platform types and environmental hazards."""
import math


def make_aabb(center, size):
    cx, cy, cz = center
    hx, hy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    return (cx - hx, cy - hy, cz - hz, cx + hx, cy + hy, cz + hz)


def aabb_overlap(a, b, eps=1e-4):
    return (a[0] < b[3] - eps and a[3] > b[0] + eps and
            a[1] < b[4] - eps and a[4] > b[1] + eps and
            a[2] < b[5] - eps and a[5] > b[2] + eps)


def point_in_aabb(p, a):
    return a[0] <= p[0] <= a[3] and a[1] <= p[1] <= a[4] and a[2] <= p[2] <= a[5]


def shade(color, f):
    return (min(1.0, color[0] * f), min(1.0, color[1] * f), min(1.0, color[2] * f))


# Platform kinds that never move (baked into the static mesh)
STATIC_KINDS = ("static", "start", "exit")

KIND_TINT = {
    "moving": (0.35, 0.55, 0.95),
    "vertical": (0.30, 0.80, 0.85),
    "crumble": (0.62, 0.45, 0.30),
    "bounce": (0.95, 0.85, 0.20),
}


class Platform:
    """A solid box the player can stand on.

    kinds:
      static   - never moves
      start    - spawn platform
      exit     - final platform with the portal
      moving   - slides back and forth along X or Z (carries the player)
      vertical - lift: rises and sinks (carries the player up)
      crumble  - starts shaking when stepped on, falls, respawns later
      bounce   - launches the player high into the air
    """

    CRUMBLE_DELAY = 0.9
    CRUMBLE_RESPAWN = 4.0
    BOUNCE_VELOCITY = 17.0

    def __init__(self, kind, center, size, color, amplitude=0.0, speed=1.0, phase=0.0, axis=0):
        self.kind = kind
        self.axis = axis            # 0 = X, 2 = Z for "moving" platforms
        self.checkpoint = False
        self.base = list(center)
        self.center = list(center)
        self.size = tuple(size)
        self.color = color
        self.amplitude = amplitude
        self.speed = speed
        self.phase = phase
        self.delta = [0.0, 0.0, 0.0]
        self.solid = True
        self.crumble_timer = None
        self.respawn_timer = 0.0
        self.fall_velocity = 0.0

    @property
    def top(self):
        return self.center[1] + self.size[1] / 2.0

    @property
    def base_top(self):
        return self.base[1] + self.size[1] / 2.0

    @property
    def max_top(self):
        """Highest the top surface ever gets (lifts)."""
        return self.base_top + (self.amplitude if self.kind == "vertical" else 0.0)

    @property
    def min_top(self):
        return self.base_top - (self.amplitude if self.kind == "vertical" else 0.0)

    def swept_aabb(self):
        """Box covering every position this platform can occupy."""
        a = list(make_aabb(self.base, self.size))
        if self.kind == "moving":
            a[self.axis] -= self.amplitude
            a[self.axis + 3] += self.amplitude
        elif self.kind == "vertical":
            a[1] -= self.amplitude
            a[4] += self.amplitude
        return tuple(a)

    def set_phase_position(self, s):
        """Place a mover at a point of its cycle (s in -1..1); used by tests."""
        self.reset()
        if self.kind == "moving":
            self.center[self.axis] = self.base[self.axis] + self.amplitude * s
        elif self.kind == "vertical":
            self.center[1] = self.base[1] + self.amplitude * s

    @property
    def is_static(self):
        return self.kind in STATIC_KINDS

    def aabb(self):
        return make_aabb(self.center, self.size)

    def reset(self):
        self.center = list(self.base)
        self.solid = True
        self.crumble_timer = None
        self.fall_velocity = 0.0

    def update(self, dt, t):
        old = list(self.center)
        if self.kind == "moving":
            self.center[self.axis] = self.base[self.axis] + self.amplitude * math.sin(t * self.speed + self.phase)
        elif self.kind == "vertical":
            self.center[1] = self.base[1] + self.amplitude * math.sin(t * self.speed + self.phase)
        elif self.kind == "crumble":
            if self.crumble_timer is not None:
                self.crumble_timer -= dt
                if self.solid and self.crumble_timer <= 0.0:
                    self.solid = False
                if not self.solid:
                    self.fall_velocity += 22.0 * dt
                    self.center[1] -= self.fall_velocity * dt
                    self.respawn_timer -= dt
                    if self.respawn_timer <= 0.0:
                        self.reset()
        self.delta = [self.center[i] - old[i] for i in range(3)]

    def on_player_land(self, player):
        if self.kind == "crumble" and self.crumble_timer is None:
            self.crumble_timer = self.CRUMBLE_DELAY
            self.respawn_timer = self.CRUMBLE_DELAY + self.CRUMBLE_RESPAWN
            return "crumble"
        if self.kind == "bounce":
            player.velocity[1] = self.BOUNCE_VELOCITY
            player.on_ground = False
            player.ground = None
            player.air_jumps = 1
            return "bounce"
        return None

    def render_flag(self, batch, reached):
        """Checkpoint flag in a corner of the platform (drawn every frame)."""
        c = self.center
        px, pz = c[0] - self.size[0] / 2 + 0.4, c[2] - self.size[2] / 2 + 0.4
        batch.add((px, self.top + 1.25, pz), (0.12, 2.5, 0.12), (0.9, 0.9, 0.9))
        batch.add((px + 0.45, self.top + 2.2, pz), (0.8, 0.5, 0.05),
                  (0.2, 1.0, 0.4) if reached else (1.0, 0.3, 0.3), 0.8 if reached else 0.3)

    def render(self, batch, t):
        c = list(self.center)
        color = self.color
        if self.kind == "crumble" and self.crumble_timer is not None and self.solid:
            c[0] += math.sin(t * 70.0) * 0.06
            c[2] += math.cos(t * 53.0) * 0.06
            color = shade(color, 1.25)
        batch.add(tuple(c), self.size, color)
        if self.kind == "bounce":
            pad = (self.size[0] * 0.7, 0.12, self.size[2] * 0.7)
            pulse = 0.5 + 0.3 * math.sin(t * 6.0)
            batch.add((c[0], self.top + 0.06, c[2]), pad, (1.0, 0.95, 0.3), pulse)
        if self.kind in ("moving", "vertical"):
            # glowing stripe on the side so movers stand out
            batch.add((c[0], c[1], c[2]), (self.size[0] + 0.04, 0.15, self.size[2] + 0.04),
                      KIND_TINT[self.kind], 0.7)


class Spikes:
    """Bed of spikes on top of a platform. Hurts and bounces the player."""
    damage = 34

    def __init__(self, platform, x0, x1, z0, z1):
        self.platform = platform
        top = platform.top
        self.box = (x0, top, z0, x1, top + 0.6, z1)

    def active(self, t):
        return True

    def aabb(self, t):
        return self.box

    def render(self, batch, t):
        x0, y0, z0, x1, _, z1 = self.box
        batch.add(((x0 + x1) / 2, y0 + 0.04, (z0 + z1) / 2), (x1 - x0, 0.08, z1 - z0), (0.25, 0.22, 0.22))
        nx = max(1, int((x1 - x0) / 0.5))
        nz = max(1, int((z1 - z0) / 0.5))
        sx = (x1 - x0) / nx
        sz = (z1 - z0) / nz
        for i in range(nx):
            for j in range(nz):
                cx = x0 + sx * (i + 0.5)
                cz = z0 + sz * (j + 0.5)
                batch.add((cx, y0 + 0.25, cz), (0.18, 0.5, 0.18), (0.75, 0.75, 0.8), 0.0, 0.785)
                batch.add((cx, y0 + 0.55, cz), (0.07, 0.12, 0.07), (0.9, 0.15, 0.15), 0.6)


class LaserGate:
    """A wall of energy across a platform that switches on and off."""
    damage = 34

    def __init__(self, platform, z, period, on_time, phase):
        self.platform = platform
        a = platform.aabb()
        self.x0, self.x1 = a[0], a[3]
        self.y0 = platform.top
        self.z = z
        self.period = period
        self.on_time = on_time
        self.phase = phase

    def _cycle(self, t):
        return (t + self.phase) % self.period

    def active(self, t):
        return self._cycle(t) < self.on_time

    def warning(self, t):
        return self._cycle(t) > self.period - 0.5

    def aabb(self, t):
        return (self.x0, self.y0, self.z - 0.1, self.x1, self.y0 + 4.0, self.z + 0.1)

    def render(self, batch, t):
        w = self.x1 - self.x0
        cx = (self.x0 + self.x1) / 2
        for px in (self.x0 + 0.15, self.x1 - 0.15):
            batch.add((px, self.y0 + 2.1, self.z), (0.3, 4.2, 0.3), (0.3, 0.3, 0.35))
        if self.active(t):
            flick = 0.8 + 0.2 * math.sin(t * 40.0)
            for k in range(5):
                batch.add((cx, self.y0 + 0.4 + k * 0.8, self.z), (w - 0.3, 0.12, 0.08), (1.0, 0.1, 0.1), flick)
        elif self.warning(t):
            for k in range(5):
                batch.add((cx, self.y0 + 0.4 + k * 0.8, self.z), (w - 0.3, 0.04, 0.04), (1.0, 0.6, 0.2), 0.8)
