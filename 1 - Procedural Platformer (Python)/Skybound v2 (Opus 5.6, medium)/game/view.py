"""Turns the game world into draw calls for the renderer."""
import math

from pygame import Vector3

from engine.renderer import Batch
from game.player import ATTACK_COOLDOWN

VIEW_DISTANCE = 130


def build_scenery(level):
    """Everything that never changes during a level."""
    b, biome = Batch(), level.biome
    for p in level.platforms + level.perches:
        if p.kind != "static":
            continue
        p.draw(b, 0, biome)
        # A tapering rock underneath makes it look like a floating island.
        if p.role == "pillar":
            continue
        depth = min(1 + min(p.size.x, p.size.z) * .3, 2.4)       # shallow, to keep the view below clear
        b.add("cone", (p.pos.x, p.bottom - depth / 2 + .02, p.pos.z), (p.size.x * 1.1, depth, p.size.z * 1.1),
              tuple(c * .8 for c in biome.tint), rot=(math.pi, 0, 0), top=biome.side)
        if p.role == "checkpoint":
            b.add("cube", p.local(0, 0, .02), (p.size.x * .7, .04, p.size.z * .7), (.9, .85, .5), top="stone")
    for kind, pos, size, var in level.decor:
        _decor(b, biome, kind, pos, size, var)
    return b


def _decor(b, biome, kind, pos, size, var):
    x, y, z = pos
    turn = (0, var * 6.28, 0)
    dark = tuple(c * .85 for c in biome.tint)
    if kind == "pillars":
        b.add("cube", (x, y - 14, z), (size * .5, 34, size * .5), dark, turn, top="basalt")
        b.add("cube", (x, y - 1, z), (size * .52, .5, size * .52), (1, .45, .1), turn, emit=1)
        return
    if kind == "cubes":
        s = size * .55
        spin = (var * 3, var * 6, var * 2)
        b.add("cube", (x, y + 5, z), (s, s, s), biome.tint, spin, emit=.3, top="neon")
        return
    b.add("cube", (x, y, z), (size, 1, size), dark, turn, top=biome.top, side=biome.side)
    b.add("cone", (x, y - .5 - size * .4, z), (size * 1.15, size * .8, size * 1.15), dark, (math.pi, turn[1], 0), top=biome.side)
    if kind == "crystals":
        for i in range(3):
            a = turn[1] + i * 2.1
            h = size * (.9 - i * .2)
            b.add("gem", (x + math.cos(a) * size * .22, y + h * .3, z + math.sin(a) * size * .22), (size * .2, h, size * .2),
                  ((.8, .4, 1), (.4, .6, 1), (.5, 1, .9))[int(var * 9 + i) % 3], (.15 * i, a, .2 * (i - 1)), emit=.75)
    else:
        for i in range(1 + int(var * 3)):
            a = turn[1] + i * 2.3
            tx, tz = x + math.cos(a) * size * .25, z + math.sin(a) * size * .25
            h = 2.4 + var * 2
            b.add("cylinder", (tx, y + .5 + h * .3, tz), (.4, h * .6, .4), (.8, .7, .6), top="wood")
            if kind == "pines":
                for k in range(3):
                    b.add("cone", (tx, y + h * (.75 + k * .32), tz), (2.4 - k * .6, h * .5, 2.4 - k * .6),
                          (.62 + k * .15, .82 + k * .08, .85 + k * .07))
            else:
                b.add("sphere", (tx, y + h * .95, tz), (2.3, 2.0, 2.3), (.36, .68 + .15 * var, .30))
                b.add("sphere", (tx + .7, y + h * .75, tz + .3), (1.5, 1.3, 1.5), (.32, .62, .28))


def draw(r, state, camera, t):
    """Queue everything that moves."""
    level, player = state.level, state.player
    eye = camera.pos
    look = camera.forward

    def visible(pos, margin=6):
        d = pos - eye
        return d.length_squared() < VIEW_DISTANCE ** 2 and d.dot(look) > -margin

    for p in level.platforms:
        if p.kind != "static" and visible(p.pos):
            p.draw(r, t, level.biome)
    for hazard in level.hazards:
        if visible(hazard.home.pos, 14):
            hazard.draw(r, t, level.biome)
    for group in (level.enemies, level.items, level.chests, level.projectiles):
        for thing in group:
            if visible(getattr(thing, "pos", None) or thing.platform.pos, 8):
                thing.draw(r, t, level.biome)
    for b in level.barriers:
        if visible(b.pos, 10):
            b.draw(r, t, level.biome)
    state.fx.draw(r)

    # Drop shadows: the player's own shows where they will land.
    shadow(r, level, player.pos, .8)
    for e in level.enemies:
        if (e.pos - eye).length_squared() < 40 ** 2:
            shadow(r, level, e.pos, e.radius * 1.9)


def shadow(r, level, pos, size):
    best = None
    for s in level.solids():
        if (s.solid and s.top <= pos.y + .3 and (best is None or s.top > best)
                and abs(pos.x - s.pos.x) < s.size.x / 2 and abs(pos.z - s.pos.z) < s.size.z / 2):
            best = s.top
    if best is not None:
        r.add("cylinder", (pos.x, best + .05, pos.z), (size, .02, size), (0, 0, 0), alpha=.45)


def draw_weapon(batch, player, camera, t):
    """The hammer in the player's hand, in view space (x right, y up, -z ahead)."""
    k = player.attack_timer / ATTACK_COOLDOWN        # 1 right after a click, then falls to 0
    swing = math.sin((1 - k) * math.pi) if k > 0 else 0
    speed = Vector3(player.vel.x, 0, player.vel.z).length() if player.ground else 0
    bob = math.sin(t * 11) * .012 * min(speed / 8, 1)
    fall = max(-.05, min(.05, -player.vel.y * .003))
    pitch, roll = -.45 - swing * 1.25, -.18 + swing * .75
    hand = Vector3(.50 - swing * .24, -.38 + bob + fall + swing * .12, -.80 - swing * .10)
    # Directions along the handle and the head, matching the shader's X * Z rotation.
    up = Vector3(-math.sin(roll), math.cos(roll) * math.cos(pitch), math.cos(roll) * math.sin(pitch))
    across = Vector3(math.cos(roll), math.sin(roll) * math.cos(pitch), math.sin(roll) * math.sin(pitch))
    rot = (pitch, 0, roll)
    batch.add("cylinder", hand + up * .07, (.026, .32, .026), (.8, .6, .45), rot, emit=.4, top="wood")
    head = hand + up * .23
    batch.add("cube", head, (.17, .095, .095), (.62, .66, .75), rot, emit=.35)
    for side in (-1, 1):
        batch.add("cube", head + across * .09 * side, (.028, .115, .115), (.35, .85, .95), rot, emit=.5)
    batch.add("sphere", hand, (.075, .07, .08), (.95, .75, .6), emit=.4)
