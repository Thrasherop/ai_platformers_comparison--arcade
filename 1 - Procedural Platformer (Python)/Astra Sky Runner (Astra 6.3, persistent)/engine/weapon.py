"""Camera-space pulse carbine. Its animation never changes the aim ray."""

from math import pi, sin

from engine.course import AMBER, INK, MINT, RUBBER, WHITE
from engine.mesh import Batch, basis
from game.game_state import Game

BARREL = basis(0, pi / 2)
WEAPON_FOV = 69


def weapon(game: Game, t: float, aspect: float):
    p = game.player
    walk = sin(p.stride * 1.62)
    kick = (p.recoil / 0.135) ** 2
    x = 0.41 * min(aspect / 1.72, 1) + walk * 0.009
    y = -0.321 + 0.009 * abs(walk) + 0.003 * sin(t * 2.3) + kick * 0.029
    y += -min(0.027, max(-0.018, p.vy * 0.0022)) - 0.024 * sin(p.landing * 16)
    z = -0.654 + kick * 0.083
    b = Batch()

    def piece(mesh, offset, dims, color, light=0.0, rot=None):
        a, h, k = offset
        pos = (x + a, y + h, z + k)
        if rot:
            b.add(mesh, pos, dims, color, light, rot)
        else:
            b.add(mesh, pos, dims, color, light)

    # Foregrip, layered receiver and barrel jacket.
    piece("case", (0, -0.127, 0.11), (0.145, 0.25, 0.215), RUBBER)
    piece("case", (-0.048, -0.134, -0.073), (0.202, 0.169, 0.215), INK, 0.08, basis(0, -0.23, 0.11))
    piece("case", (0, -0.008, 0), (0.202, 0.185, 0.451), RUBBER)
    for k, h, r, color, glow in (
        (-0.338, 0.095, 0.156, INK, 0),
        (-0.287, 0.042, 0.174, MINT, 1.1),
        (-0.243, 0.053, 0.202, RUBBER, 0),
        (-0.194, 0.083, 0.217, AMBER, 0.68),
    ):
        piece("cylinder", (0, 0, k), (r, h, r), color, glow, BARREL)
    piece("case", (0, 0.023, -0.028), (0.222, 0.148, 0.364), WHITE, 0.09)
    piece("case", (0, 0.021, 0.161), (0.214, 0.153, 0.094), INK, 0.04)
    piece("case", (0, 0.021, 0.19), (0.194, 0.13, 0.067), 0x50677B)
    piece("case", (0, 0.034, 0.218), (0.159, 0.084, 0.024), RUBBER)
    piece("case", (0, 0.041, 0.231), (0.111, 0.024, 0.008), 0x5DFBEA, 1.2)
    piece("case", (0, 0.100, 0), (0.125, 0.029, 0.325), INK)
    piece("case", (0, 0.116, 0.004), (0.041, 0.008, 0.255), 0x36F3EB, 1.13)
    for s in (-1, 1):
        piece("box", (s * 0.048, 0.117, 0.124), (0.023, 0.044, 0.064), RUBBER)
        piece("box", (s * 0.048, 0.125, 0.157), (0.013, 0.014, 0.004), MINT, 1)
        piece("case", (s * 0.109, -0.045, -0.019), (0.019, 0.037, 0.232), INK)
        piece("box", (s * 0.120, -0.043, -0.021), (0.004, 0.012, 0.191), MINT, 1.11)
        for j in range(3):
            piece(
                "box",
                (s * 0.112, 0.032, -0.112 + 0.048 * j),
                (0.007, 0.071, 0.021),
                INK,
                0.13,
                basis(0, -0.4),
            )
        piece("case", (s * 0.111, 0.031, 0.086), (0.009, 0.103, 0.063), AMBER, 0.65)
    if game.shot_time > 0:
        a = game.shot_time * 2.7
        piece("gem", (0, 0, -0.43), (a, a * 2.3, a), 0x9DFFF9, 1.45, BARREL)
        piece("gem", (0, 0, -0.398), (a * 1.45, a * 1.26, a * 1.45), 0x39F9FD, 1.05)
    return b, (x, y, z - 0.39)
