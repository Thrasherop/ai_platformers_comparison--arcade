"""A keyboard movement policy with mouse aim for full-course physics tests.

Runs the same Game.step as the application. No position, velocity, health, level,
timer or enemy edits. Later stages exercise a mix of jumping, waiting and braking.
"""

from math import atan2, cos, dist, hypot, pi, sin, sqrt
from random import Random
from time import perf_counter

from game.game_state import RANGE, Game, Mode
from game.platforms import Tile
from game.player import GRAVITY, JUMP_SPEED, RUN_SPEED, Controls


def drive(game, *, detour=0, takeoff=1.15, second=0.37):
    p = game.player
    pads = game.level.pads
    reached = {0}
    pending = 0
    start = game.elapsed
    jump_at = None
    while game.mode == Mode.PLAY and game.elapsed - start < 90:
        current = pads[p.last_pad]
        jump = False
        if p.ground is not None:
            reached.add(p.ground)
        if p.last_pad == len(pads) - 1:
            tx, _, tz = game.level.exit
        else:
            nxt = pads[p.last_pad + 1]
            dz = p.z - current.front
            if p.ground is not None and dz > takeoff:
                tx, tz = current.lane_x, current.front - 0.15
                if current.index == 0:
                    tx += detour
            else:
                # Jump past an active beam instead of landing on its emitter line.
                tz = nxt.lane_z + 0.11
                if p.ground is not None:
                    jump = True
                    jump_at = game.elapsed
                    single = (JUMP_SPEED + sqrt(JUMP_SPEED**2 - 2 * GRAVITY * (nxt.y - p.y))) / GRAVITY
                    needed = hypot(p.x - nxt.lane_x, p.z - tz)
                    pending = needed + 0.55 > single * RUN_SPEED or nxt.kind == Tile.SLIDER
                elif pending and game.elapsed - jump_at >= second:
                    pending = False
                    jump = True
                if nxt.kind == Tile.SLIDER:
                    t = game.elapsed + max(0, 1.29 - (game.elapsed - jump_at))
                    tx = nxt.x + nxt.amplitude * sin(nxt.frequency * t + nxt.phase)
                else:
                    tx = nxt.lane_x
        angle = atan2(tx - p.x, p.z - tz)
        # The mouse can aim at an enemy while movement snaps to the nearest
        # of the eight directions made by W, A, S and D.
        fire = game.near_gate
        p.camera.yaw = angle
        p.camera.pitch = -0.22
        if p.cooldown <= 0:
            for foe in sorted(game.level.enemies, key=lambda e: dist(e.pos, p.eye)):
                if dist(foe.pos, p.eye) < RANGE:
                    p.camera.aim_at(p.eye, foe.pos)
                    if game.aim()[0] is not None:
                        fire = True
                        break
        steer = round((angle - p.camera.yaw) * 4 / pi) * pi / 4
        brake = 38.0 if p.ground is None else 64.0
        stop_distance = (p.vx**2 + p.vz**2) / (2 * brake)
        moving = hypot(tx - p.x, tz - p.z) > stop_distance + 0.04
        game.step(Controls(round(cos(steer)) * moving, round(sin(steer)) * moving, jump, fire))
        game.events.clear()
    if game.mode != Mode.CLEAR or reached != set(range(len(pads))):
        raise AssertionError(
            (
                game.seed,
                game.level.number,
                game.mode,
                game.death_cause,
                f"last pad {p.last_pad}",
                reached,
                round(game.elapsed, 3),
            )
        )
    return game


if __name__ == "__main__":
    started = perf_counter()
    rng = Random(0xA57A)
    gaps = 0
    attempts = 0
    for seed in (63, 0, 42, 2026, 912, 171717):
        g = Game(seed)
        for n in range(1, 13):
            drive(g, takeoff=rng.uniform(0.72, 1.38), second=rng.uniform(0.28, 0.47))
            gaps += len(g.level.pads) - 1
            attempts += 1
            assert g.level.number == n
            g.advance()
        for n in (16, 21, 32, 100):
            g = Game(seed, n)
            drive(g, takeoff=rng.uniform(0.72, 1.28), second=rng.uniform(0.28, 0.47))
            gaps += len(g.level.pads) - 1
            attempts += 1
    print(f"Cleared {attempts} courses with {gaps} jumps in {perf_counter() - started:.2f} seconds.")
