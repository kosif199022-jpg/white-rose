"""اختبارات بوابة film.cursorloop (حلقة المؤشر
والارتداد والتمايل، run 115).

مقاطع وتعليقات إثبات القلم الحي نفسها (عرض
فجر: مدار تكرار ومسح ذهاب وإياب وارتداد
وتمايل)؛ قاموس التقرير وهاشاته وSVG والفصول
والبيان معاد إنتاجها حرفيًا: حقائق الجيدة
900bbc41… والسيئة 6b5780fe… (خطآ ترخيص
وخارج) والتحذيرية a7b3c1be… (مقاطع بلا
عناوين). PNG الخام 7d91270d… وورقة القلم
المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, cursorloop

PEN_GOOD_SHA = ("6511507017675e6d6c1082ea6e00b655"
                "3093d99068875e219ca452e3bd7d8295")
PEN_BAD_SHA = ("31af5d53d2721f1370d7063200ffa7f1a"
               "1bc8672feebbcc9ed474ae60f6d8556")
PEN_WARN_SHA = ("50132875e8d0491b8305582ef96bd98be"
                "ceb127f0df76709fb49b3cc1b3f4b63")
PEN_COMPILE_SHA = ("900bbc417f27881465b522233b68a42"
                   "d7d5c2e0e15eac2659957d638d522eb62")
PEN_BAD_FACTS_SHA = ("6b5780fe96ec8fb0a9d802711c36c82"
                     "84f45317f37139451dd346181e5c00845")
PEN_WARN_FACTS_SHA = ("a7b3c1beb20bfdc363acd667d8b4a68"
                      "587eb8cb12acdace1e6a57a1ac42e6b70")
PEN_SVG_SHA = ("958c09b95d423c043c7ba1392f5a357ff"
               "df45516c4659770c0d1ddf78ddbe809")
PEN_CHAPTERS_SHA = ("85e44890ae055d423e13eb918d1e752"
                    "b54c6a0979bdb942bff9ea3edbde48b6d")
PEN_MANIFEST_SHA = ("d962c77ac998f876b005607483b085d"
                    "1f54d3af48e5227542696947b342e0474")
PNG_SHA = ("7d91270d0124ae75c362a1b9d4b10ef08dffb"
           "79fbb77b7ff1c19e5a316d2a7bf")


def segments():
    return [
        {"id": "s1", "start_s": 0, "end_s": 4,
         "label": "orbit", "mode": "repeat",
         "points": [{"t": 0, "x": 100, "y": 100},
                    {"t": 1, "x": 500, "y": 100},
                    {"t": 2, "x": 500, "y": 400},
                    {"t": 3, "x": 100, "y": 400},
                    {"t": 4, "x": 100, "y": 100}]},
        {"id": "s2", "start_s": 4, "end_s": 8,
         "label": "sweep", "mode": "pingpong",
         "points": [{"t": 0, "x": 200, "y": 500},
                    {"t": 4, "x": 800, "y": 500}]},
        {"id": "s3", "start_s": 8, "end_s": 12,
         "label": "bounce", "mode": "bounce",
         "loops": 2, "bounce_easing": "ease_in_out",
         "points": [{"t": 0, "x": 300, "y": 200},
                    {"t": 2, "x": 900, "y": 200}]},
        {"id": "s4", "start_s": 12, "end_s": 16,
         "label": "sway", "mode": "sway",
         "sway_amplitude_px": 12,
         "sway_frequency_hz": 0.5,
         "points": [{"t": 0, "x": 200, "y": 600},
                    {"t": 1, "x": 700, "y": 600},
                    {"t": 2, "x": 700, "y": 300},
                    {"t": 3, "x": 200, "y": 300},
                    {"t": 4, "x": 200, "y": 600}]}]


def captions():
    return [{"start_s": i * 4, "end_s": i * 4 + 4,
             "text": "watch the cursor loop"}
            for i in range(4)]


KWARGS = ("fps", "captions")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "segments": segments(),
            "duration_s": 16.0, "fps": 10,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            cursorloop.cursorloop_compile(
                data["title"], data["segments"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_segments():
    rows = segments()
    rows[3] = dict(rows[3], end_s=17)
    return rows


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class CursorloopCompileTests(unittest.TestCase):
    def compile(self, rows=None, **kw):
        kw.setdefault("fps", 10)
        kw.setdefault("captions", captions())
        return cursorloop.cursorloop_compile(
            "dawn-demo",
            segments() if rows is None else rows,
            16.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["segments"], st["frames"],
             st["active_frames"], st["idle_frames"]),
            (4, 160, 160, 0))
        self.assertEqual(st["modes"],
                         {"repeat": 1, "pingpong": 1,
                          "bounce": 1, "sway": 1})
        self.assertEqual(st["closure_error_px"], 0.0)
        self.assertEqual(st["bounce_count"], 3)
        self.assertGreater(st["sway_max_px"], 10.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["idle_gap_s"], 0.0)
        self.assertEqual(st["path_length_px"],
                         6495.187339)
        self.assertEqual(st["peak_speed_px_s"], 888.0)
        self.assertFalse(st["fast_cursor"])

    def test_segment_measures(self):
        req = self.compile()
        self.assertEqual(
            [(s["id"], s["closure_error_px"],
              s["seam_velocity_px_s"], s["bounces"],
              s["cycle_s"]) for s in req["segments"]],
            [("s1", 0.0, 500.0, 0, 4.0),
             ("s2", 0.0, 300.0, 1, 4.0),
             ("s3", 0.0, 600.0, 2, 2.0),
             ("s4", 0.0, 583.095189, 0, 4.0)])

    def test_at_repeat_and_pingpong(self):
        at = cursorloop.cursorloop_at
        hit = at("dawn-demo", segments(), 16.0, 1.0,
                 fps=10)
        self.assertEqual(
            (hit["segment"], hit["x"], hit["y"],
             hit["phase"]), ("s1", 500.0, 100.0, 0.25))
        hit = at("dawn-demo", segments(), 16.0, 6.0,
                 fps=10, captions=captions())
        self.assertEqual(
            (hit["segment"], hit["x"], hit["phase"]),
            ("s2", 800.0, 1.0))
        back = at("dawn-demo", segments(), 16.0, 7.0,
                  fps=10)
        self.assertEqual(
            (back["x"], back["phase"]), (500.0, 0.5))

    def test_at_bounce_eased(self):
        at = cursorloop.cursorloop_at
        mid = at("dawn-demo", segments(), 16.0, 8.5,
                 fps=10)
        self.assertEqual(
            (mid["segment"], mid["x"], mid["phase"]),
            ("s3", 600.0, 0.5))
        end = at("dawn-demo", segments(), 16.0, 9.0,
                 fps=10)
        self.assertEqual(
            (end["x"], end["phase"]), (900.0, 1.0))
        seam = at("dawn-demo", segments(), 16.0, 10.0,
                  fps=10)
        self.assertEqual(
            (seam["x"], seam["phase"]), (300.0, 0.0))

    def test_at_sway_offset_decays_at_seam(self):
        at = cursorloop.cursorloop_at
        hit = at("dawn-demo", segments(), 16.0, 12.5,
                 fps=10)
        self.assertEqual(hit["segment"], "s4")
        self.assertEqual(hit["x"], 450.0)
        self.assertAlmostEqual(hit["sway_px"], 4.592201)
        self.assertAlmostEqual(hit["y"], 604.592201)
        corner = at("dawn-demo", segments(), 16.0,
                    13.0, fps=10)
        self.assertEqual(
            (corner["x"], corner["y"],
             corner["phase"]), (700.0, 600.0, 0.25))
        self.assertEqual(corner["sway_px"], 0.0)

    def test_at_idle_and_out_of_range(self):
        rows = segments()[:1]
        hit = cursorloop.cursorloop_at(
            "t", rows, 16.0, 8.0, fps=10)
        self.assertTrue(hit["idle"])
        self.assertIsNone(hit["segment"])
        self.assertIsNone(hit["x"])
        for bad_t in (-1.0, 16.0, 99.0):
            with self.assertRaises(ValueError):
                cursorloop.cursorloop_at(
                    "t", segments(), 16.0, bad_t, fps=10)

    def test_closure_error_and_cap(self):
        rows = [{"id": "open", "start_s": 0, "end_s": 4,
                 "label": "open", "mode": "repeat",
                 "points": [{"t": 0, "x": 0, "y": 0},
                            {"t": 4, "x": 300, "y": 400}]}]
        req = self.compile(rows, captions=[])
        self.assertEqual(
            req["segments"][0]["closure_error_px"], 500.0)
        self.assertEqual(req["stats"]["closure_over"],
                         ["open"])
        raised = self.compile(rows, captions=[],
                              closure_cap_px=600.0)
        self.assertEqual(raised["stats"]["closure_over"],
                         [])
        # reversing modes close by construction
        rows[0]["mode"] = "pingpong"
        req = self.compile(rows, captions=[])
        self.assertEqual(
            req["segments"][0]["closure_error_px"], 0.0)

    def test_waypoints_alias_and_easings(self):
        rows = [{"id": "b", "start_s": 0, "end_s": 4,
                 "label": "b", "mode": "bounce",
                 "bounce_easing": "ease_in",
                 "waypoints": [{"t": 0, "x": 0, "y": 0},
                               {"t": 4, "x": 100, "y": 0}]}]
        hit = cursorloop.cursorloop_at(
            "t", rows, 16.0, 1.0, fps=10)
        # tri 0.5 eased ease_in -> phase 0.25
        self.assertEqual((hit["phase"], hit["x"]),
                         (0.25, 25.0))

    def test_empty_and_idle_stats(self):
        req = self.compile([], captions=[])
        st = req["stats"]
        self.assertTrue(st["no_segments"])
        self.assertEqual(st["idle_frames"], 160)
        self.assertEqual(st["idle_gap_s"], 16.0)
        self.assertEqual(st["caption_coverage"], 0.0)

    def test_duplicate_order_overlap_stats(self):
        rows = segments()
        rows[1] = dict(rows[1], id="s1")
        rows[2], rows[3] = rows[3], rows[2]
        rows.append(dict(rows[0], id="extra"))
        st = self.compile(rows)["stats"]
        self.assertEqual(st["duplicate_ids"], ["s1"])
        self.assertGreaterEqual(st["out_of_order"], 1)
        self.assertGreaterEqual(
            st["duplicate_starts"], 1)
        self.assertIn("extra", st["overlaps"])

    def test_invalid_inputs(self):
        for args, kw in [
                (("", segments(), 16.0), {}),
                (("t", segments(), 0), {}),
                (("t", "nope", 16.0), {}),
                (("t", [{"start_s": 0, "end_s": 1}],
                  16.0), {}),
                (("t", [{"id": "x", "start_s": 2,
                         "end_s": 1,
                         "points": [{"t": 0, "x": 0,
                                     "y": 0},
                                    {"t": 1, "x": 1,
                                     "y": 1}]}],
                  16.0), {}),
                (("t", [{"id": "x", "start_s": 0,
                         "end_s": 4, "mode": "spin",
                         "points": [{"t": 0, "x": 0,
                                     "y": 0},
                                    {"t": 4, "x": 1,
                                     "y": 1}]}],
                  16.0), {}),
                (("t", [{"id": "x", "start_s": 0,
                         "end_s": 4, "loops": 0,
                         "points": [{"t": 0, "x": 0,
                                     "y": 0},
                                    {"t": 4, "x": 1,
                                     "y": 1}]}],
                  16.0), {}),
                (("t", [{"id": "x", "start_s": 0,
                         "end_s": 4,
                         "points": [{"t": 0, "x": 0,
                                     "y": 0}]}],
                  16.0), {}),
                (("t", [{"id": "x", "start_s": 0,
                         "end_s": 4,
                         "points": [{"t": 9, "x": 0,
                                     "y": 0},
                                    {"t": 4, "x": 1,
                                     "y": 1}]}],
                  16.0), {}),
                (("t", segments(), 16.0),
                 {"captions": [{"start_s": 0,
                                "end_s": 99}]}),
                (("t", segments(), 16.0),
                 {"closure_cap_px": -1})]:
            with self.assertRaises(ValueError):
                cursorloop.cursorloop_compile(
                    *args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"fps": 10, "captions": captions()}
        svg = cursorloop.cursorloop_svg_text(
            "dawn-demo", segments(), 16.0, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = cursorloop.cursorloop_chapters_text(
            "dawn-demo", segments(), 16.0, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = cursorloop.cursorloop_manifest_text(
            "dawn-demo", segments(), 16.0, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = cursorloop.cursorloop_png_bytes(
            "dawn-demo", segments(), 16.0, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class CursorloopGateTests(unittest.TestCase):
    def report(self, **over):
        return cursorloop.cursorloop_report(
            cursorloop.cursorloop_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["cursorloop_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        report = self.report(licence="AGPL-3.0",
                             segments=bad_segments())
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("cursorloop-licence", codes)
        self.assertIn("cursorloop-segment-outside",
                      codes)

    def test_warn_pen_sha(self):
        rows = [dict(s, label="") for s in segments()]
        report = self.report(segments=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_WARN_SHA)

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("cursorloop-board-undeclared",
                      codes)
        self.assertIn("cursorloop-status-unknown", codes)
        self.assertIn("cursorloop-output-failed",
                      self.codes(status="failed"))

    def test_no_segments_and_duplicate(self):
        self.assertIn("cursorloop-no-segments",
                      self.codes(segments=[]))
        rows = segments()
        rows[1] = dict(rows[1], id="s1")
        self.assertIn("cursorloop-duplicate-id",
                      self.codes(segments=rows))

    def test_closure_and_caption_errors(self):
        rows = [{"id": "open", "start_s": 0, "end_s": 16,
                 "label": "open", "mode": "repeat",
                 "points": [{"t": 0, "x": 0, "y": 0},
                            {"t": 16, "x": 300,
                             "y": 400}]}]
        self.assertIn("cursorloop-closure-error",
                      self.codes(segments=rows))
        self.assertIn("cursorloop-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "cursorloop-invalid-input",
            self.codes(segments=[{"start_s": 0}]))

    def test_warnings_seam_sway_fast_idle(self):
        rows = segments()
        rows[3] = dict(rows[3], sway_amplitude_px=60)
        codes = self.codes(segments=rows[:3] + [rows[3]])
        self.assertIn("cursorloop-sway-large", codes)
        fast = [{"id": "zip", "start_s": 0, "end_s": 1,
                 "label": "zip", "mode": "pingpong",
                 "points": [{"t": 0, "x": 0, "y": 0},
                            {"t": 1, "x": 2000, "y": 0}]}]
        codes = self.codes(segments=fast)
        self.assertIn("cursorloop-fast-cursor", codes)
        self.assertIn("cursorloop-seam-jump", codes)
        self.assertIn("cursorloop-idle-gap", codes)

    def test_warnings_caption_overlap_order(self):
        caps = captions() + [
            {"start_s": 0, "end_s": 1,
             "text": "one two three four five six"}]
        self.assertIn("cursorloop-fast-caption",
                      self.codes(captions=caps))
        rows = segments()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[0], id="extra"))
        codes = self.codes(segments=rows)
        self.assertIn("cursorloop-out-of-order", codes)
        self.assertIn("cursorloop-duplicate-start",
                      codes)
        self.assertIn("cursorloop-overlap", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = cursorloop.cursorloop_report(
            cursorloop.cursorloop_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("cursorloop-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(s, label="") for s in segments()]
        report = self.report(
            segments=rows,
            accepted=[{"code": "cursorloop-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["cursorloop-unlabelled"])
        codes = self.codes(
            segments=rows,
            accepted=[{"code": "cursorloop-unlabelled"}])
        self.assertIn("cursorloop-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            cursorloop.cursorloop_check(
                {"kind": "undostack"})
        cov = cursorloop.cursorloop_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(cov["guarantees"][2], "looped")
        self.assertEqual(cov["guarantees"][3], "seamed")
        text = cursorloop.cursorloop_text(
            cursorloop.cursorloop_plan(bundle()))
        self.assertIn("SHIPS", text)


class CursorloopRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 389)
        self.assertIn("film.cursorloop", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "حلقة المؤشر ارتداد المؤشر تمايل المؤشر "
            "إغلاق الحلقة لحام نقاط طريق ذهاب وإياب "
            "cursorloop cursor loop bounce sway "
            "closure seam waypoint pingpong repeat "
            "recordly")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.cursorloop", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = cursorloop.HANDLERS["film.cursorloop"](
            data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["cursorloop_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = cursorloop.HANDLERS["film.cursorloop"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.cursorloop")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            cursorloop.HANDLERS["film.cursorloop"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/cursorloop_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 239)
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
            report_sha(demo["cursorloop_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["cursorloop_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["cursorloop_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["cursorloop_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
