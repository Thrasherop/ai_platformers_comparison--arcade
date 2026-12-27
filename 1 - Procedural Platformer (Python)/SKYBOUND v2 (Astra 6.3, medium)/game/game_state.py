import math
import random
from engine.camera import Camera
from .level_generator import generate, BIOMES
from .player import Player


class Game:
    def __init__(self, seed=None):
        self.seed = random.randrange(1000000) if seed is None else seed
        self.level, self.score, self.lives = 1, 0, 3
        self.load()
        self.mode = "title"

    def load(self):
        self.pads, self.bots = generate(self.seed, self.level)
        self.biome = BIOMES[(self.level-1)%len(BIOMES)]
        self.checkpoint = self.time = 0
        self.visited = {0}
        self.respawn()
        self.message("STAGE %02d   /   "%self.level+self.biome[0])

    def message(self, text):
        self.note, self.duration = text, 1.6

    def respawn(self):
        self.player = Player(self.pads[self.checkpoint])
        self.camera = Camera()
        self.anchor = self.checkpoint
        target = self.pads[self.player.ground.routes[0]]
        self.camera.yaw = math.atan2(target.x,-target.z)
        self.camera.pitch = .04
        self.hp, self.invulnerable = 3, 1
        self.cooldown = self.hit = self.duration = 0
        self.mode = "play"
        self.bolts = []
        for p in self.pads:
            p.timer = -1
        for b in self.bots:
            b.cooldown = 1.2

    def hurt(self, fatal=False):
        if self.invulnerable > 0 and not fatal:
            return
        self.hp = 0 if fatal else self.hp-1
        self.invulnerable = 1.25
        if self.hp <= 0:
            self.lives -= 1
            self.mode = "dead" if self.lives else "over"

    def at_exit(self):
        p = self.player
        end = self.pads[-1]
        return p.ground is end and math.hypot(p.x-end.x, p.z-end.z)<2

    def attack(self):
        if self.at_exit():
            self.score += 500
            self.level += 1
            self.load()
            return
        if self.cooldown > 0:
            return
        self.cooldown = .22
        p = self.player
        aim = self.camera.aim()
        closest, target = 24, None
        for bot in self.bots:
            delta = bot.x-p.x, bot.y-p.y-1.5, bot.z-p.z
            along = sum(a*b for a,b in zip(aim,delta))
            if 0 < along < closest and sum(v*v for v in delta)-along**2 < (.69+along*.015)**2:
                closest, target = along, bot
        if target:
            target.hp -= 1
            self.hit = .14
            if not target.hp:
                self.bots.remove(target)
                self.score += 100
                self.message("BOT DOWN   +100")

    def step(self, dt, forward, side):
        self.time += dt
        self.cooldown -= dt
        self.hit -= dt
        self.invulnerable -= dt
        self.duration -= dt
        for pad in self.pads:
            pad.update(dt)
        p = self.player
        p.step(dt, forward, side, self.camera.yaw, self.pads)
        if p.y < -5:
            self.hurt(True)
            return
        if p.ground:
            pad = p.ground
            index = self.pads.index(pad)
            self.anchor = index
            if index not in self.visited:
                self.score += 10
                self.visited.add(index)
            if pad.kind == "checkpoint" and self.checkpoint < index:
                self.checkpoint = index
                self.hp = 3
                self.message("CHECKPOINT   /   HEALTH RESTORED")
            if pad.kind == "spikes" and abs(p.x-pad.x)<.83 and abs(p.z-pad.z)<1.15:
                self.hurt()
            if pad.gem and math.hypot(p.x-pad.x,p.z-pad.z)<1.05:
                pad.gem = False
                self.score += 50
                self.message("CRYSTAL   +50")
        for bot in self.bots:
            if bot.update(self,dt):
                self.hurt()
        for bolt in self.bolts[:]:
            for i in range(3):
                bolt[i] += dt*bolt[i+3]
            bolt[6] -= dt
            if math.hypot(p.x-bolt[0],p.z-bolt[2]) < .5 and abs(p.y+.8-bolt[1])<.95:
                self.hurt()
                self.bolts.remove(bolt)
            elif bolt[6] <= 0:
                self.bolts.remove(bolt)
