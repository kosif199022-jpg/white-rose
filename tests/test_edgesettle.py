"""اختبارات بوابة film.edgesettle (كاميرا الحافة
والاستقرار، run 103 هبطت كاملة أثناء الدفعة).

سجل نقاط وتعليقات إثبات القلم الحي نفسها (عرض
فجر: بحث وتصدير وتعليق ونشر)؛ قاموس التقرير
وهاشاته وSVG والفصول والبيان معاد إنتاجها
حرفيًا: الجيدة a72cf3f1… والسيئة b4a694b4…
(خطآن) والتحذيرية 103dcc2d… (حواف بلا عناوين).
PNG الخام afc8d96b… وورقة القلم المنشورة
مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, edgesettle

PEN_GOOD_SHA = ("a72cf3f11f4b7970afb1f65655f9722c8"
                "c4ee73ce077715828431212c226c3ae")
PEN_BAD_SHA = ("b4a694b4548415a6c9f8ea0b30b956100b"
               "10d671b39254ac8d3097cace4a4098")
PEN_WARN_SHA = ("103dcc2db16fad033038f48e623df1a75c"
                "c2a8d39e358090f4c0b79f60c883a9")
PEN_COMPILE_SHA = ("35d696b2c32637fc52ab495a5e22b152"
                   "6cc6dd8c0482c1ad0d8da9ed2dbc77e7")
PEN_BAD_FACTS_SHA = ("e5d6064b2c2f87f5d999df1ee71db83"
                     "3af95ef16ba49de8ef59fffb84c67c6ce")
PEN_WARN_FACTS_SHA = ("5e5b8354d35b8fd1c07a43854bc550c"
                      "6e5700cf752d99ea33b6ed06bd07b97e9")
PEN_SVG_SHA = ("fe0c9a2d4edd04a5f5a4551633383c84b0"
               "a4491d0a79d4ee9d13cd46fc99d950")
PEN_CHAPTERS_SHA = ("794399f0674ed74dbafd513b04d1d19"
                    "f546b7558894a7922b6c86546405645e4")
PEN_MANIFEST_SHA = ("770768bbccd2befda95f5b6ec55f6bb"
                    "64a1ca4b76c9ec746780e7953670e066d")
PNG_SHA = ("afc8d96b82750a41eb279893f3a2ec4539b67"
           "6e96f8fc9afcf527315b577c20b")

ROWS = [
    (0.5, 520, 320, "move", "search"),
    (0.9, 560, 340, "move", ""),
    (1.3, 500, 300, "move", ""),
    (1.8, 540, 330, "click", "search"),
    (2.4, 600, 380, "move", ""),
    (3.0, 480, 280, "move", ""),
    (3.8, 1050, 600, "move", "export"),
    (4.0, 1080, 620, "move", ""),
    (4.3, 1040, 590, "move", ""),
    (5.0, 1110, 650, "move", ""),
    (5.8, 1000, 570, "move", ""),
    (6.6, 800, 320, "key", "caption"),
    (7.2, 840, 360, "move", ""),
    (8.0, 760, 290, "move", ""),
    (8.8, 1250, 700, "move", "publish"),
    (9.1, 1270, 680, "move", ""),
    (9.4, 1230, 720, "move", ""),
    (10.5, 1190, 660, "move", ""),
    (11.5, 1230, 700, "click", "publish"),
    (12.5, 1170, 640, "move", ""),
    (13.2, 1250, 720, "move", "")]


def events():
    return [{"t_s": t, "x": x, "y": y, "kind": kind,
             "label": label}
            for t, x, y, kind, label in ROWS]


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
            "deadzone_px": 260,
            "settle_radius_px": 90, "settle_s": 0.35,
            "zoom": 1.8, "smoothing_tau_s": 0.35,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            edgesettle.edgesettle_compile(
                data["title"], data["events"],
                data["duration_s"], fps=data["fps"],
                width=data["width"],
                height=data["height"],
                deadzone_px=data["deadzone_px"],
                settle_radius_px=data["settle_radius_px"],
                settle_s=data["settle_s"],
                zoom=data["zoom"],
                smoothing_tau_s=data["smoothing_tau_s"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class EdgesettleCompileTests(unittest.TestCase):
    def compile(self, **kw):
        kw.setdefault("captions", captions())
        return edgesettle.edgesettle_compile(
            "dawn-demo", events(), 14.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["events"], st["triggers"],
             st["frames"]), (21, 6, 420))
        self.assertEqual(st["settle_triggers"], 3)
        self.assertEqual(st["edge_triggers"], 3)
        self.assertEqual(st["suppressed_micro_moves"],
                         13)
        self.assertEqual(st["unsettled_excursions"], 0)
        self.assertAlmostEqual(st["containment"],
                               0.958128)
        self.assertAlmostEqual(st["max_zoom"], 1.8)

    def test_trigger_kinds(self):
        kinds = [t["kind"]
                 for t in self.compile()["triggers"]]
        self.assertEqual(
            kinds, ["settle", "click", "settle",
                    "key", "settle", "click"])

    def test_at(self):
        at = edgesettle.edgesettle_at(
            "dawn-demo", events(), 14.0, 7.0,
            captions=captions())
        self.assertEqual(at["frame"], 210)
        self.assertEqual(at["state"], "hold")
        self.assertEqual(at["anchor"], [800.0, 320.0])

    def test_at_out_of_range(self):
        with self.assertRaises(ValueError):
            edgesettle.edgesettle_at(
                "dawn-demo", events(), 14.0, 14.0)

    def test_deadzone_suppresses(self):
        req = edgesettle.edgesettle_compile(
            "t", [{"t_s": 0.5, "x": 1000, "y": 560,
                   "kind": "move", "label": "near"},
                  {"t_s": 1.0, "x": 1020, "y": 570,
                   "kind": "move", "label": ""}],
            4.0)
        self.assertEqual(req["stats"]["triggers"], 0)
        self.assertEqual(
            req["stats"]["suppressed_micro_moves"], 2)

    def test_unsettled_excursion(self):
        req = edgesettle.edgesettle_compile(
            "t", [{"t_s": 0.5, "x": 300, "y": 200,
                   "kind": "move", "label": "far"},
                  {"t_s": 0.7, "x": 960, "y": 540,
                   "kind": "move", "label": ""}],
            4.0)
        self.assertEqual(
            req["stats"]["unsettled_excursions"], 1)

    def test_invalid_inputs(self):
        for args, kw in [
                (("", events(), 14.0), {}),
                (("t", events(), 0), {}),
                (("t", "nope", 14.0), {}),
                (("t", [{"t_s": 1, "x": 0, "y": 0,
                         "kind": "drag"}], 14.0), {}),
                (("t", events(), 14.0),
                 {"deadzone_px": 0}),
                (("t", events(), 14.0), {"zoom": 0.5})]:
            with self.assertRaises(ValueError):
                edgesettle.edgesettle_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        svg = edgesettle.edgesettle_svg_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = edgesettle.edgesettle_chapters_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = edgesettle.edgesettle_manifest_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = edgesettle.edgesettle_png_bytes(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class EdgesettleGateTests(unittest.TestCase):
    def report(self, **over):
        return edgesettle.edgesettle_report(
            edgesettle.edgesettle_plan(bundle(**over)))

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["edgesettle_ready"])
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        rows = events() + [
            {"t_s": 13.6, "x": 2100, "y": 900,
             "kind": "click", "label": "offscreen"}]
        report = self.report(licence="GPL-3.0",
                             events=rows)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)

    def test_warn_pen_sha(self):
        rows = [dict(e, label="" if e["kind"]
                     in ("click", "key")
                     else e["label"])
                for e in events()]
        report = self.report(events=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)

    def test_board_and_status(self):
        report = self.report(board={}, status="weird")
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("edgesettle-board-undeclared",
                      codes)
        self.assertIn("edgesettle-status-unknown",
                      codes)

    def test_failed_status(self):
        codes = {f["code"] for f in
                 self.report(status="failed")
                 ["findings"]}
        self.assertIn("edgesettle-output-failed", codes)

    def test_no_events_and_captions(self):
        report = self.report(events=[], captions=[])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("edgesettle-no-events", codes)
        self.assertIn("edgesettle-caption-coverage",
                      codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                frames=1)
        report = edgesettle.edgesettle_report(
            edgesettle.edgesettle_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("edgesettle-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(e, label="" if e["kind"]
                     in ("click", "key")
                     else e["label"])
                for e in events()]
        report = self.report(
            events=rows,
            accepted=[{"code": "edgesettle-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["edgesettle-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(e, label="" if e["kind"]
                     in ("click", "key")
                     else e["label"])
                for e in events()]
        report = self.report(
            events=rows,
            accepted=[{"code": "edgesettle-unlabelled"}])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("edgesettle-accept-no-reason",
                      codes)

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            edgesettle.edgesettle_check(
                {"kind": "activeregion"})

    def test_coverage_six(self):
        cov = edgesettle.edgesettle_coverage()
        self.assertEqual((cov["total"],
                          cov["enforced"]), (6, 6))
        self.assertEqual(cov["guarantees"][2],
                         "edge-triggered")

    def test_text(self):
        text = edgesettle.edgesettle_text(
            edgesettle.edgesettle_plan(bundle()))
        self.assertIn("SHIPS", text)


class EdgesettleRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 418)
        self.assertIn("film.edgesettle", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "كاميرا حافة واستقرار بمنطقة ميتة ومرساة")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.edgesettle", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = edgesettle.HANDLERS["film.edgesettle"](
            data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["edgesettle_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = edgesettle.HANDLERS["film.edgesettle"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.edgesettle")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            edgesettle.HANDLERS["film.edgesettle"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/edgesettle_demo.json",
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
            report_sha(demo["edgesettle_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["edgesettle_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["edgesettle_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["edgesettle_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
