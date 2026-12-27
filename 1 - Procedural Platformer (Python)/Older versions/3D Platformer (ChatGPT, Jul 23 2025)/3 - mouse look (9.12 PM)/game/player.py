"""
player.py - Defines the Player class controlling movement and physics.

The player has a position, velocity and bounding box size. It can move
forward/backward/strafe, jump and double jump. Gravity is applied each
frame and collisions with platforms are handled to allow landing on top of
platforms. The player owns a Camera which is updated to follow the player's
head position and orientation.
"""

from __future__ import annotations

import numpy as np
from typing import List, Optional

from engine.camera import Camera
from typing import Any


class Player:
    """Represents the player character in the game."""

    def __init__(self, start_pos: np.ndarray, world_up: np.ndarray = np.array([0.0, 1.0, 0.0])) -> None:
        # Player's world position (centre of bounding box)
        self.pos = start_pos.astype(float)
        # Player's velocity vector
        self.vel = np.zeros(3, dtype=float)
        # Size of bounding box (half extents). Width and depth radius; height half
        self.size = np.array([0.3, 0.9, 0.3], dtype=float)
        # Movement properties
        self.speed = 6.0  # units per second
        self.jump_velocity = 6.5  # initial velocity when jumping
        self.gravity = 12.0  # gravitational acceleration
        # Flags
        self.grounded = False
        self.can_double_jump = False
        # Input state tracking for jump
        self._prev_space_down = False
        # Orientation: yaw (heading) and pitch (looking up/down) in radians
        self.yaw = 0.0
        self.pitch = 0.0
        self.yaw_speed = 1.8  # radians/sec
        self.pitch_speed = 1.4
        # Camera offset: player's eye height above centre
        self.eye_offset = np.array([0.0, 0.8, 0.0], dtype=float)
        self.camera = Camera(self.pos + self.eye_offset, self.yaw, self.pitch)
        # World up for constructing right vector during movement
        self.world_up = world_up

    def update(self, dt: float, input_handler: Any, platforms: List[object], hazards: List[object], enemies: List[object]) -> Optional[str]:
        """
        Update the player's state.

        Args:
            dt: Time delta since last update in seconds.
            input_handler: The InputHandler for reading key state.
            platforms: List of Platform objects for collision detection.
            hazards: List of hazard Platform objects.
            enemies: List of Enemy objects.

        Returns:
            A string if the player died or level completed; None otherwise.
        """
        # Handle rotation input (arrow keys). Yaw rotates around Y, pitch around X.
        # Invert arrow controls to produce intuitive motion: Up=look up, Down=look down, Left=turn left, Right=turn right
        if input_handler.is_pressed('Left'):
            self.yaw -= self.yaw_speed * dt
        if input_handler.is_pressed('Right'):
            self.yaw += self.yaw_speed * dt
        if input_handler.is_pressed('Up'):
            self.pitch -= self.pitch_speed * dt
        if input_handler.is_pressed('Down'):
            self.pitch += self.pitch_speed * dt
        # Apply mouse movement for looking around if available (InputHandler accumulates deltas)
        if hasattr(input_handler, 'mouse_dx') and hasattr(input_handler, 'mouse_dy'):
            sensitivity = 0.003  # radians per pixel
            self.yaw -= input_handler.mouse_dx * sensitivity
            self.pitch -= input_handler.mouse_dy * sensitivity
            # Reset accumulated deltas
            input_handler.mouse_dx = 0.0
            input_handler.mouse_dy = 0.0
        # Clamp pitch to avoid flipping
        max_pitch = np.deg2rad(85.0)
        self.pitch = max(-max_pitch, min(max_pitch, self.pitch))
        # Handle horizontal movement input (WASD). Compute move direction in XZ plane relative to yaw.
        move_dir = np.zeros(3, dtype=float)
        # Compute forward vector such that yaw=0 looks along the negative Z axis (into the screen).
        # This aligns W (forward) with depth. A positive yaw rotates the view left.
        forward = np.array([np.sin(self.yaw), 0.0, -np.cos(self.yaw)])
        # Right vector is the cross product of forward and world up (0,1,0)
        right = np.array([np.cos(self.yaw), 0.0, np.sin(self.yaw)])
        if input_handler.is_pressed('w') or input_handler.is_pressed('W'):
            move_dir += forward
        if input_handler.is_pressed('s') or input_handler.is_pressed('S'):
            move_dir -= forward
        if input_handler.is_pressed('a') or input_handler.is_pressed('A'):
            move_dir -= right
        if input_handler.is_pressed('d') or input_handler.is_pressed('D'):
            move_dir += right
        # Normalize move direction if non-zero
        if np.linalg.norm(move_dir) > 0.001:
            move_dir = move_dir / np.linalg.norm(move_dir)
        # Horizontal velocity (x and z). We separate vertical velocity to allow jumping/gravity
        horizontal_vel = move_dir * self.speed
        # Apply horizontal movement
        self.pos[0] += horizontal_vel[0] * dt
        self.pos[2] += horizontal_vel[2] * dt
        # Handle jump input on press (space). Use prev state to avoid continuous jumping.
        space_down = input_handler.is_pressed('space') or input_handler.is_pressed('Space')
        if space_down and not self._prev_space_down:
            # Jump pressed this frame
            if self.grounded:
                self.vel[1] = self.jump_velocity
                self.grounded = False
                self.can_double_jump = True
            elif self.can_double_jump:
                self.vel[1] = self.jump_velocity
                self.can_double_jump = False
        self._prev_space_down = space_down
        # Apply gravity
        self.vel[1] -= self.gravity * dt
        # Save previous vertical position before applying velocity
        prev_y = self.pos[1]
        # Apply vertical velocity
        self.pos[1] += self.vel[1] * dt
        # Collision detection with platforms: land on top surfaces
        grounded_this_frame = False
        for plat in platforms:
            # Platform top y coordinate
            plat_top = plat.position[1] + plat.size[1]
            # Compute player's bottom position before and after movement
            prev_bottom = prev_y - self.size[1]
            new_bottom = self.pos[1] - self.size[1]
            # Check if moving downward and crossed the top surface
            if self.vel[1] < 0.0 and prev_bottom >= plat_top >= new_bottom - 1e-3:
                # Check horizontal overlap (x and z)
                dx = abs(self.pos[0] - plat.position[0])
                dz = abs(self.pos[2] - plat.position[2])
                if dx <= (plat.size[0] + self.size[0]) and dz <= (plat.size[2] + self.size[2]):
                    # Land on platform
                    grounded_this_frame = True
                    self.grounded = True
                    self.can_double_jump = True
                    # Snap player to top surface
                    self.pos[1] = plat_top + self.size[1] + 1e-4
                    self.vel[1] = 0.0
                    break
        if not grounded_this_frame:
            self.grounded = False
        # Collision with hazards or enemies
        # Check if player intersects hazard bounding boxes
        for hz in hazards:
            if self._intersects(hz):
                return 'hazard'
        for enemy in enemies:
            if self._intersects(enemy):
                return 'enemy'
        return None

    def _intersects(self, obj: object) -> bool:
        """Check axis‑aligned bounding box intersection with another object."""
        # obj expected to have position and size attributes
        dx = abs(self.pos[0] - obj.position[0])
        dy = abs(self.pos[1] - obj.position[1])
        dz = abs(self.pos[2] - obj.position[2])
        return (dx <= (self.size[0] + obj.size[0]) and
                dy <= (self.size[1] + obj.size[1]) and
                dz <= (self.size[2] + obj.size[2]))

    def update_camera(self) -> None:
        """Update the internal camera to match the player's position and orientation."""
        # Update camera position: player's position plus eye offset
        cam_pos = self.pos + self.eye_offset
        self.camera.position = cam_pos
        self.camera.yaw = self.yaw
        self.camera.pitch = self.pitch

    def reset(self, pos: np.ndarray) -> None:
        """Reset the player's position and velocity (used on respawn)."""
        self.pos = pos.astype(float)
        self.vel = np.zeros(3, dtype=float)
        self.grounded = False
        self.can_double_jump = False
        self._prev_space_down = False
        # Optionally reset orientation
        # Keep yaw/pitch to allow continuous orientation