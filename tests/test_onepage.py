"""اختبارات بوابة film.onepage (صفحة واحدة هي الفيلم).

مقطع إثبات القلم الحي نفسه (onepage-title-demo:
صفحة 6 ثوانٍ وحركتان ووسما صوت وخمس نسب ودفعة
3 صفوف تُصيَّر مرتين)؛ حقائق الإثبات معاد
إنتاجها بالهاش: التجميع وSVG والبيان وتصدير
JSON بصيغة حزمة القلم وCSV ولوحة PNG كلها
مطابقة لملفات القلم المنشورة. السيئة رخصة
Apache-2.0 وفخ Math.random، والتحذيرية خاصة
بالوردة (لا صفوف دفعة؛ القلم لا تحذير عنده)
وموثّقتان. blob 8a92315c عند c15314a.
"""
import copy
import hashlib
import json
import unittest

from white_rose import onepage

GOOD_SHA = "e79483f2ed02cea56f1d3acf77128be690e42ab94344dabdb79fc8ca4086d9c3"
BAD_SHA = "50ac3c060bc5cee0c9e73945c262808f682b8d9b52ec1f1a842fea43a4a642bd"
WARN_SHA = "868b70afa2b52509600177ecb11c66014efdebdd9bcd72559dd8f07b1f4e1624"
COMPILE_SHA = "5d3e4bbc8eb71c44dce6b2b6cd1a2e968d6bb9705d899cf2c8dd9d5e198e8bb6"
SVG_SHA = "83e011cf"
MANIFEST_SHA = "eb4520ec"
EXPORT_JSON_SHA = "2e79e881"
EXPORT_CSV_SHA = "390adfc4"
PNG_SHA = "c5486f39be604d569474946924a26339a6ec17d3ecbd8e1a73b080cebabb6668"


def bundle(mutate=None):
    data = copy.deepcopy(onepage.onepage_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = onepage._onepage_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return onepage.onepage_report(
        onepage.onepage_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class OnepageCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["duration_s"], 6.0)
        self.assertEqual(out["animations"], 2)
        self.assertEqual(out["audio"], 2)
        self.assertEqual(out["batch_renders"], 2)

    def test_units(self):
        data = bundle()
        parsed = onepage.onepage_parse(data["page_html"])
        self.assertEqual(parsed["duration_s"], 6.0)
        self.assertEqual(
            parsed["message"], "one page, one film")
        self.assertEqual(
            onepage.onepage_traps(data["page_html"]), {})
        anim = parsed["animations"][0]
        self.assertEqual(onepage.onepage_progress(anim, 0.4),
                         0.0)
        self.assertEqual(onepage.onepage_progress(anim, 1.0),
                         1.0)
        self.assertAlmostEqual(
            onepage.onepage_progress(anim, 0.7), 0.75)
        self.assertTrue(all(
            onepage.onepage_layout(a)["safe"]
            for a in onepage.ONEPAGE_ASPECTS))
        self.assertEqual(data["mix_peak"], 0.6271)
        plan = onepage.onepage_batch(data["batch_rows"])
        self.assertEqual([r["render"] for r in plan],
                         [True, True, False])
        self.assertEqual(plan[2]["reuse_of"], "rows/01.json")

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (onepage.onepage_svg_text(data), SVG_SHA),
            (onepage.onepage_manifest_text(data),
             MANIFEST_SHA),
            (onepage.onepage_export_json_text(pen),
             EXPORT_JSON_SHA),
            (onepage.onepage_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = onepage.onepage_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            onepage.onepage_compile("", {})
        with self.assertRaises(ValueError):
            onepage.onepage_plan("nope")

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["batch_rows"])
        onepage._onepage_compile_bundle(data)
        self.assertEqual(data["batch_rows"], snapshot)


class OnepageGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["onepage_ready"])

        def trap(data):
            data["page_html"] += \
                "<script>Math.random()</script>"
        bad = bundle(trap)
        bad["licence"] = "Apache-2.0"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def no_batch(data):
            data["batch_rows"] = []
            data["batch_renders"] = 0
        warn = report_of(bundle(no_batch))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("onepage-no-batch", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_page_traps_seek_block(self):
        def no_message(data):
            data["page_html"] = data["page_html"].replace(
                'content="one page, one film"', 'content=""')
        rep = report_of(bundle(no_message))
        self.assertIn("onepage-page", rep["by_code"])

        def trap(data):
            data["page_html"] += \
                "<script>setInterval(f,16)</script>"
        rep = report_of(bundle(trap))
        self.assertIn("onepage-traps", rep["by_code"])

        def late(data):
            data["page_html"] = data["page_html"].replace(
                "animation: fade 0.8s ease-in-out both 1.2s",
                "animation: fade 0.8s ease-in-out both 5.6s")
        rep = report_of(bundle(late))
        self.assertIn("onepage-seek", rep["by_code"])

    def test_aspects_audio_batch_block(self):
        def few_aspects(data):
            data["aspects"] = ["16:9", "9:16"]
        rep = report_of(bundle(few_aspects))
        self.assertIn("onepage-aspects", rep["by_code"])

        def clipping(data):
            data["page_html"] = data["page_html"].replace(
                'data-gain="-6"', 'data-gain="0"').replace(
                'data-gain="-18"', 'data-gain="0"')
            data["mix_peak"] = None
        rep = report_of(bundle(clipping))
        self.assertIn("onepage-audio", rep["by_code"])

        def renders(data):
            data["batch_renders"] = 3
        rep = report_of(bundle(renders))
        self.assertIn("onepage-batch", rep["by_code"])

    def test_critique_approval_local_licence_block(self):
        def self_critique(data):
            data["critique"]["critic"] = data["author"]
        rep = report_of(bundle(self_critique))
        self.assertIn("onepage-critique", rep["by_code"])

        def agent_unattended(data):
            data["approval"] = {
                "owner_approved": False,
                "unattended_by": "agent",
                "exit_code": 0, "next": "ship"}
        rep = report_of(bundle(agent_unattended))
        self.assertIn("onepage-approval", rep["by_code"])

        def hosted(data):
            data["renderer"] = "hosted-paid"
        rep = report_of(bundle(hosted))
        self.assertIn("onepage-local", rep["by_code"])

        data = bundle()
        data["licence"] = "Apache-2.0"
        rep = report_of(data)
        self.assertIn("onepage-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["animations"] = 99
        rep = report_of(data)
        self.assertIn("onepage-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["onepage_verified"])

    def test_accepted_waiver(self):
        def no_batch(data):
            data["batch_rows"] = []
            data["batch_renders"] = 0
        data = bundle(no_batch)
        data["accepted"] = [{
            "code": "onepage-no-batch",
            "reason": "single page accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "onepage-no-batch"}]
        rep = report_of(data)
        self.assertIn("onepage-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = onepage.onepage_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "page", "traps", "seek", "aspects", "audio",
            "batch", "critique", "approval", "local",
            "ship"])

    def test_text_and_check(self):
        plan = onepage.onepage_plan(bundle())
        check = onepage.onepage_check(plan)
        self.assertTrue(check["ok"])
        text = onepage.onepage_text(plan)
        self.assertIn("onepage_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            onepage.onepage_check({})
        self.assertEqual(str(ctx.exception),
                         "not a onepage_plan dict")

    def test_handler_measure_and_declared(self):
        handler = onepage.HANDLERS["film.onepage"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["onepage_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        wrapped = handler({"bundle": bundle()})
        self.assertEqual(wrapped["mode"], "declared")

    def test_handler_rejects(self):
        handler = onepage.HANDLERS["film.onepage"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class OnepageRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.onepage", onepage.HANDLERS)
        self.assertIn("film.onepage", onepage.INFO)

    def test_factory_binding(self):
        self.assertEqual(onepage.onepage_check.__name__,
                         "onepage_check")
        self.assertEqual(onepage.onepage_check.__module__,
                         "white_rose.onepage")
        self.assertIn("onepage_plan",
                      onepage.onepage_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/onepage_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 375)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["compile_hash"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["onepage_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["onepage_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["onepage_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
