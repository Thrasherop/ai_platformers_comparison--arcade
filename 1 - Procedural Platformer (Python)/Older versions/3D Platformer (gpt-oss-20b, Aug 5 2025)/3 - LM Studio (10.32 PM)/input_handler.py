# input_handler.py
import glfw


class InputHandler:
    def __init__(self):
        self.keys          = set()
        self.just_pressed  = set()
        self.mouse_dx      = 0.0
        self.mouse_dy      = 0.0
        self.last_mouse_pos = None

    # GLFW key callback
    def key_callback(self, window, key, scancode, action, mods):
        if action == glfw.PRESS:
            self.keys.add(key)
            self.just_pressed.add(key)
        elif action == glfw.RELEASE:
            self.keys.discard(key)

    # GLFW cursor position callback
    def mouse_move_callback(self, window, xpos, ypos):
        if self.last_mouse_pos is None:
            self.last_mouse_pos = (xpos, ypos)
            return

        dx = xpos - self.last_mouse_pos[0]
        dy = ypos - self.last_mouse_pos[1]

        self.mouse_dx += dx
        self.mouse_dy += dy

        self.last_mouse_pos = (xpos, ypos)

    def reset(self):
        """Clear per‑frame state."""
        self.just_pressed.clear()
        self.mouse_dx = 0.0
        self.mouse_dy = 0.0

    def is_key_pressed(self, key):
        return key in self.keys

    def is_key_just_pressed(self, key):
        return key in self.just_pressed
