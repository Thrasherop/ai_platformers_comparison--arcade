"""
renderer.py - Implements a simple 3D renderer using tkinter's Canvas.

The renderer projects 3D faces from world space onto the 2D canvas using a
perspective projection. Faces are sorted back‑to‑front (painter's
algorithm) based on their average distance from the camera. Flat shading is
applied to each face based on the angle between the face normal and a fixed
light direction. Colours are supplied by the caller and modulated by the
shading intensity.

The renderer does not maintain its own list of world objects – instead
GameState collects the visible faces each frame and passes them to the
renderer to be drawn.

Usage:
    renderer = Renderer(canvas, width, height, fov_deg)
    renderer.set_camera(camera)
    renderer.clear()
    renderer.draw_faces(faces)

Each face is a dict with keys:
    'verts': np.ndarray of shape (4, 3) in world space
    'color': tuple of (r, g, b) in [0, 255]

The renderer will handle transforming to camera space, projecting to 2D and
drawing. If a face is facing away from the camera or behind the near plane
it will be culled.
"""

from __future__ import annotations

import numpy as np
from typing import List, Dict, Tuple, Any

from engine.camera import Camera


class Renderer:
    """A simple 3D renderer that draws onto a tkinter Canvas."""

    def __init__(self, canvas: Any, width: int, height: int, fov_deg: float) -> None:
        self.canvas = canvas
        self.width = width
        self.height = height
        # Convert FOV to radians and compute projection scale
        self.fov = np.deg2rad(fov_deg)
        self.scale = (width / 2.0) / np.tan(self.fov / 2.0)
        # Light direction (world space). Use a normalized vector pointing down and toward the camera
        self.light_dir = self._normalize(np.array([0.3, -1.0, 0.5]))
        # The camera to use for rendering
        self.camera: Camera | None = None

    def set_camera(self, camera: Camera) -> None:
        """Assign the camera used for rendering."""
        self.camera = camera

    @staticmethod
    def _normalize(v: np.ndarray) -> np.ndarray:
        norm = np.linalg.norm(v)
        if norm == 0:
            return v
        return v / norm

    @staticmethod
    def _apply_shading(color: Tuple[int, int, int], intensity: float) -> str:
        """
        Compute a shaded hex colour string from a base colour and intensity.

        Args:
            color: A tuple (r, g, b) each in [0, 255].
            intensity: A float in [0, 1] representing the shading factor.

        Returns:
            A string like '#RRGGBB' suitable for tkinter fill parameter.
        """
        r, g, b = color
        r = int(max(0, min(255, r * intensity)))
        g = int(max(0, min(255, g * intensity)))
        b = int(max(0, min(255, b * intensity)))
        return f"#{r:02x}{g:02x}{b:02x}"

    def clear(self) -> None:
        """Clear the canvas before drawing the next frame."""
        self.canvas.delete("scene")

    def draw_faces(self, faces: List[Dict]) -> None:
        """
        Draw a list of faces onto the canvas.

        Each face dictionary must have keys:
            'verts': np.ndarray with shape (4, 3)
            'color': (r, g, b)

        Faces will be projected, culled if back facing or behind the near plane,
        sorted by depth and finally drawn as polygons on the canvas. Faces are
        tagged with the 'scene' tag so they can be cleared efficiently on the
        next frame.
        """
        if self.camera is None:
            return
        # List to accumulate projected faces: tuple(screen_pts, colour_hex, depth)
        projected: List[Tuple[List[float], str, float]] = []
        cam = self.camera

        for face in faces:
            verts_world = face['verts']
            color = face['color']
            # Convert to camera space
            verts_cam = cam.world_to_camera(verts_world)
            # Compute face normal in camera space using first three vertices
            v0, v1, v2 = verts_cam[0], verts_cam[1], verts_cam[2]
            normal = np.cross(v1 - v0, v2 - v0)
            # If normal is zero (degenerate face) skip
            if np.linalg.norm(normal) < 1e-5:
                continue
            normal = self._normalize(normal)
            # Back face culling: check if face is pointing away from camera (normal.z >= 0 in camera space)
            # In camera space, camera looks down +Z axis (z increases forward). Faces with normals having positive
            # z component are facing the camera; negative z means back facing.
            if normal[2] >= 0:
                continue
            # Cull if all vertices are behind near plane (z <= 0)
            if np.all(verts_cam[:, 2] <= 0.1):
                continue
            # Project vertices to 2D screen space
            screen_pts: List[Tuple[float, float]] = []
            skip_face = False
            for v in verts_cam:
                z = v[2]
                # Only project if in front of near plane
                if z <= 0.1:
                    skip_face = True
                    break
                x_proj = (v[0] / z) * self.scale
                y_proj = (v[1] / z) * self.scale
                screen_x = self.width * 0.5 + x_proj
                screen_y = self.height * 0.5 - y_proj  # y axis inverted
                screen_pts.append((screen_x, screen_y))
            if skip_face:
                continue
            # Compute shading based on normal and light direction
            # Transform light into camera space? Since normal is in camera space and light is in world
            # we transform light by camera rotation only (no translation). We'll approximate by converting
            # light dir into camera space each call.
            light_world = self.light_dir
            # Build rotation matrix from camera yaw/pitch (ignore position). Reverse yaw/pitch to obtain world->camera rotation
            cy = np.cos(-cam.yaw)
            sy = np.sin(-cam.yaw)
            cp = np.cos(-cam.pitch)
            sp = np.sin(-cam.pitch)
            # Rotate light direction around Y then X
            lx = light_world[0] * cy + light_world[2] * sy
            lz = -light_world[0] * sy + light_world[2] * cy
            ly = light_world[1]
            ly2 = ly * cp - lz * sp
            lz2 = ly * sp + lz * cp
            light_cam = self._normalize(np.array([lx, ly2, lz2]))
            intensity = -np.dot(normal, light_cam)
            # Clamp intensity to a low ambient value
            intensity = max(0.2, min(1.0, intensity))
            colour_hex = self._apply_shading(color, intensity)
            # Depth as average z of face in camera space
            depth = np.mean(verts_cam[:, 2])
            projected.append((screen_pts, colour_hex, depth))

        # Sort by depth descending (furthest first) and draw
        projected.sort(key=lambda item: item[2], reverse=True)
        for pts, colour_hex, _ in projected:
            # Flatten coordinates list for create_polygon
            flat = [coord for pt in pts for coord in pt]
            self.canvas.create_polygon(flat, fill=colour_hex, outline=colour_hex, tags="scene")