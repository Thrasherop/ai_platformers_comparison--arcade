"""
Enemy system with different enemy types and behaviors
"""

import numpy as np
import math
from OpenGL.GL import *
from OpenGL.GLU import *

class Enemy:
    def __init__(self, position):
        self.position = np.array(position, dtype=float)
        self.health = 100
        self.damage = 10
        self.active = True
        self.radius = 0.5
        self.height = 1.5
        self.score_value = 100
        
    def update(self, dt, player, level):
        """Update enemy logic"""
        pass
        
    def render(self):
        """Render the enemy"""
        if not self.active:
            return
            
        glPushMatrix()
        glTranslatef(*self.position)
        
        # Basic enemy rendering
        glColor3f(1.0, 0.0, 0.0)
        self._draw_enemy_shape()
        
        glPopMatrix()
        
    def _draw_enemy_shape(self):
        """Draw basic enemy shape"""
        # Simple capsule shape
        quadric = gluNewQuadric()
        
        # Body cylinder
        glPushMatrix()
        glRotatef(-90, 1, 0, 0)
        gluCylinder(quadric, self.radius, self.radius, self.height, 16, 1)
        glPopMatrix()
        
        # Top sphere
        glPushMatrix()
        glTranslatef(0, self.height, 0)
        gluSphere(quadric, self.radius, 16, 16)
        glPopMatrix()
        
        # Bottom sphere
        gluSphere(quadric, self.radius, 16, 16)
        
        gluDeleteQuadric(quadric)
        
    def check_player_collision(self, player_pos, player_radius):
        """Check if enemy collides with player"""
        if not self.active:
            return False
            
        dist = np.linalg.norm(player_pos - self.position)
        return dist < (self.radius + player_radius)
        
    def take_damage(self, amount):
        """Apply damage to enemy"""
        self.health -= amount
        if self.health <= 0:
            self.active = False

class PatrolEnemy(Enemy):
    def __init__(self, position):
        super().__init__(position)
        self.patrol_center = position.copy()
        self.patrol_radius = 3.0
        self.patrol_speed = 2.0
        self.patrol_angle = 0
        
    def update(self, dt, player, level):
        """Update patrol movement"""
        if not self.active:
            return
            
        # Circular patrol pattern
        self.patrol_angle += self.patrol_speed * dt
        
        self.position[0] = self.patrol_center[0] + math.cos(self.patrol_angle) * self.patrol_radius
        self.position[2] = self.patrol_center[2] + math.sin(self.patrol_angle) * self.patrol_radius
        
    def render(self):
        """Render patrol enemy"""
        if not self.active:
            return
            
        glPushMatrix()
        glTranslatef(*self.position)
        
        # Blue color for patrol enemies
        glColor3f(0.0, 0.0, 1.0)
        self._draw_enemy_shape()
        
        glPopMatrix()

class ChaserEnemy(Enemy):
    def __init__(self, position):
        super().__init__(position)
        self.chase_speed = 4.0
        self.chase_range = 10.0
        self.damage = 15
        
    def update(self, dt, player, level):
        """Update chaser AI"""
        if not self.active:
            return
            
        # Calculate distance to player
        to_player = player.position - self.position
        distance = np.linalg.norm(to_player)
        
        # Chase player if within range
        if distance < self.chase_range and distance > 0.1:
            # Move towards player
            direction = to_player / distance
            self.position += direction * self.chase_speed * dt
            
            # Simple gravity (stay on platforms)
            self.position[1] = self.position[1]  # Would need platform collision check
            
    def render(self):
        """Render chaser enemy"""
        if not self.active:
            return
            
        glPushMatrix()
        glTranslatef(*self.position)
        
        # Orange color for chasers
        glColor3f(1.0, 0.5, 0.0)
        self._draw_enemy_shape()
        
        glPopMatrix()

class ShooterEnemy(Enemy):
    def __init__(self, position):
        super().__init__(position)
        self.shoot_range = 15.0
        self.shoot_cooldown = 2.0
        self.shoot_timer = 0
        self.projectiles = []
        
    def update(self, dt, player, level):
        """Update shooter AI"""
        if not self.active:
            return
            
        # Update projectiles
        for projectile in self.projectiles[:]:
            projectile.update(dt)
            if projectile.check_hit(player):
                player.take_damage(5)
                self.projectiles.remove(projectile)
            elif projectile.lifetime <= 0:
                self.projectiles.remove(projectile)
        
        # Calculate distance to player
        to_player = player.position - self.position
        distance = np.linalg.norm(to_player)
        
        # Shoot at player if within range
        if distance < self.shoot_range:
            self.shoot_timer -= dt
            
            if self.shoot_timer <= 0:
                # Create projectile
                direction = to_player / distance
                self.projectiles.append(Projectile(
                    self.position + np.array([0, self.height / 2, 0]),
                    direction
                ))
                self.shoot_timer = self.shoot_cooldown
                
    def render(self):
        """Render shooter enemy"""
        if not self.active:
            return
            
        # Render enemy
        glPushMatrix()
        glTranslatef(*self.position)
        
        # Purple color for shooters
        glColor3f(0.5, 0.0, 1.0)
        self._draw_enemy_shape()
        
        glPopMatrix()
        
        # Render projectiles
        for projectile in self.projectiles:
            projectile.render()

class Projectile:
    def __init__(self, position, direction):
        self.position = position.copy()
        self.velocity = direction * 10.0  # Projectile speed
        self.radius = 0.2
        self.lifetime = 5.0
        
    def update(self, dt):
        """Update projectile position"""
        self.position += self.velocity * dt
        self.lifetime -= dt
        
    def check_hit(self, player):
        """Check if projectile hits player"""
        dist = np.linalg.norm(player.position + np.array([0, 1, 0]) - self.position)
        return dist < (self.radius + player.radius)
        
    def render(self):
        """Render projectile"""
        glPushMatrix()
        glTranslatef(*self.position)
        
        # Yellow projectile
        glColor3f(1.0, 1.0, 0.0)
        
        quadric = gluNewQuadric()
        gluSphere(quadric, self.radius, 8, 8)
        gluDeleteQuadric(quadric)
        
        glPopMatrix() 