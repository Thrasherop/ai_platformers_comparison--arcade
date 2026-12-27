import math
import unittest
from itertools import pairwise

from game.game_state import Game, Mode
from game.level_generator import Biome, generate_level
from game.platforms import Trap
from game.player import Controls
from tests.playthrough import drive


class Courses(unittest.TestCase):
    def test_first_jump_timing(self):
        for seed in (0, 1, 63, 311):
            for delay in (0, 10, 20, 30, 40, 50, 58):
                g = Game(seed)
                for frame in range(delay + 145):
                    g.step(Controls(forward=1, jump=frame == delay))
                    if g.player.ground == 1:
                        break
                self.assertEqual(g.player.ground, 1, (seed, delay))

    def test_deterministic(self):
        level = generate_level(919, 3)
        self.assertEqual(level, generate_level(919, 3))
        self.assertNotEqual(level.pads, generate_level(20, 3).pads)
        self.assertEqual([generate_level(901, n).biome for n in range(1, 5)], list(Biome))

    def test_bounds(self):
        for seed in range(60):
            for n in (1, 2, 3, 5, 10, 24, 100, 1500):
                level = generate_level(seed, n)
                longs = [p.index for p in level.pads if p.long_jump]
                self.assertEqual(len(longs), min(6, 2 + (n - 1) // 4))
                self.assertTrue(all(y - x >= 3 for x, y in pairwise(longs)))
                self.assertEqual(len(level.shards), len(level.pads) - 2)
                self.assertEqual(len({e.platform for e in level.enemies}), len(level.enemies))
                for i, (a, b) in enumerate(pairwise(level.pads)):
                    self.assertEqual(i, a.index)
                    gap = a.front - b.back
                    self.assertGreater(gap, 0)
                    self.assertEqual(gap > 6.6, a.long_jump)
                    self.assertLess(abs(b.y - a.y), 1.43)
                    dx = abs(a.x - b.x) + a.amplitude + b.amplitude
                    self.assertLess(math.hypot(dx, gap + 1.5), 10.6)
                    self.assertIsNone(b.hazard_at(b.lane_x, b.y, b.lane_z))
                    if b.trap == Trap.SPIKES:
                        self.assertIsNone(b.hazard_at(b.lane_x, b.y, b.z))
                        self.assertTrue(b.hazard_at(b.x + b.side, b.y, b.z))

    def test_completion_using_controls(self):
        g = Game(63)
        for n in range(1, 5):
            self.assertEqual(g.level.number, n)
            drive(g)
            self.assertEqual(g.mode, Mode.CLEAR)
            self.assertEqual(g.furthest, len(g.level.pads) - 1)
            self.assertGreater(g.collected, 0)
            self.assertGreater(g.kills, 0)
            self.assertGreaterEqual(g.score, g.banked + 500)
            previous = g.score
            g.advance()
            self.assertEqual(g.score, previous)
            self.assertEqual(g.mode, Mode.PLAY)
