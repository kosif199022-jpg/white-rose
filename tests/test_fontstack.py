"""اختبارات بوابة مكدّس الخطوط البديلة film.fontstack
(دلتا القلم بعد a71b747 حتى 183f14a)."""

import copy
import hashlib
import json
import unittest

from white_rose import core, fontstack
from white_rose.font_qa import font_qa_required

TEXTS = ["اللَّهُمَّ اشْرَحْ لِي صَدْرِي ★",
         "وَيَسِّرْ لِي أَمْرِي ☾ ♥"]
SHAPING = ["init", "medi", "fina", "mark", "mkmk"]
# هاش حالة القلم الجيدة في proof ‏film_fontstack_runs.json:
# مدخلات الـproof المنشورة (نصان، Amiri يغطي كل المطلوب عدا
# ★/☾/♥، Symbols يغطيها) تعيد إنتاجه حرفيًا في الوردة.
PEN_GOOD_SHA = ("e6da681dac98f61db7ca89bdc22c6c82972a373b25353"
                "fe074494e62cf0ca437")


def fonts(extra=(), primary_features=None, texts=None):
    required = font_qa_required(texts or TEXTS)
    return [
        {"family": "Amiri",
         "present": [c for c in required
                     if c not in (0x2605, 0x263E, 0x2665)],
         "features": (list(SHAPING)
                      if primary_features is None
                      else primary_features)},
        {"family": "Symbols",
         "present": [ord(c) for c in "★☾♥ "],
         "features": []},
    ] + list(extra)


def bundle(font_list=None, texts=None, measured=None,
           film=None, **over):
    font_list = fonts() if font_list is None else font_list
    texts = list(TEXTS) if texts is None else texts
    if measured is None:
        measured = fontstack.font_stack_resolve(font_list, texts)
    base = {"film": film or {"name": "dua-reel-v3"},
            "source": {"fonts": font_list, "texts": texts},
            "measured": measured}
    base.update(over)
    return base


def bad_bundle():
    texts = ["اللَّهُمَّ ★★★★★★ 🕌"]
    required = font_qa_required(texts)
    font_list = [
        {"family": "Fake Arabic",
         "present": [c for c in required
                     if c not in (0x2605, 0x1F54C)],
         "features": []},
        {"family": "Symbols",
         "present": [ord(c) for c in "★ "], "features": []}]
    measured = copy.deepcopy(
        fontstack.font_stack_resolve(font_list, texts))
    measured["lines"][0]["runs"].insert(
        0, {"font": 1, "text": "َ", "clusters": 1})
    measured["sha256"] = "0" * 64
    measured["status"] = "failed"
    return bundle(font_list=font_list, texts=texts,
                  measured=measured, film={"name": ""})


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class ResolveTests(unittest.TestCase):
    def test_pen_reference_reproduced_exactly(self):
        m = fontstack.font_stack_resolve(fonts(), TEXTS)
        self.assertEqual((m["required"], m["covered"]), (22, 22))
        self.assertEqual(m["tofu"], [])
        self.assertEqual(m["fallback_chars"], 3)
        self.assertEqual(m["fallback_ratio"], 0.052632)
        self.assertEqual(m["total_chars"], 57)
        self.assertEqual(m["max_runs"], 4)
        self.assertEqual(
            [(p["family"], p["clusters"], p["chars"])
             for p in m["per_font"]],
            [("Amiri", 33, 54), ("Symbols", 3, 3)])
        self.assertEqual(m["per_font"][0]["arabic_clusters"], 25)
        self.assertEqual(m["per_font"][0]["mark_clusters"], 18)
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)

    def test_clusters_never_split(self):
        font_list = [
            {"family": "BaseOnly",
             "present": [ord("ب"), ord(" ")], "features": []},
            {"family": "Full",
             "present": [ord("ب"), 0x064E, ord(" ")],
             "features": list(SHAPING)}]
        m = fontstack.font_stack_resolve(font_list, ["بَ ب"])
        runs = m["lines"][0]["runs"]
        self.assertEqual(runs[0], {"font": 1, "text": "بَ",
                                   "clusters": 1})
        self.assertEqual(runs[1], {"font": 0, "text": " ب",
                                   "clusters": 2})
        self.assertEqual(m["tofu"], [])

    def test_split_coverage_is_still_tofu(self):
        font_list = [{"family": "A", "present": [ord("ب")],
                      "features": []},
                     {"family": "B", "present": [0x064E],
                      "features": []}]
        m = fontstack.font_stack_resolve(font_list, ["بَ"])
        self.assertEqual(m["tofu"], ["U+0628", "U+064E"])
        self.assertEqual(m["lines"][0]["runs"][0]["font"], -1)
        self.assertEqual(m["covered"], 0)

    def test_control_chars_skipped(self):
        m = fontstack.font_stack_resolve(
            [{"family": "A", "present": [ord("ب")],
              "features": []}], ["ب\nب"])
        self.assertEqual(m["total_chars"], 2)
        self.assertEqual(m["required"], 1)

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            fontstack.font_stack_resolve([], ["x"])
        with self.assertRaises(ValueError):
            fontstack.font_stack_resolve(
                [{"family": "A", "present": [65]}], [])
        with self.assertRaises(ValueError):
            fontstack.font_stack_resolve(
                [{"family": "", "present": [65]}], ["A"])
        with self.assertRaises(ValueError):
            fontstack.font_stack_resolve(
                [{"family": "A", "present": [True]}], ["A"])
        with self.assertRaises(ValueError):
            fontstack.font_stack_resolve(
                [{"family": "A", "present": [0x110000]}], ["A"])
        with self.assertRaises(ValueError):
            fontstack.font_stack_resolve(
                [{"family": "A"}], ["A"])
        with self.assertRaises(ValueError):
            fontstack.font_stack_resolve(
                [{"family": "A", "present": [65]}], [65])


class GateTests(unittest.TestCase):
    def test_good_plan_ready(self):
        plan = fontstack.fontstack_plan(bundle())
        result = fontstack.fontstack_check(plan)
        self.assertTrue(result["ok"])
        self.assertEqual((result["errors"],
                          result["warnings"]), (0, 0))
        self.assertTrue(result["fontstack_ready"])
        self.assertTrue(result["complete"])
        self.assertTrue(result["fontstack_verified"])
        self.assertEqual(result["facts"]["covered"], 22)
        self.assertEqual(result["facts"]["sha256"], PEN_GOOD_SHA)
        self.assertEqual(result["coverage"]["enforced"], 6)

    def test_bad_codes_match_pen(self):
        result = fontstack.fontstack_check(
            fontstack.fontstack_plan(bad_bundle()))
        self.assertEqual(set(codes(result)), {
            "fontstack-film-unnamed", "fontstack-tofu",
            "fontstack-cluster-split",
            "fontstack-shaping-missing",
            "fontstack-marks-missing",
            "fontstack-fallback-heavy",
            "fontstack-measured-mismatch",
            "fontstack-sha-mismatch",
            "fontstack-output-failed"})
        self.assertEqual(result["errors"], 9)
        self.assertFalse(result["fontstack_ready"])
        facts = result["facts"]
        self.assertEqual((facts["required"], facts["covered"]),
                         (10, 9))
        self.assertEqual(facts["tofu"], ["U+1F54C"])
        self.assertEqual(facts["fallback_ratio"], 0.315789)
        self.assertEqual(facts["fallback_chars"], 6)
        self.assertEqual(facts["total_chars"], 19)
        self.assertEqual(facts["max_runs"], 4)

    def test_warn_unused_font(self):
        extra = [{"family": "Latin Display",
                  "present": [ord(c) for c in "ABC "],
                  "features": []}]
        result = fontstack.fontstack_check(
            fontstack.fontstack_plan(
                bundle(font_list=fonts(extra=extra))))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(codes(result),
                         ["fontstack-unused-font"])
        self.assertFalse(result["fontstack_ready"])
        self.assertEqual(result["facts"]["unused_fonts"],
                         ["Latin Display"])

    def test_fallback_noticeable_and_deep_stack(self):
        # بدائل 15% تقريبًا: تحذير لا خطأ.
        texts = ["ببببببببب ★★"]
        required = font_qa_required(texts)
        font_list = [
            {"family": "Amiri",
             "present": [c for c in required if c != 0x2605],
             "features": list(SHAPING)},
            {"family": "Symbols",
             "present": [0x2605, 32], "features": []}]
        result = fontstack.fontstack_check(
            fontstack.fontstack_plan(
                bundle(font_list=font_list, texts=texts)))
        self.assertIn("fontstack-fallback-noticeable",
                      codes(result))
        self.assertEqual(result["errors"], 0)
        # مكدّس أعمق من 4: تحذير عمق.
        extra = [{"family": "Extra%d" % i,
                  "present": [ord("A") + i], "features": []}
                 for i in range(3)]
        deep = fontstack.fontstack_check(
            fontstack.fontstack_plan(
                bundle(font_list=fonts(extra=extra))))
        self.assertIn("fontstack-stack-deep", codes(deep))

    def test_undeclared_and_invalid(self):
        result = fontstack.fontstack_check(
            fontstack.fontstack_plan(
                {"film": {}, "source": {}, "measured": {}}))
        self.assertIn("fontstack-film-unnamed", codes(result))
        self.assertIn("fontstack-stack-undeclared",
                      codes(result))
        self.assertIn("fontstack-no-texts", codes(result))
        self.assertIn("fontstack-status-unknown", codes(result))
        self.assertFalse(result["complete"])
        invalid = fontstack.fontstack_check(
            fontstack.fontstack_plan(bundle(
                font_list=[{"family": "A"}],
                measured={"status": "completed"})))
        self.assertIn("fontstack-stack-invalid", codes(invalid))

    def test_tamper_and_accepted(self):
        base = bundle()
        base["measured"] = copy.deepcopy(base["measured"])
        base["measured"]["sha256"] = "0" * 64
        result = fontstack.fontstack_check(
            fontstack.fontstack_plan(base))
        self.assertEqual(set(codes(result)),
                         {"fontstack-sha-mismatch"})
        base["accepted"] = [{
            "code": "fontstack-sha-mismatch",
            "reason": "pin refreshed next run"}]
        waived = fontstack.fontstack_check(
            fontstack.fontstack_plan(base))
        self.assertTrue(waived["ok"])
        self.assertEqual(waived["waived"],
                         ["fontstack-sha-mismatch"])
        # الإعفاء لا يعيد التحقق: الجاهزية تبقى مسحوبة.
        self.assertFalse(waived["fontstack_ready"])
        base["accepted"] = [{"code": "nope", "reason": "x"}]
        bad = fontstack.fontstack_check(
            fontstack.fontstack_plan(base))
        self.assertIn("fontstack-accept-unknown-code",
                      codes(bad))
        base["accepted"] = [{
            "code": "fontstack-sha-mismatch", "reason": ""}]
        no_reason = fontstack.fontstack_check(
            fontstack.fontstack_plan(base))
        self.assertIn("fontstack-accept-no-reason",
                      codes(no_reason))

    def test_plan_rederived_not_trusted(self):
        plan = fontstack.fontstack_plan(bundle())
        plan["findings"] = []
        plan["fontstack_ready"] = True
        plan["measured"] = dict(plan["measured"],
                                sha256="0" * 64)
        result = fontstack.fontstack_check(plan)
        self.assertIn("fontstack-sha-mismatch", codes(result))
        self.assertFalse(result["fontstack_ready"])
        with self.assertRaises(ValueError):
            fontstack.fontstack_check({"kind": "rawi"})

    def test_report_text_coverage_constants(self):
        report = fontstack.fontstack_report(
            fontstack.fontstack_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("fontstack_ready=True", report["text"])
        self.assertIn("SHIPS", report["text"])
        bad_text = fontstack.fontstack_text(
            fontstack.fontstack_plan(bad_bundle()))
        self.assertIn("BLOCKED", bad_text)
        cov = fontstack.fontstack_coverage()
        self.assertEqual((cov["total"], cov["enforced"]), (6, 6))
        self.assertEqual(cov["guarantees"],
                         ["declared", "coverage", "clusters",
                          "shaping", "budget", "output"])
        self.assertEqual(cov["pipeline"][-1]["stage"], "render")
        self.assertEqual(cov["pipeline"][-1]["status"], "new")
        self.assertEqual(fontstack.FONTSTACK_STATUSES,
                         ("completed", "failed"))
        self.assertLess(fontstack.FONTSTACK_FALLBACK_WARN,
                        fontstack.FONTSTACK_FALLBACK_MAX)


class RegistrationTests(unittest.TestCase):
    def test_registered_164(self):
        self.assertIn("film.fontstack", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 362)

    def test_plan_trigger(self):
        steps = core.plan("fontstack مكدس خطوط توفو")["steps"]
        self.assertIn("film.fontstack",
                      [s["id"] for s in steps])

    def test_handler_resolve_mode(self):
        out = core.execute("film.fontstack", {
            "film": {"name": "dua-reel-v3"},
            "fonts": fonts(), "texts": TEXTS})["result"]
        self.assertEqual(out["mode"], "resolve")
        self.assertTrue(out["fontstack_ready"])
        self.assertEqual(out["facts"]["sha256"], PEN_GOOD_SHA)
        self.assertEqual(len(out["lines"]), 2)

    def test_handler_declared_mode_and_bad_payload(self):
        out = core.execute("film.fontstack", bundle())["result"]
        self.assertEqual(out["mode"], "declared")
        with self.assertRaises(ValueError):
            core.execute("film.fontstack", {"film": {}})

    def test_demo_json_hash(self):
        with open("examples/fontstack_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 161)
        self.assertTrue(
            demo["fontstack_success"]["fontstack_ready"])
        self.assertEqual(
            demo["fontstack_success"]["facts"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(demo["fontstack_warnings"]["warnings"], 1)
        self.assertEqual(demo["fontstack_failure"]["errors"], 9)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
