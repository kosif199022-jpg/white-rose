"""اختبارات بوابة film.sourcecarry (ما فقده المخرج).

مقطع إثبات القلم الحي نفسه (sourcecarry-demo: مصدر
4 مجارٍ بترجمة eng وفصلين، ومخرج 3 مجارٍ بدقة
ومعدل وقنوات ومعدل عينة أهبط، وخمسة فقد معلنة)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع والجيدة
والسيئة (رخصة MIT وفقد غير معلن) وSVG والفصول
والبيان وتصدير JSON/CSV وورقة PNG كلها مطابقة
لملفات إثبات القلم المنشورة. التحذيرية خاصة بالوردة
(مجارٍ مكتسبة؛ القلم يبلّغ الكسب ولا يحذّر)
وموثّقة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, sourcecarry

GOOD_SHA = "3f1f4c3d8d7f93fb7fdf898c37460d2cdb9db63eef33e959d0b49f43513245d8"
BAD_SHA = "4a308a2af24fd2e03755c678b6897c18fb2f3a9a8724143d464776bfcbe8cad2"
WARN_SHA = "ecf80edfa1bb5e0d66a70461495653fb302502b0f84e7dbd293e3308712f9fca"
COMPILE_SHA = "b137a5941143dd22dd833b23e4ffd9ec4d7546c09d090fe5d75771538a63de0d"
SVG_SHA = "0602c735"
CHAPTERS_SHA = "754566d0"
MANIFEST_SHA = "f7fcfe69"
EXPORT_JSON_SHA = "867e2789"
EXPORT_CSV_SHA = "c66a8bd3"
PNG_SHA = "95f22e1cdbd4481c829176bcbabd1746a0ffad1ca2025b65c4b31070637b5a20"

DATA = {'declared_losses': [{'code': 'stream-dropped:subtitle:eng',
                      'reason': 'declared for the 9:16 '
                                'short export'},
                     {'code': 'resolution-down',
                      'reason': 'declared for the 9:16 '
                                'short export'},
                     {'code': 'fps-down',
                      'reason': 'declared for the 9:16 '
                                'short export'},
                     {'code': 'channels-down',
                      'reason': 'declared for the 9:16 '
                                'short export'},
                     {'code': 'sample-rate-down',
                      'reason': 'declared for the 9:16 '
                                'short export'}],
 'output': {'bytes': 30375,
            'chapters': [{'end_s': 1.0,
                          'start_s': 0.0,
                          'title': 'intro'},
                         {'end_s': 2.0,
                          'start_s': 1.0,
                          'title': 'outro'}],
            'duration_s': 2.0,
            'format': 'mov,mp4,m4a,3gp,3g2,mj2',
            'name': 'sourcecarry_output.mp4',
            'sha256': '5f448ec1d3943c78c3e06bc3c3383b61a8586dfa3fead1466bff4d6cb8fb8c6b',
            'streams': [{'channels': 0,
                         'codec': 'h264',
                         'color_primaries': '',
                         'color_space': 'bt709',
                         'color_transfer': '',
                         'fps': 15.0,
                         'height': 120,
                         'index': 0,
                         'kind': 'video',
                         'language': 'und',
                         'sample_rate': 0,
                         'title': '',
                         'width': 160},
                        {'channels': 1,
                         'codec': 'aac',
                         'color_primaries': '',
                         'color_space': '',
                         'color_transfer': '',
                         'fps': 0.0,
                         'height': 0,
                         'index': 1,
                         'kind': 'audio',
                         'language': 'und',
                         'sample_rate': 22050,
                         'title': '',
                         'width': 0},
                        {'channels': 0,
                         'codec': 'bin_data',
                         'color_primaries': '',
                         'color_space': '',
                         'color_transfer': '',
                         'fps': 0.0,
                         'height': 0,
                         'index': 2,
                         'kind': 'data',
                         'language': 'eng',
                         'sample_rate': 0,
                         'title': '',
                         'width': 0}]},
 'source': {'bytes': 83568,
            'chapters': [{'end_s': 1.0,
                          'start_s': 0.0,
                          'title': 'intro'},
                         {'end_s': 2.0,
                          'start_s': 1.0,
                          'title': 'outro'}],
            'duration_s': 2.0,
            'format': 'mov,mp4,m4a,3gp,3g2,mj2',
            'name': 'sourcecarry_source.mp4',
            'sha256': 'b1fa7c45f9887f30e8d46bc44e47cc153db159b5e220926bd9eb2abd6bb75ed9',
            'streams': [{'channels': 0,
                         'codec': 'h264',
                         'color_primaries': '',
                         'color_space': 'bt709',
                         'color_transfer': '',
                         'fps': 30.0,
                         'height': 240,
                         'index': 0,
                         'kind': 'video',
                         'language': 'und',
                         'sample_rate': 0,
                         'title': '',
                         'width': 320},
                        {'channels': 2,
                         'codec': 'aac',
                         'color_primaries': '',
                         'color_space': '',
                         'color_transfer': '',
                         'fps': 0.0,
                         'height': 0,
                         'index': 1,
                         'kind': 'audio',
                         'language': 'und',
                         'sample_rate': 48000,
                         'title': '',
                         'width': 0},
                        {'channels': 0,
                         'codec': 'mov_text',
                         'color_primaries': '',
                         'color_space': '',
                         'color_transfer': '',
                         'fps': 0.0,
                         'height': 0,
                         'index': 2,
                         'kind': 'subtitle',
                         'language': 'eng',
                         'sample_rate': 0,
                         'title': '',
                         'width': 0},
                        {'channels': 0,
                         'codec': 'bin_data',
                         'color_primaries': '',
                         'color_space': '',
                         'color_transfer': '',
                         'fps': 0.0,
                         'height': 0,
                         'index': 3,
                         'kind': 'data',
                         'language': 'eng',
                         'sample_rate': 0,
                         'title': '',
                         'width': 0}]}}


def bundle(licence="contract-only", mut=None):
    d = copy.deepcopy(DATA)
    if mut:
        mut(d)
    rendered = sourcecarry.sourcecarry_compile(
        "sourcecarry-demo", d["source"], d["output"],
        declared_losses=d["declared_losses"])
    return {"board": {"name": "sourcecarry-demo"},
            "licence": licence, "title": "sourcecarry-demo",
            "source": d["source"], "output": d["output"],
            "declared_losses": d["declared_losses"],
            "rendered": rendered, "status": "completed",
            "accepted": []}


def report_of(data):
    return sourcecarry.sourcecarry_report(
        sourcecarry.sourcecarry_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def mutated(mutate):
    return report_of(bundle(mut=mutate))


def args_kwargs():
    d = copy.deepcopy(DATA)
    return (("sourcecarry-demo", d["source"], d["output"]),
            {"declared_losses": d["declared_losses"]})


class SourcecarryCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = sourcecarry.sourcecarry_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["source_streams"], 4)
        self.assertEqual(out["stats"]["output_streams"], 3)
        self.assertEqual(out["stats"]["carried"], 3)
        self.assertEqual(len(out["stats"]["losses"]), 5)
        self.assertEqual(out["stats"]["undeclared"], [])

    def test_diff_names_every_loss(self):
        d = copy.deepcopy(DATA)
        diff = sourcecarry.sourcecarry_diff(
            d["source"], d["output"])
        self.assertEqual(
            [r["code"] for r in diff["losses"]],
            ["stream-dropped:subtitle:eng",
             "resolution-down", "fps-down", "channels-down",
             "sample-rate-down"])
        self.assertEqual(diff["gains"], [])

    def test_diff_colour_chapters_duration(self):
        d = copy.deepcopy(DATA)
        d["output"]["streams"][0]["color_space"] = ""
        d["output"]["chapters"] = []
        d["output"]["duration_s"] = 1.0
        codes = [r["code"] for r in
                 sourcecarry.sourcecarry_diff(
                     d["source"], d["output"])["losses"]]
        self.assertIn("colour-lost:color_space", codes)
        self.assertIn("chapters-lost", codes)
        self.assertIn("duration-shorter", codes)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (sourcecarry.sourcecarry_svg_text, SVG_SHA),
            (sourcecarry.sourcecarry_chapters_text,
             CHAPTERS_SHA),
            (sourcecarry.sourcecarry_manifest_text,
             MANIFEST_SHA),
            (sourcecarry.sourcecarry_export_json_text,
             EXPORT_JSON_SHA),
            (sourcecarry.sourcecarry_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = sourcecarry.sourcecarry_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_inputs_raise(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            sourcecarry.sourcecarry_compile(
                "", args[1], args[2], **kw)
        with self.assertRaises(ValueError):
            sourcecarry.sourcecarry_compile(
                "x", {"nope": 1}, args[2], **kw)
        with self.assertRaises(ValueError):
            sourcecarry.sourcecarry_compile(
                "x", args[1], args[2], tolerance_s=99)
        with self.assertRaises(ValueError):
            sourcecarry.sourcecarry_probe(
                "/nonexistent-sourcecarry.mp4")

    def test_deepcopy_isolation(self):
        args, kw = args_kwargs()
        snapshot = copy.deepcopy(args)
        sourcecarry.sourcecarry_compile(*args, **kw)
        self.assertEqual(args, snapshot)


class SourcecarryGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["sourcecarry_ready"])

        bad = report_of(bundle(
            licence="MIT",
            mut=lambda d: d.update(declared_losses=[])))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def warn_mut(d):
            extra = dict(d["output"]["streams"][1], index=9,
                         kind="subtitle", codec="mov_text",
                         language="ara")
            d["output"]["streams"].append(extra)
        warn = report_of(bundle(mut=warn_mut))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_undeclared_blocks(self):
        rep = mutated(lambda d: d.update(declared_losses=[]))
        self.assertIn("sourcecarry-undeclared-loss",
                      rep["by_code"])

    def test_phantom_blocks(self):
        def mut(d):
            d["declared_losses"].append(
                {"code": "duration-shorter",
                 "reason": "x"})
        rep = mutated(mut)
        self.assertIn("sourcecarry-phantom-declared",
                      rep["by_code"])

    def test_no_reason_blocks(self):
        rep = mutated(lambda d: d["declared_losses"][0].update(
            reason=""))
        self.assertIn("sourcecarry-declared-no-reason",
                      rep["by_code"])

    def test_bad_hash_blocks(self):
        rep = mutated(lambda d: d["source"].update(
            sha256="nope"))
        self.assertIn("sourcecarry-bad-hash", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("sourcecarry-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["sourcecarry_verified"])

    def test_accepted_waiver(self):
        def warn_mut(d):
            extra = dict(d["output"]["streams"][1], index=9,
                         kind="subtitle", codec="mov_text",
                         language="ara")
            d["output"]["streams"].append(extra)
        data = bundle(mut=warn_mut)
        data["accepted"] = [{
            "code": "sourcecarry-gained-streams",
            "reason": "arabic subtitle intended"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = sourcecarry.sourcecarry_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "probed", "streams",
                          "picture", "sound", "colour",
                          "chapters", "ship"])

    def test_text_and_check(self):
        plan = sourcecarry.sourcecarry_plan(bundle())
        check = sourcecarry.sourcecarry_check(plan)
        self.assertTrue(check["ok"])
        text = sourcecarry.sourcecarry_text(plan)
        self.assertIn("sourcecarry_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            sourcecarry.sourcecarry_check({})
        self.assertEqual(str(ctx.exception),
                         "not a sourcecarry_plan dict")

    def test_handler_measure_and_declared(self):
        handler = sourcecarry.HANDLERS["film.sourcecarry"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["sourcecarry_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = sourcecarry.HANDLERS["film.sourcecarry"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SourcecarryRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.sourcecarry",
                      sourcecarry.HANDLERS)
        self.assertIn("film.sourcecarry", sourcecarry.INFO)
        self.assertEqual(len(core.HANDLERS), 359)
        plan_dict = core.plan(
            "ما فقده المخرج sourcecarry مجرى ساقط")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.sourcecarry", ids)

    def test_factory_binding(self):
        self.assertEqual(
            sourcecarry.sourcecarry_check.__name__,
            "sourcecarry_check")
        self.assertEqual(
            sourcecarry.sourcecarry_check.__module__,
            "white_rose.sourcecarry")
        self.assertIn("sourcecarry_plan",
                      sourcecarry.sourcecarry_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/sourcecarry_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 347)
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
            report_sha(demo["sourcecarry_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["sourcecarry_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["sourcecarry_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
