"""اختبارات بوابة film.clayscript (صلصال نصي).

مقطع إثبات القلم الحي نفسه (clayscript-harbour-
demo: 3 مشاهد و12 ثانية و144 وضعية و5 ترجمات)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع
والبيان وتصدير JSON بصيغة حزمة القلم وCSV ولوحة
PNG كلها مطابقة لملفات القلم المنشورة. السيئة
رخصة MIT ومصيّر سحابي، والتحذيرية خاصة بالوردة
(مصيّر blender-local ومسار المضيف غير مُختبَر؛
القلم لا تحذير عنده) وموثّقتان. blob bd66a138.
"""
import copy
import hashlib
import json
import unittest

from white_rose import clayscript

GOOD_SHA = "0a39bf722d8caac0eb7ed6427afba5d73f4d993fbbc966122b5cf00650f4031d"
BAD_SHA = "ad27483841ddc6a19aafc25c4bf08a8aecc15014fdb312a164b6c1d8b8315e33"
WARN_SHA = "12b8d3af2ed067ca72816b920a98b64abfcb3565830b9ff315f9a94d774abbfb"
COMPILE_SHA = "8f88de30c386f318655cbd0ae72005309d2cc4a7f37faeee116bacea935ed838"
MANIFEST_SHA = "61733b8e"
EXPORT_JSON_SHA = "ea60dc39"
EXPORT_CSV_SHA = "39579791"
PNG_SHA = "3cf85c2b556d674d4d541df3fdeeda900c9742c94778cde22d509bdd9eb730b4"


def bundle(mutate=None):
    data = copy.deepcopy(clayscript.clayscript_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = clayscript._clayscript_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def blender_host(data):
    data["renderer"] = "blender-local"


def report_of(data):
    return clayscript.clayscript_report(
        clayscript.clayscript_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ClayscriptCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["scenes"], 3)
        self.assertEqual(out["seconds"], 12.0)
        self.assertEqual(out["poses"], 144)
        self.assertEqual(out["min_gap"], 0.05)
        self.assertEqual(out["captions"], 5)

    def test_units_parse_measure(self):
        film = clayscript.clayscript_parse(
            clayscript.CLAYSCRIPT_DEMO_SCRIPT)
        self.assertEqual(film["title"], "harbour-tea")
        self.assertEqual(len(film["scenes"]), 3)
        self.assertEqual(
            clayscript.clayscript_pose_rate(film), 12.0)
        measure = clayscript.clayscript_measure_scene(
            film, film["scenes"][0])
        self.assertEqual(measure["poses"], 48)
        self.assertAlmostEqual(measure["min_gap"], 0.2,
                               places=3)
        self.assertEqual(measure["step_lengths"]["girl"],
                         0.4)
        self.assertAlmostEqual(
            clayscript.clayscript_position(
                film["scenes"][0]["moves"][0], 0.5)[0],
            -0.8, places=9)
        timeline = clayscript.clayscript_timeline(film)
        self.assertEqual([r["poses"] for r in timeline],
                         [48, 60, 36])
        self.assertEqual(timeline[-1]["end"], 12.0)

    def test_units_voice_cards_cache(self):
        self.assertEqual(
            clayscript.clayscript_line_seconds(
                "one two three four five"), 2.0)
        film = clayscript.clayscript_parse(
            clayscript.CLAYSCRIPT_DEMO_SCRIPT)
        caps = clayscript.clayscript_captions(film)
        self.assertEqual(len(caps), 5)
        self.assertTrue(all(len(c["text"]) <= 42
                            for c in caps))
        self.assertTrue(all(c["end"] > c["start"]
                            for c in caps))
        cards = clayscript.clayscript_cards(film, "paper")
        self.assertEqual(len(cards["talk"]), 5)
        self.assertTrue(all(cards["blinks"][n]
                            for n in film["cast"]))
        self.assertEqual(
            sum(len(v) for v in cards["blinks"].values()),
            7)
        data = bundle()
        self.assertEqual(data["cache"]["rerender"], ["s2"])
        self.assertEqual(data["cache"]["reused"],
                         ["s1", "s3"])
        cache = clayscript.clayscript_cache(
            film, data["previous_hashes"])
        self.assertEqual(cache["rerender"], ["s2"])

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted",
                            "clay_licence")}
        pen["licence"] = data["clay_licence"]
        pairs = (
            (clayscript.clayscript_manifest_text(data),
             MANIFEST_SHA),
            (clayscript.clayscript_export_json_text(pen),
             EXPORT_JSON_SHA),
            (clayscript.clayscript_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("s2,harbour,4.0,9.0,60,0.05",
                      clayscript.clayscript_export_csv_text(
                          data))
        self.assertIn("scene s1 kitchen 0.0-4.0s poses 48",
                      clayscript.clayscript_manifest_text(
                          data))
        self.assertEqual(data["outputs"]["film"]["file"],
                         "clay/harbour-tea.clayscript.json")

    def test_png_board(self):
        data = bundle()
        png = clayscript.clayscript_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            clayscript.clayscript_compile("", {})
        with self.assertRaises(ValueError):
            clayscript.clayscript_plan("nope")
        with self.assertRaises(ValueError):
            clayscript.clayscript_parse(
                "film: x\nbogus line\n")
        with self.assertRaises(ValueError):
            clayscript.clayscript_parse(
                'say: girl at 0 "hi"\n')
        film = clayscript.clayscript_parse(
            clayscript.CLAYSCRIPT_DEMO_SCRIPT)
        with self.assertRaises(ValueError):
            clayscript.clayscript_cards(film, "neon")

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["outputs"])
        clayscript._clayscript_compile_bundle(data)
        self.assertEqual(data["outputs"], snapshot)


class ClayscriptGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["clayscript_ready"])

        def cloud(data):
            data["renderer"] = "cloud-clay"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(blender_host))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("clayscript-blender-host",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_script_motion_block(self):
        def overlap(data):
            data["script"] = data["script"].replace(
                "move: boy from 1.4,0 to 0.9,0 foot 0 "
                "steps 2",
                "move: boy from 1.4,0 to -0.1,0 foot 0.3 "
                "steps 0")
        rep = report_of(bundle(overlap))
        self.assertIn("clayscript-motion", rep["by_code"])
        msgs = " ".join(f["message"]
                        for f in rep["findings"])
        self.assertIn("inside anything", msgs)
        self.assertIn("floating", msgs)
        self.assertIn("slides", msgs)
        self.assertFalse(rep["ok"])

        def garbage(data):
            data["script"] = "film: x\nbogus line\n"
        # compile cannot hold garbage: judge declared
        data = bundle()
        garbage(data)
        rep = report_of(data)
        self.assertIn("clayscript-script", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_voice_cards_cache_block(self):
        def captions(data):
            data["captions"] = {"count": 99}
        rep = report_of(bundle(captions))
        self.assertIn("clayscript-voice", rep["by_code"])

        def cards(data):
            data["cards"] = {"style": "neon", "talk": 5,
                             "blinks": 7}
        rep = report_of(bundle(cards))
        self.assertIn("clayscript-cards", rep["by_code"])

        def cache(data):
            data["cache"] = {"rerender": [],
                             "reused": ["s1", "s2", "s3"]}
        rep = report_of(bundle(cache))
        self.assertIn("clayscript-cache", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_licence_local_block(self):
        def assets(data):
            data["clay_licence"] = {
                "code": "MIT", "assets_bundled": True}
        rep = report_of(bundle(assets))
        self.assertIn("clayscript-clay-licence",
                      rep["by_code"])

        def hosted(data):
            data["voice"] = "hosted-cloud"
            data["remote_asset"] = \
                "https://example.invalid/x.blend"
        rep = report_of(bundle(hosted))
        self.assertIn("clayscript-local", rep["by_code"])
        self.assertGreaterEqual(rep["errors"], 2)

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["poses"] = 99
        rep = report_of(data)
        self.assertIn("clayscript-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["clayscript_verified"])

    def test_accepted_waiver(self):
        data = bundle(blender_host)
        data["accepted"] = [{
            "code": "clayscript-blender-host",
            "reason": "host path accepted untested"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "clayscript-blender-host"}]
        rep = report_of(data)
        self.assertIn("clayscript-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = clayscript.clayscript_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "script", "motion", "voice", "cards",
            "cache", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = clayscript.clayscript_plan(bundle())
        check = clayscript.clayscript_check(plan)
        self.assertTrue(check["ok"])
        text = clayscript.clayscript_text(plan)
        self.assertIn("clayscript_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            clayscript.clayscript_check({})
        self.assertEqual(str(ctx.exception),
                         "not a clayscript_plan dict")

    def test_handler_measure_and_declared(self):
        handler = clayscript.HANDLERS["film.clayscript"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["clayscript_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["clayscript_ready"])

    def test_handler_rejects(self):
        handler = clayscript.HANDLERS["film.clayscript"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ClayscriptRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.clayscript", clayscript.HANDLERS)
        self.assertIn("film.clayscript", clayscript.INFO)

    def test_factory_binding(self):
        self.assertEqual(
            clayscript.clayscript_check.__name__,
            "clayscript_check")
        self.assertEqual(
            clayscript.clayscript_check.__module__,
            "white_rose.clayscript")
        self.assertIn("clayscript_plan",
                      clayscript.clayscript_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/clayscript_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 381)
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
            report_sha(demo["clayscript_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["clayscript_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["clayscript_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
