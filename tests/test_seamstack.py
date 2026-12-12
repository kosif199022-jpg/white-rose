"""اختبارات بوابة film.seamstack (تخطيط لكل مشهد).

مقطع إثبات القلم الحي نفسه (seamstack-demo: مصدر
1800 ثانية و5 مقاطع يُختار منها a وb)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والجيدة
والسيئة (رخصة MIT وفيديو يغادر الجهاز) وSVG
والبيان وتصدير JSON/CSV وورقة PNG كلها مطابقة
لملفات إثبات القلم المنشورة. التحذيرية خاصة
بالوردة (تخطيط واحد لكل المختار؛ القلم لا تحذير
عنده) وموثّقة. عدّاد core.HANDLERS وربط core
يحدّثهما الوالد مركزيًا (352 بعد الشرائح الثلاث)
فلا عدّاد هنا.
"""
import copy
import hashlib
import json
import unittest

from white_rose import seamstack

GOOD_SHA = "f05f13503dc984e51a14ae9cdacef880e9af89cad9208e0da4c89170b77be63b"
BAD_SHA = "4ada65e4f6044c5ab0355c32e2de467b40bd492a58eb2dfbb87074b30d345995"
WARN_SHA = "4db2dc5d4c53c9b41da3294e98fcc8b4fcd364c4c18433f83ca550c3ef7fd921"
COMPILE_SHA = "4e7b717d9d2e55a0090b071ff65ba647aeb43f09e7e254225d0eea0b485cffd9"
SVG_SHA = "ebaac71a"
MANIFEST_SHA = "040df665"
EXPORT_JSON_SHA = "1daed887"
EXPORT_CSV_SHA = "aec8679e"
PNG_SHA = "fe70bfeefcfd205b8d7dfaeb5f2f741ce30b8833bfb28f7e721d48672f82f263"


def face(cy):
    return {"cx": 0.5, "cy": cy, "w": 0.34, "h": 0.18}


def speaker(sid, cy):
    return {"id": sid, "face": face(cy)}


def clip(cid, a, b, score, scenes, **kw):
    row = {"id": cid, "start_s": a, "end_s": b,
           "score": score, "hook": "hook " + cid,
           "titles": {"youtube": "T " + cid,
                      "tiktok": "T " + cid + " tt"},
           "scenes": scenes}
    row.update(kw)
    return row


WORDS = [{"w": "w%d" % i, "start_s": i * 2,
          "end_s": i * 2 + 2} for i in range(400)]
CLIPS = [
    clip("a", 100, 140, 88, [
        {"start_s": 100, "end_s": 125, "layout": "stack",
         "speakers": [speaker("s1", 0.25),
                      speaker("s2", 0.75)]},
        {"start_s": 125, "end_s": 140, "layout": "track",
         "speakers": [speaker("s1", 0.4)]}],
        recut={"segments": [[55, 60]]}),
    clip("b", 300, 340, 92, [
        {"start_s": 300, "end_s": 340, "layout": "screen",
         "screen": True,
         "speakers": [speaker("s1", 0.81)]}],
        recut={"segments": [[155, 160], [162, 165]]},
        dub={"lang": "ar", "duration_s": 39,
             "caption_lang": "ar"}),
    clip("c", 120, 155, 80, [
        {"start_s": 120, "end_s": 155, "layout": "track",
         "speakers": [speaker("s1", 0.4)]}]),
    clip("d", 500, 530, 30, [
        {"start_s": 500, "end_s": 530, "layout": "track",
         "speakers": [speaker("s1", 0.4)]}]),
    clip("e", 600, 640, 95, [
        {"start_s": 600, "end_s": 640, "layout": "track",
         "speakers": [speaker("s1", 0.25),
                      speaker("s2", 0.75)]}])]
PAYLOAD = {"sent": ["transcript_text"]}
JOB_OPS = [{"op": "process"}, {"op": "list"},
           {"op": "recut", "clip": "b"},
           {"op": "publish", "clip": "b", "approved": True}]


def bundle(licence="contract-only", clips=None,
           payload=None, job_ops=None):
    clips = copy.deepcopy(CLIPS if clips is None else clips)
    payload = copy.deepcopy(
        PAYLOAD if payload is None else payload)
    job_ops = copy.deepcopy(
        JOB_OPS if job_ops is None else job_ops)
    return {"board": {"name": "seamstack-demo"},
            "licence": licence, "title": "seamstack-demo",
            "source_duration_s": 1800,
            "clips": clips, "transcript": copy.deepcopy(WORDS),
            "payload": payload, "job_ops": job_ops,
            "rendered": seamstack.seamstack_compile(
                "seamstack-demo", 1800, clips,
                copy.deepcopy(WORDS), payload, job_ops),
            "status": "completed", "accepted": []}


def report_of(data):
    return seamstack.seamstack_report(
        seamstack.seamstack_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def proof_args():
    return ("seamstack-demo", 1800, copy.deepcopy(CLIPS),
            copy.deepcopy(WORDS), copy.deepcopy(PAYLOAD),
            copy.deepcopy(JOB_OPS))


class SeamstackCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = seamstack.seamstack_compile(*proof_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual([c["id"] for c in out["selected"]],
                         ["a", "b"])
        self.assertEqual(out["selected"][0]["layouts"],
                         ["stack", "track"])
        self.assertEqual(out["selected"][1]["recut_s"], 20.0)
        reasons = {r["id"]: r["reason"]
                   for r in out["rejected"]}
        self.assertEqual(reasons,
                         {"e": "layout-mismatch",
                          "c": "overlaps-selected",
                          "d": "below-min-score"})
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(out["stats"]["job_stage"],
                         "published")

    def test_layout_derivation_and_geometry(self):
        self.assertEqual(seamstack.seamstack_layout(
            {"speakers": [{}, {}]}), "stack")
        self.assertEqual(seamstack.seamstack_layout(
            {"screen": True, "speakers": [{}]}), "screen")
        self.assertEqual(seamstack.seamstack_layout(
            {"speakers": [{}]}), "track")
        self.assertEqual(seamstack.seamstack_layout(
            {"speakers": []}), "blur")
        geo = seamstack.seamstack_geometry(
            {"speakers": [speaker("s1", 0.47),
                          speaker("s2", 0.75)]})
        self.assertEqual(geo["layout"], "stack")
        self.assertEqual(geo["caption_band"]["y"], 0.46)
        self.assertIn("caption-covers-face", geo["problems"])
        self.assertEqual(len(seamstack.SEAMSTACK_LAYOUTS), 4)

    def test_exports_proof(self):
        cases = (
            (seamstack.seamstack_svg_text, SVG_SHA),
            (seamstack.seamstack_manifest_text, MANIFEST_SHA),
            (seamstack.seamstack_export_json_text,
             EXPORT_JSON_SHA),
            (seamstack.seamstack_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*proof_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_sheet(self):
        png = seamstack.seamstack_png_bytes(*proof_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            seamstack.seamstack_compile("", 1800, CLIPS)
        with self.assertRaises(ValueError):
            seamstack.seamstack_compile("x", 0, CLIPS)
        with self.assertRaises(ValueError):
            seamstack.seamstack_compile("x", 1800, [])
        with self.assertRaises(ValueError):
            seamstack.seamstack_layout("nope")
        with self.assertRaises(ValueError):
            seamstack.seamstack_compile(
                "x", 1800, CLIPS, width=100, height=100)

    def test_deepcopy_isolation(self):
        clips = copy.deepcopy(CLIPS)
        snapshot = copy.deepcopy(clips)
        seamstack.seamstack_compile(
            "seamstack-demo", 1800, clips,
            copy.deepcopy(WORDS), copy.deepcopy(PAYLOAD),
            copy.deepcopy(JOB_OPS))
        self.assertEqual(clips, snapshot)


class SeamstackGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["seamstack_ready"])

        bad = report_of(bundle(
            licence="MIT",
            payload={"sent": ["transcript_text", "video"]}))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        clips = copy.deepcopy(CLIPS)
        clips[0]["scenes"] = [{
            "start_s": 100, "end_s": 140, "layout": "track",
            "speakers": [speaker("s1", 0.4)]}]
        clips[1]["scenes"] = [{
            "start_s": 300, "end_s": 340, "layout": "track",
            "speakers": [speaker("s1", 0.4)]}]
        warn = report_of(bundle(clips=clips))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_none_selected_blocks(self):
        rep = report_of(bundle(
            clips=[copy.deepcopy(CLIPS[3])], job_ops=[]))
        self.assertIn("seamstack-none-selected",
                      rep["by_code"])

    def test_privacy_and_jobops_block(self):
        rep = report_of(bundle(
            payload={"sent": ["transcript_text", "video"]}))
        self.assertIn("seamstack-privacy", rep["by_code"])
        rep = report_of(bundle(job_ops=[
            {"op": "publish", "clip": "b",
             "approved": True}]))
        self.assertIn("seamstack-job-ops", rep["by_code"])

    def test_duplicate_ids_block(self):
        clips = copy.deepcopy(CLIPS)
        clips[1]["id"] = "a"
        rep = report_of(bundle(clips=clips))
        self.assertIn("seamstack-duplicate-ids",
                      rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("seamstack-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["seamstack_verified"])

    def test_accepted_waiver(self):
        clips = copy.deepcopy(CLIPS)
        clips[0]["scenes"] = [{
            "start_s": 100, "end_s": 140, "layout": "track",
            "speakers": [speaker("s1", 0.4)]}]
        clips[1]["scenes"] = [{
            "start_s": 300, "end_s": 340, "layout": "track",
            "speakers": [speaker("s1", 0.4)]}]
        data = bundle(clips=clips)
        data["accepted"] = [{
            "code": "seamstack-single-layout",
            "reason": "uniform look reviewed"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = seamstack.seamstack_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "layout", "seam",
                          "privacy", "recut", "jobops",
                          "rendered", "ship"])

    def test_text_and_check(self):
        plan = seamstack.seamstack_plan(bundle())
        check = seamstack.seamstack_check(plan)
        self.assertTrue(check["ok"])
        text = seamstack.seamstack_text(plan)
        self.assertIn("seamstack_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            seamstack.seamstack_check({})
        self.assertEqual(str(ctx.exception),
                         "not a seamstack_plan dict")

    def test_handler_measure_and_declared(self):
        handler = seamstack.HANDLERS["film.seamstack"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["seamstack_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = seamstack.HANDLERS["film.seamstack"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SeamstackRegistryTests(unittest.TestCase):
    def test_registered(self):
        # ربط core وعدّاد HANDLERS=352 عند الوالد مركزيًا.
        self.assertIn("film.seamstack", seamstack.HANDLERS)
        self.assertIn("film.seamstack", seamstack.INFO)

    def test_factory_binding(self):
        self.assertEqual(seamstack.seamstack_check.__name__,
                         "seamstack_check")
        self.assertEqual(seamstack.seamstack_check.__module__,
                         "white_rose.seamstack")
        self.assertIn("seamstack_plan",
                      seamstack.seamstack_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/seamstack_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 352)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["seamstack_success"]),
                         GOOD_SHA)
        self.assertEqual(
            report_sha(demo["seamstack_warnings"]), WARN_SHA)
        self.assertEqual(report_sha(demo["seamstack_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
