"""اختبارات بوابة film.lanequeue (مسارات متوازية).

مقطع إثبات القلم الحي نفسه (lanequeue-demo: 3 مسارات
shot-a وshot-b وsound تندمج بالترتيب ومسح بقايا
معايَن يزيل lane/old-b وwt/old-a)؛ حقائق الإثبات
معاد إنتاجها بالهاش: التجميع والجيدة والسيئة
(رخصة MIT وتصادم ملف) وSVG والبيان وتصدير
JSON/CSV ولوحة PNG كلها مطابقة لملفات إثبات القلم
المنشورة (lanequeue_report.json وlanequeue_board.png).
التحذيرية خاصة بالوردة (بلا مسح بقايا؛ القلم لا
تحذير عنده) وموثّقة. عدّاد core.HANDLERS وبحث
core.plan محذوفان هنا عمدًا: التسجيل المركزي عند
المنسّق (352 حاليًا، 355 بعد الشرائح الثلاث) وdemo
يحمل 355 كما هو مخطط.
"""
import copy
import hashlib
import json
import unittest

from white_rose import lanequeue

GOOD_SHA = "449343b757e1f08fd7dc15697fd28a04c1594d5f61e45dfa062cd53a16611398"
BAD_SHA = "db06d71162c0f912f6a2a9e6995c85ac198521b3d57d27f2207f9f21146d12b3"
WARN_SHA = "c5067ef95db6b786af6bbd5f52d2af73056de5de6c5498e9c0b857733594ef2e"
COMPILE_SHA = "ae3f29c001ebdc180de84decf224de005d59d453b139e134b932894d976db63c"
SVG_SHA = "43667bb4"
MANIFEST_SHA = "6ed19a93"
EXPORT_JSON_SHA = "12abbddc"
EXPORT_CSV_SHA = "566c9ea4"
PNG_SHA = "c5242feb029c22d05812ae112fb8029286d21afc51f14d4d44a18c46d39b508c"


def lanes():
    return [
        {"id": "shot-a", "workspace": "wt/a",
         "branch": "lane/a", "head": "aaa111",
         "files": ["shots/a.py", "shots/a.json"],
         "author_model": "model-x",
         "tests": {"queued_at": 0, "started_at": 1,
                   "finished_at": 5, "passed": True},
         "review": {"reviewer_model": "model-y",
                    "verdict": "approve", "head": "aaa111"},
         "merge": {"order": 1, "merged_at": 10,
                   "deploy_ok": True}},
        {"id": "shot-b", "workspace": "wt/b",
         "branch": "lane/b", "head": "bbb222",
         "files": ["shots/b.py"],
         "author_model": "model-y",
         "tests": {"queued_at": 0, "started_at": 5,
                   "finished_at": 9, "passed": True},
         "review": {"reviewer_model": "model-x",
                    "verdict": "approve", "head": "bbb222"},
         "merge": {"order": 2, "merged_at": 12,
                   "deploy_ok": True}},
        {"id": "sound", "workspace": "wt/c",
         "branch": "lane/c", "head": "ccc333",
         "files": ["sound/c.py", "sound/c.wav"],
         "author_model": "model-x",
         "tests": {"queued_at": 2, "started_at": 9,
                   "finished_at": 11, "passed": True},
         "review": {"reviewer_model": "model-z",
                    "verdict": "approve", "head": "ccc333"},
         "merge": {"order": 3, "merged_at": 14,
                   "deploy_ok": True}}]


def cleanup():
    return {"previewed": True, "items": [
        {"name": "wt/old-a", "age_days": 30,
         "merged": True, "dirty": False, "remove": True},
        {"name": "lane/old-b", "age_days": 20,
         "merged": True, "dirty": False, "remove": True},
        {"name": "wt/live", "age_days": 30,
         "merged": False, "dirty": True, "remove": False},
        {"name": "wt/fresh", "age_days": 3,
         "merged": True, "dirty": False, "remove": False}]}


def bundle(licence="contract-only", lanes_=None,
           cleanup_="default"):
    rows = lanes() if lanes_ is None else lanes_
    clean = cleanup() if cleanup_ == "default" else cleanup_
    return {"board": {"name": "lanequeue-demo"},
            "licence": licence, "title": "lanequeue-demo",
            "lanes": rows, "cleanup": clean,
            "rendered": lanequeue.lanequeue_compile(
                "lanequeue-demo", rows, clean),
            "status": "completed", "accepted": []}


def report_of(data):
    return lanequeue.lanequeue_report(
        lanequeue.lanequeue_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class LanequeueCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = lanequeue.lanequeue_compile(
            "lanequeue-demo", lanes(), cleanup())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["stats"]["lanes"], 3)
        self.assertEqual(out["stats"]["files"], 5)
        self.assertEqual(out["stats"]["merge_sequence"],
                         ["shot-a", "shot-b", "sound"])
        self.assertEqual(out["stats"]["safe_cleanup"],
                         ["lane/old-b", "wt/old-a"])
        self.assertTrue(out["stats"]["ship_ready"])

    def test_safe_cleanup_unit(self):
        safe, problems = lanequeue.lanequeue_safe_cleanup(
            cleanup()["items"])
        self.assertEqual(safe, ["lane/old-b", "wt/old-a"])
        self.assertEqual(problems, [])
        safe, problems = lanequeue.lanequeue_safe_cleanup([
            {"name": "wt/live", "age_days": 30,
             "merged": False, "dirty": True, "remove": True},
            {"name": "wt/old", "age_days": 30,
             "merged": True, "dirty": False,
             "remove": False}])
        self.assertEqual(safe, ["wt/old"])
        self.assertIn("unsafe-removal:wt/live", problems)
        self.assertIn("safe-not-removed:wt/old", problems)

    def test_exports_proof(self):
        args = ("lanequeue-demo", lanes(), cleanup())
        cases = (
            (lanequeue.lanequeue_svg_text, SVG_SHA),
            (lanequeue.lanequeue_manifest_text,
             MANIFEST_SHA),
            (lanequeue.lanequeue_export_json_text,
             EXPORT_JSON_SHA),
            (lanequeue.lanequeue_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = lanequeue.lanequeue_png_bytes(
            "lanequeue-demo", lanes(), cleanup())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            lanequeue.lanequeue_compile("", lanes())
        with self.assertRaises(ValueError):
            lanequeue.lanequeue_compile("x", [])
        with self.assertRaises(ValueError):
            lanequeue.lanequeue_compile("x", "nope")
        with self.assertRaises(ValueError):
            lanequeue.lanequeue_compile(
                "x", lanes(), width=100, height=100)

    def test_deepcopy_isolation(self):
        rows, clean = lanes(), cleanup()
        snapshot = copy.deepcopy((rows, clean))
        lanequeue.lanequeue_compile(
            "lanequeue-demo", rows, clean)
        self.assertEqual((rows, clean), snapshot)


class LanequeueGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["lanequeue_ready"])

        rows = lanes()
        rows[1]["files"] = ["shots/a.py"]
        bad = report_of(bundle(licence="MIT", lanes_=rows))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)
        self.assertEqual(bad["warnings"], 0)

        warn = report_of(bundle(cleanup_=None))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("lanequeue-no-cleanup-sweep",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_isolation_blocks(self):
        rows = lanes()
        rows[1]["workspace"] = "wt/a"
        rep = report_of(bundle(lanes_=rows))
        self.assertIn("lanequeue-isolation", rep["by_code"])

    def test_testqueue_blocks(self):
        rows = lanes()
        rows[1]["tests"] = {"queued_at": 0, "started_at": 4,
                            "finished_at": 9,
                            "passed": True}
        rep = report_of(bundle(lanes_=rows))
        self.assertIn("lanequeue-testqueue", rep["by_code"])

    def test_review_blocks(self):
        rows = lanes()
        rows[0]["review"] = {"reviewer_model": "model-x",
                             "verdict": "approve",
                             "head": "stale99"}
        rep = report_of(bundle(lanes_=rows))
        self.assertIn("lanequeue-review", rep["by_code"])

    def test_mergequeue_blocks(self):
        rows = lanes()
        rows[2]["merge"] = {"order": 3, "merged_at": 11,
                            "deploy_ok": False}
        rep = report_of(bundle(lanes_=rows))
        self.assertIn("lanequeue-mergequeue", rep["by_code"])

    def test_cleanup_blocks(self):
        clean = cleanup()
        clean["previewed"] = False
        clean["items"][2]["remove"] = True
        rep = report_of(bundle(cleanup_=clean))
        self.assertIn("lanequeue-cleanup", rep["by_code"])
        self.assertNotIn("lanequeue-no-cleanup-sweep",
                         rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("lanequeue-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["lanequeue_verified"])

    def test_accepted_waiver(self):
        data = bundle(cleanup_=None)
        data["accepted"] = [{
            "code": "lanequeue-no-cleanup-sweep",
            "reason": "sweep runs weekly, not per film"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_accepted_unknown_and_no_reason(self):
        data = bundle()
        data["accepted"] = [{"code": "nope", "reason": "x"},
                            {"code": "lanequeue-licence"}]
        rep = report_of(data)
        self.assertIn("lanequeue-accept-unknown-code",
                      rep["by_code"])
        self.assertIn("lanequeue-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = lanequeue.lanequeue_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "isolation",
                          "testqueue", "review",
                          "mergequeue", "cleanup",
                          "rendered", "ship"])

    def test_text_and_check(self):
        plan = lanequeue.lanequeue_plan(bundle())
        check = lanequeue.lanequeue_check(plan)
        self.assertTrue(check["ok"])
        text = lanequeue.lanequeue_text(plan)
        self.assertIn("lanequeue_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            lanequeue.lanequeue_check({})
        self.assertEqual(str(ctx.exception),
                         "not a lanequeue_plan dict")

    def test_handler_measure_and_declared(self):
        handler = lanequeue.HANDLERS["film.lanequeue"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["lanequeue_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = lanequeue.HANDLERS["film.lanequeue"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class LanequeueRegistryTests(unittest.TestCase):
    def test_registered_in_module(self):
        # core.HANDLERS count / core.plan intentionally not
        # asserted: central registration is the
        # coordinator's step (352 now, 355 after the
        # three slices).
        self.assertIn("film.lanequeue", lanequeue.HANDLERS)
        self.assertIn("film.lanequeue", lanequeue.INFO)

    def test_factory_binding(self):
        self.assertEqual(lanequeue.lanequeue_check.__name__,
                         "lanequeue_check")
        self.assertEqual(
            lanequeue.lanequeue_check.__module__,
            "white_rose.lanequeue")
        self.assertIn("lanequeue_plan",
                      lanequeue.lanequeue_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/lanequeue_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 355)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["lanequeue_success"]),
                         GOOD_SHA)
        self.assertEqual(
            report_sha(demo["lanequeue_warnings"]), WARN_SHA)
        self.assertEqual(report_sha(demo["lanequeue_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
