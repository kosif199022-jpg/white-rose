"""اختبارات بوابة film.frameeval (تقييم الإطار،
run163).

طبقات إثبات القلم الحي نفسها (frameeval-demo:
10 طبقات، 17 إطارًا مفتاحيًا، قابل للرسم 4،
دليل 2، قناع 1، مقنّعة 1، مجسّات 3/3،
360 إطارًا، 12 ثانية، mp4 مشروع frame-doc،
30fps ‏1080x1920)؛ حقائق الإثبات معاد إنتاجها:
مرئي عند 90 ‏[h1,t1,b1,s1] وقناع [m1] ومستبعد
[g1,c1,a1,f1,mg1]، جاهز للشحن، تعليقات
100%. التجميع f9e7708a… والجيدة 029c3987…
والسيئة 1fabbed5… (رخصة MIT وتعليقات فارغة،
خطآن) والتحذيرية 577eb60b… (طبقة mg1 بلا
وسم) وat(90) ‏488e2711… وSVG ‏84c2b978…
والفصول 87ae0402… والبيان 6fde9f42…
وتصدير JSON ‏99b7a7ce… وCSV ‏581c1bd8…
وتقرير القلم 0c05134d… وdemo القلم
ebac958a… كلها مطابقة للقلم. PNG الخام
ef56562a… وورقة القلم المنشورة مركّبة
fbdaebeb….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, frameeval

GOOD_SHA = ("029c3987f10ceaf02e7f8f91533f9ed9e6440af"
            "343598813a342a9ff8cb32212")
BAD_SHA = ("1fabbed546db0d76f94acb61e81eb545b847a18"
           "9adf013fbf79c0660ea64708f")
WARN_SHA = ("577eb60b6310080c187f470bfc20b0318a11d6b"
            "9215e250dfde240dbc31a593c")
COMPILE_SHA = ("f9e7708a86e79030a4f06b7edd397c3e00ffd"
               "630582b7a788eda95e3bbeb5823")
AT_SHA = ("488e2711e0dfad4cc06b75614f6aed31df053d6ba"
          "4c133dbecdd9cbdbcd47240")
SVG_SHA = ("84c2b978182a92ecbb9fdc96fc55c8c0f85d56495"
           "34f175a2f58f2661bc70c37")
CHAPTERS_SHA = ("87ae0402537e0fc62416b7a586be1550cc0a1"
                "a7b5f8ca7353b941c6ebcafa53e")
MANIFEST_SHA = ("6fde9f420a24b9b010c83d8b41a36441416d2a"
                "55b16b9b10d4ad363bc87e8af7")
EXPORT_JSON_SHA = ("99b7a7ce42da158e95fa7e1b7a6046881a37"
                   "56a3bae6d7bd10878ee4050bff64")
EXPORT_CSV_SHA = ("581c1bd8e456eea2dc276d9723255518dd438"
                  "046f13ae3237681b3fe608f4083")
PNG_SHA = ("ef56562aeff0e6b7b3e4ac6558f1e91cd3d4fc10f86"
           "0047faee0bd508da2169b")


def key(frame, x=0.0, y=0.0, scale=1.0,
        rotation=0.0, opacity=1.0, easing="linear"):
    return {"frame": frame, "x": x, "y": y,
            "scale": scale, "rotation": rotation,
            "opacity": opacity, "easing": easing}


def layers():
    return [
        {"id": "g1", "label": "safe area",
         "kind": "guide", "visible": True,
         "keyframes": [key(0)]},
        {"id": "m1", "label": "harbour mask",
         "kind": "mask", "visible": True,
         "keyframes": [key(0, 540.0, 960.0)]},
        {"id": "h1", "label": "hero",
         "kind": "masked", "visible": True,
         "keyframes": [
             key(0, 100.0, 200.0, 1.0, 0.0, 1.0,
                 "ease_in_out"),
             key(180, 300.0, 200.0, 1.5, 10.0, 0.8),
             key(359, 420.0, 260.0, 1.5, 10.0, 0.8)]},
        {"id": "t1", "label": "dawn title",
         "kind": "normal", "visible": True,
         "keyframes": [
             key(0, 540.0, 100.0, 1.0, 0.0, 0.0,
                 "ease_out"),
             key(60, 540.0, 160.0)]},
        {"id": "b1", "label": "painted backdrop",
         "kind": "normal", "visible": True,
         "keyframes": [key(0, -20.0, 960.0),
                       key(359, 20.0, 960.0)]},
        {"id": "s1", "label": "lantern",
         "kind": "normal", "visible": True,
         "keyframes": [
             key(0, 500.0, 700.0, 1.0, 0.0, 1.0,
                 "hold"),
             key(120, 600.0, 700.0)]},
        {"id": "c1", "label": "wide camera",
         "kind": "camera", "visible": True,
         "keyframes": [key(0), key(359, 50.0)]},
        {"id": "a1", "label": "bell sound",
         "kind": "audio", "visible": True,
         "keyframes": [key(0)]},
        {"id": "f1", "label": "harbour folder",
         "kind": "folder", "visible": True,
         "keyframes": [key(0)]},
        {"id": "mg1", "label": "boat path",
         "kind": "motion_guide", "visible": True,
         "keyframes": [key(0, 100.0, 1500.0),
                       key(359, 900.0, 1500.0)]}]


def probes():
    return [{"frame": f,
             "expect_visible": ["b1", "h1", "s1", "t1"]}
            for f in (0, 180, 359)]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "frameeval-demo"},
            "licence": "contract-only",
            "title": "frameeval-demo",
            "layers": layers(),
            "duration_s": 12.0,
            "format": "mp4",
            "project_format": "frame-doc",
            "probes": probes(),
            "captions": captions(), "fps": 30,
            "width": 1080, "height": 1920,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            frameeval.frameeval_compile(
                data["title"], data["layers"],
                data["duration_s"],
                format=data.get("format", "mp4"),
                project_format=data.get(
                    "project_format", "frame-doc"),
                probes=data.get("probes"),
                captions=data.get("captions"),
                fps=data.get("fps", 30),
                width=data.get("width", 1080),
                height=data.get("height", 1920))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("frameeval-demo", layers(), 12.0),
            {"format": "mp4",
             "project_format": "frame-doc",
             "probes": probes(),
             "captions": captions(), "fps": 30,
             "width": 1080, "height": 1920})


def report_of(data):
    return frameeval.frameeval_report(
        frameeval.frameeval_plan(data))


def codes_of(data):
    return {f["code"] for f in
            frameeval.frameeval_check(
                frameeval.frameeval_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class FrameevalCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = frameeval.frameeval_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["layers"], 10)
        self.assertEqual(st["keyframes"], 17)
        self.assertEqual(st["renderable"], 4)
        self.assertEqual(st["guides"], 2)
        self.assertEqual(st["masks"], 1)
        self.assertEqual(st["masked"], 1)
        self.assertEqual(st["probes_passed"], 3)
        self.assertEqual(st["total_frames"], 360)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_mixes_and_rollups(self):
        args, kwargs = args_kwargs()
        st = frameeval.frameeval_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["kind_mix"]["normal"], 3)
        self.assertEqual(st["easing_mix"], {
            "ease_in_out": 1, "ease_out": 1,
            "hold": 1, "linear": 14})
        self.assertEqual(
            st["kind_rollup"]["normal"]["layers"], 3)
        self.assertEqual(st["masked_without_mask"], [])
        self.assertEqual(st["probe_mismatches"], [])

    def test_at_90_state(self):
        args, kwargs = args_kwargs()
        hit = frameeval.frameeval_at(
            *args, 90, **kwargs)
        self.assertEqual(report_sha(hit), AT_SHA)
        self.assertEqual(hit["visible"],
                         ["h1", "t1", "b1", "s1"])
        self.assertEqual(hit["masks"], ["m1"])
        self.assertEqual(hit["excluded"],
                         ["g1", "c1", "a1", "f1", "mg1"])
        hero = hit["layers"][0]
        self.assertEqual(hero["x"], 200.0)
        self.assertEqual(hero["scale"], 1.25)

    def test_at_pure_and_order_free(self):
        args, kwargs = args_kwargs()
        first = frameeval.frameeval_at(
            *args, 90, **kwargs)
        frameeval.frameeval_at(*args, 10, **kwargs)
        again = frameeval.frameeval_at(
            *args, 90, **kwargs)
        self.assertEqual(first, again)
        shuffled = copy.deepcopy(layers())
        shuffled[2]["keyframes"].reverse()
        hit = frameeval.frameeval_at(
            "frameeval-demo", shuffled, 12.0, 90,
            **kwargs)
        self.assertEqual(hit["sha256"],
                         first["sha256"])

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for frame in (-1, 360, 1.5, "90"):
            with self.assertRaises(ValueError):
                frameeval.frameeval_at(
                    *args, frame, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            frameeval.frameeval_compile(
                "", layers(), 12.0)
        with self.assertRaises(ValueError):
            frameeval.frameeval_compile(
                "t", layers(), -1)
        with self.assertRaises(ValueError):
            frameeval.frameeval_compile(
                "t", "nope", 12.0)
        with self.assertRaises(ValueError):
            frameeval.frameeval_compile(
                "t", layers(), "soon")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            frameeval.frameeval_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            frameeval.frameeval_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            frameeval.frameeval_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            frameeval.frameeval_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            frameeval.frameeval_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            frameeval.frameeval_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["layers"], 10)
        self.assertEqual(payload["sha256"],
                         COMPILE_SHA)
        csv_text = frameeval.frameeval_export_csv_text(
            *args, **kwargs)
        self.assertIn("h1,hero,masked,True,3,0,359",
                      csv_text)
        chapters = frameeval.frameeval_chapters_text(
            *args, **kwargs)
        self.assertIn("probe frame 180", chapters)
        manifest = frameeval.frameeval_manifest_text(
            *args, **kwargs)
        self.assertIn("masked-no-mask none", manifest)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = frameeval.frameeval_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class FrameevalGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["frameeval_ready"])
        self.assertEqual(report["errors"], 0)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(set(report["by_code"]), {
            "frameeval-licence",
            "frameeval-caption-coverage"})

    def test_warn_report(self):
        rows = layers()
        rows[9]["label"] = ""
        report = report_of(bundle(layers=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["frameeval_ready"])

    def test_masked_without_mask_blocks(self):
        rows = [r for r in layers()
                if r["id"] != "m1"]
        self.assertIn("frameeval-masked-no-mask",
                      codes_of(bundle(layers=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"frame": 0,
                "expect_visible": ["h1"]}]
        self.assertIn("frameeval-probe-mismatch",
                      codes_of(bundle(probes=bad)))
        unknown = [{"frame": 0,
                    "expect_visible": ["z9"]}]
        self.assertIn("frameeval-unknown-ref",
                      codes_of(bundle(probes=unknown)))

    def test_duplicate_and_outside_block(self):
        rows = layers()
        rows.append(dict(rows[3]))
        self.assertIn("frameeval-duplicate-id",
                      codes_of(bundle(layers=rows)))
        rows = layers()
        rows[3]["keyframes"].append(key(0))
        self.assertIn("frameeval-duplicate-keyframe",
                      codes_of(bundle(layers=rows)))
        rows = layers()
        rows[3]["keyframes"].append(key(400))
        self.assertIn("frameeval-keyframe-outside",
                      codes_of(bundle(layers=rows)))

    def test_bad_layer_and_format_block(self):
        rows = layers()
        rows[3]["kind"] = "hologram"
        self.assertIn("frameeval-bad-input",
                      codes_of(bundle(layers=rows)))
        self.assertIn("frameeval-format",
                      codes_of(bundle(format="avi")))
        self.assertIn("frameeval-empty",
                      codes_of(bundle(layers=[])))

    def test_warnings(self):
        rows = layers()
        rows[4]["label"] = "dawn title"
        rows[5]["keyframes"] = []
        rows[3]["visible"] = False
        codes = codes_of(bundle(layers=rows))
        self.assertIn("frameeval-duplicate-label",
                      codes)
        self.assertIn("frameeval-no-keyframes", codes)
        self.assertIn("frameeval-invisible", codes)

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 13,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen"}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("frameeval-timeline-outside",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn(
            "frameeval-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "frameeval-output-failed",
            codes_of(bundle(status="failed")))
        self.assertIn(
            "frameeval-status-unknown",
            codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn(
            "frameeval-invalid-input",
            codes_of(bundle(layers="nope")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "frameeval-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT")
        data["accepted"] = [{
            "code": "frameeval-licence",
            "reason": "owner accepted"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = frameeval.frameeval_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "layers", "kinds",
            "evaluation", "probes", "coverage",
            "exports"])

    def test_text_and_check(self):
        plan = frameeval.frameeval_plan(bundle())
        text = frameeval.frameeval_text(plan)
        self.assertIn("frameeval_ready=True", text)
        check = frameeval.frameeval_check(plan)
        self.assertTrue(check["ok"])


class FrameevalHandlerTests(unittest.TestCase):
    def test_handler_measure_and_declared(self):
        handler = frameeval.HANDLERS["film.frameeval"]
        measured = handler({
            "board": {"name": "frameeval-demo"},
            "licence": "contract-only",
            "title": "frameeval-demo",
            "layers": layers(), "duration_s": 12.0,
            "probes": probes(),
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["frameeval_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.frameeval")

    def test_handler_rejects(self):
        handler = frameeval.HANDLERS["film.frameeval"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/frameeval_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 285)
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
            report_sha(demo["frameeval_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["frameeval_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["frameeval_failure"]),
            BAD_SHA)


class FrameevalRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.frameeval",
                      frameeval.HANDLERS)
        self.assertIn("film.frameeval",
                      frameeval.INFO)
        if "film.frameeval" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 330)
            plan = core.plan(
                "تقييم إطار طبقات إطارات مفتاحية "
                "تخفيف قناع مقنّعة دليل مجس مرئي "
                "حتمي frameeval frame evaluation "
                "pure function layer keyframe "
                "easing mask masked guide probe "
                "visible deterministic")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.frameeval", ids)


class FrameevalExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = frameeval.frameeval_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_kind_and_easing_aliases(self):
        rows = layers()
        rows[9]["kind"] = "motion-guide"
        rows[2]["keyframes"][0]["easing"] = \
            "ease-in-out"
        args, kwargs = args_kwargs()
        out = frameeval.frameeval_compile(
            args[0], rows, args[2], **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = frameeval.frameeval_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = frameeval.frameeval_compile(
            *args, **kwargs)
        self.assertEqual(out["stats"]["probes"], 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = layers()
        snapshot = copy.deepcopy(rows)
        frameeval.frameeval_compile(
            "frameeval-demo", rows, 12.0,
            probes=probes(), captions=captions())
        self.assertEqual(rows, snapshot)

    def test_easing_curves(self):
        rows = [{"id": "n1", "label": "dot",
                 "kind": "normal", "visible": True,
                 "keyframes": [
                     key(0, 0.0, 0.0, 1.0, 0.0, 1.0,
                         "ease_in"),
                     key(100, 100.0)]}]
        hit = frameeval.frameeval_at(
            "t", rows, 10.0, 50)
        self.assertEqual(hit["layers"][0]["x"], 25.0)
        rows[0]["keyframes"][0]["easing"] = "hold"
        hit = frameeval.frameeval_at(
            "t", rows, 10.0, 50)
        self.assertEqual(hit["layers"][0]["x"], 0.0)

    def test_invisible_mask_not_listed(self):
        rows = layers()
        rows[1]["visible"] = False
        hit = frameeval.frameeval_at(
            "frameeval-demo", rows, 12.0, 90,
            probes=probes(), captions=captions())
        self.assertEqual(hit["masks"], [])

    def test_status_unknown_blocks(self):
        self.assertIn(
            "frameeval-status-unknown",
            codes_of(bundle(status="shipped")))


if __name__ == "__main__":
    unittest.main()
