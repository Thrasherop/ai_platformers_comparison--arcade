"""Skybound: a procedurally generated first-person platformer.

    python main.py                    play
    python main.py --level 5          start at level 5
    python main.py --seed 42          always the same levels
"""
import argparse
import math
import random
import sys
import traceback
from pathlib import Path

import pygame

from engine.audio import Audio
from engine.camera import Camera
from engine.input_handler import InputHandler
from engine.renderer import Renderer
from game import view
from game.game_state import GameState, Mode, SaveData
from ui import hud
from ui.menu import Menu, draw_message

TITLE = "Skybound"
WINDOW = (1280, 720)
MOUSE_SCALE = 0.0022      # radians per mouse count at sensitivity 1


class App:
    def __init__(self, seed=None, save=None, flags=0):
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        for attribute, value in ((pygame.GL_CONTEXT_MAJOR_VERSION, 3), (pygame.GL_CONTEXT_MINOR_VERSION, 3),
                                 (pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE),
                                 (pygame.GL_DEPTH_SIZE, 24),
                                 (pygame.GL_MULTISAMPLEBUFFERS, 1), (pygame.GL_MULTISAMPLESAMPLES, 4)):
            pygame.display.gl_set_attribute(attribute, value)
        pygame.display.set_caption(TITLE)
        pygame.display.set_mode(WINDOW, pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE | flags, vsync=1)
        self.seed = seed
        self.save = save or SaveData()
        self.audio = Audio()
        self.renderer = Renderer(pygame.display.get_window_size())
        self.camera = Camera()
        self.input = InputHandler()
        self.state = GameState(self.save)
        self.menu = Menu(self)
        self.scenery_of = None
        self.fullscreen = False
        self.running = True
        self.clock = pygame.time.Clock()
        self.apply_settings()

    # -- actions used by the menus ---------------------------------------------------
    def announce(self, level):
        """Later levels can take a second or two to generate."""
        self.renderer.begin_ui()
        w, h = self.renderer.ui_size
        self.renderer.rect(0, 0, w, h, (.02, .03, .07, .85))
        self.renderer.text(f"Building level {level}...", 60, w / 2, h / 2 - 30, (1, .84, .3), "center")
        pygame.display.flip()

    def start(self, level):
        self.announce(level)
        self.state.new_run(level, self.seed)

    def resume(self):
        self.state.mode = Mode.PLAYING

    def pause(self):
        self.state.mode = Mode.PAUSED
        self.menu.open("pause")

    def checkpoint(self):
        self.state.back_to_checkpoint()

    def restart(self):
        self.state.abandon_attempt()

    def to_main(self):
        self.state.record()
        self.state.load_level(1)
        self.state.mode = Mode.MENU
        self.menu.open("main")

    def quit(self):
        self.running = False

    def apply_settings(self):
        self.audio.set_volume(self.save["volume"])
        self.camera.fov = self.save["fov"]
        if self.save["fullscreen"] != self.fullscreen:
            self.fullscreen = self.save["fullscreen"]
            pygame.display.toggle_fullscreen()

    # -- frame -------------------------------------------------------------------------
    def run(self):
        while self.running:
            self.frame(self.clock.tick(240) / 1000)
        self.input.set_captured(False)
        if self.state.mode is not Mode.MENU:
            self.state.record()
        self.save.store()
        pygame.quit()

    def frame(self, dt):
        self.input.begin_frame()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.WINDOWFOCUSLOST and self.state.mode is Mode.PLAYING:
                self.pause()
            self.input.process(event)
        self.renderer_size_check()
        self.update(min(dt, .1))
        self.input.set_captured(self.state.mode is Mode.PLAYING)
        self.draw()
        pygame.display.flip()
        for name in self.state.sounds:
            self.audio.play(name)
        self.state.sounds.clear()

    def renderer_size_check(self):
        size = pygame.display.get_window_size()
        if size != self.renderer.size:
            self.renderer.resize(size)

    def update(self, dt):
        state, inp, keys = self.state, self.input, self.input.pressed
        if pygame.K_F11 in keys:
            self.save["fullscreen"] = not self.save["fullscreen"]
            self.apply_settings()

        if state.mode is Mode.PLAYING:
            if pygame.K_ESCAPE in keys:
                self.pause()
                return
            self.camera.look(inp.mouse_dx, inp.mouse_dy, MOUSE_SCALE * self.save["sensitivity"], self.save["invert_y"])
            if inp.clicked:
                state.attack(self.camera.forward)
            state.update(dt, inp.movement(), self.camera.yaw, pygame.K_SPACE in keys)
            return

        if state.mode in (Mode.MENU, Mode.PAUSED):
            scale = self.renderer.ui_scale
            self.menu.update(inp, (inp.mouse_pos[0] / scale, inp.mouse_pos[1] / scale))
        elif state.mode is Mode.DEAD:
            if pygame.K_r in keys:
                self.announce(state.level_number)
                state.restart_level()
            elif pygame.K_ESCAPE in keys:
                self.to_main()
        elif state.mode is Mode.GAME_OVER:
            if pygame.K_r in keys:
                self.start(1)
            elif pygame.K_ESCAPE in keys:
                self.to_main()
        elif state.mode is Mode.LEVEL_COMPLETE and state.mode_time > .8:
            if inp.clicked or keys & {pygame.K_SPACE, pygame.K_RETURN}:
                self.announce(state.level_number + 1)
                state.next_level()
        state.update(dt)

    def draw(self):
        state, r = self.state, self.renderer
        now = pygame.time.get_ticks() / 1000
        if self.scenery_of is not state.level:
            r.set_static(view.build_scenery(state.level))
            self.scenery_of = state.level
        self.place_camera(now)
        view.draw(r, state, self.camera, state.time + (now if state.mode is Mode.MENU else 0))
        if state.mode in (Mode.PLAYING, Mode.PAUSED):
            view.draw_weapon(r.held_batch, state.player, self.camera, state.time)
        r.draw_world(self.camera, state.level.biome, state.level.sea_y, now)

        r.begin_ui()
        if state.mode is not Mode.MENU:
            hud.draw(r, state, self.camera)
        if state.mode in (Mode.MENU, Mode.PAUSED):
            self.menu.draw(r)
        else:
            draw_message(r, state)

    def place_camera(self, now):
        state, cam, p = self.state, self.camera, self.state.player
        if state.turn_camera is not None:
            cam.yaw, cam.pitch, cam.roll = state.turn_camera, -.12, 0
            state.turn_camera = None
        if state.mode is Mode.MENU:
            # A slow look around the level behind the menu.
            angle = now * .08
            level = state.level
            away = level.radius + 16
            cam.pos = level.center + pygame.Vector3(math.sin(angle) * away, 5, math.cos(angle) * away)
            cam.yaw, cam.pitch, cam.roll = -angle, -.1, 0
            state.turn_camera = state.level.spawn_yaw
            return
        cam.pos = p.prev.lerp(p.pos, state.alpha) + pygame.Vector3(0, p.EYE - p.step_smooth, 0)
        cam.roll = 0
        if state.shake > 0 and state.mode is Mode.PLAYING:
            cam.roll = random.uniform(-.03, .03) * state.shake
        elif state.mode in (Mode.DEAD, Mode.GAME_OVER):
            fall = min(1, state.mode_time * 2)
            cam.pos.y -= fall * 1.2
            cam.roll = fall * .9


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--level", type=int, help="start directly at this level")
    parser.add_argument("--seed", type=int, help="use the same levels every time")
    args = parser.parse_args()
    if args.level is not None and args.level < 1:
        parser.error("--level must be 1 or higher")
    try:
        app = App(seed=args.seed)
        if args.level:
            app.start(args.level)
        app.run()
    except Exception:
        log = Path(__file__).with_name("crash.log")
        log.write_text(traceback.format_exc(), encoding="utf-8")
        pygame.quit()
        traceback.print_exc()
        sys.exit(f"The game stopped because of an error. Details are in {log}")


if __name__ == "__main__":
    main()
