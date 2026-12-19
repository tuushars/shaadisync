import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
from solver import solve

class SolverTest(unittest.TestCase):
    def payload(self,n=400):
        guests=[{"id":f"g{i}","family":f"f{i//5}","senior":i%13==0,"wheelchair":i%37==0} for i in range(n)]
        tables=[{"id":f"t{i}","capacity":10,"warm":i<12,"accessible":i%4==0} for i in range(44)]
        return {"guests":guests,"tables":tables,"separations":[["g2","g3"],["g12","g18"]]}
    def validate(self,p,result):
        a=result["assignments"]
        for t in p["tables"]:
            ids=[g for g in p["guests"] if a.get(g["id"])==t["id"]]
            self.assertLessEqual(len(ids),t["capacity"])
            self.assertTrue(all(not g["wheelchair"] or t["accessible"] for g in ids))
        for x,y in p.get("separations",[]):
            if x in a and y in a:self.assertNotEqual(a[x],a[y])
    def test_400(self):
        p=self.payload();r=solve(p)
        self.assertEqual(r["metrics"]["seated"],400)
        self.validate(p,r)
    def test_late_rsvp(self):
        p=self.payload();r=solve(p)
        p["previous"]=r["assignments"]
        p["guests"].append({"id":"new","family":"f1","wheelchair":False,"senior":False})
        n=solve(p)
        self.assertEqual(n["metrics"]["seated"],401)
        self.assertEqual(n["metrics"]["moved"],0)
        self.validate(p,n)
    def test_infeasible(self):
        p={"guests":[{"id":"g","wheelchair":True}],"tables":[{"id":"t","capacity":8,"accessible":False}]}
        r=solve(p);self.assertEqual(r["unassigned"],["g"])
    def test_separation(self):
        p={"guests":[{"id":"a"},{"id":"b"}],"tables":[{"id":"t","capacity":8}],"separations":[["a","b"]]}
        r=solve(p);self.assertEqual(len(r["unassigned"]),1)
    def test_duplicate_ids(self):
        p={"guests":[{"id":"a"},{"id":"a"}],"tables":[{"id":"t","capacity":8}]}
        with self.assertRaises(ValueError):solve(p)

    def test_same_input_is_deterministic(self):
        p=self.payload(80);self.assertEqual(solve(p),solve(p))
    def test_new_separation_replan(self):
        p=self.payload(80);r=solve(p)
        a=r["assignments"];same=next((x,y) for x in a for y in a if x!=y and a[x]==a[y])
        p["previous"]=a;p["separations"].append(list(same));r=solve(p)
        self.validate(p,r);self.assertEqual(r["metrics"]["seated"],80)
        self.assertGreaterEqual(r["metrics"]["moved"],1)
    def test_grouping_and_warmth(self):
        p={"guests":[{"id":f"g{i}","family":f"f{i//4}","senior":i%4==0,"wheelchair":i==0} for i in range(16)],"tables":[{"id":f"t{i}","capacity":8,"warm":True,"accessible":i==0} for i in range(2)]}
        r=solve(p);self.validate(p,r);self.assertEqual(r["metrics"]["seated"],16);self.assertEqual(r["metrics"]["cold_seniors"],0);self.assertEqual(r["metrics"]["family_splits"],0)
    def test_previous_unassigned_counted_as_change(self):
        p={"guests":[{"id":"a","wheelchair":True}],"tables":[{"id":"t","capacity":1,"accessible":False}],"previous":{"a":"t"}}
        self.assertEqual(solve(p)["metrics"]["moved"],1)

if __name__=="__main__":unittest.main()
