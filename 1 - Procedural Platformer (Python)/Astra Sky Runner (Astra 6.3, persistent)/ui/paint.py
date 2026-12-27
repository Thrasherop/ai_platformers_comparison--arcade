"""Resolution-independent 2D drawing with a small cache for fonts and labels."""

from functools import lru_cache

import pygame

MILK = (248, 252, 255)
MUTED = (175, 202, 222)
GOLD = (255, 199, 48)
CYAN = (81, 238, 247)
HEART = (255, 91, 98)
INK = (11, 26, 47)
GLASS = (9, 25, 47, 224)
LINE = (95, 132, 163, 130)


@lru_cache(maxsize=128)
def font(size, style="bold"):
    names = {
        "bold": "segoeui,dejavusans,arial",
        "text": "segoeui,dejavusans,arial",
        "heavy": "arialblack,dejavusans,arial",
        "mono": "consolas,dejavusansmono,couriernew",
    }
    path = pygame.font.match_font(names[style], bold=style in ("bold", "mono"))
    if path is None:
        return pygame.font.Font(None, round(size * 1.36))
    return pygame.font.Font(path, size)


@lru_cache(maxsize=384)
def label(content, size, style, color, spacing):
    f = font(size, style)
    if not spacing:
        return f.render(content, True, color)
    glyphs = [f.render(c, True, color) for c in content]
    width = sum(g.get_width() for g in glyphs) + spacing * (len(content) - 1)
    s = pygame.Surface((max(1, width), f.get_height()), pygame.SRCALPHA)
    x = 0
    for g in glyphs:
        s.blit(g, (x, 0))
        x += g.get_width() + spacing
    return s


@lru_cache(maxsize=5)
def wordmark(width):
    """Slanted, cut-out ASTRA lettering drawn at high resolution."""
    scale = 4
    s = pygame.Surface((555 * scale, 102 * scale), pygame.SRCALPHA)

    def poly(x, coords, color=MILK):
        pygame.draw.polygon(
            s, color, [((x + u) * scale + round((100 - v) * 0.19 * scale), v * scale) for u, v in coords]
        )

    def a(x):
        poly(x, [(0, 100), (41, 1), (73, 1), (112, 100), (82, 100), (57, 31), (29, 100)])
        poly(x, [(39, 88), (50, 63), (64, 63), (73, 88)], GOLD)

    a(0)
    poly(
        119,
        [
            (93, 1),
            (93, 25),
            (30, 25),
            (26, 29),
            (26, 36),
            (30, 40),
            (79, 40),
            (95, 56),
            (95, 83),
            (78, 100),
            (0, 100),
            (0, 76),
            (64, 76),
            (68, 72),
            (68, 66),
            (64, 62),
            (16, 62),
            (0, 46),
            (0, 18),
            (17, 1),
        ],
    )
    poly(224, [(0, 1), (95, 1), (95, 26), (62, 26), (62, 100), (33, 100), (33, 26), (0, 26)])
    poly(
        329,
        [
            (0, 1),
            (75, 1),
            (93, 19),
            (93, 52),
            (77, 68),
            (99, 100),
            (65, 100),
            (46, 70),
            (29, 70),
            (29, 100),
            (0, 100),
        ],
    )
    poly(329, [(29, 25), (59, 25), (65, 31), (65, 41), (59, 47), (29, 47)], (0, 0, 0, 0))
    a(427)
    return pygame.transform.smoothscale(s, (width, round(width * 102 / 555)))


@lru_cache(maxsize=12)
def icon_surface(kind, size, color):
    s = pygame.Surface((128, 128), pygame.SRCALPHA)

    def points(coords):
        return [(round(x * 4), round(y * 4)) for x, y in coords]

    def poly(coords, tint=color):
        pygame.draw.polygon(s, tint, points(coords))

    def line(coords, width=3):
        pygame.draw.lines(s, color, False, points(coords), round(4 * width))

    def circle(x, y, r, width=0):
        pygame.draw.circle(s, color, (round(x * 4), round(y * 4)), round(r * 4), round(width * 4))

    if kind == "play":
        poly([(6, 2), (29, 16), (6, 30)])
    elif kind == "heart":
        poly(
            [
                (1, 11),
                (3, 6),
                (7, 3),
                (12, 3),
                (16, 7),
                (20, 3),
                (25, 3),
                (29, 6),
                (31, 11),
                (31, 15),
                (28, 20),
                (16, 30),
                (4, 20),
                (1, 15),
            ]
        )
    elif kind == "diamond":
        poly([(16, 0), (28, 15), (16, 32), (4, 15)])
        poly([(16, 2), (16, 15), (6, 15)], (255, 236, 145))
        poly([(16, 15), (27, 15), (16, 30)], (231, 142, 16))
    elif kind == "shield":
        poly([(16, 0), (29, 5), (28, 17), (24, 25), (16, 31), (8, 25), (4, 17), (3, 5)])
        poly([(16, 4), (16, 26), (22, 21), (25, 14), (25, 8)], INK)
    elif kind in ("double", "right"):
        for y in (0, 11):
            coords = [(3, 12 + y), (16, 3 + y), (29, 12 + y), (29, 18 + y), (16, 10 + y), (3, 18 + y)]
            poly(coords if kind == "double" else [(32 - j, i) for i, j in coords])
    elif kind == "settings":
        for x, y in ((10, 7), (23, 16), (13, 25)):
            line([(1, y), (x - 4, y)], 2.6)
            line([(x + 4, y), (31, y)], 2.6)
            circle(x, y, 4.4, 2.5)
    elif kind == "help":
        line(
            [
                (16, 9),
                (11, 5),
                (2, 5),
                (2, 25),
                (10, 25),
                (16, 28),
                (22, 25),
                (30, 25),
                (30, 5),
                (21, 5),
                (16, 9),
                (16, 27),
            ],
            2.6,
        )
    elif kind == "quit":
        line([(17, 7), (17, 3), (4, 3), (4, 29), (17, 29), (17, 25)], 3)
        line([(12, 16), (30, 16)], 3)
        line([(23, 9), (30, 16), (23, 23)], 3)
    elif kind == "back":
        line([(3, 16), (30, 16)], 3.5)
        line([(14, 5), (3, 16), (14, 27)], 3.5)
    elif kind == "retry":
        pygame.draw.arc(s, color, (15, 15, 98, 98), -1.57, 3.37, 13)
        poly([(0, 7), (8, 18), (16, 7)])
    elif kind == "trophy":
        poly(
            [
                (7, 3),
                (25, 3),
                (24, 14),
                (21, 19),
                (18, 21),
                (18, 26),
                (24, 26),
                (25, 30),
                (7, 30),
                (8, 26),
                (14, 26),
                (14, 21),
                (11, 19),
                (8, 14),
            ]
        )
        line([(9, 6), (2, 6), (3, 12), (8, 16), (12, 16)], 2.4)
        line([(23, 6), (30, 6), (29, 12), (24, 16), (20, 16)], 2.4)
    elif kind == "pause":
        for x in (5, 19):
            pygame.draw.rect(s, color, (x * 4, 13, 32, 102))
    elif kind == "flag":
        line([(5, 31), (5, 2)], 3)
        poly([(5, 3), (27, 3), (23, 10), (27, 17), (5, 17)])
    elif kind == "clock":
        circle(16, 16, 13, 3)
        line([(16, 6), (16, 16), (23, 20)], 2.8)
    return pygame.transform.smoothscale(s, (size, size))


class Canvas:
    def __init__(self, surface):
        self.surface = surface
        w, h = surface.get_size()
        self.scale = min(w / 1280, h / 720)
        self.w, self.h = w / self.scale, h / self.scale
        self.cx, self.cy = self.w / 2, self.h / 2

    def pt(self, x, y):
        return round(x * self.scale), round(y * self.scale)

    def rect(self, x, y, w, h):
        return pygame.Rect(*self.pt(x, y), *self.pt(w, h))

    def box(self, x, y, w, h, color, r=0, border=0):
        pygame.draw.rect(
            self.surface,
            color,
            self.rect(x, y, w, h),
            max(1, round(border * self.scale)) if border else 0,
            round(r * self.scale),
        )

    def panel(self, x, y, w, h, color=GLASS, cut=13):
        points = [
            (x + cut, y),
            (x + w, y),
            (x + w, y + h - cut),
            (x + w - cut, y + h),
            (x, y + h),
            (x, y + cut),
        ]
        pygame.draw.polygon(self.surface, color, [self.pt(*p) for p in points])

    def line(self, x1, y1, x2, y2, color, width=1):
        pygame.draw.line(
            self.surface, color, self.pt(x1, y1), self.pt(x2, y2), max(1, round(width * self.scale))
        )

    def text(self, content, x, y, size=20, color=MILK, style="bold", align="left", spacing=0):
        img = label(
            str(content), max(8, round(size * self.scale)), style, color, round(spacing * self.scale)
        )
        attr = {"left": "midleft", "right": "midright", "center": "center"}[align]
        rect = img.get_rect(**{attr: self.pt(x, y)})
        self.surface.blit(img, rect)
        return rect.width / self.scale

    def icon(self, kind, x, y, size, color=MILK):
        img = icon_surface(kind, max(5, round(size * self.scale)), color)
        self.surface.blit(img, img.get_rect(center=self.pt(x, y)))

    def key(self, content, x, y, w=42, h=31):
        self.box(x - w / 2, y - h / 2 + 2, w, h, (68, 96, 119), 5)
        self.box(x - w / 2, y - h / 2, w, h, (224, 238, 247), 5)
        self.text(content, x, y - 1, 16, INK, "bold", "center", 0.5)
