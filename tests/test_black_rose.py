import unittest
from white_rose import core
core.execute_result=lambda n,p: core.execute(n,p)["result"]
class BlackRose(unittest.TestCase):
    def test_audit_break_and_duplicate(self):
        r=core.execute_result("finance.statement_audit_gate",{"opening":100,"closing":999,"today":"2026-12-13","lines":[
            {"date":"2026-12-01","debit":50,"credit":0,"balance":150,"ref":"1","desc":"بيع"},
            {"date":"2026-12-01","debit":50,"credit":0,"balance":150,"ref":"1","desc":"بيع"},
            {"date":"2026-12-02","debit":0,"credit":20,"balance":130,"ref":"2","desc":"سداد"}]})
        kinds={f["kind"] for f in r["findings"]}
        self.assertIn("duplicate_entry",kinds); self.assertIn("opening_closing_mismatch",kinds)
        self.assertFalse(r["ok"])
    def test_audit_clean(self):
        r=core.execute_result("finance.statement_audit_gate",{"opening":100,"closing":130,"today":"2026-12-13","lines":[
            {"date":"2026-12-01","debit":50,"credit":0,"balance":150,"ref":"1","desc":"بيع"},
            {"date":"2026-12-02","debit":0,"credit":20,"balance":130,"ref":"2","desc":"سداد"}]})
        self.assertTrue(r["ok"],r)
    def test_router(self):
        self.assertEqual(core.execute_result("think.request_router_gate",{"text":"سجل قيد تسوية"})["level"],3)
        self.assertEqual(core.execute_result("think.request_router_gate",{"text":"طابق الكشفين"})["level"],2)
        self.assertEqual(core.execute_result("think.request_router_gate",{"text":"كمل","prior_level":2})["level"],2)
        self.assertEqual(core.execute_result("think.request_router_gate",{"text":"سجل قيد","usage_fraction":0.97})["level"],1)
    def test_plan(self):
        names=[x["id"] for x in core.plan("دقق كشف حساب الوردة السوداء")["steps"]] if isinstance(core.plan("دقق كشف حساب الوردة السوداء"),dict) else []
        self.assertIn("finance.statement_audit_gate",names)
if __name__=="__main__": unittest.main()
