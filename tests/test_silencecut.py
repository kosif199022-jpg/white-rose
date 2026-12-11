"""اختبارات بوابة film.silencecut (قصّ الوقفات
الصامتة، run 111).

فترات وتعليقات إثبات القلم الحي نفسها (عرض فجر:
تفكير ونَفَس ووقفة قصيرة وتحميل)؛ قاموس التقرير
وهاشاته وSVG والفصول والبيان معاد إنتاجها حرفيًا:
الجيدة a2e221ec… (تجميع 437d2f06…) والسيئة
63159f66… (خطآن وتحذير) والتحذيرية adc8aef2…
(فترات بلا عناوين). PNG الخام 074addf3… وورقة
القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, silencecut

PEN_GOOD_SHA = ("a2e221ec1902e0d68c683340baeed19cb"
                "364a11b82be658495b6a47efb3509d7")
PEN_BAD_SHA = ("63159f663df1f541f750788a23fe159446"
               "34f9139b14df0f3bdf651968c5945b")
PEN_WARN_SHA = ("adc8aef2641cf7dc49d5e7060ed296e5ae"
                "dba755fb9f0aa3b1a58b42af744d20")
PEN_COMPILE_SHA = ("437d2f06f87078c15e339f6eb6a8d406"
                   "9ea705f860b9e463d6bd2b2947dd09cf")
PEN_BAD_FACTS_SHA = ("10a8ed429fdf60cd99e152cc934744626"
                     "48c0f13833549fa41b82f5249f3430e")
PEN_WARN_FACTS_SHA = ("1e191025b7961928690f690b80576927"
                      "f7f6ea01eb201d2168f20715f79ba739")
PEN_SVG_SHA = ("f4f7dfe60539476409569625fa317ae37c9"
               "9ec5aee0e4c2e845ab396b722bdc2")
PEN_CHAPTERS_SHA = ("a4abcd22623a49130345415c7d3600781"
                    "bb72e50ac0c32dc644654f15585c9f8")
PEN_MANIFEST_SHA = ("d75bffa0353ab52facc7b2d50a41d6f9c"
                    "7bf237c00f436204f1aaa63b03a19e0")
PNG_SHA = ("074addf30f101b6563c057b8c2f869c622d6263"
           "415176353e24568ba1d11792a")


def intervals():
    return [
        {"id": "p1", "label": "thinking", "start_s": 3,
         "end_s": 5, "peak_db": -52},
        {"id": "p2", "label": "breath", "start_s": 8,
         "end_s": 9.6, "peak_db": -49},
        {"id": "p3", "label": "beat", "start_s": 12,
         "end_s": 12.5, "peak_db": -47},
        {"id": "p4", "label": "loading", "start_s": 15,
         "end_s": 18, "peak_db": -55}]


def captions():
    return [
        {"start_s": 0, "end_s": 3,
         "text": "dawn over the harbour"},
        {"start_s": 5, "end_s": 8,
         "text": "we open the editor"},
        {"start_s": 9.6, "end_s": 12,
         "text": "the build starts"},
        {"start_s": 12.5, "end_s": 15,
         "text": "tests go green"},
        {"start_s": 18, "end_s": 20,
         "text": "ship the film"}]


KWARGS = ("fps", "threshold_s", "keep_pad_s",
          "min_kept_s", "max_cut_fraction", "captions")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "intervals": intervals(),
            "duration_s": 20.0, "fps": 30,
            "threshold_s": 0.8, "keep_pad_s": 0.35,
            "min_kept_s": 0.4, "max_cut_fraction": 0.6,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            silencecut.silencecut_compile(
                data["title"], data["intervals"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_intervals():
    rows = intervals()
    rows[3] = dict(rows[3], end_s=21)
    return rows


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SilencecutCompileTests(unittest.TestCase):
    def compile(self, rows=None, **kw):
        kw.setdefault("captions", captions())
        return silencecut.silencecut_compile(
            "dawn-demo",
            intervals() if rows is None else rows,
            20.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        req = self.compile()
        st = req["stats"]
        self.assertEqual(
            (st["intervals"], st["pauses"], st["cuts"],
             st["kept_segments"]),
            (4, 4, 3, 4))
        self.assertEqual(st["removed_s"], 5.55)
        self.assertEqual(st["output_duration_s"], 14.45)
        self.assertEqual(st["cut_fraction"], 0.2775)
        self.assertEqual(st["speedup"], 1.384083)
        self.assertEqual(st["max_saved_s"], 2.65)
        self.assertEqual(st["mean_saved_s"], 1.85)
        self.assertEqual(st["longest_kept_pause_s"], 0.5)
        self.assertEqual(st["caption_coverage"], 0.892734)
        self.assertFalse(req["derived_from_energy"])

    def test_at_source_kept(self):
        hit = silencecut.silencecut_at(
            "dawn-demo", intervals(), 20.0, 6.0,
            captions=captions())
        self.assertEqual(hit["output_s"], 4.35)
        self.assertTrue(hit["kept"])
        self.assertEqual(hit["segment_id"], "keep-2")
        self.assertIsNone(hit["cut_id"])

    def test_at_inside_cut(self):
        hit = silencecut.silencecut_at(
            "dawn-demo", intervals(), 20.0, 4.0,
            captions=captions())
        self.assertEqual(hit["output_s"], 3.175)
        self.assertFalse(hit["kept"])
        self.assertIsNone(hit["segment_id"])
        self.assertEqual(hit["cut_id"], "cut-1")

    def test_at_output_direction(self):
        hit = silencecut.silencecut_at(
            "dawn-demo", intervals(), 20.0, 4.35,
            direction="output", captions=captions())
        self.assertEqual(hit["source_s"], 6.0)
        self.assertTrue(hit["kept"])
        self.assertEqual(hit["segment_id"], "keep-2")

    def test_at_out_of_range(self):
        for bad_t, direction in [(-1.0, "source"),
                                 (20.0, "source"),
                                 (14.45, "output"),
                                 (99.0, "output")]:
            with self.assertRaises(ValueError):
                silencecut.silencecut_at(
                    "dawn-demo", intervals(), 20.0,
                    bad_t, direction=direction)
        with self.assertRaises(ValueError):
            silencecut.silencecut_at(
                "dawn-demo", intervals(), 20.0, 1.0,
                direction="sideways")

    def test_energy_derived_intervals(self):
        samples = [-20] * 4 + [-52] * 6 + [-20] * 10
        req = silencecut.silencecut_compile(
            "t", [], 10.0, energy_samples=samples,
            energy_step_s=0.5,
            captions=[{"start_s": 0, "end_s": 10,
                       "text": "all"}])
        self.assertTrue(req["derived_from_energy"])
        self.assertEqual(req["intervals"][0]["id"],
                         "energy-1")
        self.assertEqual(
            (req["intervals"][0]["start_s"],
             req["intervals"][0]["end_s"]),
            (2.0, 5.0))
        self.assertEqual(req["stats"]["removed_s"], 2.65)
        self.assertEqual(
            req["stats"]["output_duration_s"], 7.35)

    def test_tiny_kept_merges(self):
        rows = [{"id": "a", "label": "a", "start_s": 2,
                 "end_s": 4},
                {"id": "b", "label": "b", "start_s": 4.2,
                 "end_s": 6.2}]
        req = silencecut.silencecut_compile(
            "t", rows, 10.0, min_kept_s=0.8,
            captions=[{"start_s": 0, "end_s": 10,
                       "text": "all"}])
        self.assertEqual(req["stats"]["merged_tiny"], 1)
        self.assertEqual(len(req["cuts"]), 1)
        self.assertEqual(req["cuts"][0]["pause_ids"],
                         ["b"])
        self.assertEqual(req["stats"]["kept_segments"], 2)

    def test_caption_drop_and_clamp(self):
        caps = [{"start_s": 3.5, "end_s": 4.5,
                 "text": "inside cut words"},
                {"start_s": 2, "end_s": 6,
                 "text": "straddling caption here"},
                {"start_s": 18, "end_s": 20,
                 "text": "ship the film"}]
        req = self.compile(captions=caps)
        st = req["stats"]
        self.assertEqual(st["captions_dropped"],
                         ["inside cut words"])
        self.assertEqual(st["captions_clamped"],
                         ["straddling caption here"])
        remapped = req["remapped_captions"][0]
        self.assertEqual(
            (remapped["output_start_s"],
             remapped["output_end_s"], remapped["clamped"]),
            (2.0, 4.35, True))

    def test_edge_pauses_full_pad(self):
        rows = [{"id": "s", "label": "s", "start_s": 0,
                 "end_s": 2},
                {"id": "e", "label": "e", "start_s": 8,
                 "end_s": 10}]
        req = silencecut.silencecut_compile(
            "t", rows, 10.0,
            captions=[{"start_s": 2, "end_s": 8,
                       "text": "mid"}])
        self.assertEqual(
            [(c["source_start_s"], c["source_end_s"])
             for c in req["cuts"]],
            [(0.0, 1.65), (8.35, 10.0)])
        self.assertEqual(req["kept"][0]["duration_s"], 6.7)

    def test_overlap_merge_and_long_kept(self):
        rows = [{"id": "a", "label": "", "start_s": 2,
                 "end_s": 4},
                {"id": "b", "label": "b", "start_s": 3.5,
                 "end_s": 5},
                {"id": "c", "label": "c", "start_s": 7,
                 "end_s": 7.7}]
        req = silencecut.silencecut_compile(
            "t", rows, 10.0,
            captions=[{"start_s": 0, "end_s": 10,
                       "text": "all"}])
        self.assertEqual(req["pauses"][0]["ids"],
                         ["a", "b"])
        self.assertEqual(req["pauses"][0]["label"], "b")
        self.assertEqual(req["pauses"][0]["duration_s"],
                         3.0)
        self.assertEqual(req["stats"]["long_pauses_kept"],
                         ["c"])
        self.assertEqual(
            req["stats"]["longest_kept_pause_s"], 0.7)

    def test_duplicate_and_order_stats(self):
        rows = intervals()
        rows.append(dict(rows[0]))
        st = self.compile(rows)["stats"]
        self.assertEqual(st["duplicate_ids"], ["p1"])
        self.assertGreaterEqual(st["duplicate_starts"], 1)
        self.assertGreaterEqual(st["out_of_order"], 1)

    def test_invalid_inputs(self):
        for args, kw in [
                (("", intervals(), 20.0), {}),
                (("t", intervals(), 0), {}),
                (("t", "nope", 20.0), {}),
                (("t", [{"start_s": 5, "end_s": 5}], 20.0),
                 {}),
                (("t", intervals(), 20.0),
                 {"keep_pad_s": 0.8}),
                (("t", intervals(), 20.0),
                 {"max_cut_fraction": 0}),
                (("t", intervals(), 20.0),
                 {"max_cut_fraction": 1.5}),
                (("t", intervals(), 20.0),
                 {"captions": [{"start_s": 0,
                                "end_s": 99,
                                "text": "x"}]}),
                (("t", [], 20.0),
                 {"energy_samples": ["loud"]})]:
            with self.assertRaises(ValueError):
                silencecut.silencecut_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"captions": captions()}
        svg = silencecut.silencecut_svg_text(
            "dawn-demo", intervals(), 20.0, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = silencecut.silencecut_chapters_text(
            "dawn-demo", intervals(), 20.0, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = silencecut.silencecut_manifest_text(
            "dawn-demo", intervals(), 20.0, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = silencecut.silencecut_png_bytes(
            "dawn-demo", intervals(), 20.0, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class SilencecutGateTests(unittest.TestCase):
    def report(self, **over):
        return silencecut.silencecut_report(
            silencecut.silencecut_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["silencecut_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        report = self.report(licence="MIT",
                             intervals=bad_intervals())
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("silencecut-licence", codes)
        self.assertIn("silencecut-interval-outside",
                      codes)
        self.assertIn("silencecut-caption-dropped",
                      codes)

    def test_warn_pen_sha(self):
        rows = [dict(r, label="") for r in intervals()]
        report = self.report(intervals=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_WARN_SHA)

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("silencecut-board-undeclared",
                      codes)
        self.assertIn("silencecut-status-unknown", codes)
        self.assertIn("silencecut-output-failed",
                      self.codes(status="failed"))

    def test_no_intervals_and_no_kept(self):
        self.assertIn("silencecut-no-intervals",
                      self.codes(intervals=[]))
        codes = self.codes(
            intervals=[{"id": "all", "label": "all",
                        "start_s": 0, "end_s": 20}],
            keep_pad_s=0, captions=[])
        self.assertIn("silencecut-no-kept", codes)

    def test_duplicate_id_blocks(self):
        rows = intervals()
        rows[1] = dict(rows[1], id="p1")
        self.assertIn("silencecut-duplicate-id",
                      self.codes(intervals=rows))

    def test_cut_fraction_and_caption_coverage(self):
        self.assertIn("silencecut-cut-fraction",
                      self.codes(max_cut_fraction=0.1))
        self.assertIn("silencecut-caption-coverage",
                      self.codes(captions=[]))

    def test_invalid_input_blocks(self):
        codes = self.codes(intervals=[{"start_s": 0}])
        self.assertIn("silencecut-invalid-input", codes)

    def test_warnings_drop_clamp_long(self):
        rows = intervals()
        rows[2] = dict(rows[2], end_s=12.7)
        caps = [{"start_s": 3.5, "end_s": 4.5,
                 "text": "inside cut words"},
                {"start_s": 2, "end_s": 6,
                 "text": "straddling caption here"},
                {"start_s": 18, "end_s": 20,
                 "text": "ship the film"}]
        codes = self.codes(intervals=rows, captions=caps)
        self.assertIn("silencecut-long-pause-kept", codes)
        self.assertIn("silencecut-caption-dropped", codes)
        self.assertIn("silencecut-caption-clamped", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = silencecut.silencecut_report(
            silencecut.silencecut_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("silencecut-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(r, label="") for r in intervals()]
        report = self.report(
            intervals=rows,
            accepted=[{"code": "silencecut-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["silencecut-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(r, label="") for r in intervals()]
        codes = self.codes(
            intervals=rows,
            accepted=[{"code": "silencecut-unlabelled"}])
        self.assertIn("silencecut-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            silencecut.silencecut_check({"kind": "camkey"})
        cov = silencecut.silencecut_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(cov["guarantees"][2],
                         "detected")
        self.assertEqual(cov["guarantees"][3], "cut")
        text = silencecut.silencecut_text(
            silencecut.silencecut_plan(bundle()))
        self.assertIn("SHIPS", text)


class SilencecutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 254)
        self.assertIn("film.silencecut", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "وقفات صامتة إزالة الصمت قص الصمت حشوة "
            "محفوظة silencecut silent pause removal "
            "keep pad energy silence")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.silencecut", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = silencecut.HANDLERS["film.silencecut"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["silencecut_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = silencecut.HANDLERS["film.silencecut"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.silencecut")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            silencecut.HANDLERS["film.silencecut"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/silencecut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 238)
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
            report_sha(demo["silencecut_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["silencecut_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["silencecut_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["silencecut_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
