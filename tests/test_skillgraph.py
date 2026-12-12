
import copy, hashlib, json, pathlib, unittest
H=lambda s: hashlib.sha256(s.encode()).hexdigest()
DEMO=pathlib.Path(__file__).resolve().parent.parent/"examples"/"skillgraph_demo.json"
def demo():
    d=json.loads(DEMO.read_text()); return d

from white_rose import skillgraph as sg
class T(unittest.TestCase):
    def bundle(self): return copy.deepcopy(demo()["bundle"])
    def test_good_closure_topo_demo_sha(self):
        b=self.bundle(); p=sg.skillgraph_plan(b)
        self.assertTrue(p["ok"] and p["skillgraph_ready"])
        self.assertEqual(b["rendered"]["sha256"],demo()["compile_sha256"])
        self.assertEqual(p["facts"]["closure"],["stroke","anim","atlas-card"])
    def test_cycle_and_missing_block(self):
        b=self.bundle(); b["cards"][0]["requires"]=["atlas-card","ghost"]; b.pop("rendered")
        codes=[f["code"] for f in sg.skillgraph_plan(b)["findings"]]
        self.assertIn("skillgraph-cycle",codes); self.assertIn("skillgraph-graph",codes)
    def test_licence_mode_block(self):
        b=self.bundle(); b["cards"][2]["mode"]="literal"; b.pop("rendered")
        codes=[f["code"] for f in sg.skillgraph_plan(b)["findings"]]
        self.assertIn("skillgraph-licence-mode",codes)
    def test_exports_handler(self):
        b=self.bundle()
        self.assertIn("atlas-card",sg.skillgraph_export_csv_text(b["cards"],wanted_tags=["motion"]))
        r=sg.HANDLERS[sg.CAPABILITY]({"board":{"name":"x"},"licence":"contract-only","cards":b["cards"],"selected":["anim"]})
        self.assertTrue(r["ok"]); self.assertEqual(r["rendered"]["stats"]["closure"],["stroke","anim"])
    def test_coverage(self):
        self.assertEqual(sg.skillgraph_coverage()["enforced"],6)
if __name__=="__main__": unittest.main()
