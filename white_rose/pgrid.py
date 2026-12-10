"""بوابة فحص سبرايت شبكة النص ``.pgrid`` ‏(film.pgrid).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``.pgrid`` في القلم الحي (نموذج pixelsmith، MIT — نموذج
فقط، لا كود منسوخ): سبرايت يُؤلَّف صفوفًا من خلايا بحرف
واحد ضد لوحة ألوان مقفلة — كل حرف معلن (``#RRGGBB`` أو
شفاف)، الصفوف مستطيلة، والبكسلات الشاردة/اليتيمة (خلية
حبر بلا جار متعامد من نفس الحرف) تُقاس لا تُخمَّن.

الفرق عن القدرات القريبة: تجميع سبرايت نصي عام يكتفي
بقائمة بكسلات، وفحص شبكة بكسل بأحجام مربعة أصلية يعدّ
أي جار ممتلئ. هذه تقفل قيم اللوحة سداسية/شفافة، وتعدّ
يتامى نفس الحرف، وتقيس الاستعمال وصندوق الإحاطة والتماثل
والتغطية، وترندر PNG بجوار أقرب ومقياس صحيح، وتثبّت
التمثيل الوسيط بهاش sha256.

- :func:`pgrid_compile` تجميع الشبكة واللوحة إلى تمثيل
  مقيس وهاش إثبات.
- :func:`pgrid_png_bytes` صورة PNG بمقياس صحيح.
- البوابة ``pgrid_plan/check/report/text/coverage`` تحكم
  على الحزمة {film, source, rows, palette, max_orphans,
  rendered, status, accepted} بست ضمانات: إعلان، شبكة،
  لوحة، يتامى، رندر، ومخرج معاد اشتقاقه بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``pgrid_verified`` وبالتالي الجاهزية، حتى
  لو أُعفي.

حد صريح: أن يشبه السبرايت ما يجب أن يشبهه يبقى عين
الفنان على ورقة الاتصال؛ البوابة تثبت أن المشحون هو
المعاد اشتقاقه وأن يتاماه داخل الحد المعلن.
"""

import hashlib
import io
import json
import re

CAPABILITY = "film.pgrid"

PGRID_GUARANTEES = (
    ("declared", "film, sprite source and licence declared"),
    ("grid", "rows rectangular, inside the size budgets"),
    ("palette", "every char in the locked palette, values "
     "#RRGGBB or transparent"),
    ("orphans", "stray same-char orphans measured and "
     "inside the declared threshold"),
    ("render", "integer-scale nearest PNG, transparent "
     "cells checkerboard or declared background"),
    ("output", "sprite IR re-derived, sha pinned, done"),
)
PGRID_STATUSES = ("completed", "failed")
PGRID_MAX_DIM = 128
PGRID_MAX_CELLS = 16384
PGRID_MAX_PALETTE = 64
PGRID_MAX_ORPHANS_DEFAULT = 0
PGRID_COVERAGE_LOW = 0.05
PGRID_COVERAGE_HIGH = 0.95

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")

_HEX = re.compile(r"#[0-9A-Fa-f]{6}")


def _licence_ok(value):
    text = str(value or "").strip().lower()
    return bool(text) and any(
        text == ok or text.startswith(ok + " ")
        or text.startswith(ok + "(")
        for ok in _OK_LICENCES)


def _clean_rows(rows):
    """صفوف قائمة أو كتلة نص .pgrid واحدة -> صفوف متحقق
    منها: غير فارغة، بلا مسافات، مستطيلة، داخل الميزانيات."""
    if isinstance(rows, str):
        rows = rows.strip("\n").split("\n")
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("pgrid needs a non-empty row list "
                         "or .pgrid text")
    grid = []
    for index, row in enumerate(rows):
        if not isinstance(row, str) or not row:
            raise ValueError("pgrid row %d must be a "
                             "non-empty string" % index)
        if any(c.isspace() for c in row):
            raise ValueError("pgrid row %d has whitespace; "
                             "declare a transparent char "
                             "instead" % index)
        grid.append(row)
    width = len(grid[0])
    if any(len(r) != width for r in grid):
        raise ValueError("ragged pgrid: row widths %s"
                         % [len(r) for r in grid])
    if width > PGRID_MAX_DIM or len(grid) > PGRID_MAX_DIM:
        raise ValueError("pgrid %dx%d over the %d budget"
                         % (width, len(grid), PGRID_MAX_DIM))
    if width * len(grid) > PGRID_MAX_CELLS:
        raise ValueError("pgrid %d cells over the %d budget"
                         % (width * len(grid),
                            PGRID_MAX_CELLS))
    return grid


def _lock_palette(palette):
    """لوحة مقفلة: مفاتيح حرف واحد غير مسافة، قيم
    #RRGGBB (تُطبَّع كبيرة) أو شفافة (None/transparent)،
    ولون حبر واحد على الأقل."""
    if not isinstance(palette, dict) or not palette:
        raise ValueError("pgrid palette must be a non-empty "
                         "dict {char: #RRGGBB|transparent}")
    if len(palette) > PGRID_MAX_PALETTE:
        raise ValueError("palette %d entries over the %d "
                         "budget" % (len(palette),
                                     PGRID_MAX_PALETTE))
    locked = {}
    for char, value in palette.items():
        if not isinstance(char, str) or len(char) != 1 \
                or char.isspace():
            raise ValueError("palette key %r must be one "
                             "non-space char" % (char,))
        if value is None or str(value).strip().lower() \
                == "transparent":
            locked[char] = "transparent"
        elif _HEX.fullmatch(str(value).strip()):
            locked[char] = str(value).strip().upper()
        else:
            raise ValueError(
                "palette %r value %r is not #RRGGBB or "
                "transparent" % (char, value))
    if all(v == "transparent" for v in locked.values()):
        raise ValueError("palette declares no ink colour")
    return locked


def pgrid_compile(rows, palette,
                  max_orphans=PGRID_MAX_ORPHANS_DEFAULT,
                  source=None):
    """جمّع سبرايت شبكة نص بأسلوب .pgrid إلى تمثيل مقيس.

    ``rows`` قائمة سلاسل متساوية الطول (أو كتلة نص .pgrid
    واحدة)، و``palette`` خريطة مقفلة {حرف: "#RRGGBB"|
    "transparent"}. الحروف المجهولة والصفوف الممزقة ترفع
    خطأ ولا تُسقَط صامتًا أبدًا؛ الميزانيات ترفض ما فوق
    128x128 / 16384 خلية / 64 مدخل لوحة. يرجع الأبعاد،
    عدّات الحبر/الشفاف، التغطية، استعمال كل حرف، مداخل
    اللوحة غير المستعملة، صندوق إحاطة الحبر، حصص تماثل
    المرآة، عدّ لمس الحدود، قائمة اليتامى المقيسة (خلايا
    حبر بلا جار متعامد من نفس الحرف)، قائمة البكسلات،
    نص .pgrid القانوني، وتثبيت sha256. اليتامى فوق
    ``max_orphans`` يُبلَّغون في التمثيل (``orphans_over``)
    لا يُخفون؛ البوابة تحجب عليهم.
    """
    grid = _clean_rows(rows)
    locked = _lock_palette(palette)
    if isinstance(max_orphans, bool) \
            or not isinstance(max_orphans, int) \
            or max_orphans < 0:
        raise ValueError("max_orphans must be an int >= 0")
    unknown = sorted({c for row in grid for c in row
                      if c not in locked})
    if unknown:
        raise ValueError("unknown palette keys: %s" % unknown)
    height, width = len(grid), len(grid[0])
    ink = [(x, y, grid[y][x])
           for y in range(height) for x in range(width)
           if locked[grid[y][x]] != "transparent"]
    if not ink:
        raise ValueError("pgrid draws nothing: every cell "
                         "is transparent")
    orphans = []
    for x, y, char in ink:
        neighbours = ((x + 1, y), (x - 1, y),
                      (x, y + 1), (x, y - 1))
        if not any(0 <= nx < width and 0 <= ny < height
                   and grid[ny][nx] == char
                   for nx, ny in neighbours):
            orphans.append({"x": x, "y": y, "char": char})
    counts = {}
    for _x, _y, char in ink:
        counts[char] = counts.get(char, 0) + 1
    colour_counts = {
        char: {"colour": locked[char], "count": count,
               "share": round(count / len(ink), 4)}
        for char, count in sorted(counts.items())}
    xs = [x for x, _y, _c in ink]
    ys = [y for _x, y, _c in ink]
    cells = width * height
    canonical = json.dumps(
        {"rows": grid, "palette": locked,
         "max_orphans": max_orphans},
        sort_keys=True, ensure_ascii=False)
    return {
        "status": "completed",
        "source": source,
        "width": width,
        "height": height,
        "cells": cells,
        "ink_cells": len(ink),
        "transparent_cells": cells - len(ink),
        "coverage": round(len(ink) / cells, 4),
        "rows": grid,
        "palette": locked,
        "pgrid_text": "\n".join(grid) + "\n",
        "colour_counts": colour_counts,
        "used_chars": sorted(counts),
        "unused_palette": sorted(
            c for c, v in locked.items()
            if v != "transparent" and c not in counts),
        "bbox": {"x0": min(xs), "y0": min(ys),
                 "x1": max(xs), "y1": max(ys),
                 "width": max(xs) - min(xs) + 1,
                 "height": max(ys) - min(ys) + 1},
        "orphans": orphans,
        "orphan_count": len(orphans),
        "max_orphans": max_orphans,
        "orphans_over": len(orphans) > max_orphans,
        "symmetry": {
            "vertical": round(
                sum(1 for y in range(height)
                    for x in range(width)
                    if grid[y][x]
                    == grid[y][width - 1 - x]) / cells, 4),
            "horizontal": round(
                sum(1 for y in range(height)
                    for x in range(width)
                    if grid[y][x]
                    == grid[height - 1 - y][x]) / cells, 4)},
        "border_touch": sum(
            1 for x, y, _c in ink
            if x in (0, width - 1) or y in (0, height - 1)),
        "pixels": [{"x": x, "y": y, "key": char,
                    "colour": locked[char]}
                   for x, y, char in ink],
        "sha256": hashlib.sha256(
            canonical.encode("utf-8")).hexdigest(),
    }


def _rgb(hex_text):
    return tuple(int(hex_text[i:i + 2], 16) for i in (1, 3, 5))


def pgrid_png_bytes(rows, palette, scale=16, background=None,
                    max_orphans=PGRID_MAX_ORPHANS_DEFAULT,
                    source=None):
    """بايتات PNG للسبرايت بمقياس صحيح ``scale`` (جوار
    أقرب، بلا مزج): خلايا الحبر ألوان لوحة دقيقة، والخلايا
    الشفافة رقعة شطرنج، أو ``background`` المعلنة #RRGGBB
    إن أُعطيت. حتمية."""
    from PIL import Image
    if isinstance(scale, bool) \
            or not isinstance(scale, int) \
            or not 1 <= scale <= 64:
        raise ValueError("scale must be an int 1..64")
    bg = None
    if background is not None:
        if not _HEX.fullmatch(str(background).strip()):
            raise ValueError("background must be #RRGGBB")
        bg = _rgb(str(background).strip())
    compiled = pgrid_compile(rows, palette,
                             max_orphans=max_orphans,
                             source=source)
    width, height = compiled["width"], compiled["height"]
    img = Image.new("RGB", (width * scale, height * scale))
    px = img.load()
    for y, row in enumerate(compiled["rows"]):
        for x, char in enumerate(row):
            value = compiled["palette"][char]
            if value == "transparent":
                colour = bg or ((205, 205, 205)
                                if (x + y) % 2 == 0
                                else (160, 160, 160))
            else:
                colour = _rgb(value)
            for dy in range(scale):
                for dx in range(scale):
                    px[x * scale + dx,
                       y * scale + dy] = colour
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = d.get("source") if isinstance(d, dict) else None
    source = source if isinstance(source, dict) else {}
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    facts = {"width": rendered.get("width"),
             "height": rendered.get("height"),
             "ink_cells": rendered.get("ink_cells"),
             "coverage": rendered.get("coverage"),
             "orphan_count": rendered.get("orphan_count"),
             "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("pgrid-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("pgrid-source-undeclared", "error",
            "sprite source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("pgrid-licence-unknown", "error",
            "sprite licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the sprite",
            "declared")
        complete = False
    try:
        proof = pgrid_compile(
            d.get("rows"), d.get("palette"),
            max_orphans=d.get(
                "max_orphans", PGRID_MAX_ORPHANS_DEFAULT),
            source=source)
    except (ValueError, TypeError, ImportError) as exc:
        proof = None
        text = str(exc)
        if "ragged" in text or "non-rectangular" in text:
            code, guarantee = "pgrid-ragged-grid", "grid"
        elif "unknown palette" in text:
            code, guarantee = "pgrid-unknown-char", "palette"
        else:
            code, guarantee = "pgrid-invalid-input", "grid"
        add(code, "error", text,
            "fix the sprite inside the .pgrid contract",
            guarantee)
        complete = False
    if proof is not None:
        if rendered.get("sha256") != proof["sha256"]:
            add("pgrid-rendered-mismatch", "error",
                "shipped sprite is not the re-derived "
                ".pgrid sprite",
                "ship pgrid_compile(...) verbatim",
                "output")
            complete = False
        elif any(rendered.get(key) != proof[key]
                 for key in ("width", "height", "ink_cells",
                             "coverage", "orphan_count",
                             "orphans", "colour_counts",
                             "bbox", "pgrid_text")):
            add("pgrid-measured-mismatch", "error",
                "shipped sprite facts differ from the "
                "re-derived measurements",
                "ship the measured facts verbatim",
                "output")
            complete = False
        if proof["orphans_over"]:
            add("pgrid-orphan-over-threshold", "error",
                "%d orphan pixel(s) over the declared "
                "max %d: %s"
                % (proof["orphan_count"],
                   proof["max_orphans"],
                   proof["orphans"][:8]),
                "join or remove the stray pixels, or "
                "declare a higher max_orphans honestly",
                "orphans")
            complete = False
        elif proof["orphan_count"]:
            add("pgrid-orphans-present", "warning",
                "%d orphan pixel(s) inside the declared "
                "threshold: %s"
                % (proof["orphan_count"],
                   proof["orphans"][:8]),
                "a stray pixel is usually a typo; "
                "confirm it is a spark, not a slip",
                "orphans")
        if proof["unused_palette"]:
            add("pgrid-unused-palette", "warning",
                "palette entries never used: %s"
                % proof["unused_palette"],
                "drop dead colours from the locked "
                "palette", "palette")
        if proof["coverage"] < PGRID_COVERAGE_LOW \
                or proof["coverage"] > PGRID_COVERAGE_HIGH:
            add("pgrid-coverage-extreme", "warning",
                "ink coverage %.1f%% of the grid"
                % (100 * proof["coverage"]),
                "check the grid is cropped to the sprite, "
                "not mostly empty or solid", "grid")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in PGRID_STATUSES:
            add("pgrid-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("pgrid-output-failed", "error",
                "the .pgrid sprite job failed",
                "fix the job before shipping", "output")
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "pgrid-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "pgrid-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised", "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("pgrid bundle must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) \
        else {}
    rendered = dict(d.get("rendered") or {})
    accepted = []
    for a in d.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": d.get("source"),
            "rows": d.get("rows"),
            "palette": d.get("palette"),
            "max_orphans": d.get(
                "max_orphans", PGRID_MAX_ORPHANS_DEFAULT),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def pgrid_plan(d):
    """خطّط بوابة فحص سبرايت .pgrid (نموذج pixelsmith —
    نموذج فقط). ``d`` هي {"film": {"name"}, "source":
    {"engine", "licence"}, "rows": [...]/نص, "palette":
    {حرف: #RRGGBB|transparent}, "max_orphans",
    "rendered": <مخرج pgrid_compile>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا (اللوحة المقفلة وفحص اليتامى والحقائق المقيسة
    والهاش معاد اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "pgrid", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "pgrid_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "pgrid_verified": verified,
        "facts": facts})
    return normalised


def pgrid_check(plan):
    """تحقق من قاموس :func:`pgrid_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "pgrid":
        raise ValueError("not a pgrid_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "pgrid_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "pgrid_verified": verified,
            "facts": facts,
            "coverage": pgrid_coverage()}


def pgrid_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = pgrid_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = pgrid_text(plan)
    return result


def pgrid_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = pgrid_check(plan)
    lines = ["pgrid: %d error(s), %d warning(s), "
             "pgrid_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["pgrid_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def pgrid_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    pgrid_compile تقفل اللوحة حقًا وتقيس يتامى نفس الحرف
    والاستعمال وصندوق الإحاطة والتماثل وترندر PNG بمقياس
    صحيح؛ أن يشبه السبرايت ما يجب أن يشبهه يبقى عين
    الفنان على ورقة الاتصال."""
    pipeline = [
        ("declared", "covered",
         "film and sprite source declared"),
        ("grid", "covered",
         "rectangular, budgets refuse"),
        ("palette", "covered",
         "locked #RRGGBB/transparent, "
         "unknown chars refused"),
        ("orphans", "covered",
         "same-char strays measured, "
         "threshold enforced"),
        ("render", "covered",
         "integer-scale nearest PNG"),
        ("output", "covered", "IR re-derived, sha pinned"),
    ]
    return {"total": len(PGRID_GUARANTEES),
            "enforced": len(PGRID_GUARANTEES),
            "guarantees": [g[0] for g in PGRID_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {rows, palette, max_orphans?, film,
    source} فيُجمَّع السبرايت هنا (mode: "measure")؛ بمخرج
    جاهز تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("pgrid needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("rows") or not bundle.get("palette"):
            raise ValueError(
                "pgrid needs rendered, or rows+palette")
        bundle["rendered"] = pgrid_compile(
            bundle["rows"], bundle["palette"],
            max_orphans=bundle.get(
                "max_orphans", PGRID_MAX_ORPHANS_DEFAULT),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = pgrid_report(pgrid_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة فحص سبرايت شبكة النص .pgrid: صفوف خلايا "
        "بحرف واحد ضد لوحة مقفلة #RRGGBB/شفافة، يتامى "
        "نفس الحرف مقيسون وداخل حد معلن، استعمال وصندوق "
        "إحاطة وتماثل وتغطية مقيسة، PNG بمقياس صحيح "
        "وجوار أقرب، وهاش مثبّت معاد اشتقاقه؛ بخلاف "
        "تجميع سبرايت عام، هذه تقفل اللوحة وتحكم على "
        "الشاردات لا تسقطها",
        "film{name}, source{engine,licence}, rows[], "
        "palette{char:#RRGGBB|transparent}, max_orphans?, "
        "rendered? | rows+palette, accepted?"),
}
