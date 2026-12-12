
import copy, hashlib, json, pathlib, unittest
H=lambda s: hashlib.sha256(s.encode()).hexdigest()
DEMO=pathlib.Path(__file__).resolve().parent.parent/"examples"/"directplan_demo.json"
def demo():
    d=json.loads(DEMO.read_text()); return d

from white_rose import directplan as dp
class T(unittest.TestCase):
    def bundle(self): return copy.deepcopy(demo()["bundle"])
    def test_good_ready_and_demo_sha(self):
        b=self.bundle(); p=dp.directplan_plan(b)
        self.assertTrue(p["ok"] and p["directplan_ready"])
        self.assertEqual(b["rendered"]["sha256"],demo()["compile_sha256"])
    def test_literal_entry_bounds(self):
        r=dp.direct_plan_result("a harbour",kind="portrait",seconds=5,styles=["ink"])
        self.assertEqual(r["result_type"],"plan_only")
        self.assertEqual(r["schema"],dp.DIRECTPLAN_SCHEMA)
        for kw in ({"brief":""},{"brief":"x"*4001}):
            with self.assertRaises(ValueError): dp.direct_plan_result(**kw)
        with self.assertRaises(Exception): dp.direct_plan_result("x",seconds=601)
        with self.assertRaises(Exception): dp.direct_plan_result("x",styles=["a"]*9)
    def test_render_claim_and_bounds_block(self):
        b=self.bundle(); b["plan"]["rendered_url"]="x.mp4"; b["seconds"]=0; b.pop("rendered")
        codes=[f["code"] for f in dp.directplan_plan(b)["findings"]]
        self.assertIn("directplan-plan-only",codes); self.assertIn("directplan-bounds",codes)
    def test_handler_measure_generates_plan(self):
        r=dp.HANDLERS[dp.CAPABILITY]({"board":{"name":"x"},"licence":"contract-only","brief":"rain over the harbour","scene_kind":"figure","seconds":6,"styles":["warm"]})
        self.assertTrue(r["ok"]); self.assertEqual(r["plan"]["result_type"],"plan_only")
        self.assertIn("directplan",dp.directplan_manifest_text(r["rendered"]["brief"],r["plan"],kind="figure",seconds=6,styles=["warm"]))
    def test_coverage(self):
        c=dp.directplan_coverage(); self.assertEqual(c["total"],6)
if __name__=="__main__": unittest.main()
