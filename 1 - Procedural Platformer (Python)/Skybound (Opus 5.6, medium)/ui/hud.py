"""In-game heads-up display."""
from game.game_state import Mode
from game.player import MAX_HEARTS

WHITE = (1, 1, 1)
DIM = (.75, .78, .85)
GOLD = (1, .84, .3)

HINTS = ["WASD to move, mouse to look", "SPACE to jump, SPACE again in the air to double jump",
         "LEFT CLICK swings your hammer: hit enemies, chests and red crystals",
         "Follow the coins and light beams to the portal"]


def draw(r, state, look):
    w, h = r.ui_size
    p = state.player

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

    # Progress along the path.
    bar, x = 320, w / 2 - 160
    done = state.progress / (len(state.level.path) - 1)
    r.text(f"Level {state.level_number}  -  {state.level.biome.name}", 26, w / 2, 16, WHITE, "center")
    r.rect(x, 42, bar, 8, (0, 0, 0, .45))
    r.rect(x, 42, bar * done, 8, (*GOLD, .95))
    for i, plat in enumerate(state.level.path):
        if plat.role == "checkpoint":
            r.rect(x + bar * i / (len(state.level.path) - 1) - 1, 39, 3, 14, (1, 1, 1, .8))

    if state.mode is not Mode.PLAYING:
        return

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
