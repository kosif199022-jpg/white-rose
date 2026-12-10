"""اختبارات بوابة film.metro (Metro-ASR مصري).

إطارات إثبات القلم الحي نفسها (دعاء مصري + ok
تبديل لغوي، رأس دعاء مبدَّل)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha
b9630846… والتحذيرية fd605fe9… والسيئة 3 أخطاء
بنفس الأكواد والرسائل والحقائق.
"""
import hashlib
import json
import unittest

from white_rose import metroasr

PEN_GOOD_SHA = ("b963084648ef20c9d74751582801717f482a797"
                "e88134c49b90e6845c49f48b0")
PEN_WARN_SHA = ("fd605fe92909dee9e12e8602c4e980ddbc485783"
                "f0cbd343abf1be140d181861")


def frames(ambiguous=False):
    blank = "<blank>"

    def fr(**kw):
        row = {blank: -3.0}
        row.update(kw)
        return row

    second = ({"اشرح": -0.75, "اسرح": -0.55}
              if ambiguous else {"اشرح": -0.25})
    return [
        fr(**{"اللهم": -0.2}), fr(**{"اللهم": -0.3}), fr(),
        fr(**second), fr(**second), fr(),
        fr(**{"لي": -0.25}), fr(**{"لي": -0.35}), fr(),
        fr(**{"صدري": -0.3}), fr(**{"صدري": -0.4}), fr(),
        fr(**{"ok": -0.4}), fr(**{"ok": -0.5}), fr(),
    ]


def head():
    return {"name": "dua-eg-5gram", "domain": "dua",
            "sha256": "a" * 64, "order": 5,
            "ngrams": {"<s>|اللهم": -0.3,
                       "اللهم|اشرح": -0.2,
                       "اللهم|اسرح": -6.0,
                       "اشرح|لي": -0.4,
                       "لي|صدري": -0.4,
                       "صدري|ok": -1.5},
            "unknown": -8.0}


def previous():
    return {"name": "general-eg-5gram",
            "domain": "general",
            "sha256": "b" * 64, "order": 5}


def bundle(frames_in=None, rendered=None, **over):
    out = {"film": {"name": "dua-asr"},
           "licence": "MIT", "wer": 12.0,
           "frames": frames() if frames_in is None
           else frames_in,
           "mode": "beam", "beam_width": 8,
           "language_head": head(),
           "previous_head": previous(),
           "alpha": 0.5, "beta": 0.0,
           "frame_seconds": 0.04,
           "status": "completed", "accepted": []}
    out.update(over)
    if rendered is None:
        try:
            rendered = metroasr.metro_decode_compile(
                out["frames"], mode=out["mode"],
                beam_width=out["beam_width"],
                language_head=out["language_head"],
                previous_head=out["previous_head"],
                alpha=out["alpha"], beta=out["beta"],
                frame_seconds=out["frame_seconds"])
        except ValueError:
            rendered = {"stale": True}
    out["rendered"] = rendered
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(b):
    return metroasr.metro_report(metroasr.metro_plan(b))


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        r = metroasr.metro_decode_compile(
            frames(), language_head=head(),
            previous_head=previous())
        self.assertEqual(r["sha256"], PEN_GOOD_SHA)
        self.assertEqual(r["text"], "اللهم اشرح لي صدري ok")
        self.assertFalse(r["lm_changed"])
        self.assertEqual(r["token_count"], 5)
        self.assertEqual(r["arabic_tokens"], 4)
        self.assertEqual(r["latin_tokens"], 1)
        self.assertEqual(r["code_switches"], 1)
        self.assertEqual(r["latin_share"], 0.2)
        self.assertEqual(r["duration_s"], 0.6)
        self.assertEqual(r["spans"][1]["start_s"], 0.12)
        self.assertEqual(r["spans"][1]["end_s"], 0.2)
        self.assertTrue(r["swap"]["head_changed"])
        self.assertEqual(r["swap"]["acoustic_sha256"],
                         r["acoustic_sha256"])
        self.assertFalse(r["weights_embedded"])

    def test_lm_fixes_greedy(self):
        fr = frames(ambiguous=True)
        greedy = metroasr.metro_decode_compile(
            fr, mode="greedy")
        self.assertEqual(greedy["text"],
                         "اللهم اسرح لي صدري ok")
        beam = metroasr.metro_decode_compile(
            fr, language_head=head())
        self.assertEqual(beam["text"],
                         "اللهم اشرح لي صدري ok")
        self.assertTrue(beam["lm_changed"])

    def test_repeat_needs_blank(self):
        blank = "<blank>"
        r = metroasr.metro_decode_compile(
            [{"لي": -0.2}, {blank: -0.2}, {"لي": -0.2},
             {blank: -0.2}], mode="greedy")
        self.assertEqual(r["tokens"], ["لي", "لي"])
        merged = metroasr.metro_decode_compile(
            [{"لي": -0.2}, {"لي": -0.2}, {blank: -0.2}],
            mode="greedy")
        self.assertEqual(merged["tokens"], ["لي"])

    def test_bad_input_raises(self):
        calls = [
            ((frames(),), {}),
            (([{}],), {}),
            (([{"x": 0.5}] * 3,), {"mode": "greedy"}),
            ((frames(),), {"language_head": {
                "name": "h", "domain": "d",
                "sha256": "zz"}}),
            ((frames(),), {"language_head": head(),
                           "alpha": 3.0}),
            ((frames(),), {"mode": "stream"}),
            ((frames(),), {"language_head": head(),
                           "beam_width": 99}),
        ]
        for args, kw in calls:
            with self.assertRaises(ValueError):
                metroasr.metro_decode_compile(*args, **kw)

    def test_png_sheet(self):
        png = metroasr.metro_png_bytes(
            frames(), language_head=head())
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(png), 1000)


class GateTests(unittest.TestCase):
    def test_good_ships_pen(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertTrue(report["metro_ready"])
        self.assertTrue(report["metro_verified"])
        self.assertEqual(report["by_code"], {})
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertIn("SHIPS", report["text"])

    def test_bad_pen_exact(self):
        report = report_of(bundle(
            language_head=None, previous_head=None,
            licence="GPL-3.0", wer=40.0))
        self.assertEqual(codes(report), [
            "metro-licence", "metro-wer-high",
            "metro-invalid-input"])
        self.assertEqual(report["errors"], 3)
        self.assertFalse(report["ok"])

    def test_warn_pen_exact(self):
        report = report_of(bundle(frames(True), wer=None))
        self.assertEqual(codes(report), [
            "metro-wer-undeclared", "metro-lm-changed"])
        self.assertTrue(report["ok"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_beam_without_head_blocks(self):
        report = report_of(bundle(
            language_head=None, previous_head=None))
        self.assertIn("metro-invalid-input", codes(report))
        self.assertFalse(report["metro_ready"])

    def test_licence_blocks(self):
        report = report_of(bundle(licence="GPL-3.0"))
        self.assertEqual(set(codes(report)),
                         {"metro-licence"})

    def test_wer_high_blocks(self):
        report = report_of(bundle(wer=40.0))
        self.assertEqual(set(codes(report)),
                         {"metro-wer-high"})

    def test_wer_warn_ships(self):
        report = report_of(bundle(wer=24.0))
        self.assertEqual(set(codes(report)),
                         {"metro-wer-warn"})
        self.assertTrue(report["ok"])

    def test_swap_same_head_warns(self):
        same = dict(previous(), sha256="a" * 64)
        report = report_of(bundle(previous_head=same))
        self.assertEqual(set(codes(report)),
                         {"metro-swap-same-head"})

    def test_head_unused_warns(self):
        report = report_of(bundle(mode="greedy"))
        self.assertEqual(set(codes(report)),
                         {"metro-head-unused"})

    def test_film_undeclared(self):
        report = report_of(bundle(film={"name": ""}))
        self.assertIn("metro-film-undeclared",
                      codes(report))

    def test_rendered_mismatch(self):
        b = bundle()
        b["rendered"] = dict(b["rendered"], text="tampered")
        report = report_of(b)
        self.assertEqual(set(codes(report)),
                         {"metro-rendered-mismatch"})

    def test_status_failed(self):
        report = report_of(bundle(status="failed"))
        self.assertEqual(set(codes(report)),
                         {"metro-output-failed"})

    def test_accepted_waives(self):
        report = report_of(bundle(wer=None, accepted=[{
            "code": "metro-wer-undeclared",
            "reason": "benchmark noted"}]))
        self.assertNotIn("metro-wer-undeclared",
                         codes(report))
        self.assertEqual(report["waived"],
                         ["metro-wer-undeclared"])

    def test_accepted_needs_reason_and_real_code(self):
        report = report_of(bundle(wer=None, accepted=[
            {"code": "metro-wer-undeclared", "reason": ""},
            {"code": "metro-nope", "reason": "x"}]))
        self.assertIn("metro-accept-no-reason",
                      codes(report))
        self.assertIn("metro-accept-unknown-code",
                      codes(report))

    def test_coverage_six(self):
        cov = metroasr.metro_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"], [
            "declared", "frames", "decode", "head",
            "swap", "output"])
        self.assertEqual(len(metroasr.METRO_GUARANTEES), 6)

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            metroasr.metro_plan("nope")
        with self.assertRaises(ValueError):
            metroasr.metro_check({"kind": "tinyvoca"})

    def test_check_rederives(self):
        plan = metroasr.metro_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        self.assertEqual(
            metroasr.metro_check(plan)["findings"], [])


class HandlerTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(metroasr.CAPABILITY, "film.metro")
        self.assertIn("film.metro", metroasr.HANDLERS)
        self.assertIn("film.metro", metroasr.INFO)

    def test_measure_mode(self):
        r = metroasr.HANDLERS["film.metro"]({
            "film": {"name": "dua-asr"},
            "licence": "MIT", "wer": 12.0,
            "frames": frames(), "language_head": head(),
            "previous_head": previous()})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.metro")
        self.assertTrue(r["metro_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        r = metroasr.HANDLERS["film.metro"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["metro_ready"])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            metroasr.HANDLERS["film.metro"]({"film": {}})
        with self.assertRaises(ValueError):
            metroasr.HANDLERS["film.metro"]("nope")

    def test_demo_file_hash(self):
        with open("examples/metroasr_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 188)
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
        self.assertEqual(
            demo["metro_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["metro_failure"]["errors"], 3)


if __name__ == "__main__":
    unittest.main()
