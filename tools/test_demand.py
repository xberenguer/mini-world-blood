"""Synthetic checks. The preparation CLI separately checks the full edition."""
from io import BytesIO, StringIO
from pathlib import Path
import unittest

import prepare_demand as prep
from regional_demand import Demand, outer_lane
import station_fit as fit
import station_hours as hours
import station_words as words


def mock_source():
    directions = {'E': [[1,2,0]*56], 'W': [[3,1,4]*56]}
    s = dict(directions=directions, week=11*56)
    sample = dict(basis='tmas_analogue_simulation', aadt=103, source='test',
                  anchors=[dict(way=8, sign=1, heading='E'), dict(way=8, sign=-1, heading='W')])
    return dict(schema='regional-demand-1', sources={'test':s}, provenance={},
                stations={'case':sample, 'other':dict(basis='hold', reason='geometry held')})


def model(obj):
    return Demand(BytesIO(prep.encode(obj)))


class DemandTests(unittest.TestCase):
    def test_budget(self):
        m = model(mock_source())
        total = weight = 0
        for sign in (1,-1):
            k = ('case',8,sign)
            weight += sum(m.weights(*k))
            for w in range(7):
                tickets = m.day(*k,w,counts=True)
                self.assertEqual(len(tickets), 24)
                self.assertTrue(all(abs(x-y)<1 for x,y in zip(tickets,m.day(*k,w))))
                total += sum(tickets)
        self.assertAlmostEqual(weight, 1)
        self.assertEqual(total, 7*103)

    def test_bad_keys(self):
        m = model(mock_source())
        for station,way,sign,d in [('other',8,1,0), ('case',8,True,2), ('case',8,-1,7)]:
            with self.assertRaises(ValueError):
                m.day(station,way,sign,d)
        with self.assertRaises(KeyError):
            m.weights('case',9,-1)
        with self.assertRaises(ValueError):
            m.weights('case',8,-1,lane=1)

    def test_observed(self):
        obj = mock_source()
        obj['stations']['case'].update(basis='sloan_lane_means')
        rows = [[n]*168 for n in (1,3,5)]
        obj['sources']['test'] = dict(directions={'E':rows,'W':rows}, week=18*168, denominator=2)
        m = model(obj)
        self.assertEqual([outer_lane(i,3) for i in range(3)], [3,2,1])
        with self.assertRaises(ValueError):
            outer_lane(1,2)
        self.assertEqual(m.day('case',8,1,2,lane=3), (2.5,)*24)
        self.assertEqual(m.day('case',8,1,2,counts=True), (6,3)*12)
        with self.assertRaises(ValueError):
            m.day('case',8,1,2,lane=0)

    def test_protection(self):
        obj = mock_source()
        self.assertEqual(prep.encode(obj), prep.encode(obj))
        self.assertEqual(prep.fingerprint(obj), prep.fingerprint(dict(reversed(list(obj.items())))))
        with self.assertRaises(ValueError):
            prep.verify(obj)
        with self.assertRaisesRegex(ValueError,'external scratch'):
            prep.save(Path(__file__).with_name('unused'), obj)


class SourceTests(unittest.TestCase):
    def test_identity(self):
        s = words.station(dict(ROUTE_NAME='Example Rd',LOCATION_D='20 ft N of Other St'))
        self.assertEqual(words.match(s, dict(highway='primary',name='Other Street')).status,'reject')
        self.assertEqual(words.match(s, dict(highway='primary',name='Example Road')).status,'candidate')
        self.assertFalse(fit.allowed(dict(highway='primary',name='Example Road',tunnel='yes')))
        self.assertIsNone(prep.headings({'N','S'}, [dict(dn=.8),dict(dn=.9)], 'IR15'))
        self.assertIsNone(prep.headings({'N','S'}, [dict(dn=.8),dict(dn=-.9)], 'IR215'))

    def test_lane_day(self):
        class Stream:
            def open(self, **kwargs):
                return StringIO(','.join(hours.HEADER)+'\n'+row*copies)
        row = '3,32,1,1,1,2,2025,1,1,4,nan,'+','.join(['5']*24)+'\n'
        copies = 1
        key = '1'.zfill(6)
        stream = hours.hourly(Stream(), {key})[key][12]
        self.assertEqual((stream[0],stream[24]), (5,hours.EMPTY))
        copies = 2
        with self.assertRaisesRegex(ValueError,'duplicate'):
            hours.hourly(Stream(), {key})

    def test_layout(self):
        bank = {k: [k]*8760 for k in (11,51)}
        bank[11][:24] = [hours.EMPTY]*24
        point = dict(latitude=0,longitude=0,functional_class='3U')
        self.assertIsNone(hours.profile(bank,point,None,False,0,False))
        bank[51][:24] = [hours.EMPTY]*24
        p = hours.profile(bank,point,None,False,0,False)
        self.assertEqual(p['days'],364)
        self.assertEqual(p['week']/p['denominator'],62*168)
        self.assertIsNone(hours.profile(bank,point,None,True,0,False))

    def test_short_report(self):
        text = ('example,Las Vegas Blvd 04/15/2025 through 04/16/2025\n'+'Road S N '*7+'\n'
                + ''.join(f'{h:02d}:00 3 1 2 7 3 4\n' for h in range(24))
                + 'Total 72 24 48 168 72 96\n')
        s = hours.short(text,'example')
        self.assertEqual(s['directions']['S'][0], [4]*168)
        with self.assertRaises(ValueError):
            hours.short(text.replace('03:00','05:00'),'example')
        with self.assertRaises(ValueError):
            hours.short(text.replace('Road S N','Road N S'),'example')


if __name__ == '__main__':
    unittest.main()
