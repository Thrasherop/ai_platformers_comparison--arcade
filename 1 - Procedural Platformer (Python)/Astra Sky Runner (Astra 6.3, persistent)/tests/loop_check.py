"""Drive the SDL event queue through a live App.run. Does not use system input."""

from pathlib import Path

import pygame

from game.game_state import Mode
from main import App

OUTPUT = Path(__file__).resolve().parents[1] / ".test-output"


def post(kind, **fields):
    pygame.event.post(pygame.event.Event(kind, **fields))


def key(value):
    post(pygame.KEYDOWN, key=value)
    post(pygame.KEYUP, key=value)


class CheckLoop(App):
    def __init__(self):
        OUTPUT.mkdir(exist_ok=True)
        super().__init__(63, (960, 540), hidden=True, profile_path=OUTPUT / "loop-test.json")
        self.frame = 0
        self.orig_yaw = None

    def draw(self):
        error = self.renderer.ctx.error
        assert error == "GL_NO_ERROR", ("before", self.frame + 1, error)
        super().draw()
        self.frame += 1
        g, p = self.game, self.game.player
        error = self.renderer.ctx.error
        assert error == "GL_NO_ERROR", (self.frame, error, self.renderer.size)
        if self.frame == 1:
            assert g.mode == Mode.MENU
            self.window.size = (1024, 768)
        elif self.frame == 6:
            assert self.renderer.size == (1024, 768), (self.renderer.size, self.window.size)
            pygame.image.save(self.renderer.capture(), OUTPUT / "resized.png")
            error = self.renderer.ctx.error
            assert error == "GL_NO_ERROR", ("readback", error)
            post(pygame.MOUSEBUTTONDOWN, button=1, pos=(170, 370))
            post(pygame.MOUSEBUTTONUP, button=1, pos=(170, 370))
        elif self.frame == 7:
            assert g.mode == Mode.PLAY and self.controls.captured
            self.orig_yaw = p.camera.yaw
            post(pygame.KEYDOWN, key=pygame.K_w)
            post(pygame.MOUSEMOTION, rel=(0, 0), pos=(179, 370))
            post(pygame.MOUSEMOTION, rel=(55, 12), pos=(234, 382))
            key(pygame.K_SPACE)
            post(pygame.MOUSEBUTTONDOWN, button=1, pos=(205, 365))
        elif self.frame == 11:
            assert p.y > 0 and p.vz < 0 and p.z < -0.55 and p.cooldown > 0
            assert p.camera.yaw > self.orig_yaw
            post(pygame.MOUSEBUTTONUP, button=1, pos=(205, 365))
            key(pygame.K_SPACE)
        elif self.frame == 16:
            assert not p.air_jump
            post(pygame.WINDOWFOCUSLOST)
        elif self.frame == 17:
            assert g.mode == Mode.PAUSE and not self.controls.captured
            assert not self.controls.keys
            self.paused_at = g.elapsed
        elif self.frame == 22:
            assert self.paused_at == g.elapsed
            key(pygame.K_ESCAPE)
        elif self.frame == 23:
            assert g.mode == Mode.PLAY and self.controls.captured
            assert not self.controls.fire_down and not self.controls.keys
            key(pygame.K_ESCAPE)
        elif self.frame == 24:
            assert g.mode == Mode.PAUSE
            self.window.size = (1280, 720)
        elif self.frame == 29:
            assert self.renderer.size == (1280, 720)
            key(pygame.K_UP)
            key(pygame.K_RETURN)
        elif self.frame == 30:
            assert self.menu.page == "confirm"
            key(pygame.K_DOWN)
            key(pygame.K_RETURN)
        elif self.frame == 31:
            assert g.mode == Mode.MENU
            key(pygame.K_UP)
            key(pygame.K_RETURN)
        elif self.frame > 35:
            raise AssertionError("Quit action did not terminate the game")


if __name__ == "__main__":
    app = CheckLoop()
    try:
        app.run()
        assert not app.running and app.frame == 31
        print(
            "SDL events, resize, movement, two jumps, aim, fire, focus, pause, resume and exit passed."
        )
    finally:
        app.close()
        pygame.quit()
