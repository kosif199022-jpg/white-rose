"""اختبارات بوابة film.shortpack (استوديو شورت محلي).

مقطع إثبات القلم الحي نفسه (shortpack-demo: مجلد
استوديو واحد ونص first-short بثلاثة خطافات وشاذات
وسيطها 1100 ومأخذ 12 ثانية بصمت وإعادة وتحرير
1080x1920 عند ‎-14 LUFS)؛ حقائق الإثبات معاد إنتاجها
بالهاش: التجميع والجيدة والسيئة (رخصة MIT وتعليق
عند y=300 خارج منطقة الأمان) وat وSVG والفصول
والبيان وتصدير JSON/CSV كلها مطابقة لملفات إثبات
القلم المنشورة. التحذيرية خاصة بالوردة (أفضل خطاف
تحت 5؛ القلم لا تحذير عنده) وموثّقة. ورقة PNG هنا
مختلفة عن ورقة القلم المنشورة المركّبة؛ موثّق بصدق
ولا يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, shortpack

POS = ('title', 'workspace', 'scripts', 'takes', 'edits')
KW = ('exports', 'probes')
GOOD_SHA = "53cbe6a9fc8dbb270b4e1f143630af3ed1d4e7bceea220e9b0ac4d7dc2359616"
BAD_SHA = "640408651f6471a89c68ff9f028e4a84dce7d80c2fd0f75760f0c06f7bc40c7f"
WARN_SHA = "114cb083a8ed240bbfda0bc53909aabb98af7910957c6b5c08f8c3626d1161f2"
COMPILE_SHA = "3e91f08a5c796e0628c2ab129b2ae4dc43e8c8690709464d6fb7801d93c2126f"
AT_SHA = "e22902f20eca948812a6e5685b6e5649a423c73f902ef923f7c33d461bfc21ee"
SVG_SHA = "510f3b02be20fd1cecf669900a44c0b5cd4beaddcaa0c4f9018f46dede30e1a2"
CHAPTERS_SHA = "b66e75b3c62bc03c8cb18c9d242d2c0eff1bbf53026c4cf70541f5f8609b68fd"
MANIFEST_SHA = "bc4daea8d9306e7171dac0e2c050fef9fbd4d0f907801d1b4e055ea2908ab2f7"
EXPORT_JSON_SHA = "12bdd50cc1c432fe389fc9c99f721b9037d2b2e3590615481b598b768fb4bbda"
EXPORT_CSV_SHA = "014be3f33be5dc6cc5cf5a69a5fc8c99781c564789a0c67ca6ecc61e63113c3f"
PNG_SHA = "bfc8b70971b9add7e9ee897a3d893893689dc34e83a5b4ae895763ad11b52535"
WEAK_HOOK = ("watch this thing that i made for you today "
             "please and tell me what you think about it "
             "now ok")

DATA = {'edits': [{'caption_y': 1400,
            'height': 1920,
            'id': 'short-first-short',
            'lufs': -14,
            'outputs': ['mp4', 'srt', 'post'],
            'script': 'first-short',
            'take': 'take-1',
            'width': 1080}],
 'exports': [{'kind': 'mp4',
              'sha256': 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee'},
             {'kind': 'srt',
              'sha256': 'ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff'},
             {'kind': 'post',
              'sha256': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'}],
 'probes': [{'edit': 'short-first-short'}],
 'scripts': [{'hooks': [{'formula': 'mistake',
                         'text': 'Stop making this 1 mistake'},
                        {'formula': 'question',
                         'text': 'Why nobody watches your first '
                                 'short?'},
                        {'formula': 'number',
                         'text': 'The free fix in 3 steps'}],
              'id': 'first-short',
              'outlier_views': [1000, 1200, 900, 1100, 5000],
              'pace_wpm': 160,
              'rehook_s': 12,
              'words': 120}],
 'takes': [{'duration_s': 12.0,
            'id': 'take-1',
            'retakes': [[7.5, 8.5]],
            'words': [{'end': 0.5, 'start': 0.2, 'w': 'stop'},
                      {'end': 0.85, 'start': 0.55, 'w': 'making'},
                      {'end': 1.2, 'start': 0.9, 'w': 'this'},
                      {'end': 1.55, 'start': 1.25, 'w': 'mistake'},
                      {'end': 1.9, 'start': 1.6, 'w': 'with'},
                      {'end': 2.25, 'start': 1.95, 'w': 'your'},
                      {'end': 2.6, 'start': 2.3, 'w': 'first'},
                      {'end': 2.95, 'start': 2.65, 'w': 'short'},
                      {'end': 4.8, 'start': 4.5, 'w': 'here'},
                      {'end': 5.15, 'start': 4.85, 'w': 'is'},
                      {'end': 5.5, 'start': 5.2, 'w': 'the'},
                      {'end': 5.85, 'start': 5.55, 'w': 'free'},
                      {'end': 6.2, 'start': 5.9, 'w': 'fix'},
                      {'end': 6.55, 'start': 6.25, 'w': 'nobody'},
                      {'end': 6.9, 'start': 6.6, 'w': 'shows'},
                      {'end': 7.25, 'start': 6.95, 'w': 'you'},
                      {'end': 7.9, 'start': 7.6, 'w': 'um'},
                      {'end': 8.4, 'start': 8.0, 'w': 'again'},
                      {'end': 9.1, 'start': 8.8, 'w': 'post'},
                      {'end': 9.45, 'start': 9.15, 'w': 'it'},
                      {'end': 9.8, 'start': 9.5, 'w': 'today'},
                      {'end': 10.15, 'start': 9.85, 'w': 'and'},
                      {'end': 10.5, 'start': 10.2, 'w': 'watch'},
                      {'end': 10.85, 'start': 10.55, 'w': 'the'},
                      {'end': 11.2, 'start': 10.9, 'w': 'median'}]}],
 'title': 'shortpack-demo',
 'workspace': {'folders': ['voice.md',
                           'style.json',
                           'scripts',
                           'takes',
                           'edits'],
               'style': {'height': 1920, 'lufs': -14, 'width': 1080},
               'voice_words': 240}}

def bundle(licence="contract-only", mut=None):
    d = copy.deepcopy(DATA)
    if mut:
        mut(d)
    args = tuple(d[k] for k in POS)
    kw = {k: d[k] for k in KW}
    rendered = shortpack.shortpack_compile(*args, **kw)
    out = {"board": {"name": d["title"]},
           "licence": licence, "rendered": rendered,
           "status": "completed"}
    for k in POS:
        out[k] = d[k]
    out.update(kw)
    return out


def report_of(data):
    return shortpack.shortpack_report(shortpack.shortpack_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def mutated(mutate):
    return report_of(bundle(mut=mutate))


def args_kwargs():
    d = copy.deepcopy(DATA)
    return (tuple(d[k] for k in POS),
            {k: d[k] for k in KW})


class ShortpackCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = shortpack.shortpack_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["scripts"], 1)
        self.assertEqual(out["stats"]["takes"], 1)
        self.assertEqual(out["stats"]["edits"], 1)
        self.assertEqual(out["stats"]["edited_s"], 9.1)

    def test_median_and_hooks(self):
        self.assertEqual(shortpack.shortpack_median(
            [1000, 1200, 900, 1100, 5000]), 1100)
        self.assertEqual(
            shortpack.shortpack_median([1, 2, 3, 4]), 2.5)
        scores = [shortpack.shortpack_hook_score(h["text"])
                  for h in DATA["scripts"][0]["hooks"]]
        self.assertEqual(scores, [8.2, 8.5, 7.35])
        with self.assertRaises(ValueError):
            shortpack.shortpack_median([])

    def test_cuts_and_srt(self):
        args, kw = args_kwargs()
        out = shortpack.shortpack_compile(*args, **kw)
        take = out["takes"][0]
        self.assertEqual(len(take["removed"]), 3)
        self.assertEqual(take["words_kept"], 23)
        srt = shortpack.shortpack_srt(take["cues"])
        self.assertIn("00:00:00,200 --> ", srt)
        self.assertIn("stop making this mistake", srt)
        self.assertEqual(
            hashlib.sha256(srt.encode()).hexdigest(),
            take["srt_sha256"])

    def test_at_proof(self):
        args, kw = args_kwargs()
        state = shortpack.shortpack_at(
            *args, "short-first-short", 1.0, **kw)
        self.assertEqual(state["sha256"], AT_SHA)
        self.assertEqual(state["cue"]["text"],
                         "stop making this mistake")

    def test_at_unknown_edit(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            shortpack.shortpack_at(*args, "nope", 0.5, **kw)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (shortpack.shortpack_svg_text, SVG_SHA),
            (shortpack.shortpack_chapters_text, CHAPTERS_SHA),
            (shortpack.shortpack_manifest_text, MANIFEST_SHA),
            (shortpack.shortpack_export_json_text,
             EXPORT_JSON_SHA),
            (shortpack.shortpack_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertEqual(digest, want)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = shortpack.shortpack_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_raises(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            shortpack.shortpack_compile("", *args[1:], **kw)

    def test_deepcopy_isolation(self):
        args, kw = args_kwargs()
        snapshot = copy.deepcopy(args)
        shortpack.shortpack_compile(*args, **kw)
        self.assertEqual(args, snapshot)


class ShortpackGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["shortpack_ready"])
        bad = report_of(bundle(
            licence="MIT",
            mut=lambda d: d["edits"][0].update(
                caption_y=300)))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def warn_mut(d):
            for hook in d["scripts"][0]["hooks"]:
                hook["text"] = WEAK_HOOK
        warn = report_of(bundle(mut=warn_mut))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_bad_workspace_blocks(self):
        rep = mutated(lambda d: d["workspace"].update(
            folders=["scripts"]))
        self.assertIn("shortpack-bad-workspace",
                      rep["by_code"])

    def test_bad_hooks_block(self):
        rep = mutated(lambda d: d["scripts"][0].update(
            hooks=d["scripts"][0]["hooks"][:2]))
        self.assertIn("shortpack-bad-hooks", rep["by_code"])

    def test_bad_outliers_block(self):
        rep = mutated(lambda d: d["scripts"][0].update(
            outlier_views=[100, 110, 90, 105, 120]))
        self.assertIn("shortpack-bad-outliers", rep["by_code"])

    def test_bad_cuts_block(self):
        rep = mutated(lambda d: d["takes"][0].update(
            duration_s=1.0))
        self.assertIn("shortpack-bad-cuts", rep["by_code"])

    def test_bad_edit_blocks(self):
        rep = mutated(lambda d: d["edits"][0].update(
            outputs=["mp4"]))
        self.assertIn("shortpack-bad-edit", rep["by_code"])

    def test_bad_captions_block(self):
        rep = mutated(lambda d: d["edits"][0].update(
            caption_y=1800))
        self.assertIn("shortpack-bad-captions", rep["by_code"])

    def test_bad_export_blocks(self):
        rep = mutated(lambda d: d["exports"][0].update(
            sha256="nope"))
        self.assertIn("shortpack-bad-export", rep["by_code"])

    def test_probe_mismatch_blocks(self):
        rep = mutated(lambda d: d["probes"][0].update(
            expect_srt_sha256="0" * 64))
        self.assertIn("shortpack-probe-mismatch",
                      rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("shortpack-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["shortpack_verified"])

    def test_accepted_waiver(self):
        def warn_mut(d):
            for hook in d["scripts"][0]["hooks"]:
                hook["text"] = WEAK_HOOK
        data = bundle(mut=warn_mut)
        data["accepted"] = [{
            "code": "shortpack-weak-hook",
            "reason": "hook reviewed"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = shortpack.shortpack_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "workspace", "hooks",
                          "outliers", "cuts", "captions",
                          "edit", "ship"])

    def test_text_and_check(self):
        plan = shortpack.shortpack_plan(bundle())
        check = shortpack.shortpack_check(plan)
        self.assertTrue(check["ok"])
        text = shortpack.shortpack_text(plan)
        self.assertIn("shortpack_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            shortpack.shortpack_check({})
        self.assertEqual(str(ctx.exception),
                         "not a shortpack_plan dict")

    def test_handler_measure_and_declared(self):
        handler = shortpack.HANDLERS["film.shortpack"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["shortpack_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = shortpack.HANDLERS["film.shortpack"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ShortpackRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.shortpack", shortpack.HANDLERS)
        self.assertIn("film.shortpack", shortpack.INFO)
        self.assertEqual(len(core.HANDLERS), 381)
        plan_dict = core.plan(
            "استوديو شورت shortpack hooks outliers srt")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.shortpack", ids)

    def test_factory_binding(self):
        self.assertEqual(
            shortpack.shortpack_check.__name__,
            "shortpack_check")
        self.assertEqual(
            shortpack.shortpack_check.__module__,
            "white_rose.shortpack")
        self.assertIn("shortpack_plan",
                      shortpack.shortpack_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/shortpack_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 345)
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
            report_sha(demo["shortpack_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["shortpack_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["shortpack_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
