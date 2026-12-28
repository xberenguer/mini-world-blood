"""One synthetic inventory and corresponding two JSONL streams. No survey files."""
import csv
import io
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lamp_source as src


def raw(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n').encode()


def digest(data):
    return sha256(data).hexdigest()


def xy(x, y):
    # Synthetic world sample converted to a 7-place geographic test point.
    u, v = x-830.8245, y-513.8031
    det = .277079*.195327 + .267761*.186376
    return dict(x=round(-115.1728+(.195327*u-.267761*v)/det/90000, 7),
                y=round(36.1142-(.186376*u+.277079*v)/det/111000, 7))


def fixture(folder, label='fixture-a'):
    features = []

    def add(x, status='X', authority='CLV', quality='GOOD', kind=None):
        a = dict(OBJECTID=len(features)+1, TYPE=kind, STATUS=status,
                 CONDITION=quality, JDICTION=authority)
        features.append(dict(attributes=a, geometry=xy(x,-1998) if x is not None else None))

    add(-8000, kind=label)
    add(-7960, authority='CNTY')
    add(-7920)
    add(-7920, status='N')       # even excluded neighbors suppress duplicates
    add(-7880)                   # gate within 20 m
    add(-7840)                   # close competitor
    add(-7800, authority='PVT')
    add(-7760, quality='good')   # literal code, case matters
    add(-7720, status='OUT')
    add(None)
    add(-7680)                   # gated way, remote endpoint
    add(-7640)                   # closer ineligible way
    add(-7600)                   # clipped to road endpoint

    page = raw(dict(geometryType='esriGeometryPoint', spatialReference=dict(wkid=4326),
                    features=features))
    page_name = 'lamps-000.json'
    manifest = raw(dict(hashes={page_name:digest(page)}, status=dict(X=11,N=1,OUT=1)))
    (folder / page_name).write_bytes(page)
    (folder / 'manifest.json').write_bytes(manifest)

    def street(i, x, y=-2000, private=False):
        tags = dict(highway='residential', name='Test, Avenue')
        if private:
            tags['access'] = 'private'
        return raw([i,1,tags,[[2*i,64*x,64*y],[2*i+1,64*(x+20),64*y]]])

    ways = (street(10,-8010) + street(11,-7970) + street(12,-7850) +
            street(13,-7850,-1996) + street(14,-7690) + street(15,-7650) +
            street(16,-7650,-1997,True) + street(17,-7600))
    nodes = raw([80,-7880*64,-1998*64,{'barrier':'gate'}]) + raw([28,-7690*64,-2000*64,{'barrier':'gate'}])
    edition = src.Edition(digest(manifest),digest(nodes),digest(ways),13,'5f7973c9265987b741d96846cc20a427e07d1e5ae366d4ca51077981267ac3db')
    return edition,nodes,ways


class TestStaging(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.pin,self.nodes,self.ways = fixture(self.dir)

    def stage(self):
        return src.stage(self.dir,io.BytesIO(self.nodes),io.BytesIO(self.ways),self.pin)

    def test_selection_and_placement(self):
        data,info = self.stage()
        self.assertEqual(info['counts'],dict(accept=2,near_record=1,status=2,near_control=1,
                         ambiguous=1,jurisdiction=1,condition=1,missing=1,gate_way=1,access=1,vertex=1))
        rows = list(csv.DictReader(io.StringIO(data.decode('utf8'))))
        self.assertEqual([(r['objectid'],r['jurisdiction'],r['way'],r['x64'],r['y64']) for r in rows],
                         [('1','CLV','10','-512000','-127872'),('2','CNTY','11','-509440','-127872')])
        self.assertEqual(rows[0]['road'],'Test, Avenue')
        self.assertNotIn(b'fixture-a',data)

    def test_lookup_is_separate(self):
        data,_ = self.stage()
        self.assertEqual(src.lookup(self.dir,[1,2],self.pin)['recorded_type'],{1:'fixture-a',2:None})
        with self.assertRaises(ValueError):
            src.lookup(self.dir,[999],self.pin)
        self.pin,self.nodes,self.ways = fixture(self.dir,'fixture-b')
        self.assertEqual(data,self.stage()[0])
        self.assertEqual(src.lookup(self.dir,[1],self.pin)['recorded_type'],{1:'fixture-b'})

    def test_refuses_changed_inputs_and_output(self):
        original = self.pin
        for key in ('nodes','ways','manifest','positions'):
            self.pin = replace(original,**{key:'0'*64})
            with self.subTest(pin=key), self.assertRaises(ValueError):
                self.stage()
        (self.dir / 'lamps-000.json').write_bytes(b'{}')
        with self.assertRaises(ValueError):
            src.lookup(self.dir,[1],original)


if __name__=='__main__':
    unittest.main(verbosity=2)
