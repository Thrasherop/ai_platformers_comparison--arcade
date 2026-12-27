"""
Procedural 3D First-Person Platformer
Main entry point for the game
"""

import pygame
import sys
from OpenGL.GL import *
from engine.renderer import Renderer
from engine.camera import Camera
from engine.input_handler import InputHandler
from game.game_state import GameState
from game.player import Player
from game.level_generator import LevelGenerator
from ui.menu import MainMenu, PauseMenu
from ui.hud import HUD
import glm

class Game:
    def __init__(self):
        """Initialize the game"""
        pygame.init()
        
        # Display settings
        self.screen_width = 1280
        self.screen_height = 720
        self.fps = 60
        
        # Create window with OpenGL context
        pygame.display.set_mode((self.screen_width, self.screen_height), 
                               pygame.DOUBLEBUF | pygame.OPENGL)
        pygame.display.set_caption("Procedural 3D Platformer")
        
        # Hide mouse cursor for FPS control
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)
        
        # Initialize components
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen_width, self.screen_height)
        self.camera = Camera(glm.vec3(0, 2, 0))
        self.input_handler = InputHandler()
        self.game_state = GameState()
        
        # Initialize game objects
        self.player = Player(self.camera)
        self.level_generator = LevelGenerator()
        
        # UI components
        self.main_menu = MainMenu(self.screen_width, self.screen_height)
        self.pause_menu = PauseMenu(self.screen_width, self.screen_height)
        self.hud = HUD(self.screen_width, self.screen_height)
        
        # Game state
        self.running = True
        self.paused = False
        self.in_menu = True
        
        # Generate first level
        self.current_level = None
        
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            # Pass events to input handler
            self.input_handler.handle_event(event)
            
            # Handle menu events
            if self.in_menu:
                result = self.main_menu.handle_event(event)
                if result == "start":
                    self.start_new_game()
                elif result == "quit":
                    self.running = False
            elif self.paused:
                result = self.pause_menu.handle_event(event)
                if result == "resume":
                    self.paused = False
                    pygame.mouse.set_visible(False)
                    pygame.event.set_grab(True)
                elif result == "menu":
                    self.paused = False
                    self.in_menu = True
                    pygame.mouse.set_visible(True)
                    pygame.event.set_grab(False)
                elif result == "quit":
                    self.running = False
                    
        # Handle ESC for pause
        if self.input_handler.is_key_pressed(pygame.K_ESCAPE) and not self.in_menu:
            self.paused = not self.paused
            if self.paused:
                pygame.mouse.set_visible(True)
                pygame.event.set_grab(False)
            else:
                pygame.mouse.set_visible(False)
                pygame.event.set_grab(True)
                
    def start_new_game(self):
        """Start a new game"""
        self.in_menu = False
        self.game_state.reset()
        self.player.reset()
        self.generate_level(1)
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)
        
    def generate_level(self, level_number):
        """Generate a new level"""
        seed = self.game_state.get_level_seed(level_number)
        self.current_level = self.level_generator.generate_level(
            seed, level_number, self.game_state.difficulty_settings
        )
        # Set player spawn position
        spawn_pos = self.current_level.spawn_position
        self.player.set_position(spawn_pos)
        
    def update(self, delta_time):
        """Update game logic"""
        if self.in_menu or self.paused:
            return
            
        # Update input
        self.input_handler.update()
        
        # Update player
        self.player.update(delta_time, self.input_handler, self.current_level)
        
        # Update camera from player
        self.camera.position = self.player.camera_position
        self.camera.update_from_input(self.input_handler, delta_time)
        
        # Update level (enemies, platforms, etc.)
        self.current_level.update(delta_time, self.player)
        
        # Check win condition
        if self.current_level.is_level_complete(self.player.position):
            self.game_state.complete_level()
            self.generate_level(self.game_state.current_level)
            
        # Check lose condition
        if self.player.is_dead():
            self.game_state.lose_life()
            if self.game_state.is_game_over():
                self.show_game_over()
            else:
                # Respawn player
                spawn_pos = self.current_level.spawn_position
                self.player.respawn(spawn_pos)
                
    def show_game_over(self):
        """Show game over screen and return to menu"""
        # TODO: Show game over screen with stats
        self.in_menu = True
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)
        
    def render(self):
        """Render the game"""
        # Clear screen
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        if self.in_menu:
            # Render main menu
            self.main_menu.render(self.renderer)
        else:
            # Set up 3D rendering
            self.renderer.begin_3d(self.camera)
            
            # Render level
            if self.current_level:
                self.current_level.render(self.renderer)
                
            # Render player (hands/weapon in first person)
            self.player.render(self.renderer)
            
            # End 3D rendering
            self.renderer.end_3d()
            
            # Render UI
            self.renderer.begin_2d()
            
            # Render HUD
            self.hud.render(self.renderer, self.game_state, self.player)
            
            # Render pause menu if paused
            if self.paused:
                self.pause_menu.render(self.renderer)
                
            self.renderer.end_2d()
            
        # Swap buffers
        pygame.display.flip()
        
    def run(self):
        """Main game loop"""
        while self.running:
            delta_time = self.clock.tick(self.fps) / 1000.0
            
            self.handle_events()
            self.update(delta_time)
            self.render()
            
        self.cleanup()
        
    def cleanup(self):
        """Clean up resources"""
        pygame.quit()
        sys.exit()

def main():
    """Entry point"""
    game = Game()
    game.run()

if __name__ == "__main__":
    main() 