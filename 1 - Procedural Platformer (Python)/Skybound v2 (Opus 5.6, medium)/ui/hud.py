"""In-game heads-up display."""
import math

from pygame import Vector3

from game.game_state import Mode
from game.player import MAX_HEARTS

WHITE = (1, 1, 1)
DIM = (.75, .78, .85)
GOLD = (1, .84, .3)
CYAN = (.6, .95, 1)

HINTS = ["WASD to move, mouse to look", "SPACE to jump, SPACE again in the air to double jump",
         "LEFT CLICK swings your hammer: hit enemies, chests and red crystals",
         "Climb! The portal is at the top, and there are many ways up"]


def draw(r, state, camera):
    w, h = r.ui_size
    p = state.player
    look = camera.forward

    if state.damage_flash > 0:
        r.vignette((1, .05, .05, .75 * state.damage_flash))
    elif p.hearts == 1:
        r.vignette((.9, 0, 0, .25))

    for i in range(MAX_HEARTS):
        full = i < p.hearts
        r.icon("heart", 24 + i * 42, 22, 36, 32, (1, .22, .3, 1) if full else (.1, .1, .12, .6))
    r.icon("life", 26, 64, 24, 24, (1, 1, 1, 1))
    r.text(f"x {state.lives}", 30, 58, 67)

    r.text(f"{state.score:,}", 48, w - 24, 18, GOLD, "right")
    r.text(f"Coins {state.coins}/{state.total_coins}", 26, w - 24, 58, WHITE, "right")
    r.text(f"{int(state.time // 60)}:{int(state.time % 60):02}", 26, w - 24, 82, DIM, "right")

    r.text(f"Level {state.level_number}  -  {state.level.biome.name}", 26, w / 2, 16, WHITE, "center")
    altitude(r, state)

    if state.mode is not Mode.PLAYING:
        return

    markers(r, state, camera)

    # Crosshair: red over an enemy in range, green over something to use.
    target = state.target(look)
    color = {"enemy": (1, .25, .2, 1), "use": (.3, 1, .5, 1), None: (1, 1, 1, .85)}[target]
    gap, size = (7, 9) if target else (4, 6)
    cx, cy = w / 2, h / 2
    for dx, dy in ((-gap - size, -1), (gap, -1)):
        r.rect(cx + dx, cy + dy, size, 2, color)
    for dx, dy in ((-1, -gap - size), (-1, gap)):
        r.rect(cx + dx, cy + dy, 2, size, color)
    if target == "use":
        r.text("Click", 24, cx, cy + 24, color, "center")
    # The bar under the crosshair is the remaining air jump.
    if p.ground is None and p.air_jumps:
        r.rect(cx - 12, cy + 18, 24, 3, (.4, .9, 1, .9))

    if state.message_time > 0:
        r.text(state.message, 44, w / 2, h * .26, (*GOLD, min(1, state.message_time * 2)), "center")
    elif state.time < 3:
        a = min(1, 3 - state.time)
        r.text(f"Level {state.level_number}", 68, w / 2, h * .2, (1, 1, 1, a), "center")
        r.text(state.level.biome.name, 38, w / 2, h * .2 + 54, (*GOLD, a), "center")
    if state.level_number == 1 and state.time < 24:
        r.text(HINTS[int(state.time // 6)], 30, w / 2, h * .82, WHITE, "center")


def altitude(r, state):
    """A height gauge on the left: where you are between the start and the exit."""
    level = state.level
    x, top, tall = 34, 150, 420
    base, climb = level.platforms[0].top, level.climb

    def y(height):
        return top + tall * (1 - max(0, min(1, height / climb)))
    now = state.player.pos.y - base
    r.rect(x, top, 8, tall, (0, 0, 0, .45))
    r.rect(x, y(state.best_height), 8, top + tall - y(state.best_height), (*GOLD, .35))
    r.rect(x, y(now), 8, top + tall - y(now), (*GOLD, .95))
    for hub in level.hubs[1:]:
        reached = hub.top <= state.respawn_at.y + .01
        color = CYAN if hub is level.exit else (.4, 1, .5) if reached else (1, .9, .4)
        r.rect(x - 7, y(hub.top - base) - 2, 22, 4, color)
    if now < climb * .93:
        r.text("Exit", 22, x + 22, top - 9, CYAN)
    r.text(f"{now:.0f} m", 26, x + 22, y(now) - 10)


def markers(r, state, camera):
    """Point to the exit and to the next checkpoint, also when they are out of view."""
    level = state.level
    # Checkpoints that have been climbed past no longer matter.
    ahead = [h for h in level.hubs[1:-1] if h.top > max(state.respawn_at.y + .01, state.player.pos.y - 2)]
    if ahead:
        marker(r, state, camera, ahead[0], "Checkpoint", (1, .9, .4))
    marker(r, state, camera, level.exit, "Exit", CYAN)


def marker(r, state, camera, platform, label, color):
    w, h = r.ui_size
    target = platform.pos + Vector3(0, 3.5, 0)
    d = target - camera.pos
    if d.length() < 9:
        return
    x, y, z = camera.rotation()[:3, :3] @ tuple(d)
    scale = h / 2 * (16 / 9) / math.tan(math.radians(camera.fov) / 2)
    if z < -.1:
        sx, sy = w / 2 - x / z * scale, h / 2 + y / z * scale
    else:                       # behind: push it to the nearest side
        sx, sy = (w * 2 if x > 0 else -w), h / 2 - y * 10
    px, py = max(210, min(w - 130, sx)), max(130, min(h - 90, sy))
    r.rect(px - 4, py - 4, 8, 8, (*color, .95))
    if abs(px - sx) > 1:        # off screen: show which way to turn
        side = 1 if sx > px else -1
        r.text(">>" if side > 0 else "<<", 34, px + side * 26, py - 13, color, "center")
    if abs(py - sy) > 1:
        r.text("up" if sy < py else "down", 22, px, py + 26, color, "center")
    height = platform.top - state.player.pos.y
    r.text(f"{label}  {height:+.0f} m", 22, px, py + 8, color, "center")
