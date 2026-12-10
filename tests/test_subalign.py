"""اختبارات بوابة film.subalign (إعادة المحاذاة لكل إشارة).

إشارات/مسموع إثبات القلم الحي نفسها (دعاء ثلاث إشارات،
13 كلمة)؛ قاموس التقرير وهاشاته معاد إنتاجها حرفيًا:
الجيدة sha ‏2a298c04… والتحذيرية 28f481a9… (مقدّرة +
مسموع زائد) والسيئة 4 أخطاء بنفس الأكواد والرسائل.
بلا core: الوحدة تُختبر وحدها قبل التسجيل.
"""
import copy
import hashlib
import json
import unittest

from white_rose import subalign

PEN_GOOD_SHA = ("2a298c04b56d0396ad0e6391c3dc1c6cda1e0e66c"
                "c62ef7fced21d71c5e57cd4")
PEN_WARN_SHA = ("28f481a9190e05793303c7f9666e53ae198ec92cf"
                "337cdcf528fe4ded40a9d16")
SOURCE = {"engine": "living-pen per-cue re-alignment "
                    "(own code)", "licence": "MIT"}


def cues():
    return [{"start_s": 0.0, "end_s": 2.0,
             "text": "اللهم اشرح لي صدري"},
            {"start_s": 2.2, "end_s": 4.2,
             "text": "ويسر لي أمري واحلل عقدة"},
            {"start_s": 4.4, "end_s": 6.0,
             "text": "من لساني يفقهوا قولي"}]


def heard(shift=0.0):
    words = ("اللَّهُمَّ اشرح لي صدري ويسر لي أمري "
             "واحلل عقدة من لساني يفقهوا قولي").split()
    out, t = [], 0.35 + shift
    for word in words:
        out.append({"word": word, "start_s": round(t, 3),
                    "end_s": round(t + 0.32, 3)})
        t += 0.42
    return out


def warn_heard():
    return [h for h in heard() if h["word"] != "عقدة"] + [
        {"word": "آمين", "start_s": 6.2, "end_s": 6.6}]


def bundle(cues_in=None, heard_in=None, rendered=None,
           film=None, source=None, **extra):
    cues_in = cues() if cues_in is None else cues_in
    heard_in = heard() if heard_in is None else heard_in
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = subalign.subalign_compile(
            cues_in, heard_in, source=source)
    out = {"film": ({"name": "dua-thursday-v1"}
                    if film is None else film),
           "source": source, "cues": cues_in,
           "heard": heard_in, "max_shift_s": 2.5,
           "rendered": rendered,
           "status": rendered.get("status"), "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(b):
    return subalign.subalign_report(subalign.subalign_plan(b))


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        out = subalign.subalign_compile(
            cues(), heard(), source=SOURCE)
        self.assertEqual(out["sha256"], PEN_GOOD_SHA)
        self.assertEqual(
            (out["cue_count"], out["word_count"],
             out["heard_count"], out["matched_words"]),
            (3, 13, 13, 13))
        self.assertEqual(out["match_share"], 1.0)
        self.assertEqual(out["estimated_words"], 0)
        self.assertEqual(out["global_offset_s"], -0.17)
        self.assertEqual(out["max_abs_shift_s"], 0.35)
        self.assertEqual(out["drift_s"], -0.62)
        self.assertEqual(
            [c["shift_s"] for c in out["cues"]],
            [0.35, -0.17, -0.27])

    def test_text_byte_identical_and_vtt(self):
        out = subalign.subalign_compile(
            cues(), heard(), source=SOURCE)
        self.assertEqual([c["text"] for c in out["cues"]],
                         [c["text"] for c in cues()])
        self.assertIn("00:00:00.350 --> 00:00:01.930",
                      out["vtt"])
        self.assertIn("اللهم <00:00:00.770> اشرح", out["vtt"])
        self.assertTrue(out["vtt"].startswith("WEBVTT\n\n"))

    def test_folded_match_vocalised_and_forms(self):
        # المشكَّلة «اللَّهُمَّ» تطابق «اللهم» بالمفتاح المطوي
        out = subalign.subalign_compile(
            cues(), heard(), source=SOURCE)
        first = out["cues"][0]["words"][0]
        self.assertTrue(first["matched"])
        self.assertFalse(first["estimated"])
        # ة/ه وى/ي وترقيم لاحق لا تكسر المطابقة
        h = heard()
        h[8]["word"] = "عقده،"
        out = subalign.subalign_compile(cues(), h,
                                        source=SOURCE)
        self.assertEqual(out["matched_words"], 13)

    def test_warn_estimated_and_extra(self):
        out = subalign.subalign_compile(
            cues(), warn_heard(), source=SOURCE)
        self.assertEqual(out["sha256"], PEN_WARN_SHA)
        self.assertEqual(out["matched_words"], 12)
        self.assertEqual(out["match_share"], 0.9231)
        self.assertEqual(out["unmatched_words"], ["عقدة"])
        self.assertEqual(out["extra_heard"], ["آمين"])
        word = out["cues"][1]["words"][-1]
        self.assertEqual(
            (word["start_s"], word["end_s"],
             word["estimated"], word["matched"]),
            (3.65, 3.85, True, False))

    def test_estimated_between_neighbours(self):
        h = [x for x in heard() if x["word"] != "لي"
             or x["start_s"] > 2.0]
        out = subalign.subalign_compile(cues(), h,
                                        source=SOURCE)
        word = out["cues"][0]["words"][2]
        self.assertTrue(word["estimated"])
        self.assertGreaterEqual(word["start_s"], 1.09)
        self.assertLessEqual(word["end_s"], 1.61)

    def test_estimated_before_first_match(self):
        out = subalign.subalign_compile(
            cues(), heard()[1:], source=SOURCE)
        word = out["cues"][0]["words"][0]
        self.assertTrue(word["estimated"])
        self.assertEqual(word["end_s"], 0.77)
        self.assertEqual(word["start_s"], 0.57)

    def test_unmatched_cue_spread_over_window(self):
        h = heard()[:4] + heard()[9:]
        out = subalign.subalign_compile(cues(), h,
                                        source=SOURCE)
        self.assertEqual(out["unmatched_cues"], [1])
        cue = out["cues"][1]
        self.assertEqual(
            (cue["start_s"], cue["matched_words"]),
            (2.2, 0))
        self.assertTrue(all(w["estimated"]
                            for w in cue["words"]))

    def test_overlap_trimmed_at_midpoint(self):
        h = heard()
        for word in h[4:]:
            word["start_s"] = round(word["start_s"] - 0.3, 3)
            word["end_s"] = round(word["end_s"] - 0.3, 3)
        out = subalign.subalign_compile(cues(), h,
                                        source=SOURCE)
        self.assertEqual(len(out["overlap_trims"]), 1)
        trim = out["overlap_trims"][0]
        self.assertEqual(trim["cue"], 1)
        self.assertEqual(out["cues"][0]["end_s"],
                         trim["trimmed_at_s"])
        self.assertEqual(out["cues"][1]["start_s"],
                         trim["trimmed_at_s"])

    def test_repeated_word_prefers_near_window(self):
        # «لي» مرتين: كل واحدة تذهب لإشارتها لا للأولى
        out = subalign.subalign_compile(
            cues(), heard(), source=SOURCE)
        self.assertEqual(
            out["cues"][0]["words"][2]["start_s"], 1.19)
        self.assertEqual(
            out["cues"][1]["words"][1]["start_s"], 2.45)

    def test_png_bytes_deterministic(self):
        a = subalign.subalign_png_bytes(cues(), heard())
        b = subalign.subalign_png_bytes(cues(), heard())
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_invalid_cues_refused(self):
        bad = cues()
        bad[1]["start_s"] = 1.5
        with self.assertRaises(ValueError):
            subalign.subalign_compile(bad, heard())
        bad = cues()
        bad[0]["end_s"] = 0.0
        with self.assertRaises(ValueError):
            subalign.subalign_compile(bad, heard())
        bad = cues()
        bad[0]["text"] = "  "
        with self.assertRaises(ValueError):
            subalign.subalign_compile(bad, heard())
        with self.assertRaises(ValueError):
            subalign.subalign_compile([], heard())

    def test_invalid_heard_refused(self):
        h = heard()
        h[3]["start_s"] = 0.1
        with self.assertRaises(ValueError):
            subalign.subalign_compile(cues(), h)
        with self.assertRaises(ValueError):
            subalign.subalign_compile(cues(), [])
        h = heard()
        h[0]["word"] = ""
        with self.assertRaises(ValueError):
            subalign.subalign_compile(cues(), h)

    def test_budgets_and_max_shift_refused(self):
        many = [{"start_s": i * 2.0, "end_s": i * 2.0 + 1.0,
                 "text": "كلمة"} for i in range(201)]
        with self.assertRaises(ValueError):
            subalign.subalign_compile(many, heard())
        with self.assertRaises(ValueError):
            subalign.subalign_compile(
                cues(), heard(), max_shift_s=0)
        with self.assertRaises(ValueError):
            subalign.subalign_compile(
                cues(), heard(), max_shift_s="x")


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["subalign_ready"])
        self.assertTrue(report["subalign_verified"])
        self.assertTrue(report["complete"])
        self.assertEqual(
            (report["errors"], report["warnings"]), (0, 0))
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            report["text"],
            "subalign: 0 error(s), 0 warning(s), "
            "subalign_ready=True — SHIPS")

    def test_pen_warn_two_warnings(self):
        report = report_of(bundle(heard_in=warn_heard()))
        self.assertTrue(report["ok"])
        self.assertFalse(report["subalign_ready"])
        self.assertFalse(report["subalign_verified"])
        self.assertEqual(codes(report), [
            "subalign-estimated-words",
            "subalign-extra-heard"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)
        self.assertEqual(report["by_code"], {
            "subalign-estimated-words": 1,
            "subalign-extra-heard": 1})

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(subalign.subalign_compile(
            cues(), heard(), source=SOURCE))
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        report = report_of(bundle(
            rendered=rendered, film={"name": ""},
            source={"engine": "borrowed aligner",
                    "licence": "unknown"}))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "subalign-film-undeclared",
            "subalign-licence-unknown",
            "subalign-rendered-mismatch",
            "subalign-output-failed"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["ok"])

    def test_undeclared_source(self):
        report = report_of(bundle(source={}))
        self.assertIn("subalign-source-undeclared",
                      codes(report))
        self.assertIn("subalign-licence-unknown",
                      codes(report))

    def test_too_few_cues(self):
        report = report_of(bundle(
            cues_in=cues()[:1],
            rendered={"status": "completed"}))
        self.assertIn("subalign-too-few-cues", codes(report))

    def test_invalid_input_code(self):
        bad = cues()
        bad[1]["start_s"] = 1.0
        report = report_of(bundle(
            cues_in=bad, rendered={"status": "completed"}))
        self.assertIn("subalign-invalid-input",
                      codes(report))

    def test_measured_mismatch(self):
        rendered = subalign.subalign_compile(
            cues(), heard(), source=SOURCE)
        rendered["drift_s"] = 9.9
        report = report_of(bundle(rendered=rendered))
        self.assertIn("subalign-measured-mismatch",
                      codes(report))

    def test_match_share_low_and_cue_unmatched(self):
        h = heard()[:4] + heard()[9:]
        report = report_of(bundle(heard_in=h))
        self.assertIn("subalign-match-share-low",
                      codes(report))
        self.assertIn("subalign-cue-unmatched",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_shift_too_far(self):
        report = report_of(bundle(heard_in=heard(shift=3.0)))
        self.assertIn("subalign-shift-too-far",
                      codes(report))

    def test_shift_large_warns(self):
        report = report_of(bundle(heard_in=heard(shift=1.5)))
        self.assertIn("subalign-shift-large", codes(report))
        self.assertTrue(report["ok"])
        self.assertFalse(report["subalign_ready"])

    def test_overlap_trimmed_warns(self):
        h = heard()
        for word in h[4:]:
            word["start_s"] = round(word["start_s"] - 0.3, 3)
            word["end_s"] = round(word["end_s"] - 0.3, 3)
        report = report_of(bundle(heard_in=h))
        self.assertIn("subalign-overlap-trimmed",
                      codes(report))

    def test_status_unknown(self):
        report = report_of(bundle(status="running"))
        self.assertIn("subalign-status-unknown",
                      codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        report = report_of(bundle(
            heard_in=warn_heard(),
            accepted=[
                {"code": "subalign-estimated-words",
                 "reason": "listened, word is there"},
                {"code": "subalign-extra-heard",
                 "reason": "آمين filler confirmed"}]))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"], [
            "subalign-estimated-words",
            "subalign-extra-heard"])
        self.assertFalse(report["subalign_verified"])
        self.assertFalse(report["subalign_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = report_of(bundle(
            heard_in=warn_heard(),
            accepted=[
                {"code": "subalign-estimated-words",
                 "reason": ""},
                {"code": "subalign-nope", "reason": "x"}]))
        self.assertIn("subalign-accept-no-reason",
                      codes(report))
        self.assertIn("subalign-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = subalign.subalign_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (6, 6))
        self.assertEqual(cov["guarantees"], [
            "declared", "cues", "match", "refine",
            "honesty", "output"])

    def test_plan_and_check_reject_garbage(self):
        with self.assertRaises(ValueError):
            subalign.subalign_plan("nope")
        with self.assertRaises(ValueError):
            subalign.subalign_check({"kind": "other"})


class HandlerTests(unittest.TestCase):
    def test_capability_and_info(self):
        self.assertEqual(subalign.CAPABILITY, "film.subalign")
        self.assertIn("film.subalign", subalign.HANDLERS)
        self.assertIn("film.subalign", subalign.INFO)

    def test_handler_measure_mode(self):
        r = subalign.HANDLERS["film.subalign"]({
            "film": {"name": "dua-thursday-v1"},
            "source": SOURCE, "cues": cues(),
            "heard": heard()})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.subalign")
        self.assertTrue(r["subalign_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = subalign.HANDLERS["film.subalign"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["subalign_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            subalign.HANDLERS["film.subalign"]({"film": {}})
        with self.assertRaises(ValueError):
            subalign.HANDLERS["film.subalign"]("nope")

    def test_demo_file_hash(self):
        with open("examples/subalign_demo.json",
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


if __name__ == "__main__":
    unittest.main()
