"""اختبارات بوابة film.layerrig (تجهيز طبقات 2.5D).

مقطع إثبات القلم الحي نفسه (layerrig-demo: سبع
طبقات، 392 رأسًا و578 مثلثًا، ثلاث تعبيرات و21
فيزيمة)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والجيدة والسيئة (رخصة MIT ومجاميع شبكة
مزيفة) وSVG والبيان وتصدير JSON/CSV ولوحة PNG
كلها مطابقة لتشغيل وحدة القلم وملف لوحته
المنشور. التحذيرية خاصة بالوردة (بلا تعليقات
مراجعة مثبّتة؛ القلم لا تحذير عنده) وموثّقة.
عدّاد HANDLERS لا يوضع هنا — الوالد يحدّث
العدّادات مركزيًا بعد الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import layerrig

GOOD_SHA = "d2f3891a22bcb66cfe930817eed39351a2c6796e9f3b18f7b0f98081da1f4e1d"
BAD_SHA = "91672abcc21fe442314e0725f5ec8c66da41a077ed7c780abae9358424657a31"
WARN_SHA = "36e831a39d23e4bccce7334c1605fd1e7cda6033bc0b11698c6cada4a54d0556"
COMPILE_SHA = "87dd7d9c51cbac2cbb4084164b19bdf03ccf2d0acdd77b53f69063066a392ac3"
SVG_SHA = "61440883"
MANIFEST_SHA = "383bc795"
EXPORT_JSON_SHA = "ac22ae6e"
EXPORT_CSV_SHA = "e4ed5ba7"
PNG_SHA = "e821282a24e5eac4e915b9e5e5e89df157fc0e7e1e035e6d30db3ee33759784c"


def layer(lid, kind, z, bbox, verts, tris, physics=None):
    lay = {"id": lid, "kind": kind, "z": z, "bbox": bbox,
           "mesh": {"vertices": verts, "triangles": tris,
                    "bindings": [
                        {"bone": "head", "weight": 0.7},
                        {"bone": "neck", "weight": 0.3}]},
           "physics": physics}
    lay["hash"] = layerrig.layerrig_layer_hash(lay)
    return lay


def layers():
    hair = {"stiffness": 0.4, "damping": 0.2,
            "gravity": 9.8}
    return [
        layer("body", "body", 0, [0.2, 0.4, 0.6, 0.6],
              120, 200),
        layer("face", "face", 1, [0.3, 0.1, 0.4, 0.35],
              80, 120),
        layer("eye-open", "eye", 2, [0.35, 0.2, 0.3, 0.06],
              24, 30),
        layer("eye-half", "eye", 3, [0.35, 0.2, 0.3, 0.04],
              24, 30),
        layer("eye-closed", "eye", 4,
              [0.35, 0.22, 0.3, 0.02], 16, 18),
        layer("mouth", "mouth", 5, [0.42, 0.36, 0.16, 0.05],
              32, 40),
        layer("hair", "hair", 6, [0.25, 0.02, 0.5, 0.4],
              96, 140, physics=hair)]


def session(layer_rows=None, **over):
    rows = layer_rows or layers()
    data = {
        "mesh_totals": {
            "vertices": sum(
                l["mesh"]["vertices"] for l in rows),
            "triangles": sum(
                l["mesh"]["triangles"] for l in rows)},
        "expressions": {
            "smile": {"mouth": 0.8, "brow": 0.2},
            "sad": {"mouth": -0.6, "brow": -0.4},
            "surprise": {"mouth": 0.5, "eye": 1.0}},
        "blink": {"open": "eye-open", "half": "eye-half",
                  "closed": "eye-closed"},
        "gaze": {"x": [-0.8, 0.8], "y": [-0.5, 0.5]},
        "visemes": {v: "shape-" + v
                    for v in layerrig.LAYERRIG_VISEMES},
        "lip_sync": {"source": "mic",
                     "transcript_required": False},
        "comments": [{"layer": "hair", "x": 0.5, "y": 0.1,
                      "note": "braid sway"}],
        "model": {"file": "girl.rig.json",
                  "sha256": layerrig.layerrig_model_hash(
                      "layerrig-demo", rows)},
        "studio": {"local_first": True,
                   "camera_local": True, "mic_local": True,
                   "paid": False, "licence": "MIT"}}
    data.update(over)
    return data


def bundle(**over):
    rows = over.pop("layers", None) or layers()
    data = {"board": {"name": "layerrig-demo"},
            "licence": "contract-only",
            "title": "layerrig-demo", "layers": rows,
            "session": over.pop("session", None)
            or session(rows),
            "status": "completed", "accepted": []}
    data.update(over)
    data["rendered"] = layerrig.layerrig_compile(
        data["title"], data["layers"], data["session"])
    return data


def compile_args():
    return ("layerrig-demo", layers(), session())


def report_of(data):
    return layerrig.layerrig_report(
        layerrig.layerrig_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class LayerrigCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = layerrig.layerrig_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["layers"], 7)
        self.assertEqual(out["stats"]["vertices"], 392)
        self.assertEqual(out["stats"]["triangles"], 578)
        self.assertEqual(out["stats"]["visemes"], 21)
        self.assertTrue(out["stats"]["rig_ready"])

    def test_units(self):
        rows = layerrig.layerrig_mesh_rows(layers())
        self.assertEqual(rows[0]["weight_sum"], 1.0)
        self.assertEqual(
            sum(r["vertices"] for r in rows), 392)
        vrows = layerrig.layerrig_viseme_rows(session())
        self.assertEqual(len(vrows), 21)
        self.assertEqual(vrows[0], {"viseme": "sil",
                                    "shape": "shape-sil"})

    def test_exports_proof(self):
        cases = (
            (layerrig.layerrig_svg_text, SVG_SHA),
            (layerrig.layerrig_manifest_text, MANIFEST_SHA),
            (layerrig.layerrig_export_json_text,
             EXPORT_JSON_SHA),
            (layerrig.layerrig_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = layerrig.layerrig_png_bytes(*compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            layerrig.layerrig_compile("", layers())
        with self.assertRaises(ValueError):
            layerrig.layerrig_compile("x", [])
        with self.assertRaises(ValueError):
            layerrig.layerrig_compile(
                "x", layers(), width=100, height=100)

    def test_deepcopy_isolation(self):
        rows = layers()
        snapshot = copy.deepcopy(rows)
        layerrig.layerrig_compile(
            "layerrig-demo", rows, session())
        self.assertEqual(rows, snapshot)


class LayerrigGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["layerrig_ready"])

        bad = report_of(bundle(
            licence="MIT",
            session=session(mesh_totals={
                "vertices": 1, "triangles": 1})))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(session=session(comments=[])))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("layerrig-no-comments", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_layers_and_mesh_block(self):
        rows = layers()
        rows[6]["bbox"] = [0.25, 0.02, 0.5, 0.45]
        rep = report_of(bundle(layers=rows))
        self.assertIn("layerrig-layers", rep["by_code"])
        rows = layers()
        rows[0]["mesh"]["bindings"][0]["weight"] = 0.9
        rep = report_of(bundle(layers=rows))
        self.assertIn("layerrig-mesh", rep["by_code"])
        rep = report_of(bundle(licence="MIT"))
        self.assertIn("layerrig-licence", rep["by_code"])

    def test_physics_face_visemes_block(self):
        rows = layers()
        rows[6]["physics"] = None
        rep = report_of(bundle(layers=rows))
        self.assertIn("layerrig-physics", rep["by_code"])
        rep = report_of(bundle(session=session(blink={
            "open": "eye-open", "half": "eye-open",
            "closed": "eye-closed"})))
        self.assertIn("layerrig-face", rep["by_code"])
        vis = {v: "shape-" + v
               for v in layerrig.LAYERRIG_VISEMES}
        del vis["UU"]
        rep = report_of(bundle(session=session(visemes=vis)))
        self.assertIn("layerrig-visemes", rep["by_code"])

    def test_comments_and_local_block(self):
        rep = report_of(bundle(session=session(comments=[
            {"layer": "ghost", "x": 0.5, "y": 0.5,
             "note": "nowhere"}])))
        self.assertIn("layerrig-comments", rep["by_code"])
        rep = report_of(bundle(session=session(studio={
            "local_first": False, "camera_local": False,
            "mic_local": False, "paid": True,
            "licence": "MIT"})))
        self.assertIn("layerrig-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("layerrig-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["layerrig_verified"])

    def test_accepted_waiver(self):
        data = bundle(session=session(comments=[]))
        data["accepted"] = [{
            "code": "layerrig-no-comments",
            "reason": "unreviewed rig accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "layerrig-no-comments"}]
        rep = report_of(data)
        self.assertIn("layerrig-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = layerrig.layerrig_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "declared", "layers", "mesh", "physics",
            "face", "visemes", "comments", "local",
            "rendered", "ship"])

    def test_text_and_check(self):
        plan = layerrig.layerrig_plan(bundle())
        check = layerrig.layerrig_check(plan)
        self.assertTrue(check["ok"])
        text = layerrig.layerrig_text(plan)
        self.assertIn("layerrig_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            layerrig.layerrig_check({})
        self.assertEqual(str(ctx.exception),
                         "not a layerrig_plan dict")

    def test_handler_measure_and_declared(self):
        handler = layerrig.HANDLERS["film.layerrig"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["layerrig_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = layerrig.HANDLERS["film.layerrig"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class LayerrigRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (359 بعد الشرائح).
        self.assertIn("film.layerrig", layerrig.HANDLERS)
        self.assertIn("film.layerrig", layerrig.INFO)

    def test_factory_binding(self):
        self.assertEqual(layerrig.layerrig_check.__name__,
                         "layerrig_check")
        self.assertEqual(layerrig.layerrig_check.__module__,
                         "white_rose.layerrig")
        self.assertIn("layerrig_plan",
                      layerrig.layerrig_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/layerrig_demo.json",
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
        self.assertEqual(report_sha(demo["layerrig_success"]),
                         GOOD_SHA)
        self.assertEqual(
            report_sha(demo["layerrig_warnings"]), WARN_SHA)
        self.assertEqual(report_sha(demo["layerrig_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
