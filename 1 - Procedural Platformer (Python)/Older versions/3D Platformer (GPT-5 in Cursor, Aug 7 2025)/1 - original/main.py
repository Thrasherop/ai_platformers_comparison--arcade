import math
import random
from typing import List

import pyglet
from pyglet.window import key, mouse

from camera import FirstPersonCamera
from input_handler import InputHandler
from renderer import Renderer
from game_state import GameState
from level_generator import LevelGenerator, GeneratedLevel
from player import Player
from enemies import Enemy
from platforms import Platform, ExitGate, Hazard
from ui.hud import HUD
from ui.menu import MenuOverlay


WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
TARGET_FPS = 120.0


class Game:
    def __init__(self, window: pyglet.window.Window):
        self.window = window
        self.renderer = Renderer(window)
        self.camera = FirstPersonCamera()
        self.input_handler = InputHandler(window)
        self.hud = HUD(window)
        self.menu_overlay = MenuOverlay(window)

        self.state: GameState = GameState.MENU
        self.level_index: int = 1
        self.level: GeneratedLevel | None = None

        self.player = Player()
        self.lives: int = 3
        self.score: int = 0

        self.should_capture_mouse: bool = False

        self._generate_level()

    def _generate_level(self):
        rng = random.Random()
        generator = LevelGenerator(seed=rng.randint(0, 1_000_000))
        difficulty = max(1, self.level_index)
        self.level = generator.generate_level(difficulty=difficulty)

        # Initialize player at start
        self.player.reset(position=self.level.start_position)
        self.camera.position = self.player.position.copy()
        self.camera.position[1] += 1.6

    def toggle_pause(self):
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
            self._release_mouse()
        elif self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
            self._capture_mouse()

    def _capture_mouse(self):
        self.should_capture_mouse = True
        self.window.set_exclusive_mouse(True)

    def _release_mouse(self):
        self.should_capture_mouse = False
        self.window.set_exclusive_mouse(False)

    def start_game(self):
        self.state = GameState.PLAYING
        self.level_index = 1
        self.score = 0
        self.lives = 3
        self._generate_level()
        self._capture_mouse()

    def restart_level(self):
        if self.level is None:
            return
        self.player.reset(position=self.level.start_position)
        self._capture_mouse()
        self.state = GameState.PLAYING

    def next_level(self):
        self.level_index += 1
        self._generate_level()
        self.state = GameState.PLAYING
        self._capture_mouse()

    def _handle_stateful_input(self, dt: float):
        if self.state == GameState.MENU:
            return
        if self.state == GameState.PAUSED:
            return
        if self.state == GameState.DEAD:
            return

        # Gameplay input
        if self.input_handler.consume_jump_request():
            self.player.request_jump()
        if self.input_handler.consume_attack_request():
            self._attempt_attack()

    def _attempt_attack(self):
        if self.level is None:
            return
        attack_origin = self.camera.position.copy()
        attack_direction = self.camera.forward_vector()
        attack_range = 2.0
        removed_any = False
        for enemy in list(self.level.enemies):
            to_enemy = enemy.center() - attack_origin
            distance_along = max(0.0, min(attack_range, float((to_enemy @ attack_direction))))
            closest_point = attack_origin + attack_direction * distance_along
            # Simple AABB point distance check
            px, py, pz = closest_point
            if enemy.aabb_contains_point(px, py, pz):
                self.level.enemies.remove(enemy)
                self.score += 25
                removed_any = True
        if removed_any:
            pyglet.clock.schedule_once(lambda _dt: None, 0)

    def update(self, dt: float):
        if self.level is None:
            return

        # High-level input/state
        self._handle_stateful_input(dt)

        if self.state != GameState.PLAYING:
            return

        movement = self.input_handler.sample_movement()
        # Camera yaw/pitch already updated by input handler

        # Update player physics and collisions
        self.player.update(
            dt=dt,
            desired_move_local=movement,
            camera=self.camera,
            platforms=self.level.platforms,
        )

        # Sync camera to player head
        self.camera.position = self.player.position.copy()
        self.camera.position[1] += 1.6

        # Enemies update
        for enemy in list(self.level.enemies):
            enemy.update(dt, player_position=self.player.position)
            # Damage if intersects
            if enemy.intersects_point(self.player.position[0], self.player.position[1] + 0.5, self.player.position[2]):
                self._on_player_hit()

        # Hazards
        for hz in self.level.hazards:
            if hz.intersects_point(self.player.position[0], self.player.position[1] + 0.1, self.player.position[2]):
                self._on_player_hit()

        # Pickups
        for coin in list(self.level.pickups):
            if coin.intersects_point(self.player.position[0], self.player.position[1] + 0.2, self.player.position[2]):
                self.level.pickups.remove(coin)
                self.score += 10

        # Death / fall
        if self.player.position[1] < -20.0:
            self._on_player_death()

        # Level complete
        if self.level.exit_gate.contains_point(self.player.position[0], self.player.position[1], self.player.position[2]):
            self.state = GameState.LEVEL_COMPLETE
            self._release_mouse()

    def _on_player_hit(self):
        # Small invulnerability window would be nice; for MVP reduce life immediately and respawn
        self._on_player_death()

    def _on_player_death(self):
        if self.state != GameState.PLAYING:
            return
        self.lives -= 1
        if self.lives <= 0:
            self.state = GameState.DEAD
            self._release_mouse()
        else:
            # Respawn at start of level
            if self.level is not None:
                self.player.reset(position=self.level.start_position)
                self.camera.position = self.player.position.copy()
                self.camera.position[1] += 1.6

    def on_draw(self):
        self.window.clear()
        if self.level is None:
            return

        # 3D scene
        # Sky color based on biome (set before clearing)
        self.renderer.set_clear_color(*self.level.biome.sky_color, 1.0)
        self.renderer.begin_3d(self.camera)

        # Draw platforms and hazards
        for pf in self.level.platforms:
            self.renderer.draw_box(pf.min_corner, pf.max_corner, color=pf.color)
        for hz in self.level.hazards:
            self.renderer.draw_box(hz.min_corner, hz.max_corner, color=hz.color)

        # Draw exit
        self.renderer.draw_box(self.level.exit_gate.min_corner, self.level.exit_gate.max_corner, color=self.level.exit_gate.color)

        # Draw enemies
        for enemy in self.level.enemies:
            self.renderer.draw_box(enemy.min_corner, enemy.max_corner, color=enemy.color)

        # Draw pickups
        for coin in self.level.pickups:
            self.renderer.draw_box(coin.min_corner, coin.max_corner, color=coin.color)

        self.renderer.end_3d()

        # 2D overlays
        self.renderer.begin_2d()
        if self.state == GameState.MENU:
            self.menu_overlay.draw_main_menu()
        elif self.state == GameState.PAUSED:
            self.menu_overlay.draw_pause_menu()
            self.hud.draw(self.score, self.lives, self.level_index)
        elif self.state == GameState.LEVEL_COMPLETE:
            self.menu_overlay.draw_level_complete(self.level_index)
            self.hud.draw(self.score, self.lives, self.level_index)
        elif self.state == GameState.DEAD:
            self.menu_overlay.draw_game_over(self.score)
        else:
            self.hud.draw(self.score, self.lives, self.level_index)
        # No explicit end_2d needed


def create_window() -> pyglet.window.Window:
    config = pyglet.gl.Config(double_buffer=True, depth_size=24, sample_buffers=1, samples=4)
    window = pyglet.window.Window(width=WINDOW_WIDTH, height=WINDOW_HEIGHT, caption="Procedural 3D Platformer", resizable=True, config=config)
    window.set_vsync(True)
    return window


def main():
    window = create_window()
    game = Game(window)

    @window.event
    def on_draw():
        game.on_draw()

    @window.event
    def on_resize(width, height):
        game.renderer.on_resize(width, height)

    @window.event
    def on_key_press(symbol, modifiers):
        if symbol == key.ESCAPE:
            if game.state in (GameState.MENU, GameState.DEAD, GameState.LEVEL_COMPLETE):
                window.close()
                return
            game.toggle_pause()
            return

        if game.state == GameState.MENU:
            if symbol == key.ENTER or symbol == key.SPACE:
                game.start_game()
            return

        if game.state == GameState.LEVEL_COMPLETE:
            if symbol == key.ENTER or symbol == key.SPACE:
                game.next_level()
            return

        if game.state == GameState.DEAD:
            if symbol == key.R:
                game.start_game()
            return

        if symbol == key.R:
            game.restart_level()
            return

        game.input_handler.on_key_press(symbol)

    @window.event
    def on_key_release(symbol, modifiers):
        game.input_handler.on_key_release(symbol)

    @window.event
    def on_mouse_motion(x, y, dx, dy):
        if game.should_capture_mouse and game.state == GameState.PLAYING:
            game.input_handler.on_mouse_motion(dx, dy, game.camera)

    @window.event
    def on_mouse_press(x, y, button, modifiers):
        if game.state == GameState.MENU:
            game.start_game()
            return
        if game.state == GameState.LEVEL_COMPLETE:
            game.next_level()
            return
        if game.state == GameState.DEAD:
            game.start_game()
            return
        if button == mouse.LEFT:
            game.input_handler.on_mouse_press(button)

    def update(dt):
        game.update(dt)

    pyglet.clock.schedule_interval(update, 1.0 / TARGET_FPS)
    pyglet.app.run()


if __name__ == "__main__":
    main()


