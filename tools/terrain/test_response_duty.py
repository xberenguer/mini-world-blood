"""Offline invariants for the hourly public anchors and desktop duty audit."""

import unittest

if __package__:
    from . import response_duty as duty
else:
    import response_duty as duty


def sample():
    rows = []
    for role in (1, 2, 3):
        for i in range(12):
            active = 0 if role == 3 else 3500000
            rows.append(f"shift,1799136000000,{role},{i},72000000,{active}")
        rows.append(
            f"dense,1799136000000,{role},0,0,0,0,0,0,0,864000000,0,0,0,0,0,0,{active * 12}"
        )
    return rows


class DutyTest(unittest.TestCase):
    def test_weights(self):
        self.assertEqual(sum(duty.METRO), 680644)
        self.assertEqual(sum(duty.WARNING), 64229)
        self.assertAlmostEqual(
            sum(duty.targets(1)) / 12, 718714 * 0.10 * 331 / 31536000
        )
        self.assertAlmostEqual(
            sum(duty.targets(2)) / 12,
            (149819 * 331 + 129413 * 252) * (64229 / 85226) / 31536000,
        )
        self.assertGreater(duty.targets(1)[7], duty.targets(1)[2])
        with self.assertRaises(ValueError):
            duty.targets(3)

    def test_pairs(self):
        records = list(duty.rates(sample()))
        self.assertEqual(len(records), 24)
        for _, _, ppm, wall, active, target in records:
            self.assertEqual(wall, 10)
            self.assertAlmostEqual(active, 35 / 72)
            self.assertLessEqual(abs(ppm * wall / 1000000 - target), 0.0000051)

    def test_invalid_inputs(self):
        rows = sample()
        for broken in [
            rows[1:],
            rows + rows[:1],
            rows[:-1],
            [],
            [rows[0].replace("72000000", "17")] + rows[1:],
        ]:
            with self.assertRaises(ValueError):
                duty.entries(broken)
        rows[-2] = rows[-2][:-1] + "1"
        with self.assertRaises(ValueError):
            duty.entries(rows)
