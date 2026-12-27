"""Keyboard and mouse input."""
import pygame


class InputHandler:
    def __init__(self):
        self.keys_down = set()
        self.keys_pressed = set()     # pressed this frame
        self.mouse_dx = 0
        self.mouse_dy = 0
        self.mouse_down = False
        self.mouse_clicked = False    # left button pressed this frame
        self.mouse_pos = (0, 0)
        self.mouse_moved = False
        self.quit_requested = False
        self.focus_lost = False
        self.grabbed = False

    def set_grab(self, grab):
        self.grabbed = grab
        pygame.event.set_grab(grab)
        pygame.mouse.set_visible(not grab)
        pygame.mouse.get_rel()  # flush accumulated motion
        self.mouse_dx = self.mouse_dy = 0

    def begin_frame(self):
        self.keys_pressed.clear()
        self.mouse_dx = 0
        self.mouse_dy = 0
        self.mouse_clicked = False
        self.mouse_moved = False
        self.focus_lost = False

    def process_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit_requested = True
            elif event.type == pygame.KEYDOWN:
                self.keys_down.add(event.key)
                self.keys_pressed.add(event.key)
            elif event.type == pygame.KEYUP:
                self.keys_down.discard(event.key)
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
                self.mouse_moved = True
                if self.grabbed:
                    self.mouse_dx += event.rel[0]
                    self.mouse_dy += event.rel[1]
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.mouse_down = True
                self.mouse_clicked = True
                self.mouse_pos = event.pos
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.mouse_down = False
            elif event.type == pygame.WINDOWFOCUSLOST:
                self.focus_lost = True
                self.keys_down.clear()
                self.mouse_down = False

    def is_down(self, key):
        return key in self.keys_down

    def was_pressed(self, *keys):
        return any(k in self.keys_pressed for k in keys)
