"""Renders pictures of the game without showing a window.

    python -m tools.screenshots OUTPUT_FOLDER
"""
import sys
from pathlib import Path

import pygame

import main as game_main
from game.game_state import Mode, SaveData
from tests.bot import Bot

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
save = SaveData(out / "unused-save.json")
save.store = lambda: None
app = game_main.App(seed=3, save=save, flags=pygame.HIDDEN)
r = app.renderer
r.target = r.ctx.framebuffer([r.ctx.texture(r.size, 4)], r.ctx.depth_renderbuffer(r.size))
app.audio.sounds.clear()


def snap(name):
    app.draw()
    surface = pygame.image.frombytes(r.target.read(components=3), r.size, "RGB", True)
    pygame.image.save(surface, str(out / f"{name}.png"))


def ride(level, seconds, name, seed=3, pitch=.12):
    """Let the bot play for a while, then look from its eyes (`seconds` is a share of a typical run)."""
    app.state.new_run(level, seed)
    app.draw()
    g = app.state
    seconds *= g.level.par_time * .4
    g.player.god, bot, yaw = True, Bot(g), 0
    while g.time < max(seconds, .3) and g.mode is Mode.PLAYING:
        move, aim, jump = bot.act()
        if move != (0, 0):
            yaw = aim
        g.step(move, aim, jump)
        g.player.hearts = 3
    g.sounds.clear()
    app.camera.yaw, app.camera.pitch = yaw, pitch
    g.turn_camera = None
    snap(name)


if __name__ == "__main__":
    snap("menu")
    for level in range(1, 11):
        for i, seconds in enumerate((.01, .4, .75)):
            ride(level, seconds, f"level{level:02}_{i}")
    # One look at a whole cloud from outside.
    for level in (1, 5, 10):
        app.state.new_run(level, 3)
        app.state.mode = Mode.MENU
        app.draw()
        draw_menu, app.menu.draw = app.menu.draw, lambda r: None
        snap(f"cloud{level:02}")
        app.menu.draw = draw_menu
    app.state.new_run(4, 3)
    app.draw()
    app.pause()
    snap("pause")
    app.menu.open("controls")
    snap("controls")
    app.menu.open("settings")
    snap("settings")
    app.state.mode = Mode.PLAYING
    app.state.complete_level()
    app.state.mode_time = 3
    snap("complete")
    app.state.mode, app.state.lives = Mode.DEAD, 2
    snap("dead")
    app.state.mode = Mode.GAME_OVER
    snap("gameover")
    pygame.quit()
