"""Small flat-shaded meshes, rendered in batches of transformed instances."""

from array import array
from functools import lru_cache
from math import cos, pi, sin, sqrt

from engine.camera import Point

IDENTITY = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
Basis = tuple[Point, Point, Point]


@lru_cache(maxsize=512)
def rgb(value: int) -> Point:
    return (value >> 16) / 255, ((value >> 8) & 255) / 255, (value & 255) / 255


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(v):
    length = max(1e-12, sqrt(sum(t * t for t in v)))
    return v[0] / length, v[1] / length, v[2] / length


def basis(yaw=0.0, pitch=0.0, roll=0.0) -> Basis:
    """Local right, up, back. Positive yaw looks to the right."""
    c, s = cos(yaw), sin(yaw)
    h, v = cos(pitch), sin(pitch)
    a, b = cos(roll), sin(roll)
    return (
        (c * a - s * v * b, h * b, s * a + c * v * b),
        (-c * b - s * v * a, h * a, -s * b + c * v * a),
        (-s * h, -v, c * h),
    )


def face(data, vertices, shade=1.0):
    a, b, c = vertices[:3]
    ab = tuple(y - x for x, y in zip(a, b, strict=True))
    ac = tuple(y - x for x, y in zip(a, c, strict=True))
    n = unit(cross(ab, ac))
    for i in range(1, len(vertices) - 1):
        for v in (a, vertices[i], vertices[i + 1]):
            data.extend((*v, *n, shade))


def prism(points, top=1.0, bottom=1.0):
    data = []
    high = [(x * top, 0.5, z * top) for x, z in points]
    low = [(x * bottom, -0.5, z * bottom) for x, z in points]
    if top:
        face(data, high[::-1])
    if bottom:
        face(data, low)
    for i in range(len(points)):
        j = (i + 1) % len(points)
        if top and bottom:
            face(data, (low[i], high[i], high[j], low[j]))
        elif bottom:
            face(data, (low[i], high[i], low[j]))
        else:
            face(data, (low[i], high[i], high[j]))
    return data


def circle(n):
    return [(0.5 * cos(2 * pi * i / n), 0.5 * sin(2 * pi * i / n)) for i in range(n)]


def ring(n, inner):
    data = []
    points = circle(n)
    for i, (x, z) in enumerate(points):
        x1, z1 = points[(i + 1) % n]
        for (r, y), (r1, y1) in zip(
            ((1, -0.5), (1, 0.5), (inner, 0.5), (inner, -0.5)),
            ((1, 0.5), (inner, 0.5), (inner, -0.5), (1, -0.5)),
            strict=True,
        ):
            face(
                data,
                ((x * r, y, z * r), (x * r1, y1, z * r1), (x1 * r1, y1, z1 * r1), (x1 * r, y, z1 * r)),
            )
    return data


def crystal(n):
    data = []
    for i, (x, z) in enumerate(circle(n)):
        x1, z1 = circle(n)[(i + 1) % n]
        a, b = (x, 0.065, z), (x1, 0.065, z1)
        face(data, (a, (0, 0.5, 0), b), 1.12 if i % 2 else 1.03)
        face(data, (a, b, (0, -0.5, 0)), 0.92 if i % 2 else 0.83)
    return data


def bevel(c):
    return [(-c, -0.5), (c, -0.5), (0.5, -c), (0.5, c), (c, 0.5), (-c, 0.5), (-0.5, c), (-0.5, -c)]


def meshes():
    return {
        "box": prism([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]),
        "deck": prism(bevel(0.445)),
        "case": prism(bevel(0.355)),
        "column": prism(circle(9)),
        "cylinder": prism(circle(16)),
        "cone": prism(circle(7), 0),
        "spike": prism(circle(4), 0),
        "isle": prism(circle(9), 1, 0.68),
        "rock": prism(circle(7), 1, 0.25),
        "mountain": prism(circle(7), 0.18, 1),
        "crystal": crystal(5),
        "gem": crystal(4),
        "ring": ring(44, 0.82),
        "rim": ring(56, 0.955),
    }


class Batch:
    def __init__(self):
        self.items: dict[str, list] = {}

    def add(self, mesh: str, pos: Point, size: Point, color: int, light=0.0, axes: Basis = IDENTITY):
        (a, b, c), (d, e, f), (g, h, i) = axes
        x, y, z = size
        r, green, blue = rgb(color)
        group = self.items.get(mesh)
        if group is None:
            group = self.items[mesh] = []
        group.extend(
            (a * x, b * x, c * x, r, d * y, e * y, f * y, green, g * z, h * z, i * z, blue, *pos, light)
        )

    def bar(self, a: Point, b: Point, width: float, color: int, light=0.0, mesh="box"):
        """Align the mesh's local Y axis with a line segment."""
        u = tuple(v - t for t, v in zip(a, b, strict=True))
        length = sqrt(sum(t * t for t in u))
        if length < 0.00001:
            return
        up = unit(u)
        right = unit(cross(up, (0, 0, 1) if abs(up[2]) < 0.93 else (1, 0, 0)))
        center = tuple((v + t) * 0.5 for t, v in zip(a, b, strict=True))
        self.add(mesh, center, (width, length, width), color, light, (right, up, cross(right, up)))

    def pack(self) -> dict[str, bytes]:
        return {name: array("f", group).tobytes() for name, group in self.items.items()}
