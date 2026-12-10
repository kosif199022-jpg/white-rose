"""اختبارات بوابة film.tinyvoca (خلفية TTS فصحى).

نص إثبات القلم الحي نفسه (دعاء مشكول كامل)؛
قاموس التقرير وهاشاته معاد إنتاجها حرفيًا:
الجيدة sha ‏f21ee07c… والتحذيرية f4f6ae26…
والسيئة 3 أخطاء بنفس الأكواد والرسائل والحقائق.
"""
import hashlib
import json
import unittest

from white_rose import tinyvoca

PEN_GOOD_SHA = ("f21ee07c95e728b86b7b16e9833ca2a522047736"
                "c264e4bd70a501acbc46c08b")
PEN_WARN_SHA = ("f4f6ae26d1a4ef1eb978cc23e0581549e52baec05"
                "b4fa051a89f99cd095154dd")
TEXT = ("اَللّٰهُمَّ اشْرَحْ لِي صَدْرِي "
        "وَيَسِّرْ لِي أَمْرِي. "
        "وَاحْلُلْ عُقْدَةً مِنْ لِسَانِي.")
BARE = "اللهم اشرح لي صدري ويسر لي امري واحلل عقدة"


def bundle(text=None, rendered=None, **over):
    text = TEXT if text is None else text
    out = {"film": {"name": "dua-draft"},
           "licence": "Apache-2.0", "wer": 3.40,
           "text": text, "voice": "a000",
           "dialect": "msa", "sample_rate": 24000,
           "diacritizer": "catt", "rate": 1.0,
           "status": "completed", "accepted": []}
    out.update(over)
    if rendered is None:
        rendered = tinyvoca.tinyvoca_compile(
            out["text"], voice=out["voice"],
            dialect=out["dialect"],
            sample_rate=out["sample_rate"],
            diacritizer=out["diacritizer"],
            rate=out["rate"])
    out["rendered"] = rendered
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(b):
    return tinyvoca.tinyvoca_report(
        tinyvoca.tinyvoca_plan(b))


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        r = tinyvoca.tinyvoca_compile(TEXT, diacritizer="catt")
        self.assertEqual(r["sha256"], PEN_GOOD_SHA)
        self.assertEqual(r["voice"], "a000")
        self.assertEqual(r["dialect"], "msa")
        self.assertEqual(r["sample_rate"], 24000)
        self.assertEqual(r["vocal_ratio"], 1.0)
        self.assertTrue(r["draft_only"])
        self.assertFalse(r["replaces_reference"])
        self.assertEqual(r["phoneme_count"], 55)
        self.assertEqual(r["word_count"], 11)
        self.assertEqual(r["duration_s"], 5.848)
        self.assertEqual(r["samples"], 140352)
        self.assertEqual(r["chunk_count"], 1)
        self.assertEqual(r["expansions"], [])

    def test_numbers_expanded_listed(self):
        r = tinyvoca.tinyvoca_compile(
            "قَرَأْتُ ٢٥ صَفْحَةً فِي 3 أَيَّامٍ.")
        self.assertEqual(
            [e["value"] for e in r["expansions"]], [25, 3])
        self.assertIn("خَمْسَة وَعِشْرُون", r["expanded_text"])
        self.assertNotIn("25", r["expanded_text"])

    def test_number_words_edges(self):
        cases = [(0, "صِفْر"), (115, "مِائَة وَخَمْسَةَ عَشَرَ"),
                 (999, "تِسْعُمِائَة وَتِسْعَة وَتِسْعُون"),
                 (20, "عِشْرُون"), (21, "وَاحِد وَعِشْرُون")]
        for value, words in cases:
            r = tinyvoca.tinyvoca_compile(
                "عَدَدٌ %d." % value)
            self.assertEqual(r["expansions"][0]["words"],
                             words)

    def test_bad_input_raises(self):
        calls = [
            ((TEXT,), {"dialect": "egyptian"}),
            ((TEXT,), {"voice": "narrator-x"}),
            ((TEXT,), {"sample_rate": 16000}),
            (("عَدَدٌ 1000.",), {}),
            (("عَدَدٌ 1.5.",), {}),
            (("  ",), {}),
            ((None,), {}),
            ((TEXT,), {"max_chunk_chars": 10}),
        ]
        for args, kw in calls:
            with self.assertRaises(ValueError):
                tinyvoca.tinyvoca_compile(*args, **kw)

    def test_text_budget_refuses(self):
        with self.assertRaises(ValueError):
            tinyvoca.tinyvoca_compile(
                "كَلِمَةٌ " * 400)

    def test_chunking_bounded(self):
        text = " ".join([TEXT] * 6)
        r = tinyvoca.tinyvoca_compile(
            text, max_chunk_chars=120)
        self.assertGreater(r["chunk_count"], 1)
        self.assertTrue(all(c["chars"] <= 120
                            for c in r["chunks"]))
        self.assertGreater(
            sum(c["samples"] for c in r["chunks"]), 0)

    def test_voices_accepted(self):
        for voice in tinyvoca.TINYVOCA_VOICES:
            r = tinyvoca.tinyvoca_compile(TEXT, voice=voice)
            self.assertEqual(r["voice"], voice)

    def test_dialect_aliases(self):
        for dialect in ("msa", "ar", "fusha"):
            r = tinyvoca.tinyvoca_compile(
                TEXT, dialect=dialect)
            self.assertEqual(r["dialect"], "msa")

    def test_png_sheet(self):
        png = tinyvoca.tinyvoca_png_bytes(TEXT)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(png), 1000)


class GateTests(unittest.TestCase):
    def test_good_ships_pen(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["tinyvoca_ready"])
        self.assertTrue(report["tinyvoca_verified"])
        self.assertEqual(report["by_code"], {})
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertIn("SHIPS", report["text"])

    def test_bad_pen_exact(self):
        report = report_of(bundle(
            BARE, diacritizer=None, licence="GPL-3.0",
            replaces_reference=True))
        self.assertEqual(codes(report), [
            "tinyvoca-licence",
            "tinyvoca-replaces-reference",
            "tinyvoca-thin-diacritics"])
        self.assertEqual(report["errors"], 3)
        self.assertFalse(report["ok"])
        self.assertIn("BLOCKED", report["text"])

    def test_warn_pen_exact(self):
        report = report_of(bundle(
            "قَرَأْتُ ٢٥ صَفْحَةً فِي 3 أَيَّامٍ.", wer=None))
        self.assertEqual(codes(report), [
            "tinyvoca-wer-undeclared",
            "tinyvoca-numbers-expanded"])
        self.assertTrue(report["ok"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_thin_diacritics_block(self):
        report = report_of(bundle(BARE, diacritizer=None))
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-thin-diacritics"})
        self.assertFalse(report["tinyvoca_ready"])

    def test_licence_blocks(self):
        report = report_of(bundle(licence="GPL-3.0"))
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-licence"})

    def test_wer_high_blocks(self):
        report = report_of(bundle(wer=20.0))
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-wer-high"})

    def test_replaces_reference_blocks(self):
        report = report_of(bundle(replaces_reference=True))
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-replaces-reference"})

    def test_wer_undeclared_warns_ships(self):
        report = report_of(bundle(wer=None))
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-wer-undeclared"})
        self.assertTrue(report["ok"])

    def test_numbers_expanded_warns(self):
        report = report_of(bundle(
            "قَرَأْتُ ٢٥ صَفْحَةً فِي 3 أَيَّامٍ."))
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-numbers-expanded"})
        self.assertTrue(report["ok"])

    def test_film_undeclared(self):
        report = report_of(bundle(film={"name": ""}))
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-film-undeclared"})

    def test_rendered_mismatch(self):
        b = bundle()
        b["rendered"] = dict(b["rendered"], duration_s=99.0)
        report = report_of(b)
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-rendered-mismatch"})

    def test_status_failed(self):
        report = report_of(bundle(status="failed"))
        self.assertEqual(set(codes(report)),
                         {"tinyvoca-output-failed"})

    def test_accepted_waives(self):
        report = report_of(bundle(
            wer=None, accepted=[{
                "code": "tinyvoca-wer-undeclared",
                "reason": "leaderboard noted"}]))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["tinyvoca-wer-undeclared"])

    def test_accepted_needs_reason_and_real_code(self):
        report = report_of(bundle(wer=None, accepted=[
            {"code": "tinyvoca-wer-undeclared",
             "reason": ""},
            {"code": "tinyvoca-nope", "reason": "x"}]))
        self.assertIn("tinyvoca-accept-no-reason",
                      codes(report))
        self.assertIn("tinyvoca-accept-unknown-code",
                      codes(report))

    def test_coverage_six(self):
        cov = tinyvoca.tinyvoca_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"], [
            "declared", "frontend", "diacritics", "msa",
            "chunks", "output"])
        self.assertEqual(len(tinyvoca.TINYVOCA_GUARANTEES), 6)

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            tinyvoca.tinyvoca_plan("nope")
        with self.assertRaises(ValueError):
            tinyvoca.tinyvoca_check({"kind": "deadcode"})

    def test_check_rederives(self):
        plan = tinyvoca.tinyvoca_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        self.assertEqual(
            tinyvoca.tinyvoca_check(plan)["findings"], [])


class HandlerTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(tinyvoca.CAPABILITY, "film.tinyvoca")
        self.assertIn("film.tinyvoca", tinyvoca.HANDLERS)
        self.assertIn("film.tinyvoca", tinyvoca.INFO)

    def test_measure_mode(self):
        r = tinyvoca.HANDLERS["film.tinyvoca"]({
            "film": {"name": "dua-draft"},
            "licence": "Apache-2.0", "wer": 3.40,
            "text": TEXT, "diacritizer": "catt"})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.tinyvoca")
        self.assertTrue(r["tinyvoca_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        r = tinyvoca.HANDLERS["film.tinyvoca"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["tinyvoca_ready"])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            tinyvoca.HANDLERS["film.tinyvoca"]({"film": {}})
        with self.assertRaises(ValueError):
            tinyvoca.HANDLERS["film.tinyvoca"]("nope")

    def test_demo_file_hash(self):
        with open("examples/tinyvoca_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 187)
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
            demo["tinyvoca_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["tinyvoca_failure"]["errors"], 3)


if __name__ == "__main__":
    unittest.main()
