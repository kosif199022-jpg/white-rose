"""اختبارات بوابة film.motionpack (الحركة القابلة
للتحرير).

مقطع إثبات القلم الحي نفسه (motionpack-demo:
تركيبة harbour-motion ببصمة comp1 مقاس
1080x1920 حتمية، 4 طبقات قابلة للتحرير، 10
إطارات مفتاحية، نقطتا حفظ قابلتان للاستعادة
وتراجع إلى cp1، تسليم ويب 1 وبيانات 1 وفيديو
2 مع إعلان shader غير مدعوم في lottie، حزمة
مهارة قابلة لإعادة الاستخدام و3 أدوات MCP،
تعليقات تغطية 100%، مجسّات 2/2)؛ حقائق
الإثبات معاد إنتاجها: عند 1.5 ثانية إطار 45
وطبقتان bg وtitle وقيمتا opacity ‏0.75 وy ‏30
وتعليق The harbour wakes، جاهز للشحن.
التجميع bfb9d4d0… والجيدة 544c20a8… والسيئة
9c0be053… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 6f9bd5fd… (طبقة بلا وسم) وat ‏1.5s
‏86cc8166… (وبصمتها الداخلية b213bfd9…) وSVG
‏7e4de01f… والفصول 08e0e7ca… والبيان
408878b1… وتصدير JSON ‏f54f9b56… وCSV
‏ffca6c35… كلها مطابقة للقلم. ورقة PNG هنا
b9e1dbfe… مقابل ورقة القلم المنشورة
aba0e217… (اختلاف بيئة رسم PIL/خط، كما في
htmltl؛ المحتوى والتخطيط نفسهما).
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, motionpack

GOOD_SHA = ("544c20a805d1b821cf3579a0d07cd45d8b6bf"
            "0eef1cb0e5d77ecd1817d986dab")
BAD_SHA = ("9c0be0530b04ac7cc83bda584b886110880dd7"
           "eb135dfbfdbefae566ab1f7291")
WARN_SHA = ("6f9bd5fd08cffbf0385e597ccb641435371e6"
            "3045ba9c348e116301d9bc7c5ae")
COMPILE_SHA = ("bfb9d4d0eea05a27941600991e1a49278a4"
               "a8f8311819d9c80c293da095fd446")
AT_SHA = ("86cc81665b652f31a3790b952b26176204cff3e"
          "d6998d60a68a83ee8f7513997")
AT_INNER_SHA = ("b213bfd99a0b771e55309bd108c83ee0a"
                "fbca7958ca44b31f5efe5793934aeae")
SVG_SHA = ("7e4de01f222ae4b382c40ab46a934bcc0968bb"
           "17f9923f2189aba068986018ca")
CHAPTERS_SHA = ("08e0e7ca76b9bb6ee303306896b5d5c4b3"
                "53feadf4233a0e1b201e2f50d1c51c")
MANIFEST_SHA = ("408878b111e193440921058104f5446ff4"
                "bf9799d2c3ec435d8185aa9a74071f")
EXPORT_JSON_SHA = ("f54f9b568b4f067b2913754504a6e29"
                   "5bc900ae913ff1476464da67098f04dba")
EXPORT_CSV_SHA = ("ffca6c3568dbeb2911affd0ec36ace082"
                  "6a14456a88130582d913babbc2513b5")
PNG_SHA = ("b9e1dbfeda2378c7daff5864433e80b5ebeca65"
           "b5e466ca1f578dc748b2d84e2")


def composition():
    return {"name": "harbour-motion",
            "hash": "comp1", "width": 1080,
            "height": 1920, "deterministic": True}


def layers():
    return [
        {"id": "bg", "label": "Backdrop",
         "kind": "shape", "start_s": 0,
         "end_s": 12, "z": 0, "editable": True},
        {"id": "boat", "label": "Boat path",
         "kind": "path", "start_s": 2,
         "end_s": 10, "z": 1, "editable": True},
        {"id": "title", "label": "Title",
         "kind": "text", "start_s": 0.5,
         "end_s": 6, "z": 2, "editable": True},
        {"id": "glow", "label": "Glow",
         "kind": "shader", "start_s": 6,
         "end_s": 12, "z": 3, "editable": True}]


def bundle(**over):
    data = {"board": {"name": "motionpack-demo"},
            "licence": "contract-only",
            "title": "motionpack-demo",
            "composition": composition(),
            "layers": layers(),
            "duration_s": 12.0, "fps": 30,
            "keyframes": [
                {"layer": "bg", "property": "scale",
                 "t_s": 0, "value": 1.0,
                 "easing": "linear"},
                {"layer": "bg", "property": "scale",
                 "t_s": 12, "value": 1.1,
                 "easing": "linear"},
                {"layer": "title",
                 "property": "opacity", "t_s": 0.5,
                 "value": 0.0, "easing": "ease_out"},
                {"layer": "title",
                 "property": "opacity", "t_s": 2.5,
                 "value": 1.0, "easing": "linear"},
                {"layer": "title", "property": "y",
                 "t_s": 0.5, "value": 120.0,
                 "easing": "ease_out"},
                {"layer": "title", "property": "y",
                 "t_s": 2.5, "value": 0.0,
                 "easing": "linear"},
                {"layer": "boat", "property": "x",
                 "t_s": 2, "value": 0.0,
                 "easing": "linear"},
                {"layer": "boat", "property": "x",
                 "t_s": 10, "value": 800.0,
                 "easing": "linear"},
                {"layer": "glow",
                 "property": "opacity", "t_s": 6,
                 "value": 0.0, "easing": "ease_in"},
                {"layer": "glow",
                 "property": "opacity", "t_s": 9,
                 "value": 0.6, "easing": "linear"}],
            "checkpoints": [
                {"id": "cp1", "label": "First pass",
                 "seq": 1, "hash": "h1",
                 "parent": None, "restorable": True},
                {"id": "cp2", "label": "Refined",
                 "seq": 2, "hash": "h2",
                 "parent": "cp1",
                 "restorable": True}],
            "rollback_to": "cp1",
            "exports": [
                {"id": "web", "kind": "html",
                 "hash": "e-web"},
                {"id": "data", "kind": "lottie",
                 "hash": "e-lottie",
                 "unsupported": ["shader"]},
                {"id": "reel", "kind": "mp4",
                 "hash": "e-mp4", "fps": 30,
                 "width": 1080, "height": 1920},
                {"id": "loop", "kind": "gif",
                 "hash": "e-gif", "fps": 24}],
            "skill_package": {
                "name": "harbour-motion",
                "version": "1.0.0", "hash": "pkg1",
                "inputs": ["title", "palette"],
                "outputs": ["html", "lottie", "mp4"],
                "reusable": True},
            "mcp_tools": [
                {"name": "inspect", "scope": "read",
                 "destructive": False,
                 "confirmation": False},
                {"name": "apply_edit",
                 "scope": "write",
                 "destructive": True,
                 "confirmation": True},
                {"name": "rollback",
                 "scope": "write",
                 "destructive": True,
                 "confirmation": True}],
            "captions": [
                {"start_s": i * 2,
                 "end_s": i * 2 + 2, "text": t}
                for i, t in enumerate([
                    "The harbour wakes",
                    "Boats drift out",
                    "Light on water",
                    "Morning tide rises",
                    "Sails catch wind",
                    "Day begins now"])],
            "probes": [
                {"t_s": 1.5, "expect_layer": "title",
                 "expect_property": "opacity",
                 "expect_value": 0.75},
                {"t_s": 6.0, "expect_layer": "boat",
                 "expect_property": "x",
                 "expect_value": 400.0}],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            motionpack.motionpack_compile(
                data["title"], data["composition"],
                data["layers"],
                **motionpack._motionpack_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["composition"],
             data["layers"]),
            motionpack._motionpack_kwargs(data))


def report_of(data):
    return motionpack.motionpack_report(
        motionpack.motionpack_plan(data))


def codes_of(data):
    return {f["code"] for f in
            motionpack.motionpack_check(
                motionpack.motionpack_plan(data))
            ["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class MotionpackCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = motionpack.motionpack_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["layers"], 4)
        self.assertEqual(st["keyframes"], 10)
        self.assertEqual(st["checkpoints"], 2)
        self.assertEqual(
            st["restorable_checkpoints"], 2)
        self.assertEqual(st["delivery"],
                         {"web": 1, "data": 1,
                          "video": 2})
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 360)
        self.assertTrue(st["ship_ready"])

    def test_at_1_5s_state(self):
        args, kwargs = args_kwargs()
        at = motionpack.motionpack_at(
            *args, 1.5, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["sha256"], AT_INNER_SHA)
        self.assertEqual(at["frame"], 45)
        self.assertEqual(
            [r["id"] for r in at["layers"]],
            ["bg", "title"])
        self.assertEqual(
            at["layers"][1]["values"]["opacity"], 0.75)
        self.assertEqual(
            at["layers"][1]["values"]["y"], 30.0)
        self.assertEqual(at["caption"],
                         "The harbour wakes")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            motionpack.motionpack_at(
                *args, 1.5, **kwargs),
            motionpack.motionpack_at(
                *args, 1.5, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            motionpack.motionpack_at(
                *args, 12.0, **kwargs)
        with self.assertRaises(ValueError):
            motionpack.motionpack_at(
                *args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            motionpack.motionpack_compile(
                "", composition(), layers())
        with self.assertRaises(ValueError):
            motionpack.motionpack_compile(
                "x", "no", layers())
        with self.assertRaises(ValueError):
            motionpack.motionpack_compile(
                "x", composition(), "no")
        with self.assertRaises(ValueError):
            motionpack.motionpack_compile(
                "x", composition(), layers(),
                keyframes="nope")
        with self.assertRaises(ValueError):
            motionpack.motionpack_compile(
                "x", composition(), layers(),
                fps="fast")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            motionpack.motionpack_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            motionpack.motionpack_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            motionpack.motionpack_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            motionpack.motionpack_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = motionpack.motionpack_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)
        self.assertEqual(csv.splitlines()[2],
                         "data,lottie,e-lottie,shader")

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = motionpack.motionpack_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["motionpack_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"motionpack-licence",
             "motionpack-caption-coverage"})

    def test_warn_report(self):
        rows = layers()
        rows[0]["label"] = ""
        report = report_of(bundle(layers=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_composition_blocks(self):
        for key, value in (("hash", ""),
                           ("width", 0),
                           ("deterministic", False)):
            comp = composition()
            comp[key] = value
            self.assertIn(
                "motionpack-composition",
                codes_of(bundle(composition=comp)))

    def test_locked_layer_block(self):
        rows = layers()
        rows[1]["editable"] = False
        self.assertIn("motionpack-layers",
                      codes_of(bundle(layers=rows)))

    def test_layer_bad_kind_and_duplicate_block(self):
        rows = layers()
        rows[0]["kind"] = "hologram"
        self.assertIn("motionpack-layers",
                      codes_of(bundle(layers=rows)))
        rows = layers()
        rows[1]["id"] = "bg"
        self.assertIn("motionpack-layers",
                      codes_of(bundle(layers=rows)))

    def test_layer_outside_piece_block(self):
        rows = layers()
        rows[0]["end_s"] = 13
        self.assertIn("motionpack-layers",
                      codes_of(bundle(layers=rows)))

    def test_z_clash_block(self):
        rows = layers()
        rows[1]["z"] = 0
        self.assertIn("motionpack-layers",
                      codes_of(bundle(layers=rows)))

    def test_keyframe_outside_layer_block(self):
        data = bundle()
        data["keyframes"][2]["t_s"] = 7.0
        self.assertIn("motionpack-keyframes", codes_of(
            bundle(keyframes=data["keyframes"])))

    def test_keyframe_unknown_and_bad_block(self):
        data = bundle()
        data["keyframes"][0]["layer"] = "nope"
        self.assertIn("motionpack-keyframes", codes_of(
            bundle(keyframes=data["keyframes"])))
        data = bundle()
        data["keyframes"][0]["property"] = "glow"
        self.assertIn("motionpack-keyframes", codes_of(
            bundle(keyframes=data["keyframes"])))
        data = bundle()
        data["keyframes"][0]["easing"] = "bounce"
        self.assertIn("motionpack-keyframes", codes_of(
            bundle(keyframes=data["keyframes"])))

    def test_duplicate_keyframe_block(self):
        data = bundle()
        keys = data["keyframes"] + [
            dict(data["keyframes"][0])]
        self.assertIn("motionpack-keyframes",
                      codes_of(bundle(keyframes=keys)))

    def test_still_layer_warns(self):
        rows = layers() + [
            {"id": "frame", "label": "Frame",
             "kind": "shape", "start_s": 0,
             "end_s": 12, "z": 9, "editable": True}]
        report = report_of(bundle(layers=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertIn("motionpack-still-layer",
                      codes_of(bundle(layers=rows)))

    def test_checkpoint_parent_block(self):
        data = bundle()
        data["checkpoints"][1]["parent"] = "cp9"
        self.assertIn(
            "motionpack-checkpoints", codes_of(
                bundle(
                    checkpoints=data["checkpoints"])))

    def test_checkpoint_sequence_and_hash_block(self):
        data = bundle()
        data["checkpoints"][1]["seq"] = 1
        self.assertIn(
            "motionpack-checkpoints", codes_of(
                bundle(
                    checkpoints=data["checkpoints"])))
        data = bundle()
        data["checkpoints"][1]["hash"] = "h1"
        self.assertIn(
            "motionpack-checkpoints", codes_of(
                bundle(
                    checkpoints=data["checkpoints"])))

    def test_no_restorable_block(self):
        data = bundle()
        for row in data["checkpoints"]:
            row["restorable"] = False
        self.assertIn(
            "motionpack-checkpoints", codes_of(
                bundle(
                    checkpoints=data["checkpoints"])))

    def test_rollback_target_block(self):
        self.assertIn(
            "motionpack-checkpoints",
            codes_of(bundle(rollback_to="cp9")))

    def test_silent_drop_block(self):
        data = bundle()
        data["exports"][1]["unsupported"] = []
        self.assertIn("motionpack-delivery", codes_of(
            bundle(exports=data["exports"])))

    def test_missing_delivery_block(self):
        data = bundle()
        exports = [r for r in data["exports"]
                   if r["kind"] != "html"]
        package = dict(data["skill_package"],
                       outputs=["lottie", "mp4"])
        self.assertIn("motionpack-delivery", codes_of(
            bundle(exports=exports,
                   skill_package=package)))

    def test_video_fps_and_size_block(self):
        data = bundle()
        data["exports"][2]["width"] = 720
        self.assertIn("motionpack-delivery", codes_of(
            bundle(exports=data["exports"])))
        data = bundle()
        data["exports"][2]["fps"] = 24
        self.assertIn("motionpack-delivery", codes_of(
            bundle(exports=data["exports"])))

    def test_gif_fps_block(self):
        data = bundle()
        data["exports"][3]["fps"] = 60
        self.assertIn("motionpack-delivery", codes_of(
            bundle(exports=data["exports"])))

    def test_unhashed_export_block(self):
        data = bundle()
        data["exports"][0]["hash"] = ""
        self.assertIn("motionpack-delivery", codes_of(
            bundle(exports=data["exports"])))

    def test_package_unexported_block(self):
        data = bundle()
        package = dict(data["skill_package"],
                       outputs=["html", "webm"])
        self.assertIn("motionpack-package", codes_of(
            bundle(skill_package=package)))

    def test_package_missing_and_unreusable_block(self):
        self.assertIn("motionpack-package", codes_of(
            bundle(skill_package=None)))
        data = bundle()
        package = dict(data["skill_package"],
                       reusable=False)
        self.assertIn("motionpack-package", codes_of(
            bundle(skill_package=package)))

    def test_destructive_tool_block(self):
        data = bundle()
        data["mcp_tools"][1]["confirmation"] = False
        self.assertIn("motionpack-package", codes_of(
            bundle(mcp_tools=data["mcp_tools"])))

    def test_tool_scope_and_duplicate_block(self):
        data = bundle()
        data["mcp_tools"][0]["scope"] = "admin"
        self.assertIn("motionpack-package", codes_of(
            bundle(mcp_tools=data["mcp_tools"])))
        data = bundle()
        tools = data["mcp_tools"] + [
            dict(data["mcp_tools"][0])]
        self.assertIn("motionpack-package",
                      codes_of(bundle(mcp_tools=tools)))

    def test_big_chunk_block(self):
        caps = [{"start_s": 0, "end_s": 12,
                 "text": " ".join(["word"] * 40)}]
        self.assertIn("motionpack-caption-chunk",
                      codes_of(bundle(captions=caps)))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.5,
                   "expect_layer": "title",
                   "expect_property": "opacity",
                   "expect_value": 0.5},
                  {"t_s": 99.0,
                   "expect_layer": "bg"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("motionpack-probe-mismatch",
                      codes)
        self.assertIn("motionpack-unknown-probe",
                      codes)

    def test_format_and_empty_block(self):
        self.assertIn("motionpack-format",
                      codes_of(bundle(fps=13)))
        self.assertIn("motionpack-empty",
                      codes_of(bundle(layers=[])))
        self.assertIn("motionpack-empty",
                      codes_of(bundle(keyframes=[])))
        self.assertIn("motionpack-empty",
                      codes_of(bundle(checkpoints=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 30,
                 "text": " ".join(["word"] * 200)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("motionpack-timeline-outside",
                      codes)
        self.assertIn("motionpack-fast-caption",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn("motionpack-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("motionpack-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("motionpack-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("motionpack-invalid-input",
                      codes_of(bundle(composition="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="other")
        self.assertIn("motionpack-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = layers()
        rows[0]["label"] = ""
        data = bundle(layers=rows, accepted=[
            {"code": "motionpack-unlabelled",
             "reason": "backdrop label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = motionpack.motionpack_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "layers", "keyframes",
             "checkpoints", "delivery", "package",
             "totals"])

    def test_text_and_check(self):
        plan = motionpack.motionpack_plan(bundle())
        self.assertTrue(
            motionpack.motionpack_check(plan)["ok"])
        self.assertIn(
            "SHIPS", motionpack.motionpack_text(plan))

    def test_handler_measure_and_declared(self):
        handler = motionpack.HANDLERS[
            "film.motionpack"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["motionpack_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = motionpack.HANDLERS[
            "film.motionpack"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/motionpack_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 313)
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
            report_sha(demo["motionpack_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["motionpack_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["motionpack_failure"]),
            BAD_SHA)


class MotionpackRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.motionpack",
                      motionpack.HANDLERS)
        self.assertIn("film.motionpack",
                      motionpack.INFO)
        self.assertIn("film.motionpack", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 349)
        plan_dict = core.plan(
            "حركة قابلة للتحرير طبقات مفاتيح تراجع "
            "تسليم حزمة مهارة motionpack open-motion")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.motionpack", ids)


class MotionpackExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = motionpack.motionpack_compile(
            *args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = layers()
        snapshot = copy.deepcopy(rows)
        motionpack.motionpack_compile(
            "motionpack-demo", composition(), rows,
            **motionpack._motionpack_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_values(self):
        args, kwargs = args_kwargs()
        out = motionpack.motionpack_compile(
            *args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))
        self.assertEqual(
            [r["actual_value"] for r in out["probes"]],
            [0.75, 400.0])

    def test_easing_curves(self):
        ease = motionpack._motionpack_ease
        self.assertEqual(ease("linear", 0.5), 0.5)
        self.assertEqual(ease("ease_in", 0.5), 0.25)
        self.assertEqual(ease("ease_out", 0.5), 0.75)
        self.assertEqual(ease("ease_in_out", 0.5), 0.5)
        self.assertEqual(ease("step", 0.5), 0.0)
        self.assertEqual(ease("step", 1.0), 1.0)

    def test_unlabelled_checkpoint_warns(self):
        data = bundle()
        data["checkpoints"][0]["label"] = ""
        self.assertIn(
            "motionpack-unlabelled", codes_of(
                bundle(
                    checkpoints=data["checkpoints"])))


if __name__ == "__main__":
    unittest.main()
