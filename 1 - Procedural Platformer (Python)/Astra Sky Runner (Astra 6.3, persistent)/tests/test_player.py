import math
import unittest

from game.platforms import Platform, Tile
from game.player import RUN_SPEED, STEP, Controls, Player


class Movement(unittest.TestCase):
    def setUp(self):
        self.p = Player(0, 0, 0)
        self.pads = [Platform(0, 0, 0, 0, 10, 10)]

    def step(self, n=1, **kwargs):
        events = []
        for _ in range(n):
            events.extend(self.p.step(STEP, Controls(**kwargs), self.pads))
        return events

    def test_jump_double_land(self):
        self.assertIn("jump", self.step(jump=True))
        self.step(45)
        self.assertGreater(self.p.y, 1.7)
        self.assertIn("double", self.step(jump=True))
        self.assertFalse(self.p.air_jump)
        self.assertNotIn("double", self.step(jump=True))
        self.step(42)
        self.assertGreater(self.p.y, 3.4)
        self.assertIn("land", self.step(110))
        self.assertEqual(self.p.y, 0)
        self.assertEqual(self.p.ground, 0)
        self.assertTrue(self.p.air_jump)

    def test_run_speed_and_basis(self):
        self.step(25, forward=1, right=1)
        self.assertAlmostEqual(math.hypot(self.p.vx, self.p.vz), RUN_SPEED)
        self.assertAlmostEqual(self.p.x, -self.p.z)
        self.p.camera.yaw = math.pi / 2
        self.step(25, forward=1)
        self.assertAlmostEqual(self.p.vx, RUN_SPEED)
        self.assertAlmostEqual(self.p.vz, 0)
        self.step(30)
        self.assertEqual((self.p.vx, self.p.vz), (0, 0))

    def test_edge_and_air_recovery(self):
        self.p.z = -5.2
        self.step(8, forward=1)
        self.assertIsNone(self.p.ground)
        self.assertIn("jump", self.step(jump=True))
        self.assertTrue(self.p.air_jump)
        self.p = Player(0, 0, -5.2)
        self.step(20, forward=1)
        self.assertIsNone(self.p.ground)
        self.assertIn("double", self.step(jump=True))
        self.assertFalse(self.p.air_jump)

    def test_buffered_jump(self):
        self.p = Player(0, 0.18, 0, vy=-3, ground=None, coyote=0, air_jump=False)
        self.step(jump=True)
        self.assertIn("jump", self.step(10))
        self.assertGreater(self.p.vy, 6)

    def test_no_snapping_through_floor(self):
        self.p = Player(0, -0.01, 0, vy=-0.1, ground=None, coyote=0)
        self.step(20)
        self.assertLess(self.p.y, -0.30)
        self.assertIsNone(self.p.ground)

    def test_lateral_platform_carry_and_collapse(self):
        base = self.pads[0]
        base.kind = Tile.SLIDER
        base.amplitude = 2
        for i in range(160):
            base.update(i * STEP, STEP)
            self.step()
            self.assertAlmostEqual(self.p.x, base.cx)
        base.kind = Tile.CRUMBLE
        base.dx = 0
        base.on_land()
        for i in range(230):
            base.update(i * STEP, STEP)
            self.step()
        self.assertIsNone(self.p.ground)
        self.assertFalse(base.active)
        self.assertLess(self.p.y, -0.5)
