"""An ordinary directing brief consults the installed rule corpus."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from white_rose import advisor, book_rules


class AdvisorLessonTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        scope = mock.patch.multiple(book_rules, _ROOT=str(self.root), _cache={})
        scope.start()
        self.addCleanup(scope.stop)
        (self.root / "index.json").write_text(json.dumps({
            "domains": {"drawing": {"file": "drawing.jsonl"}}
        }), encoding="utf-8")
        (self.root / "drawing.jsonl").write_text(json.dumps({
            "id": "fixture-horizon", "type": "rule", "domain": "drawing",
            "domain_ar": "رسم", "rule": "خط الأفق ونقطة التلاشي",
            "idea": "حدّد خط الأفق أولًا عند تكوين المشهد بالمنظور.",
            "sources": ["مرجع اختبار"]
        }) + "\n", encoding="utf-8")

    def test_bundled_lessons_are_used_without_explicit_rules(self):
        out = advisor.advise({"brief": "رسم مشهد خط الأفق ونقطة التلاشي"})
        review = out["prompt_bundle"]["lesson_review"]
        self.assertEqual(review["status"], "retrieved_for_review")
        self.assertEqual(review["references"][0]["id"], "fixture-horizon")
        self.assertFalse(out["rule_application_proven"])
        self.assertEqual(out["rules_retrieved_for_review"], [])

    def test_explicit_rules_remain_separate(self):
        out = advisor.advise({"brief": "رسم مشهد الأفق", "rules": [
            {"id": "owner-1", "title": "الأفق", "source": "المالك", "text": "حد واضح"}
        ]})
        self.assertEqual(out["rules_retrieved_for_review"][0]["id"], "owner-1")
        self.assertEqual(out["prompt_bundle"]["lesson_review"]["references"][0]["id"],
                         "fixture-horizon")

    def test_no_match_is_explicit(self):
        result = advisor.advise({"brief": "zqxvxyz"})
        self.assertEqual(result["prompt_bundle"]["lesson_review"],
                         {"status": "no_match", "references": []})
        self.assertTrue(result["requires_review"])

    def test_missing_corpus_is_not_claimed_as_ready(self):
        (self.root / "index.json").unlink()
        result = advisor.advise({"brief": "رسم الأفق"})
        self.assertEqual(result["prompt_bundle"]["lesson_review"],
                         {"status": "library_unavailable", "references": []})
