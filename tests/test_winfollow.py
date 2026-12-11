"""اختبارات بوابة film.winfollow (متابعة النافذة
النشطة، run 110).

نوافذ وتعليقات إثبات القلم الحي نفسها (عرض فجر:
محرر ومتصفح وطرفية ومعاينة تتبادل التركيز)؛
قاموس التقرير وهاشاته وSVG والفصول والبيان معاد
إنتاجها حرفيًا: الجيدة a1827a5a… والسيئة
c26623df… (خطآن وثلاثة تحذيرات) والتحذيرية
fcd4435e… (نوافذ بلا عناوين). PNG الخام
133d3668… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, winfollow

PEN_GOOD_SHA = ("a1827a5aed06d57bebbdc909c80c87f5d"
                "93e3fb2e06194fdb9475695fd9fecbd")
PEN_BAD_SHA = ("c26623dff4db8d712c727ebbfe14c332c"
               "258eeb3a43a2918272b7e0fc76b4e4e")
PEN_WARN_SHA = ("fcd4435ead1789e59c740050e70609971"
                "7f8968013c0489a6f5fbb0923d2542e")
PEN_COMPILE_SHA = ("a1ff6d8de69b95209a09c7609004539"
                   "08792dbf883b4865c926e75b9f582419a")
PEN_BAD_FACTS_SHA = ("1cd2d612e8a94d95726e6424436c92e"
                     "d34fb10cc7e5dc594df7dd946de50237f")
PEN_WARN_FACTS_SHA = ("5304e64bfc024553e4e7933470abbc"
                      "72984f06e1c53b236f3f7522ae5ff3d65f")
PEN_SVG_SHA = ("a4aa965d0aeee7cf31c88bda2e04493be0"
               "11716c06543ecce03f59714417be2f")
PEN_CHAPTERS_SHA = ("dcb9fbb8600448b16122823ed248fdd"
                    "ff0e0d8315b709ec37c242da54b1f104e")
PEN_MANIFEST_SHA = ("7a97d3d17b119022d10ffeb9dc1a6643"
                    "9e63e023c5740b6f54d5c6108a32e7ca")
PNG_SHA = ("133d3668914c60a127b4bc8ceaa59c2215e33e"
           "4e4e1d1692d9946b903ad9ddc1")


def windows():
    return [
        {"id": "editor", "app": "Code",
         "label": "Code editor", "start_s": 0,
         "end_s": 4, "rect": [240, 140, 1100, 760],
         "z": 1},
        {"id": "browser", "app": "Browser",
         "label": "Docs browser", "start_s": 4,
         "end_s": 8, "rect": [520, 180, 1180, 720],
         "z": 1},
        {"id": "terminal", "app": "Terminal",
         "label": "Build terminal", "start_s": 8,
         "end_s": 11, "rect": [300, 420, 900, 520],
         "z": 1},
        {"id": "preview", "app": "Preview",
         "label": "Film preview", "start_s": 11,
         "end_s": 14, "rect": [620, 120, 980, 800],
         "z": 1}]


def captions():
    return [
        {"start_s": 0, "end_s": 7,
         "text": "follow the active window"},
        {"start_s": 7, "end_s": 14,
         "text": "frame each focus switch"}]


KWARGS = ("fps", "width", "height", "max_zoom",
          "padding_px", "transition_s", "captions")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "Apache-2.0",
            "title": "dawn-demo",
            "windows": windows(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "max_zoom": 2.2, "padding_px": 48,
            "transition_s": 0.45,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            winfollow.winfollow_compile(
                data["title"], data["windows"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_windows():
    rows = windows()
    rows[1] = dict(rows[1], end_s=13)
    rows[2] = dict(rows[2], start_s=13, end_s=13.5)
    rows[3] = dict(rows[3], start_s=13.5,
                   rect=[1500, 120, 980, 800])
    return rows


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class WinfollowCompileTests(unittest.TestCase):
    def compile(self, rows=None, **kw):
        kw.setdefault("captions", captions())
        return winfollow.winfollow_compile(
            "dawn-demo",
            windows() if rows is None else rows,
            14.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        req = self.compile()
        st = req["stats"]
        self.assertEqual(
            (st["windows"], st["segments"],
             st["switches"], st["frames"]),
            (4, 4, 3, 420))
        self.assertEqual(st["apps"],
                         ["Browser", "Code",
                          "Preview", "Terminal"])
        self.assertEqual(st["follow_coverage"], 1.0)
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["clamped_frames"], 0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["max_zoom_used"], 1.753247)
        self.assertEqual(st["min_dwell_s"], 3.0)
        self.assertEqual(st["mean_dwell_s"], 3.5)

    def test_at_focus_switch(self):
        hit = winfollow.winfollow_at(
            "dawn-demo", windows(), 14.0, 9.5,
            captions=captions())
        self.assertEqual(hit["frame"], 285)
        self.assertEqual(hit["window_id"], "terminal")
        self.assertEqual(hit["segment_id"], "seg-3")
        self.assertEqual(hit["zoom"], 1.753247)
        self.assertEqual(hit["centre"], [750.0, 680.0])
        first = winfollow.winfollow_at(
            "dawn-demo", windows(), 14.0, 2.0,
            captions=captions())
        self.assertEqual(first["window_id"], "editor")
        self.assertEqual(first["segment_id"], "seg-1")

    def test_at_out_of_range(self):
        for bad_t in (-1.0, 14.0, 99.0):
            with self.assertRaises(ValueError):
                winfollow.winfollow_at(
                    "dawn-demo", windows(), 14.0, bad_t)

    def test_overlap_shadowed_by_z(self):
        rows = windows()
        rows.append(
            {"id": "palette", "app": "Code",
             "label": "Command palette", "start_s": 1,
             "end_s": 2, "rect": [700, 300, 520, 300],
             "z": 5})
        req = self.compile(rows)
        self.assertEqual(req["stats"]["shadowed"],
                         ["editor"])
        self.assertGreater(req["stats"]["overlap_s"],
                           0.9)
        hit = winfollow.winfollow_at(
            "dawn-demo", rows, 14.0, 1.5,
            captions=captions())
        self.assertEqual(hit["window_id"], "palette")

    def test_minimized_never_follows(self):
        rows = windows()
        rows[1] = dict(rows[1], minimized=True)
        req = self.compile(rows)
        self.assertEqual(req["stats"]["minimized"],
                         ["browser"])
        self.assertGreater(req["stats"]["gap_s"], 3.9)
        hit = winfollow.winfollow_at(
            "dawn-demo", rows, 14.0, 6.0,
            captions=captions())
        self.assertIsNone(hit["window_id"])
        self.assertEqual(hit["zoom"], 1.0)
        self.assertEqual(hit["centre"], [960.0, 540.0])

    def test_fullscreen_holds_frame(self):
        rows = windows()
        rows[3] = dict(rows[3], fullscreen=True,
                       rect=[0, 0, 1920, 1080])
        req = self.compile(rows)
        self.assertEqual(req["stats"]["fullscreen"],
                         ["preview"])
        hit = winfollow.winfollow_at(
            "dawn-demo", rows, 14.0, 13.0,
            captions=captions())
        self.assertEqual(hit["zoom"], 1.0)
        self.assertEqual(hit["centre"], [960.0, 540.0])
        self.assertEqual(hit["crop"],
                         [0.0, 0.0, 1920.0, 1080.0])

    def test_gap_and_empty(self):
        req = self.compile(windows()[:1])
        self.assertEqual(req["stats"]["gap_s"], 10.0)
        self.assertEqual(
            req["stats"]["longest_gap_s"], 10.0)
        self.assertEqual(req["stats"]["segments"], 1)
        empty = self.compile([])
        self.assertTrue(empty["stats"]["no_windows"])
        self.assertTrue(empty["stats"]["no_followed"])
        self.assertEqual(
            empty["stats"]["follow_coverage"], 0.0)
        self.assertEqual(empty["stats"]["max_zoom_used"],
                         1.0)

    def test_duplicate_and_order_stats(self):
        rows = windows()
        rows[1] = dict(rows[1], id="editor")
        rows[2], rows[3] = rows[3], rows[2]
        rows.append(dict(rows[0], id="extra"))
        st = self.compile(rows)["stats"]
        self.assertEqual(st["duplicate_ids"], ["editor"])
        self.assertGreaterEqual(st["out_of_order"], 1)
        self.assertGreaterEqual(st["duplicate_starts"], 1)

    def test_small_and_rapid_stats(self):
        rows = windows()
        rows[0] = dict(rows[0], rect=[240, 140, 300, 180])
        rows[1] = dict(rows[1], start_s=4, end_s=4.5)
        rows[2] = dict(rows[2], start_s=4.5)
        st = self.compile(rows)["stats"]
        self.assertEqual(st["small_windows"], ["editor"])
        self.assertIn("seg-2", st["rapid_switches"])

    def test_crop_clamped_and_fit_capped(self):
        for sample in self.compile()["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)
        rows = [{"id": "tiny", "app": "Code",
                 "label": "Tiny", "start_s": 0,
                 "end_s": 14, "rect": [900, 500, 120, 90],
                 "z": 1}]
        req = self.compile(rows)
        self.assertEqual(req["windows"][0]["fit_zoom"],
                         2.2)

    def test_invalid_inputs(self):
        for args, kw in [
                (("", windows(), 14.0), {}),
                (("t", windows(), 0), {}),
                (("t", "nope", 14.0), {}),
                (("t", [{"start_s": 0, "end_s": 99,
                         "rect": [0, 0, 10, 10]}], 14.0),
                 {}),
                (("t", [{"start_s": 0, "end_s": 1}],
                  14.0), {}),
                (("t", [{"start_s": 0, "end_s": 1,
                         "rect": [0, 0, 0, 10]}], 14.0),
                 {}),
                (("t", windows(), 14.0),
                 {"max_zoom": 0.5}),
                (("t", windows(), 14.0),
                 {"padding_px": -1}),
                (("t", windows(), 14.0),
                 {"transition_s": -0.1})]:
            with self.assertRaises(ValueError):
                winfollow.winfollow_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"captions": captions()}
        svg = winfollow.winfollow_svg_text(
            "dawn-demo", windows(), 14.0, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = winfollow.winfollow_chapters_text(
            "dawn-demo", windows(), 14.0, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = winfollow.winfollow_manifest_text(
            "dawn-demo", windows(), 14.0, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = winfollow.winfollow_png_bytes(
            "dawn-demo", windows(), 14.0, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class WinfollowGateTests(unittest.TestCase):
    def report(self, **over):
        return winfollow.winfollow_report(
            winfollow.winfollow_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["winfollow_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        report = self.report(licence="GPL-3.0",
                             windows=bad_windows())
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 3)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("winfollow-licence", codes)
        self.assertIn("winfollow-window-outside", codes)
        self.assertIn("winfollow-rapid-switch", codes)

    def test_warn_pen_sha(self):
        rows = [dict(w, label="") for w in windows()]
        report = self.report(windows=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_WARN_SHA)

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("winfollow-board-undeclared",
                      codes)
        self.assertIn("winfollow-status-unknown", codes)
        self.assertIn("winfollow-output-failed",
                      self.codes(status="failed"))

    def test_no_windows_and_no_followed(self):
        self.assertIn("winfollow-no-windows",
                      self.codes(windows=[]))
        rows = [dict(w, minimized=True)
                for w in windows()]
        self.assertIn("winfollow-no-followed",
                      self.codes(windows=rows))

    def test_duplicate_id_blocks(self):
        rows = windows()
        rows[1] = dict(rows[1], id="editor")
        self.assertIn("winfollow-duplicate-id",
                      self.codes(windows=rows))

    def test_caption_coverage_blocks(self):
        self.assertIn("winfollow-caption-coverage",
                      self.codes(captions=[]))

    def test_invalid_input_blocks(self):
        codes = self.codes(windows=[{"start_s": 0}])
        self.assertIn("winfollow-invalid-input", codes)

    def test_warnings_overlap_minimized_small(self):
        rows = windows()
        rows.append(
            {"id": "palette", "app": "Code",
             "label": "Palette", "start_s": 1,
             "end_s": 2, "rect": [700, 300, 300, 180],
             "z": 5})
        rows[3] = dict(rows[3], minimized=True)
        codes = self.codes(windows=rows, max_zoom=3.2)
        self.assertIn("winfollow-overlap", codes)
        self.assertIn("winfollow-minimized", codes)
        self.assertIn("winfollow-small-window", codes)
        self.assertIn("winfollow-excessive-zoom", codes)

    def test_warnings_gap_and_fast_caption(self):
        codes = self.codes(
            windows=windows()[:1],
            captions=[{"start_s": 0, "end_s": 1,
                       "text": "one two three four "
                               "five six"}])
        self.assertIn("winfollow-idle-gap", codes)
        self.assertIn("winfollow-fast-caption", codes)

    def test_order_and_duplicate_warn(self):
        rows = windows()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[0], id="extra"))
        codes = self.codes(windows=rows)
        self.assertIn("winfollow-out-of-order", codes)
        self.assertIn("winfollow-duplicate-start",
                      codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = winfollow.winfollow_report(
            winfollow.winfollow_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("winfollow-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(w, label="") for w in windows()]
        report = self.report(
            windows=rows,
            accepted=[{"code": "winfollow-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["winfollow-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(w, label="") for w in windows()]
        codes = self.codes(
            windows=rows,
            accepted=[{"code": "winfollow-unlabelled"}])
        self.assertIn("winfollow-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            winfollow.winfollow_check({"kind": "camkey"})
        cov = winfollow.winfollow_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(cov["guarantees"][2],
                         "followed")
        self.assertEqual(cov["guarantees"][3], "framed")
        text = winfollow.winfollow_text(
            winfollow.winfollow_plan(bundle()))
        self.assertIn("SHIPS", text)


class WinfollowRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 286)
        self.assertIn("film.winfollow", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "نافذة نشطة متابعة تركيز تبديل مصغرة "
            "ملء الشاشة winfollow active window "
            "follow focus switch minimized fullscreen "
            "z-order")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.winfollow", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = winfollow.HANDLERS["film.winfollow"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["winfollow_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = winfollow.HANDLERS["film.winfollow"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.winfollow")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            winfollow.HANDLERS["film.winfollow"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/winfollow_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 235)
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
            report_sha(demo["winfollow_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["winfollow_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["winfollow_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["winfollow_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
