"""
input_handler.py - Captures keyboard input from tkinter and tracks pressed keys.

Tkinter provides event callbacks for key presses and releases. This module
defines an InputHandler that binds to these events on the root window and
maintains a set of currently pressed keys. The rest of the game can query
this object to determine movement or actions.

Keys are stored using their keysym strings (e.g. 'w', 'space', 'Left',
'Escape'). The input handler also exposes a `paused` attribute which can be
toggled when the Escape key is pressed.

Usage:
    handler = InputHandler(root)
    if handler.is_pressed('w'):
        # move forward
    if handler.paused:
        # show pause menu
"""

from __future__ import annotations

import tkinter as tk
from typing import Set, Optional


class InputHandler:
    """Tracks keyboard state and provides pause toggle via Escape."""

    def __init__(self, root: tk.Tk) -> None:
        self.pressed: Set[str] = set()
        self.paused: bool = False
        # Mouse movement deltas (accumulated between frames)
        self.mouse_dx: float = 0.0
        self.mouse_dy: float = 0.0
        self._last_mouse_x: Optional[int] = None
        self._last_mouse_y: Optional[int] = None
        # Bind key events
        root.bind_all("<KeyPress>", self._on_key_press)
        root.bind_all("<KeyRelease>", self._on_key_release)
        # Bind mouse motion for looking around
        root.bind_all("<Motion>", self._on_mouse_move)

    def _on_key_press(self, event: tk.Event) -> None:
        key = event.keysym
        # Toggle pause on Escape press
        if key == 'Escape' and 'Escape' not in self.pressed:
            self.paused = not self.paused
        self.pressed.add(key)

    def _on_key_release(self, event: tk.Event) -> None:
        key = event.keysym
        self.pressed.discard(key)

    def is_pressed(self, key: str) -> bool:
        """Check if a key (keysym) is currently pressed."""
        return key in self.pressed

    def _on_mouse_move(self, event: tk.Event) -> None:
        """Accumulate relative mouse movement for look control."""
        if self._last_mouse_x is None or self._last_mouse_y is None:
            self._last_mouse_x, self._last_mouse_y = event.x, event.y
            return
        dx = event.x - self._last_mouse_x
        dy = event.y - self._last_mouse_y
        self._last_mouse_x, self._last_mouse_y = event.x, event.y
        # Accumulate deltas
        self.mouse_dx += dx
        self.mouse_dy += dy

    def clear(self) -> None:
        """Clear all pressed keys (useful when resetting the game)."""
        self.pressed.clear()