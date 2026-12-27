"""
hud.py - Draws the heads‑up display overlay on top of the 3D scene.

The HUD shows the current score, level and remaining lives in the top left
corner. A crosshair is rendered at the centre of the screen to aid the
player's orientation. Messages such as pause, game over or win text are
displayed at the centre when appropriate.
"""

from __future__ import annotations

from typing import Any

class HUD:
    """Heads‑up display for overlaying UI elements onto the game canvas."""

    def __init__(self, canvas: Any) -> None:
        self.canvas = canvas
        # Precompute crosshair coordinates relative to centre

    def draw(self, game_state: Any) -> None:
        """Draw HUD elements based on the current game state."""
        # Remove existing HUD items
        self.canvas.delete('hud')
        w = int(self.canvas['width'])
        h = int(self.canvas['height'])
        # Score and level text
        score_text = f"Score: {game_state.score}"
        level_text = f"Level: {game_state.level_index}"
        lives_text = f"Lives: {game_state.lives}"
        # Draw at top left with a small margin
        margin = 10
        self.canvas.create_text(margin, margin + 0, text=score_text, anchor='nw', fill='white', font=('Arial', 14, 'bold'), tags='hud')
        self.canvas.create_text(margin, margin + 20, text=level_text, anchor='nw', fill='white', font=('Arial', 14, 'bold'), tags='hud')
        self.canvas.create_text(margin, margin + 40, text=lives_text, anchor='nw', fill='white', font=('Arial', 14, 'bold'), tags='hud')
        # Draw crosshair in the centre
        cx, cy = w / 2, h / 2
        cross_size = 6
        # Horizontal line
        self.canvas.create_line(cx - cross_size, cy, cx + cross_size, cy, fill='white', width=1, tags='hud')
        # Vertical line
        self.canvas.create_line(cx, cy - cross_size, cx, cy + cross_size, fill='white', width=1, tags='hud')
        # Draw message in centre if any
        if game_state.message:
            self.canvas.create_text(cx, cy - 40, text=game_state.message, anchor='n', fill='yellow', font=('Arial', 20, 'bold'), tags='hud')