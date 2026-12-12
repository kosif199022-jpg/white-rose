"""اختبارات بوابة film.lookspring (كاميرا المؤشر
الاستباقية النابضية، run 106).

أحداث وتعليقات إثبات القلم الحي نفسها (عرض فجر:
فتح وبناء وشحن)؛ قاموس التقرير وهاشاته وSVG
والفصول والبيان معاد إنتاجها حرفيًا: الجيدة
0df17dcd… والسيئة 63613efe… (خطآن) والتحذيرية
2d8d5cc4… (إجراءات بلا عناوين). PNG الخام
73e519f4… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, lookspring

PEN_GOOD_SHA = ("0df17dcde165ea453601e3f954dd78a02a"
                "67021c65f470d7d9e45358978d1bd8")
PEN_BAD_SHA = ("63613efe4ae99a900a63ec7a8ca2b0da1e"
               "20f931262ba212541c8e7f9ef27ea7")
PEN_WARN_SHA = ("2d8d5cc49615e568b7391835a78087f4e35"
                "a5890960674c61dc1d53f5a0a4543")
PEN_COMPILE_SHA = ("422015fba68861adb7bb01f7fbe8ce934"
                   "4d1c18f86d9ab2fd1b5245a3deeeabe")
PEN_BAD_FACTS_SHA = ("5b415fe2b2f5e52a6820da1f57f13b67"
                     "68884b781b3ec8accba9fa518a6a61fa")
PEN_WARN_FACTS_SHA = ("ef004bf6a3626def2e9f0b5c93bd98f5"
                      "b797a2c068d9bc9b4fe7a09b136edede")
PEN_SVG_SHA = ("674159ddb95db9b2117fa75e6ab4074e43a7"
               "e8a9d4150963d6c9049e06d077e4")
PEN_CHAPTERS_SHA = ("fa46a677181317f8eaf6c97af93f3a83b"
                    "5ded5caeb001d61cfee259411b267ce")
PEN_MANIFEST_SHA = ("10de14454017dc412e704e6b0a8ffc0a9"
                    "7cae55651b25199178f7b0f54f9a3de")
PNG_SHA = ("73e519f43a999269f242ad898b0af28945da87e"
           "8731188071e66e9b466d1cf92")

ROWS = [
    (0.0, 560, 360, "move", "start"),
    (1.5, 575, 368, "move", ""),
    (3.0, 560, 360, "click", "open"),
    (5.0, 960, 540, "move", ""),
    (6.5, 975, 548, "key", "cmd-k"),
    (8.0, 960, 540, "click", "build"),
    (10.5, 1360, 720, "move", ""),
    (12.0, 1345, 712, "move", ""),
    (14.0, 1360, 720, "click", "ship")]


def events():
    return [{"t_s": t, "x": x, "y": y, "kind": kind,
             "label": label}
            for t, x, y, kind, label in ROWS]


def captions():
    return [
        {"start_s": 0, "end_s": 4.7,
         "text": "open the dawn board"},
        {"start_s": 4.7, "end_s": 9.4,
         "text": "build the spring camera"},
        {"start_s": 9.4, "end_s": 14,
         "text": "ship the final frame"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT",
            "title": "dawn-demo",
            "events": events(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "zoom": 1.8, "max_zoom": 4.0,
            "lookahead_s": 0.35, "deadzone_px": 90.0,
            "stiffness": 28.0, "damping_ratio": 1.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = lookspring.lookspring_compile(
            data["title"], data["events"],
            data["duration_s"], fps=data["fps"],
            width=data["width"],
            height=data["height"], zoom=data["zoom"],
            max_zoom=data["max_zoom"],
            lookahead_s=data["lookahead_s"],
            deadzone_px=data["deadzone_px"],
            stiffness=data["stiffness"],
            damping_ratio=data["damping_ratio"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class LookspringCompileTests(unittest.TestCase):
    def compile(self, **kw):
        kw.setdefault("captions", captions())
        return lookspring.lookspring_compile(
            "dawn-demo", events(), 14.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["events"], st["clicks"], st["keys"],
             st["frames"]), (9, 3, 1, 420))
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["clamped_frames"], 0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["triggers"], 9)
        self.assertGreater(st["mean_lead_px"], 20.0)

    def test_segment_labels(self):
        labels = [s["label"]
                  for s in self.compile()["segments"]]
        self.assertEqual(
            labels, ["start", "open", "open", "cmd-k",
                     "build", "build", "", "ship"])

    def test_lookahead_reduces_error(self):
        none = lookspring.lookspring_compile(
            "x", events(), 14.0,
            lookahead_s=0.0)["stats"]
        ahead = lookspring.lookspring_compile(
            "x", events(), 14.0,
            lookahead_s=0.35)["stats"]
        self.assertEqual(none["mean_lead_px"], 0.0)
        self.assertGreater(ahead["mean_lead_px"], 20.0)
        self.assertLess(ahead["mean_cursor_error_px"],
                        none["mean_cursor_error_px"])

    def test_deadzone_suppresses_jitter(self):
        raw = lookspring.lookspring_compile(
            "x", events(), 14.0,
            deadzone_px=0.0)["stats"]
        held = lookspring.lookspring_compile(
            "x", events(), 14.0,
            deadzone_px=90.0)["stats"]
        self.assertGreater(held["deadzone_frames"],
                           raw["deadzone_frames"])
        self.assertLess(held["path_length_px"],
                        raw["path_length_px"])
        self.assertGreaterEqual(held["triggers"], 1)

    def test_spring_stiffness_shapes(self):
        soft = lookspring.lookspring_compile(
            "x", events(), 14.0,
            stiffness=6.0)["stats"]
        stiff = lookspring.lookspring_compile(
            "x", events(), 14.0,
            stiffness=60.0)["stats"]
        self.assertLess(stiff["mean_cursor_error_px"],
                        soft["mean_cursor_error_px"])

    def test_at_deadzone(self):
        at = lookspring.lookspring_at(
            "dawn-demo", events(), 14.0, 6.0,
            captions=captions())
        self.assertEqual(at["frame"], 180)
        self.assertTrue(at["in_deadzone"])
        self.assertEqual(at["zoom"], 1.8)
        self.assertEqual(at["centre"], [909.603, 517.322])

    def test_at_out_of_range(self):
        for bad_t in (-1.0, 14.0, 99.0):
            with self.assertRaises(ValueError):
                lookspring.lookspring_at(
                    "dawn-demo", events(), 14.0, bad_t)

    def test_crop_clamped(self):
        req = self.compile()
        for sample in req["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)

    def test_invalid_inputs(self):
        for args, kw in [
                (("", events(), 14.0), {}),
                (("t", events(), 0), {}),
                (("t", "nope", 14.0), {}),
                (("t", [{"t_s": 99, "x": 1, "y": 1}],
                  14.0), {}),
                (("t", [{"t_s": 1, "x": 1, "y": 1,
                         "kind": "scroll"}], 14.0),
                 {}),
                (("t", events(), 14.0),
                 {"stiffness": 0}),
                (("t", events(), 14.0),
                 {"lookahead_s": -1}),
                (("t", events(), 14.0),
                 {"zoom": 0.5})]:
            with self.assertRaises(ValueError):
                lookspring.lookspring_compile(
                    *args, **kw)

    def test_svg_chapters_manifest_png(self):
        svg = lookspring.lookspring_svg_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = lookspring.lookspring_chapters_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = lookspring.lookspring_manifest_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = lookspring.lookspring_png_bytes(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class LookspringGateTests(unittest.TestCase):
    def report(self, **over):
        return lookspring.lookspring_report(
            lookspring.lookspring_plan(bundle(**over)))

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["lookspring_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        rows = events()
        rows.insert(8, {"t_s": 13.0, "x": 2100,
                        "y": 540, "kind": "click",
                        "label": "off-frame"})
        report = self.report(licence="GPL-3.0",
                             events=rows)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)

    def test_warn_pen_sha(self):
        rows = [dict(e, label="") for e in events()]
        report = self.report(events=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)

    def test_board_and_status(self):
        report = self.report(board={}, status="weird")
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("lookspring-board-undeclared",
                      codes)
        self.assertIn("lookspring-status-unknown", codes)

    def test_failed_status(self):
        codes = {f["code"] for f in
                 self.report(status="failed")
                 ["findings"]}
        self.assertIn("lookspring-output-failed", codes)

    def test_no_events_and_captions(self):
        report = self.report(events=[], captions=[])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("lookspring-no-events", codes)
        self.assertIn("lookspring-caption-coverage",
                      codes)

    def test_outside_and_containment_block(self):
        rows = events()
        rows.insert(8, {"t_s": 13.0, "x": 2100,
                        "y": 540, "kind": "click",
                        "label": "off"})
        codes = {f["code"] for f in
                 self.report(events=rows)["findings"]}
        self.assertIn("lookspring-event-outside", codes)
        report = self.report(zoom=4.0, stiffness=2.0,
                             deadzone_px=600.0)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("lookspring-containment", codes)

    def test_warnings_zoom_deadzone_lookahead(self):
        codes = {f["code"] for f in self.report(
            zoom=3.2, deadzone_px=400.0,
            lookahead_s=1.5)["findings"]}
        self.assertIn("lookspring-excessive-zoom", codes)
        self.assertIn("lookspring-deadzone-large", codes)
        self.assertIn("lookspring-lookahead-large",
                      codes)

    def test_underdamped_warn(self):
        codes = {f["code"] for f in self.report(
            damping_ratio=0.4)["findings"]}
        self.assertIn("lookspring-underdamped", codes)

    def test_order_and_duplicate_warn(self):
        rows = events()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[-1]))
        req = lookspring.lookspring_compile(
            "dawn-demo", rows, 14.0,
            captions=captions())
        self.assertGreaterEqual(
            req["stats"]["out_of_order"], 1)
        self.assertGreaterEqual(
            req["stats"]["duplicate_times"], 1)
        codes = {f["code"] for f in
                 self.report(events=rows)["findings"]}
        self.assertIn("lookspring-out-of-order", codes)
        self.assertIn("lookspring-duplicate-time", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                sha256="0" * 64)
        report = lookspring.lookspring_report(
            lookspring.lookspring_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("lookspring-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(e, label="") for e in events()]
        report = self.report(
            events=rows,
            accepted=[{"code": "lookspring-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["lookspring-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(e, label="") for e in events()]
        report = self.report(
            events=rows,
            accepted=[{"code": "lookspring-unlabelled"}])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("lookspring-accept-no-reason",
                      codes)

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            lookspring.lookspring_check(
                {"kind": "camkey"})

    def test_coverage_seven(self):
        cov = lookspring.lookspring_coverage()
        self.assertEqual((cov["total"],
                          cov["enforced"]), (7, 7))
        self.assertEqual(cov["guarantees"][2],
                         "lookahead")

    def test_text(self):
        text = lookspring.lookspring_text(
            lookspring.lookspring_plan(bundle()))
        self.assertIn("SHIPS", text)


class LookspringRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 359)
        self.assertIn("film.lookspring", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "كاميرا مؤشر استباقية منطقة ميتة نابض "
            "lookspring lookahead deadzone spring cursor")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.lookspring", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = lookspring.HANDLERS["film.lookspring"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["lookspring_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = lookspring.HANDLERS["film.lookspring"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.lookspring")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            lookspring.HANDLERS["film.lookspring"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/lookspring_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 233)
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
            report_sha(demo["lookspring_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["lookspring_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["lookspring_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["lookspring_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
