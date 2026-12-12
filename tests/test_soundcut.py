"""اختبارات بوابة film.soundcut (القطع المرتكز
على الصوت محليًا).

مقطع إثبات القلم الحي نفسه (soundcut-demo:
مصدر محلي لا يُلمس على نسخة hardlink خاصة،
5 تعديلات نص منها meaning بموافقة، خطاف عند
0.5 ثانية، 4 مقاطع تبلط 12 ثانية بحدود
مرتكزة على الصوت وشريحتا نَفَس، تعليقات خط
زمني تغطية 100%، فحص استماع بتطابق 0.98،
تصدير MP4 بنسبة 9:16، مجسّات 3/3)؛ حقائق
الإثبات معاد إنتاجها: عند 1.5 ثانية إطار 36
ومقطع hook ومصدر 2.5 وتعليق The tide log
writes itself، جاهز للشحن. التجميع a193eab8…
والجيدة 15dc7e02… والسيئة e3ffe96b… (رخصة
MIT وتعليقات فارغة، خطآن) والتحذيرية
ab3ef268… (مقطع point بلا وسم) وat ‏1.5s
‏c34a5ab3… وSVG ‏14fc335d… والفصول
d1e4fa40… والبيان 1b1aec10… وتصدير JSON
‏faefdf39… وCSV ‏3666bf05… كلها مطابقة
حرفيًا لملفات إثبات القلم المنشورة، وكذلك
demo.json ‏ee3c5b8d… وreport.json
‏45571d13… عند إعادة توليدهما بتنسيق القلم.
ورقة PNG هنا e9b16f5b… (1100×420) بينما
ورقة القلم المنشورة e25c2707… مركّبة لأن
هيكل ديمو القلم يضيف ذيل ضمانات تحت الشريط؛
موثّق بصدق ولا يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, soundcut

GOOD_SHA = "15dc7e02e91ab85e209cca7cae1dcf96afe58b53637f341abbebdbe4340dab20"
BAD_SHA = "e3ffe96bb5c75900f471b6a43ae41eeb8d2f5c59cd6a55110189edbc890e8c3f"
WARN_SHA = "ab3ef2683fe19bfaebc2bcd7d3820c691ebc6413830c80dbf9ce8e82eed9c1d2"
COMPILE_SHA = ("a193eab834765f168ff22231889c9169f0"
               "e53ada9aee955161cc91185ee59e24")
AT_SHA = ("c34a5ab38fd5ccfa0edc29fd85cf799365e7d"
          "96353022c70d119dd1e86b0c9d4")
SVG_SHA = ("14fc335d8ae48e3bb4c32bf4b38d6995414e"
           "fcd16f93462a68de50001ccf98d5")
CHAPTERS_SHA = ("d1e4fa4052673a3fbabf52b8cf490d109a"
                "caf3e60a954da534033dac6e413733")
MANIFEST_SHA = ("1b1aec1029f0089ce5113632c0ea3f9fec"
                "39b0aab8720d1a694e10a4986d9ad9")
EXPORT_JSON_SHA = ("faefdf3913d6cc1e408b8e34db43ce38c"
                   "184eeda75f0c4405da9a54f202a024a")
EXPORT_CSV_SHA = ("3666bf05c9cdf67385e7bd37f614db175f"
                  "5d89eb2c2f671350df6a804b13c53b")
PNG_SHA = ("e9b16f5b3f930546515a1e8bd8afe3578b05d"
           "8f42ad5355347199dae189d0502")


def source():
    return {'id': 'harbour-talk', 'sha256': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'duration_s': 20.0, 'local_only': True, 'original_modified': False, 'cloud': False, 'uploading': False, 'private_copy': {'hardlink': True, 'separate_instance': True, 'sha256': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb'}}

def script_edits():
    return [{'id': 'e1', 'kind': 'filler', 'text': 'um', 'approved': False, 'applied': True}, {'id': 'e2', 'kind': 'stutter', 'text': 'the the', 'approved': False, 'applied': True}, {'id': 'e3', 'kind': 'retake', 'text': 'first take', 'approved': False, 'applied': True}, {'id': 'e4', 'kind': 'dead_signoff', 'text': 'so yeah bye', 'approved': False, 'applied': True}, {'id': 'e5', 'kind': 'meaning', 'text': 'drop the price line', 'approved': True, 'applied': True}]

def segments():
    return [{'id': 'hook', 'start_s': 0.0, 'end_s': 3.0, 'label': 'Hook line', 'source_in_s': 1.0, 'source_out_s': 4.0, 'voice_start_s': 1.02, 'voice_stop_s': 3.98, 'transcript_start_s': 1.3, 'transcript_end_s': 4.2, 'breath': {'kept_s': 0.1, 'gain_db': -48.0}}, {'id': 'point', 'start_s': 3.0, 'end_s': 6.0, 'label': 'Main point', 'source_in_s': 5.0, 'source_out_s': 8.0, 'voice_start_s': 5.0, 'voice_stop_s': 8.0, 'transcript_start_s': 5.4, 'transcript_end_s': 7.8, 'breath': {'kept_s': 0.0, 'gain_db': 0.0}}, {'id': 'proof', 'start_s': 6.0, 'end_s': 9.0, 'label': 'Proof line', 'source_in_s': 9.5, 'source_out_s': 12.5, 'voice_start_s': 9.48, 'voice_stop_s': 12.5, 'transcript_start_s': 9.9, 'transcript_end_s': 12.1, 'breath': {'kept_s': 0.12, 'gain_db': -52.0}}, {'id': 'close', 'start_s': 9.0, 'end_s': 12.0, 'label': 'Close line', 'source_in_s': 14.0, 'source_out_s': 17.0, 'voice_start_s': 14.0, 'voice_stop_s': 17.03, 'transcript_start_s': 13.7, 'transcript_end_s': 17.4, 'breath': {'kept_s': 0.0, 'gain_db': 0.0}}]

def captions():
    return [{'start_s': 0.0, 'end_s': 3.0, 'text': 'The tide log writes itself', 'segment': 'hook', 'source_start_s': 1.0, 'source_end_s': 4.0}, {'start_s': 3.0, 'end_s': 6.0, 'text': 'Panels reveal the day', 'segment': 'point', 'source_start_s': 5.0, 'source_end_s': 8.0}, {'start_s': 6.0, 'end_s': 9.0, 'text': 'The dial shows the tide', 'segment': 'proof', 'source_start_s': 9.5, 'source_end_s': 12.5}, {'start_s': 9.0, 'end_s': 12.0, 'text': 'Start free today', 'segment': 'close', 'source_start_s': 14.0, 'source_end_s': 17.0}]


def kwargs():
    return {"hook": {"text": "The tide log writes itself",
                     "at_s": 0.5},
            "exports": [{"kind": "mp4", "sha256": "e" * 64,
                         "aspect": "9:16", "width": 1080,
                         "height": 1920}],
            "verification": {"verified": True,
                             "listened": True,
                             "transcript_match": 0.98,
                             "frames": 288,
                             "sha256": "e" * 64},
            "captions": captions(),
            "probes": [{"t_s": 1.5,
                        "expect_segment": "hook"},
                       {"t_s": 7.5,
                        "expect_segment": "proof"},
                       {"t_s": 11.0,
                        "expect_segment": "close"}],
            "duration_s": 12.0, "fps": 24}


def args_kwargs():
    return (("soundcut-demo", source(), script_edits(),
             segments()), kwargs())


def bundle(licence="contract-only", caps=None,
           unlabel=False):
    segs = segments()
    if unlabel:
        segs[1]["label"] = ""
    kw = kwargs()
    if caps is not None:
        kw["captions"] = caps
    rendered = soundcut.soundcut_compile(
        "soundcut-demo", source(), script_edits(), segs,
        **kw)
    return {"board": {"name": "soundcut-demo"},
            "licence": licence, "title": "soundcut-demo",
            "source": source(),
            "script_edits": script_edits(),
            "segments": segs, **kw,
            "rendered": rendered, "status": "completed"}


def report_of(data):
    return soundcut.soundcut_report(
        soundcut.soundcut_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def mutated(mutate):
    data = bundle()
    mutate(data)
    data["rendered"] = soundcut.soundcut_compile(
        data["title"], data["source"],
        data["script_edits"], data["segments"],
        **soundcut._soundcut_kwargs(data))
    return report_of(data)


class SoundcutCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = soundcut.soundcut_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["edits"], 5)
        self.assertEqual(out["stats"]["segments"], 4)
        self.assertEqual(out["stats"]["removed_s"], 8.0)
        self.assertEqual(out["stats"]["breath_slivers"], 2)
        self.assertEqual(out["frames"], 288)

    def test_at_proof(self):
        args, kw = args_kwargs()
        state = soundcut.soundcut_at(*args, 1.5, **kw)
        self.assertEqual(state["sha256"], AT_SHA)
        self.assertEqual(state["frame"], 36)
        self.assertEqual(state["segment"], "hook")
        self.assertEqual(state["source_t_s"], 2.5)
        self.assertTrue(state["hook_active"])

    def test_at_out_of_range(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            soundcut.soundcut_at(*args, 12.0, **kw)
        with self.assertRaises(ValueError):
            soundcut.soundcut_at(*args, -1.0, **kw)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (soundcut.soundcut_svg_text, SVG_SHA),
            (soundcut.soundcut_chapters_text,
             CHAPTERS_SHA),
            (soundcut.soundcut_manifest_text,
             MANIFEST_SHA),
            (soundcut.soundcut_export_json_text,
             EXPORT_JSON_SHA),
            (soundcut.soundcut_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertEqual(digest, want)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = soundcut.soundcut_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_and_fps(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            soundcut.soundcut_compile("", *args[1:], **kw)
        kw["fps"] = 0
        with self.assertRaises(ValueError):
            soundcut.soundcut_compile(*args, **kw)

    def test_no_segments_raises(self):
        with self.assertRaises(ValueError):
            soundcut.soundcut_compile(
                "x", source(), script_edits(), [],
                **kwargs())


class SoundcutGateTests(unittest.TestCase):
    def test_good_bad_warn_hashes(self):
        self.assertEqual(report_sha(report_of(bundle())),
                         GOOD_SHA)
        bad = report_of(bundle(licence="MIT", caps=[]))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)
        warn = report_of(bundle(unlabel=True))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)

    def test_source_touched_blocks(self):
        def mut(d):
            d["source"]["cloud"] = True
        rep = mutated(mut)
        self.assertIn("soundcut-source-touched",
                      rep["by_code"])

    def test_bad_private_copy_blocks(self):
        def mut(d):
            d["source"]["private_copy"]["hardlink"] = False
        rep = mutated(mut)
        self.assertIn("soundcut-bad-private-copy",
                      rep["by_code"])

    def test_meaning_unapproved_blocks(self):
        def mut(d):
            d["script_edits"][4]["approved"] = False
        rep = mutated(mut)
        self.assertIn("soundcut-meaning-unapproved",
                      rep["by_code"])

    def test_hook_late_blocks(self):
        def mut(d):
            d["hook"]["at_s"] = 3.5
        rep = mutated(mut)
        self.assertIn("soundcut-bad-hook", rep["by_code"])

    def test_unanchored_blocks(self):
        def mut(d):
            d["segments"][0]["voice_start_s"] = 0.5
        rep = mutated(mut)
        self.assertIn("soundcut-unanchored",
                      rep["by_code"])

    def test_breath_loud_blocks(self):
        def mut(d):
            d["segments"][0]["breath"]["gain_db"] = -10.0
        rep = mutated(mut)
        self.assertIn("soundcut-breath-loud",
                      rep["by_code"])

    def test_breath_long_blocks(self):
        def mut(d):
            d["segments"][0]["breath"]["kept_s"] = 0.4
        rep = mutated(mut)
        self.assertIn("soundcut-breath-loud",
                      rep["by_code"])

    def test_caption_removed_blocks(self):
        def mut(d):
            d["captions"][0]["source_end_s"] = 4.5
        rep = mutated(mut)
        self.assertIn("soundcut-caption-removed",
                      rep["by_code"])

    def test_not_listened_blocks(self):
        def mut(d):
            d["verification"]["listened"] = False
        rep = mutated(mut)
        self.assertIn("soundcut-not-listened",
                      rep["by_code"])

    def test_low_match_blocks(self):
        def mut(d):
            d["verification"]["transcript_match"] = 0.9
        rep = mutated(mut)
        self.assertIn("soundcut-not-listened",
                      rep["by_code"])

    def test_probe_mismatch_blocks(self):
        def mut(d):
            d["probes"][0]["expect_segment"] = "close"
        rep = mutated(mut)
        self.assertIn("soundcut-probe-mismatch",
                      rep["by_code"])

    def test_tiling_blocks(self):
        def mut(d):
            d["segments"][1]["start_s"] = 3.5
            d["segments"][1]["end_s"] = 6.5
        rep = mutated(mut)
        self.assertTrue(rep["errors"] >= 1)

    def test_duplicate_edit_blocks(self):
        def mut(d):
            d["script_edits"].append(
                dict(d["script_edits"][0]))
        rep = mutated(mut)
        self.assertIn("soundcut-bad-edit", rep["by_code"])

    def test_unapplied_warns(self):
        def mut(d):
            d["script_edits"][0]["applied"] = False
        rep = mutated(mut)
        self.assertIn("soundcut-unapplied-edit",
                      rep["by_code"])
        self.assertEqual(rep["errors"], 0)

    def test_rendered_mismatch(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                sha256="0" * 64)
        rep = report_of(data)
        self.assertIn("soundcut-rendered-mismatch",
                      rep["by_code"])

    def test_failed_status(self):
        data = bundle()
        data["status"] = "failed"
        rep = report_of(data)
        self.assertIn("soundcut-output-failed",
                      rep["by_code"])

    def test_waiver(self):
        data = bundle(licence="MIT", caps=[])
        data["accepted"] = [
            {"code": "soundcut-licence",
             "reason": "declared for the test"}]
        rep = report_of(data)
        self.assertEqual(rep["errors"], 1)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_seven(self):
        coverage = soundcut.soundcut_coverage()
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "source", "script", "cuts",
             "captions", "listen", "ship"])

    def test_text_and_check(self):
        plan = soundcut.soundcut_plan(bundle())
        check = soundcut.soundcut_check(plan)
        self.assertTrue(check["ok"])
        text = soundcut.soundcut_text(plan)
        self.assertIn("soundcut_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = soundcut.HANDLERS["film.soundcut"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["soundcut_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = soundcut.HANDLERS["film.soundcut"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/soundcut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 338)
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
            report_sha(demo["soundcut_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["soundcut_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["soundcut_failure"]), BAD_SHA)


class SoundcutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.soundcut", soundcut.HANDLERS)
        self.assertIn("film.soundcut", soundcut.INFO)
        self.assertEqual(len(core.HANDLERS), 359)
        plan_dict = core.plan(
            "قطع صوت مرتكز محلي نَفَس خطاف "
            "soundcut shorts voice breath")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.soundcut", ids)


class SoundcutExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kw = args_kwargs()
        kw["probes"] = []
        out = soundcut.soundcut_compile(*args, **kw)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = segments()
        snapshot = copy.deepcopy(rows)
        soundcut.soundcut_compile(
            "soundcut-demo", source(), script_edits(),
            rows, **kwargs())
        self.assertEqual(rows, snapshot)

    def test_probe_states(self):
        args, kw = args_kwargs()
        out = soundcut.soundcut_compile(*args, **kw)
        self.assertTrue(
            all(r["passed"] for r in out["probes"]))

    def test_duration_derived(self):
        args, kw = args_kwargs()
        kw["duration_s"] = None
        out = soundcut.soundcut_compile(*args, **kw)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
