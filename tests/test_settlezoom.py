"""اختبارات بوابة film.settlezoom (تكبير الاستقرار).

أحداث إثبات القلم الحي نفسها (عرض فجر: استقرار بحث
ودفعة كتابة تعليق واستقرار تصدير)؛ قاموس التقرير
وهاشاته وSVG والفصول والبيان معاد إنتاجها حرفيًا:
الجيدة 748a9af8… والسيئة ec91f01e… (خطآن)
والتحذيرية 50f76803… (بلا عناوين). PNG الخام
01bfbd8b… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, settlezoom

PEN_GOOD_SHA = ("748a9af8b8ec7856ecb09bbdd8f0b948b34de"
                "ac21ee6faa53198354bfc5e4dd0")
PEN_BAD_SHA = ("ec91f01e092f8608cad1f67593eea5ce1dd460"
               "57fc6a09f3073fd407ab84128e")
PEN_WARN_SHA = ("50f76803405b6fba9e741671381b3c580a5dc9"
                "c30cfa6c4ca519385c4e8d70f7")
PEN_COMPILE_SHA = ("792828fcbcd6f8e2887390866c0b8ae156d"
                   "65dded565e7587f663b2f822ce3cf")
PEN_BAD_FACTS_SHA = ("affe1d66060fc171be12ea4a418e282d5e"
                     "58225d8ef01444c795b59f62041e2f")
PEN_WARN_FACTS_SHA = ("87f0c4e82ce873434a94647f7aaa2708c3"
                      "d75c6d889be9f18837a6d881ab7805")
PEN_SVG_SHA = ("2cf649816b2a7b105260f50e1d71f27a370dc39"
               "596901b79dd341b4a76bf26c8")
PEN_CHAPTERS_SHA = ("2e0691a4759f0027228655a95fc4260d3e80"
                    "6f73dcb79aca6a3d827b35d25053")
PEN_MANIFEST_SHA = ("cf8eba3689f9afa856589d0a1ab79906fbaf"
                    "7b2d2a8ca657f246955bdd98a023")
PNG_SHA = ("01bfbd8b8c9acc0673500739aabdefcba342572ee7"
           "6828e838c93867e027a294")


def events():
    return [
        {"t": 1.0, "kind": "move", "x": 700, "y": 300,
         "label": "search"},
        {"t": 1.4, "kind": "move", "x": 720, "y": 315,
         "label": "search"},
        {"t": 1.6, "kind": "click", "x": 715, "y": 310,
         "label": "search"},
        {"t": 1.8, "kind": "move", "x": 690, "y": 290,
         "label": "search"},
        {"t": 2.0, "kind": "click", "x": 705, "y": 305,
         "label": "search"},
        {"t": 2.2, "kind": "move", "x": 710, "y": 320,
         "label": "search"},
        {"t": 3.5, "kind": "move", "x": 1000, "y": 500,
         "label": "travel"},
        {"t": 5.0, "kind": "key", "x": 760, "y": 680,
         "label": "caption"},
        {"t": 5.3, "kind": "key", "x": 775, "y": 682,
         "label": "caption"},
        {"t": 5.6, "kind": "key", "x": 790, "y": 678,
         "label": "caption"},
        {"t": 5.9, "kind": "key", "x": 805, "y": 681,
         "label": "caption"},
        {"t": 6.2, "kind": "key", "x": 815, "y": 679,
         "label": "caption"},
        {"t": 8.0, "kind": "move", "x": 1100, "y": 650,
         "label": "travel"},
        {"t": 9.5, "kind": "move", "x": 1400, "y": 800,
         "label": "export"},
        {"t": 9.9, "kind": "move", "x": 1420, "y": 815,
         "label": "export"},
        {"t": 10.2, "kind": "click", "x": 1410, "y": 810,
         "label": "export"},
        {"t": 10.6, "kind": "move", "x": 1390, "y": 790,
         "label": "export"},
        {"t": 11.0, "kind": "move", "x": 1415, "y": 820,
         "label": "export"},
        {"t": 12.5, "kind": "move", "x": 960, "y": 540,
         "label": "travel"}]


def captions():
    return [
        {"start_s": 0, "end_s": 4.5,
         "text": "open the dawn panel"},
        {"start_s": 4.5, "end_s": 9,
         "text": "type the caption text"},
        {"start_s": 9, "end_s": 14,
         "text": "publish the reel now"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT",
            "title": "dawn-demo",
            "events": events(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "settle_s": 0.8, "settle_radius": 60,
            "hold_s": 1.2, "ease_s": 0.6,
            "min_zoom": 1.2, "max_zoom": 2.5,
            "merge_gap_s": 1.0, "merge_dist": 320,
            "typing_gap_s": 1.0, "click_gap_s": 1.5,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = settlezoom.settlezoom_compile(
            data["title"], data["events"],
            data["duration_s"], fps=data["fps"],
            width=data["width"],
            height=data["height"],
            settle_s=data["settle_s"],
            settle_radius=data["settle_radius"],
            hold_s=data["hold_s"],
            ease_s=data["ease_s"],
            min_zoom=data["min_zoom"],
            max_zoom=data["max_zoom"],
            merge_gap_s=data["merge_gap_s"],
            merge_dist=data["merge_dist"],
            typing_gap_s=data["typing_gap_s"],
            click_gap_s=data["click_gap_s"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    evs = events() + [
        {"t": 13.5, "kind": "move", "x": 2400, "y": 300,
         "label": "offscreen"}]
    return bundle(licence="GPL-3.0", events=evs)


def warn_bundle():
    evs = events()
    for event in evs:
        event["label"] = ""
    return bundle(events=evs)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SettlezoomCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = settlezoom.settlezoom_report(
            settlezoom.settlezoom_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["settlezoom_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = settlezoom.settlezoom_report(
            settlezoom.settlezoom_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(
            codes(report),
            ["settlezoom-licence",
             "settlezoom-cursor-outside"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["settlezoom_ready"])

    def test_pen_proof_warn_exact(self):
        report = settlezoom.settlezoom_report(
            settlezoom.settlezoom_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report),
                         ["settlezoom-unlabelled"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)

    def test_compile_settlements_and_merge(self):
        req = settlezoom.settlezoom_compile(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(st["settlements"], 3)
        self.assertEqual(st["typing_bursts"], 1)
        self.assertEqual(st["click_clusters"], 1)
        self.assertEqual(st["raw_keyframes"], 5)
        self.assertEqual(st["keyframes"], 3)
        self.assertEqual(st["merged"], 2)
        self.assertEqual(st["frames"], 420)
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(req["keyframes"][0]["kinds"],
                         ["settlement", "clicks"])
        self.assertEqual(req["keyframes"][1]["kinds"],
                         ["settlement", "typing"])
        self.assertEqual(req["keyframes"][0]["hold_s"],
                         2.4)
        again = settlezoom.settlezoom_compile(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(req, again)

    def test_at_keyframe_exact(self):
        hit = settlezoom.settlezoom_at(
            "dawn-demo", events(), 14.0, 5.6,
            captions=captions())
        self.assertEqual(hit, {
            "time_s": 5.6, "frame": 168,
            "scale": 2.264789,
            "centre": [800.704, 670.167],
            "crop": [376.824, 431.734, 847.761, 476.866],
            "keyframe": "key-2",
            "kinds": ["settlement", "typing"]})

    def test_at_gap_and_refusal(self):
        gap = settlezoom.settlezoom_at(
            "dawn-demo", events(), 14.0, 7.8,
            captions=captions())
        self.assertIsNone(gap["keyframe"])
        self.assertEqual(gap["scale"], 1.171329)
        self.assertLess(gap["scale"], 1.3)
        for bad_t in (-1.0, 14.0, 99.0, "x", True):
            with self.assertRaises(ValueError):
                settlezoom.settlezoom_at(
                    "dawn-demo", events(), 14.0, bad_t,
                    captions=captions())

    def test_camera_measured_and_crop_clamped(self):
        req = settlezoom.settlezoom_compile(
            "dawn-demo", events(), 14.0,
            captions=captions())
        st = req["stats"]
        self.assertEqual(st["zoom_time_s"], 9.3)
        self.assertEqual(st["zoom_coverage"], 0.664286)
        self.assertEqual(st["max_scale"], 2.412671)
        self.assertEqual(st["contained_frames"], 120)
        self.assertEqual(st["settlement_frames"], 120)
        self.assertEqual(st["zoom_frames"], 386)
        self.assertEqual(st["camera_travel_px"],
                         2159.01)
        self.assertEqual(st["peak_speed_px_s"], 800.43)
        self.assertEqual(st["idle_gaps"], 2)
        self.assertEqual(st["longest_gap_s"], 1.5)
        self.assertEqual(len(req["samples"]), 421)
        for sample in req["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)

    def test_artifacts_hashes(self):
        png = settlezoom.settlezoom_png_bytes(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (settlezoom.settlezoom_svg_text,
                 PEN_SVG_SHA),
                (settlezoom.settlezoom_chapters_text,
                 PEN_CHAPTERS_SHA),
                (settlezoom.settlezoom_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-demo", events(), 14.0,
                     captions=captions())
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)
        chapters = settlezoom.settlezoom_chapters_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertIn("key-1 1.000..2.200", chapters)
        self.assertIn("key-3 9.500..11.000", chapters)
        manifest = settlezoom.settlezoom_manifest_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertIn("contained 100%", manifest)
        self.assertIn("settlement settle-1", manifest)

    def test_structural_refusals(self):
        for bad in (("", events(), 14.0),
                    ("t", events(), 0),
                    ("t", [{"t": 1, "kind": "scroll",
                            "x": 1, "y": 1}], 14.0),
                    ("t", [{"t": 99, "kind": "move",
                            "x": 1, "y": 1}], 14.0),
                    ("t", [{"t": 1, "kind": "move",
                            "x": float("nan"),
                            "y": 1}], 14.0),
                    ("t", events(), "14")):
            with self.assertRaises(ValueError):
                settlezoom.settlezoom_compile(*bad)
        for kwargs in ({"min_zoom": 3.0, "max_zoom": 2.0},
                       {"settle_s": 0},
                       {"settle_radius": -1.0},
                       {"hold_s": -1.0},
                       {"ease_s": 0},
                       {"typing_gap_s": 0},
                       {"captions": [
                           {"start_s": 5, "end_s": 4,
                            "text": "x"}]}):
            with self.assertRaises(ValueError):
                settlezoom.settlezoom_compile(
                    "t", events(), 14.0, **kwargs)

    def test_short_stay_is_no_settlement(self):
        evs = [
            {"t": 1.0, "kind": "move", "x": 700, "y": 300,
             "label": "brief"},
            {"t": 1.3, "kind": "move", "x": 710, "y": 305,
             "label": "brief"},
            {"t": 2.0, "kind": "move", "x": 1200,
             "y": 700, "label": "travel"}]
        req = settlezoom.settlezoom_compile(
            "dawn-demo", evs, 14.0, captions=captions())
        self.assertEqual(req["stats"]["settlements"], 0)
        self.assertEqual(req["stats"]["keyframes"], 0)
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(
                bundle(events=evs)))
        self.assertIn("settlezoom-no-settlements",
                      codes(result, "error"))

    def test_no_clicks_no_typing_warn(self):
        evs = [e for e in events()
               if e["kind"] == "move"]
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(bundle(events=evs)))
        self.assertTrue(result["ok"])
        self.assertIn("settlezoom-no-clicks",
                      codes(result, "warning"))
        self.assertIn("settlezoom-no-typing",
                      codes(result, "warning"))

    def test_excessive_and_out_of_order_warn(self):
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(
                bundle(max_zoom=1.5)))
        self.assertIn("settlezoom-excessive-zoom",
                      codes(result, "warning"))
        shuffled = events()
        shuffled[0], shuffled[1] = \
            shuffled[1], shuffled[0]
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(
                bundle(events=shuffled)))
        self.assertIn("settlezoom-out-of-order",
                      codes(result, "warning"))

    def test_containment_and_caption_block(self):
        edge = [
            {"t": 1.0, "kind": "move", "x": 1919,
             "y": 540, "label": "edge"},
            {"t": 1.3, "kind": "move", "x": 1865,
             "y": 540, "label": "edge"},
            {"t": 1.6, "kind": "move", "x": 1919,
             "y": 540, "label": "edge"},
            {"t": 1.9, "kind": "move", "x": 1865,
             "y": 540, "label": "edge"},
            {"t": 2.2, "kind": "move", "x": 1919,
             "y": 540, "label": "edge"}]
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(
                bundle(events=edge)))
        self.assertIn("settlezoom-containment",
                      codes(result, "error"))
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(bundle(captions=[])))
        self.assertIn("settlezoom-caption-coverage",
                      codes(result, "error"))

    def test_fast_camera_and_caption_warn(self):
        evs = ([{"t": 0.5 + i * 0.25, "kind": "move",
                 "x": 200, "y": 200, "label": "a"}
                for i in range(5)]
               + [{"t": 2.0 + i * 0.25, "kind": "move",
                   "x": 1700, "y": 900, "label": "b"}
                  for i in range(5)])
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(
                bundle(events=evs, ease_s=0.1,
                       hold_s=0.0)))
        self.assertIn("settlezoom-fast-camera",
                      codes(result, "warning"))
        fast = captions()
        fast[0]["text"] = " ".join(["word"] * 30)
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(bundle(captions=fast)))
        self.assertIn("settlezoom-fast-caption",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(
                bundle(board={}, licence="GPL-3.0")))
        self.assertEqual(codes(result, "error")[:2],
                         ["settlezoom-board-undeclared",
                          "settlezoom-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "settlezoom-output-failed"),
                ("running", "settlezoom-status-unknown")):
            result = settlezoom.settlezoom_check(
                settlezoom.settlezoom_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["sha256"] = "0" * 64
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(data))
        self.assertEqual(result["errors"], 1)
        self.assertEqual(codes(result),
                         ["settlezoom-rendered-mismatch"])
        data = bundle()
        del data["rendered"]
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["settlezoom_ready"])

    def test_invalid_input_finding(self):
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(
                bundle(events="nope")))
        self.assertIn("settlezoom-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "settlezoom-unlabelled",
            "reason": "chapter added in voiceover"}]
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["waived"],
                         ["settlezoom-unlabelled"])
        # errors_first shape: waiver errors precede
        # the remaining findings.
        data["accepted"] = [{
            "code": "settlezoom-unlabelled"}]
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(data))
        self.assertEqual(
            codes(result),
            ["settlezoom-accept-no-reason",
             "settlezoom-unlabelled"])
        self.assertEqual(
            result["findings"][0]["message"],
            "accepted finding without a reason")
        data["accepted"] = [{
            "code": "settlezoom-nope", "reason": "x"}]
        result = settlezoom.settlezoom_check(
            settlezoom.settlezoom_plan(data))
        self.assertEqual(
            codes(result),
            ["settlezoom-accept-unknown-code",
             "settlezoom-unlabelled"])

    def test_check_rederives_and_rejects_foreign(self):
        plan = settlezoom.settlezoom_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = settlezoom.settlezoom_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            settlezoom.settlezoom_check(
                {"kind": "elemzoom"})

    def test_report_text_coverage(self):
        report = settlezoom.settlezoom_report(
            settlezoom.settlezoom_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("settlezoom_ready=True — SHIPS",
                      report["text"])
        coverage = settlezoom.settlezoom_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][1],
                         "detected")
        self.assertEqual(coverage["guarantees"][2],
                         "keyframed")


class SettlezoomRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.settlezoom", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 342)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = settlezoom.HANDLERS["film.settlezoom"](
            payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["settlezoom_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = settlezoom.HANDLERS["film.settlezoom"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.settlezoom")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            settlezoom.HANDLERS["film.settlezoom"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/settlezoom_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 225)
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
            report_sha(demo["settlezoom_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["settlezoom_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["settlezoom_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["settlezoom_failure"]["errors"], 2)
        self.assertEqual(
            demo["settlezoom_failure"]["warnings"], 0)


if __name__ == "__main__":
    unittest.main()
