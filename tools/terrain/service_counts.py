"""Offline Las Vegas service aggregates. See docs/SERVICE-COUNTS.md for scope."""
import argparse
import calendar
import json
from datetime import date

# NDOT 2024 Annual Report, figure 1. Only the Las Vegas bars, measured in 2023.
FSP_SOURCE = 'https://www.dot.nv.gov/home/showpublisheddocument/23875/638912969671070000#page=40'
FSP = {
    'abandoned_vehicle': 3918, 'crash': 4055, 'debris': 3001,
    'disabled_vehicle': 19810, 'left_on_arrival': 1895, 'other': 149,
    'scene_safety': 8103,
}

# CCFD 2025 Summary, urban responses, note 4. Keep slash rows indivisible.
FIRE_SOURCE = (
    'https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A'
    '8bd041f0-8d57-46cf-b43f-2d3f570b9845/original/as/One-Page-CC-Fire-Dept-2025-Summary---FINAL.pdf'
)
STATIONS = {
    '11': 4491, '12': 5314, '13': 5224, '14': 5261, '15': 5873, '16': 1453,
    '17': 9044, '18': 11056, '19': 4460, '20': 3904, '21': 4554, '22': 8215,
    '23': 6589, '24': 3579, '25': 5733, '26': 3990, '27': 8488, '28': 2554,
    '29': 2653, '30': 2964, '31': 1565, '32': 7541, '33': 8210, '34': 4045,
    '35': 1549, '38': 4645, '39': 1200, '61': 6375, '65': 3691, '66': 2571,
    '76': 1570, '85': 934, '87': 524,
}
# Include E13 from the airport panel. The printed E17 "2.482" reconciles to 2482.
ENGINES = {
    'E11': 1723, 'E12': 1269, 'E13': 1653, 'E14': 2462, 'E15': 1555, 'E215': 1547,
    'E16': 1000, 'E17': 2482, 'E18': 2395, 'E19': 1768, 'E20': 1540, 'E21': 1591,
    'E22': 2747, 'E23': 2144, 'E24': 1469, 'E25': 2328, 'E26': 1620, 'E27': 2470,
    'E28': 1283, 'E29': 2251, 'E30/E39': 1970, 'E31': 1565, 'E32': 1755,
    'E33': 2140, 'E34': 1757, 'E35': 1549, 'E38': 1965, 'E61': 2672, 'E65': 1688,
    'E66': 1449, 'E76': 583, 'E85': 924,
}
# R identifiers only. The ALS Rescues panel also lists SQ apparatus.
RESCUES = {
    'R11': 2768, 'R12': 2030, 'R212': 2015, 'R14': 2642, 'R15': 1811,
    'R215/R39': 1668, 'R17': 3025, 'R18': 3197, 'R19': 2692, 'R20': 2364,
    'R21': 1837, 'R22': 3698, 'R23': 2153, 'R223': 2292, 'R24': 1494,
    'R25': 2801, 'R26': 2352, 'R27': 3053, 'R227': 2965, 'R28': 1271,
    'R32': 2930, 'R33': 2562, 'R233': 2411, 'R34': 2288, 'R38': 2680,
    'R61': 2694, 'R65': 1977, 'R66/R30': 1699, 'R76': 960, 'R87': 524,
}

# LVMPD FY 2026-27 final budget p. 19. Calendar 2025 actuals, January first.
BUDGET_SOURCE = 'https://www.lvmpd.com/home/showpublisheddocument/8370/639160692489130000#page=25'
ANNUAL = {'city': 276076, 'county': 442638, 'airport': 9412, 'resident': 13755}
MONTHLY = (
    # City  County  Airport  Resident
    (21361, 34829, 829, 752),
    (19917, 32824, 705, 803),
    (23064, 37453, 814, 924),
    (23299, 37515, 753, 817),
    (24490, 40096, 932, 1017),
    (23077, 36495, 771, 1049),
    (24582, 38482, 807, 1231),
    (24206, 38585, 831, 1671),
    (23354, 37301, 806, 1440),
    (24115, 37638, 755, 1449),
    (22048, 35196, 700, 1348),
    (22563, 36224, 709, 1254),
)

# LVMPD Statistical Activity Report, Dec 27, 2026. Field Activities, codes 401-447.
COMMAND_SOURCE = 'https://www.lvmpd.com/home/showpublisheddocument/9075/639341473901170000#page=2'
COMMANDS = {
    'Bolden': 64891, 'Convention Center': 64139, 'Downtown': 76791,
    'Enterprise': 64728, 'Northeast': 75273, 'Northwest': 69937,
    'Summerlin': 63435, 'South Central': 75727, 'Southeast': 79293,
    'Spring Valley': 76911,
}


def rate(count, days):
    """Report an observed integer total and the corresponding calendar-day mean."""
    if type(count) is not int or count < 0 or days <= 0:
        raise ValueError('invalid count or period')
    return {'count': count, 'days': days, 'per_day': count / days}


def distribution(counts, total, end, *, difference=0):
    """Keep the published denominator even if some calls have no listed command."""
    start = date(end.year, 1, 1)
    days = (end - start).days + 1
    if difference < 0 or sum(counts.values()) + difference != total or total <= 0:
        raise ValueError('row counts do not reconcile to the expected total')
    result = rate(total, days)
    result['start'] = start.isoformat()
    result['end'] = end.isoformat()
    result['rows'] = {name: dict(rate(n, days), share=n / total)
                      for name, n in counts.items()}
    if difference:
        result['unallocated_difference'] = dict(rate(difference, days), share=difference / total)
    return result


def jurisdictions():
    """The denominator of each monthly share is that jurisdiction's own year."""
    year = 2025
    if len(MONTHLY) != 12 or any(len(row) != len(ANNUAL) for row in MONTHLY):
        raise ValueError('expected twelve complete jurisdiction rows')
    result = {}
    for i, (name, annual) in enumerate(ANNUAL.items()):
        months = {}
        for month, row in enumerate(MONTHLY, 1):
            count = row[i]
            days = calendar.monthrange(year, month)[1]
            months[f'{year}-{month:02d}'] = dict(rate(count, days), share=count / annual)
        if sum(m['count'] for m in months.values()) != annual:
            raise ValueError(f'{name} monthly counts disagree with the annual total')
        result[name] = dict(rate(annual, sum(m['days'] for m in months.values())), months=months)
    return result


def report():
    """Return separate, dated observations. No live data or cross-table estimates."""
    fire_end = date(2025, 12, 31)
    return {
        'fsp': dict(distribution(FSP, 40931, date(2023, 12, 31)), source=FSP_SOURCE),
        'fire': {
            'source': FIRE_SOURCE,
            'stations': distribution(STATIONS, 149819, fire_end),
            'engines': distribution(ENGINES, 57314, fire_end),
            'rescues': distribution(RESCUES, 68853, fire_end),
            'combined_units': [k for k in (*ENGINES, *RESCUES) if '/' in k],
            'station_openings': {'39': '2025-08-11'},
        },
        'police': {
            'jurisdiction_source': BUDGET_SOURCE,
            'jurisdictions': jurisdictions(),
            'command_source': COMMAND_SOURCE,
            'commands_ytd': distribution(COMMANDS, 761407, date(2026, 12, 27),
                                         difference=50282),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', choices=('fsp', 'fire', 'police'),
                        help='print just this section')
    args = parser.parse_args()
    data = report()
    print(json.dumps(data[args.only] if args.only else data, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
