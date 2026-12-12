"""اختبارات بوابة film.clipchat (لحظات بردود الفعل).

مقطع إثبات القلم الحي نفسه (clipchat-demo: مصدر
1800 ثانية و5 مرشحين يُختار منهم b وc لأن b يتفوق
على a بردود الفعل)؛ حقائق الإثبات معاد إنتاجها
بالهاش: التجميع والجيدة والسيئة (رخصة MIT وتعديل
دردشة خاطئ) وSVG والبيان وتصدير JSON/CSV وورقة
PNG كلها مطابقة لملفات إثبات القلم المنشورة
(clipchat_report.json وclipchat_sheet.png).
التحذيرية خاصة بالوردة (بلا تعديل دردشة؛ القلم لا
تحذير عنده) وموثّقة. عدّاد core.HANDLERS وبحث
core.plan محذوفان هنا عمدًا: التسجيل المركزي عند
الوالد (349 حاليًا، 352 بعد الشرائح الثلاث) وdemo
يحمل 352 كما هو مخطط.
"""
import copy
import hashlib
import json
import unittest

from white_rose import clipchat

GOOD_SHA = "79159c20245e7893430eebcf23cba6e55c2f3bb8022d09218fa579aff71748bc"
BAD_SHA = "b3f9824b0a97432cd115369f7e5be169a142a8ef1910d14804535e8c5f49fc75"
WARN_SHA = "5bf4e705e4e30feadbb41907dd3c50a9cf220a7d890eef1400cb9e7a2f01ba48"
COMPILE_SHA = "726855dcfdc0fec59ef6bcfb9023231aaabc6b34158742d76c9adc8c3bc14fdd"
SVG_SHA = "7c8299db"
MANIFEST_SHA = "6166b192"
EXPORT_JSON_SHA = "26ffbcf7"
EXPORT_CSV_SHA = "daaaeb22"
PNG_SHA = "f70996644840bdbdd771b1eaa3da3029fa2194968a01dc08f9adf57ba9e7014b"


def pack(title):
    return {"cover": "cover-" + title + ".png",
            "title": title, "title_b": title + " (alt)",
            "description": "desc " + title,
            "question": "what would you do?",
            "hashtags": ["#shorts", "#clip"],
            "post_text": title + " #shorts"}


def rows():
    def row(rid, start, end, hook, laugh, loud, chat):
        mid = (start + end) / 2
        return {"id": rid, "start_s": start, "end_s": end,
                "signals": {"hook": hook,
                            "laughter": laugh,
                            "loud": loud, "chat": chat},
                "framing": "speaker",
                "keyframes": [
                    {"t_s": start, "cx": 0.5, "cy": 0.5,
                     "scale": 1.6},
                    {"t_s": mid, "cx": 0.55, "cy": 0.5,
                     "scale": 1.8},
                    {"t_s": end, "cx": 0.5, "cy": 0.45,
                     "scale": 1.6}],
                "segments": [
                    {"start_s": start, "end_s": start + 2,
                     "db": -60},
                    {"start_s": start + 2,
                     "end_s": end - 1, "db": -14},
                    {"start_s": end - 1, "end_s": end,
                     "db": -70}],
                "postpack": pack("Clip " + rid)}
    return [row("a", 100, 140, 90, 80, 70, 60),
            row("b", 120, 155, 95, 90, 90, 90),
            row("c", 300, 340, 80, 60, 50, 40),
            row("d", 500, 530, 20, 10, 10, 10),
            row("e", 600, 700, 99, 99, 99, 99)]


EDITS = [{"clip": "b", "ask": "tighten the captions"}]
POLICY = {"min_s": 10, "max_s": 60, "max_clips": 5,
          "min_score": 50}


def bundle(licence="contract-only", candidates=None,
           edits=None, policy=None):
    candidates = rows() if candidates is None else candidates
    edits = copy.deepcopy(EDITS if edits is None else edits)
    policy = copy.deepcopy(POLICY if policy is None else policy)
    return {"board": {"name": "clipchat-demo"},
            "licence": licence, "title": "clipchat-demo",
            "preset": "podcast", "source_duration_s": 1800,
            "candidates": candidates, "edits": edits,
            "policy": policy,
            "rendered": clipchat.clipchat_compile(
                "clipchat-demo", "podcast", 1800,
                candidates, edits, policy),
            "status": "completed", "accepted": []}


def report_of(data):
    return clipchat.clipchat_report(
        clipchat.clipchat_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ClipchatCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = clipchat.clipchat_compile(
            "clipchat-demo", "podcast", 1800, rows(),
            copy.deepcopy(EDITS), copy.deepcopy(POLICY))
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual([c["id"] for c in out["selected"]],
                         ["b", "c"])
        reasons = {r["id"]: r["reason"]
                   for r in out["rejected"]}
        self.assertEqual(reasons,
                         {"a": "overlaps-selected",
                          "d": "below-min-score",
                          "e": "too-long"})
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["dead_air_cut_s"], 6.0)
        self.assertEqual(out["edit_chain"][0]["prev"],
                         out["edit_base"])

    def test_score_camera_deadair_units(self):
        self.assertEqual(clipchat.clipchat_score(
            {"hook": 100, "laughter": 0, "loud": 0,
             "chat": 0}), 55.0)
        _rows, problems = clipchat.clipchat_camera_path(
            [{"t_s": 0, "cx": 0.5, "cy": 0.5, "scale": 2.0},
             {"t_s": 5, "cx": 0.95, "cy": 0.5, "scale": 2.0}])
        self.assertIn("camera-jump", problems)
        self.assertIn("crop-outside-frame", problems)
        acc = clipchat.clipchat_deadair(
            [{"start_s": 0, "end_s": 3, "db": -60},
             {"start_s": 3, "end_s": 10, "db": -12}], 0, 10)
        self.assertEqual(acc["kept_s"], 7)
        self.assertEqual(acc["cut_s"], 3)
        self.assertEqual(acc["problems"], [])
        self.assertEqual(len(clipchat.CLIPCHAT_PRESETS), 6)

    def test_exports_proof(self):
        args = ("clipchat-demo", "podcast", 1800, rows(),
                copy.deepcopy(EDITS), copy.deepcopy(POLICY))
        cases = (
            (clipchat.clipchat_svg_text, SVG_SHA),
            (clipchat.clipchat_manifest_text, MANIFEST_SHA),
            (clipchat.clipchat_export_json_text,
             EXPORT_JSON_SHA),
            (clipchat.clipchat_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_sheet(self):
        png = clipchat.clipchat_png_bytes(
            "clipchat-demo", "podcast", 1800, rows(),
            copy.deepcopy(EDITS), copy.deepcopy(POLICY))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            clipchat.clipchat_compile("", "podcast", 1800,
                                      rows())
        with self.assertRaises(ValueError):
            clipchat.clipchat_compile("x", "nope", 1800,
                                      rows())
        with self.assertRaises(ValueError):
            clipchat.clipchat_compile("x", "podcast", 0,
                                      rows())
        with self.assertRaises(ValueError):
            clipchat.clipchat_compile("x", "podcast", 1800,
                                      [])
        with self.assertRaises(ValueError):
            clipchat.clipchat_score({"hook": 101})
        with self.assertRaises(ValueError):
            clipchat.clipchat_camera_path([])
        with self.assertRaises(ValueError):
            clipchat.clipchat_deadair([], 0, 10)

    def test_deepcopy_isolation(self):
        candidates = rows()
        snapshot = copy.deepcopy(candidates)
        clipchat.clipchat_compile(
            "clipchat-demo", "podcast", 1800, candidates,
            copy.deepcopy(EDITS), copy.deepcopy(POLICY))
        self.assertEqual(candidates, snapshot)


class ClipchatGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["clipchat_ready"])

        bad = report_of(bundle(
            licence="MIT",
            edits=[{"clip": "zzz", "ask": "make it pop"}]))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)
        self.assertEqual(bad["warnings"], 0)

        warn = report_of(bundle(edits=[]))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("clipchat-no-chat-edits",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_none_selected_blocks(self):
        rep = report_of(bundle(candidates=[rows()[3]],
                               edits=[]))
        self.assertIn("clipchat-none-selected", rep["by_code"])

    def test_duplicate_ids_block(self):
        candidates = rows()
        candidates[1]["id"] = "a"
        rep = report_of(bundle(candidates=candidates))
        self.assertIn("clipchat-duplicate-ids", rep["by_code"])

    def test_bad_edit_blocks(self):
        rep = report_of(bundle(
            edits=[{"clip": "zzz", "ask": "x"}]))
        self.assertIn("clipchat-bad-edit", rep["by_code"])
        self.assertNotIn("clipchat-no-chat-edits",
                         rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("clipchat-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["clipchat_verified"])

    def test_accepted_waiver(self):
        data = bundle(edits=[])
        data["accepted"] = [{
            "code": "clipchat-no-chat-edits",
            "reason": "no chat review needed this round"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_accepted_unknown_and_no_reason(self):
        data = bundle()
        data["accepted"] = [{"code": "nope", "reason": "x"},
                            {"code": "clipchat-licence"}]
        rep = report_of(data)
        self.assertIn("clipchat-accept-unknown-code",
                      rep["by_code"])
        self.assertIn("clipchat-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = clipchat.clipchat_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "ranking", "framing",
                          "deadair", "postpack", "chatedits",
                          "rendered", "ship"])

    def test_text_and_check(self):
        plan = clipchat.clipchat_plan(bundle())
        check = clipchat.clipchat_check(plan)
        self.assertTrue(check["ok"])
        text = clipchat.clipchat_text(plan)
        self.assertIn("clipchat_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            clipchat.clipchat_check({})
        self.assertEqual(str(ctx.exception),
                         "not a clipchat_plan dict")

    def test_handler_measure_and_declared(self):
        handler = clipchat.HANDLERS["film.clipchat"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["clipchat_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = clipchat.HANDLERS["film.clipchat"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ClipchatRegistryTests(unittest.TestCase):
    def test_registered_in_module(self):
        # core.HANDLERS count / core.plan intentionally not
        # asserted: central registration is the parent's
        # step (349 now, 352 after the three slices).
        self.assertIn("film.clipchat", clipchat.HANDLERS)
        self.assertIn("film.clipchat", clipchat.INFO)

    def test_factory_binding(self):
        self.assertEqual(clipchat.clipchat_check.__name__,
                         "clipchat_check")
        self.assertEqual(clipchat.clipchat_check.__module__,
                         "white_rose.clipchat")
        self.assertIn("clipchat_plan",
                      clipchat.clipchat_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/clipchat_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 352)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["clipchat_success"]),
                         GOOD_SHA)
        self.assertEqual(report_sha(demo["clipchat_warnings"]),
                         WARN_SHA)
        self.assertEqual(report_sha(demo["clipchat_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
