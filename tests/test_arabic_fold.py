"""اختبارات بوابة طيّ العربية text.arabic_fold
(دلتا القلم بعد f4be9cd حتى 5eb25e7)."""

import hashlib
import json
import unittest

from white_rose import arabic_fold, core

TEXT = ("اللَّهُمَّ إِنِّي أَسْأَلُكَ الْعَفْوَ وَالْعَافِيَةَ "
        "فِي الدُّنْيَا وَالْآخِرَةِ ١٤٤٨")
QUERY = "العفو والعافية"


def measured(text=TEXT, query=QUERY, rules=None):
    out = arabic_fold.arabic_fold(text, rules)
    out["matches"] = arabic_fold.arabic_fold_search(
        text, query, rules)
    return out


def bundle(meas=None, **over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"text": TEXT, "query": QUERY,
                       "rules": None, "display": TEXT},
            "measured": meas if meas is not None else measured()}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class FoldTests(unittest.TestCase):
    def test_facts_match_demo(self):
        f = arabic_fold.arabic_fold(TEXT)
        self.assertEqual(f["status"], "completed")
        self.assertEqual(
            f["folded"],
            "اللهم اني اسالك العفو والعافيه في الدنيا "
            "والاخره 1448")
        self.assertEqual(f["original_len"], 86)
        self.assertEqual(f["folded_len"], 53)
        self.assertEqual(len(f["dropped"]), 33)
        self.assertEqual(f["counts"]["harakat"], 33)
        self.assertEqual(f["counts"]["alef"], 4)
        self.assertEqual(f["counts"]["taa_marbuta"], 2)
        self.assertEqual(f["counts"]["digits"], 4)
        self.assertEqual(f["presentation_forms"], [])

    def test_display_is_always_original(self):
        f = arabic_fold.arabic_fold(TEXT)
        self.assertEqual(f["display"], TEXT)
        self.assertEqual(f["original"], TEXT)
        self.assertNotEqual(f["folded"], TEXT)

    def test_tatweel_and_invisibles_dropped(self):
        f = arabic_fold.arabic_fold("مــرحبا\u200d بالعالم\ufeff")
        self.assertEqual(f["folded"], "مرحبا بالعالم")
        self.assertEqual(f["dropped"], [1, 2, 7, 16])
        self.assertEqual(f["counts"]["tatweel"], 2)
        self.assertEqual(f["counts"]["invisibles"], 2)
        self.assertEqual(f["display"], "مــرحبا\u200d بالعالم\ufeff")

    def test_alef_taa_maqsura_persian_digits(self):
        f = arabic_fold.arabic_fold("آأإٱ ة ى ی ک ٠١٢٣ ۰۱۲۳")
        self.assertEqual(f["folded"], "اااا ه ي ي ك 0123 0123")
        self.assertEqual(f["counts"]["alef"], 4)
        self.assertEqual(f["counts"]["taa_marbuta"], 1)
        self.assertEqual(f["counts"]["alef_maqsura"], 1)
        self.assertEqual(f["counts"]["persian"], 2)
        self.assertEqual(f["counts"]["digits"], 8)
        self.assertEqual(f["dropped"], [])

    def test_rules_switchable(self):
        f = arabic_fold.arabic_fold(
            TEXT, {"harakat": False, "digits": False})
        self.assertIn("َّ", f["folded"])
        self.assertIn("١٤٤٨", f["folded"])
        self.assertEqual(f["counts"]["harakat"], 0)
        self.assertEqual(f["counts"]["digits"], 0)
        self.assertIs(f["rules"]["harakat"], False)
        self.assertIs(f["rules"]["alef"], True)
        f = arabic_fold.arabic_fold("العافية", {"taa_marbuta": False})
        self.assertEqual(f["folded"], "العافية")

    def test_unknown_or_bad_rules_rejected(self):
        with self.assertRaises(ValueError):
            arabic_fold.arabic_fold(TEXT, {"nope": True})
        with self.assertRaises(ValueError):
            arabic_fold.arabic_fold(TEXT, ["harakat"])
        with self.assertRaises(ValueError):
            arabic_fold.arabic_fold_search(TEXT, QUERY, {"x": 1})

    def test_offset_map_round_trip_and_tiles(self):
        f = arabic_fold.arabic_fold(TEXT)
        om, dropped = f["offset_map"], f["dropped"]
        self.assertEqual(len(om), len(f["folded"]))
        self.assertTrue(all(om[i] < om[i + 1]
                            for i in range(len(om) - 1)))
        self.assertEqual(sorted(om + dropped),
                         list(range(len(TEXT))))
        for i, v in enumerate(om):
            self.assertEqual(
                arabic_fold.arabic_fold(TEXT[v])["folded"],
                f["folded"][i])

    def test_sha_canonical_and_deterministic(self):
        f = arabic_fold.arabic_fold(TEXT)
        canonical = json.dumps(
            {"text": TEXT, "folded": f["folded"],
             "offset_map": f["offset_map"],
             "dropped": f["dropped"], "rules": f["rules"]},
            sort_keys=True, separators=(",", ":"),
            ensure_ascii=False)
        self.assertEqual(f["sha256"], hashlib.sha256(
            canonical.encode("utf-8")).hexdigest())
        self.assertEqual(arabic_fold.arabic_fold(TEXT), f)

    def test_presentation_forms_detected_never_folded(self):
        f = arabic_fold.arabic_fold("ﷲ ﺍ")
        self.assertEqual(f["folded"], "ﷲ ﺍ")
        self.assertEqual(
            [p["codepoint"] for p in f["presentation_forms"]],
            ["U+FDF2", "U+FE8D"])
        self.assertEqual(
            [p["index"] for p in f["presentation_forms"]], [0, 2])

    def test_empty_and_none(self):
        f = arabic_fold.arabic_fold("")
        self.assertEqual(f["folded"], "")
        self.assertEqual(f["offset_map"], [])
        self.assertEqual(arabic_fold.arabic_fold(None)["folded"],
                         "")


class SearchTests(unittest.TestCase):
    def test_search_recovers_vocalized_span(self):
        matches = arabic_fold.arabic_fold_search(TEXT, QUERY)
        self.assertEqual(len(matches), 1)
        m = matches[0]
        self.assertEqual((m["start"], m["end"]), (29, 53))
        self.assertEqual(m["original"], "الْعَفْوَ وَالْعَافِيَةَ")
        self.assertEqual(TEXT[m["start"]:m["end"]], m["original"])
        self.assertEqual(m["folded_match"], "العفو والعافيه")
        self.assertEqual(
            arabic_fold.arabic_fold(m["original"])["folded"],
            arabic_fold.arabic_fold(QUERY)["folded"])

    def test_search_unvocalized_query_vocalized_text(self):
        matches = arabic_fold.arabic_fold_search(
            "بِسْمِ اللَّهِ الرَّحْمَٰنِ", "الله")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["original"], "اللَّهِ")

    def test_search_multiple_non_overlapping(self):
        matches = arabic_fold.arabic_fold_search(
            "السلام السلام السلام", "السلام")
        self.assertEqual([m["start"] for m in matches],
                         [0, 7, 14])

    def test_search_digits_and_variants(self):
        matches = arabic_fold.arabic_fold_search(
            "سنة ١٤٤٨ هجرية", "1448")
        self.assertEqual(matches[0]["original"], "١٤٤٨")
        matches = arabic_fold.arabic_fold_search(
            "إِنَّ الْآخِرَةَ", "الاخره")
        self.assertEqual(matches[0]["original"], "الْآخِرَةَ")

    def test_search_rules_off(self):
        self.assertEqual(arabic_fold.arabic_fold_search(
            "العافية", "العافيه", {"taa_marbuta": False}), [])
        self.assertEqual(len(arabic_fold.arabic_fold_search(
            "العافية", "العافية", {"taa_marbuta": False})), 1)

    def test_search_empty_folded_query_matches_nothing(self):
        self.assertEqual(
            arabic_fold.arabic_fold_search(TEXT, "َّـ"), [])
        self.assertEqual(
            arabic_fold.arabic_fold_search(TEXT, ""), [])
        self.assertEqual(
            arabic_fold.arabic_fold_search("", QUERY), [])
        self.assertEqual(
            arabic_fold.arabic_fold_search(TEXT, "غير موجود"), [])


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        plan = arabic_fold.arabic_fold_plan(bundle())
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["arabic_fold_ready"], True)
        self.assertIs(plan["arabic_fold_verified"], True)
        self.assertEqual(plan["facts"]["match_count"], 1)
        self.assertEqual(plan["facts"]["folded_len"], 53)
        self.assertEqual(plan["facts"]["dropped_count"], 33)

    def test_undeclared_film_text_query(self):
        plan = arabic_fold.arabic_fold_plan(bundle(
            film={"name": ""},
            source={"text": "", "query": "", "display": ""}))
        self.assertIn("arabic-fold-film-undeclared", codes(plan))
        self.assertIn("arabic-fold-text-undeclared", codes(plan))
        self.assertIn("arabic-fold-query-undeclared", codes(plan))
        self.assertIs(plan["complete"], False)
        self.assertIs(plan["arabic_fold_ready"], False)

    def test_bad_rules_and_empty_query(self):
        plan = arabic_fold.arabic_fold_plan(bundle(source={
            "text": TEXT, "query": QUERY,
            "rules": {"nope": True}, "display": TEXT}))
        self.assertIn("arabic-fold-rules-bad", codes(plan))
        plan = arabic_fold.arabic_fold_plan(bundle(
            meas=measured(query="َّ"),
            source={"text": TEXT, "query": "َّ",
                    "rules": None, "display": TEXT}))
        self.assertIn("arabic-fold-query-empty", codes(plan))

    def test_folded_bad_and_sha_tamper(self):
        meas = dict(measured(), folded="نص آخر")
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertIn("arabic-fold-folded-bad", codes(plan))
        meas = dict(measured(), sha256="0" * 64)
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertEqual(codes(plan), ["arabic-fold-sha-mismatch"])

    def test_offsets_bad(self):
        meas = measured()
        meas["offset_map"] = list(reversed(meas["offset_map"]))
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertIn("arabic-fold-offsets-bad", codes(plan))
        meas = measured()
        meas["dropped"] = meas["dropped"][:-1]
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertIn("arabic-fold-offsets-bad", codes(plan))

    def test_search_bad_no_or_wrong_matches(self):
        meas = dict(measured(), matches=[])
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertIn("arabic-fold-search-bad", codes(plan))
        meas = measured()
        meas["matches"] = [dict(meas["matches"][0], end=40,
                                original=TEXT[29:40])]
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertIn("arabic-fold-search-bad", codes(plan))

    def test_presentation_forms_blocked(self):
        text = "ﷲ أكبر"
        plan = arabic_fold.arabic_fold_plan(bundle(
            meas=measured(text=text, query="أكبر"),
            source={"text": text, "query": "أكبر",
                    "rules": None, "display": text}))
        self.assertIn("arabic-fold-presentation-forms",
                      codes(plan))
        self.assertIs(plan["arabic_fold_ready"], False)
        self.assertEqual(plan["facts"]["presentation_count"], 1)

    def test_display_folded_blocked(self):
        plan = arabic_fold.arabic_fold_plan(bundle(source={
            "text": TEXT, "query": QUERY, "rules": None,
            "display": measured()["folded"]}))
        self.assertIn("arabic-fold-display-folded", codes(plan))
        meas = dict(measured(), display=measured()["folded"])
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertIn("arabic-fold-display-folded", codes(plan))

    def test_match_thin_warning_pulls_readiness(self):
        text = TEXT + " " + TEXT
        plan = arabic_fold.arabic_fold_plan(bundle(
            meas=measured(text=text, query="1448"),
            source={"text": text, "query": "1448",
                    "rules": None, "display": text}))
        self.assertEqual(codes(plan), ["arabic-fold-match-thin"])
        self.assertIs(plan["ok"], True)
        self.assertIs(plan["arabic_fold_ready"], False)
        self.assertIs(plan["complete"], True)

    def test_status_unknown_and_failed(self):
        meas = dict(measured(), status="running")
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertIn("arabic-fold-status-unknown", codes(plan))
        meas = dict(measured(), status="failed")
        plan = arabic_fold.arabic_fold_plan(bundle(meas=meas))
        self.assertIn("arabic-fold-output-failed", codes(plan))

    def test_accepted_waives_but_not_verified(self):
        text = TEXT + " " + TEXT
        plan = arabic_fold.arabic_fold_plan(bundle(
            meas=measured(text=text, query="1448"),
            source={"text": text, "query": "1448",
                    "rules": None, "display": text},
            accepted=[{"code": "arabic-fold-match-thin",
                       "reason": "checked query"}]))
        self.assertEqual(plan["waived"], ["arabic-fold-match-thin"])
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["arabic_fold_ready"], False)

    def test_accepted_needs_reason_and_known_code(self):
        plan = arabic_fold.arabic_fold_plan(bundle(accepted=[
            {"code": "arabic-fold-match-thin", "reason": ""},
            {"code": "arabic-fold-nope", "reason": "سبب"}]))
        self.assertIn("arabic-fold-accept-no-reason", codes(plan))
        self.assertIn("arabic-fold-accept-unknown-code",
                      codes(plan))

    def test_check_rederives_and_coverage(self):
        plan = arabic_fold.arabic_fold_plan(bundle())
        result = arabic_fold.arabic_fold_check(plan)
        self.assertIs(result["arabic_fold_ready"], True)
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["coverage"]["enforced"], 6)
        self.assertEqual(result["coverage"]["guarantees"],
                         ["declared", "fold", "offsets", "search",
                          "verbatim", "output"])
        with self.assertRaises(ValueError):
            arabic_fold.arabic_fold_check({"kind": "other"})
        with self.assertRaises(ValueError):
            arabic_fold.arabic_fold_plan("nope")

    def test_report_and_text(self):
        report = arabic_fold.arabic_fold_report(
            arabic_fold.arabic_fold_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("SHIPS", report["text"])


class HandlerTests(unittest.TestCase):
    def test_handler_fold_mode(self):
        result = core.execute("text.arabic_fold", {
            "film": {"name": "dua-reel-v3"},
            "text": TEXT, "query": QUERY})
        self.assertEqual(result["capability"], "text.arabic_fold")
        body = result["result"]
        self.assertEqual(body["mode"], "fold")
        self.assertIs(body["arabic_fold_ready"], True)
        self.assertEqual(body["display"], TEXT)
        self.assertEqual(body["matches"][0]["original"],
                         "الْعَفْوَ وَالْعَافِيَةَ")

    def test_handler_fold_mode_rules(self):
        result = core.execute("text.arabic_fold", {
            "film": {"name": "dua-reel-v3"},
            "text": "العافية", "query": "العافية",
            "rules": {"taa_marbuta": False}})
        self.assertIs(result["result"]["arabic_fold_ready"], True)

    def test_handler_declared_mode(self):
        result = core.execute("text.arabic_fold", bundle())
        self.assertEqual(result["result"]["mode"], "declared")
        self.assertIs(result["result"]["arabic_fold_ready"], True)

    def test_handler_rejects_empty(self):
        with self.assertRaises(ValueError):
            core.execute("text.arabic_fold", {"film": {"name": "x"}})
        with self.assertRaises(ValueError):
            core.execute("text.arabic_fold",
                         {"text": TEXT, "query": QUERY,
                          "rules": {"nope": True}})

    def test_registered_and_planned(self):
        self.assertIn("text.arabic_fold", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 283)
        plan = core.plan("طي عربي بحث تشكيل مطابقة إزاحات")
        self.assertIn("text.arabic_fold",
                      [s["id"] for s in plan["steps"]])
        plan = core.plan("arabic fold search vocalization")
        self.assertIn("text.arabic_fold",
                      [s["id"] for s in plan["steps"]])


if __name__ == "__main__":
    unittest.main()
