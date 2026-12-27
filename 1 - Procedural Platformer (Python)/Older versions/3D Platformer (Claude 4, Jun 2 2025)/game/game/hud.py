"""
HUD (Heads-Up Display) for showing game information
"""

import pygame
from OpenGL.GL import *
from OpenGL.GLU import *

class HUD:
    def __init__(self, display):
        self.display_width = display[0]
        self.display_height = display[1]
        
    def render(self, health, score, level, lives):
        """Render the HUD overlay"""
        # Save current matrices
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.display_width, self.display_height, 0, -1, 1)
        
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        # Disable depth test for 2D rendering
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        
        # Enable blending for transparency
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        # Health bar
        self._render_health_bar(health)
        
        # Score
        self._render_score(score)
        
        # Level
        self._render_level(level)
        
        # Lives
        self._render_lives(lives)
        
        # Restore states
        glDisable(GL_BLEND)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        
        # Restore matrices
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
    def _render_health_bar(self, health):
        """Render the health bar"""
        bar_width = 200
        bar_height = 20
        x = 20
        y = 20
        
        # Background
        glColor4f(0.2, 0.2, 0.2, 0.8)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + bar_width, y)
        glVertex2f(x + bar_width, y + bar_height)
        glVertex2f(x, y + bar_height)
        glEnd()
        
        # Health fill
        health_percent = health / 100.0
        if health_percent > 0.5:
            glColor4f(0, 1, 0, 0.8)
        elif health_percent > 0.25:
            glColor4f(1, 1, 0, 0.8)
        else:
            glColor4f(1, 0, 0, 0.8)
            
        glBegin(GL_QUADS)
        glVertex2f(x + 2, y + 2)
        glVertex2f(x + 2 + (bar_width - 4) * health_percent, y + 2)
        glVertex2f(x + 2 + (bar_width - 4) * health_percent, y + bar_height - 2)
        glVertex2f(x + 2, y + bar_height - 2)
        glEnd()
        
        # Border
        glColor4f(1, 1, 1, 0.8)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(x, y)
        glVertex2f(x + bar_width, y)
        glVertex2f(x + bar_width, y + bar_height)
        glVertex2f(x, y + bar_height)
        glEnd()
        
        # Text placeholder
        self._render_text_placeholder("Health", x + 5, y + 30)
        
    def _render_score(self, score):
        """Render the score"""
        x = self.display_width - 200
        y = 20
        
        # Background
        glColor4f(0, 0, 0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + 180, y)
        glVertex2f(x + 180, y + 40)
        glVertex2f(x, y + 40)
        glEnd()
        
        # Score text placeholder
        self._render_text_placeholder(f"Score: {score}", x + 10, y + 25)
        
    def _render_level(self, level):
        """Render the current level"""
        x = self.display_width / 2 - 60
        y = 20
        
        # Background
        glColor4f(0, 0, 0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + 120, y)
        glVertex2f(x + 120, y + 40)
        glVertex2f(x, y + 40)
        glEnd()
        
        # Level text placeholder
        self._render_text_placeholder(f"Level {level}", x + 10, y + 25)
        
    def _render_lives(self, lives):
        """Render remaining lives"""
        x = 20
        y = 60
        
        # Draw heart icons for lives
        for i in range(lives):
            self._render_heart(x + i * 35, y)
            
    def _render_heart(self, x, y):
        """Render a heart icon"""
        glColor4f(1, 0, 0, 0.8)
        size = 15
        
        # Simple heart shape using triangles
        glBegin(GL_TRIANGLES)
        # Left bump
        glVertex2f(x + size * 0.5, y)
        glVertex2f(x, y + size * 0.3)
        glVertex2f(x + size * 0.3, y + size * 0.5)
        
        # Right bump
        glVertex2f(x + size * 0.5, y)
        glVertex2f(x + size * 0.7, y + size * 0.5)
        glVertex2f(x + size, y + size * 0.3)
        
        # Bottom point
        glVertex2f(x + size * 0.5, y + size)
        glVertex2f(x, y + size * 0.3)
        glVertex2f(x + size, y + size * 0.3)
        glEnd()
        
    def _render_text_placeholder(self, text, x, y):
        """Render a text placeholder"""
        # In a real implementation, we'd use bitmap fonts
        # For now, just draw a colored rectangle
        glColor4f(1, 1, 1, 0.8)
        text_width = len(text) * 8
        
        glBegin(GL_QUADS)
        glVertex2f(x, y - 8)
        glVertex2f(x + text_width, y - 8)
        glVertex2f(x + text_width, y + 8)
        glVertex2f(x, y + 8)
        glEnd() 