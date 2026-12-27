"""
Platform system for the game
"""

import numpy as np
from OpenGL.GL import *
import math

class Platform:
    def __init__(self, position, size, biome):
        self.position = np.array(position, dtype=float)
        self.size = np.array(size, dtype=float)
        self.biome = biome
        self.active = True
        self.color = biome.platform_color
        
    def update(self, dt, player):
        """Update platform state"""
        pass
        
    def render(self):
        """Render the platform"""
        if not self.active:
            return
            
        glPushMatrix()
        glTranslatef(*self.position)
        
        # Set platform color
        glColor3f(*self.color)
        
        # Draw a simple box
        self._draw_box(self.size)
        
        glPopMatrix()
        
    def _draw_box(self, size):
        """Draw a 3D box"""
        x, y, z = size[0] / 2, size[1] / 2, size[2] / 2
        
        glBegin(GL_QUADS)
        
        # Top face
        glNormal3f(0, 1, 0)
        glVertex3f(-x, y, -z)
        glVertex3f(x, y, -z)
        glVertex3f(x, y, z)
        glVertex3f(-x, y, z)
        
        # Bottom face
        glNormal3f(0, -1, 0)
        glVertex3f(-x, -y, -z)
        glVertex3f(-x, -y, z)
        glVertex3f(x, -y, z)
        glVertex3f(x, -y, -z)
        
        # Front face
        glNormal3f(0, 0, 1)
        glVertex3f(-x, -y, z)
        glVertex3f(-x, y, z)
        glVertex3f(x, y, z)
        glVertex3f(x, -y, z)
        
        # Back face
        glNormal3f(0, 0, -1)
        glVertex3f(-x, -y, -z)
        glVertex3f(x, -y, -z)
        glVertex3f(x, y, -z)
        glVertex3f(-x, y, -z)
        
        # Left face
        glNormal3f(-1, 0, 0)
        glVertex3f(-x, -y, -z)
        glVertex3f(-x, y, -z)
        glVertex3f(-x, y, z)
        glVertex3f(-x, -y, z)
        
        # Right face
        glNormal3f(1, 0, 0)
        glVertex3f(x, -y, -z)
        glVertex3f(x, -y, z)
        glVertex3f(x, y, z)
        glVertex3f(x, y, -z)
        
        glEnd()
        
    def check_collision(self, old_pos, new_pos, radius, height):
        """Check collision with player"""
        if not self.active:
            return new_pos, False
            
        # Platform bounds
        min_x = self.position[0] - self.size[0] / 2
        max_x = self.position[0] + self.size[0] / 2
        min_y = self.position[1] - self.size[1] / 2
        max_y = self.position[1] + self.size[1] / 2
        min_z = self.position[2] - self.size[2] / 2
        max_z = self.position[2] + self.size[2] / 2
        
        # Expand bounds by player radius
        min_x -= radius
        max_x += radius
        min_z -= radius
        max_z += radius
        
        # Check if player is within platform bounds
        final_pos = new_pos.copy()
        on_ground = False
        
        # Check horizontal collision
        if (new_pos[1] < max_y + height and new_pos[1] > min_y):
            # X-axis collision
            if (old_pos[0] <= min_x and new_pos[0] > min_x and 
                new_pos[2] > min_z and new_pos[2] < max_z):
                final_pos[0] = min_x
            elif (old_pos[0] >= max_x and new_pos[0] < max_x and 
                  new_pos[2] > min_z and new_pos[2] < max_z):
                final_pos[0] = max_x
                
            # Z-axis collision
            if (old_pos[2] <= min_z and new_pos[2] > min_z and 
                new_pos[0] > min_x and new_pos[0] < max_x):
                final_pos[2] = min_z
            elif (old_pos[2] >= max_z and new_pos[2] < max_z and 
                  new_pos[0] > min_x and new_pos[0] < max_x):
                final_pos[2] = max_z
        
        # Check vertical collision (landing on platform)
        if (new_pos[0] > min_x and new_pos[0] < max_x and 
            new_pos[2] > min_z and new_pos[2] < max_z):
            if old_pos[1] >= max_y and new_pos[1] <= max_y:
                final_pos[1] = max_y
                on_ground = True
                
        return final_pos, on_ground

class MovingPlatform(Platform):
    def __init__(self, position, size, direction, move_range, biome):
        super().__init__(position, size, biome)
        self.start_position = position.copy()
        self.direction = np.array(direction, dtype=float)
        self.move_range = move_range
        self.time = 0
        self.speed = 2.0
        
    def update(self, dt, player):
        """Update moving platform"""
        self.time += dt
        
        # Sinusoidal movement
        offset = math.sin(self.time * self.speed) * self.move_range
        self.position = self.start_position + self.direction * offset
        
    def render(self):
        """Render moving platform with different color"""
        if not self.active:
            return
            
        glPushMatrix()
        glTranslatef(*self.position)
        
        # Slightly different color to indicate it's moving
        glColor3f(
            self.color[0] * 0.8,
            self.color[1] * 0.8,
            self.color[2] * 1.2
        )
        
        self._draw_box(self.size)
        
        glPopMatrix()

class CollapsingPlatform(Platform):
    def __init__(self, position, size, biome):
        super().__init__(position, size, biome)
        self.collapse_timer = -1
        self.collapse_delay = 0.5
        self.collapse_duration = 2.0
        self.original_y = position[1]
        self.shaking = False
        
    def update(self, dt, player):
        """Update collapsing platform"""
        if self.collapse_timer >= 0:
            self.collapse_timer += dt
            
            if self.collapse_timer < self.collapse_delay:
                # Shake before collapse
                self.shaking = True
                shake_amount = 0.1 * (self.collapse_timer / self.collapse_delay)
                self.position[0] = self.position[0] + np.random.uniform(-shake_amount, shake_amount)
                self.position[2] = self.position[2] + np.random.uniform(-shake_amount, shake_amount)
            else:
                # Collapse
                self.shaking = False
                fall_progress = (self.collapse_timer - self.collapse_delay) / self.collapse_duration
                self.position[1] = self.original_y - fall_progress * 20
                
                if self.position[1] < -20:
                    self.active = False
                    
    def check_collision(self, old_pos, new_pos, radius, height):
        """Check collision and trigger collapse"""
        final_pos, on_ground = super().check_collision(old_pos, new_pos, radius, height)
        
        # Start collapse timer if player lands on platform
        if on_ground and self.collapse_timer < 0:
            self.collapse_timer = 0
            
        return final_pos, on_ground
        
    def render(self):
        """Render collapsing platform"""
        if not self.active:
            return
            
        glPushMatrix()
        glTranslatef(*self.position)
        
        # Red tint to indicate danger
        if self.shaking:
            glColor3f(1.0, 0.3, 0.3)
        else:
            glColor3f(
                self.color[0] * 0.8,
                self.color[1] * 0.3,
                self.color[2] * 0.3
            )
        
        self._draw_box(self.size)
        
        glPopMatrix() 