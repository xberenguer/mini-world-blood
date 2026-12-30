"""Offline numeric fixtures. No map, pack or timetable required."""

import unittest
from unittest.mock import patch

from .home_detours import SignalDetours
from .home_graph import Block, Network
from .home_paths import SignalReview, Unresolved, geometry, sample, timeline


def add(n, nodes, dirs=3, private=False):
    length = sum(abs(n.xy[u] - n.xy[v]) for u, v in zip(nodes, nodes[1:]))
    i = len(n.blocks)
    n.add(
        Block(
            i,
            0,
            tuple(nodes),
            dirs,
            1.5 if dirs == 3 else 0.0,
            (8.0, 8.0),
            length,
            True,
            private,
            False,
            "",
            67,
        )
    )
    return i


def fixture(*, arrow=3):
    n = Network()
    n.xy = {
        i: 5000 + complex(z)
        for i, z in enumerate(
            (0, 0, 100, 120, 140, 100 + 110j, -130, 100 + 80j, 100 + 107j, 45, 130)
        )
    }
    add(n, [1, 2], arrow)
    add(n, [2, 3])
    add(n, [3, 4])
    n.port[4].append((94, 3))
    n.tags[3] = {"highway": "traffic_signals"}
    return n


def original(n):
    return next((a, b) for i, a, b in n.tours() if i == 1)


class Detours(unittest.TestCase):
    def test_preserve_existing_two_way_midpoint(self):
        n = fixture()
        n.port[1].append((91, 1))
        n.port[4] = [(94, 2)]
        add(n, [2, 5])
        n.port[5].append((95, 2))
        a, b = original(n)
        self.assertEqual((a[0], b[-1]), (1, 1))
        p, q, out, ret = SignalDetours(n).pair(a, b)
        self.assertEqual((p, q), ((1, 4), (1,)))
        self.assertEqual(out[0][:2], sample(n.xy[1] + 50 - 1.5j))
        self.assertEqual(out[0][:2], ret[-1][:2])

    def test_alternate_port_and_cached_search(self):
        n = fixture()
        add(n, [2, 5])
        n.port[5].append((95, 3))
        a, b = original(n)
        self.assertEqual(a, (1, 2, 3))
        router = SignalDetours(n)
        with patch.object(n, "paths", wraps=n.paths) as paths:
            p, q, out, ret = router.pair(a, b)
            self.assertEqual((p, q), ((1, 4), (-4, -1)))
            self.assertEqual(out, timeline(geometry(n, p, True)))
            self.assertEqual(ret, timeline(geometry(n, q, False)))
            self.assertEqual((p, q, out, ret), router.pair(a, b))
            self.assertEqual(paths.call_count, 2)
        with self.assertRaises(SignalReview):
            geometry(n, a, True)

    def test_other_end_same_station(self):
        n = fixture()
        add(n, [6, 1])
        n.port[6].append((96, 3))
        p, q, out, ret = SignalDetours(n).pair(*original(n))
        self.assertEqual((p, q), ((-1, -4), (4, 1)))
        self.assertEqual(out[0][:2], sample(n.xy[1] + 17 + 1.5j))
        self.assertEqual(ret[-1][:2], sample(n.xy[1] + 17 - 1.5j))

    def test_distinct_directed_ports_on_two_way_home(self):
        n = fixture()
        add(n, [2, 5])
        add(n, [6, 1])
        n.port[5].append((95, 2))
        n.port[6].append((96, 1))
        p, q, out, ret = SignalDetours(n).pair(*original(n))
        self.assertEqual((p, q), ((1, 4), (5, 1)))
        self.assertEqual(out[0][:2], ret[-1][:2])
        self.assertEqual(ret[-1][:2], sample(n.xy[1] + 17 - 1.5j))

    def test_one_way_home_never_reversed(self):
        n = fixture(arrow=1)
        n.port[1].append((91, 1))
        add(n, [2, 5])
        n.port[5].append((95, 2))
        p, q, out, ret = SignalDetours(n).pair(*original(n))
        self.assertEqual((p, q), ((1, 4), (1,)))
        self.assertEqual(out[0][:2], ret[-1][:2])
        self.assertEqual(ret[-1][:2], sample(n.xy[1] + 50))

    def test_restrictions_fail_closed(self):
        for reason in ("no turn", "gate", "private", "mask", "one-way"):
            with self.subTest(reason=reason):
                n = fixture()
                add(n, [2, 5], 2 if reason == "one-way" else 3, private=reason == "private")
                n.port[5].append((95, 1 if reason == "mask" else 3))
                if reason == "no turn":
                    n.controls = ({(1, 2): {4}}, {}, set())
                if reason == "gate":
                    n.barrier[5] = "blocked"
                with self.assertRaisesRegex(SignalReview, "signal review"):
                    SignalDetours(n).pair(*original(n))

    def test_signal_inside_unsplit_block(self):
        for t in (
            {"crossing": "traffic_signals", "crossing:signals": "no"},
            {"highway": "crossing", "crossing:signals": "yes"},
        ):
            n = fixture()
            add(n, [2, 7, 5])
            n.port[5].append((95, 3))
            n.tags[7] = t
            with self.assertRaises(SignalReview):
                SignalDetours(n).pair(*original(n))

    def test_standard_port_buffer_only(self):
        n = fixture()
        add(n, [2, 8, 5])
        n.port[5].append((95, 3))
        n.tags[8] = {"crossing": "traffic_signals"}
        self.assertEqual(SignalDetours(n).pair(*original(n))[:2], ((1, 4), (-4, -1)))
        n.tags[3] = {"highway": "crossing", "crossing": "marked"}
        a, b = original(n)
        n.tags[4] = {"highway": "traffic_signals"}
        router = SignalDetours(n)
        self.assertEqual(
            router.pair(a, b),
            (a, b, timeline(geometry(n, a, True)), timeline(geometry(n, b, False))),
        )
        self.assertIsNone(router.links)

    def test_ordinary_trim_can_reach_near_side_of_crossing(self):
        n = fixture()
        add(n, [6, 1])
        n.port[6].append((96, 3))
        n.blocks[1].nodes = (1, 9, 2)
        n.tags[9] = {"highway": "crossing", "crossing:signals": "yes"}
        p, q, out, ret = SignalDetours(n).pair(*original(n))
        self.assertEqual((p, q), ((-1, -4), (4, 1)))
        self.assertEqual(out[0][:2], sample(n.xy[1] + 17 + 1.5j))

    def test_signal_is_never_a_stop_or_permission(self):
        n = fixture()
        n.tags[3].update({"traffic_signals:direction": "backward", "stop": "all"})
        n.barrier[3] = "gate"
        with self.assertRaises(SignalReview):
            SignalDetours(n).pair(*original(n))
        self.assertNotIn(3, n.port)

    def test_each_alternative_must_pass_pack_guard(self):
        n = fixture()
        add(n, [2, 5])
        add(n, [6, 1])
        n.port[5].append((95, 3))
        n.port[6].append((96, 3))
        a, b = original(n)
        router = SignalDetours(n)
        failed = router.pair(a, b)[2]

        def check(pts):
            if pts == failed:
                raise Unresolved("dedicated plate")

        _, _, out, _ = router.pair(a, b, check)
        self.assertNotEqual(out, failed)

        def hold(pts):
            raise Unresolved("dedicated plate")

        with self.assertRaisesRegex(Unresolved, "dedicated plate"):
            router.pair(a, b, hold)
        n.tags.clear()
        with self.assertRaisesRegex(Unresolved, "dedicated plate"):
            SignalDetours(n).pair(a, b, hold)

    def test_repeat_via_node_cannot_manufacture_a_turn(self):
        n = fixture()
        n.xy.update({11: n.xy[2] + 40j, 12: n.xy[2] + 40j + 40, 13: n.xy[2] + 40})
        add(n, [2, 11])
        add(n, [11, 12])
        add(n, [12, 13])
        add(n, [13, 2])
        add(n, [2, 5])
        # A path which visits the same junction on alternate approaches.
        router = SignalDetours(n)
        router.links = ({1: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 0}, {})
        self.assertEqual(list(router.options(1, True, 0.83)), [])

    def test_negative_one_way_keeps_original_order(self):
        n = fixture(arrow=2)
        n.blocks[1].nodes = (2, 1)
        n.incoming.clear()
        n.outgoing.clear()
        blocks = n.blocks[1:]
        n.blocks = [None]
        for block in blocks:
            n.add(block)
        n.port[1].append((91, 1))
        add(n, [2, 5])
        n.port[5].append((95, 2))
        p, q, out, ret = SignalDetours(n).pair(*original(n))
        self.assertEqual((p, q), ((-1, 4), (-1,)))
        self.assertEqual(out[0][:2], ret[-1][:2])

    def test_unrelated_hold_is_not_retried(self):
        n = fixture()
        n.tags[3] = {"highway": "mini_roundabout"}
        add(n, [2, 5])
        n.port[5].append((95, 3))
        router = SignalDetours(n)
        with self.assertRaisesRegex(Unresolved, "circulation review"):
            router.pair(*original(n))
        self.assertIsNone(router.links)
