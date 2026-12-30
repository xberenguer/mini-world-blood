"""Synthetic inventory checks. No public extracts, locations or real blocks."""
import csv
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import housing as h, housing_november as n
from .housing_join import read_rows
from .test_housing import fixture, rect


def key(i):
    return '32'+'003'+'000000'+f'{i:04d}'


def text(rows):
    listing = ['|'.join(n.COLUMNS)]
    u = g = 0
    for k,hu,gq in rows:
        listing.append(f'32|003|0000.00|{k[11:]}|{k}|{hu}|{gq}')
        u += hu
        g += gq
    listing.append(f'||||TOTAL|{u}|{g}')
    return '\n'.join(listing)+'\n'


def review(rows):
    head = 'geoid,hu20,hu25jul,hu26jul,hu26nov,gq26nov,gq26jul,boundary_check_m,int20_inside_jul\n'
    return head+''.join(f'{key(i)},{old},{prior},{now},{now},0,0,{distance},1\n'
                        for i,(old,prior,now,distance) in enumerate(rows))


class Inventory(unittest.TestCase):
    def test_exact_key_and_suffix_are_never_summed(self):
        file = text([(key(0),7,0),(key(1)+'A',10,1),(key(1)+'B',5,2)])
        data,split,total = n.read_counts(StringIO(file))
        self.assertNotIn(key(1),data)
        self.assertEqual(split,{key(1)})
        self.assertEqual(total,n.Count(22,3))
        s = n.reconcile({key(0):1,key(1):1},data,split,total)
        self.assertEqual((s['suffix_units'],s['exact_original']),(15,1))
        self.assertEqual(n.assessment(key(1),None,[],None,data,split,{},{}),'suffix_hold')

    def test_duplicate_component_and_totals_rejected(self):
        row = (key(0),4,0)
        valid = text([row])
        for bad in [text([row,row]),valid.replace('TOTAL|4','TOTAL|5'),
                    valid.replace('0000.00','0000.01'),valid.partition('||||')[0],
                    valid.replace('|4|','|-4|'), valid+'extra\n']:
            with self.assertRaises(ValueError):
                n.read_counts(StringIO(bad))

    def test_zero_sum_transfer_is_not_a_growth_increment(self):
        # A one-unit difference predates the offsetting transfer.
        entries=[(18,18,137,.2),(244,243,124,.2),(12,12,15,4.01)]
        roots={key(i):x[0] for i,x in enumerate(entries)}
        records={key(i):n.Count(x[2],0) for i,x in enumerate(entries)}
        flags=n.review_flags(StringIO(review(entries)),roots,records)
        self.assertEqual(list(flags.values()),['offsetting_review']*2+['boundary_hold'])
        for k in roots:
            self.assertEqual(n.assessment(k,None,[],'',records,set(),flags,{}),flags[k])

    def test_holes_edits_and_probe_reassignment(self):
        a,b = rect(0,0,30,30),rect(8,8,2,2)
        self.assertTrue(n.same_rings([a,b],[b,a[::-1]]))
        self.assertFalse(n.same_rings([a,b],[a]))
        self.assertFalse(n.same_rings([a],[rect(2,0,30,30)]))
        grid=n.ComparableGrid()
        grid.add(0,[a],[rect(.25,0,30,30)])
        self.assertEqual(grid.hit(.10+2j),0)
        self.assertEqual(grid.mismatch,{0})

    def test_no_geometry_changed_count_or_group_quarters(self):
        k=key(1)
        rings=[rect(0,0,10,10)]
        def check(value,geometry):
            return n.assessment(k,h.Block('U',100,0,0),rings,'empty',
                                {k:value},set(),{k:'reviewed'},geometry)
        self.assertEqual(check(n.Count(5,0),{}),'unverified_geography')
        self.assertEqual(check(n.Count(5,1),{}),'group_quarters_review')
        self.assertEqual(check(n.Count(5,0),{k:(n.Count(6,0),rings)}),'changed_since_polygon_release')
        self.assertEqual(check(n.Count(5,0),{k:(n.Count(5,0),rings)}),'compare_frontage')

    def test_no_positive_frontage_no_new_demand(self):
        b = h.Block('U',1000,0,0)
        _,_,why,after,_=n.choose(b,'empty','compare_frontage',n.Count(16,0),[])
        self.assertEqual(why,'hold_no_candidate_frontage')
        self.assertFalse(after)

    def test_replacement_exact_population_no_duplicate(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            db,source=fixture(root)
            baseline=root/'old'
            h.build(db,source,baseline,root/'old-report')
            counts,book,shapes=(root/name for name in ('pipe','review','boundaries'))
            counts.write_text(text([(key(0),10,0),(key(1),7,0)]))
            book.write_text(review([(12,12,10,.1),(0,0,7,.1)]))
            features=[]
            for i,(x,hu,updated) in enumerate([(-20,12,10),(70,0,7)]):
                ring=[[p.real/90000-115.1728,p.imag/111000+36.1142] for p in rect(x,-40,90,80)]
                features.append(dict(type='Feature',geometry=dict(type='Polygon',coordinates=[ring]),
                    properties=dict(GEOID=key(i),TOT_HUTAB20=hu,TOT_HUACS25=hu,TOT_HUACS26=updated,TOT_GQACS26=0)))
            shapes.write_text(json.dumps(dict(type='FeatureCollection',features=features)))
            output,report,ledger=(root/name for name in ('out','report','ledger'))
            args=(db,source,output,report,counts,baseline,book,shapes,ledger)
            self.assertRaises(ValueError,n.update,*args)  # production pin
            digest=h.digest(counts)
            book.write_text(review([(12,11,10,.1),(0,0,7,.1)]))
            self.assertRaises(ValueError,n.update,*args,expected_sha256=digest)
            book.write_text(review([(12,12,10,.1),(0,0,7,.1)]))
            stats=n.update(*args,expected_sha256=digest)
            self.assertEqual(stats['totals']['assigned_delta'],5)
            with output.open() as after,baseline.open() as before,ledger.open() as log:
                rows=list(read_rows(after))
                self.assertEqual([(k,p) for k,u,p in rows],[(k,p) for k,u,p in read_rows(before)])
                self.assertEqual(sum(u for k,u,p in rows),17*n.MICRO)
                self.assertEqual(rows[-1][1:],(7*n.MICRO,0))
                self.assertEqual([r['decision'] for r in csv.DictReader(log,delimiter='\t')],
                                 ['replaced','new_frontage'])
            self.assertRaises(FileExistsError,n.update,*args,expected_sha256=digest)
            wrong=(db,source,root/'other',root/'other-log',counts,output,book,shapes,root/'ledger2')
            self.assertRaises(ValueError,n.update,*wrong,expected_sha256=digest)
            self.assertFalse((root/'other').exists())


if __name__=='__main__':
    unittest.main()
