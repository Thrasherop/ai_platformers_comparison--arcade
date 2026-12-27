"""Regenerates the PNG files in assets/textures (they ship with the game already)."""
from pathlib import Path

import numpy as np
import pygame

OUT = Path(__file__).resolve().parent.parent / "assets" / "textures"
N = 64
rng = np.random.default_rng(7)


def noise(cells, lo, hi):
    """Blocky tileable noise, one value per cell."""
    return np.kron(rng.uniform(lo, hi, (cells, cells)), np.ones((N // cells, N // cells)))


def tint(gray, rgb):
    return np.clip(gray[..., None] * np.array(rgb, float), 0, 255)


def save(name, rgb):
    pygame.image.save(pygame.surfarray.make_surface(np.swapaxes(rgb, 0, 1).astype("u1")), str(OUT / f"{name}.png"))


def cracks(img, color, count, seed):
    r = np.random.default_rng(seed)
    for _ in range(count):
        x, y = r.integers(0, N, 2)
        a = r.uniform(0, 6.28)
        for _ in range(34):
            img[int(y) % N, int(x) % N] = color
            img[int(y) % N, int(x + 1) % N] = color
            a += r.uniform(-0.6, 0.6)
            x += np.cos(a)
            y += np.sin(a)
    return img


def bricks(rows, cols, rgb, mortar):
    img = tint(noise(16, 0.88, 1.05), rgb)
    h, w = N // rows, N // cols
    for r in range(rows):
        for c in range(-1, cols):
            x = c * w + (w // 2 if r % 2 else 0)
            img[r * h:(r + 1) * h, max(x, 0):max(x + w, 0)] *= rng.uniform(0.85, 1.05)
            if 0 <= x < N:
                img[r * h:(r + 1) * h, x:x + 2] = mortar
        img[r * h:r * h + 2] = mortar
    return np.clip(img, 0, 255)


def framed(img, border, color):
    img[:border] = img[-border:] = color
    img[:, :border] = img[:, -border:] = color
    return img


def icon(name, rows):
    s = pygame.Surface((len(rows[0]), len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                s.set_at((x, y), {"#": (255, 255, 255, 255), "o": (190, 190, 190, 255)}[ch])
    pygame.image.save(pygame.transform.scale_by(s, 4), str(OUT / f"{name}.png"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    save("plain", tint(noise(16, 0.94, 1.0), (255, 255, 255)))
    save("grass", tint(noise(32, 0.75, 1.0) * noise(8, 0.9, 1.0), (112, 190, 82)))
    save("dirt", tint(noise(16, 0.75, 1.0), (150, 112, 78)))
    save("stone", bricks(4, 2, (165, 165, 172), (105, 105, 115)))
    save("crystal_rock", cracks(tint(noise(16, 0.8, 1.0), (120, 100, 165)), (190, 150, 255), 4, 1))
    save("basalt", cracks(tint(noise(16, 0.75, 1.0), (105, 88, 88)), (255, 120, 35), 5, 2))
    save("ice", cracks(tint(noise(8, 0.93, 1.0), (170, 218, 250)), (235, 250, 255), 5, 3))
    save("snow", tint(noise(32, 0.94, 1.0), (240, 246, 255)))
    save("neon", framed(tint(noise(8, 0.8, 1.0), (62, 48, 100)), 2, (90, 240, 255)))
    save("metal", framed(tint(noise(16, 0.92, 1.0), (200, 205, 215)), 3, (120, 125, 140)))
    wood = tint(noise(32, 0.88, 1.0), (175, 125, 75))
    wood[::16] = wood[1::16] = (105, 70, 40)
    save("wood", wood)
    save("cracked", cracks(tint(noise(16, 0.85, 1.0), (225, 180, 130)), (95, 60, 40), 9, 4))
    y, x = np.mgrid[0:N, 0:N]
    save("stripes", np.where((((x + y) // 16) % 2)[..., None] == 0, [250, 205, 50], [45, 42, 45]).astype(float))
    icon("heart", [".##..##.", "########", "########", "########", ".######.", "..####..", "...##..."])
    icon("life", ["..####..", "..#..#..", "..####..", "...##...", ".######.", "#.####.#", "..#..#..", ".##..##."])


if __name__ == "__main__":
    main()
