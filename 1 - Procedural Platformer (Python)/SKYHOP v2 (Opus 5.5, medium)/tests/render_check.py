"""Opens the real game window, drives a few states and saves screenshots.

  python -m tests.render_check [outdir]
"""
import os
import sys
import time

import main as game_main  # first: it configures PyOpenGL
import numpy as np
import pygame
from OpenGL import GL
from game.game_state import State


def grab(path):
    w, h = game_main.WIDTH, game_main.HEIGHT
    data = GL.glReadPixels(0, 0, w, h, GL.GL_RGB, GL.GL_UNSIGNED_BYTE)
    arr = np.frombuffer(data, np.uint8).reshape(h, w, 3)[::-1]
    surf = pygame.surfarray.make_surface(arr.swapaxes(0, 1))
    pygame.image.save(surf, path)


def frames(app, n, before=None):
    for _ in range(n):
        app.input.begin_frame()
        pygame.event.pump()
        if before:
            before(app)
        dt = 1 / 60
        app.state_time += dt
        app.update(dt)
        app.render()
        pygame.display.flip()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "screens"
    os.makedirs(out, exist_ok=True)
    app = game_main.App(game_main.parse_args(["--seed", "11", "--level", os.environ.get("LEVEL", "1")]))
    print("GL:", GL.glGetString(GL.GL_RENDERER), GL.glGetString(GL.GL_VERSION))
    frames(app, 30)
    grab(os.path.join(out, "1_menu.png"))
    app.start_game()
    app.input.set_grab(False)
    frames(app, 20)
    grab(os.path.join(out, "2_start.png"))

    # walk forward and look slightly down
    def walk(a):
        a.input.keys_down = {pygame.K_w}
    app.camera.pitch = -0.25
    frames(app, 25, walk)
    grab(os.path.join(out, "3_walking.png"))

    # look up at the cloud from the start
    app.input.keys_down = set()
    app.camera.pitch = 0.45
    frames(app, 5)
    grab(os.path.join(out, "3b_looking_up.png"))

    # teleport to the middle of the main route, face the next platform
    s = app.session
    import math
    i = len(s.level.route) // 2
    mid, nxt = s.level.route[i], s.level.route[i + 1]
    s.player.position = [mid.center[0], mid.top + 0.01, mid.center[2]]
    app.camera.yaw = math.atan2(nxt.base[0] - mid.base[0], nxt.base[2] - mid.base[2])
    app.camera.pitch = 0.1
    frames(app, 10)
    grab(os.path.join(out, "4_midlevel.png"))
    app.camera.pitch = -0.6
    frames(app, 3)
    grab(os.path.join(out, "4b_looking_down.png"))

    ex = s.level.exit_center
    yaw = s.level.exit_yaw
    s.player.position = [ex[0] - math.sin(yaw) * 3, ex[1] + 0.01, ex[2] - math.cos(yaw) * 3]
    app.camera.yaw, app.camera.pitch = yaw, 0.0
    frames(app, 10)
    grab(os.path.join(out, "5_exit.png"))
    s.player.position = [ex[0], ex[1] + 0.01, ex[2]]
    frames(app, 5)
    print("state after touching exit:", app.state)
    grab(os.path.join(out, "6_complete.png"))
    app.begin_level(restart=False)
    app.input.set_grab(False)
    s = app.session
    s.player.position = [0, -50, 0]
    frames(app, 5)
    print("state after falling:", app.state, "lives", s.lives)
    grab(os.path.join(out, "7_dead.png"))
    app.set_state(State.PAUSED)
    frames(app, 3)
    grab(os.path.join(out, "8_paused.png"))

    t0 = time.perf_counter()
    app.set_state(State.PLAYING)
    app.input.set_grab(False)
    app.begin_level(restart=True)
    app.input.set_grab(False)
    frames(app, 120, walk)
    print("avg frame ms (uncapped): %.2f" % ((time.perf_counter() - t0) / 120 * 1000))
    pygame.quit()


if __name__ == "__main__":
    main()
