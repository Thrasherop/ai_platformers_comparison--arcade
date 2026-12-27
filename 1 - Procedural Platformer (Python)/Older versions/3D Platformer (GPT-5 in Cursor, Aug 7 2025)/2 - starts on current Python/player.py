from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np

from camera import FirstPersonCamera
from platforms import Platform


GRAVITY = -18.0
PLAYER_RADIUS = 0.3
PLAYER_HEIGHT = 1.8


@dataclass
class Player:
    position: np.ndarray = field(default_factory=lambda: np.array([0.0, 2.0, 0.0], dtype=float))
    velocity: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 0.0], dtype=float))
    on_ground: bool = False
    can_double_jump: bool = True

    move_speed: float = 6.0
    jump_strength: float = 8.5

    def reset(self, position: np.ndarray):
        self.position = position.copy()
        self.velocity[:] = 0.0
        self.on_ground = False
        self.can_double_jump = True

    def request_jump(self):
        if self.on_ground:
            self.velocity[1] = self.jump_strength
            self.on_ground = False
            self.can_double_jump = True
        elif self.can_double_jump:
            self.velocity[1] = self.jump_strength
            self.can_double_jump = False

    def update(self, dt: float, desired_move_local: np.ndarray, camera: FirstPersonCamera, platforms: List[Platform]):
        # Convert desired move into world space using camera yaw
        forward_input = desired_move_local[0]
        right_input = desired_move_local[1]
        move_input = np.array([forward_input, right_input], dtype=float)
        input_norm = np.linalg.norm(move_input)
        if input_norm > 1e-6:
            move_input /= input_norm

        forward = camera.forward_vector()
        right = camera.right_vector()
        forward[1] = 0.0
        right[1] = 0.0
        forward /= (np.linalg.norm(forward) or 1.0)
        right /= (np.linalg.norm(right) or 1.0)
        move_dir = forward * move_input[0] + right * move_input[1]

        horizontal_velocity = move_dir * self.move_speed
        self.velocity[0] = horizontal_velocity[0]
        self.velocity[2] = horizontal_velocity[2]

        # Apply gravity
        self.velocity[1] += GRAVITY * dt

        # Continuous swept AABB movement and sliding
        self.on_ground = False
        self._swept_move(platforms, dt)

    def _aabb_min_at(self, pos: np.ndarray) -> np.ndarray:
        return np.array([pos[0] - PLAYER_RADIUS, pos[1], pos[2] - PLAYER_RADIUS], dtype=float)

    def _aabb_max_at(self, pos: np.ndarray) -> np.ndarray:
        return np.array([pos[0] + PLAYER_RADIUS, pos[1] + PLAYER_HEIGHT, pos[2] + PLAYER_RADIUS], dtype=float)

    # --- Robust continuous collision + sliding ---
    def _swept_move(self, platforms: List[Platform], dt: float):
        # Box representing the player centered at mid-height
        half_extents = np.array([PLAYER_RADIUS, PLAYER_HEIGHT * 0.5, PLAYER_RADIUS], dtype=float)
        center = np.array([self.position[0], self.position[1] + half_extents[1], self.position[2]], dtype=float)
        velocity = self.velocity.copy()

        remaining = 1.0
        max_steps = 5
        epsilon = 1e-5

        # Resolve initial penetration via minimal translation (iterate to handle deep overlaps)
        for _ in range(4):
            translation = self._resolve_static_overlaps(center, half_extents, platforms)
            if translation is None:
                break
            center += translation
            if translation[1] > 0.0 and self.velocity[1] <= 0.0:
                self.on_ground = True
                self.can_double_jump = True

        for _ in range(max_steps):
            if remaining <= 0.0:
                break
            delta = velocity * (dt * remaining)
            if float(np.linalg.norm(delta)) < 1e-6:
                break

            hit, t_first, hit_normal = self._sweep_against_world(center, half_extents, delta, platforms)
            if not hit:
                center += delta
                break

            # Advance to impact
            move_time = max(0.0, min(1.0, t_first))
            travel = delta * move_time
            center += travel
            remaining *= (1.0 - move_time)

            # Nudge out to avoid sticking
            center += hit_normal * epsilon

            # Grounding
            if hit_normal[1] > 0.6 and self.velocity[1] <= 0.0:
                self.on_ground = True
                self.can_double_jump = True

            # Slide along surface
            vn = float(np.dot(velocity, hit_normal))
            if vn < 0.0:
                velocity = velocity - hit_normal * vn

        # Commit position
        self.position = np.array([center[0], center[1] - half_extents[1], center[2]], dtype=float)
        # Clamp vertical velocity when grounded
        if self.on_ground and self.velocity[1] < 0.0:
            self.velocity[1] = 0.0

    def _resolve_static_overlaps(self, center: np.ndarray, half_extents: np.ndarray, platforms: List[Platform]) -> Optional[np.ndarray]:
        best_translation: Optional[np.ndarray] = None
        min_penetration = float('inf')
        for pf in platforms:
            expanded_min = pf.min_corner - half_extents
            expanded_max = pf.max_corner + half_extents
            if not (
                expanded_min[0] <= center[0] <= expanded_max[0]
                and expanded_min[1] <= center[1] <= expanded_max[1]
                and expanded_min[2] <= center[2] <= expanded_max[2]
            ):
                continue
            # Penetrations to exit box on each axis
            pen_x = min(expanded_max[0] - center[0], center[0] - expanded_min[0])
            pen_y = min(expanded_max[1] - center[1], center[1] - expanded_min[1])
            pen_z = min(expanded_max[2] - center[2], center[2] - expanded_min[2])

            if pen_x <= pen_y and pen_x <= pen_z:
                dir_sign = -1.0 if (center[0] - expanded_min[0]) < (expanded_max[0] - center[0]) else 1.0
                translation = np.array([dir_sign * pen_x, 0.0, 0.0], dtype=float)
                pen = pen_x
            elif pen_y <= pen_z:
                dir_sign = -1.0 if (center[1] - expanded_min[1]) < (expanded_max[1] - center[1]) else 1.0
                translation = np.array([0.0, dir_sign * pen_y, 0.0], dtype=float)
                pen = pen_y
            else:
                dir_sign = -1.0 if (center[2] - expanded_min[2]) < (expanded_max[2] - center[2]) else 1.0
                translation = np.array([0.0, 0.0, dir_sign * pen_z], dtype=float)
                pen = pen_z

            if pen < min_penetration:
                min_penetration = pen
                best_translation = translation

        if best_translation is not None:
            # Add a tiny extra push to avoid re-penetration in the same frame
            best_translation = best_translation + (best_translation / (np.linalg.norm(best_translation) or 1.0)) * 1e-4
        return best_translation

    def _sweep_against_world(self, center: np.ndarray, half_extents: np.ndarray, delta: np.ndarray, platforms: List[Platform]) -> Tuple[bool, float, np.ndarray]:
        earliest_t = 1.0
        hit_normal = np.array([0.0, 0.0, 0.0], dtype=float)
        hit_any = False
        for pf in platforms:
            expanded_min = pf.min_corner - half_extents
            expanded_max = pf.max_corner + half_extents
            hit, t_enter, n = self._ray_aabb(center, delta, expanded_min, expanded_max)
            if hit and 0.0 <= t_enter < earliest_t:
                earliest_t = t_enter
                hit_normal = n
                hit_any = True
        return hit_any, earliest_t, hit_normal

    def _ray_aabb(self, origin: np.ndarray, delta: np.ndarray, box_min: np.ndarray, box_max: np.ndarray) -> Tuple[bool, float, np.ndarray]:
        t_min = 0.0
        t_max = 1.0
        hit_normal = np.array([0.0, 0.0, 0.0], dtype=float)
        for axis in range(3):
            if abs(delta[axis]) < 1e-10:
                if origin[axis] < box_min[axis] or origin[axis] > box_max[axis]:
                    return False, 1.0, hit_normal
            else:
                inv = 1.0 / delta[axis]
                t1 = (box_min[axis] - origin[axis]) * inv
                t2 = (box_max[axis] - origin[axis]) * inv
                # Normal points outward from the face we enter
                n_axis = np.array([0.0, 0.0, 0.0], dtype=float)
                n_axis[axis] = -1.0 if t1 > t2 else 1.0
                t_enter_axis = min(t1, t2)
                t_exit_axis = max(t1, t2)
                if t_enter_axis > t_min:
                    t_min = t_enter_axis
                    hit_normal = n_axis
                t_max = min(t_max, t_exit_axis)
                if t_min > t_max:
                    return False, 1.0, hit_normal
        if t_min < 0.0 or t_min > 1.0:
            return False, 1.0, hit_normal
        return True, t_min, hit_normal


