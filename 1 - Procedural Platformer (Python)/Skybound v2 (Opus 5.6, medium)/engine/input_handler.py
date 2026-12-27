"""Keyboard and mouse input, turned into per-frame state."""
import pygame


class InputHandler:
    def __init__(self):
        self.held = set()
        self.pressed = set()      # keys that went down this frame
        self.clicked = False      # left button went down this frame
        self.mouse_dx = 0
        self.mouse_dy = 0
        self.mouse_pos = (0, 0)
        self.mouse_moved = False
        self.captured = False
        self._skip_motion = 0

    def begin_frame(self):
        self.pressed.clear()
        self.clicked = False
        self.mouse_dx = self.mouse_dy = 0
        self.mouse_moved = False

    def process(self, event):
        if event.type == pygame.KEYDOWN:
            self.held.add(event.key)
            self.pressed.add(event.key)
        elif event.type == pygame.KEYUP:
            self.held.discard(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.clicked = True
            self.mouse_pos = event.pos
        elif event.type == pygame.MOUSEMOTION:
            self.mouse_pos = event.pos
            self.mouse_moved = True
            if self._skip_motion > 0:   # the jump caused by grabbing the cursor
                self._skip_motion -= 1
            else:
                self.mouse_dx += event.rel[0]
                self.mouse_dy += event.rel[1]
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.held.clear()

    def set_captured(self, on):
        """Hide and lock the cursor for mouse look, or give it back for menus."""
        if on == self.captured:
            return
        self.captured = on
        pygame.mouse.set_visible(not on)
        pygame.event.set_grab(on)
        pygame.mouse.set_relative_mode(on)
        self._skip_motion = 1 if on else 0
        if on:
            self.mouse_dx = self.mouse_dy = 0

    def movement(self):
        """(strafe, forward), each -1..1."""
        def axis(neg, pos):
            return (any(k in self.held for k in pos)) - (any(k in self.held for k in neg))
        return (axis((pygame.K_a, pygame.K_LEFT), (pygame.K_d, pygame.K_RIGHT)),
                axis((pygame.K_s, pygame.K_DOWN), (pygame.K_w, pygame.K_UP)))
