"""اختبارات بوابة film.animatic (الأنيماتيك القابل
للبحث).

عناصر إثبات القلم الحي نفسها (أنيماتيك فجر: فجر/
شارع/باب/نور)؛ قاموس التقرير وهاشاته وSVG وSRT
والفصول وبيان concat معاد إنتاجها حرفيًا: الجيدة
1b7ec11a… والسيئة e823adbd… (خطآن) والتحذيرية
1b5a3dd2… (لوحة صامتة). PNG الخام e63a0513…
وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import animatic, core

PEN_GOOD_SHA = ("1b7ec11a68be333e2f7c2b8fc3372a736967881"
                "9a712432a3e12937c0c315614")
PEN_BAD_SHA = ("e823adbd3a8eea31d04efe7bd22118368f228cf"
               "e0cc44f1df8aeef8a436e95ff")
PEN_WARN_SHA = ("1b5a3dd233ad743c406a8e9bc4f7ce6a648eed"
                "6ec8e3df1d0bdb08a819766bd4")
PEN_COMPILE_SHA = ("963603cec47a0e476fc3a8ba54ab792de2e5"
                   "ce6a24f20de0e44f90730cd1e670")
PEN_SVG_SHA = ("5ec7054fdd8bb0bbdc7abe78456cc20ee58b57"
               "78509fbcefbc395d0416aa8abb")
PEN_SRT_SHA = ("53d36220e25f670d257f42676b199265550851"
               "55f738c5de5d6d841e00ef0ef5")
PEN_CHAPTERS_SHA = ("ceaf9dae4ae6b256b97a88226d6f9d3a58"
                    "b8867a02e16005b91eace55c5035c2")
PEN_MANIFEST_SHA = ("7f46856d7cf933fd9e0f5bd1767690d8d74"
                    "c0d56e16afdeb8055a9e8edfea2c9")
PNG_SHA = ("e63a0513ab72a227d1bfdbdaa0dee6dc39730f3e43"
           "cdda5b0d84f7cdea814d02")


def panels():
    return [
        {"id": "dawn", "duration_s": 3.0,
         "action": "sun rises over the rooftops",
         "dialogue": "the city wakes at dawn",
         "caption": "the city wakes at dawn",
         "camera": {"move": "pan",
                    "from": {"x": 0.3, "y": 0.5,
                             "scale": 1.0},
                    "to": {"x": 0.7, "y": 0.5,
                           "scale": 1.0}},
         "transition": {"kind": "dissolve",
                        "duration_s": 0.5},
         "audio_cue": "birds"},
        {"id": "street", "duration_s": 4.0,
         "action": "she crosses the quiet street",
         "dialogue": "she crosses before the crowd",
         "caption": "she crosses before the crowd",
         "camera": {"move": "zoom",
                    "from": {"x": 0.5, "y": 0.5,
                             "scale": 1.0},
                    "to": {"x": 0.5, "y": 0.5,
                           "scale": 1.5}},
         "transition": {"kind": "cut"},
         "audio_cue": "footsteps"},
        {"id": "door", "duration_s": 5.0,
         "action": "the old door opens slowly",
         "dialogue": "the door was never locked",
         "caption": "the door was never locked",
         "camera": {"move": "pan-zoom",
                    "from": {"x": 0.4, "y": 0.6,
                             "scale": 1.0},
                    "to": {"x": 0.6, "y": 0.45,
                           "scale": 1.4}},
         "transition": {"kind": "fade",
                        "duration_s": 0.8},
         "audio_cue": "hinge creak"},
        {"id": "light",
         "action": "light spills across the floor",
         "dialogue": "and the light came home",
         "caption": "and the light came home",
         "camera": {"move": "static"},
         "audio_cue": "warm chord"}]


def bundle(**over):
    data = {"board": {"name": "dawn-animatic"},
            "licence": "contract-only",
            "title": "dawn-animatic", "panels": panels(),
            "width": 1280, "height": 720, "fps": 24,
            "seek_times": [0.0, 4.5, 10.0],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = animatic.animatic_compile(
            data["title"], data["panels"], data["width"],
            data["height"], data["fps"],
            seek_times=data["seek_times"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = panels()
    bad[0]["transition"] = {"kind": "dissolve",
                            "duration_s": 9.0}
    return bundle(licence="GPL-3.0", panels=bad)


def warn_bundle():
    quiet = panels()
    quiet[3] = dict(quiet[3], dialogue="",
                    duration_s=2.5)
    return bundle(panels=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class AnimaticCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = animatic.animatic_report(
            animatic.animatic_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["animatic_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report["facts"]["panels"], 4)
        self.assertEqual(report["facts"]["frames"], 348)

    def test_pen_proof_bad_exact(self):
        report = animatic.animatic_report(
            animatic.animatic_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            animatic.animatic_text(
                animatic.animatic_plan(bad_bundle())),
            "animatic: 2 error(s), 0 warning(s), "
            "animatic_ready=False — BLOCKED\n"
            "[animatic-licence] licence 'GPL-3.0' "
            "is not contract-only\n"
            "[animatic-transition-too-long] transition "
            "does not fit its panels: ['dawn']")

    def test_pen_proof_warn_exact(self):
        report = animatic.animatic_report(
            animatic.animatic_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report, "warning"),
                         ["animatic-silent-panel"])

    def test_compile_tiles_and_derives(self):
        req = animatic.animatic_compile(
            "dawn-animatic", panels(), 1280, 720, 24,
            seek_times=[0.0, 4.5, 10.0])
        self.assertEqual(
            [p["start_s"] for p in req["panels"]],
            [0.0, 3.0, 7.0, 12.0])
        self.assertEqual(req["panels"][3]["duration_s"],
                         2.5)
        self.assertTrue(
            req["panels"][3]["duration_derived"])
        self.assertEqual(req["stats"]["frames"], 348)
        self.assertEqual(req["stats"]["duration_s"], 14.5)
        self.assertEqual(req["stats"]["words"], 20)
        self.assertEqual(
            req["stats"]["caption_coverage"], 1.0)
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        self.assertEqual(
            [q["panel"] for q in req["seek_probes"]],
            ["dawn", "street", "door"])

    def test_camera_measured(self):
        req = animatic.animatic_compile(
            "dawn-animatic", panels(), 1280, 720, 24)
        dawn = req["panels"][0]["camera"]
        self.assertEqual(dawn["distance"], 0.4)
        self.assertAlmostEqual(dawn["pan_speed"], 0.133333,
                               places=6)
        self.assertEqual(
            req["panels"][1]["camera"]["zoom_ratio"], 1.5)
        self.assertTrue(all(
            p["transition"]["fits"]
            for p in req["panels"]))

    def test_seek_interpolates(self):
        hit = animatic.animatic_seek(
            "dawn-animatic", panels(), 4.5, 1280, 720, 24)
        self.assertEqual(hit["panel"], "street")
        self.assertEqual(hit["offset_s"], 1.5)
        self.assertEqual(hit["frame"], 108)
        self.assertEqual(hit["camera"]["scale"], 1.1875)
        blend = animatic.animatic_seek(
            "dawn-animatic", panels(), 2.75, 1280, 720, 24)
        self.assertEqual(blend["panel"], "dawn")
        self.assertEqual(blend["transition_blend"], 0.5)
        for t in (-1.0, 14.5, 99.0):
            with self.assertRaises(ValueError):
                animatic.animatic_seek(
                    "dawn-animatic", panels(), t,
                    1280, 720, 24)

    def test_artifacts_hashes(self):
        for fn, want in (
                (animatic.animatic_svg_text, PEN_SVG_SHA),
                (animatic.animatic_srt_text, PEN_SRT_SHA),
                (animatic.animatic_chapters_text,
                 PEN_CHAPTERS_SHA),
                (animatic.animatic_manifest_text,
                 PEN_MANIFEST_SHA)):
            text = fn("dawn-animatic", panels(),
                      1280, 720, 24)
            self.assertEqual(
                hashlib.sha256(text.encode()).hexdigest(),
                want)
        png = animatic.animatic_png_bytes(
            "dawn-animatic", panels(), 1280, 720, 24)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_structural_refusals(self):
        good = panels()
        for args in (
                ("", good, 1280, 720, 24),
                ("t", [], 1280, 720, 24),
                ("t", good + good[:1], 1280, 720, 24),
                ("t", [dict(good[0], duration_s=0)],
                 1280, 720, 24),
                ("t", [dict(good[0], camera={
                    "move": "orbit"})], 1280, 720, 24),
                ("t", [dict(good[0], transition={
                    "kind": "wipe"})], 1280, 720, 24),
                ("t", [dict(good[0], transition={
                    "kind": "cut", "duration_s": 1.0})],
                 1280, 720, 24),
                ("t", good, 1280, 720, 0)):
            with self.assertRaises(ValueError):
                animatic.animatic_compile(*args)


class AnimaticGateTests(unittest.TestCase):
    def test_overflow_seek_and_coverage_block(self):
        messy = panels()
        messy[0] = dict(messy[0], duration_s=1.0)
        for i in (1, 2, 3):
            messy[i] = dict(messy[i], caption="",
                            dialogue="",
                            duration_s=5.0)
        result = animatic.animatic_check(
            animatic.animatic_plan(
                bundle(panels=messy,
                       seek_times=[99.0])))
        for code in ("animatic-dialogue-overflow",
                     "animatic-seek-unresolved",
                     "animatic-caption-coverage"):
            self.assertIn(code, codes(result, "error"))

    def test_long_static_fast_audio_caption_warn(self):
        messy = panels()
        messy[0] = dict(messy[0], duration_s=3.0,
                        caption="x" * 200,
                        audio_cue="",
                        camera={"move": "pan",
                                "from": {"x": 0.0,
                                         "y": 0.5,
                                         "scale": 1.0},
                                "to": {"x": 1.0,
                                       "y": 0.5,
                                       "scale": 1.0}})
        messy[3] = dict(messy[3], duration_s=9.0)
        result = animatic.animatic_check(
            animatic.animatic_plan(bundle(panels=messy)))
        for code in ("animatic-long-hold",
                     "animatic-static-long",
                     "animatic-fast-camera",
                     "animatic-missing-audio",
                     "animatic-fast-caption"):
            self.assertIn(code, codes(result, "warning"))

    def test_licence_and_board(self):
        result = animatic.animatic_check(
            animatic.animatic_plan(bundle(
                board={}, licence="GPL-3.0")))
        self.assertIn("animatic-board-undeclared",
                      codes(result, "error"))
        self.assertIn("animatic-licence",
                      codes(result, "error"))

    def test_status(self):
        for status, code in (
                ("failed", "animatic-output-failed"),
                ("weird", "animatic-status-unknown")):
            result = animatic.animatic_check(
                animatic.animatic_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["sha256"] = "0" * 64
        result = animatic.animatic_check(
            animatic.animatic_plan(data))
        self.assertIn("animatic-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = animatic.animatic_check(
            animatic.animatic_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["animatic_ready"])

    def test_invalid_input_finding(self):
        result = animatic.animatic_check(
            animatic.animatic_plan(bundle(
                panels=[dict(panels()[0],
                             duration_s=0)])))
        self.assertIn("animatic-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = animatic.animatic_check(
            animatic.animatic_plan(bundle(
                panels=warn_bundle()["panels"],
                accepted=[{
                    "code": "animatic-silent-panel",
                    "reason": "light speaks for itself"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["animatic-silent-panel"])
        bad = animatic.animatic_check(
            animatic.animatic_plan(bundle(
                panels=warn_bundle()["panels"],
                accepted=[
                    {"code": "animatic-silent-panel"},
                    {"code": "animatic-nope",
                     "reason": "x"}])))
        self.assertIn("animatic-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("animatic-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = animatic.animatic_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            animatic.animatic_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            animatic.animatic_check({"kind": "demostudio"})
        with self.assertRaises(ValueError):
            animatic.animatic_plan("nope")

    def test_report_text_coverage(self):
        plan = animatic.animatic_plan(bundle())
        self.assertEqual(
            animatic.animatic_report(plan)["by_code"], {})
        self.assertEqual(
            animatic.animatic_text(plan),
            "animatic: 0 error(s), 0 warning(s), "
            "animatic_ready=True — SHIPS")
        coverage = animatic.animatic_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][1],
                         "seekable")


class AnimaticRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.animatic", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 229)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.animatic"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["animatic_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.animatic"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.animatic")

    def test_plan_trigger(self):
        plan = core.plan("animatic panels seekable")
        self.assertIn("film.animatic",
                      [s["id"] for s in plan["steps"]])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.animatic"]({"board": {}})

    def test_demo_file_hash(self):
        with open("examples/animatic_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 214)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["animatic_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["animatic_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["animatic_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
