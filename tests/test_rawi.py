"""اختبارات بوابة نموذج الكلام المثبّت film.rawi
(دلتا القلم بعد 37629ab حتى a71b747)."""

import copy
import hashlib
import json
import unittest

from white_rose import core, rawi

MODELS = [
    {"id": "tts-eg", "task": "tts", "dialect": "egyptian",
     "source": "example/tts-eg", "revision": "a" * 40,
     "sha256": "b" * 64, "size_mb": 84.0,
     "licence": "Apache-2.0", "runtime": "onnx",
     "voice": "eg-f1"},
    {"id": "stt-msa", "task": "stt", "dialect": "msa",
     "source": "example/stt-msa", "revision": "c" * 40,
     "sha256": "d" * 64, "size_mb": 145.0,
     "licence": "MIT", "runtime": "ctranslate2"},
]
JOBS = [
    {"id": "dua-voice", "task": "tts", "dialect": "egyptian",
     "model_id": "tts-eg",
     "text": "اللهم اشرح لي صدري ويسر لي أمري",
     "disclosure": "صوت اصطناعي بالذكاء الاصطناعي"},
    {"id": "ref-transcribe", "task": "stt", "dialect": "msa",
     "model_id": "stt-msa", "audio": "ref.wav",
     "duration_s": 6.3},
]
# هاش حالة القلم الجيدة في proof ‏film_rawi_manifest.json:
# نفس المدخلات الاصطناعية تعيد إنتاجه حرفيًا في الوردة.
PEN_GOOD_SHA = ("f5ceed2693312bfcf102aac7c60370ea90fde1d24937"
                "a69e2e4c7914ce16d265")


def bundle(models=None, jobs=None, **over):
    models = copy.deepcopy(MODELS if models is None else models)
    jobs = copy.deepcopy(JOBS if jobs is None else jobs)
    base = {"film": {"name": "dua-reel"},
            "source": {"runtime": "local-cpu",
                       "models": models, "jobs": jobs},
            "measured": rawi.speech_runtime_compile(models, jobs)}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class LicenceTests(unittest.TestCase):
    def test_classes(self):
        self.assertEqual(
            rawi.speech_licence_class("Apache-2.0"), "permissive")
        self.assertEqual(
            rawi.speech_licence_class("MIT OR Apache-2.0"),
            "permissive")
        self.assertEqual(
            rawi.speech_licence_class("(MIT)"), "permissive")
        self.assertEqual(
            rawi.speech_licence_class("GPL-3.0"), "copyleft")
        self.assertEqual(
            rawi.speech_licence_class("MIT AND LGPL-2.1"),
            "copyleft")
        self.assertEqual(
            rawi.speech_licence_class("OpenRAIL-M"), "restricted")
        self.assertEqual(
            rawi.speech_licence_class("CC-BY-NC-4.0"),
            "restricted")
        self.assertEqual(
            rawi.speech_licence_class("proprietary"), "restricted")
        self.assertEqual(rawi.speech_licence_class(""), "unknown")
        self.assertEqual(
            rawi.speech_licence_class("SomeCustom-1.0"), "unknown")


class PinTests(unittest.TestCase):
    def test_pin_normalises(self):
        pin = rawi.speech_model_pin(dict(
            MODELS[0], revision="A" * 40, task="TTS"))
        self.assertEqual(pin["revision"], "a" * 40)
        self.assertEqual(pin["task"], "tts")
        self.assertEqual(pin["licence_class"], "permissive")
        self.assertFalse(pin["isolated"])

    def test_pin_rejects_unpinned_and_bad(self):
        for over in ({"revision": "main"},
                     {"revision": "latest"},
                     {"revision": "a" * 39},
                     {"sha256": "xyz"},
                     {"size_mb": 0},
                     {"size_mb": "big"},
                     {"task": "clone"},
                     {"dialect": "levantine"},
                     {"runtime": "cuda"},
                     {"source": ""},
                     {"licence": ""},
                     {"id": ""}):
            with self.assertRaises(ValueError, msg=str(over)):
                rawi.speech_model_pin(dict(MODELS[0], **over))


class CompileTests(unittest.TestCase):
    def test_reproduces_pen_good_case(self):
        out = rawi.speech_runtime_compile(MODELS, JOBS)
        self.assertEqual(out["sha256"], PEN_GOOD_SHA)
        self.assertEqual(out["status"], "completed")
        self.assertEqual(out["download_mb"], 229.0)
        self.assertEqual(out["used_models"],
                         ["stt-msa", "tts-eg"])
        self.assertEqual(out["unused_models"], [])
        tts, stt = out["requests"]
        self.assertEqual(tts["endpoint"], "/v1/audio/speech")
        self.assertEqual(tts["word_count"], 7)
        self.assertEqual(tts["estimated_duration_s"], 3.256)
        self.assertEqual(tts["payload"]["voice"], "eg-f1")
        self.assertEqual(stt["endpoint"],
                         "/v1/audio/transcriptions")
        self.assertIsNone(stt["word_count"])
        self.assertEqual(stt["estimated_duration_s"], 6.3)
        self.assertEqual(stt["payload"]["language"], "ar")

    def test_compile_rejects_bad_jobs(self):
        with self.assertRaises(ValueError):
            rawi.speech_runtime_compile([], JOBS)
        with self.assertRaises(ValueError):
            rawi.speech_runtime_compile(MODELS, [])
        with self.assertRaises(ValueError):
            rawi.speech_runtime_compile(
                MODELS + [MODELS[0]], JOBS)
        for job in (dict(JOBS[0], id="ref-transcribe"),
                    dict(JOBS[0], model_id="nope"),
                    dict(JOBS[0], text=" "),
                    dict(JOBS[0], dialect="levantine"),
                    dict(JOBS[1], audio=""),
                    dict(JOBS[1], duration_s=0)):
            jobs = [job, JOBS[1]] if job["task"] == "tts" \
                else [JOBS[0], job]
            with self.assertRaises(ValueError, msg=str(job)):
                rawi.speech_runtime_compile(MODELS, jobs)

    def test_unused_and_download_set(self):
        extra = dict(MODELS[0], id="tts-iq", dialect="iraqi",
                     revision="e" * 40, sha256="f" * 64,
                     size_mb=500.0)
        out = rawi.speech_runtime_compile(MODELS + [extra], JOBS)
        self.assertEqual(out["unused_models"], ["tts-iq"])
        self.assertEqual(out["download_mb"], 229.0)
        self.assertEqual(out["model_count"], 3)


class GateTests(unittest.TestCase):
    def test_good_ready(self):
        plan = rawi.rawi_plan(bundle())
        self.assertTrue(plan["rawi_ready"])
        self.assertTrue(plan["complete"])
        self.assertTrue(plan["rawi_verified"])
        self.assertEqual(plan["findings"], [])
        self.assertEqual(plan["facts"]["sha256"], PEN_GOOD_SHA)
        report = rawi.rawi_report(plan)
        self.assertIn("SHIPS", report["text"])
        self.assertEqual(report["by_code"], {})

    def test_pen_bad_case_nine_errors(self):
        # إعادة بناء حالة القلم السيئة في film_rawi_report.json:
        # بلا إعلان، GPL غير معزول، OpenRAIL، لهجة خاطئة، بلا
        # إفصاح، قياس جيد قديم بهاش صفري وحالة failed = 9 أخطاء.
        models = copy.deepcopy(MODELS)
        models[0]["licence"] = "GPL-3.0"
        models[1]["licence"] = "OpenRAIL-M"
        jobs = copy.deepcopy(JOBS)
        jobs[0]["dialect"] = "saudi"
        jobs[0]["disclosure"] = ""
        measured = rawi.speech_runtime_compile(MODELS, JOBS)
        measured["sha256"] = "0" * 64
        measured["status"] = "failed"
        plan = rawi.rawi_plan({
            "film": {}, "source": {"models": models,
                                   "jobs": jobs},
            "measured": measured})
        self.assertEqual(plan["errors"], 9)
        self.assertEqual(plan["warnings"], 0)
        self.assertFalse(plan["rawi_ready"])
        self.assertEqual(set(codes(plan)), {
            "rawi-film-undeclared", "rawi-runtime-undeclared",
            "rawi-output-bad", "rawi-copyleft-not-isolated",
            "rawi-licence-uncleared", "rawi-dialect-mismatch",
            "rawi-disclosure-missing", "rawi-sha-mismatch",
            "rawi-output-failed"})

    def test_unpinned_manifest_bad(self):
        models = [dict(MODELS[0], revision="main"), MODELS[1]]
        plan = rawi.rawi_plan({
            "film": {"name": "x"},
            "source": {"runtime": "local-cpu",
                       "models": models, "jobs": JOBS},
            "measured": {"status": "completed"}})
        self.assertIn("rawi-manifest-bad", codes(plan))
        self.assertFalse(plan["complete"])

    def test_copyleft_isolated_warning_blocks_verified(self):
        models = copy.deepcopy(MODELS)
        models[0].update(licence="GPL-3.0", isolated=True)
        plan = rawi.rawi_plan(bundle(models=models))
        self.assertEqual(codes(plan), ["rawi-copyleft-isolated"])
        self.assertEqual(plan["warnings"], 1)
        self.assertTrue(plan["ok"])
        self.assertFalse(plan["rawi_ready"])

    def test_unknown_licence_and_task_mismatch(self):
        models = copy.deepcopy(MODELS)
        models[1]["licence"] = "SomeCustom-1.0"
        jobs = copy.deepcopy(JOBS)
        jobs[1].update(task="tts", text="نص", dialect="msa",
                       disclosure="synthetic ai voice")
        plan = rawi.rawi_plan(bundle(models=models, jobs=jobs))
        self.assertIn("rawi-licence-uncleared", codes(plan))
        self.assertIn("rawi-task-mismatch", codes(plan))

    def test_multi_dialect_matches_any(self):
        models = copy.deepcopy(MODELS)
        models[0]["dialect"] = "multi"
        jobs = copy.deepcopy(JOBS)
        jobs[0]["dialect"] = "moroccan"
        plan = rawi.rawi_plan(bundle(models=models, jobs=jobs))
        self.assertTrue(plan["rawi_ready"])

    def test_unused_and_large_download_warnings(self):
        models = copy.deepcopy(MODELS)
        models[0]["size_mb"] = 3000.0
        models.append(dict(MODELS[0], id="tts-iq",
                           dialect="iraqi", revision="e" * 40,
                           sha256="f" * 64, size_mb=10.0))
        plan = rawi.rawi_plan(bundle(models=models))
        self.assertEqual(set(codes(plan)),
                         {"rawi-model-unused",
                          "rawi-download-large"})
        self.assertFalse(plan["rawi_verified"])

    def test_tampered_measured_and_status(self):
        b = bundle()
        b["measured"] = dict(b["measured"], requests=[])
        self.assertIn("rawi-output-bad",
                      codes(rawi.rawi_plan(b)))
        b = bundle()
        b["measured"] = dict(b["measured"], status="running")
        plan = rawi.rawi_plan(b)
        self.assertIn("rawi-status-unknown", codes(plan))
        self.assertFalse(plan["complete"])

    def test_accepted_rules(self):
        models = copy.deepcopy(MODELS)
        models.append(dict(MODELS[0], id="tts-iq",
                           dialect="iraqi", revision="e" * 40,
                           sha256="f" * 64))
        b = bundle(models=models)
        b["accepted"] = [{"code": "rawi-model-unused",
                          "reason": "نموذج احتياطي مقصود"}]
        plan = rawi.rawi_plan(b)
        self.assertEqual(plan["waived"], ["rawi-model-unused"])
        self.assertEqual(plan["findings"], [])
        # الإعفاء لا يعيد التحقق: التحذير سحب الجاهزية.
        self.assertFalse(plan["rawi_ready"])
        b["accepted"] = [{"code": "rawi-model-unused"}]
        self.assertIn("rawi-accept-no-reason",
                      codes(rawi.rawi_plan(b)))
        b["accepted"] = [{"code": "rawi-nope", "reason": "x"}]
        self.assertIn("rawi-accept-unknown-code",
                      codes(rawi.rawi_plan(b)))

    def test_check_rederives_and_rejects_non_plan(self):
        plan = rawi.rawi_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        self.assertEqual(rawi.rawi_check(plan)["findings"], [])
        with self.assertRaises(ValueError):
            rawi.rawi_check({"kind": "other"})
        with self.assertRaises(ValueError):
            rawi.rawi_plan("nope")

    def test_coverage_guarantees(self):
        cov = rawi.rawi_coverage()
        self.assertEqual((cov["total"], cov["enforced"]), (6, 6))
        self.assertEqual(cov["guarantees"],
                         ["declared", "pinned", "licence",
                          "dialect", "disclosure", "output"])
        self.assertEqual(cov["pipeline"][-1]["stage"], "runtime")
        self.assertEqual(cov["pipeline"][-1]["status"], "new")


class RegistrationTests(unittest.TestCase):
    def test_registered_164(self):
        self.assertIn("film.rawi", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 188)

    def test_plan_trigger(self):
        steps = core.plan("rawi نموذج كلام مثبّت tts")["steps"]
        self.assertIn("film.rawi", [s["id"] for s in steps])

    def test_handler_compile_mode(self):
        out = core.execute("film.rawi", {
            "film": {"name": "dua-reel"},
            "source": {"runtime": "local-cpu"},
            "models": MODELS, "jobs": JOBS})["result"]
        self.assertEqual(out["mode"], "compile")
        self.assertTrue(out["rawi_ready"])
        self.assertEqual(out["facts"]["sha256"], PEN_GOOD_SHA)
        self.assertEqual(len(out["requests"]), 2)

    def test_handler_declared_mode_and_bad_payload(self):
        out = core.execute("film.rawi", bundle())["result"]
        self.assertEqual(out["mode"], "declared")
        with self.assertRaises(ValueError):
            core.execute("film.rawi", {"film": {}})

    def test_demo_json_hash(self):
        with open("examples/rawi_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 160)
        self.assertTrue(demo["rawi_success"]["rawi_ready"])
        self.assertEqual(
            demo["rawi_success"]["facts"]["sha256"], PEN_GOOD_SHA)
        self.assertEqual(demo["rawi_warnings"]["warnings"], 1)
        self.assertEqual(demo["rawi_failure"]["errors"], 9)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
