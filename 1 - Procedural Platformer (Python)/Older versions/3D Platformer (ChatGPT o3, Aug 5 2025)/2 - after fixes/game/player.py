import pygame
import math

GRAVITY = -20.0

class Player:
    def __init__(self, game_state):
        self.camera = game_state.level.camera_ref  # will be set externally
        self.state = game_state
        self.vel_y = 0.0
        self.on_ground = False
        self.can_double = True
        self.jump_strength = 7.0

    def reset(self):
        self.camera.pos = [0.0, 4.0, -12.0]
        self.vel_y = 0.0
        self.on_ground = False
        self.can_double = True

    def jump(self):
        if self.on_ground:
            self.vel_y = self.jump_strength
            self.on_ground = False
        elif self.can_double:
            self.vel_y = self.jump_strength
            self.can_double = False

    def update(self, dt, platforms):
        self.vel_y += GRAVITY * dt
        self.camera.pos[1] += self.vel_y * dt

        # Simple ground/platform collision
        self.on_ground = False
        for p in platforms:
            if abs(self.camera.pos[0] - p.x) < p.w/2 and abs(self.camera.pos[2] - p.z) < p.d/2:
                if self.camera.pos[1] <= p.y + 1.0 and self.camera.pos[1] >= p.y - 1.0 and self.vel_y <= 0:
                    self.camera.pos[1] = p.y
                    self.vel_y = 0.0
                    self.on_ground = True
                    self.can_double = True
                    break

        # Respawn if fall
        if self.camera.pos[1] < -50:
            self.state.lives -= 1
            if self.state.lives <= 0:
                self.state.reset_level()
            else:
                self.reset()
