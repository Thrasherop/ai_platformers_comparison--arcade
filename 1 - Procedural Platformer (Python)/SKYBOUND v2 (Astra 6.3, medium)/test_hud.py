import math
import unittest

import pygame as pg

from game.game_state import Game
from ui.hud import MINT, radar


class Radar(unittest.TestCase):
    def test_directions(self):
        pg.font.init()
        game = Game(0)
        game.pads[0].routes = [1]
        game.bots = []
        pad = game.pads[1]
        pad.kind = "safe"
        surface = pg.Surface((1024,576), pg.SRCALPHA)
        # Facing east, so forward is +X and right is +Z.
        game.camera.yaw = math.pi/2
        for name, x, z, expected in [
            ("ahead", 5, 0, (99,430)),
            ("behind", -5, 0, (99,488)),
            ("left", 0, -5, (70,459)),
            ("right", 0, 5, (128,459)),
        ]:
            with self.subTest(direction=name):
                pad.x, pad.z = x, z
                radar(surface, game)
                self.assertEqual(surface.get_at(expected), pg.Color(MINT))
