import math


class Bot:
    def __init__(self, pad, kind):
        self.pad, self.kind = pad, kind
        self.x, self.z = pad.x, pad.z
        self.y = pad.y + .85
        self.cooldown = 1.2
        self.hp = 2

    def update(self, game, dt):
        pad, player = self.pad, game.player
        dx, dz = player.x-self.x, player.z-self.z
        distance = max(.01, math.hypot(dx, dz))
        boost = min(1.5, .08*game.level)
        if self.kind == "patrol":
            self.x = pad.x + (pad.width/2-.45)*math.sin(game.time*(2+boost))
        elif self.kind == "hunter":
            for axis, delta, bound in (("x", dx, pad.width), ("z", dz, pad.depth)):
                center = getattr(pad, axis)
                offset = getattr(self, axis)-center + delta*(2+boost)*dt/distance
                setattr(self, axis, center+max(.4-bound/2, min(bound/2-.4, offset)))
        elif distance < 10 and abs(player.y-pad.y)<3.5:
            self.cooldown -= dt
            if self.cooldown <= 0:
                dy = player.y+.8-self.y
                scale = (5+boost)/math.hypot(distance, dy)
                game.bolts.append([self.x,self.y,self.z,dx*scale,dy*scale,dz*scale,4])
                self.cooldown = 2.4-boost*.55
        return distance < .83 and abs(player.y+.8-self.y) < 1.1
