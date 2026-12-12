"""اختبارات بوابة film.stylecut (تحرير بأسلوب متعلَّم).

مقطع إثبات القلم الحي نفسه (stylecut-demo: ستة
مقاطع يبقى منها s1 وs3 وsil2 وs4 ويُحذف sil1
وs2، ستة تعليقات، مدة خارجة 10.5، ملف أسلوب
clean بعتبة 0.7 وزوم 1.3)؛ حقائق الإثبات معاد
إنتاجها بالهاش: التجميع والجيدة والسيئة (رخصة
MIT وقائمة بقاء فيها المأخذ المبكر) وSVG والبيان
وتصدير JSON/CSV ولوحة PNG كلها مطابقة لتشغيل
وحدة القلم وملف لوحته المنشور. التحذيرية خاصة
بالوردة (تحرير بلا زوم؛ القلم لا تحذير عنده)
وموثّقة. عدّاد HANDLERS لا يوضع هنا — الوالد
يحدّث العدّادات مركزيًا بعد الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import stylecut

GOOD_SHA = "32fcfb3ed9865b0bb6e4573d72efd99d3ee8abf0251f62d8c82d84c6081f02a3"
BAD_SHA = "e55410691c654cdac40bfd9c1486b6f2d3a51aacd6613dbae561d39f5e88e3d5"
WARN_SHA = "ebbddee31cb9383bbdb26766b0b00de26552992365443ad3d44d0a759f0f2ec4"
COMPILE_SHA = "157def0388b27658a5d38eab0eae29c34dcebb65664e7c8cc6609b2c7697b6ff"
SVG_SHA = "08475519"
MANIFEST_SHA = "bf6ebbd2"
EXPORT_JSON_SHA = "97035f8a"
EXPORT_CSV_SHA = "0c10a0cc"
PNG_SHA = "72d3a3e28154857ca4b4dba314758a2cc08a531772c50447df3f2369498f4efa"


def segments():
    return [
        {"id": "s1", "start": 0.0, "end": 2.0,
         "kind": "speech", "line": "intro"},
        {"id": "sil1", "start": 2.0, "end": 3.0,
         "kind": "silence", "line": ""},
        {"id": "s2", "start": 3.0, "end": 5.0,
         "kind": "speech", "line": "point1"},
        {"id": "s3", "start": 5.0, "end": 7.0,
         "kind": "speech", "line": "point1"},
        {"id": "sil2", "start": 7.0, "end": 7.4,
         "kind": "silence", "line": ""},
        {"id": "s4", "start": 7.4, "end": 10.0,
         "kind": "speech", "line": "close"}]


def words():
    return [
        {"text": "hello", "segment": "s1",
         "start": 0.0, "end": 0.5},
        {"text": "world", "segment": "s1",
         "start": 0.5, "end": 1.0},
        {"text": "um", "segment": "s2",
         "start": 3.0, "end": 3.5},
        {"text": "first", "segment": "s3",
         "start": 5.0, "end": 5.5},
        {"text": "point", "segment": "s3",
         "start": 5.5, "end": 6.0},
        {"text": "thanks", "segment": "s4",
         "start": 7.4, "end": 8.0},
        {"text": "follow", "segment": "s4",
         "start": 9.0, "end": 9.5}]


def history():
    return [
        {"silence_min": 0.6, "zoom_scale": 1.25,
         "caption_style": "clean", "min_zoom_gap": 4.0},
        {"silence_min": 0.8, "zoom_scale": 1.35,
         "caption_style": "clean", "min_zoom_gap": 6.0},
        {"silence_min": 0.7, "zoom_scale": 1.3,
         "caption_style": "bounce", "min_zoom_gap": 5.0}]


def edit(**over):
    data = {
        "history": history(),
        "profile": {"silence_min": 0.7, "zoom_scale": 1.3,
                    "caption_style": "clean",
                    "min_zoom_gap": 5.0},
        "kept": ["s1", "s3", "sil2", "s4"],
        "output_duration": 10.5,
        "caption_style": "clean",
        "captions": stylecut.stylecut_caption_times(
            segments(), words(), 0.7, 1.5),
        "zooms": [{"start": 2.0, "end": 3.0, "scale": 1.3},
                  {"start": 7.0, "end": 8.0, "scale": 1.3}],
        "cards": [{"label": "intro", "at_word": 0},
                  {"label": "point", "at_word": 2},
                  {"label": "thanks", "at_word": 4}],
        "bookends": {
            "opening": {"title": "My Reel",
                        "duration": 1.5},
            "outro": {"cta": "like+follow",
                      "duration": 2.0}},
        "tools": [
            {"name": "renderer", "licence": "Apache-2.0",
             "local": True, "paid": False},
            {"name": "transcriber", "licence": "MIT",
             "local": True, "paid": False}]}
    data.update(over)
    return data


def bundle(**over):
    data = {"board": {"name": "stylecut-demo"},
            "licence": "contract-only",
            "title": "stylecut-demo",
            "segments": segments(), "words": words(),
            "edit": edit(), "status": "completed",
            "accepted": []}
    data.update(over)
    data["rendered"] = stylecut.stylecut_compile(
        data["title"], data["segments"], data["words"],
        data["edit"])
    return data


def compile_args():
    return ("stylecut-demo", segments(), words(), edit())


def report_of(data):
    return stylecut.stylecut_report(
        stylecut.stylecut_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class StylecutCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = stylecut.stylecut_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["kept"],
                         ["s1", "s3", "sil2", "s4"])
        self.assertEqual(out["stats"]["dropped"],
                         ["sil1", "s2"])
        self.assertEqual(out["stats"]["captions"], 6)
        self.assertTrue(out["stats"]["edit_ready"])

    def test_units(self):
        kept, dropped = stylecut.stylecut_kept_segments(
            segments(), 0.7)
        self.assertEqual(kept, ["s1", "s3", "sil2", "s4"])
        self.assertEqual(dropped, ["sil1", "s2"])
        profile = stylecut.stylecut_profile_from_history(
            history())
        self.assertEqual(profile, {
            "silence_min": 0.7, "zoom_scale": 1.3,
            "caption_style": "clean", "min_zoom_gap": 5.0})
        caps = stylecut.stylecut_caption_times(
            segments(), words(), 0.7, 1.5)
        self.assertEqual([c["text"] for c in caps], [
            "hello", "world", "first", "point",
            "thanks", "follow"])
        self.assertEqual(caps[2]["start"], 3.5)
        self.assertEqual(caps[-1]["start"], 7.5)

    def test_exports_proof(self):
        cases = (
            (stylecut.stylecut_svg_text, SVG_SHA),
            (stylecut.stylecut_manifest_text, MANIFEST_SHA),
            (stylecut.stylecut_export_json_text,
             EXPORT_JSON_SHA),
            (stylecut.stylecut_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = stylecut.stylecut_png_bytes(*compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            stylecut.stylecut_compile("", segments())
        with self.assertRaises(ValueError):
            stylecut.stylecut_compile("x", [])
        with self.assertRaises(ValueError):
            stylecut.stylecut_compile(
                "x", segments(), width=100, height=100)

    def test_deepcopy_isolation(self):
        segs = segments()
        snapshot = copy.deepcopy(segs)
        stylecut.stylecut_compile(
            "stylecut-demo", segs, words(), edit())
        self.assertEqual(segs, snapshot)


class StylecutGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["stylecut_ready"])

        bad = report_of(bundle(
            licence="MIT",
            edit=edit(kept=["s1", "s2", "s3", "sil2",
                            "s4"])))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(edit=edit(zooms=[])))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("stylecut-no-zooms", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_cuts_and_captions_block(self):
        rep = report_of(bundle(edit=edit(
            kept=["s1", "s2", "s3", "sil2", "s4"])))
        self.assertIn("stylecut-cuts", rep["by_code"])
        caps = stylecut.stylecut_caption_times(
            segments(), words(), 0.7, 1.5)
        caps[0]["start"] = 0.0
        rep = report_of(bundle(edit=edit(captions=caps)))
        self.assertIn("stylecut-captions", rep["by_code"])
        rep = report_of(bundle(licence="MIT"))
        self.assertIn("stylecut-licence", rep["by_code"])

    def test_style_and_local_block(self):
        rep = report_of(bundle(edit=edit(profile={
            "silence_min": 0.3, "zoom_scale": 1.3,
            "caption_style": "clean", "min_zoom_gap": 5.0})))
        self.assertIn("stylecut-style", rep["by_code"])
        rep = report_of(bundle(edit=edit(tools=[
            {"name": "cloud", "licence": "MIT",
             "local": False, "paid": True}])))
        self.assertIn("stylecut-local", rep["by_code"])

    def test_zooms_cards_bookends_block(self):
        rep = report_of(bundle(edit=edit(zooms=[
            {"start": 2.0, "end": 3.0, "scale": 1.3},
            {"start": 4.0, "end": 5.0, "scale": 1.3}])))
        self.assertIn("stylecut-zooms", rep["by_code"])
        rep = report_of(bundle(edit=edit(cards=[
            {"label": "b", "at_word": 3},
            {"label": "a", "at_word": 1}])))
        self.assertIn("stylecut-cards", rep["by_code"])
        rep = report_of(bundle(edit=edit(bookends={
            "opening": {"title": "", "duration": 1.5},
            "outro": {"cta": "subscribe",
                      "duration": 2.0}})))
        self.assertIn("stylecut-bookends", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("stylecut-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["stylecut_verified"])

    def test_accepted_waiver(self):
        data = bundle(edit=edit(zooms=[]))
        data["accepted"] = [{
            "code": "stylecut-no-zooms",
            "reason": "flat edit accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "stylecut-no-zooms"}]
        rep = report_of(data)
        self.assertIn("stylecut-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = stylecut.stylecut_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "declared", "cuts", "captions", "zooms",
            "cards", "bookends", "style", "local",
            "rendered", "ship"])

    def test_text_and_check(self):
        plan = stylecut.stylecut_plan(bundle())
        check = stylecut.stylecut_check(plan)
        self.assertTrue(check["ok"])
        text = stylecut.stylecut_text(plan)
        self.assertIn("stylecut_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            stylecut.stylecut_check({})
        self.assertEqual(str(ctx.exception),
                         "not a stylecut_plan dict")

    def test_handler_measure_and_declared(self):
        handler = stylecut.HANDLERS["film.stylecut"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["stylecut_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = stylecut.HANDLERS["film.stylecut"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class StylecutRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (359 بعد الشرائح).
        self.assertIn("film.stylecut", stylecut.HANDLERS)
        self.assertIn("film.stylecut", stylecut.INFO)

    def test_factory_binding(self):
        self.assertEqual(stylecut.stylecut_check.__name__,
                         "stylecut_check")
        self.assertEqual(
            stylecut.stylecut_check.__module__,
            "white_rose.stylecut")
        self.assertIn("stylecut_plan",
                      stylecut.stylecut_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/stylecut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 359)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["stylecut_success"]),
                         GOOD_SHA)
        self.assertEqual(
            report_sha(demo["stylecut_warnings"]), WARN_SHA)
        self.assertEqual(report_sha(demo["stylecut_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
