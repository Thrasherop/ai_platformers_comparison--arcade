import unittest
import math
from game.game_state import Game
from game.level_generator import generate
from game.player import Player

DT = 1/120


class Gameplay(unittest.TestCase):
    def cross(self, game, target):
        # Walk one metre toward the edge, then jump at full speed.
        player = game.player
        for frame in range(-15,180):
            if frame in (0,45):
                player.jump()
            dx,dz = target.x-player.x,target.z-player.z
            game.camera.yaw = math.atan2(dx,-dz)
            game.step(DT,int(math.hypot(dx,dz)>.04),0)
            if frame>0 and player.ground:
                break
        self.assertIs(player.ground,target)

    def test_climb_with_enemies(self):
        for seed in range(4):
            for level in (1,5,20):
                g = Game(seed)
                g.level = level
                g.load()
                hostile = [b.pad for b in g.bots]
                def climb(i):
                    if i == len(g.pads)-1:
                        return [i]
                    for j in g.pads[i].routes:
                        pad = g.pads[j]
                        if pad.kind in ("fragile","spikes") or pad in hostile:
                            continue
                        path = climb(j)
                        if path:
                            return [i]+path
                path = climb(0)
                self.assertTrue(path)
                for j in path[1:]:
                    self.cross(g,g.pads[j])
                    self.assertEqual(g.mode,"play")
                self.assertTrue(g.at_exit())
                self.assertEqual(g.lives,3)
                g.attack()
                self.assertEqual(g.level,level+1)

    def test_routes(self):
        for seed in range(6):
            for level in (1, 2, 5, 10, 14, 21, 100):
                pads, _ = generate(seed,level)
                self.assertGreater(pads[-1].y,20)
                self.assertEqual(len(pads[0].routes),3)
                reached = {0}
                for i,pad in enumerate(pads[:-1]):
                    self.assertIn(i,reached)
                    self.assertTrue(pad.routes)
                    reached.update(pad.routes)
                self.assertEqual(len(reached),len(pads))
                for a,b in ((a,pads[j]) for a in pads for j in a.routes):
                    self.assertTrue(2 < b.y-a.y < 3)
                    player = Player(a)
                    yaw = math.atan2(b.x-a.x,a.z-b.z)
                    player.x += math.sin(yaw)
                    player.z -= math.cos(yaw)
                    target_x,target_z = b.x,b.z
                    player.jump()
                    for frame in range(200):
                        if frame==45:
                            player.jump()
                        dx = target_x-player.x
                        dz = target_z-player.z
                        player.step(DT,int(math.hypot(dx,dz)>.04),0,math.atan2(dx,-dz),pads)
                        if player.ground:
                            break
                    self.assertIs(player.ground,b, (seed,level,a,b))

    def test_recovery_and_scoring(self):
        g = Game(41)
        g.mode = "play"
        pad = g.pads[1]
        g.player = Player(pad)
        g.player.y += 4
        g.player.ground = None
        for _ in range(90):
            g.step(DT,0,0)
        self.assertIs(g.player.ground,pad)
        self.assertEqual(g.lives,3)
        score = g.score
        g.player = Player(g.pads[0])
        g.step(DT,0,0)
        g.player = Player(pad)
        g.step(DT,0,0)
        self.assertEqual(g.score,score)

    def test_checkpoint(self):
        g = Game(12)
        g.mode = "play"
        cp = next(p for p in g.pads if p.kind=="checkpoint")
        g.player = Player(cp)
        g.step(DT,0,0)
        for remaining in (2,1,0):
            g.player.y = -100
            g.step(DT,0,0)
            self.assertEqual(g.lives,remaining)
            if remaining:
                self.assertEqual(g.mode,"dead")
                g.respawn()
                self.assertIs(g.player.ground,cp)
        self.assertEqual(g.mode,"over")

    def test_combat_exit(self):
        g = Game(21)
        g.mode = "play"
        b = g.bots[0]
        g.player = Player(b.pad)
        g.player.z += 2
        g.camera.yaw = 0
        g.camera.pitch = math.atan2(-.65,2)
        g.attack()
        g.attack()
        self.assertEqual(b.hp,1)
        g.cooldown = 0
        g.attack()
        self.assertNotIn(b,g.bots)
        self.assertEqual(g.score,100)
        g.player = Player(g.pads[-1])
        g.attack()
        self.assertEqual((g.level,g.score),(2,600))

    def test_traps(self):
        g = Game(9)
        g.mode = "play"
        g.invulnerable = 0
        g.player = Player(next(p for p in g.pads if p.kind=="spikes"))
        g.step(DT,0,0)
        self.assertEqual(g.hp,2)
        fragile = next(p for p in g.pads if p.kind=="fragile")
        g.player = Player(fragile)
        for _ in range(210):
            g.step(DT,0,0)
        self.assertFalse(fragile.solid)
        self.assertIsNone(g.player.ground)


if __name__=="__main__":
    unittest.main()
