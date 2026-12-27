"""Which jumps are possible: the geometry behind level generation."""
import math
from collections import deque

from game.platforms import BouncePad, FanPlatform, zone
from game.player import AIR_JUMP, GRAVITY, JUMP, SPEED, Player, reach

SAFETY = 0.82            # no jump needs more than this share of the player's real range
MAX_WAIT = 6.0           # longest wait for a moving platform, in seconds
MAX_DROP = 14.0          # jumps that land further down than this are not counted on
MAX_RISE = 2.35          # highest step for a plain double jump (the limit is about 3.3)
AIR_TIME = 0.7           # moving platforms are judged by where they will be after this long
CLEARANCE = 0.65         # sideways room a jump needs: half the player plus some slack
AIR_APEX = AIR_JUMP ** 2 / (2 * GRAVITY)
JUMP_PEAK = JUMP ** 2 / (2 * GRAVITY) + AIR_APEX


def gap(a, b):
    """Horizontal distance between two zones."""
    return math.hypot(max(a[0] - b[1], b[0] - a[1], 0), max(a[2] - b[3], b[2] - a[3], 0))


def low_top(p):
    return p.rest.y - abs(p.amplitude.y) + p.size.y / 2


def high_top(p):
    return p.rest.y + abs(p.amplitude.y) + p.size.y / 2


def rise(a, b):
    """Height difference from a to b at the best moment to jump."""
    if low_top(b) > high_top(a):
        return low_top(b) - high_top(a)
    return min(0.0, high_top(b) - low_top(a))


def launch_reach(dy, speed):
    """Like player.reach, for a launch at another speed followed by an air jump at the top."""
    disc = AIR_JUMP ** 2 + 2 * GRAVITY * (speed ** 2 / (2 * GRAVITY) - dy)
    return SPEED * (speed + AIR_JUMP + math.sqrt(disc)) / GRAVITY if disc > 0 else 0.0


def _closest(z, x, zz):
    return max(z[0], min(z[1], x)), max(z[2], min(z[3], zz))


def flight(a, b):
    """The jump from a to b as (x0, z0, x1, z1, lowest, highest point), or None if out of range."""
    up = rise(a, b)
    if up < -MAX_DROP:
        return None
    za, zb = a.zone, b.zone
    if a.kind == "fan":
        # Ride the updraft to its top, then leave it sideways with an air jump.
        above = up - a.lift
        to = _closest(zb, a.rest.x, a.rest.z)
        distance = math.hypot(to[0] - a.rest.x, to[1] - a.rest.z)
        if -MAX_DROP < above < AIR_APEX * SAFETY and FanPlatform.RADIUS + .6 < distance <= SAFETY * launch_reach(above, 0):
            hover = a.top + a.lift
            return a.rest.x, a.rest.z, *to, min(low_top(b), hover) - .3, hover + AIR_APEX + Player.HEIGHT + .3
        return None
    if a.kind == "bounce":
        limit, peak = launch_reach(up, BouncePad.SPEED), BouncePad.SPEED ** 2 / (2 * GRAVITY)
    else:
        limit, peak = reach(up) if up <= MAX_RISE else 0.0, JUMP_PEAK
    distance = gap(za, zb)
    if not .8 <= distance <= limit * SAFETY:
        return None
    start = _closest(za, b.rest.x, b.rest.z)
    end = _closest(zb, *start)
    return *start, *end, min(low_top(a), low_top(b)) - .3, high_top(a) + peak + Player.HEIGHT + .2


def blocks(z, f):
    """Is zone z in the way of flight f?"""
    if z[4] >= f[5] or z[5] <= f[4]:
        return False
    t0, t1 = 0.0, 1.0
    for start, end, low, high in ((f[0], f[2], z[0], z[1]), (f[1], f[3], z[2], z[3])):
        low, high, d = low - CLEARANCE, high + CLEARANCE, end - start
        if abs(d) < 1e-9:
            if not low < start < high:
                return False
            continue
        ta, tb = sorted(((low - start) / d, (high - start) / d))
        t0, t1 = max(t0, ta), min(t1, tb)
        if t0 >= t1:
            return False
    return True


def good_moment(a, b, later=0.0):
    """Is a jump from a to b comfortable now (or `later`), given how they move?"""
    pa = a.at(a.time + later) if a.kind == "moving" else a.rest
    pb = b.at(b.time + later + AIR_TIME) if b.kind == "moving" else b.rest
    distance = math.hypot(max(abs(pa.x - pb.x) - (a.size.x + b.size.x) / 2, 0),
                          max(abs(pa.z - pb.z) - (a.size.z + b.size.z) / 2, 0))
    up = pb.y + b.size.y / 2 - pa.y - a.size.y / 2
    if a.kind == "fan":
        return distance + a.size.x / 2 <= launch_reach(up - a.lift, 0) * .8
    if a.kind == "bounce":
        return distance <= launch_reach(up, BouncePad.SPEED) * .7
    return up <= 1.9 and distance <= reach(up) * .7


def longest_wait(a, b):
    """Seconds one may have to wait for a comfortable jump when a or b moves."""
    step, waited, worst = .1, 0.0, 0.0
    for i in range(250):
        waited = 0.0 if good_moment(a, b, i * step) else waited + step
        worst = max(worst, waited)
    return worst


def comfortable(a, b):
    """No long wait for moving platforms."""
    return "moving" not in (a.kind, b.kind) or longest_wait(a, b) <= MAX_WAIT


def build_edges(level):
    """Every possible jump in the level: {platform: [platforms it leads to]}."""
    obstacles = [(p, p.zone) for p in level.platforms + level.perches]
    barriers = [(b.platform, zone(b)) for b in level.barriers]
    edges = {}
    for a in level.platforms:
        edges[a] = []
        for b in level.platforms:
            if a is b or gap(a.zone, b.zone) > 18:
                continue
            f = flight(a, b)
            if (f and not any(p is not a and p is not b and blocks(z, f) for p, z in obstacles)
                    and not any(p is not a and p is not b and blocks(z, f) for p, z in barriers)
                    and comfortable(a, b)):
                edges[a].append(b)
    return edges


def distances(edges, start, banned=None):
    """Jumps needed from `start` to every platform that can be reached."""
    found, queue = {start: 0}, deque([start])
    while queue:
        a = queue.popleft()
        for b in edges[a]:
            if b not in found and b is not banned:
                found[b] = found[a] + 1
                queue.append(b)
    return found


def reverse(edges):
    back = {p: [] for p in edges}
    for a, targets in edges.items():
        for b in targets:
            back[b].append(a)
    return back
