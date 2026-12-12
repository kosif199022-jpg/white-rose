"""
بوابة عقود دراما قصيرة من سطر واحد
(film.comicdrama).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``comicdrama`` في القلم الحي (run227):
أفكار عقد إنتاج مدروسة 2026-12-12 من
ChrisChen667788/wind-comic (MIT كما دوّنها القلم،
عقد فقط؛ خط وكلاء متعدد لدراما قصيرة: تسليمات
كاتب/مخرج/أسلوب/شخصية/مشهد/لوحة قصة/فيديو/
نطق/مزامنة شفاه/محرر، وإنجيل شخصيات وقفل ظهور
ضيف، وإعادة تدقيق بصري تحت أرضية درجة، ووسم
mock صادق، «الإطار الذي تضبطه هو الإطار الذي
تحصل عليه»، وتقسيم رواية إلى موسم، وبصمات
صوت، وميزانية لكل مشهد). لا كود ولا نص ولا
موجهات ولا بيانات منسوخة؛ كل مزوّد هنا محلي أو
mock فقط فلا مدفوع ولا سحابي مطلوب أبدًا
للشحن. البوابة تعيد حساب كل ادعاء من الحزمة
المعلنة محليًا وتصيّر لوحة اللقطات محليًا.
المضيف ووكلاؤه ومزوّدوه واعتماداته تبقى خارجًا،
ولا يُدّعى أن المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.twogate`` اعتمادا شكل وأنيماتيك
لحامل واحد؛ comicdrama تحكم عقد إنتاج الدراما
القصيرة كله — تسليمات الأدوار وإنجيل الشخصيات
والتدقيق والميزانية والموسم.

- :func:`comicdrama_handoff_chain` سلسلة تسليم مبصومة.
- :func:`comicdrama_bible_hash` بصمة إنجيل معادة.
- :func:`comicdrama_drift` انحراف شخصيات معاد.
- :func:`comicdrama_audit_queue` طابور إعادة تدقيق.
- :func:`comicdrama_voice_fingerprint` بصمة صوت معادة.
- :func:`comicdrama_budget` ميزانية مشاهد معادة.
- :func:`comicdrama_season_split` تقسيم موسم معاد.
- :func:`comicdrama_srt` ترجمة SRT من اللقطات.
- :func:`comicdrama_compile` تجميع العقد وحكمه.
- :func:`comicdrama_png_bytes` لوحة اللقطات.
- :func:`comicdrama_svg_text` ملخص SVG.
- :func:`comicdrama_manifest_text` بيان العقد.
- :func:`comicdrama_export_json_text` تصدير JSON.
- :func:`comicdrama_export_csv_text` تصدير CSV.
- :func:`comicdrama_demo_bundle` حزمة العرض الواقعية.
البوابة ``comicdrama_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, premise,
cast, scenes, shots, chapters, words_per_episode,
frame, rendered_frame, stages, floor,
max_attempts, mock, label, ship, total_shots,
total_emotion, bible_hash, handoff, voices,
episodes, compile_hash, rendered, status,
accepted} بعشر ضمانات. الإعفاءات بكود دقيق +
سبب. الفحص مربوط بمصنع ``gate_check_fn``
المشترك، ومساعدا العدد والبصمة مربوطان
بالمشترك. تحذير واحد خاص بالوردة: حزمة بلا
فصول معلنة تجعل مسار تقسيم الموسم غير مُختبَر
فتحذّر (القلم لا تحذير عنده؛ موثّق، ولا يغيّر
حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف ChrisChen667788/wind-comic
(MIT كما دوّنها القلم، عقد فقط) ووكلاؤه
ومزوّدوه واعتماداته تبقى خارجًا؛ البوابة تحسب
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

CAPABILITY = "film.comicdrama"

COMICDRAMA_GUARANTEES = (
    ("handoff", "role chain in declared order, each handoff "
     "hash-chained to the previous stage, recomputed"),
    ("bible", "every shot character matches the locked "
     "character-bible traits; drift blocks"),
    ("audit", "vision-audit scores: shots below the floor are "
     "queued for retry within the attempt cap; a shipped shot "
     "below the floor blocks"),
    ("mock", "mock/placeholder artifacts are labelled mock and "
     "can never ship as a finished film"),
    ("frame", "rendered frame size equals the declared frame "
     "exactly (9:16 default 1080x1920)"),
    ("voice", "per-character voice fingerprint recomputed from "
     "the lines; two characters must not collapse to one voice"),
    ("budget", "per-scene shot/emotion budget sums exactly to "
     "the declared totals"),
    ("season", "novel chapters split into episodes by word "
     "budget with no chapter lost, split or reordered"),
    ("local", "every stage provider is local or mock; a cloud/"
     "paid provider blocks the local ship gate"),
    ("ship", "compile shipped verbatim and hashed"))
COMICDRAMA_STATUSES = ("completed", "failed")
COMICDRAMA_ROLES = ("writer", "director", "style", "character",
                    "scene", "storyboard", "video", "tts",
                    "lipsync", "editor")
COMICDRAMA_LOCAL_PROVIDERS = ("local", "mock", "living-pen",
                              "ffmpeg", "none")

_comicdrama_num = _gate_num_finite_named
_comicdrama_hash = _gate_hash


def comicdrama_handoff_chain(stages):
    """Hash-chain stage payloads in role order."""
    rows, prev = [], "0" * 64
    for stage in stages:
        payload = {"role": stage.get("role"),
                   "provider": stage.get("provider", "local"),
                   "summary": stage.get("summary", ""),
                   "prev": prev}
        digest = _comicdrama_hash(payload)
        rows.append(dict(payload, hash=digest))
        prev = digest
    return rows


def comicdrama_bible_hash(cast):
    return _comicdrama_hash({c["name"]: sorted(
        c.get("traits", [])) for c in cast})


def comicdrama_drift(cast, shots):
    bible = {c["name"]: set(c.get("traits", [])) for c in cast}
    worst, offenders = 0.0, []
    for shot in shots:
        for name, traits in (shot.get("characters") or {}).items():
            locked = bible.get(name)
            if locked is None:
                offenders.append((shot.get("id"), name, "unknown"))
                worst = 1.0
                continue
            seen = set(traits)
            union = locked | seen
            drift = 1.0 - len(locked & seen) / len(union) \
                if union else 0.0
            worst = max(worst, drift)
            if drift > 0:
                offenders.append((shot.get("id"), name,
                                  round(drift, 4)))
    return {"max_drift": worst, "offenders": offenders,
            "ok": worst == 0.0}


def comicdrama_audit_queue(shots, floor=70, max_attempts=3):
    floor = int(_comicdrama_num(floor, "floor"))
    max_attempts = int(_comicdrama_num(max_attempts,
                                       "max_attempts"))
    queue, blocked = [], []
    for shot in shots:
        score = shot.get("audit_score")
        attempts = int(shot.get("attempts", 1))
        if score is None or score < floor:
            if attempts < max_attempts:
                queue.append({"id": shot.get("id"),
                              "score": score,
                              "next_attempt": attempts + 1})
            else:
                blocked.append(shot.get("id"))
    return {"retry": queue, "blocked": blocked,
            "floor": floor, "max_attempts": max_attempts,
            "ok": not queue and not blocked}


def comicdrama_voice_fingerprint(lines):
    words = [len(re.findall(r"\S+", line)) for line in lines]
    text = " ".join(lines)
    punct = len(re.findall(r"[.!?؟،,;:…]", text))
    questions = text.count("?") + text.count("؟")
    return {
        "lines": len(lines),
        "avg_words": round(sum(words) / len(words), 4)
        if words else 0.0,
        "punct_per_line": round(punct / len(lines), 4)
        if lines else 0.0,
        "question_share": round(questions / len(lines), 4)
        if lines else 0.0}


def comicdrama_budget(scenes, total_shots, total_emotion):
    shots = sum(int(s.get("shots", 0)) for s in scenes)
    emotion = sum(float(s.get("emotion", 0)) for s in scenes)
    return {"shots": shots, "emotion": round(emotion, 4),
            "ok": shots == int(total_shots)
            and abs(emotion - float(total_emotion)) < 1e-9}


def comicdrama_season_split(chapters, words_per_episode):
    """Greedy episode packing; chapters never split/reordered."""
    if words_per_episode <= 0:
        raise ValueError("words_per_episode must be positive")
    episodes, current, count = [], [], 0
    for chapter in chapters:
        words = int(chapter.get("words", 0))
        if current and count + words > words_per_episode:
            episodes.append({"chapters": current,
                             "words": count})
            current, count = [], 0
        current.append(chapter.get("id"))
        count += words
    if current:
        episodes.append({"chapters": current, "words": count})
    return episodes


def comicdrama_srt(shots, fps=24):
    def stamp(seconds):
        ms = int(round(seconds * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return "%02d:%02d:%02d,%03d" % (h, m, s, ms)
    blocks, cursor = [], 0.0
    for i, shot in enumerate(shots, 1):
        dur = float(shot.get("duration_s", 0))
        line = shot.get("line", "")
        if line:
            blocks.append("%d\n%s --> %s\n%s" % (
                i, stamp(cursor), stamp(cursor + dur), line))
        cursor += dur
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def _comicdrama_stages(bundle):
    stages = bundle.get("stages")
    if stages is None:
        stages = [{"role": role, "provider": "local",
                   "summary": "%s stage for %s"
                   % (role, bundle.get("title"))}
                  for role in COMICDRAMA_ROLES]
    return stages


def comicdrama_compile(title, premise, cast, scenes, shots,
                       chapters=(), words_per_episode=6000,
                       frame=(1080, 1920), rendered=None,
                       stages=None, floor=70, max_attempts=3,
                       mock=False):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not str(premise or "").strip():
        raise ValueError("premise must be declared")
    floor = int(_comicdrama_num(floor, "floor"))
    max_attempts = int(_comicdrama_num(max_attempts,
                                       "max_attempts"))
    if stages is None:
        stages = [{"role": role, "provider": "local",
                   "summary": "%s stage for %s" % (role, title)}
                  for role in COMICDRAMA_ROLES]
    lines = {}
    for shot in shots:
        speaker = shot.get("speaker")
        if speaker and shot.get("line"):
            lines.setdefault(speaker, []).append(shot["line"])
    body = {
        "title": title, "premise": premise,
        "frame": list(frame),
        "rendered": list(rendered or frame),
        "mock": bool(mock),
        "label": "mock" if mock else "final",
        "floor": floor, "max_attempts": max_attempts,
        "bible_hash": comicdrama_bible_hash(cast),
        "handoff": comicdrama_handoff_chain(stages),
        "drift": comicdrama_drift(cast, shots),
        "audit": comicdrama_audit_queue(shots, floor,
                                        max_attempts),
        "voices": {name: comicdrama_voice_fingerprint(ls)
                   for name, ls in sorted(lines.items())},
        "budget": comicdrama_budget(
            scenes, sum(int(s.get("shots", 0)) for s in scenes),
            sum(float(s.get("emotion", 0)) for s in scenes)),
        "episodes": comicdrama_season_split(
            list(chapters), words_per_episode) if chapters else [],
        "duration_s": round(sum(float(s.get("duration_s", 0))
                                for s in shots), 4),
        "shots": len(shots)}
    body["compile_hash"] = _comicdrama_hash(body)
    return body


def _comicdrama_compile_bundle(b):
    frame = list(b.get("frame") or (1080, 1920))
    rendered_frame = list(b.get("rendered_frame") or frame)
    return comicdrama_compile(
        b.get("title"), b.get("premise"), b.get("cast") or [],
        b.get("scenes") or [], b.get("shots") or [],
        b.get("chapters") or [],
        b.get("words_per_episode", 6000),
        tuple(frame), tuple(rendered_frame),
        b.get("stages"), b.get("floor", 70),
        b.get("max_attempts", 3), b.get("mock", False))


def comicdrama_svg_text(bundle):
    shots = bundle.get("shots") or []
    rows = []
    for i, shot in enumerate(shots):
        y = 60 + i * 54
        score = shot.get("audit_score") or 0
        colour = "#3f7d4e" if score >= bundle.get("floor", 70) \
            else "#a33b3b"
        rows.append(
            '<rect x="20" y="%d" width="680" height="42" '
            'fill="%s"/><text x="30" y="%d" fill="#fff" '
            'font-size="15">%s %s audit=%s</text>'
            % (y, colour, y + 26, shot.get("id"),
               shot.get("speaker") or "", score))
    height = 90 + max(1, len(shots)) * 54
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#14101f"/><text x="20" y="34" '
            'fill="#fff" font-size="19">comicdrama %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def comicdrama_png_bytes(bundle):
    from PIL import Image, ImageDraw
    shots = bundle.get("shots") or []
    height = 120 + max(1, len(shots)) * 56
    img = Image.new("RGB", (720, height), (20, 16, 31))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "comicdrama %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38), "frame %s label %s floor %s"
              % (bundle.get("frame"), bundle.get("label"),
                 bundle.get("floor", 70)),
              fill=(255, 220, 120))
    for i, shot in enumerate(shots):
        y = 70 + i * 56
        score = shot.get("audit_score") or 0
        fill = (63, 125, 78) if score >= bundle.get("floor", 70) \
            else (163, 59, 59)
        draw.rectangle([20, y, 700, y + 42], fill=fill,
                       outline=(240, 240, 240))
        draw.text((30, y + 6), "%s %s audit=%s attempts=%s"
                  % (shot.get("id"), shot.get("speaker") or "",
                     score, shot.get("attempts", 1)),
                  fill=(255, 255, 255))
        draw.text((30, y + 23), str(shot.get("line", ""))[:64],
                  fill=(255, 240, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def comicdrama_manifest_text(bundle):
    compiled = _comicdrama_compile_bundle(bundle)
    lines = ["comicdrama %s" % compiled["title"],
             "premise %s" % compiled["premise"],
             "frame %sx%s label %s duration %ss shots %d"
             % (compiled["frame"][0], compiled["frame"][1],
                compiled["label"], compiled["duration_s"],
                compiled["shots"]),
             "bible %s" % compiled["bible_hash"],
             "compile %s" % compiled["compile_hash"]]
    lines += ["handoff %s %s" % (row["role"], row["hash"])
              for row in compiled["handoff"]]
    return "\n".join(lines) + "\n"


def comicdrama_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def comicdrama_export_csv_text(shots):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "scene", "duration_s", "speaker",
                     "audit_score", "attempts", "line"])
    for shot in shots:
        writer.writerow([shot.get("id"), shot.get("scene"),
                         shot.get("duration_s"),
                         shot.get("speaker"),
                         shot.get("audit_score"),
                         shot.get("attempts", 1),
                         shot.get("line", "")])
    return buf.getvalue()


def _comicdrama_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("comicdrama-invalid-input", "error",
            "comicdrama bundle must be a dict",
            "declare a comicdrama bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("comicdrama-board-undeclared", "error",
            "comicdrama name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("comicdrama-licence", "error",
            "licence %r is not contract-only "
            "(ChrisChen667788/wind-comic, MIT as Pen "
            "documented 2026-12-12; multi-agent short-drama "
            "handoffs, character bible, vision-audit retry, "
            "mock labelling, frame contract, season split, "
            "voice fingerprints, per-scene budget; house "
            "pattern contract-only, host agents/providers "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    cast = d.get("cast") or []
    scenes = d.get("scenes") or []
    shots = d.get("shots") or []
    stages = _comicdrama_stages(d)
    roles = [s.get("role") for s in stages]
    if roles != list(COMICDRAMA_ROLES):
        add("comicdrama-handoff", "error",
            "role chain order/coverage wrong: %s" % roles,
            "declare the ten roles in order", "handoff")
    chain = comicdrama_handoff_chain(stages)
    if d.get("handoff") is not None and d["handoff"] != chain:
        add("comicdrama-handoff", "error",
            "handoff hash chain does not recompute",
            "ship the recomputed hash chain", "handoff")
    for stage in stages:
        if stage.get("provider", "local") \
                not in COMICDRAMA_LOCAL_PROVIDERS:
            add("comicdrama-local", "error",
                "stage %s provider %r is not local"
                % (stage.get("role"), stage.get("provider")),
                "use a local or mock provider", "local")
    if d.get("bible_hash") not in (None,
                                   comicdrama_bible_hash(cast)):
        add("comicdrama-bible", "error",
            "character bible hash does not recompute",
            "ship the recomputed bible hash", "bible")
    drift = comicdrama_drift(cast, shots)
    if not drift["ok"]:
        add("comicdrama-bible", "error",
            "character drift %s" % drift["offenders"],
            "match the locked bible traits", "bible")
    audit = comicdrama_audit_queue(
        shots, d.get("floor", 70), d.get("max_attempts", 3))
    if not audit["ok"]:
        add("comicdrama-audit", "error",
            "shots below floor: retry=%s blocked=%s"
            % ([r["id"] for r in audit["retry"]],
               audit["blocked"]),
            "retry below-floor shots within the cap", "audit")
    mock = bool(d.get("mock"))
    if mock and d.get("label") != "mock":
        add("comicdrama-mock", "error",
            "mock artifact not labelled mock",
            "label mock artifacts mock", "mock")
    if mock and d.get("ship"):
        add("comicdrama-mock", "error",
            "mock artifact cannot ship as final",
            "do not ship mock as final", "mock")
    frame = list(d.get("frame") or (1080, 1920))
    rendered_frame = list(d.get("rendered_frame") or frame)
    if rendered_frame != frame:
        add("comicdrama-frame", "error",
            "rendered %s != declared frame %s"
            % (rendered_frame, frame),
            "render exactly the declared frame", "frame")
    lines = {}
    for shot in shots:
        if shot.get("speaker") and shot.get("line"):
            lines.setdefault(shot["speaker"],
                             []).append(shot["line"])
    voices = {name: comicdrama_voice_fingerprint(ls)
              for name, ls in sorted(lines.items())}
    if d.get("voices") is not None and d["voices"] != voices:
        add("comicdrama-voice", "error",
            "voice fingerprints do not recompute",
            "ship the recomputed fingerprints", "voice")
    prints = list(voices.values())
    for i in range(len(prints)):
        for j in range(i + 1, len(prints)):
            if prints[i] == prints[j]:
                add("comicdrama-voice", "error",
                    "two characters share one voice "
                    "fingerprint",
                    "give each character its own voice",
                    "voice")
    budget = comicdrama_budget(
        scenes, d.get("total_shots",
                      sum(int(s.get("shots", 0))
                          for s in scenes)),
        d.get("total_emotion",
              sum(float(s.get("emotion", 0)) for s in scenes)))
    if not budget["ok"]:
        add("comicdrama-budget", "error",
            "scene budget does not sum to totals",
            "make scene budgets sum exactly", "budget")
    chapters = d.get("chapters") or []
    if chapters:
        episodes = comicdrama_season_split(
            chapters, d.get("words_per_episode", 6000))
        flat = [cid for ep in episodes for cid in ep["chapters"]]
        if flat != [c.get("id") for c in chapters]:
            add("comicdrama-season", "error",
                "chapter lost/split/reordered",
                "keep every chapter once, in order", "season")
        if d.get("episodes") is not None \
                and d["episodes"] != episodes:
            add("comicdrama-season", "error",
                "episode split does not recompute",
                "ship the recomputed split", "season")
    else:
        add("comicdrama-no-chapters", "warning",
            "bundle declares no chapters; the season "
            "split path is untested",
            "declare chapters or accept the "
            "single-piece bundle", "season")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _comicdrama_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("comicdrama-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"shots": compiled["shots"],
                 "duration_s": compiled["duration_s"],
                 "episodes": len(compiled["episodes"]),
                 "voices": len(compiled["voices"]),
                 "compile_hash": compiled["compile_hash"],
                 "comicdrama_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("comicdrama-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["comicdrama_ready"] = False
        if complete:
            if rendered != compiled:
                add("comicdrama-rendered-mismatch", "error",
                    "rendered comicdrama compile differs "
                    "from comicdrama_compile output",
                    "ship comicdrama_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in COMICDRAMA_STATUSES:
        add("comicdrama-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("comicdrama-output-failed", "error",
            "comicdrama marked failed",
            "re-run the contract; do not ship", "ship")
    return findings, complete, verified, facts


def _comicdrama_evaluate(d):
    raw, complete, verified, facts = \
        _comicdrama_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "comicdrama-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "comicdrama-accept-unknown-code",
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


def _comicdrama_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("comicdrama bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "premise", "cast",
            "scenes", "shots", "chapters",
            "words_per_episode", "frame", "rendered_frame",
            "stages", "floor", "max_attempts", "mock",
            "label", "ship", "total_shots", "total_emotion",
            "bible_hash", "handoff", "voices", "episodes",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def comicdrama_plan(d):
    """تخطّط بوابة comicdrama: board/licence/title/premise/
    cast/scenes/shots/chapters + rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("comicdrama", _comicdrama_normalise,
                      _comicdrama_evaluate, d)


comicdrama_check = _gate_check_fn(
    "comicdrama", "a", _comicdrama_evaluate,
    "comicdrama_coverage",
    doc="تتحقق من قاموس :func:`comicdrama_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


comicdrama_report = _gate_report_fn(
    "comicdrama", comicdrama_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def comicdrama_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    comicdrama الخاصة (الكود ثم الشدة بين قوسين)."""
    result = comicdrama_check(plan)
    lines = ["comicdrama: %d error(s), %d warning(s), "
             "comicdrama_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["comicdrama_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def comicdrama_coverage():
    """ضمانات comicdrama العشر، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (سلسلة أدوار بالترتيب المعلن كل تسليم
    مبصوم بسابقه، كل شخصية لقطة تطابق سمات
    الإنجيل المقفلة، درجات تدقيق تحت الأرضية
    تُطابَق للإعادة داخل سقف المحاولات، mock
    موسوم ولا يشحن نهائيًا، حجم الإطار المصيّر
    يساوي المعلن تمامًا، بصمة صوت لكل شخصية
    معادة ولا انهيار لصوت واحد، ميزانية مشاهد
    تجمع للكليات تمامًا، فصول تنقسم حلقات بلا
    فقد أو تقسيم أو إعادة ترتيب، كل مزوّد محلي
    أو mock)؛ وكلاء المضيف ومزوّدوه واعتماداته
    (ChrisChen667788/wind-comic، MIT كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(COMICDRAMA_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in COMICDRAMA_GUARANTEES])


def _handler(payload):
    """حكم film.comicdrama على حزمة معلنة.

    بحمولة فيها title وcast بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("comicdrama needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("cast") is None:
            raise ValueError(
                "comicdrama needs rendered, or "
                "title+cast")
        bundle["rendered"] = _comicdrama_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = comicdrama_report(comicdrama_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقود دراما قصيرة من سطر واحد: سلسلة أدوار كاتب ومخرج وأسلوب وشخصية ومشهد ولوحة قصة وفيديو ونطق ومزامنة شفاه ومحرر بالترتيب المعلن كل تسليم مبصوم بسابقه معاد حسابه، وكل شخصية لقطة تطابق سمات إنجيل الشخصيات المقفلة والانحراف يحظر، ودرجات تدقيق بصري اللقطات تحت الأرضية تُطابَق للإعادة داخل سقف المحاولات ولقطة مشحونة تحت الأرضية تحظر، ومصنوعات mock موسومة mock ولا تشحن أبدًا فيلمًا منتهيًا، وحجم الإطار المصيّر يساوي الإطار المعلن تمامًا 1080x1920 افتراضيًا، وبصمة صوت لكل شخصية معاد حسابها من الخطوط وشخصيتان لا تنهاران لصوت واحد، وميزانية لقطات وعاطفة لكل مشهد تجمع للكليات المعلنة تمامًا، وفصول رواية تنقسم حلقات بميزانية كلمات بلا فصل مفقود أو مقسّم أو معاد ترتيبه، وكل مزوّد مرحلة محلي أو mock والمزوّد السحابي أو المدفوع يحظر بوابة الشحن المحلي، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV وSRT قبل الشحن (comicdrama handoff bible audit mock frame voice budget season local ship short drama)',
        'board{name}, licence, title, premise, cast, scenes, shots, chapters?, rendered? | title+cast, accepted?'),
}


def comicdrama_demo_bundle():
    cast = [
        {"name": "girl",
         "traits": ["long-brown-braid", "burgundy-coat",
                    "red-boots"]},
        {"name": "boy",
         "traits": ["curly-brown-hair", "black-glasses",
                    "maroon-scarf", "grey-coat"]}]
    scenes = [{"id": "s1", "shots": 2, "emotion": 0.6},
              {"id": "s2", "shots": 2, "emotion": 0.9}]
    shots = [
        {"id": "sh1", "scene": "s1", "duration_s": 3.0,
         "speaker": "girl", "line": "Wait for me?",
         "audit_score": 88, "attempts": 1,
         "characters": {"girl": cast[0]["traits"]}},
        {"id": "sh2", "scene": "s1", "duration_s": 3.5,
         "speaker": "boy",
         "line": "I kept the lantern lit all the way home.",
         "audit_score": 91, "attempts": 1,
         "characters": {"boy": cast[1]["traits"]}},
        {"id": "sh3", "scene": "s2", "duration_s": 4.0,
         "speaker": "girl",
         "line": "Then we walk together, slowly, until dawn!",
         "audit_score": 84, "attempts": 2,
         "characters": {"girl": cast[0]["traits"],
                        "boy": cast[1]["traits"]}},
        {"id": "sh4", "scene": "s2", "duration_s": 2.5,
         "speaker": "boy", "line": "Together.",
         "audit_score": 95, "attempts": 1,
         "characters": {"boy": cast[1]["traits"]}}]
    chapters = [{"id": "ch1", "words": 3200},
                {"id": "ch2", "words": 4100},
                {"id": "ch3", "words": 2800},
                {"id": "ch4", "words": 3900}]
    bundle = {"board": {"name": "comicdrama-lantern-demo"},
              "licence": "contract-only",
              "title": "comicdrama-lantern-demo",
              "premise": "Two friends walk home by lantern "
                         "light before dawn.",
              "cast": cast, "scenes": scenes, "shots": shots,
              "chapters": chapters, "words_per_episode": 7000,
              "frame": [1080, 1920],
              "rendered_frame": [1080, 1920],
              "floor": 70, "max_attempts": 3,
              "mock": False, "label": "final", "ship": True,
              "total_shots": 4, "total_emotion": 1.5}
    compiled = comicdrama_compile(
        bundle["title"], bundle["premise"], cast, scenes, shots,
        chapters, 7000)
    bundle["bible_hash"] = compiled["bible_hash"]
    bundle["handoff"] = compiled["handoff"]
    bundle["voices"] = compiled["voices"]
    bundle["episodes"] = compiled["episodes"]
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
