"""اختبارات بوابة film.samplecut (التحرير بالعيّنة أولًا).

مقطع إثبات القلم الحي نفسه (samplecut-demo: مصدر محلي مبصوم، 4 مقاطع تبلط 12 ثانية، إعدادات مؤكدة مبصومة، عيّنة 10 ثوانٍ معتمدة قبل التصيير الكامل، تعليقات موثّقة بـOCR تغطية 100%، مشهد حركة واحد، تصدير MP4 بنسبة 9:16، مجسّات)؛ حقائق الإثبات معاد إنتاجها بالهاش: التجميع والجيدة والسيئة والتحذيرية وat وSVG والفصول والبيان وتصدير JSON/CSV كلها مطابقة لملفات إثبات القلم المنشورة. ورقة PNG هنا مختلفة عن ورقة القلم المنشورة المركّبة (هيكل ديمو القلم يضيف ذيل ضمانات)؛ موثّق بصدق ولا يُدّعى تطابق الملفين.
"""

POS = ('title', 'source', 'segments', 'settings', 'sample')
KW = ('captions', 'scenes', 'audio', 'exports', 'verification', 'probes', 'duration_s', 'fps')
GOOD_SHA = "4745b20d0bf6d2736cdb7a97e8a25b4b6b8c4de66dca6f9276e26a08a944d959"
BAD_SHA = "40ad7124c7ee01fdd549fd785c4fc99d75c5658e10a9e4ef82f21637fea2859e"
WARN_SHA = "b83cf346dc96652af775e95949dfc2c8e93f5846df3a8ab8563b0fef5c33d286"
COMPILE_SHA = "d828f31d129e1082d4c995a3f991e2d554897ee12e080d751999271a8e7d1efe"
AT_SHA = "252029002e0a7bdb10c3c937c829370b9da810e67d78302360dcc1987ec6edab"
SVG_SHA = "77cba161e093615fc2657fcac85a2b0170dc382906690e2bbbca37fab9e07964"
CHAPTERS_SHA = "d6ac324d22ecf3f638a0f4d5b36f2ae6365ff4988020724be0145cdaf4e9078f"
MANIFEST_SHA = "35554b93226e795cf7fc5162636c59c9dc7989d5f1a0cf23afd25279e94316a0"
EXPORT_JSON_SHA = "1ab6f77325424148302c0b089abaeae5d4eefa8d0d21674ae08ca3fd14053cee"
EXPORT_CSV_SHA = "18a6d4128fa732a9f512369f2751b66468e69c7ecf683d58fa4ce9db86291d93"
PNG_SHA = "a814ab098f3acb7391c8f674bf943221f0f6f997e06860514087df01131c7053"

import copy
import hashlib
import json
import unittest

from white_rose import core, samplecut

DATA = {'audio': {'measured_lufs': -16.4, 'true_peak_dbtp': -1.5},
 'captions': [{'end_s': 3.0,
               'ocr_confidence': 0.98,
               'ocr_text': 'The tide log writes itself',
               'segment': 'hook',
               'start_s': 0.0,
               'text': 'The tide log writes itself'},
              {'end_s': 6.0,
               'ocr_confidence': 0.97,
               'ocr_text': 'Panels reveal the day',
               'segment': 'explain',
               'start_s': 3.0,
               'text': 'Panels reveal the day'},
              {'end_s': 9.0,
               'ocr_confidence': 0.96,
               'ocr_text': 'The dial shows the tide',
               'segment': 'scene',
               'start_s': 6.0,
               'text': 'The dial shows the tide'},
              {'end_s': 12.0,
               'ocr_confidence': 0.99,
               'ocr_text': 'Start free today',
               'segment': 'close',
               'start_s': 9.0,
               'text': 'Start free today'}],
 'duration_s': 12.0,
 'exports': [{'aspect': '9:16',
              'height': 1920,
              'kind': 'mp4',
              'sha256': 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee',
              'width': 1080}],
 'fps': 24.0,
 'probes': [{'expect_segment': 'hook',
             'in_sample': True,
             'passed': True,
             'segment': 'hook',
             't_s': 1.5},
            {'expect_segment': 'scene',
             'in_sample': True,
             'passed': True,
             'segment': 'scene',
             't_s': 7.5},
            {'expect_segment': 'close',
             'in_sample': False,
             'passed': True,
             'segment': 'close',
             't_s': 11.0}],
 'sample': {'approved': True,
            'approved_before_full_render': True,
            'end_s': 10.0,
            'settings_sha256': '55930e0ec6ef485471b6ddd5a735a1562014d862376a49c232268c05914dba0c',
            'sha256': 'dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd',
            'start_s': 0.0},
 'scenes': [{'asset_licences': ['font: OFL-1.1', 'clip: own'],
             'end_s': 9.0,
             'external_generator': False,
             'id': 'dial-scene',
             'segment': 'scene',
             'start_s': 6.0,
             'template': 'dial-reveal'}],
 'segments': [{'cut_reason': 'pause',
               'end_s': 3.0,
               'external_generator': False,
               'id': 'hook',
               'kind': 'speech',
               'label': 'Hook',
               'start_s': 0.0,
               'waveform_checked': True},
              {'cut_reason': 'breath',
               'end_s': 6.0,
               'external_generator': False,
               'id': 'explain',
               'kind': 'speech',
               'label': 'Explain',
               'start_s': 3.0,
               'waveform_checked': True},
              {'cut_reason': 'mistake',
               'end_s': 9.0,
               'external_generator': False,
               'id': 'scene',
               'kind': 'motion',
               'label': 'Motion scene',
               'start_s': 6.0,
               'waveform_checked': True},
              {'cut_reason': 'false_start',
               'end_s': 12.0,
               'external_generator': False,
               'id': 'close',
               'kind': 'speech',
               'label': 'Close',
               'start_s': 9.0,
               'waveform_checked': True}],
 'settings': {'aspect': '9:16',
              'caption_style': 'bold-bottom',
              'confirmed': True,
              'cut_pauses': True,
              'external_generators_authorized': False,
              'sha256': '55930e0ec6ef485471b6ddd5a735a1562014d862376a49c232268c05914dba0c',
              'target_lufs': -16.0},
 'source': {'id': 'harbour-talk',
            'local_only': True,
            'sha256': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
            'uploaded': False},
 'title': 'samplecut-demo',
 'verification': {'checklist': {'aspect_checked': True,
                                'audio_checked': True,
                                'captions_checked': True,
                                'sample_approved': True},
                  'frames': 288,
                  'sha256': 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee',
                  'verified': True}}


def bundle(licence="contract-only", caps=None, unlabel=False):
    d = copy.deepcopy(DATA)
    if caps is not None:
        d["captions"] = caps
    if unlabel:
        rows = d.get("segments") or d.get("sequences")
        rows[1]["label"] = ""
    args = tuple(d[k] for k in POS)
    kw = {k: d[k] for k in KW if k in d}
    rendered = samplecut.samplecut_compile(*args, **kw)
    out = {"board": {"name": d["title"]},
            "licence": licence, "rendered": rendered,
            "status": "completed"}
    for k in POS:
        out[k] = d[k]
    out.update(kw)
    return out


def report_of(data):
    return samplecut.samplecut_report(samplecut.samplecut_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def mutated(mutate):
    data = bundle()
    mutate(data)
    args = tuple(data[k] for k in POS)
    kw = {k: data[k] for k in KW if k in data}
    data["rendered"] = samplecut.samplecut_compile(*args, **kw)
    return report_of(data)


def args_kwargs():
    d = copy.deepcopy(DATA)
    return (tuple(d[k] for k in POS),
            {k: d[k] for k in KW if k in d})


class SamplecutCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = samplecut.samplecut_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["segments"], 4)
        self.assertEqual(out["stats"]["scenes"], 1)
        self.assertEqual(out["stats"]["aspect"], "9:16")
        self.assertEqual(out["stats"]["sample_s"], 10.0)
        self.assertEqual(out["stats"]["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 288)

    def test_settings_hash(self):
        args, kw = args_kwargs()
        self.assertEqual(
            samplecut.samplecut_settings_hash(args[3]),
            args[3]["sha256"])

    def test_at_proof(self):
        args, kw = args_kwargs()
        state = samplecut.samplecut_at(*args, 1.5, **kw)
        self.assertEqual(state["sha256"], AT_SHA)
        self.assertEqual(state["frame"], 36)
        self.assertEqual(state["segment"], "hook")
        self.assertTrue(state["in_sample"])

    def test_at_out_of_range(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            samplecut.samplecut_at(*args, 12.0, **kw)
        with self.assertRaises(ValueError):
            samplecut.samplecut_at(*args, -1.0, **kw)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (samplecut.samplecut_svg_text, SVG_SHA),
            (samplecut.samplecut_chapters_text, CHAPTERS_SHA),
            (samplecut.samplecut_manifest_text, MANIFEST_SHA),
            (samplecut.samplecut_export_json_text,
             EXPORT_JSON_SHA),
            (samplecut.samplecut_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertEqual(digest, want)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = samplecut.samplecut_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_raises(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            samplecut.samplecut_compile("", *args[1:], **kw)

    def test_no_probes(self):
        args, kw = args_kwargs()
        kw["probes"] = []
        out = samplecut.samplecut_compile(*args, **kw)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        args, kw = args_kwargs()
        snapshot = copy.deepcopy(args)
        samplecut.samplecut_compile(*args, **kw)
        self.assertEqual(args, snapshot)

    def test_probe_states(self):
        args, kw = args_kwargs()
        out = samplecut.samplecut_compile(*args, **kw)
        self.assertTrue(
            all(r["passed"] for r in out["probes"]))


class SamplecutGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["samplecut_ready"])
        bad = report_of(bundle(licence="MIT", caps=[]))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)
        warn = report_of(bundle(unlabel=True))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_uploaded_source_blocks(self):
        def mut(d):
            d["source"]["uploaded"] = True
        rep = mutated(mut)
        self.assertIn("samplecut-bad-source", rep["by_code"])

    def test_unconfirmed_settings_block(self):
        def mut(d):
            d["settings"]["confirmed"] = False
        rep = mutated(mut)
        self.assertIn("samplecut-unconfirmed-settings",
                      rep["by_code"])

    def test_settings_hash_mismatch_blocks(self):
        def mut(d):
            d["settings"]["caption_style"] = "other"
        rep = mutated(mut)
        self.assertIn("samplecut-settings-hash", rep["by_code"])

    def test_unchecked_cut_blocks(self):
        def mut(d):
            d["segments"][0]["waveform_checked"] = False
        rep = mutated(mut)
        self.assertIn("samplecut-unchecked-cut", rep["by_code"])

    def test_unauthorized_external_blocks(self):
        def mut(d):
            d["segments"][0]["external_generator"] = True
        rep = mutated(mut)
        self.assertIn("samplecut-unauthorized-external",
                      rep["by_code"])

    def test_unapproved_sample_blocks(self):
        def mut(d):
            d["sample"]["approved"] = False
        rep = mutated(mut)
        self.assertIn("samplecut-unapproved-sample",
                      rep["by_code"])

    def test_late_sample_blocks(self):
        def mut(d):
            d["sample"]["approved_before_full_render"] = False
        rep = mutated(mut)
        self.assertIn("samplecut-late-sample", rep["by_code"])

    def test_sample_settings_mismatch_blocks(self):
        def mut(d):
            d["sample"]["settings_sha256"] = "f" * 64
        rep = mutated(mut)
        self.assertIn("samplecut-sample-settings",
                      rep["by_code"])

    def test_ocr_mismatch_blocks(self):
        def mut(d):
            d["captions"][0]["ocr_text"] = "different"
        rep = mutated(mut)
        self.assertIn("samplecut-ocr-mismatch", rep["by_code"])

    def test_caption_outside_blocks(self):
        def mut(d):
            d["captions"][0]["segment"] = "close"
        rep = mutated(mut)
        self.assertIn("samplecut-caption-outside",
                      rep["by_code"])

    def test_unlicensed_scene_blocks(self):
        def mut(d):
            d["scenes"][0]["asset_licences"] = []
        rep = mutated(mut)
        self.assertIn("samplecut-unlicensed-scene",
                      rep["by_code"])

    def test_bad_audio_blocks(self):
        def mut(d):
            d["audio"]["measured_lufs"] = -30.0
        rep = mutated(mut)
        self.assertIn("samplecut-bad-audio", rep["by_code"])

    def test_probe_mismatch_blocks(self):
        def mut(d):
            d["probes"][0]["expect_segment"] = "close"
        rep = mutated(mut)
        self.assertIn("samplecut-probe-mismatch", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("samplecut-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["samplecut_verified"])

    def test_accepted_waiver(self):
        data = bundle(unlabel=True)
        data["accepted"] = [{
            "code": "samplecut-unlabelled",
            "reason": "label lands next pass"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = samplecut.samplecut_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "source", "settings",
                          "segments", "sample", "captions",
                          "scenes", "ship"])

    def test_text_and_check(self):
        plan = samplecut.samplecut_plan(bundle())
        check = samplecut.samplecut_check(plan)
        self.assertTrue(check["ok"])
        text = samplecut.samplecut_text(plan)
        self.assertIn("samplecut_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            samplecut.samplecut_check({})
        self.assertEqual(str(ctx.exception),
                         "not a samplecut_plan dict")

    def test_handler_measure_and_declared(self):
        handler = samplecut.HANDLERS["film.samplecut"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["samplecut_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = samplecut.HANDLERS["film.samplecut"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SamplecutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.samplecut", samplecut.HANDLERS)
        self.assertIn("film.samplecut", samplecut.INFO)
        self.assertEqual(len(core.HANDLERS), 418)
        plan_dict = core.plan('عيّنة إعدادات مؤكدة OCR samplecut editonny sample first')
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.samplecut", ids)

    def test_factory_binding(self):
        self.assertEqual(samplecut.samplecut_check.__name__,
                         "samplecut_check")
        self.assertEqual(samplecut.samplecut_check.__module__,
                         "white_rose.samplecut")
        self.assertIn("samplecut_plan",
                      samplecut.samplecut_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/samplecut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 340)
        body = {k: v for k, v in demo.items()
                 if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["samplecut_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["samplecut_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["samplecut_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
