"""
game_state.py - Manages the game world, levels, scoring and state transitions.

The GameState holds all world objects (platforms, hazards, coins, enemies, exit
portal) and the player. It handles level generation, updates all entities,
detects collisions, tracks score and lives, and triggers level transitions or
game over. Rendering is delegated to the Renderer via the list of faces
produced each frame.
"""

from __future__ import annotations

import random
import numpy as np
from typing import List, Optional, Dict

from engine.renderer import Renderer
from typing import Any
from game.player import Player
from game.platforms import Platform, Hazard, Coin, ExitPortal
from game.enemies import Enemy
from ui.hud import HUD


class Biome:
    """Container for colours used in a level biome."""
    def __init__(self, name: str, platform_color: tuple[int, int, int], hazard_color: tuple[int, int, int],
                 enemy_color: tuple[int, int, int], coin_color: tuple[int, int, int], exit_color: tuple[int, int, int], sky_color: str) -> None:
        self.name = name
        self.platform_color = platform_color
        self.hazard_color = hazard_color
        self.enemy_color = enemy_color
        self.coin_color = coin_color
        self.exit_color = exit_color
        self.sky_color = sky_color


class GameState:
    """Represents the entire game state including player, world and UI state."""

    def __init__(self, renderer: Renderer, input_handler: Any, hud: HUD, width: int, height: int) -> None:
        self.renderer = renderer
        self.input_handler = input_handler
        self.hud = hud
        self.width = width
        self.height = height
        # Player attributes
        self.player: Optional[Player] = None
        # World objects
        self.platforms: List[Platform] = []
        self.hazards: List[Hazard] = []
        self.coins: List[Coin] = []
        self.enemies: List[Enemy] = []
        self.exit_portal: Optional[ExitPortal] = None
        # Game state values
        self.level_index: int = 0
        self.score: int = 0
        self.lives: int = 3
        self.current_biome: Optional[Biome] = None
        # Messages displayed when paused or game over
        self.message: str = ""
        # Biome definitions
        self.biomes: List[Biome] = [
            Biome("Grassland", (120, 200, 120), (200, 50, 50), (200, 60, 60), (255, 215, 0), (160, 0, 200), "#87CEEB"),
            Biome("Desert",    (210, 180, 60),  (230, 80, 20), (200, 70, 50), (255, 223, 0), (160, 90, 20),  "#F5DEB3"),
            Biome("Ice",       (180, 220, 240), (170, 50, 200), (60, 80, 190), (220, 240, 255), (90, 110, 220), "#C0E8FF"),
            Biome("Volcanic", (80, 50, 30),    (240, 50, 50), (200, 30, 30), (255, 200, 0), (120, 20, 80), "#8B3626"),
            Biome("Cyber",    (60, 60, 120),  (200, 50, 200), (80, 200, 200), (255, 255, 80), (100, 150, 200), "#1E1E3F"),
        ]
        # Level generation parameters tuned per level index
        self.max_levels = 100
        # Player spawn position (updated each level)
        self.spawn_position: np.ndarray = np.array([0.0, 0.0, 0.0], dtype=float)
        # Whether the game is over
        self.game_over: bool = False
        # Pause state
        self.paused: bool = False
        # Start first game
        self.start_new_game()

    def start_new_game(self) -> None:
        """Initialise a new game: reset score, lives and load first level."""
        self.score = 0
        self.lives = 3
        self.level_index = 0
        self.game_over = False
        self.message = ""
        self.generate_level()

    def generate_level(self) -> None:
        """Generate a new procedural level, clearing previous objects."""
        self.level_index += 1
        # Choose biome by cycling through list
        self.current_biome = self.biomes[(self.level_index - 1) % len(self.biomes)]
        # Clear world objects
        self.platforms.clear()
        self.hazards.clear()
        self.coins.clear()
        self.enemies.clear()
        self.exit_portal = None
        # Level parameters scaling with level index
        num_platforms = 8 + self.level_index * 2  # number of main platforms
        max_gap = min(4.5 + self.level_index * 0.3, 8.0)  # maximum horizontal gap between platforms
        hazard_chance = min(0.1 + self.level_index * 0.02, 0.4)  # probability of hazard on platform
        enemy_chance = min(0.1 + self.level_index * 0.03, 0.5)  # probability of enemy on platform
        coin_chance = 0.5  # constant chance of coin on platform
        # Starting coordinates
        x_pos = 0.0
        y_pos = 0.0
        z_center = 0.0
        # Generate main path of platforms
        for i in range(num_platforms):
            # Random width and height
            width = random.uniform(2.0, 4.0)
            depth = random.uniform(2.5, 3.5)
            # Height variation: ensure adjacent platforms remain jumpable
            # Restrict vertical change to within a small range; player's max jump (double) can reach ~1.4 units
            y_pos += random.uniform(-0.5, 1.0)
            # Bound y_pos within a reasonable envelope that slowly increases with level
            y_pos = max(-1.0, min(3.0 + 0.3 * self.level_index, y_pos))
            # Random gap to next platform within [1.5, max_gap]
            gap = random.uniform(2.0, max_gap)
            x_pos += gap + width * 0.5
            # Random z offset to add lateral movement challenge
            z_offset = random.uniform(-2.0, 2.0)
            pos = np.array([x_pos, y_pos, z_center + z_offset], dtype=float)
            size = np.array([width * 0.5, 0.25, depth * 0.5], dtype=float)
            platform = Platform(pos, size, self.current_biome.platform_color)
            self.platforms.append(platform)
            # Possibly add hazard on this platform (small cube on top)
            if random.random() < hazard_chance:
                hz_width = random.uniform(0.4, min(width * 0.5, 1.2))
                hz_depth = random.uniform(0.4, min(depth * 0.5, 1.2))
                hz_height = random.uniform(0.4, 0.7)
                hz_pos = np.array([
                    pos[0] + random.uniform(- (size[0] - hz_width * 0.5), (size[0] - hz_width * 0.5)),
                    pos[1] + size[1] + hz_height * 0.5,
                    pos[2] + random.uniform(- (size[2] - hz_depth * 0.5), (size[2] - hz_depth * 0.5)),
                ], dtype=float)
                hz_size = np.array([hz_width * 0.5, hz_height * 0.5, hz_depth * 0.5], dtype=float)
                hazard = Hazard(hz_pos, hz_size, self.current_biome.hazard_color)
                self.hazards.append(hazard)
            # Possibly add coin on platform
            if random.random() < coin_chance:
                coin_height = 0.3
                coin_size = np.array([0.2, coin_height * 0.5, 0.2], dtype=float)
                coin_pos = np.array([
                    pos[0] + random.uniform(- (size[0] - coin_size[0]), (size[0] - coin_size[0])),
                    pos[1] + size[1] + coin_size[1],
                    pos[2] + random.uniform(- (size[2] - coin_size[2]), (size[2] - coin_size[2])),
                ], dtype=float)
                coin = Coin(coin_pos, coin_size, self.current_biome.coin_color, value=10)
                self.coins.append(coin)
            # Possibly add enemy on platform (excluding first and last)
            if i not in (0, num_platforms - 1) and random.random() < enemy_chance:
                enemy_width = 0.6
                enemy_size = np.array([enemy_width * 0.5, 0.4, enemy_width * 0.5], dtype=float)
                enemy_pos = np.array([
                    pos[0],
                    pos[1] + size[1] + enemy_size[1],
                    pos[2],
                ], dtype=float)
                speed = 1.5 + 0.3 * self.level_index
                enemy = Enemy(enemy_pos, enemy_size, self.current_biome.enemy_color, platform, speed)
                self.enemies.append(enemy)
            # Prepare for next platform: update x_pos by half width to align next start
            x_pos += width * 0.5
        # Determine spawn position at first platform
        if self.platforms:
            first = self.platforms[0]
            self.spawn_position = np.array([first.position[0], first.position[1] + first.size[1] + 0.9, first.position[2]], dtype=float)
        else:
            self.spawn_position = np.array([0.0, 2.0, 0.0], dtype=float)
        # Create exit portal on last platform
        last = self.platforms[-1]
        exit_size = np.array([0.5, 1.2, 0.5], dtype=float)
        exit_pos = np.array([
            last.position[0],
            last.position[1] + last.size[1] + exit_size[1],
            last.position[2],
        ], dtype=float)
        self.exit_portal = ExitPortal(exit_pos, exit_size, self.current_biome.exit_color)
        # Create or reset player
        if self.player is None:
            self.player = Player(self.spawn_position.copy())
        else:
            self.player.reset(self.spawn_position.copy())
        # Set player's camera to renderer
        self.renderer.set_camera(self.player.camera)
        # Set background (sky) colour for canvas
        self.renderer.canvas.configure(bg=self.current_biome.sky_color)

    def update(self, dt: float) -> None:
        """Update all game elements each frame."""
        # Check for pause state
        self.paused = self.input_handler.paused or self.game_over
        if self.paused:
            # Show pause or game over message
            if self.game_over:
                self.message = "Game Over! Press R to restart"
            else:
                self.message = "Paused"
            # Allow restart on R key
            if self.input_handler.is_pressed('r') or self.input_handler.is_pressed('R'):
                self.start_new_game()
                self.input_handler.paused = False
            return
        else:
            self.message = ""
        # Restart level if player presses R voluntarily
        if self.input_handler.is_pressed('r') or self.input_handler.is_pressed('R'):
            # Reset level (regenerate current level index) but keep score/lives
            # Respawn player at spawn position
            self.player.reset(self.spawn_position.copy())
            return
        # Update player
        death_cause = self.player.update(dt, self.input_handler, self.platforms, self.hazards, self.enemies)
        # Check if player fell below kill plane
        if self.player.pos[1] < -5.0:
            death_cause = 'fall'
        if death_cause is not None:
            self.handle_player_death(death_cause)
            return
        # Update enemies
        for enemy in self.enemies:
            enemy.update(dt)
        # Collect coins
        remaining_coins: List[Coin] = []
        for coin in self.coins:
            if self._check_collision(self.player, coin):
                self.score += coin.value
            else:
                remaining_coins.append(coin)
        self.coins = remaining_coins
        # Check for exit portal
        if self._check_collision(self.player, self.exit_portal):
            # Level completed
            self.handle_level_complete()
            return
        # Update player's camera after movement
        self.player.update_camera()

    def _check_collision(self, obj1, obj2) -> bool:
        """Generic AABB collision between two cube objects (player and some object)."""
        dx = abs(obj1.pos[0] - obj2.position[0])
        dy = abs(obj1.pos[1] - obj2.position[1])
        dz = abs(obj1.pos[2] - obj2.position[2])
        return (dx <= (obj1.size[0] + obj2.size[0]) and
                dy <= (obj1.size[1] + obj2.size[1]) and
                dz <= (obj1.size[2] + obj2.size[2]))

    def handle_player_death(self, cause: str) -> None:
        """Called when the player hits a hazard, enemy or falls off; handles life loss and respawn."""
        self.lives -= 1
        if self.lives < 0:
            self.lives = 0
        if self.lives == 0:
            self.game_over = True
            return
        # Respawn player at spawn position
        self.player.reset(self.spawn_position.copy())
        # Clear input state so jump or movement aren't carried over
        self.input_handler.clear()

    def handle_level_complete(self) -> None:
        """Progress to the next level and award points."""
        # Award bonus points for completing level
        self.score += 100 + self.level_index * 10
        if self.level_index >= self.max_levels:
            # Player has finished all levels
            self.message = "You Win!"
            self.game_over = True
        else:
            self.generate_level()

    def render(self) -> None:
        """Collect and draw all visible objects."""
        # Set camera on renderer (in case changed)
        self.renderer.set_camera(self.player.camera)
        faces: List[Dict] = []
        # Collect faces from platforms
        for plat in self.platforms:
            faces.extend(plat.get_faces())
        # Hazards
        for hz in self.hazards:
            faces.extend(hz.get_faces())
        # Coins
        for coin in self.coins:
            faces.extend(coin.get_faces())
        # Enemies
        for enemy in self.enemies:
            faces.extend(enemy.get_faces())
        # Exit portal
        if self.exit_portal is not None:
            faces.extend(self.exit_portal.get_faces())
        # Draw all faces
        self.renderer.draw_faces(faces)