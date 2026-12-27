from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

import numpy as np

from platforms import Platform, ExitGate, Hazard, Pickup
from enemies import Enemy


@dataclass
class Biome:
    name: str
    platform_color: Tuple[float, float, float]
    hazard_color: Tuple[float, float, float]
    enemy_color: Tuple[float, float, float]
    pickup_color: Tuple[float, float, float]
    exit_color: Tuple[float, float, float]
    sky_color: Tuple[float, float, float]


BIOMES: List[Biome] = [
    Biome("grass", (0.3, 0.8, 0.3), (0.8, 0.2, 0.2), (0.9, 0.3, 0.3), (1.0, 0.9, 0.2), (0.2, 0.9, 0.2), (0.6, 0.8, 1.0)),
    Biome("desert", (0.9, 0.8, 0.3), (0.9, 0.5, 0.2), (0.7, 0.4, 0.2), (1.0, 0.95, 0.6), (0.2, 0.7, 0.2), (0.95, 0.85, 0.6)),
    Biome("ice", (0.6, 0.8, 0.95), (0.8, 0.1, 0.1), (0.5, 0.6, 0.9), (0.95, 0.95, 1.0), (0.2, 0.9, 0.6), (0.7, 0.85, 1.0)),
    Biome("lava", (0.4, 0.05, 0.05), (0.9, 0.1, 0.05), (0.95, 0.3, 0.1), (1.0, 0.8, 0.2), (0.2, 0.9, 0.2), (0.2, 0.0, 0.0)),
]


@dataclass
class GeneratedLevel:
    platforms: List[Platform]
    hazards: List[Hazard]
    enemies: List[Enemy]
    pickups: List[Pickup]
    exit_gate: ExitGate
    start_position: np.ndarray
    biome: Biome


class LevelGenerator:
    def __init__(self, seed: int | None = None):
        self.rng = random.Random(seed)

    def generate_level(self, difficulty: int) -> GeneratedLevel:
        biome = BIOMES[(difficulty - 1) % len(BIOMES)]

        platforms: List[Platform] = []
        hazards: List[Hazard] = []
        enemies: List[Enemy] = []
        pickups: List[Pickup] = []

        # Start platform
        current_pos = np.array([0.0, 0.0, 0.0], dtype=float)
        start_size = np.array([6.0, 1.0, 6.0])
        start_platform = Platform(
            min_corner=current_pos - np.array([start_size[0] / 2, 1.0, start_size[2] / 2]),
            max_corner=current_pos + np.array([start_size[0] / 2, 0.0, start_size[2] / 2]),
            color=biome.platform_color,
        )
        platforms.append(start_platform)

        start_position = current_pos + np.array([0.0, 1.1, 0.0])

        num_segments = 12 + difficulty * 2
        max_gap = 3.0 + 0.3 * difficulty
        max_height_change = 1.5 + 0.1 * difficulty

        last_platform_center = current_pos
        last_platform_half = np.array([start_size[0] / 2, 0.5, start_size[2] / 2])

        total_forward = 0.0

        for i in range(num_segments):
            forward_step = self.rng.uniform(3.0, 5.0) + self.rng.uniform(0.0, max_gap)
            side_step = self.rng.uniform(-2.5, 2.5)
            height_step = self.rng.uniform(-max_height_change, max_height_change)

            center = last_platform_center + np.array([side_step, height_step, forward_step])
            half_size = np.array([
                self.rng.uniform(1.8, 3.5),
                0.5,
                self.rng.uniform(1.8, 3.5),
            ])
            min_corner = center - np.array([half_size[0], 1.0, half_size[2]])
            max_corner = center + np.array([half_size[0], 0.0, half_size[2]])
            platform = Platform(min_corner=min_corner, max_corner=max_corner, color=biome.platform_color)
            platforms.append(platform)

            # Maybe add hazard (spikes) on platform
            if self.rng.random() < min(0.15 + 0.02 * difficulty, 0.35):
                hz_size = np.array([self.rng.uniform(0.5, 1.0), self.rng.uniform(0.3, 0.8), self.rng.uniform(0.5, 1.0)])
                hz_center = center + np.array([
                    self.rng.uniform(-half_size[0] * 0.6, half_size[0] * 0.6),
                    0.5,
                    self.rng.uniform(-half_size[2] * 0.6, half_size[2] * 0.6),
                ])
                hazards.append(Hazard(hz_center - hz_size, hz_center + hz_size, biome.hazard_color))

            # Maybe add pickup(s)
            if self.rng.random() < 0.7:
                coin_size = np.array([0.2, 0.2, 0.2])
                coin_center = center + np.array([
                    self.rng.uniform(-half_size[0] * 0.7, half_size[0] * 0.7),
                    0.7,
                    self.rng.uniform(-half_size[2] * 0.7, half_size[2] * 0.7),
                ])
                pickups.append(Pickup(coin_center - coin_size, coin_center + coin_size, biome.pickup_color))

            # Maybe add enemies
            if self.rng.random() < min(0.2 + 0.03 * difficulty, 0.5):
                enemy_size = np.array([0.6, 0.6, 0.6])
                enemy_center = center + np.array([
                    self.rng.uniform(-half_size[0] * 0.5, half_size[0] * 0.5),
                    0.6,
                    self.rng.uniform(-half_size[2] * 0.5, half_size[2] * 0.5),
                ])
                e_min = enemy_center - enemy_size
                e_max = enemy_center + enemy_size
                kind = "patroller" if self.rng.random() < 0.6 else "chaser"
                enemy = Enemy(e_min, e_max, biome.enemy_color, kind=kind)
                enemy.patrol_min_x = center[0] - half_size[0]
                enemy.patrol_max_x = center[0] + half_size[0]
                enemies.append(enemy)

            last_platform_center = center
            last_platform_half = half_size
            total_forward += forward_step

        exit_center = last_platform_center + np.array([0.0, 0.5, last_platform_half[2] + 1.5])
        exit_size = np.array([0.7, 1.5, 0.7])
        exit_gate = ExitGate(exit_center - exit_size, exit_center + exit_size, biome.exit_color)

        return GeneratedLevel(
            platforms=platforms,
            hazards=hazards,
            enemies=enemies,
            pickups=pickups,
            exit_gate=exit_gate,
            start_position=start_position,
            biome=biome,
        )


