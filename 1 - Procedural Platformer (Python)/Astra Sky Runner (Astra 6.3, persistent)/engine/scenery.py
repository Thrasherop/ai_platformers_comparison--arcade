"""Biome palettes and distant, non-interactive scenery."""

from dataclasses import dataclass
from math import cos, pi, sin
from random import Random

from engine.mesh import Batch, basis, unit
from game.level_generator import Biome, Level


@dataclass(frozen=True)
class Theme:
    high: int
    low: int
    mist: int
    sun: int
    shade: int
    cliff: int
    stone: int
    turf: int
    leaves: int
    tips: int
    accent: int
    star: float


THEMES = {
    Biome.SKY: Theme(
        0x1751B3,
        0x49BDF4,
        0xBEECF9,
        0xFFF5BE,
        0x7998C6,
        0x415C78,
        0x678AA0,
        0x7ECF64,
        0x126D65,
        0x42AD68,
        0x15EAF5,
        0.0,
    ),
    Biome.MESA: Theme(
        0x793D87,
        0xF38A58,
        0xFFDB9E,
        0xFFF5AD,
        0x98648F,
        0x9D4542,
        0xCE6641,
        0xFFA548,
        0x377769,
        0x67BB72,
        0x12ECD0,
        0.0,
    ),
    Biome.ICE: Theme(
        0x394396,
        0x86ACF3,
        0xDAF5FF,
        0xFFF6E8,
        0x6C82BA,
        0x486393,
        0x7CB4DD,
        0xF6FEFF,
        0x28628D,
        0x8BDEED,
        0x19D9FF,
        0.28,
    ),
    Biome.NIGHT: Theme(
        0x090F36,
        0x332786,
        0xAE67C6,
        0xFFA4C6,
        0x6E6299,
        0x282450,
        0x56338F,
        0x935BD2,
        0xEA57B3,
        0xFF94CB,
        0x40FFD5,
        1.0,
    ),
}
SUN = unit((0.432, 0.155, -0.89))


def tree(b, pos, h, theme, biome, rng):
    x, y, z = pos
    add = b.add
    if biome == Biome.MESA:
        add("column", (x, y + h * 0.48, z), (h * 0.17, h, h * 0.17), theme.leaves)
        for side in (-1, 1):
            ty = y + h * rng.uniform(0.23, 0.62)
            add("case", (x + side * h * 0.12, ty, z), (h * 0.29, h * 0.12, h * 0.11), theme.leaves)
            add(
                "column",
                (x + side * h * 0.23, ty + h * 0.15, z),
                (h * 0.11, h * 0.4, h * 0.11),
                theme.tips,
            )
    elif biome == Biome.NIGHT:
        for side in (-1, 0, 1):
            length = h * rng.uniform(0.42, 0.65) if side else h
            add(
                "crystal",
                (x + side * h * 0.19, y + 0.27 * length, z),
                (0.28 * length, 1.32 * length, 0.28 * length),
                theme.tips if side else theme.leaves,
                0.49,
                basis(0, 0.16, side * -0.35),
            )
    else:
        add("column", (x, y + 0.24 * h, z), (0.085 * h, 0.52 * h, 0.085 * h), 0x745052)
        for i in range(3):
            w = (0.55 - i * 0.098) * h
            color = (theme.leaves, theme.leaves, theme.tips)[i]
            add("cone", (x, y + (0.40 + i * 0.186) * h, z), (w, h * 0.5, w), color)
            if biome == Biome.ICE:
                add(
                    "cone",
                    (x, y + (0.49 + i * 0.186) * h, z),
                    (w * 0.77, h * 0.38, w * 0.77),
                    theme.turf,
                )


def island(b, x, y, z, w, theme, biome, rng):
    add = b.add
    depth = w * rng.uniform(0.67, 1.15)
    h = w * rng.uniform(0.53, 1.1)
    add("isle", (x, y - h * 0.28, z), (w, h * 0.53, depth), theme.stone)
    add("rock", (x, y - h * 0.67, z), (w * 0.88, h * 0.82, depth * 0.83), theme.cliff)
    add("column", (x, y - 0.034 * w, z), (w * 1.02, 0.069 * w, depth * 1.02), theme.turf)
    if biome == Biome.MESA:
        add("column", (x, y - h * 0.27, z), (w * 0.96, 0.052 * h, depth * 0.96), theme.turf)
    for i in range(8):
        a = i * pi * 0.25
        r = w * rng.uniform(0.16, 0.36)
        size = rng.uniform(0.3, 0.88) * w
        add(
            "rock",
            (x + 0.31 * w * cos(a), y - size * 0.71, z + 0.32 * depth * sin(a)),
            (r, size, r),
            rng.choice((theme.cliff, theme.stone)),
            0,
            basis(a),
        )
    for _ in range(rng.randint(3, 6)):
        a, r = rng.random() * 2 * pi, rng.uniform(0.03, 0.37)
        tree(
            b,
            (x + w * r * cos(a), y, z + depth * r * sin(a)),
            rng.uniform(0.2, 0.48) * w,
            theme,
            biome,
            rng,
        )
    for _ in range(6):
        a = rng.random() * 2 * pi
        s = rng.uniform(0.05, 0.18) * w
        add(
            "mountain",
            (x + 0.36 * w * cos(a), y + 0.14 * s, z + 0.33 * depth * sin(a)),
            (s, s * 0.61, s),
            theme.stone,
            0,
            basis(a),
        )
    for _ in range(3):
        a = rng.random() * 2 * pi
        s = w * rng.uniform(0.075, 0.20)
        add(
            "rock",
            (x + w * 0.64 * cos(a), y - h * rng.uniform(0.72, 1.4), z + depth * 0.72 * sin(a)),
            (s, s * 1.3, s),
            theme.cliff,
            0,
            basis(0, 0.3, a),
        )


def make_scenery(level: Level) -> Batch:
    rng = Random(level.seed ^ (1687 * level.number))
    b = Batch()
    theme = THEMES[level.biome]
    end = level.exit[2]
    # Stagger the side islands to keep the airspace over the course clear.
    for side in (-1, 1):
        z = 9.0
        while z > end - 35:
            w = rng.uniform(6.0, 14.0)
            x = side * rng.uniform(16.5 + w * 0.36, 34.0)
            island(b, x, rng.uniform(-11.0, 3.6), z, w, theme, level.biome, rng)
            z -= rng.uniform(14.0, 27.0)
        for j in range(int((90 - end) / 8)):
            w = rng.uniform(3.0, 10.0)
            x = side * rng.uniform(35.0, 73.0)
            z = rng.uniform(end - 40.0, 35.0)
            y = rng.uniform(-14.0, 18.0)
            b.add("rock", (x, y, z), (w, w * 1.1, w), theme.cliff)
            b.add("column", (x, y + w * 0.56, z), (w, w * 0.085, w), theme.turf)
            if j % 3:
                tree(b, (x, y + w * 0.58, z), w * 0.68, theme, level.biome, rng)
    # Silhouettes rising through the clouds. The ends of the level are enclosed too.
    for j in range(124):
        if j < 78:
            x = rng.choice((-1, 1)) * rng.uniform(53, 108)
            z = rng.uniform(end - 65, 65)
        else:
            x = rng.uniform(-94, 94)
            z = rng.choice((rng.uniform(44, 96), end - rng.uniform(33, 98)))
        top = rng.uniform(-5.5, 20.0)
        w = rng.uniform(16.0, 49.0)
        height = top + 41
        mesa = level.biome == Biome.MESA
        rock_color = rng.choice((theme.stone, theme.cliff))
        shape = "column" if mesa else "cone"
        b.add(
            shape,
            (x, top - height * 0.5, z),
            (w if not mesa else w * 0.48, height, w * 0.63),
            rock_color,
        )
        if not mesa and level.biome != Biome.NIGHT:
            snow = rng.uniform(0.10, 0.24)
            b.add(
                "cone",
                (x, top - height * snow * 0.5 + 0.28, z),
                (w * (snow + 0.015), height * snow, w * 0.63 * (snow + 0.015)),
                0xE8FAFF,
            )
        if mesa:
            b.add("column", (x, top - height * 0.085, z), (w * 0.49, 1.2, w * 0.65), theme.turf)
    # Thin layered cumulus banks, kept away from the playable route.
    for _ in range(41):
        x = rng.choice((-1, 1)) * rng.uniform(31, 111)
        y = rng.uniform(4, 30)
        z = rng.uniform(end - 86, 64)
        w = rng.uniform(10, 32)
        # Keep the sun unobscured from the launch deck.
        if z < 0 and x > 0 and abs(x + z * 0.48) < w * 0.8 and abs(y + z * 0.17) < w * 0.4:
            y += w * 0.69
        for i in range(4):
            b.add(
                "case",
                (x + (i - 1.5) * 0.23 * w, y + i * w * 0.037, z),
                (w * rng.uniform(0.35, 0.94), w * rng.uniform(0.038, 0.087), w * 0.46),
                0xFCFCFF if level.biome != Biome.NIGHT else 0x5D50AC,
                0.79,
            )
    return b
