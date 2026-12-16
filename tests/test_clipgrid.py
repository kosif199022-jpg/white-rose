"""اختبارات بوابة film.clipgrid (مصدر طويل لشورتات).

مقطع إثبات القلم الحي نفسه (clipgrid-demo: مصدر
1800 ثانية و5 مرشحين يُختار منهم a وc)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والجيدة
والسيئة (رخصة MIT ونشر غير معتمد) وSVG والبيان
وتصدير JSON/CSV وورقة PNG كلها مطابقة لملفات
إثبات القلم المنشورة. التحذيرية خاصة بالوردة
(تخطيط واحد لكل المختار؛ القلم لا تحذير عنده)
وموثّقة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import clipgrid, core

GOOD_SHA = "115d159378c5a2076f7d9a42a25b7f7ac34de61127e5dc0f06d217532aedf525"
BAD_SHA = "f015cb53f6fa1457b299a837a98c88ac09a801fec93e240edb81723e5d23df35"
WARN_SHA = "55ed7ba9a5fbd1563b2c38e835e4d40429a4d3b4827d05a19a6008ff5a713a75"
COMPILE_SHA = "feb9c3e2ae62f7daf3e144edb8b7385a496a7f3317d3e52b3466217233bce39b"
SVG_SHA = "8536921c"
MANIFEST_SHA = "c7d83932"
EXPORT_JSON_SHA = "f66dd7e9"
EXPORT_CSV_SHA = "41b2f79a"
PNG_SHA = "73c3e8d2ee2f51092c288dfced4cbbbd7a24f8025f7bc16538ccada0daacb5a9"


def words(start, text):
    out, t = [], start + 0.2
    for w in text.split():
        out.append({"w": w, "start_s": round(t, 2),
                    "end_s": round(t + 0.4, 2)})
        t += 0.5
    return out


CANDIDATES = [
    {"id": "a", "title": "Hook A", "start_s": 100,
     "end_s": 130, "hook": 92, "layout": "face-top",
     "caption_style": "bounce",
     "words": words(100, "this changes everything you know today")},
    {"id": "b", "title": "Overlap B", "start_s": 120,
     "end_s": 150, "hook": 88, "layout": "full-frame",
     "caption_style": "clean",
     "words": words(120, "overlapping moment")},
    {"id": "c", "title": "Hook C", "start_s": 300,
     "end_s": 340, "hook": 81, "layout": "caption-band",
     "caption_style": "hype",
     "words": words(300, "second strong moment lands here now")},
    {"id": "d", "title": "Weak D", "start_s": 500,
     "end_s": 530, "hook": 20, "layout": "grid-2x2",
     "caption_style": "clean",
     "words": words(500, "weak moment")},
    {"id": "e", "title": "Long E", "start_s": 600,
     "end_s": 700, "hook": 99, "layout": "blur-fill",
     "caption_style": "clean",
     "words": words(600, "too long moment")}]
POLICY = {"min_s": 10, "max_s": 60, "max_clips": 5,
          "min_hook": 50, "publish": True, "approved": True,
          "platforms": ["tiktok", "youtube-shorts"]}


def bundle(licence="contract-only", candidates=None,
           policy=None):
    candidates = copy.deepcopy(
        CANDIDATES if candidates is None else candidates)
    policy = copy.deepcopy(POLICY if policy is None else policy)
    return {"board": {"name": "clipgrid-demo"},
            "licence": licence, "title": "clipgrid-demo",
            "source_duration_s": 1800,
            "candidates": candidates, "policy": policy,
            "rendered": clipgrid.clipgrid_compile(
                "clipgrid-demo", 1800, candidates, policy),
            "status": "completed", "accepted": []}


def report_of(data):
    return clipgrid.clipgrid_report(clipgrid.clipgrid_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ClipgridCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = clipgrid.clipgrid_compile(
            "clipgrid-demo", 1800, copy.deepcopy(CANDIDATES),
            copy.deepcopy(POLICY))
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual([c["id"] for c in out["selected"]],
                         ["a", "c"])
        reasons = {r["id"]: r["reason"]
                   for r in out["rejected"]}
        self.assertEqual(reasons,
                         {"b": "overlaps-selected",
                          "d": "below-min-hook",
                          "e": "too-long"})
        self.assertTrue(out["stats"]["ship_ready"])

    def test_eight_layouts_tile_frame(self):
        self.assertEqual(len(clipgrid.CLIPGRID_LAYOUTS), 8)
        for layout in clipgrid.CLIPGRID_LAYOUTS:
            regions = clipgrid.clipgrid_layout_regions(
                layout, 540, 960)
            area = sum(r["w"] * r["h"] for r in regions)
            self.assertLessEqual(abs(area - 540 * 960),
                                 540 * 4, layout)
        _rows, chunks = clipgrid.clipgrid_caption_chunks(
            words(10, "one two three four five"), 10)
        self.assertEqual([c["words"] for c in chunks], [4, 1])

    def test_exports_proof(self):
        args = ("clipgrid-demo", 1800,
                copy.deepcopy(CANDIDATES),
                copy.deepcopy(POLICY))
        cases = (
            (clipgrid.clipgrid_svg_text, SVG_SHA),
            (clipgrid.clipgrid_manifest_text, MANIFEST_SHA),
            (clipgrid.clipgrid_export_json_text,
             EXPORT_JSON_SHA),
            (clipgrid.clipgrid_export_csv_text, EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_sheet(self):
        png = clipgrid.clipgrid_png_bytes(
            "clipgrid-demo", 1800, copy.deepcopy(CANDIDATES),
            copy.deepcopy(POLICY))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            clipgrid.clipgrid_compile("", 1800, CANDIDATES)
        with self.assertRaises(ValueError):
            clipgrid.clipgrid_compile("x", 0, CANDIDATES)
        with self.assertRaises(ValueError):
            clipgrid.clipgrid_compile("x", 1800, [])
        with self.assertRaises(ValueError):
            clipgrid.clipgrid_layout_regions("nope")
        with self.assertRaises(ValueError):
            clipgrid.clipgrid_layout_regions(
                "full-frame", 100, 100)

    def test_deepcopy_isolation(self):
        candidates = copy.deepcopy(CANDIDATES)
        snapshot = copy.deepcopy(candidates)
        clipgrid.clipgrid_compile(
            "clipgrid-demo", 1800, candidates,
            copy.deepcopy(POLICY))
        self.assertEqual(candidates, snapshot)


class ClipgridGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["clipgrid_ready"])

        bad = report_of(bundle(
            licence="MIT",
            policy=dict(POLICY, approved=False)))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        candidates = copy.deepcopy(CANDIDATES)
        candidates[2]["layout"] = "face-top"
        warn = report_of(bundle(candidates=candidates))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_none_selected_blocks(self):
        rep = report_of(bundle(
            candidates=[copy.deepcopy(CANDIDATES[3])]))
        self.assertIn("clipgrid-none-selected", rep["by_code"])

    def test_duplicate_ids_block(self):
        candidates = copy.deepcopy(CANDIDATES)
        candidates[1]["id"] = "a"
        rep = report_of(bundle(candidates=candidates))
        self.assertIn("clipgrid-duplicate-ids", rep["by_code"])

    def test_unknown_platform_blocks(self):
        rep = report_of(bundle(
            policy=dict(POLICY, platforms=["myspace"])))
        self.assertIn("clipgrid-publish-unapproved",
                      rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("clipgrid-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["clipgrid_verified"])

    def test_accepted_waiver(self):
        candidates = copy.deepcopy(CANDIDATES)
        candidates[2]["layout"] = "face-top"
        data = bundle(candidates=candidates)
        data["accepted"] = [{
            "code": "clipgrid-single-layout",
            "reason": "uniform look reviewed"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = clipgrid.clipgrid_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "selection", "layouts",
                          "captions", "hook", "policy",
                          "rendered", "ship"])

    def test_text_and_check(self):
        plan = clipgrid.clipgrid_plan(bundle())
        check = clipgrid.clipgrid_check(plan)
        self.assertTrue(check["ok"])
        text = clipgrid.clipgrid_text(plan)
        self.assertIn("clipgrid_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            clipgrid.clipgrid_check({})
        self.assertEqual(str(ctx.exception),
                         "not a clipgrid_plan dict")

    def test_handler_measure_and_declared(self):
        handler = clipgrid.HANDLERS["film.clipgrid"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["clipgrid_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = clipgrid.HANDLERS["film.clipgrid"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ClipgridRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.clipgrid", clipgrid.HANDLERS)
        self.assertIn("film.clipgrid", clipgrid.INFO)
        self.assertEqual(len(core.HANDLERS), 418)
        plan_dict = core.plan(
            "مصدر طويل شورتات clipgrid layouts hook policy")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.clipgrid", ids)

    def test_factory_binding(self):
        self.assertEqual(clipgrid.clipgrid_check.__name__,
                         "clipgrid_check")
        self.assertEqual(clipgrid.clipgrid_check.__module__,
                         "white_rose.clipgrid")
        self.assertIn("clipgrid_plan",
                      clipgrid.clipgrid_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/clipgrid_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 349)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["clipgrid_success"]),
                         GOOD_SHA)
        self.assertEqual(report_sha(demo["clipgrid_warnings"]),
                         WARN_SHA)
        self.assertEqual(report_sha(demo["clipgrid_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
