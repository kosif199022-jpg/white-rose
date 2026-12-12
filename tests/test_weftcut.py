"""اختبارات بوابة film.weftcut (خط زمني يقوده وكيل).

مقطع إثبات القلم الحي نفسه (weftcut-harbour-demo:
11 مقطعًا وموتيفان ونهاية 360 إطارًا وفرق 4)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع
والبيان وتصدير JSON بصيغة حزمة القلم وCSV ولوحة
PNG كلها مطابقة لملفات القلم المنشورة. السيئة
رخصة MIT ومصيّر سحابي، والتحذيرية خاصة بالوردة
(لا محرك نسخ محلي؛ القلم لا تحذير عنده)
وموثّقتان. blob 5884e4a3 عند a2cd90b.
"""
import copy
import hashlib
import json
import unittest

from white_rose import weftcut

GOOD_SHA = "4aabaa307240dd29bab5f03071871cfb4ef486240128a81f998cef2889278d52"
BAD_SHA = "04e8323376ff107fe6461f38bf480756e7bfdaf172a0e216d599437978f7fc21"
WARN_SHA = "fa185702151aad53a9f64a7d7d12ff1981812f68c64bc2bcde38b36d61d13450"
COMPILE_SHA = "d096c54481d6f3f4f0645854400511fd8aff17a84f875734a560acad47f584cb"
MANIFEST_SHA = "39cff966"
EXPORT_JSON_SHA = "a521197c"
EXPORT_CSV_SHA = "633bdd6e"
PNG_SHA = "b5358bab2ceef23aa700196988b6209e7cc6fa65d814e655430cd2ccf5152b8b"


def bundle(mutate=None):
    data = copy.deepcopy(weftcut.weftcut_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = weftcut._weftcut_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def no_transcription(data):
    data["transcription"] = "none"


def report_of(data):
    return weftcut.weftcut_report(
        weftcut.weftcut_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class WeftcutCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["fps"], 30)
        self.assertEqual(out["clips"], 11)
        self.assertEqual(out["motifs"], 2)
        self.assertEqual(out["end_f"], 360)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertEqual(len(out["diff"]), 4)

    def test_units(self):
        data = bundle()
        timeline = weftcut.weftcut_timeline(data)
        self.assertEqual(timeline["end_f"], 360)
        for row in ("a_roll", "b_roll", "captions",
                    "motifs"):
            self.assertTrue(timeline["rows"][row])
        landed = weftcut.weftcut_apply_ops(
            data["before_clips"], data["session"]["ops"])
        self.assertEqual({c["id"] for c in landed},
                         {c["id"] for c in data["clips"]})
        kinds = {d["clip"]: d["kind"]
                 for d in data["session"]["diff"]}
        self.assertEqual(kinds, {"t1": "changed",
                                 "b1": "changed",
                                 "t-old": "gone",
                                 "t2": "new"})
        split = weftcut.weftcut_apply_ops(
            data["clips"],
            [{"op": "split", "clip": "a1", "at_f": 180}])
        self.assertIn("a1b", {c["id"] for c in split})
        motif = data["motifs"][0]
        self.assertEqual(
            weftcut.weftcut_motif_frame(motif, 100),
            weftcut.weftcut_motif_frame(motif, 100))
        self.assertNotEqual(
            weftcut.weftcut_motif_frame(motif, 100)["hash"],
            weftcut.weftcut_motif_frame(motif, 150)["hash"])
        self.assertEqual(
            weftcut.weftcut_motif_frame(
                data["motifs"][1], 345)["number"], 1)
        self.assertEqual(
            weftcut.weftcut_motif_scan("x=Date.now()"),
            ["Date.now"])
        self.assertEqual(
            weftcut.weftcut_playhead_stack(data, 100)[0],
            "m1")
        self.assertEqual(weftcut.weftcut_shot_cuts(data),
                         [90, 180, 270])
        closed = weftcut.weftcut_close_gaps(
            360, data["analysis"]["pauses"])
        self.assertEqual(closed["new_duration_f"], 330)
        self.assertEqual(weftcut.weftcut_map_frame(
            closed, 240), 210)
        self.assertIsNone(weftcut.weftcut_map_frame(
            closed, 210))

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (weftcut.weftcut_manifest_text(data),
             MANIFEST_SHA),
            (weftcut.weftcut_export_json_text(pen),
             EXPORT_JSON_SHA),
            (weftcut.weftcut_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("b1,b_roll,60,150",
                      weftcut.weftcut_export_csv_text(data))
        self.assertIn("diff gone t-old 300-360",
                      weftcut.weftcut_manifest_text(data))
        self.assertEqual(data["outputs"]["project"]["file"],
                         "weft/harbour-cut.weft.json")

    def test_png_board(self):
        data = bundle()
        png = weftcut.weftcut_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            weftcut.weftcut_compile("", {})
        with self.assertRaises(ValueError):
            weftcut.weftcut_plan("nope")

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["outputs"])
        weftcut._weftcut_compile_bundle(data)
        self.assertEqual(data["outputs"], snapshot)


class WeftcutGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["weftcut_ready"])

        def cloud(data):
            data["renderer"] = "cloud-weftcut"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(no_transcription))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("weftcut-no-transcription",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_timeline_diff_motif_block(self):
        def overlap(data):
            for clip in data["clips"]:
                if clip["id"] == "c2":
                    clip["start_f"] = 60
        rep = report_of(bundle(overlap))
        self.assertIn("weftcut-timeline", rep["by_code"])

        def diff(data):
            data["session"]["diff"] = \
                data["session"]["diff"][:2]
        rep = report_of(bundle(diff))
        self.assertIn("weftcut-diff", rep["by_code"])

        def wallclock(data):
            data["motifs"][0]["source"] = \
                "draw(){ t=Date.now() }"
            data["outputs"] = weftcut.weftcut_outputs(data)
        rep = report_of(bundle(wallclock))
        self.assertIn("weftcut-motif", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_playhead_analysis_tools_block(self):
        def stack(data):
            data["playhead"]["stack"] = \
                list(reversed(data["playhead"]["stack"]))
        rep = report_of(bundle(stack))
        self.assertIn("weftcut-playhead", rep["by_code"])

        def cuts(data):
            data["analysis"]["shot_cuts"] = [90, 180]
        rep = report_of(bundle(cuts))
        self.assertIn("weftcut-analysis", rep["by_code"])

        def remote(data):
            data["tools"]["bind"] = "0.0.0.0"
            data["tools"]["model_bundled"] = True
        rep = report_of(bundle(remote))
        self.assertIn("weftcut-tools", rep["by_code"])
        self.assertGreaterEqual(rep["errors"], 2)

    def test_export_local_block(self):
        def frames(data):
            data["export"]["frames"] = 359
        rep = report_of(bundle(frames))
        self.assertIn("weftcut-export", rep["by_code"])

        def account(data):
            data["account"] = "someone"
        rep = report_of(bundle(account))
        self.assertIn("weftcut-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["end_f"] = 99
        rep = report_of(data)
        self.assertIn("weftcut-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["weftcut_verified"])

    def test_accepted_waiver(self):
        data = bundle(no_transcription)
        data["accepted"] = [{
            "code": "weftcut-no-transcription",
            "reason": "caption-free bundle accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "weftcut-no-transcription"}]
        rep = report_of(data)
        self.assertIn("weftcut-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = weftcut.weftcut_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "timeline", "diff", "motif", "playhead",
            "analysis", "tools", "export", "local",
            "ship"])

    def test_text_and_check(self):
        plan = weftcut.weftcut_plan(bundle())
        check = weftcut.weftcut_check(plan)
        self.assertTrue(check["ok"])
        text = weftcut.weftcut_text(plan)
        self.assertIn("weftcut_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            weftcut.weftcut_check({})
        self.assertEqual(str(ctx.exception),
                         "not a weftcut_plan dict")

    def test_handler_measure_and_declared(self):
        handler = weftcut.HANDLERS["film.weftcut"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["weftcut_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["weftcut_ready"])

    def test_handler_rejects(self):
        handler = weftcut.HANDLERS["film.weftcut"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class WeftcutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.weftcut", weftcut.HANDLERS)
        self.assertIn("film.weftcut", weftcut.INFO)

    def test_factory_binding(self):
        self.assertEqual(weftcut.weftcut_check.__name__,
                         "weftcut_check")
        self.assertEqual(weftcut.weftcut_check.__module__,
                         "white_rose.weftcut")
        self.assertIn("weftcut_plan",
                      weftcut.weftcut_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/weftcut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 377)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["compile_hash"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["weftcut_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["weftcut_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["weftcut_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
