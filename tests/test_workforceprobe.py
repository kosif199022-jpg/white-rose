
import copy, hashlib, json, pathlib, unittest
H=lambda s: hashlib.sha256(s.encode()).hexdigest()
DEMO=pathlib.Path(__file__).resolve().parent.parent/"examples"/"workforceprobe_demo.json"
def demo():
    d=json.loads(DEMO.read_text()); return d

from white_rose import workforceprobe as w
class T(unittest.TestCase):
    def bundle(self): return copy.deepcopy(demo()["bundle"])
    def test_good_ready_and_demo_sha(self):
        b=self.bundle(); p=w.workforceprobe_plan(b)
        self.assertTrue(p["ok"] and p["workforceprobe_ready"])
        self.assertEqual(b["rendered"]["sha256"],demo()["compile_sha256"])
        self.assertEqual(w.workforceprobe_check(p)["facts"]["verified"],3)
    def test_fallback_and_copyleft_embedded_block(self):
        b=self.bundle(); b["receipts"][0]["fallback"]=True
        b["receipts"][1]["embedded"]=True; b.pop("rendered")
        codes=[f["code"] for f in w.workforceprobe_plan(b)["findings"]]
        self.assertIn("workforceprobe-fallback",codes)
        self.assertIn("workforceprobe-scope",codes)
    def test_totals_and_honesty_block(self):
        b=self.bundle(); b["totals"]["catalog"]=172
        b["receipts"][3]["reason"]=""; b.pop("rendered")
        codes=[f["code"] for f in w.workforceprobe_plan(b)["findings"]]
        self.assertIn("workforceprobe-totals",codes)
        self.assertIn("workforceprobe-honesty",codes)
    def test_at_exports_handler_waiver(self):
        b=self.bundle()
        self.assertEqual(w.workforceprobe_at(b["receipts"],"NodeBox")["points"],33)
        with self.assertRaises(ValueError): w.workforceprobe_at(b["receipts"],"Nope")
        self.assertIn("CindyScript",w.workforceprobe_export_csv_text(b["receipts"]))
        self.assertTrue(w.workforceprobe_png_bytes(b["receipts"]).startswith(b"\x89PNG"))
        self.assertIn("<svg",w.workforceprobe_svg_text(b["receipts"]))
        r=w.HANDLERS[w.CAPABILITY]({"board":{"name":"x"},"licence":"contract-only","receipts":b["receipts"]})
        self.assertEqual(r["mode"],"measure"); self.assertTrue(r["ok"])
        b["licence"]="MIT"; b["accepted"]=[{"code":"workforceprobe-licence","reason":"owner waiver"}]
        self.assertIn("workforceprobe-licence",w.workforceprobe_plan(b)["waived"])
    def test_coverage(self):
        c=w.workforceprobe_coverage(); self.assertEqual(c["total"],c["enforced"])
if __name__=="__main__": unittest.main()
