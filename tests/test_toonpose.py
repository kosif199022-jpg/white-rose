"""اختبارات بوابة film.toonpose (وضعية كرتون حتمية).

مقطع إثبات القلم الحي نفسه (toonpose-demo: هيكل
7 عظام ومقطعا wave/bow وممثلان ومشهدان يبلطان
3.5 ثانية وتصديران ومجسّان)؛ حقائق الإثبات معاد
إنتاجها بالهاش: التجميع والجيدة والسيئة (رخصة MIT
وهدف IK [300,300] لا يُوصل) وat وSVG والفصول
والبيان وتصدير JSON/CSV كلها مطابقة لملفات إثبات
القلم المنشورة. التحذيرية خاصة بالوردة (سلسلة IK
مقصوصة معلنة clamp_ok؛ القلم لا تحذير عنده) وموثّقة.
ورقة PNG هنا مختلفة عن ورقة القلم المنشورة المركّبة؛
موثّق بصدق ولا يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, toonpose

POS = ('title', 'rig', 'clips', 'scene', 'sequence')
KW = ('exports', 'probes')
GOOD_SHA = "d1466f9cf4550b5428a02996fbb99641260129868effb5c9b492911e72bf3ef5"
BAD_SHA = "205919c8441e90c35a34c9306ddd588312652129b7b36c137d9fe0842aba912b"
WARN_SHA = "a66d2e7c3d1bcd59e18280be45f0693c53b1a514b12073e34f751e6b8a42177d"
COMPILE_SHA = "4f2eec22edf6c3bb36df215f23f02f8b3c15fffcd5722546112ca5c6357c54b4"
AT_SHA = "049656c4ea90b3239c1bf1ed07263a71e41b2b285a8727e8b57272df273b6641"
SVG_SHA = "09c703d03bfaec244753894c9ef84d5cf896e0849fb31c84ebbefa2e1c6c0264"
CHAPTERS_SHA = "3f37a738a6955cff89fe810067fbd5cc4376481c5d0c0e0e84fef8593a047940"
MANIFEST_SHA = "d9d54ffca9dfe092fd309ae32513400fa310a6d643c0d8c5bdbcd63a59500f42"
EXPORT_JSON_SHA = "ff0cbf2bee3d90ebb8bff70a1fa69e01e68bbe58b63472d213824e5938cd3287"
EXPORT_CSV_SHA = "100f3b20426d7959aa3370c976b6329c5dbffeaf3dba31f85ba88c2cbabb3c83"
PNG_SHA = "ccc39b3e2dc161f73ac49fdf0a305a3c2cbe14de5c1e88c82c0221d9d6fae4ff"

DATA = {'clips': [{'duration_s': 2.0,
            'id': 'wave',
            'keyframes': [{'amplitude': 0.0,
                           'ik': [{'bend': 1,
                                   'fore': 'forearm',
                                   'root': [0, 80],
                                   'target': [60, 30],
                                   'upper': 'upper_arm'}],
                           'joints': {'head': -5, 'torso': 0},
                           'mouth': 'rest',
                           'squash': 0.0,
                           't': 0.0},
                          {'amplitude': 0.7,
                           'ik': [{'bend': 1,
                                   'fore': 'forearm',
                                   'root': [0, 80],
                                   'target': [45, 120],
                                   'upper': 'upper_arm'}],
                           'joints': {'head': 6, 'torso': 8},
                           'mouth': 'open',
                           'squash': 0.25,
                           't': 1.0},
                          {'amplitude': 0.0,
                           'ik': [{'bend': 1,
                                   'fore': 'forearm',
                                   'root': [0, 80],
                                   'target': [60, 30],
                                   'upper': 'upper_arm'}],
                           'joints': {'head': -5, 'torso': 0},
                           'mouth': 'rest',
                           'squash': 0.0,
                           't': 2.0}]},
           {'duration_s': 1.5,
            'id': 'bow',
            'keyframes': [{'amplitude': 0.15,
                           'joints': {'torso': 0},
                           'mouth': 'closed',
                           'squash': 0.0,
                           't': 0.0},
                          {'amplitude': 0.4,
                           'joints': {'torso': 35},
                           'mouth': 'teeth',
                           'squash': -0.2,
                           't': 0.75},
                          {'amplitude': 0.15,
                           'joints': {'torso': 0},
                           'mouth': 'closed',
                           'squash': 0.0,
                           't': 1.5}]}],
 'exports': [{'kind': 'mp4',
              'sha256': 'cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc'},
             {'kind': 'png-seq',
              'sha256': 'dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd'}],
 'probes': [{'clip': 'wave', 't': 1.0}, {'clip': 'bow', 't': 0.75}],
 'rig': [{'id': 'hips', 'length': 30, 'parent': None},
         {'id': 'torso', 'length': 45, 'parent': 'hips'},
         {'id': 'head', 'length': 25, 'parent': 'torso'},
         {'id': 'upper_arm', 'length': 50, 'parent': 'torso'},
         {'id': 'forearm', 'length': 40, 'parent': 'upper_arm'},
         {'id': 'thigh', 'length': 55, 'parent': 'hips'},
         {'id': 'shin', 'length': 50, 'parent': 'thigh'}],
 'scene': [{'clip': 'wave', 'id': 'hero'},
           {'clip': 'bow', 'id': 'partner'}],
 'sequence': [{'end_s': 2.0,
               'scene': 'greeting',
               'start_s': 0.0,
               'transition': 'cut'},
              {'end_s': 3.5,
               'scene': 'farewell',
               'start_s': 2.0,
               'transition': 'dissolve'}],
 'title': 'toonpose-demo'}

def bundle(licence="contract-only", mut=None):
    d = copy.deepcopy(DATA)
    if mut:
        mut(d)
    args = tuple(d[k] for k in POS)
    kw = {k: d[k] for k in KW}
    rendered = toonpose.toonpose_compile(*args, **kw)
    out = {"board": {"name": d["title"]},
           "licence": licence, "rendered": rendered,
           "status": "completed"}
    for k in POS:
        out[k] = d[k]
    out.update(kw)
    return out


def report_of(data):
    return toonpose.toonpose_report(toonpose.toonpose_plan(data))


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


class ToonposeCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = toonpose.toonpose_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["bones"], 7)
        self.assertEqual(out["stats"]["clips"], 2)
        self.assertEqual(out["stats"]["actors"], 2)
        self.assertEqual(out["stats"]["duration_s"], 3.5)
        self.assertEqual(out["stats"]["nondeterministic"], [])

    def test_ik_math(self):
        solved = toonpose.toonpose_ik([0, 80], 50, 40, [60, 30], 1)
        self.assertTrue(solved["reachable"])
        self.assertEqual(solved["error"], 0.0)
        self.assertEqual(solved["end"], [60.0, 30.0])
        far = toonpose.toonpose_ik([0, 0], 50, 40, [200, 0])
        self.assertFalse(far["reachable"])
        self.assertEqual(far["error"], 110.0)
        with self.assertRaises(ValueError):
            toonpose.toonpose_ik([0, 0], 0, 40, [10, 0])

    def test_squash_and_viseme(self):
        sx, sy = toonpose.toonpose_squash(0.25)
        self.assertEqual((sx, sy), (0.8, 1.25))
        self.assertAlmostEqual(sx * sy, 1.0, places=9)
        self.assertEqual(
            [toonpose.toonpose_viseme(a)
             for a in (0.0, 0.15, 0.4, 0.7, 0.9)],
            ["rest", "closed", "teeth", "open", "wide"])
        with self.assertRaises(ValueError):
            toonpose.toonpose_squash(9)
        with self.assertRaises(ValueError):
            toonpose.toonpose_viseme(2)

    def test_at_proof(self):
        args, kw = args_kwargs()
        pose = toonpose.toonpose_at(*args, "wave", 1.0, **kw)
        self.assertEqual(pose["sha256"], AT_SHA)
        self.assertEqual(pose["mouth"], "open")
        self.assertEqual(pose["squash"], [0.8, 1.25])

    def test_at_unknown_clip(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            toonpose.toonpose_at(*args, "nope", 0.5, **kw)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (toonpose.toonpose_svg_text, SVG_SHA),
            (toonpose.toonpose_chapters_text, CHAPTERS_SHA),
            (toonpose.toonpose_manifest_text, MANIFEST_SHA),
            (toonpose.toonpose_export_json_text,
             EXPORT_JSON_SHA),
            (toonpose.toonpose_export_csv_text, EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertEqual(digest, want)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = toonpose.toonpose_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_raises(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            toonpose.toonpose_compile("", *args[1:], **kw)

    def test_deepcopy_isolation(self):
        args, kw = args_kwargs()
        snapshot = copy.deepcopy(args)
        toonpose.toonpose_compile(*args, **kw)
        self.assertEqual(args, snapshot)


class ToonposeGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["toonpose_ready"])

        def bad_mut(d):
            d["clips"][0]["keyframes"][1]["ik"][0][
                "target"] = [300, 300]
        bad = report_of(bundle(licence="MIT", mut=bad_mut))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def warn_mut(d):
            d["clips"][0]["keyframes"][1]["ik"][0].update(
                target=[300, 300], clamp_ok=True)
        warn = report_of(bundle(mut=warn_mut))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_bad_rig_blocks(self):
        rep = mutated(lambda d: d["rig"][1].update(
            parent="ghost"))
        self.assertIn("toonpose-bad-rig", rep["by_code"])

    def test_bad_clip_blocks(self):
        rep = mutated(lambda d: d["clips"][0][
            "keyframes"][0]["joints"].update(ghost=3))
        self.assertIn("toonpose-bad-clip", rep["by_code"])

    def test_unreachable_ik_blocks(self):
        rep = mutated(lambda d: d["clips"][0][
            "keyframes"][0]["ik"][0].update(target=[300, 300]))
        self.assertIn("toonpose-bad-ik", rep["by_code"])

    def test_bad_mouth_blocks(self):
        rep = mutated(lambda d: d["clips"][0][
            "keyframes"][1].update(mouth="rest"))
        self.assertIn("toonpose-bad-mouth", rep["by_code"])

    def test_bad_actor_blocks(self):
        rep = mutated(lambda d: d["scene"][0].update(
            clip="ghost"))
        self.assertIn("toonpose-bad-actor", rep["by_code"])

    def test_bad_sequence_blocks(self):
        rep = mutated(lambda d: d["sequence"][1].update(
            start_s=2.5))
        self.assertIn("toonpose-bad-sequence", rep["by_code"])

    def test_bad_export_blocks(self):
        rep = mutated(lambda d: d["exports"][0].update(
            sha256="nope"))
        self.assertIn("toonpose-bad-export", rep["by_code"])

    def test_probe_mismatch_blocks(self):
        rep = mutated(lambda d: d["probes"][0].update(
            expect_sha256="0" * 64))
        self.assertIn("toonpose-probe-mismatch", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("toonpose-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["toonpose_verified"])

    def test_accepted_waiver(self):
        def warn_mut(d):
            d["clips"][0]["keyframes"][1]["ik"][0].update(
                target=[300, 300], clamp_ok=True)
        data = bundle(mut=warn_mut)
        data["accepted"] = [{
            "code": "toonpose-clamped-ik",
            "reason": "clamp reviewed"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = toonpose.toonpose_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "rig", "clips", "ik",
                          "determinism", "squash", "lipsync",
                          "ship"])

    def test_text_and_check(self):
        plan = toonpose.toonpose_plan(bundle())
        check = toonpose.toonpose_check(plan)
        self.assertTrue(check["ok"])
        text = toonpose.toonpose_text(plan)
        self.assertIn("toonpose_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            toonpose.toonpose_check({})
        self.assertEqual(str(ctx.exception),
                         "not a toonpose_plan dict")

    def test_handler_measure_and_declared(self):
        handler = toonpose.HANDLERS["film.toonpose"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["toonpose_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = toonpose.HANDLERS["film.toonpose"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ToonposeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.toonpose", toonpose.HANDLERS)
        self.assertIn("film.toonpose", toonpose.INFO)
        self.assertEqual(len(core.HANDLERS), 408)
        plan_dict = core.plan(
            "وضعية كرتون حتمية toonpose rig ik squash")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.toonpose", ids)

    def test_factory_binding(self):
        self.assertEqual(
            toonpose.toonpose_check.__name__,
            "toonpose_check")
        self.assertEqual(
            toonpose.toonpose_check.__module__,
            "white_rose.toonpose")
        self.assertIn("toonpose_plan",
                      toonpose.toonpose_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/toonpose_demo.json",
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
            report_sha(demo["toonpose_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["toonpose_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["toonpose_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
