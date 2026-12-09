"""ترتيب دهان الوايت بورد: ماذا يُرسم أولًا، وهل الترتيب سليم.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي لترتيب الدهان (دراسة فقط، لا نسخ حرفي ولا استيراد):

* الفكرة المنقولة: الدهان له ترتيب مقصود — طبقة قبل طبقة —
  ويد تتحرك بين العناصر في مسار قصير، وفحص يرفض الترتيب
  الذي يعكس المنطق.
* التنفيذ هنا مختلف: طبقات الوردة أربع (تخطيط ثم حبر ثم
  تعبئة ثم تفاصيل)، والترتيب داخل الطبقة يمشي لأقرب عنصر
  من موضع اليد مع احترام التبعيات الصريحة (``after``)،
  والزمن يُقسَّم على العناصر بنسبة مساحتها، والرسم يأخذ
  80٪ من المدة والتثبيت الأخير 20٪.

ما لم يُنقل من النموذج (بقصد): تجميع الألوان في فضاء Lab
(الوردة تجمّع باللون المصرَّح به نصًا فقط، بلا تحويل لوني)،
وبروتوكول عمليات JSON الست (write/line/rect/ellipse/path/erase)
لأن الوردة عندها أصلًا ``visual.stroke_schedule`` للترتيب
الزمني للضربات — هذه الشريحة تضيف فوقه طبقات الدهان وفحص
منطقها، لا تكرر بروتوكول العمليات.

المكتبة القياسية فقط. الخطة حتمية: نفس المدخلات تعطي
نفس الخطة دائمًا.
"""

import math

LAYERS = ("sketch", "ink", "fill", "detail")
LAYER_AR = {"sketch": "تخطيط", "ink": "حبر",
            "fill": "تعبئة", "detail": "تفاصيل"}
_RANK = {name: i for i, name in enumerate(LAYERS)}

BOARD_W = 1600
BOARD_H = 900
ENTRY = (0.0, 450.0)  # اليد تدخل من منتصف الحافة اليسرى
DRAW_PERCENT = 0.8    # الرسم 80٪ من المدة، والتثبيت الأخير 20٪
FORMAT = "white-rose-wb-paint/1"


def _point(value, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 2
            or not all(isinstance(c, (int, float))
                       and math.isfinite(c) for c in value)):
        raise ValueError(f"{what} must be [x, y] numbers, got {value!r}")
    x, y = float(value[0]), float(value[1])
    if not (0 <= x <= BOARD_W and 0 <= y <= BOARD_H):
        raise ValueError(f"{what} {value!r} is outside the "
                         f"{BOARD_W}x{BOARD_H} board")
    return [x, y]


def _positive(value, what):
    if (not isinstance(value, (int, float)) or not math.isfinite(value)
            or value <= 0):
        raise ValueError(f"{what} must be a positive number, got {value!r}")
    return float(value)


def _norm_element(raw, index):
    """تحقق من عنصر واحد وطبّعه؛ الأخطاء ترفع ValueError."""
    where = f"element {index}"
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a dict, got {raw!r}")
    eid = raw.get("id")
    if not isinstance(eid, str) or not eid.strip():
        raise ValueError(f"{where}: 'id' must be a non-empty string")
    layer = raw.get("layer")
    if layer not in LAYERS:
        raise ValueError(f"{where}: 'layer' must be one of {LAYERS}, "
                         f"got {layer!r}")
    center = _point(raw.get("center"), f"{where} 'center'")
    area = _positive(raw.get("area", 1.0), f"{where} 'area'")
    color = raw.get("color", "black")
    if not isinstance(color, str) or not color.strip():
        raise ValueError(f"{where}: 'color' must be a non-empty string")
    after = raw.get("after", [])
    if isinstance(after, str):
        after = [after]
    if (not isinstance(after, list)
            or not all(isinstance(a, str) and a for a in after)):
        raise ValueError(f"{where}: 'after' must be a list of element ids")
    visible_until = raw.get("visible_until_s")
    if visible_until is not None:
        visible_until = _positive(visible_until,
                                  f"{where} 'visible_until_s'")
    return {"id": eid, "layer": layer, "center": center, "area": area,
            "color": color.strip(), "after": list(after),
            "visible_until_s": visible_until, "index": index}


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _route_length(order, start):
    pts = [list(start)] + [el["center"] for el in order]
    return sum(_dist(a, b) for a, b in zip(pts[:-1], pts[1:]))


def whiteboard_paint_plan(elements, duration_s=12.0,
                          draw_percent=DRAW_PERCENT):
    """خطط ترتيب دهان عناصر وايت بورد.

    ``elements`` قائمة ``{"id", "layer", "center": [x, y]}`` مع
    ``area`` (افتراضي 1.0) و``color`` (افتراضي "black") و``after``
    (تبعيات: معرّفات عناصر يجب أن تُرسم قبله) و``visible_until_s``
    (اختياري: لحظة اختفاء العنصر). الترتيب: الطبقات بالترتيب
    تخطيط ثم حبر ثم تعبئة ثم تفاصيل، وداخل الطبقة الأقرب
    لموضع اليد أولًا، مع احترام التبعيات دائمًا؛ التعادل
    يُحسم بترتيب الإدخال، فالخطة حتمية. زمن الرسم (الافتراضي
    80٪ من المدة) يُقسَّم على العناصر بنسبة مساحتها، والباقي
    تثبيت أخير واللوحة مكتملة. يرفع ValueError على مدخل سيئ
    (طبقة مجهولة، معرّف مكرر، تبعية مجهولة أو دائرية).
    """
    if not isinstance(elements, list) or not elements:
        raise ValueError("whiteboard_paint_plan needs a non-empty "
                         "list of elements")
    duration_s = _positive(duration_s, "duration_s")
    if (not isinstance(draw_percent, (int, float))
            or not math.isfinite(draw_percent)
            or not 0 < draw_percent < 1):
        raise ValueError(f"draw_percent must be in (0, 1), "
                         f"got {draw_percent!r}")
    norm, seen = [], set()
    for i, raw in enumerate(elements):
        el = _norm_element(raw, i)
        if el["id"] in seen:
            raise ValueError(f"duplicate element id {el['id']!r}")
        seen.add(el["id"])
        norm.append(el)
    for el in norm:
        for dep in el["after"]:
            if dep not in seen:
                raise ValueError(f"element {el['id']!r} depends on "
                                 f"unknown element {dep!r}")
    # الترتيب: جاهز = تبعياته كلها وُضعت؛ نختار أقل رتبة طبقة،
    # ثم الأقرب لموضع اليد، ثم الأسبق في الإدخال.
    placed, remaining = [], list(norm)
    hand = list(ENTRY)
    while remaining:
        ready = [el for el in remaining
                 if all(d in {p["id"] for p in placed} for d in el["after"])]
        if not ready:
            raise ValueError("whiteboard_paint_plan: circular "
                             "'after' dependency among "
                             + ", ".join(repr(el["id"])
                                        for el in remaining))
        nxt = min(ready, key=lambda el: (_RANK[el["layer"]],
                                         _dist(hand, el["center"]),
                                         el["index"]))
        placed.append(nxt)
        remaining.remove(nxt)
        hand = list(nxt["center"])
    total_area = sum(el["area"] for el in norm)
    draw_s = duration_s * draw_percent
    hold_s = duration_s - draw_s
    travel = _route_length(placed, ENTRY)
    travel_input = _route_length(norm, ENTRY)
    t = 0.0
    timed = []
    for el in placed:
        span = draw_s * el["area"] / total_area
        item = {k: v for k, v in el.items() if k != "index"}
        item["start_s"] = round(t, 4)
        item["duration_s"] = round(span, 4)
        timed.append(item)
        t += span
    blocks, current = [], None
    for el in timed:
        if current is None or current["layer"] != el["layer"]:
            current = {"id": f"layer-{el['layer']}", "layer": el["layer"],
                       "label_ar": LAYER_AR[el["layer"]],
                       "elements": [], "start_s": round(el["start_s"], 4),
                       "duration_s": 0.0}
            blocks.append(current)
        current["elements"].append(el)
        current["duration_s"] = round(
            el["start_s"] + el["duration_s"] - current["start_s"], 4)
    prev_center = list(ENTRY)
    for block in blocks:
        block["travel_px"] = round(
            _route_length(block["elements"], prev_center), 1)
        prev_center = list(block["elements"][-1]["center"])
    return {"format": FORMAT, "board": [BOARD_W, BOARD_H],
            "duration_s": round(duration_s, 4),
            "draw_s": round(draw_s, 4), "hold_s": round(hold_s, 4),
            "draw_percent": draw_percent,
            "layers": blocks, "elements": timed,
            "paint_order": [el["id"] for el in timed],
            "travel_px": round(travel, 1),
            "travel_input_px": round(travel_input, 1),
            "travel_saved_px": round(travel_input - travel, 1)}


def whiteboard_paint_check(plan):
    """افحص خطة دهان (مبنية أو مكتوبة باليد)؛ الأخطاء تمنع التسليم.

    أخطاء: طبقة تُرسم قبل انتهاء طبقة أسبق منها (مثلًا تعبئة
    قبل التخطيط)، عنصر يظهر قبل تبعيته، عنصر يختفي قبل الإطار
    الأخير (``visible_until_s`` أقل من المدة)، ترتيب لا يغطي
    كل عنصر مرة واحدة بالضبط، تقسيم زمني لا يجمع، طبقة مجهولة.
    تحذيرات: لون واحد متناثر في غير مواضع متتالية داخل طبقة،
    ومسار يد أطول من ترتيب الإدخال. النتيجة
    ``{"findings", "errors", "warnings", "ok"}``.
    """
    findings = []

    def _add(severity, code, element, message):
        findings.append({"severity": severity, "code": code,
                         "element": element, "message": message})
    if not isinstance(plan, dict):
        _add("error", "bad-plan", None, "paint plan must be a dict")
        return {"findings": findings, "errors": 1, "warnings": 0,
                "ok": False}
    timed = plan.get("elements")
    if not isinstance(timed, list) or not timed:
        _add("error", "no-elements", None, "paint plan has no elements")
        return {"findings": findings, "errors": 1, "warnings": 0,
                "ok": False}
    by_id = {}
    for el in timed:
        if isinstance(el, dict) and isinstance(el.get("id"), str):
            by_id[el["id"]] = el
    duration = plan.get("duration_s") or 0
    order = plan.get("paint_order") or []
    max_rank, seen_ids = -1, []
    for eid in order:
        el = by_id.get(eid)
        if el is None:
            _add("error", "unknown-element", eid,
                 f"paint_order lists unknown element {eid!r}")
            continue
        layer = el.get("layer")
        if layer not in _RANK:
            _add("error", "bad-layer", eid,
                 f"element {eid!r} has unknown layer {layer!r}")
            continue
        rank = _RANK[layer]
        if rank < max_rank:
            earlier = [n for n, r in _RANK.items() if r == max_rank]
            _add("error", "layer-inversion", eid,
                 f"عنصر {eid!r} من طبقة «{LAYER_AR[layer]}» رُسم قبل "
                 f"انتهاء طبقة «{LAYER_AR[earlier[0]]}»")
        max_rank = max(max_rank, rank)
        for dep in el.get("after") or []:
            if dep not in seen_ids:
                _add("error", "dependency-before", eid,
                     f"عنصر {eid!r} رُسم قبل تبعيته {dep!r}")
        seen_ids.append(eid)
        until = el.get("visible_until_s")
        if until is not None and until < duration:
            _add("error", "vanishes-at-end", eid,
                 f"عنصر {eid!r} يختفي عند {until} ث قبل الإطار "
                 f"الأخير ({duration} ث)")
    if sorted(order) != sorted(by_id) or len(order) != len(set(order)):
        _add("error", "coverage", None,
             "paint_order does not list every element exactly once")
    blocks = plan.get("layers") or []
    block_total = sum(b.get("duration_s", 0) for b in blocks
                      if isinstance(b, dict))
    if abs(block_total - (plan.get("draw_s") or 0)) > 0.01:
        _add("error", "timing-split", None,
             "layer blocks do not add up to draw_s")
    if abs((plan.get("draw_s", 0) + plan.get("hold_s", 0))
           - (plan.get("duration_s") or 0)) > 0.01:
        _add("error", "timing-split", None,
             "draw + hold does not equal the plan duration")
    if (plan.get("travel_px") is not None
            and plan.get("travel_input_px") is not None
            and plan["travel_px"] > plan["travel_input_px"] + 1e-9):
        _add("warning", "travel-not-refined", None,
             "مسار اليد المختار أطول من ترتيب الإدخال")
    for block in blocks:
        if not isinstance(block, dict):
            continue
        runs, last_color = [], None
        for el in block.get("elements") or []:
            color = el.get("color")
            if color != last_color:
                runs.append(color)
                last_color = color
        if len(runs) != len(set(runs)):
            _add("warning", "color-group-split", None,
                 f"طبقة «{LAYER_AR.get(block.get('layer'), block.get('layer'))}» "
                 "تدهن اللون الواحد في مواضع غير متتالية")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"findings": findings, "errors": errors, "warnings": warnings,
            "ok": errors == 0}


def whiteboard_paint_frame(plan, t):
    """حالة اللوحة في اللحظة t — دالة حتمية خالصة في الزمن.

    ترجع ``{"t", "duration_s", "phase", "layer", "element",
    "progress", "hand", "painted", "visible"}``. الطور اسم
    الطبقة الجاري دهانها، أو "hold" في التثبيت الأخير، أو
    "done" في النهاية. ``painted`` ما اكتمل دهانه حتى t،
    و``visible`` منها ما لم يختفِ (``visible_until_s``).
    """
    duration = float(plan.get("duration_s") or 0)
    t = min(max(0.0, float(t)), duration)
    timed = plan.get("elements") or []
    painted, visible = [], []

    def _visible(el, moment):
        until = el.get("visible_until_s")
        return until is None or moment < until
    if t >= duration - 1e-9:
        for el in timed:
            painted.append(el["id"])
            if _visible(el, t):
                visible.append(el["id"])
        return {"t": t, "duration_s": duration, "phase": "done",
                "layer": None, "element": None, "progress": 1.0,
                "hand": None, "painted": painted, "visible": visible}
    draw_s = float(plan.get("draw_s") or duration)
    if t >= draw_s:
        for el in timed:
            painted.append(el["id"])
            if _visible(el, t):
                visible.append(el["id"])
        return {"t": t, "duration_s": duration, "phase": "hold",
                "layer": None, "element": None, "progress": 1.0,
                "hand": None, "painted": painted, "visible": visible}
    prev_center = list(ENTRY)
    for el in timed:
        start = float(el.get("start_s") or 0)
        span = float(el.get("duration_s") or 0)
        if t < start:
            break
        if t >= start + span:
            painted.append(el["id"])
            if _visible(el, t):
                visible.append(el["id"])
            prev_center = list(el["center"])
            continue
        progress = (t - start) / span if span else 1.0
        hand = [prev_center[0] + (el["center"][0] - prev_center[0]) * progress,
                prev_center[1] + (el["center"][1] - prev_center[1]) * progress]
        return {"t": t, "duration_s": duration, "phase": el["layer"],
                "layer": el["layer"], "element": el["id"],
                "progress": round(progress, 4),
                "hand": [round(hand[0], 1), round(hand[1], 1)],
                "painted": painted, "visible": visible}
    return {"t": t, "duration_s": duration, "phase": "hold",
            "layer": None, "element": None, "progress": 1.0,
            "hand": None, "painted": painted, "visible": visible}


def whiteboard_paint_text(plan):
    """سطر لكل طبقة + سطر ملخص."""
    check = whiteboard_paint_check(plan)
    lines = []
    for block in plan.get("layers") or []:
        lines.append(f"{LAYER_AR.get(block.get('layer'), block.get('layer'))}: "
                     f"{len(block.get('elements') or [])} عنصر، "
                     f"{block.get('duration_s', 0):.1f} ث — "
                     f"{'، '.join(el['id'] for el in block.get('elements') or [])}")
    lines.append(f"دهان {plan.get('draw_s', 0):.1f} ث + تثبيت "
                 f"{plan.get('hold_s', 0):.1f} ث = "
                 f"{plan.get('duration_s', 0):.1f} ث؛ مسار اليد "
                 f"{plan.get('travel_px', 0):.0f} بكسل "
                 f"(وفّر {plan.get('travel_saved_px', 0):.0f} بكسل) — "
                 f"{'يُسلَّم' if check['ok'] else 'ممنوع التسليم'}")
    return "\n".join(lines)


def whiteboard_paint_report(plan):
    """تقرير كامل: أعداد + توقيت + مسار + فحص + نص."""
    check = whiteboard_paint_check(plan)
    result = {"capability": "visual.whiteboard_paint",
              "elements": len(plan.get("elements") or []),
              "layers": [b.get("layer") for b in plan.get("layers") or []],
              "duration_s": plan.get("duration_s"),
              "draw_s": plan.get("draw_s"),
              "hold_s": plan.get("hold_s"),
              "travel_px": plan.get("travel_px"),
              "travel_input_px": plan.get("travel_input_px"),
              "travel_saved_px": plan.get("travel_saved_px"),
              "paint_order": plan.get("paint_order"),
              "check": check, "ok": check["ok"]}
    result["text"] = whiteboard_paint_text(plan)
    return result


# ---------------------------------------------------------- ربط السجل

def _whiteboard_paint_handler(payload):
    if not isinstance(payload, dict) or "elements" not in payload:
        raise ValueError("whiteboard_paint needs {'elements': [...]}")
    if not isinstance(payload["elements"], list):
        raise ValueError("elements must be a list")
    return whiteboard_paint_report(whiteboard_paint_plan(
        payload["elements"], payload.get("duration_s", 12.0),
        payload.get("draw_percent", DRAW_PERCENT)))


HANDLERS = {"visual.whiteboard_paint": _whiteboard_paint_handler}
INFO = {
    "visual.whiteboard_paint": ("رتّب دهان الوايت بورد وافحص منطق الترتيب",
                                "elements[], duration_s?, draw_percent?"),
}
