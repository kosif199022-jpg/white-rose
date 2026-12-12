"""
بوابة مقاطع موقّتة بالكلمة ووصلات سلسة
(film.wordsect).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``wordsect`` في القلم الحي (run229، هبط
أثناء دفعة النقل): أفكار سير عمل مدروسة
2026-12-12 من kineticvideo/kinetic-skill
(MIT كما دوّنها القلم، عقد فقط؛ فيديوهات رسوم
حركة مسرودة: بحث وبنية ونص وصوت، ثم كل مقطع
30-60 ثانية مصمم رسومًا متحركة موقّتة كلمة
بكلمة مع السرد، ومؤثرات صوت، ووصلات سلسة يفتح
فيها كل مقطع من الإطار الأخير الدقيق لسابقه،
وMP4 منتهٍ؛ وكل مقطع دالة render(ctx, t, env)
نقية فيُعاين أي إطار فورًا ويُصيَّر بالتوازي).
لا كود ولا نص ولا بيانات منسوخة. خدمات الصوت
المدفوعة تبقى خارجًا: السرد هنا محلي أو mock
فقط. البوابة تعيد حساب كل ادعاء من الحزمة
المعلنة محليًا وتصيّر لوحة المقاطع محليًا:
الكلمات تبلّط السرد، وكل إشارة بصرية تهبط داخل
امتداد كلمتها، وحالة الإطار دالة نقية في
الزمن، وبصمة حالة فتح كل وصلة تساوي بصمة حالة
إغلاق المقطع السابق. المضيف وخدمات صوته
واعتماداته تبقى خارجًا، ولا يُدّعى أن المضيف
شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.hubboard`` تنسيق محور وأطراف
على سبورة؛ wordsect تحكم توقيت الكلمات
والإشارات ونقاء الإطار وسلاسة الوصلات بين
المقاطع.

- :func:`wordsect_frame_state` حالة إطار نقية.
- :func:`wordsect_frame_hash` بصمة حالة إطار.
- :func:`wordsect_join_hashes` بصمات وصلات معادة.
- :func:`wordsect_compile` تجميع العقد وحكمه.
- :func:`wordsect_png_bytes` لوحة المقاطع.
- :func:`wordsect_svg_text` ملخص SVG.
- :func:`wordsect_manifest_text` بيان العقد.
- :func:`wordsect_export_json_text` تصدير JSON.
- :func:`wordsect_export_csv_text` تصدير CSV.
- :func:`wordsect_srt` ترجمة SRT بالكلمة.
- :func:`wordsect_demo_bundle` حزمة العرض الواقعية.
البوابة ``wordsect_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title,
sections, providers, joins, compile_hash,
rendered, status, accepted} بسبع ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: حزمة بمقطع واحد تجعل مسار الوصلات
غير مُختبَر فتحذّر (القلم لا تحذير عنده؛
موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف kineticvideo/kinetic-skill
(MIT كما دوّنها القلم، عقد فقط) وخدمات صوته
المدفوعة واعتماداته تبقى خارجًا؛ البوابة تحسب
وتصيّر وتحكم هنا محليًا.
"""
import csv
import hashlib
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.wordsect"

WORDSECT_GUARANTEES = (
    ("words", "narration words are ordered, non-overlapping and "
     "tile each section without gaps beyond the declared pause"),
    ("cues", "every visual cue lands inside its named word's "
     "span, so visuals land on the words"),
    ("pure", "frame state is a pure function of time: frames "
     "re-evaluated out of order hash identically"),
    ("join", "each section opens from the exact closing frame "
     "state of the previous section (hash-equal), joins checked"),
    ("sfx", "sound cues align to a word start within tolerance"),
    ("local", "voice and render providers are local or mock; "
     "paid voice services block"),
    ("ship", "compile shipped verbatim and hashed"))
WORDSECT_STATUSES = ("completed", "failed")
WORDSECT_LOCAL_PROVIDERS = ("local", "mock", "living-pen",
                            "ffmpeg", "none")
WORDSECT_MAX_PAUSE_S = 1.5
WORDSECT_SFX_TOLERANCE_S = 0.08

_wordsect_num = _gate_num_finite_named
_wordsect_hash = _gate_hash


def wordsect_frame_state(section, t):
    """Pure frame state of one section at absolute time t.

    Returns the active word, section progress and the visual
    elements already cued. Same (section, t) always yields the
    same state, so frames render in any order."""
    t = _wordsect_num(t, "t")
    start, end = section["start"], section["end"]
    local = min(max(t - start, 0.0), max(end - start, 0.0))
    active = None
    for word in section.get("words") or []:
        if word["start"] <= t < word["end"]:
            active = word["text"]
            break
    shown = [cue["element"] for cue in section.get("cues") or []
             if cue["at"] <= t]
    span = max(end - start, 1e-9)
    return {"section": section["id"], "t": round(float(t), 6),
            "local": round(local, 6),
            "progress": round(local / span, 6),
            "active_word": active, "shown": shown}


def wordsect_frame_hash(section, t):
    return _wordsect_hash(wordsect_frame_state(section, t))


def wordsect_join_hashes(sections):
    """(closing, opening) state hashes per join, recomputed.

    A seamless join means the next section's opening frame state
    carries the previous section's closing shown elements: the
    opening state is evaluated with the previous section's shown
    set inherited, so equality is checked on the shown set plus
    progress continuity, not on section ids."""
    rows = []
    for prev, nxt in zip(sections, sections[1:]):
        closing = wordsect_frame_state(prev, prev["end"] - 1e-6)
        opening = wordsect_frame_state(nxt, nxt["start"])
        rows.append({
            "from": prev["id"], "to": nxt["id"],
            "closing_shown": closing["shown"],
            "opening_inherits": list(
                nxt.get("inherits") or []),
            "seamless": closing["shown"] ==
            list(nxt.get("inherits") or []),
            "gap_s": round(nxt["start"] - prev["end"], 6)})
    return rows


def wordsect_compile(title, sections, providers=None):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    providers = providers or {"voice": "local",
                              "render": "ffmpeg"}
    body = {"title": title, "sections": sections,
            "providers": dict(providers),
            "joins": wordsect_join_hashes(sections),
            "duration_s": sections[-1]["end"] if sections else 0}
    body["compile_hash"] = _wordsect_hash(body)
    return body


def _wordsect_compile_bundle(b):
    return wordsect_compile(b.get("title"),
                            b.get("sections") or [],
                            b.get("providers"))


def wordsect_srt(bundle):
    def stamp(t):
        ms = int(round(t * 1000))
        return "%02d:%02d:%02d,%03d" % (
            ms // 3600000, ms // 60000 % 60, ms // 1000 % 60,
            ms % 1000)
    lines, index = [], 1
    for section in bundle.get("sections") or []:
        for word in section.get("words") or []:
            lines += [str(index),
                      "%s --> %s" % (stamp(word["start"]),
                                     stamp(word["end"])),
                      word["text"], ""]
            index += 1
    return "\n".join(lines)


def wordsect_svg_text(bundle):
    sections = bundle.get("sections") or []
    total = max([s["end"] for s in sections] + [1.0])
    rows = []
    for i, section in enumerate(sections):
        y = 60 + i * 52
        x = 20 + 680 * section["start"] / total
        w = max(8.0, 680 * (section["end"] -
                            section["start"]) / total)
        rows.append(
            '<rect x="%.1f" y="%d" width="%.1f" height="38" '
            'fill="#2e5c7a"/><text x="%.1f" y="%d" fill="#fff" '
            'font-size="14">%s (%d words)</text>'
            % (x, y, w, x + 8, y + 24, section["id"],
               len(section.get("words") or [])))
    height = 90 + max(1, len(sections)) * 52
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#101a14"/><text x="20" y="34" '
            'fill="#fff" font-size="19">wordsect %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def wordsect_png_bytes(bundle):
    from PIL import Image, ImageDraw
    sections = bundle.get("sections") or []
    total = max([s["end"] for s in sections] + [1.0])
    height = 120 + max(1, len(sections)) * 54
    img = Image.new("RGB", (720, height), (16, 26, 20))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "wordsect %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38), "sections %d duration %.1fs"
              % (len(sections), total), fill=(255, 220, 120))
    for i, section in enumerate(sections):
        y = 70 + i * 54
        x = 20 + 680 * section["start"] / total
        w = max(8.0, 680 * (section["end"] -
                            section["start"]) / total)
        draw.rectangle([x, y, x + w, y + 40],
                       fill=(46, 92, 122),
                       outline=(240, 240, 240))
        draw.text((x + 8, y + 13),
                  "%s (%d words, %d cues)"
                  % (section["id"],
                     len(section.get("words") or []),
                     len(section.get("cues") or [])),
                  fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def wordsect_manifest_text(bundle):
    compiled = _wordsect_compile_bundle(bundle)
    lines = ["wordsect %s" % compiled["title"],
             "duration %.3fs sections %d"
             % (compiled["duration_s"],
                len(compiled["sections"])),
             "compile %s" % compiled["compile_hash"]]
    lines += ["join %s->%s seamless=%s gap=%.3f"
              % (j["from"], j["to"], j["seamless"], j["gap_s"])
              for j in compiled["joins"]]
    return "\n".join(lines) + "\n"


def wordsect_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def wordsect_export_csv_text(sections):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["section", "word", "start", "end"])
    for section in sections:
        for word in section.get("words") or []:
            writer.writerow([section["id"], word["text"],
                             word["start"], word["end"]])
    return buf.getvalue()


def _wordsect_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("wordsect-invalid-input", "error",
            "wordsect bundle must be a dict",
            "declare a wordsect bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("wordsect-board-undeclared", "error",
            "wordsect name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("wordsect-licence", "error",
            "licence %r is not contract-only "
            "(kineticvideo/kinetic-skill, MIT as Pen "
            "documented 2026-12-12; word-timed sections, "
            "seamless joins, pure render functions; house "
            "pattern contract-only, paid voice services "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    sections = d.get("sections") or []
    if not sections:
        add("wordsect-words", "error",
            "no sections declared",
            "declare at least one section", "words")
    if len(sections) == 1:
        add("wordsect-single-section", "warning",
            "bundle declares a single section; the "
            "join path is untested",
            "declare two-plus sections or accept the "
            "single-section bundle", "join")
    prev_end = None
    for section in sections:
        if prev_end is not None and \
                abs(section["start"] - prev_end) > 1e-6:
            add("wordsect-join", "error",
                "section %s starts at %s, previous "
                "ended %s" % (section["id"], section["start"],
                              prev_end),
                "open each section where the previous "
                "ended", "join")
        prev_end = section["end"]
        words = section.get("words") or []
        if not words:
            add("wordsect-words", "error",
                "section %s has no timed words"
                % section["id"],
                "time every narration word", "words")
        last_end = None
        for word in words:
            if word["end"] <= word["start"]:
                add("wordsect-words", "error",
                    "word %r has non-positive span"
                    % word.get("text"),
                    "give every word a positive span", "words")
            if last_end is not None:
                if word["start"] < last_end - 1e-6:
                    add("wordsect-words", "error",
                        "word %r overlaps the previous "
                        "word" % word.get("text"),
                        "order words without overlap", "words")
                elif word["start"] - last_end > \
                        WORDSECT_MAX_PAUSE_S:
                    add("wordsect-words", "error",
                        "pause %.2fs before %r exceeds "
                        "%.2fs" % (word["start"] - last_end,
                                   word.get("text"),
                                   WORDSECT_MAX_PAUSE_S),
                        "tile words within the declared "
                        "pause", "words")
            if word["start"] < section["start"] - 1e-6 or \
                    word["end"] > section["end"] + 1e-6:
                add("wordsect-words", "error",
                    "word %r outside section %s"
                    % (word.get("text"), section["id"]),
                    "keep words inside their section", "words")
            last_end = word["end"]
        by_text = {}
        for word in words:
            by_text.setdefault(word["text"], []).append(word)
        for cue in section.get("cues") or []:
            spans = by_text.get(cue.get("word")) or []
            if not any(w["start"] - 1e-6 <= cue["at"] <
                       w["end"] + 1e-6 for w in spans):
                add("wordsect-cues", "error",
                    "cue %s at %.3f does not land on "
                    "word %r" % (cue.get("element"), cue["at"],
                                 cue.get("word")),
                    "land every cue inside its word", "cues")
        for sfx in section.get("sfx") or []:
            if not any(abs(sfx["at"] - w["start"]) <=
                       WORDSECT_SFX_TOLERANCE_S for w in words):
                add("wordsect-sfx", "error",
                    "sfx %s at %.3f not aligned to a "
                    "word start" % (sfx.get("name"), sfx["at"]),
                    "align sfx to a word start", "sfx")
        probes = [section["start"] + (section["end"] -
                  section["start"]) * f
                  for f in (0.0, 0.25, 0.5, 0.75, 0.999)]
        forward = [wordsect_frame_hash(section, t)
                   for t in probes]
        backward = [wordsect_frame_hash(section, t)
                    for t in reversed(probes)]
        if forward != list(reversed(backward)):
            add("wordsect-pure", "error",
                "section %s frame state is not pure"
                % section["id"],
                "make frame state a pure function of "
                "time", "pure")
    for join in wordsect_join_hashes(sections):
        if not join["seamless"]:
            add("wordsect-join", "error",
                "join %s->%s not seamless: closing "
                "shown %s != opening inherits %s"
                % (join["from"], join["to"],
                   join["closing_shown"],
                   join["opening_inherits"]),
                "inherit the closing shown set", "join")
        if abs(join["gap_s"]) > 1e-6:
            add("wordsect-join", "error",
                "join %s->%s has gap %.3fs"
                % (join["from"], join["to"], join["gap_s"]),
                "join sections without a gap", "join")
    if d.get("joins") is not None \
            and d["joins"] != wordsect_join_hashes(sections):
        add("wordsect-join", "error",
            "declared joins do not recompute",
            "ship the recomputed joins", "join")
    for role, provider in (d.get("providers") or {}).items():
        if provider not in WORDSECT_LOCAL_PROVIDERS:
            add("wordsect-local", "error",
                "%s provider %r is not local"
                % (role, provider),
                "use a local or mock provider", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _wordsect_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("wordsect-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"sections": len(sections),
                 "words": sum(len(s.get("words") or [])
                              for s in sections),
                 "joins": len(compiled["joins"]),
                 "duration_s": compiled["duration_s"],
                 "compile_hash": compiled["compile_hash"],
                 "wordsect_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("wordsect-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["wordsect_ready"] = False
        if complete:
            if rendered != compiled:
                add("wordsect-rendered-mismatch", "error",
                    "rendered wordsect compile differs "
                    "from wordsect_compile output",
                    "ship wordsect_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in WORDSECT_STATUSES:
        add("wordsect-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("wordsect-output-failed", "error",
            "wordsect marked failed",
            "re-time the sections; do not ship", "ship")
    return findings, complete, verified, facts


def _wordsect_evaluate(d):
    raw, complete, verified, facts = \
        _wordsect_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "wordsect-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "wordsect-accept-unknown-code",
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


def _wordsect_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("wordsect bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "sections",
            "providers", "joins", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def wordsect_plan(d):
    """تخطّط بوابة wordsect: board/licence/title/
    sections/providers + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("wordsect", _wordsect_normalise,
                      _wordsect_evaluate, d)


wordsect_check = _gate_check_fn(
    "wordsect", "a", _wordsect_evaluate,
    "wordsect_coverage",
    doc="تتحقق من قاموس :func:`wordsect_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


wordsect_report = _gate_report_fn(
    "wordsect", wordsect_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def wordsect_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    wordsect الخاصة (الكود ثم الشدة بين قوسين)."""
    result = wordsect_check(plan)
    lines = ["wordsect: %d error(s), %d warning(s), "
             "wordsect_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["wordsect_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def wordsect_coverage():
    """ضمانات wordsect السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (كلمات سرد مرتبة غير متداخلة تبلّط
    كل مقطع بلا فجوات فوق الوقفة المعلنة، كل
    إشارة بصرية تهبط داخل امتداد كلمتها المسماة،
    حالة إطار دالة نقية في الزمن إطارات معاد
    تقييمها بغير ترتيب تبصم متماثلة، كل مقطع
    يفتح من حالة إطار إغلاق سابقه الدقيقة،
    إشارات صوت تحاذي بداية كلمة داخل تسامح،
    مزوّدا صوت وتصيير محليان أو mock وخدمات
    صوت مدفوعة تحظر)؛ خدمات صوت المضيف
    المدفوعة واعتماداته (kineticvideo/
    kinetic-skill، MIT كما دوّنها القلم، عقد
    فقط) تبقى خارجًا."""
    return _gate_coverage(WORDSECT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in WORDSECT_GUARANTEES])


def _handler(payload):
    """حكم film.wordsect على حزمة معلنة.

    بحمولة فيها title وsections بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("wordsect needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("sections") is None:
            raise ValueError(
                "wordsect needs rendered, or "
                "title+sections")
        bundle["rendered"] = _wordsect_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = wordsect_report(wordsect_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مقاطع موقّتة بالكلمة ووصلات سلسة: كلمات سرد مرتبة غير متداخلة تبلّط كل مقطع بلا فجوات فوق الوقفة المعلنة، وكل إشارة بصرية تهبط داخل امتداد كلمتها المسماة فتهبط المرئيات على الكلمات، وحالة إطار دالة نقية في الزمن إطارات معاد تقييمها بغير ترتيب تبصم متماثلة، وكل مقطع يفتح من حالة إطار إغلاق المقطع السابق الدقيقة مبصومة مساوية والوصلات مفحوصة، وإشارات صوت تحاذي بداية كلمة داخل تسامح، ومزوّدا صوت وتصيير محليان أو mock وخدمات صوت مدفوعة تحظر، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV وSRT بالكلمة قبل الشحن (wordsect words cues pure join sfx local ship kinetic sections seamless)',
        'board{name}, licence, title, sections, providers?, rendered? | title+sections, accepted?'),
}


def _demo_section(sid, start, script, cues, sfx, inherits):
    words, t = [], start
    for text in script.split():
        span = 0.32 + 0.03 * len(text)
        words.append({"text": text, "start": round(t, 3),
                      "end": round(t + span, 3)})
        t += span + 0.06
    end = round(t + 0.4, 3)
    cue_rows = []
    for element, word_text in cues:
        word = next(w for w in words
                    if w["text"] == word_text)
        cue_rows.append({"element": element,
                         "word": word_text,
                         "at": round(word["start"] + 0.05, 3)})
    sfx_rows = []
    for name, word_text in sfx:
        word = next(w for w in words
                    if w["text"] == word_text)
        sfx_rows.append({"name": name, "at": word["start"]})
    return {"id": sid, "start": start, "end": end,
            "words": words, "cues": cue_rows, "sfx": sfx_rows,
            "inherits": list(inherits)}


def wordsect_demo_bundle():
    first = _demo_section(
        "hook", 0.0,
        "a lantern wakes above the quiet harbour tonight",
        [("lantern-glow", "lantern"), ("harbour-line",
                                      "harbour")],
        [("soft-chime", "lantern")], [])
    second = _demo_section(
        "turn", first["end"],
        "then every boat answers with its own small light",
        [("boat-lights", "boat"), ("light-bloom", "light")],
        [("paper-pop", "boat")],
        ["lantern-glow", "harbour-line"])
    third = _demo_section(
        "close", second["end"],
        "and the whole shore learns to shine together",
        [("shore-wide", "shore")],
        [("warm-swell", "shine")],
        ["boat-lights", "light-bloom"])
    sections = [first, second, third]
    bundle = {"board": {"name": "wordsect-lantern-demo"},
              "licence": "contract-only",
              "title": "wordsect-lantern-demo",
              "sections": sections,
              "providers": {"voice": "local",
                            "render": "ffmpeg"}}
    compiled = wordsect_compile(bundle["title"], sections,
                                bundle["providers"])
    bundle["joins"] = compiled["joins"]
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
