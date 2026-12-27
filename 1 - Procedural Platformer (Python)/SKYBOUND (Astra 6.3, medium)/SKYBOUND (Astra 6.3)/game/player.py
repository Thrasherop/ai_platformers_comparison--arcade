import math

SPEED = 8
GRAVITY = 24
JUMP = 9


class Player:
    def __init__(self, pad):
        self.x, self.y, self.z = pad.x, pad.y, pad.z
        self.ground = pad
        self.vy = self.buffer = 0
        self.grace = .1
        self.jumps = 2

    def jump(self):
        self.buffer = .13

    def step(self, dt, forward, side, yaw, pads):
        if self.buffer > 0 and self.jumps:
            self.jumps -= 1
            self.buffer = self.grace = 0
            self.ground = None
            self.vy = JUMP
        self.buffer -= dt
        step = SPEED * dt / max(1, math.hypot(forward, side))
        self.x += (forward*math.sin(yaw) + side*math.cos(yaw))*step
        self.z += (side*math.sin(yaw) - forward*math.cos(yaw))*step
        old = self.y
        self.y += self.vy*dt - GRAVITY*dt*dt/2
        self.vy -= GRAVITY*dt
        self.ground = None
        if self.vy <= 0:
            for p in pads:
                if p.solid and old >= p.y >= self.y and p.contains(self.x, self.z, .14):
                    self.y, self.vy, self.ground = p.y, 0, p
                    self.jumps, self.grace = 2, .1
                    if p.kind == "fragile" and p.timer < 0:
                        p.timer = 0
                    break
        if self.ground is None:
            self.grace -= dt
            if self.grace <= 0:
                self.jumps = min(1, self.jumps)
