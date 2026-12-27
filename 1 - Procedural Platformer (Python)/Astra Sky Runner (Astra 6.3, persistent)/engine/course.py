"""Walkable geometry, surface markings and animated course objects."""

from math import atan2, cos, dist, pi, sin

from engine.mesh import Batch, basis
from engine.scenery import THEMES
from game.enemies import Kind
from game.game_state import Game
from game.platforms import Platform, Tile, Trap

INK = 0x1C3149
RUBBER = 0x10243A
PANEL = 0xD3E3E9
WHITE = 0xF3FAF8
AMBER = 0xFFB51E
RED = 0xFF3547
MINT = 0x50FFE2
UPRIGHT = basis(0, pi / 2, 0)


def chevron(b, x, y, z, angle, scale, color):
    c, s = cos(angle), sin(angle)
    for sign in (-1, 1):
        dx, dz = sign * 0.215 * scale, 0.01 * scale
        b.add(
            "box",
            (x + dx * c - dz * s, y, z + dx * s + dz * c),
            (0.625 * scale, 0.014, 0.172 * scale),
            color,
            1,
            basis(angle + sign * 0.60),
        )


def platform(b: Batch, p: Platform, game: Game):
    add = b.add
    x, y, z, w, d = p.cx, p.top, p.z, p.width, p.depth
    accent = THEMES[game.level.biome].accent
    final = p.index == len(game.level.pads) - 1
    if p.kind == Tile.CRUMBLE:
        accent = 0xFF6830
    elif p.kind == Tile.SLIDER:
        accent = 0xAD65FF
    elif final:
        accent = MINT

    # Recessed drive unit and a bright belt, visible from below.
    add("case", (x, y - 1.02, z), (w * 0.76, 0.56, d * 0.76), INK)
    add("case", (x, y - 1.32, z), (w * 0.52, 0.18, d * 0.51), RUBBER)
    add("cylinder", (x, y - 1.49, z), (w * 0.34, 0.17, w * 0.34), accent, 1)
    add("deck", (x, y - 0.68, z), (w * 0.965, 0.37, d * 0.965), 0x455D72)
    add("deck", (x, y - 0.475, z), (w * 0.98, 0.10, d * 0.98), accent, 1.0)
    add("deck", (x, y - 0.31, z), (w, 0.28, d), INK)
    add("deck", (x, y - 0.086, z), (w, 0.17, d), WHITE)
    add("deck", (x, y - 0.005, z), (w - 0.29, 0.019, d - 0.28), 0x60798C)
    add(
        "deck",
        (x, y + 0.001, z),
        (w - 0.38, 0.019, d - 0.37),
        0xFFD59D if p.kind == Tile.CRUMBLE else PANEL,
    )
    for sign in (-1, 1):
        # Long seams, cut-off corners, inset lamps and yellow safety rails.
        add("box", (x + sign * (w / 2 - 0.78), y + 0.011, z), (0.028, 0.007, d - 0.4), 0x87A4B6)
        add("box", (x + sign * (w / 2 - 0.43), y + 0.016, z), (0.27, 0.019, d * 0.54), INK)
        add("box", (x + sign * (w / 2 - 0.43), y + 0.028, z), (0.105, 0.015, d * 0.49), accent, 1)
        add("case", (x + sign * (w / 2 - 0.055), y - 0.19, z), (0.17, 0.49, d * 0.32), INK)
        add("box", (x + sign * (w / 2 + 0.038), y - 0.18, z), (0.019, 0.138, d * 0.21), AMBER, 0.56)
        for edge in (-1, 1):
            add(
                "case",
                (x + sign * (w / 2 - 0.325), y - 0.31, z + edge * (d / 2 - 0.31)),
                (0.715, 0.68, 0.71),
                INK,
            )
            add(
                "box",
                (x + sign * (w / 2 - 0.40), y + 0.039, z + edge * (d / 2 - 0.32)),
                (0.38, 0.018, 0.15),
                AMBER,
                0.8,
            )
            add(
                "box",
                (x + sign * (w / 2 - 0.33), y - 0.22, z + edge * (d / 2 + 0.051)),
                (0.36, 0.24, 0.035),
                0x536D81,
            )
            add(
                "box",
                (x + sign * (w / 2 - 0.42), y + 0.018, z + edge * (d / 2 - 0.86)),
                (0.22, 0.023, 0.22),
                0x6B879B,
            )
            if sign == 1:
                add("box", (x, y + 0.013, z + edge * (d / 2 - 0.87)), (w - 1.56, 0.004, 0.024), 0x94AEBC)
            # Inboard fasteners help judge distance as the launch edge approaches.
            add(
                "cylinder",
                (x + sign * (w / 2 - 0.96), y + 0.019, z + edge * (d / 2 - 1.05)),
                (0.106, 0.012, 0.106),
                0x738FA3,
            )
        add("box", (x, y - 0.30, z + sign * (d / 2 + 0.007)), (w * 0.43, 0.15, 0.03), RUBBER)
        add("box", (x, y - 0.30, z + sign * (d / 2 + 0.025)), (w * 0.33, 0.075, 0.017), accent, 1.0)

    if p.index == 0:
        for sign in (-1, 1):
            for j in range(4):
                add(
                    "box",
                    (x + sign * 1.78, y + 0.021, z - 0.03 - 0.48 * j),
                    (0.38, 0.012, 0.185),
                    0x7E97A9,
                    0.11,
                    basis(0.50 * sign),
                )
        add("box", (x, y + 0.016, z - 1.97), (w - 1.56, 0.005, 0.02), 0x94AEBC)
    if not final:
        length = 1.72 if p.long_jump else 1.21
        cz = z - d / 2 + length * 0.50 + 0.17
        angle = game.level.heading(p.index)
        add("case", (x, y + 0.02, cz), (1.93, 0.025, length), INK)
        for k in range(2 if p.long_jump else 1):
            chevron(
                b,
                x,
                y + 0.042,
                cz + 0.57 * k - (0.255 if p.long_jump else 0),
                angle,
                1.07,
                AMBER if p.long_jump else 0x67F6FC,
            )
        for sign in (-1, 1):
            add(
                "box",
                (x + sign * w * 0.305, y + 0.025, z - d / 2 + 0.26),
                (max(0.18, w * 0.39 - 1.16), 0.021, 0.132),
                AMBER if p.long_jump else INK,
                0.62,
            )
    if p.kind == Tile.SLIDER:
        for sign in (-1, 1):
            chevron(b, x + sign * (w * 0.5 - 1.18), y + 0.043, z, sign * pi / 2, 0.8, 0x773CD6)
    if p.kind == Tile.CRUMBLE:
        for k in range(-3, 4):
            add(
                "box",
                (x + k * 0.37, y + 0.031, z + 0.42),
                (0.18, 0.013, 0.66),
                0xCA4B23,
                0.2,
                basis(-0.55),
            )
    if p.trap == Trap.SPIKES:
        tx = x + p.side * w * 0.239
        add("deck", (tx, y + 0.053, z), (w * 0.445, 0.09, d * 0.55), 0x891F3D)
        nx, nz = max(2, int(w * 0.58)), max(2, int(d * 0.82))
        for i in range(nx):
            for j in range(nz):
                sx = tx + ((i + 0.5) / nx - 0.5) * w * 0.43
                sz = z + ((j + 0.5) / nz - 0.5) * d * 0.535
                add("spike", (sx, y + 0.39, sz), (0.67, 0.68, 0.67), 0xFF3F43, 0.28, basis(pi / 4))
                add("spike", (sx, y + 0.66, sz), (0.24, 0.238, 0.24), 0xFFE3A3, 0.93, basis(pi / 4))
    if p.trap == Trap.LASER:
        for sign in (-1, 1):
            tx = x + sign * (w / 2 - 0.18)
            add("case", (tx, y + 0.48, z), (0.45, 0.95, 0.52), INK)
            add("case", (tx, y + 0.95, z), (0.43, 0.15, 0.49), AMBER)
        add("box", (x, y + 0.038, z), (w, 0.053, 0.24), 0x662240)


def draw_gate(b, game, t):
    x, y, z = game.level.exit
    add = b.add
    add("cylinder", (x, y + 0.05, z), (4.67, 0.12, 4.67), INK)
    add("ring", (x, y + 0.12, z), (3.67, 0.03, 3.67), MINT, 1)
    add("cylinder", (x, y + 0.12, z), (3.15, 0.04, 3.15), 0x296070)
    add("ring", (x, y + 2.27, z), (5.05, 0.65, 5.05), RUBBER, 0, UPRIGHT)
    add("rim", (x, y + 2.27, z), (4.29, 0.69, 4.29), MINT, 1.25, UPRIGHT)
    add("rim", (x, y + 2.27, z), (4.98, 0.67, 4.98), WHITE, 0.65, UPRIGHT)
    for j in range(12):
        a = j * pi / 6 + t * 0.29
        add(
            "case",
            (x + sin(a) * 2.32, y + 2.27 + cos(a) * 2.32, z + 0.34),
            (0.63, 0.19, 0.07),
            MINT if j % 3 else AMBER,
            1,
            basis(0, 0, -a),
        )
    for sign in (-1, 1):
        add("case", (x + sign * 2.06, y + 0.59, z), (1.15, 1.2, 1.51), 0x405873)
        add("case", (x + sign * 2.06, y + 1.24, z), (1.18, 0.15, 1.54), WHITE)
    for j in range(14):
        u = (j * 0.115 + 0.5 * t) % 1
        add(
            "gem",
            (x + 1.56 * sin(3.85 * j), y + 0.23 + u * 3.36, z + cos(j) * 0.17),
            (0.064, 0.18, 0.064),
            MINT,
            1,
        )
    for step in range(2):
        yy = y + 5.29 + step * 0.46 + 0.17 * sin(2 * t)
        for s in (-1, 1):
            add("box", (x + s * 0.36, yy, z), (0.92, 0.21, 0.22), MINT, 1, basis(0, 0, s * 0.54))


def static_course(game):
    b = Batch()
    for pad in game.level.pads:
        if pad.kind == Tile.SOLID:
            platform(b, pad, game)
    return b


def robots(b, game, t, eye):
    add = b.add
    for foe in game.level.enemies:
        x, y, z = foe.pos
        pad = game.level.pads[foe.platform]
        a = atan2(x - eye[0], eye[2] - z)
        c, s = cos(a), sin(a)
        facing = basis(a)
        flash = foe.flash > 0.04
        body = WHITE if flash else 0xF35338
        panel = WHITE if flash else INK
        if pad.contains(x, z):
            add("cylinder", (x, pad.top + 0.041, z), (1.15, 0.017, 0.66), 0x8CA7B0, 1)
        add("case", (x, y, z), (0.98, 0.67, 0.78), body, 0.15, facing)
        add("case", (x - s * 0.28, y, z + c * 0.28), (0.82, 0.43, 0.37), RUBBER, 0.1, facing)
        add("box", (x - s * 0.47, y, z + c * 0.47), (0.48, 0.14, 0.04), RED, 1.24, facing)
        add("box", (x - s * 0.5, y, z + c * 0.5), (0.22, 0.084, 0.04), 0xFFFBCF, 1.0, facing)
        if foe.kind == Kind.TURRET:
            add("column", (x, y - 0.63, z), (0.58, 0.75, 0.58), INK)
            add("isle", (x, y - 0.84, z), (1.3, 0.32, 1.3), panel)
            add("column", (x, y - 0.61, z), (0.73, 0.12, 0.73), AMBER, 1)
            for k in (-1, 1):
                cx, cz = x + k * 0.51 * c, z + k * 0.51 * s
                add("case", (cx, y, cz), (0.25, 0.81, 0.95), panel, 0, facing)
                light = 0xFFFDA7 if foe.wake and foe.timer < 0.56 else RED
                add("box", (cx - s * 0.5, y, cz + c * 0.5), (0.18, 0.36, 0.06), light, 1.1, facing)
        elif foe.kind == Kind.PATROL:
            for k in (-1, 1):
                cx, cz = x + k * 0.61 * c, z + k * 0.61 * s
                add("column", (cx, y, cz), (0.37, 0.32, 0.37), panel)
                add("column", (cx, y - 0.18, cz), (0.25, 0.096, 0.25), AMBER, 1.2)
                add("ring", (cx, y + 0.17, cz), (0.61, 0.066, 0.61), panel)
                add("box", (cx, y + 0.17, cz), (0.49, 0.052, 0.108), WHITE, 0.45, basis(t * 24))
        else:
            for k in (-1, 1):
                add(
                    "crystal",
                    (x + k * c * 0.54, y, z + k * s * 0.54),
                    (0.48, 1.53, 0.72),
                    0xEC296B,
                    0.29,
                    basis(a, 0.45, -k * 0.38),
                )
            add("ring", (x + s * 0.18, y, z - c * 0.18), (1.35, 0.09, 1.35), RED, 1.1, basis(a, pi / 2))


def dynamic_course(game: Game, t, eye):
    b = Batch()
    add = b.add
    pads = game.level.pads
    for p in pads:
        if p.kind != Tile.SOLID and p.drop < 42:
            platform(b, p, game)
        x, y, z = p.cx, p.top, p.z
        if p.trap == Trap.LASER:
            color = 0xFF2E43 if p.laser_on else (0xFFB40A if p.laser_warning else MINT)
            for sign in (-1, 1):
                add("case", (x + sign * (p.width / 2 - 0.18), y + 0.67, z), (0.51, 0.26, 0.55), color, 1)
            if p.laser_on:
                add("box", (x, y + 0.71, z), (p.width - 0.4, 0.2, 0.143), color, 1)
                add("box", (x, y + 0.71, z), (p.width - 0.39, 0.072, 0.15), 0xFFF6B2, 1)
        if p.kind == Tile.CRUMBLE and p.triggered is not None and p.active:
            add("box", (x, y + 0.05, z), (max(0.01, p.fuse / 1.45 * p.width), 0.056, 0.12), RED, 1)
    for shard in game.level.shards:
        pad = pads[shard.platform]
        if shard.collected or not pad.active:
            continue
        phase = 1.83 * t + 2.43 * pad.index
        x, y, z = pad.lane_x, pad.top + 1.15 + 0.115 * sin(phase * 1.38), pad.lane_z
        if pad.trap == Trap.NONE and pad.kind != Tile.CRUMBLE:
            add("cylinder", (x, pad.top + 0.023, z), (0.97, 0.009, 0.97), 0x94B1C4, 0.88)
        add("ring", (x, pad.top + 0.044, z), (0.97, 0.014, 0.97), 0xECA429, 0.86)
        add("gem", (x, y, z), (0.75, 1.14, 0.75), 0xFFB20C, 0.57, basis(phase))
        add("gem", (x, y + 0.096, z), (0.52, 0.79, 0.52), 0xFFF275, 0.81, basis(phase + pi / 4))
        add("rim", (x, y, z), (1.025, 0.044, 1.025), 0xFFDD4F, 1.1, basis(phase, 0.46))
        add(
            "gem",
            (x + 0.42 * cos(phase), y + 0.43, z + 0.42 * sin(phase)),
            (0.08, 0.19, 0.08),
            0xFFFBBC,
            1.3,
        )
    robots(b, game, t, eye)
    draw_gate(b, game, t)
    for bolt in game.bolts:
        add("crystal", bolt.pos, (0.47, 0.45, 0.47), 0xFF263A, 1.0, basis(t * 12))
        add("gem", bolt.pos, (0.36, 0.49, 0.38), 0xFFF5AE, 1.12)
        velocity = (bolt.vx, bolt.vy, bolt.vz)
        tip = tuple(v - u * 0.071 for v, u in zip(bolt.pos, velocity, strict=True))
        b.bar(bolt.pos, tip, 0.105, 0xFF5633, 1)
    for fx in game.particles:
        distance = dist(eye, (fx.x, fx.y, fx.z))
        if distance < 0.20:
            continue
        size = fx.size * min(1.0, fx.ttl * 5, distance * 0.50)
        add("box", (fx.x, fx.y, fx.z), (size, size, size), fx.color, 1, basis(fx.ttl * 9, fx.vx))
    p = game.player
    if p.ground is None:
        for pad in pads:
            if 0 <= p.y - pad.top < 6 and pad.contains(p.x, p.z) and pad.active:
                add("ring", (p.x, pad.top + 0.066, p.z), (0.73, 0.016, 0.73), INK, 1)
                add("rim", (p.x, pad.top + 0.081, p.z), (0.79, 0.011, 0.79), MINT, 1)
    return b
