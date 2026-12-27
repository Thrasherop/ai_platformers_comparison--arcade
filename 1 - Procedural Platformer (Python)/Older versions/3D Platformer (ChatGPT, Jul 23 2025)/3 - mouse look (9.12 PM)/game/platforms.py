"""
platforms.py - Contains classes representing static and collectable game objects.

This module defines a base CubeObject which knows how to generate its 6 faces
for rendering. Derived classes include Platform (solid ground), Hazard
(causes death on contact), Coin (collectable increases score) and ExitPortal
(triggers level completion).
"""

from __future__ import annotations

import numpy as np
from typing import List, Dict, Tuple


class CubeObject:
    """Base class for axis‑aligned cube objects in the world."""

    def __init__(self, position: np.ndarray, size: np.ndarray, color: Tuple[int, int, int]) -> None:
        # Centre position
        self.position = position.astype(float)
        # Half sizes along x, y, z
        self.size = size.astype(float)
        # Colour (r, g, b) in [0, 255]
        self.color = color

    def get_faces(self) -> List[Dict[str, object]]:
        """
        Generate the 6 faces of the cube for rendering.

        Returns a list of dictionaries, each containing 'verts' (a numpy array
        of shape (4, 3)) and 'color' (tuple of ints). The vertices for each
        face are ordered counter‑clockwise when viewed from the outside so
        that normals are computed correctly via the right hand rule.
        """
        cx, cy, cz = self.position
        sx, sy, sz = self.size
        # Define the 8 vertices of the cube
        # v0: (-x, -y, -z)
        verts = np.array([
            [cx - sx, cy - sy, cz - sz],  # 0
            [cx + sx, cy - sy, cz - sz],  # 1
            [cx + sx, cy + sy, cz - sz],  # 2
            [cx - sx, cy + sy, cz - sz],  # 3
            [cx - sx, cy - sy, cz + sz],  # 4
            [cx + sx, cy - sy, cz + sz],  # 5
            [cx + sx, cy + sy, cz + sz],  # 6
            [cx - sx, cy + sy, cz + sz],  # 7
        ], dtype=float)
        # Indices for each face (counter‑clockwise order)
        face_indices = [
            [0, 1, 2, 3],  # front (‑Z)
            [1, 5, 6, 2],  # right (+X)
            [5, 4, 7, 6],  # back (+Z)
            [4, 0, 3, 7],  # left (‑X)
            [3, 2, 6, 7],  # top (+Y)
            [4, 5, 1, 0],  # bottom (‑Y)
        ]
        faces: List[Dict[str, object]] = []
        for idx in face_indices:
            faces.append({
                'verts': verts[idx],
                'color': self.color,
            })
        return faces


class Platform(CubeObject):
    """Solid platform that the player can stand on."""
    def __init__(self, position: np.ndarray, size: np.ndarray, color: Tuple[int, int, int]) -> None:
        super().__init__(position, size, color)


class Hazard(CubeObject):
    """Dangerous object that kills the player on contact."""
    def __init__(self, position: np.ndarray, size: np.ndarray, color: Tuple[int, int, int]) -> None:
        super().__init__(position, size, color)


class Coin(CubeObject):
    """Collectable object increasing the player's score when picked up."""
    def __init__(self, position: np.ndarray, size: np.ndarray, color: Tuple[int, int, int], value: int = 10) -> None:
        super().__init__(position, size, color)
        self.value = value


class ExitPortal(CubeObject):
    """Goal object that triggers level completion when reached."""
    def __init__(self, position: np.ndarray, size: np.ndarray, color: Tuple[int, int, int]) -> None:
        super().__init__(position, size, color)