"""اختبارات بوابة film.subloom (ترجمة ثنائية اللغة).

مقطع إثبات القلم الحي نفسه (subloom-demo: ثلاث
إشارات ja->en بمتكلمين hana وren ووسوم S1 وS2،
مدة 7.0 وأعلى cps ‏10.5)؛ حقائق الإثبات معاد
إنتاجها بالهاش: التجميع والجيدة والسيئة (رخصة
MIT وSRT هدف مزيف) وSVG والبيان وتصدير JSON/CSV
ولوحة PNG كلها مطابقة لتشغيل وحدة القلم وملف
لوحته المنشور. التحذيرية خاصة بالوردة (متكلم
واحد؛ القلم لا تحذير عنده) وموثّقة. عدّاد
HANDLERS لا يوضع هنا — الوالد يحدّث العدّادات
مركزيًا بعد الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import subloom

GOOD_SHA = "94c94711a9cdf54bfd206c156b8d5a915a59f26715a86e5f31911dc6beb38152"
BAD_SHA = "69286a1407117f405962b3874c7131253d37303afa120f398ee32eb6488ea987"
WARN_SHA = "1bdefa2f5e174b1ae3242f1f56ad60df9ac3e44ba7bfc7dabda17022515071cd"
COMPILE_SHA = "fbdefbc98c32d43cbb72c930a959b7fa3df665f5b777c4adf22091e4963dab77"
SVG_SHA = "9ec8047d"
MANIFEST_SHA = "01e98ccb"
EXPORT_JSON_SHA = "433a25b2"
EXPORT_CSV_SHA = "0799de29"
PNG_SHA = "c9fa307020c0ba2a31299d1cdb95ee8a5148ae373869a4f60174d6519a3a0cca"


def cues():
    return [
        {"id": "c1", "start": 0.0, "end": 2.0,
         "speaker": "hana", "tag": "S1",
         "source": "ohayou, sensei",
         "target": "good morning, teacher",
         "state": "finalized",
         "revisions": [
             {"state": "draft", "text": "morning teacher"},
             {"state": "finalized",
              "text": "good morning, teacher"}]},
        {"id": "c2", "start": 2.5, "end": 4.5,
         "speaker": "ren", "tag": "S2",
         "source": "sensei wa kita",
         "target": "the teacher came",
         "state": "finalized",
         "revisions": [
             {"state": "finalized",
              "text": "the teacher came"}]},
        {"id": "c3", "start": 5.0, "end": 7.0,
         "speaker": "hana", "tag": "S1",
         "source": "arigatou", "target": "thank you",
         "state": "finalized",
         "revisions": [
             {"state": "finalized", "text": "thank you"}]}]


def glossary():
    return [{"source": "sensei", "target": "teacher",
             "forbidden": ["master", "sensei"]}]


def session(cue_rows=None, **over):
    rows = cue_rows or cues()
    data = {
        "source_lang": "ja", "target_lang": "en",
        "max_cps": 20.0,
        "output": [{"id": c["id"], "start": c["start"],
                    "end": c["end"]} for c in rows],
        "bilingual_srt": subloom.subloom_srt_text(
            rows, True),
        "target_srt": subloom.subloom_srt_text(
            rows, False),
        "engine": {"host": "127.0.0.1", "local": True,
                   "offline": True, "paid": False,
                   "licence": "MIT"}}
    data.update(over)
    return data


def bundle(**over):
    data = {"board": {"name": "subloom-demo"},
            "licence": "contract-only",
            "title": "subloom-demo",
            "cues": cues(), "glossary": glossary(),
            "session": session(), "status": "completed",
            "accepted": []}
    data.update(over)
    data["rendered"] = subloom.subloom_compile(
        data["title"], data["cues"], data["glossary"],
        data["session"])
    return data


def compile_args():
    return ("subloom-demo", cues(), glossary(), session())


def report_of(data):
    return subloom.subloom_report(subloom.subloom_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def single_speaker_bundle():
    rows = cues()
    rows[1]["speaker"] = "hana"
    rows[1]["tag"] = "S1"
    return bundle(cues=rows, session=session(rows))


class SubloomCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = subloom.subloom_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["cues"], 3)
        self.assertEqual(out["stats"]["speakers"],
                         {"hana": "S1", "ren": "S2"})
        self.assertEqual(out["stats"]["duration"], 7.0)
        self.assertTrue(out["stats"]["subtitle_ready"])

    def test_units(self):
        self.assertEqual(subloom.subloom_speaker_tags(cues()),
                         {"hana": "S1", "ren": "S2"})
        srt = subloom.subloom_srt_text(cues(), True)
        self.assertIn("00:00:00,000 --> 00:00:02,000", srt)
        self.assertIn("[S1] good morning, teacher\nohayou",
                      srt)
        self.assertNotIn(
            "ohayou", subloom.subloom_srt_text(cues(), False))
        self.assertEqual(subloom.subloom_glossary_problems(
            cues(), glossary()), [])
        rows = subloom.subloom_reading_rows(cues(), 20.0)
        self.assertTrue(all(r["readable"] for r in rows))
        self.assertEqual(rows[0]["cps"], 10.5)

    def test_exports_proof(self):
        cases = (
            (subloom.subloom_svg_text, SVG_SHA),
            (subloom.subloom_manifest_text, MANIFEST_SHA),
            (subloom.subloom_export_json_text,
             EXPORT_JSON_SHA),
            (subloom.subloom_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = subloom.subloom_png_bytes(*compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            subloom.subloom_compile("", cues())
        with self.assertRaises(ValueError):
            subloom.subloom_compile("x", [])
        with self.assertRaises(ValueError):
            subloom.subloom_compile(
                "x", cues(), width=100, height=100)

    def test_deepcopy_isolation(self):
        rows = cues()
        snapshot = copy.deepcopy(rows)
        subloom.subloom_compile(
            "subloom-demo", rows, glossary(), session())
        self.assertEqual(rows, snapshot)


class SubloomGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["subloom_ready"])

        bad = report_of(bundle(
            licence="MIT", session=session(target_srt="bogus")))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(single_speaker_bundle())
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("subloom-single-speaker",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_timing_and_bilingual_block(self):
        out = [{"id": "c1", "start": 0.0, "end": 2.0},
               {"id": "c2", "start": 2.6, "end": 4.5},
               {"id": "c3", "start": 5.0, "end": 7.0}]
        rep = report_of(bundle(session=session(output=out)))
        self.assertIn("subloom-timing", rep["by_code"])
        rep = report_of(bundle(
            session=session(target_srt="bogus")))
        self.assertIn("subloom-bilingual", rep["by_code"])
        rep = report_of(bundle(licence="MIT"))
        self.assertIn("subloom-licence", rep["by_code"])

    def test_glossary_speakers_final_block(self):
        rows = cues()
        rows[1]["target"] = "the master came"
        rows[1]["revisions"][-1]["text"] = "the master came"
        rep = report_of(bundle(cues=rows,
                               session=session(rows)))
        self.assertIn("subloom-glossary", rep["by_code"])
        rows = cues()
        rows[2]["tag"] = "S2"
        rep = report_of(bundle(cues=rows))
        self.assertIn("subloom-speakers", rep["by_code"])
        rows = cues()
        rows[0]["revisions"].append(
            {"state": "draft", "text": "hey teacher"})
        rep = report_of(bundle(cues=rows))
        self.assertIn("subloom-final", rep["by_code"])

    def test_reading_and_local_block(self):
        rows = cues()
        rows[2]["end"] = 5.4
        rep = report_of(bundle(cues=rows,
                               session=session(rows)))
        self.assertIn("subloom-reading", rep["by_code"])
        rep = report_of(bundle(session=session(engine={
            "host": "0.0.0.0", "local": False,
            "offline": False, "paid": True,
            "licence": "MIT"})))
        self.assertIn("subloom-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("subloom-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["subloom_verified"])

    def test_accepted_waiver(self):
        data = single_speaker_bundle()
        data["accepted"] = [{
            "code": "subloom-single-speaker",
            "reason": "single speaker accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "subloom-single-speaker"}]
        rep = report_of(data)
        self.assertIn("subloom-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = subloom.subloom_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "declared", "timing", "bilingual", "glossary",
            "speakers", "reading", "final", "local",
            "rendered", "ship"])

    def test_text_and_check(self):
        plan = subloom.subloom_plan(bundle())
        check = subloom.subloom_check(plan)
        self.assertTrue(check["ok"])
        text = subloom.subloom_text(plan)
        self.assertIn("subloom_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            subloom.subloom_check({})
        self.assertEqual(str(ctx.exception),
                         "not a subloom_plan dict")

    def test_handler_measure_and_declared(self):
        handler = subloom.HANDLERS["film.subloom"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["subloom_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = subloom.HANDLERS["film.subloom"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SubloomRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (359 بعد الشرائح).
        self.assertIn("film.subloom", subloom.HANDLERS)
        self.assertIn("film.subloom", subloom.INFO)

    def test_factory_binding(self):
        self.assertEqual(subloom.subloom_check.__name__,
                         "subloom_check")
        self.assertEqual(subloom.subloom_check.__module__,
                         "white_rose.subloom")
        self.assertIn("subloom_plan",
                      subloom.subloom_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/subloom_demo.json",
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
        self.assertEqual(report_sha(demo["subloom_success"]),
                         GOOD_SHA)
        self.assertEqual(
            report_sha(demo["subloom_warnings"]), WARN_SHA)
        self.assertEqual(report_sha(demo["subloom_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
