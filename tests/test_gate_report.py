"""اختبارات جسم تقرير البوابة المشترك (تدقيق
2026-12-10 مقابل شريحة القلم gate-report audit
collapse 79 reports into _gate_report حتى
57d5f77): 51 جسم ``*_report`` مطابقًا عبر وحدات
البوابات طُوي في ``gate_report`` المشترك،
والتقارير ذات الحقول الخاصة بقيت منفصلة."""
import pathlib
import unittest

from white_rose import feedback, gate_report, openscreen, scatter, vad_gate


class GateReportTests(unittest.TestCase):
    def test_counts_and_text_synthetic(self):
        def check(plan):
            return {"ok": False, "errors": 2, "warnings": 1,
                    "findings": [{"code": "a"}, {"code": "a"},
                                 {"code": "b"}]}
        out = gate_report.gate_report(
            check, lambda plan: "txt:" + plan, "dawn")
        self.assertEqual(out["by_code"], {"a": 2, "b": 1})
        self.assertEqual(out["text"], "txt:dawn")
        self.assertEqual(out["errors"], 2)

    def test_feedback_delegate_exact(self):
        bundle = {"film": {"name": "dawn-feedback"},
                  "licence": "GPL-3.0",
                  "canvas": {"width": 720, "height": 1280},
                  "items": [], "resolutions": [],
                  "status": "completed", "accepted": []}
        bundle["rendered"] = feedback.feedback_compile(
            bundle["canvas"], [], [])
        report = feedback.feedback_report(
            feedback.feedback_plan(bundle))
        self.assertEqual(report["by_code"],
                         {"feedback-licence": 1,
                          "feedback-none": 1})
        self.assertIn("BLOCKED", report["text"])

    def test_scatter_delegate_exact(self):
        bundle = {"film": {"name": "dawn-scatter"},
                  "licence": "MIT",
                  "canvas": {"width": 720, "height": 1280},
                  "count": 10, "seed": 7,
                  "status": "completed", "accepted": []}
        bundle["rendered"] = scatter.scatter_compile(
            bundle["canvas"], count=10, seed=7)
        report = scatter.scatter_report(
            scatter.scatter_plan(bundle))
        self.assertEqual(report["by_code"],
                         {"scatter-no-exclusions": 1})
        self.assertIn("SHIPS", report["text"])

    def test_single_implementation(self):
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count("return _gate_report(")
        self.assertEqual(delegates, 66)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count('by_code[finding["code"]]'), 1)

    def test_gate_text_synthetic(self):
        def check(plan):
            return {"ok": False, "errors": 1,
                    "warnings": 1, "demo_ready": False,
                    "findings": [
                        {"code": "a", "message": "m1"},
                        {"code": "b", "message": "m2"}]}
        self.assertEqual(
            gate_report.gate_text("demo", check, {}),
            "demo: 1 error(s), 1 warning(s), "
            "demo_ready=False — BLOCKED\n"
            "[a] m1\n[b] m2")

    def test_gate_text_single_implementation(self):
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count("return _gate_text(")
        self.assertEqual(delegates, 72)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count('error(s), %d warning(s)'), 1)
        self.assertEqual(
            shared.count('result[kind + "_ready"]'), 1)

    def test_gate_plan_synthetic(self):
        def normalise(d):
            return {"kind": "unset", "value": d["value"]}
        def evaluate(plan):
            findings = [{"code": "x", "severity": "warning"}]
            return findings, [], True, True, {"n": 1}
        out = gate_report.gate_plan(
            "demo", normalise, evaluate, {"value": 7})
        self.assertEqual(out["kind"], "demo")
        self.assertEqual(out["errors"], 0)
        self.assertEqual(out["warnings"], 1)
        self.assertTrue(out["ok"])
        self.assertTrue(out["demo_ready"])
        self.assertTrue(out["demo_verified"])
        self.assertEqual(out["facts"], {"n": 1})
        self.assertEqual(out["value"], 7)

    def test_gate_plan_ready_prefix(self):
        # vad gate: kind vad_gate, ready key vad_ready.
        plan = vad_gate.vad_plan(
            {"film": {"name": "dawn"},
             "source": {"audio": "a.wav"},
             "measured": None, "accepted": []})
        self.assertEqual(plan["kind"], "vad_gate")
        self.assertIn("vad_ready", plan)
        self.assertIn("vad_verified", plan)
        self.assertNotIn("vad_gate_ready", plan)

    def test_gate_plan_single_implementation(self):
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count("return _gate_plan(")
        self.assertEqual(delegates, 62)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("normalised.update({"), 1)

    def test_gate_check_synthetic(self):
        def evaluate(plan):
            return ([{"code": "x", "severity": "warning"}],
                    [], True, True, {"n": 1})
        out = gate_report.gate_check(
            "demo", "a", evaluate,
            lambda: {"enforced": 6}, {"kind": "demo"})
        self.assertTrue(out["ok"])
        self.assertEqual(out["warnings"], 1)
        self.assertTrue(out["demo_ready"])
        self.assertTrue(out["demo_verified"])
        self.assertEqual(out["coverage"], {"enforced": 6})
        with self.assertRaises(ValueError) as ctx:
            gate_report.gate_check(
                "demo", "a", evaluate, lambda: {},
                {"kind": "other"})
        self.assertEqual(str(ctx.exception),
                         "not a demo_plan dict")

    def test_gate_check_delegate_exact(self):
        plan = openscreen.openscreen_plan(
            {"board": {"name": "dawn-edit"},
             "licence": "MIT", "title": "dawn-edit",
             "clips": [], "accepted": []})
        result = openscreen.openscreen_check(plan)
        self.assertIn("openscreen-invalid-input",
                      [f["code"] for f in result["findings"]])
        with self.assertRaises(ValueError) as ctx:
            openscreen.openscreen_check({"kind": "autokast"})
        self.assertEqual(str(ctx.exception),
                         "not an openscreen_plan dict")

    def test_gate_check_ready_prefix(self):
        # vad gate: kind vad_gate, ready key vad_ready,
        # plan message vad_plan.
        plan = vad_gate.vad_plan(
            {"film": {"name": "dawn"},
             "source": {"audio": "a.wav"},
             "measured": None, "accepted": []})
        result = vad_gate.vad_check(plan)
        self.assertIn("vad_ready", result)
        self.assertIn("vad_verified", result)
        with self.assertRaises(ValueError) as ctx:
            vad_gate.vad_check({"kind": "other"})
        self.assertEqual(str(ctx.exception),
                         "not a vad_plan dict")

    def test_gate_check_single_implementation(self):
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count("return _gate_check(")
        self.assertEqual(delegates, 64)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count('"coverage": coverage()}'), 1)

    def test_no_capability_registered(self):
        self.assertFalse(hasattr(gate_report, "HANDLERS"))
        self.assertFalse(hasattr(gate_report, "INFO"))


if __name__ == "__main__":
    unittest.main()
