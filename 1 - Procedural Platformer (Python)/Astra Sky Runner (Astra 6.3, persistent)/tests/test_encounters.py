import math
import unittest

from game.enemies import Enemy, Kind
from game.game_state import Game, Mode, deck_distance
from game.platforms import Platform
from game.player import STEP, Controls


class Encounters(unittest.TestCase):
    def setUp(self):
        self.g = Game(12)
        self.p = self.g.player

    def test_auto_fire_and_cooldown(self):
        g, p = self.g, self.p
        enemy = g.level.enemies[0]
        g.step(Controls())
        p.camera.aim_at(p.eye, enemy.pos)
        g.step(Controls(fire=True))
        self.assertEqual(enemy.hp, 1)
        self.assertGreater(g.hit_marker, 0)
        g.step(Controls(fire=True))
        self.assertEqual(enemy.hp, 1)
        for _ in range(19):
            p.camera.aim_at(p.eye, enemy.pos)
            g.step(Controls(fire=True))
        self.assertNotIn(enemy, g.level.enemies)
        self.assertEqual(g.score, enemy.value)
        self.assertEqual(g.kills, 1)

    def test_enemies(self):
        p = self.p
        pad = Platform(1, 0, 0, -9, 6, 6)
        patrol, turret, hunter = [Enemy.spawn(kind, pad, 0, 0) for kind in Kind]
        patrol.update(1, STEP, pad, p)
        self.assertGreater(patrol.x, 1.85)
        previous = math.dist(p.center, hunter.pos)
        hunter.update(1, STEP, pad, p)
        self.assertLess(math.dist(p.center, hunter.pos), previous)
        bolt = turret.update(1, 1.7, pad, p)
        self.assertIsNotNone(bolt)
        self.assertGreater(bolt.vz, 0)
        self.g.bolts.append(bolt)
        for _ in range(210):
            self.g.step(Controls())
        self.assertEqual(p.shield, 2)
        self.assertFalse(self.g.bolts)

    def test_firing_respects_cover(self):
        pad = Platform(1, 0, 1, -3, 4, 4)
        self.assertAlmostEqual(deck_distance((0, 0.4, 0), (0, 0, -1), [pad], 34), 1)
        self.assertEqual(deck_distance((3, 0.4, 0), (0, 0, -1), [pad], 34), 34)

    def test_traps_and_immunity(self):
        g, p = self.g, self.p
        pad = g.level.pads[5]
        p.x, p.y, p.z = pad.x + pad.side, pad.y, pad.z
        p.ground = p.last_pad = pad.index
        for _ in range(50):
            g.step(Controls())
        self.assertEqual(p.shield, 2)
        self.assertGreater(p.immunity, 0)
        for _ in range(400):
            g.step(Controls())
        self.assertEqual(g.lives, 2)
        self.assertEqual(g.mode, Mode.DEAD)
        self.assertEqual(g.death_cause, "Spikes")
        laser = g.level.pads[10]
        laser.laser_phase = 1.0
        self.assertTrue(laser.hazard_at(laser.x, laser.y, laser.z))
        self.assertIsNone(laser.hazard_at(laser.x, laser.y + 1, laser.z))
        laser.laser_phase = 2.0
        self.assertIsNone(laser.hazard_at(laser.x, laser.y, laser.z))
