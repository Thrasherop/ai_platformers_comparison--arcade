"""
Player controller for first-person movement and actions
"""

import pygame
import math
import numpy as np
from OpenGL.GL import *
from OpenGL.GLU import *

class Player:
    def __init__(self):
        # Position and orientation
        self.position = np.array([0.0, 2.0, 0.0], dtype=float)
        self.rotation = [0.0, 0.0]  # [yaw, pitch]
        self.velocity = np.array([0.0, 0.0, 0.0], dtype=float)
        
        # Movement parameters
        self.move_speed = 8.0
        self.jump_force = 10.0
        self.gravity = -20.0
        self.mouse_sensitivity = 0.002
        
        # Player state
        self.health = 100
        self.max_health = 100
        self.on_ground = False
        self.jump_count = 0
        self.max_jumps = 2  # Double jump
        
        # Camera parameters
        self.eye_height = 1.8
        
        # Input state
        self.move_forward = False
        self.move_backward = False
        self.move_left = False
        self.move_right = False
        self.mouse_captured = True
        
        # Capture mouse
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)
        
        # Collision parameters
        self.radius = 0.4
        self.height = 1.8
        
    def set_position(self, pos):
        """Set player position"""
        self.position = np.array(pos, dtype=float)
        self.velocity = np.array([0.0, 0.0, 0.0], dtype=float)
        
    def respawn(self, pos):
        """Respawn player at position with full health"""
        self.set_position(pos)
        self.health = self.max_health
        self.rotation = [0.0, 0.0]
        
    def reset_for_new_level(self):
        """Reset player state for new level"""
        self.velocity = np.array([0.0, 0.0, 0.0], dtype=float)
        self.jump_count = 0
        self.on_ground = False
        
    def handle_event(self, event):
        """Handle input events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w:
                self.move_forward = True
            elif event.key == pygame.K_s:
                self.move_backward = True
            elif event.key == pygame.K_a:
                self.move_left = True
            elif event.key == pygame.K_d:
                self.move_right = True
            elif event.key == pygame.K_SPACE:
                self.jump()
                
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_w:
                self.move_forward = False
            elif event.key == pygame.K_s:
                self.move_backward = False
            elif event.key == pygame.K_a:
                self.move_left = False
            elif event.key == pygame.K_d:
                self.move_right = False
                
        elif event.type == pygame.MOUSEMOTION and self.mouse_captured:
            # Mouse look
            dx, dy = event.rel
            self.rotation[0] += dx * self.mouse_sensitivity
            self.rotation[1] -= dy * self.mouse_sensitivity
            
            # Clamp pitch
            self.rotation[1] = max(-1.5, min(1.5, self.rotation[1]))
            
    def jump(self):
        """Perform jump if allowed"""
        if self.jump_count < self.max_jumps:
            self.velocity[1] = self.jump_force
            self.jump_count += 1
            
    def update(self, dt, level):
        """Update player state"""
        # Calculate movement direction
        move_dir = np.array([0.0, 0.0, 0.0])
        
        # Forward/backward movement
        if self.move_forward:
            move_dir[0] += math.sin(self.rotation[0])
            move_dir[2] += math.cos(self.rotation[0])
        if self.move_backward:
            move_dir[0] -= math.sin(self.rotation[0])
            move_dir[2] -= math.cos(self.rotation[0])
            
        # Strafe movement
        if self.move_left:
            move_dir[0] += math.cos(self.rotation[0])
            move_dir[2] -= math.sin(self.rotation[0])
        if self.move_right:
            move_dir[0] -= math.cos(self.rotation[0])
            move_dir[2] += math.sin(self.rotation[0])
            
        # Normalize movement direction
        if np.linalg.norm(move_dir) > 0:
            move_dir = move_dir / np.linalg.norm(move_dir)
            
        # Apply movement
        self.velocity[0] = move_dir[0] * self.move_speed
        self.velocity[2] = move_dir[2] * self.move_speed
        
        # Apply gravity
        self.velocity[1] += self.gravity * dt
        
        # Update position
        new_position = self.position + self.velocity * dt
        
        # Check collisions with level
        new_position, self.on_ground = level.check_player_collision(
            self.position, new_position, self.radius, self.height
        )
        
        # Reset jump count if on ground
        if self.on_ground and self.velocity[1] <= 0:
            self.jump_count = 0
            self.velocity[1] = 0
            
        self.position = new_position
        
        # Check if fallen off the world
        if self.position[1] < -10:
            self.health = 0
            
    def setup_camera(self):
        """Set up the camera transformation for first-person view"""
        glLoadIdentity()
        
        # Calculate eye position
        eye_pos = self.position + np.array([0, self.eye_height, 0])
        
        # Calculate look direction
        look_x = eye_pos[0] + math.sin(self.rotation[0]) * math.cos(self.rotation[1])
        look_y = eye_pos[1] + math.sin(self.rotation[1])
        look_z = eye_pos[2] + math.cos(self.rotation[0]) * math.cos(self.rotation[1])
        
        # Set camera
        gluLookAt(
            eye_pos[0], eye_pos[1], eye_pos[2],  # Eye position
            look_x, look_y, look_z,              # Look at
            0, 1, 0                              # Up vector
        )
        
    def take_damage(self, amount):
        """Apply damage to player"""
        self.health = max(0, self.health - amount) 