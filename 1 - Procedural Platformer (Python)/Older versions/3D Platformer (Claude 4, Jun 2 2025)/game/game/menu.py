"""
Menu system for the game
"""

import pygame
from OpenGL.GL import *
from OpenGL.GLU import *

class MenuState:
    def __init__(self):
        self.selected_option = 0
        self.options = ["Start Game", "Quit"]
        
    def handle_event(self, event):
        """Handle menu input events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected_option == 0:
                    return "start"
                elif self.selected_option == 1:
                    return "quit"
        return None
        
    def render(self):
        """Render the main menu"""
        # Set up 2D rendering
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, 1280, 720, 0, -1, 1)
        
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        
        # Clear screen
        glClearColor(0.1, 0.1, 0.2, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        # Title
        self._render_text("3D PLATFORMER ADVENTURE", 640, 200, 2.0, (1, 1, 1))
        
        # Menu options
        for i, option in enumerate(self.options):
            color = (1, 1, 0) if i == self.selected_option else (0.7, 0.7, 0.7)
            self._render_text(option, 640, 350 + i * 60, 1.5, color)
        
        # Instructions
        self._render_text("Use UP/DOWN arrows to select, ENTER to confirm", 640, 550, 0.8, (0.5, 0.5, 0.5))
        
        # Restore matrices
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
    def _render_text(self, text, x, y, scale, color):
        """Render text at position"""
        # Simple text rendering using quads
        glColor3f(*color)
        
        # Center text
        text_width = len(text) * 10 * scale
        x = x - text_width / 2
        
        # This is a placeholder - in a real implementation, we'd use bitmap fonts
        # For now, just draw a rectangle to represent text
        glBegin(GL_QUADS)
        glVertex2f(x - 5, y - 10 * scale)
        glVertex2f(x + text_width + 5, y - 10 * scale)
        glVertex2f(x + text_width + 5, y + 10 * scale)
        glVertex2f(x - 5, y + 10 * scale)
        glEnd()

class PauseMenu:
    def __init__(self):
        self.selected_option = 0
        self.options = ["Resume", "Quit to Menu"]
        
    def handle_event(self, event):
        """Handle pause menu input"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected_option == 0:
                    return "resume"
                elif self.selected_option == 1:
                    return "quit"
            elif event.key == pygame.K_ESCAPE:
                return "resume"
        return None
        
    def render(self):
        """Render pause menu overlay"""
        # Set up 2D rendering
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, 1280, 720, 0, -1, 1)
        
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        
        # Semi-transparent overlay
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        glColor4f(0, 0, 0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(1280, 0)
        glVertex2f(1280, 720)
        glVertex2f(0, 720)
        glEnd()
        
        # Title
        self._render_text("PAUSED", 640, 250, 2.0, (1, 1, 1))
        
        # Options
        for i, option in enumerate(self.options):
            color = (1, 1, 0) if i == self.selected_option else (0.7, 0.7, 0.7)
            self._render_text(option, 640, 350 + i * 60, 1.2, color)
        
        glDisable(GL_BLEND)
        
        # Restore matrices
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
    def _render_text(self, text, x, y, scale, color):
        """Render text at position"""
        glColor3f(*color)
        text_width = len(text) * 10 * scale
        x = x - text_width / 2
        
        glBegin(GL_QUADS)
        glVertex2f(x - 5, y - 10 * scale)
        glVertex2f(x + text_width + 5, y - 10 * scale)
        glVertex2f(x + text_width + 5, y + 10 * scale)
        glVertex2f(x - 5, y + 10 * scale)
        glEnd()

class GameOverMenu:
    def __init__(self):
        self.selected_option = 0
        self.options = ["Try Again", "Quit to Menu"]
        self.final_score = 0
        self.highest_level = 0
        
    def set_stats(self, score, level):
        """Set final game statistics"""
        self.final_score = score
        self.highest_level = level
        
    def handle_event(self, event):
        """Handle game over menu input"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected_option == 0:
                    return "restart"
                elif self.selected_option == 1:
                    return "quit"
        return None
        
    def render(self):
        """Render game over screen"""
        # Set up 2D rendering
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, 1280, 720, 0, -1, 1)
        
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        
        # Clear screen
        glClearColor(0.1, 0.0, 0.0, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        # Title
        self._render_text("GAME OVER", 640, 150, 3.0, (1, 0, 0))
        
        # Stats
        self._render_text(f"Final Score: {self.final_score}", 640, 280, 1.2, (1, 1, 1))
        self._render_text(f"Highest Level: {self.highest_level}", 640, 340, 1.2, (1, 1, 1))
        
        # Options
        for i, option in enumerate(self.options):
            color = (1, 1, 0) if i == self.selected_option else (0.7, 0.7, 0.7)
            self._render_text(option, 640, 450 + i * 60, 1.2, color)
        
        # Restore matrices
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
    def _render_text(self, text, x, y, scale, color):
        """Render text at position"""
        glColor3f(*color)
        text_width = len(text) * 10 * scale
        x = x - text_width / 2
        
        glBegin(GL_QUADS)
        glVertex2f(x - 5, y - 10 * scale)
        glVertex2f(x + text_width + 5, y - 10 * scale)
        glVertex2f(x + text_width + 5, y + 10 * scale)
        glVertex2f(x - 5, y + 10 * scale)
        glEnd() 