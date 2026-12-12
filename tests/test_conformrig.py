"""اختبارات بوابة film.conformrig (مطابقة هيكل).

مقطع إثبات القلم الحي نفسه (conformrig-demo: خمس
عظام وحالتان ذهبيتان وسبعة إطارات وأربعة أوقات
تشغيل وثمانية تشغيلات بصفر اختلافات)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والجيدة
والسيئة (رخصة MIT وبصمة إطار صفرية تكسر
التكافؤ) وSVG والبيان وتصدير JSON/CSV ولوحة PNG
كلها مطابقة لتشغيل وحدة القلم وملف لوحته
المنشور. التحذيرية خاصة بالوردة (جلد واحد فقط؛
القلم لا تحذير عنده) وموثّقة. عدّاد HANDLERS لا
يوضع هنا — الوالد يحدّث العدّادات مركزيًا بعد
الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import conformrig

GOOD_SHA = "52e9c6bfdfadb9393b48c663157d755a082e1850c8ba48e34b5c61af78be85eb"
BAD_SHA = "e0d1c9bb108d9fd473959b17d9cc3c1c184bb932f26d7c9897d7cafba65a1659"
WARN_SHA = "63e16b09019be3756432eb86806ca590ee4efb245fc4b235711e3ab8af5312c8"
COMPILE_SHA = "2db3db87668b3f2741b29bfdf9f8b231db62753d35d889f571117d0a09252b2b"
SVG_SHA = "7ee1304e"
MANIFEST_SHA = "5547c034"
EXPORT_JSON_SHA = "b45f75fe"
EXPORT_CSV_SHA = "1c090b28"
PNG_SHA = "e1973d473a89f161925fff2faacec165eaeba99a1fa6b92c8c7a097fd3bf8222"


def frame(i, state):
    return {"pose": [round(0.1 * i, 2), 1.0 - 0.05 * i],
            "draw": ["body", "scarf", "head"],
            "events": ["step"] if i % 2 else [],
            "audio": ["footstep"] if i % 2 else [],
            "state": state}


def cases():
    return [
        {"id": "walk", "animation": "walk-cycle",
         "fps": 24,
         "frames": [frame(i, "walk") for i in range(4)]},
        {"id": "jump", "animation": "jump",
         "fps": 24,
         "frames": [frame(i, "air") for i in range(3)]}]


def session(case_rows=None, **over):
    rows = case_rows or cases()
    runtimes = [
        {"name": name, "platform": platform,
         "licence": "MIT", "local": True, "paid": False}
        for name, platform in (
            ("web", "browser"), ("unity", "unity"),
            ("godot", "godot"), ("flutter", "flutter"))]
    runs = [{"runtime": rt["name"], "case": ca["id"],
             "frames": [conformrig.conformrig_frame_hash(f)
                        for f in ca["frames"]]}
            for rt in runtimes for ca in rows]
    data = {
        "skeleton": {
            "bones": [
                {"name": "root", "parent": None,
                 "inherit": "normal", "length": 0.0},
                {"name": "spine", "parent": "root",
                 "inherit": "normal", "length": 0.4},
                {"name": "head", "parent": "spine",
                 "inherit": "no-scale", "length": 0.2},
                {"name": "leg-l", "parent": "root",
                 "inherit": "normal", "length": 0.5},
                {"name": "shin-l", "parent": "leg-l",
                 "inherit": "only-translation",
                 "length": 0.45}],
            "constraints": [
                {"name": "leg-ik", "kind": "ik",
                 "bones": ["leg-l", "shin-l"]},
                {"name": "scarf-phys", "kind": "physics",
                 "bones": ["spine"]}],
            "skins": ["default", "winter"]},
        "inputs": {"speed": "number", "jump": "trigger",
                   "talking": "bool", "label": "string"},
        "states": ["idle", "walk", "air"],
        "runtimes": runtimes, "runs": runs,
        "format": {"open": True,
                   "exports": ["json", "binary", "atlas"],
                   "file": "girl.rig.json",
                   "sha256": conformrig
                   .conformrig_model_hash(
                       "conformrig-demo", rows)},
        "studio": {"local_first": True, "paid": False,
                   "vendor_lock": False,
                   "licence": "MIT"}}
    data.update(over)
    return data


def bundle(**over):
    rows = over.pop("cases", None) or cases()
    data = {"board": {"name": "conformrig-demo"},
            "licence": "contract-only",
            "title": "conformrig-demo", "cases": rows,
            "session": over.pop("session", None)
            or session(rows),
            "status": "completed", "accepted": []}
    data.update(over)
    data["rendered"] = conformrig.conformrig_compile(
        data["title"], data["cases"], data["session"])
    return data


def compile_args():
    return ("conformrig-demo", cases(), session())


def report_of(data):
    return conformrig.conformrig_report(
        conformrig.conformrig_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ConformrigCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = conformrig.conformrig_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["bones"], 5)
        self.assertEqual(out["stats"]["cases"], 2)
        self.assertEqual(out["stats"]["frames"], 7)
        self.assertEqual(out["stats"]["runs"], 8)
        self.assertEqual(out["stats"]["mismatches"], 0)
        self.assertTrue(out["stats"]["parity_ready"])

    def test_units(self):
        rows = conformrig.conformrig_parity_rows(
            cases(), session())
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(r["match"] for r in rows))
        self.assertEqual(
            len(conformrig.conformrig_runtime_rows(
                session())), 4)
        self.assertNotEqual(
            conformrig.conformrig_case_hash(cases()[0]),
            conformrig.conformrig_case_hash(cases()[1]))
        self.assertEqual(conformrig.CONFORMRIG_CHANNELS,
                         ("pose", "draw", "events",
                          "audio", "state"))

    def test_exports_proof(self):
        pairs = (
            (conformrig.conformrig_svg_text, SVG_SHA),
            (conformrig.conformrig_manifest_text,
             MANIFEST_SHA),
            (conformrig.conformrig_export_json_text,
             EXPORT_JSON_SHA),
            (conformrig.conformrig_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in pairs:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = conformrig.conformrig_png_bytes(
            *compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            conformrig.conformrig_compile("", cases())
        with self.assertRaises(ValueError):
            conformrig.conformrig_compile("x", [])
        with self.assertRaises(ValueError):
            conformrig.conformrig_compile(
                "x", cases(), width=100, height=100)

    def test_deepcopy_isolation(self):
        rows = cases()
        snapshot = copy.deepcopy(rows)
        conformrig.conformrig_compile(
            "conformrig-demo", rows, session())
        self.assertEqual(rows, snapshot)


class ConformrigGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["conformrig_ready"])

        bad_session = session()
        bad_session["runs"][0]["frames"][1] = "0" * 64
        bad = report_of(bundle(licence="MIT",
                               session=bad_session))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn_session = session()
        warn_session["skeleton"]["skins"] = ["default"]
        warn = report_of(bundle(session=warn_session))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("conformrig-single-skin",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_skeleton_and_constraints_block(self):
        data = session()
        data["skeleton"]["bones"][1]["parent"] = "ghost"
        rep = report_of(bundle(session=data))
        self.assertIn("conformrig-skeleton", rep["by_code"])
        data = session()
        data["skeleton"]["constraints"] = [
            {"name": "scarf-phys", "kind": "physics",
             "bones": ["spine"]}]
        rep = report_of(bundle(session=data))
        self.assertIn("conformrig-constraints",
                      rep["by_code"])
        rep = report_of(bundle(licence="MIT"))
        self.assertIn("conformrig-licence", rep["by_code"])

    def test_inputs_golden_runtimes_block(self):
        rep = report_of(bundle(session=session(
            inputs={"speed": "number"})))
        self.assertIn("conformrig-inputs", rep["by_code"])
        rows = cases()
        rows[0]["frames"][0]["draw"] = ["body", "body"]
        rep = report_of(bundle(cases=rows,
                               session=session(rows)))
        self.assertIn("conformrig-golden", rep["by_code"])
        data = session()
        data["runtimes"] = data["runtimes"][:2]
        data["runs"] = [r for r in data["runs"]
                        if r["runtime"] in ("web", "unity")]
        rep = report_of(bundle(session=data))
        self.assertIn("conformrig-runtimes", rep["by_code"])

    def test_parity_and_local_block(self):
        data = session()
        data["runs"] = data["runs"][:-1]
        rep = report_of(bundle(session=data))
        self.assertIn("conformrig-parity", rep["by_code"])
        rep = report_of(bundle(session=session(
            studio={"local_first": False, "paid": True,
                    "vendor_lock": True,
                    "licence": "MIT"})))
        self.assertIn("conformrig-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("conformrig-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["conformrig_verified"])

    def test_accepted_waiver(self):
        data = session()
        data["skeleton"]["skins"] = ["default"]
        data = bundle(session=data)
        data["accepted"] = [{
            "code": "conformrig-single-skin",
            "reason": "single skin accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "conformrig-single-skin"}]
        rep = report_of(data)
        self.assertIn("conformrig-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = conformrig.conformrig_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "declared", "skeleton", "constraints",
            "inputs", "golden", "runtimes", "parity",
            "local", "rendered", "ship"])

    def test_text_and_check(self):
        plan = conformrig.conformrig_plan(bundle())
        check = conformrig.conformrig_check(plan)
        self.assertTrue(check["ok"])
        text = conformrig.conformrig_text(plan)
        self.assertIn("conformrig_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            conformrig.conformrig_check({})
        self.assertEqual(str(ctx.exception),
                         "not a conformrig_plan dict")

    def test_handler_measure_and_declared(self):
        handler = conformrig.HANDLERS["film.conformrig"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["conformrig_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = conformrig.HANDLERS["film.conformrig"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ConformrigRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (362 بعد الشرائح).
        self.assertIn("film.conformrig",
                      conformrig.HANDLERS)
        self.assertIn("film.conformrig", conformrig.INFO)

    def test_factory_binding(self):
        self.assertEqual(
            conformrig.conformrig_check.__name__,
            "conformrig_check")
        self.assertEqual(
            conformrig.conformrig_check.__module__,
            "white_rose.conformrig")
        self.assertIn(
            "conformrig_plan",
            conformrig.conformrig_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/conformrig_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 362)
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
            report_sha(demo["conformrig_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["conformrig_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["conformrig_failure"]),
            BAD_SHA)


if __name__ == "__main__":
    unittest.main()
