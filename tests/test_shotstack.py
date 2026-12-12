"""اختبارات بوابة film.shotstack (مكدّس نسخ لقطات).

مقطع إثبات القلم الحي نفسه (shotstack-demo: ثلاث
لقطات بست نسخ، معتمدة s1 نسخة 2 وs2 نسخة 1 وs3
نسخة 3، مدة كلية 9.5)؛ حقائق الإثبات معاد
إنتاجها بالهاش: التجميع والجيدة والسيئة (رخصة
MIT وقص معكوس الترتيب) وSVG والبيان وتصدير
JSON/CSV ولوحة PNG كلها مطابقة لتشغيل وحدة
القلم وملف لوحته المنشور. التحذيرية خاصة
بالوردة (نسخة واحدة لكل لقطة؛ القلم لا تحذير
عنده) وموثّقة. عدّاد HANDLERS لا يوضع هنا —
الوالد يحدّث العدّادات مركزيًا بعد الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import shotstack

GOOD_SHA = "38bd78f0418899775503b19acc9dd5680f79c6e2199643f9d14ec21c3a2e0e8c"
BAD_SHA = "16773be28b7cc0b335af321633a182bbb805d6561918d1eac73c2a3f6541c05b"
WARN_SHA = "437cdc790408436b0a13477e49ce2ac7773f66fbff06e53aca4e91d7f21f2eb1"
COMPILE_SHA = "aff662a33f9a601384bd98e779a457937f54e532027c29552c0c4d52a92b2f1d"
SVG_SHA = "5d59b9b2"
MANIFEST_SHA = "22bee442"
EXPORT_JSON_SHA = "38d18b88"
EXPORT_CSV_SHA = "93e3a6da"
PNG_SHA = "58db31df54e6d3ecbc0076672a60f7f9355f503d3aeac813f6479c78aaa134d8"


def shot(sid, order, dur, char, ward, versions,
         approved_v):
    vers = []
    for v, state in versions:
        ver = {"v": v, "state": state,
               "frame": "%s-f%d" % (sid, v),
               "first": "%s-f%d-a" % (sid, v),
               "last": "%s-f%d-z" % (sid, v)}
        ver["hash"] = shotstack.shotstack_version_hash(
            sid, ver)
        vers.append(ver)
    return {"id": sid, "order": order,
            "intent": "intent " + sid, "duration": dur,
            "refs": {"character": char, "wardrobe": ward,
                     "world": "harbour"},
            "versions": vers, "approved_v": approved_v,
            "approval": {
                "by": "director", "at": "2026-12-12T18:00",
                "first": "%s-f%d-a" % (sid, approved_v),
                "last": "%s-f%d-z" % (sid, approved_v)},
            "feedback": [{"x": 0.5, "y": 0.4,
                          "note": "hold the look"}]}


def shots():
    return [
        shot("s1", 1, 3.0, "girl", "red-coat",
             [(1, "rejected"), (2, "approved")], 2),
        shot("s2", 2, 2.5, "boy", "grey-coat",
             [(1, "approved")], 1),
        shot("s3", 3, 4.0, "girl", "red-coat",
             [(1, "draft"), (2, "rejected"),
              (3, "approved")], 3)]


def session(shot_rows=None, **over):
    rows = shot_rows or shots()
    cut = [s["id"] for s in rows]
    data = {
        "cut": cut, "total_duration": 9.5,
        "cutlist": shotstack.shotstack_cutlist_text(
            rows, cut),
        "references": {
            "characters": ["girl", "boy"],
            "wardrobes": ["red-coat", "grey-coat"],
            "worlds": ["harbour"]},
        "studio": {"local_first": True,
                   "credentials_local": True,
                   "paid": False, "licence": "MIT"}}
    data.update(over)
    return data


def bundle(**over):
    rows = over.pop("shots", None) or shots()
    data = {"board": {"name": "shotstack-demo"},
            "licence": "contract-only",
            "title": "shotstack-demo", "shots": rows,
            "session": over.pop("session", None)
            or session(rows),
            "status": "completed", "accepted": []}
    data.update(over)
    data["rendered"] = shotstack.shotstack_compile(
        data["title"], data["shots"], data["session"])
    return data


def compile_args():
    return ("shotstack-demo", shots(), session())


def report_of(data):
    return shotstack.shotstack_report(
        shotstack.shotstack_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def single_version_bundle():
    rows = [
        shot("s1", 1, 3.0, "girl", "red-coat",
             [(1, "approved")], 1),
        shot("s2", 2, 2.5, "boy", "grey-coat",
             [(1, "approved")], 1),
        shot("s3", 3, 4.0, "girl", "red-coat",
             [(1, "approved")], 1)]
    return bundle(shots=rows, session=session(rows))


class ShotstackCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = shotstack.shotstack_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["shots"], 3)
        self.assertEqual(out["stats"]["versions"], 6)
        self.assertEqual(out["stats"]["approved"],
                         {"s1": 2, "s2": 1, "s3": 3})
        self.assertTrue(out["stats"]["cut_ready"])

    def test_units(self):
        self.assertEqual(shotstack.shotstack_approved(shots()),
                         {"s1": 2, "s2": 1, "s3": 3})
        rows = shotstack.shotstack_cut_rows(
            shots(), ["s1", "s2", "s3"])
        self.assertEqual([r["start"] for r in rows],
                         [0.0, 3.0, 5.5])
        self.assertEqual(rows[0]["first"], "s1-f2-a")
        self.assertIn(
            "s3 v3 s3-f3-a->s3-f3-z",
            shotstack.shotstack_cutlist_text(
                shots(), ["s1", "s2", "s3"]))

    def test_exports_proof(self):
        cases = (
            (shotstack.shotstack_svg_text, SVG_SHA),
            (shotstack.shotstack_manifest_text, MANIFEST_SHA),
            (shotstack.shotstack_export_json_text,
             EXPORT_JSON_SHA),
            (shotstack.shotstack_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = shotstack.shotstack_png_bytes(*compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            shotstack.shotstack_compile("", shots())
        with self.assertRaises(ValueError):
            shotstack.shotstack_compile("x", [])
        with self.assertRaises(ValueError):
            shotstack.shotstack_compile(
                "x", shots(), width=100, height=100)

    def test_deepcopy_isolation(self):
        rows = shots()
        snapshot = copy.deepcopy(rows)
        shotstack.shotstack_compile(
            "shotstack-demo", rows, session())
        self.assertEqual(rows, snapshot)


class ShotstackGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["shotstack_ready"])

        bad = report_of(bundle(
            licence="MIT",
            session=session(cut=["s3", "s2", "s1"])))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(single_version_bundle())
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("shotstack-single-version",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_versions_and_approval_block(self):
        rows = shots()
        rows[0]["versions"][1]["frame"] = "tampered"
        rep = report_of(bundle(shots=rows))
        self.assertIn("shotstack-versions", rep["by_code"])
        rows = shots()
        extra = {"v": 3, "state": "draft", "frame": "s1-f3",
                 "first": "s1-f3-a", "last": "s1-f3-z"}
        extra["hash"] = shotstack.shotstack_version_hash(
            "s1", extra)
        rows[0]["versions"].append(extra)
        rep = report_of(bundle(shots=rows))
        self.assertIn("shotstack-approval", rep["by_code"])
        rep = report_of(bundle(licence="MIT"))
        self.assertIn("shotstack-licence", rep["by_code"])

    def test_endpoints_refs_feedback_block(self):
        rows = shots()
        rows[1]["approval"]["last"] = "s2-f1-a"
        rep = report_of(bundle(shots=rows))
        self.assertIn("shotstack-endpoints", rep["by_code"])
        rows = shots()
        rows[2]["refs"]["wardrobe"] = "grey-coat"
        rep = report_of(bundle(shots=rows))
        self.assertIn("shotstack-refs", rep["by_code"])
        rows = shots()
        rows[0]["feedback"] = [{"x": 1.4, "y": 0.5,
                                "note": "off frame"}]
        rep = report_of(bundle(shots=rows))
        self.assertIn("shotstack-feedback", rep["by_code"])

    def test_sequence_and_local_block(self):
        rows = shots()
        rep = report_of(bundle(
            session=session(rows, cut=["s2", "s1", "s3"])))
        self.assertIn("shotstack-sequence", rep["by_code"])
        rep = report_of(bundle(session=session(studio={
            "local_first": False,
            "credentials_local": False,
            "paid": True, "licence": "MIT"})))
        self.assertIn("shotstack-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("shotstack-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["shotstack_verified"])

    def test_accepted_waiver(self):
        data = single_version_bundle()
        data["accepted"] = [{
            "code": "shotstack-single-version",
            "reason": "single versions accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "shotstack-single-version"}]
        rep = report_of(data)
        self.assertIn("shotstack-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = shotstack.shotstack_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "declared", "versions", "approval",
            "endpoints", "refs", "sequence", "feedback",
            "local", "rendered", "ship"])

    def test_text_and_check(self):
        plan = shotstack.shotstack_plan(bundle())
        check = shotstack.shotstack_check(plan)
        self.assertTrue(check["ok"])
        text = shotstack.shotstack_text(plan)
        self.assertIn("shotstack_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            shotstack.shotstack_check({})
        self.assertEqual(str(ctx.exception),
                         "not a shotstack_plan dict")

    def test_handler_measure_and_declared(self):
        handler = shotstack.HANDLERS["film.shotstack"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["shotstack_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = shotstack.HANDLERS["film.shotstack"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ShotstackRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (359 بعد الشرائح).
        self.assertIn("film.shotstack", shotstack.HANDLERS)
        self.assertIn("film.shotstack", shotstack.INFO)

    def test_factory_binding(self):
        self.assertEqual(shotstack.shotstack_check.__name__,
                         "shotstack_check")
        self.assertEqual(shotstack.shotstack_check.__module__,
                         "white_rose.shotstack")
        self.assertIn("shotstack_plan",
                      shotstack.shotstack_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/shotstack_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 359)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["shotstack_success"]),
                         GOOD_SHA)
        self.assertEqual(
            report_sha(demo["shotstack_warnings"]), WARN_SHA)
        self.assertEqual(report_sha(demo["shotstack_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
