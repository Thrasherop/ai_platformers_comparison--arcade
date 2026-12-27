from __future__ import annotations

from typing import Set

import numpy as np
from pyglet.window import key


class InputHandler:
    def __init__(self, window):
        self.window = window
        self.held_keys: Set[int] = set()
        self._jump_requested: bool = False
        self._attack_requested: bool = False

    def on_key_press(self, symbol: int):
        self.held_keys.add(symbol)
        if symbol == key.SPACE:
            self._jump_requested = True

    def on_mouse_press(self, button: int):
        # Only left click is treated as attack upstream
        self._attack_requested = True

    def on_key_release(self, symbol: int):
        if symbol in self.held_keys:
            self.held_keys.remove(symbol)

    def on_mouse_motion(self, dx: float, dy: float, camera):
        camera.yaw_degrees += dx * camera.mouse_sensitivity
        camera.pitch_degrees += -dy * camera.mouse_sensitivity
        camera.pitch_degrees = max(-89.0, min(89.0, camera.pitch_degrees))
        # Normalize yaw to avoid drift
        if camera.yaw_degrees >= 360.0 or camera.yaw_degrees <= -360.0:
            camera.yaw_degrees = ((camera.yaw_degrees + 180.0) % 360.0) - 180.0

    def sample_movement(self) -> np.ndarray:
        forward = 0.0
        right = 0.0
        if key.W in self.held_keys:
            forward += 1.0
        if key.S in self.held_keys:
            forward -= 1.0
        if key.D in self.held_keys:
            right += 1.0
        if key.A in self.held_keys:
            right -= 1.0
        return np.array([forward, right], dtype=float)

    def consume_jump_request(self) -> bool:
        if self._jump_requested:
            self._jump_requested = False
            return True
        return False

    def consume_attack_request(self) -> bool:
        if self._attack_requested:
            self._attack_requested = False
            return True
        return False


