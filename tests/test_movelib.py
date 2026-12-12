"""اختبارات بوابة film.movelib (مكتبة الحركة).

مقطع إثبات القلم الحي نفسه (movelib-demo:
مرجعان رسميان مدروسان 100% و95%، 6 حركات
مقاسة وموسومة، 4 مقاطع ريمكس تبلط 12 ثانية
بتشابه أقصى 0.50 ومن مرجعين، لوحة إطلاق
5 إطارات بواجهة حقيقية، تصدير MP4 بنسبة
9:16، تعليقات تغطية 100%، مجسّات 3/3)؛
حقائق الإثبات معاد إنتاجها: عند 1.5 ثانية
إطار 36 ومقطع hook بحركة m1 ووسم hook
ومرجع aurora وتعليق The tide log writes
itself، جاهز للشحن. التجميع b66e8a95…
والجيدة 248bae70… والسيئة 4f303365…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
83608524… (حركة m7 غير مستعملة) وat ‏1.5s
‏fa35cc86… وSVG ‏c13c473b… والفصول
880611d7… والبيان 57a06913… وتصدير JSON
‏ce00f135… وCSV ‏e4799e7f… كلها مطابقة
حرفيًا لملفات إثبات القلم المنشورة، وكذلك
demo.json ‏5ce44970… وreport.json
‏f4908a25… عند إعادة توليدهما بتنسيق القلم
(indent=2، ترتيب الإدخال، بلا سطر أخير).
ورقة PNG هنا c6329c6a… (1100×420) بينما
ورقة القلم المنشورة 2a18e1e1… (1100×636)
لأن هيكل ديمو القلم يضيف ذيل ضمانات تحت
الشريط؛ بكسلات الشريط العلوي 1100×420
متطابقة تمامًا مع ورقتنا، موثّق بصدق ولا
يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, movelib

GOOD_SHA = ("248bae7050181ade407e06fab474158926"
            "1744e925d0498117b83acf5f226663")
BAD_SHA = ("4f30336582949455395fd28aeb7ec09033"
           "3639fc0565ca94b5ff0de4167547eb")
WARN_SHA = ("83608524dbd26c7b1dec95dcc1a37a577"
            "c55652ba560ee49db33bde803b05c07")
COMPILE_SHA = ("b66e8a9528171ba52945cb8b1d17b28f9"
               "dea8537227955bab675a0823da72c89")
AT_SHA = ("fa35cc8635fecc8c79551800e7605d6d4577"
          "31952c731c7fd1118a5973d3cdd1")
SVG_SHA = ("c13c473b8dbea240858de74aa795fed79a2"
           "bf1742db120569ebb128c89fbf9a8")
CHAPTERS_SHA = ("880611d70a748d06c41d45e43b0b29a0"
                "aa46801fbb1ef16e933ce71e1ea877c0")
MANIFEST_SHA = ("57a06913805e1b8f14df17752ff6c0e51"
                "76b1d83c56249b0bb4b0d70120541a0")
EXPORT_JSON_SHA = ("ce00f1355e8733dabc4bcbaf74dbe4d7"
                   "d7b0ae7594c116d2c58a7f4cfe4e0c66")
EXPORT_CSV_SHA = ("e4799e7f8087cf0c8098e001e55b3a56"
                  "8083f9fd0098306c30db0da59b35652d")
PNG_SHA = ("c6329c6af81ab1fb32568bd7af6d2fdbaaea"
           "4d7334a73f1faeb54f218f9b30c6")


def brief():
    return {"product": "Harbour log app",
            "audience": "small boat crews",
            "hook": "The tide log writes itself",
            "end_card": "Harbour log - start free"}


def references():
    return [
        {"id": "aurora", "title": "Aurora launch film",
         "sha256": "a" * 64, "duration_s": 20.0,
         "official_upload": True, "study_only": True,
         "frames_studied": 480, "frames_total": 480,
         "rights": "official brand upload, study only"},
        {"id": "kettle", "title": "Kettle product film",
         "sha256": "b" * 64, "duration_s": 15.0,
         "official_upload": True, "study_only": True,
         "frames_studied": 342, "frames_total": 360,
         "rights": "official brand upload, study only"}]


def moves():
    return [
        {"id": "m1", "reference": "aurora",
         "name": "logo snap in", "tag": "hook",
         "start_s": 0.0, "end_s": 2.0,
         "measured": {"duration_s": 2.0,
                      "easing": "ease-out",
                      "peak_speed": 1.8}},
        {"id": "m2", "reference": "aurora",
         "name": "panel reveal", "tag": "reveal",
         "start_s": 2.0, "end_s": 5.0,
         "measured": {"duration_s": 3.0,
                      "easing": "ease-in-out",
                      "peak_speed": 1.2}},
        {"id": "m3", "reference": "kettle",
         "name": "steam wipe", "tag": "transition",
         "start_s": 1.0, "end_s": 3.0,
         "measured": {"duration_s": 2.0,
                      "easing": "linear",
                      "peak_speed": 0.9}},
        {"id": "m4", "reference": "kettle",
         "name": "dial emphasis", "tag": "emphasis",
         "start_s": 3.0, "end_s": 6.0,
         "measured": {"duration_s": 3.0,
                      "easing": "spring",
                      "peak_speed": 2.4}},
        {"id": "m5", "reference": "aurora",
         "name": "cta settle", "tag": "cta",
         "start_s": 15.0, "end_s": 18.0,
         "measured": {"duration_s": 3.0,
                      "easing": "ease-out",
                      "peak_speed": 0.6}},
        {"id": "m6", "reference": "kettle",
         "name": "loop breath", "tag": "loop",
         "start_s": 10.0, "end_s": 12.0,
         "measured": {"duration_s": 2.0,
                      "easing": "sine",
                      "peak_speed": 0.4}}]


def remix():
    return [
        {"id": "hook", "start_s": 0.0, "end_s": 3.0,
         "label": "Hook snap", "move_ids": ["m1"],
         "transformation": ["own logo", "slower settle"],
         "similarity": 0.4, "copied_assets": False},
        {"id": "reveal", "start_s": 3.0, "end_s": 7.0,
         "label": "Log reveal", "move_ids": ["m2", "m3"],
         "transformation": ["real app panels",
                            "steam to spray"],
         "similarity": 0.5, "copied_assets": False},
        {"id": "emphasis", "start_s": 7.0, "end_s": 10.0,
         "label": "Tide dial", "move_ids": ["m4"],
         "transformation": ["tide dial artwork"],
         "similarity": 0.45, "copied_assets": False},
        {"id": "cta", "start_s": 10.0, "end_s": 12.0,
         "label": "End card", "move_ids": ["m5", "m6"],
         "transformation": ["own end card", "loop breath"],
         "similarity": 0.35, "copied_assets": False}]


def bundle(**over):
    data = {"board": {"name": "movelib-demo"},
            "licence": "contract-only",
            "title": "movelib-demo",
            "brief": brief(), "remix": remix(),
            "references": references(), "moves": moves(),
            "storyboard": [
                {"t_s": 0.5, "segment": "hook",
                 "shot": "Real app icon snaps in",
                 "ui_source": "real"},
                {"t_s": 3.5, "segment": "reveal",
                 "shot": "Real log panels reveal",
                 "ui_source": "real"},
                {"t_s": 7.5, "segment": "emphasis",
                 "shot": "Real tide dial close-up",
                 "ui_source": "real"},
                {"t_s": 10.5, "segment": "cta",
                 "shot": "Real end card settles",
                 "ui_source": "real"},
                {"t_s": 11.5, "segment": "cta",
                 "shot": "Real end card loop breath",
                 "ui_source": "real"}],
            "exports": [{"kind": "mp4", "sha256": "e" * 64,
                         "aspect": "9:16", "width": 1080,
                         "height": 1920}],
            "verification": {"verified": True, "frames": 288,
                             "sha256": "e" * 64},
            "captions": [
                {"start_s": i * 3.0, "end_s": i * 3.0 + 3.0,
                 "text": t}
                for i, t in enumerate([
                    "The tide log writes itself",
                    "Panels reveal the day",
                    "The dial shows the tide",
                    "Start free today"])],
            "probes": [
                {"t_s": 1.5, "expect_segment": "hook",
                 "expect_move": "m1"},
                {"t_s": 8.0, "expect_segment": "emphasis",
                 "expect_move": "m4"},
                {"t_s": 11.0, "expect_segment": "cta",
                 "expect_move": "m5"}],
            "duration_s": 12.0, "fps": 24,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = movelib.movelib_compile(
            data["title"], data["brief"], data["remix"],
            **movelib._movelib_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["brief"], data["remix"]),
            movelib._movelib_kwargs(data))


def report_of(data):
    return movelib.movelib_report(movelib.movelib_plan(data))


def codes_of(data):
    return set(report_of(data)["by_code"])


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class MovelibCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = movelib.movelib_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["references"], 2)
        self.assertEqual(st["moves"], 6)
        self.assertEqual(st["segments"], 4)
        self.assertEqual(st["storyboard_frames"], 5)
        self.assertEqual(
            st["tags"],
            ["cta", "emphasis", "hook", "loop",
             "reveal", "transition"])
        self.assertEqual(st["references_used"],
                         ["aurora", "kettle"])
        self.assertEqual(st["max_similarity"], 0.5)
        self.assertEqual(st["min_study_coverage"], 0.95)
        self.assertEqual(st["aspect"], "9:16")
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 288)
        self.assertTrue(st["ship_ready"])

    def test_at_1_5s_state(self):
        args, kwargs = args_kwargs()
        at = movelib.movelib_at(*args, 1.5, **kwargs)
        self.assertEqual(at["sha256"], AT_SHA)
        self.assertEqual(at["frame"], 36)
        self.assertEqual(at["segment"], "hook")
        self.assertEqual(at["moves"], ["m1"])
        self.assertEqual(at["tags"], ["hook"])
        self.assertEqual(at["references"], ["aurora"])
        self.assertEqual(at["caption"],
                         "The tide log writes itself")

    def test_at_later(self):
        args, kwargs = args_kwargs()
        at = movelib.movelib_at(*args, 11.0, **kwargs)
        self.assertEqual(at["segment"], "cta")
        self.assertEqual(at["moves"], ["m5", "m6"])

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            movelib.movelib_at(*args, 1.5, **kwargs),
            movelib.movelib_at(*args, 1.5, **kwargs))
        self.assertEqual(
            movelib.movelib_compile(*args, **kwargs),
            movelib.movelib_compile(*args, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for t_s in (-1, 12, 99):
            with self.assertRaises(ValueError):
                movelib.movelib_at(*args, t_s, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            movelib.movelib_compile("", {}, [])
        with self.assertRaises(ValueError):
            movelib.movelib_compile("t", {}, "nope")
        with self.assertRaises(ValueError):
            movelib.movelib_compile(
                "t", brief(), remix(), fps="fast")
        with self.assertRaises(ValueError):
            movelib.movelib_compile(
                "t", brief(), remix(), fps=0)
        with self.assertRaises(ValueError):
            movelib.movelib_compile("t", brief(), [])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            movelib.movelib_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            movelib.movelib_chapters_text(*args, **kwargs)),
            CHAPTERS_SHA)
        self.assertEqual(text_sha(
            movelib.movelib_manifest_text(*args, **kwargs)),
            MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            movelib.movelib_export_json_text(*args, **kwargs)),
            EXPORT_JSON_SHA)
        csv = movelib.movelib_export_csv_text(*args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)
        self.assertEqual(csv.splitlines()[1],
                         "hook,0.000,3.000,m1,0.40")

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = movelib.movelib_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["movelib_ready"])
        self.assertTrue(report["movelib_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"movelib-licence", "movelib-caption-coverage"})

    def test_warn_report(self):
        rows = moves() + [
            {"id": "m7", "reference": "kettle",
             "name": "spare flourish", "tag": "emphasis",
             "start_s": 6.0, "end_s": 7.0,
             "measured": {"duration_s": 1.0,
                          "easing": "spring",
                          "peak_speed": 1.0}}]
        report = report_of(bundle(moves=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_bad_brief_block(self):
        bad = brief()
        bad["hook"] = ""
        self.assertIn("movelib-bad-brief",
                      codes_of(bundle(brief=bad)))
        self.assertIn("movelib-bad-brief",
                      codes_of(bundle(brief=None)))

    def test_bad_and_duplicate_reference_block(self):
        rows = references()
        rows[0]["sha256"] = "nope"
        self.assertIn("movelib-bad-reference",
                      codes_of(bundle(references=rows)))
        rows = references()
        rows[1]["id"] = "aurora"
        self.assertIn("movelib-bad-reference",
                      codes_of(bundle(references=rows)))

    def test_unofficial_and_thin_study_block(self):
        rows = references()
        rows[0]["official_upload"] = False
        self.assertIn("movelib-unofficial",
                      codes_of(bundle(references=rows)))
        rows = references()
        rows[0]["study_only"] = False
        self.assertIn("movelib-unofficial",
                      codes_of(bundle(references=rows)))
        rows = references()
        rows[1]["frames_studied"] = 100
        self.assertIn("movelib-thin-study",
                      codes_of(bundle(references=rows)))

    def test_bad_move_and_overlap_block(self):
        rows = moves()
        rows[0]["tag"] = "spin"
        self.assertIn("movelib-bad-move",
                      codes_of(bundle(moves=rows)))
        rows = moves()
        rows[0]["measured"]["duration_s"] = 9.0
        self.assertIn("movelib-bad-move",
                      codes_of(bundle(moves=rows)))
        rows = moves()
        rows[1]["start_s"] = 1.0
        rows[1]["measured"]["duration_s"] = 4.0
        self.assertIn("movelib-move-overlap",
                      codes_of(bundle(moves=rows)))

    def test_bad_segment_and_copying_block(self):
        rows = remix()
        rows[0]["move_ids"] = ["nope"]
        self.assertIn("movelib-bad-segment",
                      codes_of(bundle(remix=rows)))
        rows = remix()
        rows[0]["similarity"] = 0.9
        self.assertIn("movelib-copying",
                      codes_of(bundle(remix=rows)))
        rows = remix()
        rows[0]["copied_assets"] = True
        self.assertIn("movelib-copying",
                      codes_of(bundle(remix=rows)))

    def test_unaligned_tiling_duration_block(self):
        rows = remix()
        rows[0]["end_s"] = 3.01
        rows[1]["start_s"] = 3.01
        self.assertIn("movelib-unaligned",
                      codes_of(bundle(remix=rows)))
        rows = remix()
        rows[1]["start_s"] = 3.5
        self.assertIn("movelib-tiling",
                      codes_of(bundle(remix=rows)))
        self.assertIn("movelib-bad-duration",
                      codes_of(bundle(duration_s=13.0)))

    def test_single_reference_block(self):
        rows = remix()
        rows[1]["move_ids"] = ["m2"]
        rows[2]["move_ids"] = ["m2"]
        rows[3]["move_ids"] = ["m5"]
        self.assertIn("movelib-single-reference",
                      codes_of(bundle(remix=rows)))

    def test_bad_storyboard_block(self):
        rows = copy.deepcopy(bundle()["storyboard"])
        rows[0]["ui_source"] = "mock"
        self.assertIn("movelib-bad-storyboard",
                      codes_of(bundle(storyboard=rows)))
        rows = copy.deepcopy(bundle()["storyboard"])[:3]
        self.assertIn("movelib-bad-storyboard",
                      codes_of(bundle(storyboard=rows)))
        rows = copy.deepcopy(bundle()["storyboard"])
        rows[0]["t_s"] = 2.5
        self.assertIn("movelib-bad-storyboard",
                      codes_of(bundle(storyboard=rows)))
        rows = copy.deepcopy(bundle()["storyboard"])
        rows[1]["segment"] = "hook"
        self.assertIn("movelib-bad-storyboard",
                      codes_of(bundle(storyboard=rows)))

    def test_export_and_verification_block(self):
        exports = [{"kind": "mov", "sha256": "e" * 64,
                    "aspect": "9:16", "width": 1080,
                    "height": 1920}]
        codes = codes_of(bundle(exports=exports))
        self.assertIn("movelib-bad-export", codes)
        self.assertIn("movelib-missing-mp4", codes)
        self.assertIn("movelib-unverified", codes)
        self.assertIn(
            "movelib-unverified",
            codes_of(bundle(
                verification={"verified": True, "frames": 1,
                              "sha256": "e" * 64})))
        exports = [{"kind": "mp4", "sha256": "e" * 64,
                    "aspect": "9:16", "width": 1000,
                    "height": 1920}]
        self.assertIn("movelib-bad-export",
                      codes_of(bundle(exports=exports)))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.5, "expect_segment": "reveal",
                   "expect_move": "m1"}]
        self.assertIn("movelib-probe-mismatch",
                      codes_of(bundle(probes=probes)))
        probes = [{"t_s": 99.0, "expect_segment": "hook"}]
        self.assertIn("movelib-probe-unknown",
                      codes_of(bundle(probes=probes)))

    def test_big_and_outside_caption_block(self):
        captions = [{"start_s": 0.0, "end_s": 12.0,
                     "text": "x" * 43}]
        self.assertIn("movelib-big-caption",
                      codes_of(bundle(captions=captions)))
        captions = [{"start_s": 11.0, "end_s": 13.0,
                     "text": "late"}]
        self.assertIn("movelib-caption-outside",
                      codes_of(bundle(captions=captions)))

    def test_fast_caption_warns_alone(self):
        captions = copy.deepcopy(bundle()["captions"])
        captions[0]["text"] = "one two three four five"
        captions[0]["end_s"] = 1.0
        report = report_of(bundle(captions=captions))
        self.assertIn("movelib-fast-caption", report["by_code"])

    def test_unlabelled_warns(self):
        rows = remix()
        rows[0]["label"] = ""
        report = report_of(bundle(remix=rows))
        self.assertIn("movelib-unlabelled", report["by_code"])

    def test_board_and_status_block(self):
        self.assertIn("movelib-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("movelib-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("movelib-output-failed",
                      codes_of(bundle(status="failed")))

    def test_licence_and_invalid_block(self):
        self.assertIn("movelib-licence",
                      codes_of(bundle(licence="MIT")))
        self.assertIn("movelib-invalid-input",
                      codes_of(bundle(remix="nope")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("movelib-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "movelib-licence",
             "reason": "declared for the test"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = movelib.movelib_coverage()
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "brief", "references", "moves",
             "remix", "storyboard", "ship"])

    def test_text_and_check(self):
        plan = movelib.movelib_plan(bundle())
        check = movelib.movelib_check(plan)
        self.assertTrue(check["ok"])
        text = movelib.movelib_text(plan)
        self.assertIn("movelib_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = movelib.HANDLERS["film.movelib"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["movelib_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = movelib.HANDLERS["film.movelib"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/movelib_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 330)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"], COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["movelib_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["movelib_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["movelib_failure"]), BAD_SHA)


class MovelibRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.movelib", movelib.HANDLERS)
        self.assertIn("film.movelib", movelib.INFO)
        self.assertEqual(len(core.HANDLERS), 339)
        plan_dict = core.plan(
            "مكتبة حركة دراسة مرجعيات رفعات رسمية "
            "حركات مقاسة ريمكس movelib motion library")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.movelib", ids)


class MovelibExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = movelib.movelib_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = remix()
        snapshot = copy.deepcopy(rows)
        data = bundle()
        movelib.movelib_compile(
            "movelib-demo", data["brief"], rows,
            **movelib._movelib_kwargs(data))
        self.assertEqual(rows, snapshot)

    def test_probe_states(self):
        args, kwargs = args_kwargs()
        out = movelib.movelib_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"] for r in out["probes"]))

    def test_duration_derived_from_segments(self):
        args, kwargs = args_kwargs()
        kwargs["duration_s"] = None
        out = movelib.movelib_compile(*args, **kwargs)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
