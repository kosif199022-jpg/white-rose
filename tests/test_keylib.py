"""اختبارات بوابة film.keylib (مكتبة المفاتيح المسمّاة).

مفاتيح إثبات القلم الحي نفسها (stand/wave/step، ذراع
step اليمنى مبدّلة من wave، ورقة تعريض 30 إطارًا)؛
قاموس التقرير وهاشاته معاد إنتاجها حرفيًا: الجيدة sha
‏bc8f5167… والتحذيرية (بلا ورقة) 10ac138f… والسيئة
4 أخطاء بنفس الأكواد والرسائل والحقائق. لا تستورد هذه
الاختبارات core ولا تؤكد عدد قدراته؛ التسجيل يدمجه
الوكيل الأم.
"""
import copy
import hashlib
import json
import math
import struct
import unittest

from white_rose import keylib

PEN_GOOD_SHA = ("bc8f516756c80d470d93b8db1f19bfaf1b818"
                "7c9057f27a467ab772c59dd8166")
PEN_WARN_SHA = ("10ac138f20c3c87eaeeff0b03a91dfecff6763"
                "0271ba0698ab0300945a43860b")
SOURCE = {"engine": "living-pen key-library (own code)",
          "licence": "MIT"}


def pen_keys():
    head = [(150 + 42 * math.cos(2 * math.pi * i / 12),
             92 + 42 * math.sin(2 * math.pi * i / 12))
            for i in range(13)]
    torso = [(150, 134), (148, 190), (150, 248)]
    joints = {"neck": (150, 134), "shoulder_left": (146, 152),
              "shoulder_right": (154, 152),
              "hip_left": (144, 248), "hip_right": (156, 248)}
    stand = {
        "name": "stand",
        "parts": {
            "head": head, "torso": torso,
            "left_arm": [(146, 152), (112, 196), (104, 244)],
            "right_arm": [(154, 152), (188, 196), (196, 244)],
            "left_leg": [(144, 248), (132, 312), (128, 376)],
            "right_leg": [(156, 248), (168, 312), (172, 376)]},
        "joints": dict(joints)}
    wave = {
        "name": "wave",
        "parts": {
            "head": head, "torso": torso,
            "left_arm": [(146, 152), (112, 196), (104, 244)],
            "right_arm": [(154, 152), (204, 118), (232, 64)],
            "left_leg": [(144, 248), (132, 312), (128, 376)],
            "right_leg": [(156, 248), (168, 312), (172, 376)]},
        "joints": dict(joints)}
    step = {
        "name": "step",
        "parts": {
            "head": [(x + 14, y + 4) for x, y in head],
            "torso": [(164, 138), (160, 194), (156, 250)],
            "left_arm": [(160, 156), (124, 198), (118, 246)],
            "right_arm": [(168, 156), (196, 200), (202, 246)],
            "left_leg": [(150, 250), (112, 306), (84, 362)],
            "right_leg": [(162, 250), (188, 310), (214, 368)]},
        "joints": {"neck": (164, 138),
                   "shoulder_left": (160, 156),
                   "shoulder_right": (168, 156),
                   "hip_left": (150, 250),
                   "hip_right": (162, 250)},
        "swaps": [{"part": "right_arm", "from_key": "wave"}]}
    return [stand, wave, step]


def pen_sheet():
    return [{"key": name, "hold": 6} for name in
            ("stand", "wave", "step", "wave", "stand")]


def bundle(keys=None, sheet="default", rendered=None,
           film=None, source=None, **extra):
    keys = pen_keys() if keys is None else keys
    sheet = pen_sheet() if sheet == "default" else sheet
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = keylib.key_library_build(
            keys, source=source, sheet=sheet)
    out = {"film": ({"name": "dua-v1"} if film is None
                    else film),
           "source": source, "keys": keys, "sheet": sheet,
           "params": {}, "rendered": rendered,
           "status": rendered.get("status"),
           "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(b):
    return keylib.keylib_report(keylib.keylib_plan(b))


class BuildTests(unittest.TestCase):
    def test_pen_good_facts(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        self.assertEqual(lib["sha256"], PEN_GOOD_SHA)
        self.assertEqual(lib["status"], "completed")
        self.assertEqual(lib["key_count"], 3)
        self.assertEqual(lib["part_count"], 6)
        self.assertEqual(lib["joint_count"], 5)
        self.assertEqual(lib["licence_flags"], [])
        self.assertEqual(lib["params"],
                         {"points_per_part": 16, "fps": 24,
                          "arc_height": 24.0})
        self.assertEqual(lib["sequence"]["total_frames"], 30)
        self.assertEqual(lib["sequence"]["duration_s"], 1.25)
        self.assertEqual(
            lib["inbetween_sample"]["max_travel"], 183.565)
        self.assertEqual(lib["inbetween_sample"]["lift"], 24.0)

    def test_pen_warn_no_sheet_sha(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=None)
        self.assertEqual(lib["sha256"], PEN_WARN_SHA)
        self.assertIsNone(lib["sequence"])

    def test_template_and_swap_provenance(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        self.assertEqual(lib["template"], {
            "key": "stand",
            "parts": ["head", "torso", "left_arm",
                      "right_arm", "left_leg", "right_leg"],
            "joints": ["neck", "shoulder_left",
                       "shoulder_right", "hip_left",
                       "hip_right"]})
        self.assertEqual(lib["swaps"], [
            {"key": "step", "part": "right_arm",
             "from_key": "wave"}])
        self.assertEqual(
            lib["keys"]["step"]["parts"]["right_arm"],
            lib["keys"]["wave"]["parts"]["right_arm"])

    def test_resample_fixed_count_endpoints_kept(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        for key in lib["keys"].values():
            for pts in key["parts"].values():
                self.assertEqual(len(pts), 16)
        arm = lib["keys"]["stand"]["parts"]["left_arm"]
        self.assertEqual(arm[0], [146.0, 152.0])
        self.assertEqual(arm[-1], [104.0, 244.0])

    def test_measured_bbox_arc_and_joint_offsets(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        stand = lib["keys"]["stand"]
        self.assertEqual(stand["bbox"],
                         [104.0, 51.125, 196.0, 376.0])
        self.assertEqual(stand["total_arc"], 837.506)
        self.assertEqual(
            lib["keys"]["step"]["joint_offsets"]["neck"],
            [14.0, 4.0])
        self.assertEqual(
            lib["keys"]["step"]["joint_offsets"]["hip_left"],
            [6.0, 2.0])
        self.assertTrue(all(
            offset == [0.0, 0.0]
            for offset in stand["joint_offsets"].values()))

    def test_inbetween_endpoints_and_arc_lift(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        at0 = keylib.key_library_inbetween(
            lib, "stand", "wave", t=0.0)
        self.assertEqual(at0["parts"],
                         lib["keys"]["stand"]["parts"])
        self.assertEqual(at0["lift"], 0.0)
        at1 = keylib.key_library_inbetween(
            lib, "stand", "wave", t=1.0)
        self.assertEqual(at1["parts"],
                         lib["keys"]["wave"]["parts"])
        mid = keylib.key_library_inbetween(
            lib, "stand", "wave", t=0.5)
        self.assertEqual(mid["lift"], 24.0)
        self.assertEqual(mid["joints"]["neck"], [150.0, 134.0])

    def test_inbetween_refusals(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        with self.assertRaises(ValueError):
            keylib.key_library_inbetween(
                lib, "stand", "nope")
        with self.assertRaises(ValueError):
            keylib.key_library_inbetween(
                lib, "stand", "wave", t=1.5)

    def test_mirror_swaps_left_right_names(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        mirror = keylib.key_library_mirror(lib, "wave", 150.0)
        self.assertEqual(mirror["name"], "wave-mirror")
        self.assertEqual(mirror["mirrored_from"], "wave")
        self.assertEqual(mirror["parts"]["left_arm"], [
            [round(300.0 - x, 3), y]
            for x, y in lib["keys"]["wave"]["parts"]
            ["right_arm"]])
        self.assertEqual(
            mirror["joints"]["shoulder_right"],
            [round(300.0 - 146.0, 3), 152.0])
        with self.assertRaises(ValueError):
            keylib.key_library_mirror(lib, "nope", 150.0)

    def test_sequence_expansion(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        seq = lib["sequence"]
        self.assertEqual(seq["fps"], 24.0)
        self.assertEqual(seq["max_hold"], 6)
        self.assertEqual(
            [e["start_frame"] for e in seq["entries"]],
            [0, 6, 12, 18, 24])
        self.assertEqual(len(seq["frames"]), 30)
        # ترقيم frame بصيغة إثبات القلم: start + 2*i
        self.assertEqual(seq["frames"][:3], [
            {"frame": 0, "key": "stand"},
            {"frame": 2, "key": "stand"},
            {"frame": 4, "key": "stand"}])

    def test_sequence_refusals(self):
        lib = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        with self.assertRaises(ValueError):
            keylib.key_library_sequence(
                lib, [{"key": "nope", "hold": 1}])
        with self.assertRaises(ValueError):
            keylib.key_library_sequence(
                lib, [{"key": "stand", "hold": 0}])
        with self.assertRaises(ValueError):
            keylib.key_library_sequence(
                lib, [{"key": "stand", "hold": True}])
        with self.assertRaises(ValueError):
            keylib.key_library_sequence(
                lib, pen_sheet(), fps=0)
        with self.assertRaises(ValueError):
            keylib.key_library_sequence(lib, [])

    def test_topology_mismatch_listed(self):
        keys = pen_keys()
        del keys[1]["parts"]["left_arm"]
        keys[1]["parts"]["tail"] = [(0, 0), (1, 1)]
        with self.assertRaises(ValueError) as ctx:
            keylib.key_library_build(keys, source=SOURCE)
        self.assertIn("topology mismatch", str(ctx.exception))
        self.assertIn("left_arm", str(ctx.exception))
        self.assertIn("tail", str(ctx.exception))

    def test_duplicate_and_budget_refusals(self):
        keys = pen_keys()
        keys[1]["name"] = "stand"
        with self.assertRaises(ValueError):
            keylib.key_library_build(keys, source=SOURCE)
        with self.assertRaises(ValueError):
            keylib.key_library_build(pen_keys()[:1],
                                     source=SOURCE)
        with self.assertRaises(ValueError):
            keylib.key_library_build(
                pen_keys(), source=SOURCE, points_per_part=3)
        with self.assertRaises(ValueError):
            keylib.key_library_build(
                pen_keys(), source=SOURCE,
                points_per_part=True)

    def test_swap_refusals(self):
        for swap in ({"part": "tail", "from_key": "wave"},
                     {"part": "right_arm", "from_key": "nope"},
                     {"part": "right_arm",
                      "from_key": "step"}):
            keys = pen_keys()
            keys[2]["swaps"] = [swap]
            with self.assertRaises(ValueError):
                keylib.key_library_build(keys, source=SOURCE)

    def test_min_parts_joints_and_degenerate_part(self):
        keys = pen_keys()
        keys[0]["parts"] = dict(
            list(keys[0]["parts"].items())[:2])
        with self.assertRaises(ValueError):
            keylib.key_library_build(keys, source=SOURCE)
        keys = pen_keys()
        keys[0]["joints"] = {"neck": (150, 134)}
        with self.assertRaises(ValueError):
            keylib.key_library_build(keys, source=SOURCE)
        keys = pen_keys()
        keys[0]["parts"]["torso"] = [(150, 134)]
        with self.assertRaises(ValueError):
            keylib.key_library_build(keys, source=SOURCE)
        keys = pen_keys()
        keys[0]["parts"]["torso"] = [(150, 134), (150, 134)]
        with self.assertRaises(ValueError):
            keylib.key_library_build(keys, source=SOURCE)

    def test_dict_points_and_licence_flags(self):
        keys = pen_keys()
        keys[0]["parts"]["torso"] = [
            {"x": x, "y": y}
            for x, y in keys[0]["parts"]["torso"]]
        lib = keylib.key_library_build(
            keys, source={"engine": "x", "licence": "?"},
            sheet=pen_sheet())
        self.assertEqual(lib["licence_flags"],
                         ["engine-licence-unknown"])
        lib = keylib.key_library_build(
            pen_keys(), source="own engine", sheet=pen_sheet())
        self.assertEqual(lib["source"],
                         {"engine": "own engine"})

    def test_png_bytes_deterministic(self):
        a = keylib.key_library_png_bytes(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        b = keylib.key_library_png_bytes(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", a[16:24])
        self.assertEqual((width, height), (900, 420))


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["keylib_ready"])
        self.assertTrue(report["complete"])
        self.assertTrue(report["keylib_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"], {
            "key_count": 3, "part_count": 6, "joint_count": 5,
            "swap_count": 1, "total_frames": 30,
            "duration_s": 1.25, "max_travel": 183.565,
            "sha256": PEN_GOOD_SHA})
        self.assertEqual(
            report["text"],
            "keylib: 0 error(s), 0 warning(s), "
            "keylib_ready=True — SHIPS")

    def test_pen_warn_no_sheet(self):
        report = report_of(bundle(sheet=None))
        self.assertTrue(report["ok"])
        self.assertFalse(report["keylib_ready"])
        self.assertFalse(report["keylib_verified"])
        self.assertTrue(report["complete"])
        self.assertEqual(codes(report), ["keylib-no-sheet"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)
        self.assertIsNone(report["facts"]["total_frames"])

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet()))
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        report = report_of(bundle(
            rendered=rendered, film={"name": ""},
            source={"engine": "borrowed key library",
                    "licence": "unknown"}))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "keylib-film-undeclared",
            "keylib-licence-unknown",
            "keylib-rendered-mismatch",
            "keylib-output-failed"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["keylib_ready"])
        self.assertEqual(report["facts"]["sha256"], "0" * 64)

    def test_undeclared_source_and_licence(self):
        report = report_of(bundle(source={}))
        self.assertIn("keylib-source-undeclared",
                      codes(report))
        self.assertIn("keylib-licence-unknown", codes(report))

    def test_too_few_keys(self):
        report = report_of(bundle(
            keys=pen_keys()[:1],
            rendered={"status": "completed"}))
        self.assertIn("keylib-too-few-keys", codes(report))
        self.assertFalse(report["complete"])

    def test_invalid_input_codes(self):
        keys = pen_keys()
        del keys[1]["parts"]["left_arm"]
        report = report_of(bundle(
            keys=keys, rendered={"status": "completed"}))
        self.assertIn("keylib-topology-mismatch",
                      codes(report))
        report = report_of(bundle(
            sheet=[{"key": "nope", "hold": 1}],
            rendered={"status": "completed"}))
        self.assertIn("keylib-sheet-invalid", codes(report))
        keys = pen_keys()
        keys[1]["name"] = "stand"
        report = report_of(bundle(
            keys=keys, rendered={"status": "completed"}))
        self.assertIn("keylib-duplicate-key", codes(report))
        keys = pen_keys()
        keys[2]["swaps"] = [{"part": "tail",
                             "from_key": "wave"}]
        report = report_of(bundle(
            keys=keys, rendered={"status": "completed"}))
        self.assertIn("keylib-swap-invalid", codes(report))
        keys = pen_keys()
        keys[0]["parts"]["torso"] = [(150, 134)]
        report = report_of(bundle(
            keys=keys, rendered={"status": "completed"}))
        self.assertIn("keylib-invalid-input", codes(report))

    def test_measured_and_rendered_mismatch(self):
        rendered = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        rendered["key_count"] = 99
        report = report_of(bundle(rendered=rendered))
        self.assertIn("keylib-measured-mismatch",
                      codes(report))
        rendered = keylib.key_library_build(
            pen_keys(), source=SOURCE, sheet=pen_sheet())
        rendered["sha256"] = "f" * 64
        report = report_of(bundle(rendered=rendered))
        self.assertIn("keylib-rendered-mismatch",
                      codes(report))

    def test_status_unknown(self):
        report = report_of(bundle(status="running"))
        self.assertIn("keylib-status-unknown", codes(report))

    def test_long_hold_warning(self):
        report = report_of(bundle(
            sheet=[{"key": "stand", "hold": 60},
                   {"key": "wave", "hold": 6}]))
        self.assertEqual(codes(report), ["keylib-long-hold"])
        self.assertTrue(report["ok"])
        self.assertFalse(report["keylib_ready"])

    def test_many_keys_and_long_travel_warnings(self):
        base = pen_keys()[0]
        many = []
        for i in range(33):
            key = copy.deepcopy(base)
            key["name"] = "k%d" % i
            many.append(key)
        report = report_of(bundle(
            keys=many,
            sheet=[{"key": "k0", "hold": 1},
                   {"key": "k1", "hold": 1}]))
        self.assertEqual(codes(report), ["keylib-many-keys"])
        keys = pen_keys()[:2]
        keys[1]["parts"] = {
            part: [(x + 1000, y) for x, y in pts]
            for part, pts in keys[1]["parts"].items()}
        keys[1]["joints"] = {
            joint: (x + 1000, y)
            for joint, (x, y) in keys[1]["joints"].items()}
        report = report_of(bundle(
            keys=keys,
            sheet=[{"key": "stand", "hold": 1},
                   {"key": "wave", "hold": 1}]))
        self.assertEqual(codes(report),
                         ["keylib-long-travel"])

    def test_accepted_waiver_keeps_unverified(self):
        report = report_of(bundle(
            sheet=None,
            accepted=[{"code": "keylib-no-sheet",
                       "reason": "sequence later"}]))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"], ["keylib-no-sheet"])
        self.assertFalse(report["keylib_verified"])
        self.assertFalse(report["keylib_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = report_of(bundle(
            sheet=None,
            accepted=[{"code": "keylib-no-sheet",
                       "reason": ""},
                      {"code": "keylib-nope",
                       "reason": "x"}]))
        self.assertIn("keylib-accept-no-reason", codes(report))
        self.assertIn("keylib-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = keylib.keylib_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "template", "topology",
                          "inbetween", "sequence", "output"])
        self.assertTrue(all(
            stage["status"] == "covered"
            for stage in cov["pipeline"]))

    def test_plan_and_check_refusals(self):
        with self.assertRaises(ValueError):
            keylib.keylib_plan("nope")
        with self.assertRaises(ValueError):
            keylib.keylib_check({"kind": "other"})


class HandlerTests(unittest.TestCase):
    def test_handler_measure_mode(self):
        r = keylib.HANDLERS["film.keylib"]({
            "film": {"name": "dua-v1"}, "source": SOURCE,
            "keys": pen_keys(), "sheet": pen_sheet()})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.keylib")
        self.assertTrue(r["keylib_ready"])
        self.assertEqual(r["rendered"]["sha256"], PEN_GOOD_SHA)

    def test_handler_measure_no_sheet_warns(self):
        r = keylib.HANDLERS["film.keylib"]({
            "film": {"name": "dua-v1"}, "source": SOURCE,
            "keys": pen_keys()})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(codes(r), ["keylib-no-sheet"])
        self.assertEqual(r["rendered"]["sha256"], PEN_WARN_SHA)

    def test_handler_declared_mode(self):
        r = keylib.HANDLERS["film.keylib"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["keylib_ready"])

    def test_handler_needs_input(self):
        self.assertEqual(keylib.CAPABILITY, "film.keylib")
        self.assertIn("film.keylib", keylib.HANDLERS)
        self.assertIn("film.keylib", keylib.INFO)
        with self.assertRaises(ValueError):
            keylib.HANDLERS["film.keylib"]({"film": {}})
        with self.assertRaises(ValueError):
            keylib.HANDLERS["film.keylib"]("nope")

    def test_demo_file_hash(self):
        with open("examples/keylib_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 182)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode(
                "utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)
        self.assertTrue(demo["keylib_success"]
                        ["keylib_ready"])
        self.assertEqual(
            [f["code"] for f in
             demo["keylib_failure"]["findings"]],
            ["keylib-film-undeclared",
             "keylib-licence-unknown",
             "keylib-rendered-mismatch",
             "keylib-output-failed"])
        self.assertEqual(
            [f["code"] for f in
             demo["keylib_warning"]["findings"]],
            ["keylib-no-sheet"])
        self.assertEqual(
            demo["keylib_warning"]["facts"]["sha256"],
            PEN_WARN_SHA)


if __name__ == "__main__":
    unittest.main()
