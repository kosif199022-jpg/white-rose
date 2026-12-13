"""اختبارات بوابة film.capsuleclaim (مطالبة
الكبسولات بالبكسلات وتجهيز الوضعيات تلقائيًا).

مقطع إثبات القلم الحي نفسه
(capsuleclaim-harbour-robot-demo: 36x28 و246
بكسلًا معتمًا و7 عظام و245 داخلًا وبقية واحدة
وورقة 112x28)؛ حقائق الإثبات معاد إنتاجها
بالهاش: التجميع والبيان وتصدير JSON بصيغة حزمة
القلم وCSV والمواصفة/المشروع والإسناد وخريطة
الملكية وورقة PNG كلها مطابقة لملفات القلم.
السيئة رخصة MIT ومصيّر سحابي، والتحذيرية خاصة
بالوردة (سقف بقايا رخو أكبر من 250 بالألف؛
القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import capsuleclaim

GOOD_SHA = "1e0a99d18865545cb87a91d7ab4113745ca3551caad678114f5d98f22e2d2238"
BAD_SHA = "31549f6a6708860d67a225e4a1c799f09f14b8c65e68ebdfe3952de1eb494270"
WARN_SHA = "2db6a19d1f7eaa0fc699807f376979cf11d10d7531aa818e8196e3352df12c57"
COMPILE_SHA = "48e5d2a460033c729c1f18a35ebc2486167e5b3a130b9abc06ed04cea208d3d2"
MANIFEST_SHA = "f4d006e6"
EXPORT_JSON_SHA = "5aa99366"
EXPORT_CSV_SHA = "2692118a"
PROJECT_SHA = "e2456f53"
ASSIGNMENT_SHA = "44ea19d3"
OWNERSHIP_SHA = ("993856bca17f9022a30fcf92212c8164107d89102131"
                 "ddab897a205aef446310")
PNG_SHA = ("236e36b3b47e083415dcb83f1d4c2117512262c8a83805d6"
           "ba2cf3dba76b44a5")


def bundle(mutate=None):
    data = copy.deepcopy(
        capsuleclaim.capsuleclaim_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = \
            capsuleclaim.capsuleclaim_measure(data)
        data["outputs"] = \
            capsuleclaim.capsuleclaim_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = capsuleclaim._capsuleclaim_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_leftover(data):
    data["constraints"]["max_leftover_permille"] = 500


def report_of(data):
    return capsuleclaim.capsuleclaim_report(
        capsuleclaim.capsuleclaim_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class CapsuleclaimCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["opaque"], 246)
        self.assertEqual(out["bones"], 7)
        self.assertEqual(out["frames"], 3)
        self.assertEqual(out["leftover"], 1)

    def test_claim_is_total_and_measured(self):
        data = bundle()
        assignment = capsuleclaim.capsuleclaim_assign(data)
        counts = capsuleclaim.capsuleclaim_counts(data)
        self.assertEqual(len(assignment), 246)
        self.assertEqual(
            sum(r["inside"] + r["leftover"]
                for r in counts.values()), 246)
        self.assertEqual(data["measures"]["inside"], 245)
        for row in counts.values():
            self.assertGreaterEqual(
                row["inside"] + row["leftover"], 8)

    def test_leftover_goes_to_nearest_bone(self):
        data = bundle()
        for bone in data["bones"]:
            bone["radius"] = 0.4
        assignment = capsuleclaim.capsuleclaim_assign(data)
        self.assertEqual(len(assignment), 246)
        self.assertLess(
            sum(1 for c in assignment.values() if c["inside"]),
            100)
        counts = capsuleclaim.capsuleclaim_counts(data)
        self.assertEqual(
            sum(r["inside"] + r["leftover"]
                for r in counts.values()), 246)

    def test_pose_hold_and_parent_chain(self):
        data = bundle()
        rest, _c, _o = \
            capsuleclaim.capsuleclaim_frame_pixels(
                data, "rest")
        wave, _c, _o = \
            capsuleclaim.capsuleclaim_frame_pixels(
                data, "wave")
        hold, _c, _o = \
            capsuleclaim.capsuleclaim_frame_pixels(
                data, "wave_hold")
        self.assertEqual(wave, hold)
        self.assertNotEqual(rest, wave)
        data["frames"] = [
            {"name": "rest", "root": [0, 0], "pose": {}},
            {"name": "parent_only", "root": [0, 0], "pose": {
                "arm_r": {"deg": -30}}}]
        moved, _c, _o = \
            capsuleclaim.capsuleclaim_frame_pixels(
                data, "parent_only")
        self.assertNotEqual(rest, moved)

    def test_measure_proof(self):
        m = capsuleclaim.capsuleclaim_measure(bundle())
        self.assertEqual((m["width"], m["height"]), (36, 28))
        self.assertEqual(m["points"], 12)
        self.assertEqual(m["leftover_permille"], 4)
        self.assertEqual(m["min_bone_pixels"], 14)
        self.assertTrue(m["coverage_exact"])
        self.assertTrue(m["hold_exact"])
        self.assertEqual(m["posed_changed"], 138)
        self.assertEqual(m["collisions"], 4)
        self.assertEqual(m["out_of_bounds"], 0)
        self.assertEqual((m["sheet_w"], m["sheet_h"]),
                         (112, 28))

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("capsuleclaim_licence")
        pairs = (
            (capsuleclaim.capsuleclaim_manifest_text(data),
             MANIFEST_SHA),
            (capsuleclaim.capsuleclaim_export_json_text(pen),
             EXPORT_JSON_SHA),
            (capsuleclaim.capsuleclaim_export_csv_text(data),
             EXPORT_CSV_SHA),
            (capsuleclaim.capsuleclaim_project_text(data),
             PROJECT_SHA),
            (capsuleclaim.capsuleclaim_spec_text(data),
             PROJECT_SHA),
            (capsuleclaim.capsuleclaim_assignment_text(data),
             ASSIGNMENT_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn(
            "measure,value",
            capsuleclaim.capsuleclaim_export_csv_text(data))
        self.assertIn(
            "bone,inside,leftover,total",
            capsuleclaim.capsuleclaim_assignment_text(data))
        self.assertIn(
            "opaque 246 bones 7 frames 3 leftover 1",
            capsuleclaim.capsuleclaim_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        png = capsuleclaim.capsuleclaim_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertEqual(
            png, capsuleclaim.capsuleclaim_sheet_bytes(
                copy.deepcopy(data)))
        ownership = \
            capsuleclaim.capsuleclaim_ownership_bytes(data)
        self.assertEqual(
            hashlib.sha256(ownership).hexdigest(),
            OWNERSHIP_SHA)
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(png))
        self.assertEqual(img.size, (112, 28))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            capsuleclaim.capsuleclaim_compile("", {})
        with self.assertRaises(ValueError):
            capsuleclaim.capsuleclaim_assign({})


class CapsuleclaimGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["capsuleclaim_ready"])

        def cloud(data):
            data["renderer"] = "cloud-capsuleclaim"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_leftover))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("capsuleclaim-loose-leftover",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_points_block(self):
        data = bundle()
        data["bones"][0]["a"] = "nope"
        rep = report_of(data)
        self.assertIn("capsuleclaim-points", rep["by_code"])
        self.assertIn("is not a point",
                      rep["findings"][-1]["message"])
        data = bundle()
        data["points"][0]["kind"] = "hinge"
        rep = report_of(data)
        self.assertIn("capsuleclaim-points", rep["by_code"])
        data = bundle()
        data["bones"][1]["parent"] = "head"
        rep = report_of(data)
        self.assertIn("cycle",
                      " ".join(f["message"]
                               for f in rep["findings"]))

    def test_claim_and_pose_block(self):
        data = bundle()
        data["measures"]["opaque"] = 245
        rep = report_of(data)
        self.assertIn("capsuleclaim-claim", rep["by_code"])

        def off_canvas(data):
            for frame in data["frames"]:
                frame["root"] = [20, 0]
        rep = report_of(bundle(off_canvas))
        self.assertIn("capsuleclaim-pose", rep["by_code"])

    def test_hold_and_limits_block(self):
        def broken_hold(data):
            data["frames"][2]["pose"]["arm_r"]["deg"] = -40
        rep = report_of(bundle(broken_hold))
        self.assertIn("capsuleclaim-hold", rep["by_code"])

        def tight_cap(data):
            data["constraints"]["max_leftover_permille"] = 0
        rep = report_of(bundle(tight_cap))
        self.assertIn("capsuleclaim-limits", rep["by_code"])

        def high_floor(data):
            data["constraints"]["min_bone_pixels"] = 99
        rep = report_of(bundle(high_floor))
        self.assertIn("capsuleclaim-limits", rep["by_code"])
        self.assertIn("smallest bone",
                      " ".join(f["message"]
                               for f in rep["findings"]))

    def test_deterministic_block(self):
        calls = {"n": 0}

        def alternating(_data):
            calls["n"] += 1
            return b"a" if calls["n"] % 2 else b"b"

        with mock.patch.object(
                capsuleclaim, "capsuleclaim_sheet_bytes",
                alternating):
            rep = report_of(bundle())
        self.assertIn("capsuleclaim-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["capsuleclaim_licence"][
                "assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("capsuleclaim-licence", rep["by_code"])

        def wrong_code(data):
            data["capsuleclaim_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("capsuleclaim-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("capsuleclaim-local", rep["by_code"])

    def test_ship_block(self):
        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("capsuleclaim-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["leftover"] = 99
        rep = report_of(data)
        self.assertIn("capsuleclaim-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["capsuleclaim_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_leftover)
        data["accepted"] = [{
            "code": "capsuleclaim-loose-leftover",
            "reason": "loose leftover accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "capsuleclaim-loose-leftover"}]
        rep = report_of(data)
        self.assertIn("capsuleclaim-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "capsuleclaim-nope",
            "reason": "nothing to waive"}]
        rep = report_of(data)
        self.assertIn("capsuleclaim-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = capsuleclaim.capsuleclaim_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "points", "claim", "pose", "hold", "limits",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = capsuleclaim.capsuleclaim_plan(bundle())
        check = capsuleclaim.capsuleclaim_check(plan)
        self.assertTrue(check["ok"])
        text = capsuleclaim.capsuleclaim_text(plan)
        self.assertIn("capsuleclaim_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            capsuleclaim.capsuleclaim_check({})
        self.assertEqual(str(ctx.exception),
                         "not a capsuleclaim_plan dict")

    def test_handler_measure_and_declared(self):
        handler = capsuleclaim.HANDLERS["film.capsuleclaim"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["capsuleclaim_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["capsuleclaim_ready"])

    def test_handler_rejects(self):
        handler = capsuleclaim.HANDLERS["film.capsuleclaim"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class CapsuleclaimRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.capsuleclaim",
                      capsuleclaim.HANDLERS)
        self.assertIn("film.capsuleclaim", capsuleclaim.INFO)
        self.assertEqual(capsuleclaim.CAPABILITY,
                         "film.capsuleclaim")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 408)
        self.assertIn("film.capsuleclaim", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(
            capsuleclaim.capsuleclaim_check.__name__,
            "capsuleclaim_check")
        self.assertEqual(
            capsuleclaim.capsuleclaim_check.__module__,
            "white_rose.capsuleclaim")
        self.assertIn(
            "capsuleclaim_plan",
            capsuleclaim.capsuleclaim_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/capsuleclaim_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 389)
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
            report_sha(demo["capsuleclaim_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["capsuleclaim_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["capsuleclaim_failure"]),
            BAD_SHA)


if __name__ == "__main__":
    unittest.main()
