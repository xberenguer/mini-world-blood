"""Synthetic review inputs only."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import housing_sources as s
from .housing_november import Count
from .test_housing import rect


class Sources(unittest.TestCase):
    def test_pin_includes_name_and_exact_bytes(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            path = root/'a.geojson'
            path.write_bytes(b'{}')
            pin = sha256((sha256(b'{}').hexdigest()+'  a.geojson\n').encode()).hexdigest()
            self.assertEqual(s.archive(root,pin),{'a.geojson':path})
            path.write_bytes(b'{}\n')
            with self.assertRaises(ValueError):
                s.archive(root,pin)
            path.write_bytes(b'{}')
            path.rename(root/'b.geojson')
            with self.assertRaises(ValueError):
                s.archive(root,pin)

    def test_overlap_and_incomplete_pairs(self):
        pairs = {}
        data = {'sample':{'properties':{'GEOID':'sample'}}}
        s.merge(pairs,data,data,'crossing')
        s.merge(pairs,data,data,'gain')
        self.assertEqual(pairs['sample'][2],['crossing','gain'])
        for left,right in ((data,{}),(data,data),({'sample':{}},data)):
            with self.assertRaises(ValueError):
                s.merge(pairs,left,right,'south')
        with TemporaryDirectory() as folder:
            path = Path(folder)/'test'
            for count,short in [(2,False),(1,True)]:
                path.write_text(json.dumps(dict(type='FeatureCollection',features=list(data.values())*count,
                                                exceededTransferLimit=short)))
                with self.assertRaises(ValueError):
                    s.features(path)

    def test_both_directions_holes_and_parts(self):
        outer = rect(0,0,20,20)
        hole = rect(5,5,10,10)
        self.assertEqual(s.directed([outer],[outer,hole]),0)
        self.assertEqual(s.directed([outer,hole],[outer]),5)
        coords = [[[p.real,p.imag] for p in r] for r in (outer,hole,rect(30,30,10,10))]
        feature = dict(geometry=dict(type='MultiPolygon',coordinates=[coords[:2],coords[2:]]))
        self.assertEqual(len(s.rings(feature)),3)
        coords[1].pop()
        with self.assertRaises(ValueError):
            s.rings(feature)

    def test_formats_preserve_distance_and_inventory_vintages(self):
        def polygon(x):
            return dict(type='Polygon',coordinates=[[[p.real,p.imag] for p in rect(x,36,.01,.01)]])
        old = dict(geometry=polygon(-115),properties=dict(HU100=5,INTPTLAT=36.005,INTPTLON=-114.995))
        july = dict(geometry=polygon(-115+4.001/90000),properties=dict(
            TOT_HUTAB20=5,TOT_HUACS23=5,TOT_HUACS24=6,TOT_HUACS25=7,TOT_HUACS26=8,
            TOT_GQTAB20=0,TOT_GQACS26=0))
        args = ('sample',(july,old,['crossing','gain']),5,Count(9,0))
        for edition,dist in [('initial',4.),('expanded',4.001)]:
            row,feature = s.record(*args,edition)
            d = dict(zip(s.FIELDS[edition].split(),row,strict=True))
            self.assertAlmostEqual(d['boundary_check_m'],dist)
            self.assertEqual((d['hu20'],d['hu26jul'],d['hu26nov'],d['int20_inside_jul']),(5,8,9,1))
            self.assertEqual('hu26nov' in feature['properties'],edition=='initial')
        with self.assertRaises(ValueError):
            s.record(*args[:2],6,Count(9,0),'expanded')
