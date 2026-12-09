"""اختبارات فهرس البحث النصي الكامل (white_rose.fts_index)."""
import os
import tempfile
import unittest

from white_rose import fts_index as fts

DOCS = [
    {"id": "r1", "title": "الوردة البيضاء",
     "text": "الوردة البيضاء ترسم وتكتب الشعر العربي",
     "kind": "rule"},
    {"id": "r2", "title": "قمر الليل",
     "text": "قمر قمر قمر يضيء الليل الهادئ",
     "kind": "rule"},
    {"id": "r3", "title": "قمر واحد",
     "text": "في السماء قمر واحد بعيد",
     "kind": "note"},
    {"id": "r4", "title": "the quick fox",
     "text": "the quick brown fox jumps over the lazy dog",
     "kind": "note"},
]


class BuildTests(unittest.TestCase):
    def test_build_indexes_all_documents(self):
        index = fts.build_index(DOCS)
        try:
            self.assertEqual(index.count(), 4)
            self.assertEqual(index.document_ids(),
                             ["r1", "r2", "r3", "r4"])
        finally:
            index.close()

    def test_empty_list_builds_empty_index(self):
        # قائمة فارغة مسموحة عند البناء (إعادة فتح ملف موجود)؛
        # أما الخطة فترفضها — انظر test_plan_empty_rejected.
        index = fts.build_index([])
        try:
            self.assertEqual(index.count(), 0)
        finally:
            index.close()

    def test_document_without_text_rejected(self):
        with self.assertRaises(ValueError):
            fts.build_index([{"id": "x", "title": "t",
                              "text": "   ", "kind": "note"}])

    def test_document_without_id_rejected(self):
        with self.assertRaises(ValueError):
            fts.build_index([{"title": "t", "text": "نص",
                              "kind": "note"}])

    def test_kind_defaults_to_document(self):
        plan = fts.fts_index_plan(
            [{"id": "x", "title": "t", "text": "نص بلا نوع"}])
        self.assertEqual(plan["documents"][0]["kind"], "document")
        self.assertEqual(plan["kinds"], ["document"])


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.index = fts.build_index(DOCS)

    def tearDown(self):
        self.index.close()

    def test_search_returns_ranked_results(self):
        found = fts.search_index(self.index, "قمر")
        self.assertEqual(found["count"], 2)
        # التكرار ثلاث مرات يرفع الأهمية: r2 قبل r3.
        self.assertEqual([r["id"] for r in found["results"]],
                         ["r2", "r3"])
        ranks = [r["rank"] for r in found["results"]]
        self.assertEqual(ranks, sorted(ranks))
        self.assertEqual(found["results"][0]["title"], "قمر الليل")

    def test_search_snippet_marks_match(self):
        found = self.index.search("الوردة")
        self.assertEqual(found["count"], 1)
        self.assertEqual(found["results"][0]["id"], "r1")
        self.assertIn("[الوردة]", found["results"][0]["snippet"])

    def test_search_no_results_state(self):
        found = self.index.search("زقزوق")
        self.assertEqual(found["count"], 0)
        self.assertEqual(found["results"], [])
        self.assertEqual(found["query"], "زقزوق")

    def test_search_multi_term_is_and(self):
        found = self.index.search("قمر الليل")
        self.assertEqual([r["id"] for r in found["results"]],
                         ["r2"])

    def test_search_empty_query_is_no_results_not_error(self):
        found = self.index.search("   ")
        self.assertEqual(found["count"], 0)
        self.assertEqual(found["results"], [])

    def test_search_limit(self):
        found = self.index.search("قمر", limit=1)
        self.assertEqual(found["count"], 1)
        self.assertEqual(found["results"][0]["id"], "r2")

    def test_search_bad_limit_rejected(self):
        with self.assertRaises(ValueError):
            self.index.search("قمر", limit=0)

    def test_arabic_search(self):
        found = self.index.search("الشعر العربي")
        self.assertEqual(found["count"], 1)
        self.assertEqual(found["results"][0]["id"], "r1")
        self.assertEqual(found["results"][0]["kind"], "rule")

    def test_english_search(self):
        found = self.index.search("quick fox")
        self.assertEqual(found["count"], 1)
        self.assertEqual(found["results"][0]["id"], "r4")


class UpdateTests(unittest.TestCase):
    def test_update_document_reindexes(self):
        index = fts.build_index(DOCS)
        try:
            self.assertEqual(index.search("زقزوق")["count"], 0)
            index.upsert({"id": "r3", "title": "زقزوق واحد",
                          "text": "في السماء زقزوق واحد بعيد",
                          "kind": "note"})
            self.assertEqual(index.count(), 4)
            self.assertEqual(
                [r["id"] for r in
                 index.search("زقزوق")["results"]], ["r3"])
            # الكلمة القديمة لم تعد في r3؛ بقيت في r2 فقط.
            self.assertEqual(
                [r["id"] for r in
                 index.search("قمر")["results"]], ["r2"])
        finally:
            index.close()

    def test_file_backed_index_persists(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "fts.db")
            first = fts.build_index(DOCS, path=path)
            first.close()
            second = fts.build_index([], path=path)
            try:
                self.assertEqual(second.count(), 4)
                self.assertEqual(
                    second.search("الوردة")["results"][0]["id"],
                    "r1")
            finally:
                second.close()


class PlanCheckReportTests(unittest.TestCase):
    def test_plan_empty_rejected(self):
        with self.assertRaises(ValueError):
            fts.fts_index_plan([])

    def test_plan_counts(self):
        plan = fts.fts_index_plan(DOCS, queries=["قمر", "زقزوق"])
        self.assertEqual(plan["document_count"], 4)
        self.assertEqual(plan["kinds"], ["note", "rule"])
        self.assertEqual(plan["total_chars"],
                         sum(len(d["text"]) for d in DOCS))
        self.assertEqual(plan["queries"], ["قمر", "زقزوق"])

    def test_check_clean_plan_ships(self):
        plan = fts.fts_index_plan(DOCS)
        check = fts.fts_index_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)

    def test_check_duplicate_id_is_error(self):
        docs = DOCS + [{"id": "r1", "title": "مكرر",
                        "text": "نص مكرر", "kind": "note"}]
        plan = {"kind": fts.FTS_KIND, "capability": fts.CAPABILITY,
                "documents": docs, "document_count": len(docs),
                "total_chars": 0, "kinds": ["note", "rule"],
                "queries": [], "path": None}
        check = fts.fts_index_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "duplicate-id"
                            for f in check["findings"]))

    def test_check_empty_title_is_warning_only(self):
        plan = fts.fts_index_plan(
            [{"id": "x", "title": "", "text": "نص بلا عنوان",
              "kind": "note"}])
        check = fts.fts_index_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "empty-title"
                            for f in check["findings"]))

    def test_report_runs_probe_queries(self):
        plan = fts.fts_index_plan(DOCS, queries=["قمر", "زقزوق"])
        report = fts.fts_index_report(plan)
        self.assertEqual(report["capability"], "think.fts_index")
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["searches"]), 2)
        self.assertEqual(report["searches"][0]["count"], 2)
        self.assertEqual(report["searches"][1]["count"], 0)
        self.assertIn("4 مستند", report["text"])
        self.assertIn("لا نتائج", report["text"])

    def test_report_text_names_top_hit(self):
        plan = fts.fts_index_plan(DOCS, queries=["الوردة"])
        self.assertIn("r1", fts.fts_index_text(plan))


class HandlerTests(unittest.TestCase):
    def test_handler_registered_and_runs(self):
        result = fts.HANDLERS["think.fts_index"](
            {"documents": DOCS, "queries": ["قمر"]})
        self.assertEqual(result["capability"], "think.fts_index")
        self.assertTrue(result["ok"])
        self.assertEqual(result["searches"][0]["count"], 2)

    def test_handler_single_query_key(self):
        result = fts.HANDLERS["think.fts_index"](
            {"documents": DOCS, "query": "الشعر"})
        self.assertEqual(result["searches"][0]["count"], 1)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            fts.HANDLERS["think.fts_index"]({})
        with self.assertRaises(ValueError):
            fts.HANDLERS["think.fts_index"]({"documents": "لا"})

    def test_info_names_capability(self):
        self.assertIn("think.fts_index", fts.INFO)
        purpose, inputs = fts.INFO["think.fts_index"]
        self.assertIn("FTS5", purpose)
        self.assertEqual(inputs, "documents, queries?")


if __name__ == "__main__":
    unittest.main()
