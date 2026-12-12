"""اختبارات بوابة film.clickcluster (تكبير عنقود
النقرات والتهدئة، run 107).

أحداث وتعليقات إثبات القلم الحي نفسها (عرض فجر:
نقرتان دون العتبة وعنقود بناء وعنقود مكبوت
بالتهدئة ودفعة كتابة وتمرير)؛ قاموس التقرير
وهاشاته وSVG والفصول والبيان معاد إنتاجها
حرفيًا: الجيدة 7abd2567… والسيئة dca770bb…
(خطآن) والتحذيرية e816a292… (أحداث بلا
عناوين). PNG الخام eaacda3c… وورقة القلم
المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import clickcluster, core

PEN_GOOD_SHA = ("7abd2567746e4b4a5ec0d9530052fd85d99c"
                "7ee80c2efe529f01a4b08846fb86")
PEN_BAD_SHA = ("dca770bb9cd58c3cefa046e2a15f4526e196"
               "006ab9d1cca4903209e2fbc760b5")
PEN_WARN_SHA = ("e816a292427678e3505a80bfb4f3def071ba"
                "8d13ff23a08bf954b4438b15ec6f")
PEN_COMPILE_SHA = ("00fdf02159c4c961a77e45f814f2d24d0"
                   "ec9e86c57aa36319c01dfe522ca7a7b")
PEN_BAD_FACTS_SHA = ("5ddcbb92369fa201298684eee4d291e7"
                     "be80f09f5334520622454ba2e8f748db")
PEN_WARN_FACTS_SHA = ("0cc14f74cac444aa2c7905664e809c2"
                      "c5a50a139dfca92f5cde8a56184ce476e")
PEN_SVG_SHA = ("bc6e20a8bca2f4df19ea47a876284222bd8e"
               "62c01daaa68276abe9e5f194cc3d")
PEN_CHAPTERS_SHA = ("78df18a85c22d15709c954f526e63b2c"
                    "f05c10e830e6b542f7d173dd2c2b71c1")
PEN_MANIFEST_SHA = ("e96bef180f2afe52aa93387653ecbe266"
                    "42b97eea2ee1c9f4172cba4af6bd333")
PNG_SHA = ("eaacda3c8f7d20f7c4352da998762b77ff187e8a"
           "fbee10ba9f16ae758a011010")

ROWS = [
    (0.0, 420, 340, "move", "start"),
    (0.8, 420, 340, "click", "open"),
    (1.6, 455, 355, "click", "peek"),
    (2.6, 900, 420, "move", ""),
    (3.2, 1180, 430, "click", "build"),
    (3.9, 1210, 445, "click", "build"),
    (4.6, 1155, 415, "click", "build"),
    (6.0, 1000, 600, "move", ""),
    (7.6, 700, 700, "click", "again"),
    (8.0, 725, 712, "click", "again"),
    (8.4, 680, 688, "click", "again"),
    (9.6, 1200, 720, "move", ""),
    (10.2, 1350, 720, "key", "type"),
    (10.45, 1350, 720, "key", "type"),
    (10.7, 1350, 720, "key", "type"),
    (10.95, 1350, 720, "key", "type"),
    (11.2, 1350, 720, "key", "type"),
    (12.6, 1350, 720, "scroll", "scroll"),
    (13.4, 960, 540, "move", "")]


def events():
    return [{"t_s": t, "x": x, "y": y, "kind": kind,
             "label": label}
            for t, x, y, kind, label in ROWS]


def captions():
    return [
        {"start_s": 0, "end_s": 4.7,
         "text": "open the dawn board"},
        {"start_s": 4.7, "end_s": 9.4,
         "text": "cluster clicks zoom in"},
        {"start_s": 9.4, "end_s": 14,
         "text": "typing then scroll out"}]


KWARGS = ("fps", "width", "height", "zoom", "max_zoom",
          "cluster_clicks", "cluster_window_s",
          "cluster_radius_px", "cooldown_s", "hold_s",
          "typing_burst_keys", "typing_gap_s",
          "stiffness", "damping_ratio")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT",
            "title": "dawn-demo",
            "events": events(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "zoom": 1.9, "max_zoom": 4.0,
            "cluster_clicks": 3,
            "cluster_window_s": 4.5,
            "cluster_radius_px": None,
            "cooldown_s": 2.0, "hold_s": 2.5,
            "typing_burst_keys": 5,
            "typing_gap_s": 0.6,
            "stiffness": 28.0, "damping_ratio": 1.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            clickcluster.clickcluster_compile(
                data["title"], data["events"],
                data["duration_s"],
                captions=data["captions"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ClickclusterCompileTests(unittest.TestCase):
    def compile(self, **kw):
        kw.setdefault("captions", captions())
        return clickcluster.clickcluster_compile(
            "dawn-demo", events(), 14.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        req = self.compile()
        st = req["stats"]
        self.assertEqual(
            (st["events"], st["clicks"], st["keys"],
             st["scrolls"], st["frames"]),
            (19, 8, 5, 1, 420))
        self.assertEqual(
            (st["episodes"], st["triggers"],
             st["cluster_triggers"],
             st["typing_triggers"]), (2, 2, 1, 1))
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["click_containment"], 1.0)
        self.assertEqual(st["clamped_frames"], 0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(req["cluster_radius_px"], 216.0)

    def test_threshold_two_vs_three(self):
        pair = [{"t_s": t, "x": 900, "y": 500,
                 "kind": "click", "label": "a"}
                for t in (1.0, 1.5)]
        st = clickcluster.clickcluster_compile(
            "x", pair, 6.0)["stats"]
        self.assertEqual(
            (st["triggers"], st["episodes"],
             st["ignored_clicks"]), (0, 0, 2))
        self.assertTrue(st["no_trigger"])
        trio = pair + [{"t_s": 2.0, "x": 920, "y": 510,
                        "kind": "click", "label": "a"}]
        req = clickcluster.clickcluster_compile(
            "x", trio, 6.0)
        self.assertEqual(
            req["stats"]["cluster_triggers"], 1)
        self.assertEqual(req["episodes"][0]["start_s"],
                         2.0)
        self.assertEqual(req["stats"]["ignored_clicks"], 0)

    def test_radius_window_reject(self):
        far = [{"t_s": t, "x": x, "y": 500,
                "kind": "click", "label": "a"}
               for t, x in ((1.0, 300), (1.5, 960),
                            (2.0, 1600))]
        st = clickcluster.clickcluster_compile(
            "x", far, 6.0)["stats"]
        self.assertEqual(st["triggers"], 0)
        slow = [{"t_s": t, "x": 900, "y": 500,
                 "kind": "click", "label": "a"}
                for t in (0.5, 3.0, 5.5)]
        st = clickcluster.clickcluster_compile(
            "x", slow, 8.0)["stats"]
        self.assertEqual(st["triggers"], 0)
        st = clickcluster.clickcluster_compile(
            "x", slow, 8.0,
            cluster_window_s=6.0)["stats"]
        self.assertEqual(st["cluster_triggers"], 1)

    def test_cooldown_suppresses(self):
        req = self.compile()
        st = req["stats"]
        self.assertEqual(st["suppressed"], 1)
        self.assertEqual(req["suppressed"][0]["reason"],
                         "cooldown")
        self.assertEqual(req["suppressed"][0]["t_s"], 8.4)
        self.assertGreater(st["cooldown_s_total"], 0)
        free = self.compile(cooldown_s=0.0)["stats"]
        self.assertEqual(free["suppressed"], 0)
        self.assertEqual(free["episodes"], 3)

    def test_scroll_forces_zoom_out(self):
        req = self.compile()
        self.assertEqual(req["stats"]["scroll_zoomouts"],
                         1)
        self.assertTrue(req["episodes"][1]["scroll_ended"])
        self.assertEqual(req["episodes"][1]["end_s"],
                         12.6)
        late = clickcluster.clickcluster_at(
            "dawn-demo", events(), 14.0, 13.0,
            captions=captions())
        self.assertFalse(late["in_episode"])
        self.assertLess(late["zoom"], 1.9)

    def test_typing_burst_triggers(self):
        req = self.compile()
        self.assertEqual(req["episodes"][1]["kind"],
                         "typing")
        self.assertEqual(req["episodes"][1]["target"],
                         [1350.0, 720.0])
        few = [{"t_s": 1.0 + 0.25 * i, "x": 900,
                "y": 500, "kind": "key", "label": "k"}
               for i in range(4)]
        st = clickcluster.clickcluster_compile(
            "x", few, 6.0)["stats"]
        self.assertEqual(st["typing_triggers"], 0)

    def test_at_episode(self):
        hit = clickcluster.clickcluster_at(
            "dawn-demo", events(), 14.0, 6.0,
            captions=captions())
        self.assertEqual(hit["frame"], 180)
        self.assertTrue(hit["in_episode"])
        self.assertEqual(hit["episode_id"], "ep-1")
        self.assertEqual(hit["zoom"], 1.886905)
        self.assertEqual(hit["centre"], [1179.962, 430.846])
        self.assertEqual(hit["target"], [1181.667, 430.0])

    def test_at_out_of_range(self):
        for bad_t in (-1.0, 14.0, 99.0):
            with self.assertRaises(ValueError):
                clickcluster.clickcluster_at(
                    "dawn-demo", events(), 14.0, bad_t)

    def test_crop_clamped_in_frame(self):
        for sample in self.compile()["samples"]:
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
                         "kind": "pinch"}], 14.0), {}),
                (("t", events(), 14.0),
                 {"cluster_clicks": 1}),
                (("t", events(), 14.0),
                 {"cooldown_s": -1}),
                (("t", events(), 14.0),
                 {"cluster_radius_px": 0})]:
            with self.assertRaises(ValueError):
                clickcluster.clickcluster_compile(
                    *args, **kw)

    def test_svg_chapters_manifest_png(self):
        svg = clickcluster.clickcluster_svg_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = \
            clickcluster.clickcluster_chapters_text(
                "dawn-demo", events(), 14.0,
                captions=captions())
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = \
            clickcluster.clickcluster_manifest_text(
                "dawn-demo", events(), 14.0,
                captions=captions())
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = clickcluster.clickcluster_png_bytes(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class ClickclusterGateTests(unittest.TestCase):
    def report(self, **over):
        return clickcluster.clickcluster_report(
            clickcluster.clickcluster_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["clickcluster_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        rows = events()
        rows.insert(18, {"t_s": 13.0, "x": 2100,
                         "y": 540, "kind": "click",
                         "label": "off-frame"})
        report = self.report(licence="GPL-3.0",
                             events=rows)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_BAD_SHA)

    def test_warn_pen_sha(self):
        rows = [dict(e, label="") for e in events()]
        report = self.report(events=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_WARN_SHA)

    def test_board_and_status(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("clickcluster-board-undeclared",
                      codes)
        self.assertIn("clickcluster-status-unknown", codes)

    def test_failed_status(self):
        self.assertIn("clickcluster-output-failed",
                      self.codes(status="failed"))

    def test_no_events_and_no_trigger(self):
        self.assertIn("clickcluster-no-events",
                      self.codes(events=[]))
        self.assertIn(
            "clickcluster-no-trigger",
            self.codes(events=events()[:3]))

    def test_caption_coverage_blocks(self):
        self.assertIn("clickcluster-caption-coverage",
                      self.codes(captions=[]))

    def test_warnings_zoom_radius_window_damping(self):
        codes = self.codes(zoom=3.2,
                           cluster_radius_px=500.0,
                           cluster_window_s=9.0,
                           damping_ratio=0.4)
        self.assertIn("clickcluster-excessive-zoom", codes)
        self.assertIn("clickcluster-radius-large", codes)
        self.assertIn("clickcluster-window-large", codes)
        self.assertIn("clickcluster-underdamped", codes)

    def test_order_and_duplicate_warn(self):
        rows = events()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[-1]))
        req = clickcluster.clickcluster_compile(
            "dawn-demo", rows, 14.0, captions=captions())
        self.assertGreaterEqual(
            req["stats"]["out_of_order"], 1)
        self.assertGreaterEqual(
            req["stats"]["duplicate_times"], 1)
        codes = self.codes(events=rows)
        self.assertIn("clickcluster-out-of-order", codes)
        self.assertIn("clickcluster-duplicate-time", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                sha256="0" * 64)
        report = clickcluster.clickcluster_report(
            clickcluster.clickcluster_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("clickcluster-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(e, label="") for e in events()]
        report = self.report(
            events=rows,
            accepted=[{"code": "clickcluster-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["clickcluster-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(e, label="") for e in events()]
        codes = self.codes(
            events=rows,
            accepted=[{"code": "clickcluster-unlabelled"}])
        self.assertIn("clickcluster-accept-no-reason",
                      codes)

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            clickcluster.clickcluster_check(
                {"kind": "camkey"})

    def test_coverage_seven_and_text(self):
        cov = clickcluster.clickcluster_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(cov["guarantees"][2], "clustered")
        self.assertEqual(cov["guarantees"][3], "cooldown")
        text = clickcluster.clickcluster_text(
            clickcluster.clickcluster_plan(bundle()))
        self.assertIn("SHIPS", text)


class ClickclusterRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 295)
        self.assertIn("film.clickcluster", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "تكبير عنقود نقرات تهدئة clickcluster "
            "cluster cooldown")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.clickcluster", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = clickcluster.HANDLERS[
            "film.clickcluster"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["clickcluster_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = clickcluster.HANDLERS[
            "film.clickcluster"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.clickcluster")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            clickcluster.HANDLERS["film.clickcluster"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/clickcluster_demo.json",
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
            report_sha(demo["clickcluster_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["clickcluster_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["clickcluster_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["clickcluster_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
