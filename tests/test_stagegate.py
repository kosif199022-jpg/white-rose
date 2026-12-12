"""اختبارات بوابة film.stagegate (خط إنتاج بمراحل).

مقطع إثبات القلم الحي نفسه (stagegate-demo: مدة
30 ثانية وعشر مراحل منجزة معتمدة و6 خطافات أفضلها
h2 بدرجة 90.75 و3 نبضات وجملتان)؛ حقائق الإثبات
معاد إنتاجها بالهاش: التجميع والجيدة والسيئة
(رخصة Apache-2.0 وغلاف غير معتمد) وSVG والبيان
وتصدير JSON/CSV ولوحة PNG كلها مطابقة لملفات
إثبات القلم المنشورة. التحذيرية خاصة بالوردة
(هامش فوز الخطاف أقل من نقطتين؛ القلم لا تحذير
عنده) وموثّقة. عدّاد HANDLERS لا يوضع هنا —
الوالد يحدّث العدّادات مركزيًا بعد الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import stagegate

GOOD_SHA = "c1ec9618963c38ad5809e3d4f8836fbf12fd7b3bc5c083d7759f36e6aa6b65c2"
BAD_SHA = "5a846157497cab30971d565baef9411be796c56fea10227be7a862054f91e380"
WARN_SHA = "ed24623bc02c9f82ff8f636e331bf819af30969c56e2d863252a04fe78e6364b"
COMPILE_SHA = "16d25b5970a927c0b7525e9d5d19da23810de777f00d0beb2dcc113e2b2b6576"
SVG_SHA = "ce2c65ee"
MANIFEST_SHA = "facd128b"
EXPORT_JSON_SHA = "59878c1d"
EXPORT_CSV_SHA = "6c71447d"
PNG_SHA = "a6ded5300c76975a648d1ef8b6d40d096bc3af9c279f6552754d86a293096921"


def stages(**over):
    rows = [{"stage": name, "done": True,
             "approved": name in stagegate.STAGEGATE_TASTE,
             "artifact": name + "-artifact-v1"}
            for name in stagegate.STAGEGATE_STAGES]
    for row in rows:
        if row["stage"] in over:
            row.update(over[row["stage"]])
    return rows


HOOKS = [
    {"id": "h1", "text": "hook one", "curiosity": 70,
     "clarity": 80, "promise": 60},
    {"id": "h2", "text": "hook two", "curiosity": 95,
     "clarity": 90, "promise": 85, "recommended": True},
    {"id": "h3", "text": "hook three", "curiosity": 60,
     "clarity": 60, "promise": 60},
    {"id": "h4", "text": "hook four", "curiosity": 80,
     "clarity": 70, "promise": 70},
    {"id": "h5", "text": "hook five", "curiosity": 50,
     "clarity": 90, "promise": 50},
    {"id": "h6", "text": "hook six", "curiosity": 85,
     "clarity": 85, "promise": 80}]
BEATS = [
    {"start_s": 0, "end_s": 2.5, "sentence": "s1",
     "kind": "hook"},
    {"start_s": 2.5, "end_s": 15, "sentence": "s2"},
    {"start_s": 15, "end_s": 30, "sentence": "s3"}]
SENTENCES = [
    {"id": "s1", "source_s": 120, "chosen": "t2",
     "takes": [
         {"id": "t1", "in_s": 10, "out_s": 13, "score": 70},
         {"id": "t2", "in_s": 40, "out_s": 43, "score": 92}]},
    {"id": "s2", "source_s": 120, "chosen": "t3",
     "takes": [
         {"id": "t3", "in_s": 5, "out_s": 18, "score": 88},
         {"id": "t4", "in_s": 60, "out_s": 73, "score": 81}]}]
AUDIO = {"licence": "CC BY", "attribution": "Artist - Track",
         "bars": 8}


def bundle(**over):
    data = {"board": {"name": "stagegate-demo"},
            "licence": "contract-only",
            "title": "stagegate-demo", "duration_s": 30,
            "stages": stages(),
            "hooks": copy.deepcopy(HOOKS),
            "beats": copy.deepcopy(BEATS),
            "sentences": copy.deepcopy(SENTENCES),
            "audio": dict(AUDIO),
            "status": "completed", "accepted": []}
    data.update(over)
    data["rendered"] = stagegate.stagegate_compile(
        data["title"], data["duration_s"], data["stages"],
        data["hooks"], data["beats"], data["sentences"],
        data["audio"])
    return data


def compile_args():
    return ("stagegate-demo", 30, stages(),
            copy.deepcopy(HOOKS), copy.deepcopy(BEATS),
            copy.deepcopy(SENTENCES), dict(AUDIO))


def report_of(data):
    return stagegate.stagegate_report(
        stagegate.stagegate_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class StagegateCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = stagegate.stagegate_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["done"], 10)
        self.assertEqual(out["stats"]["best_hook"], "h2")
        self.assertEqual(out["stats"]["best_hook_score"],
                         90.75)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_hook_and_take_units(self):
        self.assertEqual(stagegate.stagegate_hook_score(
            {"curiosity": 100, "clarity": 0,
             "promise": 0}), 40.0)
        best, problems = stagegate.stagegate_best_take(
            copy.deepcopy(SENTENCES[0]))
        self.assertEqual(best["id"], "t2")
        self.assertEqual(problems, [])
        self.assertEqual(len(stagegate.STAGEGATE_STAGES), 10)
        self.assertEqual(len(stagegate.STAGEGATE_TASTE), 6)
        with self.assertRaises(ValueError):
            stagegate.stagegate_hook_score(
                {"curiosity": 101, "clarity": 0,
                 "promise": 0})

    def test_exports_proof(self):
        cases = (
            (stagegate.stagegate_svg_text, SVG_SHA),
            (stagegate.stagegate_manifest_text, MANIFEST_SHA),
            (stagegate.stagegate_export_json_text,
             EXPORT_JSON_SHA),
            (stagegate.stagegate_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = stagegate.stagegate_png_bytes(*compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            stagegate.stagegate_compile("", 30, stages())
        with self.assertRaises(ValueError):
            stagegate.stagegate_compile("x", 0, stages())
        with self.assertRaises(ValueError):
            stagegate.stagegate_compile("x", 30, [])
        with self.assertRaises(ValueError):
            stagegate.stagegate_compile(
                "x", 30, stages(), width=100, height=100)

    def test_deepcopy_isolation(self):
        hooks = copy.deepcopy(HOOKS)
        snapshot = copy.deepcopy(hooks)
        stagegate.stagegate_compile(
            "stagegate-demo", 30, stages(), hooks,
            copy.deepcopy(BEATS), copy.deepcopy(SENTENCES),
            dict(AUDIO))
        self.assertEqual(hooks, snapshot)


class StagegateGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["stagegate_ready"])

        bad = report_of(bundle(
            licence="Apache-2.0",
            stages=stages(cover={"approved": False})))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        hooks = copy.deepcopy(HOOKS)
        hooks[5].update(curiosity=95, clarity=90, promise=81)
        warn = report_of(bundle(hooks=hooks))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("stagegate-hook-margin", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_hooks_beats_takes_audio_block(self):
        hooks = copy.deepcopy(HOOKS)
        hooks[1]["recommended"] = False
        hooks[0]["recommended"] = True
        self.assertIn("stagegate-hooks",
                      report_of(bundle(hooks=hooks))["by_code"])
        beats = copy.deepcopy(BEATS)
        beats[0]["end_s"] = 4
        beats[1]["start_s"] = 4
        self.assertIn("stagegate-beats",
                      report_of(bundle(beats=beats))["by_code"])
        sentences = copy.deepcopy(SENTENCES)
        sentences[0]["chosen"] = "t1"
        self.assertIn(
            "stagegate-takes",
            report_of(bundle(sentences=sentences))["by_code"])
        self.assertIn(
            "stagegate-audio",
            report_of(bundle(
                audio={"licence": "CC BY",
                       "bars": 7.5}))["by_code"])

    def test_incomplete_and_order_block(self):
        rep = report_of(bundle(
            stages=stages(schedule={"done": False})))
        self.assertIn("stagegate-incomplete", rep["by_code"])
        rows = stages()
        rows[0], rows[1] = rows[1], rows[0]
        rep = report_of(bundle(stages=rows))
        self.assertIn("stagegate-stages", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("stagegate-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["stagegate_verified"])

    def test_accepted_waiver(self):
        hooks = copy.deepcopy(HOOKS)
        hooks[5].update(curiosity=95, clarity=90, promise=81)
        data = bundle(hooks=hooks)
        data["accepted"] = [{
            "code": "stagegate-hook-margin",
            "reason": "runner-up reviewed by owner"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "stagegate-hook-margin"}]
        rep = report_of(data)
        self.assertIn("stagegate-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = stagegate.stagegate_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"],
                         ["declared", "stages", "approval",
                          "hooks", "beats", "takes", "audio",
                          "rendered", "ship"])

    def test_text_and_check(self):
        plan = stagegate.stagegate_plan(bundle())
        check = stagegate.stagegate_check(plan)
        self.assertTrue(check["ok"])
        text = stagegate.stagegate_text(plan)
        self.assertIn("stagegate_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            stagegate.stagegate_check({})
        self.assertEqual(str(ctx.exception),
                         "not a stagegate_plan dict")

    def test_handler_measure_and_declared(self):
        handler = stagegate.HANDLERS["film.stagegate"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["stagegate_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = stagegate.HANDLERS["film.stagegate"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class StagegateRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (352 بعد الشرائح).
        self.assertIn("film.stagegate", stagegate.HANDLERS)
        self.assertIn("film.stagegate", stagegate.INFO)

    def test_factory_binding(self):
        self.assertEqual(stagegate.stagegate_check.__name__,
                         "stagegate_check")
        self.assertEqual(stagegate.stagegate_check.__module__,
                         "white_rose.stagegate")
        self.assertIn("stagegate_plan",
                      stagegate.stagegate_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/stagegate_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 352)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["stagegate_success"]),
                         GOOD_SHA)
        self.assertEqual(report_sha(demo["stagegate_warnings"]),
                         WARN_SHA)
        self.assertEqual(report_sha(demo["stagegate_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
