import numpy as np
import glfw

GRAVITY = -9.81
JUMP_VELOCITY = 5.0
MAX_JUMP_COUNT = 2

class Player:
    def __init__(self, start_pos):
        self.pos = np.array(start_pos, dtype=np.float32)
        self.vel = np.zeros(3, dtype=np.float32)
        self.size = np.array([0.5, 1.8, 0.5])   # approximate capsule
        self.on_ground = False
        self.jump_count = 0

    def get_aabb(self):
        min_corner = self.pos - self.size * 0.5
        max_corner = self.pos + self.size * 0.5
        return min_corner, max_corner

    def update(self, dt, input_handler, camera):
        forward = camera.front
        right = camera.right
        dir_vec = np.zeros(3, dtype=np.float32)

        if input_handler.is_pressed(glfw.KEY_W):
            dir_vec += forward
        if input_handler.is_pressed(glfw.KEY_S):
            dir_vec -= forward
        if input_handler.is_pressed(glfw.KEY_A):
            dir_vec -= right
        if input_handler.is_pressed(glfw.KEY_D):
            dir_vec += right

        if np.linalg.norm(dir_vec) > 0:
            dir_vec = dir_vec / np.linalg.norm(dir_vec)
            move_speed = 5.0
            self.pos += dir_vec * move_speed * dt

        # Jump / double‑jump
        if input_handler.is_pressed(glfw.KEY_SPACE):
            if self.on_ground or self.jump_count < MAX_JUMP_COUNT:
                self.vel[1] = JUMP_VELOCITY
                self.on_ground = False
                self.jump_count += 1
                # simple single‑press handling – you may refine
                input_handler.keys[glfw.KEY_SPACE] = False

        self.vel[1] += GRAVITY * dt
        self.pos += self.vel * dt

        # Ground clamp
        if self.pos[1] < 0.9:
            self.pos[1] = 0.9
            self.vel[1] = 0
            self.on_ground = True
            self.jump_count = 0
