"""Standalone reader navigation, annotation updates and audio cue sheets."""
from bisect import bisect_right
import re
import unicodedata

END = 86_400_000
FOLD = str.maketrans("أإآٱى", "ااااي")

def _ms(value, name):
    if type(value) is not int or not 0 <= value <= END:
        raise ValueError(f"{name}: expected integer milliseconds (0..{END})")
    return value

def _text(value, limit, name):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or "\x00" in value:
        raise ValueError(f"{name}: invalid text")
    return value

def _words(value):
    normalized = unicodedata.normalize("NFKC", value.casefold()).translate(FOLD)
    clean = "".join(c for c in normalized if c != "ـ" and not unicodedata.category(c).startswith("M"))
    return re.findall(r"[^\W_]+", clean)

def _spans(rows, label=False):
    if not isinstance(rows, list) or len(rows) > 10_000:
        raise ValueError("expected a list of at most 10,000 time ranges")
    results = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("time range must be an object")
        a = _ms(row.get("start_ms"), "start_ms")
        b = _ms(row.get("end_ms"), "end_ms")
        if a >= b:
            raise ValueError("expected start_ms < end_ms")
        data = {"start_ms": a, "end_ms": b}
        if label:
            data["text"] = _text(row.get("text"), 500, "cue text")
            if results and a < results[-1]["end_ms"]:
                raise ValueError("cues must be ordered and non-overlapping")
        results.append(data)
    return results

def seek(data):
    cues = _spans(data.get("cues"), True)
    t = _ms(data.get("at_ms"), "at_ms")
    i = bisect_right([c["start_ms"] for c in cues], t) - 1
    active = i >= 0 and t < cues[i]["end_ms"]
    return {"cue": cues[i] if active else None, "index": i if active else None,
            "next_start_ms": cues[i+1]["start_ms"] if i+1 < len(cues) else None}

def search(data):
    cues = _spans(data.get("cues"), True)
    query = _words(_text(data.get("query"), 240, "query"))
    limit = data.get("limit", 20)
    if not query or type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("expected a searchable word and limit 1..100")
    tokens, indices = [], []
    for i, cue in enumerate(cues):
        words = _words(cue["text"])
        tokens.extend(words)
        indices.extend([i] * len(words))
    # KMP keeps matching linear even on highly repetitive text.
    prefix = [0] * len(query)
    j = 0
    for i in range(1, len(query)):
        while j and query[i] != query[j]:
            j = prefix[j-1]
        if query[i] == query[j]:
            j += 1
        prefix[i] = j
    found, seen = [], set()
    j = 0
    for i, token in enumerate(tokens):
        while j and token != query[j]:
            j = prefix[j-1]
        if token == query[j]:
            j += 1
        if j == len(query):
            a, b = indices[i-j+1], indices[i]
            j = prefix[j-1]
            if (a, b) in seen:
                continue
            seen.add((a, b))
            found.append({"first": a, "last": b, "start_ms": cues[a]["start_ms"],
                          "end_ms": cues[b]["end_ms"]})
            if len(found) == limit:
                break
    return {"matches": found, "normalized": " ".join(query),
            "timing_source": "supplied cue spans, not alignment"}

def _annotation(row):
    if not isinstance(row, dict):
        raise ValueError("annotation must be an object")
    key = _text(row.get("id"), 120, "id")
    kind = row.get("kind")
    if kind not in ("bookmark", "highlight"):
        raise ValueError("annotation must be bookmark or highlight")
    a = _ms(row.get("start_ms"), "start_ms")
    b = _ms(row.get("end_ms", a), "end_ms")
    if (kind == "highlight" and b <= a) or (kind == "bookmark" and a != b):
        raise ValueError("invalid annotation range")
    note = row.get("note", "")
    if not isinstance(note, str) or len(note) > 2000 or "\x00" in note:
        raise ValueError("invalid annotation note")
    return {"id": key, "kind": kind, "start_ms": a, "end_ms": b, "note": note}

def annotate(data):
    rows = data.get("annotations", [])
    if not isinstance(rows, list) or len(rows) > 3000:
        raise ValueError("invalid annotation list")
    current = {}
    for row in rows:
        item = _annotation(row)
        if item["id"] in current:
            raise ValueError("duplicate annotation id")
        current[item["id"]] = item
    op = data.get("operation", "list")
    if op == "put":
        item = _annotation(data.get("item"))
        if len(current) >= 3000 and item["id"] not in current:
            raise ValueError("annotation limit reached")
        current[item["id"]] = item
    elif op == "remove":
        current.pop(_text(data.get("id"), 120, "id"), None)
    elif op != "list":
        raise ValueError("expected list, put or remove")
    return {"annotations": sorted(current.values(), key=lambda r: (r["start_ms"], r["id"])),
            "operation": op, "persisted": False}

def ambience(data):
    dur = _ms(data.get("duration_ms"), "duration_ms")
    lead = _ms(data.get("lead_ms", 150), "lead_ms")
    tail = _ms(data.get("tail_ms", 350), "tail_ms")
    duck, base = data.get("duck_db", -18), data.get("base_db", -6)
    if dur == 0 or any(type(v) not in (int,float) for v in (duck,base)) or not -90 <= duck <= base <= 0:
        raise ValueError("expected positive duration and -90 <= duck_db <= base_db <= 0")
    windows = []
    for row in sorted(_spans(data.get("speech")), key=lambda x: x["start_ms"]):
        if row["end_ms"] > dur:
            raise ValueError("speech ends beyond duration")
        a = max(0, row["start_ms"] - lead)
        b = min(dur, row["end_ms"] + tail)
        if windows and a <= windows[-1][1]:
            windows[-1][1] = max(windows[-1][1], b)
        else:
            windows.append([a,b])
    segments, cursor = [], 0
    for a,b in windows:
        if cursor < a:
            segments.append({"start_ms": cursor, "end_ms": a, "gain_db": base})
        segments.append({"start_ms": a, "end_ms": b, "gain_db": duck})
        cursor = b
    if cursor < dur:
        segments.append({"start_ms": cursor, "end_ms": dur, "gain_db": base})
    return {"segments": segments, "type": "gain_plan_only", "audio_processed": False}

HANDLERS = {"reader.seek": seek, "reader.search": search, "reader.annotations": annotate,
            "audio.ambience_plan": ambience}
INFO = {
    "reader.seek": ("تحديد النص النشط من التوقيت المُدخل", "cues[], at_ms"),
    "reader.search": ("بحث عربي مطبّع يرجع حدود المقاطع الموقّتة", "cues[], query, limit?"),
    "reader.annotations": ("إدارة العلامات والتظليل داخل JSON من غير حفظ", "annotations[]?, operation?, item?, id?"),
    "audio.ambience_plan": ("حساب مقاطع خفض صوت الخلفية أثناء الكلام", "speech[], duration_ms, lead_ms?, tail_ms?, duck_db?, base_db?"),
}

