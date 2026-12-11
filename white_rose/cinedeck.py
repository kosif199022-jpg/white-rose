"""بوابة عقد عرض الدروس السينمائي (film.cinedeck).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``cinedeck`` في القلم الحي (run 130،
d8582e2..4028601، هبطت كاملة أثناء دفعة pixvec
فضُمّنت بالترتيب): مخطط دروس معلن — دروس تحمل
نبضات مرتبة hook/scene/recap/close بسرد ومرئي —
يُبلَّط هنا محليًا على خط زمني متسلسل واحد،
ويُحوَّل عدد كلمات السرد إلى زمن كلام عند 2.5
كلمة/ث ويُقارن بمدة كل نبضة، ويُثبَت أن كل أصل
محلي وداخل ميزانية البايتات ليبقى العرض ملفًا
واحدًا دون اتصال. نموذج
romanticamaj/cinematic-deck مدروس منها (MIT حسب
القائمة فقط، غير موثقة كما دوّن القلم؛ المضيف
نفسه غير مضمّن) — عقد فقط، لا مضيف ولا كود
منسوخ، ولا يُدّعى أن مشاهد three.js أو فنًا
مولّدًا أو تركيب كلام حقيقيًا نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـcinedeck في الوردة):
``film.focuszone`` نبضات كاميرا على مشهد واحد؛
لا شيء قبلها بلّط مخطط دروس بنبضات وسرد مقاس
زمن كلامه وأصول محلية بميزانية بايتات.

- :func:`cinedeck_compile` تجميع العرض وقياسه.
- :func:`cinedeck_at` الدرس والنبضة عند زمن.
- :func:`cinedeck_png_bytes` ورقة اتصال PNG.
- :func:`cinedeck_svg_text` خط العرض SVG.
- :func:`cinedeck_chapters_text` فصول الدروس.
- :func:`cinedeck_manifest_text` بيان التجميع.
- البوابة ``cinedeck_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, lessons, duration_s, captions, assets,
  max_asset_bytes, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف romanticamaj/cinematic-deck
(رخصة غير موثقة، عقد فقط) ومشاهد three.js
والفن المولّد وتركيب الكلام وكتابة ملفات
المضيف يبقون خارجًا؛ البوابة تجمّع وتقيس
وتحكم هنا محليًا.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.cinedeck"

CINEDECK_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(romanticamaj/cinematic-deck MIT per listing "
     "only, unverified; host stays outside, no code "
     "copied)"),
    ("outlined", "lessons declared with id and label, "
     "each holding ordered beats of kind hook, scene, "
     "recap or close; one id per lesson, beat and "
     "asset"),
    ("timed", "beat durations tile one sequential "
     "timeline inside the declared duration; gaps, "
     "over-long and over-short beats measured"),
    ("narrated", "every beat's narration word count "
     "converted to speaking time at 2.5 words/s and "
     "compared with its beat duration; rushed and "
     "sparse beats named"),
    ("offline", "every asset declared local with its "
     "byte size; external assets block and the total "
     "is measured against the byte budget, so the "
     "deck stays one offline file"),
    ("captioned", "caption coverage of the timeline "
     "and reading speed measured; captions under "
     "half the timeline block"),
    ("rendered", "contact sheet, SVG timeline, "
     "chapters and manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
CINEDECK_STATUSES = ("completed", "failed")
CINEDECK_MAX_ITEMS = 65536
CINEDECK_BEAT_KINDS = ("hook", "scene", "recap", "close")


def _num(value, what):
    """A finite JSON number as float; bool/str refuse."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _item_id(item, kind):
    if not isinstance(item, dict):
        raise ValueError("%s must be a dict" % kind)
    wid = str(item.get("id") or "").strip()
    if not wid:
        raise ValueError("%s needs id" % kind)
    return wid


def _dup_ids(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _asset_rows(assets):
    rows = []
    for item in assets or []:
        aid = _item_id(item, "asset")
        size = item.get("bytes")
        if not isinstance(size, int) \
                or isinstance(size, bool) or size < 0:
            raise ValueError("asset bytes must be int >= 0")
        url = str(item.get("url") or "").strip()
        rows.append({
            "id": aid,
            "kind": str(item.get("kind") or "").strip(),
            "bytes": size, "url": url,
            "external": bool(item.get("external")) or bool(
                url.startswith(("http://", "https://",
                                "//")))})
    return rows


def _lesson_rows(lessons, asset_ids):
    lesson_rows, beat_rows = [], []
    unknown_kinds, unknown_assets, used_assets = \
        set(), set(), set()
    clock = 0.0
    for item in lessons or []:
        lid = _item_id(item, "lesson")
        beats_in = item.get("beats")
        if not isinstance(beats_in, (list, tuple)) \
                or len(beats_in) > CINEDECK_MAX_ITEMS:
            raise ValueError("lesson beats must be a list")
        start = clock
        lesson_beats = []
        for beat in beats_in:
            bid = _item_id(beat, "beat")
            kind = str(beat.get("kind") or "").strip()
            if kind not in CINEDECK_BEAT_KINDS:
                unknown_kinds.add(kind or "(empty)")
            dur = _num(beat.get("duration_s"),
                       "beat duration_s")
            if dur <= 0:
                raise ValueError("beat duration_s > 0")
            narration = str(
                beat.get("narration") or "").strip()
            words = len(narration.split())
            refs = beat.get("asset_refs") or []
            if not isinstance(refs, (list, tuple)):
                raise ValueError("asset_refs must be a list")
            refs = [str(r) for r in refs]
            for ref in refs:
                used_assets.add(ref)
                if ref not in asset_ids:
                    unknown_assets.add(ref)
            row = {
                "id": bid, "lesson_id": lid,
                "label": str(beat.get("label") or "").strip(),
                "kind": kind,
                "visual": str(
                    beat.get("visual") or "").strip(),
                "narration": narration, "words": words,
                "speaking_s": round(words / 2.5, 6),
                "speech_ratio": round(
                    words / 2.5 / dur, 6),
                "start_s": round(clock, 6),
                "duration_s": round(dur, 6),
                "end_s": round(clock + dur, 6),
                "asset_refs": refs}
            clock += dur
            lesson_beats.append(row)
            beat_rows.append(row)
        lesson_rows.append({
            "id": lid,
            "label": str(item.get("label") or "").strip(),
            "start_s": round(start, 6),
            "end_s": round(clock, 6),
            "duration_s": round(clock - start, 6),
            "beats": lesson_beats,
            "beat_count": len(lesson_beats)})
    return (lesson_rows, beat_rows, clock, unknown_kinds,
            unknown_assets, used_assets)


def _caption_rows(captions, duration):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"), "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError("caption needs 0 <= start < end")
        text = str(item.get("text") or "").strip()
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6), "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((max(0.0, start), min(duration, end)))
        if wps > 4.0:
            fast.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]
    return rows, covered, fast


def cinedeck_compile(title, lessons, duration_s,
                     captions=None, assets=None,
                     max_asset_bytes=2000000):
    """Compile a declared lesson outline -- lessons of
    ordered hook/scene/recap/close beats with
    narration and visuals -- tiling the beats onto
    one sequential timeline, converting narration
    words to speaking time against each beat, and
    proving every asset is local and inside the byte
    budget so the deck can ship as one offline file.
    Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("cinedeck title required")
    duration = _num(duration_s, "duration_s")
    budget = _num(max_asset_bytes, "max_asset_bytes")
    if duration <= 0 or budget <= 0:
        raise ValueError("duration/budget out of range")
    for name, value in (("lessons", lessons),
                        ("captions", captions),
                        ("assets", assets)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > CINEDECK_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)
    asset_rows = _asset_rows(assets)
    asset_ids = {r["id"] for r in asset_rows}
    lesson_rows, beat_rows, clock, unknown_kinds, \
        unknown_assets, used_assets = _lesson_rows(
            lessons, asset_ids)
    total_bytes = sum(r["bytes"] for r in asset_rows)
    caption_rows, covered, fast_captions = _caption_rows(
        captions, duration)
    kinds = [b["kind"] for b in beat_rows]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "max_asset_bytes": int(budget),
        "lessons": lesson_rows, "beats": beat_rows,
        "assets": asset_rows, "captions": caption_rows,
        "stats": {
            "lessons": len(lesson_rows),
            "beats": len(beat_rows),
            "assets": len(asset_rows),
            "timeline_s": round(clock, 6),
            "timeline_coverage": round(
                clock / duration, 6),
            "timeline_outside": clock > duration + 1e-9,
            "words": sum(b["words"] for b in beat_rows),
            "speaking_s": round(
                sum(b["speaking_s"] for b in beat_rows), 6),
            "recaps": kinds.count("recap"),
            "hooks": kinds.count("hook"),
            "closes": kinds.count("close"),
            "first_kind": kinds[0] if kinds else None,
            "last_kind": kinds[-1] if kinds else None,
            "asset_bytes": total_bytes,
            "asset_budget_ratio": round(
                total_bytes / budget, 6),
            "over_budget": total_bytes > budget,
            "external_assets": [r["id"] for r in asset_rows
                                if r["external"]],
            "unused_assets": sorted(
                asset_ids - used_assets),
            "unknown_assets": sorted(unknown_assets),
            "unknown_kinds": sorted(unknown_kinds),
            "duplicate_lessons": _dup_ids(lesson_rows),
            "duplicate_beats": _dup_ids(beat_rows),
            "duplicate_assets": _dup_ids(asset_rows),
            "empty_lessons": [r["id"] for r in lesson_rows
                              if not r["beat_count"]],
            "unlabelled": [r["id"] for r in
                           lesson_rows + beat_rows
                           if not r["label"]],
            "no_visual": [b["id"] for b in beat_rows
                          if not b["visual"]],
            "rushed": [b["id"] for b in beat_rows
                       if b["speech_ratio"] > 1.15],
            "sparse": [b["id"] for b in beat_rows
                       if b["speech_ratio"] < 0.35],
            "long_beats": [b["id"] for b in beat_rows
                           if b["duration_s"] > 20.0],
            "short_beats": [b["id"] for b in beat_rows
                            if b["duration_s"] < 2.0],
            "caption_coverage": round(covered / duration, 6),
            "fast_captions": fast_captions,
            "no_lessons": not lesson_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def cinedeck_at(title, lessons, duration_s, time_s,
                **kwargs):
    """Active lesson and beat at one time with beat
    progress; out-of-range refused."""
    req = cinedeck_compile(title, lessons, duration_s,
                           **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for beat in req["beats"]:
        if beat["start_s"] <= t < beat["end_s"] or (
                t == req["duration_s"]
                and beat["end_s"] == t):
            active = beat
    if active is None:
        return {"t": round(t, 6), "lesson": None,
                "beat": None, "kind": None,
                "progress": 0.0}
    return {"t": round(t, 6),
            "lesson": active["lesson_id"],
            "beat": active["id"], "kind": active["kind"],
            "progress": round(
                (t - active["start_s"])
                / active["duration_s"], 6)}


def cinedeck_chapters_text(title, lessons, duration_s,
                           **kwargs):
    """One chapter line per lesson, beats indented."""
    req = cinedeck_compile(title, lessons, duration_s,
                           **kwargs)
    rows = []
    for lesson in req["lessons"]:
        rows.append(
            "lesson %s %.3f..%.3fs beats %d %s"
            % (lesson["id"], lesson["start_s"],
               lesson["end_s"], lesson["beat_count"],
               lesson["label"]))
        for beat in lesson["beats"]:
            rows.append(
                "  beat %s %s %.3f..%.3fs words %d "
                "speech %.2f"
                % (beat["id"], beat["kind"],
                   beat["start_s"], beat["end_s"],
                   beat["words"], beat["speech_ratio"]))
    return "\n".join(rows) + ("\n" if rows else "")


def cinedeck_manifest_text(title, lessons, duration_s,
                           **kwargs):
    """Lesson/beat/asset manifest."""
    req = cinedeck_compile(title, lessons, duration_s,
                           **kwargs)
    st = req["stats"]
    rows = ["# cinedeck %s %.3fs %d lessons %d beats "
            "%d assets %d bytes (%.0f%% of budget) "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["lessons"], st["beats"], st["assets"],
               st["asset_bytes"],
               100 * st["asset_budget_ratio"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for lesson in req["lessons"]:
        rows.append(
            "lesson %s %.3f..%.3fs beats %d"
            % (lesson["id"], lesson["start_s"],
               lesson["end_s"], lesson["beat_count"]))
    for asset in req["assets"]:
        rows.append("asset %s %s %d bytes%s"
                    % (asset["id"], asset["kind"] or "-",
                       asset["bytes"],
                       " EXTERNAL" if asset["external"]
                       else ""))
    rows.append("timeline %.0f%% recaps %d unused %s"
                % (100 * st["timeline_coverage"],
                   st["recaps"],
                   st["unused_assets"] or "none"))
    return "\n".join(rows) + "\n"


def cinedeck_png_bytes(title, lessons, duration_s,
                       **kwargs):
    """Contact sheet: lesson timeline bars + beats."""
    from PIL import Image, ImageDraw
    req = cinedeck_compile(title, lessons, duration_s,
                           **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "cinedeck %s: %d lessons %d beats %.1fs "
              "%d bytes"
              % (req["title"], st["lessons"], st["beats"],
                 req["duration_s"], st["asset_bytes"]),
              fill=(240, 240, 245))
    colours = {"hook": (242, 194, 48),
               "scene": (62, 155, 79),
               "recap": (135, 206, 235),
               "close": (176, 48, 64)}
    span = max(req["duration_s"], 0.001)
    for idx, lesson in enumerate(req["lessons"][:12]):
        y = 70 + idx * 34
        draw.text((30, y), lesson["id"][:18],
                  fill=(180, 240, 200))
        for beat in lesson["beats"]:
            x0 = 220 + int(820 * beat["start_s"] / span)
            x1 = 220 + int(820 * beat["end_s"] / span)
            draw.rectangle(
                [x0, y, max(x1 - 2, x0 + 2), y + 20],
                fill=colours.get(beat["kind"],
                                 (120, 120, 140)))
            draw.text((x0 + 3, y + 4), beat["id"][:8],
                      fill=(20, 20, 26))
    notes = [
        "timeline %.0f%% words %d speaking %.1fs"
        % (100 * st["timeline_coverage"], st["words"],
           st["speaking_s"]),
        "assets %d bytes = %.0f%% of budget, "
        "external %d"
        % (st["asset_bytes"],
           100 * st["asset_budget_ratio"],
           len(st["external_assets"])),
        "recaps %d captions %.0f%%"
        % (st["recaps"], 100 * st["caption_coverage"]),
        "hook gold, scene green, recap blue, "
        "close red",
        "cinedeck sha %s" % req["sha256"][:16]]
    y = 70 + max(min(len(req["lessons"]), 12), 1) * 34 + 18
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def cinedeck_svg_text(title, lessons, duration_s,
                      **kwargs):
    """The deck timeline as SVG beat blocks."""
    req = cinedeck_compile(title, lessons, duration_s,
                           **kwargs)
    st = req["stats"]
    colours = {"hook": "#f2c230", "scene": "#3e9b4f",
               "recap": "#87ceeb", "close": "#b03040"}
    span = max(req["duration_s"], 0.001)
    height = 60 + max(len(req["lessons"]), 1) * 34
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="%d">' % height,
             '<rect width="1100" height="%d" '
             'fill="#181820"/>' % height]
    for idx, lesson in enumerate(req["lessons"]):
        y = 40 + idx * 34
        parts.append(
            '<text x="10" y="%d" fill="#b4f0c8" '
            'font-size="13">%s</text>'
            % (y + 15, lesson["id"]))
        for beat in lesson["beats"]:
            x = 220 + 820 * beat["start_s"] / span
            w = max(820 * beat["duration_s"] / span - 2, 2)
            parts.append(
                '<rect id="%s" x="%.1f" y="%d" '
                'width="%.1f" height="20" fill="%s"/>'
                % (beat["id"], x, y, w,
                   colours.get(beat["kind"], "#78788c")))
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">cinedeck %s: %d lessons, '
        '%d beats, captions %.0f%%</text>'
        % (height - 12, req["title"], st["lessons"],
           st["beats"], 100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "assets": d.get("assets"),
            "max_asset_bytes": d.get(
                "max_asset_bytes", 2000000)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("cinedeck-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("cinedeck-licence", "error",
            "licence %r is not contract-only "
            "(romanticamaj/cinematic-deck MIT per "
            "listing only, unverified; host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = cinedeck_compile(
            d.get("title"), d.get("lessons"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("cinedeck-invalid-input", "error", str(exc),
            "declare lessons the compiler can hold",
            "outlined")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"lessons": st["lessons"],
                 "beats": st["beats"],
                 "asset_bytes": st["asset_bytes"],
                 "timeline_coverage":
                     st["timeline_coverage"],
                 "sha256": proof["sha256"]}
        if st["no_lessons"]:
            add("cinedeck-no-lessons", "error",
                "no lessons declared",
                "declare the lesson outline", "outlined")
        if st["duplicate_lessons"] \
                or st["duplicate_beats"] \
                or st["duplicate_assets"]:
            add("cinedeck-duplicate-id", "error",
                "duplicate id(s) lessons %s beats %s "
                "assets %s"
                % (st["duplicate_lessons"],
                   st["duplicate_beats"],
                   st["duplicate_assets"]),
                "one id per lesson/beat/asset",
                "outlined")
        if st["unknown_kinds"]:
            add("cinedeck-unknown-kind", "error",
                "beat kind(s) %s not hook/scene/recap/"
                "close" % (st["unknown_kinds"],),
                "use a declared beat kind", "outlined")
        if st["unknown_assets"]:
            add("cinedeck-unknown-asset", "error",
                "beat(s) reference unknown asset(s) %s"
                % (st["unknown_assets"],),
                "reference only declared assets",
                "offline")
        if st["external_assets"]:
            add("cinedeck-external-asset", "error",
                "asset(s) %s are external; the deck "
                "must stay one offline file"
                % (st["external_assets"],),
                "bundle every asset locally", "offline")
        if st["over_budget"]:
            add("cinedeck-asset-budget", "error",
                "assets %d bytes over budget %d"
                % (st["asset_bytes"],
                   proof["max_asset_bytes"]),
                "shrink assets to the byte budget",
                "offline")
        if st["timeline_outside"]:
            add("cinedeck-timeline-outside", "error",
                "beats tile %.3fs past the %.3fs deck"
                % (st["timeline_s"], proof["duration_s"]),
                "keep beats inside the duration",
                "timed")
        if st["caption_coverage"] < 0.5:
            add("cinedeck-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("cinedeck-unlabelled", "warning",
                "unlabelled lesson/beat(s) %s"
                % (st["unlabelled"],),
                "label every lesson and beat",
                "outlined")
        if st["empty_lessons"]:
            add("cinedeck-empty-lesson", "warning",
                "lesson(s) %s hold no beats"
                % (st["empty_lessons"],),
                "drop or fill empty lessons", "outlined")
        if st["beats"] and st["first_kind"] != "hook":
            add("cinedeck-no-hook", "warning",
                "deck opens with %s, not a hook"
                % st["first_kind"],
                "open on a hook beat", "outlined")
        if st["beats"] and not st["recaps"]:
            add("cinedeck-no-recap", "warning",
                "no recap beat in the deck",
                "recap each lesson before moving on",
                "outlined")
        if st["beats"] and st["last_kind"] != "close":
            add("cinedeck-no-close", "warning",
                "deck ends with %s, not a close"
                % st["last_kind"],
                "end on a close beat", "outlined")
        if st["rushed"]:
            add("cinedeck-rushed", "warning",
                "beat(s) %s narration needs over 115%% "
                "of the beat at 2.5 words/s"
                % (st["rushed"],),
                "cut words or lengthen the beat",
                "narrated")
        if st["sparse"]:
            add("cinedeck-sparse", "warning",
                "beat(s) %s narration fills under 35%% "
                "of the beat" % (st["sparse"],),
                "add narration or shorten the beat",
                "narrated")
        if st["no_visual"]:
            add("cinedeck-no-visual", "warning",
                "beat(s) %s declare no visual"
                % (st["no_visual"],),
                "every beat shows something",
                "narrated")
        if st["long_beats"]:
            add("cinedeck-long-beat", "warning",
                "beat(s) %s run over 20s"
                % (st["long_beats"],),
                "split long beats", "timed")
        if st["short_beats"]:
            add("cinedeck-short-beat", "warning",
                "beat(s) %s run under 2s"
                % (st["short_beats"],),
                "merge flashing beats", "timed")
        if st["beats"] and not st["timeline_outside"] \
                and st["timeline_coverage"] < 0.99:
            add("cinedeck-timeline-gap", "warning",
                "beats tile only %.0f%% of the deck"
                % (100 * st["timeline_coverage"]),
                "tile the whole duration", "timed")
        if st["unused_assets"]:
            add("cinedeck-unused-asset", "warning",
                "asset(s) never referenced: %s"
                % st["unused_assets"],
                "drop dead bytes from the deck",
                "offline")
        if st["fast_captions"]:
            add("cinedeck-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("cinedeck-rendered-mismatch", "error",
                    "rendered cinedeck compile differs "
                    "from cinedeck_compile output",
                    "ship cinedeck_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CINEDECK_STATUSES:
        add("cinedeck-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("cinedeck-output-failed", "error",
            "cinedeck marked failed",
            "recompile the deck; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'cinedeck', raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'cinedeck',
        ('board', 'licence', 'title', 'lessons',
         'duration_s'),
        _compile_kwargs)


def cinedeck_plan(d):
    """Plan the cinedeck gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "lessons", "duration_s", "captions", "assets",
    "max_asset_bytes",
    "rendered": <cinedeck_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("cinedeck", _normalise,
                      _evaluate, d)


def cinedeck_check(plan):
    """Validate a :func:`cinedeck_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("cinedeck", "a",
                       _evaluate,
                       cinedeck_coverage, plan)


def cinedeck_report(plan):
    """Gate result + per-code counts for one deck."""
    return _gate_report(cinedeck_check, cinedeck_text,
                        plan)


def cinedeck_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("cinedeck", cinedeck_check, plan)


def cinedeck_coverage():
    """The seven cinedeck guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles the declared lesson outline itself
    (beat tiling, narration speaking time, offline
    asset budget, caption coverage); the deck host
    (romanticamaj/cinematic-deck MIT per listing
    only, unverified, contract only), three.js
    scenes, generated art, speech synthesis and
    host file write stay outside."""
    return _gate_coverage(
        CINEDECK_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("outlined", "covered",
             "lessons, beat kinds, ids"),
            ("timed", "covered",
             "sequential tiling, beat lengths"),
            ("narrated", "covered",
             "words to speaking time per beat"),
            ("offline", "covered",
             "local assets, byte budget"),
            ("captioned", "covered",
             "coverage, reading speed"),
            ("rendered", "covered",
             "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, lessons,
    duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "cinedeck needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("lessons") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "cinedeck needs rendered, or title+"
                "lessons+duration_s")
        bundle["rendered"] = cinedeck_compile(
            bundle["title"], bundle["lessons"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = cinedeck_report(cinedeck_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد عرض الدروس السينمائي: مخطط "
        "دروس معلن بنبضات hook/scene/recap/close "
        "بسرد ومرئي يُبلَّط على خط زمني متسلسل، "
        "وكلمات السرد تُحوَّل لزمن كلام عند 2.5 "
        "كلمة/ث وتُقارن بمدة النبضة، وكل أصل محلي "
        "داخل ميزانية البايتات ليبقى العرض ملفًا "
        "واحدًا دون اتصال، والخارجي والمجهول "
        "وخارج الخط يحظرون، وتغطية التعليقات "
        "تُقاس، وورقة PNG وخط SVG وفصول وبيان "
        "قبل الشحن (cinedeck cinematic lesson "
        "deck beats narration offline assets)",
        "board{name}, licence, title, lessons, "
        "duration_s, captions?, assets?, "
        "max_asset_bytes?, "
        "rendered? | title+lessons+duration_s, "
        "accepted?"),
}
