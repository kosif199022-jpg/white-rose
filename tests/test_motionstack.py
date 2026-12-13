"""اختبارات بوابة film.motionstack (اختيار مكدّس
الحركة).

مقطع إثبات القلم الحي نفسه (motionstack-demo: أربع
مهام motion/gsap/remotion/lottie ورموز توقيت
120/300/700 وتخفيف cubic-bezier وكتالوج أربعة
مصادر ومهارتان ممسوحتان وتدقيق ستة فحوص وروبرك
متوسطه 4.4)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والجيدة والسيئة (رخصة CC0-1.0 ومكدّس reel
gsap بدل remotion بلا مجسّات) والتحذيرية (مهارة
motion-director بحكم warn) وat وat المخفّضة وSVG
والفصول والبيان وتصدير JSON/CSV كلها مطابقة لملفات
إثبات القلم المنشورة. ورقة PNG هنا مختلفة عن ورقة
القلم المنشورة المركّبة؛ موثّق بصدق ولا يُدّعى
تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, motionstack

POS = ('title', 'jobs', 'tokens', 'catalog', 'skills',
       'audit', 'rubric')
KW = ('as_of', 'captures', 'probes')
GOOD_SHA = "6c53da7ea32b351a4c0f1fc28346461f8d71d769343358fe4240ed68f5c16bc5"
BAD_SHA = "c46b1d78bfc13682f77588fc54d1b1f519a01bf2661029e0be73e869d0b3b5b8"
WARN_SHA = "206bcaf32ba69a8ff37adda76047cf19f34c780df49d03aac82ede1023f7d6aa"
COMPILE_SHA = "c8618297a176b762af2ed595d1fdac5d46c8fe2ff9a1056a1325420a9d2f6384"
AT_SHA = "e85e367b8defd1172d039f658e0a0c3b5d53b13941c0701132695df034ba3f4a"
AT_REDUCED_SHA = "f06272d8b505f510fc4807677f2fb2a69a9220d7e1f7268a4afb7a6ecde12873"
SVG_SHA = "454d9f0ab261516eebc5e461430a78e0f78fe012972d69e53095313acb1eb81c"
CHAPTERS_SHA = "50044ca384f2a6b4a7e4253fb050ae91115814f85c222ccc5f0b59655fa63b36"
MANIFEST_SHA = "a2864e8755e8542de4c566536d90a6e93e9acad2f25c26500cf4b2e75ccb4e21"
EXPORT_JSON_SHA = "7768def7049f9c0db76f9fa05e11e9f6d3cb6fed4b7f0d2187f3b22f62c190c4"
EXPORT_CSV_SHA = "3715b4c23ec5b122b083d685b7f9793f10bb911b32f31f2f0e9236c355960370"
PNG_SHA = "7dc0ff19db2e9afa658144ef04d455114c812ce1f8236de8bc50e3b40fea6e55"

DATA = {'as_of': '2026-12-12',
 'audit': [{'check': 'animation',
            'evidence_sha256': '0000000000000000000000000000000000000000000000000000000000000007',
            'status': 'pass'},
           {'check': 'transition',
            'evidence_sha256': '0000000000000000000000000000000000000000000000000000000000000008',
            'status': 'pass'},
           {'check': 'scroll',
            'evidence_sha256': '0000000000000000000000000000000000000000000000000000000000000009',
            'status': 'pass'},
           {'check': 'hover',
            'evidence_sha256': '000000000000000000000000000000000000000000000000000000000000000a',
            'status': 'pass'},
           {'check': 'reduced-motion',
            'evidence_sha256': '000000000000000000000000000000000000000000000000000000000000000b',
            'status': 'pass'},
           {'check': 'performance',
            'evidence_sha256': '000000000000000000000000000000000000000000000000000000000000000c',
            'status': 'pass'}],
 'captures': [{'job_id': 'ui-state',
               'kind': 'video',
               'sha256': '0000000000000000000000000000000000000000000000000000000000000015'},
              {'job_id': 'hero-scroll',
               'kind': 'video',
               'sha256': '0000000000000000000000000000000000000000000000000000000000000016'},
              {'job_id': 'reel',
               'kind': 'video',
               'sha256': '0000000000000000000000000000000000000000000000000000000000000017'},
              {'job_id': 'loop',
               'kind': 'video',
               'sha256': '0000000000000000000000000000000000000000000000000000000000000018'}],
 'catalog': [{'licence': 'MIT',
              'name': 'Motion',
              'pulse_date': '2026-12-01',
              'source_url': 'https://example.org/motion',
              'stack': 'motion'},
             {'licence': 'MIT',
              'name': 'GSAP',
              'pulse_date': '2026-12-01',
              'source_url': 'https://example.org/gsap',
              'stack': 'gsap'},
             {'licence': 'MIT',
              'name': 'Remotion',
              'pulse_date': '2026-12-01',
              'source_url': 'https://example.org/remotion',
              'stack': 'remotion'},
             {'licence': 'MIT',
              'name': 'Lottie',
              'pulse_date': '2026-12-01',
              'source_url': 'https://example.org/lottie',
              'stack': 'lottie'}],
 'jobs': [{'id': 'ui-state',
           'interactive': False,
           'job': 'explain-state',
           'rationale': 'layout transitions in React UI',
           'scroll': False,
           'spatial': False,
           'stack': 'motion',
           'target': 'product-ui'},
          {'id': 'hero-scroll',
           'interactive': False,
           'job': 'guide-attention',
           'rationale': 'scroll choreography timeline',
           'scroll': True,
           'spatial': False,
           'stack': 'gsap',
           'target': 'landing-page'},
          {'id': 'reel',
           'interactive': False,
           'job': 'express-brand',
           'rationale': 'deterministic rendered video',
           'scroll': False,
           'spatial': False,
           'stack': 'remotion',
           'target': 'social-video'},
          {'id': 'loop',
           'interactive': False,
           'job': 'delight',
           'rationale': 'portable vector loop',
           'scroll': False,
           'spatial': False,
           'stack': 'lottie',
           'target': 'embedded-asset'}],
 'probes': [{'expect_stack': 'remotion', 'job_id': 'reel'},
            {'expect_stack': 'lottie', 'job_id': 'loop'}],
 'rubric': {'choreography': 4.0,
            'easing': 4.0,
            'performance': 4.0,
            'reduced-motion': 5.0,
            'timing': 5.0},
 'skills': [{'install_target': '.agents/skills/motion-director',
             'job_id': 'ui-state',
             'name': 'motion-director',
             'scanned': True,
             'skill_md_sha256': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
             'verdict': 'pass'},
            {'install_target': '.agents/skills/web-motion-auditor',
             'job_id': 'hero-scroll',
             'name': 'web-motion-auditor',
             'scanned': True,
             'skill_md_sha256': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb',
             'verdict': 'pass'}],
 'title': 'motionstack-demo',
 'tokens': {'easing_bezier': [0.22, 1.0, 0.36, 1.0],
            'emphasis_ms': 700,
            'micro_ms': 120,
            'reduced_motion': {'honours_prefers': True,
                               'max_ms': 150,
                               'mode': 'crossfade'},
            'stagger_ms': 40,
            'standard_ms': 300}}


def bundle(licence="contract-only", mut=None):
    d = copy.deepcopy(DATA)
    if mut:
        mut(d)
    args = tuple(d[k] for k in POS)
    kw = {k: d[k] for k in KW}
    rendered = motionstack.motionstack_compile(*args, **kw)
    out = {"board": {"name": d["title"]},
           "licence": licence, "rendered": rendered,
           "status": "completed"}
    for k in POS:
        out[k] = d[k]
    out.update(kw)
    return out


def report_of(data):
    return motionstack.motionstack_report(
        motionstack.motionstack_plan(data))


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


class MotionstackCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        args, kw = args_kwargs()
        out = motionstack.motionstack_compile(*args, **kw)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["jobs"], 4)
        self.assertEqual(out["stats"]["stacks"],
                         ["gsap", "lottie", "motion",
                          "remotion"])
        self.assertEqual(out["stats"]["catalog"], 4)
        self.assertEqual(out["stats"]["skills"], 2)
        self.assertEqual(out["stats"]["rubric_avg"], 4.4)
        self.assertEqual(out["stats"]["ease_mid"], 0.961383)

    def test_recommend(self):
        rec = motionstack.motionstack_recommend
        self.assertEqual(rec("product-ui"), "motion")
        self.assertEqual(rec("landing-page"), "gsap")
        self.assertEqual(rec("social-video"), "remotion")
        self.assertEqual(rec("gif"), "remotion")
        self.assertEqual(rec("embedded-asset"), "lottie")
        self.assertEqual(rec("prototype", interactive=True),
                         "rive")
        self.assertEqual(rec("prototype", spatial=True),
                         "threejs")
        self.assertEqual(rec("product-ui", scroll=True),
                         "gsap")
        with self.assertRaises(ValueError):
            rec("nope")

    def test_ease(self):
        ease = motionstack.motionstack_ease
        self.assertEqual(ease([0.22, 1.0, 0.36, 1.0], 0), 0)
        self.assertEqual(ease([0.22, 1.0, 0.36, 1.0], 1), 1)
        self.assertEqual(ease([0.22, 1.0, 0.36, 1.0], 0.5),
                         0.961383)
        with self.assertRaises(ValueError):
            ease([0.22, 1.0, 0.36, 1.0], 1.5)

    def test_at_proof(self):
        args, kw = args_kwargs()
        state = motionstack.motionstack_at(
            *args, "reel", 0.5, **kw)
        self.assertEqual(state["sha256"], AT_SHA)
        self.assertEqual(state["stack"], "remotion")
        reduced = motionstack.motionstack_at(
            *args, "reel", 0.5, reduced=True, **kw)
        self.assertEqual(reduced["sha256"], AT_REDUCED_SHA)
        self.assertEqual(reduced["duration_ms"], 150.0)

    def test_at_unknown_job(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            motionstack.motionstack_at(*args, "nope", 0.5, **kw)

    def test_exports_proof(self):
        args, kw = args_kwargs()
        cases = (
            (motionstack.motionstack_svg_text, SVG_SHA),
            (motionstack.motionstack_chapters_text,
             CHAPTERS_SHA),
            (motionstack.motionstack_manifest_text,
             MANIFEST_SHA),
            (motionstack.motionstack_export_json_text,
             EXPORT_JSON_SHA),
            (motionstack.motionstack_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args, **kw).encode()).hexdigest()
            self.assertEqual(digest, want)

    def test_png_sheet(self):
        args, kw = args_kwargs()
        png = motionstack.motionstack_png_bytes(*args, **kw)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_bad_title_raises(self):
        args, kw = args_kwargs()
        with self.assertRaises(ValueError):
            motionstack.motionstack_compile(
                "", *args[1:], **kw)

    def test_deepcopy_isolation(self):
        args, kw = args_kwargs()
        snapshot = copy.deepcopy(args)
        motionstack.motionstack_compile(*args, **kw)
        self.assertEqual(args, snapshot)


class MotionstackGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["motionstack_ready"])

        def bad_mut(d):
            d["jobs"][2].update(stack="gsap")
            d["probes"] = []
        bad = report_of(bundle(licence="CC0-1.0",
                               mut=bad_mut))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)
        warn = report_of(bundle(
            mut=lambda d: d["skills"][0].update(
                verdict="warn")))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_wrong_stack_blocks(self):
        rep = mutated(lambda d: d["jobs"][0].update(
            stack="gsap"))
        self.assertIn("motionstack-wrong-stack",
                      rep["by_code"])

    def test_bad_tokens_block(self):
        rep = mutated(lambda d: d["tokens"].update(
            micro_ms=900))
        self.assertIn("motionstack-bad-tokens",
                      rep["by_code"])

    def test_bad_reduced_blocks(self):
        rep = mutated(lambda d: d["tokens"][
            "reduced_motion"].update(max_ms=900))
        self.assertIn("motionstack-bad-reduced",
                      rep["by_code"])

    def test_stale_pulse_blocks(self):
        rep = mutated(lambda d: d["catalog"][0].update(
            pulse_date="2025-01-01"))
        self.assertIn("motionstack-stale-pulse",
                      rep["by_code"])

    def test_uncovered_stack_blocks(self):
        rep = mutated(lambda d: d.update(
            catalog=d["catalog"][:3]))
        self.assertIn("motionstack-uncovered-stack",
                      rep["by_code"])

    def test_unscanned_skill_blocks(self):
        rep = mutated(lambda d: d["skills"][0].update(
            scanned=False))
        self.assertIn("motionstack-bad-skill",
                      rep["by_code"])

    def test_missing_audit_blocks(self):
        rep = mutated(lambda d: d.update(
            audit=d["audit"][:5]))
        self.assertIn("motionstack-missing-audit",
                      rep["by_code"])

    def test_bad_rubric_blocks(self):
        rep = mutated(lambda d: d["rubric"].update(
            timing=2))
        self.assertIn("motionstack-bad-rubric",
                      rep["by_code"])

    def test_missing_capture_blocks(self):
        rep = mutated(lambda d: d.update(
            captures=d["captures"][:3]))
        self.assertIn("motionstack-missing-capture",
                      rep["by_code"])

    def test_probe_mismatch_blocks(self):
        rep = mutated(lambda d: d["probes"][0].update(
            expect_stack="gsap"))
        self.assertIn("motionstack-probe-mismatch",
                      rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("motionstack-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["motionstack_verified"])

    def test_accepted_waiver(self):
        data = bundle(mut=lambda d: d["skills"][0].update(
            verdict="warn"))
        data["accepted"] = [{
            "code": "motionstack-warn-skill",
            "reason": "warnings reviewed"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = motionstack.motionstack_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "stack", "tokens",
                          "reduced", "catalog", "skills",
                          "audit", "ship"])

    def test_text_and_check(self):
        plan = motionstack.motionstack_plan(bundle())
        check = motionstack.motionstack_check(plan)
        self.assertTrue(check["ok"])
        text = motionstack.motionstack_text(plan)
        self.assertIn("motionstack_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            motionstack.motionstack_check({})
        self.assertEqual(str(ctx.exception),
                         "not a motionstack_plan dict")

    def test_handler_measure_and_declared(self):
        handler = motionstack.HANDLERS["film.motionstack"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["motionstack_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = motionstack.HANDLERS["film.motionstack"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class MotionstackRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.motionstack",
                      motionstack.HANDLERS)
        self.assertIn("film.motionstack", motionstack.INFO)
        self.assertEqual(len(core.HANDLERS), 399)
        plan_dict = core.plan(
            "مكدّس حركة motionstack stack recommend tokens")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.motionstack", ids)

    def test_factory_binding(self):
        self.assertEqual(
            motionstack.motionstack_check.__name__,
            "motionstack_check")
        self.assertEqual(
            motionstack.motionstack_check.__module__,
            "white_rose.motionstack")
        self.assertIn("motionstack_plan",
                      motionstack.motionstack_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/motionstack_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 343)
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
            report_sha(demo["motionstack_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["motionstack_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["motionstack_failure"]),
            BAD_SHA)


if __name__ == "__main__":
    unittest.main()
