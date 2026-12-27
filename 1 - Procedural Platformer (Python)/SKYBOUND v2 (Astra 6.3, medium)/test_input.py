import unittest
from unittest.mock import patch
import pygame as pg

from engine.input_handler import handle
from game.game_state import Game


class Controls(unittest.TestCase):
    @patch("engine.input_handler.capture")
    @patch("pygame.event.get")
    def test_controls(self, events, capture):
        game = Game(44)

        def press(key):
            events.return_value = [pg.event.Event(pg.KEYDOWN, key=key)]
            self.assertTrue(handle(game))

        press(pg.K_RETURN)
        capture.assert_called_with(True)
        self.assertEqual(game.mode, "play")
        initial = game.camera.yaw
        events.return_value = [pg.event.Event(pg.MOUSEMOTION, rel=(100,-30)),
                               pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)]
        handle(game)
        self.assertGreater(game.camera.yaw,initial)
        self.assertGreater(game.cooldown,0)
        for count in (1,0,0):
            press(pg.K_SPACE)
            game.step(1/120,1,0)
            self.assertEqual(game.player.jumps,count)
        self.assertGreater(abs(game.player.z)+abs(game.player.x),0)
        press(pg.K_ESCAPE)
        self.assertEqual(game.mode,"pause")
        capture.assert_called_with(False)
        press(pg.K_ESCAPE)
        game.hurt(True)
        press(pg.K_r)
        self.assertEqual((game.mode,game.lives),("play",2))
        events.return_value = [pg.event.Event(pg.WINDOWFOCUSLOST)]
        handle(game)
        self.assertEqual(game.mode,"pause")
