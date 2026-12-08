"""Bounded offline audit preparation for synthetic records; no opinion or compliance claim."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, localcontext
from hashlib import sha256
import json
import re
import unicodedata

_LIMIT = 10_000
_SHA = re.compile(r"[0-9a-fA-F]{64}")
_AMOUNT = re.compile(r"(?:0|[1-9][0-9]{0,14})(?:\.[0-9]{1,6})?")


def _items(payload, key):
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")
    rows = payload.get(key)
    if not isinstance(rows, list) or len(rows) > _LIMIT:
        raise ValueError(f"{key} must be an array of at most {_LIMIT} entries")
    return rows


def _text(value, field, maximum=120):
    if not isinstance(value, str) or len(value) > maximum * 2:
        raise ValueError(f"Invalid {field}")
    value = unicodedata.normalize("NFC", value).strip()
    if not 1 <= len(value) <= maximum or not value.isprintable():
        raise ValueError(f"Invalid {field}")
    return value


def _digest(value, field):
    if not isinstance(value, str) or not _SHA.fullmatch(value):
        raise ValueError(f"{field} must be a 64-digit hexadecimal SHA-256")
    return value.lower()


def _canon(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def provenance_register(payload):
    """Chain caller-provided digests, not file bytes. Order matters; no timestamp assertion."""
    docs = _items(payload, "documents")
    tip = _digest(payload["previous_sha256"], "previous_sha256") if "previous_sha256" in payload else "0" * 64
    origin = tip
    receipts = []
    seen = set()
    for doc in docs:
        if not isinstance(doc, dict):
            raise ValueError("Every document must be an object")
        key = _text(doc.get("id"), "document id")
        if key in seen:
            raise ValueError("Document IDs must be unique in a batch")
        seen.add(key)
        metadata = {"id": key, "content_sha256": _digest(doc.get("content_sha256"), "content_sha256")}
        if "kind" in doc:
            metadata["kind"] = _text(doc["kind"], "kind", 60)
        if "recorded_date" in doc:
            stamp = _text(doc["recorded_date"], "recorded_date", 10)
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", stamp):
                raise ValueError("recorded_date must be YYYY-MM-DD")
            metadata["recorded_date"] = date.fromisoformat(stamp).isoformat()
        receipt = {"previous_sha256": tip, "metadata": metadata}
        tip = sha256(b"white-rose:audit-register:v1\0" + _canon(receipt)).hexdigest()
        receipts.append({**receipt, "entry_sha256": tip})
    return {"format": "white-rose.audit-register.v1", "entry_count": len(receipts),
            "starting_sha256": origin, "tip_sha256": tip, "entries": receipts,
            "scope": "metadata_chain_only_not_file_authentication"}


def reproducible_sample(payload):
    """Rank unique normalized IDs by seed-derived digest without replacement."""
    ids = [_text(s, "population ID") for s in _items(payload, "population")]
    if len(set(ids)) != len(ids):
        raise ValueError("Each normalized population ID must be unique")
    seed = _text(payload.get("seed"), "seed", 128)
    size = payload.get("size")
    if type(size) is not int or not 0 <= size <= len(ids):
        raise ValueError("size must be an integer from zero through population size")
    def rank(item):
        return sha256(b"white-rose:audit-sample:v1\0" + _canon([seed, item])).hexdigest()
    ranked = sorted((rank(item), item) for item in ids)
    return {"algorithm":"sha256_rank_v1", "population_count":len(ids), "sample_count":size,
            "population_sha256":sha256(_canon(sorted(ids))).hexdigest(),
            "selected":[{"id":item, "rank_sha256":digest} for digest,item in ranked[:size]],
            "scope":"reproducible_selection_only_not_sample_sufficiency"}


def _money(value):
    if not isinstance(value, str) or len(value) > 22 or not _AMOUNT.fullmatch(value):
        raise ValueError("Expected a nonnegative ASCII decimal string, up to six fractional digits")
    return Decimal(value)


def journal_flags(payload):
    """Describe arithmetic exceptions without treating them as proof of fraud."""
    rows = _items(payload, "lines")
    totals = defaultdict(lambda:[Decimal(0), Decimal(0), 0])
    counts = Counter()
    flagged = []
    with localcontext() as ctx:
        ctx.prec = 32
        for index, row in enumerate(rows, 1):
            if not isinstance(row, dict):
                raise ValueError("Each journal line must be an object")
            entry = _text(row.get("entry_id"), "entry_id")
            account = _text(row.get("account"), "account")
            debit, credit = _money(row.get("debit")), _money(row.get("credit"))
            v = totals[entry]
            v[0] += debit
            v[1] += credit
            v[2] += 1
            counts[entry, account, debit, credit] += 1
            if (not debit and not credit) or (debit and credit):
                flagged.append({"row":index,"reason":"zero_sides" if not debit and not credit else "both_sides"})
        return {"line_count":len(rows), "entry_count":len(totals),
                "unbalanced_entries":[{"entry_id":k,"debit":format(v[0],"f"),"credit":format(v[1],"f"),
                                       "difference":format(v[0]-v[1],"f"),"line_count":v[2]}
                                      for k,v in sorted(totals.items()) if v[0] != v[1]],
                "flagged_lines":flagged,
                "repeated_line_patterns":[{"entry_id":k[0],"account":k[1],"debit":format(k[2],"f"),
                                           "credit":format(k[3],"f"),"count":n}
                                          for k,n in sorted(counts.items()) if n > 1],
                "scope":"arithmetic_and_duplicate_indicators_only"}


HANDLERS = {
    "audit.provenance": provenance_register,
    "audit.sample": reproducible_sample,
    "audit.journal_flags": journal_flags,
}
INFO = {
    "audit.provenance": ("سلسلة بصمات توثيقية للبيانات الوصفية المقدمة دون قراءة ملفات",
                         "documents[{id,content_sha256,kind?,recorded_date?}], previous_sha256?"),
    "audit.sample": ("اختيار عينة قابلة لإعادة الإنتاج من معرفات فريدة دون تكرار",
                     "population[str], seed, size"),
    "audit.journal_flags": ("فحص توازن القيود ومؤشرات تكرار السطور حسابيًا",
                            "lines[{entry_id,account,debit,credit}]"),
}
