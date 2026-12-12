"""
بوابة ملاحظات تصريحية تُرسم حبرًا بخط اليد
(film.noteforge).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``noteforge`` في القلم الحي (blob f304b527
مطابق لريموته عند c15314a): أفكار سير عمل مدروسة
2026-12-12 من shyler-web/scriptforge-handwriting
(MIT كما دوّنها القلم، عقد فقط؛ مجمّع ملاحظات
رسمية تصريحي يعمل دون اتصال: مستند نصي مدمج
يمزج النثر ورياضيات على طراز LaTeX ومخططات
ومشاهد رسم ثنائية الأبعاد فيُجمَّع إلى حبر مرسوم
يدويًا حتمي، ويُوزَّع على صفحات دفتر حقيقية
بتدفق متعدد الأعمدة وأشكال عائمة وتجنّب تصادم،
ويُصدَّر PDF متعدد الصفحات أو PNG — بلا سحابة
وبلا مفتاح API؛ ومحرك ألوغرافي يشوّه كل حرف
بضوضاء وميل وضغط فريدة من بذرة، فالمستند نفسه
يتكاثر تمامًا أو يُعاد أخذ عينته عند الطلب).
لا كود ولا نص ولا بيانات منسوخة عدا بيانات
الإثبات الاصطناعية نفسها التي هي العقد. استوديو
المضيف وخادم MCP وخطوطه تبقى خارجًا: المصيّر
والخط هنا محليان فقط. البوابة تحلّل مصدر
الملاحظة المعلن فعلًا، وتعيد حساب تشوّهات كل
حرف ألوغرافيًا (الحروف المكررة تختلف، والبذرة
نفسها تتكاثر، وبذرة معاد أخذ عينتها تغيّر
الحبر)، وتخطيط الأعمدة المرقّم صفحاتٍ بلا
تداخل نص/شكل، وبصمات ثلاثي التصدير
مصدر/PNG/PDF من البايتات الحقيقية، وتصيّر
الصفحة محليًا. المضيف وخدماته تبقى خارجًا،
ولا يُدّعى أن المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``visual.ink_sim`` تحاكي حبر فرشاة على
ورق؛ و``film.handtime`` تحكم عدم الكتابة فوق
توقيت يدوي؛ noteforge تجمّع مستند ملاحظات
تصريحيًا واحدًا إلى حبر يدوي موزّع على صفحات
دفتر وثلاثي مصدر/PNG/PDF.

فرق شكلي عن نمط اللوحة: إثبات القلم فيه PDF
وملف ``.note`` بدل board.svg، فلا دالة SVG
هنا؛ يقابلها :func:`noteforge_pdf_bytes` و
:func:`noteforge_source_text`، وباقي المخرجات
(compile/manifest/csv/png) تطابق ملفات إثبات
القلم المنشورة بايتًا.

- :func:`noteforge_parse` تحليل مصدر الملاحظة.
- :func:`noteforge_warp` تشوّه حرف ألوغرافيًا.
- :func:`noteforge_ink` حبر كل حرف بالترتيب.
- :func:`noteforge_layout` تخطيط الأعمدة والصفحات.
- :func:`noteforge_compile` تجميع العقد وحكمه.
- :func:`noteforge_png_bytes` صفحة الدفتر الأولى.
- :func:`noteforge_pdf_bytes` PDF متعدد الصفحات.
- :func:`noteforge_source_text` نص المصدر المصدَّر.
- :func:`noteforge_outputs` ثلاثي المخرجات وبصماته.
- :func:`noteforge_manifest_text` بيان العقد.
- :func:`noteforge_export_json_text` تصدير JSON.
- :func:`noteforge_export_csv_text` تصدير CSV.
- :func:`noteforge_demo_bundle` حزمة العرض الواقعية.
البوابة ``noteforge_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
source, pages, ink_hash, outputs, renderer, font,
account, telemetry, api_key, compile_hash, rendered,
status, accepted} بثماني ضمانات. الإعفاءات بكود
دقيق + سبب. الفحص مربوط بمصنع ``gate_check_fn``
المشترك، ومساعدا العدد والبصمة مربوطان بالمشترك.
تحذير واحد خاص بالوردة: غياب شكل عائم معلن
يجعل مسار تجنّب التصادم غير مُختبَر فتحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف shyler-web/scriptforge-handwriting
(MIT كما دوّنها القلم، عقد فقط) واستوديوه وخادم
MCP وخطوطه تبقى خارجًا؛ البوابة تحسب وتصيّر
وتحكم هنا محليًا بمصيّر وخط محليين فقط.
"""
import csv
import functools
import hashlib
import io
import json
import re
import textwrap

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.noteforge"

NOTEFORGE_GUARANTEES = (
    ("source", "note source parses: frontmatter title + seed, "
     "headings, prose, math and sketch blocks in one document"),
    ("allograph", "every character warps uniquely (noise, "
     "slant, pressure) from the seed: repeated letters differ, "
     "the same seed reproduces exactly, resampling changes ink"),
    ("layout", "prose wraps into the declared columns and "
     "paginates across notebook pages; line boxes recompute "
     "with zero overlap and stay inside the margins"),
    ("collision", "a floating figure reserves its box and the "
     "text flows around it; no text line box intersects it"),
    ("blocks", "math and sketch blocks compile in place: math "
     "is balanced, sketch arrows join named boxes in order"),
    ("trio", "every run writes source + png + pdf; the "
     "declared hashes recompute from the real bytes"),
    ("local", "offline local renderer and local font only; "
     "no cloud, no account, no API key, no remote asset"),
    ("ship", "compile shipped verbatim and hashed"))
NOTEFORGE_STATUSES = ("completed", "failed")
NOTEFORGE_LOCAL = ("local", "mock", "living-pen",
                   "noteforge-local", "headless-local")
NOTEFORGE_PAGE_W = 794          # A4 at 96 dpi
NOTEFORGE_PAGE_H = 1123
NOTEFORGE_MARGIN = 56
NOTEFORGE_LINE_H = 30
NOTEFORGE_CHAR_W = 9
NOTEFORGE_PAPERS = ("ruled", "grid", "plain", "dotted")
_FIG_RE = re.compile(
    r"^\[figure:\s*([\w-]+)\s*\|\s*float\s+(left|right)\s*"
    r"\|\s*w=(\d+)\s+h=(\d+)\]$")
_SKETCH_RE = re.compile(r"^\[sketch:\s*([\w-]+)\s*\|\s*(.+)\]$")

_noteforge_num = _gate_num_finite_named
_noteforge_hash = _gate_hash


def noteforge_parse(source):
    """تحليل مصدر الملاحظة التصريحي الذي تشحنه البوابة:
    واجهة (title/seed/columns/paper) ثم كتل heading/
    prose/math/sketch/figure بترتيب المستند."""
    meta = {"title": "", "seed": None, "columns": 1,
            "paper": "ruled"}
    blocks = []
    lines = (source or "").splitlines()
    pos = 0
    if lines and lines[0].strip() == "---":
        pos = 1
        while pos < len(lines) and lines[pos].strip() != "---":
            head, sep, tail = lines[pos].partition(":")
            if sep:
                key, val = head.strip(), tail.strip()
                if key in ("seed", "columns"):
                    try:
                        meta[key] = int(val)
                    except ValueError:
                        meta[key] = None
                elif key in meta:
                    meta[key] = val
            pos += 1
        pos += 1                    # closing ---
    for raw in lines[pos:]:
        line = raw.strip()
        if not line:
            continue
        fig = _FIG_RE.match(line)
        if fig:
            blocks.append({"kind": "figure", "name": fig.group(1),
                           "float": fig.group(2),
                           "w": int(fig.group(3)),
                           "h": int(fig.group(4))})
            continue
        sketch = _SKETCH_RE.match(line)
        if sketch:
            chain = [part.strip() for part in
                     sketch.group(2).split("->") if part.strip()]
            blocks.append({"kind": "sketch",
                           "name": sketch.group(1),
                           "chain": chain})
            continue
        if line.startswith("#"):
            blocks.append({"kind": "heading",
                           "text": line.lstrip("#").strip()})
        elif line.startswith("$$") and line.endswith("$$") \
                and len(line) > 4:
            blocks.append({"kind": "math",
                           "text": line[2:-2].strip()})
        else:
            blocks.append({"kind": "prose", "text": line})
    return {"meta": meta, "blocks": blocks}


def noteforge_warp(seed, index, char):
    """التشوّه الألوغرافي لحرف واحد، من البذرة فقط.

    الثلاثي نفسه (seed, index, char) يعطي التشوّه
    نفسه (قابل للتكاثر)؛ والحرف نفسه عند موضع آخر
    يتشوّه مختلفًا (لا غليف مكرر)؛ وبذرة معاد أخذ
    عينتها تغيّر كل تشوّه."""
    digest = hashlib.sha256(
        ("%s|%d|%s" % (seed, index, char)).encode()).digest()
    unit = [byte / 255.0 for byte in digest[:4]]
    return {"slant": round(-0.12 + 0.24 * unit[0], 4),
            "dx": round(-1.6 + 3.2 * unit[1], 3),
            "dy": round(-2.0 + 4.0 * unit[2], 3),
            "pressure": round(0.7 + 0.6 * unit[3], 3)}


def noteforge_ink(parsed):
    """تشوّه كل حرف محبّر، بترتيب المستند."""
    seed = parsed["meta"].get("seed")
    ink = []
    for block in parsed["blocks"]:
        text = block.get("text") or " ".join(
            block.get("chain") or [])
        for char in text:
            if char.isspace():
                continue
            warp = noteforge_warp(seed, len(ink), char)
            warp["char"] = char
            warp["index"] = len(ink)
            ink.append(warp)
    return ink


def noteforge_layout(parsed):
    """تخطيط أعمدة مرقّم الصفحات؛ يعيد صناديق
    الأسطر/الأشكال الموضوعة.

    النثر يلتف إلى عرض العمود، مضيّقًا بجانب شكل
    عائم فيتدفق النص حوله. كل صندوق يبقى داخل
    الهوامش؛ والصفحات تمتلئ عمودًا عمودًا."""
    meta = parsed["meta"]
    columns = max(1, min(2, int(meta.get("columns") or 1)))
    usable_w = NOTEFORGE_PAGE_W - 2 * NOTEFORGE_MARGIN
    gutter = 36 if columns == 2 else 0
    col_w = (usable_w - gutter) // columns
    top = NOTEFORGE_MARGIN + 10
    bottom = NOTEFORGE_PAGE_H - NOTEFORGE_MARGIN
    placed, figures = [], []
    state = {"page": 1, "col": 0, "y": top, "figure": None}

    def col_x(col):
        return NOTEFORGE_MARGIN + col * (col_w + gutter)

    def advance(height):
        state["y"] += height
        if state["y"] > bottom:
            state["col"] += 1
            state["y"] = top
            if state["col"] >= columns:
                state["col"] = 0
                state["page"] += 1
                state["figure"] = None

    for block in parsed["blocks"]:
        if block["kind"] == "figure":
            fx = col_x(state["col"]) + (
                col_w - block["w"]
                if block["float"] == "right" else 0)
            state["figure"] = {"name": block["name"],
                               "page": state["page"],
                               "x": fx, "y": state["y"],
                               "w": block["w"], "h": block["h"]}
            figures.append(state["figure"])
            continue
        if block["kind"] == "sketch":
            height = 3 * NOTEFORGE_LINE_H
            if state["y"] + height > bottom:
                advance(bottom - state["y"] + 1)
            placed.append({"kind": "sketch",
                           "name": block["name"],
                           "text": " -> ".join(block["chain"]),
                           "page": state["page"],
                           "x": col_x(state["col"]),
                           "y": state["y"], "w": col_w,
                           "h": height})
            advance(height + 6)
            continue
        text = block["text"]
        size = 2 if block["kind"] == "heading" else 1
        while text:
            if state["y"] + NOTEFORGE_LINE_H > bottom:
                advance(bottom - state["y"] + 1)
                continue
            width = col_w
            x = col_x(state["col"])
            figure = state["figure"]
            if figure and figure["page"] == state["page"] and \
                    state["y"] < figure["y"] + figure["h"] and \
                    state["y"] + NOTEFORGE_LINE_H > figure["y"]:
                # flow around the float: keep the free side
                if figure["x"] > x:
                    width = figure["x"] - x - 12
                else:
                    x = figure["x"] + figure["w"] + 12
                    width = col_x(state["col"]) + col_w - x
            chars = max(8, width // (NOTEFORGE_CHAR_W * size))
            chunk = textwrap.wrap(text, chars) or [text]
            line = chunk[0]
            placed.append({"kind": block["kind"], "text": line,
                           "page": state["page"], "x": x,
                           "y": state["y"],
                           "w": min(width, NOTEFORGE_CHAR_W
                                    * size * len(line)),
                           "h": NOTEFORGE_LINE_H})
            text = text[len(line):].strip()
            advance(NOTEFORGE_LINE_H + (10 if size == 2 else 0))
    return {"pages": state["page"], "columns": columns,
            "col_w": col_w, "lines": placed, "figures": figures}


def _noteforge_overlap(a, b):
    ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"],
                                                     b["x"])
    oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"],
                                                     b["y"])
    return ox > 0 and oy > 0


@functools.lru_cache(maxsize=8)
def _noteforge_png_for_source(source):
    from PIL import Image, ImageDraw, ImageFont
    parsed = noteforge_parse(source)
    layout = noteforge_layout(parsed)
    seed = parsed["meta"].get("seed")
    img = Image.new("RGB", (NOTEFORGE_PAGE_W, NOTEFORGE_PAGE_H),
                    (253, 251, 243))
    draw = ImageDraw.Draw(img)
    if parsed["meta"].get("paper") in ("ruled", "grid"):
        for yy in range(NOTEFORGE_MARGIN + 40,
                        NOTEFORGE_PAGE_H - NOTEFORGE_MARGIN,
                        NOTEFORGE_LINE_H):
            draw.line([NOTEFORGE_MARGIN - 18, yy,
                       NOTEFORGE_PAGE_W - NOTEFORGE_MARGIN + 18,
                       yy], fill=(188, 205, 228), width=1)
    draw.line([NOTEFORGE_MARGIN - 18, 30,
               NOTEFORGE_MARGIN - 18, NOTEFORGE_PAGE_H - 30],
              fill=(232, 160, 160), width=2)

    def font(size):
        for cand in ("/usr/share/fonts/truetype/dejavu/"
                     "DejaVuSans.ttf",
                     "/usr/share/fonts/truetype/liberation/"
                     "LiberationSans-Regular.ttf"):
            try:
                return ImageFont.truetype(cand, size)
            except OSError:
                continue
        return ImageFont.load_default()

    ink_index = 0
    for line in layout["lines"]:
        if line["page"] != 1:
            continue
        if line["kind"] == "sketch":
            names = line["text"].split(" -> ")
            bw = min(150, (line["w"] - 20 * (len(names) - 1))
                     // max(1, len(names)))
            for i, name in enumerate(names):
                warp = noteforge_warp(seed, ink_index, name[:1])
                bx = line["x"] + i * (bw + 20)
                by = line["y"] + 12 + int(warp["dy"])
                draw.rounded_rectangle(
                    [bx, by, bx + bw, by + 52], radius=9,
                    outline=(38, 48, 92), width=2)
                draw.text((bx + 8, by + 17), name[:16],
                          fill=(38, 48, 92), font=font(15))
                if i + 1 < len(names):
                    draw.line([bx + bw, by + 26, bx + bw + 20,
                               by + 26], fill=(38, 48, 92),
                              width=2)
                ink_index += len(name)
            continue
        size = 30 if line["kind"] == "heading" else 17
        if line["kind"] == "math":
            draw.rounded_rectangle(
                [line["x"], line["y"] - 2,
                 line["x"] + line["w"] + 16,
                 line["y"] + NOTEFORGE_LINE_H + 4], radius=8,
                outline=(150, 90, 30), width=2)
        cx = line["x"]
        for char in line["text"]:
            if char.isspace():
                cx += NOTEFORGE_CHAR_W * (size // 15)
                continue
            warp = noteforge_warp(seed, ink_index, char)
            ink_index += 1
            shade = int(70 - 35 * (warp["pressure"] - 0.7) / 0.6)
            draw.text((cx + warp["dx"] + warp["slant"] * 10,
                       line["y"] + 4 + warp["dy"]), char,
                      fill=(shade, shade + 8, shade + 55),
                      font=font(size))
            if warp["pressure"] > 1.05:     # heavier stroke
                draw.text((cx + warp["dx"] + 0.7,
                           line["y"] + 4 + warp["dy"]), char,
                          fill=(shade, shade + 8, shade + 55),
                          font=font(size))
            cx += NOTEFORGE_CHAR_W * (2 if size > 20 else 1)
    for fig in layout["figures"]:
        if fig["page"] != 1:
            continue
        draw.rounded_rectangle(
            [fig["x"], fig["y"], fig["x"] + fig["w"],
             fig["y"] + fig["h"]], radius=10,
            outline=(90, 60, 130), width=2)
        for k in range(-fig["h"], fig["w"], 18):   # hatching
            draw.line([fig["x"] + max(0, k), fig["y"] +
                       max(0, -k),
                       fig["x"] + min(fig["w"], k + fig["h"]),
                       fig["y"] + min(fig["h"],
                                      fig["h"] + k)],
                      fill=(200, 185, 225), width=1)
        draw.text((fig["x"] + 10, fig["y"] + 10), fig["name"],
                  fill=(90, 60, 130), font=font(15))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def noteforge_png_bytes(bundle):
    """تصيير الصفحة الأولى ورق دفتر مسطّرًا بحبر مشوّه."""
    return _noteforge_png_for_source(bundle.get("source") or "")


@functools.lru_cache(maxsize=8)
def _noteforge_pdf_for_source(source):
    parsed = noteforge_parse(source)
    layout = noteforge_layout(parsed)
    pages = {}
    for line in layout["lines"]:
        pages.setdefault(line["page"], []).append(line)
    objects = []

    def esc(text):
        return text.replace("\\", "\\\\").replace(
            "(", "\\(").replace(")", "\\)")

    page_ids = []
    for page_no in sorted(pages) or [1]:
        stream = ["BT /F1 13 Tf"]
        for line in pages.get(page_no, []):
            y = NOTEFORGE_PAGE_H - line["y"] - 20
            stream.append("1 0 0 1 %d %d Tm (%s) Tj"
                          % (line["x"], y,
                             esc(line["text"][:90])))
        stream.append("ET")
        data = "\n".join(stream).encode("latin-1", "replace")
        objects.append(b"<< /Length %d >>\nstream\n" % len(data)
                       + data + b"\nendstream")
        page_ids.append(len(objects) + 2)
        objects.append(
            ("<< /Type /Page /Parent 2 0 R /MediaBox "
             "[0 0 %d %d] /Contents %d 0 R /Resources "
             "<< /Font << /F1 << /Type /Font /Subtype "
             "/Type1 /BaseFont /Helvetica >> >> >> >>"
             % (NOTEFORGE_PAGE_W, NOTEFORGE_PAGE_H,
                len(objects) + 1)).encode())
    kids = " ".join("%d 0 R" % pid for pid in page_ids)
    head = [b"<< /Type /Catalog /Pages 2 0 R >>",
            ("<< /Type /Pages /Kids [%s] /Count %d >>"
             % (kids, len(page_ids))).encode()]
    all_objects = head + objects
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(all_objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (
        len(all_objects) + 1)
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += (b"trailer\n<< /Size %d /Root 1 0 R >>\n"
            b"startxref\n%d\n%%%%EOF\n"
            % (len(all_objects) + 1, xref))
    return bytes(out)


def noteforge_pdf_bytes(bundle):
    """PDF متعدد الصفحات حتمي (مكتوب يدويًا، بلا تواريخ)."""
    return _noteforge_pdf_for_source(bundle.get("source") or "")


def noteforge_source_text(bundle):
    """نص المصدر القابل للتحرير الذي يكتبه كل تشغيل
    (ملف ``.note`` في ثلاثي التصدير)."""
    return bundle.get("source") or ""


def noteforge_outputs(bundle):
    """الثلاثي الذي يكتبه كل تشغيل، ببصمات معادة الحساب."""
    stem = bundle.get("stem") or "notes"
    return {
        "source": {"file": stem + ".note",
                   "hash": _noteforge_hash(
                       bundle.get("source") or "")},
        "png": {"file": stem + ".png",
                "hash": _noteforge_hash(
                    noteforge_png_bytes(bundle).hex())},
        "pdf": {"file": stem + ".pdf",
                "hash": _noteforge_hash(
                    noteforge_pdf_bytes(bundle).hex())}}


def noteforge_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    parsed = noteforge_parse(bundle.get("source") or "")
    layout = noteforge_layout(parsed)
    body = {"title": title,
            "seed": parsed["meta"].get("seed"),
            "blocks": len(parsed["blocks"]),
            "pages": layout["pages"],
            "columns": layout["columns"],
            "ink_chars": len(noteforge_ink(parsed)),
            "outputs": {k: v["file"] for k, v in
                        noteforge_outputs(bundle).items()}}
    body["compile_hash"] = _noteforge_hash(body)
    return body


def _noteforge_compile_bundle(b):
    return noteforge_compile(b.get("title"), b)


def noteforge_manifest_text(bundle):
    compiled = _noteforge_compile_bundle(bundle)
    outputs = noteforge_outputs(bundle)
    lines = ["noteforge %s" % compiled["title"],
             "seed %s blocks %d pages %d columns %d ink %d"
             % (compiled["seed"], compiled["blocks"],
                compiled["pages"], compiled["columns"],
                compiled["ink_chars"])]
    for kind in ("source", "png", "pdf"):
        lines.append("%s %s %s" % (kind,
                                   outputs[kind]["file"],
                                   outputs[kind]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def noteforge_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def noteforge_export_csv_text(bundle):
    parsed = noteforge_parse(bundle.get("source") or "")
    layout = noteforge_layout(parsed)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["kind", "page", "x", "y", "w", "h",
                     "text"])
    for line in layout["lines"]:
        writer.writerow([line["kind"], line["page"],
                         line["x"], line["y"], line["w"],
                         line["h"], line["text"]])
    return buf.getvalue()


def _noteforge_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("noteforge-invalid-input", "error",
            "noteforge bundle must be a dict",
            "declare a noteforge bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("noteforge-board-undeclared", "error",
            "noteforge name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("noteforge-licence", "error",
            "licence %r is not contract-only "
            "(shyler-web/scriptforge-handwriting, MIT as "
            "Pen documented 2026-12-12; declarative "
            "sketchnote compiled to hand-drawn ink; "
            "house pattern contract-only, host studio/"
            "MCP server/fonts outside, no code or text "
            "copied)" % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    source = d.get("source") or ""
    parsed = noteforge_parse(source)
    meta, blocks = parsed["meta"], parsed["blocks"]
    if not str(meta.get("title") or "").strip():
        add("noteforge-source", "error",
            "frontmatter declares no title",
            "declare a frontmatter title", "source")
    if not isinstance(meta.get("seed"), int) \
            or isinstance(meta.get("seed"), bool):
        add("noteforge-source", "error",
            "frontmatter seed %r is not an integer; "
            "ink must reproduce from a declared seed"
            % meta.get("seed"),
            "declare an integer seed", "source")
    if meta.get("columns") not in (1, 2):
        add("noteforge-source", "error",
            "columns %r not 1 or 2" % meta.get("columns"),
            "declare one or two columns", "source")
    if meta.get("paper") not in NOTEFORGE_PAPERS:
        add("noteforge-source", "error",
            "paper %r not a notebook paper" % meta.get("paper"),
            "use ruled, grid, plain or dotted", "source")
    kinds = [blk["kind"] for blk in blocks]
    for need in ("heading", "prose", "math", "sketch"):
        if need not in kinds:
            add("noteforge-source", "error",
                "document has no %s block; prose, math "
                "and diagrams share one page" % need,
                "mix heading, prose, math and sketch",
                "source")
    if "figure" not in kinds:
        add("noteforge-no-figure", "warning",
            "no floating figure declared; the collision "
            "path is untested",
            "declare a floating figure or accept the "
            "figure-free bundle", "collision")
    if "http://" in source or "https://" in source:
        add("noteforge-local", "error",
            "remote reference in note source",
            "keep the note source local", "local")
    ink = noteforge_ink(parsed)
    seen = {}
    for warp in ink:
        key = (warp["slant"], warp["dx"], warp["dy"],
               warp["pressure"])
        if key in seen:
            add("noteforge-allograph", "error",
                "characters %d and %d share one warp; a "
                "handwriting font repeats glyphs, ink "
                "does not" % (seen[key], warp["index"]),
                "warp every character uniquely",
                "allograph")
            break
        seen[key] = warp["index"]
    if d.get("ink_hash") is not None and \
            d["ink_hash"] != _noteforge_hash(ink):
        add("noteforge-allograph", "error",
            "declared ink hash does not recompute from "
            "seed %r" % meta.get("seed"),
            "ship the recomputed ink hash", "allograph")
    if isinstance(meta.get("seed"), int) and ink:
        resampled = [noteforge_warp(meta["seed"] + 1,
                                    w["index"], w["char"])
                     for w in ink]
        if _noteforge_hash(resampled) == _noteforge_hash(
                [{k: w[k] for k in ("slant", "dx", "dy",
                                    "pressure")}
                 for w in ink]):
            add("noteforge-allograph", "error",
                "resampling the seed changes nothing; "
                "the ink is not seeded",
                "seed the ink", "allograph")
    layout = noteforge_layout(parsed)
    if d.get("pages") is not None:
        try:
            declared_pages = _noteforge_num(d["pages"], "pages")
        except ValueError as exc:
            add("noteforge-layout", "error", str(exc),
                "declare the paginated page count", "layout")
        else:
            if int(declared_pages) != layout["pages"]:
                add("noteforge-layout", "error",
                    "declared %s page(s), layout paginates "
                    "to %d" % (d["pages"], layout["pages"]),
                    "declare the recomputed page count",
                    "layout")
    lines = layout["lines"]
    for line in lines:
        if line["x"] < NOTEFORGE_MARGIN - 1 or \
                line["x"] + line["w"] > \
                NOTEFORGE_PAGE_W - NOTEFORGE_MARGIN + 1 or \
                line["y"] + line["h"] > \
                NOTEFORGE_PAGE_H - NOTEFORGE_MARGIN + 1:
            add("noteforge-layout", "error",
                "line %r escapes the page margins"
                % line["text"][:24],
                "keep line boxes inside the margins",
                "layout")
            break
    overlap_found = False
    for i, a in enumerate(lines):
        for c in lines[i + 1:]:
            if a["page"] == c["page"] and \
                    _noteforge_overlap(a, c):
                add("noteforge-layout", "error",
                    "lines %r and %r overlap on page %d"
                    % (a["text"][:18], c["text"][:18],
                       a["page"]),
                    "tile the line boxes without overlap",
                    "layout")
                overlap_found = True
                break
        if overlap_found:
            break
    for fig in layout["figures"]:
        hit = next((line for line in lines
                    if line["page"] == fig["page"]
                    and _noteforge_overlap(line, fig)), None)
        if hit is not None:
            add("noteforge-collision", "error",
                "text %r runs under floating figure %s; "
                "flow around it"
                % (hit["text"][:18], fig["name"]),
                "flow the text around the figure",
                "collision")
    for blk in blocks:
        if blk["kind"] == "math":
            text = blk["text"]
            if text.count("{") != text.count("}") or not text:
                add("noteforge-blocks", "error",
                    "math %r is unbalanced" % text,
                    "balance the math block", "blocks")
        if blk["kind"] == "sketch":
            if len(blk["chain"]) < 3 or \
                    len(set(blk["chain"])) != len(blk["chain"]):
                add("noteforge-blocks", "error",
                    "sketch %s chain %r needs >= 3 "
                    "distinct boxes" % (blk["name"],
                                        blk["chain"]),
                    "name at least three distinct boxes",
                    "blocks")
    outputs = noteforge_outputs(d)
    declared = d.get("outputs") or {}
    for kind in ("source", "png", "pdf"):
        got = declared.get(kind) or {}
        if got.get("file") != outputs[kind]["file"]:
            add("noteforge-trio", "error",
                "%s output %r, trio writes %r"
                % (kind, got.get("file"),
                   outputs[kind]["file"]),
                "write source + png + pdf", "trio")
        elif got.get("hash") != outputs[kind]["hash"]:
            add("noteforge-trio", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed trio hashes", "trio")
    if d.get("renderer") not in NOTEFORGE_LOCAL:
        add("noteforge-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    if not str(d.get("font") or "").strip() or \
            "://" in str(d.get("font")):
        add("noteforge-local", "error",
            "font %r is not a local font" % d.get("font"),
            "use a local font", "local")
    for key in ("account", "telemetry", "api_key"):
        if d.get(key):
            add("noteforge-local", "error",
                "%s %r declared; offline means offline"
                % (key, d.get(key)),
                "drop account, telemetry and api key",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _noteforge_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("noteforge-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"blocks": len(blocks),
                 "pages": compiled["pages"],
                 "ink_chars": compiled["ink_chars"],
                 "compile_hash": compiled["compile_hash"],
                 "noteforge_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("noteforge-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["noteforge_ready"] = False
        if complete:
            if rendered != compiled:
                add("noteforge-rendered-mismatch", "error",
                    "rendered noteforge compile differs "
                    "from noteforge_compile output",
                    "ship noteforge_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in NOTEFORGE_STATUSES:
        add("noteforge-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("noteforge-output-failed", "error",
            "noteforge marked failed",
            "recompile the notes; do not ship", "ship")
    return findings, complete, verified, facts


def _noteforge_evaluate(d):
    raw, complete, verified, facts = \
        _noteforge_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "noteforge-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "noteforge-accept-unknown-code",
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


def _noteforge_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("noteforge bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "source",
            "pages", "ink_hash", "outputs", "renderer",
            "font", "account", "telemetry", "api_key",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def noteforge_plan(d):
    """تخطّط بوابة noteforge: board/licence/title/
    stem/source/pages/ink_hash/outputs/renderer/font +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("noteforge", _noteforge_normalise,
                      _noteforge_evaluate, d)


noteforge_check = _gate_check_fn(
    "noteforge", "a", _noteforge_evaluate,
    "noteforge_coverage",
    doc="تتحقق من قاموس :func:`noteforge_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


noteforge_report = _gate_report_fn(
    "noteforge", noteforge_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def noteforge_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    noteforge الخاصة (الكود ثم الشدة بين قوسين)."""
    result = noteforge_check(plan)
    lines = ["noteforge: %d error(s), %d warning(s), "
             "noteforge_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["noteforge_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def noteforge_coverage():
    """ضمانات noteforge الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (مصدر ملاحظة يُحلَّل بواجهة عنوان وبذرة
    وعناوين ونثر ورياضيات ومخططات في مستند واحد،
    كل حرف يتشوّه فريدًا بضوضاء وميل وضغط من
    البذرة فالمكرر يختلف والبذرة نفسها تتكاثر
    وإعادة العينة تغيّر الحبر، النثر يلتف إلى
    الأعمدة المعلنة ويترقّم على صفحات دفتر
    وصناديق الأسطر تعاد بلا تداخل وداخل الهوامش،
    شكل عائم يحجز صندوقه والنص يتدفق حوله بلا
    تقاطع، كتل الرياضيات والمخططات تُجمَّع في
    مكانها متوازنة وبأسهم بين صناديق مسماة
    بالترتيب، كل تشغيل يكتب مصدرًا وPNG وPDF
    وبصماتها تعاد من البايتات الحقيقية، مصيّر
    وخط محليان دون اتصال بلا سحابة ولا حساب ولا
    مفتاح ولا أصل بعيد)؛ استوديو المضيف وخادم MCP
    وخطوطه (shyler-web/scriptforge-handwriting،
    MIT كما دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(NOTEFORGE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in NOTEFORGE_GUARANTEES])


def _handler(payload):
    """حكم film.noteforge على حزمة معلنة.

    بحمولة فيها title وsource بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("noteforge needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source") is None:
            raise ValueError(
                "noteforge needs rendered, or title+source")
        bundle["rendered"] = _noteforge_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = noteforge_report(noteforge_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة ملاحظات تصريحية تُرسم حبرًا بخط اليد: مصدر ملاحظة يُحلَّل بواجهة عنوان وبذرة وعناوين ونثر ورياضيات ومخططات في مستند واحد، وكل حرف يتشوّه فريدًا بضوضاء وميل وضغط من البذرة فالحروف المكررة تختلف والبذرة نفسها تتكاثر تمامًا وإعادة أخذ العينة تغيّر الحبر، والنثر يلتف إلى الأعمدة المعلنة ويترقّم على صفحات دفتر وصناديق الأسطر تعاد الحساب بلا تداخل وتبقى داخل الهوامش، وشكل عائم يحجز صندوقه والنص يتدفق حوله فلا صندوق سطر يتقاطع معه، وكتل الرياضيات والمخططات تُجمَّع في مكانها فالرياضيات متوازنة وأسهم المخطط تصل صناديق مسماة بالترتيب، وكل تشغيل يكتب مصدرًا وPNG وPDF والبصمات المعلنة تعاد من البايتات الحقيقية، ومصيّر وخط محليان دون اتصال بلا سحابة ولا حساب ولا مفتاح API ولا أصل بعيد، والتجميع يُشحن حرفيًا مبصومًا وصفحة PNG وPDF ومصدر .note وبيان وتصدير JSON وCSV قبل الشحن (noteforge source allograph layout collision blocks trio local ship sketchnote ink notebook)',
        'board{name}, licence, title, stem, source, pages, ink_hash, outputs, renderer, font, account, telemetry, api_key, rendered? | title+source, accepted?'),
}


NOTEFORGE_DEMO_SOURCE = """---
title: Harbour Flow Notes
seed: 42
columns: 2
paper: ruled
---
# Harbour flow, in ink
The brief becomes a board, the board earns approval, and only
then do frames render while the voice is recorded beside them.
[figure: tide-chart | float right | w=150 h=120]
Every repeated letter is drawn again by hand, never stamped,
so the page reads like a notebook and not like a font sample.
$$frames = seconds \\times fps$$
[sketch: harbour | brief -> board -> approve -> ship]
Approval is the gate: nothing renders before the owner has
looked at the board and said the shape is right.
# Field notes, continued
A notebook page holds a derivation, a small diagram and the
one sentence that makes the whole thing click at a glance.
Seeded ink means the same document redraws identically every
time, while one resample gives the page a fresh hand.
Columns keep the eye moving down short lines instead of
sweeping across a wide sheet and losing the place.
A floating figure borrows space from the column and the
prose simply flows around it, never underneath it.
Mathematics sits in the same ink as the words around it,
boxed lightly so the eye finds the result first.
A sketch chain names its boxes in order and the arrows are
drawn between them, jittered like a pen, not a ruler.
Ruled paper guides the baseline while every letter leans,
presses and drifts by its own small amount.
Export keeps the editable source beside the page image and
the printable document, so nothing is trapped as pixels.
Offline means the page compiles on the machine in front of
you, with no account and no key and no cloud round trip.
The gate recomputes the ink, the layout and the hashes, so
a declared page that was never drawn cannot pass quietly.
When the first sheet fills, the ink continues on the next
sheet in the same columns, margins and ruling.
Page two is not a screenshot of page one; it is laid out
from the same source by the same deterministic rules.
That is the whole trick: describe the page once, in text,
and let the compiler worry about every stroke.
"""


def noteforge_demo_bundle():
    parsed = noteforge_parse(NOTEFORGE_DEMO_SOURCE)
    layout = noteforge_layout(parsed)
    bundle = {"board": {"name": "noteforge-harbour-demo"},
              "licence": "contract-only",
              "title": "noteforge-harbour-demo",
              "stem": "notes/harbour-flow",
              "source": NOTEFORGE_DEMO_SOURCE,
              "pages": layout["pages"],
              "ink_hash": _noteforge_hash(
                  noteforge_ink(parsed)),
              "renderer": "noteforge-local",
              "font": "local-hand-font",
              "account": None, "telemetry": None,
              "api_key": None}
    bundle["outputs"] = noteforge_outputs(bundle)
    compiled = _noteforge_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
