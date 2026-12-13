"""اختبارات بوابة film.partpose (قص رسمة معتمدة
إلى أجزاء ووضعها).

مقطع إثبات القلم الحي نفسه
(partpose-harbour-cat-demo: 6 أجزاء و12 إطارًا
و92 بكسلًا معتمًا ومدى هجوم 2 وورقة 480x252)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع
والبيان وتصدير JSON بصيغة حزمة القلم وCSV
والمشروع وورقة PNG كلها مطابقة لملفات القلم
المنشورة. السيئة رخصة MIT ومصيّر سحابي،
والتحذيرية خاصة بالوردة (سقف تداخل رخو؛ القلم
لا تحذير عنده) وموثّقتان. blob 8f178fa7.
"""
import copy
import hashlib
import json
import unittest

from white_rose import partpose

GOOD_SHA = "cda14b83b5453a07a75a9bc4f572c87201f06a3e233cb21bd816cec811b06c86"
BAD_SHA = "ff0f84343b93cf745f8bebcfac41a1e5732b58d296708aa4f8c468055301e3e6"
WARN_SHA = "73565847b9e51ba0f2bc7963baea9ce5ed7111bea2eae6d2068dbaa8e35baefa"
COMPILE_SHA = "ee0f092b087e64c4022a93dffc4b32483bced480d82dee51b78381a159df3fb1"
MANIFEST_SHA = "b735ac57"
EXPORT_JSON_SHA = "defa733b"
EXPORT_CSV_SHA = "73439c57"
PROJECT_SHA = "355560a1"
PNG_SHA = "a6130b3ea2878014e98212bdfa037e2699bae547e8877bfc8ded04cf970b71c5"


def bundle(mutate=None):
    data = copy.deepcopy(partpose.partpose_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = partpose.partpose_measure(data)
        data["outputs"] = partpose.partpose_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = partpose._partpose_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_overlap(data):
    data["ceilings"]["max_overlap"] = 4


def report_of(data):
    return partpose.partpose_report(
        partpose.partpose_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class PartposeCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["parts"], 6)
        self.assertEqual(out["frames"], 12)
        self.assertEqual(out["opaque"], 92)
        self.assertEqual(out["attack_reach"], 2)

    def test_cut_partitions_approved_drawing(self):
        data = bundle()
        cut, stats = partpose.partpose_cut(data)
        self.assertEqual(
            sum(len(c) for c in cut.values()),
            stats["opaque"])
        self.assertEqual(stats["seam_edges"], 12)
        self.assertEqual(stats["seam_colour_changes"], 12)
        frames, _st = partpose.partpose_frames(data)
        base = {(x, y): sym
                for y, row in enumerate(data["grid"])
                for x, sym in enumerate(row) if sym != "."}
        self.assertEqual(frames["idle"][0], base)

    def test_measure_proof(self):
        m = partpose.partpose_measure(bundle())
        self.assertEqual(m["max_overlap"], 0)
        self.assertEqual(m["max_outside"], 0)
        self.assertEqual(m["max_part_step"], 1.0)
        self.assertEqual(m["max_foot_lift"], 0)
        self.assertEqual(m["colours_used"], 6)
        self.assertEqual(
            (m["render_w"], m["render_h"]), (480, 252))

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("pose_licence")
        pairs = (
            (partpose.partpose_manifest_text(data),
             MANIFEST_SHA),
            (partpose.partpose_export_json_text(pen),
             EXPORT_JSON_SHA),
            (partpose.partpose_export_csv_text(data),
             EXPORT_CSV_SHA),
            (partpose.partpose_project_text(data),
             PROJECT_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("parts,6",
                      partpose.partpose_export_csv_text(data))
        self.assertIn("parts 6 frames 12 opaque 92 reach 2",
                      partpose.partpose_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        png = partpose.partpose_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertEqual(
            png, partpose.partpose_png_bytes(
                copy.deepcopy(data)))
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(png))
        self.assertEqual(img.size, (480, 252))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            partpose.partpose_compile("", {})
        with self.assertRaises(ValueError):
            partpose.partpose_cut({})


class PartposeGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["partpose_ready"])

        def cloud(data):
            data["renderer"] = "cloud-partpose"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_overlap))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("partpose-loose-overlap",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_approved_and_cut_block(self):
        def unapproved(data):
            data["approved"] = False
        rep = report_of(bundle(unapproved))
        self.assertIn("partpose-approved", rep["by_code"])
        self.assertFalse(rep["ok"])

        def orphan(data):
            row = list(data["parts"][5])
            row[4] = "."
            data["parts"][5] = "".join(row)
        with self.assertRaises(ValueError):
            partpose.partpose_cut(bundle(orphan))

        def seam_floor(data):
            data["ceilings"]["min_seam_colour_ratio"] = 1.1
        rep = report_of(bundle(seam_floor))
        self.assertIn("partpose-cut", rep["by_code"])

    def test_pose_motion_ground_attack_block(self):
        def teleport(data):
            data["actions"]["idle"][1] = {"w": {"dy": -3}}
        rep = report_of(bundle(teleport))
        self.assertIn("partpose-motion", rep["by_code"])

        def lift(data):
            data["actions"]["move"][0] = {
                "f": {"dy": -1}, "k": {"dy": -1}}
        rep = report_of(bundle(lift))
        self.assertIn("partpose-ground", rep["by_code"])

        def short(data):
            data["ceilings"]["min_attack_reach"] = 3
        rep = report_of(bundle(short))
        self.assertIn("partpose-attack", rep["by_code"])

        def fractional(data):
            data["actions"]["idle"][1] = {"w": {"dy": -0.5}}
        with self.assertRaises(ValueError):
            partpose.partpose_frames(bundle(fractional))

    def test_measures_and_outputs_block(self):
        data = bundle()
        data["measures"]["opaque"] = 91
        rep = report_of(data)
        self.assertIn("partpose-cut", rep["by_code"])

        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("partpose-ship", rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["pose_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("partpose-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("partpose-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("partpose-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["partpose_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_overlap)
        data["accepted"] = [{
            "code": "partpose-loose-overlap",
            "reason": "loose overlap accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "partpose-loose-overlap"}]
        rep = report_of(data)
        self.assertIn("partpose-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = partpose.partpose_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "approved", "cut", "pose", "motion", "ground",
            "attack", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = partpose.partpose_plan(bundle())
        check = partpose.partpose_check(plan)
        self.assertTrue(check["ok"])
        text = partpose.partpose_text(plan)
        self.assertIn("partpose_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            partpose.partpose_check({})
        self.assertEqual(str(ctx.exception),
                         "not a partpose_plan dict")

    def test_handler_measure_and_declared(self):
        handler = partpose.HANDLERS["film.partpose"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["partpose_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["partpose_ready"])

    def test_handler_rejects(self):
        handler = partpose.HANDLERS["film.partpose"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class PartposeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.partpose", partpose.HANDLERS)
        self.assertIn("film.partpose", partpose.INFO)
        self.assertEqual(partpose.CAPABILITY,
                         "film.partpose")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 412)
        self.assertIn("film.partpose", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(partpose.partpose_check.__name__,
                         "partpose_check")
        self.assertEqual(partpose.partpose_check.__module__,
                         "white_rose.partpose")
        self.assertIn("partpose_plan",
                      partpose.partpose_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/partpose_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 382)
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
            report_sha(demo["partpose_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["partpose_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["partpose_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
