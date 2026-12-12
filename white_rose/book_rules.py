"""بحث قواعد وأفكار الكتب (think.book_rules).

قاعدة معرفة الوردة البيضاء من دروس كتب القلم الحي
المحسوبة (629 درسًا: 615 + 14 مرفقات) بعد تحويلها
إلى قواعد وأفكار بصياغتنا الخاصة — لا نصوص كتب،
لا صفحات ممسوحة، لا صور، لا كود منسوخ. البيانات
في ``knowledge/rules/<domain>.jsonl`` مع فهرس
``index.json`` وقائمة الدروس ``lessons.json``؛ كل
سجل له معرف ومجال وقاعدة وفكرة ومصدره كعنوان درس.

- :func:`stats` عدّادات الفهرس.
- :func:`search` بحث معجمي عربي/إنجليزي بترتيب
  ``knowledge.retrieve`` بعد تصفية المجال/النوع.
- البوابة ``think.book_rules`` تستقبل
  ``{query, domain?, type?, limit?}``.

حد صريح: البحث معجمي لا تحقق من صحة القاعدة؛
القواعد مستخلصة بصياغتنا من الدروس، والمصدر
عنوان الدرس فقط.
"""

import json
import os

from . import knowledge as _knowledge

CAPABILITY = "think.book_rules"

_ROOT = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "knowledge", "rules")
_cache = {}


def _load(domain=None):
    key = domain or "*"
    if key in _cache:
        return _cache[key]
    index_path = os.path.join(_ROOT, "index.json")
    with open(index_path, encoding="utf-8") as fh:
        index = json.load(fh)
    domains = index["domains"]
    if domain is not None and domain not in domains:
        raise ValueError("unknown domain: " + str(domain))
    records = []
    for slug in sorted(domains):
        if domain is not None and slug != domain:
            continue
        path = os.path.join(_ROOT, domains[slug]["file"])
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    records.append(json.loads(line))
    _cache[key] = (index, records)
    return _cache[key]


def stats():
    index, records = _load()
    return {
        "lessons": index["lessons"],
        "records": len(records),
        "rules": sum(1 for r in records if r["type"] == "rule"),
        "ideas": sum(1 for r in records if r["type"] == "idea"),
        "domains": {slug: info["records"]
                    for slug, info in sorted(index["domains"].items())},
    }


def search(query, domain=None, record_type=None, limit=5):
    if not isinstance(query, str) or not 1 <= len(query.strip()) <= 2000:
        raise ValueError("supply a query (1-2000 characters)")
    if record_type is not None and record_type not in ("rule", "idea"):
        raise ValueError("type must be rule or idea")
    if type(limit) is not int or not 1 <= limit <= 30:
        raise ValueError("limit must be 1-30")
    _, records = _load(domain)
    if record_type is not None:
        records = [r for r in records if r["type"] == record_type]
    # Pre-filter lexically so the delegate stays within its 10,000 cap,
    # then let knowledge.retrieve do the ranking.
    qtokens = _knowledge.tokens(query)
    scored = []
    for rec in records:
        score = (3 * len(qtokens & _knowledge.tokens(rec["rule"])) +
                 len(qtokens & _knowledge.tokens(rec["idea"])))
        if score:
            scored.append((-score, rec["id"], rec))
    scored.sort(key=lambda item: (item[0], item[1]))
    candidates = [rec for _, _, rec in scored[:10000]]
    if not candidates:
        return {"type": "book_rules", "matches": [], "no_match": True,
                "method": "lexical; not verification of claim"}
    ranked = _knowledge.retrieve({
        "query": query,
        "rules": [{"id": rec["id"], "title": rec["rule"][:6000],
                   "text": rec["idea"][:6000],
                   "source": "؛ ".join(rec["sources"])[:6000]}
                  for rec in candidates],
        "limit": limit,
    })
    by_id = {rec["id"]: rec for rec in candidates}
    matches = []
    for match in ranked["matches"]:
        rec = by_id[match["id"]]
        matches.append({
            "id": rec["id"], "type": rec["type"],
            "domain": rec["domain"], "domain_ar": rec["domain_ar"],
            "rule": rec["rule"], "idea": rec["idea"],
            "sources": rec["sources"], "score": match["score"],
        })
    return {"type": "book_rules", "matches": matches,
            "no_match": not matches,
            "method": "lexical; not verification of claim"}


def book_rules(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    return search(payload.get("query"), domain=payload.get("domain"),
                  record_type=payload.get("type"),
                  limit=payload.get("limit", 5))


HANDLERS = {"think.book_rules": book_rules}
INFO = {"think.book_rules": (
    "بحث قواعد وأفكار دروس الكتب المحولة بصياغتنا مع المصدر",
    "query, domain?, type?, limit?")}
