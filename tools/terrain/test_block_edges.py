"""Proposed strict regressions. Run separately from the green tests."""
import numpy as np
import shapely as sh
import unittest
if __package__:
    from . import test_block_survey as qa
else:
    import test_block_survey as qa


class EdgeCases(qa.CombinedFixture, unittest.TestCase):
    def test_north_match_keeps_eave_in_map(self):
        old=sh.box(30,8,34,38)
        newer=sh.box(30,14,34,38)
        control=sh.box(40,16,44,19)
        self.assertTrue(qa.block.visible(np.array([newer]))[0])
        shapes,h,_=self.combine([old],[qa.entry([newer,control],[40,3],[True]*2,[True]*2)],[False])
        raw=qa.encode(shapes,h)
        top=min(raw[i+1]-(raw[i+4]+1)//3 for i in range(43044,len(raw),8))
        self.assertGreaterEqual(top,0)

    def test_no_samples_no_land_vote(self):
        # A thin, long valid polygon without an integer x site.
        thin=sh.box(2.125,14,2.5,34)
        shapes=np.array([thin])
        self.assertTrue(qa.block.visible(shapes)[0])
        valid,vote=qa.block.clear_ground(np.zeros(60000,'u1'),np.zeros((8195,4),'u1'),
                                         shapes,np.array([False]))
        self.assertFalse(valid[0])
        self.assertFalse(vote[0])
