"""اختبارات بوابة film.tooncraft (رموز وعظام
السيل، run 118).

رموز وعظام ووضعيات وتعليقات إثبات القلم الحي
نفسها (عرض فجر: جذع وذراع، عمود وعضد وساعد،
راحة وتلويح وراحة)؛ قاموس التقرير وهاشاته وSVG
والفصول والبيان معاد إنتاجها حرفيًا: حقائق
الجيدة 1dafd625… والسيئة c6ef2b02… (خطآ ترخيص
ووضعية خارج) والتحذيرية bc7e694c… (رموز بلا
عناوين). PNG الخام fb343d86… وورقة القلم
المنشورة مركّبة (1100×856 مع الضمانات).
"""
import hashlib
import json
import unittest

from white_rose import core, tooncraft

PEN_GOOD_SHA = ("157f548f6fb1da98792ca42723eee910"
                "465d02488e1c150c6d1cc8b898234abe")
PEN_BAD_SHA = ("c702511a37b4b1da33be29a5f2d8a6f4e"
               "a08c9fa1fb76aa599f6251ddfd1adc0")
PEN_WARN_SHA = ("dc4b0b9ff7c5eaf5fa980ba8d1df1ec94"
                "9203f405e508d54e9796bde1f9fc9f7")
PEN_COMPILE_SHA = ("1dafd625136bc5111dc5b9eb90c49f"
                   "375d055cccfaae059d85ab5eb63e011224")
PEN_BAD_FACTS_SHA = ("c6ef2b02142ef433136b0e9dbb076f"
                     "908f1e164ea851eb1b3bb8bfc22f46f2a8")
PEN_WARN_FACTS_SHA = ("bc7e694c65354d25c3fdba64b2b8e"
                      "033c10bda59dd01943bdb7edc10601b8039")
PEN_SVG_SHA = ("dfe6c9ca6a3f86c6ffc05de9b151a48a8a"
               "d449c91324acfc91dddd68959c6bc1")
PEN_CHAPTERS_SHA = ("566ecbfbc5473da94d117a398d7b367"
                    "62e61a586eb87e8eef834e747a38d2ead")
PEN_MANIFEST_SHA = ("cac15a23aa68457241f427b18b8f361"
                    "3fd13bab2ed70bd2bab22999d581d31c9")
PNG_SHA = ("fb343d86666391446589cffbc050df3cecd2e"
           "239343cd4f68ed756644d5530c0")


def symbols():
    return [{"id": "torso", "label": "torso",
             "width": 200, "height": 300},
            {"id": "arm", "label": "arm", "width": 60,
             "height": 180, "pivot_x": 0.5,
             "pivot_y": 0.1}]


def bones():
    return [{"id": "spine", "parent": None,
             "length": 200, "rest_angle_deg": -90,
             "symbol": "torso", "min_deg": -120,
             "max_deg": -60},
            {"id": "upper", "parent": "spine",
             "length": 150, "rest_angle_deg": 60,
             "symbol": "arm", "min_deg": 0,
             "max_deg": 120},
            {"id": "fore", "parent": "upper",
             "length": 130, "rest_angle_deg": 20,
             "symbol": "arm", "min_deg": -10,
             "max_deg": 90}]


def poses():
    return [{"t": 0, "label": "rest",
             "angles": {"spine": -90, "upper": 60,
                        "fore": 20}},
            {"t": 2, "label": "wave",
             "angles": {"spine": -80, "upper": 30,
                        "fore": 60}},
            {"t": 4, "label": "rest",
             "angles": {"spine": -90, "upper": 60,
                        "fore": 20}}]


def captions():
    return [{"start_s": i * 2, "end_s": i * 2 + 2,
             "text": "wave the arm"}
            for i in range(2)]


KWARGS = ("fps", "captions")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "Apache-2.0",
            "title": "dawn-demo",
            "symbols": symbols(), "bones": bones(),
            "poses": poses(), "duration_s": 4.0,
            "fps": 12, "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            tooncraft.tooncraft_compile(
                data["title"], data["symbols"],
                data["bones"], data["poses"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TooncraftCompileTests(unittest.TestCase):
    def compile(self, syms=None, bns=None, pss=None,
                **kw):
        kw.setdefault("fps", 12)
        kw.setdefault("captions", captions())
        return tooncraft.tooncraft_compile(
            "dawn-demo",
            symbols() if syms is None else syms,
            bones() if bns is None else bns,
            poses() if pss is None else pss,
            4.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["symbols"], st["bones"], st["poses"],
             st["frames"]), (2, 3, 3, 48))
        self.assertEqual(st["roots"], ["spine"])
        self.assertEqual(st["max_depth"], 2)
        self.assertEqual(
            st["depths"],
            {"spine": 0, "upper": 1, "fore": 2})
        self.assertEqual(st["end_effectors"], ["fore"])
        self.assertEqual(st["symbol_reuse"],
                         {"torso": 1, "arm": 2})
        self.assertEqual(st["joint_violation_count"], 0)
        self.assertEqual(st["angle_ranges"]["upper"],
                         [30.0, 60.0])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["unposed_bones"], [])
        self.assertEqual(
            st["final_end_effectors"]["fore"],
            [1218.593492, 242.414022])

    def test_root_and_frame_defaults(self):
        req = self.compile()
        self.assertEqual(
            (req["width"], req["height"],
             req["root_x"], req["root_y"]),
            (1920.0, 1080.0, 960.0, 540.0))
        moved = self.compile(root_x=10, root_y=20)
        spine = moved["frames"][0]["bones"]["spine"]
        self.assertEqual((spine["x"], spine["y"]),
                         (10.0, 20.0))

    def test_at_fk_interpolation(self):
        hit = tooncraft.tooncraft_at(
            "dawn-demo", symbols(), bones(), poses(),
            4.0, 1.0, fps=12)
        self.assertEqual(hit["frame"], 12)
        fore = hit["bones"]["fore"]
        self.assertEqual(fore["local_angle_deg"], 40.0)
        self.assertEqual(fore["world_angle_deg"], 0.0)
        self.assertEqual(hit["end_effectors"]["fore"],
                         [1222.337815, 244.342919])
        spine = hit["bones"]["spine"]
        self.assertEqual(
            (spine["x"], spine["y"],
             spine["local_angle_deg"]),
            (960.0, 540.0, -85.0))

    def test_at_out_of_range(self):
        for bad_t in (4.0, -1.0, 99.0):
            with self.assertRaises(ValueError):
                tooncraft.tooncraft_at(
                    "dawn-demo", symbols(), bones(),
                    poses(), 4.0, bad_t, fps=12)

    def test_rest_hold_and_time_alias(self):
        pss = [{"time_s": 0, "label": "only-spine",
                "angles": {"spine": -90}}]
        req = self.compile(pss=pss)
        self.assertEqual(req["stats"]["unposed_bones"],
                         ["fore", "upper"])
        hit = tooncraft.tooncraft_at(
            "t", symbols(), bones(), pss, 4.0, 1.0,
            fps=12)
        self.assertEqual(
            hit["bones"]["upper"]["local_angle_deg"],
            60.0)
        self.assertEqual(
            hit["bones"]["fore"]["local_angle_deg"],
            20.0)

    def test_cycle_and_orphan_stats(self):
        bns = bones()
        bns[0] = dict(bns[0], parent="fore")
        bns.append({"id": "lost", "parent": "ghost",
                    "length": 50, "rest_angle_deg": 0,
                    "symbol": "arm"})
        st = self.compile(bns=bns)["stats"]
        self.assertEqual(st["cycles"],
                         ["fore", "spine", "upper"])
        self.assertEqual(st["orphans"], ["lost"])
        self.assertEqual(
            st["unresolved"],
            ["fore", "lost", "spine", "upper"])
        self.assertEqual(st["roots"], [])

    def test_joint_limit_stats(self):
        pss = poses()
        pss[1] = dict(pss[1], angles={
            "spine": -80, "upper": 150, "fore": 60})
        st = self.compile(pss=pss)["stats"]
        self.assertGreater(st["joint_violation_count"], 0)
        first = st["joint_violations"][0]
        self.assertEqual(first["bone"], "upper")
        self.assertEqual(
            (first["min_deg"], first["max_deg"]),
            (0.0, 120.0))
        self.assertEqual(st["angle_ranges"]["upper"],
                         [60.0, 150.0])

    def test_unknown_refs_stats(self):
        bns = bones()
        bns[2] = dict(bns[2], symbol="missing")
        pss = poses()
        pss[0] = dict(pss[0], angles=dict(
            pss[0]["angles"], tail=10))
        st = self.compile(bns=bns, pss=pss)["stats"]
        self.assertEqual(st["unknown_symbols"], ["fore"])
        self.assertEqual(st["unknown_pose_bones"],
                         ["tail"])

    def test_empty_stats(self):
        st = self.compile(syms=[], bns=[], pss=[],
                          captions=[])["stats"]
        self.assertTrue(st["no_symbols"])
        self.assertTrue(st["no_bones"])
        self.assertTrue(st["no_poses"])
        self.assertEqual(st["frames"], 48)
        self.assertEqual(st["max_depth"], 0)
        self.assertEqual(st["caption_coverage"], 0.0)
        self.assertEqual(st["final_end_effectors"], {})

    def test_duplicate_unused_order_stats(self):
        syms = symbols() + [
            dict(symbols()[0]),
            {"id": "hat", "label": "hat", "width": 10,
             "height": 10}]
        bns = bones() + [dict(bones()[2])]
        pss = poses()
        pss[0], pss[1] = pss[1], pss[0]
        pss.append(dict(pss[0]))
        st = self.compile(syms=syms, bns=bns,
                          pss=pss)["stats"]
        self.assertEqual(st["duplicate_symbols"],
                         ["torso"])
        self.assertEqual(st["duplicate_bones"], ["fore"])
        self.assertEqual(st["unused_symbols"], ["hat"])
        self.assertGreaterEqual(st["out_of_order"], 1)
        self.assertGreaterEqual(
            st["duplicate_pose_times"], 1)

    def test_invalid_inputs(self):
        bad_calls = [
            (("", symbols(), bones(), poses(), 4.0), {}),
            (("t", symbols(), bones(), poses(), 0), {}),
            (("t", "nope", bones(), poses(), 4.0), {}),
            (("t", [dict(symbols()[0], width=0)],
              bones(), poses(), 4.0), {}),
            (("t", [dict(symbols()[0], pivot_x=2)],
              bones(), poses(), 4.0), {}),
            (("t", [{"width": 1, "height": 1}],
              bones(), poses(), 4.0), {}),
            (("t", symbols(),
              [dict(bones()[0], length=0)],
              poses(), 4.0), {}),
            (("t", symbols(),
              [dict(bones()[0], min_deg=10,
                    max_deg=-10)],
              poses(), 4.0), {}),
            (("t", symbols(), bones(),
              [{"t": 0, "angles": [1]}], 4.0), {}),
            (("t", symbols(), bones(), poses(), 4.0),
             {"fps": "12"}),
            (("t", symbols(), bones(), poses(), 4.0),
             {"captions": [{"start_s": 0,
                            "end_s": 99}]}),
        ]
        for args, kw in bad_calls:
            with self.assertRaises(ValueError):
                tooncraft.tooncraft_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"fps": 12, "captions": captions()}
        args = ("dawn-demo", symbols(), bones(),
                poses(), 4.0)
        svg = tooncraft.tooncraft_svg_text(*args, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        self.assertIn("fore arm", svg)
        chapters = tooncraft.tooncraft_chapters_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertIn("pose 2.000 wave", chapters)
        manifest = tooncraft.tooncraft_manifest_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertIn("symbol torso", manifest)
        self.assertIn("bone fore", manifest)
        self.assertIn("violations 0", manifest)
        png = tooncraft.tooncraft_png_bytes(*args, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class TooncraftGateTests(unittest.TestCase):
    def report(self, **over):
        return tooncraft.tooncraft_report(
            tooncraft.tooncraft_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["tooncraft_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertIn(
            "SHIPS", tooncraft.tooncraft_text(
                tooncraft.tooncraft_plan(bundle())))

    def test_bad_pen_sha(self):
        pss = poses()
        pss[-1] = dict(pss[-1], t=9)
        report = self.report(licence="GPL-3.0",
                             poses=pss)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("tooncraft-licence", codes)
        self.assertIn("tooncraft-pose-outside", codes)

    def test_warn_pen_sha(self):
        syms = [dict(s, label="") for s in symbols()]
        report = self.report(symbols=syms)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(report["findings"][0]["code"],
                         "tooncraft-unlabelled")

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("tooncraft-board-undeclared",
                      codes)
        self.assertIn("tooncraft-status-unknown", codes)
        self.assertIn("tooncraft-output-failed",
                      self.codes(status="failed"))

    def test_no_rig_no_poses_duplicate(self):
        self.assertIn("tooncraft-no-rig",
                      self.codes(symbols=[], bones=[]))
        self.assertIn("tooncraft-no-poses",
                      self.codes(poses=[]))
        bns = bones() + [dict(bones()[2])]
        self.assertIn("tooncraft-duplicate-id",
                      self.codes(bones=bns))

    def test_cycle_and_orphan_block(self):
        bns = bones()
        bns[0] = dict(bns[0], parent="fore")
        bns.append({"id": "lost", "parent": "ghost",
                    "length": 50, "rest_angle_deg": 0,
                    "symbol": "arm"})
        codes = self.codes(bones=bns)
        self.assertIn("tooncraft-cycle", codes)
        self.assertIn("tooncraft-orphan", codes)

    def test_joint_limit_blocks(self):
        pss = poses()
        pss[1] = dict(pss[1], angles={
            "spine": -80, "upper": 150, "fore": 60})
        self.assertIn("tooncraft-joint-limit",
                      self.codes(poses=pss))

    def test_unknown_refs_block(self):
        bns = bones()
        bns[2] = dict(bns[2], symbol="missing")
        pss = poses()
        pss[0] = dict(pss[0], angles=dict(
            pss[0]["angles"], tail=10))
        codes = self.codes(bones=bns, poses=pss)
        self.assertIn("tooncraft-unknown-symbol", codes)
        self.assertIn("tooncraft-unknown-pose-bone",
                      codes)

    def test_caption_and_invalid_errors(self):
        self.assertIn("tooncraft-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "tooncraft-invalid-input",
            self.codes(symbols=[{"id": "x"}]))

    def test_warnings_unused_unposed_multi_root(self):
        syms = symbols() + [
            {"id": "hat", "label": "hat", "width": 10,
             "height": 10}]
        self.assertIn("tooncraft-unused-symbol",
                      self.codes(symbols=syms))
        pss = [{"t": 0, "label": "rest",
                "angles": {"spine": -90}}]
        self.assertIn("tooncraft-unposed",
                      self.codes(poses=pss))
        bns = bones() + [
            {"id": "tail", "parent": None, "length": 40,
             "rest_angle_deg": 0, "symbol": "arm"}]
        pss = poses()
        for pose in pss:
            pose["angles"]["tail"] = 0
        self.assertIn("tooncraft-multi-root",
                      self.codes(bones=bns, poses=pss))

    def test_warnings_deep_fast_order_dup(self):
        bns = [{"id": "b%d" % i,
                "parent": None if i == 0
                else "b%d" % (i - 1),
                "length": 10, "rest_angle_deg": 0,
                "symbol": "arm"} for i in range(10)]
        pss = [{"t": 0, "label": "deep",
                "angles": {"b%d" % i: 0
                           for i in range(10)}}]
        self.assertIn("tooncraft-deep-chain",
                      self.codes(bones=bns, poses=pss))
        caps = captions() + [
            {"start_s": 0, "end_s": 1,
             "text": "one two three four five six"}]
        self.assertIn("tooncraft-fast-caption",
                      self.codes(captions=caps))
        pss = poses()
        pss[0], pss[1] = pss[1], pss[0]
        pss.append(dict(pss[0]))
        codes = self.codes(poses=pss)
        self.assertIn("tooncraft-out-of-order", codes)
        self.assertIn("tooncraft-duplicate-pose-time",
                      codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = tooncraft.tooncraft_report(
            tooncraft.tooncraft_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("tooncraft-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        syms = [dict(s, label="") for s in symbols()]
        report = self.report(
            symbols=syms,
            accepted=[{"code": "tooncraft-unlabelled",
                       "reason": "labels not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["tooncraft-unlabelled"])
        codes = self.codes(
            symbols=syms,
            accepted=[{"code": "tooncraft-unlabelled"}])
        self.assertIn("tooncraft-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            tooncraft.tooncraft_check(
                {"kind": "cursorloop"})
        cov = tooncraft.tooncraft_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(
            cov["guarantees"],
            ["declared", "tracked", "rigged", "posed",
             "limited", "captioned", "rendered"])
        self.assertEqual(
            [s["stage"] for s in cov["pipeline"]],
            cov["guarantees"])


class TooncraftHandlerTests(unittest.TestCase):
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = tooncraft.HANDLERS["film.tooncraft"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["tooncraft_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = tooncraft.HANDLERS["film.tooncraft"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.tooncraft")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            tooncraft.HANDLERS["film.tooncraft"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/tooncraft_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 242)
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
            report_sha(demo["tooncraft_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["tooncraft_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["tooncraft_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["tooncraft_failure"]["errors"], 2)



class TooncraftRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 282)
        self.assertIn("film.tooncraft", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "رموز عظام وضعيات مفصل حركية أمامية سيل tooncraft symbol bone rig pose joint kinematics")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.tooncraft", ids)


if __name__ == "__main__":
    unittest.main()
