import unittest

from .home_detours import SignalDetours, open_detour
from .home_paths import SignalReview
from .test_home_detours import add, fixture, original


class GateReview(unittest.TestCase):
    def test_gate_cannot_serve_as_shorter_detour(self):
        n = fixture()
        add(n, [2, 5])
        n.port[5].append((95, 3))
        n.barrier[2] = "gate"
        with self.assertRaises(SignalReview):
            SignalDetours(n).pair(*original(n))
        add(n, [6, 1])
        n.port[6].append((96, 3))
        self.assertEqual(SignalDetours(n).pair(*original(n))[:2], ((-1, -5), (5, 1)))

    def test_open_approach_wholly_outside_gate(self):
        n = fixture()
        n.blocks[1].gate = n.blocks[1].gated = True
        n.barrier[1] = "gate"
        self.assertFalse(open_detour(n, (1, 2)))
        n.access_checked = True
        self.assertTrue(open_detour(n, (1, 2)))
        self.assertTrue(open_detour(n, (-2, -1)))
        n.restricted.add(1)
        self.assertFalse(open_detour(n, (1, 2)))

    def test_bare_gate_and_private_block_stay_held(self):
        n = fixture()
        n.blocks[1].gated = True
        self.assertFalse(open_detour(n, (1, 2)))
        n.blocks[1].gated = False
        n.blocks[1].nodes = (1, 9, 2)
        n.barrier[9] = "gate"
        self.assertFalse(open_detour(n, (1, 2)))
