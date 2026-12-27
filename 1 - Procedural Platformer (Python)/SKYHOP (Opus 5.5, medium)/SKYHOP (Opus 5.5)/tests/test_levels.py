"""Headless tests: no window or OpenGL needed.

  python -m tests.test_levels

1. Every jump in many generated levels is performed with the real Player
   physics (run, jump, double jump at the apex, steer toward the target) and
   must land on the next platform. This proves each level is completable.
2. Long random-input simulations across levels must run without errors.
"""
import math
import random
import sys
import time

from game.game_state import GameSession, Intent
from game.level_generator import generate_level
from game.player import Player

DT = 1.0 / 120.0


def simulate_jump(src, dst, friction=1.0):
    """Return True if the player can get from platform src to platform dst."""
    src.reset()
    dst.reset()
    solids = [(src.aabb(), src), (dst.aabb(), dst)]
    sa, da = src.aabb(), dst.aabb()
    tx = (da[0] + da[3]) / 2
    tz = da[2] + min(1.2, (da[5] - da[2]) / 2)
    start_x = max(sa[0] + 0.4, min(sa[3] - 0.4, tx))
    if src.kind == "bounce":
        p = Player((start_x, src.top + 0.3, sa[5] - 1.0))
        p.velocity = [0.0, -2.0, 0.0]
    else:
        p = Player((start_x, src.top, sa[5] - 0.35))
        p.on_ground = True
        p.ground = src
        p.velocity = [0.0, 0.0, Player.SPEED]
    jumped = src.kind == "bounce"
    double_done = False
    prev_vy = p.velocity[1]
    for i in range(int(6.0 / DT)):
        dx, dz = tx - p.position[0], tz - p.position[2]
        ln = math.hypot(dx, dz) or 1.0
        jump = False
        if not jumped:
            jump, jumped = True, True
        elif not double_done and not p.on_ground and prev_vy > 0 >= p.velocity[1]:
            jump, double_done = True, True
        prev_vy = p.velocity[1]
        ev = p.update(DT, (dx / ln, dz / ln), jump, solids, friction)
        if (p.on_ground and p.ground is dst) or (dst.kind == "bounce" and "bounce" in ev):
            return True
        if p.position[1] < min(src.top, dst.top) - 6:
            return False
    return False


def test_all_levels_completable(levels=range(1, 26), seeds=range(12)):
    failures = 0
    checked = 0
    for n in levels:
        for s in seeds:
            lv = generate_level(n, s * 7919 + n)
            plats = lv.platforms
            for a, b in zip(plats, plats[1:]):
                checked += 1
                if not simulate_jump(a, b, lv.biome.friction):
                    failures += 1
                    if failures <= 10:
                        gap = b.aabb()[2] - a.aabb()[5]
                        print("  unreachable: level %d seed %d %s->%s gap %.2f dh %.2f dx %.2f" % (
                            n, s, a.kind, b.kind, gap, b.top - a.top, b.center[0] - a.center[0]))
    print("jumps checked: %d, unreachable: %d" % (checked, failures))
    assert failures == 0


def test_simulation_smoke(seconds=60.0):
    rng = random.Random(1)
    for n in (1, 2, 3, 5, 7, 9, 12, 20):
        s = GameSession(seed=99, start_level=n)
        s.highscore = 0
        t0 = time.perf_counter()
        events_seen = set()
        restarts = 0
        intent = Intent()
        for i in range(int(seconds / DT)):
            if i % 30 == 0:
                ang = rng.uniform(-0.8, 0.8)
                intent = Intent((math.sin(ang), math.cos(ang)), rng.random() < 0.3, rng.random() < 0.5,
                                (math.sin(ang), 0.0, math.cos(ang)))
            ev = s.step(DT, intent)
            intent.jump = False
            events_seen.update(ev)
            if s.dead or s.complete:
                s.lives = 3
                s.restart_level()
                restarts += 1
        el = time.perf_counter() - t0
        print("  level %2d: %d restarts, %.2fs for %.0fs sim, events %s" % (
            n, restarts, el, seconds, sorted(events_seen)))


def test_restart_is_deterministic():
    s = GameSession(seed=5, start_level=4)
    before = [(p.kind, tuple(p.base)) for p in s.level.platforms]
    s.restart_level()
    after = [(p.kind, tuple(p.base)) for p in s.level.platforms]
    assert before == after


if __name__ == "__main__":
    test_restart_is_deterministic()
    print("restart determinism: ok")
    test_all_levels_completable()
    print("completability: ok")
    test_simulation_smoke()
    print("smoke: ok")
    sys.exit(0)
