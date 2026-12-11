"""اختبارات بوابة film.springcam (كاميرا النابض).

عناصر إثبات القلم الحي نفسها (عرض فجر: فتح/بحث/
تصدير/نشر)؛ قاموس التقرير وهاشاته وSVG والفصول
وبيان الكاميرا معاد إنتاجها حرفيًا: الجيدة
aa748ede… والسيئة b7eb7836… (خطآن) والتحذيرية
c22f3c53… (نقرة بلا عنوان ومفتاح بلا اسم). PNG
الخام 56ef0232… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, springcam

PEN_GOOD_SHA = ("aa748ede330a084b0eb860b809e6ba888b43"
                "c767a2899703937b927a36b631ba")
PEN_BAD_SHA = ("b7eb7836e5dced6477b7dd34f486daa6cc2e4"
               "eddd57b1327553be38a69bf3d2d")
PEN_WARN_SHA = ("c22f3c534ef5b8a3d8a80f639cf30b0a81532"
                "d30887627cf3aa003c3c72f5268")
PEN_COMPILE_SHA = ("85e63f0943919aeca6c859ac9d9999ea930"
                   "8d39a53b78513de03f087ae8ac34a")
PEN_BAD_FACTS_SHA = ("63a4e77fd159fc4a157f2d3ce9aa0ea6b"
                     "8563ad0c539468d6b5b198f3d018fc6")
PEN_WARN_FACTS_SHA = ("6cb425d23039915c75ff97664208019c"
                      "8a64d267a89d238adf5f7dea939c9644")
PEN_SVG_SHA = ("7b07bcb5bedd3261126633373bf9f9a9aa342"
               "05414efe797817705b5f0a68071")
PEN_CHAPTERS_SHA = ("e0b3360131133e8cb43411a5e3d1ed2061"
                    "2a8c7407b19f293b548cf705cc8675")
PEN_MANIFEST_SHA = ("962eaaea9792da85bae52d9a5a1b489a17"
                    "6f8a3a20656befe764335291365db7")
PNG_SHA = ("56ef02326b277106576d49689d1b87655c970d556"
           "7087256aa98a11bac333828")


def events():
    return [
        {"t_s": 0.5, "kind": "click", "x": 300,
         "y": 250, "label": "open",
         "caption": "open panel"},
        {"t_s": 1.0, "kind": "click", "x": 380,
         "y": 300, "label": "open",
         "caption": "choose dawn scene"},
        {"t_s": 6.0, "kind": "key", "x": 900,
         "y": 500, "key": "Cmd+K", "label": "search",
         "caption": "search export command"},
        {"t_s": 6.8, "kind": "click", "x": 1250,
         "y": 420, "label": "export",
         "caption": "export the reel"},
        {"t_s": 12.0, "kind": "click", "x": 1500,
         "y": 800, "label": "publish",
         "caption": "publish it now"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT", "title": "dawn-demo",
            "events": events(), "duration_s": 14.0,
            "width": 1920, "height": 1080,
            "source_width": 1920,
            "source_height": 1080, "fps": 30,
            "idle_threshold_s": 1.2,
            "idle_speed": 4.0, "stiffness": 30.0,
            "damping_ratio": 0.9, "zoom": 1.8,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = springcam.springcam_compile(
            data["title"], data["events"],
            data["duration_s"], data["width"],
            data["height"], data["source_width"],
            data["source_height"], data["fps"],
            data["idle_threshold_s"], data["idle_speed"],
            data["stiffness"], data["damping_ratio"],
            data["zoom"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    return bundle(licence="GPL-3.0", idle_speed=12.0)


def warn_bundle():
    quiet = events()
    quiet[0]["label"] = ""
    quiet[2]["key"] = ""
    return bundle(events=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SpringcamCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = springcam.springcam_report(
            springcam.springcam_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["springcam_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = springcam.springcam_report(
            springcam.springcam_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(
            codes(report),
            ["springcam-licence",
             "springcam-excessive-speedup"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["springcam_ready"])

    def test_pen_proof_warn_exact(self):
        report = springcam.springcam_report(
            springcam.springcam_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 2)
        self.assertEqual(
            codes(report),
            ["springcam-unlabelled-click",
             "springcam-keyless-key"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)

    def test_compile_retime_and_clusters(self):
        req = springcam.springcam_compile(
            "dawn-demo", events(), 14.0, stiffness=30.0)
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(st["output_duration_s"], 7.55)
        self.assertEqual(st["saved_s"], 6.45)
        self.assertEqual(st["frames"], 227)
        self.assertEqual(st["targets"], 3)
        self.assertEqual(st["clicks"], 4)
        self.assertEqual(st["idle_spans"], 3)
        self.assertEqual(req["targets"][0]["clicks"],
                         ["event-1", "event-2"])
        self.assertEqual(req["key_chips"][0]["key"],
                         "Cmd+K")
        again = springcam.springcam_compile(
            "dawn-demo", events(), 14.0, stiffness=30.0)
        self.assertEqual(req, again)

    def test_at_mapping_exact(self):
        hit = springcam.springcam_at(
            "dawn-demo", events(), 14.0, 4.0,
            stiffness=30.0)
        self.assertEqual(hit, {
            "time_s": 4.0, "frame": 120,
            "source_t_s": 6.85, "target": "target-2",
            "camera_centre": [420.02, 287.75],
            "scale": 1.8, "speed_px_s": 1509.414,
            "crop_rect": {"x": 0.0, "y": 0.0,
                          "w": 1066.667, "h": 600.0}})

    def test_at_refuses_outside(self):
        for bad_t in (-1.0, 7.55, 99.0, "x", True):
            with self.assertRaises(ValueError):
                springcam.springcam_at(
                    "dawn-demo", events(), 14.0, bad_t,
                    stiffness=30.0)

    def test_spring_measured(self):
        req = springcam.springcam_compile(
            "dawn-demo", events(), 14.0, stiffness=30.0)
        st = req["stats"]
        self.assertEqual(st["overshoot_ratio"], 0.0)
        self.assertEqual(st["settle_s"], 1.25)
        self.assertEqual(st["camera_travel_px"],
                         2049.951)
        self.assertEqual(st["peak_speed_px_s"],
                         2069.556)
        self.assertEqual(st["caption_coverage"],
                         0.933775)
        self.assertEqual(len(req["camera_path"]), 227)
        wobbly = springcam.springcam_compile(
            "dawn-demo", events(), 14.0, stiffness=30.0,
            damping_ratio=0.25)
        self.assertGreater(
            wobbly["stats"]["overshoot_ratio"], 0.05)
        self.assertTrue(wobbly["stats"]["underdamped"])

    def test_chapters_from_labelled_targets(self):
        chapters = springcam.springcam_chapters_text(
            "dawn-demo", events(), 14.0, stiffness=30.0)
        self.assertIn("START=3950", chapters)
        self.assertIn("title=export", chapters)

    def test_artifacts_hashes(self):
        png = springcam.springcam_png_bytes(
            "dawn-demo", events(), 14.0, stiffness=30.0)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (springcam.springcam_svg_text,
                 PEN_SVG_SHA),
                (springcam.springcam_chapters_text,
                 PEN_CHAPTERS_SHA),
                (springcam.springcam_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-demo", events(), 14.0,
                     stiffness=30.0)
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)

    def test_structural_refusals(self):
        bad_kind = events()
        bad_kind[0]["kind"] = "drag"
        for bad in (("", events(), 14.0),
                    ("t", [], 14.0),
                    ("t", events(), 0),
                    ("t", list(reversed(events())), 14.0),
                    ("t", bad_kind, 14.0),
                    ("t", [dict(events()[0], t_s=99.0)],
                     14.0),
                    ("t", events(), 14.0, 0),
                    ("t", events(), "14")):
            with self.assertRaises(ValueError):
                springcam.springcam_compile(*bad)
        for kwargs in ({"idle_speed": 0.5},
                       {"idle_threshold_s": -1.0},
                       {"stiffness": 0},
                       {"damping_ratio": 0},
                       {"zoom": 0.5}):
            with self.assertRaises(ValueError):
                springcam.springcam_compile(
                    "t", events(), 14.0, **kwargs)

    def test_overshoot_and_outside_block(self):
        result = springcam.springcam_check(
            springcam.springcam_plan(
                bundle(damping_ratio=0.15)))
        self.assertIn("springcam-overshoot",
                      codes(result, "error"))
        self.assertIn("springcam-underdamped",
                      codes(result, "warning"))
        outside = events()
        outside[0]["x"] = 5000
        result = springcam.springcam_check(
            springcam.springcam_plan(
                bundle(events=outside)))
        self.assertIn("springcam-event-outside",
                      codes(result, "error"))

    def test_no_clicks_and_caption_coverage(self):
        result = springcam.springcam_check(
            springcam.springcam_plan(
                bundle(events=[events()[2]])))
        self.assertIn("springcam-no-clicks",
                      codes(result, "error"))
        quiet = events()
        for event in quiet:
            event["caption"] = ""
        result = springcam.springcam_check(
            springcam.springcam_plan(
                bundle(events=quiet)))
        self.assertIn("springcam-caption-coverage",
                      codes(result, "error"))

    def test_spring_warnings(self):
        result = springcam.springcam_check(
            springcam.springcam_plan(
                bundle(zoom=3.5, stiffness=900.0)))
        self.assertIn("springcam-excessive-zoom",
                      codes(result, "warning"))
        self.assertIn("springcam-fast-camera",
                      codes(result, "warning"))
        result = springcam.springcam_check(
            springcam.springcam_plan(
                bundle(idle_speed=1.0)))
        self.assertIn("springcam-long-idle",
                      codes(result, "warning"))

    def test_no_keys_and_fast_caption_warn(self):
        bare = [e for e in events()
                if e["kind"] != "key"]
        result = springcam.springcam_check(
            springcam.springcam_plan(bundle(events=bare)))
        self.assertIn("springcam-no-keys",
                      codes(result, "warning"))
        fast = events()
        fast[1]["caption"] = " ".join(["word"] * 20)
        result = springcam.springcam_check(
            springcam.springcam_plan(bundle(events=fast)))
        self.assertIn("springcam-fast-caption",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = springcam.springcam_check(
            springcam.springcam_plan(
                bundle(board={}, licence="GPL-3.0")))
        self.assertEqual(codes(result, "error")[:2],
                         ["springcam-board-undeclared",
                          "springcam-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "springcam-output-failed"),
                ("running", "springcam-status-unknown")):
            result = springcam.springcam_check(
                springcam.springcam_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        result = springcam.springcam_check(
            springcam.springcam_plan(data))
        self.assertIn("springcam-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = springcam.springcam_check(
            springcam.springcam_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["springcam_ready"])

    def test_invalid_input_finding(self):
        result = springcam.springcam_check(
            springcam.springcam_plan(bundle(events=[])))
        self.assertIn("springcam-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "springcam-unlabelled-click",
            "reason": "chapter added in voiceover"}]
        result = springcam.springcam_check(
            springcam.springcam_plan(data))
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(result["waived"],
                         ["springcam-unlabelled-click"])
        data["accepted"] = [{
            "code": "springcam-unlabelled-click"}]
        result = springcam.springcam_check(
            springcam.springcam_plan(data))
        self.assertIn("springcam-accept-no-reason",
                      codes(result, "error"))
        data["accepted"] = [{
            "code": "springcam-nope", "reason": "x"}]
        result = springcam.springcam_check(
            springcam.springcam_plan(data))
        self.assertIn("springcam-accept-unknown-code",
                      codes(result, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = springcam.springcam_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = springcam.springcam_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            springcam.springcam_check(
                {"kind": "recordly"})

    def test_report_text_coverage(self):
        report = springcam.springcam_report(
            springcam.springcam_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn(
            "springcam_ready=True — SHIPS",
            report["text"])
        coverage = springcam.springcam_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][2],
                         "clustered")


class SpringcamRegistrationTests(unittest.TestCase):
    def test_registered(self):
        # Parent registers film.springcam (and one more
        # slice) in core; 222 total after integration.
        self.assertIn("film.springcam", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 254)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = springcam.HANDLERS["film.springcam"](
            payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["springcam_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = springcam.HANDLERS["film.springcam"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.springcam")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            springcam.HANDLERS["film.springcam"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/springcam_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 222)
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
            report_sha(demo["springcam_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["springcam_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["springcam_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["springcam_failure"]["errors"], 2)
        self.assertEqual(
            demo["springcam_failure"]["warnings"], 0)


if __name__ == "__main__":
    unittest.main()
