from __future__ import annotations

import pyglet


class HUD:
    def __init__(self, window):
        self.window = window
        self.label = pyglet.text.Label(
            text="",
            font_name="Arial",
            font_size=14,
            x=10,
            y=window.height - 20,
            anchor_x="left",
            anchor_y="top",
            color=(255, 255, 255, 255),
        )

    def draw(self, score: int, lives: int, level_index: int):
        # Ensure label stays pinned to top-left on resize
        self.label.x = 10
        self.label.y = self.window.height - 20
        self.label.text = f"Score: {score}    Lives: {lives}    Level: {level_index}"
        self.label.draw()
        # Crosshair
        cx = self.window.width // 2
        cy = self.window.height // 2
        pyglet.graphics.draw(4, pyglet.gl.GL_LINES, ('v2i', [cx - 8, cy, cx - 2, cy, cx + 2, cy, cx + 8, cy]))
        pyglet.graphics.draw(4, pyglet.gl.GL_LINES, ('v2i', [cx, cy - 8, cx, cy - 2, cx, cy + 2, cx, cy + 8]))


