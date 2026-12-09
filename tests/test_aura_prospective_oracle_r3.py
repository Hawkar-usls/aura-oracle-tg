"""Development-only controls for the prospective route student."""
import copy
import math
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import aura_prospective_oracle_r3 as a

class ProspectiveOracle(unittest.TestCase):
    def setUp(self):
        # Artificial development examples with a known route preference.
        self.x=[[i/50] for i in range(-50,51)]
        self.y=[[1.,1.+.8*z[0],1.-.8*z[0],1.5] for z in self.x]
        self.m=a.fit(self.x,self.y,1.)
    def test_heldout_preference(self):
        self.assertEqual(a.select(self.m,[-.73],40,0)[0],(4,))
        self.assertEqual(a.select(self.m,[.73],40,0)[0],(5,))
    def test_budget(self):
        for x in ([-.73],[0.],[.73]):
            for cap in (4,40,76):
                route,_=a.select(self.m,x,cap,0)
                self.assertLessEqual(a.COST[a.ROUTES.index(route)],cap)
        with self.assertRaises(ValueError):a.select(self.m,[.73],3,0)
    def test_penalty(self):
        self.assertEqual(a.select(self.m,[-.73],76,1)[0],())
    def test_no_inference_mutation(self):
        before=copy.deepcopy(self.m)
        for x in ([.73],[-.73],[0.]):a.select(self.m,x,76,0)
        self.assertEqual(before,self.m)
    def test_bad_development_data(self):
        for y in ([[1.,1.,1.,-1.]],[[1.,1.,1.,float("nan")]],[[1.,1.]]):
            with self.assertRaises(ValueError):a.fit([[0.]],y,1.)
    def test_finite_and_relative_loss(self):
        for z in (-.8,0.,.8):
            v=a.predict(self.m,[z]);self.assertEqual(len(v),4);self.assertTrue(all(map(math.isfinite,v)))
            self.assertAlmostEqual(v[0],0.,places=12)
if __name__=="__main__":unittest.main()
