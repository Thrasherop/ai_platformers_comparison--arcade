"""Unit-sized primitive meshes as interleaved position/normal triangles."""
import math

import numpy as np


def _flat(tris):
    out = []
    for a, b, c in tris:
        a, b, c = map(np.array, (a, b, c))
        n = np.cross(b - a, c - a).astype(float)
        length = np.linalg.norm(n)
        if length < 1e-9:
            continue
        n /= length
        if np.dot(n, (a + b + c) / 3) < 0:     # all meshes are convex around the origin
            b, c, n = c, b, -n
        for v in (a, b, c):
            out.extend((*v, *n))
    return np.array(out, "f4")


def cube():
    tris = []
    for axis in range(3):
        for s in (-0.5, 0.5):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            quad = []
            for du, dv in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
                p = [0.0, 0.0, 0.0]
                p[axis], p[u], p[v] = s, du, dv
                quad.append(p)
            tris += [(quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])]
    return _flat(tris)


def _ring(n, r, y):
    return [(r * math.cos(math.tau * i / n), y, r * math.sin(math.tau * i / n)) for i in range(n)]


def cone(n=8):
    ring, tris = _ring(n, 0.5, -0.5), []
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        tris += [(a, b, (0, .5, 0)), (a, b, (0, -.5, 0))]
    return _flat(tris)


def cylinder(n=14):
    lo, hi, tris = _ring(n, 0.5, -0.5), _ring(n, 0.5, 0.5), []
    for i in range(n):
        j = (i + 1) % n
        tris += [(lo[i], lo[j], hi[j]), (lo[i], hi[j], hi[i]),
                 (hi[i], hi[j], (0, .5, 0)), (lo[i], lo[j], (0, -.5, 0))]
    return _flat(tris)


def gem():
    ring, tris = _ring(4, 0.5, 0), []
    for i in range(4):
        a, b = ring[i], ring[(i + 1) % 4]
        tris += [(a, b, (0, .5, 0)), (a, b, (0, -.5, 0))]
    return _flat(tris)


def sphere(rows=8, cols=12):
    def p(r, c):
        t, f = math.pi * r / rows, math.tau * c / cols
        return (.5 * math.sin(t) * math.cos(f), .5 * math.cos(t), .5 * math.sin(t) * math.sin(f))
    out = []
    for r in range(rows):
        for c in range(cols):
            quad = p(r, c), p(r + 1, c), p(r + 1, c + 1), p(r, c + 1)
            for tri in ((0, 1, 2), (0, 2, 3)):
                for k in tri:
                    out.extend((*quad[k], *(2 * x for x in quad[k])))
    return np.array(out, "f4")


MESHES = {"cube": cube, "cone": cone, "cylinder": cylinder, "gem": gem, "sphere": sphere}
