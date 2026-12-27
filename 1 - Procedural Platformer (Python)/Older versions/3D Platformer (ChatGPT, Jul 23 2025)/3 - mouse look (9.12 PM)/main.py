"""
main.py - Entry point and main game loop for the procedural 3D first‑person platformer.

This module sets up the tkinter window, canvas and binds all input events. It then
initialises the game engine and enters the main update loop. The update loop
updates the game state, draws the current frame and schedules the next update.

The game implements a lightweight 3D renderer on top of tkinter's Canvas. The
renderer performs the necessary 3D to 2D projection calculations, sorts faces
by depth (painter's algorithm) and draws filled polygons for each visible
surface. The game logic (player, enemies, platforms, hazards, level
generation, etc.) is implemented in separate modules.

To run the game simply execute this script:

    python main.py

Make sure you are running this with Python 3.10 or newer.

"""

import tkinter as tk
import time
import sys

from engine.renderer import Renderer
from engine.input_handler import InputHandler
from game.game_state import GameState
from ui.hud import HUD


class GameApp:
    """Main application class encapsulating the window, game state and loop."""

    def __init__(self, width: int = 1280, height: int = 720, fov_deg: float = 75.0) -> None:
        # Create main window and canvas
        self.root = tk.Tk()
        self.root.title("Procedural 3D Platformer")
        self.width = width
        self.height = height
        # Prevent resizing to maintain aspect ratio
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(self.root, width=width, height=height, bg="#87CEEB", highlightthickness=0)
        self.canvas.pack()

        # Input handler
        self.input_handler = InputHandler(self.root)

        # Renderer
        self.renderer = Renderer(self.canvas, width, height, fov_deg)

        # HUD overlay for score/lives/level
        self.hud = HUD(self.canvas)

        # Game state containing world objects and logic
        self.game_state = GameState(self.renderer, self.input_handler, self.hud, width, height)

        # Timing
        self.prev_time = time.time()
        self.delta_time = 0.016  # Approx initial dt

        # Start the update loop
        self.is_running = True
        self.update_loop()

        # Start Tk event loop
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            # Gracefully exit on Ctrl+C
            self.is_running = False
            sys.exit(0)

    def update_loop(self) -> None:
        """Update loop called on every frame. Updates game state and draws frame."""
        if not self.is_running:
            return

        # Compute delta time
        current_time = time.time()
        self.delta_time = current_time - self.prev_time
        self.prev_time = current_time

        # Update game logic
        self.game_state.update(self.delta_time)

        # Render frame
        self.renderer.clear()
        self.game_state.render()
        self.hud.draw(self.game_state)

        # Schedule next frame (~60 fps)
        # Use after_idle to allow Tk to process other events first
        self.root.after(16, self.update_loop)


if __name__ == "__main__":
    # Create and run the game application
    GameApp()