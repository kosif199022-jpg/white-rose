
import copy, hashlib, json, pathlib, unittest
H=lambda s: hashlib.sha256(s.encode()).hexdigest()
DEMO=pathlib.Path(__file__).resolve().parent.parent/"examples"/"msgqueue_demo.json"
def demo():
    d=json.loads(DEMO.read_text()); return d

from white_rose import msgqueue as mq
class T(unittest.TestCase):
    def bundle(self): return copy.deepcopy(demo()["bundle"])
    def test_good_ready_demo_sha(self):
        b=self.bundle(); p=mq.msgqueue_plan(b)
        self.assertTrue(p["ok"] and p["msgqueue_ready"])
        self.assertEqual(b["rendered"]["sha256"],demo()["compile_sha256"])
        self.assertEqual(p["facts"]["counts"]["approved"],1)
    def test_send_and_pii_block(self):
        b=self.bundle(); b["messages"][0]["send_enabled"]=True
        b["messages"][1]["recipient_label"]="+966 555 123 456"; b.pop("rendered")
        codes=[f["code"] for f in mq.msgqueue_plan(b)["findings"]]
        self.assertIn("msgqueue-send",codes); self.assertIn("msgqueue-drafts",codes)
    def test_approval_expiry_dedupe_block(self):
        b=self.bundle(); b["messages"][0]["approved_by"]="stranger"
        b["messages"][1]["idempotency_key"]="k1"; b["now"]="2026-12-13T00:00:00+03:00"; b.pop("rendered")
        codes=[f["code"] for f in mq.msgqueue_plan(b)["findings"]]
        for c in ("msgqueue-approval","msgqueue-dedupe","msgqueue-expiry"): self.assertIn(c,codes)
    def test_exports_handler(self):
        b=self.bundle()
        self.assertIn("send_enabled=false",mq.msgqueue_manifest_text(b["messages"],approvers=["owner"],now=b["now"]))
        r=mq.HANDLERS[mq.CAPABILITY]({"board":{"name":"x"},"licence":"contract-only","messages":b["messages"],"approvers":["owner"],"now":b["now"]})
        self.assertTrue(r["ok"] and r["mode"]=="measure")
    def test_coverage(self):
        self.assertEqual(mq.msgqueue_coverage()["enforced"],6)
if __name__=="__main__": unittest.main()
