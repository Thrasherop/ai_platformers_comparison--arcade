"""
First-person camera controller
"""

import glm
import pygame
import math

class Camera:
    def __init__(self, position):
        """Initialize the camera"""
        self.position = position
        self.front = glm.vec3(0.0, 0.0, -1.0)
        self.up = glm.vec3(0.0, 1.0, 0.0)
        self.right = glm.vec3(1.0, 0.0, 0.0)
        self.world_up = glm.vec3(0.0, 1.0, 0.0)
        
        # Euler angles
        self.yaw = -90.0  # Looking towards negative Z
        self.pitch = 0.0
        
        # Camera options
        self.movement_speed = 5.0
        self.mouse_sensitivity = 0.1
        self.zoom = 60.0
        
        # Mouse control
        self.first_mouse = True
        self.last_x = 640
        self.last_y = 360
        
        self.update_camera_vectors()
        
    def get_view_matrix(self):
        """Get the view matrix for rendering"""
        return glm.lookAt(self.position, self.position + self.front, self.up)
        
    def update_from_input(self, input_handler, delta_time):
        """Update camera from mouse input"""
        # Mouse look
        if input_handler.mouse_captured:
            mouse_x, mouse_y = input_handler.get_mouse_delta()
            
            # Apply sensitivity
            mouse_x *= self.mouse_sensitivity
            mouse_y *= self.mouse_sensitivity
            
            self.yaw += mouse_x
            self.pitch -= mouse_y  # Inverted Y
            
            # Clamp pitch
            if self.pitch > 89.0:
                self.pitch = 89.0
            if self.pitch < -89.0:
                self.pitch = -89.0
                
            self.update_camera_vectors()
            
    def update_camera_vectors(self):
        """Update camera vectors based on Euler angles"""
        # Calculate front vector
        front = glm.vec3()
        front.x = math.cos(math.radians(self.yaw)) * math.cos(math.radians(self.pitch))
        front.y = math.sin(math.radians(self.pitch))
        front.z = math.sin(math.radians(self.yaw)) * math.cos(math.radians(self.pitch))
        
        self.front = glm.normalize(front)
        
        # Re-calculate right and up vectors
        self.right = glm.normalize(glm.cross(self.front, self.world_up))
        self.up = glm.normalize(glm.cross(self.right, self.front))
        
    def get_forward_vector(self):
        """Get forward vector for movement (no vertical component)"""
        forward = glm.vec3(self.front.x, 0, self.front.z)
        if glm.length(forward) > 0:
            forward = glm.normalize(forward)
        return forward
        
    def get_right_vector(self):
        """Get right vector for movement"""
        return glm.normalize(glm.cross(self.get_forward_vector(), self.world_up)) 