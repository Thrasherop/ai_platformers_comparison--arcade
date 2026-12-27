import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from engine.profile import Profile
from game.game_state import Game, Mode
from game.level_generator import generate_level
from game.player import Controls


class Progress(unittest.TestCase):
    def test_pause_freezes_world(self):
        g = Game(12)
        original = generate_level(g.seed, 1)
        g.toggle_pause()
        g.step(Controls(forward=1, jump=True, fire=True))
        self.assertEqual(g.mode, Mode.PAUSE)
        self.assertEqual(g.level, original)
        self.assertEqual(g.elapsed, 0)
        self.assertFalse(g.events)

    def test_shards_and_rollback(self):
        g = Game(12)
        p = g.player
        pad = g.level.pads[1]
        p.x, p.y, p.z = pad.x, pad.y, pad.z
        p.ground = p.last_pad = 1
        for _ in range(16):
            g.step(Controls())
        self.assertEqual(g.score, 125)
        self.assertEqual(g.collected, 1)
        p.y = -12
        g.step(Controls())
        g.restart()
        self.assertEqual(g.lives, 2)
        self.assertEqual(g.score, 0)
        self.assertEqual(g.level, generate_level(g.seed, 1))

    def test_gate_and_lives(self):
        g = Game(12)
        g.lives = 2
        x, y, z = g.level.exit
        p = g.player
        p.x, p.y, p.z = x, y, z + 2.9
        p.ground = len(g.level.pads) - 1
        g.step(Controls())
        self.assertEqual(g.mode, Mode.PLAY)
        g.step(Controls(fire=True))
        self.assertEqual(g.mode, Mode.CLEAR)
        self.assertEqual(g.lives, 3)
        bank = g.score
        g.advance()
        for life in (2, 1, 0):
            g.player.y = -30
            g.step(Controls())
            g.step(Controls())
            self.assertEqual(g.lives, life)
            self.assertEqual(g.mode, Mode.DEAD if life else Mode.OVER)
            g.restart()
            self.assertEqual(g.level.number, 2 if life else 1)
            self.assertEqual(g.score, bank if life else 0)
        self.assertEqual(g.lives, 3)

    def test_profile(self):
        out = Path(__file__).resolve().parents[1] / ".test-output"
        out.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=out) as temp:
            path = Path(temp) / "profile.json"
            self.assertEqual(Profile.load(path), Profile())
            path.write_text("invalid", encoding="utf-8")
            self.assertEqual(Profile.load(path), Profile())
            path.write_text('{"volume": -5, "fov": 456, "best_level": true}', encoding="utf-8")
            p = Profile.load(path)
            self.assertEqual((p.volume, p.fov, p.best_level), (0, 95, 1))
            p.high_score = 31337
            self.assertTrue(p.save(path))
            self.assertEqual(Profile.load(path), p)
