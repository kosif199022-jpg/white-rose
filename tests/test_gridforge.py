"""اختبارات بوابة film.gridforge (التقاط الشبكة
الأصلية، run 131).

سبرايتات ولوحة ألوان وتعليقات إثبات القلم الحي
نفسها (عرض سبرايت: سبرايتان 18×12 مفرطتا
العيّنة بخلية 3، 8 ثوانٍ)؛ حقائق الإثبات معاد
إنتاجها: سبرايتان، 48 خلية أصلية، 22 معتمة،
432 بكسل مصدر، خطأ التقاط 0.013889، أقصى خطأ
خلية 0.111111، مسافة تكميم 0.0، تغطية تعليقات
1.0، at(6.0) سبرايت hero2 خلية 3 أصلية [6,4]
تقدم 0.5. التجميع fc309a40… والجيدة
7e768bc7… والسيئة 0b6c9c8f… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية 88bd67a5…
(سبرايتات ولوحة بلا عناوين). PNG الخام
0455e648… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, gridforge

GOOD_SHA = ("7e768bc7814d4958e7be9a12b1440174d8652"
            "cc116ffbb501ca626b99c77e1fd")
BAD_SHA = ("0b6c9c8fe8b2881d28a919155641931cd3899f"
           "6d4d02682ff9fdf0ae779ac264")
WARN_SHA = ("88bd67a5969a5246bc300f6b2eb6caa64c7c0ab"
            "48f89a83d76bf70e1001acc16")
COMPILE_SHA = ("fc309a40497ba9c94294c70e5a5ab2a982ac"
               "881e9751635f922ead46349f0762")
AT_SHA = ("9a68ecb0bc9d9ea87202c08ea5465e469e1d1d31"
          "cc07db88b3bcfda112a802e6")
SVG_SHA = ("b3ebd446d1af44977cceaa3e506f4d51f57241b"
           "efef06a1a39489c926f1f8314")
CHAPTERS_SHA = ("a299da3e87e3f33ef969ee6bd000303b756"
                "28c01dd7b48f3874d94837ef60e61")
MANIFEST_SHA = ("5a5784511771d10dc192ddad8731c719dfa"
                "cbd036d1f7a83547e83d4fa92c34f")
PNG_SHA = ("0455e648a8b731ae8b928355b0cfcb07e4852b5"
           "b317319c08f8776f30321313d")


def palette():
    return [{"id": "red", "label": "coat red",
             "colour": "#b03040"},
            {"id": "gold", "label": "lamp gold",
             "colour": "#f2c230"},
            {"id": "sky", "label": "dawn sky",
             "colour": "#87ceeb"},
            {"id": "paper", "label": "warm paper",
             "colour": "#f4ead8"}]


def sprites():
    colours = {".": None, "R": "#b03040",
               "G": "#f2c230", "S": "#87ceeb",
               "P": "#f4ead8"}

    def sprite(sid, label, pattern, noise):
        rows = []
        for prow in pattern:
            for _ in range(3):
                row = []
                for ch in prow:
                    row += [colours[ch]] * 3
                rows.append(list(row))
        for y, x, colour in noise:
            rows[y][x] = colour
        return {"id": sid, "label": label, "cell": 3,
                "hold_s": 4.0, "rows": rows}
    return [
        sprite("hero", "hero idle",
               ["..RR..", ".RGGR.", "..SS..", "PP..PP"],
               [(0, 6, "#f2c230"), (3, 3, "#87ceeb"),
                (6, 6, "#b03040")]),
        sprite("hero2", "hero blink",
               ["..SS..", ".SRRS.", "..GG..", "P....P"],
               [(0, 6, "#b03040"), (3, 3, "#f2c230"),
                (9, 0, "#87ceeb")])]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "native grid snapped clean"},
            {"start_s": 4, "end_s": 8,
             "text": "palette locked and measured"}]


def bundle(**over):
    data = {"board": {"name": "sprite-demo"},
            "licence": "contract-only",
            "title": "sprite-demo",
            "sprites": sprites(),
            "duration_s": 8.0, "captions": captions(),
            "palette": palette(), "status": "completed",
            "accepted": []}
    data.update(over)
    try:
        data["rendered"] = gridforge.gridforge_compile(
            data["title"], data["sprites"],
            data["duration_s"],
            captions=data["captions"],
            palette=data["palette"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class GridforgeCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return gridforge.gridforge_compile(
            "sprite-demo", sprites(), 8.0,
            captions=captions(), palette=palette(), **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["sprites"], 2)
        self.assertEqual(st["native_cells"], 48)
        self.assertEqual(st["opaque_cells"], 22)
        self.assertEqual(st["source_pixels"], 432)
        self.assertEqual(st["cells"], [3])
        self.assertEqual(st["snap_error"], 0.013889)
        self.assertEqual(st["off_grid_energy"], 0.013889)
        self.assertEqual(st["max_cell_error"], 0.111111)
        self.assertEqual(
            st["mean_quantise_distance"], 0.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(
            out["sprites"][0]["quantised"][0],
            [None, None, "red", "red", None, None])

    def test_at_sprite_and_range(self):
        args = ("sprite-demo", sprites(), 8.0)
        kw = {"captions": captions(),
              "palette": palette()}
        at = gridforge.gridforge_at(*args, 6.0, **kw)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["sprite"], "hero2")
        self.assertEqual(at["cell"], 3)
        self.assertEqual(at["native"], [6, 4])
        self.assertEqual(at["progress"], 0.5)
        self.assertEqual(
            gridforge.gridforge_at(*args, 8.0, **kw)
            ["sprite"], "hero2")
        for bad_t in (-0.1, 8.1, 99.0):
            with self.assertRaises(ValueError):
                gridforge.gridforge_at(*args, bad_t, **kw)

    def test_svg_chapters_manifest_hashes(self):
        args = ("sprite-demo", sprites(), 8.0)
        kw = {"captions": captions(),
              "palette": palette()}
        self.assertEqual(
            text_sha(gridforge.gridforge_svg_text(
                *args, **kw)), SVG_SHA)
        self.assertEqual(
            text_sha(gridforge.gridforge_chapters_text(
                *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(
            text_sha(gridforge.gridforge_manifest_text(
                *args, **kw)), MANIFEST_SHA)

    def test_png_bytes_hash(self):
        data = gridforge.gridforge_png_bytes(
            "sprite-demo", sprites(), 8.0,
            captions=captions(), palette=palette())
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), PNG_SHA)

    def test_detected_cell(self):
        odd = sprites()
        for sprite in odd:
            sprite.pop("cell")
        out = gridforge.gridforge_compile(
            "sprite-demo", odd, 8.0,
            captions=captions(), palette=palette())
        self.assertEqual(out["stats"]["cells"], [3])
        self.assertEqual(out["stats"]["detected_cells"],
                         ["hero", "hero2"])

    def test_centre_snap_and_alpha_threshold(self):
        dot = [{"id": "dot", "label": "dot", "cell": 3,
                "snap": "centre", "hold_s": 8.0,
                "rows": [["#b03040"] * 3,
                         ["#b03040", "#87ceeb",
                          "#b03040"],
                         ["#b03040"] * 3]}]
        out = gridforge.gridforge_compile(
            "dot", dot, 8.0, captions=captions(),
            palette=palette())
        self.assertEqual(
            out["sprites"][0]["quantised"], [["sky"]])
        dot[0]["rows"] = [[None] * 3 for _ in range(3)]
        out = gridforge.gridforge_compile(
            "dot", dot, 8.0, captions=captions(),
            palette=palette())
        self.assertEqual(out["stats"]["opaque_cells"], 0)
        self.assertEqual(out["stats"]["empty_sprites"],
                         ["dot"])

    def test_dither_accounting(self):
        wash = [{"id": "wash", "label": "wash",
                 "cell": 1, "hold_s": 8.0,
                 "rows": [["#c85050"] * 6
                          for _ in range(4)]}]
        plain = gridforge.gridforge_compile(
            "wash", wash, 8.0, captions=captions(),
            palette=palette())
        dithered = gridforge.gridforge_compile(
            "wash", wash, 8.0, captions=captions(),
            palette=palette(), dither=True)
        self.assertEqual(
            plain["stats"]["dithered_cells"], 0)
        self.assertGreater(
            dithered["stats"]["dithered_cells"], 0)
        self.assertGreater(
            dithered["stats"]["mean_quantise_distance"],
            0)

    def test_title_required(self):
        with self.assertRaises(ValueError):
            gridforge.gridforge_compile(
                "", sprites(), 8.0)

    def test_bad_caps(self):
        with self.assertRaises(ValueError):
            gridforge.gridforge_compile(
                "x", sprites(), 0)
        with self.assertRaises(ValueError):
            gridforge.gridforge_compile(
                "x", sprites(), 8.0, max_snap_error=2)

    def test_zero_cell_and_bad_colour_raise(self):
        odd = sprites()
        odd[0] = dict(odd[0], cell=0)
        with self.assertRaises(ValueError):
            gridforge.gridforge_compile(
                "x", odd, 8.0, palette=palette())
        with self.assertRaises(ValueError):
            gridforge.gridforge_compile(
                "x", sprites(), 8.0,
                palette=[{"id": "a",
                          "colour": "red-ish"}])


class GridforgeGateTests(unittest.TestCase):
    def test_good_report(self):
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(bundle()))
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)

    def test_bad_report_two_errors(self):
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(licence="MIT", captions=[])))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"gridforge-licence",
             "gridforge-caption-coverage"})

    def test_warn_report_unlabelled(self):
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(bundle(
                sprites=[dict(x, label="")
                         for x in sprites()],
                palette=[dict(x, label="")
                         for x in palette()])))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["by_code"],
                         {"gridforge-unlabelled": 1})

    def test_board_undeclared_blocks(self):
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(bundle(board={})))
        self.assertIn("gridforge-board-undeclared",
                      report["by_code"])

    def test_no_sprites_blocks(self):
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(bundle(sprites=[])))
        self.assertIn("gridforge-no-sprites",
                      report["by_code"])

    def test_duplicate_and_caption_block(self):
        dup = sprites()
        dup[1] = dict(dup[1], id="hero")
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(sprites=dup, captions=[])))
        self.assertIn("gridforge-duplicate-id",
                      report["by_code"])
        self.assertIn("gridforge-caption-coverage",
                      report["by_code"])

    def test_unknown_snap_and_no_palette_block(self):
        odd = sprites()
        odd[0] = dict(odd[0], snap="median-ish")
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(sprites=odd, palette=[])))
        self.assertIn("gridforge-unknown-snap",
                      report["by_code"])
        self.assertIn("gridforge-no-palette",
                      report["by_code"])

    def test_snap_and_quantise_block(self):
        checker = sprites()
        for sprite in checker:
            sprite["rows"] = [
                ["#b03040" if (x + y) % 2 else "#87ceeb"
                 for x in range(18)] for y in range(12)]
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(sprites=checker)))
        self.assertIn("gridforge-snap-error",
                      report["by_code"])
        green = sprites()
        for sprite in green:
            sprite["rows"] = [["#00ff00"] * 18
                              for _ in range(12)]
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(sprites=green)))
        self.assertIn("gridforge-quantise-distance",
                      report["by_code"])

    def test_timeline_outside_blocks(self):
        odd = sprites()
        odd[1] = dict(odd[1], hold_s=9.0)
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(sprites=odd)))
        self.assertIn("gridforge-timeline-outside",
                      report["by_code"])

    def test_detected_and_nondivisible_warn(self):
        odd = sprites()
        for sprite in odd:
            sprite.pop("cell")
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(sprites=odd)))
        self.assertTrue(report["ok"])
        self.assertIn("gridforge-detected-cell",
                      report["by_code"])
        wide = sprites()
        wide[0]["rows"] = [
            row + ["#b03040"] for row in wide[0]["rows"]]
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(sprites=wide)))
        self.assertIn("gridforge-non-divisible",
                      report["by_code"])

    def test_semi_and_unused_warn(self):
        odd = sprites()
        odd[0]["rows"][0][6] = [176, 48, 64, 100]
        pal = palette()
        pal.append({"id": "mint", "label": "mint",
                    "colour": "#3e9b4f"})
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(sprites=odd, palette=pal)))
        self.assertTrue(report["ok"])
        self.assertIn("gridforge-semi-alpha",
                      report["by_code"])
        self.assertIn("gridforge-unused-palette",
                      report["by_code"])

    def test_tampered_rendered_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(data))
        self.assertIn("gridforge-rendered-mismatch",
                      report["by_code"])

    def test_failed_status_blocks(self):
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(
                bundle(status="failed")))
        self.assertIn("gridforge-output-failed",
                      report["by_code"])

    def test_accepted_waiver_needs_reason(self):
        data = bundle(licence="MIT")
        data["accepted"] = [
            {"code": "gridforge-licence",
             "reason": "owner reviewed"}]
        report = gridforge.gridforge_report(
            gridforge.gridforge_plan(data))
        self.assertNotIn("gridforge-licence",
                         report["by_code"])

    def test_coverage_seven_guarantees(self):
        cov = gridforge.gridforge_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)

    def test_text_first_line(self):
        text = gridforge.gridforge_text(
            gridforge.gridforge_plan(bundle()))
        self.assertIn("gridforge", text.splitlines()[0])
        self.assertIn("SHIPS", text)


class GridforgeHandlerTests(unittest.TestCase):
    def test_handler_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = gridforge.HANDLERS["film.gridforge"](data)
        self.assertEqual(out["capability"],
                         "film.gridforge")
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)

    def test_handler_declared_mode(self):
        out = gridforge.HANDLERS["film.gridforge"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["ok"])

    def test_handler_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            gridforge.HANDLERS["film.gridforge"](
                "not-a-dict")

    def test_demo_file_hash(self):
        with open("examples/gridforge_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 253)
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
            report_sha(demo["gridforge_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["gridforge_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["gridforge_failure"]),
            BAD_SHA)


class GridforgeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.gridforge",
                      gridforge.HANDLERS)
        self.assertIn("film.gridforge", gridforge.INFO)
        if "film.gridforge" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 269)
            plan = core.plan(
                "شبكة أصلية التقاط سبرايت "
                "gridforge native grid snap quantise")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.gridforge", ids)


if __name__ == "__main__":
    unittest.main()
