"""Independent module controls; structured development fixtures only."""
import copy,math,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import aura_robust_alternative_r4 as a
class RobustAlternative(unittest.TestCase):
    def setUp(self):
        x=[[i/50] for i in range(-50,51)]
        self.m=a.fit(x,[[1.,1.+.8*z[0],1.-.8*z[0],1.5] for z in x],1.)
        self.cost=[4,40,40,76]
    def test_preference(self):
        self.assertEqual(a.select(self.m,[-.73],self.cost,0)[0],(4,))
        self.assertEqual(a.select(self.m,[.73],self.cost,0)[0],(5,))
    def test_ood_guard(self):
        r,i=a.select(self.m,[20.],self.cost,0,ood_threshold=3.,guard=True)
        self.assertEqual(r,(4,5));self.assertEqual(i["guard"],["OOD"])
        self.assertGreater(i["distance"],3.)
    def test_margin_guard(self):
        r,i=a.select(self.m,[0.],self.cost,0,margin_threshold=.01,guard=True)
        self.assertEqual(r,(4,5));self.assertEqual(i["guard"],["LOW_MARGIN"])
    def test_guard_off(self):
        r,i=a.select(self.m,[20.],self.cost,0,ood_threshold=3.,margin_threshold=10.,guard=False)
        self.assertEqual(r,i["proposed_route"]);self.assertFalse(i["guard"])
    def test_in_distribution(self):
        r,i=a.select(self.m,[-.73],self.cost,0,ood_threshold=3.,margin_threshold=.01,guard=True)
        self.assertEqual(r,(4,));self.assertEqual(i["guard"],[])
    def test_penalty(self):
        self.assertEqual(a.select(self.m,[-.73],self.cost,1)[0],())
    def test_no_mutation(self):
        m=copy.deepcopy(self.m)
        for x in ([0.],[.73],[20.]):a.select(self.m,x,self.cost,0,3.,.01,True)
        self.assertEqual(self.m,m)
    def test_invalid_cost(self):
        for cost in ([4,40],[-1,40,40,76],[4,40,float("nan"),76]):
            with self.assertRaises(ValueError):a.select(self.m,[0.],cost,0)
    def test_invalid_observation(self):
        for v in (float("nan"),float("inf")):
            with self.assertRaises(ValueError):a.select(self.m,[v],self.cost,0)
    def test_guard_reason_accounting(self):
        r,i=a.select(self.m,[20.],self.cost,0,ood_threshold=3.,margin_threshold=100.,guard=True)
        self.assertEqual(r,(4,5));self.assertEqual(i["guard"],["OOD","LOW_MARGIN"])
        self.assertTrue(math.isfinite(i["margin"]))
if __name__=="__main__":unittest.main()
