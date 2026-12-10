"""اختبارات بوابة film.deadcode (تدقيق الكود الميت).

مصدرا إثبات القلم الحي نفسهما (نظيف ومتسخ
بـ_orphan وتعريف public_api مكرر)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha
‏53175b23… والتحذيرية bf145b0c… والسيئة خطآن
بنفس الأكواد والرسائل والحقائق.
"""
import hashlib
import json
import unittest

from white_rose import deadcode

PEN_GOOD_SHA = ("53175b239087740ee3ed769c45d5d67e5df1774"
                "de101a4965bf809e00e720460")
PEN_WARN_SHA = ("bf145b0c6147d3496e6827d97f5ef1b0bdeed834"
                "bfe6dc83bb7e744a8bde0ac3")
CLEAN = ("def _helper(x):\n"
         "    return x + 1\n"
         "\n"
         "def _other(x):\n"
         "    return _helper(x) * 2\n"
         "\n"
         "def public_api(x):\n"
         "    return _other(x)\n")
DIRTY = CLEAN + ("\n"
                 "def _orphan(x):\n"
                 "    return x - 1\n"
                 "\n"
                 "def public_api(x):\n"
                 "    return _other(x) + 1\n")


def bundle(source=None, rendered=None, **over):
    source = CLEAN if source is None else source
    out = {"film": {"name": "audit-dua"},
           "module": "sample", "source_text": source,
           "external_texts": [], "allow": [],
           "status": "completed", "accepted": []}
    out.update(over)
    if rendered is None:
        rendered = deadcode.dead_code_audit(
            out["source_text"], module=out["module"],
            external_texts=out["external_texts"],
            allow=out["allow"])
    out["rendered"] = rendered
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(b):
    return deadcode.deadcode_report(
        deadcode.deadcode_plan(b))


class AuditTests(unittest.TestCase):
    def test_clean_facts_pen(self):
        a = deadcode.dead_code_audit(CLEAN, module="sample")
        self.assertEqual(a["sha256"], PEN_GOOD_SHA)
        self.assertEqual(a["top_level_defs"], 3)
        self.assertEqual(a["private_defs"], 2)
        self.assertEqual(a["dead"], [])
        self.assertEqual(a["dead_count"], 0)
        self.assertEqual(a["duplicates"], [])
        self.assertEqual(a["source_lines"], 9)

    def test_dirty_finds_dead_and_duplicate(self):
        a = deadcode.dead_code_audit(DIRTY, module="sample")
        self.assertEqual([e["name"] for e in a["dead"]],
                         ["_orphan"])
        self.assertEqual(a["dead_lines"], 2)
        self.assertEqual(a["duplicate_count"], 1)
        self.assertEqual(a["duplicates"][0]["name"],
                         "public_api")
        self.assertEqual(a["top_level_defs"], 5)
        self.assertEqual(a["private_defs"], 3)

    def test_external_reference_saves(self):
        a = deadcode.dead_code_audit(
            DIRTY, module="sample",
            external_texts=["from sample import _orphan"])
        self.assertEqual(a["dead"], [])

    def test_string_mention_conservative(self):
        src = CLEAN + ("\nREGISTRY = {'_orphan': None}\n"
                       "\ndef _orphan(x):\n"
                       "    return x\n")
        a = deadcode.dead_code_audit(src, module="sample")
        self.assertEqual(a["dead"], [])

    def test_docstring_mention_conservative(self):
        src = CLEAN + ('\n"""uses _orphan later"""\n'
                       "\ndef _orphan(x):\n"
                       "    return x\n")
        a = deadcode.dead_code_audit(src, module="sample")
        self.assertEqual(a["dead"], [])

    def test_public_never_dead(self):
        src = CLEAN + "\ndef unused_public(x):\n    return x\n"
        a = deadcode.dead_code_audit(src, module="sample")
        self.assertEqual(a["dead"], [])
        self.assertEqual(a["private_defs"], 2)

    def test_dunder_never_dead(self):
        src = CLEAN + "\ndef __setup__(x):\n    return x\n"
        a = deadcode.dead_code_audit(src, module="sample")
        self.assertEqual(a["dead"], [])

    def test_async_private_dead(self):
        src = CLEAN + "\nasync def _fetch(x):\n    return x\n"
        a = deadcode.dead_code_audit(src, module="sample")
        self.assertEqual([e["name"] for e in a["dead"]],
                         ["_fetch"])

    def test_nested_private_not_judged(self):
        src = CLEAN + ("\ndef outer(x):\n"
                       "    def _inner(y):\n"
                       "        return y\n"
                       "    return x\n")
        a = deadcode.dead_code_audit(src, module="sample")
        self.assertEqual(a["dead"], [])

    def test_self_recursive_is_referenced(self):
        src = CLEAN + ("\ndef _fact(x):\n"
                       "    return _fact(x - 1) if x else 1\n")
        a = deadcode.dead_code_audit(src, module="sample")
        self.assertEqual(a["dead"], [])

    def test_allow_and_stale(self):
        a = deadcode.dead_code_audit(
            DIRTY, module="sample",
            allow=["_orphan", "_ghost"])
        self.assertEqual(a["dead"], [])
        self.assertEqual(
            [e["name"] for e in a["allowed_dead"]],
            ["_orphan"])
        self.assertEqual(a["stale_allow"], ["_ghost"])

    def test_bad_input_raises(self):
        for args, kw in [
                (("def broken(:\n",), {}),
                (("  ",), {}),
                ((None,), {}),
                ((CLEAN,), {"module": ""}),
                ((CLEAN,), {"external_texts": [3]}),
                ((CLEAN,), {"allow": [""]}),
                ((CLEAN,), {"allow": [3]})]:
            with self.assertRaises(ValueError):
                deadcode.dead_code_audit(*args, **kw)

    def test_source_budget_refuses(self):
        big = "# x\n" * (
            deadcode.DEADCODE_MAX_SOURCE_CHARS // 4 + 1)
        with self.assertRaises(ValueError):
            deadcode.dead_code_audit(big, module="sample")

    def test_png_sheet(self):
        png = deadcode.deadcode_png_bytes(
            CLEAN, module="sample")
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(png), 1000)
        png = deadcode.deadcode_png_bytes(
            DIRTY, module="sample")
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")


class GateTests(unittest.TestCase):
    def test_good_ships_pen(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertTrue(report["deadcode_ready"])
        self.assertTrue(report["deadcode_verified"])
        self.assertTrue(report["complete"])
        self.assertEqual(report["by_code"], {})
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertIn("SHIPS", report["text"])

    def test_bad_pen_exact(self):
        report = report_of(bundle(DIRTY))
        self.assertEqual(codes(report), [
            "deadcode-dead-private",
            "deadcode-duplicate-defs"])
        self.assertEqual(report["errors"], 2)
        self.assertFalse(report["ok"])
        self.assertFalse(report["deadcode_ready"])
        self.assertIn("BLOCKED", report["text"])

    def test_warn_pen_exact(self):
        report = report_of(bundle(
            CLEAN + "\ndef _orphan(x):\n    return x - 1\n",
            allow=["_orphan", "_ghost"]))
        self.assertEqual(codes(report), [
            "deadcode-allowed-dead",
            "deadcode-stale-allow"])
        self.assertTrue(report["ok"])
        self.assertTrue(report["deadcode_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_film_undeclared(self):
        report = report_of(bundle(film={"name": ""}))
        self.assertEqual(set(codes(report)),
                         {"deadcode-film-undeclared"})

    def test_module_undeclared(self):
        b = bundle()
        b["module"] = ""
        # rendered was audited as sample; proof uses
        # fallback module name, so mismatch also fires
        report = report_of(b)
        self.assertIn("deadcode-module-undeclared",
                      codes(report))

    def test_too_few_defs(self):
        report = report_of(bundle(
            "def _a(x):\n    return _a(x)\n"))
        self.assertIn("deadcode-too-few-defs",
                      codes(report))

    def test_invalid_input_finding(self):
        b = bundle()
        b["source_text"] = "def broken(:\n"
        report = report_of(b)
        self.assertIn("deadcode-invalid-input",
                      codes(report))
        self.assertFalse(report["deadcode_verified"])

    def test_rendered_mismatch(self):
        b = bundle()
        b["rendered"] = dict(b["rendered"], dead_count=99)
        report = report_of(b)
        self.assertEqual(set(codes(report)),
                         {"deadcode-rendered-mismatch"})
        self.assertFalse(report["deadcode_verified"])

    def test_rendered_missing_incomplete(self):
        b = bundle()
        b["rendered"] = None
        report = report_of(b)
        self.assertFalse(report["complete"])
        self.assertFalse(report["deadcode_ready"])

    def test_status_unknown_and_failed(self):
        report = report_of(bundle(status="running"))
        self.assertIn("deadcode-status-unknown",
                      codes(report))
        report = report_of(bundle(status="failed"))
        self.assertEqual(set(codes(report)),
                         {"deadcode-output-failed"})

    def test_accepted_waives(self):
        report = report_of(bundle(DIRTY, accepted=[
            {"code": "deadcode-dead-private",
             "reason": "kept for next slice"},
            {"code": "deadcode-duplicate-defs",
             "reason": "known, fixing"}]))
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["waived"], [
            "deadcode-dead-private",
            "deadcode-duplicate-defs"])

    def test_accepted_needs_reason_and_real_code(self):
        report = report_of(bundle(DIRTY, accepted=[
            {"code": "deadcode-dead-private", "reason": ""},
            {"code": "deadcode-nope", "reason": "x"}]))
        self.assertIn("deadcode-accept-no-reason",
                      codes(report))
        self.assertIn("deadcode-accept-unknown-code",
                      codes(report))

    def test_coverage_six(self):
        cov = deadcode.deadcode_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"], [
            "declared", "parsed", "private", "referenced",
            "duplicates", "output"])
        self.assertEqual(len(deadcode.DEADCODE_GUARANTEES), 6)

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            deadcode.deadcode_plan("nope")
        with self.assertRaises(ValueError):
            deadcode.deadcode_check({"kind": "cohere"})

    def test_check_rederives(self):
        plan = deadcode.deadcode_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        self.assertEqual(
            deadcode.deadcode_check(plan)["findings"], [])


class HandlerTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(deadcode.CAPABILITY,
                         "film.deadcode")
        self.assertIn("film.deadcode", deadcode.HANDLERS)
        self.assertIn("film.deadcode", deadcode.INFO)

    def test_measure_mode(self):
        r = deadcode.HANDLERS["film.deadcode"]({
            "film": {"name": "audit-dua"},
            "module": "sample", "source_text": CLEAN})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.deadcode")
        self.assertTrue(r["deadcode_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        r = deadcode.HANDLERS["film.deadcode"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["deadcode_ready"])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            deadcode.HANDLERS["film.deadcode"]({"film": {}})
        with self.assertRaises(ValueError):
            deadcode.HANDLERS["film.deadcode"]("nope")

    def test_demo_file_hash(self):
        with open("examples/deadcode_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 186)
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
            demo["deadcode_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["deadcode_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
