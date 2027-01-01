"""Offline checks for the public aggregate tables in SERVICE-COUNTS.md."""
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from datetime import date
from unittest.mock import patch

import service_counts as service


class ServiceCounts(unittest.TestCase):
    def setUp(self):
        self.data = service.report()

    def test_freeway_mix(self):
        fsp = self.data['fsp']
        self.assertEqual((fsp['start'], fsp['end']), ('2023-01-01', '2023-12-31'))
        self.assertEqual(fsp['count'], 40931)
        self.assertAlmostEqual(fsp['per_day'], 40931 / 365)
        self.assertEqual(len(fsp['rows']), 7)
        self.assertEqual(fsp['rows']['disabled_vehicle']['count'], 19810)
        self.assertAlmostEqual(fsp['rows']['crash']['share'], 4055 / 40931)
        self.assertAlmostEqual(fsp['rows']['scene_safety']['per_day'], 8103 / 365)

    def test_fire_period_and_groups(self):
        fire = self.data['fire']
        for key, size, total in (('stations', 33, 149819), ('engines', 32, 57314),
                                 ('rescues', 30, 68853)):
            table = fire[key]
            self.assertEqual((table['start'], table['end']), ('2025-01-01', '2025-12-31'))
            self.assertEqual(len(table['rows']), size)
            self.assertEqual(table['count'], total)
            self.assertAlmostEqual(table['per_day'], total / 365)
        stations = fire['stations']['rows']
        engines = fire['engines']['rows']
        rescues = fire['rescues']['rows']
        self.assertEqual(stations['11']['count'], engines['E11']['count'] + rescues['R11']['count'])
        self.assertAlmostEqual(rescues['R11']['share'], 2768 / 68853)
        self.assertAlmostEqual(engines['E13']['share'], 1653 / 57314)
        self.assertEqual(stations['17']['count'], engines['E17']['count'] + 3025 + 2691 + 846)
        self.assertAlmostEqual(stations['18']['share'], 11056 / 149819)
        self.assertTrue(all(k.startswith('R') for k in rescues))
        self.assertTrue(all(k.startswith('E') for k in engines))

    def test_fire_reassignments_stay_combined(self):
        fire = self.data['fire']
        self.assertEqual(fire['station_openings']['39'], '2025-08-11')
        self.assertAlmostEqual(fire['stations']['rows']['39']['per_day'], 1200 / 365)
        combined = {'E30/E39': 1970, 'R215/R39': 1668, 'R66/R30': 1699}
        self.assertCountEqual(fire['combined_units'], combined)
        units = {**fire['engines']['rows'], **fire['rescues']['rows']}
        for key, count in combined.items():
            self.assertEqual(units[key]['count'], count)
            for member in key.split('/'):
                self.assertNotIn(member, units)

    def test_budget_calendar(self):
        areas = self.data['police']['jurisdictions']
        totals = {'city': 276076, 'county': 442638, 'airport': 9412, 'resident': 13755}
        self.assertEqual(set(areas), set(totals))
        for name, annual in totals.items():
            area = areas[name]
            months = area['months']
            self.assertEqual(set(months), {f'2025-{m:02d}' for m in range(1, 13)})
            self.assertEqual(area['count'], annual)
            self.assertEqual(sum(m['days'] for m in months.values()), 365)
            self.assertEqual(sum(m['count'] for m in months.values()), annual)
            self.assertAlmostEqual(sum(m['share'] for m in months.values()), 1)
            self.assertAlmostEqual(area['per_day'], annual / 365)
        self.assertAlmostEqual(areas['city']['months']['2025-02']['per_day'], 19917 / 28)
        self.assertAlmostEqual(areas['airport']['months']['2025-04']['per_day'], 753 / 30)
        self.assertAlmostEqual(areas['resident']['months']['2025-12']['share'], 1254 / 13755)
        self.assertAlmostEqual(areas['county']['months']['2025-01']['per_day'], 34829 / 31)

    def test_area_commands_are_partial(self):
        commands = self.data['police']['commands_ytd']
        self.assertEqual((commands['start'], commands['end']), ('2026-01-01', '2026-12-27'))
        self.assertEqual(commands['days'], 361)
        self.assertEqual(commands['count'], 761407)
        self.assertEqual(len(commands['rows']), 10)
        self.assertEqual(sum(r['count'] for r in commands['rows'].values()), 711125)
        self.assertEqual(commands['unallocated_difference']['count'], 50282)
        self.assertAlmostEqual(commands['rows']['Downtown']['per_day'], 76791 / 361)
        self.assertAlmostEqual(commands['rows']['Enterprise']['share'], 64728 / 761407)
        self.assertNotIn('months', commands['rows']['Enterprise'])

    def test_shares_reconcile(self):
        fire = self.data['fire']
        for table in (self.data['fsp'], fire['stations'], fire['rescues'], fire['engines'],
                      self.data['police']['commands_ytd']):
            rows = list(table['rows'].values())
            if 'unallocated_difference' in table:
                rows.append(table['unallocated_difference'])
            self.assertAlmostEqual(sum(r['share'] for r in rows), 1)
            self.assertAlmostEqual(sum(r['per_day'] for r in rows), table['per_day'])

    def test_inconsistent_inputs_rejected(self):
        for rows in (service.MONTHLY[:-1], ((0, 0, 0),) + service.MONTHLY[1:],
                     ((21360, 34829, 829, 752),) + service.MONTHLY[1:]):
            with patch.object(service, 'MONTHLY', rows), self.assertRaises(ValueError):
                service.report()
        with patch.dict(service.STATIONS, {'11': 4492}), self.assertRaises(ValueError):
            service.report()
        with self.assertRaises(ValueError):
            service.distribution({'a': -1, 'b': 4}, 3, date(2025, 12, 31))

    def test_cli(self):
        for key in (None, 'fire', 'police', 'fsp'):
            args = ['service_counts.py'] + (['--only', key] if key else [])
            output = io.StringIO()
            with patch.object(sys, 'argv', args), redirect_stdout(output):
                service.main()
            self.assertEqual(json.loads(output.getvalue()), self.data[key] if key else self.data)


if __name__ == '__main__':
    unittest.main()
