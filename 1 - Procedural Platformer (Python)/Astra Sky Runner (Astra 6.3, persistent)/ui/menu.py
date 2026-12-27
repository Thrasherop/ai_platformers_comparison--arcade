"""Clickable menus. Button layout is shared by drawing and hit testing."""

from functools import lru_cache

import pygame

from game.game_state import Mode
from ui.paint import CYAN, GOLD, HEART, INK, LINE, MILK, MUTED, Canvas, wordmark

BUTTONS = {
    "start": ("Start run", "play"),
    "controls": ("How to play", "help"),
    "options": ("Settings", "settings"),
    "exit": ("Quit", "quit"),
    "resume": ("Resume", "play"),
    "menu": ("Main menu", "quit"),
    "retry": ("Retry level", "retry"),
    "new": ("New run", "retry"),
    "advance": ("Next level", "right"),
    "back": ("Back", "back"),
    "cancel": ("Keep playing", "play"),
    "confirm": ("End run", "quit"),
}
PAGES = {
    Mode.MENU: ("start", "controls", "options", "exit"),
    Mode.PAUSE: ("resume", "controls", "options", "menu"),
    Mode.DEAD: ("retry", "menu"),
    Mode.OVER: ("new", "menu"),
    Mode.CLEAR: ("advance", "menu"),
}
SETTING_LABELS = {
    "sensitivity": "Mouse sensitivity",
    "fov": "Field of view",
    "inverted": "Invert vertical look",
    "volume": "Sound effects",
    "fullscreen": "Fullscreen",
}


@lru_cache(maxsize=4)
def wash(size):
    """Deep blue on the left, transparent across the vista on the right."""
    w, h = size
    line = pygame.Surface((w, 1), pygame.SRCALPHA)
    scale = min(w / 1280, h / 720)
    for x in range(w):
        u = min(1.0, max(0.0, (x / scale - 155) / 716))
        fade = u * u * (3 - 2 * u)
        line.set_at((x, 0), (7, 24, 48, round(244 * (1 - fade))))
    return pygame.transform.scale(line, size)


def timer(t):
    return f"{int(t) // 60}:{int(t) % 60:02}"


class Menu:
    def __init__(self):
        self.reset()

    def reset(self):
        self.page = "root"
        self.selected = 0
        self.parent = 0

    def show(self, page):
        self.parent = self.selected
        self.page = page
        self.selected = 0

    def back(self):
        self.page = "root"
        self.selected = self.parent

    def choices(self, mode):
        if self.page == "controls":
            return ("back",)
        if self.page == "options":
            return (*SETTING_LABELS, "back")
        if self.page == "confirm":
            return ("cancel", "confirm")
        return PAGES[mode]

    def rows(self, c, mode):
        x, y, w, h, step = c.cx - 180, c.cy + 59, 360, 54, 67
        if self.page == "controls":
            x, y, w = c.cx - 156, c.cy + 213, 312
        elif self.page == "options":
            x, y, w, h, step = c.cx - 241, c.cy - 138, 482, 52, 61
        elif self.page == "confirm":
            y = c.cy + 5
        elif mode == Mode.MENU:
            x, y, w, h, step = 90, c.cy - 42, 340, 56, 66
        elif mode == Mode.PAUSE:
            y = c.cy - 67
        elif mode == Mode.CLEAR:
            y = c.cy + 102
        for i, key in enumerate(self.choices(mode)):
            yield key, (x, y + i * step, w, h)

    def event(self, e, surface, mode):
        choices = self.choices(mode)
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s, pygame.K_TAB):
                d = -1 if e.key in (pygame.K_UP, pygame.K_w) else 1
                self.selected = (self.selected + d) % len(choices)
                return "focus", 0
            if e.key == pygame.K_ESCAPE:
                if self.page != "root":
                    return "back", 0
                if mode == Mode.PAUSE:
                    return "resume", 0
                if mode != Mode.MENU:
                    return "menu", 0
                return None
            if e.key == pygame.K_r and self.page == "root" and mode in (Mode.DEAD, Mode.OVER):
                return choices[0], 0
            key = choices[self.selected]
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                return key, 1
            if (
                self.page == "options"
                and key in SETTING_LABELS
                and e.key in (pygame.K_a, pygame.K_LEFT, pygame.K_d, pygame.K_RIGHT)
            ):
                return key, -1 if e.key in (pygame.K_a, pygame.K_LEFT) else 1
        if e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            c = Canvas(surface)
            for i, (key, rect) in enumerate(self.rows(c, mode)):
                target = c.rect(*rect)
                if target.collidepoint(e.pos):
                    self.selected = i
                    if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                        return key, (-1 if e.pos[0] < target.right - 96 * c.scale else 1)
                    break
        return None

    def _home(self, c, profile):
        c.surface.blit(wash(c.surface.get_size()), (0, 0))
        y = c.cy - 230
        c.surface.blit(wordmark(round(477 * c.scale)), c.pt(84, y))
        c.text("SKY RUNNER", 95, y + 118, 22, GOLD, "bold", spacing=9)
        c.line(342, y + 119, 469, y + 119, (205, 222, 227, 121), 2)
        for i in range(3):
            c.line(482 + i * 11, y + 126, 488 + i * 11, y + 111, GOLD, 4)
        c.icon("trophy", 104, c.h - 51, 24, GOLD)
        c.text("BEST", 127, c.h - 51, 15, MUTED, "bold", spacing=2)
        c.text(f"{profile.high_score:06}", 193, c.h - 51, 23, MILK, "mono")
        c.line(295, c.h - 61, 295, c.h - 41, LINE, 2)
        c.icon("flag", 323, c.h - 51, 20, CYAN)
        c.text(f"LEVEL {profile.best_level:02}", 345, c.h - 51, 15, MUTED, spacing=2)

    def _controls(self, c):
        x, y = c.cx - 322, c.cy - 300
        c.panel(x, y, 644, 600, (10, 27, 50, 248), 23)
        c.text("HOW TO PLAY", c.cx, y + 53, 34, MILK, "heavy", "center", 1)
        rows = (
            ("W A S D", "Move"),
            ("MOUSE", "Look around"),
            ("SPACE", "Jump. Press again in the air."),
            ("LEFT CLICK", "Fire or activate the exit gate"),
            ("ESC", "Pause or resume"),
            ("R", "Retry after losing a life"),
        )
        for i, (key, desc) in enumerate(rows):
            yy = y + 114 + i * 47
            c.key(key, x + 109, yy, 125)
            c.text(desc, x + 198, yy, 19, MILK, "text")
        c.line(x + 42, y + 389, x + 602, y + 389, LINE)
        c.icon("double", x + 68, y + 421, 27, GOLD)
        c.text(
            "Gold arrows mark long gaps. Jump again near the peak.", x + 96, y + 421, 17, MILK, "text"
        )
        c.icon("diamond", x + 68, y + 457, 26, GOLD)
        c.text("Collect shards and enter the green ring to advance.", x + 96, y + 457, 17, MILK, "text")
        c.icon("heart", x + 68, y + 493, 23, HEART)
        c.text("Three lives. A fall or a broken shield costs one.", x + 96, y + 493, 17, MILK, "text")

    def _status(self, c, game):
        mode = game.mode
        cy, cx = c.cy, c.cx
        level = game.level
        if mode == Mode.PAUSE:
            c.panel(cx - 237, cy - 226, 474, 452, (11, 27, 48, 247), 22)
            c.text(
                f"LEVEL {level.number:02}   /   {level.biome.value.upper()}",
                cx,
                cy - 176,
                16,
                CYAN,
                "bold",
                "center",
                2,
            )
            c.text("PAUSED", cx, cy - 125, 46, MILK, "heavy", "center")
            c.text(f"SEED  {level.seed}", cx, cy + 207, 15, MUTED, "mono", "center", 1)
        elif mode == Mode.CLEAR:
            c.panel(cx - 248, cy - 263, 496, 526, (11, 27, 48, 247), 22)
            c.text(
                f"LEVEL {level.number:02}   /   {level.biome.value.upper()}",
                cx,
                cy - 219,
                16,
                CYAN,
                "bold",
                "center",
                2,
            )
            c.text("LEVEL CLEAR", cx, cy - 166, 40, MILK, "heavy", "center")
            rows = [
                ("Shards", f"{game.collected} / {len(level.shards)}"),
                ("Enemies defeated", str(game.kills)),
                (f"Time    {timer(game.elapsed)}", f"+{game.time_bonus}"),
                ("Clear + collection bonus", f"+{game.clear_bonus - game.time_bonus}"),
            ]
            for i, (txt, value) in enumerate(rows):
                yy = cy - 105 + i * 33
                c.text(txt, cx - 173, yy, 18, MUTED)
                c.text(value, cx + 173, yy, 21, MILK, "mono", "right")
            c.line(cx - 174, cy + 20, cx + 174, cy + 20, LINE)
            c.text("SCORE", cx - 173, cy + 51, 19, GOLD, spacing=2)
            c.text(f"{game.score:06}", cx + 173, cy + 50, 31, GOLD, "mono", "right")
            if game.granted_life:
                c.text("+1 LIFE", cx, cy + 50, 15, HEART, "bold", "center")
        else:
            c.panel(cx - 238, cy - 219, 476, 438, (11, 27, 48, 247), 22)
            over = mode == Mode.OVER
            c.text(
                f"LEVEL {level.number:02}   /   {game.death_cause.upper()}",
                cx,
                cy - 173,
                15,
                HEART,
                "bold",
                "center",
                1,
            )
            c.text("GAME OVER" if over else "LIFE LOST", cx, cy - 116, 44, MILK, "heavy", "center")
            if over:
                c.text(f"SCORE   {game.score:06}", cx, cy - 47, 26, GOLD, "mono", "center")
                c.text("Start a new run from level 01", cx, cy - 4, 18, MUTED, "text", "center")
            else:
                for i in range(3):
                    c.icon(
                        "heart",
                        cx - 44 + i * 44,
                        cy - 49,
                        32,
                        HEART if i < game.lives else (59, 81, 104),
                    )
                c.text("Retry this course from the start", cx, cy - 2, 18, MUTED, "text", "center")

    def draw(self, surface, game, profile, fullscreen=False):
        c = Canvas(surface)
        mode = game.mode
        if self.page == "root" and mode == Mode.MENU:
            self._home(c, profile)
        else:
            surface.fill((4, 14, 34, 157))
            if self.page == "controls":
                self._controls(c)
            elif self.page == "options":
                c.panel(c.cx - 290, c.cy - 260, 580, 510, (11, 27, 48, 247), 22)
                c.text("SETTINGS", c.cx, c.cy - 201, 37, MILK, "heavy", "center", 1)
            elif self.page == "confirm":
                c.panel(c.cx - 240, c.cy - 180, 480, 360, (11, 27, 48, 247), 22)
                c.text("END THIS RUN?", c.cx, c.cy - 111, 34, MILK, "heavy", "center")
                c.text("Your best score will be saved.", c.cx, c.cy - 54, 19, MUTED, "text", "center")
            else:
                self._status(c, game)
        for i, (key, (x, y, w, h)) in enumerate(self.rows(c, mode)):
            selected = i == self.selected
            color = INK if selected else MILK
            fill = GOLD if selected else (31, 55, 81, 240)
            c.panel(x, y, w, h, fill, 11)
            cy = y + h / 2
            if key in SETTING_LABELS:
                value = fullscreen if key == "fullscreen" else getattr(profile, key)
                if isinstance(value, bool):
                    value = "On" if value else "Off"
                else:
                    value = str(value) + ("°" if key == "fov" else "%")
                c.text(SETTING_LABELS[key], x + 22, cy, 19, color)
                c.text("<", x + w - 165, cy, 21, color, "mono", "center")
                c.text(value, x + w - 97, cy, 20, color, "bold", "center")
                c.text(">", x + w - 30, cy, 21, color, "mono", "center")
            else:
                title, icon = BUTTONS[key]
                c.icon(icon, x + 34, cy, 22, color if selected else MUTED)
                c.text(title, x + 66, cy - 1, 21, color)
                if key in ("retry", "new"):
                    c.text("[ R ]", x + w - 24, cy, 18, color, "mono", "right")
                elif selected and key != "advance":
                    c.icon("right", x + w - 32, cy, 20, color)
