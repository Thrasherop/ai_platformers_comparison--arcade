# player.py
import numpy as np
import glfw


def normalize(v):
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


class Player:
    def __init__(self, position=np.array([0.0, 1.8, 0.0], dtype=np.float32)):
        self.pos      = np.array(position, dtype=np.float32)
        self.size     = np.array([0.6, 1.8, 0.6], dtype=np.float32)   # width, height, depth
        self.velocity = np.zeros(3, dtype=np.float32)
        self.on_ground                 = False
        self.double_jump_available     = True

        self.jump_speed      = 7.5
        self.gravity         = -20.0
        self.max_fall_speed  = -30.0

    def reset(self, pos):
        self.pos = np.array(pos, dtype=np.float32)
        self.velocity.fill(0)
        self.on_ground                 = False
        self.double_jump_available     = True

    def get_aabb(self):
        half = self.size / 2.0
        return self.pos - half, self.pos + half

    def update(self, dt, input_handler, camera, platforms, enemies, game_state):
        speed = 5.0

        # ---- Movement direction relative to camera ----
        dir_vec = np.zeros(3, dtype=np.float32)
        if input_handler.is_key_pressed(glfw.KEY_W):
            dir_vec += camera.front
        if input_handler.is_key_pressed(glfw.KEY_S):
            dir_vec -= camera.front
        if input_handler.is_key_pressed(glfw.KEY_A):
            dir_vec -= camera.right
        if input_handler.is_key_pressed(glfw.KEY_D):
            dir_vec += camera.right

        dir_vec[1] = 0.0
        if np.linalg.norm(dir_vec) > 0:
            dir_vec = normalize(dir_vec)

        self.velocity[0] = dir_vec[0] * speed
        self.velocity[2] = dir_vec[2] * speed

        # ---- Jump / double jump ----
        if input_handler.is_key_just_pressed(glfw.KEY_SPACE):
            if self.on_ground:
                self.velocity[1] = self.jump_speed
                self.on_ground = False
            elif self.double_jump_available:
                self.velocity[1] = self.jump_speed
                self.double_jump_available = False

        # ---- Gravity ----
        self.velocity[1] += self.gravity * dt
        if self.velocity[1] < self.max_fall_speed:
            self.velocity[1] = self.max_fall_speed

        # Proposed new position
        new_pos = self.pos + self.velocity * dt

        # Reset on_ground flag; will be set if collision occurs from above
        self.on_ground = False

        # ---- Platform collision (simple Y‑only resolution) ----
        new_min = new_pos - self.size / 2.0
        new_max = new_pos + self.size / 2.0

        for plat in platforms:
            p_min = plat['pos'] - plat['size'] / 2.0
            p_max = plat['pos'] + plat['size'] / 2.0

            if (
                new_min[0] < p_max[0]
                and new_max[0] > p_min[0]
                and new_min[1] < p_max[1]
                and new_max[1] > p_min[1]
                and new_min[2] < p_max[2]
                and new_max[2] > p_min[2]
            ):
                # Falling onto platform?
                if self.velocity[1] <= 0:
                    new_pos[1] = plat['pos'][1] + plat['size'][1]/2.0 + self.size[1]/2.0
                    self.velocity[1] = 0
                    self.on_ground = True
                    self.double_jump_available = True

        # Update position
        self.pos = new_pos
