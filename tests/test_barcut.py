"""اختبارات بوابة film.barcut (فيديو الحركة المقطوع
على الإيقاع).

مقطع إثبات القلم الحي نفسه (barcut-demo: حقيقتان
وسطرا نص مستشهدان و18 كلمة محاذاة و3 مشاهد و13 مرحلة
خط عند 120 BPM وبار ثانيتين ولحامتان)؛ حقائق الإثبات
معاد إنتاجها بالهاش: التجميع والجيدة والسيئة
(رخصة MIT وسطر بلا استشهاد) والتحذيرية (كلمة The بثقة
تحت 0.8) وat وSVG والفصول والبيان وتصدير JSON/CSV
كلها مطابقة لملفات إثبات القلم المنشورة. ورقة PNG هنا
مختلفة عن ورقة القلم المنشورة المركّبة؛ موثّق بصدق
ولا يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import barcut, core

POS = ('title', 'facts', 'script', 'alignment', 'scenes', 'music', 'pipeline', 'edition')
KW = ('audio', 'exports', 'probes')
GOOD_SHA = "ba6eabf2f3dfc1e3296ac2ed4a0728e696cfce430935977b8b2e9fe96dd28d9f"
BAD_SHA = "d27777c3da0ab0d5e8b865f7835ed2698995131b24e298f134734c904cb15a18"
WARN_SHA = "d9ed08754465b735ca0a2f0fe658012c7b3de2bd669975d7af7fa86b4122f7f2"
COMPILE_SHA = "c4be03e5a412b4a7154ead7f897792bff08e6b40baee17deb436634ebca265a6"
AT_SHA = "d984a23d84b0be28365b4218476a7989d065f927cc0afd118586cd5833419f5d"
SVG_SHA = "2aa016394f4a00e42477e9b66caf489841e7ce017c8d6c2fa90bd71a1fa75f60"
CHAPTERS_SHA = "e179fbeaab79c9680c596804e369bfb34856550b88968f0ce489a4dce7fd4566"
MANIFEST_SHA = "b5734c328839ffd735e23fd2a86f6d339490c4ab9f19b098ccc70d40d0936fca"
EXPORT_JSON_SHA = "8460138a2b9afbd38725295e5152ed17fcea6b26e8ded336b9640fa9a9ee6d8a"
EXPORT_CSV_SHA = "db8f77843498b175141a5553df39554f3de6416cda2c768d7688c227e1222145"
PNG_SHA = "aa38b12aab434797fa8b9f843b48353d7dd2b5468cfb6ecc1df85fb04afd104f"

DATA = {'alignment': [{'confidence': 0.95,
                'end_s': 0.4,
                'start_s': 0.0,
                'word': 'The'},
               {'confidence': 0.95,
                'end_s': 0.9,
                'start_s': 0.5,
                'word': 'tide'},
               {'confidence': 0.95,
                'end_s': 1.4,
                'start_s': 1.0,
                'word': 'log'},
               {'confidence': 0.95,
                'end_s': 1.9,
                'start_s': 1.5,
                'word': 'writes'},
               {'confidence': 0.95,
                'end_s': 2.4,
                'start_s': 2.0,
                'word': 'itself'},
               {'confidence': 0.95,
                'end_s': 2.9,
                'start_s': 2.5,
                'word': 'Panels'},
               {'confidence': 0.95,
                'end_s': 3.4,
                'start_s': 3.0,
                'word': 'reveal'},
               {'confidence': 0.95,
                'end_s': 3.9,
                'start_s': 3.5,
                'word': 'the'},
               {'confidence': 0.95,
                'end_s': 4.4,
                'start_s': 4.0,
                'word': 'day'},
               {'confidence': 0.95,
                'end_s': 4.9,
                'start_s': 4.5,
                'word': 'The'},
               {'confidence': 0.95,
                'end_s': 5.4,
                'start_s': 5.0,
                'word': 'dial'},
               {'confidence': 0.95,
                'end_s': 5.9,
                'start_s': 5.5,
                'word': 'shows'},
               {'confidence': 0.95,
                'end_s': 6.4,
                'start_s': 6.0,
                'word': 'the'},
               {'confidence': 0.95,
                'end_s': 6.9,
                'start_s': 6.5,
                'word': 'tide'},
               {'confidence': 0.95,
                'end_s': 7.4,
                'start_s': 7.0,
                'word': 'Start'},
               {'confidence': 0.95,
                'end_s': 7.9,
                'start_s': 7.5,
                'word': 'free'},
               {'confidence': 0.95,
                'end_s': 8.4,
                'start_s': 8.0,
                'word': 'today'},
               {'confidence': 0.95,
                'end_s': 8.9,
                'start_s': 8.5,
                'word': 'now'}],
 'audio': {'measured_lufs': -14.2, 'true_peak_dbtp': -1.5},
 'edition': {'duration_s': 12.0,
             'font_licence': 'SIL OFL',
             'fps': 30.0,
             'height': 1080,
             'project_id': 'bc-glass',
             'restyle_of': 'bc-comic',
             'style': 'glass',
             'width': 1920},
 'exports': [{'height': 1080,
              'kind': 'master',
              'sha256': 'dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd',
              'width': 1920},
             {'height': 1080,
              'kind': 'social',
              'sha256': 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee',
              'width': 1080}],
 'facts': [{'id': 'f1', 'source': 'release notes', 'verified': True},
           {'id': 'f2', 'source': 'tide table', 'verified': True}],
 'music': {'beats_per_bar': 4,
           'bpm': 120.0,
           'duck_db': 5.0,
           'licence': 'own',
           'splice_bars': [0, 3]},
 'pipeline': [{'sha256': '0000000000000000000000000000000000000000000000000000000000000001',
               'stage': 'facts'},
              {'sha256': '0000000000000000000000000000000000000000000000000000000000000002',
               'stage': 'script'},
              {'sha256': '0000000000000000000000000000000000000000000000000000000000000003',
               'stage': 'audio'},
              {'sha256': '0000000000000000000000000000000000000000000000000000000000000004',
               'stage': 'alignment'},
              {'sha256': '0000000000000000000000000000000000000000000000000000000000000005',
               'stage': 'beatgrid'},
              {'sha256': '0000000000000000000000000000000000000000000000000000000000000006',
               'stage': 'music'},
              {'sha256': '0000000000000000000000000000000000000000000000000000000000000007',
               'stage': 'timeline'},
              {'sha256': '0000000000000000000000000000000000000000000000000000000000000008',
               'stage': 'composition'},
              {'clean': True,
               'sha256': '0000000000000000000000000000000000000000000000000000000000000009',
               'stage': 'lint'},
              {'sha256': '000000000000000000000000000000000000000000000000000000000000000a',
               'stage': 'snapshot'},
              {'sha256': '000000000000000000000000000000000000000000000000000000000000000b',
               'stage': 'render'},
              {'sha256': '000000000000000000000000000000000000000000000000000000000000000c',
               'stage': 'remux'},
              {'sha256': '000000000000000000000000000000000000000000000000000000000000000d',
               'stage': 'social'}],
 'probes': [{'expect_scene': 'hook', 't_s': 1.0},
            {'expect_scene': 'close', 't_s': 9.0}],
 'scenes': [{'end_s': 4.0,
             'id': 'hook',
             'label': 'Hook',
             'reveals_s': [0.0, 2.0],
             'start_s': 0.0},
            {'end_s': 8.0,
             'id': 'explain',
             'label': 'Explain',
             'reveals_s': [4.0, 6.0],
             'start_s': 4.0},
            {'end_s': 12.0,
             'id': 'close',
             'label': 'Close',
             'reveals_s': [8.0],
             'start_s': 8.0}],
 'script': [{'fact_ids': ['f1'], 'text': 'The tide log writes itself'},
            {'fact_ids': ['f2'], 'text': 'Panels reveal the day'}],
 'title': 'barcut-demo'}


def bundle(licence="contract-only", mut=None):
    d = copy.deepcopy(DATA)
    if mut:
        mut(d)
    args = tuple(d[k] for k in POS)
    kw = {k: d[k] for k in KW}
    rendered = barcut.barcut_compile(*args, **kw)
    out = {"board": {"name": d["title"]},
           "licence": licence, "rendered": rendered,
           "status": "completed"}
    for k in POS:
        out[k] = d[k]
    out.update(kw)
    return out


def report_of(data):
    return barcut.barcut_report(barcut.barcut_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def mutated(mutate):
    data = bundle(mut=mutate)
    return report_of(data)


def args_kwargs():
    d = copy.deepcopy(DATA)
    return (tuple(d[k] for k in POS),
            {k: d[k] for k in KW})



class BarcutCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = barcut.barcut_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["facts"], 2)
        self.assertEqual(out["stats"]["words"], 18)
        self.assertEqual(out["stats"]["scenes"], 3)
        self.assertEqual(out["stats"]["stages"], 13)
        self.assertEqual(out["stats"]["bar_s"], 2.0)
        self.assertEqual(out["stats"]["splice_times_s"],
                         [0.0, 6.0])

    def test_bar_s(self):
        self.assertEqual(barcut.barcut_bar_s(120, 4), 2.0)
        self.assertEqual(barcut.barcut_bar_s(60, 3), 3.0)

    def test_at_proof(self):
        args, kw = args_kwargs()
        state = barcut.barcut_at(*args, 1.0, **kw)
        self.assertEqual(state["sha256"], AT_SHA)
        self.assertEqual(state["scene"], "hook")
        self.assertEqual(state["word"], "log")
        self.assertTrue(state["ducked"])

    def test_at_out_of_range(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            barcut.barcut_at(*args, 99.0, **kw)
        with self.assertRaises(ValueError):
            barcut.barcut_at(*args, -1.0, **kw)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (barcut.barcut_svg_text, SVG_SHA),
            (barcut.barcut_chapters_text, CHAPTERS_SHA),
            (barcut.barcut_manifest_text, MANIFEST_SHA),
            (barcut.barcut_export_json_text, EXPORT_JSON_SHA),
            (barcut.barcut_export_csv_text, EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertEqual(digest, want)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = barcut.barcut_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_raises(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            barcut.barcut_compile("", *args[1:], **kw)

    def test_no_probes(self):
        args, kw = args_kwargs()
        kw["probes"] = []
        out = barcut.barcut_compile(*args, **kw)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        args, kw = args_kwargs()
        snapshot = copy.deepcopy(args)
        barcut.barcut_compile(*args, **kw)
        self.assertEqual(args, snapshot)


class BarcutGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["barcut_ready"])
        bad = report_of(bundle(
            licence="MIT",
            mut=lambda d: d["script"].append(
                {"text": "Uncited claim", "fact_ids": []})))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)
        warn = report_of(bundle(
            mut=lambda d: d["alignment"][0].update(
                confidence=0.5)))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_uncited_line_blocks(self):
        rep = mutated(lambda d: d["script"][0].update(
            fact_ids=[]))
        self.assertIn("barcut-uncited-line", rep["by_code"])

    def test_off_beat_cut_blocks(self):
        def mut(d):
            d["scenes"][0]["end_s"] = 3.7
            d["scenes"][1]["start_s"] = 3.7
        rep = mutated(mut)
        self.assertIn("barcut-off-beat-cut", rep["by_code"])

    def test_bad_splice_blocks(self):
        def mut(d):
            d["music"]["splice_bars"] = [0, 2.5]
        rep = mutated(mut)
        self.assertIn("barcut-bad-splice", rep["by_code"])

    def test_pipeline_order_blocks(self):
        def mut(d):
            d["pipeline"][0], d["pipeline"][1] = \
                d["pipeline"][1], d["pipeline"][0]
        rep = mutated(mut)
        self.assertIn("barcut-bad-pipeline", rep["by_code"])

    def test_lint_not_clean_blocks(self):
        def mut(d):
            for p in d["pipeline"]:
                if p["stage"] == "lint":
                    p["clean"] = False
        rep = mutated(mut)
        self.assertIn("barcut-bad-pipeline", rep["by_code"])

    def test_bad_edition_blocks(self):
        rep = mutated(lambda d: d["edition"].update(
            style="unknown"))
        self.assertIn("barcut-bad-edition", rep["by_code"])

    def test_bad_audio_blocks(self):
        rep = mutated(lambda d: d["audio"].update(
            measured_lufs=-30.0))
        self.assertIn("barcut-bad-audio", rep["by_code"])

    def test_probe_mismatch_blocks(self):
        rep = mutated(lambda d: d["probes"][0].update(
            expect_scene="close"))
        self.assertIn("barcut-probe-mismatch", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("barcut-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["barcut_verified"])

    def test_accepted_waiver(self):
        data = bundle(mut=lambda d: d["alignment"][0].update(
            confidence=0.5))
        data["accepted"] = [{
            "code": "barcut-low-confidence",
            "reason": "hand-checked word"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = barcut.barcut_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "facts", "alignment",
                          "cuts", "music", "pipeline",
                          "edition", "ship"])

    def test_text_and_check(self):
        plan = barcut.barcut_plan(bundle())
        check = barcut.barcut_check(plan)
        self.assertTrue(check["ok"])
        text = barcut.barcut_text(plan)
        self.assertIn("barcut_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            barcut.barcut_check({})
        self.assertEqual(str(ctx.exception),
                         "not a barcut_plan dict")

    def test_handler_measure_and_declared(self):
        handler = barcut.HANDLERS["film.barcut"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["barcut_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = barcut.HANDLERS["film.barcut"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class BarcutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.barcut", barcut.HANDLERS)
        self.assertIn("film.barcut", barcut.INFO)
        self.assertEqual(len(core.HANDLERS), 345)
        plan_dict = core.plan(
            "إيقاع بارات barcut motion video beat cut")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.barcut", ids)

    def test_factory_binding(self):
        self.assertEqual(barcut.barcut_check.__name__,
                         "barcut_check")
        self.assertEqual(barcut.barcut_check.__module__,
                         "white_rose.barcut")
        self.assertIn("barcut_plan",
                      barcut.barcut_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/barcut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 342)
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
            report_sha(demo["barcut_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["barcut_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["barcut_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
