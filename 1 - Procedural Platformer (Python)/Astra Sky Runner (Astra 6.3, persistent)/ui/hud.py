"""In-world feedback and the compact flight HUD."""

from math import atan2, pi

import pygame

from game.enemies import Kind
from game.platforms import Tile, Trap
from ui.menu import timer
from ui.paint import CYAN, GLASS, GOLD, HEART, INK, MILK, MUTED, Canvas

DIM = (66, 92, 112)
GREEN = (92, 255, 198)


def hint(game):
    n = game.level.number
    i = game.player.last_pad
    pads = game.level.pads
    pad = pads[i]
    if i == len(pads) - 1:
        return ("LMB", "Activate exit") if game.near_gate else ("", "Step through the green ring")
    nxt = pads[i + 1]
    if pad.kind == Tile.CRUMBLE and pad.triggered is not None:
        return ("", f"Deck collapsing    {pad.fuse:0.1f}s")
    if pad.long_jump and game.player.air_jump:
        return ("SPACE", "Long gap   /   Jump again near the peak")
    if game.player.ground is None:
        return None
    if n == 1 and i == 0:
        if game.elapsed < 9.0:
            return ("WASD", "")
        return ("SPACE", "Jump just before the edge")
    if n == 1 and i in (1, 2) and any(e.kind == Kind.PATROL for e in game.level.enemies):
        return ("LMB", "Aim at the drone and hold to fire")
    if n <= 2 and nxt.kind == Tile.SLIDER:
        return ("", "Time your jump onto the moving deck")
    if n <= 2 and nxt.kind == Tile.CRUMBLE:
        return ("", "Orange decks fall away after landing")
    if n == 1 and nxt.trap == Trap.SPIKES:
        return ("", "Follow the shard to avoid spikes")
    if n == 1 and nxt.trap == Trap.LASER:
        return ("", "Jump the laser or wait for green")
    if n <= 2 and i == len(pads) - 2:
        return ("", "Reach the green ring")
    return None


def draw_hud(surface, game):
    c = Canvas(surface)
    p = game.player
    pads = game.level.pads
    cx, cy = c.cx, c.cy
    if p.hurt:
        for i in range(16):
            c.box(
                i * 4,
                i * 4,
                c.w - i * 8,
                c.h - i * 8,
                (255, 36, 60, round((16 - i) * 10 * p.hurt / 0.33)),
                0,
                5,
            )

    c.panel(26, 24, 182, 76)
    for i in range(3):
        c.icon("heart", 58 + i * 37, 49, 26, HEART if i < game.lives else DIM)
    c.icon("shield", 53, 80, 20, CYAN if p.shield else DIM)
    for i in range(3):
        c.box(74 + i * 38, 76, 32, 8, CYAN if i < p.shield else DIM, 2)
    c.line(162, 43, 162, 61, DIM)
    c.text("ESC", 184, 50, 13, MUTED, "bold", "center")

    c.panel(cx - 153, 24, 306, 68)
    c.text(f"{game.level.number:02}", cx - 130, 49, 21, CYAN, "mono")
    c.line(cx - 94, 41, cx - 94, 57, DIM, 2)
    c.text(game.level.biome.value.upper(), cx - 80, 49, 17, MILK, spacing=1)
    c.text(timer(game.elapsed), cx + 130, 49, 17, MUTED, "mono", "right")
    count = len(pads) - 1
    for i in range(count):
        length = 262 / count
        color = CYAN if i < game.furthest else GOLD if i == game.furthest else DIM
        c.box(cx - 131 + i * length, 72, length - 3, 5, color, 2)

    c.panel(c.w - 221, 24, 195, 76)
    c.icon("diamond", c.w - 190, 61, 34, GOLD)
    c.text(f"{game.collected:02}", c.w - 166, 51, 23, GOLD, "mono")
    c.text(f"/{len(game.level.shards)}", c.w - 138, 53, 16, MUTED, "mono")
    c.text("SCORE", c.w - 46, 50, 13, MUTED, "bold", "right", 1)
    c.text(f"{game.score:06}", c.w - 44, 77, 24, MILK, "mono", "right", 1)
    # Two pips show remaining jumps, including the coyote-time window.
    c.panel(26, c.h - 75, 148, 48)
    c.icon("double", 52, c.h - 51, 22, CYAN if p.air_jump else DIM)
    c.text("JUMP", 72, c.h - 52, 14, MILK, "bold", spacing=1)
    for i, lit in enumerate((p.air_jump, p.coyote > 0 or p.ground is not None)):
        c.box(128 + i * 15, c.h - 60, 10, 18, CYAN if lit else DIM, 2)

    # A compass hint appears only when the next pad is well outside the view.
    if p.last_pad < len(pads) - 1:
        target = pads[p.last_pad + 1]
        bearing = atan2(target.cx - p.x, p.z - target.z)
        angle = (bearing - p.camera.yaw + pi) % (2 * pi) - pi
        if abs(angle) > 1.15 and p.ground is not None:
            side = 1 if angle > 0 else -1
            x = c.w - 48 if side == 1 else 48
            c.panel(x - 23, cy - 27, 46, 54, GLASS, 8)
            for k in (-1, 1):
                c.line(x - 6 * side, cy + k * 11, x + 6 * side, cy, GOLD, 4)

    prompt = hint(game)
    if prompt and prompt[0] == "WASD":
        c.panel(cx - 239, c.h - 88, 478, 49)
        for key, text, x in (("WASD", "Move", -185), ("SPACE", "Jump", -22), ("LMB", "Fire", 135)):
            c.key(key, cx + x, c.h - 64, 74 if key != "LMB" else 56, 27)
            c.text(text, cx + x + 47, c.h - 65, 17, MILK)
    elif prompt:
        key, text = prompt
        width = max(210, len(text) * 9.41 + (124 if key else 35))
        c.panel(cx - width / 2, c.h - 88, width, 49)
        if key:
            c.key(key, cx - width / 2 + 52, c.h - 64, 77, 27)
        c.text(text, cx + (43 if key else 0), c.h - 65, 17, MILK, "bold", "center")
    if game.toast_time > 0:
        width = max(145, len(game.toast) * 10.5 + 28)
        y = 132 - (1 - game.toast_time) * 9
        c.panel(c.w - 26 - width, y - 17, width, 34, (10, 28, 47, 220), 8)
        c.text(game.toast, c.w - 26 - width / 2, y, 16, GOLD, "bold", "center", 1)
    enemy, _ = game.aim()
    tint = HEART if enemy else MILK
    for color, width in ((INK, 4), (tint, 2)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c.line(cx + dx * 6, cy + dy * 6, cx + dx * 12, cy + dy * 12, color, width)
    pygame.draw.circle(surface, tint, c.pt(cx, cy), max(1, round(1.6 * c.scale)))
    if game.hit_marker:
        for dx in (-1, 1):
            for dy in (-1, 1):
                c.line(cx + dx * 7, cy + dy * 7, cx + dx * 14, cy + dy * 14, GOLD, 3)
