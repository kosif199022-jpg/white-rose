"""اختبارات بوابة film.a11ytarget (الأهداف
المسمّاة بإمكانية الوصول، run 104).

شجرة عناصر ونيّات وتعليقات إثبات القلم الحي
نفسها (عرض فجر: بحث وتصدير وتعليق ونشر)؛ قاموس
التقرير وهاشاته وSVG والفصول والبيان معاد
إنتاجها حرفيًا: الجيدة c576375d… والسيئة
b949fe68… (خطآن) والتحذيرية 86d183c0… (نيّات
بلا عناوين). PNG الخام a47bf00c… وورقة القلم
المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import a11ytarget, core

PEN_GOOD_SHA = ("c576375d57a1863ab557847364f37171b"
                "37b39033e202b6c288fc32d579b9055")
PEN_BAD_SHA = ("b949fe687ed908ca18f63feb5a69328db"
               "4bad5294ed48274d3096fe8aec9555e")
PEN_WARN_SHA = ("86d183c07abcdbc9b26ad0f99c6ca619f"
                "56c8192c05f4a8bd849ec0c5f2ff5a2")
PEN_COMPILE_SHA = ("b8ba66d2804f39aacee9d536abe60e2"
                   "587bdc4621cd2280fea09ef715aed012a")
PEN_BAD_FACTS_SHA = ("fd785ad8034fb604841b611ef1555d"
                     "2bfe1d91e935478d75be34d1595cb3055e")
PEN_WARN_FACTS_SHA = ("22f16b9bded581d612b40a409f7782"
                      "ef42d3a74f9e4a28b3ab3c9873c6523f65")
PEN_SVG_SHA = ("adb30d71fcbc3174513e2233cbc0b9b74f"
               "97801df72c074c803548b920c9b05e")
PEN_CHAPTERS_SHA = ("2315fb37c1d3120f7e39dfe5df7dea1"
                    "7000020786608de6a077e327d57b9da88")
PEN_MANIFEST_SHA = ("eaeaeb82adfeeb525fd60aa6771fdab"
                    "7bedfe7cee89f78433a83ba47b69022df")
PNG_SHA = ("a47bf00c4e941b7dbb18ef866cee710cb640a"
           "42ea13cd8389b8679ab9ebf8388")

ELEMENT_ROWS = [
    ("Search", "textbox", [240, 180, 520, 72],
     "aria-label"),
    ("Export", "button", [1240, 300, 320, 80],
     "text"),
    ("Caption", "textbox", [420, 640, 640, 96],
     "aria-labelledby"),
    ("Publish", "button", [1380, 760, 340, 88],
     "text"),
    ("Settings", "button", [1680, 120, 120, 64],
     "aria-label")]

INTENT_ROWS = [
    (1.0, "Search", "textbox", "click",
     "open search"),
    (4.0, "Export", "button", "click",
     "export the reel"),
    (7.0, "Caption", "", "type",
     "type the caption"),
    (10.0, "Publish", "button", "hover",
     "check publish"),
    (12.5, "Publish", "button", "click",
     "publish now")]


def elements():
    return [{"name": name, "role": role,
             "rect": list(rect),
             "label_source": source}
            for name, role, rect, source
            in ELEMENT_ROWS]


def intents():
    return [{"t_s": t, "target": target,
             "role": role, "action": action,
             "caption": caption}
            for t, target, role, action, caption
            in INTENT_ROWS]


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
            "elements": elements(),
            "intents": intents(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "pad_px": 260, "max_zoom": 2.4,
            "transition_s": 0.8, "hold_s": 1.2,
            "min_target_px": 24,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            a11ytarget.a11ytarget_compile(
                data["title"], data["elements"],
                data["intents"], data["duration_s"],
                fps=data["fps"], width=data["width"],
                height=data["height"],
                pad_px=data["pad_px"],
                max_zoom=data["max_zoom"],
                transition_s=data["transition_s"],
                hold_s=data["hold_s"],
                min_target_px=data["min_target_px"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class A11ytargetCompileTests(unittest.TestCase):
    def compile(self, **kw):
        kw.setdefault("captions", captions())
        return a11ytarget.a11ytarget_compile(
            "dawn-demo", elements(), intents(),
            14.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["elements"], st["intents"],
             st["resolved"], st["frames"]),
            (5, 5, 5, 420))
        self.assertEqual(st["ambiguous"], [])
        self.assertEqual(st["unresolved"], [])
        self.assertEqual(st["actions"],
                         {"click": 3, "type": 1,
                          "hover": 1})
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertAlmostEqual(st["max_zoom_used"],
                               1.824324)

    def test_segment_targets(self):
        targets = [s["target"]
                   for s in self.compile()["segments"]]
        self.assertEqual(
            targets, ["Search", "Export", "Caption",
                      "Publish", "Publish"])

    def test_at(self):
        at = a11ytarget.a11ytarget_at(
            "dawn-demo", elements(), intents(),
            14.0, 4.5, captions=captions())
        self.assertEqual(at["frame"], 135)
        self.assertEqual(at["target"], "Export")
        self.assertEqual(at["segment"], "seg-2")
        self.assertEqual(at["zoom"], 1.8)
        self.assertEqual(at["centre"],
                         [1386.667, 340.0])

    def test_at_gap_and_out_of_range(self):
        gap = a11ytarget.a11ytarget_at(
            "dawn-demo", elements(), intents(),
            14.0, 3.0, captions=captions())
        self.assertIsNone(gap["target"])
        self.assertLess(gap["zoom"], 1.2)
        for bad_t in (-1.0, 14.0, 99.0):
            with self.assertRaises(ValueError):
                a11ytarget.a11ytarget_at(
                    "dawn-demo", elements(), intents(),
                    14.0, bad_t)

    def test_role_disambiguates(self):
        els = elements() + [
            {"name": "Publish", "role": "link",
             "rect": [240, 880, 200, 56],
             "label_source": "text"}]
        req = a11ytarget.a11ytarget_compile(
            "dawn-demo", els, intents(), 14.0,
            captions=captions())
        self.assertEqual(req["stats"]["resolved"], 5)
        self.assertEqual(
            req["stats"]["duplicate_names"],
            ["Publish"])

    def test_ambiguous_without_role(self):
        els = elements() + [
            {"name": "Publish", "role": "link",
             "rect": [240, 880, 200, 56],
             "label_source": "text"}]
        rows = intents()
        rows[3]["role"] = ""
        req = a11ytarget.a11ytarget_compile(
            "dawn-demo", els, rows, 14.0,
            captions=captions())
        self.assertEqual(req["stats"]["ambiguous"],
                         ["in-4"])
        self.assertEqual(
            req["declared_intents"][3]["match_ids"],
            ["el-4", "el-6"])

    def test_disabled_and_hidden_named(self):
        els = elements()
        els[1]["enabled"] = False
        els[3]["visible"] = False
        req = a11ytarget.a11ytarget_compile(
            "dawn-demo", els, intents(), 14.0,
            captions=captions())
        self.assertEqual(
            req["stats"]["disabled_targets"],
            ["in-2", "in-4", "in-5"])

    def test_crop_clamped(self):
        for sample in self.compile()["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)
            self.assertAlmostEqual(w / h, 1920 / 1080,
                                   delta=1e-3)

    def test_invalid_inputs(self):
        for args, kw in [
                (("", elements(), intents(), 14.0), {}),
                (("t", elements(), intents(), 0), {}),
                (("t", "nope", intents(), 14.0), {}),
                (("t", [{"name": "X",
                         "role": "button"}],
                  intents(), 14.0), {}),
                (("t", elements(),
                  [{"t_s": 99, "target": "Export"}],
                  14.0), {}),
                (("t", elements(),
                  [{"t_s": 1, "target": "Export",
                    "action": "scroll"}], 14.0), {}),
                (("t", elements(), intents(), 14.0),
                 {"max_zoom": 0.5})]:
            with self.assertRaises(ValueError):
                a11ytarget.a11ytarget_compile(
                    *args, **kw)

    def test_svg_chapters_manifest_png(self):
        svg = a11ytarget.a11ytarget_svg_text(
            "dawn-demo", elements(), intents(),
            14.0, captions=captions())
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = a11ytarget.a11ytarget_chapters_text(
            "dawn-demo", elements(), intents(),
            14.0, captions=captions())
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = a11ytarget.a11ytarget_manifest_text(
            "dawn-demo", elements(), intents(),
            14.0, captions=captions())
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = a11ytarget.a11ytarget_png_bytes(
            "dawn-demo", elements(), intents(),
            14.0, captions=captions())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class A11ytargetGateTests(unittest.TestCase):
    def report(self, **over):
        return a11ytarget.a11ytarget_report(
            a11ytarget.a11ytarget_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"]
                for f in self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["a11ytarget_ready"])
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        rows = intents() + [
            {"t_s": 13.0, "target": "Delete",
             "role": "button", "action": "click",
             "caption": "delete it"}]
        report = self.report(licence="GPL-3.0",
                             intents=rows)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)

    def test_warn_pen_sha(self):
        rows = [dict(i, caption="") for i in intents()]
        report = self.report(intents=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)

    def test_board_and_status(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("a11ytarget-board-undeclared",
                      codes)
        self.assertIn("a11ytarget-status-unknown",
                      codes)

    def test_failed_status(self):
        self.assertIn("a11ytarget-output-failed",
                      self.codes(status="failed"))

    def test_no_elements_no_intents(self):
        codes = self.codes(elements=[])
        self.assertIn("a11ytarget-no-elements", codes)
        self.assertIn("a11ytarget-unresolved", codes)
        self.assertIn("a11ytarget-no-intents",
                      self.codes(intents=[]))

    def test_ambiguous_and_duplicate_codes(self):
        els = elements() + [
            {"name": "Publish", "role": "link",
             "rect": [240, 880, 200, 56],
             "label_source": "text"}]
        rows = intents()
        rows[3]["role"] = ""
        codes = self.codes(elements=els, intents=rows)
        self.assertIn("a11ytarget-ambiguous", codes)
        self.assertIn("a11ytarget-duplicate-name",
                      codes)

    def test_disabled_target_code(self):
        els = elements()
        els[1]["enabled"] = False
        self.assertIn("a11ytarget-disabled-target",
                      self.codes(elements=els))

    def test_small_target_warns(self):
        els = elements() + [
            {"name": "Close", "role": "button",
             "rect": [60, 60, 18, 18],
             "label_source": "aria-label"}]
        report = self.report(elements=els)
        self.assertTrue(report["ok"])
        self.assertIn(
            "a11ytarget-small-target",
            {f["code"] for f in report["findings"]})

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                frames=1)
        report = a11ytarget.a11ytarget_report(
            a11ytarget.a11ytarget_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("a11ytarget-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(i, caption="") for i in intents()]
        report = self.report(
            intents=rows,
            accepted=[{"code": "a11ytarget-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["a11ytarget-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(i, caption="") for i in intents()]
        codes = self.codes(
            intents=rows,
            accepted=[{"code": "a11ytarget-unlabelled"}])
        self.assertIn("a11ytarget-accept-no-reason",
                      codes)

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            a11ytarget.a11ytarget_check(
                {"kind": "edgesettle"})

    def test_coverage_six(self):
        cov = a11ytarget.a11ytarget_coverage()
        self.assertEqual((cov["total"],
                          cov["enforced"]), (6, 6))
        self.assertEqual(cov["guarantees"][2],
                         "resolved")

    def test_text(self):
        text = a11ytarget.a11ytarget_text(
            a11ytarget.a11ytarget_plan(bundle()))
        self.assertIn("SHIPS", text)


class A11ytargetRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 282)
        self.assertIn("film.a11ytarget", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "هدف إمكانية الوصول بالاسم والدور شجرة "
            "عناصر a11ytarget accessibility target")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.a11ytarget", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = a11ytarget.HANDLERS["film.a11ytarget"](
            data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["a11ytarget_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = a11ytarget.HANDLERS["film.a11ytarget"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.a11ytarget")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            a11ytarget.HANDLERS["film.a11ytarget"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/a11ytarget_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 231)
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
            report_sha(demo["a11ytarget_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["a11ytarget_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["a11ytarget_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["a11ytarget_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
