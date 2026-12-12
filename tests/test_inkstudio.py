"""اختبارات بوابة film.inkstudio (خلايا استوديو
الحبر وقشر البصل والتصدير، run 117).

خلايا وتعليقات إثبات القلم الحي نفسها (عرض
فجر: خلفيات محتجزة وخطوات أمامية بمؤلفين)؛
قاموس التقرير وهاشاته وSVG والفصول والبيان
معاد إنتاجها حرفيًا: حقائق الجيدة ac0044da…
والسيئة 14b841d6… (خطآ ترخيص وخارج)
والتحذيرية b5ce8d92… (خلايا بلا عناوين).
PNG الخام 8bb67133… وورقة القلم المنشورة
مركّبة (1100×856، 68c2b0e0…).
"""
import hashlib
import json
import unittest

from white_rose import core, inkstudio

PEN_GOOD_SHA = ("90a62b97b7220ac2b1ceb819e46ffaea"
                "130a79bf6c4bf83408ce86e92390ec32")
PEN_BAD_SHA = ("db00634e7a5e3b5bfa9eae2126879035"
               "84e4cd7bd7e51a91f11d44868553b3d0")
PEN_WARN_SHA = ("a209c069bf80b2d9f6074d3dda04c665"
                "e10fda7dfb861efd1b0c386f8a4d65a7")
PEN_COMPILE_SHA = ("ac0044dac79d535b9e647cc146a23b"
                   "c53ed8aa922cbfccf27b81fafb4b67571a")
PEN_BAD_FACTS_SHA = ("14b841d63eb5922a8171185c454e4"
                     "755ba35f9a5ba8e10d5fe9ccfa90ece8a9d")
PEN_WARN_FACTS_SHA = ("b5ce8d924818e92b3c277858965b8"
                      "c1ab31b6e20233f0a3ec815943bb94f47c3")
PEN_SVG_SHA = ("ba69885e49ff78a978282457f3e04e258"
               "1f92d3071a4728acfe7ce68aff5dba3")
PEN_CHAPTERS_SHA = ("730ff4de56ffb0880a9757a16d8258"
                    "07f2ce2ed230052827c2c7a72cfdeb86be")
PEN_MANIFEST_SHA = ("0cf0bd4e72d1e140c5c97ce67235e08"
                    "6c142e0b13e9b33689342cb9d5685ccc8")
PNG_SHA = ("8bb6713310d1ff4492cb55bb60587cb1f4a6"
           "4225e54893eb62ce2447a9b9b0e3")


def cels():
    rows = []
    for i in range(8):
        if i % 2 == 0:
            rows.append(
                {"id": "b%d" % (i // 2 + 1),
                 "start_s": i, "end_s": i + 2,
                 "label": "background hold",
                 "layer": "background",
                 "author": "author-a"})
        rows.append(
            {"id": "f%d" % (i + 1), "start_s": i,
             "end_s": i + 1, "label": "foreground step",
             "layer": "foreground",
             "author": "author-a" if i % 2 == 0
             else "author-b"})
    return rows


def captions():
    return [{"start_s": i * 2, "end_s": i * 2 + 2,
             "text": "draw the next cel"}
            for i in range(4)]


KWARGS = ("fps", "width", "height", "onion_before",
          "onion_after", "onion_alpha", "formats",
          "captions")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo", "cels": cels(),
            "duration_s": 8.0, "fps": 12,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            inkstudio.inkstudio_compile(
                data["title"], data["cels"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS
                   if k in data})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_cels():
    rows = cels()
    rows[-1] = dict(rows[-1], end_s=9)
    return rows


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class InkstudioCompileTests(unittest.TestCase):
    def compile(self, rows=None, **kw):
        kw.setdefault("fps", 12)
        kw.setdefault("captions", captions())
        return inkstudio.inkstudio_compile(
            "dawn-demo", cels() if rows is None else rows,
            8.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["cels"], st["layers"], st["authors"],
             st["frames"], st["segments"]),
            (12, 2, 2, 96, 8))
        self.assertEqual(st["layer_counts"],
                         {"background": 4,
                          "foreground": 8})
        self.assertEqual(st["covered_s"], 8.0)
        self.assertEqual(st["onion_ghosts"], 28)
        self.assertEqual(st["onion_max_alpha"], 0.35)
        self.assertEqual(st["gap_s"], 0.0)
        self.assertEqual(st["hold_max_s"], 2.0)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_exports(self):
        exports = self.compile()["exports"]
        self.assertEqual(exports["gif"]["delays_cs"],
                         [100] * 8)
        self.assertEqual(exports["gif"]["drift_s"], 0.0)
        self.assertEqual(exports["apng"]["delays"],
                         [[1, 1]] * 8)
        self.assertEqual(exports["mp4"]["frames"], 96)
        self.assertEqual(exports["webm"]["est_bytes"],
                         exports["mp4"]["est_bytes"])
        self.assertEqual(exports["pngseq"]["files"], 96)
        self.assertEqual(exports["pngseq"]["first"],
                         "dawn-demo_0000.png")
        self.assertEqual(exports["pngseq"]["last"],
                         "dawn-demo_0095.png")

    def test_at_stack_and_ghosts(self):
        hit = inkstudio.inkstudio_at(
            "dawn-demo", cels(), 8.0, 2.5, fps=12)
        self.assertEqual(hit["cels"], ["b2", "f3"])
        self.assertEqual(hit["layers"],
                         ["background", "foreground"])
        self.assertFalse(hit["gap"])
        ghosts = hit["ghosts"]["f3"]
        self.assertEqual([g["cel"] for g in ghosts],
                         ["f2", "f1", "f4"])
        self.assertEqual([g["alpha"] for g in ghosts],
                         [0.35, 0.21, 0.35])
        self.assertEqual(ghosts[0]["tint"], "#e5484d")
        self.assertEqual(ghosts[2]["tint"], "#3e9b4f")

    def test_at_out_of_range(self):
        for bad_t in (8.0, -1.0):
            with self.assertRaises(ValueError):
                inkstudio.inkstudio_at(
                    "dawn-demo", cels(), 8.0, bad_t,
                    fps=12)

    def test_author_conflict_and_overlap(self):
        rows = cels()
        rows.append({"id": "fx", "start_s": 0,
                     "end_s": 1, "label": "clash",
                     "layer": "foreground",
                     "author": "author-b"})
        req = self.compile(rows)
        self.assertEqual(
            req["stats"]["author_conflicts"], ["f1/fx"])
        rows[-1] = dict(rows[-1], author="author-a")
        req = self.compile(rows)
        self.assertEqual(req["stats"]["overlaps"],
                         ["f1/fx"])
        self.assertEqual(
            req["stats"]["author_conflicts"], [])

    def test_gif_clamp_and_drift(self):
        rows = [{"id": "c%d" % i, "start_s": i * 0.01,
                 "end_s": i * 0.01 + 0.01,
                 "label": "fast", "layer": "foreground",
                 "author": "author-a" if i % 2
                 else "author-b"}
                for i in range(4)]
        req = inkstudio.inkstudio_compile(
            "x", rows, 0.04, fps=100, formats=("gif",))
        self.assertEqual(req["exports"]["gif"]
                         ["delays_cs"], [2] * 4)
        self.assertEqual(req["stats"]["gif_clamped"], 4)
        self.assertEqual(req["stats"]["gif_drift_s"],
                         0.04)

    def test_gap_and_long_hold(self):
        rows = [{"id": "only", "start_s": 0,
                 "end_s": 3, "label": "still",
                 "layer": "background",
                 "author": "author-a"}]
        req = inkstudio.inkstudio_compile(
            "x", rows, 8.0, fps=12)
        self.assertEqual(req["stats"]["gap_s"], 5.0)
        self.assertEqual(req["stats"]["long_holds"],
                         ["only"])
        hit = inkstudio.inkstudio_at(
            "x", rows, 8.0, 6.0, fps=12)
        self.assertTrue(hit["gap"])
        self.assertEqual(hit["cels"], [])

    def test_onion_counts_and_alpha(self):
        req = self.compile(onion_before=0,
                           onion_after=0)
        self.assertEqual(req["stats"]["onion_ghosts"],
                         0)
        req = self.compile(onion_before=1,
                           onion_after=2,
                           onion_alpha=0.5)
        ghosts = req["ghosts"]["f4"]
        self.assertEqual(
            [(g["cel"], g["side"], g["alpha"])
             for g in ghosts],
            [("f3", "prev", 0.5), ("f5", "next", 0.5),
             ("f6", "next", 0.3)])

    def test_format_subset_dedupe_and_slug(self):
        req = inkstudio.inkstudio_compile(
            "my film!", cels(), 8.0, fps=12,
            formats=["GIF", "gif", "pngseq"])
        self.assertEqual(req["formats"],
                         ["gif", "pngseq"])
        self.assertEqual(req["exports"]["pngseq"]
                         ["first"], "my_film__0000.png")
        req = self.compile(formats=[])
        self.assertTrue(req["stats"]["no_formats"])
        self.assertEqual(req["exports"], {})

    def test_empty_and_order_stats(self):
        req = self.compile([], captions=[])
        self.assertTrue(req["stats"]["no_cels"])
        self.assertEqual(req["stats"]["gap_s"], 8.0)
        rows = cels()
        rows[1] = dict(rows[1], id="b1")
        rows[2], rows[3] = rows[3], rows[2]
        st = self.compile(rows)["stats"]
        self.assertEqual(st["duplicate_ids"], ["b1"])
        self.assertGreaterEqual(st["out_of_order"], 1)

    def test_invalid_inputs(self):
        base = cels()[0]
        cases = [
            (("", cels(), 8.0), {}),
            (("t", cels(), 0), {}),
            (("t", "nope", 8.0), {}),
            (("t", [{"start_s": 0, "end_s": 1}], 8.0),
             {}),
            (("t", [dict(base, end_s=0)], 8.0), {}),
            (("t", [dict(base, layer="")], 8.0), {}),
            (("t", [dict(base, author="")], 8.0), {}),
            (("t", [dict(base, start_s="0")], 8.0), {}),
            (("t", cels(), 8.0), {"formats": ("tiff",)}),
            (("t", cels(), 8.0), {"formats": "gif"}),
            (("t", cels(), 8.0), {"onion_alpha": 0}),
            (("t", cels(), 8.0), {"onion_before": 9}),
            (("t", cels(), 8.0), {"onion_after": 1.5}),
            (("t", cels(), 8.0),
             {"captions": [{"start_s": 0,
                            "end_s": 99}]}),
            (("t", cels(), 8.0), {"fps": True}),
        ]
        for args, kw in cases:
            with self.assertRaises(ValueError):
                inkstudio.inkstudio_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"fps": 12, "captions": captions()}
        svg = inkstudio.inkstudio_svg_text(
            "dawn-demo", cels(), 8.0, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        self.assertIn("f1 author-a", svg)
        chapters = inkstudio.inkstudio_chapters_text(
            "dawn-demo", cels(), 8.0, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertEqual(chapters.count("\n"), 12)
        self.assertIn("f8 7.000..8.000", chapters)
        manifest = inkstudio.inkstudio_manifest_text(
            "dawn-demo", cels(), 8.0, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertIn("export gif", manifest)
        png = inkstudio.inkstudio_png_bytes(
            "dawn-demo", cels(), 8.0, **kw)
        self.assertEqual(hashlib.sha256(png)
                         .hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class InkstudioGateTests(unittest.TestCase):
    def report(self, **over):
        return inkstudio.inkstudio_report(
            inkstudio.inkstudio_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["inkstudio_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        report = self.report(licence="GPL-3.0",
                             cels=bad_cels())
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("inkstudio-licence", codes)
        self.assertIn("inkstudio-cel-outside", codes)

    def test_warn_pen_sha(self):
        rows = [dict(c, label="") for c in cels()]
        report = self.report(cels=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(report["findings"][0]["code"],
                         "inkstudio-unlabelled")

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("inkstudio-board-undeclared",
                      codes)
        self.assertIn("inkstudio-status-unknown", codes)
        self.assertIn("inkstudio-output-failed",
                      self.codes(status="failed"))

    def test_no_cels_and_duplicate(self):
        self.assertIn("inkstudio-no-cels",
                      self.codes(cels=[]))
        rows = cels()
        rows[1] = dict(rows[1], id="b1")
        self.assertIn("inkstudio-duplicate-id",
                      self.codes(cels=rows))

    def test_conflict_formats_caption_errors(self):
        rows = cels()
        rows.append({"id": "fx", "start_s": 0,
                     "end_s": 1, "label": "clash",
                     "layer": "foreground",
                     "author": "author-b"})
        self.assertIn("inkstudio-author-conflict",
                      self.codes(cels=rows))
        self.assertIn("inkstudio-no-formats",
                      self.codes(formats=[]))
        self.assertIn("inkstudio-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "inkstudio-invalid-input",
            self.codes(cels=[{"start_s": 0}]))

    def test_warnings_gap_overlap_long(self):
        rows = [{"id": "only", "start_s": 0,
                 "end_s": 3, "label": "still",
                 "layer": "background",
                 "author": "author-a"},
                {"id": "over", "start_s": 1,
                 "end_s": 2, "label": "over",
                 "layer": "background",
                 "author": "author-a"}]
        codes = self.codes(cels=rows)
        self.assertIn("inkstudio-gap", codes)
        self.assertIn("inkstudio-overlap", codes)
        self.assertIn("inkstudio-long-hold", codes)
        self.assertIn("inkstudio-single-author", codes)

    def test_warnings_onion_and_single_layer(self):
        codes = self.codes(onion_alpha=0.8)
        self.assertIn("inkstudio-onion-alpha", codes)
        rows = cels() + [
            {"id": "solo", "start_s": 0, "end_s": 1,
             "label": "solo", "layer": "fx",
             "author": "author-b"}]
        self.assertIn("inkstudio-single-cel-layer",
                      self.codes(cels=rows))

    def test_warnings_gif_clamp_drift(self):
        rows = [{"id": "c%d" % i, "start_s": i * 0.01,
                 "end_s": i * 0.01 + 0.01,
                 "label": "fast", "layer": "foreground",
                 "author": "author-a" if i % 2
                 else "author-b"}
                for i in range(20)]
        codes = self.codes(
            cels=rows, duration_s=0.2, fps=100,
            formats=["gif"],
            captions=[{"start_s": 0, "end_s": 0.2,
                       "text": "fast"}])
        self.assertIn("inkstudio-gif-clamp", codes)
        self.assertIn("inkstudio-gif-drift", codes)

    def test_warnings_caption_order_dup_start(self):
        caps = captions() + [
            {"start_s": 0, "end_s": 1,
             "text": "one two three four five six"}]
        self.assertIn("inkstudio-fast-caption",
                      self.codes(captions=caps))
        rows = cels()
        rows[2], rows[3] = rows[3], rows[2]
        rows.append(dict(rows[1], id="extra"))
        codes = self.codes(cels=rows)
        self.assertIn("inkstudio-out-of-order", codes)
        self.assertIn("inkstudio-duplicate-start",
                      codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = inkstudio.inkstudio_report(
            inkstudio.inkstudio_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("inkstudio-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(c, label="") for c in cels()]
        report = self.report(
            cels=rows,
            accepted=[{"code": "inkstudio-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["inkstudio-unlabelled"])
        codes = self.codes(
            cels=rows,
            accepted=[{"code": "inkstudio-unlabelled"}])
        self.assertIn("inkstudio-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            inkstudio.inkstudio_check(
                {"kind": "cursorloop"})
        cov = inkstudio.inkstudio_coverage()
        self.assertEqual((cov["total"],
                          cov["enforced"]), (7, 7))
        self.assertEqual(cov["guarantees"],
                         ["declared", "tracked",
                          "celled", "studio",
                          "exported", "captioned",
                          "rendered"])
        text = inkstudio.inkstudio_text(
            inkstudio.inkstudio_plan(bundle()))
        self.assertIn("SHIPS", text)


class InkstudioHandlerTests(unittest.TestCase):
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = inkstudio.HANDLERS["film.inkstudio"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["inkstudio_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = inkstudio.HANDLERS["film.inkstudio"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.inkstudio")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            inkstudio.HANDLERS["film.inkstudio"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/inkstudio_demo.json",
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
            report_sha(demo["inkstudio_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["inkstudio_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["inkstudio_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(demo["inkstudio_failure"]
                         ["errors"], 2)



class InkstudioRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 343)
        self.assertIn("film.inkstudio", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "خلايا حبر قشر بصل تصدير طبقة مؤلف inkstudio cel onion export gif apng")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.inkstudio", ids)


if __name__ == "__main__":
    unittest.main()
