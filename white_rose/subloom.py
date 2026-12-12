"""
بوابة عقد ترجمة ثنائية اللغة دون اتصال بحفظ
صارم للطوابع الزمنية 1-إلى-1 (film.subloom).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``subloom`` في القلم الحي (run 219، بوابة
فاتت بين stylecut وshotstack فضُمّنت في هذه
الدفعة): محرك ترجمة محلي أولًا يحوّل فيديو بلغة
أجنبية إلى SRT ثنائي اللغة (أو هدف فقط)، مترجمًا
SRT/VTT/ASS قائمًا بتجميع سياقي واتساق مصطلحات
تلقائي وحفظ صارم للطوابع 1-إلى-1، مع تعليقات
مسودة حية ووسوم متكلمين [S1]/[S2] ونص منتهٍ،
يُخدم على loopback فقط. هنا تُعاد حسابات خريطة
الإشارات 1-إلى-1 وتصديرا SRT واتساق المعجم
ووسوم المتكلمين وسرعة القراءة وحالة
المسودة/الانتهاء محليًا، وتُصيَّر لوحة الإشارات
محليًا. نموذج Izu117/SubLoom مدروس منها (MIT
حسب قائمة البحث كما دوّنها القلم في مسح
الاكتشاف run 219؛ عقد فقط، نماذج المضيف
وتفريغه وأوقات GPU وتراكبات متصفحه خارجًا) —
لا كود ولا نص مضمّن، ولا يُدّعى أن المضيف
شُغّل. (بحث subloom في ملفات .md بمجلد القلم لم
يجد توثيقًا إضافيًا؛ التوثيق المعتمد هنا هو ما
دوّنه القلم في وحدة البوابة نفسها.)

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث subloom في white_rose لم يجد شيئًا):
``film.stylecut`` تحكم على تحرير بأسلوب متعلَّم
و``film.txedit`` على تحرير النص المفرّغ؛ subloom
تحكم على تصدير الترجمة ثنائية اللغة نفسه.

- :func:`subloom_speaker_tags` وسوم معاد حسابها.
- :func:`subloom_srt_text` نص SRT معاد حسابه.
- :func:`subloom_glossary_problems` اتساق المصطلحات.
- :func:`subloom_reading_rows` حمل القراءة لكل إشارة.
- :func:`subloom_compile` تجميع الجلسة وحكمها.
- :func:`subloom_png_bytes` لوحة الإشارات.
- :func:`subloom_svg_text` ملخص SVG.
- :func:`subloom_manifest_text` بيان الترجمة.
- :func:`subloom_export_json_text` تصدير JSON.
- :func:`subloom_export_csv_text` تصدير CSV.
البوابة ``subloom_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, cues,
glossary, session, width, height, rendered,
status, accepted} بعشر ضمانات. الإعفاءات بكود
دقيق + سبب. الفحص مربوط بمصنع ``gate_check_fn``
المشترك، ومساعدا العدد والبصمة مربوطان بالمشترك
(طيّ تدقيق 210). تحذير واحد خاص بالوردة: متكلم
واحد يجعل فصل وسوم المتكلمين غير مُختبَر فيحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف Izu117/SubLoom (MIT كما دوّنها
القلم، عقد فقط) ونماذجه وتفريغه وأوقات GPU
وتراكبات متصفحه تبقى خارجًا؛ البوابة تحسب
وتصيّر وتحكم هنا محليًا.
"""
import csv
import hashlib
import io
import json
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.subloom"

SUBLOOM_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("timing", "output cues are a strict 1-to-1 copy of the "
     "source cues: same ids, order, starts and ends; no "
     "cue added, dropped, merged, split or retimed"),
    ("bilingual", "bilingual and target-only SRT exports "
     "equal the recomputation from the cues verbatim"),
    ("glossary", "every glossary term in a source cue is "
     "rendered with its one approved target term, and no "
     "forbidden variant appears anywhere"),
    ("speakers", "speaker tags are [S1], [S2], ... assigned "
     "in first-appearance order and stable per speaker"),
    ("reading", "each target cue is readable: duration and "
     "characters-per-second within the declared limits, "
     "cues ordered and non-overlapping"),
    ("final", "every cue is finalized: its shipped target "
     "equals the last finalized revision and no draft "
     "revision follows it"),
    ("local", "the engine is loopback-only, offline, unpaid "
     "and permissively licensed; nothing leaves the machine"),
    ("rendered", "the cue board is really rendered locally "
     "and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
SUBLOOM_STATUSES = ("completed", "failed")
SUBLOOM_MAX_ITEMS = 65536
SUBLOOM_LICENCES = ("MIT", "Apache-2.0", "BSD-3-Clause",
                    "free")
SUBLOOM_LANGS = ("ja", "ko", "zh", "en", "ar", "es", "fr",
                 "de", "pt", "hi", "id", "vi", "th")
_EPS = 1e-6
_TAG = re.compile(r"^S[1-9][0-9]*$")

_subloom_num = _gate_num_finite_named
_subloom_hash = _gate_hash


def _subloom_cue_rows(cues):
    rows = []
    for cue in cues or []:
        if not isinstance(cue, dict):
            continue
        rows.append({
            "id": str(cue.get("id") or ""),
            "start": _subloom_num(cue.get("start"), "cue start"),
            "end": _subloom_num(cue.get("end"), "cue end"),
            "speaker": str(cue.get("speaker") or ""),
            "tag": str(cue.get("tag") or ""),
            "source": str(cue.get("source") or ""),
            "target": str(cue.get("target") or ""),
            "state": str(cue.get("state") or "")})
    return rows


def subloom_speaker_tags(cues):
    """Recomputed tags: speakers numbered [S1], [S2], ...
    in first-appearance order. Returns {speaker: tag}."""
    tags = {}
    for row in _subloom_cue_rows(cues):
        if row["speaker"] and row["speaker"] not in tags:
            tags[row["speaker"]] = "S%d" % (len(tags) + 1)
    return tags


def _subloom_stamp(seconds):
    ms = int(round(max(seconds, 0.0) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def subloom_srt_text(cues, bilingual=True):
    """Recomputed SRT: numbered cues at their exact source
    times; bilingual puts the target line (speaker-tagged)
    above the source line, target-only drops the source."""
    tags = subloom_speaker_tags(cues)
    blocks = []
    for i, row in enumerate(_subloom_cue_rows(cues), 1):
        tag = tags.get(row["speaker"], "")
        head = ("[%s] " % tag) if tag else ""
        lines = [str(i),
                 "%s --> %s" % (_subloom_stamp(row["start"]),
                                _subloom_stamp(row["end"])),
                 head + row["target"]]
        if bilingual:
            lines.append(row["source"])
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def subloom_glossary_problems(cues, glossary):
    """Recomputed term consistency: a source cue carrying
    a glossary term must carry its approved rendering in
    the target; forbidden variants never appear."""
    problems = []
    terms = [t for t in glossary or []
             if isinstance(t, dict)]
    for row in _subloom_cue_rows(cues):
        for term in terms:
            src = str(term.get("source") or "")
            dst = str(term.get("target") or "")
            if src and src in row["source"] \
                    and dst not in row["target"]:
                problems.append(
                    "term-missing:%s:%s" % (row["id"], src))
            for bad in term.get("forbidden") or []:
                if str(bad) and str(bad) in row["target"]:
                    problems.append(
                        "term-forbidden:%s:%s"
                        % (row["id"], bad))
    return sorted(set(problems))


def subloom_reading_rows(cues, max_cps):
    """Recomputed reading load per cue: duration and
    target characters per second."""
    rows = []
    for row in _subloom_cue_rows(cues):
        dur = row["end"] - row["start"]
        rows.append({
            "id": row["id"], "duration": round(dur, 6),
            "cps": round(len(row["target"]) / dur, 6)
            if dur > 0 else float("inf"),
            "readable": dur >= 0.8
            and len(row["target"]) / dur <= max_cps
            if dur > 0 else False})
    return rows


def subloom_compile(title, cues, glossary=None,
                    session=None, width=540, height=960):
    """Compile one bilingual subtitle session: 1-to-1
    timing, SRT exports, glossary, speakers, reading,
    final state, local engine. Returns hashed compile."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(cues, list) or not cues:
        raise ValueError("cues must be a non-empty list")
    if len(cues) > SUBLOOM_MAX_ITEMS:
        raise ValueError("too many cues")
    width = int(_subloom_num(width, "width"))
    height = int(_subloom_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    se = session if isinstance(session, dict) else {}
    rows = _subloom_cue_rows(cues)

    timing_p = []
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)) or not all(ids):
        timing_p.append("cue-ids-not-unique")
    for row in rows:
        if row["end"] <= row["start"]:
            timing_p.append("bad-span:" + row["id"])
        if not row["source"].strip() \
                or not row["target"].strip():
            timing_p.append("empty-text:" + row["id"])
    output = [o for o in se.get("output") or []
              if isinstance(o, dict)]
    expect = [{"id": r["id"], "start": r["start"],
               "end": r["end"]} for r in rows]
    got = []
    for out in output:
        try:
            got.append({
                "id": str(out.get("id") or ""),
                "start": _subloom_num(out.get("start"),
                              "output start"),
                "end": _subloom_num(out.get("end"), "output end")})
        except (ValueError, TypeError):
            got.append({"id": "?", "start": -1.0,
                        "end": -1.0})
    if got != expect:
        timing_p.append("not-one-to-one")

    bilingual_srt = subloom_srt_text(cues, True)
    target_srt = subloom_srt_text(cues, False)
    bilingual_p = []
    if str(se.get("bilingual_srt") or "") != bilingual_srt:
        bilingual_p.append("bilingual-srt-mismatch")
    if str(se.get("target_srt") or "") != target_srt:
        bilingual_p.append("target-srt-mismatch")
    src_lang = str(se.get("source_lang") or "")
    dst_lang = str(se.get("target_lang") or "")
    if src_lang not in SUBLOOM_LANGS \
            or dst_lang not in SUBLOOM_LANGS \
            or src_lang == dst_lang:
        bilingual_p.append("bad-language-pair")

    glossary_p = subloom_glossary_problems(cues, glossary)
    if not [t for t in glossary or []
            if isinstance(t, dict)]:
        glossary_p.append("no-glossary")

    speakers_p = []
    tags = subloom_speaker_tags(cues)
    for row in rows:
        if not row["speaker"]:
            speakers_p.append("no-speaker:" + row["id"])
        elif row["tag"] != tags.get(row["speaker"]):
            speakers_p.append("tag-mismatch:" + row["id"])
        if row["tag"] and not _TAG.match(row["tag"]):
            speakers_p.append("bad-tag:" + row["id"])

    try:
        max_cps = _subloom_num(se.get("max_cps"), "max_cps")
    except (ValueError, TypeError):
        max_cps = 0.0
    reading_p = []
    if not 5.0 <= max_cps <= 30.0:
        reading_p.append("max-cps-range")
    reading = subloom_reading_rows(cues, max_cps or 20.0)
    for item in reading:
        if not item["readable"]:
            reading_p.append("unreadable:" + item["id"])
    for prev, nxt in zip(rows, rows[1:]):
        if nxt["start"] < prev["end"] - _EPS:
            reading_p.append("cues-overlap-or-unordered")

    final_p = []
    for cue, row in zip(cues, rows):
        if row["state"] != "finalized":
            final_p.append("not-finalized:" + row["id"])
        revs = [r for r in cue.get("revisions") or []
                if isinstance(r, dict)] \
            if isinstance(cue, dict) else []
        if not revs:
            final_p.append("no-revisions:" + row["id"])
            continue
        if str(revs[-1].get("state") or "") != "finalized":
            final_p.append("draft-after-final:" + row["id"])
        elif str(revs[-1].get("text") or "") \
                != row["target"]:
            final_p.append("final-text-mismatch:"
                           + row["id"])

    local_p = []
    engine = se.get("engine") \
        if isinstance(se.get("engine"), dict) else {}
    if str(engine.get("host") or "") != "127.0.0.1":
        local_p.append("not-loopback")
    if engine.get("local") is not True:
        local_p.append("not-local")
    if engine.get("offline") is not True:
        local_p.append("not-offline")
    if engine.get("paid"):
        local_p.append("paid")
    if str(engine.get("licence") or "") \
            not in SUBLOOM_LICENCES:
        local_p.append("bad-licence")

    problems = {
        "timing": sorted(set(timing_p)),
        "bilingual": sorted(set(bilingual_p)),
        "glossary": sorted(set(glossary_p)),
        "speakers": sorted(set(speakers_p)),
        "reading": sorted(set(reading_p)),
        "final": sorted(set(final_p)),
        "local": sorted(set(local_p))}
    stats = {"cues": len(rows), "speakers": tags,
             "source_lang": src_lang,
             "target_lang": dst_lang, "max_cps": max_cps,
             "max_cps_seen": max(
                 (r["cps"] for r in reading), default=0.0),
             "duration": round(
                 max(r["end"] for r in rows)
                 - min(r["start"] for r in rows), 6),
             "problems": problems,
             "subtitle_ready": not any(problems.values())}
    body = {"kind": "subloom-compile",
            "title": str(title), "width": width,
            "height": height, "cues": rows,
            "glossary": glossary or [], "session": se,
            "bilingual_srt": bilingual_srt,
            "target_srt": target_srt,
            "reading": reading, "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        subloom_png_bytes(title, cues, glossary, session,
                          width, height,
                          _compiled=body)).hexdigest()
    body["sha256"] = _subloom_hash(body)
    return body


def subloom_png_bytes(title, cues, glossary=None,
                      session=None, width=540, height=960,
                      _compiled=None):
    """Render the cue board: each cue at its exact time
    with speaker tag, target over source, reading load."""
    from PIL import Image, ImageDraw
    body = _compiled or subloom_compile(
        title, cues, glossary, session, width, height)
    img = Image.new("RGB", (720, 900), (14, 16, 22))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "subloom %s" % body["title"],
              fill=(255, 255, 255))
    st = body["stats"]
    for i, row in enumerate(body["cues"][:10]):
        y = 48 + i * 62
        fill = (52, 110, 140) if i % 2 == 0 \
            else (90, 70, 130)
        draw.rectangle([20, y, 700, y + 54], fill=fill,
                       outline=(240, 240, 240))
        draw.text((28, y + 4),
                   "%s [%.1f-%.1fs] [%s] %s"
                   % (row["id"], row["start"], row["end"],
                      row["tag"], row["target"][:52]),
                   fill=(255, 255, 255))
        draw.text((28, y + 24), row["source"][:64],
                   fill=(215, 235, 255))
        draw.text((28, y + 40),
                   "cps %.1f %s" % (
                       body["reading"][i]["cps"],
                       row["state"]),
                   fill=(255, 230, 170))
    draw.text((20, 700),
              "%s->%s cues %d speakers %s"
              % (st["source_lang"], st["target_lang"],
                 st["cues"], st["speakers"]),
              fill=(255, 220, 120))
    draw.text((20, 730),
              "duration %.2fs max cps %.1f/%.1f"
              % (st["duration"], st["max_cps_seen"],
                 st["max_cps"]),
              fill=(160, 255, 200))
    draw.text((20, 760),
              "subtitle_ready %s" % st["subtitle_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _subloom_args(d):
    return (d.get("title"), d.get("cues"),
            d.get("glossary"), d.get("session"),
            d.get("width", 540), d.get("height", 960))


def subloom_svg_text(title, cues, glossary=None,
                     session=None, **kw):
    proof = subloom_compile(title, cues, glossary,
                            session, **kw)
    bars = []
    for i, row in enumerate(proof["cues"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="#346e8c"/><text x="20" y="%d" '
            'font-size="13">%s [%s] %s</text>'
            % (30 + i * 30,
               int((row["end"] - row["start"]) * 40),
               44 + i * 30, row["id"], row["tag"],
               row["target"][:40]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">cues %d ready %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), proof["stats"]["cues"],
               proof["stats"]["subtitle_ready"]))


def subloom_manifest_text(title, cues, glossary=None,
                          session=None, **kw):
    proof = subloom_compile(title, cues, glossary,
                            session, **kw)
    st = proof["stats"]
    lines = ["subloom %s" % title,
             "%s->%s cues %d speakers %s"
             % (st["source_lang"], st["target_lang"],
                st["cues"], st["speakers"])]
    for row in proof["cues"]:
        lines.append("cue %s %.2f-%.2f [%s] %s / %s"
                     % (row["id"], row["start"],
                        row["end"], row["tag"],
                        row["target"], row["source"]))
    lines.append("duration %s max_cps_seen %s"
                 % (st["duration"], st["max_cps_seen"]))
    lines.append("ready %s render %s sha256 %s"
                 % (st["subtitle_ready"],
                    proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def subloom_export_json_text(title, cues, glossary=None,
                             session=None, **kw):
    return json.dumps(subloom_compile(
        title, cues, glossary, session, **kw),
        indent=2, sort_keys=True) + "\n"


def subloom_export_csv_text(title, cues, glossary=None,
                            session=None, **kw):
    proof = subloom_compile(title, cues, glossary,
                            session, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["cue", "start", "end", "tag",
                     "target", "source"])
    for row in proof["cues"]:
        writer.writerow([row["id"], row["start"],
                         row["end"], row["tag"],
                         row["target"], row["source"]])
    return buf.getvalue()


def _subloom_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("subloom-invalid-input", "error",
            "subloom bundle must be a dict",
            "declare a subloom bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("subloom-board-undeclared", "error",
            "subloom name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("subloom-licence", "error",
            "licence %r is not contract-only "
            "(Izu117/SubLoom, MIT per listing; offline "
            "bilingual subtitles, strict 1-to-1 timestamp "
            "preservation, term consistency, speaker tags, "
            "draft/final, loopback only; house pattern "
            "contract-only, host models outside, no code "
            "or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = subloom_compile(*_subloom_args(d))
    except (ValueError, TypeError) as exc:
        add("subloom-invalid-input", "error", str(exc),
            "declare cues the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"cues": st["cues"],
                 "speakers": st["speakers"],
                 "source_lang": st["source_lang"],
                 "target_lang": st["target_lang"],
                 "duration": st["duration"],
                 "max_cps_seen": st["max_cps_seen"],
                 "subtitle_ready": st["subtitle_ready"]}
        labels = {
            "timing": ("subloom-timing",
                       "output cues copy source ids/times "
                       "1-to-1"),
            "bilingual": ("subloom-bilingual",
                          "SRT exports equal the "
                          "recomputation"),
            "glossary": ("subloom-glossary",
                         "one approved rendering per term"),
            "speakers": ("subloom-speakers",
                         "tags in first-appearance order"),
            "reading": ("subloom-reading",
                        "readable, ordered, non-overlapping"),
            "final": ("subloom-final",
                      "finalized text ships, no later draft"),
            "local": ("subloom-local",
                      "loopback, offline, unpaid engine")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        speakers = {str(c.get("speaker") or "")
                    for c in d.get("cues") or []
                    if isinstance(c, dict)
                    and str(c.get("speaker") or "")}
        if len(speakers) == 1:
            add("subloom-single-speaker", "warning",
                "subtitles carry a single speaker (%s); "
                "speaker-tag separation is untested"
                % sorted(speakers)[0],
                "add a second speaker or accept the "
                "single-speaker tags", "speakers")
        if complete:
            if rendered != proof:
                add("subloom-rendered-mismatch", "error",
                    "rendered subloom compile differs "
                    "from subloom_compile output",
                    "ship subloom_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SUBLOOM_STATUSES:
        add("subloom-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("subloom-output-failed", "error",
            "subloom marked failed",
            "recompile the subtitles; do not ship")
    return findings, complete, verified, facts


def _subloom_evaluate(d):
    raw, complete, verified, facts = _subloom_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "subloom-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "subloom-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts



def _subloom_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("subloom bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "cues",
            "glossary", "session")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def subloom_plan(d):
    """تخطّط بوابة subloom: board/licence/title/cues/glossary/session +
    width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("subloom", _subloom_normalise,
                      _subloom_evaluate, d)


subloom_check = _gate_check_fn(
    "subloom", "a", _subloom_evaluate,
    "subloom_coverage",
    doc="تتحقق من قاموس :func:`subloom_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


subloom_report = _gate_report_fn(
    "subloom", subloom_check,
    doc="نتيجة البوابة + عدّات لكل كود لترجمة ثنائية اللغة.")


def subloom_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة subloom
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = subloom_check(plan)
    lines = ["subloom: %d error(s), %d warning(s), "
             "subloom_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["subloom_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def subloom_coverage():
    """ضمانات subloom العشر، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (مخرجات نسخة 1-إلى-1 صارمة من المصدر بمعرّفات
    وترتيب وبدايات ونهايات نفسها، تصديرا SRT
    ثنائي اللغة وهدف فقط يساويان إعادة الحساب
    حرفيًا، كل مصطلح معجم بمقابله المعتمد الواحد
    ولا صيغة محظورة، وسوم متكلمين [S1] و[S2]
    بترتيب أول ظهور وثابتة، كل هدف مقروء بمدة
    وحروف-في-الثانية داخل الحدود ومرتّب بلا
    تداخل، كل إشارة منتهية وهدفها آخر مراجعة
    منتهية بلا مسودة بعدها)؛ نماذج المضيف
    وتفريغه وأوقات GPU وتراكبات متصفحه (MIT كما
    دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(SUBLOOM_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SUBLOOM_GUARANTEES])


def _handler(payload):
    """حكم film.subloom على حزمة معلنة.

    بحمولة فيها title وcues بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("subloom needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("cues") is None:
            raise ValueError(
                "subloom needs rendered, or "
                "title+cues")
        bundle["rendered"] = subloom_compile(
            bundle["title"], bundle["cues"],
            bundle.get("glossary"),
            bundle.get("session"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = subloom_report(subloom_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد ترجمة ثنائية اللغة دون اتصال محليًا: إشارات خرج نسخة 1-إلى-1 صارمة من إشارات المصدر بمعرّفات وترتيب وبدايات ونهايات نفسها فلا إشارة تُضاف أو تُحذف أو تُدمج أو تُقسم أو يُعاد توقيتها، وتصديرا SRT ثنائي اللغة والهدف فقط يساويان إعادة الحساب من الإشارات حرفيًا بزوج لغتين معروفين مختلفين، وكل مصطلح معجم في إشارة مصدر يُرسم بمقابله الهدف المعتمد الواحد ولا صيغة محظورة تظهر أبدًا، ووسوم المتكلمين [S1] و[S2] بترتيب أول ظهور وثابتة لكل متكلم، وكل إشارة هدف مقروءة بمدة وحروف-في-الثانية داخل الحدود المعلنة ومرتّبة بلا تداخل، وكل إشارة منتهية وهدفها المشحون آخر مراجعة منتهية بلا مراجعة مسودة بعدها، والمحرك loopback فقط دون اتصال غير مدفوع برخصة متساهلة، ولوحة الإشارات مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (subloom offline bilingual subtitles strict 1-to-1 timestamps glossary speaker tags reading final loopback ship auditable)',
        'board{name}, licence, title, cues, glossary?, session?, width?, height?, rendered? | title+cues, accepted?'),
}
