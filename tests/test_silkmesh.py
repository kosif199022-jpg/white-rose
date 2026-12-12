"""اختبارات بوابة film.silkmesh (صورة طبقات حية).

مقطع إثبات القلم الحي نفسه (silkmesh-demo: تسع
طبقات و552 رأسًا و848 مثلثًا و18 دبوسًا و360
إطارًا)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والجيدة والسيئة (رخصة MIT وعدد إطارات
359) وSVG والبيان وتصدير JSON/CSV ولوحة PNG
كلها مطابقة لتشغيل وحدة القلم وملف لوحته
المنشور. التحذيرية خاصة بالوردة (وقت تشغيل أثقل
من 64 كيلوبايت؛ القلم لا تحذير عنده) وموثّقة.
عدّاد HANDLERS لا يوضع هنا — الوالد يحدّث
العدّادات مركزيًا بعد الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import silkmesh

GOOD_SHA = "62dc4b1cfda6ff39bbe4c0956fe161cb8d5b519369adabade303c6b2b8d8121d"
BAD_SHA = "ac75fb85ae93bb9f1b483599bb74e82d66cbe20fc575042564b93d8152945573"
WARN_SHA = "326706d7394ca5e7e2bec0fe31afca02a2041706980b69ee0d63f54c760ff45d"
COMPILE_SHA = "9b4c0288475103d1f5896ad0daf612aad6acf9e2546abb86ee513a4904d65fab"
SVG_SHA = "dc2ce46c"
MANIFEST_SHA = "d441c6f2"
EXPORT_JSON_SHA = "f84acacc"
EXPORT_CSV_SHA = "3568b71d"
PNG_SHA = "8fd58b4a58099e6f4b1482b4ba69f1d18e1b3f77fa5542d008fb6f929b547957"


def layers():
    spec = [("back-hair", "strand", 9, 13),
            ("body", "linear", 7, 9),
            ("clothes", "linear", 7, 9),
            ("face", "linear", 8, 10),
            ("eyes", "rigid", 6, 4),
            ("brows", "rigid", 6, 3),
            ("mouth", "linear", 6, 4),
            ("front-hair", "strand", 9, 11),
            ("scarf", "strand", 8, 8)]
    roles = ["back-hair", "body", "clothes", "face",
             "eyes", "brows", "mouth", "front-hair",
             "accessory"]
    return [{"name": name, "role": role, "z": i + 1,
             "transparent": True,
             "mesh": {"cols": c, "rows": r, "mode": mode,
                      "pins": [{"x": 0.5, "y": 0.2,
                                "weight": 0.9},
                               {"x": 0.5, "y": 0.9,
                                "weight": 0.3}]}}
            for i, ((name, mode, c, r), role)
            in enumerate(zip(spec, roles))]


def session(layer_rows=None, **over):
    rows = layer_rows or layers()
    data = {
        "motion": {
            "blink": {"period_s": 3.6, "close_s": 0.18},
            "breath": {"period_s": 4.0, "amp": 0.012,
                       "isolated": True},
            "flow": {"amp": 0.03, "wavelength": 0.8}},
        "export": {"fps": 60, "duration_s": 6.0,
                   "frames": 360, "format": "mp4",
                   "wysiwyg": True},
        "qa": [{"round": i,
                "checks": ["layers", "mesh", "export"],
                "passed": True} for i in (1, 2, 3)],
        "runtime": {"local": True, "paid": False,
                    "dependencies": 0, "size_kb": 25,
                    "licence": "MIT"},
        "model_sha256": silkmesh.silkmesh_model_hash(
            "silkmesh-demo", rows)}
    data.update(over)
    return data


def bundle(**over):
    rows = over.pop("layers", None) or layers()
    data = {"board": {"name": "silkmesh-demo"},
            "licence": "contract-only",
            "title": "silkmesh-demo", "layers": rows,
            "session": over.pop("session", None)
            or session(rows),
            "status": "completed", "accepted": []}
    data.update(over)
    data["rendered"] = silkmesh.silkmesh_compile(
        data["title"], data["layers"], data["session"])
    return data


def compile_args():
    return ("silkmesh-demo", layers(), session())


def report_of(data):
    return silkmesh.silkmesh_report(
        silkmesh.silkmesh_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SilkmeshCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = silkmesh.silkmesh_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["layers"], 9)
        self.assertEqual(out["stats"]["vertices"], 552)
        self.assertEqual(out["stats"]["triangles"], 848)
        self.assertEqual(out["stats"]["pins"], 18)
        self.assertEqual(out["stats"]["frames"], 360)
        self.assertTrue(out["stats"]["silk_ready"])

    def test_units(self):
        self.assertEqual(
            silkmesh.silkmesh_mesh_counts(9, 13),
            (117, 192))
        rows = silkmesh.silkmesh_layer_rows(layers())
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows[0]["triangles"], 192)
        motion = silkmesh.silkmesh_motion_rows(session())
        self.assertEqual(motion[0]["cycles"], 1)
        self.assertEqual(motion[1]["cycles"], 1)
        self.assertEqual(silkmesh.SILKMESH_MODES,
                         ("strand", "linear", "rigid"))

    def test_exports_proof(self):
        pairs = (
            (silkmesh.silkmesh_svg_text, SVG_SHA),
            (silkmesh.silkmesh_manifest_text,
             MANIFEST_SHA),
            (silkmesh.silkmesh_export_json_text,
             EXPORT_JSON_SHA),
            (silkmesh.silkmesh_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in pairs:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = silkmesh.silkmesh_png_bytes(*compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            silkmesh.silkmesh_compile("", layers())
        with self.assertRaises(ValueError):
            silkmesh.silkmesh_compile("x", [])
        with self.assertRaises(ValueError):
            silkmesh.silkmesh_compile(
                "x", layers(), width=100, height=100)

    def test_deepcopy_isolation(self):
        rows = layers()
        snapshot = copy.deepcopy(rows)
        silkmesh.silkmesh_compile(
            "silkmesh-demo", rows, session())
        self.assertEqual(rows, snapshot)


class SilkmeshGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["silkmesh_ready"])

        bad_session = session()
        bad_session["export"]["frames"] = 359
        bad = report_of(bundle(licence="MIT",
                               session=bad_session))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn_session = session()
        warn_session["runtime"]["size_kb"] = 100
        warn = report_of(bundle(session=warn_session))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("silkmesh-heavy-runtime",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_layers_mesh_pins_block(self):
        rows = layers()
        rows[3]["transparent"] = False
        rep = report_of(bundle(layers=rows,
                               session=session(rows)))
        self.assertIn("silkmesh-layers", rep["by_code"])
        rows = layers()
        rows[0]["mesh"]["cols"] = 1
        rep = report_of(bundle(layers=rows,
                               session=session(rows)))
        self.assertIn("silkmesh-mesh", rep["by_code"])
        rows = layers()
        rows[0]["mesh"]["pins"][0]["weight"] = 1.5
        rep = report_of(bundle(layers=rows,
                               session=session(rows)))
        self.assertIn("silkmesh-pins", rep["by_code"])
        rep = report_of(bundle(licence="MIT"))
        self.assertIn("silkmesh-licence", rep["by_code"])

    def test_motion_flow_export_block(self):
        data = session()
        data["motion"]["blink"]["close_s"] = 2.0
        rep = report_of(bundle(session=data))
        self.assertIn("silkmesh-motion", rep["by_code"])
        data = session()
        data["motion"]["flow"] = {"amp": 0.2,
                                  "wavelength": 0.5}
        rep = report_of(bundle(session=data))
        self.assertIn("silkmesh-flow", rep["by_code"])
        data = session()
        data["export"]["frames"] = 359
        rep = report_of(bundle(session=data))
        self.assertIn("silkmesh-export", rep["by_code"])

    def test_qa_and_local_block(self):
        data = session()
        data["qa"][1]["passed"] = False
        rep = report_of(bundle(session=data))
        self.assertIn("silkmesh-qa", rep["by_code"])
        data = session()
        data["runtime"]["dependencies"] = 3
        rep = report_of(bundle(session=data))
        self.assertIn("silkmesh-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("silkmesh-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["silkmesh_verified"])

    def test_accepted_waiver(self):
        data = session()
        data["runtime"]["size_kb"] = 100
        data = bundle(session=data)
        data["accepted"] = [{
            "code": "silkmesh-heavy-runtime",
            "reason": "heavier runtime accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "silkmesh-heavy-runtime"}]
        rep = report_of(data)
        self.assertIn("silkmesh-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = silkmesh.silkmesh_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "declared", "layers", "mesh", "pins",
            "motion", "flow", "export", "qa", "local",
            "ship"])

    def test_text_and_check(self):
        plan = silkmesh.silkmesh_plan(bundle())
        check = silkmesh.silkmesh_check(plan)
        self.assertTrue(check["ok"])
        text = silkmesh.silkmesh_text(plan)
        self.assertIn("silkmesh_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            silkmesh.silkmesh_check({})
        self.assertEqual(str(ctx.exception),
                         "not a silkmesh_plan dict")

    def test_handler_measure_and_declared(self):
        handler = silkmesh.HANDLERS["film.silkmesh"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["silkmesh_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = silkmesh.HANDLERS["film.silkmesh"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SilkmeshRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (362 بعد الشرائح).
        self.assertIn("film.silkmesh", silkmesh.HANDLERS)
        self.assertIn("film.silkmesh", silkmesh.INFO)

    def test_factory_binding(self):
        self.assertEqual(silkmesh.silkmesh_check.__name__,
                         "silkmesh_check")
        self.assertEqual(silkmesh.silkmesh_check.__module__,
                         "white_rose.silkmesh")
        self.assertIn("silkmesh_plan",
                      silkmesh.silkmesh_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/silkmesh_demo.json",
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
            report_sha(demo["silkmesh_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["silkmesh_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["silkmesh_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
