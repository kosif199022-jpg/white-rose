"""اختبارات بوابة film.suggestzoom (التكبير
المقترح والإطار، run 109).

أحداث وتعليقات وقرارات وخلفية إثبات القلم الحي
نفسها (عرض فجر: ثلاث مقبولات ومحرَّر ومرفوض على
لوحة 16:9)؛ قاموس التقرير وهاشاته وSVG والفصول
والبيان معاد إنتاجها حرفيًا: الجيدة 362677c7…
والسيئة 733f7a7f… (خطآن وتحذير) والتحذيرية
e4b465d7… (أحداث بلا عناوين). PNG الخام
674c9792… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, suggestzoom

PEN_GOOD_SHA = ("362677c72debcdbc09c597f288394665c"
                "1438aad0182fbf3bf38ab3225b4c8c3")
PEN_BAD_SHA = ("733f7a7f0a050c83bd67611cedd1f8a90"
               "12a326108862282ec574d9be7f6c384")
PEN_WARN_SHA = ("e4b465d739126c11a79b91a620d48b568"
                "02d2328b91ea6fdcec23e77faf8e994")
PEN_COMPILE_SHA = ("93b3095b1741b7a4255880deda533d1"
                   "808273f45a3a8214df4845e4de1195af7")
PEN_BAD_FACTS_SHA = ("ff334f910e24f99c2c8f35783a5f4b"
                     "fb9c9b404b576aa9595a1d062f94538e52")
PEN_WARN_FACTS_SHA = ("808c371edf28d757827da61af877a"
                      "6ef6d7f7f735734bcf7846b1135e0f1faee")
PEN_SVG_SHA = ("486944adc78fc043d4f0a81e30086aff9b"
               "01a3800314f197e8d0a998cfc48324")
PEN_CHAPTERS_SHA = ("862de55fe773bf05c0d6a2a58a66c14"
                    "a4b2ae89f3dd653120b7077f909f12245")
PEN_MANIFEST_SHA = ("f9565775cc27a9a97213be7c0f69a13"
                    "245e98a356c380a0e5fee233062d9b5ba")
PNG_SHA = ("674c97927797003c2ab1246e9567331109df1a"
           "13642e39ec45f11a7d713c8c21")

ROWS = [
    (0.0, 700, 420, "move", "start"),
    (1.2, 700, 420, "click", "open"),
    (2.6, 1000, 430, "move", ""),
    (4.2, 1180, 430, "click", "build"),
    (5.6, 900, 560, "move", ""),
    (7.0, 760, 640, "click", "again"),
    (8.4, 1100, 700, "move", "")]
ROWS += [(9.6 + 0.25 * i, 1350, 720, "key", "type")
         for i in range(5)]
ROWS += [
    (11.8, 900, 500, "move", ""),
    (12.6, 500, 300, "click", "skip"),
    (13.6, 960, 540, "move", "")]


def events():
    return [{"t_s": t, "x": x, "y": y, "kind": kind,
             "label": label}
            for t, x, y, kind, label in ROWS]


def captions():
    return [
        {"start_s": 0, "end_s": 4.7,
         "text": "open the dawn board"},
        {"start_s": 4.7, "end_s": 9.4,
         "text": "suggested zooms wait"},
        {"start_s": 9.4, "end_s": 14,
         "text": "accept edit or reject"}]


def decisions():
    return {
        "sg-1": {"status": "accepted"},
        "sg-2": {"status": "edited", "zoom": 2.2,
                 "target": [1150, 450]},
        "sg-3": {"status": "accepted"},
        "sg-4": {"status": "accepted"},
        "sg-5": {"status": "rejected"}}


def background():
    return {"kind": "gradient",
            "colours": ["#1b2a4a", "#5fd1c9"]}


KWARGS = ("fps", "width", "height", "zoom", "max_zoom",
          "lead_in_s", "hold_s", "typing_burst_keys",
          "typing_gap_s", "transition_s", "decisions",
          "preset", "padding_px", "background",
          "captions")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT",
            "title": "dawn-demo",
            "events": events(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "zoom": 1.8, "max_zoom": 4.0,
            "lead_in_s": 0.4, "hold_s": 2.2,
            "typing_burst_keys": 5,
            "typing_gap_s": 0.6,
            "transition_s": 0.35,
            "decisions": decisions(),
            "preset": "16:9", "padding_px": 48,
            "background": background(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            suggestzoom.suggestzoom_compile(
                data["title"], data["events"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SuggestzoomCompileTests(unittest.TestCase):
    def compile(self, **kw):
        kw.setdefault("decisions", decisions())
        kw.setdefault("background", background())
        kw.setdefault("captions", captions())
        return suggestzoom.suggestzoom_compile(
            "dawn-demo", events(), 14.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        req = self.compile()
        st = req["stats"]
        self.assertEqual(
            (st["events"], st["clicks"], st["keys"],
             st["frames"]), (15, 4, 5, 420))
        self.assertEqual(
            (st["suggestions"], st["accepted"],
             st["edited"], st["rejected"],
             st["pending"]), (5, 3, 1, 1, 0))
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["clamped_frames"], 0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["max_zoom_used"], 2.2)
        self.assertEqual(st["acceptance_rate"], 0.8)
        self.assertEqual(req["canvas"], [1920, 1080])
        self.assertEqual(req["content_rect"],
                         [85.333, 48.0, 1749.333, 984.0])
        first = req["suggestions"][0]
        self.assertEqual(
            (first["start_s"], first["end_s"],
             first["anchor_s"]), (0.8, 3.4, 1.2))
        self.assertEqual(
            req["suggestions"][3]["reasons"], ["typing"])

    def test_pending_by_default(self):
        req = self.compile(decisions=None)
        st = req["stats"]
        self.assertEqual(st["pending"], 5)
        self.assertTrue(st["no_active"])
        self.assertEqual(st["max_zoom_used"], 1.0)
        self.assertEqual(st["acceptance_rate"], 0.0)

    def test_rejected_never_zooms_edited_does(self):
        kw = {"decisions": decisions(),
              "background": background(),
              "captions": captions()}
        hit = suggestzoom.suggestzoom_at(
            "dawn-demo", events(), 14.0, 12.6, **kw)
        self.assertEqual(hit["zoom"], 1.0)
        self.assertIsNone(hit["segment_id"])
        edited = suggestzoom.suggestzoom_at(
            "dawn-demo", events(), 14.0, 6.0, **kw)
        self.assertEqual(edited["frame"], 180)
        self.assertEqual(edited["segment_id"], "sg-2")
        self.assertEqual(edited["status"], "edited")
        self.assertEqual(edited["zoom"], 2.2)
        self.assertEqual(edited["centre"], [1150.0, 450.0])
        self.assertEqual(edited["preset"], "16:9")

    def test_framing_presets(self):
        expected = {"16:9": [1920, 1080],
                    "9:16": [1080, 1920],
                    "1:1": [1080, 1080],
                    "4:5": [1080, 1350]}
        for preset, canvas in expected.items():
            req = self.compile(
                preset=preset,
                background={"kind": "colour",
                            "colours": ["#123456"]})
            self.assertEqual(req["canvas"], canvas)
            x, y, w, h = req["content_rect"]
            self.assertGreaterEqual(x, 48 - 0.01)
            self.assertGreaterEqual(y, 48 - 0.01)
            self.assertLessEqual(x + w, canvas[0] - 48 + 0.01)
            self.assertLessEqual(y + h, canvas[1] - 48 + 0.01)
            self.assertAlmostEqual(w / h, 1920 / 1080,
                                   places=2)
            self.assertGreater(
                req["stats"]["background_fraction"], 0)
            self.assertLess(
                req["stats"]["background_fraction"], 1)

    def test_background_kinds(self):
        for bg in (
                {"kind": "gradient",
                 "colours": ["#000000", "#ffffff"]},
                {"kind": "colour",
                 "colours": ["#123456"]},
                {"kind": "image",
                 "image": "dawn-wallpaper"}):
            req = self.compile(background=bg)
            self.assertEqual(req["background"]["kind"],
                             bg["kind"])
        for bg in (
                {"kind": "gradient",
                 "colours": ["#000000"]},
                {"kind": "colour", "colours": []},
                {"kind": "image"},
                {"kind": "blur"},
                None):
            with self.assertRaises(ValueError):
                self.compile(background=bg)

    def test_merged_suggestions(self):
        rows = [
            {"t_s": 1.0, "x": 700, "y": 420,
             "kind": "click", "label": "one"},
            {"t_s": 1.8, "x": 760, "y": 450,
             "kind": "click", "label": "two"}]
        req = suggestzoom.suggestzoom_compile(
            "merge", rows, 6.0,
            background=background())
        self.assertEqual(req["stats"]["suggestions"], 1)
        self.assertEqual(
            req["stats"]["merged_suggestions"], 1)
        self.assertEqual(req["suggestions"][0]["member_ids"],
                         ["ev-1", "ev-2"])

    def test_edited_overrides_and_list_decisions(self):
        req = self.compile(decisions=[
            {"id": "sg-1", "status": "edited",
             "zoom": 9.0, "target": [800, 500],
             "start_s": 0.5, "end_s": 3.0}])
        sg = req["suggestions"][0]
        self.assertTrue(sg["edited"])
        self.assertEqual(sg["zoom"], 4.0)
        self.assertEqual(sg["target"], [800.0, 500.0])
        self.assertEqual((sg["start_s"], sg["end_s"]),
                         (0.5, 3.0))
        with self.assertRaises(ValueError):
            self.compile(decisions={
                "sg-1": {"status": "edited",
                         "zoom": 0.5}})
        with self.assertRaises(ValueError):
            self.compile(decisions={
                "sg-1": {"status": "maybe"}})

    def test_at_out_of_range(self):
        kw = {"decisions": decisions(),
              "background": background()}
        for bad_t in (-1.0, 14.0, 99.0):
            with self.assertRaises(ValueError):
                suggestzoom.suggestzoom_at(
                    "dawn-demo", events(), 14.0, bad_t,
                    **kw)

    def test_crop_clamped_in_frame(self):
        for sample in self.compile()["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)

    def test_invalid_inputs(self):
        for args, kw in [
                (("", events(), 14.0),
                 {"background": background()}),
                (("t", events(), 0),
                 {"background": background()}),
                (("t", "nope", 14.0),
                 {"background": background()}),
                (("t", [{"t_s": 99, "x": 1, "y": 1}],
                  14.0), {"background": background()}),
                (("t", [{"t_s": 1, "x": 1, "y": 1,
                         "kind": "pinch"}], 14.0),
                 {"background": background()}),
                (("t", events(), 14.0),
                 {"background": background(),
                  "preset": "21:9"}),
                (("t", events(), 14.0),
                 {"background": background(),
                  "padding_px": 600}),
                (("t", events(), 14.0),
                 {"background": background(),
                  "lead_in_s": -1})]:
            with self.assertRaises(ValueError):
                suggestzoom.suggestzoom_compile(
                    *args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"decisions": decisions(),
              "background": background(),
              "captions": captions()}
        svg = suggestzoom.suggestzoom_svg_text(
            "dawn-demo", events(), 14.0, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = \
            suggestzoom.suggestzoom_chapters_text(
                "dawn-demo", events(), 14.0, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = \
            suggestzoom.suggestzoom_manifest_text(
                "dawn-demo", events(), 14.0, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = suggestzoom.suggestzoom_png_bytes(
            "dawn-demo", events(), 14.0, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class SuggestzoomGateTests(unittest.TestCase):
    def report(self, **over):
        return suggestzoom.suggestzoom_report(
            suggestzoom.suggestzoom_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["suggestzoom_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        rows = events()
        rows.insert(13, {"t_s": 13.0, "x": 2100,
                         "y": 540, "kind": "click",
                         "label": "off-frame"})
        report = self.report(licence="GPL-3.0",
                             events=rows)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 1)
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

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("suggestzoom-board-undeclared",
                      codes)
        self.assertIn("suggestzoom-status-unknown", codes)
        self.assertIn("suggestzoom-output-failed",
                      self.codes(status="failed"))

    def test_no_events_and_no_suggestions(self):
        self.assertIn("suggestzoom-no-events",
                      self.codes(events=[]))
        moves = [e for e in events()
                 if e["kind"] == "move"]
        self.assertIn("suggestzoom-no-suggestions",
                      self.codes(events=moves))

    def test_no_accepted_blocks(self):
        self.assertIn("suggestzoom-no-accepted",
                      self.codes(decisions={}))

    def test_unknown_decision_blocks(self):
        dec = decisions()
        dec["sg-99"] = {"status": "accepted"}
        self.assertIn("suggestzoom-unknown-decision",
                      self.codes(decisions=dec))

    def test_caption_coverage_blocks(self):
        self.assertIn("suggestzoom-caption-coverage",
                      self.codes(captions=[]))

    def test_warnings_pending_zoom_padding(self):
        codes = self.codes(
            decisions={"sg-1": {"status": "accepted"}},
            zoom=3.2, preset="9:16", padding_px=300)
        self.assertIn("suggestzoom-pending-many", codes)
        self.assertIn("suggestzoom-excessive-zoom", codes)
        self.assertIn("suggestzoom-heavy-padding", codes)
        self.assertIn(
            "suggestzoom-background-dominant", codes)
        dec = {"sg-1": {"status": "accepted"},
               "sg-2": {"status": "rejected"},
               "sg-3": {"status": "rejected"},
               "sg-4": {"status": "rejected"},
               "sg-5": {"status": "rejected"}}
        self.assertIn("suggestzoom-rejected-most",
                      self.codes(decisions=dec))

    def test_order_and_duplicate_warn(self):
        rows = events()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[-1]))
        req = suggestzoom.suggestzoom_compile(
            "dawn-demo", rows, 14.0,
            decisions=decisions(),
            background=background(),
            captions=captions())
        self.assertGreaterEqual(
            req["stats"]["out_of_order"], 1)
        self.assertGreaterEqual(
            req["stats"]["duplicate_times"], 1)
        codes = self.codes(events=rows)
        self.assertIn("suggestzoom-out-of-order", codes)
        self.assertIn("suggestzoom-duplicate-time", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                sha256="0" * 64)
        report = suggestzoom.suggestzoom_report(
            suggestzoom.suggestzoom_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("suggestzoom-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(e, label="") for e in events()]
        report = self.report(
            events=rows,
            accepted=[{"code": "suggestzoom-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["suggestzoom-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(e, label="") for e in events()]
        codes = self.codes(
            events=rows,
            accepted=[{"code": "suggestzoom-unlabelled"}])
        self.assertIn("suggestzoom-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            suggestzoom.suggestzoom_check(
                {"kind": "camkey"})
        cov = suggestzoom.suggestzoom_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(cov["guarantees"][2], "suggested")
        self.assertEqual(cov["guarantees"][3], "framed")
        text = suggestzoom.suggestzoom_text(
            suggestzoom.suggestzoom_plan(bundle()))
        self.assertIn("SHIPS", text)


class SuggestzoomRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 283)
        self.assertIn("film.suggestzoom", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "تكبير مقترح اقتراح قبول رفض تحرير إطار "
            "suggestzoom suggested accept reject edit "
            "framing preset")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.suggestzoom", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = suggestzoom.HANDLERS[
            "film.suggestzoom"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["suggestzoom_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = suggestzoom.HANDLERS[
            "film.suggestzoom"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.suggestzoom")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            suggestzoom.HANDLERS["film.suggestzoom"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/suggestzoom_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 234)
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
            report_sha(demo["suggestzoom_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["suggestzoom_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["suggestzoom_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["suggestzoom_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
