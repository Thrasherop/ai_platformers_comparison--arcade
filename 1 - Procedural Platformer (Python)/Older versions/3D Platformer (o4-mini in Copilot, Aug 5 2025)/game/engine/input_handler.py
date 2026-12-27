import sys
import pygame
from pygame.locals import QUIT, KEYDOWN, KEYUP, MOUSEMOTION

class InputHandler:
    def __init__(self):
        self.keys = {}
        self.prev_keys = {}
        self.dx = 0.0
        self.dy = 0.0
        # capture and hide the mouse
        pygame.event.set_grab(True)
        pygame.mouse.set_visible(False)
        self.last_mouse = pygame.mouse.get_pos()

    def poll_events(self):
        self.prev_keys = self.keys.copy()
        self.dx = 0.0
        self.dy = 0.0
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == KEYDOWN:
                self.keys[event.key] = True
            elif event.type == KEYUP:
                self.keys[event.key] = False
            elif event.type == MOUSEMOTION:
                mx, my = event.pos
                lx, ly = self.last_mouse
                self.dx = mx - lx
                self.dy = ly - my
                self.last_mouse = (mx, my)