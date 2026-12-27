"""Main menu, pause menu and full-screen message screens."""
import pygame

from ui.hud import text


class Menu:
    def __init__(self, title, items, subtitle=""):
        self.title = title
        self.items = list(items)
        self.subtitle = subtitle
        self.selected = 0
        self.rects = []

    def handle_input(self, inp):
        """Returns the chosen item label or None."""
        if inp.was_pressed(pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % len(self.items)
        if inp.was_pressed(pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % len(self.items)
        if inp.mouse_moved:
            for i, r in enumerate(self.rects):
                if r.collidepoint(inp.mouse_pos):
                    self.selected = i
        if inp.was_pressed(pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return self.items[self.selected]
        if inp.mouse_clicked:
            for i, r in enumerate(self.rects):
                if r.collidepoint(inp.mouse_pos):
                    return self.items[i]
        return None

    def key(self):
        return ("menu", self.title, self.selected, self.subtitle)

    def draw(self, surface, footer_lines=()):
        w, h = surface.get_size()
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 120))
        surface.blit(shade, (0, 0))
        text(surface, self.title, (w / 2, h * 0.22), 64, (255, 255, 255), anchor="center", bold=True)
        if self.subtitle:
            text(surface, self.subtitle, (w / 2, h * 0.22 + 54), 22, (220, 220, 220), anchor="center")
        self.rects = []
        for i, item in enumerate(self.items):
            y = h * 0.45 + i * 58
            sel = i == self.selected
            box = pygame.Rect(0, 0, 340, 48)
            box.center = (w / 2, y)
            pygame.draw.rect(surface, (255, 255, 255, 70) if sel else (0, 0, 0, 120), box, border_radius=8)
            pygame.draw.rect(surface, (255, 255, 255, 200) if sel else (255, 255, 255, 60), box, 2,
                             border_radius=8)
            text(surface, item, box.center, 30, (255, 240, 150) if sel else (230, 230, 230),
                 anchor="center", bold=sel)
            self.rects.append(box)
        for i, line in enumerate(footer_lines):
            text(surface, line, (w / 2, h - 40 - (len(footer_lines) - 1 - i) * 26), 18,
                 (200, 200, 200), anchor="center")


def draw_message_screen(surface, title, lines, prompt, title_color=(255, 255, 255)):
    w, h = surface.get_size()
    shade = pygame.Surface((w, h), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 150))
    surface.blit(shade, (0, 0))
    text(surface, title, (w / 2, h * 0.25), 60, title_color, anchor="center", bold=True)
    for i, line in enumerate(lines):
        text(surface, line, (w / 2, h * 0.38 + i * 34), 26, (235, 235, 235), anchor="center")
    if prompt:
        text(surface, prompt, (w / 2, h * 0.82), 26, (255, 240, 150), anchor="center", bold=True)


CONTROLS_LINES = [
    "WASD ........ move",
    "Mouse ....... look around",
    "Space ....... jump (press again in the air to double jump)",
    "Left click .. fire energy bolt",
    "Jump on Grunts (red) and Wisps (purple) to stomp them",
    "Sentries (orange) must be shot - 3 hits",
    "ESC ......... pause      R ... restart level (when dead)",
    "",
    "Climb through the platform cloud to the portal high above.",
    "Follow the compass (top) and the light beacon; the bar on the right is altitude.",
    "Blue platforms slide, cyan lifts carry you up, brown ones crumble,",
    "yellow pads bounce you high. Touch flags for checkpoints.",
    "Side branches hide green gems. Spikes and red lasers hurt.",
]
