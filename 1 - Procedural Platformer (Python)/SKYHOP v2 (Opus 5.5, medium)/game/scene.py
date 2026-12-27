"""Turns game objects into box batches for the renderer."""
import math

from engine.renderer import BoxBatch
from game.platforms import shade


def build_static_batch(level):
    b = BoxBatch()
    biome = level.biome
    for p in level.static_platforms():
        p.render(b, 0.0)
    # hazard floor (water / lava / void ...)
    b.add((0.0, level.floor_y - 0.5, 0.0), (400.0, 1.0, 400.0), biome.floor, biome.floor_emissive)
    for center, size, color, em in level.decor:
        b.add(center, size, color, em)
    # exit portal frame, facing the way you arrive
    x, y, z = level.exit_center
    yaw = level.exit_yaw
    c, s = math.cos(yaw), math.sin(yaw)
    frame = (0.85, 0.85, 0.9)
    for side in (-1.45, 1.45):
        b.add((x + side * c, y + 1.75, z - side * s), (0.5, 3.5, 0.6), frame, 0.0, yaw)
    b.add((x, y + 3.6, z), (3.4, 0.5, 0.6), frame, 0.0, yaw)
    # start marker
    sx, _, sz = level.spawn
    b.add((sx, 0.05, sz), (1.5, 0.1, 1.5), (1.0, 1.0, 1.0), 0.3)
    return b


def build_dynamic_batch(session, t, show_player_shadow=True):
    b = BoxBatch()
    lv = session.level
    for p in lv.dynamic_platforms():
        p.render(b, t)
    for hz in lv.hazards:
        hz.render(b, t)
    for e in lv.enemies:
        if e.alive:
            e.render(b, t)
    for coin in lv.coins:
        if not coin.collected:
            bob = math.sin(t * 3.0 + coin.pos[2]) * 0.15
            color = (1.0, 0.85, 0.15) if coin.value <= 10 else (0.3, 1.0, 0.5)
            b.add((coin.pos[0], coin.pos[1] + bob, coin.pos[2]), (0.45, 0.45, 0.12), color, 0.5,
                  t * 3.0 + coin.pos[0])
    for pr in session.projectiles:
        pr.render(b, t)

    for plat in lv.checkpoints():
        plat.render_flag(b, plat is session.checkpoint)

    # exit portal surface
    x, y, z = lv.exit_center
    yaw = lv.exit_yaw
    pulse = 0.6 + 0.3 * math.sin(t * 3.0)
    b.add((x, y + 1.6, z), (2.4, 3.2, 0.15), (0.3, 1.0, 0.8), pulse, yaw)
    for k in range(3):
        h = ((t * 1.2 + k / 3.0) % 1.0) * 3.2
        b.add((x, y + h, z), (2.4, 0.06, 0.3), (0.8, 1.0, 1.0), 1.0, yaw)
    # beacon of light above the exit, visible through fog from anywhere
    b.add((x, y + 3.85 + 40.0, z), (0.5, 80.0, 0.5), (0.5, 1.0, 0.9), 2.0, t * 0.5)

    # blob shadow under the player helps judge landings
    if show_player_shadow and session.player.alive:
        p = session.player
        px, py, pz = p.position
        best = None
        for plat in lv.platforms:
            if not plat.solid:
                continue
            a = plat.aabb()
            if a[0] <= px <= a[3] and a[2] <= pz <= a[5] and a[4] <= py + 0.01:
                if best is None or a[4] > best:
                    best = a[4]
        if best is not None:
            gap = py - best
            s = max(0.25, 0.7 - gap * 0.04)
            b.add((px, best + 0.02, pz), (s, 0.02, s), shade(lv.biome.platform, 0.35))
    return b
