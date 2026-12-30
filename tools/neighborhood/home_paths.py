"""Local-lane geometry for residential tours in nominal east/north metres.

The engine schedules each car. This offline step compiles turn geometry and
time-of-travel bounds only. There are no drivers or calendar times in the
map. A matched terminal is an ownership boundary, not a turn permission.
"""

from dataclasses import dataclass
from math import ceil, sqrt

from ..outer_curves import project


class Unresolved(ValueError):
    """The owner's evidence doesn't support a continuous local path."""


class SignalReview(Unresolved):
    """The route contains a signal without verified local timing."""


def unit(d):
    if abs(d) < 0.01:
        raise Unresolved("coincident")
    return d / abs(d)


def sample(z):
    x, y = project(z)
    return round(x * 64), round(y * 64)


def trim(line, leave, approach):
    """Trim a chain at each end without relocating any interior junction."""
    for skip in leave, approach:
        while skip > 0.000001:
            if not line:
                raise Unresolved("short")
            a, b, *rest = line[0]
            length = abs(b - a)
            if skip >= length - 0.02:
                del line[0]
                skip -= length
            else:
                line[0] = (a + skip * (b - a) / length, b, *rest)
                break
        line[:] = [(b, a, *rest) for a, b, *rest in reversed(line)]
    if not line:
        raise Unresolved("short")
    return line


def approach(net, k):
    b = net.blocks[abs(k)]
    nodes = b.nodes
    if k < 0:
        nodes = nodes[::-1]
    return [
        (net.xy[a], net.xy[c], b.offset, b.speed[int(k < 0)], a, c) for a, c in zip(nodes, nodes[1:])
    ]


def signal_control(tags):
    return (
        tags.get("highway") == "traffic_signals"
        or tags.get("crossing") == "traffic_signals"
        or tags.get("crossing:signals") == "yes"
    )


def stop_kind(net, node):
    tags = net.tags.get(node, {})
    if signal_control(tags):
        raise SignalReview("signal review")
    if net.barrier.get(node) == "gate":
        return 4500
    if tags.get("highway") == "stop" or tags.get("stop") == "all":
        return 1500
    if tags.get("highway") == "mini_roundabout":
        raise Unresolved("circulation review")
    return 0


@dataclass(slots=True)
class Point:
    p: complex
    speed: float
    dwell: int = 0
    cruise: float = 0.0


def port_buffer(far, single):
    return min(7.0, far.length * (0.24 if single else 0.46))


HOME = 0.83


def geometry(net, path, outward, home=HOME):
    """Right-hand travel, with a common home station for both directions.
    Two-way houses can reach a cul-de-sac without an unsupported U-turn.
    For one-way streets split the station in the original direction.
    """
    road = net.blocks[abs(path[0 if outward else -1])]
    line = [row for k in path for row in approach(net, k)]
    first_drop = (1 - home) * road.length if road.dirs == 3 else (0.5 * road.length)
    far = net.blocks[abs(path[-1 if outward else 0])]
    buffer = port_buffer(far, len(path) == 1)
    start, end = (first_drop, buffer) if outward else (buffer, first_drop)
    line = trim(line, start, end)
    a, b, shift, limit, _, _ = line[0]
    result = [Point(a - 1j * unit(b - a) * shift, min(limit, 2.7 if outward else 5.0), 0, limit)]
    for prev, nxt in zip(line, line[1:]):
        a, b, off1, v1, _, node = prev
        c, d, off2, v2, node2, _ = nxt
        if node != node2 or abs(b - c) > 0.001:
            raise Unresolved("discontinuous")
        dwell = stop_kind(net, node)
        ctrl = net.tags.get(node, {}).get("highway", "")
        u, v = unit(b - a), unit(d - c)
        z = v / u
        dot = max(-1.0, min(1.0, z.real))
        if dot < -0.82:
            raise Unresolved("hairpin")
        speed = min(v1, v2)
        if ctrl in ("give_way", "crossing", "turning_circle", "turning_loop"):
            speed = min(speed, 4.0)
        if dot > 0.987 and abs(off1 - off2) < 0.05 and not dwell:
            result.append(Point(b - 1j * unit(u + v) * (off1 + off2) * 0.5, speed, 0, v2))
            continue
        # Intersect the two right-lane tangents. Limit the distance from
        # the actual corner on short curves and on offset changes.
        right = -0.5j * (u * off1 + v * off2)
        cross = right * (2 / (1 + dot))
        control = b + cross
        radius = 5.0 if z.imag < 0 else 8.0
        scale = sqrt((1 - dot) / (1 + dot))
        setback = min(radius * scale, 8.0)
        first = min(0.45 * abs(b - a), max(setback - (cross / u).real, 2.0 if not dwell else 4.7))
        second = min(0.45 * abs(d - c), max(setback + (cross / v).real, 2.0))
        enter = b - u * first - 1j * u * off1
        exit = b + v * second - 1j * v * off2
        if ((control - enter) / u).real < 0 or ((exit - control) / v).real < 0:
            control = (enter + exit) * 0.5
        if dot < 0.965:
            r = min(abs(enter - control), abs(exit - control)) / max(0.001, scale)
            speed = min(speed, max(1.75, sqrt(r * 2.4)))
        result.append(Point(enter, speed, dwell))
        steps = 5 if dot < 0.60 else 3 if dot < 0.96 else 2
        for j in range(1, steps):
            f = j / steps
            result.append(
                Point((1 - f) ** 2 * enter + 2 * f * (1 - f) * control + f * f * exit, speed)
            )
        result.append(Point(exit, speed, 0, v2))
    a, b, off, limit, _, _ = line[-1]
    result.append(Point(b - 1j * unit(b - a) * off, min(limit, 3.2 if outward else 2.0)))
    return result


# Bit 31 is the deceleration or stationary brake cue on the following chord.
BRAKE = 1 << 31


def timeline(line):
    """Meet speed ceilings and travel in order through a junction.
    Put samples on the cruise portion of long links, not only at the
    stopping points. Dwell has a positive time but no forward displacement.
    """
    fine = []
    for a, b in zip(line, line[1:]):
        fine.append(a)
        length = abs(b.p - a.p)
        if length > 0.65 and (length > 18 or a.dwell or b.dwell or (a.cruise and length > 7)):
            steps = min(3, max(2, ceil(length / 13)))
            for j in range(1, steps):
                p = (
                    a.p
                    + (b.p - a.p)
                    * (
                        j * min(16.0, length / steps)
                        if j == 1
                        else length - min(16.0, length / steps)
                    )
                    / length
                )
                fine.append(Point(p, a.cruise or max(a.speed, b.speed)))
    fine.append(line[-1])
    speed = [0.0 if p.dwell else p.speed for p in fine]
    distances = [abs(b.p - a.p) for a, b in zip(fine, fine[1:])]
    for i, d in enumerate(distances):
        speed[i + 1] = min(speed[i + 1], sqrt(speed[i] ** 2 + 3.4 * d))
    for i in range(len(distances) - 1, -1, -1):
        speed[i] = min(speed[i], sqrt(speed[i + 1] ** 2 + 5.0 * distances[i]))
    out = []
    ms = 0
    for i, point in enumerate(fine):
        xy = sample(point.p)
        if i:
            d = distances[i - 1]
            v = speed[i - 1] + speed[i]
            ms += max(1, ceil(2000 * d / v if v > 0.05 else 2000 * sqrt(d)))
            if xy == out[-1][:2]:
                if point.dwell:
                    # Consecutive approach samples may round to one Q64
                    # location on short links. Carry their dwell forward.
                    out[-1] = (*xy, out[-1][2] | BRAKE)
                    ms += point.dwell
                    out.append((*xy, ms))
                continue
        braking = i + 1 < len(speed) and speed[i] - speed[i + 1] > 0.55
        if point.dwell:
            out.append((*xy, ms | BRAKE))
            ms += point.dwell
        out.append((*xy, ms | (BRAKE if braking else 0)))
    if len(out) < 2 or out[0][:2] == out[-1][:2] and len(out) <= 3 or ms < 750:
        raise Unresolved("short")
    if ms > 1200000:
        raise Unresolved("long")
    return out
