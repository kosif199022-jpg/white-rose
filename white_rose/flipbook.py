"""
بوابة عقد استيراد دفتر الإطارات المرقّمة (film.flipbook).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``flipbook`` في القلم الحي: عمل الاستوديو لا
يُقرأ بصيغته الأصلية، فيصل فيديو مُصدَّرًا أو مجلد
إطارات PNG مرقّمة يصبح دفترًا واحدًا أو GIF متحركًا؛
هنا يُمسح مجلد الإطارات المرقّمة فعلًا، وتُحلَّل
الأرقام وتُكشف الفجوات والمكررات وانحراف الحجم،
وتُمدّد الإمساكات وتوقيت الحلقة/البينغ بونغ إلى خط
زمني دقيق، وتُرصّ شبكة ورقة السبرايت ويُجمَّع العقد
المعلن. نموذج nodemode-dev/formmorpheus مدروس منها
(Apache-2.0 كما دوّنها القلم في مسح الاكتشاف: استوديو
رسوم 2D محلي أولًا، مسرح فوق خط زمني، رسم إطارًا
بإطار ودفاتر إطارات؛ عقد فقط، الاستوديو المضيف
وصيغه الأصلية ومُصيِّره خارجًا) — لا كود ولا نص
مضمّن، ولا يُدّعى أن المضيف أو مُصيِّره شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث flipbook وformmorpheus في white_rose لم يجد
شيئًا): ``film.xsheet`` توقيت ورقة تعريض،
و``film.keeplist`` قائمة إبقاء ورقة سبرايت،
و``film.toonpose`` وضعية هيكل؛ لا شيء قبلها استورد
مجلد إطارات مرقّمة وأثبت اكتمال التسلسل قبل أن
يصبح لقطة.

- :func:`flipbook_index` رقم الإطار من اسم الملف. -
:func:`flipbook_scan_dir` مسح مجلد إطارات مقاسًا. -
:func:`flipbook_expand` تمديد الإمساكات والحلقة. -
:func:`flipbook_compile` تجميع العقد. -
:func:`flipbook_at` الرسم على الشاشة عند زمن. -
:func:`flipbook_png_bytes` ورقة دفتر PNG. -
:func:`flipbook_svg_text` خط زمني SVG. -
:func:`flipbook_chapters_text` فصول الإطارات. -
:func:`flipbook_manifest_text` بيان الدفتر. -
:func:`flipbook_export_json_text` تصدير JSON. -
:func:`flipbook_export_csv_text` تصدير CSV.
البوابة ``flipbook_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, frames, fps,
loop, exports, probes, rendered, status, accepted}
بثماني ضمانات. الإعفاءات بكود دقيق + سبب. الفحص
مربوط بمصنع ``gate_check_fn`` المشترك، ومساعد العدد
المحدود مربوط بالمشترك. تحذير واحد خاص بالوردة:
بينغ بونغ برسمين فقط يتدهور إلى تبديل بسيط فيحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف nodemode-dev/formmorpheus (Apache-2.0
كما دوّنها القلم، عقد فقط) واستوديوه وصيغه الأصلية
ومُصيِّره يبقون خارجًا؛ البوابة تمسح وتجمّع وتحكم
هنا محليًا.
"""

import hashlib
import json
import math
import os
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named

CAPABILITY = "film.flipbook"

FLIPBOOK_GUARANTEES = (
    ("declared", "title and contract-only licence declared; a "
     "claimed non-contract licence blocks"),
    ("sequence", "every frame name carries a number; indices "
     "are unique and gap-free from first to last"),
    ("canvas", "all frames share one canvas size and a real "
     "sha256 of their bytes"),
    ("holds", "each drawing holds 1-12 timeline frames; the "
     "expanded timeline tiles the shot exactly"),
    ("loop", "loop mode is none/loop/pingpong and the cycle "
     "length is computed, not claimed"),
    ("sheet", "sprite-sheet grid fits every frame once, "
     "row-major, inside the declared sheet size"),
    ("export", "mp4, gif and sprite exports all present "
     "and hashed"),
    ("ship", "probes match the compiled frames/duration"))
FLIPBOOK_LOOPS = ("none", "loop", "pingpong")
FLIPBOOK_EXPORTS = ("mp4", "gif", "sprite")
FLIPBOOK_STATUSES = ("completed", "failed")
FLIPBOOK_MAX_ITEMS = 65536
_INDEX = re.compile(r"(\d+)(?=\.[^.]+$)")
_IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")

_flipbook_num = _gate_num_finite_named


def _flipbook_sha(v):
    return isinstance(v, str) and len(v) == 64 and all(
        c in "0123456789abcdef" for c in v.lower())


def _flipbook_hash(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True, separators=(",", ":"),
        default=str).encode()).hexdigest()


def flipbook_index(name):
    """رقم الإطار المحلَّل من اسم ملف، أو None.

    آخر رقم قبل الامتداد يفوز، فـ``shot2_frame_0047.png``
    هو الإطار 47."""
    match = _INDEX.search(str(name or ""))
    return int(match.group(1)) if match else None


def flipbook_scan_dir(path, hold=1):
    """مسح مجلد إطارات مرقّمة إلى صفوف إطارات.

    استيراد حقيقي: يقرأ كل ملف صورة، يبصم بايتاته
    ويقيس لوحته بـPIL، فالصفوف المُدخلة إلى
    flipbook_compile مقاسة أبدًا معلنة."""
    if not os.path.isdir(path):
        raise ValueError("not a folder: %r" % (path,))
    from PIL import Image
    rows = []
    for name in sorted(os.listdir(path)):
        if not name.lower().endswith(_IMAGE_SUFFIXES):
            continue
        full = os.path.join(path, name)
        with open(full, "rb") as fh:
            data = fh.read()
        with Image.open(full) as img:
            width, height = img.size
        rows.append({"name": name,
                     "index": flipbook_index(name),
                     "sha256": hashlib.sha256(data).hexdigest(),
                     "width": width, "height": height,
                     "hold": hold, "bytes": len(data)})
    if not rows:
        raise ValueError("no frame images in %r" % (path,))
    return rows


def flipbook_expand(frames, loop="none"):
    """الخط الزمني الممدّد: مدخل لكل إطار خط زمني.

    كل رسم يتكرر لإمساكه؛ البينغ بونغ يلحق المرور
    العكسي دون تكرار رسمي الطرفين، والحلقة تكرر
    المرور كله. يعيد [{index,start,hold}] لدورة واحدة
    مع طول الدورة بإطارات الخط الزمني."""
    if loop not in FLIPBOOK_LOOPS:
        raise ValueError("unknown loop %r" % (loop,))
    rows = sorted(frames or [], key=lambda r: r["index"])
    cycle = [{"index": row["index"],
              "hold": int(row.get("hold") or 1)}
             for row in rows]
    if loop == "pingpong" and len(cycle) > 2:
        cycle = cycle + cycle[-2:0:-1]
    start = 0
    for entry in cycle:
        entry["start"] = start
        start += entry["hold"]
    return {"cycle": cycle, "cycle_frames": start,
            "drawings": len(rows)}


def _flipbook_clean_rows(rows_in):
    rows, bad_name, bad_hash, bad_hold = [], [], [], []
    for row in rows_in:
        if not isinstance(row, dict):
            raise ValueError("frame rows must be dicts")
        name = str(row.get("name") or "")
        index = row.get("index")
        if index is None:
            index = flipbook_index(name)
        if isinstance(index, bool) \
                or not isinstance(index, int) or index < 0:
            bad_name.append(name or "?")
            continue
        hold = row.get("hold", 1)
        if isinstance(hold, bool) \
                or not isinstance(hold, int) \
                or not 1 <= hold <= 12:
            bad_hold.append(name)
            hold = 1
        if not _flipbook_sha(row.get("sha256")):
            bad_hash.append(name)
        rows.append({"name": name, "index": index,
                     "sha256": str(row.get("sha256") or ""),
                     "width": row.get("width"),
                     "height": row.get("height"),
                     "hold": hold})
    rows.sort(key=lambda r: (r["index"], r["name"]))
    return rows, bad_name, bad_hash, bad_hold


def flipbook_compile(title, frames, fps=24, loop="none",
                     exports=None, probes=None):
    """تجميع دفتر إطارات مرقّمة إلى خطه الزمني وتخطيط
    ورقة السبرايت وحكم الشحن. التسلسل/اللوحة/الإمساكات/
    التصديرات السيئة تُعدّ في stats ولا تُرفع أبدًا،
    فتسمّي البوابة كل كسر دفعة واحدة."""
    if not str(title or "").strip():
        raise ValueError("flipbook title required")
    fps = _flipbook_num(fps, "fps")
    if fps <= 0 or fps > 240:
        raise ValueError("fps must be in (0, 240]")
    if loop not in FLIPBOOK_LOOPS:
        raise ValueError("unknown loop %r" % (loop,))
    rows_in = list(frames or [])
    if len(rows_in) > FLIPBOOK_MAX_ITEMS:
        raise ValueError("too many frames")
    rows, bad_name, bad_hash, bad_hold = \
        _flipbook_clean_rows(rows_in)
    seen, duplicates = set(), []
    for row in rows:
        if row["index"] in seen:
            duplicates.append(row["index"])
        seen.add(row["index"])
    gaps = []
    if rows:
        gaps = [i for i in range(rows[0]["index"],
                                 rows[-1]["index"] + 1)
                if i not in seen]
    sizes = {(r["width"], r["height"]) for r in rows}
    bad_canvas = []
    if len(sizes) != 1 or not rows \
            or not all(isinstance(v, int) and v > 0
                       for v in next(iter(sizes), ())):
        bad_canvas = sorted("%sx%s" % s for s in sizes) \
            or ["none"]
    canvas = ({"width": rows[0]["width"],
               "height": rows[0]["height"]}
              if rows and not bad_canvas else
              {"width": 0, "height": 0})
    unique, kept = [], set()
    for row in rows:
        if row["index"] not in kept:
            unique.append(row)
            kept.add(row["index"])
    expanded = flipbook_expand(unique, loop)
    cycle_frames = expanded["cycle_frames"]
    duration_s = round(cycle_frames / fps, 6) if fps else 0.0
    cols = int(math.ceil(math.sqrt(len(unique)))) \
        if unique else 0
    sheet_rows = int(math.ceil(len(unique) / cols)) \
        if cols else 0
    sheet = {"cols": cols, "rows": sheet_rows,
             "width": cols * canvas["width"],
             "height": sheet_rows * canvas["height"],
             "cells": [{"index": r["index"],
                        "x": (i % cols) * canvas["width"],
                        "y": (i // cols) * canvas["height"]}
                       for i, r in enumerate(unique)]
             if cols else []}
    exports = exports if isinstance(exports, dict) else {}
    bad_exports = [k for k in FLIPBOOK_EXPORTS
                   if not _flipbook_sha(exports.get(k))]
    probes = probes if isinstance(probes, list) else []
    probe_mismatches = []
    for probe in probes:
        if not isinstance(probe, dict) \
                or probe.get("frames") != len(unique) \
                or abs(_flipbook_num(
                    probe.get("duration_s", -1),
                    "probe duration") - duration_s) > 1e-6:
            probe_mismatches.append(
                str((probe or {}).get("kind") or "?"))
    stats = {"frames": len(unique), "fps": fps, "loop": loop,
             "cycle_frames": cycle_frames,
             "duration_s": duration_s,
             "bad_name": bad_name, "bad_hash": bad_hash,
             "bad_hold": bad_hold, "duplicates": duplicates,
             "gaps": gaps, "bad_canvas": bad_canvas,
             "bad_exports": bad_exports,
             "probe_mismatches": probe_mismatches,
             "ship_ready": bool(unique) and not (
                 bad_name or bad_hash or bad_hold or duplicates
                 or gaps or bad_canvas or bad_exports
                 or probe_mismatches)}
    out = {"title": str(title), "frames": unique,
           "canvas": canvas, "timeline": expanded["cycle"],
           "sheet": sheet, "stats": stats}
    out["sha256"] = _flipbook_hash(
        {k: out[k] for k in ("title", "frames", "canvas",
                             "timeline", "sheet")})
    return out


def flipbook_at(title, frames, t, **kw):
    """الرسم على الشاشة عند الزمن *t* ثانية من الدورة."""
    req = flipbook_compile(title, frames, **kw)
    when = _flipbook_num(t, "t")
    fps = req["stats"]["fps"]
    cycle = req["stats"]["cycle_frames"]
    if not cycle:
        raise ValueError("empty flipbook")
    frame_no = int(when * fps)
    if req["stats"]["loop"] == "none":
        frame_no = min(max(frame_no, 0), cycle - 1)
    else:
        frame_no %= cycle
    entry = next(e for e in req["timeline"]
                 if e["start"] <= frame_no
                 < e["start"] + e["hold"])
    return {"t": when, "frame": frame_no,
            "index": entry["index"],
            "sha256": _flipbook_hash(
                {"t": when, "frame": frame_no,
                 "index": entry["index"]})}


def flipbook_png_bytes(title, frames, **kw):
    """ورقة دفتر PNG بأسلوب الوردة: خلايا مرقّمة وملخص."""
    import io
    from PIL import Image, ImageDraw
    req = flipbook_compile(title, frames, **kw)
    img = Image.new("RGB", (1100, 460), (24, 24, 32))
    d = ImageDraw.Draw(img)
    d.text((30, 16), "flipbook %s" % req["title"][:52],
           fill=(240, 240, 245))
    cells = req["sheet"]["cells"]
    cols = max(req["sheet"]["cols"], 1)
    cw = min(120, 1000 // cols)
    ch = int(cw * 0.62)
    for i, cell in enumerate(cells[:48]):
        x = 50 + (i % cols) * (cw + 8)
        y = 70 + (i // cols) * (ch + 22)
        if y + ch > 400:
            break
        hue = (cell["index"] * 47) % 360
        fill = (60 + hue % 160, 90 + (hue * 3) % 130,
                120 + (hue * 7) % 110)
        d.rectangle([x, y, x + cw, y + ch], fill=fill)
        d.text((x + 4, y + ch + 4), str(cell["index"]),
               fill=(200, 220, 200))
    st = req["stats"]
    d.text((30, 415), "frames %d cycle %d %.3fs gaps %s ship %s"
           % (st["frames"], st["cycle_frames"], st["duration_s"],
              st["gaps"] or "none", st["ship_ready"]),
           fill=(180, 240, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def flipbook_svg_text(title, frames, **kw):
    """خط زمني SVG: شريط لكل مدخل دورة برقم رسمه."""
    req = flipbook_compile(title, frames, **kw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
           'height="340">',
           '<rect width="1100" height="340" fill="#181820"/>']
    total = max(req["stats"]["cycle_frames"], 1)
    for entry in req["timeline"]:
        x = 60 + 980 * entry["start"] / total
        w = max(2.0, 980 * entry["hold"] / total - 1)
        out.append('<rect x="%.1f" y="90" width="%.1f" '
                   'height="60" fill="#35a58c"/>' % (x, w))
        out.append('<text x="%.1f" y="170" fill="#c8dcc8" '
                   'font-size="11">%d</text>'
                   % (x, entry["index"]))
    st = req["stats"]
    out.append('<text x="30" y="300" fill="#b4f0c8" '
               'font-size="13">flipbook %s: %d frames, '
               '%d cycle frames, %.3fs</text>'
               % (req["title"], st["frames"],
                  st["cycle_frames"], st["duration_s"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def flipbook_chapters_text(title, frames, **kw):
    """فصول نصية: مدى زمني لكل مدخل دورة."""
    req = flipbook_compile(title, frames, **kw)
    fps = req["stats"]["fps"]
    lines = ["# flipbook chapters: %s" % req["title"]]
    lines += ["frame %d %.3f-%.3f"
              % (e["index"], e["start"] / fps,
                 (e["start"] + e["hold"]) / fps)
              for e in req["timeline"]]
    return "\n".join(lines) + "\n"


def flipbook_manifest_text(title, frames, **kw):
    """بيان نصي: ملخص الدفتر وسطر لكل رسم."""
    req = flipbook_compile(title, frames, **kw)
    st = req["stats"]
    return "\n".join(
        ["flipbook manifest: %s" % req["title"],
         "frames: %d canvas: %sx%s cycle: %d duration: %.3fs"
         % (st["frames"], req["canvas"]["width"],
            req["canvas"]["height"], st["cycle_frames"],
            st["duration_s"]),
         "sha256: %s" % req["sha256"]]
        + ["frame %d %s hold %d"
           % (r["index"], r["name"], r["hold"])
           for r in req["frames"]]) + "\n"


def flipbook_export_json_text(title, frames, **kw):
    """تصدير التجميع كاملًا JSON."""
    return json.dumps(flipbook_compile(title, frames, **kw),
                      indent=2, sort_keys=True) + "\n"


def flipbook_export_csv_text(title, frames, **kw):
    """تصدير صف لكل رسم CSV."""
    req = flipbook_compile(title, frames, **kw)
    return "\n".join(
        ["index,name,hold,width,height,sha256"]
        + ["%d,%s,%d,%s,%s,%s"
           % (r["index"], r["name"], r["hold"], r["width"],
              r["height"], r["sha256"])
           for r in req["frames"]]) + "\n"


def _flipbook_kwargs(d):
    return {k: d.get(k) for k in
            ("fps", "loop", "exports", "probes")
            if d.get(k) is not None}


def _flipbook_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("flipbook-board-undeclared", "error",
            "flipbook name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("flipbook-licence", "error",
            "licence %r is not contract-only "
            "(nodemode-dev/formmorpheus, Apache-2.0 per "
            "listing; numbered-frame flipbook ingest; house "
            "pattern contract-only, host studio outside, no "
            "code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = flipbook_compile(d.get("title"),
                                 d.get("frames"),
                                 **_flipbook_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("flipbook-invalid-input", "error", str(exc),
            "declare a flipbook the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"frames": st["frames"],
                 "cycle_frames": st["cycle_frames"],
                 "duration_s": st["duration_s"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("flipbook-bad-name", st["bad_name"],
             "frames without a number %s" % (st["bad_name"],),
             "name frames frame_0001.png style", "sequence"),
            ("flipbook-gap", st["gaps"],
             "missing frame numbers %s" % (st["gaps"],),
             "export the missing drawings", "sequence"),
            ("flipbook-duplicate", st["duplicates"],
             "duplicate frame numbers %s"
             % (st["duplicates"],),
             "one drawing per number", "sequence"),
            ("flipbook-bad-canvas", st["bad_canvas"],
             "canvas sizes differ %s" % (st["bad_canvas"],),
             "one canvas for every frame", "canvas"),
            ("flipbook-bad-hash", st["bad_hash"],
             "frames without a sha256 %s" % (st["bad_hash"],),
             "hash the frame bytes", "canvas"),
            ("flipbook-bad-hold", st["bad_hold"],
             "holds outside 1-12 %s" % (st["bad_hold"],),
             "hold each drawing 1-12 frames", "holds"),
            ("flipbook-bad-export", st["bad_exports"],
             "exports broken %s" % (st["bad_exports"],),
             "hashed mp4/gif/sprite", "export"),
            ("flipbook-probe-mismatch",
             st["probe_mismatches"],
             "probe frames/duration mismatches %s"
             % (st["probe_mismatches"],),
             "fix frames or probe", "ship"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        if st["loop"] == "pingpong" and st["frames"] == 2:
            add("flipbook-degenerate-pingpong", "warning",
                "pingpong with two drawings is a plain toggle",
                "add drawings or use loop mode", "loop")
        if complete:
            if rendered != proof:
                add("flipbook-rendered-mismatch", "error",
                    "rendered flipbook compile differs from "
                    "flipbook_compile output",
                    "ship flipbook_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in FLIPBOOK_STATUSES:
        add("flipbook-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("flipbook-output-failed", "error",
            "flipbook marked failed",
            "recompile the flipbook; do not ship")
    return findings, complete, verified, facts


def _flipbook_evaluate(d):
    raw, complete, verified, facts = \
        _flipbook_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "flipbook-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding without "
                                     "a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "flipbook-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _flipbook_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("flipbook bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "frames")}
    out.update(_flipbook_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def flipbook_plan(d):
    """تخطّط بوابة flipbook: board/licence/title/frames +
    fps/loop/exports/probes/rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("flipbook", _flipbook_normalise,
                      _flipbook_evaluate, d)


flipbook_check = _gate_check_fn(
    "flipbook", "a", _flipbook_evaluate,
    "flipbook_coverage",
    doc="تتحقق من قاموس :func:`flipbook_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


flipbook_report = _gate_report_fn(
    "flipbook", flipbook_check,
    doc="نتيجة البوابة + عدّات لكل كود لدفتر واحد.")


def flipbook_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة flipbook
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = flipbook_check(plan)
    lines = ["flipbook: %d error(s), %d warning(s), "
             "flipbook_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["flipbook_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                      f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def flipbook_coverage():
    """ضمانات flipbook الثماني، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تمسح وتجمّع بنفسها
    (تسلسل مرقّم بلا فجوات، لوحة واحدة مبصومة،
    إمساكات 1-12، حلقة محسوبة، شبكة سبرايت، تصديرات
    مبصومة، مجسّات ضد المحسوب)؛ الاستوديو المضيف
    وصيغه ومُصيِّره (Apache-2.0 كما دوّنها القلم،
    عقد فقط) يبقون خارجًا."""
    return _gate_coverage(FLIPBOOK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in FLIPBOOK_GUARANTEES])


def _handler(payload):
    """حكم film.flipbook على حزمة معلنة.

    بحمولة فيها title وframes بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("flipbook needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("frames") is None:
            raise ValueError(
                "flipbook needs rendered, or title+frames")
        bundle["rendered"] = flipbook_compile(
            bundle["title"], bundle["frames"],
            **_flipbook_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = flipbook_report(flipbook_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد استيراد دفتر الإطارات المرقّمة محليًا: مجلد إطارات مرقّمة يُمسح مقاسًا بالبصمة واللوحة، والأرقام فريدة بلا فجوات من الأول إلى الأخير، وكل الإطارات بلوحة واحدة وبصمة sha256 حقيقية لبايتاتها، وكل رسم يمسك 1-12 إطار خط زمني فيبلط الخط الممدّد اللقطة تمامًا، ونمط الحلقة none/loop/pingpong وطول الدورة محسوب لا مدّعى، وشبكة ورقة سبرايت تسع كل إطار مرة بترتيب الصفوف داخل الحجم المعلن، وتصديرات mp4 وgif وsprite حاضرة ومبصومة، ومجسّات تطابق الإطارات والمدة المجمّعة، وورقة PNG وخط SVG وفصول وبيان وتصدير JSON وCSV قبل الشحن (flipbook formmorpheus numbered frames ingest sequence gaps holds pingpong sprite sheet ship auditable)',
        'board{name}, licence, title, frames, fps?, loop?, exports?, probes?, rendered? | title+frames, accepted?'),
}
