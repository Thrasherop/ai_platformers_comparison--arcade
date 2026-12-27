import unittest
import math
from game.game_state import Game
from game.level_generator import generate
from game.player import Player

DT = 1/120


class Gameplay(unittest.TestCase):
    def test_routes(self):
        for seed in range(12):
            for level in (1, 2, 5, 10, 14, 21, 100):
                pads, _ = generate(seed,level)
                for a,b in zip(pads,pads[1:]):
                    player = Player(a)
                    player.z -= a.depth/2-.45
                    target_x = b.x + (1.33 if b.kind=="spikes" else 0)
                    target_z = b.z + b.depth/2-.75
                    player.jump()
                    for frame in range(200):
                        if frame==45:
                            player.jump()
                        dx = target_x-player.x
                        dz = target_z-player.z
                        player.step(DT,int(math.hypot(dx,dz)>.04),0,math.atan2(dx,-dz),[a,b])
                        if player.ground:
                            break
                    self.assertIs(player.ground,b, (seed,level,a,b))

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
        g.player = Player(g.pads[3])
        g.step(DT,0,0)
        self.assertEqual(g.hp,2)
        g.player = Player(g.pads[4])
        for _ in range(210):
            g.step(DT,0,0)
        self.assertFalse(g.pads[4].solid)
        self.assertIsNone(g.player.ground)


if __name__=="__main__":
    unittest.main()
