"""Optional offline fallback for a local pair stopped by signal review."""

from .home_graph import chain
from .home_paths import (
    HOME,
    SignalReview,
    Unresolved,
    approach,
    geometry,
    port_buffer,
    signal_control,
    timeline,
    trim,
)


def open_detour(net, path):
    for k in path:
        b = net.blocks[abs(k)]
        if b.way in net.restricted:
            return False
        if b.gated and not (net.access_checked and b.gate):
            return False
        if any(n in net.barrier for n in b.nodes[1:-1]):
            return False
    return not any(net.end(k) in net.barrier for k in path[:-1])


class SignalDetours:
    def __init__(self, net):
        self.net = net
        self.links = None

    def search(self):
        net = self.net
        heads = {n for n, t in net.tags.items() if signal_control(t)}
        interior = {
            i for i, b in enumerate(net.blocks) if i and any(n in heads for n in b.nodes[1:-1])
        }

        def search_side(inbound):
            def extend(k, via, terminal):
                if via in heads:
                    return False
                if abs(k) not in interior:
                    return True
                # A crossing inside a block precludes through use. The
                # ordinary port cut may already exclude it on a terminal.
                if not terminal:
                    return False
                d = port_buffer(net.blocks[abs(k)], False)
                line = trim(approach(net, k), d if inbound else 0.0, 0.0 if inbound else d)
                return all(row[-1] not in heads for row in line[:-1])

            return net.paths(inbound, extend)[1]

        self.links = search_side(False), search_side(True)

    def options(self, k, outward, station):
        # Each sign must exist in the corresponding directed search.
        # Reversing the approach, including on a two-way through trip,
        # requires the complementary fraction of the same home block.
        links = self.links[0 if outward else 1]
        for signed in (k, -k):
            if signed not in links:
                continue
            path = chain(links, signed)
            if not outward:
                path = path[::-1]
            if not open_detour(self.net, path):
                continue
            # The ordinary endpoint cuts remove the two outermost nodes.
            # A repeated interior junction would force a circulation loop.
            if len({self.net.end(x) for x in path[:-1]}) != len(path) - 1:
                continue
            if len(set(map(abs, path))) != len(path):
                continue
            home = station if (signed == k) == outward else 1 - station
            try:
                points = timeline(geometry(self.net, path, outward, home))
            except Unresolved:
                continue
            yield path, points

    def candidates(self, a, b, station):
        if self.links is None:
            self.search()
        arrivals = list(self.options(a[0], False, station))
        for p, out in self.options(a[0], True, station):
            for q, ret in arrivals:
                if (p, q) != (a, b):
                    yield p, q, out, ret

    def pair(self, a, b, check=None):
        """Only a rejected signal may request an alternate. Keep pack guards."""
        station = 0.5 if a[0] == b[-1] else HOME
        try:
            out = timeline(geometry(self.net, a, True, station))
            ret = timeline(geometry(self.net, b, False, station))
            choices = [(a, b, out, ret)]
        except SignalReview:
            choices = sorted(
                self.candidates(a, b, station),
                key=lambda t: (t[2][-1][2] + t[3][-1][2], t[0], t[1]),
            )
            if not choices:
                raise
        for i, pair in enumerate(choices):
            if check:
                try:
                    check(pair[2])
                    check(pair[3])
                except Unresolved:
                    if i + 1 == len(choices):
                        raise
                    continue
            return pair
