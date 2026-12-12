"""
بوابة رسم مخطط، نظر، إصلاح، تكرار
(film.sketchloop).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``sketchloop`` في القلم الحي (blob bc4c8ff3
مطابق لريموته عند c15314a): أفكار سير عمل مدروسة
2026-12-12 من alexander-posztos/sketchloop (MIT
كما دوّنها القلم، عقد فقط؛ مهارة وكيل تكتب مخططًا
نصيًا بصيغة D2 وتصيّره دون اتصال إلى PNG/GIF
بمظهر مرسوم يدويًا وSVG، ثم تنظر الوكيل في
الصورة المصيّرة وتصلح عيوب تخطيطها بنفسها في
حلقة قصيرة، مستندة إلى حدسيات مقروئية: سقف
لأطوال السلاسل، ولفّ الأقران في شبكات، وتقسيم
التدفقات المتضخمة، وإبقاء تباين السبورة الداكنة
مقروءًا؛ وكل تشغيل يكتب مصدر ‎.d2‎ القابل
للتحرير بجانب ‎.svg‎ و‎.png/.gif‎، والشروح
المتحركة تُكشف خطوات). لا كود ولا نص ولا بيانات
منسوخة، وخط اليد المدمج يبقى خارجًا (خطوط محلية
فقط). البوابة تحلّل مصدر المخطط المعلن فعلًا
وتعيد حساب أطول سلسلة وصناديق تخطيط شبكة
الأقران ونسبة تباين السمة وتوقيت كشف الخطوات
وبصمات ثلاثي المخرجات، وتشترط أن تنتهي حلقة
الفحص والإصلاح نظيفة. المضيف وخطه المدمج
واعتماداته تبقى خارجًا، ولا يُدّعى أن المضيف
شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): بوابات التخطيط الأخرى تدقق مشاهد جاهزة؛
sketchloop تحكم عقد مخطط نصي يُرسم ويُنظر فيه
ويُصلح في حلقة حتى ينظف.

- :func:`sketchloop_parse` تحليل مصدر المخطط.
- :func:`sketchloop_levels` مستوى كل عقدة.
- :func:`sketchloop_longest_chain` أطول سلسلة.
- :func:`sketchloop_layout` صناديق شبكة الأقران.
- :func:`sketchloop_contrast` نسبة تباين WCAG.
- :func:`sketchloop_steps` خطوات الكشف المتحرك.
- :func:`sketchloop_outputs` ثلاثي المخرجات وبصماته.
- :func:`sketchloop_compile` تجميع العقد وحكمه.
- :func:`sketchloop_png_bytes` لوحة المخطط.
- :func:`sketchloop_svg_text` ملخص SVG.
- :func:`sketchloop_manifest_text` بيان العقد.
- :func:`sketchloop_export_json_text` تصدير JSON.
- :func:`sketchloop_export_csv_text` تصدير CSV.
- :func:`sketchloop_demo_bundle` حزمة العرض الواقعية.
البوابة ``sketchloop_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
source, chain, contrast, grid_rows, split_into,
animated, step_s, duration_s, loop_rounds, outputs,
renderer, font, account, telemetry, compile_hash,
rendered, status, accepted} بتسع ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعدا العدد والبصمة
مربوطان بالمشترك. تحذير واحد خاص بالوردة: جولة
أولى نظيفة تمامًا تعني أن مسار الإصلاح نفسه لم
يُختبَر فتحذّر (القلم لا تحذير عنده؛ موثّق، ولا
يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف alexander-posztos/sketchloop (MIT
كما دوّنها القلم، عقد فقط) وخط يده المدمج
واعتماداته تبقى خارجًا؛ البوابة تحلّل وتصيّر
وتحكم هنا محليًا بخطوط محلية فقط.
"""
import csv
import io
import json
import math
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

CAPABILITY = "film.sketchloop"

SKETCHLOOP_GUARANTEES = (
    ("source", "diagram source parses: direction, theme, "
     "labelled nodes and edges between known nodes"),
    ("chain", "longest chain capped (<= 5) and acyclic; an "
     "oversized flow (> 12 nodes) is split, not shrunk"),
    ("grid", "peers at one level wrap into a grid (<= 4 per "
     "row); layout boxes recompute with zero overlap"),
    ("contrast", "theme ink on board keeps WCAG contrast "
     ">= 4.5, dark chalkboard included"),
    ("loop", "inspect-and-fix loop: >= 2 rounds, the agent "
     "looked at the render each round, every defect names "
     "node + fix and the final round is clean"),
    ("steps", "animated reveal steps tile the declared "
     "duration, one edge revealed per step in source order"),
    ("trio", "every run writes source + svg + png/gif; the "
     "declared hashes recompute from the real bytes"),
    ("local", "offline local renderer and local font only; "
     "no account, no telemetry, no remote asset"),
    ("ship", "compile shipped verbatim and hashed"))
SKETCHLOOP_STATUSES = ("completed", "failed")
SKETCHLOOP_LOCAL = ("local", "mock", "living-pen", "d2-local",
                    "headless-local")
SKETCHLOOP_MAX_CHAIN = 5
SKETCHLOOP_MAX_PER_ROW = 4
SKETCHLOOP_SPLIT_NODES = 12
SKETCHLOOP_THEMES = {
    0: ("#ffffff", "#1a1a2e"),
    1: ("#fdf6e3", "#073642"),
    200: ("#1e2a32", "#f4f6fb"),
    201: ("#101418", "#ffe9a8"),
}
_NODE_RE = re.compile(r"^([A-Za-z_][\w-]*)\s*:\s*(.+)$")
_EDGE_RE = re.compile(
    r"^([A-Za-z_][\w-]*)\s*->\s*([A-Za-z_][\w-]*)"
    r"(?:\s*:\s*(.+))?$")

_sketchloop_num = _gate_num_finite_named
_sketchloop_hash = _gate_hash


def sketchloop_parse(source):
    """تحليل مجموعة D2 الفرعية التي تشحنها البوابة."""
    parsed = {"nodes": {}, "edges": [],
              "direction": "right", "theme_id": 0,
              "sketch": False}
    for raw in (source or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("direction:"):
            parsed["direction"] = \
                line.split(":", 1)[1].strip()
            continue
        theme = re.search(r"theme-id\s*:\s*(\d+)", line)
        if theme:
            parsed["theme_id"] = int(theme.group(1))
            continue
        if re.search(r"sketch\s*:\s*true", line):
            parsed["sketch"] = True
            continue
        if line in ("vars: {", "d2-config: {", "}", "} }"):
            continue
        edge = _EDGE_RE.match(line)
        if edge:
            parsed["edges"].append(
                {"from": edge.group(1), "to": edge.group(2),
                 "label": (edge.group(3) or "").strip()})
            continue
        node = _NODE_RE.match(line)
        if node and node.group(1) != "direction":
            parsed["nodes"][node.group(1)] = \
                node.group(2).strip()
    return parsed


def sketchloop_levels(parsed):
    """مستوى طوبولوجي لكل عقدة؛ دورة ترفع ValueError."""
    level = dict.fromkeys(parsed["nodes"], 0)
    for _ in range(len(level) + 1):
        moved = False
        for edge in parsed["edges"]:
            src, dst = edge["from"], edge["to"]
            if src in level and dst in level \
                    and level[dst] < level[src] + 1:
                level[dst] = level[src] + 1
                moved = True
        if not moved:
            return level
    raise ValueError("diagram has a cycle")


def sketchloop_longest_chain(parsed):
    """عقد أطول مسار موجّه (المستويات + 1)."""
    if not parsed["nodes"]:
        return 0
    return max(sketchloop_levels(parsed).values()) + 1


def sketchloop_layout(parsed):
    """صناديق شبكة الأقران: المستوى عمود، والأقران
    يلتفون أربعة في الصف على الأكثر."""
    levels = sketchloop_levels(parsed)
    peers_by_level = {}
    for node in parsed["nodes"]:
        peers_by_level.setdefault(levels[node],
                                  []).append(node)
    boxes = {}
    for lvl in sorted(peers_by_level):
        for i, node in enumerate(peers_by_level[lvl]):
            wrap, slot = divmod(i, SKETCHLOOP_MAX_PER_ROW)
            label = parsed["nodes"][node]
            boxes[node] = {
                "x": 20 + lvl * 190 + slot * 8,
                "y": 20 + slot * 84 + wrap * 360,
                "w": max(120, min(176, 16 + 8 * len(label))),
                "h": 64, "level": lvl, "row": slot}
    return boxes


def _luminance(hex_colour):
    channels = [int(hex_colour[i:i + 2], 16) / 255.0
                for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045
              else ((c + 0.055) / 1.055) ** 2.4
              for c in channels]
    return (0.2126 * linear[0] + 0.7152 * linear[1]
            + 0.0722 * linear[2])


def sketchloop_contrast(fg, bg):
    """نسبة تباين WCAG بين لونين ‎#rrggbb‎."""
    hi, lo = sorted((_luminance(fg), _luminance(bg)),
                    reverse=True)
    return round((hi + 0.05) / (lo + 0.05), 3)


def sketchloop_steps(parsed, step_s):
    """كشف متحرك: حافة واحدة لكل خطوة بترتيب المصدر."""
    step_s = _sketchloop_num(step_s, "step_s")
    return [{"step": i + 1,
             "edge": "%s->%s" % (e["from"], e["to"]),
             "at_s": round(i * step_s, 3),
             "until_s": round((i + 1) * step_s, 3)}
            for i, e in enumerate(parsed["edges"])]


def sketchloop_svg_text(bundle):
    parsed = sketchloop_parse(bundle.get("source") or "")
    boxes = sketchloop_layout(parsed)
    board, ink = SKETCHLOOP_THEMES.get(
        parsed["theme_id"], ("#ffffff", "#1a1a2e"))
    width = max((b["x"] + b["w"] for b in boxes.values()),
                default=200) + 20
    height = max((b["y"] + b["h"] for b in boxes.values()),
                 default=120) + 20
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d"><rect width="%d" '
             'height="%d" fill="%s"/>' % (width, height,
                                          width, height,
                                          board)]
    for e in parsed["edges"]:
        a, b = boxes.get(e["from"]), boxes.get(e["to"])
        if a and b:
            parts.append(
                '<line x1="%d" y1="%d" x2="%d" y2="%d" '
                'stroke="%s" stroke-width="2"/>'
                % (a["x"] + a["w"], a["y"] + a["h"] // 2,
                   b["x"], b["y"] + b["h"] // 2, ink))
    for node, box in boxes.items():
        parts.append(
            '<rect x="%d" y="%d" width="%d" height="%d" '
            'rx="10" fill="none" stroke="%s" '
            'stroke-width="2"/><text x="%d" y="%d" '
            'fill="%s" font-size="14">%s</text>'
            % (box["x"], box["y"], box["w"], box["h"], ink,
               box["x"] + 10, box["y"] + 38, ink,
               parsed["nodes"][node]))
    parts.append("</svg>\n")
    return "".join(parts)


def sketchloop_png_bytes(bundle):
    from PIL import Image, ImageDraw
    parsed = sketchloop_parse(bundle.get("source") or "")
    boxes = sketchloop_layout(parsed)
    board, ink = SKETCHLOOP_THEMES.get(
        parsed["theme_id"], ("#ffffff", "#1a1a2e"))

    def rgb(h):
        return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    width = max((b["x"] + b["w"] for b in boxes.values()),
                default=200) + 20
    height = max((b["y"] + b["h"] for b in boxes.values()),
                 default=120) + 20
    img = Image.new("RGB", (width, height), rgb(board))
    draw = ImageDraw.Draw(img)
    for e in parsed["edges"]:
        a, b = boxes.get(e["from"]), boxes.get(e["to"])
        if a and b:
            draw.line([a["x"] + a["w"], a["y"] + a["h"] // 2,
                       b["x"], b["y"] + b["h"] // 2],
                      fill=rgb(ink), width=2)
    for node, box in boxes.items():
        draw.rounded_rectangle(
            [box["x"], box["y"], box["x"] + box["w"],
             box["y"] + box["h"]], radius=10,
            outline=rgb(ink), width=2)
        draw.text((box["x"] + 10, box["y"] + 24),
                  parsed["nodes"][node][:22], fill=rgb(ink))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def sketchloop_outputs(bundle):
    """الثلاثي الذي يكتبه كل تشغيل، ببصمات معادة."""
    stem = bundle.get("stem") or "sketch"
    raster_ext = ".gif" if bundle.get("animated") else ".png"
    return {
        "source": {"file": stem + ".d2",
                   "hash": _sketchloop_hash(
                       bundle.get("source") or "")},
        "svg": {"file": stem + ".svg",
                "hash": _sketchloop_hash(
                    sketchloop_svg_text(bundle))},
        "raster": {"file": stem + raster_ext,
                   "hash": _sketchloop_hash(
                       sketchloop_png_bytes(bundle).hex())}}


def sketchloop_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    parsed = sketchloop_parse(bundle.get("source") or "")
    body = {"title": title,
            "nodes": len(parsed["nodes"]),
            "edges": len(parsed["edges"]),
            "chain": sketchloop_longest_chain(parsed),
            "theme_id": parsed["theme_id"],
            "outputs": {k: v["file"] for k, v in
                        sketchloop_outputs(bundle).items()}}
    body["compile_hash"] = _sketchloop_hash(body)
    return body


def _sketchloop_compile_bundle(b):
    return sketchloop_compile(b.get("title"), b)


def sketchloop_manifest_text(bundle):
    compiled = _sketchloop_compile_bundle(bundle)
    outputs = sketchloop_outputs(bundle)
    lines = ["sketchloop %s" % compiled["title"],
             "nodes %d edges %d chain %d theme %d"
             % (compiled["nodes"], compiled["edges"],
                compiled["chain"], compiled["theme_id"])]
    lines.extend("%s %s %s" % (kind, outputs[kind]["file"],
                               outputs[kind]["hash"])
                 for kind in ("source", "svg", "raster"))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def sketchloop_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def sketchloop_export_csv_text(bundle):
    parsed = sketchloop_parse(bundle.get("source") or "")
    boxes = sketchloop_layout(parsed)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["node", "label", "level", "row",
                     "x", "y", "w", "h"])
    for node in parsed["nodes"]:
        box = boxes[node]
        writer.writerow([node, parsed["nodes"][node],
                         box["level"], box["row"], box["x"],
                         box["y"], box["w"], box["h"]])
    return buf.getvalue()


def _sketchloop_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("sketchloop-invalid-input", "error",
            "sketchloop bundle must be a dict",
            "declare a sketchloop bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("sketchloop-board-undeclared", "error",
            "sketchloop name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("sketchloop-licence", "error",
            "licence %r is not contract-only "
            "(alexander-posztos/sketchloop, MIT as Pen "
            "documented 2026-12-12; a D2 text diagram "
            "rendered offline and fixed in a look-and-"
            "fix loop; house pattern contract-only, "
            "bundled hand font outside, local fonts "
            "only, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    source = d.get("source") or ""
    parsed = sketchloop_parse(source)
    nodes, edges = parsed["nodes"], parsed["edges"]
    if len(nodes) < 3:
        add("sketchloop-source", "error",
            "diagram declares %d nodes, need >= 3"
            % len(nodes),
            "declare at least three labelled nodes",
            "source")
    if parsed["direction"] not in ("right", "down", "left",
                                   "up"):
        add("sketchloop-source", "error",
            "direction %r not a diagram direction"
            % parsed["direction"],
            "use right, down, left or up", "source")
    if not parsed["sketch"]:
        add("sketchloop-source", "error",
            "sketch mode not declared; the hand-drawn "
            "look is the point",
            "declare sketch: true", "source")
    for e in edges:
        for end in (e["from"], e["to"]):
            if end not in nodes:
                add("sketchloop-source", "error",
                    "edge %s->%s names unknown node %s"
                    % (e["from"], e["to"], end),
                    "name only declared nodes", "source")
    for node, label in nodes.items():
        if len(label) > 28:
            add("sketchloop-source", "error",
                "label of %s is %d chars; wrap or "
                "shorten past 28" % (node, len(label)),
                "keep labels within 28 chars", "source")
    if "http://" in source or "https://" in source:
        add("sketchloop-local", "error",
            "remote reference in diagram source",
            "keep the source fully local", "local")
    try:
        chain = sketchloop_longest_chain(parsed)
        boxes = sketchloop_layout(parsed)
    except ValueError:
        add("sketchloop-chain", "error",
            "diagram has a cycle; a flow that loops "
            "back never reads cleanly",
            "break the cycle", "chain")
        chain, boxes = 0, {}
    if chain > SKETCHLOOP_MAX_CHAIN:
        add("sketchloop-chain", "error",
            "longest chain %d past cap %d; split the flow"
            % (chain, SKETCHLOOP_MAX_CHAIN),
            "split the flow at the cap", "chain")
    if d.get("chain") is not None \
            and int(d["chain"]) != chain:
        add("sketchloop-chain", "error",
            "declared chain %s, recomputes %d"
            % (d["chain"], chain),
            "declare the recomputed chain", "chain")
    if len(nodes) > SKETCHLOOP_SPLIT_NODES \
            and int(d.get("split_into") or 1) < 2:
        add("sketchloop-chain", "error",
            "%d nodes is an oversized flow; split it "
            "instead of shrinking" % len(nodes),
            "declare split_into >= 2", "chain")
    items = sorted(boxes.items())
    for i, (n1, a) in enumerate(items):
        for n2, c in items[i + 1:]:
            ox = min(a["x"] + a["w"], c["x"] + c["w"]) \
                - max(a["x"], c["x"])
            oy = min(a["y"] + a["h"], c["y"] + c["h"]) \
                - max(a["y"], c["y"])
            if ox > 0 and oy > 0:
                add("sketchloop-grid", "error",
                    "boxes %s and %s overlap %dx%d"
                    % (n1, n2, ox, oy),
                    "wrap peers so boxes never overlap",
                    "grid")
    levels = {}
    for node, box in boxes.items():
        levels.setdefault(box["level"], []).append(node)
    for lvl, peers in levels.items():
        rows = math.ceil(len(peers) / SKETCHLOOP_MAX_PER_ROW)
        if d.get("grid_rows") is not None and \
                int(d["grid_rows"].get(str(lvl), rows)) != rows:
            add("sketchloop-grid", "error",
                "level %d wraps to %d rows, declared %s"
                % (lvl, rows, d["grid_rows"].get(str(lvl))),
                "declare the recomputed row count", "grid")
    board_colour, ink = SKETCHLOOP_THEMES.get(
        parsed["theme_id"], (None, None))
    if board_colour is None:
        add("sketchloop-contrast", "error",
            "theme-id %s not a known board theme"
            % parsed["theme_id"],
            "use a known theme-id", "contrast")
    else:
        ratio = sketchloop_contrast(ink, board_colour)
        if ratio < 4.5:
            add("sketchloop-contrast", "error",
                "ink on board contrast %.2f < 4.5" % ratio,
                "raise the theme contrast", "contrast")
        if d.get("contrast") is not None and \
                abs(float(d["contrast"]) - ratio) > 1e-6:
            add("sketchloop-contrast", "error",
                "declared contrast %s, recomputes %.3f"
                % (d["contrast"], ratio),
                "declare the recomputed contrast",
                "contrast")
    rounds = d.get("loop_rounds") or []
    if len(rounds) < 2:
        add("sketchloop-loop", "error",
            "inspect-and-fix loop ran %d round(s); "
            "look, fix, look again" % len(rounds),
            "run at least two rounds", "loop")
    elif not (rounds[0].get("defects") or []):
        add("sketchloop-clean-first-round", "warning",
            "first round already clean; the fix path "
            "of the loop is untested",
            "declare a found-and-fixed defect or "
            "accept the clean first round", "loop")
    for i, rnd in enumerate(rounds):
        if not rnd.get("looked"):
            add("sketchloop-loop", "error",
                "round %d never looked at the render"
                % (i + 1),
                "look at the render every round", "loop")
        for defect in rnd.get("defects") or []:
            if defect.get("node") not in nodes or \
                    not str(defect.get("fix") or "").strip():
                add("sketchloop-loop", "error",
                    "defect %r names no known node or no fix"
                    % defect.get("node"),
                    "name the node and the fix", "loop")
            if i < len(rounds) - 1 \
                    and not defect.get("resolved"):
                add("sketchloop-loop", "error",
                    "defect on %s carried unresolved into "
                    "the next round" % defect.get("node"),
                    "resolve defects before the next round",
                    "loop")
    if rounds and (rounds[-1].get("defects") or []):
        add("sketchloop-loop", "error",
            "final round still lists %d defect(s); the "
            "loop ends clean or not at all"
            % len(rounds[-1]["defects"]),
            "end the loop with a clean round", "loop")
    if d.get("animated"):
        step_s = float(d.get("step_s") or 0)
        steps = sketchloop_steps(parsed, step_s) \
            if step_s else []
        total = round(len(steps) * step_s, 3)
        if step_s <= 0 or not steps:
            add("sketchloop-steps", "error",
                "animated explainer needs a positive step "
                "and at least one edge",
                "declare a positive step_s", "steps")
        if d.get("duration_s") is not None and \
                abs(float(d["duration_s"]) - total) > 1e-6:
            add("sketchloop-steps", "error",
                "declared duration %s, %d steps tile %.3fs"
                % (d["duration_s"], len(steps), total),
                "tile the declared duration", "steps")
    try:
        outputs = sketchloop_outputs(d)
    except ValueError:
        outputs = {k: {"file": None, "hash": None}
                   for k in ("source", "svg", "raster")}
    declared = d.get("outputs") or {}
    for kind in ("source", "svg", "raster"):
        got = declared.get(kind) or {}
        if got.get("file") != outputs[kind]["file"]:
            add("sketchloop-trio", "error",
                "%s output %r, trio writes %r"
                % (kind, got.get("file"),
                   outputs[kind]["file"]),
                "write source + svg + png/gif", "trio")
        elif got.get("hash") != outputs[kind]["hash"]:
            add("sketchloop-trio", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed trio hash", "trio")
    if d.get("renderer") not in SKETCHLOOP_LOCAL:
        add("sketchloop-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render offline locally", "local")
    if not str(d.get("font") or "").strip() \
            or "://" in str(d.get("font")):
        add("sketchloop-local", "error",
            "font %r is not a local font" % d.get("font"),
            "use a local font only", "local")
    for key in ("account", "telemetry"):
        if d.get(key):
            add("sketchloop-local", "error",
                "%s %r declared; offline means offline"
                % (key, d.get(key)),
                "drop account and telemetry", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _sketchloop_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("sketchloop-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold",
            "ship")
        compiled = None
    if compiled is not None:
        facts = {"nodes": len(nodes), "edges": len(edges),
                 "chain": compiled["chain"],
                 "theme_id": compiled["theme_id"],
                 "compile_hash": compiled["compile_hash"],
                 "sketchloop_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("sketchloop-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["sketchloop_ready"] = False
        if complete:
            if rendered != compiled:
                add("sketchloop-rendered-mismatch", "error",
                    "rendered sketchloop compile differs "
                    "from sketchloop_compile output",
                    "ship sketchloop_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SKETCHLOOP_STATUSES:
        add("sketchloop-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("sketchloop-output-failed", "error",
            "sketchloop marked failed",
            "fix and re-render; do not ship", "ship")
    return findings, complete, verified, facts


def _sketchloop_evaluate(d):
    raw, complete, verified, facts = \
        _sketchloop_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "sketchloop-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "sketchloop-accept-unknown-code",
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


def _sketchloop_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("sketchloop bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "source",
            "chain", "contrast", "grid_rows", "split_into",
            "animated", "step_s", "duration_s",
            "loop_rounds", "outputs", "renderer", "font",
            "account", "telemetry", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def sketchloop_plan(d):
    """تخطّط بوابة sketchloop: board/licence/title/
    stem/source/chain/contrast/loop_rounds/outputs +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("sketchloop", _sketchloop_normalise,
                      _sketchloop_evaluate, d)


sketchloop_check = _gate_check_fn(
    "sketchloop", "a", _sketchloop_evaluate,
    "sketchloop_coverage",
    doc="تتحقق من قاموس :func:`sketchloop_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


sketchloop_report = _gate_report_fn(
    "sketchloop", sketchloop_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def sketchloop_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    sketchloop الخاصة (الكود ثم الشدة بين قوسين)."""
    result = sketchloop_check(plan)
    lines = ["sketchloop: %d error(s), %d warning(s), "
             "sketchloop_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["sketchloop_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def sketchloop_coverage():
    """ضمانات sketchloop التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (مصدر المخطط يُحلَّل باتجاهه وسمته
    وعقده الموسومة وحوافه بين عقد معروفة، أطول
    سلسلة مسقوفة بلا دورات والتدفق المتضخم يُقسَّم
    لا يُصغَّر، أقران المستوى الواحد يلتفون شبكة
    وصناديق التخطيط تعاد بصفر تراكب، حبر السمة
    على اللوح يحفظ تباين WCAG والسبورة الداكنة
    مشمولة، حلقة الفحص والإصلاح جولتان فأكثر نظرت
    فيها الوكيل في التصيير كل جولة وكل عيب يسمي
    عقدة وإصلاحًا والجولة الأخيرة نظيفة، خطوات
    الكشف المتحرك تبلّط المدة المعلنة حافة لكل
    خطوة بترتيب المصدر، كل تشغيل يكتب مصدرًا
    وSVG وPNG/GIF وبصماتها تعاد من البايتات
    الحقيقية، مصيّر محلي دون اتصال وخط محلي فقط
    وبلا حساب وبلا قياس وبلا أصل بعيد)؛ مضيف
    alexander-posztos/sketchloop وخط يده المدمج
    واعتماداته (MIT كما دوّنها القلم، عقد فقط)
    تبقى خارجًا."""
    return _gate_coverage(SKETCHLOOP_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SKETCHLOOP_GUARANTEES])


def _handler(payload):
    """حكم film.sketchloop على حزمة معلنة.

    بحمولة فيها title وsource بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("sketchloop needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source") is None:
            raise ValueError(
                "sketchloop needs rendered, or title+source")
        bundle["rendered"] = _sketchloop_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = sketchloop_report(sketchloop_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة رسم مخطط ونظر وإصلاح وتكرار: مصدر المخطط يُحلَّل باتجاهه وسمته وعقده الموسومة وحوافه بين عقد معروفة، وأطول سلسلة مسقوفة بخمس وبلا دورات والتدفق المتضخم فوق اثنتي عشرة عقدة يُقسَّم لا يُصغَّر، وأقران المستوى الواحد يلتفون شبكة أربعة في الصف على الأكثر وصناديق التخطيط تعاد بصفر تراكب، وحبر السمة على اللوح يحفظ تباين WCAG لا يقل عن 4.5 والسبورة الداكنة مشمولة، وحلقة الفحص والإصلاح جولتان فأكثر نظرت فيها الوكيل في التصيير كل جولة وكل عيب يسمي عقدة وإصلاحًا والجولة الأخيرة نظيفة، وخطوات الكشف المتحرك تبلّط المدة المعلنة حافة لكل خطوة بترتيب المصدر، وكل تشغيل يكتب مصدرًا وSVG وPNG/GIF وبصمات الثلاثي تعاد من البايتات الحقيقية، ومصيّر محلي دون اتصال وخط محلي فقط وبلا حساب وبلا قياس عن بُعد وبلا أصل بعيد، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (sketchloop source chain grid contrast loop steps trio local ship diagram D2)',
        'board{name}, licence, title, stem, source, chain, contrast, animated, step_s, duration_s, loop_rounds, outputs, renderer, font, rendered? | title+source, accepted?'),
}

SKETCHLOOP_DEMO_SOURCE = """vars: {
  d2-config: {
    theme-id: 200
    sketch: true
  }
}
direction: right
brief: Owner brief
board: Draw storyboard
approve: Owner approves
render: Render frames
voice: Record narration
ship: Ship film
brief -> board
board -> approve
approve -> render
approve -> voice
render -> ship
voice -> ship
"""


def sketchloop_demo_bundle():
    parsed = sketchloop_parse(SKETCHLOOP_DEMO_SOURCE)
    board_colour, ink = SKETCHLOOP_THEMES[parsed["theme_id"]]
    bundle = {
        "board": {"name": "sketchloop-harbour-demo"},
        "licence": "contract-only",
        "title": "sketchloop-harbour-demo",
        "stem": "sketches/harbour-flow",
        "source": SKETCHLOOP_DEMO_SOURCE,
        "chain": sketchloop_longest_chain(parsed),
        "contrast": sketchloop_contrast(ink, board_colour),
        "animated": True, "step_s": 0.8,
        "duration_s": round(len(parsed["edges"]) * 0.8, 3),
        "loop_rounds": [
            {"looked": True, "defects": [
                {"node": "approve",
                 "fix": "wrap voice peer below render",
                 "resolved": True},
                {"node": "ship",
                 "fix": "shorten label to fit box",
                 "resolved": True}]},
            {"looked": True, "defects": []}],
        "renderer": "d2-local",
        "font": "local-hand-font",
        "account": None, "telemetry": None}
    bundle["outputs"] = sketchloop_outputs(bundle)
    compiled = _sketchloop_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
