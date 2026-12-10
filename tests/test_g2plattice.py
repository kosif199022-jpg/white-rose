"""اختبارات بوابة film.g2p (شبكة النطق المرشّحة).

نص إثبات القلم الحي نفسه (دعاء مشكول جيد بدرجة
production، وbeta/PER مرتفع تحذيري)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha ‏ba48209e…
والتحذيرية d16e8021… والسيئة 4 أخطاء بنفس الأكواد
والرسائل والحقائق.
"""
import copy
import hashlib
import json
import unittest

from white_rose import g2plattice

PEN_GOOD_SHA = ("ba48209e7a0c77c5ec2c1119d6b276e75b0a5778"
                "f363748235def1cd58f519e9")
PEN_WARN_SHA = ("d16e8021fb8bfe2785eb18e0895cc165aa745d9"
                "152018d3eea50c17725d1d4c3")
TEXT = "اللَّهُمَّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي"
SOURCE = {"engine": "pen-g2p-spec", "licence": "Apache-2.0",
          "tier": "production", "per_percent": 4.2,
          "use": "production"}


def bundle(rendered=None, film=None, source=None, text=TEXT,
           **extra):
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = g2plattice.g2p_lattice_compile(
            text,
            tier=source.get("tier", "production")
            if source.get("tier") in g2plattice.G2P_TIERS
            else "production",
            per_percent=source.get("per_percent"),
            source=source)
    out = {"film": ({"name": "dua-thursday-v1"}
                    if film is None else film),
           "source": source, "text": text, "dialect": "msa",
           "rendered": rendered,
           "status": rendered.get("status"), "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        lat = g2plattice.g2p_lattice_compile(
            TEXT, tier="production", per_percent=4.2,
            source=SOURCE)
        self.assertEqual(lat["sha256"], PEN_GOOD_SHA)
        self.assertEqual(lat["word_count"], 7)
        self.assertEqual(lat["ambiguous_share"], 0.0)
        self.assertEqual(lat["mean_entropy"], 0.216112)
        self.assertEqual(lat["vocal_ratio"], 1.0)
        self.assertEqual(lat["unknown"], [])
        self.assertTrue(lat["production_allowed"])
        self.assertEqual(
            lat["best_ipa"],
            "allahumma aʃraħ liː sˤadriː wajassir liː ʔamriː")

    def test_candidate_rules_and_costs(self):
        lat = g2plattice.g2p_lattice_compile(
            TEXT, per_percent=4.2, source=SOURCE)
        first = lat["words"][0]["candidates"]
        self.assertEqual(
            [(c["ipa"], c["cost"], c["rule"]) for c in first],
            [("allahumma", 0.0, "declared-dialect"),
             ("allahumm", 0.8, "pausal"),
             ("illahumm", 1.2, "other-dialect:egyptian")])
        self.assertAlmostEqual(
            sum(c["prob"] for c in first), 1.0, places=5)
        self.assertEqual(lat["words"][0]["margin"], 0.8)
        self.assertFalse(lat["words"][0]["ambiguous"])

    def test_unwritten_vowels_costed_never_chosen(self):
        lat = g2plattice.g2p_lattice_compile(
            "كتب الولد الدرس", per_percent=1.0)
        word = lat["words"][0]
        self.assertEqual(word["best"], "ktb")
        self.assertEqual(
            [c["rule"] for c in word["candidates"]],
            ["declared-dialect", "unwritten-vowel:a",
             "unwritten-vowel:i", "unwritten-vowel:u"])
        self.assertTrue(word["ambiguous"])

    def test_max_candidates_trims_ranked_list(self):
        lat = g2plattice.g2p_lattice_compile(
            TEXT, per_percent=4.2, max_candidates=1)
        self.assertTrue(all(
            len(w["candidates"]) == 1 for w in lat["words"]))
        self.assertTrue(all(
            w["margin"] is None for w in lat["words"]))

    def test_egyptian_dialect_declared(self):
        lat = g2plattice.g2p_lattice_compile(
            TEXT, dialect="مصري", per_percent=4.2)
        self.assertEqual(lat["dialect"], "egyptian")
        self.assertEqual(lat["words"][0]["best"], "illahumm")

    def test_production_allowed_needs_tier_and_per(self):
        for tier, per, allowed in (
                ("production", 4.2, True),
                ("beta", 25.0, True),
                ("beta", 25.1, False),
                ("skeleton", 4.2, False),
                ("production", None, False)):
            lat = g2plattice.g2p_lattice_compile(
                TEXT, tier=tier, per_percent=per)
            self.assertEqual(lat["production_allowed"],
                             allowed, (tier, per))

    def test_png_bytes_deterministic(self):
        a = g2plattice.g2p_png_bytes(
            TEXT, tier="production", per_percent=4.2)
        b = g2plattice.g2p_png_bytes(
            TEXT, tier="production", per_percent=4.2)
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG"))

    def test_invalid_text_dialect_tier_refused(self):
        for kwargs in ({"text": ""}, {"text": None},
                       {"text": TEXT, "dialect": "levantine"},
                       {"text": TEXT, "tier": "gold"}):
            with self.assertRaises(ValueError):
                g2plattice.g2p_lattice_compile(**kwargs)

    def test_per_and_candidates_validated(self):
        for kwargs in ({"per_percent": -1},
                       {"per_percent": 101},
                       {"per_percent": True},
                       {"per_percent": "4.2"},
                       {"max_candidates": 0},
                       {"max_candidates": 9},
                       {"max_candidates": True}):
            with self.assertRaises(ValueError):
                g2plattice.g2p_lattice_compile(TEXT, **kwargs)

    def test_budgets_refuse_never_truncate(self):
        with self.assertRaises(ValueError):
            g2plattice.g2p_lattice_compile("لِي " * 700)
        with self.assertRaises(ValueError):
            g2plattice.g2p_lattice_compile(
                " ".join(["لِي"] * 201))


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle()))
        self.assertTrue(report["ok"])
        self.assertTrue(report["g2p_ready"])
        self.assertTrue(report["g2p_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(report["facts"]["tier"],
                         "production")
        self.assertEqual(
            report["text"],
            "g2p: 0 error(s), 0 warning(s), "
            "g2p_ready=True — SHIPS")

    def test_pen_warn_beta_and_per_elevated(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(source={
                "engine": "pen-g2p-spec",
                "licence": "Apache-2.0", "tier": "beta",
                "per_percent": 18.0, "use": "production"})))
        self.assertTrue(report["ok"])
        self.assertFalse(report["g2p_ready"])
        self.assertFalse(report["g2p_verified"])
        self.assertEqual(report["warnings"], 2)
        self.assertEqual(codes(report),
                         ["g2p-beta-production",
                          "g2p-per-elevated"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(
            g2plattice.g2p_lattice_compile(
                TEXT, tier="skeleton", per_percent=4.2,
                source={"engine": "pen-g2p-spec",
                        "licence": "Apache-2.0",
                        "tier": "skeleton",
                        "per_percent": 4.2,
                        "use": "production"}))
        rendered["sha256"] = "0" * 64
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(
                rendered=rendered, film={"name": ""},
                source={"engine": "borrowed g2p",
                        "licence": "unknown",
                        "tier": "skeleton",
                        "per_percent": 4.2,
                        "use": "production"})))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "g2p-film-undeclared",
            "g2p-licence-unknown",
            "g2p-production-below-tier",
            "g2p-rendered-mismatch"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["g2p_ready"])

    def test_undeclared_source_licence_tier(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(source={})))
        self.assertIn("g2p-source-undeclared", codes(report))
        self.assertIn("g2p-licence-unknown", codes(report))
        self.assertIn("g2p-tier-unknown", codes(report))
        self.assertIn("g2p-per-undeclared", codes(report))

    def test_per_high_is_error(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(source=dict(
                SOURCE, per_percent=30.0))))
        self.assertIn("g2p-per-high", codes(report))
        self.assertFalse(report["ok"])

    def test_too_few_words(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(text="لِي صَدْرِي")))
        self.assertIn("g2p-too-few-words", codes(report))

    def test_invalid_input_code(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(
                text="", rendered={"status": "completed"})))
        self.assertIn("g2p-invalid-input", codes(report))

    def test_unknown_chars_error(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(
                text="اللَّهُمَّ اشْرَحْ لِي صَدْرِي xyz")))
        self.assertIn("g2p-unknown-chars", codes(report))
        self.assertFalse(report["ok"])

    def test_unvocalised_ambiguous_and_weak(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(
                text="اللهم اشرح لي صدري ويسر لي أمري")))
        self.assertIn("g2p-ambiguous-high", codes(report))
        self.assertIn("g2p-weak-vocalisation",
                      codes(report))

    def test_measured_mismatch(self):
        rendered = g2plattice.g2p_lattice_compile(
            TEXT, tier="production", per_percent=4.2,
            source=SOURCE)
        rendered["mean_entropy"] = 9.9
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(rendered=rendered)))
        self.assertIn("g2p-measured-mismatch",
                      codes(report))

    def test_status_unknown_and_failed(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(status="running")))
        self.assertIn("g2p-status-unknown", codes(report))
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(status="failed")))
        self.assertIn("g2p-output-failed", codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        warn_source = {"engine": "pen-g2p-spec",
                       "licence": "Apache-2.0",
                       "tier": "beta", "per_percent": 18.0,
                       "use": "production"}
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(
                source=warn_source,
                accepted=[
                    {"code": "g2p-beta-production",
                     "reason": "listened word by word"},
                    {"code": "g2p-per-elevated",
                     "reason": "checked against audio"}])))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["g2p-beta-production",
                          "g2p-per-elevated"])
        self.assertFalse(report["g2p_verified"])
        self.assertFalse(report["g2p_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = g2plattice.g2p_report(
            g2plattice.g2p_plan(bundle(
                source=dict(SOURCE, tier="beta",
                            per_percent=18.0),
                accepted=[{"code": "g2p-beta-production",
                           "reason": ""},
                          {"code": "g2p-nope",
                           "reason": "x"}])))
        self.assertIn("g2p-accept-no-reason", codes(report))
        self.assertIn("g2p-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = g2plattice.g2p_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "lattice", "ambiguity",
                          "tier", "honesty", "output"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            g2plattice.g2p_plan("nope")
        with self.assertRaises(ValueError):
            g2plattice.g2p_check({"kind": "strokeir"})


class HandlerTests(unittest.TestCase):
    def test_handler_registered_in_module(self):
        self.assertEqual(g2plattice.CAPABILITY, "film.g2p")
        self.assertIn("film.g2p", g2plattice.HANDLERS)
        self.assertIn("film.g2p", g2plattice.INFO)

    def test_handler_measure_mode(self):
        r = g2plattice.HANDLERS["film.g2p"]({
            "film": {"name": "dua-thursday-v1"},
            "source": SOURCE, "text": TEXT})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.g2p")
        self.assertTrue(r["g2p_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = g2plattice.HANDLERS["film.g2p"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["g2p_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            g2plattice.HANDLERS["film.g2p"]({"film": {}})
        with self.assertRaises(ValueError):
            g2plattice.HANDLERS["film.g2p"]("nope")

    def test_demo_file_hash(self):
        with open("examples/g2plattice_demo.json",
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
        self.assertEqual(
            demo["g2p_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["g2p_failure"]["errors"], 4)


if __name__ == "__main__":
    unittest.main()
