"""
بوابة عقد تحرير بأسلوب متعلَّم من مأخذ خام
(film.stylecut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``stylecut`` في القلم الحي: محرر شخصي يقطع
مأخذ رأس متكلم خام إلى ريل منتهٍ بأسلوب المالك
المتعلَّم، كله على جهازه. هنا تُعاد حسابات
المقاطع الباقية والخط الخارج وتوقيت تعليق كل
كلمة بعد القص ومواضع الزوم والبطاقات والافتتاحية
والخاتمة وملف الأسلوب المتعلَّم من تحريرات سابقة
(وسيطا عتبة الصمت ومقياس الزوم ونمط تعليق غالب)
محليًا، وتُصيَّر لوحة التحرير محليًا. نموذج
ginxx009/spaghetticode-editor مدروس منها (MIT،
3 نجوم، كما دوّنها القلم في مسح الاكتشاف
run 218: أسقط فيديو خامًا وقل «حرّر هذا» فتحصل
على تحرير مقصوص معلّق برسوم متحركة يتعلّم
أسلوبك — هواء ميت ومآخذ مكررة تُقطع، تعليقات
على كل كلمة، زوم، بطاقات قائمة متحركة، مؤثرات
صوتية، افتتاحية متحركة تحمل عنوانك وخاتمة
إعجاب ومتابعة، كله بأدوات محلية مفتوحة مجانية؛
عقد فقط، وكلاء المضيف ومفرّغه ومُصيِّروه ونماذجه
خارجًا) — لا كود ولا نص مضمّن، ولا يُدّعى أن
المضيف شُغّل. (بحث stylecut في ملفات .md بمجلد
القلم لم يجد توثيقًا إضافيًا؛ التوثيق المعتمد
هنا هو ما دوّنه القلم في وحدة البوابة نفسها.)

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث stylecut في white_rose لم يجد شيئًا):
``film.samplecut`` تحكم على اعتماد المعاينة
و``film.seamstack`` على تخطيط كل مشهد؛ stylecut
تحكم على تحرير المأخذ الخام إلى ريل بالأسلوب
المتعلَّم نفسه.

- :func:`stylecut_kept_segments` بقاء/حذف معاد.
- :func:`stylecut_profile_from_history` ملف متعلَّم.
- :func:`stylecut_caption_times` تعليقات معاد توقيتها.
- :func:`stylecut_compile` تجميع التحرير وحكمه.
- :func:`stylecut_png_bytes` لوحة التحرير.
- :func:`stylecut_svg_text` ملخص SVG.
- :func:`stylecut_manifest_text` بيان التحرير.
- :func:`stylecut_export_json_text` تصدير JSON.
- :func:`stylecut_export_csv_text` تصدير CSV.
البوابة ``stylecut_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, segments,
words, edit, width, height, rendered, status,
accepted} بعشر ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك (طيّ
تدقيق 210). تحذير واحد خاص بالوردة: تحرير بلا
زوم يجعل مقياس الزوم وفجوته المتعلَّمين غير
مُختبَرين فيحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف ginxx009/spaghetticode-editor
(MIT كما دوّنها القلم، عقد فقط) ووكلاؤه ومفرّغه
ومُصيِّروه ونماذجه يبقون خارجًا؛ البوابة تحسب
وتصيّر وتحكم هنا محليًا.
"""
import csv
import hashlib
import io
import json
import statistics

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.stylecut"

STYLECUT_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("cuts", "kept segments recomputed: silence at/over the "
     "learned threshold and earlier takes of a repeated line "
     "are dropped; declared kept ids and output duration "
     "must match"),
    ("captions", "every word of every kept segment is "
     "captioned exactly once, retimed onto the output "
     "timeline after the cuts and the opening"),
    ("zooms", "zoom-ins sit inside the kept content, scale "
     "in range, non-overlapping, spaced by the learned gap"),
    ("cards", "checklist cards check off in order, each "
     "anchored to a later captioned word"),
    ("bookends", "animated opening carries the title first; "
     "like + follow outro closes the reel"),
    ("style", "the style profile is recomputed from edit "
     "history (medians + modal caption style) and the "
     "applied thresholds equal it"),
    ("local", "every tool is local, unpaid and permissively "
     "licensed; nothing leaves the machine"),
    ("rendered", "the edit board is really rendered locally "
     "and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
STYLECUT_STATUSES = ("completed", "failed")
STYLECUT_MAX_ITEMS = 65536
STYLECUT_LICENCES = ("MIT", "Apache-2.0", "BSD-3-Clause",
                     "free")
STYLECUT_CAPTION_STYLES = ("bounce", "hype", "clean",
                           "karaoke")
_EPS = 1e-6

_stylecut_num = _gate_num_finite_named
_stylecut_hash = _gate_hash


def _stylecut_seg_rows(segments):
    rows = []
    for seg in segments or []:
        if not isinstance(seg, dict):
            continue
        rows.append({
            "id": str(seg.get("id") or ""),
            "start": _stylecut_num(seg.get("start"), "segment start"),
            "end": _stylecut_num(seg.get("end"), "segment end"),
            "kind": str(seg.get("kind") or ""),
            "line": str(seg.get("line") or "")})
    return rows


def stylecut_kept_segments(segments, silence_min):
    """Recomputed keep/drop: silence at/over the threshold
    drops, shorter silence stays; for a repeated speech
    line only the last take stays. Returns (kept, dropped)
    id lists in raw order."""
    rows = _stylecut_seg_rows(segments)
    last_take = {}
    for row in rows:
        if row["kind"] == "speech" and row["line"]:
            last_take[row["line"]] = row["id"]
    kept, dropped = [], []
    for row in rows:
        if row["kind"] == "silence" and \
                row["end"] - row["start"] >= silence_min:
            dropped.append(row["id"])
        elif row["kind"] == "speech" and row["line"] and \
                last_take.get(row["line"]) != row["id"]:
            dropped.append(row["id"])
        else:
            kept.append(row["id"])
    return kept, dropped


def stylecut_profile_from_history(history):
    """Learned profile: median silence threshold and zoom
    scale, modal caption style (ties alphabetical)."""
    rows = [h for h in history or []
            if isinstance(h, dict)]
    if not rows:
        return {}
    styles = [str(h.get("caption_style") or "")
              for h in rows]
    modal = sorted(styles,
                   key=lambda s: (-styles.count(s), s))[0]
    return {
        "silence_min": statistics.median(
            _stylecut_num(h.get("silence_min"), "silence_min")
            for h in rows),
        "zoom_scale": statistics.median(
            _stylecut_num(h.get("zoom_scale"), "zoom_scale")
            for h in rows),
        "caption_style": modal,
        "min_zoom_gap": statistics.median(
            _stylecut_num(h.get("min_zoom_gap"), "min_zoom_gap")
            for h in rows)}


def stylecut_caption_times(segments, words, silence_min,
                           opening_s):
    """Recomputed captions: each word of a kept segment,
    retimed to opening + kept-content offset. Words in
    dropped segments are excluded. Returns caption rows."""
    rows = _stylecut_seg_rows(segments)
    kept, _ = stylecut_kept_segments(segments, silence_min)
    kept_set = set(kept)
    offsets, cursor = {}, float(opening_s)
    for row in rows:
        if row["id"] in kept_set:
            offsets[row["id"]] = cursor - row["start"]
            cursor += row["end"] - row["start"]
    captions = []
    for word in words or []:
        if not isinstance(word, dict):
            continue
        seg = str(word.get("segment") or "")
        if seg not in kept_set:
            continue
        captions.append({
            "text": str(word.get("text") or ""),
            "segment": seg,
            "start": round(_stylecut_num(word.get("start"),
                                "word start")
                           + offsets[seg], 6),
            "end": round(_stylecut_num(word.get("end"), "word end")
                         + offsets[seg], 6)})
    captions.sort(key=lambda c: (c["start"], c["text"]))
    return captions


def stylecut_compile(title, segments, words=None, edit=None,
                     width=540, height=960):
    """Compile one learned-style edit: cuts, captions,
    zooms, cards, bookends, style profile, local tools.
    Returns the hashed compile."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(segments, list) or not segments:
        raise ValueError("segments must be a non-empty list")
    if len(segments) > STYLECUT_MAX_ITEMS:
        raise ValueError("too many segments")
    width = int(_stylecut_num(width, "width"))
    height = int(_stylecut_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    ed = edit if isinstance(edit, dict) else {}
    rows = _stylecut_seg_rows(segments)

    style_p = []
    profile = stylecut_profile_from_history(
        ed.get("history"))
    declared_profile = ed.get("profile") \
        if isinstance(ed.get("profile"), dict) else {}
    if not profile:
        style_p.append("no-history")
    else:
        for key in ("silence_min", "zoom_scale",
                    "min_zoom_gap"):
            try:
                got = _stylecut_num(declared_profile.get(key), key)
            except (ValueError, TypeError):
                got = None
            if got is None or abs(got - profile[key]) > _EPS:
                style_p.append("profile-mismatch:" + key)
        if str(declared_profile.get("caption_style")
               or "") != profile["caption_style"]:
            style_p.append("profile-mismatch:caption_style")
        if profile["caption_style"] \
                not in STYLECUT_CAPTION_STYLES:
            style_p.append("bad-caption-style")
    silence_min = profile.get("silence_min", 0.0)

    cuts_p = []
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)) or not all(ids):
        cuts_p.append("segment-ids-not-unique")
    for row in rows:
        if row["kind"] not in ("speech", "silence"):
            cuts_p.append("bad-kind:" + row["id"])
        if row["end"] <= row["start"]:
            cuts_p.append("bad-span:" + row["id"])
    for prev, nxt in zip(rows, rows[1:]):
        if nxt["start"] < prev["end"] - _EPS:
            cuts_p.append("segments-overlap")
    kept, dropped = stylecut_kept_segments(
        segments, silence_min)
    if [str(x) for x in ed.get("kept") or []] != kept:
        cuts_p.append("kept-mismatch")

    book = ed.get("bookends") \
        if isinstance(ed.get("bookends"), dict) else {}
    opening = book.get("opening") \
        if isinstance(book.get("opening"), dict) else {}
    outro = book.get("outro") \
        if isinstance(book.get("outro"), dict) else {}
    try:
        opening_s = _stylecut_num(opening.get("duration"),
                         "opening duration")
        outro_s = _stylecut_num(outro.get("duration"),
                       "outro duration")
    except (ValueError, TypeError):
        opening_s = outro_s = -1.0
    book_p = []
    if not str(opening.get("title") or "").strip():
        book_p.append("opening-no-title")
    if opening_s <= 0 or outro_s <= 0:
        book_p.append("bookend-duration")
    if str(outro.get("cta") or "") != "like+follow":
        book_p.append("outro-no-like-follow")
    kept_s = sum(r["end"] - r["start"] for r in rows
                 if r["id"] in set(kept))
    output_s = round(max(opening_s, 0) + kept_s
                     + max(outro_s, 0), 6)
    try:
        declared_out = _stylecut_num(ed.get("output_duration"),
                            "output_duration")
    except (ValueError, TypeError):
        declared_out = None
    if declared_out is None \
            or abs(declared_out - output_s) > 1e-4:
        cuts_p.append("output-duration-mismatch")

    captions = stylecut_caption_times(
        segments, words, silence_min, max(opening_s, 0))
    cap_p = []
    declared_caps = ed.get("captions") \
        if isinstance(ed.get("captions"), list) else []
    norm = []
    for cap in declared_caps:
        if isinstance(cap, dict):
            norm.append({
                "text": str(cap.get("text") or ""),
                "segment": str(cap.get("segment") or ""),
                "start": round(_stylecut_num(cap.get("start"),
                                    "caption start"), 6),
                "end": round(_stylecut_num(cap.get("end"),
                                  "caption end"), 6)})
    if norm != captions:
        cap_p.append("captions-mismatch")
    kept_words = [w for w in words or []
                  if isinstance(w, dict)
                  and str(w.get("segment") or "")
                  in set(kept)]
    if len(captions) != len(kept_words):
        cap_p.append("word-not-captioned")
    if str(ed.get("caption_style") or "") != \
            profile.get("caption_style"):
        cap_p.append("caption-style-not-learned")

    zooms_p = []
    zooms = [z for z in ed.get("zooms") or []
             if isinstance(z, dict)]
    content_end = max(opening_s, 0) + kept_s
    prev_end, prev_start = None, None
    for zoom in zooms:
        try:
            zs = _stylecut_num(zoom.get("start"), "zoom start")
            ze = _stylecut_num(zoom.get("end"), "zoom end")
            scale = _stylecut_num(zoom.get("scale"), "zoom scale")
        except (ValueError, TypeError):
            zooms_p.append("zoom-undeclared")
            continue
        if zs < max(opening_s, 0) - _EPS \
                or ze > content_end + _EPS or ze <= zs:
            zooms_p.append("zoom-outside-content")
        if not 1.1 <= scale <= 2.0:
            zooms_p.append("zoom-scale-range")
        if profile and abs(scale
                           - profile["zoom_scale"]) > _EPS:
            zooms_p.append("zoom-scale-not-learned")
        if prev_end is not None and zs < prev_end - _EPS:
            zooms_p.append("zooms-overlap")
        if prev_start is not None and profile and \
                zs - prev_start < profile["min_zoom_gap"] \
                - _EPS:
            zooms_p.append("zooms-too-close")
        prev_end, prev_start = ze, zs

    cards_p = []
    cards = [c for c in ed.get("cards") or []
             if isinstance(c, dict)]
    prev_idx = -1
    for card in cards:
        if not str(card.get("label") or "").strip():
            cards_p.append("card-no-label")
        idx = card.get("at_word")
        if not isinstance(idx, int) \
                or isinstance(idx, bool) \
                or not 0 <= idx < len(captions):
            cards_p.append("card-anchor-out-of-range")
        elif idx <= prev_idx:
            cards_p.append("cards-out-of-order")
        else:
            prev_idx = idx

    local_p = []
    tools = [t for t in ed.get("tools") or []
             if isinstance(t, dict)]
    if not tools:
        local_p.append("no-tools")
    for tool in tools:
        name = str(tool.get("name") or "?")
        if tool.get("local") is not True:
            local_p.append("not-local:" + name)
        if tool.get("paid"):
            local_p.append("paid:" + name)
        if str(tool.get("licence") or "") \
                not in STYLECUT_LICENCES:
            local_p.append("bad-licence:" + name)

    problems = {
        "cuts": sorted(set(cuts_p)),
        "captions": sorted(set(cap_p)),
        "zooms": sorted(set(zooms_p)),
        "cards": sorted(set(cards_p)),
        "bookends": sorted(set(book_p)),
        "style": sorted(set(style_p)),
        "local": sorted(set(local_p))}
    stats = {"segments": len(rows), "kept": kept,
             "dropped": dropped,
             "captions": len(captions),
             "zooms": len(zooms), "cards": len(cards),
             "output_duration": output_s,
             "profile": profile,
             "problems": problems,
             "edit_ready": not any(problems.values())}
    body = {"kind": "stylecut-compile",
            "title": str(title), "width": width,
            "height": height, "segments": rows,
            "words": words or [], "edit": ed,
            "captions": captions, "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        stylecut_png_bytes(title, segments, words, edit,
                           width, height,
                           _compiled=body)).hexdigest()
    body["sha256"] = _stylecut_hash(body)
    return body


def stylecut_png_bytes(title, segments, words=None,
                       edit=None, width=540, height=960,
                       _compiled=None):
    """Render the edit board: kept/dropped segments on the
    output timeline, captions, zooms and cards."""
    from PIL import Image, ImageDraw
    body = _compiled or stylecut_compile(
        title, segments, words, edit, width, height)
    img = Image.new("RGB", (720, 900), (16, 16, 20))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "stylecut %s" % body["title"],
              fill=(255, 255, 255))
    st = body["stats"]
    for i, row in enumerate(body["segments"][:12]):
        y = 48 + i * 44
        kept = row["id"] in st["kept"]
        fill = (64, 140, 110) if kept else (120, 60, 60)
        draw.rectangle([20, y, 470, y + 36], fill=fill,
                       outline=(240, 240, 240))
        draw.text((28, y + 4),
                   "%s %s %s" % (row["id"], row["kind"],
                                 "KEEP" if kept
                                 else "CUT"),
                   fill=(255, 255, 255))
        draw.text((28, y + 20),
                   "%.1f-%.1fs %s"
                   % (row["start"], row["end"],
                      row["line"]),
                   fill=(220, 240, 220))
    draw.text((20, 600),
              "output %.2fs captions %d zooms %d cards %d"
              % (st["output_duration"], st["captions"],
                 st["zooms"], st["cards"]),
              fill=(255, 220, 120))
    draw.text((20, 630),
              "profile %s" % (st["profile"],),
              fill=(160, 255, 200))
    draw.text((20, 660),
              "kept %s" % ">".join(st["kept"]),
              fill=(200, 220, 255))
    draw.text((20, 690),
              "edit_ready %s" % st["edit_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _stylecut_args(d):
    return (d.get("title"), d.get("segments"),
            d.get("words"), d.get("edit"),
            d.get("width", 540), d.get("height", 960))


def stylecut_svg_text(title, segments, words=None, edit=None,
                      **kw):
    proof = stylecut_compile(title, segments, words, edit,
                             **kw)
    bars = []
    for i, row in enumerate(proof["segments"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="%s"/><text x="20" y="%d" '
            'font-size="13">%s %s</text>'
            % (30 + i * 30,
               int((row["end"] - row["start"]) * 40),
               "#408c6e" if row["id"]
               in proof["stats"]["kept"] else "#783c3c",
               44 + i * 30, row["id"], row["kind"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">output %ss edit %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars),
               proof["stats"]["output_duration"],
               proof["stats"]["edit_ready"]))


def stylecut_manifest_text(title, segments, words=None,
                           edit=None, **kw):
    proof = stylecut_compile(title, segments, words, edit,
                             **kw)
    st = proof["stats"]
    lines = ["stylecut %s" % title,
             "segments %d kept %s dropped %s"
             % (st["segments"], ">".join(st["kept"]),
                ">".join(st["dropped"]))]
    for cap in proof["captions"]:
        lines.append("caption %.2f-%.2f %s"
                     % (cap["start"], cap["end"],
                        cap["text"]))
    lines.append("output %s captions %d zooms %d cards %d"
                 % (st["output_duration"], st["captions"],
                    st["zooms"], st["cards"]))
    lines.append("edit %s render %s sha256 %s"
                 % (st["edit_ready"],
                    proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def stylecut_export_json_text(title, segments, words=None,
                              edit=None, **kw):
    return json.dumps(stylecut_compile(
        title, segments, words, edit, **kw),
        indent=2, sort_keys=True) + "\n"


def stylecut_export_csv_text(title, segments, words=None,
                             edit=None, **kw):
    proof = stylecut_compile(title, segments, words, edit,
                             **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["segment", "kind", "start", "end",
                     "kept"])
    for row in proof["segments"]:
        writer.writerow([row["id"], row["kind"],
                         row["start"], row["end"],
                         row["id"]
                         in proof["stats"]["kept"]])
    return buf.getvalue()


def _stylecut_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("stylecut-invalid-input", "error",
            "stylecut bundle must be a dict",
            "declare a stylecut bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("stylecut-board-undeclared", "error",
            "stylecut name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("stylecut-licence", "error",
            "licence %r is not contract-only "
            "(ginxx009/spaghetticode-editor, MIT; personal "
            "learned-style raw-take editor, dead air and "
            "retakes cut, word captions, zooms, checklist "
            "cards, opening/outro bookends, free local "
            "tools; house pattern contract-only, host "
            "agents outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = stylecut_compile(*_stylecut_args(d))
    except (ValueError, TypeError) as exc:
        add("stylecut-invalid-input", "error", str(exc),
            "declare an edit the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"segments": st["segments"],
                 "kept": st["kept"],
                 "dropped": st["dropped"],
                 "captions": st["captions"],
                 "zooms": st["zooms"],
                 "cards": st["cards"],
                 "output_duration": st["output_duration"],
                 "profile": st["profile"],
                 "edit_ready": st["edit_ready"]}
        labels = {
            "cuts": ("stylecut-cuts",
                     "kept segments and output duration "
                     "equal the recomputation"),
            "captions": ("stylecut-captions",
                         "every kept word captioned once, "
                         "retimed after the cuts"),
            "zooms": ("stylecut-zooms",
                      "zooms inside content at the learned "
                      "scale and gap"),
            "cards": ("stylecut-cards",
                      "checklist cards in word order"),
            "bookends": ("stylecut-bookends",
                         "titled opening first, like + "
                         "follow outro last"),
            "style": ("stylecut-style",
                      "profile recomputed from history"),
            "local": ("stylecut-local",
                      "local, unpaid, permissive tools "
                      "only")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        edit = d.get("edit") \
            if isinstance(d.get("edit"), dict) else {}
        if not [z for z in edit.get("zooms") or []
                if isinstance(z, dict)]:
            add("stylecut-no-zooms", "warning",
                "edit declares no zoom-ins; the learned "
                "zoom scale and gap are untested",
                "add a zoom-in or accept the flat edit",
                "zooms")
        if complete:
            if rendered != proof:
                add("stylecut-rendered-mismatch", "error",
                    "rendered stylecut compile differs "
                    "from stylecut_compile output",
                    "ship stylecut_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in STYLECUT_STATUSES:
        add("stylecut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("stylecut-output-failed", "error",
            "stylecut marked failed",
            "recompile the edit; do not ship")
    return findings, complete, verified, facts


def _stylecut_evaluate(d):
    raw, complete, verified, facts = _stylecut_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "stylecut-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "stylecut-accept-unknown-code",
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



def _stylecut_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("stylecut bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "segments",
            "words", "edit")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def stylecut_plan(d):
    """تخطّط بوابة stylecut: board/licence/title/segments/words/edit +
    width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("stylecut", _stylecut_normalise,
                      _stylecut_evaluate, d)


stylecut_check = _gate_check_fn(
    "stylecut", "a", _stylecut_evaluate,
    "stylecut_coverage",
    doc="تتحقق من قاموس :func:`stylecut_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


stylecut_report = _gate_report_fn(
    "stylecut", stylecut_check,
    doc="نتيجة البوابة + عدّات لكل كود لتحرير بأسلوب متعلَّم.")


def stylecut_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة stylecut
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = stylecut_check(plan)
    lines = ["stylecut: %d error(s), %d warning(s), "
             "stylecut_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["stylecut_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def stylecut_coverage():
    """ضمانات stylecut العشر، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (مقاطع محفوظة بعد حذف الصمت الطويل والمآخذ
    المبكرة للسطر المكرر، تعليقات كل كلمة محفوظة
    معاد توقيتها بعد القص والافتتاحية، زوم داخل
    المحتوى بالمقياس والفجوة المتعلَّمين، بطاقات
    قائمة بترتيب الكلمات، افتتاحية معنونة وخاتمة
    إعجاب ومتابعة، ملف أسلوب معاد من التاريخ
    بوسائط ونمط غالب، أدوات محلية غير مدفوعة)؛
    وكلاء المضيف ومفرّغه ومُصيِّره ونماذجه (MIT
    كما دوّنها القلم، عقد فقط) يبقون خارجًا."""
    return _gate_coverage(STYLECUT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in STYLECUT_GUARANTEES])


def _handler(payload):
    """حكم film.stylecut على حزمة معلنة.

    بحمولة فيها title وsegments بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("stylecut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("segments") is None:
            raise ValueError(
                "stylecut needs rendered, or "
                "title+segments")
        bundle["rendered"] = stylecut_compile(
            bundle["title"], bundle["segments"],
            bundle.get("words"), bundle.get("edit"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = stylecut_report(stylecut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد تحرير بأسلوب متعلَّم محليًا: مقاطع كلام وصمت يُحذف منها الصمت عند عتبة الملف المتعلَّم أو فوقها والمآخذ المبكرة للسطر المكرر ويبقى آخر مأخذ، والمدة الخارجة معاد حسابها مع الافتتاحية والخاتمة، وكل كلمة في مقطع محفوظ معلّقة مرة واحدة معاد توقيتها على الخط الخارج بعد القص والافتتاحية وبأسلوب التعليق المتعلَّم، وزوم داخل المحتوى المحفوظ بالمقياس المتعلَّم بلا تداخل وبفجوة متعلَّمة، وبطاقات قائمة تُعلَّم بترتيب كلمات متقدم، وافتتاحية متحركة تحمل العنوان أولًا وخاتمة إعجاب ومتابعة تغلق الريل، وملف الأسلوب معاد من تاريخ التحرير بوسائط الصمت والزوم والفجوة ونمط تعليق غالب والمطبَّق يساويه، وكل أداة محلية غير مدفوعة برخصة متساهلة، ولوحة التحرير مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (stylecut learned-style raw take edit dead air retakes captions zooms checklist cards opening outro ship auditable)',
        'board{name}, licence, title, segments, words?, edit?, width?, height?, rendered? | title+segments, accepted?'),
}
