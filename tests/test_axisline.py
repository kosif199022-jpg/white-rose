"""اختبارات بوابة film.axisline (خط محور، run157).

أشخاص ومحاور ولقطات إثبات القلم الحي نفسها
(axisline-demo: 3 أشخاص، محور واحد، 6 لقطات،
12 ثانية)؛ حقائق الإثبات معاد إنتاجها: عبور 0،
انقلاب شاشة 0، خط نظر 0، خارج إطار 0، تغطية خط
زمني 100%، جاهز للشحن، تعليقات 100%. التجميع
b219d1a2… والجيدة 7d1710b7… والسيئة
91c5ed63… (رخصة AGPL-3.0 وتعليقات فارغة،
خطآن) والتحذيرية e45d2db8… (لقطات بلا عناوين)
وat(s-reverse) ‏99a80afc… وSVG ‏19d530ac…
والفصول 197766a5… والبيان 8d866b7d… وتصدير
JSON ‏b3231ddd… وCSV ‏522bbdff… وتقرير القلم
7275f3e4… وdemo القلم 433d74b5… كلها مطابقة
للقلم. PNG الخام 8fc1abe1… وورقة القلم
المنشورة مركّبة 4612831d….
"""
import copy
import hashlib
import json
import unittest

from white_rose import axisline, core

GOOD_SHA = ("7d1710b70cedec2b933511eeb3a100a600c83"
            "6e23d68271b1ec331e1f213f341")
BAD_SHA = ("91c5ed630086aec0124d3a2a76aecb12b71f10"
           "f363043a18e8acfb1495b5fc30")
WARN_SHA = ("e45d2db87123792cc4f936d55a40b722912e33"
            "1a4d50f6d8e1a9a921c5b68633")
COMPILE_SHA = ("b219d1a2aac5b083cc084d7c34e74c24b122"
               "76412ad9ee61f9d37b1ab2b74255")
AT_SHA = ("99a80afcf2ec1d803ce8b3c03a55d3daa7780dc"
          "4c00733b860e05d1f74f736be")
SVG_SHA = ("19d530ac22659692e6045ff29e8d24e0f5b2dd"
           "34b90330709bf531b1c25ad170")
CHAPTERS_SHA = ("197766a56f038b530250e575a4ad3be8fb6"
                "1e863be467f4c5be6b75c7e8aaa7d")
MANIFEST_SHA = ("8d866b7de9e6b0e5f9c997b80d4b7903edd7"
                "1a82e74e2f642144798be7305dad")
EXPORT_JSON_SHA = ("b3231ddd853ed67d34378fdea75aab282"
                   "c283baef60e75a29b95689e94ae97fd")
EXPORT_CSV_SHA = ("522bbdff9d4a6b1cee38477adf22bf133"
                  "510f0fca07fc55f4052a29dd813f9e1")
PNG_SHA = ("8fc1abe1b46b28250a97ef8b340bdccb7c3e1e"
           "095d0ceb9411b56b5a69ae809e")


def subjects():
    return [
        {"id": "sub-a", "label": "subject A",
         "x": 0, "y": 0},
        {"id": "sub-b", "label": "subject B",
         "x": 4, "y": 0},
        {"id": "sub-c", "label": "subject C",
         "x": 4, "y": 3}]


def axes():
    return [{"id": "ax-main", "label": "main axis",
             "a": "sub-a", "b": "sub-b"}]


def screen(flipped=False):
    if flipped:
        return [
            {"subject": "sub-a", "screen_x": 0.5,
             "facing": "left",
             "eyeline_to": "sub-b"},
            {"subject": "sub-b", "screen_x": -0.5,
             "facing": "right",
             "eyeline_to": "sub-a"}]
    return [
        {"subject": "sub-a", "screen_x": -0.5,
         "facing": "right", "eyeline_to": "sub-b"},
        {"subject": "sub-b", "screen_x": 0.5,
         "facing": "left", "eyeline_to": "sub-a"}]


def shots():
    rows = [
        ("s-wide", "wide two shot", "coverage",
         (2, -6), 35, False),
        ("s-close", "closer two shot", "coverage",
         (0.5, -5), 40, False),
        ("s-neutral", "neutral on axis", "neutral",
         (6, 0), 35, False),
        ("s-reverse", "reverse side", "coverage",
         (2, 6), 35, True),
        ("s-reset", "reset to first side", "reset",
         (2, -6), 35, False),
        ("s-final", "final two shot", "coverage",
         (3, -5), 40, False)]
    return [{"id": sid, "label": label,
             "order": index + 1,
             "start_s": index * 2,
             "end_s": index * 2 + 2,
             "axis": "ax-main", "kind": kind,
             "camera": {"x": cam[0], "y": cam[1]},
             "focal_mm": focal,
             "screen": screen(flipped)}
            for index, (sid, label, kind, cam,
                        focal, flipped)
            in enumerate(rows)]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "stay on one side of the line"},
            {"start_s": 6, "end_s": 12,
             "text": "neutral and reset "
                     "re-establish"}]


def bundle(**over):
    data = {"board": {"name": "axisline-demo"},
            "licence": "contract-only",
            "title": "axisline-demo",
            "subjects": subjects(),
            "axes": axes(),
            "shots": shots(),
            "duration_s": 12.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            axisline.axisline_compile(
                data["title"], data["subjects"],
                data["axes"], data["shots"],
                data["duration_s"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("axisline-demo", subjects(), axes(),
             shots(), 12.0),
            {"captions": captions()})


def report_of(data):
    return axisline.axisline_report(
        axisline.axisline_plan(data))


def codes_of(data):
    return {f["code"] for f in
            axisline.axisline_check(
                axisline.axisline_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class AxislineCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = axisline.axisline_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["shots"], 6)
        self.assertEqual(st["axes"], 1)
        self.assertEqual(st["subjects"], 3)
        self.assertEqual(st["crossing_count"], 0)
        self.assertEqual(st["screen_flips"], [])
        self.assertEqual(st["eyeline_mismatch"], [])
        self.assertEqual(st["out_of_frame"], [])
        self.assertEqual(st["timeline_coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_sides_established_and_reset(self):
        args, kwargs = args_kwargs()
        out = axisline.axisline_compile(
            *args, **kwargs)
        sides = [r["side"] for r in out["shots"]]
        self.assertEqual(sides, [-1, -1, 0, 1, -1, -1])
        st = out["stats"]
        self.assertEqual(st["neutral_shots"],
                         ["s-neutral"])
        self.assertEqual(st["resets"], ["s-reset"])
        self.assertEqual(st["established"]["ax-main"],
                         {"side": -1,
                          "order": "a-left"})
        self.assertEqual(out["axes"][0]["length_m"],
                         4.0)
        self.assertEqual(out["axes"][0]["shots"], 6)

    def test_kind_mix(self):
        args, kwargs = args_kwargs()
        st = axisline.axisline_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["kind_mix"], {
            "coverage": 4, "neutral": 1, "reset": 1})

    def test_lens_fov(self):
        args, kwargs = args_kwargs()
        out = axisline.axisline_compile(
            *args, **kwargs)
        wide = out["shots"][0]
        self.assertTrue(54.0 < wide["fov_deg"] < 55.0)
        self.assertEqual(wide["axis_distance_m"], 6.0)
        self.assertEqual(wide["screen_order"],
                         "a-left")
        reverse = out["shots"][3]
        self.assertEqual(reverse["screen_order"],
                         "b-left")

    def test_at_lookup_and_summary(self):
        args, kwargs = args_kwargs()
        hit = axisline.axisline_at(
            *args, "s-reverse", **kwargs)
        self.assertEqual(hit["shot"]["side"], 1)
        self.assertEqual(hit["axis"]["id"], "ax-main")
        self.assertEqual(report_sha(hit), AT_SHA)
        summary = axisline.axisline_at(
            *args, "summary", **kwargs)
        self.assertTrue(
            summary["summary"]["ship_ready"])
        self.assertEqual(summary["shot_count"], 6)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            axisline.axisline_at(
                *args, "z9", **kwargs)

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            axisline.axisline_compile(
                "", subjects(), axes(), shots(), 12.0)
        with self.assertRaises(ValueError):
            axisline.axisline_compile(
                "t", subjects(), axes(), shots(), -1)
        with self.assertRaises(ValueError):
            axisline.axisline_compile(
                "t", "nope", axes(), shots(), 12.0)
        rows = shots()
        rows[0]["camera"] = {"x": "east", "y": 0}
        with self.assertRaises(ValueError):
            axisline.axisline_compile(
                "t", subjects(), axes(), rows, 12.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            axisline.axisline_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            axisline.axisline_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            axisline.axisline_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            axisline.axisline_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            axisline.axisline_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        self.assertIn('id="shot-s-wide"',
                      axisline.axisline_svg_text(
                          *args, **kwargs))
        self.assertIn("shot 0.000 s-wide",
                      axisline.axisline_chapters_text(
                          *args, **kwargs))
        self.assertIn("# axisline axisline-demo",
                      axisline.axisline_manifest_text(
                          *args, **kwargs))
        payload = json.loads(
            axisline.axisline_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["shots"], 6)
        self.assertEqual(payload["crossings"], 0)
        csv_text = axisline.axisline_export_csv_text(
            *args, **kwargs)
        self.assertTrue(csv_text.splitlines()[0]
                        .startswith("shot,kind,axis"))
        self.assertTrue(csv_text.splitlines()[-1]
                        .startswith("total,6,1,0"))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = axisline.axisline_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8],
                         b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class AxislineGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="AGPL-3.0", captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            {f["code"] for f in report["findings"]},
            {"axisline-licence",
             "axisline-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = shots()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(shots=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_crossing_blocks(self):
        rows = shots()
        rows[1]["camera"] = {"x": 2, "y": 6}
        rows[1]["screen"] = screen(True)
        self.assertIn("axisline-crossing",
                      codes_of(bundle(shots=rows)))
        self.assertFalse(
            report_of(bundle(shots=rows))["ok"])

    def test_on_axis_blocks_neutral_ok(self):
        rows = shots()
        rows[1]["camera"] = {"x": 6, "y": 0}
        self.assertIn("axisline-on-axis",
                      codes_of(bundle(shots=rows)))
        rows = shots()
        rows[1]["camera"] = {"x": 6, "y": 0}
        rows[1]["kind"] = "neutral"
        self.assertNotIn("axisline-on-axis",
                         codes_of(bundle(shots=rows)))
        self.assertTrue(
            report_of(bundle(shots=rows))["ok"])

    def test_screen_flip_blocks(self):
        rows = shots()
        rows[1]["screen"] = screen(True)
        self.assertIn("axisline-screen-flip",
                      codes_of(bundle(shots=rows)))
        self.assertFalse(
            report_of(bundle(shots=rows))["ok"])

    def test_eyeline_mismatch_blocks(self):
        rows = shots()
        rows[0]["screen"][0]["facing"] = "left"
        self.assertIn("axisline-eyeline",
                      codes_of(bundle(shots=rows)))
        self.assertFalse(
            report_of(bundle(shots=rows))["ok"])

    def test_out_of_frame_blocks(self):
        rows = shots()
        rows[0]["focal_mm"] = 85
        self.assertIn("axisline-out-of-frame",
                      codes_of(bundle(shots=rows)))
        self.assertFalse(
            report_of(bundle(shots=rows))["ok"])

    def test_unknown_and_duplicate_block(self):
        rows_axes = axes()
        rows_axes[0]["b"] = "ghost"
        rows = shots()
        rows[1]["id"] = rows[0]["id"]
        rows[2]["axis"] = "ax-ghost"
        codes = codes_of(bundle(
            axes=rows_axes, shots=rows))
        self.assertIn("axisline-unknown-ref", codes)
        self.assertIn("axisline-duplicate-id", codes)
        self.assertFalse(report_of(bundle(
            axes=rows_axes, shots=rows))["ok"])

    def test_bad_input_and_empty_block(self):
        rows = shots()
        rows[0]["kind"] = "dolly"
        rows[1]["screen"][0]["screen_x"] = 2.0
        self.assertIn("axisline-bad-input",
                      codes_of(bundle(shots=rows)))
        self.assertIn("axisline-empty",
                      codes_of(bundle(shots=[])))

    def test_focal_jump_near_axis_warn(self):
        rows = shots()
        rows[1]["camera"] = {"x": 8, "y": -0.3}
        rows[5]["camera"] = {"x": 2, "y": -20}
        rows[5]["focal_mm"] = 85
        codes = codes_of(bundle(shots=rows))
        self.assertIn("axisline-near-axis", codes)
        self.assertIn("axisline-focal-jump", codes)
        self.assertTrue(
            report_of(bundle(shots=rows))["ok"])

    def test_gap_and_screen_warn(self):
        rows = shots()
        rows[5]["start_s"] = 11
        rows[5]["screen"] = []
        rows[5]["label"] = rows[0]["label"]
        codes = codes_of(bundle(shots=rows))
        self.assertIn("axisline-timeline-gap", codes)
        self.assertIn("axisline-no-screen", codes)
        self.assertIn("axisline-duplicate-label",
                      codes)
        self.assertTrue(
            report_of(bundle(shots=rows))["ok"])

    def test_timeline_outside_and_fast_caption(self):
        rows = [
            {"start_s": 0, "end_s": 6,
             "text": "stay on one side"},
            {"start_s": 11, "end_s": 13,
             "text": "one two three four five "
                     "six seven eight nine ten"}]
        codes = codes_of(bundle(captions=rows))
        self.assertIn("axisline-timeline-outside",
                      codes)
        self.assertIn("axisline-fast-caption", codes)

    def test_board_and_status_block(self):
        self.assertIn("axisline-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("axisline-output-failed",
                      codes_of(bundle(
                          status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("axisline-invalid-input",
                      codes_of(bundle(
                          duration_s=-1)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["stats"]["shots"] = 99
        self.assertIn("axisline-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="AGPL-3.0",
                      captions=[])
        data["accepted"] = [{
            "code": "axisline-licence",
            "reason": "owner accepted"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = axisline.axisline_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "axis", "crossing",
             "screen", "eyeline", "lens",
             "captioned"])

    def test_text_and_check(self):
        plan = axisline.axisline_plan(bundle())
        checked = axisline.axisline_check(plan)
        self.assertTrue(checked["ok"])
        text = axisline.axisline_text(plan)
        self.assertIn("axisline", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = axisline.HANDLERS["film.axisline"]
        measured = handler({
            "board": {"name": "axisline-demo"},
            "licence": "contract-only",
            "title": "axisline-demo",
            "subjects": subjects(),
            "axes": axes(),
            "shots": shots(),
            "duration_s": 12.0,
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(
            measured["rendered"]["sha256"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = axisline.HANDLERS["film.axisline"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/axisline_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 279)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["axisline_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["axisline_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["axisline_failure"]),
            BAD_SHA)


class AxislineRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.axisline",
                      axisline.HANDLERS)
        self.assertIn("film.axisline", axisline.INFO)
        if "film.axisline" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 377)
            plan = core.plan(
                "خط محور قاعدة 180 عبور كاميرا جانب "
                "شاشة اتجاه خط نظر محايدة إعادة "
                "تأسيس عدسة مجال رؤية حجب استمرارية "
                "axisline 180 degree rule axis "
                "crossing screen direction eyeline "
                "neutral reset on-axis camera side "
                "focal field of view blocking "
                "continuity")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.axisline", ids)


class AxislineExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = axisline.axisline_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_insert_kind_ok(self):
        rows = shots()
        rows[5]["kind"] = "insert"
        out = axisline.axisline_compile(
            "axisline-demo", subjects(), axes(),
            rows, 12.0, captions=captions())
        self.assertEqual(out["stats"]["kind_mix"]
                         ["insert"], 1)

    def test_no_captions_zero_coverage(self):
        args, _ = args_kwargs()
        out = axisline.axisline_compile(*args)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_duplicate_order_blocks(self):
        rows = shots()
        rows[1]["order"] = rows[0]["order"]
        codes = codes_of(bundle(shots=rows))
        self.assertTrue(
            "axisline-duplicate-id" in codes
            or "axisline-bad-input" in codes)

    def test_same_subject_axis_bad(self):
        rows_axes = axes()
        rows_axes[0]["b"] = "sub-a"
        codes = codes_of(bundle(axes=rows_axes))
        self.assertTrue(
            "axisline-bad-input" in codes
            or "axisline-unknown-ref" in codes)

    def test_overlap_measured(self):
        rows = shots()
        rows[1]["start_s"] = 1
        out = axisline.axisline_compile(
            "axisline-demo", subjects(), axes(),
            rows, 12.0, captions=captions())
        self.assertTrue(out["stats"]["overlaps"]
                        or out["stats"]["gaps"]
                        or not out["stats"]
                        ["ship_ready"])

    def test_status_unknown_blocks(self):
        codes = codes_of(bundle(status="shipped"))
        self.assertIn("axisline-status-unknown",
                      codes)


if __name__ == "__main__":
    unittest.main()
