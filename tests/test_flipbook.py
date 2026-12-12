"""اختبارات بوابة film.flipbook (دفتر إطارات مرقّمة).

مقطع إثبات القلم الحي نفسه (flipbook-demo: 12 إطارًا
مرقّمًا 320x180 بإمساك 2 وبينغ بونغ عند 24fps)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع والجيدة
والسيئة (رخصة Apache-2.0 وفجوة الإطار 7 ومجسّ
مخالف) وat وSVG والفصول والبيان وتصدير JSON/CSV
كلها مطابقة لملفات إثبات القلم المنشورة. التحذيرية
خاصة بالوردة (بينغ بونغ برسمين؛ القلم لا تحذير
عنده) وموثّقة. ورقة PNG هنا مختلفة عن ورقة القلم
المنشورة المركّبة؛ موثّق بصدق ولا يُدّعى تطابق
الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, flipbook

GOOD_SHA = "e9a31edd474d1706947efbdaa62c16a0bc810deece7024c5858af3ae96ad8bbb"
BAD_SHA = "308519338e6e709acb3507db050e5745c92c3cf3eb7440ee515213655634a6ad"
WARN_SHA = "fc7fb982a3cb6417c78cd1342667d2e8c9ee437636e30ff6a0658c42eb4466d2"
COMPILE_SHA = "5ac39a76650741dd4e8806965354e2a926754aed06e1121f3e0f0c10374c2570"
AT_SHA = "f7f31e6fbae31bf39767fda095e0880912160691292b826b27c2c20991ba9031"
SVG_SHA = "61024eac"
CHAPTERS_SHA = "050856ee"
MANIFEST_SHA = "262bf1bf"
EXPORT_JSON_SHA = "fdd454b2"
EXPORT_CSV_SHA = "343c2b34"
PNG_SHA = "123fceaa05c3252e9b189b61ab8b65eefe79ceab61831fcfa9736a4b0a465540"

DATA = {'frames': [{'height': 180,
             'hold': 2,
             'index': 1,
             'name': 'walk_0001.png',
             'sha256': 'e17dd9c29159c505127e0f93d66bc197dc258228f425c95202cd35e811fd2c50',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 2,
             'name': 'walk_0002.png',
             'sha256': 'b9fb32d69d3f941936a08951bc37fb0be62598b171397620041d8e9d1a9d568a',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 3,
             'name': 'walk_0003.png',
             'sha256': 'af8f4d22091255f27eb7d98d988de6d7711833147dd35ed8cdf659905fb6dc3c',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 4,
             'name': 'walk_0004.png',
             'sha256': 'dd8aa46697470745c45c98913e55fd957833cfd8515acfa955a16d61c07c3d6f',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 5,
             'name': 'walk_0005.png',
             'sha256': '6cc3ff23bed7883404aee910d84965cdd9dc80a4422df3e8dc724ef065badd6e',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 6,
             'name': 'walk_0006.png',
             'sha256': '20f8aa9b2d219ac659d66b99db384ec5b6bb746ce82c1a30a9c2f195cd0b33fc',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 7,
             'name': 'walk_0007.png',
             'sha256': '92910e5f4597597ed71873dee4d50027cb4a0ada7927583b3c04766ac9471b6b',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 8,
             'name': 'walk_0008.png',
             'sha256': '8b6588c694d6726e7e50cc68711940a8e317168c614322209c73b21ccbca7e40',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 9,
             'name': 'walk_0009.png',
             'sha256': '867ba8c1ce5e30d851e3b088d7454c7e2202ac2b365d9d4ecdeebff0ca239f7b',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 10,
             'name': 'walk_0010.png',
             'sha256': 'c0aa27068a02e0b2237a7d276b09a41e4b9904e2f9e495b965adc010efaf9010',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 11,
             'name': 'walk_0011.png',
             'sha256': 'e738026e2cc18e9f88730b55a954932c87946d459b71da0715d5a6ca2477d92b',
             'width': 320},
            {'height': 180,
             'hold': 2,
             'index': 12,
             'name': 'walk_0012.png',
             'sha256': '78ae17873a8e191fcb096c20425f6aec95bafb681d662e6227c55143c728bc3c',
             'width': 320}]}
KW = {"fps": 24, "loop": "pingpong",
      "exports": {"mp4": "e" * 64, "gif": "f" * 64,
                  "sprite": "a" * 64},
      "probes": [{"kind": "mp4", "frames": 12,
                  "duration_s": 44 / 24}]}


def bundle(licence="contract-only", mut=None, kw=None):
    d = copy.deepcopy(DATA)
    kw = copy.deepcopy(KW if kw is None else kw)
    if mut:
        mut(d, kw)
    rendered = flipbook.flipbook_compile(
        "flipbook-demo", d["frames"], **kw)
    out = {"board": {"name": "flipbook-demo"},
           "licence": licence, "title": "flipbook-demo",
           "frames": d["frames"], "rendered": rendered,
           "status": "completed", "accepted": []}
    out.update(kw)
    return out


def report_of(data):
    return flipbook.flipbook_report(flipbook.flipbook_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def mutated(mutate):
    return report_of(bundle(mut=mutate))


def args_kwargs():
    d = copy.deepcopy(DATA)
    return (("flipbook-demo", d["frames"]),
            copy.deepcopy(KW))


class FlipbookCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = flipbook.flipbook_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["frames"], 12)
        self.assertEqual(out["stats"]["cycle_frames"], 44)
        self.assertEqual(out["stats"]["duration_s"], 1.833333)
        self.assertEqual(out["canvas"],
                         {"width": 320, "height": 180})
        self.assertEqual(out["sheet"]["cols"], 4)
        self.assertEqual(len(out["sheet"]["cells"]), 12)

    def test_index_parsing(self):
        self.assertEqual(
            flipbook.flipbook_index("shot2_frame_0047.png"), 47)
        self.assertEqual(
            flipbook.flipbook_index("walk_0001.png"), 1)
        self.assertIsNone(flipbook.flipbook_index("walk.png"))
        self.assertIsNone(flipbook.flipbook_index(""))

    def test_expand_loops(self):
        frames = [{"index": i, "hold": 2} for i in (1, 2, 3)]
        none = flipbook.flipbook_expand(frames, "none")
        self.assertEqual(none["cycle_frames"], 6)
        self.assertEqual(
            [e["index"] for e in none["cycle"]], [1, 2, 3])
        pong = flipbook.flipbook_expand(frames, "pingpong")
        self.assertEqual(pong["cycle_frames"], 8)
        with self.assertRaises(ValueError):
            flipbook.flipbook_expand(frames, "spin")

    def test_at_proof(self):
        args, kw = args_kwargs()
        at = flipbook.flipbook_at(*args, 0.0, **kw)
        self.assertEqual(at["sha256"], AT_SHA)
        self.assertEqual(at["index"], 1)
        self.assertEqual(at["frame"], 0)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (flipbook.flipbook_svg_text, SVG_SHA),
            (flipbook.flipbook_chapters_text, CHAPTERS_SHA),
            (flipbook.flipbook_manifest_text, MANIFEST_SHA),
            (flipbook.flipbook_export_json_text,
             EXPORT_JSON_SHA),
            (flipbook.flipbook_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = flipbook.flipbook_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_and_fps_raise(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            flipbook.flipbook_compile("", args[1], **kw)
        with self.assertRaises(ValueError):
            flipbook.flipbook_compile(
                "x", args[1], **dict(kw, fps=0))
        with self.assertRaises(ValueError):
            flipbook.flipbook_compile(
                "x", args[1], **dict(kw, loop="spin"))

    def test_scan_dir_missing(self):
        with self.assertRaises(ValueError):
            flipbook.flipbook_scan_dir("/nonexistent-flipbook")

    def test_deepcopy_isolation(self):
        args, kw = args_kwargs()
        snapshot = copy.deepcopy(args)
        flipbook.flipbook_compile(*args, **kw)
        self.assertEqual(args, snapshot)


class FlipbookGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["flipbook_ready"])

        def bad_mut(d, kw):
            d["frames"] = [f for f in d["frames"]
                           if f["index"] != 7]
        bad = report_of(bundle(licence="Apache-2.0",
                               mut=bad_mut))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 3)

        def warn_mut(d, kw):
            d["frames"] = d["frames"][:2]
            kw["probes"] = [{"kind": "mp4", "frames": 2,
                             "duration_s": 4 / 24}]
        warn = report_of(bundle(mut=warn_mut))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_gap_blocks(self):
        rep = mutated(lambda d, kw: d.update(
            frames=[f for f in d["frames"]
                    if f["index"] != 5]))
        self.assertIn("flipbook-gap", rep["by_code"])

    def test_duplicate_blocks(self):
        def mut(d, kw):
            d["frames"].append(dict(d["frames"][0]))
        rep = mutated(mut)
        self.assertIn("flipbook-duplicate", rep["by_code"])

    def test_bad_name_blocks(self):
        rep = mutated(lambda d, kw: d["frames"][0].update(
            name="walk.png", index=None))
        self.assertIn("flipbook-bad-name", rep["by_code"])

    def test_bad_canvas_blocks(self):
        rep = mutated(lambda d, kw: d["frames"][0].update(
            width=640))
        self.assertIn("flipbook-bad-canvas", rep["by_code"])

    def test_bad_hash_blocks(self):
        rep = mutated(lambda d, kw: d["frames"][0].update(
            sha256="nope"))
        self.assertIn("flipbook-bad-hash", rep["by_code"])

    def test_bad_hold_blocks(self):
        rep = mutated(lambda d, kw: d["frames"][0].update(
            hold=99))
        self.assertIn("flipbook-bad-hold", rep["by_code"])

    def test_bad_export_blocks(self):
        rep = mutated(lambda d, kw: kw["exports"].update(
            gif="nope"))
        self.assertIn("flipbook-bad-export", rep["by_code"])

    def test_probe_mismatch_blocks(self):
        rep = mutated(lambda d, kw: kw["probes"][0].update(
            frames=99))
        self.assertIn("flipbook-probe-mismatch",
                      rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("flipbook-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["flipbook_verified"])

    def test_accepted_waiver(self):
        def warn_mut(d, kw):
            d["frames"] = d["frames"][:2]
            kw["probes"] = [{"kind": "mp4", "frames": 2,
                             "duration_s": 4 / 24}]
        data = bundle(mut=warn_mut)
        data["accepted"] = [{
            "code": "flipbook-degenerate-pingpong",
            "reason": "toggle reviewed"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = flipbook.flipbook_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "sequence", "canvas",
                          "holds", "loop", "sheet", "export",
                          "ship"])

    def test_text_and_check(self):
        plan = flipbook.flipbook_plan(bundle())
        check = flipbook.flipbook_check(plan)
        self.assertTrue(check["ok"])
        text = flipbook.flipbook_text(plan)
        self.assertIn("flipbook_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            flipbook.flipbook_check({})
        self.assertEqual(str(ctx.exception),
                         "not a flipbook_plan dict")

    def test_handler_measure_and_declared(self):
        handler = flipbook.HANDLERS["film.flipbook"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["flipbook_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = flipbook.HANDLERS["film.flipbook"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class FlipbookRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.flipbook", flipbook.HANDLERS)
        self.assertIn("film.flipbook", flipbook.INFO)
        self.assertEqual(len(core.HANDLERS), 349)
        plan_dict = core.plan(
            "دفتر إطارات مرقمة flipbook pingpong sprite")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.flipbook", ids)

    def test_factory_binding(self):
        self.assertEqual(
            flipbook.flipbook_check.__name__,
            "flipbook_check")
        self.assertEqual(
            flipbook.flipbook_check.__module__,
            "white_rose.flipbook")
        self.assertIn("flipbook_plan",
                      flipbook.flipbook_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/flipbook_demo.json",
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
            report_sha(demo["flipbook_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["flipbook_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["flipbook_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
