"""اختبارات بوابة film.rowsheet (استخراج إطارات
صف وضعيات).

مقطع إثبات القلم الحي نفسه (دلتا c234ca9،
row_extract_report.json: ورقة 320x120 على مفتاح
(0,200,0) و4 وضعيات bob/arm وبقع seed 7 عدد 26
بحجم 2x2؛ مفتاح مكتشف [0,200,0] وإطارات 4
وصناديق [[17,32,58,105],[95,29,136,102],
[173,32,214,105],[251,29,292,102]] وحبر
[1662,1654,1672,1654] وبقع مسقطة 18/72px وأطلس
174x77 وحبر أطلس 6642 وشفافية 0.5043 وهاش أطلس
365c3bdc...)؛ حقائق الإثبات كلها معاد إنتاجها
بالهاش بما فيها أطلس PNG حرفيًا وبيان
frame_layout. السيئة رخصة Apache-2.0 ومصيّر
سحابي، والتحذيرية خاصة بالوردة (merge_gap رخو؛
القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import rowsheet

GOOD_SHA = "a9d8afc3dd3ba0a1a47faf6c63586b8c921999474596a8bd28218fe94ce4dac5"
BAD_SHA = "81aa2c2e01aa60e06fbc8fe085cbfabf3fa1c8deadfd10d4c996ac6cee26fcc3"
WARN_SHA = "0b5aa1630cac69d6f3d594ee101d1be3a9b3d5ec552f8502014d8bd5dc5a09ab"
COMPILE_SHA = "144cb1fd61d186fa6d3e29f46cc00d300b6c6927a54fa61069c8d2be82085e3a"
MANIFEST_SHA = "c7d304e2"
EXPORT_JSON_SHA = "59c5839a"
EXPORT_CSV_SHA = "45d87e84"
SPEC_SHA = "3306866b"
ATLAS_PNG_SHA = "365c3bdc2db08b361539fd51b0650aae627937db43b0f6b8fdc8390ca6fc942c"
PEN_BOXES = [[17, 32, 58, 105], [95, 29, 136, 102],
             [173, 32, 214, 105], [251, 29, 292, 102]]
PEN_INK = [1662, 1654, 1672, 1654]


def bundle(mutate=None):
    data = copy.deepcopy(rowsheet.rowsheet_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = rowsheet.rowsheet_measure(data)
        data["outputs"] = rowsheet.rowsheet_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = rowsheet._rowsheet_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_merge(data):
    data["extract"]["merge_gap"] = 24


def report_of(data):
    return rowsheet.rowsheet_report(
        rowsheet.rowsheet_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def small_bundle(rects, merge_gap=3, align="feet",
                 specks=None):
    data = bundle()
    data["sheet"] = {"w": 140, "h": 80, "key": [0, 200, 0],
                     "rects": rects,
                     "specks": specks or {"count": 0}}
    data["extract"]["merge_gap"] = merge_gap
    data["atlas"]["align"] = align
    return data


class RowsheetCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["frames"], 4)
        self.assertEqual(out["dropped_specks"], 18)
        self.assertEqual((out["atlas_w"], out["atlas_h"]),
                         (174, 77))

    def test_measure_proof(self):
        m = rowsheet.rowsheet_measure(bundle())
        self.assertEqual((m["sheet_w"], m["sheet_h"]),
                         (320, 120))
        self.assertEqual((m["key_r"], m["key_g"], m["key_b"]),
                         (0, 200, 0))
        self.assertEqual(m["frames"], 4)
        self.assertEqual((m["ink_min"], m["ink_max"],
                          m["ink_total"]),
                         (1654, 1672, 6642))
        self.assertEqual((m["dropped_specks"],
                          m["dropped_px"]), (18, 72))
        self.assertEqual((m["box_w_max"], m["box_h_max"]),
                         (41, 73))
        self.assertEqual((m["atlas_w"], m["atlas_h"],
                          m["atlas_ink"]), (174, 77, 6642))
        self.assertEqual(m["transparent_x10000"], 5043)
        self.assertEqual(m["spill_max"], 0)
        for flag in ("key_ok", "alpha_ok", "speck_ok",
                     "split_ok", "trim_ok", "feet_ok"):
            self.assertEqual(m[flag], 1, flag)

    def test_extract_proof(self):
        result = rowsheet.rowsheet_extract(bundle())
        self.assertEqual(result["key"], [0, 200, 0])
        self.assertEqual(result["boxes"], PEN_BOXES)
        self.assertEqual(result["ink"], PEN_INK)
        self.assertEqual((result["dropped_specks"],
                          result["dropped_px"]), (18, 72))
        for frame, box in zip(result["frames"], PEN_BOXES):
            self.assertEqual(len(frame), box[3] - box[1])
            self.assertEqual(len(frame[0]), box[2] - box[0])

    def test_key_detect_and_keying_alpha(self):
        data = bundle()
        sheet = rowsheet.rowsheet_sheet_pixels(data)
        self.assertEqual((len(sheet[0]), len(sheet)),
                         (320, 120))
        self.assertEqual(sheet[0][0], (0, 200, 0))
        self.assertEqual(sheet[-1][-1], (0, 200, 0))
        # مفتاح معلن في extract يغلب الاكتشاف، وبلا
        # إعلان يُكتشف من الزوايا حتى لو اختلف عن
        # مفتاح الرسم المعلن.
        declared = bundle()
        declared["extract"]["key"] = [0, 200, 0]
        self.assertEqual(
            rowsheet.rowsheet_extract(declared)["boxes"],
            PEN_BOXES)
        frame = rowsheet.rowsheet_extract(data)["frames"][0]
        alphas = {px[3] for row in frame for px in row}
        self.assertEqual(alphas, {0, 255})
        key_px = [px for row in frame for px in row
                  if px[3] == 0 and px[0] == 0 and px[2] == 0]
        self.assertTrue(key_px)
        # despill: أخضر المفتاح (0,200,0) خُفض إلى 100.
        self.assertTrue(all(px[1] == 100 for px in key_px))

    def test_speck_drop(self):
        data = small_bundle(
            [{"box": [20, 20, 50, 60], "fill": [122, 36, 48]}],
            specks={"size": 2, "points": [[90, 10], [110, 60],
                                          [30, 30]]})
        result = rowsheet.rowsheet_extract(data)
        self.assertEqual(len(result["frames"]), 1)
        self.assertEqual(result["dropped_specks"], 2)
        self.assertEqual(result["dropped_px"], 8)
        self.assertEqual(result["boxes"], [[20, 20, 51, 61]])
        # بلا إسقاط (min_component=1) البقع إطارات.
        data["extract"]["min_component"] = 1
        result = rowsheet.rowsheet_extract(data)
        self.assertEqual(len(result["frames"]), 3)
        self.assertEqual(result["dropped_specks"], 0)

    def test_merge_gap_detached_prop(self):
        rects = [{"box": [20, 20, 40, 60],
                  "fill": [122, 36, 48]},
                 {"box": [45, 20, 55, 30],
                  "fill": [232, 190, 160]}]
        # فجوة 4 أعمدة فارغة: merge_gap=4 يجسرها فلا
        # تصير الأداة المنفصلة إطارًا، و3 يقسمها.
        bridged = rowsheet.rowsheet_extract(
            small_bundle(rects, merge_gap=4))
        self.assertEqual(len(bridged["frames"]), 1)
        self.assertEqual(bridged["boxes"], [[20, 20, 56, 61]])
        split = rowsheet.rowsheet_extract(
            small_bundle(rects, merge_gap=3))
        self.assertEqual(len(split["frames"]), 2)
        # قبعة فوق الرأس بنفس الأعمدة تبقى إطارًا واحدًا.
        hat = [{"box": [20, 30, 40, 60],
                "fill": [122, 36, 48]},
               {"box": [24, 10, 36, 16],
                "fill": [60, 60, 70]}]
        result = rowsheet.rowsheet_extract(small_bundle(hat))
        self.assertEqual(len(result["frames"]), 1)
        self.assertEqual(result["boxes"], [[20, 10, 41, 61]])

    def test_trim_and_atlas_feet_line(self):
        data = bundle()
        result = rowsheet.rowsheet_extract(data)
        for frame in result["frames"]:
            borders = (frame[0], frame[-1],
                       [row[0] for row in frame],
                       [row[-1] for row in frame])
            for border in borders:
                self.assertTrue(any(px[3] > 16
                                    for px in border))
        atlas = rowsheet.rowsheet_atlas_pixels(data)
        manifest = rowsheet.rowsheet_atlas_manifest(data)
        bottoms = []
        for cell in manifest["frame_layout"]["idle"]:
            rows = [y for y, row in enumerate(atlas)
                    for x in range(cell["x"],
                                   cell["x"] + cell["w"])
                    if row[x][3] > 16]
            bottoms.append(max(rows))
        self.assertEqual(len(set(bottoms)), 1)
        self.assertEqual(bottoms[0], 74)
        # محاذاة قمم: إطاران مختلفا الارتفاع يشاركان
        # خط القمة لا خط الأقدام.
        rects = [{"box": [10, 30, 30, 70],
                  "fill": [122, 36, 48]},
                 {"box": [60, 10, 80, 70],
                  "fill": [60, 60, 70]}]
        top = small_bundle(rects, align="top")
        self.assertEqual(
            rowsheet.rowsheet_measure(top)["feet_ok"], 1)
        feet = small_bundle(rects, align="feet")
        self.assertEqual(
            rowsheet.rowsheet_measure(feet)["feet_ok"], 1)

    def test_atlas_manifest_proof(self):
        manifest = rowsheet.rowsheet_atlas_manifest(bundle())
        self.assertEqual(manifest, {
            "sheet_w": 174, "sheet_h": 77, "cell_w": 41,
            "cell_h": 73, "padding": 2,
            "frame_layout": {"idle": [
                {"frame": 0, "x": 2, "y": 2, "w": 41,
                 "h": 73},
                {"frame": 1, "x": 45, "y": 2, "w": 41,
                 "h": 73},
                {"frame": 2, "x": 88, "y": 2, "w": 41,
                 "h": 73},
                {"frame": 3, "x": 131, "y": 2, "w": 41,
                 "h": 73}]},
            "state": "idle", "align": "feet"})

    def test_exports_proof(self):
        data = bundle()
        pairs = (
            (rowsheet.rowsheet_manifest_text(data),
             MANIFEST_SHA),
            (rowsheet.rowsheet_export_json_text(data),
             EXPORT_JSON_SHA),
            (rowsheet.rowsheet_export_csv_text(data),
             EXPORT_CSV_SHA),
            (rowsheet.rowsheet_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("frames,4",
                      rowsheet.rowsheet_export_csv_text(data))
        self.assertIn("frames 4 dropped_specks 18 "
                      "atlas 174x77",
                      rowsheet.rowsheet_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        blob = rowsheet.rowsheet_atlas_bytes(data)
        self.assertTrue(blob.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(blob).hexdigest(), ATLAS_PNG_SHA)
        from PIL import Image
        import io
        self.assertEqual(
            Image.open(io.BytesIO(blob)).size, (174, 77))
        self.assertEqual(
            blob, rowsheet.rowsheet_atlas_bytes(
                copy.deepcopy(data)))
        sheet = rowsheet.rowsheet_sheet_bytes(data)
        self.assertEqual(
            Image.open(io.BytesIO(sheet)).size, (320, 120))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            rowsheet.rowsheet_compile("", {})
        with self.assertRaises(ValueError):
            rowsheet.rowsheet_measure({})
        all_key = bundle()
        all_key["sheet"] = {"w": 64, "h": 64,
                            "key": [0, 200, 0]}
        with self.assertRaises(ValueError):
            rowsheet.rowsheet_extract(all_key)
        zero_min = bundle()
        zero_min["extract"]["min_component"] = 0
        with self.assertRaises(ValueError):
            rowsheet.rowsheet_extract(zero_min)
        bad_align = bundle()
        bad_align["atlas"]["align"] = "middle"
        with self.assertRaises(ValueError):
            rowsheet.rowsheet_atlas_pixels(bad_align)
        specks_only = small_bundle(
            [], specks={"size": 2, "points": [[10, 10]]})
        with self.assertRaises(ValueError):
            rowsheet.rowsheet_extract(specks_only)


class RowsheetGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["rowsheet_ready"])
        self.assertEqual(good["warnings"], 0)

        def cloud(data):
            data["renderer"] = "cloud-rowsheet"
        bad = bundle(cloud)
        bad["licence"] = "Apache-2.0"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_merge))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("rowsheet-loose-merge", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_extract_and_measure_block(self):
        data = bundle()
        data["measures"]["frames"] = 3
        rep = report_of(data)
        self.assertIn("rowsheet-measure", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["sheet"] = {"w": 64, "h": 64, "key": [0, 200, 0]}
        rep = report_of(data)
        self.assertIn("rowsheet-extract", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["extract"]["min_component"] = 0
        self.assertIn("rowsheet-extract",
                      report_of(data)["by_code"])

    def test_flags_block(self):
        data = bundle()
        real = rowsheet.rowsheet_measure(data)
        for key, code in (("key_ok", "rowsheet-key"),
                          ("alpha_ok", "rowsheet-keying"),
                          ("speck_ok", "rowsheet-speck"),
                          ("split_ok", "rowsheet-split"),
                          ("trim_ok", "rowsheet-trim"),
                          ("feet_ok", "rowsheet-atlas")):
            broken = dict(real, **{key: 0})
            with mock.patch.object(
                    rowsheet, "rowsheet_measure",
                    return_value=broken):
                rep = report_of(data)
            self.assertIn(code, rep["by_code"], code)

    def test_limits_block(self):
        def many_frames(data):
            data["constraints"]["min_frames"] = 99
        rep = report_of(bundle(many_frames))
        self.assertIn("rowsheet-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def few_dropped(data):
            data["constraints"]["max_dropped_px"] = 10
        rep = report_of(bundle(few_dropped))
        self.assertIn("rowsheet-limits", rep["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = rowsheet.rowsheet_atlas_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                rowsheet, "rowsheet_atlas_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("rowsheet-deterministic", rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["rowsheet_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("rowsheet-licence", rep["by_code"])

        def wrong_code(data):
            data["rowsheet_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("rowsheet-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("rowsheet-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["atlas"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("rowsheet-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("rowsheet-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["rowsheet_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_merge)
        data["accepted"] = [{
            "code": "rowsheet-loose-merge",
            "reason": "loose merge gap accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "rowsheet-loose-merge"}]
        rep = report_of(data)
        self.assertIn("rowsheet-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "rowsheet-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("rowsheet-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_twelve(self):
        cov = rowsheet.rowsheet_coverage()
        self.assertEqual(cov["total"], 12)
        self.assertEqual(cov["enforced"], 12)
        self.assertEqual(cov["guarantees"], [
            "key", "keying", "speck", "split", "trim",
            "atlas", "measure", "limits", "deterministic",
            "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = rowsheet.rowsheet_plan(bundle())
        check = rowsheet.rowsheet_check(plan)
        self.assertTrue(check["ok"])
        text = rowsheet.rowsheet_text(plan)
        self.assertIn("rowsheet_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            rowsheet.rowsheet_check({})
        self.assertEqual(str(ctx.exception),
                         "not a rowsheet_plan dict")

    def test_handler_measure_and_declared(self):
        handler = rowsheet.HANDLERS["film.rowsheet"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["rowsheet_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"], COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["rowsheet_ready"])

    def test_handler_rejects(self):
        handler = rowsheet.HANDLERS["film.rowsheet"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class RowsheetRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.rowsheet", rowsheet.HANDLERS)
        self.assertIn("film.rowsheet", rowsheet.INFO)
        self.assertEqual(rowsheet.CAPABILITY, "film.rowsheet")
        self.assertEqual(rowsheet.rowsheet_check.__name__,
                         "rowsheet_check")
        self.assertEqual(rowsheet.rowsheet_check.__module__,
                         "white_rose.rowsheet")
        self.assertIn("rowsheet_plan",
                      rowsheet.rowsheet_check.__doc__)
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 411)
        self.assertIn("film.rowsheet", core.HANDLERS)

    def test_demo_file_hash(self):
        with open("examples/rowsheet_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 399)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["compile_hash"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["rowsheet_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["rowsheet_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["rowsheet_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
