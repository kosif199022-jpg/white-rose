"""اختبارات بوابة film.textzoom (التكبير العالي
للنص الصغير، run 116).

كتل وتعليقات إثبات القلم الحي نفسها (عرض فجر:
أربع كتل نص صغير 8–14px على 16 ثانية)؛ قاموس
التقرير وهاشاته وSVG والفصول والبيان معاد
إنتاجها حرفيًا: حقائق الجيدة 6d97c0c9…
والسيئة 830f9d20… (خطآ ترخيص وخارج) والتحذيرية
608419a5… (كتل بلا عناوين). PNG الخام
735f554f… وورقة القلم المنشورة مركّبة (ورقة
+ ضمانات). اختبار ربط core يضيفه الأب بعد
التوصيل.
"""
import hashlib
import json
import unittest

from white_rose import core, textzoom

PEN_GOOD_SHA = ("76a8bd4ce7857f1a01e6ac94d3650f7c"
                "7739e3ab11fa04d9aa98af897b21bfec")
PEN_BAD_SHA = ("74ebf6f0a24aca4728665312aa5afb32c"
               "e81da966b3d8005022dcd565dedd2b4")
PEN_WARN_SHA = ("8f33d9de36acd16aa9c5f7efefd4431a1"
                "eee2a2539232ae0529b009ad3f8c8f8")
PEN_COMPILE_SHA = ("6d97c0c96addfaab0cd8fc1ac3822ac"
                   "1285949259fad85a6b8d9796cf7e7269f")
PEN_BAD_FACTS_SHA = ("830f9d20a5dab673da39e5f68a4b39"
                     "b9a75bdb86d5cac6d73928d5723dbba2cc")
PEN_WARN_FACTS_SHA = ("608419a5b940d3935e163977ef777"
                      "87e23a070c87d408a86e0a78483b6a9010d")
PEN_SVG_SHA = ("c41998513bfaa5975ab100363b959f304"
               "c2f9cce3f8e6e521ff08e6db5b9dded")
PEN_CHAPTERS_SHA = ("0dbb058c88a95c773e6503594b7909"
                    "4c006ef3f1c6c1a2c1d1197c051227ae30")
PEN_MANIFEST_SHA = ("67606175025a00c449b216107d9c17"
                    "0e02dfabda0e98d19dc879a93e58bcaac3")
PNG_SHA = ("735f554fffeb376a6ae6d0fcd5eb8024babb"
           "03d7672d03a24c1fc51e9a1b2882")


def blocks():
    return [
        {"id": "t1", "start_s": 0, "end_s": 4,
         "label": "small print heading", "x": 200,
         "y": 150, "w": 420, "h": 90, "font_px": 8},
        {"id": "t2", "start_s": 4, "end_s": 8,
         "label": "menu item price", "x": 900,
         "y": 300, "w": 380, "h": 80, "font_px": 10},
        {"id": "t3", "start_s": 8, "end_s": 12,
         "label": "footnote line here", "x": 300,
         "y": 700, "w": 460, "h": 80, "font_px": 12},
        {"id": "t4", "start_s": 12, "end_s": 16,
         "label": "button label text", "x": 1100,
         "y": 700, "w": 400, "h": 90, "font_px": 14}]


def captions():
    return [{"start_s": i * 4, "end_s": i * 4 + 4,
             "text": "read the small text"}
            for i in range(4)]


KWARGS = ("fps", "captions")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "blocks": blocks(),
            "duration_s": 16.0, "fps": 10,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            textzoom.textzoom_compile(
                data["title"], data["blocks"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_blocks():
    rows = blocks()
    rows[3] = dict(rows[3], end_s=17)
    return rows


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TextzoomCompileTests(unittest.TestCase):
    def compile(self, rows=None, **kw):
        kw.setdefault("fps", 10)
        kw.setdefault("captions", captions())
        return textzoom.textzoom_compile(
            "dawn-demo",
            blocks() if rows is None else rows,
            16.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["blocks"], st["frames"],
             st["active_frames"], st["idle_frames"]),
            (4, 160, 160, 0))
        self.assertEqual(st["required_zoom_max"], 3.5)
        self.assertEqual(st["applied_zoom_max"], 3.5)
        self.assertEqual(
            st["effective_before_min_px"], 8.0)
        self.assertEqual(
            st["effective_before_mean_px"], 11.0)
        self.assertEqual(
            st["effective_after_min_px"], 28.0)
        self.assertEqual(
            st["effective_after_mean_px"], 28.0)
        self.assertEqual(st["unreadable"], [])
        self.assertEqual(st["capped"], [])
        self.assertEqual(st["fit_limited"], [])
        self.assertEqual(st["reading_order"],
                         ["t1", "t2", "t3", "t4"])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["idle_gap_s"], 0.0)
        self.assertEqual(
            st["below_threshold_frames"], 73)

    def test_block_measures(self):
        req = self.compile()
        self.assertEqual(
            [(b["id"], b["required_zoom"],
              b["applied_zoom"], b["effective_px"],
              b["readable"], b["centre"])
             for b in req["blocks"]],
            [("t1", 3.5, 3.5, 28.0, True, [410.0, 195.0]),
             ("t2", 2.8, 2.8, 28.0, True, [1090.0, 340.0]),
             ("t3", 2.333333, 2.333333, 28.0, True,
              [530.0, 740.0]),
             ("t4", 2.0, 2.0, 28.0, True,
              [1300.0, 745.0])])

    def test_at_hold(self):
        hit = textzoom.textzoom_at(
            "dawn-demo", blocks(), 16.0, 2.0, fps=10)
        self.assertEqual(
            (hit["block"], hit["zoom"],
             hit["effective_px"], hit["readable"],
             hit["idle"]),
            ("t1", 3.5, 28.0, True, False))
        self.assertEqual(hit["centre"], [410.0, 195.0])
        # crop aspect-locked to the 16:9 frame, in frame
        self.assertAlmostEqual(
            hit["crop"][2] / hit["crop"][3], 16 / 9,
            places=6)
        self.assertGreaterEqual(hit["crop"][0], 0)
        self.assertGreaterEqual(hit["crop"][1], 0)

    def test_at_ease(self):
        ease = textzoom.textzoom_at(
            "dawn-demo", blocks(), 16.0, 0.3, fps=10)
        self.assertEqual(
            (ease["block"], ease["zoom"],
             ease["effective_px"], ease["readable"]),
            ("t1", 2.25, 18.0, False))

    def test_at_idle_and_out_of_range(self):
        hit = textzoom.textzoom_at(
            "t", blocks()[:1], 8.0, 6.0, fps=10)
        self.assertTrue(hit["idle"])
        self.assertIsNone(hit["block"])
        self.assertEqual(hit["zoom"], 1.0)
        self.assertIsNone(hit["effective_px"])
        for bad_t in (-1.0, 16.0, 99.0):
            with self.assertRaises(ValueError):
                textzoom.textzoom_at(
                    "t", blocks(), 16.0, bad_t, fps=10)

    def test_cap_blocks_unreadable(self):
        rows = blocks()
        rows[0] = dict(rows[0], font_px=5)
        req = self.compile(rows)
        self.assertEqual(
            req["blocks"][0]["required_zoom"], 5.6)
        self.assertEqual(
            req["blocks"][0]["applied_zoom"], 4.0)
        self.assertEqual(req["stats"]["capped"], ["t1"])
        self.assertEqual(
            req["stats"]["unreadable"], ["t1"])
        self.assertEqual(
            req["blocks"][0]["effective_px"], 20.0)

    def test_fit_limited_wide_block(self):
        rows = [{"id": "w1", "start_s": 0, "end_s": 4,
                 "label": "very wide small text",
                 "x": 100, "y": 100, "w": 1500,
                 "h": 80, "font_px": 10}]
        req = textzoom.textzoom_compile(
            "x", rows, 4.0, fps=10)
        blk = req["blocks"][0]
        self.assertEqual(blk["required_zoom"], 2.8)
        self.assertLess(blk["fit_zoom"], 2.8)
        self.assertEqual(blk["applied_zoom"],
                         blk["fit_zoom"])
        self.assertEqual(
            req["stats"]["fit_limited"], ["w1"])
        self.assertEqual(
            req["stats"]["unreadable"], ["w1"])

    def test_reading_order_and_dwell(self):
        rows = blocks()
        rows[0], rows[1] = rows[1], rows[0]
        rows[2] = dict(
            rows[2], end_s=8.5,
            label="one two three four five six")
        st = self.compile(rows)["stats"]
        self.assertEqual(st["reading_order"],
                         ["t1", "t2", "t3", "t4"])
        self.assertEqual(st["order_mismatch"], 2)
        self.assertEqual(st["short_dwell"], ["t3"])

    def test_idle_and_empty_stats(self):
        req = textzoom.textzoom_compile(
            "x", blocks()[:1], 8.0, fps=10)
        self.assertEqual(req["stats"]["idle_gap_s"], 4.0)
        req = self.compile([], captions=[])
        st = req["stats"]
        self.assertTrue(st["no_blocks"])
        self.assertEqual(st["idle_frames"], 160)
        self.assertEqual(st["idle_gap_s"], 16.0)
        self.assertEqual(st["caption_coverage"], 0.0)
        self.assertEqual(st["reading_order"], [])

    def test_already_readable_and_high_zoom(self):
        rows = [dict(blocks()[0], font_px=30)]
        st = self.compile(rows)["stats"]
        self.assertEqual(st["already_readable"], ["t1"])
        rows = [dict(blocks()[0], font_px=7.5)]
        req = self.compile(rows)
        self.assertEqual(
            req["blocks"][0]["applied_zoom"], 3.733333)
        self.assertEqual(req["stats"]["high_zoom"],
                         ["t1"])

    def test_duplicate_order_overlap_stats(self):
        rows = blocks()
        rows[1] = dict(rows[1], id="t1")
        rows[2], rows[3] = rows[3], rows[2]
        rows.append(dict(rows[0], id="extra"))
        st = self.compile(rows)["stats"]
        self.assertEqual(st["duplicate_ids"], ["t1"])
        self.assertGreaterEqual(st["out_of_order"], 1)
        self.assertGreaterEqual(
            st["duplicate_starts"], 1)
        self.assertIn("extra", st["overlaps"])

    def test_invalid_inputs(self):
        for args, kw in [
                (("", blocks(), 16.0), {}),
                (("t", blocks(), 0), {}),
                (("t", "nope", 16.0), {}),
                (("t", [{"start_s": 0, "end_s": 1}],
                  16.0), {}),
                (("t", [dict(blocks()[0], end_s=0)],
                  16.0), {}),
                (("t", [dict(blocks()[0], font_px=0)],
                  16.0), {}),
                (("t", [dict(blocks()[0], w=0)], 16.0),
                 {}),
                (("t", [dict(blocks()[0], h=-1)], 16.0),
                 {}),
                (("t", blocks(), 16.0),
                 {"captions": [{"start_s": 0,
                                "end_s": 99}]}),
                (("t", blocks(), 16.0), {"max_zoom": 0.5}),
                (("t", blocks(), 16.0),
                 {"target_px": 0}),
                (("t", blocks(), 16.0), {"ease_s": -1}),
                (("t", blocks(), 16.0), {"pad_px": -1})]:
            with self.assertRaises(ValueError):
                textzoom.textzoom_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"fps": 10, "captions": captions()}
        svg = textzoom.textzoom_svg_text(
            "dawn-demo", blocks(), 16.0, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        self.assertIn("t1 8px x3.50", svg)
        chapters = textzoom.textzoom_chapters_text(
            "dawn-demo", blocks(), 16.0, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertEqual(chapters.count("\n"), 4)
        manifest = textzoom.textzoom_manifest_text(
            "dawn-demo", blocks(), 16.0, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertIn("zoom max 3.50x", manifest)
        png = textzoom.textzoom_png_bytes(
            "dawn-demo", blocks(), 16.0, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class TextzoomGateTests(unittest.TestCase):
    def report(self, **over):
        return textzoom.textzoom_report(
            textzoom.textzoom_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["textzoom_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertIn("SHIPS", report["text"])

    def test_bad_pen_sha(self):
        report = self.report(licence="GPL-3.0",
                             blocks=bad_blocks())
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("textzoom-licence", codes)
        self.assertIn("textzoom-block-outside", codes)

    def test_warn_pen_sha(self):
        rows = [dict(b, label="") for b in blocks()]
        report = self.report(blocks=rows)
        self.assertTrue(report["textzoom_ready"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(report["findings"][0]["code"],
                         "textzoom-unlabelled")

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("textzoom-board-undeclared",
                      codes)
        self.assertIn("textzoom-status-unknown", codes)
        self.assertIn("textzoom-output-failed",
                      self.codes(status="failed"))

    def test_no_blocks_and_duplicate(self):
        self.assertIn("textzoom-no-blocks",
                      self.codes(blocks=[]))
        rows = blocks()
        rows[1] = dict(rows[1], id="t1")
        self.assertIn("textzoom-duplicate-id",
                      self.codes(blocks=rows))

    def test_unreadable_and_caption_errors(self):
        rows = blocks()
        rows[0] = dict(rows[0], font_px=5)
        self.assertIn("textzoom-unreadable",
                      self.codes(blocks=rows))
        self.assertIn("textzoom-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "textzoom-invalid-input",
            self.codes(blocks=[{"start_s": 0}]))

    def test_warnings_fit_high_already(self):
        wide = [{"id": "w1", "start_s": 0, "end_s": 16,
                 "label": "very wide small text",
                 "x": 100, "y": 100, "w": 1500,
                 "h": 80, "font_px": 10}]
        self.assertIn("textzoom-fit-limited",
                      self.codes(blocks=wide))
        rows = [dict(blocks()[0], end_s=16,
                     font_px=7.5)]
        self.assertIn("textzoom-high-zoom",
                      self.codes(blocks=rows))
        rows = [dict(blocks()[0], end_s=16,
                     font_px=30)]
        self.assertIn("textzoom-already-readable",
                      self.codes(blocks=rows))

    def test_warnings_dwell_order_frame_clamp(self):
        rows = blocks()
        rows[0], rows[1] = rows[1], rows[0]
        rows[2] = dict(
            rows[2], end_s=8.5,
            label="one two three four five six")
        codes = self.codes(blocks=rows)
        self.assertIn("textzoom-reading-order", codes)
        self.assertIn("textzoom-short-dwell", codes)
        edge = [dict(blocks()[0], end_s=16, x=-50)]
        codes = self.codes(blocks=edge)
        self.assertIn("textzoom-outside-frame", codes)
        corner = [dict(blocks()[0], end_s=16, x=0, y=0)]
        self.assertIn("textzoom-centre-clamped",
                      self.codes(blocks=corner))

    def test_warnings_caption_idle_overlap_order(self):
        caps = captions() + [
            {"start_s": 0, "end_s": 1,
             "text": "one two three four five six"}]
        self.assertIn("textzoom-fast-caption",
                      self.codes(captions=caps))
        self.assertIn("textzoom-idle-gap",
                      self.codes(blocks=blocks()[:1]))
        rows = blocks()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[0], id="extra"))
        codes = self.codes(blocks=rows)
        self.assertIn("textzoom-out-of-order", codes)
        self.assertIn("textzoom-duplicate-start", codes)
        self.assertIn("textzoom-overlap", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = textzoom.textzoom_report(
            textzoom.textzoom_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("textzoom-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(b, label="") for b in blocks()]
        report = self.report(
            blocks=rows,
            accepted=[{"code": "textzoom-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["textzoom-unlabelled"])
        codes = self.codes(
            blocks=rows,
            accepted=[{"code": "textzoom-unlabelled"}])
        self.assertIn("textzoom-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            textzoom.textzoom_check(
                {"kind": "undostack"})
        cov = textzoom.textzoom_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(
            cov["guarantees"],
            ["declared", "tracked", "magnified",
             "legible", "read", "captioned", "rendered"])
        self.assertEqual(
            [s["stage"] for s in cov["pipeline"]],
            cov["guarantees"])
        text = textzoom.textzoom_text(
            textzoom.textzoom_plan(bundle()))
        self.assertIn("SHIPS", text)


class TextzoomHandlerTests(unittest.TestCase):
    # core registry/plan wiring tests are added by the
    # parent after core integration.
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = textzoom.HANDLERS["film.textzoom"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["textzoom_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = textzoom.HANDLERS["film.textzoom"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.textzoom")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            textzoom.HANDLERS["film.textzoom"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/textzoom_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 242)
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
            report_sha(demo["textzoom_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["textzoom_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["textzoom_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["textzoom_failure"]["errors"], 2)



class TextzoomRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 296)
        self.assertIn("film.textzoom", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "تكبير عال نص صغير مقروء كتلة نص خط هدف textzoom magnification readable ohmyshot")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.textzoom", ids)


if __name__ == "__main__":
    unittest.main()
