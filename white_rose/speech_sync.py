"""الوقت مربوط بالكلام: السكريبت مافيهوش ثواني، فيه علامات على الكلمات
(``@{x}…@{/x}`` مدى، ``@{x!}`` لحظة، ``||`` أو سطر جديد = سطر كابشن)،
والتوقيت جاي من كلمات متسجلة فعلًا (WhisperX / faster-whisper).

إعادة تنفيذ مستقلة؛ الفكرة وصيغة العلامات من ``golden_tools.py sync``
(sha256 2b06ec01cadc37d339605cc10479e021677fb050b70e935c55cfe854bf263bb4)
للتنين الذهبي، من غير نسخ أو استيراد.

الحدود: محاذاة نصية بين السكريبت والتفريغ، مش محاذاة صوتية. الكلمة اللي
ماتطابقتش بتتوزّع تقديريًا وبتتعلّم ``matched=false``.
"""
import re
import unicodedata
from bisect import bisect_left
from functools import lru_cache


_TOKEN = re.compile(r"\|\||\n|@\{(/?)([^}!\s]+)(!?)\}|(?:(?!@\{)[^\s|])+")
_MISS, _EXTRA, _SPLIT = 0.5, 0.35, 0.055
_MAX_SCRIPT, _MAX_SPOKEN = 5000, 8000
_GAP_CELLS = 10_000
_LONG_GAP_MS = 3000


_TASHKEEL = re.compile("[ً-ٰٟـ]")
_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي",
                       "ة": "ه", "ؤ": "و", "ئ": "ي", "’": "'"})


def _key(word):
    # Apply normalisation only to the lookup key; output retains original text.
    lookup = _TASHKEEL.sub("", unicodedata.normalize("NFC", word.lower())).translate(_FOLD)
    return re.sub(r"[^\w]", "", lookup)


def parse_script(text):
    words, ranges, moments, opened, lines, line_start = [], {}, {}, {}, [], 0
    for match in _TOKEN.finditer(text):
        token = match.group(0)
        if token in ("||", "\n"):
            if len(words) > line_start:
                lines.append((line_start, len(words) - 1))
            line_start = len(words)
        elif match.group(2):
            name = match.group(2)
            if match.group(1) and match.group(3):
                raise ValueError(f"closing mark cannot also be a moment: {name}")
            if name in moments or name in ranges or (name in opened and not match.group(1)):
                raise ValueError(f"mark used twice: {name}")
            if match.group(3):
                moments[name] = len(words)
            elif match.group(1):
                if name not in opened:
                    raise ValueError(f"closing mark without opening: {name}")
                start = opened.pop(name)
                if start >= len(words):
                    raise ValueError(f"empty range: {name}")
                ranges[name] = (start, len(words) - 1)
            else:
                opened[name] = len(words)
        elif _key(token):
            words.append(token)
    if len(words) > line_start:
        lines.append((line_start, len(words) - 1))
    if opened:
        raise ValueError("unclosed marks: " + ", ".join(opened))
    return words, ranges, moments, lines


def _spoken(rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= _MAX_SPOKEN:
        raise ValueError(f"words must be a list of 1-{_MAX_SPOKEN} transcript words")
    out, latest = [], 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each transcript word must be an object")
        text = row.get("word", row.get("text"))
        if not isinstance(text, str) or len(text) > 60:
            raise ValueError("each transcript word needs text up to 60 characters")
        millis, seconds = ("start_ms" in row, "end_ms" in row), ("start" in row, "end" in row)
        if any(millis) and any(seconds):
            raise ValueError("use start_ms/end_ms or start/end, not both")
        if any(millis):
            start, end = row.get("start_ms"), row.get("end_ms")
        else:
            start, end = row.get("start"), row.get("end")
            if start is not None and end is not None:
                if any(type(t) not in (int, float) or not 0 <= t <= 86_400 for t in (start, end)):
                    raise ValueError("word times in seconds must be 0-86400")
                start, end = round(start * 1000), round(end * 1000)
        if start is None or end is None:
            start = end = None
        elif type(start) is not int or type(end) is not int or not 0 <= start <= end <= 86_400_000:
            raise ValueError("word times must be ordered, non-negative milliseconds or seconds")
        elif start < latest:
            raise ValueError("transcript words must be in time order")
        else:
            latest = start
        if _key(text):
            out.append({"key": _key(text), "start": start, "end": end})
    if not out:
        raise ValueError("transcript has no words")
    return out


@lru_cache(maxsize=100_000)
def _distance(a, b):
    if a == b:
        return 0.0
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        new = [i]
        for j, cb in enumerate(b, 1):
            new.append(min(row[j] + 1, new[j - 1] + 1, row[j - 1] + (ca != cb)))
        row = new
    return min(1.0, row[-1] / max(len(a), len(b)))


def _anchors(a, b, size):
    """سلاسل من size كلمات فريدة في الطرفين، بأطول ترتيب متصاعد (زي patience diff)."""
    def unique(words):
        seen = {}
        for i in range(len(words) - size + 1):
            key = tuple(words[i:i + size])
            seen[key] = -1 if key in seen else i
        return seen

    in_b = unique(b)
    pairs = sorted((i, in_b[key]) for key, i in unique(a).items() if i >= 0 and in_b.get(key, -1) >= 0)
    tails, chain, previous = [], [], [None] * len(pairs)
    for n, (_, j) in enumerate(pairs):
        k = bisect_left(tails, j)
        previous[n] = chain[k - 1] if k else None
        tails[k:k + 1] = [j]
        chain[k:k + 1] = [n]
    picked, n = [], chain[-1] if chain else None
    while n is not None:
        picked.append(pairs[n])
        n = previous[n]
    out, end_a, end_b = [], 0, 0
    for i, j in reversed(picked):
        if i >= end_a and j >= end_b:
            out.append((i, j))
            end_a, end_b = i + size, j + size
    return out


def align(script_keys, spoken_keys):
    """لكل كلمة سكريبت قايمة فهارس التفريغ: مراسي فريدة الأول، وبينها برمجة
    ديناميكية على فجوات صغيرة، والفجوة الكبيرة بتتقسم بالتناسب. الوقت محدود."""
    took = [[] for _ in script_keys]

    def solve(i0, i1, j0, j1, size):
        if i0 >= i1 or j0 >= j1:
            return
        if (i1 - i0) * (j1 - j0) <= _GAP_CELLS:
            for k, ids in enumerate(_align_gap(script_keys[i0:i1], spoken_keys[j0:j1])):
                took[i0 + k] = [j0 + x for x in ids]
            return
        if size:
            found = _anchors(script_keys[i0:i1], spoken_keys[j0:j1], size)
            if not found:
                return solve(i0, i1, j0, j1, size - 1)
            a, b = i0, j0
            for i, j in found:
                solve(a, i0 + i, b, j0 + j, size - 1)
                for k in range(size):
                    took[i0 + i + k] = [j0 + j + k]
                a, b = i0 + i + size, j0 + j + size
            return solve(a, i1, b, j1, size - 1)
        if i1 - i0 == 1:  # كلمة واحدة وتفريغ طويل: أقرب تطابق
            best = min(range(j0, j1), key=lambda j: _distance(script_keys[i0], spoken_keys[j]))
            took[i0] = [best] if _close(script_keys[i0], spoken_keys[best]) else []
            return
        middle = (i0 + i1) // 2
        cut = j0 + (j1 - j0) * (middle - i0) // (i1 - i0)
        solve(i0, middle, j0, cut, 0)
        solve(middle, i1, cut, j1, 0)

    solve(0, len(script_keys), 0, len(spoken_keys), 3)
    return took


def _align_gap(script_keys, spoken_keys):
    """محاذاة رتيبة بالبرمجة الديناميكية على فجوة صغيرة."""
    n, m = len(script_keys), len(spoken_keys)
    infinity = float("inf")
    cost = [[infinity] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    cost[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            current = cost[i][j]
            if current == infinity:
                continue
            steps = []
            if i < n and j < m:
                steps.append((i + 1, j + 1, _distance(script_keys[i], spoken_keys[j]), "sub"))
            if i < n:
                steps.append((i + 1, j, _MISS, "miss"))
            if j < m:
                steps.append((i, j + 1, _EXTRA, "extra"))
            if i < n and j + 1 < m and script_keys[i] == spoken_keys[j] + spoken_keys[j + 1]:
                steps.append((i + 1, j + 2, _SPLIT, "1:2"))
            if i + 1 < n and j < m and script_keys[i] + script_keys[i + 1] == spoken_keys[j]:
                steps.append((i + 2, j + 1, _SPLIT, "2:1"))
            for a, b, price, kind in steps:
                if current + price < cost[a][b]:
                    cost[a][b] = current + price
                    back[a][b] = (i, j, kind)
    took = [[] for _ in range(n)]
    i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, kind = back[i][j]
        if kind == "sub" and _close(script_keys[pi], spoken_keys[pj]):
            took[pi].append(pj)
        elif kind == "1:2":
            took[pi] += [pj, pj + 1]
        elif kind == "2:1":
            took[pi].append(pj)
            took[pi + 1].append(pj)
        i, j = pi, pj
    return took


def _close(a, b):
    """الكلمتين نفس الكلمة؟ القصيرة لازم تتطابق بالظبط، والأطول يتسامح معاها بحرف أو اتنين."""
    longest = max(len(a), len(b))
    limit = 0.0 if longest <= 4 else 0.2 if longest <= 7 else 0.34
    return _distance(a, b) <= limit


def _fill(times, keys):
    known = [i for i, t in enumerate(times) if t]
    if not known:
        raise ValueError("no script word matched a timed transcript word")
    i = 0
    while i < len(times):
        if times[i]:
            i += 1
            continue
        j = i
        while j < len(times) and not times[j]:
            j += 1
        if i:
            left = times[i - 1][1]
        else:
            left = max(0, times[j][0] - 400 * (j - i))
        right = times[j][0] if j < len(times) else left + 400 * (j - i)
        right = max(right, left)
        total = sum(len(keys[k]) for k in range(i, j)) or 1
        done = 0
        for k in range(i, j):
            start = left + (right - left) * done // total
            done += len(keys[k])
            times[k] = (start, left + (right - left) * done // total)
        i = j
    return times


def _srt_time(ms):
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def speech_sync(payload):
    script = payload.get("script")
    if not isinstance(script, str) or not 1 <= len(script) <= 40_000:
        raise ValueError("script must be text up to 40000 characters")
    fps = payload.get("fps", 30)
    if type(fps) is not int or not 1 <= fps <= 120:
        raise ValueError("fps must be an integer 1-120")
    words, ranges, moments, lines = parse_script(script)
    if not words or len(words) > _MAX_SCRIPT or any(len(w) > 60 for w in words):
        raise ValueError(f"script must hold 1-{_MAX_SCRIPT} words, each up to 60 characters")
    spoken = _spoken(payload.get("words"))
    keys = [_key(w) for w in words]
    took = align(keys, [s["key"] for s in spoken])
    times, matched = [], []
    for ids in took:
        starts = [spoken[k]["start"] for k in ids if spoken[k]["start"] is not None]
        ends = [spoken[k]["end"] for k in ids if spoken[k]["end"] is not None]
        ok = bool(starts and ends)
        matched.append(ok)
        times.append((min(starts), max(ends)) if ok else None)
    _fill(times, keys)
    frame = lambda ms: (ms * fps + 500) // 1000
    out_ranges = {name: {"start_ms": times[a][0], "end_ms": times[b][1], "start_frame": frame(times[a][0]),
                         "end_frame": frame(times[b][1]), "text": " ".join(words[a:b + 1])}
                  for name, (a, b) in ranges.items()}
    last = times[-1][1]
    out_moments = {name: {"at_ms": times[i][0] if i < len(words) else last,
                          "frame": frame(times[i][0] if i < len(words) else last)}
                   for name, i in moments.items()}
    captions, split_lines = [], 0
    for a, b in lines:
        # فجوة طويلة بين كلمتين ورا بعض في نفس السطر = غالبًا إعادة تسجيل (retake)؛ السطر يتقسم.
        cuts = [k for k in range(a + 1, b + 1) if times[k][0] - times[k - 1][1] > _LONG_GAP_MS]
        split_lines += bool(cuts)
        edges = [a] + cuts + [b + 1]
        for lo, hi in zip(edges, edges[1:]):
            start, end = times[lo][0], max(times[hi - 1][1], times[lo][0] + 300)
            if captions and start < captions[-1]["end_ms"]:
                start = captions[-1]["end_ms"]
                end = max(end, start + 300)
            captions.append({"start_ms": start, "end_ms": end, "text": " ".join(words[lo:hi]),
                             "estimated": not all(matched[lo:hi])})
    srt = "\n\n".join(f"{n}\n{_srt_time(c['start_ms'])} --> {_srt_time(c['end_ms'])}\n{c['text']}"
                      for n, c in enumerate(captions, 1)) + "\n"
    ratio = round(sum(matched) / len(words), 3)
    for name, (a, b) in ranges.items():
        out_ranges[name]["estimated"] = not all(matched[a:b+1])
    for name, i in moments.items():
        out_moments[name]["estimated"] = not matched[min(i,len(words)-1)]
    warnings = [] if ratio >= 0.8 else ["أقل من 80% من الكلمات اتطابقت: راجع إن السكريبت هو نفس الكلام المتسجّل."]
    if split_lines:
        warnings.append(f"{split_lines} سطر اتقسم عند فجوة أطول من {_LONG_GAP_MS // 1000} ثواني: احتمال إعادة تسجيل (retake) أو جزء ناقص.")
    return {"type": "speech_sync", "fps": fps,
            "words": [{"text": w, "start_ms": t[0], "end_ms": t[1], "matched": ok}
                      for w, t, ok in zip(words, times, matched)],
            "ranges": out_ranges, "moments": out_moments, "captions": captions, "srt": srt,
            "stats": {"script_words": len(words), "spoken_words": len(spoken),
                      "matched": sum(matched), "match_ratio": ratio},
            "warnings": warnings,
            "limits": "محاذاة نصية على توقيت التفريغ المقدَّم؛ اسمع النتيجة قبل التسليم."}


HANDLERS = {"edit.speech_sync": speech_sync}
INFO = {"edit.speech_sync": ("ربط علامات السكريبت (مدى/لحظة/سطر) بتوقيت الكلام المتسجّل مع SRT",
                             "script, words[{text,start_ms,end_ms|start,end}], fps?")}
