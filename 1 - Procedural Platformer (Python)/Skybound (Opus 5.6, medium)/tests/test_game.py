"""Run with: python -m unittest tests.test_game"""
import tempfile
import unittest
from pathlib import Path

import pygame
from pygame import Vector3

import main as game_main
from game.enemies import Charger, Crawler, Flyer, Hopper, Projectile, Turret
from game.game_state import STEP, GameState, Mode, SaveData
from game.hazards import Crusher, FlameJet, LaserArm, Saw, Spikes
from game.level_generator import generate, validate
from game.platforms import CrumblingPlatform, Platform
from game.player import reach
from tests.bot import play


def arena(size=(20, 1, 20)):
    """A state with one empty platform and a far-away second one."""
    g = GameState()
    g.new_run(1, 1)
    lv = g.level
    lv.path = [Platform((0, -.5, 0), size), Platform((0, -.5, -200), (4, 1, 4))]
    lv.perches, lv.barriers, lv.enemies, lv.hazards, lv.items, lv.chests = [], [], [], [], [], []
    g.player.place((0, 0, 0))
    run(g, .1)
    return g


def run(g, seconds, move=(0, 0), yaw=0.0, jump_at=()):
    steps = {round(t / STEP) for t in jump_at}
    for i in range(round(seconds / STEP)):
        if g.mode is Mode.PLAYING:
            g.step(move, yaw, i in steps)


class Movement(unittest.TestCase):
    def test_walk_speed_and_directions(self):
        for move, expect in (((0, 1), (0, -1)), ((0, -1), (0, 1)), ((1, 0), (1, 0)), ((-1, 0), (-1, 0))):
            g = arena()
            run(g, 1, move)
            self.assertAlmostEqual(g.player.pos.x, expect[0] * 7.6, delta=.4)
            self.assertAlmostEqual(g.player.pos.z, expect[1] * 7.6, delta=.4)

    def test_jump_heights_and_no_triple_jump(self):
        def height(jumps):
            g, best = arena(), 0
            for i in range(200):
                g.step((0, 0), 0, i * STEP in jumps)
                best = max(best, g.player.pos.y)
            return best
        single, double, triple = height([0]), height([0, 45 * STEP]), height([0, 45 * STEP, 90 * STEP])
        self.assertAlmostEqual(single, 1.7, delta=.15)
        self.assertGreater(double, 3)
        self.assertAlmostEqual(double, triple, delta=.01)

    def test_reach_formula_matches_the_simulation(self):
        for dy in (-1.5, 0, 1.5, 2.0):
            g = arena((40, 1, 40))
            g.level.path[1] = Platform((0, dy - .5, -60), (400, 1, 4))
            p = g.player
            run(g, .5, (0, 1))
            start, i = p.pos.z, 0
            while i < 46 or p.pos.y >= dy or p.vel.y > 0:
                g.level.path[0].pos.y = -50     # nothing to land on
                g.step((0, 1), 0, i in (0, 44))
                i += 1
            self.assertGreaterEqual(start - p.pos.z, reach(dy) * .97)

    def test_fall_costs_a_heart_and_respawns(self):
        g = arena()
        g.respawn_at = Vector3(1, 0, 1)
        g.player.place((15, 0, 0))
        run(g, 1.3)
        self.assertEqual((g.player.hearts, g.falls), (2, 1))
        self.assertLess((g.player.pos - Vector3(1, 0, 1)).length(), .1)

    def test_crumbling_platform_drops_and_returns(self):
        g = arena()
        c = g.level.path[0] = CrumblingPlatform((0, -.5, 0), (4, 1, 4))
        run(g, .5)
        self.assertTrue(c.solid)
        run(g, .6)
        self.assertFalse(c.solid)
        run(g, 3)
        self.assertTrue(c.solid)


class Combat(unittest.TestCase):
    def test_every_enemy_hurts_and_can_be_killed(self):
        for cls in (Crawler, Hopper, Charger, Flyer, Turret):
            g = arena()
            e = cls(g.level.path[0], Vector3(0, 1.4, -5))
            g.level.enemies = [e]
            for _ in range(1600):
                if isinstance(e, Crawler):       # it ignores the player: walk into it
                    g.player.pos.x, g.player.pos.z = e.pos.x, e.pos.z + .6
                g.step((0, 0), 0, False)
            self.assertLess(g.player.hearts, 3, cls.__name__)
            g = arena()
            e = cls(g.level.path[0], Vector3(0, 1.4, -2))
            g.level.enemies = [e]
            g.player.god = True
            for _ in range(600):
                g.attack((e.pos - g.player.eye).normalize())
                g.step((0, 0), 0, False)
            self.assertFalse(e.alive, cls.__name__)
            self.assertEqual((g.kills, g.score), (1, cls.points))

    def test_stomp(self):
        g = arena()
        e = Crawler(g.level.path[0], Vector3(0, 0, 0), speed=0)
        g.level.enemies = [e]
        g.player.place((0, 3, 0))
        run(g, .5)
        self.assertFalse(e.alive)
        self.assertEqual(g.player.hearts, 3)

    def test_deflected_shot_hits_the_turret(self):
        g = arena()
        t = Turret(g.level.path[0], Vector3(0, 0, -8), cooldown=99)
        g.level.enemies = [t]
        g.level.projectiles = [Projectile(Vector3(0, 1.4, -2.5), Vector3(0, 0, 9))]
        g.attack(Vector3(0, 0, -1))
        run(g, 1)
        self.assertFalse(t.alive)
        self.assertEqual(g.player.hearts, 3)

    def test_hazards_hurt_but_can_be_passed(self):
        makers = {"spikes": lambda p: Spikes(p, 0), "timed": lambda p: Spikes(p, 0, True),
                  "flame": lambda p: FlameJet(p, 0, 0), "saw": lambda p: Saw(p, 0),
                  "laser": lambda p: LaserArm(p, 0, 3), "crusher": lambda p: Crusher(p, 0)}
        for name, make in makers.items():
            g = arena((4.4, 1, 20))
            g.level.hazards = [make(g.level.path[0])]
            run(g, 5)       # standing in it
            self.assertLess(g.player.hearts, 3, name)

            def crossing(delay, jump):
                g = arena((4.4, 1, 20))
                g.level.hazards = [make(g.level.path[0])]
                g.player.place((0, 0, 5))
                run(g, delay)
                run(g, 1.2, (0, 1), jump_at=[jump] if jump else [])
                return g.player.hearts == 3 and g.player.pos.z < -2
            self.assertTrue(any(crossing(d / 5, j) for d in range(20) for j in (None, .35)), name)

    def test_dying_restarting_and_game_over(self):
        g = arena()
        for lives in (2, 1, 0):
            g.score += 70
            g.player.hearts, g.player.invulnerable = 1, 0
            g.hurt_player(1)
            self.assertEqual(g.lives, lives)
            self.assertIs(g.mode, Mode.DEAD if lives else Mode.GAME_OVER)
            if lives:
                g.restart_level()
                self.assertEqual((g.mode, g.score, g.player.hearts), (Mode.PLAYING, 0, 3))


class Levels(unittest.TestCase):
    def test_generated_levels_are_valid_and_repeatable(self):
        for number in range(1, 26):
            for seed in range(4):
                level = generate(number, seed)
                self.assertEqual(validate(level), [])
                again = generate(number, seed)
                self.assertEqual([tuple(p.pos) for p in level.path], [tuple(p.pos) for p in again.path])

    def test_difficulty_grows(self):
        def danger(n):
            return sum(len(v.enemies) + len(v.hazards) for v in (generate(n, s) for s in range(12)))
        self.assertLess(danger(1) * 1.5, danger(6))
        self.assertLess(danger(6), danger(15))

    def test_bot_finishes_levels(self):
        for number in range(1, 11):
            g, bot = play(number, 1)
            self.assertIs(g.mode, Mode.LEVEL_COMPLETE, f"level {number}, stuck at {bot.index}")


class Application(unittest.TestCase):
    """The real program with a hidden window and synthetic input events."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.save_path = Path(self.dir.name) / "save.json"
        self.app = game_main.App(seed=1, save=SaveData(self.save_path), flags=pygame.HIDDEN)
        self.app.audio.sounds.clear()
        # The hidden window must not take the real mouse.
        self.app.input.set_captured = lambda on: setattr(self.app.input, "captured", on)
        self.frames()

    def tearDown(self):
        pygame.quit()
        self.dir.cleanup()

    def frames(self, n=1):
        for _ in range(n):
            self.app.frame(1 / 60)

    def key(self, key, hold=1):
        pygame.event.post(pygame.Event(pygame.KEYDOWN, key=key))
        self.frames(hold)
        pygame.event.post(pygame.Event(pygame.KEYUP, key=key))
        self.frames()

    def test_a_session(self):
        app = self.app
        s = app.state
        self.assertIs(s.mode, Mode.MENU)
        x, y, w, h = app.menu.rows[0]
        k = app.renderer.ui_scale
        pygame.event.post(pygame.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(int((x + w / 2) * k), int((y + h / 2) * k))))
        self.frames(2)
        self.assertIs(s.mode, Mode.PLAYING)
        self.assertTrue(app.input.captured)

        z = s.player.pos.z
        self.key(pygame.K_w, 15)
        self.assertLess(s.player.pos.z, z - 1)
        self.key(pygame.K_SPACE)
        self.frames(5)
        self.assertGreater(s.player.pos.y, .5)
        yaw = app.camera.yaw
        pygame.event.post(pygame.Event(pygame.MOUSEMOTION, rel=(100, 0), pos=(5, 5), buttons=(0, 0, 0)))
        self.frames()
        self.assertAlmostEqual(app.camera.yaw - yaw, .22, delta=.01)
        pygame.event.post(pygame.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(5, 5)))
        self.frames()
        self.assertGreater(s.player.attack_timer, 0)

        self.key(pygame.K_ESCAPE)
        self.assertIs(s.mode, Mode.PAUSED)
        self.assertFalse(app.input.captured)
        t = s.time
        self.frames(10)
        self.assertEqual(s.time, t)
        for _ in range(3):
            self.key(pygame.K_DOWN)
        self.key(pygame.K_RETURN)
        self.assertEqual(app.menu.page, "settings")
        self.key(pygame.K_RIGHT)
        self.assertAlmostEqual(app.save["sensitivity"], 1.1)
        self.key(pygame.K_ESCAPE)
        self.key(pygame.K_ESCAPE)
        self.assertIs(s.mode, Mode.PLAYING)

        s.player.hearts, s.player.invulnerable = 1, 0
        s.hurt_player(1)
        self.frames(5)
        self.assertIs(s.mode, Mode.DEAD)
        self.key(pygame.K_r)
        self.assertEqual((s.mode, s.lives), (Mode.PLAYING, 2))

        s.player.place(s.level.path[-1].local(1.5, 0))
        self.frames(60)
        self.assertIs(s.mode, Mode.LEVEL_COMPLETE)
        self.key(pygame.K_SPACE)
        self.assertEqual((s.mode, s.level_number), (Mode.PLAYING, 2))
        self.assertEqual(SaveData(self.save_path)["best_level"], 2)
        self.assertGreater(SaveData(self.save_path)["high_score"], 0)

    def test_broken_save_file_is_ignored(self):
        self.save_path.write_text("[1, 2")
        self.assertEqual(SaveData(self.save_path)["best_level"], 1)
        self.save_path.write_text('{"fov": "wide", "best_level": 4}')
        self.assertEqual((SaveData(self.save_path)["fov"], SaveData(self.save_path)["best_level"]), (90, 4))


if __name__ == "__main__":
    unittest.main()
