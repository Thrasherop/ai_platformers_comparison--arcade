"""Mouse capture and edge-triggered actions, independent of render rate."""

import pygame

from game.player import Controls


class InputHandler:
    def __init__(self):
        self.captured = False
        self.keys = set()
        self.fire_down = self.fire_pressed = self.jump_pressed = False
        self.ignore_motion = False

    def capture(self, state):
        if self.captured == state:
            return
        self.captured = state
        self.keys.clear()
        self.fire_down = self.fire_pressed = self.jump_pressed = False
        pygame.event.set_grab(state)
        pygame.mouse.set_visible(not state)
        pygame.mouse.get_rel()
        self.ignore_motion = state

    def handle(self, event, camera, profile):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and event.key not in self.keys:
                self.jump_pressed = True
            self.keys.add(event.key)
        elif event.type == pygame.KEYUP:
            self.keys.discard(event.key)
        elif event.type == pygame.MOUSEMOTION and self.captured:
            if self.ignore_motion:
                self.ignore_motion = False
            else:
                camera.turn(*event.rel, profile.sensitivity / 100, profile.inverted)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.fire_down = self.fire_pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.fire_down = False

    def sample(self):
        keys = self.keys
        controls = Controls(
            (pygame.K_w in keys) - (pygame.K_s in keys),
            (pygame.K_d in keys) - (pygame.K_a in keys),
            self.jump_pressed,
            self.fire_down or self.fire_pressed,
        )
        self.jump_pressed = self.fire_pressed = False
        return controls
