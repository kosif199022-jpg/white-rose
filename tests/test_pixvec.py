"""اختبارات بوابة film.pixvec (بكسل طبقي إلى
متجه نظيف، run 129).

طبقات ولوحة ألوان وإطارات وتعليقات إثبات القلم
الحي نفسها (عرض فجر: ثلاث طبقات 16×12، 8 ثوانٍ)؛
حقائق الإثبات معاد إنتاجها: 270 خلية حبر، 18
مستطيلًا، دمج 15.0، مساحة دقيقة، تغطية تعليقات
1.0، at(4.0) إطار hop بإزاحة hero [0,-1] وصندوق
[0,0,15,11]. التجميع 3b14d6a9… والجيدة
20b5311a… والسيئة 91efd3e7… (رخصة MIT وتعليقات
فارغة، خطآن) والتحذيرية 646267c1… (طبقات بلا
عناوين). PNG الخام ba50165f… وورقة القلم
المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, pixvec

GOOD_SHA = ("20b5311ad39d54df8e7071421d3f2f2e33c45"
            "a285e77aae0fa01755ac9226204")
BAD_SHA = ("91efd3e7a0470fa329b31414e32b43c16e6c3"
           "236a91513d43cc320cdecd29fd6")
WARN_SHA = ("646267c1f1b991fd9a5dd26a9a7bd45a3149b"
            "d2a84cfffe99a0d9f6702b4bd70")
COMPILE_SHA = ("3b14d6a9e54e4a0db3ec64e892c16f253fe"
               "b175da65321886cd022446febb531")
AT_SHA = ("96949cd57b7c03e41f56420f1b815e04bf0180a"
          "469d40032f316ddd90079ce35")
SVG_SHA = ("97c5589c797bff6a33069efc91e6d381376b92e"
           "fcab758f047ed4ae28a85ea64")
CHAPTERS_SHA = ("1c93f681fb87ce177888225acda5541a5c"
                "c252aa27ca9c19b66dd00e9f2de9e9")
MANIFEST_SHA = ("0f8f45757c8514a3a0a0f68e71847eab05"
                "70093ab1b8eaa85b362538fe28bf5c")
PNG_SHA = ("ba50165fe570652c6f18a118e23de0be6194f7"
           "11443d553c1c10ea0a439a40aa")


def palette():
    return {".": "transparent", "S": "#87CEEB",
            "G": "#3E9B4F", "R": "#B03040",
            "K": "#22222A", "Y": "#F2C230",
            "W": "#F5F0E6"}


def layers():
    backdrop = ["SSSSSSSSSSSSSSSS"] * 8 \
        + ["GGGGGGGGGGGGGGGG"] * 4
    hero = ["................",
            "................",
            "......KKKK......",
            ".....KWWWWK.....",
            ".....KWWWWK.....",
            "......KKKK......",
            "....RRRRRRRR....",
            "...RRRRRRRRRR...",
            "...RRRYYYYRRR...",
            "...RRRRRRRRRR...",
            "....KKK..KKK....",
            "....KKK..KKK...."]
    sparkles = ["................",
                "..YY........YY..",
                "..YY........YY.."] \
        + ["................"] * 9
    return [
        {"id": "backdrop", "label": "sky and ground",
         "z": 0, "rows": backdrop},
        {"id": "hero", "label": "hero figure",
         "z": 1, "rows": hero},
        {"id": "sparkles", "label": "sparkles",
         "z": 2, "rows": sparkles}]


def frames():
    return [
        {"id": "idle", "label": "idle", "at_s": 0,
         "duration_s": 3, "offsets": {}},
        {"id": "hop", "label": "hop", "at_s": 3,
         "duration_s": 2,
         "offsets": {"hero": [0, -1],
                     "sparkles": [1, 0]}},
        {"id": "settle", "label": "settle", "at_s": 5,
         "duration_s": 3, "offsets": {}}]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "pixels merge into clean paths"},
            {"start_s": 4, "end_s": 8,
             "text": "every colour one vector path"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "layers": layers(), "palette": palette(),
            "duration_s": 8.0, "captions": captions(),
            "frames": frames(), "status": "completed",
            "accepted": []}
    data.update(over)
    try:
        data["rendered"] = pixvec.pixvec_compile(
            data["title"], data["layers"],
            data["palette"], data["duration_s"],
            captions=data["captions"],
            frames=data["frames"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class PixvecCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return pixvec.pixvec_compile(
            "dawn-demo", layers(), palette(), 8.0,
            captions=captions(), frames=frames(), **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["layers"], 3)
        self.assertEqual(st["frames"], 3)
        self.assertEqual(st["ink_cells"], 270)
        self.assertEqual(st["rects"], 18)
        self.assertEqual(st["merge_ratio"], 15.0)
        self.assertTrue(st["area_exact"])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["frame_coverage"], 1.0)
        self.assertEqual(st["composite_coverage"], 1.0)

    def test_rect_areas_sum_to_ink_per_layer(self):
        for layer in self.compile()["layers"]:
            self.assertEqual(
                sum(r["area"] for r in layer["rects"]),
                layer["ink_cells"])
            self.assertTrue(layer["area_exact"])

    def test_one_path_per_layer_colour(self):
        for layer in self.compile()["layers"]:
            chars = [p["char"] for p in layer["paths"]]
            self.assertEqual(chars, sorted(set(chars)))
            self.assertEqual(
                sum(p["rects"] for p in layer["paths"]),
                layer["rect_count"])

    def test_svg_saving_measured(self):
        st = self.compile()["stats"]
        self.assertEqual(st["naive_chars"], 270 * 46)
        self.assertGreater(st["svg_saving"], 0.9)

    def test_at_hop_frame(self):
        at = pixvec.pixvec_at(
            "dawn-demo", layers(), palette(), 8.0, 4.0,
            captions=captions(), frames=frames())
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], "hop")
        self.assertEqual(at["offsets"]["hero"], [0, -1])
        self.assertEqual(at["ink_bbox"], [0, 0, 15, 11])

    def test_at_out_of_range_refused(self):
        with self.assertRaises(ValueError):
            pixvec.pixvec_at("dawn-demo", layers(),
                             palette(), 8.0, 9.0)

    def test_svg_chapters_manifest_hashes(self):
        args = ("dawn-demo", layers(), palette(), 8.0)
        kw = {"captions": captions(), "frames": frames()}
        self.assertEqual(
            text_sha(pixvec.pixvec_svg_text(*args, **kw)),
            SVG_SHA)
        self.assertEqual(
            text_sha(pixvec.pixvec_chapters_text(
                *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(
            text_sha(pixvec.pixvec_manifest_text(
                *args, **kw)), MANIFEST_SHA)

    def test_png_bytes_hash(self):
        data = pixvec.pixvec_png_bytes(
            "dawn-demo", layers(), palette(), 8.0,
            captions=captions(), frames=frames())
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), PNG_SHA)

    def test_title_required(self):
        with self.assertRaises(ValueError):
            pixvec.pixvec_compile("", layers(),
                                  palette(), 8.0)

    def test_bad_duration_and_merge(self):
        with self.assertRaises(ValueError):
            pixvec.pixvec_compile("x", layers(),
                                  palette(), 0)
        with self.assertRaises(ValueError):
            pixvec.pixvec_compile(
                "x", layers(), palette(), 8.0,
                min_merge_ratio=0.5)

    def test_layer_z_must_be_int(self):
        bad = layers()
        bad[0]["z"] = 0.5
        with self.assertRaises(ValueError):
            pixvec.pixvec_compile("x", bad, palette(), 8.0)

    def test_opacity_range(self):
        bad = layers()
        bad[0]["opacity"] = 1.5
        with self.assertRaises(ValueError):
            pixvec.pixvec_compile("x", bad, palette(), 8.0)

    def test_offset_must_be_int_pair(self):
        bad = frames()
        bad[1]["offsets"] = {"hero": [0.5, 0]}
        with self.assertRaises(ValueError):
            pixvec.pixvec_compile(
                "x", layers(), palette(), 8.0, frames=bad)

    def test_unknown_char_and_mismatched_dims_named(self):
        odd = layers()
        odd[2] = {"id": "sparkles", "label": "s", "z": 2,
                  "rows": ["ZZ", "ZZ"]}
        out = pixvec.pixvec_compile(
            "x", odd, palette(), 8.0,
            captions=captions(), frames=frames())
        self.assertEqual(out["stats"]["unknown_chars"],
                         ["Z"])
        self.assertTrue(out["stats"]["mismatched_dims"])


class PixvecGateTests(unittest.TestCase):
    def test_good_report(self):
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(bundle()))
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)

    def test_bad_report_two_errors(self):
        report = pixvec.pixvec_report(pixvec.pixvec_plan(
            bundle(licence="MIT", captions=[])))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"pixvec-licence", "pixvec-caption-coverage"})

    def test_warn_report_unlabelled(self):
        report = pixvec.pixvec_report(pixvec.pixvec_plan(
            bundle(layers=[dict(x, label="")
                           for x in layers()])))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["by_code"],
                         {"pixvec-unlabelled": 1})

    def test_board_undeclared_blocks(self):
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(bundle(board={})))
        self.assertIn("pixvec-board-undeclared",
                      report["by_code"])

    def test_no_layers_blocks(self):
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(bundle(layers=[])))
        self.assertIn("pixvec-no-layers",
                      report["by_code"])

    def test_duplicate_id_blocks(self):
        dup = layers() + [dict(layers()[0], z=9)]
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(bundle(layers=dup)))
        self.assertIn("pixvec-duplicate-id",
                      report["by_code"])

    def test_unknown_frame_layer_blocks(self):
        bad = frames()
        bad[0]["offsets"] = {"ghost": [1, 0]}
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(bundle(frames=bad)))
        self.assertIn("pixvec-unknown-frame-layer",
                      report["by_code"])

    def test_frame_outside_blocks(self):
        bad = frames()
        bad[2]["duration_s"] = 9
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(bundle(frames=bad)))
        self.assertIn("pixvec-frame-outside",
                      report["by_code"])

    def test_tampered_rendered_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(data))
        self.assertIn("pixvec-rendered-mismatch",
                      report["by_code"])

    def test_failed_status_blocks(self):
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(bundle(status="failed")))
        self.assertIn("pixvec-output-failed",
                      report["by_code"])

    def test_accepted_waiver_needs_reason(self):
        data = bundle(licence="MIT")
        data["accepted"] = [
            {"code": "pixvec-licence",
             "reason": "owner reviewed"}]
        report = pixvec.pixvec_report(
            pixvec.pixvec_plan(data))
        self.assertNotIn("pixvec-licence",
                         report["by_code"])

    def test_coverage_seven_guarantees(self):
        cov = pixvec.pixvec_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)

    def test_text_first_line(self):
        text = pixvec.pixvec_text(
            pixvec.pixvec_plan(bundle()))
        self.assertIn("pixvec", text.splitlines()[0])


class PixvecHandlerTests(unittest.TestCase):
    def test_handler_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = pixvec.HANDLERS["film.pixvec"](data)
        self.assertEqual(out["capability"], "film.pixvec")
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)

    def test_handler_declared_mode(self):
        out = pixvec.HANDLERS["film.pixvec"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["ok"])

    def test_handler_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            pixvec.HANDLERS["film.pixvec"]("not-a-dict")

    def test_demo_file_hash(self):
        with open("examples/pixvec_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 251)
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
            report_sha(demo["pixvec_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["pixvec_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["pixvec_failure"]), BAD_SHA)


class PixvecRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.pixvec", pixvec.HANDLERS)
        self.assertIn("film.pixvec", pixvec.INFO)
        if "film.pixvec" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 277)
            plan = core.plan(
                "بكسل طبقي متجه دمج مستطيلات "
                "pixvec pixel vector merge svg")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.pixvec", ids)


if __name__ == "__main__":
    unittest.main()
