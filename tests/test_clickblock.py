"""اختبارات بوابة film.clickblock (كتل تكبير النقر).

أحداث وكتل إثبات القلم الحي نفسها (عرض فجر: نقرتا
بحث وكتلة تعليق يدوية ونقرة تصدير تندمج مع كتلة
مفتاح)؛ قاموس التقرير وهاشاته وSVG والفصول والبيان
معاد إنتاجها حرفيًا: الجيدة 859ac8c1… والسيئة
bce58240… (خطآن) والتحذيرية c7fa63d6… (بلا
عناوين). PNG الخام 59893f9e… وورقة القلم المنشورة
مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import clickblock, core

PEN_GOOD_SHA = ("859ac8c1adec49253f2555c323aa6c78b9df3"
                "b54a8d7cb4c626c025610edf044")
PEN_BAD_SHA = ("bce58240b4c1d5ec81e562f6fc0c080c1ef2d3"
               "13719191bff7165d58d8440d60")
PEN_WARN_SHA = ("c7fa63d6046bc31678ef75c3c4873d7fff6f2"
                "eb26533da45f0593c8f44dc8e45")
PEN_COMPILE_SHA = ("481f734d6dcdfc8d6698cea72a43a2e8b069"
                   "08104cadf5c6d29bdaf381466a56")
PEN_BAD_FACTS_SHA = ("2da2a4f7d45b4e9b3faadf36d15394188d"
                     "6d228be0ff14d32b8cf464ef9355fc")
PEN_WARN_FACTS_SHA = ("47a0f74af58a071f9d516c4f3c66e7ae4"
                      "d0f18ff8929e401f1506070f7d07d89")
PEN_SVG_SHA = ("b3f765d3c34d444e16d17f94f1cda0217b8faca"
               "77caafd4317925dbbd46a0023")
PEN_CHAPTERS_SHA = ("9caba0f8878a2141f209c9910913d6135fa"
                    "02151a7d04fc979efed6593ef6e37")
PEN_MANIFEST_SHA = ("9688dae37e8c3383dd7f0b9ceecabe5adfcc"
                    "6fe7fa5abb045dbae0073ace1bec")
PNG_SHA = ("59893f9ed124b5d3b100d04f873109d8e93de69f69"
           "7e15fc998c34a114533a1a")


def events():
    return [
        {"t": 1.6, "kind": "click", "x": 715, "y": 310,
         "label": "search"},
        {"t": 2.0, "kind": "click", "x": 705, "y": 305,
         "label": "search"},
        {"t": 5.6, "kind": "key", "x": 790, "y": 678,
         "label": "caption"},
        {"t": 10.2, "kind": "click", "x": 1410, "y": 810,
         "label": "export"}]


def blocks():
    return [
        {"start_s": 5.0, "end_s": 7.0,
         "centre": [785, 680], "scale": 2.2,
         "label": "caption", "gesture": "pinch"},
        {"start_s": 11.9, "end_s": 12.6,
         "centre": [1420, 815], "scale": 1.8,
         "label": "export", "gesture": "key"}]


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
            "licence": "contract-only",
            "title": "dawn-demo",
            "events": events(),
            "blocks": blocks(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "auto_zoom": 2.0, "lead_s": 0.4,
            "hold_s": 1.6, "ease_s": 0.5,
            "min_zoom": 1.2, "max_zoom": 2.5,
            "merge_gap_s": 0.25, "merge_dist": 320,
            "ripple_radius": 28, "halo_radius": 36,
            "auto": True,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = clickblock.clickblock_compile(
            data["title"], data["events"],
            data["blocks"], data["duration_s"],
            fps=data["fps"], width=data["width"],
            height=data["height"],
            auto_zoom=data["auto_zoom"],
            lead_s=data["lead_s"],
            hold_s=data["hold_s"],
            ease_s=data["ease_s"],
            min_zoom=data["min_zoom"],
            max_zoom=data["max_zoom"],
            merge_gap_s=data["merge_gap_s"],
            merge_dist=data["merge_dist"],
            ripple_radius=data["ripple_radius"],
            halo_radius=data["halo_radius"],
            auto=data["auto"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    evs = events() + [
        {"t": 13.5, "kind": "click", "x": 2400, "y": 300,
         "label": "offscreen"}]
    return bundle(licence="GPL-3.0", events=evs)


def warn_bundle():
    evs = events()
    for event in evs:
        event["label"] = ""
    blks = blocks()
    for block in blks:
        block["label"] = ""
    return bundle(events=evs, blocks=blks)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ClickblockCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = clickblock.clickblock_report(
            clickblock.clickblock_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["clickblock_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = clickblock.clickblock_report(
            clickblock.clickblock_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(
            codes(report),
            ["clickblock-licence",
             "clickblock-click-outside"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["clickblock_ready"])

    def test_pen_proof_warn_exact(self):
        report = clickblock.clickblock_report(
            clickblock.clickblock_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report),
                         ["clickblock-unlabelled"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)

    def test_compile_blocks_and_merge(self):
        req = clickblock.clickblock_compile(
            "dawn-demo", events(), blocks(), 14.0,
            captions=captions())
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(st["auto_blocks"], 3)
        self.assertEqual(st["manual_blocks"], 2)
        self.assertEqual(st["raw_blocks"], 5)
        self.assertEqual(st["blocks"], 3)
        self.assertEqual(st["merged"], 2)
        self.assertEqual(st["overlaps"], 1)
        self.assertEqual(st["adjacent"], 1)
        self.assertEqual(st["frames"], 420)
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(req["blocks"][0]["sources"],
                         ["auto", "auto"])
        self.assertEqual(req["blocks"][0]["clicks"],
                         [0, 1])
        self.assertEqual(req["blocks"][2]["sources"],
                         ["auto", "manual"])
        self.assertEqual(req["blocks"][2]["gestures"],
                         ["click", "key"])
        again = clickblock.clickblock_compile(
            "dawn-demo", events(), blocks(), 14.0,
            captions=captions())
        self.assertEqual(req, again)

    def test_ripple_screen_constant_halo_scaled(self):
        req = clickblock.clickblock_compile(
            "dawn-demo", events(), blocks(), 14.0,
            captions=captions())
        st = req["stats"]
        self.assertEqual(st["ripple_screen_min"], 28.0)
        self.assertEqual(st["ripple_screen_max"], 28.0)
        self.assertEqual(st["ripple_source_min"],
                         15.197974)
        self.assertEqual(st["ripple_source_max"],
                         21.158052)
        self.assertEqual(st["halo_screen_min"],
                         47.641437)
        self.assertEqual(st["halo_screen_max"],
                         66.324631)
        for ripple in req["ripples"]:
            self.assertEqual(
                ripple["ripple_screen_radius"], 28.0)
            self.assertAlmostEqual(
                ripple["ripple_source_radius"]
                * ripple["scale"], 28.0, places=4)
            self.assertAlmostEqual(
                ripple["halo_screen_radius"],
                36.0 * ripple["scale"], places=4)

    def test_at_block_exact(self):
        hit = clickblock.clickblock_at(
            "dawn-demo", events(), blocks(), 14.0, 5.6,
            captions=captions())
        self.assertEqual(hit, {
            "time_s": 5.6, "frame": 168,
            "scale": 1.783579,
            "centre": [845.713, 631.367],
            "crop": [307.469, 328.605, 1076.487, 605.524],
            "block": "block-2",
            "sources": ["manual"],
            "ripple_screen_radius": 28.0,
            "ripple_source_radius": 15.698768,
            "halo_screen_radius": 64.208859})

    def test_at_gap_and_refusal(self):
        gap = clickblock.clickblock_at(
            "dawn-demo", events(), blocks(), 14.0, 8.5,
            captions=captions())
        self.assertIsNone(gap["block"])
        self.assertEqual(gap["scale"], 1.001358)
        self.assertLess(gap["scale"], 1.01)
        for bad_t in (-1.0, 14.0, 99.0, "x", True):
            with self.assertRaises(ValueError):
                clickblock.clickblock_at(
                    "dawn-demo", events(), blocks(), 14.0,
                    bad_t, captions=captions())

    def test_camera_measured_and_crop_clamped(self):
        req = clickblock.clickblock_compile(
            "dawn-demo", events(), blocks(), 14.0,
            captions=captions())
        st = req["stats"]
        self.assertEqual(st["zoom_time_s"], 7.2)
        self.assertEqual(st["zoom_coverage"], 0.514286)
        self.assertEqual(st["max_scale"], 2.190078)
        self.assertEqual(st["contained_frames"], 216)
        self.assertEqual(st["block_frames"], 216)
        self.assertEqual(st["zoom_frames"], 296)
        self.assertEqual(st["camera_travel_px"],
                         2184.97)
        self.assertEqual(st["peak_speed_px_s"], 953.402)
        self.assertEqual(len(req["samples"]), 421)
        for sample in req["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)

    def test_artifacts_hashes(self):
        png = clickblock.clickblock_png_bytes(
            "dawn-demo", events(), blocks(), 14.0,
            captions=captions())
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (clickblock.clickblock_svg_text,
                 PEN_SVG_SHA),
                (clickblock.clickblock_chapters_text,
                 PEN_CHAPTERS_SHA),
                (clickblock.clickblock_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-demo", events(), blocks(), 14.0,
                     captions=captions())
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)
        chapters = clickblock.clickblock_chapters_text(
            "dawn-demo", events(), blocks(), 14.0,
            captions=captions())
        self.assertIn("block-1 1.200..3.600", chapters)
        self.assertIn("block-3 9.800..12.600", chapters)
        manifest = clickblock.clickblock_manifest_text(
            "dawn-demo", events(), blocks(), 14.0,
            captions=captions())
        self.assertIn("contained 100%", manifest)
        self.assertIn("ripple click 0", manifest)

    def test_structural_refusals(self):
        for bad in (("", events(), blocks(), 14.0),
                    ("t", events(), blocks(), 0),
                    ("t", [{"t": 1, "kind": "scroll",
                            "x": 1, "y": 1}],
                     blocks(), 14.0),
                    ("t", [{"t": 99, "kind": "click",
                            "x": 1, "y": 1}],
                     blocks(), 14.0),
                    ("t", events(),
                     [{"start_s": 5, "end_s": 4,
                       "centre": [1, 1]}], 14.0),
                    ("t", events(),
                     [{"start_s": 5, "end_s": 6,
                       "centre": [1, 1],
                       "source": "auto"}], 14.0),
                    ("t", events(),
                     [{"start_s": 5, "end_s": 6,
                       "centre": [1, 1],
                       "scale": 0.5}], 14.0),
                    ("t", events(), blocks(), "14")):
            with self.assertRaises(ValueError):
                clickblock.clickblock_compile(*bad)
        for kwargs in ({"min_zoom": 3.0, "max_zoom": 2.0},
                       {"auto_zoom": 0.5},
                       {"lead_s": -1.0},
                       {"hold_s": 0},
                       {"ease_s": 0},
                       {"ripple_radius": 0},
                       {"captions": [
                           {"start_s": 5, "end_s": 4,
                            "text": "x"}]}):
            with self.assertRaises(ValueError):
                clickblock.clickblock_compile(
                    "t", events(), blocks(), 14.0,
                    **kwargs)

    def test_auto_off_and_no_blocks(self):
        req = clickblock.clickblock_compile(
            "dawn-demo", events(), blocks(), 14.0,
            auto=False, captions=captions())
        self.assertEqual(req["stats"]["auto_blocks"], 0)
        self.assertEqual(req["stats"]["blocks"], 2)
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(auto=False)))
        self.assertIn("clickblock-no-auto",
                      codes(result, "warning"))
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(events=[], blocks=[])))
        self.assertIn("clickblock-no-blocks",
                      codes(result, "error"))

    def test_no_manual_warn(self):
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(bundle(blocks=[])))
        self.assertTrue(result["ok"])
        self.assertIn("clickblock-no-manual",
                      codes(result, "warning"))

    def test_block_outside_blocks(self):
        outside = [{"start_s": 5.0, "end_s": 7.0,
                    "centre": [2400, 680], "scale": 2.2,
                    "label": "off"}]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(blocks=outside)))
        self.assertIn("clickblock-block-outside",
                      codes(result, "error"))

    def test_overlap_unmerged_warns(self):
        far = [{"start_s": 1.0, "end_s": 4.0,
                "centre": [300, 300], "scale": 2.0,
                "label": "a"},
               {"start_s": 2.0, "end_s": 5.0,
                "centre": [1600, 800], "scale": 2.0,
                "label": "b"}]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(events=[], blocks=far)))
        self.assertIn("clickblock-overlap",
                      codes(result, "warning"))

    def test_excessive_and_out_of_order_warn(self):
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(max_zoom=1.5)))
        self.assertIn("clickblock-excessive-zoom",
                      codes(result, "warning"))
        shuffled = events()
        shuffled[0], shuffled[1] = \
            shuffled[1], shuffled[0]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(events=shuffled)))
        self.assertIn("clickblock-out-of-order",
                      codes(result, "warning"))

    def test_containment_and_caption_block(self):
        edge = [{"start_s": 1.0, "end_s": 3.0,
                 "centre": [1919, 540], "scale": 2.5,
                 "label": "edge"}]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(events=[], blocks=edge)))
        self.assertIn("clickblock-containment",
                      codes(result, "error"))
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(bundle(captions=[])))
        self.assertIn("clickblock-caption-coverage",
                      codes(result, "error"))

    def test_fast_camera_and_caption_warn(self):
        fast = [{"start_s": 0.5, "end_s": 1.5,
                 "centre": [200, 200], "scale": 2.5,
                 "label": "a"},
                {"start_s": 1.6, "end_s": 2.6,
                 "centre": [1700, 900], "scale": 2.5,
                 "label": "b"},
                {"start_s": 2.7, "end_s": 3.7,
                 "centre": [200, 200], "scale": 2.5,
                 "label": "a"}]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(events=[], blocks=fast,
                       ease_s=0.1)))
        self.assertIn("clickblock-fast-camera",
                      codes(result, "warning"))
        fast_cap = captions()
        fast_cap[0]["text"] = " ".join(["word"] * 30)
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(captions=fast_cap)))
        self.assertIn("clickblock-fast-caption",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(board={}, licence="MIT")))
        self.assertEqual(codes(result, "error")[:2],
                         ["clickblock-board-undeclared",
                          "clickblock-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "clickblock-output-failed"),
                ("running", "clickblock-status-unknown")):
            result = clickblock.clickblock_check(
                clickblock.clickblock_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["sha256"] = "0" * 64
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(data))
        self.assertEqual(result["errors"], 1)
        self.assertEqual(codes(result),
                         ["clickblock-rendered-mismatch"])
        data = bundle()
        del data["rendered"]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["clickblock_ready"])

    def test_invalid_input_finding(self):
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(
                bundle(events="nope")))
        self.assertIn("clickblock-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "clickblock-unlabelled",
            "reason": "chapter added in voiceover"}]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["waived"],
                         ["clickblock-unlabelled"])
        # errors_first shape: waiver errors precede
        # the remaining findings.
        data["accepted"] = [{
            "code": "clickblock-unlabelled"}]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(data))
        self.assertEqual(
            codes(result),
            ["clickblock-accept-no-reason",
             "clickblock-unlabelled"])
        self.assertEqual(
            result["findings"][0]["message"],
            "accepted finding without a reason")
        data["accepted"] = [{
            "code": "clickblock-nope", "reason": "x"}]
        result = clickblock.clickblock_check(
            clickblock.clickblock_plan(data))
        self.assertEqual(
            codes(result),
            ["clickblock-accept-unknown-code",
             "clickblock-unlabelled"])

    def test_check_rederives_and_rejects_foreign(self):
        plan = clickblock.clickblock_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = clickblock.clickblock_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            clickblock.clickblock_check(
                {"kind": "settlezoom"})

    def test_report_text_coverage(self):
        report = clickblock.clickblock_report(
            clickblock.clickblock_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("clickblock_ready=True — SHIPS",
                      report["text"])
        coverage = clickblock.clickblock_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][1],
                         "blocked")
        self.assertEqual(coverage["guarantees"][2],
                         "merged")
        self.assertEqual(coverage["guarantees"][3],
                         "sprung")


class ClickblockRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.clickblock", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 292)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = clickblock.HANDLERS["film.clickblock"](
            payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["clickblock_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = clickblock.HANDLERS["film.clickblock"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.clickblock")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            clickblock.HANDLERS["film.clickblock"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/clickblock_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 229)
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
            report_sha(demo["clickblock_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["clickblock_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["clickblock_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["clickblock_failure"]["errors"], 2)
        self.assertEqual(
            demo["clickblock_failure"]["warnings"], 0)


if __name__ == "__main__":
    unittest.main()
