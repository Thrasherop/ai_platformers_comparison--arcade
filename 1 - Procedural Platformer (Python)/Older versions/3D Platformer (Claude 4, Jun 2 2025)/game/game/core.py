"""
Core game class that manages game states and flow
"""

import pygame
from enum import Enum
from .menu import MenuState, PauseMenu, GameOverMenu
from .level import Level
from .player import Player
from .hud import HUD

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4

class Game:
    def __init__(self, display):
        self.display = display
        self.state = GameState.MENU
        
        # Game components
        self.menu = MenuState()
        self.pause_menu = PauseMenu()
        self.game_over_menu = GameOverMenu()
        self.player = None
        self.level = None
        self.hud = None
        
        # Game state
        self.current_level_num = 1
        self.score = 0
        self.lives = 3
        self.seed = 12345  # Initial seed
        
    def start_new_game(self):
        """Start a new game"""
        self.current_level_num = 1
        self.score = 0
        self.lives = 3
        self.seed = 12345
        
        # Initialize player
        self.player = Player()
        
        # Generate first level
        self.level = Level(self.seed, self.current_level_num)
        self.player.set_position(self.level.start_pos)
        
        # Initialize HUD
        self.hud = HUD(self.display)
        
        self.state = GameState.PLAYING
        
    def next_level(self):
        """Progress to the next level"""
        self.current_level_num += 1
        self.seed = hash((self.seed, self.current_level_num)) % 2**32
        
        # Bonus score for completing level
        self.score += 1000 * self.current_level_num
        
        # Generate new level
        self.level = Level(self.seed, self.current_level_num)
        self.player.set_position(self.level.start_pos)
        self.player.reset_for_new_level()
        
    def handle_event(self, event):
        """Handle pygame events"""
        if self.state == GameState.MENU:
            action = self.menu.handle_event(event)
            if action == "start":
                self.start_new_game()
            elif action == "quit":
                pygame.quit()
                
        elif self.state == GameState.PLAYING:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.state = GameState.PAUSED
            else:
                self.player.handle_event(event)
                
        elif self.state == GameState.PAUSED:
            action = self.pause_menu.handle_event(event)
            if action == "resume":
                self.state = GameState.PLAYING
            elif action == "quit":
                self.state = GameState.MENU
                
        elif self.state == GameState.GAME_OVER:
            action = self.game_over_menu.handle_event(event)
            if action == "restart":
                self.start_new_game()
            elif action == "quit":
                self.state = GameState.MENU
                
    def update(self, dt):
        """Update game state"""
        if self.state == GameState.PLAYING:
            # Update player
            self.player.update(dt, self.level)
            
            # Update level (enemies, platforms, etc)
            self.level.update(dt, self.player)
            
            # Check win condition
            if self.level.is_at_exit(self.player.position):
                self.next_level()
                
            # Check death condition
            if self.player.health <= 0:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over_menu.set_stats(self.score, self.current_level_num)
                    self.state = GameState.GAME_OVER
                else:
                    # Respawn player
                    self.player.respawn(self.level.start_pos)
                    
            # Update score
            self.score += self.level.collect_score()
            
    def render(self):
        """Render the current game state"""
        if self.state == GameState.MENU:
            self.menu.render()
            
        elif self.state == GameState.PLAYING:
            # Render 3D world
            self.player.setup_camera()
            self.level.render()
            
            # Render HUD (2D overlay)
            self.hud.render(self.player.health, self.score, self.current_level_num, self.lives)
            
        elif self.state == GameState.PAUSED:
            # Render game in background
            self.player.setup_camera()
            self.level.render()
            # Render pause menu overlay
            self.pause_menu.render()
            
        elif self.state == GameState.GAME_OVER:
            self.game_over_menu.render() 