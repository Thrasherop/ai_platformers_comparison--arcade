# level_generator.py
import random
import numpy as np
from enemy import Enemy


def generate_level(level_number):
    """
    Generate a simple linear sequence of platforms.
    Returns two lists: platforms and enemies.
    Each platform is a dict with keys:
        - pos   (np.array)
        - size  (np.array)
        - type  ('normal' or 'exit')
    Enemies are instances of Enemy.
    """

    platforms = []
    enemies   = []

    # Start platform
    start_pos  = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    start_size = np.array([4.0, 0.5, 4.0], dtype=np.float32)
    platforms.append({"pos": start_pos, "size": start_size, "type": "normal"})

    # Parameters that grow with level
    step_distance   = 5.0 + (level_number - 1) * 0.3     # slightly longer steps each level
    max_height_diff = min(2.0, 0.5 + 0.1 * level_number)
    num_platforms   = 8 + level_number

    prev_pos = start_pos.copy()
    for _ in range(num_platforms):
        offset_x = random.uniform(-3.0, 3.0)
        offset_y = random.uniform(-max_height_diff, max_height_diff)

        new_z = prev_pos[2] - step_distance
        new_y = prev_pos[1] + offset_y

        plat_pos  = np.array([offset_x, new_y, new_z], dtype=np.float32)
        plat_size = np.array([3.0, 0.5, 3.0], dtype=np.float32)

        platforms.append({"pos": plat_pos, "size": plat_size, "type": "normal"})

        # Randomly spawn an enemy on this platform
        if random.random() < 0.25:
            left   = offset_x - 1.5
            right  = offset_x + 1.5
            enemy_start = np.array([offset_x, new_y + 1.8, new_z], dtype=np.float32)
            enemies.append(
                Enemy(
                    pos=enemy_start,
                    size=np.array([0.6, 1.8, 0.6]),
                    speed=2.5,
                    left_bound=left,
                    right_bound=right,
                )
            )

        prev_pos = plat_pos

    # Exit platform at the end
    exit_x = random.uniform(-2.0, 2.0)
    exit_z = prev_pos[2] - step_distance
    exit_y = prev_pos[1]
    exit_pos  = np.array([exit_x, exit_y, exit_z], dtype=np.float32)
    exit_size = np.array([4.0, 0.5, 4.0], dtype=np.float32)

    platforms.append({"pos": exit_pos, "size": exit_size, "type": "exit"})

    return platforms, enemies
