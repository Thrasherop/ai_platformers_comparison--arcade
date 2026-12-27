"""SKYHOP - a procedural 3D first-person platformer.

Entry point and main game loop.
    python main.py [--level N] [--seed S] [--fullscreen]
"""
import argparse
import math
import os
import sys

os.environ.setdefault("PYOPENGL_ERROR_CHECKING", "0")  # must be set before OpenGL is imported
import pygame  # noqa: E402

from engine.camera import Camera
from engine.input_handler import InputHandler
from engine.renderer import Renderer
from game.game_state import GameSession, Intent, State
from game.scene import build_dynamic_batch, build_static_batch
from ui.hud import HUD, text
from ui.menu import CONTROLS_LINES, Menu, draw_message_screen

WIDTH, HEIGHT = 1280, 720
PHYSICS_STEP = 1.0 / 120.0
ROOT = os.path.dirname(os.path.abspath(__file__))
TITLE = "SKYHOP"


class App:
    def __init__(self, args):
        pygame.init()
        flags = pygame.OPENGL | pygame.DOUBLEBUF
        global WIDTH, HEIGHT
        if args.fullscreen:
            info = pygame.display.Info()
            WIDTH, HEIGHT = info.current_w, info.current_h
            flags |= pygame.FULLSCREEN
        pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
        try:
            pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
            pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)
            pygame.display.set_mode((WIDTH, HEIGHT), flags)
        except pygame.error:
            pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 0)
            pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 0)
            pygame.display.set_mode((WIDTH, HEIGHT), flags)
        pygame.display.set_caption("%s - procedural first-person platformer" % TITLE)

        self.args = args
        self.renderer = Renderer(WIDTH, HEIGHT, os.path.join(ROOT, "assets", "shaders"))
        self.camera = Camera(WIDTH / HEIGHT)
        self.input = InputHandler()
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.hud = HUD(WIDTH, HEIGHT)
        self.clock = pygame.time.Clock()

        self.main_menu = Menu(TITLE, ["Play", "Controls", "Quit"],
                              "A procedural first-person platformer")
        self.pause_menu = Menu("PAUSED", ["Resume", "Restart Level", "Main Menu", "Quit"])
        self.backdrop = GameSession(seed=4242, start_level=3)
        self.backdrop_time = 0.0
        self.session = None
        self.state = State.MENU
        self.state_time = 0.0
        self.accumulator = 0.0
        self.shown_level = None
        self.running = True
        self.new_highscore = False

    # ------------------------------------------------------------- helpers
    def set_state(self, state):
        self.state = state
        self.state_time = 0.0
        grab = state in (State.PLAYING, State.DEAD, State.LEVEL_COMPLETE)
        if grab != self.input.grabbed:
            self.input.set_grab(grab)
        self.accumulator = 0.0

    def start_game(self):
        self.session = GameSession(seed=self.args.seed, start_level=self.args.level)
        self.hud.messages.clear()
        self.hud.flash_message("Level %d - %s" % (self.session.level_num, self.session.level.biome.name), 3.0)
        self.camera.yaw, self.camera.pitch = self.session.level.spawn_yaw, 0.0
        self.set_state(State.PLAYING)

    def begin_level(self, restart):
        if restart:
            self.session.restart_level()
        else:
            self.session.next_level()
        self.hud.messages.clear()
        self.hud.flash_message("Level %d - %s" % (self.session.level_num, self.session.level.biome.name), 3.0)
        self.camera.yaw, self.camera.pitch = self.session.level.spawn_yaw, 0.0
        self.set_state(State.PLAYING)

    # ---------------------------------------------------------------- loop
    def run(self):
        while self.running:
            dt = min(self.clock.tick(144) / 1000.0, 0.05)
            self.input.begin_frame()
            self.input.process_events()
            if self.input.quit_requested:
                break
            self.state_time += dt
            self.update(dt)
            self.render()
            pygame.display.flip()
        if self.session:
            self.session.update_highscore()
        pygame.quit()

    def update(self, dt):
        inp = self.input
        st = self.state
        if st == State.MENU:
            self._update_backdrop(dt)
            choice = self.main_menu.handle_input(inp)
            if choice == "Play":
                self.start_game()
            elif choice == "Controls":
                self.set_state(State.CONTROLS)
            elif choice == "Quit" or inp.was_pressed(pygame.K_ESCAPE):
                self.running = False
        elif st == State.CONTROLS:
            self._update_backdrop(dt)
            if inp.keys_pressed or inp.mouse_clicked:
                self.set_state(State.MENU)
        elif st == State.PLAYING:
            if inp.was_pressed(pygame.K_ESCAPE) or inp.focus_lost:
                self.set_state(State.PAUSED)
                return
            self._update_playing(dt)
        elif st == State.PAUSED:
            choice = self.pause_menu.handle_input(inp)
            if inp.was_pressed(pygame.K_ESCAPE):
                choice = "Resume"
            if choice == "Resume":
                self.set_state(State.DEAD if self.session.dead else State.PLAYING)
            elif choice == "Restart Level":
                self.begin_level(restart=True)
            elif choice == "Main Menu":
                self.session.update_highscore()
                self.set_state(State.MENU)
            elif choice == "Quit":
                self.running = False
            self.pause_menu.selected = self.pause_menu.selected if choice is None else 0
        elif st == State.DEAD:
            self.hud.update(dt)
            if inp.was_pressed(pygame.K_r) or (self.state_time > 0.6 and inp.was_pressed(pygame.K_RETURN)):
                self.session.respawn()
                self.camera.yaw = self.session.respawn_point()[1]
                self.camera.pitch = 0.0
                self.set_state(State.PLAYING)
            elif inp.was_pressed(pygame.K_ESCAPE):
                self.set_state(State.PAUSED)
        elif st == State.LEVEL_COMPLETE:
            self.hud.update(dt)
            if self.state_time > 0.8 and (inp.was_pressed(pygame.K_RETURN, pygame.K_SPACE) or inp.mouse_clicked):
                self.begin_level(restart=False)
        elif st == State.GAME_OVER:
            if self.state_time > 0.8 and (inp.was_pressed(pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE)
                                          or inp.mouse_clicked):
                self.set_state(State.MENU)

    def _update_backdrop(self, dt):
        self.backdrop_time += dt
        for p in self.backdrop.level.dynamic_platforms():
            p.update(dt, self.backdrop_time)

    def _update_playing(self, dt):
        inp, cam, s = self.input, self.camera, self.session
        cam.apply_mouse(inp.mouse_dx, inp.mouse_dy)
        f = cam.flat_forward()
        r = cam.flat_right()
        mf = (1 if inp.is_down(pygame.K_w) else 0) - (1 if inp.is_down(pygame.K_s) else 0)
        mr = (1 if inp.is_down(pygame.K_d) else 0) - (1 if inp.is_down(pygame.K_a) else 0)
        wx, wz = f[0] * mf + r[0] * mr, f[2] * mf + r[2] * mr
        ln = math.hypot(wx, wz)
        if ln > 0:
            wx, wz = wx / ln, wz / ln
        intent = Intent((wx, wz), inp.was_pressed(pygame.K_SPACE), inp.mouse_down, cam.forward())

        self.accumulator += dt
        steps = 0
        while self.accumulator >= PHYSICS_STEP and steps < 10:
            self.accumulator -= PHYSICS_STEP
            steps += 1
            events = s.step(PHYSICS_STEP, intent)
            intent.jump = False
            self._handle_events(events)
            if self.state != State.PLAYING:
                break
        self.hud.update(dt)

    def _handle_events(self, events):
        s = self.session
        for ev in events:
            if ev == "kill":
                self.hud.flash_message("Enemy defeated!", 1.2)
            elif ev == "bounce":
                self.hud.flash_message("Boing!", 0.8)
            elif ev == "checkpoint":
                self.hud.flash_message("Checkpoint reached!", 2.0)
            elif ev == "died":
                self.new_highscore = s.update_highscore()
                if s.lives <= 0:
                    self.set_state(State.GAME_OVER)
                else:
                    self.set_state(State.DEAD)
            elif ev == "complete":
                self.new_highscore = s.update_highscore()
                self.set_state(State.LEVEL_COMPLETE)

    # -------------------------------------------------------------- render
    def render(self):
        menu_like = self.state in (State.MENU, State.CONTROLS) or self.session is None
        s = self.backdrop if menu_like else self.session
        if self.shown_level is not s.level or s.static_dirty:
            self.renderer.set_static_scene(build_static_batch(s.level))
            self.shown_level = s.level
            s.static_dirty = False

        cam = self.camera
        if menu_like:
            # slow orbit around the platform cloud
            t = self.backdrop_time
            lv = s.level
            ang = t * 0.12
            r = lv.radius + 22.0
            cy = lv.goal_height * 0.45
            cam.position = [math.sin(ang) * r, cy + 4.0 + math.sin(t * 0.3) * 2.0, math.cos(ang) * r]
            cam.yaw, cam.pitch = ang + math.pi, -0.12
            sim_t = t
        else:
            ex, ey, ez = s.player.eye()
            if not s.player.alive:
                ey = max(ey - 1.0, s.level.floor_y + 0.4)
            cam.position = [ex, ey, ez]
            sim_t = s.time
        self.renderer.draw_world(cam, s.level.biome, build_dynamic_batch(s, sim_t, not menu_like))
        self._render_overlay()

    def _render_overlay(self):
        st = self.state
        fps = int(self.clock.get_fps())
        s = self.session
        if st == State.MENU:
            hs = self.backdrop.highscore if s is None else max(s.highscore, self.backdrop.highscore)
            key = self.main_menu.key() + (hs,)
            draw = lambda o: self.main_menu.draw(o, ["High score: %d" % hs,
                                                     "Mouse/arrows + Enter to choose"])
        elif st == State.CONTROLS:
            key = ("controls",)
            draw = lambda o: draw_message_screen(o, "CONTROLS", CONTROLS_LINES, "Press any key")
        elif st == State.PAUSED:
            key = self.pause_menu.key() + (s.score,)
            draw = lambda o: self.pause_menu.draw(
                o, ["Level %d  -  Score %d  -  Lives %d" % (s.level_num, s.score, s.lives)])
        elif st == State.PLAYING:
            key = self.hud.key(s, fps, cam_yaw := self.camera.yaw)
            draw = lambda o: self.hud.draw(o, s, fps, cam_yaw)
        elif st == State.DEAD:
            key = ("dead", s.lives, s.death_cause)
            where = "the last checkpoint" if s.checkpoint else "the start of the level"
            lines = [s.death_cause, "",
                     "Lives left: %d" % s.lives,
                     "You'll restart from %s" % where]

            def draw(o):
                draw_message_screen(o, "YOU DIED", lines, "Press R to restart",
                                    (255, 90, 80))
        elif st == State.LEVEL_COMPLETE:
            key = ("complete", s.level_num, s.score)
            lines = ["Time: %.1fs   Coins: %d/%d   Kills: %d" % (s.time, s.coins_collected,
                                                                  len(s.level.coins), s.kills), ""]
            lines += ["%s: +%d" % (k, v) for k, v in s.last_bonus.items() if v]
            lines += ["", "Score: %d" % s.score]
            if self.new_highscore:
                lines.append("NEW HIGH SCORE!")

            def draw(o):
                draw_message_screen(o, "LEVEL %d COMPLETE" % s.level_num, lines,
                                    "Press Enter or click to continue", (120, 255, 170))
        else:  # GAME_OVER
            key = ("gameover", s.score)
            lines = ["You reached level %d" % s.level_num, "Final score: %d" % s.score,
                     "High score: %d" % s.highscore]
            if self.new_highscore:
                lines.append("NEW HIGH SCORE!")

            def draw(o):
                draw_message_screen(o, "GAME OVER", lines, "Press Enter to return to the menu",
                                    (255, 90, 80))

        if key != self.renderer.overlay_key:
            self.overlay.fill((0, 0, 0, 0))
            draw(self.overlay)
        self.renderer.draw_overlay(self.overlay, key)


def parse_args(argv):
    ap = argparse.ArgumentParser(description="SKYHOP - procedural first-person platformer")
    ap.add_argument("--level", type=int, default=1, help="level to start on")
    ap.add_argument("--seed", type=int, default=None, help="world seed (random if omitted)")
    ap.add_argument("--fullscreen", action="store_true")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    args.level = max(1, args.level)
    App(args).run()


if __name__ == "__main__":
    main()
