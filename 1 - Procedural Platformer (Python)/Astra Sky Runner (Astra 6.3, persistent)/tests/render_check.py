"""Opt-in integration test. Opens a hidden SDL/OpenGL window, writes snapshots."""

from pathlib import Path
from time import perf_counter

import pygame

from game.game_state import Game, Mode
from main import App

OUTPUT = Path(__file__).resolve().parents[1] / ".test-output"


def main():
    OUTPUT.mkdir(exist_ok=True)
    app = App(63, (1280, 720), hidden=True, profile_path=OUTPUT / "test.json")
    renderer = app.renderer
    print(renderer.ctx.info["GL_VERSION"], renderer.ctx.info["GL_RENDERER"])

    def capture(name):
        app.draw()
        frame = renderer.capture()
        error = renderer.ctx.error
        assert error == "GL_NO_ERROR", (name, error)
        assert frame.get_size() == renderer.size
        assert len(set(frame.get_at((x, 240))[:3] for x in range(5, 1270, 35))) > 4
        pygame.image.save(frame, OUTPUT / f"{name}.png")
        pygame.display.flip()

    def key(value):
        app.handle(pygame.event.Event(pygame.KEYDOWN, key=value))
        app.handle(pygame.event.Event(pygame.KEYUP, key=value))

    try:
        app.update(0.8)
        capture("menu")
        key(pygame.K_DOWN)
        key(pygame.K_RETURN)
        capture("controls")
        key(pygame.K_ESCAPE)
        key(pygame.K_DOWN)
        key(pygame.K_RETURN)
        capture("settings")
        key(pygame.K_ESCAPE)
        app.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(155, 345)))
        assert app.game.mode == Mode.PLAY
        capture("level1")
        key(pygame.K_SPACE)
        app.update(1 / 30)
        assert app.game.player.vy > 0
        key(pygame.K_ESCAPE)
        assert app.game.mode == Mode.PAUSE
        capture("paused")
        key(pygame.K_ESCAPE)
        assert app.game.mode == Mode.PLAY
        for n in range(2, 5):
            app.game = Game(63, n)
            app.update(1 / 60)
            capture(f"level{n}")
        app.game = Game(63)
        for i in (3, 4, 6, 9, 10):
            p = app.game.player
            pad = app.game.level.pads[i]
            p.x, p.y, p.z = pad.cx, pad.top, pad.z + 0.78
            p.ground = p.last_pad = app.game.furthest = i
            p.camera.yaw = app.game.level.heading(i)
            app.update(1 / 60)
            capture(f"pad{i}")
        p.x, p.y, p.z = app.game.level.exit
        p.ground = 11
        app.update(1 / 60)
        assert app.game.mode == Mode.CLEAR
        capture("clear")
        key(pygame.K_RETURN)
        assert app.game.level.number == 2
        for life in range(3):
            app.game.player.y = -12
            app.update(1 / 60)
            assert app.game.mode == (Mode.DEAD if life < 2 else Mode.OVER)
            if life != 1:
                capture("dead" if life == 0 else "over")
            key(pygame.K_r)
        assert app.game.mode == Mode.PLAY and app.game.lives == 3 and app.game.level.number == 1

        frames = 120
        start = perf_counter()
        for _ in range(frames):
            pygame.event.pump()
            app.update(1 / 60)
            app.draw()
            pygame.display.flip()
        renderer.ctx.finish()
        print(f"{frames} hidden gameplay frames in {perf_counter() - start:.2f}s")
    finally:
        app.close()
        pygame.quit()


if __name__ == "__main__":
    main()
