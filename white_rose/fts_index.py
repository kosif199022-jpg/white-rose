"""فهرس بحث نصي كامل (FTS) فوق قواعد/قدرات الوردة.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
kosif-omni (kosif199022-jpg/kosif-omni @ a5d3c64d) و think
(kosif199022-jpg/think @ 4fb0c8c5) — دراسة النموذج فقط، لا
نسخ حرفي للكود ولا استيراد من أي مستودع قديم:

* المدخل: مستندات، كل مستند قاموس ``{"id", "title", "text",
  "kind"}`` — ``id`` معرّف نصي غير فارغ، و``title`` عنوان،
  و``text`` نص قابل للبحث، و``kind`` نوع المستند (مثل ``rule``
  أو ``note``؛ الافتراضي ``"document"``).
* المخرج: فهرس SQLite FTS5 في الذاكرة أو في ملف (``build_index``)،
  ودالة بحث (``search_index``) تعيد النتائج مرتبة بالأهمية
  (``bm25`` تصاعديًا ثم ``id`` لكسر التعادل) مع مقتطف
  ``snippet`` حول المطابقة، وحالة «لا نتائج» صريحة (``count == 0``
  و``results == []``).
* العربي يُعامَل كنص عادي بتوكنيزر ``unicode61`` الافتراضي:
  لا تطبيع ولا تجريد ولا إزالة تشكيل — التشكيل جزء من الرمز،
  فالبحث بلا تشكيل لا يطابق نصًا مشكولًا والعكس صحيح.
* تحديث مستند يعيد فهرسته: الإدخال بنفس ``id`` يحذف النسخة
  القديمة ثم يدخل الجديدة (حذف ثم إدخال في معاملة واحدة).
* كل شيء من المكتبة القياسية (``sqlite3``)؛ لا اعتماديات خارجية.

القيود: البحث ``AND`` بين كلمات الاستعلام (كل الكلمات يجب أن
تظهر في المستند)، ولا بحث بالبادئة ولا تصحيح إملائي ولا مرادفات
ولا ترتيب دلالي — مطابقة رموز حرفية فقط. الاستعلامات تُنظَّف
من محارف صياغة FTS5 الخاصة قبل البناء فلا تُحقَن صياغة عبرها.
الفهرس في الذاكرة يختفي بإغلاقه؛ الملف يبقى على القرص ويُعاد
فتحه بـ ``build_index([], path)`` ثم إضافة المستندات.

طريقة القبول: ``python3 -m unittest tests.test_fts_index -v``
من جذر المستودع — كل الاختبارات تمر، ومنها: فهرسة مستندات
تركيبية، بحث يعيد نتائج مرتبة، بحث بلا نتائج، تحديث مستند
يعيد فهرسته، وبحث عربي.
"""

import json
import os
import sqlite3

FTS_KIND = "white-rose-fts/1"

CAPABILITY = "think.fts_index"

_FINDING_CODES = ("no-documents", "missing-field", "empty-text",
                  "empty-title", "duplicate-id")


def _clean_query(query):
    """نظّف استعلامًا نصيًا إلى صياغة FTS5 آمنة.

    يقسّم على الفراغات، ويحذف محارف الصياغة الخاصة
    (``" * ( ) : ^``)، ويغلّف كل كلمة بين علامتي تنصيص مع
    مضاعفة أي تنصيص داخلي، ويربط الكلمات بـ ``AND``.
    يعيد ``None`` إن لم تبقَ أي كلمة.
    """
    if not isinstance(query, str):
        raise ValueError("fts_index: query must be a string")
    terms = []
    for raw in query.split():
        term = raw.strip("\"*():^")
        if term:
            terms.append('"%s"' % term.replace('"', '""'))
    if not terms:
        return None
    return " AND ".join(terms)


def _normalize_document(doc):
    """تحقّق من مستند واحد وطبّعه؛ خطأ صريح على الحقل الناقص."""
    if not isinstance(doc, dict):
        raise ValueError("fts_index: each document must be a dict")
    doc_id = doc.get("id")
    if not isinstance(doc_id, str) or not doc_id.strip():
        raise ValueError("fts_index: document id must be a "
                         "non-empty string")
    title = doc.get("title", "")
    if not isinstance(title, str):
        raise ValueError("fts_index: title of %r must be a string"
                         % doc_id)
    text = doc.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("fts_index: text of %r must be a "
                         "non-empty string" % doc_id)
    kind = doc.get("kind", "document")
    if not isinstance(kind, str) or not kind.strip():
        raise ValueError("fts_index: kind of %r must be a "
                         "non-empty string" % doc_id)
    return {"id": doc_id, "title": title, "text": text,
            "kind": kind}


def _validate_documents(documents):
    """تحقّق من قائمة المستندات وطبّعها؛ القائمة الفارغة خطأ."""
    if not isinstance(documents, (list, tuple)):
        raise ValueError("fts_index: documents must be a list")
    if not documents:
        raise ValueError("fts_index: no documents to index")
    return [_normalize_document(d) for d in documents]


class FTSIndex:
    """فهرس FTS5 حي: اتصال SQLite + جدول افتراضي واحد.

    ``path`` هو ``None`` للذاكرة أو مسار ملف على القرص. يدعم
    الاستخدام كمدير سياق (``with build_index(...) as idx``).
    """

    def __init__(self, path=None):
        self.path = path
        self.conn = sqlite3.connect(":memory:" if path is None
                                    else path)
        self.conn.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS docs USING "
            "fts5(id UNINDEXED, title, text, kind UNINDEXED, "
            "tokenize='unicode61')")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def close(self):
        """أغلق الاتصال؛ فهرس الذاكرة يختفي هنا."""
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def upsert(self, doc):
        """أدخل مستندًا أو حدّثه: حذف النسخة القديمة ثم إدخال."""
        clean = _normalize_document(doc)
        with self.conn:
            self.conn.execute("DELETE FROM docs WHERE id = ?",
                              (clean["id"],))
            self.conn.execute(
                "INSERT INTO docs (id, title, text, kind) "
                "VALUES (?, ?, ?, ?)",
                (clean["id"], clean["title"], clean["text"],
                 clean["kind"]))
        return clean["id"]

    def add_many(self, documents):
        """أدخل قائمة مستندات؛ يعيد عدد المُدخَل."""
        clean = _validate_documents(documents)
        with self.conn:
            for doc in clean:
                self.conn.execute(
                    "DELETE FROM docs WHERE id = ?", (doc["id"],))
                self.conn.execute(
                    "INSERT INTO docs (id, title, text, kind) "
                    "VALUES (?, ?, ?, ?)",
                    (doc["id"], doc["title"], doc["text"],
                     doc["kind"]))
        return len(clean)

    def count(self):
        """عدد المستندات المفهرسة حاليًا."""
        row = self.conn.execute("SELECT COUNT(*) FROM docs").fetchone()
        return row[0]

    def document_ids(self):
        """معرّفات المستندات المفهرسة مرتبة."""
        rows = self.conn.execute(
            "SELECT id FROM docs ORDER BY id").fetchall()
        return [r[0] for r in rows]

    def search(self, query, limit=10):
        """ابحث وأعد ``{"query", "count", "results"}``.

        كل نتيجة ``{"id", "title", "kind", "rank", "snippet"}``؛
        ``rank`` قيمة ``bm25`` (الأصغر = الأهم) مقرّبة إلى 6
        منازل عشرية لثبات الإخراج، و``snippet`` مقتطف من عمود
        ``text`` حول المطابقة. استعلام فارغ أو بلا كلمات بعد
        التنظيف يعيد حالة «لا نتائج» لا خطأ.
        """
        if not isinstance(limit, int) or isinstance(limit, bool) \
                or limit < 1:
            raise ValueError("fts_index: limit must be a positive int")
        match = _clean_query(query)
        if match is None:
            return {"query": query, "count": 0, "results": []}
        rows = self.conn.execute(
            "SELECT id, title, kind, bm25(docs), "
            "snippet(docs, 2, '[', ']', '...', 12) FROM docs "
            "WHERE docs MATCH ? ORDER BY bm25(docs), id LIMIT ?",
            (match, limit)).fetchall()
        results = [{"id": r[0], "title": r[1], "kind": r[2],
                    "rank": round(float(r[3]), 6), "snippet": r[4]}
                   for r in rows]
        return {"query": query, "count": len(results),
                "results": results}


def build_index(documents, path=None):
    """ابنِ فهرسًا من مستندات (قائمة قد تكون فارغة لملف موجود).

    ``path=None`` يعني فهرسًا في الذاكرة؛ وإلا ملف SQLite على
    القرص يُنشَأ أو يُفتَح. قائمة فارغة مع ``path`` جديد تعيد
    فهرسًا فارغًا جاهزًا للإضافة عبر ``upsert``.
    """
    if not isinstance(documents, (list, tuple)):
        raise ValueError("fts_index: documents must be a list")
    index = FTSIndex(path)
    if documents:
        index.add_many(documents)
    return index


def search_index(index, query, limit=10):
    """ابحث في فهرس مبني؛ يعيد ما يعيده ``FTSIndex.search``."""
    if not isinstance(index, FTSIndex):
        raise ValueError("fts_index: index must come from build_index")
    return index.search(query, limit=limit)


def fts_index_plan(documents, queries=None, path=None):
    """خطّط فهرسًا: طبّع المستندات واحسب إحصاءاتها بلا بناء.

    ``queries`` استعلامات استكشافية اختيارية تُنفَّذ عند التقرير.
    الخطة قاموس جاهز لـ JSON يحمل المستندات المطبّعة.
    """
    clean = _validate_documents(documents)
    kinds = sorted({d["kind"] for d in clean})
    probes = []
    if queries is not None:
        if not isinstance(queries, (list, tuple)):
            raise ValueError("fts_index: queries must be a list")
        for q in queries:
            if not isinstance(q, str):
                raise ValueError("fts_index: each query must be "
                                 "a string")
            probes.append(q)
    return {"kind": FTS_KIND, "capability": CAPABILITY,
            "documents": clean, "document_count": len(clean),
            "total_chars": sum(len(d["text"]) for d in clean),
            "kinds": kinds, "queries": probes, "path": path}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != FTS_KIND
            or "documents" not in plan):
        raise ValueError("not an fts_index_plan dict")


def fts_index_check(plan):
    """افحص خطة فهرس؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    مستند بلا نص أو بلا معرّف خطأ، ومعرّف مكرر خطأ (النسخة
    الأخيرة تغلب عند البناء فتضيع الأولى بصمت)، وعنوان فارغ
    تحذير فقط.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    docs = plan["documents"]
    if not docs:
        add("no-documents", "error", "no documents to index",
            "give at least one document with id, title and text")
    seen = set()
    for doc in docs:
        doc_id = doc.get("id")
        if not isinstance(doc_id, str) or not doc_id.strip():
            add("missing-field", "error",
                "a document has no usable id",
                "every document needs a non-empty string id")
            continue
        if doc_id in seen:
            add("duplicate-id", "error",
                "duplicate id %r: the last copy wins at build time "
                "and the earlier one is lost" % doc_id,
                "give each document a unique id")
        seen.add(doc_id)
        if not isinstance(doc.get("text"), str) \
                or not doc.get("text", "").strip():
            add("empty-text", "error",
                "document %r has no searchable text" % doc_id,
                "give the document text or drop it")
        if not doc.get("title"):
            add("empty-title", "warning",
                "document %r has an empty title" % doc_id,
                "give the document a title so results read well")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def fts_index_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + نتائج الاستعلامات، جاهز لـ JSON.

    يبني فهرسًا مؤقتًا في الذاكرة وينفّذ استعلامات الخطة
    الاستكشافية (أو استعلامًا واحدًا افتراضيًا: أول كلمة من
    نص أول مستند) ثم يغلقه؛ لا يكتب ملفًا إلا إن حملت الخطة
    ``path``.
    """
    _require_plan(plan)
    check = fts_index_check(plan)
    queries = plan.get("queries") or []
    if not queries and plan["documents"]:
        first_text = plan["documents"][0]["text"]
        queries = [first_text.split()[0]] if first_text.split() \
            else []
    searches = []
    if check["ok"]:
        index = build_index(plan["documents"], path=plan.get("path"))
        try:
            for q in queries:
                searches.append(index.search(q))
        finally:
            index.close()
    result = {"capability": CAPABILITY, "kind": FTS_KIND,
              "document_count": plan["document_count"],
              "total_chars": plan["total_chars"],
              "kinds": plan["kinds"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "searches": searches}
    result["text"] = fts_index_text(plan)
    return result


def fts_index_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة ونتائج الاستعلامات."""
    _require_plan(plan)
    check = fts_index_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["FTS (%s): %d مستند، %d حرفًا، أنواع %s، %s"
             % (CAPABILITY, plan["document_count"],
                plan["total_chars"],
                ", ".join(plan["kinds"]) or "—", status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    if check["ok"]:
        index = build_index(plan["documents"], path=plan.get("path"))
        try:
            queries = plan.get("queries") or []
            if not queries and plan["documents"]:
                first = plan["documents"][0]["text"].split()
                queries = [first[0]] if first else []
            for q in queries:
                found = index.search(q)
                if found["count"]:
                    top = found["results"][0]
                    lines.append("«%s»: %d نتيجة، أولها %s (rank %s)"
                                 % (q, found["count"], top["id"],
                                    top["rank"]))
                else:
                    lines.append("«%s»: لا نتائج" % q)
        finally:
            index.close()
    return "\n".join(lines)


def fts_index_to_json(plan, path):
    """اكتب تقرير الخطة JSON حتميًا (مفاتيح مرتبة) إلى ``path``."""
    report = fts_index_report(plan)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2,
                  sort_keys=True)
        fh.write("\n")
    return report


# ---------------------------------------------------------- ربط السجل

def _fts_handler(payload):
    if not isinstance(payload, dict) or "documents" not in payload:
        raise ValueError("fts_index needs {'documents': [...], "
                         "'queries': [...]?}")
    queries = payload.get("queries")
    if queries is None and isinstance(payload.get("query"), str):
        queries = [payload["query"]]
    plan = fts_index_plan(payload["documents"], queries=queries,
                          path=payload.get("path"))
    return fts_index_report(plan)


HANDLERS = {"think.fts_index": _fts_handler}
INFO = {
    "think.fts_index": ("ابحث نصيًا كاملًا (FTS5) فوق مستندات "
                        "القواعد/القدرات — نتائج مرتبة بالأهمية "
                        "مع مقتطف", "documents, queries?"),
}
