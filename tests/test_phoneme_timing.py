"""اختبارات بوابة توقيت الفونيمات film.phoneme_timing
(دلتا القلم بعد 183f14a حتى 2bae718)."""

import copy
import hashlib
import json
import unittest

from white_rose import core, phoneme_timing
from white_rose.phoneme_timing import arabic_phoneme_timing

TEXT = "اللَّهُمَّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي"
SAID = "allahumma ʃraħ liː sˤadriː wajassir liː ʔamriː"
# هاش حالة القلم الجيدة في proof ‏film_phoneme_track.json:
# مدخلات الـproof المنشورة تعيد إنتاجه حرفيًا في الوردة.
PEN_GOOD_SHA = ("729a30040028a3c560aba9f7660dbace3cb68467"
                "3de915898228d62ca759e393")


def bundle(text=TEXT, dialect="msa", target_s=3.228,
           measured=None, film=None, **over):
    if measured is None:
        measured = arabic_phoneme_timing(text)
    base = {"film": film or {"name": "dua-reel-v3"},
            "source": {"text": text, "dialect": dialect,
                       "target_s": target_s},
            "measured": measured}
    base.update(over)
    return base


def bad_bundle():
    text = "اشرح لي صدري 123"
    measured = copy.deepcopy(arabic_phoneme_timing(text))
    measured["phonemes"][1]["start"] = \
        measured["phonemes"][0]["start"]
    measured["sha256"] = "0" * 64
    measured["status"] = "failed"
    return bundle(text=text, dialect="egyptian",
                  target_s=0.5, measured=measured,
                  film={"name": ""})


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class ConvertTests(unittest.TestCase):
    def test_pen_reference_reproduced_exactly(self):
        m = arabic_phoneme_timing(TEXT)
        self.assertEqual(m["said"], SAID)
        self.assertEqual(
            (m["word_count"], m["phoneme_count"]), (7, 32))
        self.assertEqual(m["total_s"], 3.228)
        self.assertEqual(m["words_per_s"], 2.168525)
        self.assertEqual(m["vocal_ratio"], 1.0)
        self.assertEqual(m["unknown"], [])
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)
        self.assertEqual(
            [(w["said"], w["start"], w["end"])
             for w in m["words"][:2]],
            [("allahumma", 0.0, 0.682),
             ("ʃraħ", 0.712, 1.012)])
        self.assertEqual(m["phonemes"][1],
                         {"p": "ll", "kind": "geminate",
                          "start": 0.09, "end": 0.216,
                          "word": 0})

    def test_sun_moon_and_prefixes(self):
        self.assertEqual(
            arabic_phoneme_timing("الشَّمْسُ")["said"],
            "aʃʃamsu")
        self.assertEqual(
            arabic_phoneme_timing("الْقَمَرُ")["said"],
            "alqamaru")
        self.assertEqual(
            arabic_phoneme_timing("وَالشَّمْسِ")["said"],
            "waʃʃamsi")
        # إصلاح واعٍ: الإدغام للشمسي فقط، البادئة لا تُضعَّف.
        self.assertEqual(
            arabic_phoneme_timing("بِالشَّمْسِ")["said"],
            "biʃʃamsi")
        self.assertEqual(
            arabic_phoneme_timing("فَالشَّمْسِ")["said"],
            "faʃʃamsi")

    def test_wasl_connected_and_sentence_start(self):
        # همزة الوصل تسقط بعد صوت متحرك، وتبقى أول الجملة.
        self.assertEqual(
            arabic_phoneme_timing("قُلِ اشْرَحْ")["said"],
            "quli ʃraħ")
        self.assertEqual(
            arabic_phoneme_timing("اِشْرَحْ")["said"], "iʃraħ")

    def test_tanwin_diphthong_madd_pausal_dagger(self):
        self.assertEqual(
            arabic_phoneme_timing("كِتَابٌ")["said"],
            "kitaːbun")
        self.assertEqual(
            arabic_phoneme_timing("بَيْتٌ")["said"], "baytun")
        self.assertEqual(
            arabic_phoneme_timing("خَوْفٌ")["said"], "xawfun")
        self.assertEqual(
            arabic_phoneme_timing("مَدْرَسَةٌ")["said"],
            "madrasatun")
        self.assertEqual(
            arabic_phoneme_timing(
                "مَدْرَسَةٌ", pausal=True)["said"], "madrasah")
        self.assertEqual(
            arabic_phoneme_timing("الرَّحْمٰنِ")["said"],
            "arraħmaːni")
        kinds = {p["kind"] for p in
                 arabic_phoneme_timing("بَيْتٌ")["phonemes"]}
        self.assertIn("diphthong", kinds)

    def test_unvocalised_measured_not_guessed(self):
        m = arabic_phoneme_timing("اشرح لي صدري 123")
        self.assertEqual(m["said"], "aʃrħ lj sˤdrj ")
        self.assertEqual(
            (m["word_count"], m["phoneme_count"]), (4, 10))
        self.assertEqual(m["total_s"], 0.81)
        self.assertEqual(m["words_per_s"], 4.938272)
        self.assertEqual(m["vocal_ratio"], 0.076923)
        self.assertEqual(m["unknown"], ["1", "2", "3"])

    def test_rate_scales_and_rejects_bad_input(self):
        fast = arabic_phoneme_timing(TEXT, rate=2.0)
        self.assertAlmostEqual(fast["total_s"], 1.614,
                               places=3)
        for bad in ("", "   ", None, 5):
            with self.assertRaises(ValueError):
                arabic_phoneme_timing(bad)
        for rate in (0.4, 2.1, True, "x"):
            with self.assertRaises(ValueError):
                arabic_phoneme_timing(TEXT, rate=rate)


class GateTests(unittest.TestCase):
    def test_good_plan_ready(self):
        plan = phoneme_timing.phoneme_plan(bundle())
        result = phoneme_timing.phoneme_check(plan)
        self.assertTrue(result["ok"])
        self.assertEqual((result["errors"],
                          result["warnings"]), (0, 0))
        self.assertTrue(result["phoneme_ready"])
        self.assertTrue(result["complete"])
        self.assertTrue(result["phoneme_verified"])
        self.assertEqual(result["facts"]["said"], SAID)
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(result["facts"]["target_drift"], 0.0)
        self.assertEqual(result["coverage"]["enforced"], 6)

    def test_bad_codes_match_pen(self):
        result = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(bad_bundle()))
        self.assertEqual(set(codes(result)), {
            "phoneme-film-unnamed",
            "phoneme-dialect-mismatch",
            "phoneme-unvocalised",
            "phoneme-unknown-chars",
            "phoneme-rate-implausible",
            "phoneme-duration-off-target",
            "phoneme-track-broken",
            "phoneme-measured-mismatch",
            "phoneme-sha-mismatch",
            "phoneme-output-failed"})
        self.assertEqual(result["errors"], 10)
        self.assertFalse(result["phoneme_ready"])
        facts = result["facts"]
        self.assertEqual(facts["said"], "aʃrħ lj sˤdrj ")
        self.assertEqual(facts["vocal_ratio"], 0.076923)
        self.assertEqual(facts["total_s"], 0.81)
        self.assertEqual(facts["target_drift"], 0.62)

    def test_warn_near_target_matches_pen(self):
        result = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(
                bundle(target_s=3.55)))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(codes(result),
                         ["phoneme-duration-near-target"])
        self.assertEqual(result["facts"]["target_drift"],
                         0.090704)
        self.assertFalse(result["phoneme_ready"])

    def test_thin_vocalisation_and_unusual_rate_warn(self):
        # تشكيل جزئي فوق الحد الأدنى: تحذير لا خطأ.
        text = "اللَّهُمَّ اشرح لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي"
        result = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(
                bundle(text=text, target_s=None)))
        self.assertIn("phoneme-thin-vocalisation",
                      codes(result))
        self.assertEqual(result["errors"], 0)

    def test_undeclared_and_invalid(self):
        result = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(
                {"film": {}, "source": {}, "measured": {}}))
        self.assertIn("phoneme-film-unnamed", codes(result))
        self.assertIn("phoneme-text-undeclared",
                      codes(result))
        self.assertIn("phoneme-dialect-undeclared",
                      codes(result))
        self.assertIn("phoneme-status-unknown", codes(result))
        self.assertFalse(result["complete"])
        invalid = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(bundle(
                measured={"status": "completed"},
                source={"text": TEXT, "dialect": "msa",
                        "rate": 9})))
        self.assertIn("phoneme-text-invalid", codes(invalid))

    def test_tamper_and_accepted(self):
        base = bundle()
        base["measured"] = copy.deepcopy(base["measured"])
        base["measured"]["sha256"] = "0" * 64
        result = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(base))
        self.assertEqual(set(codes(result)),
                         {"phoneme-sha-mismatch"})
        base["accepted"] = [{
            "code": "phoneme-sha-mismatch",
            "reason": "pin refreshed next run"}]
        waived = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(base))
        self.assertTrue(waived["ok"])
        self.assertEqual(waived["waived"],
                         ["phoneme-sha-mismatch"])
        self.assertFalse(waived["phoneme_ready"])
        base["accepted"] = [{"code": "nope", "reason": "x"}]
        bad = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(base))
        self.assertIn("phoneme-accept-unknown-code",
                      codes(bad))
        base["accepted"] = [{
            "code": "phoneme-sha-mismatch", "reason": ""}]
        no_reason = phoneme_timing.phoneme_check(
            phoneme_timing.phoneme_plan(base))
        self.assertIn("phoneme-accept-no-reason",
                      codes(no_reason))

    def test_plan_rederived_not_trusted(self):
        plan = phoneme_timing.phoneme_plan(bundle())
        plan["findings"] = []
        plan["phoneme_ready"] = True
        plan["measured"] = dict(plan["measured"],
                                sha256="0" * 64)
        result = phoneme_timing.phoneme_check(plan)
        self.assertIn("phoneme-sha-mismatch", codes(result))
        self.assertFalse(result["phoneme_ready"])
        with self.assertRaises(ValueError):
            phoneme_timing.phoneme_check({"kind": "fontstack"})

    def test_report_text_coverage_constants(self):
        report = phoneme_timing.phoneme_report(
            phoneme_timing.phoneme_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("phoneme_ready=True", report["text"])
        self.assertIn("SHIPS", report["text"])
        bad_text = phoneme_timing.phoneme_text(
            phoneme_timing.phoneme_plan(bad_bundle()))
        self.assertIn("BLOCKED", bad_text)
        cov = phoneme_timing.phoneme_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (6, 6))
        self.assertEqual(cov["guarantees"],
                         ["declared", "vocalised", "converted",
                          "timing", "dialect", "output"])
        self.assertEqual(cov["pipeline"][-1]["stage"],
                         "synthesis")
        self.assertEqual(cov["pipeline"][-1]["status"], "new")
        self.assertEqual(phoneme_timing.PHONEME_STATUSES,
                         ("completed", "failed"))
        self.assertLess(phoneme_timing.PHONEME_VOCAL_MIN,
                        phoneme_timing.PHONEME_VOCAL_WARN)


class RegistrationTests(unittest.TestCase):
    def test_registered_162(self):
        self.assertIn("film.phoneme_timing", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 162)

    def test_plan_trigger(self):
        steps = core.plan("فونيمات منطوق phoneme")["steps"]
        self.assertIn("film.phoneme_timing",
                      [s["id"] for s in steps])

    def test_handler_convert_mode(self):
        out = core.execute("film.phoneme_timing", {
            "film": {"name": "dua-reel-v3"}, "text": TEXT,
            "dialect": "msa", "target_s": 3.228})["result"]
        self.assertEqual(out["mode"], "convert")
        self.assertTrue(out["phoneme_ready"])
        self.assertEqual(out["said"], SAID)
        self.assertEqual(out["facts"]["sha256"], PEN_GOOD_SHA)
        self.assertEqual(len(out["phonemes"]), 32)

    def test_handler_declared_mode_and_bad_payload(self):
        out = core.execute("film.phoneme_timing",
                           bundle())["result"]
        self.assertEqual(out["mode"], "declared")
        with self.assertRaises(ValueError):
            core.execute("film.phoneme_timing", {"film": {}})

    def test_demo_json_hash(self):
        with open("examples/phoneme_timing_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 162)
        self.assertTrue(
            demo["phoneme_success"]["phoneme_ready"])
        self.assertEqual(
            demo["phoneme_success"]["facts"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(demo["phoneme_warnings"]["warnings"], 1)
        self.assertEqual(demo["phoneme_failure"]["errors"], 10)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
