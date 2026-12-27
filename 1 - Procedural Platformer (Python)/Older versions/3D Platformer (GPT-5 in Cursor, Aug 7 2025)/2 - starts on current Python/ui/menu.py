from __future__ import annotations

import pyglet


class MenuOverlay:
    def __init__(self, window):
        self.window = window
        self.title = pyglet.text.Label(
            text="Procedural 3D Platformer",
            font_name="Arial",
            font_size=32,
            x=window.width // 2,
            y=window.height // 2 + 80,
            anchor_x="center",
            anchor_y="center",
            color=(255, 255, 255, 255),
        )
        self.subtitle = pyglet.text.Label(
            text="Press Enter/Space/Click to Start",
            font_name="Arial",
            font_size=18,
            x=window.width // 2,
            y=window.height // 2,
            anchor_x="center",
            anchor_y="center",
            color=(220, 220, 220, 255),
        )

    def draw_main_menu(self):
        self.title.x = self.window.width // 2
        self.title.y = self.window.height // 2 + 80
        self.title.draw()
        self.subtitle.text = "Press Enter/Space/Click to Start"
        self.subtitle.x = self.window.width // 2
        self.subtitle.y = self.window.height // 2
        self.subtitle.draw()

    def draw_pause_menu(self):
        label = pyglet.text.Label(
            text="Paused - Press ESC to Resume",
            font_name="Arial",
            font_size=20,
            x=self.window.width // 2,
            y=self.window.height // 2,
            anchor_x="center",
            anchor_y="center",
            color=(255, 255, 255, 255),
        )
        label.draw()

    def draw_level_complete(self, level_index: int):
        label = pyglet.text.Label(
            text=f"Level {level_index} Complete! Press Enter/Space/Click for Next",
            font_name="Arial",
            font_size=20,
            x=self.window.width // 2,
            y=self.window.height // 2,
            anchor_x="center",
            anchor_y="center",
            color=(255, 255, 255, 255),
        )
        label.draw()

    def draw_game_over(self, score: int):
        label = pyglet.text.Label(
            text=f"Game Over! Final Score: {score} - Press R/Click to Restart",
            font_name="Arial",
            font_size=20,
            x=self.window.width // 2,
            y=self.window.height // 2,
            anchor_x="center",
            anchor_y="center",
            color=(255, 200, 200, 255),
        )
        label.draw()


