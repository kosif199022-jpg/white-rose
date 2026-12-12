"""اختبارات بوابة film.showreel (الشوريل
المُصيَّر بالكود حتميًا) ومصنع فحص audit198.

مقطع إثبات القلم الحي نفسه (showreel-demo:
مصدر صفحة محلي حتمي بلا عشوائية/ساعة/بعيد،
4 مشاهد تبلط 12 ثانية بنص شاشة، 3 نقاط تحقق
script/theme/outline معتمدة قبل الالتقاط،
أصلان محليان، بيان التقاط 288 إطارًا بمديين
متجاورين ومنفذ 540×960 × مقياس 2، تعليقات
تغطية 100%، تصدير MP4 بنسبة 9:16، مجسّات
3/3)؛ حقائق الإثبات معاد إنتاجها: عند 1.5
ثانية إطار 36 ومشهد hook وبحث 1.5 وتعليق
The tide log writes itself، جاهز للشحن.
التجميع dd008e11… والجيدة b7ec7c84… والسيئة
7d5b93dd… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية ec617cff… (مشهد reveal بلا وسم)
وat ‏1.5s ‏714c50b0… وSVG ‏e733cd9d…
والفصول 1322366c… والبيان 9d51730d… وتصدير
JSON ‏67bd4bb7… وCSV ‏7ecd79ca… كلها مطابقة
حرفيًا لملفات إثبات القلم المنشورة، وكذلك
demo.json ‏6a6c5d9f… وreport.json
‏61a1acef… عند إعادة توليدهما بتنسيق القلم.
ورقة PNG هنا ce82d5b6… (1100×420) بينما
ورقة القلم المنشورة f5748b38… مركّبة لأن
هيكل ديمو القلم يضيف ذيل ضمانات تحت الشريط؛
موثّق بصدق ولا يُدّعى تطابق الملفين.

تدقيق القلم 198 (مصنع فحص البوابة): 169 جسم
``*_check`` مفوّضًا طُوي في
``gate_report.gate_check_fn`` بلا قدرة جديدة؛
لقطة الاسم/التوثيق/صياغة الرفض قبل/بعد
متطابقة ببصمة ebc38885….
"""
import copy
import hashlib
import json
import pathlib
import unittest

from white_rose import core, gate_report, showreel, soundcut, vad_gate

GOOD_SHA = "b7ec7c846948519051e409fa405231ac32811dcfd195cf8fc25a780ef02931ff"
BAD_SHA = "7d5b93dd1814d5f67f3406e8a10b83947419e652cdb99af1604419770ff6b9c8"
WARN_SHA = "ec617cffbca3a5c59fa2e644ca8cc6d1e4622f7f7554c08a6454c323399397d1"
COMPILE_SHA = ("dd008e11de2a13c007d1d1d3f10f46d2f0b8e2f4be605ea587c2402a6b54f7ba")
AT_SHA = ("714c50b0bf7422d93ae5421c77afcca3838f7a30cd82c8b9b6c461f0bd773fd0")
SVG_SHA = ("e733cd9d01693973302679343546c3a6e436de9d8cf8a4c6e806d3655a4735ed")
CHAPTERS_SHA = ("1322366c608146784266d86adcf2b275016119480f52b42b63f87dd6c95f146a")
MANIFEST_SHA = ("9d51730de6dcf1dae2a4d96ccb9cc5d28dc908749643d94d8ad019d163ae888d")
EXPORT_JSON_SHA = ("67bd4bb7b7b39ce72a9f398da42c0d86e53384de57daef979bf8edf52d4b4ebb")
EXPORT_CSV_SHA = ("7ecd79ca4fc3b7994957bd0e4865f50a9c9a45c72582eac2b88c227dd7a79c7a")
PNG_SHA = ("ce82d5b634ca956784ff530dc221b7863f1dd37de3cf24ee63a0ec32b385178f")


def source():
    return {"id": "harbour-reel-page", "sha256": "a" * 64,
            "local_only": True, "deterministic": True,
            "uses_random": False, "uses_wall_clock": False,
            "remote_fetch": False}


def scenes():
    return [{"id": "hook", "start_s": 0.0, "end_s": 3.0,
             "label": "Hook", "copy": "The tide log writes itself"},
            {"id": "reveal", "start_s": 3.0, "end_s": 6.0,
             "label": "Reveal", "copy": "Panels reveal the day"},
            {"id": "dial", "start_s": 6.0, "end_s": 9.0,
             "label": "Dial", "copy": "The dial shows the tide"},
            {"id": "close", "start_s": 9.0, "end_s": 12.0,
             "label": "Close", "copy": "Start free today"}]


def capture():
    return {"viewport_width": 540, "viewport_height": 960,
            "device_scale": 2, "frame_count": 288,
            "frame_ranges": [{"start": 0, "end": 143},
                             {"start": 144, "end": 287}],
            "dropped_frames": 0, "duplicated_frames": 0,
            "seek": "frame/fps"}


def kwargs():
    return {"checkpoints": [
                {"id": "cp-script", "kind": "script",
                 "approved": True,
                 "approved_before_capture": True},
                {"id": "cp-theme", "kind": "theme",
                 "approved": True,
                 "approved_before_capture": True},
                {"id": "cp-outline", "kind": "outline",
                 "approved": True,
                 "approved_before_capture": True}],
            "assets": [
                {"id": "font-local", "sha256": "b" * 64,
                 "local_only": True, "remote": False},
                {"id": "dial-local", "sha256": "c" * 64,
                 "local_only": True, "remote": False}],
            "exports": [{"kind": "mp4", "sha256": "e" * 64,
                         "aspect": "9:16", "width": 1080,
                         "height": 1920}],
            "verification": {"verified": True, "frames": 288,
                             "sha256": "e" * 64},
            "captions": [
                {"start_s": 0.0, "end_s": 3.0, "scene": "hook",
                 "text": "The tide log writes itself"},
                {"start_s": 3.0, "end_s": 6.0, "scene": "reveal",
                 "text": "Panels reveal the day"},
                {"start_s": 6.0, "end_s": 9.0, "scene": "dial",
                 "text": "The dial shows the tide"},
                {"start_s": 9.0, "end_s": 12.0, "scene": "close",
                 "text": "Start free today"}],
            "probes": [{"t_s": 1.5, "expect_scene": "hook"},
                       {"t_s": 7.5, "expect_scene": "dial"},
                       {"t_s": 11.0, "expect_scene": "close"}],
            "duration_s": 12.0, "fps": 24}


def args_kwargs():
    return (("showreel-demo", source(), scenes(),
             capture()), kwargs())


def bundle(licence="contract-only", caps=None,
           unlabel=False):
    sc = scenes()
    if unlabel:
        sc[1]["label"] = ""
    kw = kwargs()
    if caps is not None:
        kw["captions"] = caps
    rendered = showreel.showreel_compile(
        "showreel-demo", source(), sc, capture(), **kw)
    return {"board": {"name": "showreel-demo"},
            "licence": licence, "title": "showreel-demo",
            "source": source(), "scenes": sc,
            "capture": capture(), **kw,
            "rendered": rendered, "status": "completed"}


def report_of(data):
    return showreel.showreel_report(
        showreel.showreel_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def mutated(mutate):
    data = bundle()
    mutate(data)
    data["rendered"] = showreel.showreel_compile(
        data["title"], data["source"], data["scenes"],
        data["capture"],
        **showreel._showreel_kwargs(data))
    return report_of(data)


class ShowreelCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = showreel.showreel_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["scenes"], 4)
        self.assertEqual(out["stats"]["checkpoints"], 3)
        self.assertEqual(out["stats"]["checkpoint_kinds"],
                         ["outline", "script", "theme"])
        self.assertEqual(out["stats"]["assets"], 2)
        self.assertEqual(out["stats"]["viewport"], [540.0, 960.0])
        self.assertEqual(out["stats"]["device_scale"], 2.0)
        self.assertEqual(out["stats"]["export_size"], [1080, 1920])
        self.assertEqual(out["stats"]["captured_frames"], 288)
        self.assertEqual(out["frames"], 288)

    def test_at_proof(self):
        args, kw = args_kwargs()
        state = showreel.showreel_at(*args, 1.5, **kw)
        self.assertEqual(state["sha256"], AT_SHA)
        self.assertEqual(state["frame"], 36)
        self.assertEqual(state["seek_s"], 1.5)
        self.assertEqual(state["scene"], "hook")
        self.assertEqual(state["copy"],
                         "The tide log writes itself")

    def test_at_out_of_range(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            showreel.showreel_at(*args, 12.0, **kw)
        with self.assertRaises(ValueError):
            showreel.showreel_at(*args, -1.0, **kw)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (showreel.showreel_svg_text, SVG_SHA),
            (showreel.showreel_chapters_text, CHAPTERS_SHA),
            (showreel.showreel_manifest_text, MANIFEST_SHA),
            (showreel.showreel_export_json_text, EXPORT_JSON_SHA),
            (showreel.showreel_export_csv_text, EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertEqual(digest, want)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = showreel.showreel_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_and_fps(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            showreel.showreel_compile("", *args[1:], **kw)
        kw["fps"] = 0
        with self.assertRaises(ValueError):
            showreel.showreel_compile(*args, **kw)

    def test_no_scenes_raises(self):
        with self.assertRaises(ValueError):
            showreel.showreel_compile(
                "x", source(), [], capture(), **kwargs())

    def test_per_frame_capture_entries(self):
        args, kw = args_kwargs()
        cap = capture()
        cap["frames"] = [{"index": i, "seek_s": i / 24}
                         for i in range(288)]
        del cap["frame_ranges"]
        out = showreel.showreel_compile(
            args[0], args[1], args[2], cap, **kw)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(
            out["capture"]["frame_ranges"],
            [{"start": 0, "end": 287}])


class ShowreelGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["showreel_ready"])
        bad = report_of(bundle(licence="MIT", caps=[]))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)
        warn = report_of(bundle(unlabel=True))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_nondeterministic_blocks(self):
        def mut(d):
            d["source"]["uses_random"] = True
        rep = mutated(mut)
        self.assertIn("showreel-nondeterministic", rep["by_code"])

    def test_remote_asset_blocks(self):
        def mut(d):
            d["assets"][0]["remote"] = True
            d["assets"][0]["local_only"] = False
        rep = mutated(mut)
        self.assertIn("showreel-remote-asset", rep["by_code"])

    def test_missing_checkpoint_blocks(self):
        def mut(d):
            d["checkpoints"] = d["checkpoints"][:2]
        rep = mutated(mut)
        self.assertIn("showreel-missing-checkpoint", rep["by_code"])

    def test_unapproved_checkpoint_blocks(self):
        def mut(d):
            d["checkpoints"][0]["approved"] = False
        rep = mutated(mut)
        self.assertIn("showreel-unapproved-checkpoint",
                      rep["by_code"])

    def test_late_checkpoint_blocks(self):
        def mut(d):
            d["checkpoints"][1]["approved_before_capture"] = False
        rep = mutated(mut)
        self.assertIn("showreel-late-checkpoint", rep["by_code"])

    def test_frame_gap_blocks(self):
        def mut(d):
            d["capture"]["frame_ranges"] = [
                {"start": 0, "end": 143},
                {"start": 145, "end": 287}]
        rep = mutated(mut)
        self.assertIn("showreel-frame-gaps", rep["by_code"])

    def test_dropped_frames_block(self):
        def mut(d):
            d["capture"]["dropped_frames"] = 2
        rep = mutated(mut)
        self.assertIn("showreel-dropped-frames", rep["by_code"])

    def test_bad_seek_blocks(self):
        def mut(d):
            d["capture"]["seek"] = "wall-clock"
        rep = mutated(mut)
        self.assertIn("showreel-bad-seek", rep["by_code"])

    def test_export_size_mismatch_blocks(self):
        def mut(d):
            d["exports"][0]["width"] = 720
            d["exports"][0]["height"] = 1280
        rep = mutated(mut)
        self.assertIn("showreel-export-size", rep["by_code"])

    def test_caption_outside_scene_blocks(self):
        def mut(d):
            d["captions"][0]["end_s"] = 3.5
        rep = mutated(mut)
        self.assertIn("showreel-caption-outside", rep["by_code"])

    def test_probe_mismatch_blocks(self):
        def mut(d):
            d["probes"][0]["expect_scene"] = "dial"
        rep = mutated(mut)
        self.assertIn("showreel-probe-mismatch", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("showreel-rendered-mismatch", rep["by_code"])
        self.assertFalse(rep["showreel_verified"])

    def test_accepted_waiver(self):
        data = bundle(unlabel=True)
        data["accepted"] = [{
            "code": "showreel-unlabelled",
            "reason": "label lands next pass"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_seven(self):
        cov = showreel.showreel_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"],
                         ["declared", "source", "scenes",
                          "capture", "checkpoints",
                          "captions", "ship"])

    def test_text_and_check(self):
        plan = showreel.showreel_plan(bundle())
        check = showreel.showreel_check(plan)
        self.assertTrue(check["ok"])
        text = showreel.showreel_text(plan)
        self.assertIn("showreel_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            showreel.showreel_check({})
        self.assertEqual(str(ctx.exception),
                         "not a showreel_plan dict")

    def test_handler_measure_and_declared(self):
        handler = showreel.HANDLERS["film.showreel"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["showreel_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = showreel.HANDLERS["film.showreel"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/showreel_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 339)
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
            report_sha(demo["showreel_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["showreel_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["showreel_failure"]), BAD_SHA)


class ShowreelRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.showreel", showreel.HANDLERS)
        self.assertIn("film.showreel", showreel.INFO)
        self.assertEqual(len(core.HANDLERS), 347)
        plan_dict = core.plan(
            "شوريل كود حتمي نقاط تحقق التقاط "
            "showreel deterministic checkpoints capture")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.showreel", ids)


class Audit198FactoryTests(unittest.TestCase):
    def test_factory_bindings_count(self):
        root = pathlib.Path("white_rose")
        bound = 0
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            bound += src.count(" = _gate_check_fn(")
            delegates += src.count("return _gate_check(")
        # 169 migrated + showreel/samplecut/springseq/barcut/
        # motionstack/toonpose/shortpack bound at birth
        self.assertEqual(bound, 178)
        self.assertEqual(delegates, 0)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_check_fn("), 1)

    def test_factory_preserves_name_doc_module(self):
        self.assertEqual(showreel.showreel_check.__name__,
                         "showreel_check")
        self.assertEqual(showreel.showreel_check.__module__,
                         "white_rose.showreel")
        self.assertIn("showreel_plan",
                      showreel.showreel_check.__doc__)
        self.assertEqual(soundcut.soundcut_check.__name__,
                         "soundcut_check")
        self.assertEqual(soundcut.soundcut_check.__module__,
                         "white_rose.soundcut")

    def test_factory_wording_preserved(self):
        for fn, want in (
                (soundcut.soundcut_check,
                 "not a soundcut_plan dict"),
                (vad_gate.vad_check,
                 "not a vad_plan dict")):
            with self.assertRaises(ValueError) as ctx:
                fn({})
            self.assertEqual(str(ctx.exception), want)

    def test_factory_synthetic(self):
        def evaluate(plan):
            return ([], [], True, True, {"x": 1})
        check = gate_report.gate_check_fn(
            "demo", "a", evaluate, lambda: {"total": 0},
            doc="demo check")
        out = check({"kind": "demo"})
        self.assertTrue(out["ok"])
        self.assertTrue(out["demo_ready"])
        self.assertEqual(check.__name__, "demo_check")
        self.assertEqual(check.__doc__, "demo check")


class ShowreelExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kw = args_kwargs()
        kw["probes"] = []
        out = showreel.showreel_compile(*args, **kw)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = scenes()
        snapshot = copy.deepcopy(rows)
        showreel.showreel_compile(
            "showreel-demo", source(), rows,
            capture(), **kwargs())
        self.assertEqual(rows, snapshot)

    def test_probe_states(self):
        args, kw = args_kwargs()
        out = showreel.showreel_compile(*args, **kw)
        self.assertTrue(
            all(r["passed"] for r in out["probes"]))

    def test_duration_derived(self):
        args, kw = args_kwargs()
        kw["duration_s"] = None
        out = showreel.showreel_compile(*args, **kw)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
