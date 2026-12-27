"""
Input handler for keyboard and mouse events
"""

import pygame
import glm

class InputHandler:
    def __init__(self):
        """Initialize the input handler"""
        self.keys = {}
        self.keys_pressed = {}  # Keys that were just pressed this frame
        self.mouse_buttons = {}
        self.mouse_x = 0
        self.mouse_y = 0
        self.mouse_dx = 0
        self.mouse_dy = 0
        self.mouse_captured = True
        self.mouse_sensitivity = 0.1
        
        # Center mouse initially
        self.screen_center_x = 640
        self.screen_center_y = 360
        
    def handle_event(self, event):
        """Handle pygame events"""
        if event.type == pygame.KEYDOWN:
            self.keys[event.key] = True
            self.keys_pressed[event.key] = True
            
        elif event.type == pygame.KEYUP:
            self.keys[event.key] = False
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.mouse_buttons[event.button] = True
            
        elif event.type == pygame.MOUSEBUTTONUP:
            self.mouse_buttons[event.button] = False
            
    def update(self):
        """Update input state - call once per frame"""
        # Clear single-frame events
        self.keys_pressed.clear()
        
        # Update mouse delta if captured
        if self.mouse_captured:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            self.mouse_dx = mouse_x - self.screen_center_x
            self.mouse_dy = mouse_y - self.screen_center_y
            
            # Re-center mouse
            pygame.mouse.set_pos(self.screen_center_x, self.screen_center_y)
        else:
            self.mouse_dx = 0
            self.mouse_dy = 0
            
    def is_key_down(self, key):
        """Check if a key is currently held down"""
        return self.keys.get(key, False)
        
    def is_key_pressed(self, key):
        """Check if a key was just pressed this frame"""
        return self.keys_pressed.get(key, False)
        
    def is_mouse_button_down(self, button):
        """Check if a mouse button is held down"""
        return self.mouse_buttons.get(button, False)
        
    def get_mouse_delta(self):
        """Get mouse movement delta"""
        return self.mouse_dx, self.mouse_dy
        
    def get_movement_vector(self):
        """Get normalized movement vector from WASD keys"""
        move = glm.vec3(0)
        
        if self.is_key_down(pygame.K_w):
            move.z -= 1
        if self.is_key_down(pygame.K_s):
            move.z += 1
        if self.is_key_down(pygame.K_a):
            move.x -= 1
        if self.is_key_down(pygame.K_d):
            move.x += 1
            
        if glm.length(move) > 0:
            move = glm.normalize(move)
            
        return move
        
    def set_mouse_captured(self, captured):
        """Set whether mouse is captured for FPS controls"""
        self.mouse_captured = captured
        pygame.mouse.set_visible(not captured)
        pygame.event.set_grab(captured)
        
        if captured:
            # Re-center mouse when capturing
            pygame.mouse.set_pos(self.screen_center_x, self.screen_center_y) 