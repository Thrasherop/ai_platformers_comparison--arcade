"""Astra • Sky Runner — launch with python main.py."""

import argparse
import os
import sys
from math import sin
from pathlib import Path
from random import SystemRandom

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from engine.audio import SoundEffects
from engine.camera import Camera
from engine.input_handler import InputHandler
from engine.profile import Profile
from engine.renderer import Renderer
from engine.window import create_window
from game.game_state import Game, Mode
from game.player import STEP
from ui.hud import draw_hud
from ui.menu import SETTING_LABELS, Menu
from ui.paint import GOLD, icon_surface

PROFILE_PATH = Path(__file__).resolve().with_name("profile.json")


class App:
    def __init__(self, seed=None, size=None, *, hidden=False, profile_path=PROFILE_PATH):
        pygame.display.init()
        if size is None:
            desktop_w, desktop_h = pygame.display.get_desktop_sizes()[0]
            scale = min(1.0, (desktop_w - 55) / 1280, (desktop_h - 105) / 720)
            size = (max(720, int(1280 * scale)), max(405, int(720 * scale)))
        self.window = create_window(size, hidden=hidden)
        pygame.display.set_icon(icon_surface("diamond", 64, GOLD))
        self.renderer = Renderer(pygame.display.get_window_size())
        self.seed = seed
        self.profile_path = profile_path
        self.profile = Profile.load(profile_path)
        self.audio = SoundEffects()
        self.audio.volume(self.profile.volume)
        self.menu = Menu()
        self.controls = InputHandler()
        self.running = True
        self.fullscreen = False
        self.lobby_time = 0
        self.accumulator = 0
        self._home()

    def _home(self):
        self.game = Game(63)
        self.game.mode = Mode.MENU
        self._sync()

    def _sync(self):
        self.menu.reset()
        self.accumulator = 0
        self.previous_eye = self.game.player.eye
        self.controls.capture(self.game.mode == Mode.PLAY)

    def _save(self):
        if not self.profile.save(self.profile_path):
            print("Unable to save the local profile.", file=sys.stderr)

    def _record(self):
        if self.game.mode != Mode.MENU:
            best = max(self.profile.high_score, self.game.score)
            level = max(self.profile.best_level, self.game.level.number)
            if (best, level) != (self.profile.high_score, self.profile.best_level):
                self.profile.high_score, self.profile.best_level = best, level
                self._save()

    def _setting(self, key, delta):
        p = self.profile
        if key == "fullscreen":
            try:
                pygame.display.toggle_fullscreen()
                self.fullscreen = not self.fullscreen
                self.renderer.resize(pygame.display.get_window_size())
            except pygame.error as e:
                print(f"Fullscreen unavailable ({e})", file=sys.stderr)
            return
        if key == "sensitivity":
            p.sensitivity = max(20, min(240, p.sensitivity + 10 * delta))
        elif key == "fov":
            p.fov = max(60, min(95, p.fov + delta * 2))
        elif key == "volume":
            p.volume = max(0, min(100, p.volume + 5 * delta))
            self.audio.volume(p.volume)
        elif key == "inverted":
            p.inverted = not p.inverted
        self._save()

    def action(self, key, delta=0):
        g = self.game
        if key in SETTING_LABELS:
            self._setting(key, delta)
        elif key in ("options", "controls"):
            self.menu.show(key)
        elif key in ("back", "cancel"):
            self.menu.back()
        elif key == "menu" and g.mode in (Mode.PAUSE, Mode.CLEAR, Mode.DEAD):
            self.menu.show("confirm")
        elif key in ("menu", "confirm"):
            self._record()
            self._home()
        elif key in ("start", "new"):
            seed = self.seed if self.seed is not None else SystemRandom().randrange(2**31)
            self.game = Game(seed)
            self._sync()
        elif key == "resume":
            g.toggle_pause()
            self._sync()
        elif key == "retry":
            g.restart()
            self._sync()
        elif key == "advance":
            g.advance()
            self._sync()
            self._record()
        elif key == "exit":
            self.running = False
        self.audio.play("choice")

    def handle(self, e):
        if e.type == pygame.QUIT:
            self.running = False
        elif e.type in (pygame.WINDOWRESIZED, pygame.WINDOWSIZECHANGED):
            size = pygame.display.get_window_size()
            if min(size) > 0 and size != self.renderer.size:
                self.renderer.resize(size)
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_F11:
            self._setting("fullscreen", 1)
        elif self.game.mode == Mode.PLAY:
            if e.type == pygame.WINDOWFOCUSLOST or (
                e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE
            ):
                self.game.toggle_pause()
                self._sync()
            else:
                self.controls.handle(e, self.game.player.camera, self.profile)
        else:
            result = self.menu.event(e, self.renderer.hud, self.game.mode)
            if result:
                self.action(*result)

    def update(self, dt):
        g = self.game
        if g.mode == Mode.MENU:
            self.lobby_time += dt
            for pad in g.level.pads:
                pad.update(self.lobby_time, dt)
            for e in g.level.enemies:
                e.update(self.lobby_time, dt, g.level.pads[e.platform], g.player)
        if g.mode != Mode.PLAY:
            return
        self.accumulator += min(dt, 0.10)
        while self.accumulator >= STEP:
            self.accumulator -= STEP
            self.previous_eye = g.player.eye
            g.step(self.controls.sample())
            if g.mode != Mode.PLAY:
                self._record()
                self._sync()
                break
        for event in g.events:
            self.audio.play(event)
        g.events.clear()

    def draw(self):
        g = self.game
        r = self.renderer
        if g.mode == Mode.MENU:
            t = self.lobby_time
            eye = (-3.51 + 0.21 * sin(t * 0.26), 3.48 + 0.095 * sin(t * 0.61), -0.84)
            cam = Camera(-0.107 + 0.013 * sin(t * 0.20), -0.165)
            r.render_world(g, cam, eye, 53, t, False)
        else:
            p = g.player
            # Smooth the 120 Hz physics poses between ticks. Mouse rotation
            # still uses the latest input even on a frame with no physics tick.
            alpha = self.accumulator / STEP
            eye = tuple(a + (b - a) * alpha for a, b in zip(self.previous_eye, p.eye, strict=True))
            r.render_world(g, p.camera, eye, self.profile.fov, g.elapsed)
        if g.mode == Mode.PLAY:
            draw_hud(r.hud, g)
        else:
            self.menu.draw(r.hud, g, self.profile, self.fullscreen)
        r.composite()

    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            dt = clock.tick(144 if self.game.mode == Mode.PLAY else 60) / 1000
            for event in pygame.event.get():
                self.handle(event)
            if not self.running:
                break
            self.update(dt)
            self.draw()
            pygame.display.flip()

    def close(self):
        self._record()
        self.controls.capture(False)
        self.renderer.close()


def main():
    parser = argparse.ArgumentParser(description="Astra | Sky Runner")
    parser.add_argument("--seed", type=int, help="Repeat the same courses on each new run.")
    args = parser.parse_args()
    app = None
    try:
        app = App(args.seed)
        app.run()
    finally:
        if app is not None:
            app.close()
        pygame.quit()


if __name__ == "__main__":
    main()
