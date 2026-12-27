"""In-game HUD drawn with pygame onto the overlay surface."""
import math

import pygame

WHITE = (255, 255, 255)
SHADOW = (0, 0, 0)


class Fonts:
    _cache = {}

    @classmethod
    def get(cls, size, bold=False):
        key = (size, bold)
        if key not in cls._cache:
            font = pygame.font.SysFont("consolas,dejavusansmono,couriernew", size, bold=bold)
            cls._cache[key] = font
        return cls._cache[key]


def text(surface, msg, pos, size=24, color=WHITE, anchor="topleft", bold=False, shadow=True):
    font = Fonts.get(size, bold)
    img = font.render(msg, True, color)
    rect = img.get_rect(**{anchor: pos})
    if shadow:
        sh = font.render(msg, True, SHADOW)
        surface.blit(sh, rect.move(2, 2))
    surface.blit(img, rect)
    return rect


class HUD:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.messages = []   # [text, time_left]

    def flash_message(self, msg, duration=2.0):
        self.messages = [m for m in self.messages if m[0] != msg]
        self.messages.append([msg, duration])
        self.messages = self.messages[-3:]

    def update(self, dt):
        for m in self.messages:
            m[1] -= dt
        self.messages = [m for m in self.messages if m[1] > 0]

    def key(self, session, fps, yaw=0.0):
        p = session.player
        dist, dy, heading = session.goal_vector()
        return ("hud", session.score, session.lives, p.health, session.level_num,
                int(session.time * 10), session.coins_collected, session.kills,
                int(session.progress() * 100), round(session.damage_flash, 1),
                tuple(m[0] for m in self.messages), p.air_jumps, p.on_ground, fps // 5,
                int(p.position[1] * 2), int(dist), int(dy), round((heading - yaw) * 20))

    def draw(self, surface, session, fps, yaw=0.0):
        w, h = self.w, self.h
        lv = session.level
        p = session.player

        # damage vignette
        if session.damage_flash > 0:
            a = int(min(1.0, session.damage_flash / 0.4) * 110)
            red = pygame.Surface((w, h), pygame.SRCALPHA)
            red.fill((200, 0, 0, a))
            surface.blit(red, (0, 0))

        # top-left: level and biome
        text(surface, "LEVEL %d" % session.level_num, (20, 14), 30, bold=True)
        text(surface, lv.biome.name, (20, 50), 20, (220, 220, 220))
        text(surface, "Time %5.1fs  (par %ds)" % (session.time, lv.par_time), (20, 76), 18, (220, 220, 220))

        # top-right: score
        text(surface, "SCORE %d" % session.score, (w - 20, 14), 30, anchor="topright", bold=True)
        text(surface, "Best %d" % max(session.highscore, session.score), (w - 20, 50), 18,
             (220, 220, 180), anchor="topright")
        text(surface, "Coins %d/%d   Kills %d" % (session.coins_collected, len(lv.coins), session.kills),
             (w - 20, 74), 18, (255, 225, 120), anchor="topright")

        # bottom-left: health + lives
        bx, by, bw, bh = 20, h - 60, 260, 22
        pygame.draw.rect(surface, (0, 0, 0, 160), (bx - 3, by - 3, bw + 6, bh + 6))
        frac = p.health / p.MAX_HEALTH
        col = (60, 220, 90) if frac > 0.5 else (240, 200, 40) if frac > 0.25 else (230, 50, 40)
        pygame.draw.rect(surface, col, (bx, by, int(bw * frac), bh))
        text(surface, "HP %d" % p.health, (bx + bw / 2, by + bh / 2), 18, anchor="center", bold=True)
        for i in range(max(session.lives, 0)):
            cx = bx + 12 + i * 30
            pygame.draw.circle(surface, (230, 40, 60), (cx - 5, h - 82), 7)
            pygame.draw.circle(surface, (230, 40, 60), (cx + 5, h - 82), 7)
            pygame.draw.polygon(surface, (230, 40, 60), [(cx - 12, h - 79), (cx + 12, h - 79), (cx, h - 66)])
        text(surface, "Lives", (bx + 12 + max(session.lives, 0) * 30, h - 92), 18)

        # double jump indicator
        dj = "Double jump ready" if (p.air_jumps > 0 and not p.on_ground) else ""
        if dj:
            text(surface, dj, (w / 2, h - 110), 18, (150, 230, 255), anchor="center")

        # right edge: altitude meter (ground .. goal), with best height reached
        goal = max(1.0, lv.goal_height)
        bx2, by2, bh2 = w - 46, 130, h - 300
        pygame.draw.rect(surface, (0, 0, 0, 150), (bx2 - 3, by2 - 3, 18, bh2 + 6))
        best = int(bh2 * session.progress())
        pygame.draw.rect(surface, (90, 230, 200, 200), (bx2, by2 + bh2 - best, 12, best))
        cur = max(0.0, min(1.0, p.position[1] / goal))
        cy2 = by2 + bh2 - int(bh2 * cur)
        pygame.draw.polygon(surface, (255, 255, 255), [(bx2 - 12, cy2 - 7), (bx2 - 12, cy2 + 7), (bx2 - 3, cy2)])
        text(surface, "GOAL", (bx2 + 6, by2 - 8), 16, (150, 255, 220), anchor="midbottom")
        text(surface, "%dm" % int(p.position[1]), (bx2 - 16, cy2), 16, anchor="midright")

        # top centre: compass arrow pointing at the exit portal
        dist, dy, heading = session.goal_vector()
        rel = heading - yaw          # 0 = straight ahead, positive = to the left
        cx0, cy0 = w // 2, 60
        pygame.draw.circle(surface, (0, 0, 0, 120), (cx0, cy0), 30)
        pygame.draw.circle(surface, (150, 255, 220, 200), (cx0, cy0), 30, 2)
        ax, ay = -math.sin(rel), -math.cos(rel)     # screen-space direction
        tip = (cx0 + ax * 24, cy0 + ay * 24)
        left = (cx0 - ay * 10 - ax * 8, cy0 + ax * 10 - ay * 8)
        right = (cx0 + ay * 10 - ax * 8, cy0 - ax * 10 - ay * 8)
        pygame.draw.polygon(surface, (150, 255, 220), [tip, left, right])
        updown = "%dm up" % dy if dy >= 0.5 else ("%dm down" % -dy if dy <= -0.5 else "level")
        text(surface, "EXIT  %dm away, %s" % (dist, updown), (cx0, cy0 + 44), 18, (150, 255, 220),
             anchor="center")

        # crosshair
        cx, cy = w // 2, h // 2
        for dx, dy, ww, hh in ((-12, -1, 8, 2), (4, -1, 8, 2), (-1, -12, 2, 8), (-1, 4, 2, 8)):
            pygame.draw.rect(surface, (255, 255, 255, 220), (cx + dx, cy + dy, ww, hh))

        # transient messages
        for i, (msg, _) in enumerate(self.messages):
            text(surface, msg, (w / 2, 170 + i * 34), 26, (255, 240, 160), anchor="center", bold=True)

        text(surface, "%d fps" % fps, (w - 10, h - 10), 14, (200, 200, 200), anchor="bottomright")
