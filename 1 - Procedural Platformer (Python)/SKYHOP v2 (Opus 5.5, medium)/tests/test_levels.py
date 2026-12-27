"""Headless tests: no window or OpenGL needed.

  python -m tests.test_levels

1. Completability: in many generated levels, every step of the main route
   (start -> exit) is performed with the real Player physics: run to the edge
   facing the target, jump, double jump at the apex and steer. Nearby
   platforms are solid during the jump (so ceilings can block you). Moving
   platforms and lifts are tried at both ends and the middle of their travel.
   Every step must land, which proves the exit can be reached.
2. 3D structure: levels have to climb (the exit is far above the start), wind
   around in several directions, and have off-route platforms you can reach.
   A physics-checked graph search also counts how many platforms are
   reachable from the start.
3. Long random-input simulations must run without errors.
"""
import heapq
import itertools
import math
import random
import sys
import time

from game.game_state import GameSession, Intent
from game.level_generator import generate_level, rect_gap
from game.player import Player

DT = 1.0 / 120.0


def _nearest_in_rect(a, x, z, inset):
    ix = min(inset, (a[3] - a[0]) / 2)
    iz = min(inset, (a[5] - a[2]) / 2)
    return (max(a[0] + ix, min(a[3] - ix, x)), max(a[2] + iz, min(a[5] - iz, z)))


def _neighbours(level, src, dst):
    a, b = src.swept_aabb(), dst.swept_aabb()
    lo = (min(a[0], b[0]) - 3, min(a[1], b[1]) - 3, min(a[2], b[2]) - 3)
    hi = (max(a[3], b[3]) + 3, max(a[4], b[4]) + 8, max(a[5], b[5]) + 3)
    out = []
    for p in level.platforms:
        if p is src or p is dst:
            continue
        c = p.swept_aabb()
        if c[0] < hi[0] and c[3] > lo[0] and c[1] < hi[1] and c[4] > lo[1] and c[2] < hi[2] and c[5] > lo[2]:
            out.append(p)
    return out


def _attempt(src, dst, others, friction):
    for p in others:
        p.reset()
    solids = [(p.aabb(), p) for p in [src, dst] + others]
    sa, da = src.aabb(), dst.aabb()
    dcx, dcz = (da[0] + da[3]) / 2, (da[2] + da[5]) / 2
    sx, sz = _nearest_in_rect(sa, dcx, dcz, 0.35)
    tx, tz = _nearest_in_rect(da, sx, sz, 1.2)
    if src.kind == "bounce":
        cx, cz = _nearest_in_rect(sa, tx, tz, 1.0)
        p = Player((cx, src.top + 0.3, cz))
        p.velocity = [0.0, -2.0, 0.0]
        jumped = True
    else:
        p = Player((sx, src.top, sz))
        p.on_ground, p.ground = True, src
        dx, dz = tx - sx, tz - sz
        ln = math.hypot(dx, dz) or 1.0
        p.velocity = [dx / ln * Player.SPEED, 0.0, dz / ln * Player.SPEED]
        jumped = False
    double_done = False
    prev_vy = p.velocity[1]
    floor = min(src.top, dst.top) - 5
    for _ in range(int(5.0 / DT)):
        dx, dz = tx - p.position[0], tz - p.position[2]
        ln = math.hypot(dx, dz)
        wish = (dx / ln, dz / ln) if ln > 0.05 else (0.0, 0.0)
        jump = False
        if not jumped:
            jump = jumped = True
        elif not double_done and not p.on_ground and prev_vy > 0 >= p.velocity[1]:
            jump = double_done = True
        prev_vy = p.velocity[1]
        ev = p.update(DT, wish, jump, solids, friction)
        if (p.on_ground and p.ground is dst) or (dst.kind == "bounce" and "bounce" in ev):
            return True
        if p.on_ground and p.ground is not src and p.ground is not dst:
            return False   # landed somewhere else
        if p.position[1] < floor:
            return False
    return False


def can_jump(level, src, dst):
    """Real-physics check that the player can get from src onto dst."""
    others = _neighbours(level, src, dst)
    src_phases = (1.0, 0.0, -1.0) if src.kind in ("moving", "vertical") else (0.0,)
    dst_phases = (-1.0, 0.0, 1.0) if dst.kind in ("moving", "vertical") else (0.0,)
    try:
        for s1, s2 in itertools.product(src_phases, dst_phases):
            src.set_phase_position(s1)
            dst.set_phase_position(s2)
            if _attempt(src, dst, others, level.biome.friction):
                return True
        return False
    finally:
        src.reset()
        dst.reset()


def test_routes_completable(levels=range(1, 21), seeds=range(10)):
    failures = checked = 0
    for n in levels:
        for s in seeds:
            lv = generate_level(n, s * 7919 + n)
            for a, b in zip(lv.route, lv.route[1:]):
                checked += 1
                if not can_jump(lv, a, b):
                    failures += 1
                    if failures <= 10:
                        print("  unreachable: level %d seed %d %s->%s gap %.2f dh %.2f" % (
                            n, s, a.kind, b.kind, rect_gap(a.aabb(), b.aabb()), b.min_top - a.max_top))
    print("route steps checked with physics: %d, unreachable: %d" % (checked, failures))
    assert failures == 0


def test_levels_are_3d(levels=range(1, 21), seeds=range(10)):
    for n in levels:
        for s in seeds:
            lv = generate_level(n, s * 7919 + n)
            # must climb: exit well above the start
            assert lv.goal_height >= 13.0, (n, s, lv.goal_height)
            # must wind around: route headings cover several directions
            sectors = set()
            for a, b in zip(lv.route, lv.route[1:]):
                ang = math.atan2(b.base[0] - a.base[0], b.base[2] - a.base[2])
                sectors.add(int((ang + math.pi) / (math.pi / 4)) % 8)
            assert len(sectors) >= 5, (n, s, sectors)
            # must be a cloud, not just the route
            off_route = len(lv.platforms) - len(lv.route)
            assert off_route >= 5, (n, s, off_route)
    print("3D structure: ok (climbs, winds through >=5 of 8 compass directions, has side platforms)")


def reachable_platforms(lv, budget=4000):
    """Physics-checked graph search from the start. Returns (#reachable, exit reached?)."""
    plats = lv.platforms
    seen = {id(lv.route[0])}
    heap = [(0.0, 0, lv.route[0])]
    counter = itertools.count(1)
    sims = 0
    while heap and sims < budget:
        _, _, u = heapq.heappop(heap)
        ua = u.swept_aabb()
        for v in plats:
            if id(v) in seen:
                continue
            rise = v.min_top - u.max_top
            if rise > (7.5 if u.kind == "bounce" else 3.0):
                continue
            if rect_gap(ua, v.swept_aabb()) > 9.0:
                continue
            sims += 1
            if can_jump(lv, u, v):
                seen.add(id(v))
                heapq.heappush(heap, (-v.top, next(counter), v))
    return len(seen), id(lv.exit_platform) in seen


def test_cloud_reachability(levels=(1, 3, 6, 10), seeds=range(3)):
    for n in levels:
        for s in seeds:
            lv = generate_level(n, s * 7919 + n)
            got, exit_ok = reachable_platforms(lv)
            print("  level %2d seed %d: %d/%d platforms reachable from start, exit reachable: %s" % (
                n, s, got, len(lv.platforms), exit_ok))
            assert exit_ok


def test_simulation_smoke(seconds=60.0):
    rng = random.Random(1)
    for n in (1, 2, 3, 5, 7, 9, 12, 20):
        s = GameSession(seed=99, start_level=n)
        s.highscore = 0
        t0 = time.perf_counter()
        events_seen = set()
        deaths = 0
        intent = Intent()
        for i in range(int(seconds / DT)):
            if i % 30 == 0:
                ang = rng.uniform(-math.pi, math.pi)
                intent = Intent((math.sin(ang), math.cos(ang)), rng.random() < 0.3, rng.random() < 0.5,
                                (math.sin(ang), 0.0, math.cos(ang)))
            ev = s.step(DT, intent)
            intent.jump = False
            events_seen.update(ev)
            if s.dead:
                deaths += 1
                s.lives = 3
                s.respawn()
            elif s.complete:
                s.restart_level()
        el = time.perf_counter() - t0
        print("  level %2d: %d deaths, %.2fs for %.0fs sim, events %s" % (
            n, deaths, el, seconds, sorted(events_seen)))


def test_checkpoint_respawn():
    s = GameSession(seed=5, start_level=3)
    cps = s.level.checkpoints()
    assert cps, "expected checkpoints"
    cp = cps[0]
    s.player.position = [cp.base[0], cp.top + 0.05, cp.base[2]]
    for _ in range(30):
        s.step(DT, Intent())
    assert s.checkpoint is cp
    s.player.position[1] = s.level.death_y - 1
    s.step(DT, Intent())
    assert s.dead and s.lives == 2
    s.respawn()
    assert not s.dead and abs(s.player.position[1] - cp.top) < 0.01


def test_restart_is_deterministic():
    s = GameSession(seed=5, start_level=4)
    before = [(p.kind, tuple(p.base)) for p in s.level.platforms]
    s.restart_level()
    after = [(p.kind, tuple(p.base)) for p in s.level.platforms]
    assert before == after


if __name__ == "__main__":
    test_restart_is_deterministic()
    print("restart determinism: ok")
    test_checkpoint_respawn()
    print("checkpoint respawn: ok")
    test_levels_are_3d()
    test_routes_completable()
    print("completability: ok")
    test_cloud_reachability()
    print("cloud reachability: ok")
    test_simulation_smoke()
    print("smoke: ok")
    sys.exit(0)
