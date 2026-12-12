"""اختبارات بوابة film.stagetime (زمن المسرح).

مقطع إثبات القلم الحي نفسه (stagetime-demo: مسرح
Harbour stage ‏1920×1080 محلي أولًا وسطح MCP ‏3
أدوات، 4 طبقات: hero رسم إطارًا بإطار 48 رسمة
بحجز 6، وboat مفاتيح 3، وwave إيمائية، وsky
مختلطة برسمة ومفتاحين، أداء إيمائي محلي بموافقة
120 عينة، تصديران mp4 وpng_sequence، 12 ثانية
288 إطارًا عند 24، مجسّات 2/2، تعليقات تغطية
100%)؛ حقائق الإثبات معاد إنتاجها: عند 3 ثوانٍ
إطار 72 ورسمة hero ‏d13 وموضع boat ‏x=400
وعينة إيماء 30 وكلمة wakes، جاهز للشحن.
التجميع 0339a6a2… والجيدة 771fbae9… والسيئة
08d9250a… (رخصة Apache-2.0 وتعليقات فارغة،
خطآن) والتحذيرية 112df1b3… (طبقة sky بلا وسم)
وat ‏3s ‏98040cea… وSVG ‏19438799… والفصول
0b142649… والبيان 904c915d… وتصدير JSON
‏7f4f91a0… وCSV ‏41771ccc… وتقرير القلم
a524ff70… وdemo القلم 554ba61f… كلها مطابقة
للقلم. ورقة القلم المنشورة 6ae50df0….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, stagetime

GOOD_SHA = ("7df049e01c01bfa233bd8fe56b4b60d23315353"
            "298735cca148ce5e00e0b3c09")
BAD_SHA = ("b27f8f095de23e2ba703845c658bf91a69699b8"
           "df6a4d5bc559d9aaf98357cab")
WARN_SHA = ("e31e9176c7dc20a80258292c60124a578a418f8"
            "3ae1a5e478054d8064dfb74b7")
COMPILE_SHA = ("0339a6a2c7bd5b5cf3268913bb74c5a208bfd"
               "07fa88ca343b1f0d31c2fd8c4ac")
AT_SHA = ("53db51bcd421473e90a45fc99d85e5f709454c79"
          "7fb5e0a44cfa645ebaf93dc7")
SVG_SHA = ("1943879901d549a5d1b27febf4df8af84f01b712"
           "d4ea8bcb119d6d58d1a8c7e2")
CHAPTERS_SHA = ("0b142649a6c60e5ec7a4363e87f33e017057"
                "47868a4d756129a63b16cabfddb3")
MANIFEST_SHA = ("904c915d9c63a7a1be4ea39f63da40798f96"
                "09d72581437a4d8c917ffb635efe")
EXPORT_JSON_SHA = ("7f4f91a07dd31bac003714ed8cb53f2c29"
                   "24c3a3c0dd85058ba97ac873e03f94")
EXPORT_CSV_SHA = ("41771cccfc65a25220c9b1c877fb7d26f57"
                  "dc1139b94e8a5101a27e62a5983e3")
PNG_SHA = ("a00436dd550939356b4b320639c18e291d887ec3"
           "bcb4d66574eefc25a62953d6")


def stage():
    return {"id": "stage1", "label": "Harbour stage",
            "width": 1920, "height": 1080,
            "local_first": True,
            "cloud_required": False, "uploads": False,
            "mcp": {"enabled": True, "tools": [
                {"name": "draw_frame",
                 "destructive": False},
                {"name": "set_key",
                 "destructive": False},
                {"name": "clear_layer",
                 "destructive": True,
                 "requires_confirm": True}]}}


def layers():
    hero = [{"id": "d%02d" % (i + 1),
             "label": "hero %d" % (i + 1),
             "frame": i * 6, "hold": 6,
             "hash": "h%02d" % (i + 1)}
            for i in range(48)]
    return [
        {"id": "hero", "label": "Hero",
         "kind": "character", "mode": "frame_by_frame",
         "drawings": hero, "keys": []},
        {"id": "boat", "label": "Boat", "kind": "prop",
         "mode": "keyframe", "drawings": [],
         "keys": [
             {"frame": 0, "x": 100, "y": 600,
              "rotation": 0, "scale": 1.0,
              "easing": "smoothstep"},
             {"frame": 144, "x": 700, "y": 560,
              "rotation": 4, "scale": 1.1,
              "easing": "linear"},
             {"frame": 287, "x": 1300, "y": 600,
              "rotation": 0, "scale": 1.0,
              "easing": "hold"}]},
        {"id": "wave", "label": "Wave arm",
         "kind": "effect", "mode": "gesture",
         "drawings": [], "keys": []},
        {"id": "sky", "label": "Sky",
         "kind": "background", "mode": "mixed",
         "drawings": [{"id": "sky1", "label": "dawn",
                       "frame": 0, "hold": 288,
                       "hash": "sky"}],
         "keys": [
             {"frame": 0, "x": 0, "y": 0, "rotation": 0,
              "scale": 1.0, "easing": "linear"},
             {"frame": 287, "x": -40, "y": 0,
              "rotation": 0, "scale": 1.05,
              "easing": "hold"}]}]


def bundle(**over):
    data = {"board": {"name": "stagetime-demo"},
            "licence": "contract-only",
            "title": "stagetime-demo",
            "stage": stage(), "layers": layers(),
            "duration_s": 12.0, "fps": 24,
            "performances": [
                {"id": "g1", "label": "Wave gesture",
                 "layer_id": "wave", "start_s": 2.0,
                 "end_s": 6.0, "sample_rate": 30,
                 "samples": 120, "local": True,
                 "consent": True}],
            "exports": [
                {"id": "e1", "label": "Movie",
                 "kind": "mp4", "fps": 24,
                 "frames": 288},
                {"id": "e2", "label": "Frames",
                 "kind": "png_sequence", "fps": 24,
                 "frames": 288}],
            "probes": [
                {"layer_id": "hero", "t_s": 3.0,
                 "expect_drawing": "d13"},
                {"layer_id": "sky", "t_s": 11.0,
                 "expect_drawing": "sky1"}],
            "captions": [
                {"start_s": 0, "end_s": 6,
                 "text": "the harbour wakes "
                         "before dawn"},
                {"start_s": 6, "end_s": 12,
                 "text": "and the boats head home"}],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = stagetime.stagetime_compile(
            data["title"], data["stage"],
            data["layers"],
            **stagetime._stagetime_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["stage"],
             data["layers"]),
            stagetime._stagetime_kwargs(data))


def report_of(data):
    return stagetime.stagetime_report(
        stagetime.stagetime_plan(data))


def codes_of(data):
    return {f["code"] for f in stagetime.stagetime_check(
        stagetime.stagetime_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class StagetimeCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = stagetime.stagetime_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["layers"], 4)
        self.assertEqual(st["drawings"], 49)
        self.assertEqual(st["keys"], 5)
        self.assertEqual(st["drawing_coverage"], 1.0)
        self.assertEqual(out["frames"], 288)
        self.assertTrue(st["ship_ready"])

    def test_stage_and_layer_rows(self):
        args, kwargs = args_kwargs()
        out = stagetime.stagetime_compile(*args, **kwargs)
        self.assertEqual(out["stage"]["aspect"], 1.777778)
        self.assertEqual(out["stats"]["mcp_tools"], 3)
        hero = out["layers"][0]
        self.assertEqual(hero["covered_frames"], 288)
        self.assertEqual(hero["drawing_coverage"], 1.0)

    def test_at_3s_state(self):
        args, kwargs = args_kwargs()
        at = stagetime.stagetime_at(*args, 3.0, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 72)
        self.assertEqual(
            at["layers"]["hero"]["drawing"], "d13")
        self.assertEqual(
            at["layers"]["boat"]["transform"]["x"], 400.0)
        self.assertEqual(at["gesture_samples"],
                         {"wave": 30})
        self.assertEqual(at["caption"]["word"], "wakes")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        one = stagetime.stagetime_at(*args, 3.0, **kwargs)
        two = stagetime.stagetime_at(*args, 3.0, **kwargs)
        self.assertEqual(one, two)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            stagetime.stagetime_at(*args, 12.0, **kwargs)
        with self.assertRaises(ValueError):
            stagetime.stagetime_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            stagetime.stagetime_compile("", stage(), layers())
        with self.assertRaises(ValueError):
            stagetime.stagetime_compile("x", "no", layers())
        with self.assertRaises(ValueError):
            stagetime.stagetime_compile("x", stage(), "no")
        with self.assertRaises(ValueError):
            stagetime.stagetime_compile(
                "x", stage(), layers(), fps="fast")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            stagetime.stagetime_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            stagetime.stagetime_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            stagetime.stagetime_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            stagetime.stagetime_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = stagetime.stagetime_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)
        self.assertIn("hero,character,frame_by_frame,48,0",
                      csv)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = stagetime.stagetime_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["stagetime_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="Apache-2.0",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"stagetime-licence",
             "stagetime-caption-coverage"})

    def test_warn_report(self):
        rows = layers()
        rows[-1]["label"] = ""
        report = report_of(bundle(layers=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_duplicate_block(self):
        rows = layers()
        rows[1]["id"] = "hero"
        self.assertIn("stagetime-duplicate-id",
                      codes_of(bundle(layers=rows)))

    def test_cloud_stage_block(self):
        st = stage()
        st["cloud_required"] = True
        self.assertIn("stagetime-stage",
                      codes_of(bundle(stage=st)))

    def test_not_local_first_block(self):
        st = stage()
        st["local_first"] = False
        self.assertIn("stagetime-stage",
                      codes_of(bundle(stage=st)))

    def test_unconfirmed_tool_block(self):
        st = stage()
        st["mcp"]["tools"][2]["requires_confirm"] = False
        self.assertIn("stagetime-stage",
                      codes_of(bundle(stage=st)))

    def test_mcp_disabled_warns(self):
        st = stage()
        st["mcp"]["enabled"] = False
        self.assertIn("stagetime-mcp-disabled",
                      codes_of(bundle(stage=st)))

    def test_overlap_holds_block(self):
        rows = layers()
        rows[0]["drawings"][1]["frame"] = 3
        self.assertIn("stagetime-drawings",
                      codes_of(bundle(layers=rows)))

    def test_no_drawings_block(self):
        rows = layers()
        rows[0]["drawings"] = []
        self.assertIn("stagetime-drawings",
                      codes_of(bundle(layers=rows)))

    def test_thin_coverage_warns(self):
        rows = layers()
        rows[0]["drawings"] = rows[0]["drawings"][:4]
        self.assertIn("stagetime-thin-coverage",
                      codes_of(bundle(layers=rows)))

    def test_bad_keys_block(self):
        rows = layers()
        rows[1]["keys"][1]["easing"] = "bounce"
        self.assertIn("stagetime-keys",
                      codes_of(bundle(layers=rows)))

    def test_single_key_warns(self):
        rows = layers()
        rows[1]["keys"] = rows[1]["keys"][:1]
        self.assertIn("stagetime-single-key",
                      codes_of(bundle(layers=rows)))

    def test_unsorted_keys_warns(self):
        rows = layers()
        rows[1]["keys"] = list(reversed(rows[1]["keys"]))
        self.assertIn("stagetime-unsorted-keys",
                      codes_of(bundle(layers=rows)))

    def test_gesture_no_consent_block(self):
        data = bundle()
        data["performances"][0]["consent"] = False
        self.assertIn("stagetime-gesture",
                      codes_of(bundle(
                          performances=data["performances"])))

    def test_gesture_cloud_block(self):
        data = bundle()
        data["performances"][0]["local"] = False
        self.assertIn("stagetime-gesture",
                      codes_of(bundle(
                          performances=data["performances"])))

    def test_thin_sampling_warns(self):
        data = bundle()
        data["performances"][0]["samples"] = 10
        self.assertIn("stagetime-thin-sampling",
                      codes_of(bundle(
                          performances=data["performances"])))

    def test_export_fps_mismatch_block(self):
        data = bundle()
        data["exports"][0]["fps"] = 30
        self.assertIn("stagetime-exports",
                      codes_of(bundle(
                          exports=data["exports"])))

    def test_short_sequence_block(self):
        data = bundle()
        data["exports"][1]["frames"] = 100
        self.assertIn("stagetime-exports",
                      codes_of(bundle(
                          exports=data["exports"])))

    def test_missing_movie_warns(self):
        data = bundle()
        self.assertIn("stagetime-missing-movie",
                      codes_of(bundle(
                          exports=data["exports"][1:])))

    def test_probe_mismatch_and_unknown_block(self):
        data = bundle()
        data["probes"] = [
            {"layer_id": "hero", "t_s": 3.0,
             "expect_drawing": "d01"},
            {"layer_id": "ghost", "t_s": 3.0,
             "expect_drawing": "x"}]
        codes = codes_of(bundle(probes=data["probes"]))
        self.assertIn("stagetime-probe-mismatch", codes)
        self.assertIn("stagetime-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("stagetime-format",
                      codes_of(bundle(fps=13)))
        self.assertIn("stagetime-empty",
                      codes_of(bundle(layers=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 20,
                 "text": " ".join(["word"] * 200)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("stagetime-timeline-outside", codes)
        self.assertIn("stagetime-fast-caption", codes)

    def test_board_and_status_block(self):
        self.assertIn("stagetime-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("stagetime-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("stagetime-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("stagetime-invalid-input",
                      codes_of(bundle(stage="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="other")
        self.assertIn("stagetime-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = layers()
        rows[-1]["label"] = ""
        data = bundle(layers=rows, accepted=[
            {"code": "stagetime-unlabelled",
             "reason": "sky label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = stagetime.stagetime_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "stage", "drawings", "keys",
             "gesture", "exports", "totals"])

    def test_text_and_check(self):
        plan = stagetime.stagetime_plan(bundle())
        self.assertTrue(
            stagetime.stagetime_check(plan)["ok"])
        self.assertIn("SHIPS",
                      stagetime.stagetime_text(plan))

    def test_handler_measure_and_declared(self):
        handler = stagetime.HANDLERS["film.stagetime"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["stagetime_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = stagetime.HANDLERS["film.stagetime"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/stagetime_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 300)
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
            report_sha(demo["stagetime_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["stagetime_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["stagetime_failure"]),
            BAD_SHA)


class StagetimeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.stagetime", stagetime.HANDLERS)
        self.assertIn("film.stagetime", stagetime.INFO)
        if "film.stagetime" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 375)
            plan_dict = core.plan(
                "زمن مسرح رسوم محلي طبقات رسم حجز "
                "مفاتيح حركة أداء إيمائي stagetime "
                "formmorpheus")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.stagetime", ids)


class StagetimeExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = kwargs["captions"][:1]
        out = stagetime.stagetime_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = stagetime.stagetime_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = stagetime.stagetime_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = layers()
        snapshot = copy.deepcopy(rows)
        stagetime.stagetime_compile(
            "stagetime-demo", stage(), rows,
            **stagetime._stagetime_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_key_interpolation_easings(self):
        args, kwargs = args_kwargs()
        at = stagetime.stagetime_at(*args, 6.0, **kwargs)
        boat = at["layers"]["boat"]["transform"]
        self.assertEqual(boat["from_key"], 144)
        self.assertEqual(boat["x"], 700.0)

    def test_probe_drawings(self):
        args, kwargs = args_kwargs()
        out = stagetime.stagetime_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_unlabelled_layer_warns(self):
        rows = layers()
        rows[0]["label"] = ""
        self.assertIn("stagetime-unlabelled",
                      codes_of(bundle(layers=rows)))


if __name__ == "__main__":
    unittest.main()
