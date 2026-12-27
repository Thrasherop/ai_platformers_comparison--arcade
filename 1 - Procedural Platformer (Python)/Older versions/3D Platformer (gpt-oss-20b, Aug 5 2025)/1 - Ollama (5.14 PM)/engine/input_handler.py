import glfw
from collections import defaultdict

class InputHandler:
    def __init__(self, window):
        self.window = window
        self.keys = defaultdict(bool)
        self.mouse_delta = [0.0, 0.0]

        glfw.set_key_callback(window, self._key_callback)
        glfw.set_cursor_pos_callback(window, self._mouse_callback)
        glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_DISABLED)

    def _key_callback(self, window, key, scancode, action, mods):
        self.keys[key] = action != glfw.RELEASE

    def _mouse_callback(self, window, xpos, ypos):
        if not hasattr(self, "_last_pos"):
            self._last_pos = (xpos, ypos)
            return
        dx = xpos - self._last_pos[0]
        dy = ypos - self._last_pos[1]
        self.mouse_delta[0] += dx
        self.mouse_delta[1] += dy
        self._last_pos = (xpos, ypos)

    def get_mouse_delta(self):
        dx, dy = self.mouse_delta
        self.mouse_delta = [0.0, 0.0]
        return dx, dy

    def is_pressed(self, key):
        return self.keys[key]
