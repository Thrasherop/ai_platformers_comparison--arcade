"""
Collectible items system
"""

import numpy as np
import math
from OpenGL.GL import *
from OpenGL.GLU import *

class Collectible:
    def __init__(self, position, id):
        self.position = np.array(position, dtype=float)
        self.id = id
        self.active = True
        self.value = 50
        self.radius = 0.3
        self.rotation = 0
        self.hover_offset = 0
        self.time = 0
        
    def update(self, dt):
        """Update collectible animation"""
        if not self.active:
            return
            
        self.time += dt
        
        # Rotate
        self.rotation += 90 * dt
        
        # Hover up and down
        self.hover_offset = math.sin(self.time * 3) * 0.2
        
    def check_collection(self, player_pos, player_radius):
        """Check if player collected this item"""
        if not self.active:
            return False
            
        dist = np.linalg.norm(player_pos - self.position)
        return dist < (self.radius + player_radius)
        
    def render(self):
        """Render the collectible"""
        if not self.active:
            return
            
        glPushMatrix()
        glTranslatef(self.position[0], self.position[1] + self.hover_offset, self.position[2])
        glRotatef(self.rotation, 0, 1, 0)
        
        # Golden color
        glColor3f(1.0, 0.8, 0.0)
        
        # Draw a star shape
        self._draw_star()
        
        glPopMatrix()
        
    def _draw_star(self):
        """Draw a 3D star shape"""
        # Simple diamond shape for now
        scale = self.radius
        
        glBegin(GL_TRIANGLES)
        
        # Top pyramid
        glNormal3f(0, 1, 0)
        glVertex3f(0, scale, 0)
        glVertex3f(-scale, 0, 0)
        glVertex3f(0, 0, scale)
        
        glVertex3f(0, scale, 0)
        glVertex3f(0, 0, scale)
        glVertex3f(scale, 0, 0)
        
        glVertex3f(0, scale, 0)
        glVertex3f(scale, 0, 0)
        glVertex3f(0, 0, -scale)
        
        glVertex3f(0, scale, 0)
        glVertex3f(0, 0, -scale)
        glVertex3f(-scale, 0, 0)
        
        # Bottom pyramid
        glNormal3f(0, -1, 0)
        glVertex3f(0, -scale, 0)
        glVertex3f(0, 0, scale)
        glVertex3f(-scale, 0, 0)
        
        glVertex3f(0, -scale, 0)
        glVertex3f(scale, 0, 0)
        glVertex3f(0, 0, scale)
        
        glVertex3f(0, -scale, 0)
        glVertex3f(0, 0, -scale)
        glVertex3f(scale, 0, 0)
        
        glVertex3f(0, -scale, 0)
        glVertex3f(-scale, 0, 0)
        glVertex3f(0, 0, -scale)
        
        glEnd() 