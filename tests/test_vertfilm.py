"""اختبارات بوابة film.vertfilm (الفيلم العمودي
الإجرائي).

عناصر إثبات القلم الحي نفسها (فيلم فجر عمودي:
3 مشاهد بأشكال كود وإشارات مولّدة)؛ قاموس التقرير
وهاشاته وSVG وWAV معاد إنتاجها حرفيًا: الجيدة
26d6169d… والسيئة 125914f9… (خطآن) والتحذيرية
21f85367… (مشهد صامت).
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, vertfilm

PEN_GOOD_SHA = ("26d6169d79f806d0fee93ceca80c43952de53b"
                "dc9e0c2240fe9cae17811b0859")
PEN_BAD_SHA = ("125914f9cbc61a429184f6bc00445a42e41349"
               "5ab5abeb322421fa795a5337a1")
PEN_WARN_SHA = ("21f85367b5213046ef2b86901138106831542"
                "3b4bf0b19b44de88c63ef7bbf2c")
PEN_FILM_SHA = ("c349329b20dea5f25e58d509ce133f6c3a49e"
                "26a55974f8e1f45cfa7bbd0ca2a")
PEN_AUDIO_SHA = ("b5fb76d97eda41515244c4402b1ad776c1f1f"
                 "3e3f63392e9c8f428b91ce6a5d4")
PEN_SVG_SHA = ("d70e83959f27479f36002ffa6ea8ab21a4f710"
               "58b9de84142a62b52bdd5b15d5")
PEN_WAV_SHA = ("0206333e74ac1f7c8beb6ed33fdbd25fab369b"
               "15ad12eb1a6dabf10b2ed0d3b3")
PNG_SHA = ("a3361cdd563adf552c9b235afd0a34063cfe6a970e"
           "ee585422234bef2fd8e6f0")


def scenes():
    return [
        {"id": "dawn", "duration_s": 2.0,
         "caption": "the sun rises",
         "shapes": [
             {"id": "sun", "kind": "circle", "x": 200,
              "y": 620, "r": 70, "vy": -120},
             {"id": "ground", "kind": "rect", "x": 0,
              "y": 820, "w": 540, "h": 140}],
         "cues": [{"id": "tone-dawn", "kind": "tone",
                   "start": 0.0, "duration": 1.6,
                   "freq": 392, "gain": 0.5}]},
        {"id": "flight", "duration_s": 2.0,
         "caption": "a bird crosses",
         "shapes": [
             {"id": "bird", "kind": "line", "x": 40,
              "y": 300, "x2": 120, "y2": 260, "vx": 140},
             {"id": "sun", "kind": "circle", "x": 200,
              "y": 380, "r": 70, "vy": -30}],
         "cues": [{"id": "tone-flight", "kind": "tone",
                   "start": 0.2, "duration": 1.4,
                   "freq": 523, "gain": 0.5}]},
        {"id": "title", "duration_s": 2.0,
         "caption": "dawn film",
         "shapes": [
             {"id": "word", "kind": "text", "x": 150,
              "y": 700, "text": "DAWN", "vy": -60},
             {"id": "sun", "kind": "circle", "x": 200,
              "y": 320, "r": 70}],
         "cues": [{"id": "noise-title", "kind": "noise",
                   "start": 0.0, "duration": 0.8,
                   "gain": 0.3},
                  {"id": "tone-title", "kind": "tone",
                   "start": 1.0, "duration": 0.9,
                   "freq": 659, "gain": 0.5}]}]


def bundle(**over):
    data = {"film": {"name": "dawn-film"},
            "licence": "MIT", "title": "dawn-film",
            "scenes": scenes(),
            "width": 540, "height": 960, "fps": 24,
            "sample_rate": 8000,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = vertfilm.vertfilm_compile(
            data["title"], data["scenes"], data["width"],
            data["height"], data["fps"],
            data["sample_rate"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = scenes()
    bad[0]["shapes"][0]["x"] = 520
    return bundle(licence="GPL-3.0", scenes=bad)


def warn_bundle():
    quiet = scenes()
    quiet[1]["cues"] = []
    return bundle(scenes=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class VertfilmCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = vertfilm.vertfilm_report(
            vertfilm.vertfilm_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["vertfilm_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_FILM_SHA)
        self.assertEqual(report["facts"]["scenes"], 3)
        self.assertEqual(report["facts"]["frames"], 144)

    def test_pen_proof_bad_exact(self):
        report = vertfilm.vertfilm_report(
            vertfilm.vertfilm_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            vertfilm.vertfilm_text(
                vertfilm.vertfilm_plan(bad_bundle())),
            "vertfilm: 2 error(s), 0 warning(s), "
            "vertfilm_ready=False — BLOCKED\n"
            "[vertfilm-licence] licence 'GPL-3.0' "
            "is not MIT\n"
            "[vertfilm-out-of-frame] shape(s) leave "
            "the vertical frame: ['sun']")

    def test_pen_proof_warn_exact(self):
        report = vertfilm.vertfilm_report(
            vertfilm.vertfilm_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report, "warning"),
                         ["vertfilm-silent-scene"])

    def test_compile_tiles_and_counts(self):
        req = vertfilm.vertfilm_compile(
            "dawn-film", scenes(), 540, 960, 24, 8000)
        self.assertEqual(
            [s["start_s"] for s in req["scenes"]],
            [0.0, 2.0, 4.0])
        self.assertEqual(req["stats"]["frames"], 144)
        self.assertEqual(req["stats"]["duration_s"], 6.0)
        self.assertEqual(req["stats"]["samples"], 48000)
        self.assertEqual(
            req["stats"]["caption_coverage"], 1.0)
        self.assertEqual(req["sha256"], PEN_FILM_SHA)
        self.assertEqual(req["audio_sha256"],
                         PEN_AUDIO_SHA)

    def test_audio_measured_on_samples(self):
        req = vertfilm.vertfilm_compile(
            "dawn-film", scenes(), 540, 960, 24, 8000)
        self.assertTrue(0.4 < req["stats"]["peak"] <= 0.99)
        self.assertGreater(req["stats"]["rms"], 0.05)
        loud_scenes = scenes()
        loud_scenes[0]["cues"][0]["gain"] = 1.4
        loud = vertfilm.vertfilm_compile(
            "dawn-film", loud_scenes, 540, 960, 24, 8000)
        self.assertGreater(loud["stats"]["peak"], 0.99)

    def test_overlap_overrun_static_measured(self):
        messy = scenes()
        messy[1]["cues"].append(
            {"id": "extra", "kind": "tone", "start": 0.5,
             "duration": 2.5, "freq": 440, "gain": 0.2})
        messy[2]["shapes"][0]["vy"] = 0
        req = vertfilm.vertfilm_compile(
            "dawn-film", messy, 540, 960, 24, 8000)
        self.assertTrue(req["stats"]["audio_overlaps"])
        self.assertEqual(req["stats"]["audio_overruns"],
                         ["extra"])
        self.assertEqual(req["stats"]["static_scenes"],
                         ["title"])

    def test_svg_wav_png_hashes(self):
        svg = vertfilm.vertfilm_svg_text(
            "dawn-film", scenes(), 540, 960, 24, 8000)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        wav = vertfilm.vertfilm_wav_bytes(
            "dawn-film", scenes(), 540, 960, 24, 8000)
        self.assertEqual(
            hashlib.sha256(wav).hexdigest(), PEN_WAV_SHA)
        self.assertEqual(wav[:4], b"RIFF")
        self.assertEqual(len(wav), 44 + 48000 * 2)
        png = vertfilm.vertfilm_png_bytes(
            "dawn-film", scenes(), 540, 960, 24, 8000)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_structural_refusals(self):
        good = scenes()
        for args in (
                ("", good, 540, 960, 24, 8000),
                ("t", [], 540, 960, 24, 8000),
                ("t", good, 960, 540, 24, 8000),
                ("t", good + good[:1], 540, 960, 24, 8000),
                ("t", [dict(good[0], duration_s=0)],
                 540, 960, 24, 8000),
                ("t", [dict(good[0], shapes=[
                    {"kind": "blob"}])],
                 540, 960, 24, 8000),
                ("t", [dict(good[0], cues=[
                    {"kind": "tone", "duration": 1,
                     "freq": 0}])], 540, 960, 24, 8000),
                ("t", good, 540, 960, 0, 8000)):
            with self.assertRaises(ValueError):
                vertfilm.vertfilm_compile(*args)


class VertfilmGateTests(unittest.TestCase):
    def test_clipping_and_overrun_block(self):
        loud = scenes()
        loud[0]["cues"][0]["gain"] = 1.4
        loud[1]["cues"][0]["duration"] = 3.0
        result = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(bundle(scenes=loud)))
        self.assertIn("vertfilm-clipping",
                      codes(result, "error"))
        self.assertIn("vertfilm-audio-overrun",
                      codes(result, "error"))

    def test_caption_coverage_and_speed(self):
        bare = scenes()
        bare[0]["caption"] = ""
        bare[1]["caption"] = ""
        bare[2]["caption"] = "x" * 80
        result = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(bundle(scenes=bare)))
        self.assertIn("vertfilm-caption-coverage",
                      codes(result, "error"))
        self.assertIn("vertfilm-fast-caption",
                      codes(result, "warning"))

    def test_static_and_overlap_warn(self):
        still = scenes()
        for shape in still[0]["shapes"]:
            shape["vy"] = 0
        still[2]["cues"][1]["start"] = 0.4
        result = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(bundle(scenes=still)))
        self.assertIn("vertfilm-static-scene",
                      codes(result, "warning"))
        self.assertIn("vertfilm-audio-overlap",
                      codes(result, "warning"))
        self.assertTrue(result["ok"])

    def test_licence_and_film(self):
        result = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(bundle(
                film={}, licence="GPL-3.0")))
        self.assertIn("vertfilm-film-undeclared",
                      codes(result, "error"))
        self.assertIn("vertfilm-licence",
                      codes(result, "error"))

    def test_status(self):
        for status, code in (
                ("failed", "vertfilm-output-failed"),
                ("weird", "vertfilm-status-unknown")):
            result = vertfilm.vertfilm_check(
                vertfilm.vertfilm_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["sha256"] = "0" * 64
        result = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(data))
        self.assertIn("vertfilm-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["vertfilm_ready"])

    def test_invalid_input_finding(self):
        result = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(bundle(
                scenes=[dict(scenes()[0],
                             duration_s=0)])))
        self.assertIn("vertfilm-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(bundle(
                scenes=warn_bundle()["scenes"],
                accepted=[{
                    "code": "vertfilm-silent-scene",
                    "reason": "flight is silent by design"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["vertfilm-silent-scene"])
        bad = vertfilm.vertfilm_check(
            vertfilm.vertfilm_plan(bundle(
                scenes=warn_bundle()["scenes"],
                accepted=[
                    {"code": "vertfilm-silent-scene"},
                    {"code": "vertfilm-nope",
                     "reason": "x"}])))
        self.assertIn("vertfilm-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("vertfilm-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = vertfilm.vertfilm_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            vertfilm.vertfilm_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            vertfilm.vertfilm_check({"kind": "liveboard"})
        with self.assertRaises(ValueError):
            vertfilm.vertfilm_plan("nope")

    def test_report_text_coverage(self):
        plan = vertfilm.vertfilm_plan(bundle())
        self.assertEqual(
            vertfilm.vertfilm_report(plan)["by_code"], {})
        self.assertEqual(
            vertfilm.vertfilm_text(plan),
            "vertfilm: 0 error(s), 0 warning(s), "
            "vertfilm_ready=True — SHIPS")
        coverage = vertfilm.vertfilm_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class VertfilmRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.vertfilm", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 288)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.vertfilm"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["vertfilm_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_FILM_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.vertfilm"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.vertfilm")

    def test_plan_trigger(self):
        plan = core.plan("vertfilm procedural vertical")
        self.assertIn("film.vertfilm",
                      [s["id"] for s in plan["steps"]])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.vertfilm"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/vertfilm_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 212)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_FILM_SHA)
        self.assertEqual(
            report_sha(demo["vertfilm_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["vertfilm_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["vertfilm_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
