"""اختبارات بوابة notation (film.notation).

الحالة الجيدة والسيئة والتحذيرية بأرقام مرجع القلم حرفيًا
(دلتا ed9172c حتى 978196f): الجيدة عربي->Buckwalter
أمانة 1.0 وذهاب وإياب حرفي وهاش e51b8a93، التحذيرية
عربي->IPA أمانة 0.9 وهاش 3d1c8223 وتحذير خسارة واحد،
والسيئة IPA->X-SAMPA بمجهول ☾ و7 أخطاء + تحذير.
"""

import copy
import hashlib
import json
import unittest

from white_rose import core, notation
from white_rose.notation import notation_convert

GOOD = "اللَّهُمَّ اشْرَحْ لِي صَدْرِي"
PEN_GOOD_SHA = ("e51b8a93d2dc130b0c83e3cc814df7652a119321"
                "67023fa68464026cfb62dd32")
PEN_WARN_SHA = ("3d1c8223d80378a39615a196faf86a152d2a26296"
                "24bc96a63f1cb38d55c711e")


def bundle(text=GOOD, src="arabic", tgt="buckwalter",
           measured=None, film=None, source=None,
           dialect="msa", status=None):
    if measured is None:
        measured = notation_convert(text, src, tgt,
                                    dialect=dialect)
    return {"film": film or {"name": "dua-reel-v3"},
            "source": ("phoneme track v2" if source is None
                       else source),
            "text": text, "source_notation": src,
            "target_notation": tgt, "dialect": dialect,
            "measured": measured,
            "status": status or measured.get("status"),
            "accepted": []}


def codes(result):
    return {f["code"] for f in result["findings"]}


class ConvertTests(unittest.TestCase):
    def test_good_matches_pen_reference(self):
        m = notation_convert(GOOD, "arabic", "buckwalter")
        self.assertEqual(m["output"],
                         "Alla~huma~ A$oraHo liy Sadoriy")
        self.assertEqual(m["path"], ["arabic", "buckwalter"])
        self.assertEqual(m["edges"], [{
            "from": "arabic", "to": "buckwalter",
            "fidelity": 1.0, "mapped": 27, "unknown": 0}])
        self.assertEqual(m["unknown"], [])
        self.assertEqual(m["fidelity"], 1.0)
        self.assertTrue(m["lossless"])
        self.assertTrue(m["reversible"])
        self.assertEqual(m["roundtrip"], {
            "exact": True, "back": GOOD, "diff_chars": 0})
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)

    def test_warn_matches_pen_reference(self):
        m = notation_convert(GOOD, "arabic", "ipa")
        self.assertEqual(m["output"],
                         "allahumma ʃraħ liː sˤadriː")
        self.assertEqual(m["edges"][0]["mapped"], 15)
        self.assertEqual(m["fidelity"], 0.9)
        self.assertFalse(m["lossless"])
        self.assertFalse(m["reversible"])
        self.assertIsNone(m["roundtrip"])
        self.assertEqual(m["sha256"], PEN_WARN_SHA)

    def test_bad_derived_matches_pen_facts(self):
        m = notation_convert("allah ☾ ʃraħ", "ipa", "xsampa")
        self.assertEqual(m["output"], "allah ☾ SraX\\")
        self.assertEqual(m["edges"][0]["mapped"], 9)
        self.assertEqual(m["unknown"], [{
            "token": "☾", "at": 6, "edge": "ipa->xsampa"}])
        self.assertEqual(m["fidelity"], 0.9)
        self.assertFalse(m["lossless"])
        self.assertTrue(m["reversible"])
        self.assertTrue(m["roundtrip"]["exact"])

    def test_buckwalter_roundtrip_full_table(self):
        text = "ءآأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىي"
        m = notation_convert(text, "arabic", "buckwalter")
        self.assertEqual(m["unknown_count"], 0)
        self.assertTrue(m["roundtrip"]["exact"])
        back = notation_convert(m["output"], "buckwalter",
                                "arabic")
        self.assertEqual(back["output"], text)
        self.assertTrue(back["lossless"])

    def test_ipa_xsampa_distinct_ayn_hamza(self):
        m = notation_convert("ʕaʔa ħa sˤa", "ipa", "xsampa")
        self.assertEqual(m["output"], "?\\a?a X\\a s_?\\a")
        back = notation_convert(m["output"], "xsampa", "ipa")
        self.assertEqual(back["output"], "ʕaʔa ħa sˤa")
        self.assertTrue(m["roundtrip"]["exact"])

    def test_multi_hop_paths(self):
        m = notation_convert(GOOD, "arabic", "xsampa")
        self.assertEqual(m["path"],
                         ["arabic", "ipa", "xsampa"])
        self.assertEqual(m["fidelity"], 0.9)
        self.assertIn("SraX\\", m["output"])
        bw = notation_convert("Alla~huma~", "buckwalter",
                              "ipa")
        self.assertEqual(bw["path"],
                         ["buckwalter", "arabic", "ipa"])
        self.assertEqual(bw["output"], "allahumma")

    def test_identity_path(self):
        m = notation_convert("allah", "ipa", "ipa")
        self.assertEqual(m["path"], ["ipa"])
        self.assertEqual(m["edges"], [])
        self.assertTrue(m["lossless"])
        self.assertTrue(m["roundtrip"]["exact"])

    def test_no_honest_path_raises(self):
        for src, tgt in (("ipa", "arabic"),
                         ("xsampa", "arabic"),
                         ("ipa", "buckwalter")):
            with self.assertRaises(ValueError):
                notation_convert("allah", src, tgt)

    def test_invalid_inputs_raise(self):
        for bad in ("", "   ", None, 3):
            with self.assertRaises(ValueError):
                notation_convert(bad, "arabic", "ipa")
        with self.assertRaises(ValueError):
            notation_convert(GOOD, "arabic", "klingon")
        with self.assertRaises(ValueError):
            notation_convert(GOOD, "arabic", "ipa",
                             dialect="levantine")

    def test_unknown_drags_fidelity(self):
        m = notation_convert("☾☾a", "ipa", "xsampa")
        self.assertEqual(m["unknown_count"], 2)
        self.assertAlmostEqual(m["fidelity"], 1 / 3, places=6)
        self.assertEqual(m["output"], "☾☾a")

    def test_egyptian_dialect(self):
        m = notation_convert("جَمِيل", "arabic", "ipa",
                             dialect="egyptian")
        self.assertEqual(m["dialect"], "egyptian")
        self.assertTrue(m["output"].startswith("g"))


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        result = notation.notation_check(
            notation.notation_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertTrue(result["notation_ready"])
        self.assertTrue(result["notation_verified"])
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["coverage"]["enforced"], 6)

    def test_warn_bundle_lossy_only(self):
        result = notation.notation_report(
            notation.notation_plan(
                bundle(tgt="ipa")))
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 1)
        self.assertFalse(result["notation_ready"])
        self.assertTrue(result["complete"])
        self.assertEqual(codes(result), {"notation-lossy"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_bad_bundle_matches_pen_reference(self):
        measured = notation_convert(
            "allah ☾ ʃraħ", "ipa", "xsampa")
        measured = copy.deepcopy(measured)
        measured["output"] = "allah SraX"
        measured["lossless"] = True
        measured["sha256"] = "0" * 64
        measured["status"] = "failed"
        result = notation.notation_report(
            notation.notation_plan(bundle(
                text="allah ☾ ʃraħ", src="ipa", tgt="xsampa",
                measured=measured, film={"name": ""},
                source="", status="failed")))
        self.assertEqual(result["errors"], 7)
        self.assertEqual(result["warnings"], 1)
        self.assertFalse(result["notation_ready"])
        self.assertFalse(result["complete"])
        self.assertEqual(codes(result), {
            "notation-film-undeclared",
            "notation-source-undeclared",
            "notation-measured-mismatch",
            "notation-unknown-tokens",
            "notation-lossy",
            "notation-lossless-claim",
            "notation-sha-mismatch",
            "notation-output-failed"})
        self.assertEqual(result["facts"]["output"],
                         "allah ☾ SraX\\")
        self.assertEqual(result["facts"]["fidelity"], 0.9)

    def test_undeclared_and_unknown_notation(self):
        b = bundle()
        b["source_notation"] = None
        b["measured"] = {}
        result = notation.notation_check(
            notation.notation_plan(b))
        self.assertIn("notation-notation-undeclared",
                      codes(result))
        b2 = bundle(src="klingon", measured={})
        result2 = notation.notation_check(
            notation.notation_plan(b2))
        self.assertIn("notation-notation-unknown",
                      codes(result2))

    def test_no_path_gate(self):
        b = bundle(text="allah", src="ipa", tgt="arabic",
                   measured={"status": "completed"})
        result = notation.notation_check(
            notation.notation_plan(b))
        self.assertIn("notation-no-path", codes(result))
        self.assertFalse(result["complete"])

    def test_fidelity_floor(self):
        b = bundle(text="☾☾a", src="ipa", tgt="xsampa")
        result = notation.notation_check(
            notation.notation_plan(b))
        self.assertIn("notation-fidelity-low", codes(result))
        self.assertIn("notation-unknown-tokens",
                      codes(result))
        self.assertFalse(result["ok"])

    def test_accepted_waiver_rules(self):
        b = bundle(tgt="ipa")
        b["accepted"] = [{"code": "notation-lossy",
                          "reason": "IPA track only"}]
        result = notation.notation_check(
            notation.notation_plan(b))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["waived"], ["notation-lossy"])
        # التحذير المعفي يسحب التحقق والجاهزية معًا.
        self.assertFalse(result["notation_verified"])
        self.assertFalse(result["notation_ready"])
        b["accepted"] = [{"code": "notation-lossy"}]
        result = notation.notation_check(
            notation.notation_plan(b))
        self.assertIn("notation-accept-no-reason",
                      codes(result))
        b["accepted"] = [{"code": "notation-nope",
                          "reason": "x"}]
        result = notation.notation_check(
            notation.notation_plan(b))
        self.assertIn("notation-accept-unknown-code",
                      codes(result))

    def test_status_unknown(self):
        b = bundle(status="running")
        b["measured"]["status"] = "running"
        result = notation.notation_check(
            notation.notation_plan(b))
        self.assertIn("notation-status-unknown",
                      codes(result))
        self.assertFalse(result["complete"])

    def test_handler_convert_and_declared(self):
        out = core.execute("film.notation", {
            "film": {"name": "dua-reel-v3"},
            "source": "phoneme track v2", "text": GOOD,
            "source_notation": "arabic",
            "target_notation": "buckwalter"})["result"]
        self.assertEqual(out["mode"], "convert")
        self.assertTrue(out["notation_ready"])
        self.assertEqual(out["measured"]["sha256"],
                         PEN_GOOD_SHA)
        out = core.execute("film.notation", bundle())["result"]
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["notation_ready"])
        with self.assertRaises(ValueError):
            core.execute("film.notation", {"film": {}})

    def test_plan_trigger(self):
        plan = core.plan("تحويل تدوين buckwalter ipa notation")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.notation", ids)

    def test_demo_json_hash(self):
        with open("examples/notation_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 165)
        self.assertTrue(demo["notation_success"]
                        ["notation_ready"])
        self.assertEqual(
            demo["notation_success"]["facts"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(demo["notation_warnings"]
                         ["warnings"], 1)
        self.assertEqual(demo["notation_failure"]["errors"], 7)
        self.assertEqual(demo["notation_failure"]
                         ["warnings"], 1)
        self.assertEqual(demo["sample_conversion"]["sha256"],
                         PEN_GOOD_SHA)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
