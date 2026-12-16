"""اختبارات بوابة film.pixstack (مصيّر تكديس
سبرايت).

بيت القلم الحي الاصطناعي نفسه كبيانات (أعلى
10x12 ممتلئ، أمام/جانب 9 صفوف: جدران سفلية 6
وسقف بإزاحات 1 و3 و5 من أعلى لأسفل كما في
demo_pixel_stack، ألوان جدران وسقف، زوايا
0..315 بخطوة 45، مقياس ورقة 6). حقائق القلم
المقاسة (stack_turntable_report.json) معاد
إنتاجها حرفيًا بتنفيذ مستقل stdlib+PIL بلا
numpy وبنفس خوارزمية عيّنة أقرب جار: شرائح 9،
حبر لكل زاوية {0:140, 45:162, 90:126, 135:162,
180:140, 225:162, 270:126, 315:162}، ورقة
784x98، وبصمة ورقة PNG نفسها 528d8d8e... —
مطابقة مقاسة لا مدّعاة. السيئة رخصة MIT ومصيّر
سحابي، والتحذيرية خاصة بالوردة (سقف حبر رخو؛
القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import pixstack

GOOD_SHA = "0b8091275def7c726aa7fee8f2bfeaf3c4e45ad733898357c381c3f1ed8cbe5e"
BAD_SHA = "e467fce6fb27915d2e4375f99b3dce0aebdf2b481adeed69559eaca8c746a621"
WARN_SHA = "75eab7e63091618a6118faf6959c65b69df46f406e7ea63a2f85297be120d76e"
COMPILE_SHA = "f7598baa80192fcc6df4f7dd7b0c12ed8fa64b05858265e46edb47c7342eaa0e"
MANIFEST_SHA = "035c146d"
EXPORT_JSON_SHA = "83bc9788"
EXPORT_CSV_SHA = "077cca28"
SPEC_SHA = "242b4ce9"
# بصمة ورقة القلم المنشورة نفسها.
SHEET_PNG_SHA = "528d8d8ecdf8513fe13c630f1bc3831cf076155d02f011cb0350c0739791934c"
PEN_INK = {"0": 140, "45": 162, "90": 126, "135": 162,
           "180": 140, "225": 162, "270": 126,
           "315": 162}


def bundle(mutate=None):
    data = copy.deepcopy(pixstack.pixstack_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = pixstack.pixstack_measure(data)
        data["outputs"] = pixstack.pixstack_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = pixstack._pixstack_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_ink(data):
    data["constraints"]["max_ink_per_angle"] = 5000


def report_of(data):
    return pixstack.pixstack_report(
        pixstack.pixstack_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class PixstackCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["slices"], 9)
        self.assertEqual(out["angles"], 8)
        self.assertEqual(out["sheet_size"], [784, 98])

    def test_measure_proof_matches_pen(self):
        m = pixstack.pixstack_measure(bundle())
        self.assertEqual(m["slices"], 9)
        self.assertEqual(m["ink_per_angle"], PEN_INK)
        self.assertEqual((m["sheet_w"], m["sheet_h"]),
                         (784, 98))
        self.assertEqual((m["width"], m["depth"],
                          m["height"]), (12, 10, 9))
        self.assertEqual(m["voxels_total"], 824)
        self.assertEqual((m["ink_min"], m["ink_max"],
                          m["ink_spread"]), (126, 162, 36))
        for key in ("hull_ok", "painter_ok",
                    "rotation_ok", "squash_ok",
                    "turntable_ok"):
            self.assertEqual(m[key], 1, key)

    def test_hull_voxel_logic(self):
        slices = pixstack.pixstack_slices(bundle())
        counts = [sum(row.count("#") for row in sl)
                  for sl in slices]
        # أرضي أولًا: جدران كاملة 6، ثم سقف القلم
        # بإزاحات أمام/جانب 5 ف3 ف1 صعودًا؛ شريحة
        # الإزاحة 5 فارغة لأن عمق الجانب 10.
        self.assertEqual(counts,
                         [120] * 6 + [0, 24, 80])
        self.assertEqual(slices[0], ["#" * 12] * 10)
        self.assertEqual(slices[-1][0], "." * 12)
        self.assertEqual(slices[-1][1],
                         "." + "#" * 10 + ".")
        merged = pixstack.pixstack_slices(bundle(), 3)
        self.assertEqual(
            [sum(r.count("#") for r in sl)
             for sl in merged], [120, 120, 80])

    def test_hull_intersection_small(self):
        data = bundle()
        data["views"] = {
            "top": ["##", "#."],
            "front": ["#.", "##"],
            "side": [".#", "##"]}
        data["colours"] = [[10, 20, 30], [40, 50, 60]]
        # أرضي: front/side السفليان كاملان فالأعلى
        # يحكم؛ علوي: front يسار وside يمين (عمق).
        self.assertEqual(pixstack.pixstack_slices(data),
                         [["##", "#."], ["..", "#."]])

    def test_plan_rotation_squash_lift(self):
        plan = pixstack.pixstack_render_plan(bundle(), 405)
        self.assertEqual(len(plan), 9)
        self.assertEqual(plan[0], {"slice": 0,
                                   "angle_deg": 45.0,
                                   "scale_y": 0.5,
                                   "lift_px": 0.0})
        self.assertEqual(plan[-1]["lift_px"], 8.0)
        self.assertTrue(all(p["angle_deg"] == 45.0
                            for p in plan))

    def test_render_sizes_and_ink(self):
        data = bundle()
        for angle, size in ((0, (12, 12)), (45, (15, 15)),
                            (90, (10, 13))):
            frame = pixstack.pixstack_render_pixels(
                data, angle)
            self.assertEqual((len(frame[0]), len(frame)),
                             size)
            ink = sum(1 for row in frame for px in row
                      if px[3] > 0)
            self.assertEqual(ink, PEN_INK[str(angle)])

    def test_painter_top_slice_wins(self):
        frame = pixstack.pixstack_render_pixels(bundle(), 0)
        colours = {px for row in frame for px in row
                   if px[3] > 0}
        # الجدران ولون السقف الأعلى فقط؛ الأعلى رسم
        # فوق ما تحته بترتيب الرسام الأرضي أولًا.
        self.assertEqual(colours, {(196, 150, 105, 255),
                                   (190, 92, 68, 255)})
        top_ink = [px for px in frame[0] if px[3] > 0]
        self.assertTrue(all(px == (190, 92, 68, 255)
                            for px in top_ink))

    def test_squash_and_lift_change_height(self):
        def height(mutate):
            frame = pixstack.pixstack_render_pixels(
                bundle(mutate), 0)
            return len(frame)
        self.assertEqual(height(lambda d: None), 12)
        self.assertEqual(
            height(lambda d: d.update(pitch_squash=1.0)),
            17)
        self.assertEqual(
            height(lambda d: d.update(lift_px=0)), 5)
        self.assertEqual(
            height(lambda d: d.update(lift_px=2.0)), 20)

    def _sheet_bottom_aligned(self):
        sheet = pixstack.pixstack_sheet_pixels(bundle())
        self.assertEqual((len(sheet[0]), len(sheet)),
                         (784, 98))
        bg = (24, 24, 32, 255)
        tw = 784 // 8
        bottoms = []
        for i in range(8):
            rows = [y for y in range(98)
                    if any(sheet[y][x] != bg
                           for x in range(i * tw,
                                          (i + 1) * tw))]
            bottoms.append(max(rows))
        self.assertEqual(bottoms, [93] * 8)

    def test_exports_proof(self):
        data = bundle()
        pairs = (
            (pixstack.pixstack_manifest_text(data),
             MANIFEST_SHA),
            (pixstack.pixstack_export_json_text(data),
             EXPORT_JSON_SHA),
            (pixstack.pixstack_export_csv_text(data),
             EXPORT_CSV_SHA),
            (pixstack.pixstack_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("slices,9",
                      pixstack.pixstack_export_csv_text(data))
        self.assertIn("slices 9 angles 8 ink 126-162",
                      pixstack.pixstack_manifest_text(data))

    def test_png_proof_matches_pen_sheet(self):
        self._sheet_bottom_aligned()
        data = bundle()
        blob = pixstack.pixstack_sheet_bytes(data)
        self.assertTrue(blob.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(blob).hexdigest(), SHEET_PNG_SHA)
        from PIL import Image
        import io
        self.assertEqual(
            Image.open(io.BytesIO(blob)).size, (784, 98))
        self.assertEqual(
            blob, pixstack.pixstack_sheet_bytes(
                copy.deepcopy(data)))
        frame = pixstack.pixstack_render_bytes(data, 0)
        self.assertTrue(frame.startswith(b"\x89PNG"))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            pixstack.pixstack_compile("", {})
        with self.assertRaises(ValueError):
            pixstack.pixstack_measure({})
        # أشكال مشاهد مختلفة.
        def disagree(data):
            data["views"]["front"] = ["#" * 11] * 9
        with self.assertRaises(ValueError):
            pixstack.pixstack_measure(_raw(disagree))
        # تكديس فارغ.
        def empty(data):
            data["views"]["top"] = ["." * 12] * 10
        with self.assertRaises(ValueError):
            pixstack.pixstack_measure(_raw(empty))
        # ضغط سيئ.
        for bad in (0, -0.5, 1.5):
            with self.assertRaises(ValueError):
                pixstack.pixstack_measure(
                    _raw(lambda d, b=bad:
                         d.update(pitch_squash=b)))
        # ألوان لا تطابق الشرائح.
        with self.assertRaises(ValueError):
            pixstack.pixstack_measure(
                _raw(lambda d: d.update(colours=[[1, 2, 3]])))
        # رمز قناع غريب وزاوية مكررة.
        with self.assertRaises(ValueError):
            pixstack.pixstack_measure(_raw(
                lambda d: d["views"].update(
                    top=["x" * 12] * 10)))
        with self.assertRaises(ValueError):
            pixstack.pixstack_measure(_raw(
                lambda d: d.update(angles=[0, 360])))


def _raw(mutate):
    data = copy.deepcopy(pixstack.pixstack_demo_bundle())
    mutate(data)
    return data


class PixstackGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["pixstack_ready"])
        self.assertEqual(good["warnings"], 0)

        def cloud(data):
            data["renderer"] = "cloud-pixstack"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_ink))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("pixstack-loose-ink", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_hull_and_measure_block(self):
        data = bundle()
        data["measures"]["slices"] = 8
        rep = report_of(data)
        self.assertIn("pixstack-measure", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["views"]["side"] = ["#" * 9] * 9
        rep = report_of(data)
        self.assertIn("pixstack-hull", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        real = pixstack.pixstack_measure(data)
        with mock.patch.object(
                pixstack, "pixstack_measure",
                return_value=dict(real, hull_ok=0)):
            rep = report_of(data)
        self.assertIn("pixstack-hull", rep["by_code"])

    def test_painter_rotation_squash_block(self):
        data = bundle()
        real_plan = pixstack.pixstack_render_plan(data, 0)
        cases = (
            ("pixstack-painter",
             [dict(p, lift_px=0.0) for p in real_plan]),
            ("pixstack-rotation",
             [dict(p, angle_deg=90.0) for p in real_plan]),
            ("pixstack-squash",
             [dict(p, scale_y=1.0) for p in real_plan]))
        for code, broken in cases:
            with mock.patch.object(
                    pixstack, "pixstack_render_plan",
                    return_value=broken):
                rep = report_of(data)
            self.assertIn(code, rep["by_code"], code)
            self.assertFalse(rep["ok"], code)

    def test_turntable_block(self):
        data = bundle()
        real = pixstack.pixstack_measure(data)
        with mock.patch.object(
                pixstack, "pixstack_measure",
                return_value=dict(real, turntable_ok=0)):
            rep = report_of(data)
        self.assertIn("pixstack-turntable", rep["by_code"])

    def test_ink_and_limits_block(self):
        def high_floor(data):
            data["constraints"]["min_ink_per_angle"] = 200
        rep = report_of(bundle(high_floor))
        self.assertIn("pixstack-ink", rep["by_code"])
        self.assertFalse(rep["ok"])

        def low_cap(data):
            data["constraints"]["max_ink_per_angle"] = 100
        rep = report_of(bundle(low_cap))
        self.assertIn("pixstack-ink", rep["by_code"])

        def many_slices(data):
            data["constraints"]["min_slices"] = 99
        rep = report_of(bundle(many_slices))
        self.assertIn("pixstack-limits", rep["by_code"])

        def many_angles(data):
            data["constraints"]["min_angles"] = 99
        rep = report_of(bundle(many_angles))
        self.assertIn("pixstack-limits", rep["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = pixstack.pixstack_sheet_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                pixstack, "pixstack_sheet_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("pixstack-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["pixstack_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("pixstack-licence", rep["by_code"])

        def wrong_code(data):
            data["pixstack_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("pixstack-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("pixstack-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("pixstack-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["slices"] = 99
        rep = report_of(data)
        self.assertIn("pixstack-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["pixstack_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_ink)
        data["accepted"] = [{
            "code": "pixstack-loose-ink",
            "reason": "loose ink ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "pixstack-loose-ink"}]
        rep = report_of(data)
        self.assertIn("pixstack-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "pixstack-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("pixstack-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_twelve(self):
        cov = pixstack.pixstack_coverage()
        self.assertEqual(cov["total"], 12)
        self.assertEqual(cov["enforced"], 12)
        self.assertEqual(cov["guarantees"], [
            "hull", "painter", "rotation", "squash",
            "turntable", "ink", "measure", "limits",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = pixstack.pixstack_plan(bundle())
        check = pixstack.pixstack_check(plan)
        self.assertTrue(check["ok"])
        text = pixstack.pixstack_text(plan)
        self.assertIn("pixstack_ready=True", text)
        self.assertIn("SHIPS", text)
        with self.assertRaises(ValueError) as ctx:
            pixstack.pixstack_check({})
        self.assertEqual(str(ctx.exception),
                         "not a pixstack_plan dict")

    def test_handler_measure_and_declared(self):
        handler = pixstack.HANDLERS["film.pixstack"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["pixstack_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["pixstack_ready"])
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class PixstackRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.pixstack", pixstack.HANDLERS)
        self.assertIn("film.pixstack", pixstack.INFO)
        self.assertEqual(pixstack.CAPABILITY,
                         "film.pixstack")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 419)
        self.assertIn("film.pixstack", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(pixstack.pixstack_check.__name__,
                         "pixstack_check")
        self.assertEqual(pixstack.pixstack_check.__module__,
                         "white_rose.pixstack")
        self.assertIn("pixstack_plan",
                      pixstack.pixstack_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/pixstack_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 399)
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
            report_sha(demo["pixstack_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["pixstack_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["pixstack_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
