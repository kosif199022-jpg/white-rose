"""اختبارات بوابة film.layerforge (تقسيم رسمة
واحدة إلى طبقات، run 128).

طبقات ومعاملات ووضعيات وتعليقات إثبات القلم الحي
نفسها (عرض فجر: سبع طبقات على لوحة 1000×1000،
8 ثوانٍ)؛ قاموس التجميع وهاشه والتقارير الجيدة
والسيئة والتحذيرية وat(2.0) وSVG والفصول والبيان
معاد إنتاجها حرفيًا: التجميع 864c19ae… والجيدة
2d59c72e… والسيئة 4eb0d2ea… (رخصة MIT وجسم
خارج اللوحة، خطآن بلا تحذير) والتحذيرية
7a09dc41… (طبقات بلا عناوين). PNG الخام
77995226… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, layerforge

PEN_GOOD_SHA = ("2d59c72efa627b08ed4cb29b0229eef808"
                "b2fe8e6f8aae8c62b9638c40adc096")
PEN_BAD_SHA = ("4eb0d2ea16e9c0571d7ccc0e72e8a68218"
               "aa5ff400e43d78a5e547370206f5c7")
PEN_WARN_SHA = ("7a09dc41036d395fe40e15339e578f7efd"
                "64c070b96d2c1b68fd4a27d1e1a435")
PEN_COMPILE_SHA = ("864c19aee15cba912264d8093cdf34cb"
                   "7dde852d3e32dc66f1d43090aa323eaf")
PEN_AT_SHA = ("4aba74b8e8be5061c895d65641814927ac6"
              "39a8b0ed699111c789d58e1de3b60")
PEN_SVG_SHA = ("8590646d8dfe4028262ba8a1bd556f439d"
               "c4d5a4b93080f95849a0f2143cc15f")
PEN_CHAPTERS_SHA = ("f75e1d47af3eb6a3106954714ab186"
                    "40a035308a306d99c96955df9c7b9e5b0b")
PEN_MANIFEST_SHA = ("9b33d49256f62425e9bb8ad73989c08"
                    "89ca393980a5c58862a444b5c5211bd35")
PNG_SHA = ("77995226d81cf8e1ff983b3e74d86b8ecf48d9"
           "07b082526f45d744210edaef24")
CANVAS = {"width": 1000, "height": 1000}


def layers():
    return [
        {"id": "hair-back", "label": "back hair",
         "role": "hair_back", "z": 0,
         "bbox": [200, 80, 600, 700],
         "pivot": [500, 150], "parent": None,
         "confidence": 0.95, "occluded": True,
         "inpaint": True,
         "bindings": {"angle_x": [-30, 0, -2]}},
        {"id": "body", "label": "body", "role": "body",
         "z": 1, "bbox": [300, 650, 400, 350],
         "pivot": [500, 700], "parent": None,
         "confidence": 0.97,
         "bindings": {"breath": [0, -6, 0]}},
        {"id": "face", "label": "face", "role": "face",
         "z": 2, "bbox": [300, 150, 400, 450],
         "pivot": [500, 600], "parent": "body",
         "confidence": 0.98,
         "bindings": {"angle_x": [40, 0, 3],
                      "angle_y": [0, 25, 0]}},
        {"id": "eye-left", "label": "left eye",
         "role": "eye_left", "z": 5,
         "bbox": [360, 320, 80, 40],
         "pivot": [400, 340], "parent": "face",
         "confidence": 0.96,
         "bindings": {"eye_open": [0, 4, 0],
                      "gaze_x": [12, 0, 0]}},
        {"id": "eye-right", "label": "right eye",
         "role": "eye_right", "z": 6,
         "bbox": [560, 320, 80, 40],
         "pivot": [600, 340], "parent": "face",
         "confidence": 0.96,
         "bindings": {"eye_open": [0, 4, 0],
                      "gaze_x": [12, 0, 0]}},
        {"id": "mouth", "label": "mouth", "role": "mouth",
         "z": 7, "bbox": [450, 480, 100, 40],
         "pivot": [500, 500], "parent": "face",
         "confidence": 0.94,
         "bindings": {"mouth_open": [0, 10, 0]}},
        {"id": "hair-front", "label": "front hair",
         "role": "hair_front", "z": 8,
         "bbox": [280, 90, 440, 220],
         "pivot": [500, 140], "parent": "face",
         "confidence": 0.93,
         "bindings": {"hair_sway": [20, 0, 2],
                      "angle_x": [45, 0, 3]}}]


def parameters():
    return [
        {"id": "angle_x", "label": "head angle x",
         "min": -30, "max": 30, "default": 0},
        {"id": "angle_y", "label": "head angle y",
         "min": -20, "max": 20, "default": 0},
        {"id": "eye_open", "label": "eye open",
         "min": 0, "max": 1, "default": 1},
        {"id": "mouth_open", "label": "mouth open",
         "min": 0, "max": 1, "default": 0},
        {"id": "hair_sway", "label": "hair sway",
         "min": -1, "max": 1, "default": 0},
        {"id": "breath", "label": "breath",
         "min": 0, "max": 1, "default": 0},
        {"id": "gaze_x", "label": "gaze x",
         "min": -1, "max": 1, "default": 0}]


def poses():
    return [
        {"id": "neutral", "label": "neutral", "at_s": 0,
         "values": {}},
        {"id": "speak", "label": "speaking turn",
         "at_s": 4,
         "values": {"mouth_open": 1, "angle_x": 30,
                    "hair_sway": 1}},
        {"id": "rest", "label": "rest", "at_s": 8,
         "values": {}}]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "one drawing learns to speak"},
            {"start_s": 4, "end_s": 8,
             "text": "layers move with every word"}]


def kwargs():
    return {"captions": captions(),
            "parameters": parameters(), "poses": poses()}


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo", "layers": layers(),
            "canvas": dict(CANVAS), "duration_s": 8.0,
            "captions": captions(),
            "parameters": parameters(), "poses": poses(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = layerforge.layerforge_compile(
            data["title"], data["layers"], data["canvas"],
            data["duration_s"],
            captions=data["captions"],
            parameters=data["parameters"],
            poses=data["poses"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True).encode()).hexdigest()


def codes(report):
    return [f["code"] for f in report["findings"]]


class LayerforgeCompileTests(unittest.TestCase):
    def compile(self, **over):
        args = {"title": "dawn-demo", "layers": layers(),
                "canvas": dict(CANVAS), "duration_s": 8.0}
        args.update(kwargs())
        args.update(over)
        title = args.pop("title")
        layer_rows = args.pop("layers")
        canvas = args.pop("canvas")
        duration = args.pop("duration_s")
        return layerforge.layerforge_compile(
            title, layer_rows, canvas, duration, **args)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["layers"], st["parameters"], st["poses"]),
            (7, 7, 3))
        self.assertEqual(st["canvas_coverage"], 0.508)
        self.assertEqual(st["union_area"], 508000.0)
        self.assertEqual(st["symmetry_error_px"], 0.0)
        self.assertEqual(st["eye_area_ratio"], 1.0)
        self.assertEqual(st["mouth_offset_px"], 0.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["missing_roles"], [])
        self.assertEqual(st["inpaint_layers"],
                         ["hair-back"])

    def test_speak_transforms_parent_chain(self):
        req = self.compile()
        speak = {t["id"]: t
                 for t in req["poses"][1]["transforms"]}
        self.assertEqual(
            (speak["mouth"]["dx"], speak["mouth"]["dy"]),
            (20.0, 10.0))
        self.assertEqual(speak["hair-front"]["dx"], 52.5)
        self.assertEqual(speak["hair-front"]["rot_deg"],
                         4.0)
        self.assertEqual(speak["hair-back"]["dx"], -15.0)
        self.assertEqual(
            [r["id"] for r in req["layers"]],
            ["hair-back", "body", "face", "eye-left",
             "eye-right", "mouth", "hair-front"])

    def test_at_blend_pen_sha(self):
        at = layerforge.layerforge_at(
            "dawn-demo", layers(), dict(CANVAS), 8.0, 2.0,
            **kwargs())
        self.assertEqual(report_sha(at), PEN_AT_SHA)
        self.assertEqual(at["blend"], "neutral->speak")
        self.assertEqual(at["values"]["mouth_open"], 0.5)
        mouth = [t for t in at["transforms"]
                 if t["id"] == "mouth"][0]
        self.assertEqual((mouth["dx"], mouth["dy"]),
                         (10.0, 5.0))

    def test_at_out_of_range(self):
        at = layerforge.layerforge_at(
            "dawn-demo", layers(), dict(CANVAS), 8.0, 8.0,
            **kwargs())
        self.assertEqual(at["blend"], "rest")
        bare = layerforge.layerforge_at(
            "t", layers(), dict(CANVAS), 8.0, 1.0,
            parameters=parameters())
        self.assertEqual(bare["blend"], "default")
        self.assertEqual(bare["values"]["eye_open"], 1.0)
        for bad_t in (-0.1, 8.1, 99.0):
            with self.assertRaises(ValueError):
                layerforge.layerforge_at(
                    "dawn-demo", layers(), dict(CANVAS),
                    8.0, bad_t, **kwargs())

    def test_clamp_and_unknown_parameters(self):
        pose_rows = poses()
        pose_rows[1] = dict(
            pose_rows[1],
            values={"mouth_open": 2.5, "jaw": 1})
        layer_rows = layers()
        layer_rows[5] = dict(
            layer_rows[5], bindings={"jaw": [0, 9, 0]})
        req = self.compile(layers=layer_rows,
                           poses=pose_rows)
        self.assertEqual(req["stats"]["clamped"],
                         ["speak:mouth_open"])
        self.assertEqual(
            req["poses"][1]["values"]["mouth_open"], 1.0)
        self.assertEqual(req["stats"]["unknown_parameters"],
                         ["jaw"])

    def test_roles_duplicates_and_pivot_stats(self):
        layer_rows = [r for r in layers()
                      if r["role"] != "mouth"]
        layer_rows[0] = dict(layer_rows[0],
                             role="sparkles", z=1,
                             pivot=[10, 10])
        st = self.compile(layers=layer_rows)["stats"]
        self.assertEqual(st["missing_roles"], ["mouth"])
        self.assertEqual(st["unknown_roles"], ["sparkles"])
        self.assertEqual(st["duplicate_z"], [1])
        self.assertEqual(st["pivot_outside"], ["hair-back"])

    def test_parent_cycle_and_unknown_stats(self):
        layer_rows = layers()
        layer_rows[2] = dict(layer_rows[2], parent="mouth")
        st = self.compile(layers=layer_rows)["stats"]
        self.assertIn("face", st["parent_cycles"])
        layer_rows = layers()
        layer_rows[2] = dict(layer_rows[2], parent="ghost")
        st = self.compile(layers=layer_rows)["stats"]
        self.assertEqual(st["unknown_parents"], ["ghost"])

    def test_asymmetry_and_mouth_offset_stats(self):
        layer_rows = layers()
        layer_rows[3] = dict(layer_rows[3],
                             bbox=[300, 320, 80, 40],
                             pivot=[340, 340])
        layer_rows[5] = dict(layer_rows[5],
                             bbox=[560, 480, 100, 40],
                             pivot=[610, 500])
        st = self.compile(layers=layer_rows)["stats"]
        self.assertEqual(st["symmetry_error_px"], 30.0)
        self.assertEqual(st["mouth_offset_px"], 110.0)

    def test_empty_stats(self):
        req = layerforge.layerforge_compile(
            "t", [], dict(CANVAS), 2.0)
        self.assertTrue(req["stats"]["no_layers"])
        self.assertEqual(req["stats"]["canvas_coverage"],
                         0.0)
        self.assertEqual(
            set(req["stats"]["missing_roles"]),
            set(layerforge.LAYERFORGE_REQUIRED))

    def test_invalid_inputs(self):
        bad_bbox = layers()
        bad_bbox[0] = dict(bad_bbox[0],
                           bbox=[0, 0, 0, 10])
        bad_params = parameters()
        bad_params[0] = dict(bad_params[0], default=99)
        bad_z = layers()
        bad_z[0] = dict(bad_z[0], z=True)
        bad_conf = layers()
        bad_conf[0] = dict(bad_conf[0], confidence=1.5)
        bad_binding = layers()
        bad_binding[0] = dict(
            bad_binding[0], bindings={"angle_x": [1, 2]})
        cases = (
            lambda: self.compile(title=""),
            lambda: self.compile(duration_s=0),
            lambda: self.compile(
                canvas={"width": 0, "height": 100}),
            lambda: self.compile(layers=bad_bbox),
            lambda: self.compile(parameters=bad_params),
            lambda: self.compile(layers=bad_z),
            lambda: self.compile(layers=bad_conf),
            lambda: self.compile(layers=bad_binding),
            lambda: self.compile(
                captions=[{"start_s": 2, "end_s": 1,
                           "text": "x"}]),
            lambda: self.compile(min_confidence=2))
        for case in cases:
            with self.assertRaises(ValueError):
                case()

    def test_svg_chapters_manifest_png(self):
        args = ("dawn-demo", layers(), dict(CANVAS), 8.0)
        svg = layerforge.layerforge_svg_text(
            *args, **kwargs())
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        chapters = layerforge.layerforge_chapters_text(
            *args, **kwargs())
        self.assertEqual(
            hashlib.sha256(chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = layerforge.layerforge_manifest_text(
            *args, **kwargs())
        self.assertEqual(
            hashlib.sha256(manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = layerforge.layerforge_png_bytes(
            *args, **kwargs())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class LayerforgeGateTests(unittest.TestCase):
    def report(self, data):
        return layerforge.layerforge_report(
            layerforge.layerforge_plan(data))

    def test_good_pen_sha(self):
        report = self.report(bundle())
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertTrue(report["layerforge_ready"])

    def test_bad_pen_sha(self):
        bad = layers()
        bad[1] = dict(bad[1], bbox=[900, 650, 400, 350],
                      pivot=[1100, 700])
        report = self.report(
            bundle(licence="MIT", layers=bad))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(codes(report),
                         ["layerforge-licence",
                          "layerforge-outside"])

    def test_warn_pen_sha(self):
        warn = layers()
        for item in warn:
            item["label"] = ""
        report = self.report(bundle(layers=warn))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(codes(report),
                         ["layerforge-unlabelled"])

    def test_board_status_and_failed(self):
        report = self.report(
            bundle(board={}, status="failed"))
        self.assertIn("layerforge-board-undeclared",
                      codes(report))
        self.assertIn("layerforge-output-failed",
                      codes(report))
        report = self.report(bundle(status="shipped"))
        self.assertIn("layerforge-status-unknown",
                      codes(report))

    def test_empty_duplicate_block(self):
        report = self.report(bundle(layers=[]))
        self.assertIn("layerforge-no-layers",
                      codes(report))
        dup = layers() + [dict(layers()[0])]
        report = self.report(bundle(layers=dup))
        self.assertIn("layerforge-duplicate-id",
                      codes(report))

    def test_missing_unknown_role_block(self):
        no_mouth = [r for r in layers()
                    if r["role"] != "mouth"]
        report = self.report(bundle(layers=no_mouth))
        self.assertIn("layerforge-missing-role",
                      codes(report))
        sparkles = layers()
        sparkles[0] = dict(sparkles[0], role="sparkles")
        report = self.report(bundle(layers=sparkles))
        self.assertIn("layerforge-unknown-role",
                      codes(report))

    def test_parent_cycle_unknown_block(self):
        cyclic = layers()
        cyclic[2] = dict(cyclic[2], parent="mouth")
        report = self.report(bundle(layers=cyclic))
        self.assertIn("layerforge-parent-cycle",
                      codes(report))
        ghost = layers()
        ghost[2] = dict(ghost[2], parent="ghost")
        report = self.report(bundle(layers=ghost))
        self.assertIn("layerforge-unknown-parent",
                      codes(report))

    def test_occluded_unknown_param_block(self):
        occluded = layers()
        occluded[0] = dict(occluded[0], inpaint=False)
        report = self.report(bundle(layers=occluded))
        self.assertIn("layerforge-occluded-no-inpaint",
                      codes(report))
        jaw = layers()
        jaw[5] = dict(jaw[5], bindings={"jaw": [0, 9, 0]})
        report = self.report(bundle(layers=jaw))
        self.assertIn("layerforge-unknown-parameter",
                      codes(report))

    def test_caption_coverage_block(self):
        report = self.report(bundle(captions=[]))
        self.assertIn("layerforge-caption-coverage",
                      codes(report))

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = self.report(data)
        self.assertIn("layerforge-rendered-mismatch",
                      codes(report))
        self.assertFalse(report["layerforge_ready"])

    def test_waiver_exact_code_reason(self):
        warn = layers()
        for item in warn:
            item["label"] = ""
        report = self.report(bundle(
            layers=warn,
            accepted=[{"code": "layerforge-unlabelled",
                       "reason": "labels in host"}]))
        self.assertEqual(report["waived"],
                         ["layerforge-unlabelled"])
        self.assertEqual(report["warnings"], 0)
        report = self.report(bundle(
            layers=warn,
            accepted=[{"code": "layerforge-unlabelled"}]))
        self.assertIn("layerforge-accept-no-reason",
                      codes(report))

    def test_check_foreign_coverage(self):
        plan = layerforge.layerforge_plan(bundle())
        check = layerforge.layerforge_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["coverage"]["total"], 7)
        self.assertEqual(
            check["coverage"]["guarantees"],
            ["declared", "layered", "bound", "posed",
             "covered", "captioned", "rendered"])
        with self.assertRaises(ValueError):
            layerforge.layerforge_check({"kind": "other"})

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = layerforge.HANDLERS["film.layerforge"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertEqual(out["capability"],
                         "film.layerforge")
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = layerforge.HANDLERS["film.layerforge"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["layerforge_ready"])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            layerforge.HANDLERS["film.layerforge"](
                {"board": {}})
        with self.assertRaises(ValueError):
            layerforge.HANDLERS["film.layerforge"](
                "not-a-dict")

    def test_demo_file_hash(self):
        with open("examples/layerforge_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 250)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["layerforge_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["layerforge_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["layerforge_failure"]),
            PEN_BAD_SHA)


class LayerforgeRegistryTests(unittest.TestCase):
    def test_registered_when_parent_registers(self):
        # Registration is the parent's step: once
        # film.layerforge is in core, the count is 250.
        self.assertIn("film.layerforge",
                      layerforge.HANDLERS)
        self.assertIn("film.layerforge", layerforge.INFO)
        if "film.layerforge" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 252)
            plan = core.plan(
                "تقسيم رسمة طبقات تجهيز وضعيات "
                "layerforge live2d layers rig pose")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.layerforge", ids)

if __name__ == "__main__":
    unittest.main()
