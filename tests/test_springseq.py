"""اختبارات بوابة film.springseq (كوريغرافيا النوابض).

مقطع إثبات القلم الحي نفسه (springseq-demo: تركيبة 1080×1920 عند 30 إطارًا/ثانية 360 إطارًا، 4 تسلسلات بنوابض وتدرّج وتثبيت، حلقة فحص 4 إطارات وإصلاح واحد، تعليقات متزامنة تغطية 100%، طبقات معلنة الرخصة، تصدير MP4، مجسّات)؛ حقائق الإثبات معاد إنتاجها بالهاش: التجميع والجيدة والسيئة والتحذيرية وat وSVG والفصول والبيان وتصدير JSON/CSV كلها مطابقة لملفات إثبات القلم المنشورة. ورقة PNG هنا مختلفة عن ورقة القلم المنشورة المركّبة؛ موثّق بصدق ولا يُدّعى تطابق الملفين.
"""

POS = ('title', 'composition', 'sequences', 'review')
KW = ('captions', 'layers', 'audio', 'exports', 'verification', 'probes')
GOOD_SHA = "97beaba7460adf26658a22e170968b77928890acee9a81e08fd4f73757b3897b"
BAD_SHA = "209dbd2864b10e1381f258e0b95c13873505f3ca5ea1feecaea78ecb8790f6e0"
WARN_SHA = "d01531b4efa9089ce5a8eb46833eb5f4a3eb8a33aed12ee42bd73f617ebe19e3"
COMPILE_SHA = "c79b052c522a4db9fb542e6619820888b466fc43c43728a260de5b28c5c12f2c"
AT_SHA = "34a51d0d9e87cc8c50df4ca4bb7df462012e2e400b6a78edc88fbec7154d8e8f"
SVG_SHA = "d181be8cc8ac0d569a85172656e0f27bfb9d3a13ab4e4a593b92289c2a0ee1b9"
CHAPTERS_SHA = "6b9fb367ea38e6574345c9f2242e387709a1fdbac3f944b2e8d702455834039f"
MANIFEST_SHA = "5def158cab3aad02aa4627ac76340a987fb5220ef46b646ef4933c5c26f4d2a4"
EXPORT_JSON_SHA = "172548a2604a8635f035ebe819106101f7acc99a535e0011ce1663fb4d2af765"
EXPORT_CSV_SHA = "30f2b918ba961329a2d619d0fff8f5e250051232eecc0b2f6722336bcde84567"
PNG_SHA = "f2404ba374d2576aa9c4a1de0d0dc19a9274da91657f81e37b7fc67931b27608"

import copy
import hashlib
import json
import unittest

from white_rose import core, springseq

DATA = {'audio': {'measured_lufs': -15.2, 'true_peak_dbtp': -1.5},
 'captions': [{'end_frame': 90,
               'sequence': 'hook',
               'start_frame': 0,
               'sync_checked': True,
               'text': 'The tide log writes itself'},
              {'end_frame': 180,
               'sequence': 'explain',
               'start_frame': 90,
               'sync_checked': True,
               'text': 'Panels reveal the day'},
              {'end_frame': 270,
               'sequence': 'photo',
               'start_frame': 180,
               'sync_checked': True,
               'text': 'The dial shows the tide'},
              {'end_frame': 360,
               'sequence': 'close',
               'start_frame': 270,
               'sync_checked': True,
               'text': 'Start free today'}],
 'composition': {'duration_frames': 360,
                 'fps': 30.0,
                 'height': 1920,
                 'id': 'reel',
                 'uses_random': False,
                 'uses_wall_clock': False,
                 'width': 1080},
 'exports': [{'height': 1920,
              'kind': 'mp4',
              'sha256': 'cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc',
              'width': 1080}],
 'layers': [{'amount': None,
             'id': 'grade1',
             'kind': 'grade',
             'licence': 'own'},
            {'amount': 0.03,
             'id': 'grain1',
             'kind': 'grain',
             'licence': 'own'}],
 'probes': [{'expect_sequence': 'hook', 'frame': 45},
            {'expect_sequence': 'photo', 'frame': 200},
            {'expect_sequence': 'close', 'frame': 330}],
 'review': {'approved': True,
            'draft_sha256': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
            'final_sha256': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb',
            'fixes': [{'applied': True,
                       'frame': 100,
                       'note': 'caption overlap'}],
            'inspected_frames': [10, 100, 200, 300]},
 'sequences': [{'clamp_left': True,
                'clamp_right': True,
                'duration_frames': 90,
                'id': 'hook',
                'items': 4,
                'kind': 'kinetic',
                'label': 'Hook',
                'spring': {'damping': 12.0,
                           'mass': 1.0,
                           'stiffness': 120.0},
                'stagger_frames': 6,
                'start_frame': 0},
               {'clamp_left': True,
                'clamp_right': True,
                'duration_frames': 90,
                'id': 'explain',
                'items': 3,
                'kind': 'reveal',
                'label': 'Explain',
                'spring': {'damping': 12.0,
                           'mass': 1.0,
                           'stiffness': 120.0},
                'stagger_frames': 5,
                'start_frame': 90},
               {'clamp_left': True,
                'clamp_right': True,
                'duration_frames': 90,
                'id': 'photo',
                'items': 1,
                'kind': 'kenburns',
                'label': 'Photo',
                'spring': {'damping': 12.0,
                           'mass': 1.0,
                           'stiffness': 120.0},
                'stagger_frames': 0,
                'start_frame': 180},
               {'clamp_left': True,
                'clamp_right': True,
                'duration_frames': 90,
                'id': 'close',
                'items': 2,
                'kind': 'lower_third',
                'label': 'Close',
                'spring': {'damping': 12.0,
                           'mass': 1.0,
                           'stiffness': 120.0},
                'stagger_frames': 4,
                'start_frame': 270}],
 'title': 'springseq-demo',
 'verification': {'checklist': {'audio_checked': True,
                                'captions_checked': True,
                                'deterministic': True,
                                'frames_inspected': True},
                  'frames': 360,
                  'sha256': 'cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc',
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
    rendered = springseq.springseq_compile(*args, **kw)
    out = {"board": {"name": d["title"]},
            "licence": licence, "rendered": rendered,
            "status": "completed"}
    for k in POS:
        out[k] = d[k]
    out.update(kw)
    return out


def report_of(data):
    return springseq.springseq_report(springseq.springseq_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def mutated(mutate):
    data = bundle()
    mutate(data)
    args = tuple(data[k] for k in POS)
    kw = {k: data[k] for k in KW if k in data}
    data["rendered"] = springseq.springseq_compile(*args, **kw)
    return report_of(data)


def args_kwargs():
    d = copy.deepcopy(DATA)
    return (tuple(d[k] for k in POS),
            {k: d[k] for k in KW if k in d})


class SpringseqCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = springseq.springseq_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["sequences"], 4)
        self.assertEqual(out["stats"]["inspected"], 4)
        self.assertEqual(out["stats"]["fixes"], 1)
        self.assertEqual(out["stats"]["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 360)

    def test_spring_value(self):
        spring = {"damping": 12.0, "stiffness": 120.0,
                  "mass": 1.0}
        self.assertEqual(
            springseq.springseq_spring_value(spring, 0, 30), 0.0)
        self.assertAlmostEqual(
            springseq.springseq_spring_value(spring, 45, 30),
            0.999878, places=6)
        over = {"damping": 2.0, "stiffness": 120.0,
                "mass": 1.0}
        self.assertGreater(
            springseq.springseq_spring_value(over, 8, 30), 1.0)

    def test_at_proof(self):
        args, kw = args_kwargs()
        state = springseq.springseq_at(*args, 45, **kw)
        self.assertEqual(state["sha256"], AT_SHA)
        self.assertEqual(state["sequence"], "hook")
        self.assertEqual(state["items_started"], 4)

    def test_at_out_of_range(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            springseq.springseq_at(*args, 360, **kw)
        with self.assertRaises(ValueError):
            springseq.springseq_at(*args, -1, **kw)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (springseq.springseq_svg_text, SVG_SHA),
            (springseq.springseq_chapters_text, CHAPTERS_SHA),
            (springseq.springseq_manifest_text, MANIFEST_SHA),
            (springseq.springseq_export_json_text,
             EXPORT_JSON_SHA),
            (springseq.springseq_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertEqual(digest, want)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = springseq.springseq_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_raises(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            springseq.springseq_compile("", *args[1:], **kw)

    def test_no_probes(self):
        args, kw = args_kwargs()
        kw["probes"] = []
        out = springseq.springseq_compile(*args, **kw)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        args, kw = args_kwargs()
        snapshot = copy.deepcopy(args)
        springseq.springseq_compile(*args, **kw)
        self.assertEqual(args, snapshot)

    def test_probe_states(self):
        args, kw = args_kwargs()
        out = springseq.springseq_compile(*args, **kw)
        self.assertEqual(out["stats"]["probe_mismatches"], [])
        self.assertEqual(out["stats"]["probe_unknown"], [])


class SpringseqGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["springseq_ready"])
        bad = report_of(bundle(licence="MIT", caps=[]))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)
        warn = report_of(bundle(unlabel=True))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_random_composition_blocks(self):
        def mut(d):
            d["composition"]["uses_random"] = True
        rep = mutated(mut)
        self.assertIn("springseq-bad-composition",
                      rep["by_code"])

    def test_tiling_gap_blocks(self):
        def mut(d):
            d["sequences"][1]["start_frame"] = 91
        rep = mutated(mut)
        self.assertIn("springseq-tiling", rep["by_code"])

    def test_bad_spring_blocks(self):
        def mut(d):
            d["sequences"][0]["spring"]["damping"] = -1.0
        rep = mutated(mut)
        self.assertIn("springseq-bad-spring", rep["by_code"])

    def test_bad_stagger_blocks(self):
        def mut(d):
            d["sequences"][0]["stagger_frames"] = 999
        rep = mutated(mut)
        self.assertIn("springseq-bad-stagger", rep["by_code"])

    def test_unclamped_blocks(self):
        def mut(d):
            d["sequences"][0]["clamp_left"] = False
        rep = mutated(mut)
        self.assertIn("springseq-unclamped", rep["by_code"])

    def test_uninspected_blocks(self):
        def mut(d):
            d["review"]["inspected_frames"] = [10]
        rep = mutated(mut)
        self.assertIn("springseq-uninspected", rep["by_code"])

    def test_unapplied_fix_blocks(self):
        def mut(d):
            d["review"]["fixes"][0]["applied"] = False
        rep = mutated(mut)
        self.assertIn("springseq-bad-review", rep["by_code"])

    def test_same_final_hash_blocks(self):
        def mut(d):
            d["review"]["final_sha256"] = \
                d["review"]["draft_sha256"]
        rep = mutated(mut)
        self.assertIn("springseq-bad-review", rep["by_code"])

    def test_caption_unsynced_blocks(self):
        def mut(d):
            d["captions"][0]["sync_checked"] = False
        rep = mutated(mut)
        self.assertIn("springseq-caption-unsynced",
                      rep["by_code"])

    def test_caption_outside_blocks(self):
        def mut(d):
            d["captions"][0]["sequence"] = "close"
        rep = mutated(mut)
        self.assertIn("springseq-caption-outside",
                      rep["by_code"])

    def test_unlicensed_layer_blocks(self):
        def mut(d):
            d["layers"][0].pop("licence", None)
        rep = mutated(mut)
        self.assertIn("springseq-bad-layer", rep["by_code"])

    def test_heavy_grain_warns(self):
        def mut(d):
            for lay in d["layers"]:
                if lay["kind"] == "grain":
                    lay["amount"] = 0.5
        rep = mutated(mut)
        self.assertIn("springseq-heavy-grain", rep["by_code"])

    def test_bad_audio_blocks(self):
        def mut(d):
            d["audio"]["measured_lufs"] = -30.0
        rep = mutated(mut)
        self.assertIn("springseq-bad-audio", rep["by_code"])

    def test_probe_mismatch_blocks(self):
        def mut(d):
            d["probes"][0]["expect_sequence"] = "close"
        rep = mutated(mut)
        self.assertIn("springseq-probe-mismatch", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("springseq-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["springseq_verified"])

    def test_accepted_waiver(self):
        data = bundle(unlabel=True)
        data["accepted"] = [{
            "code": "springseq-unlabelled",
            "reason": "label lands next pass"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = springseq.springseq_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "composition",
                          "sequences", "springs", "review",
                          "captions", "layers", "ship"])

    def test_text_and_check(self):
        plan = springseq.springseq_plan(bundle())
        check = springseq.springseq_check(plan)
        self.assertTrue(check["ok"])
        text = springseq.springseq_text(plan)
        self.assertIn("springseq_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            springseq.springseq_check({})
        self.assertEqual(str(ctx.exception),
                         "not a springseq_plan dict")

    def test_handler_measure_and_declared(self):
        handler = springseq.HANDLERS["film.springseq"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["springseq_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = springseq.HANDLERS["film.springseq"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SpringseqRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.springseq", springseq.HANDLERS)
        self.assertIn("film.springseq", springseq.INFO)
        self.assertEqual(len(core.HANDLERS), 407)
        plan_dict = core.plan('نوابض كوريغرافيا springseq remotion spring choreography')
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.springseq", ids)

    def test_factory_binding(self):
        self.assertEqual(springseq.springseq_check.__name__,
                         "springseq_check")
        self.assertEqual(springseq.springseq_check.__module__,
                         "white_rose.springseq")
        self.assertIn("springseq_plan",
                      springseq.springseq_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/springseq_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 341)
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
            report_sha(demo["springseq_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["springseq_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["springseq_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
