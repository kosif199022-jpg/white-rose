"""اختبارات think.book_rules — قواعد وأفكار دروس الكتب.

تتحقق من سلامة مجموعة البيانات (الفهرس يطابق
الملفات، معرفات فريدة، لا سجلات فارغة، لا روابط
أو صور أو كتل كود)، ومن البحث العربي/الإنجليزي
وتصفية المجال والنوع ورفض المدخلات الفاسدة.
"""
import json
import os
import re
import unittest

from white_rose import book_rules

ROOT = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "knowledge", "rules")


def load_all():
    with open(os.path.join(ROOT, "index.json"), encoding="utf-8") as fh:
        index = json.load(fh)
    records = []
    for slug, info in index["domains"].items():
        path = os.path.join(ROOT, info["file"])
        rows = [json.loads(line) for line in
                open(path, encoding="utf-8") if line.strip()]
        assert len(rows) == info["records"], slug
        assert sum(1 for r in rows if r["type"] == "rule") == info["rules"]
        assert sum(1 for r in rows if r["type"] == "idea") == info["ideas"]
        records.extend(rows)
    return index, records


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index, cls.records = load_all()

    def test_counts(self):
        self.assertEqual(self.index["lessons"], 628)
        self.assertEqual(len(self.records),
                         self.index["totals"]["records_after_dedup"])
        self.assertEqual(
            sum(1 for r in self.records if r["type"] == "rule"),
            self.index["totals"]["rules_after_dedup"])
        self.assertEqual(
            sum(1 for r in self.records if r["type"] == "idea"),
            self.index["totals"]["ideas_after_dedup"])

    def test_unique_ids_and_schema(self):
        ids = [r["id"] for r in self.records]
        self.assertEqual(len(ids), len(set(ids)))
        for rec in self.records:
            self.assertIn(rec["type"], ("rule", "idea"))
            self.assertTrue(rec["rule"].strip())
            self.assertTrue(rec["idea"].strip())
            self.assertTrue(rec["sources"])
            self.assertIn(rec["domain"], self.index["domains"])

    def test_no_book_text_artifacts(self):
        for rec in self.records:
            blob = rec["rule"] + rec["idea"]
            self.assertNotIn("sandbox://", blob)
            self.assertNotIn("```", blob)
            self.assertIsNone(re.search(r"!\[[^\]]*\]\(", blob))

    def test_lessons_list(self):
        with open(os.path.join(ROOT, "lessons.json"),
                  encoding="utf-8") as fh:
            lessons = json.load(fh)
        self.assertEqual(len(lessons), 628)
        self.assertEqual(sum(x["audited_rules"] for x in lessons), 24494)


class SearchTests(unittest.TestCase):
    def test_stats(self):
        stats = book_rules.stats()
        self.assertEqual(stats["lessons"], 628)
        self.assertEqual(stats["records"],
                         stats["rules"] + stats["ideas"])

    def test_arabic_search(self):
        out = book_rules.search("خط الأفق نقطة التلاشي", limit=5)
        self.assertFalse(out["no_match"])
        self.assertTrue(out["matches"])
        self.assertTrue(all(m["sources"] for m in out["matches"]))

    def test_domain_and_type_filter(self):
        out = book_rules.search("المنظور", domain="drawing",
                                record_type="rule", limit=5)
        self.assertTrue(out["matches"])
        self.assertTrue(all(m["domain"] == "drawing" and
                            m["type"] == "rule" for m in out["matches"]))

    def test_handler_payload(self):
        out = book_rules.book_rules({"query": "قاعدة التكوين",
                                     "limit": 3})
        self.assertEqual(out["type"], "book_rules")
        self.assertLessEqual(len(out["matches"]), 3)

    def test_rejections(self):
        with self.assertRaises(ValueError):
            book_rules.search("")
        with self.assertRaises(ValueError):
            book_rules.search("منظور", domain="nope")
        with self.assertRaises(ValueError):
            book_rules.search("منظور", record_type="quote")
        with self.assertRaises(ValueError):
            book_rules.search("منظور", limit=0)


if __name__ == "__main__":
    unittest.main()
