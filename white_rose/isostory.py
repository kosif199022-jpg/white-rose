"""بوابة قصة المخطط الأيزومتري (film.isostory).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``isostory`` في القلم الحي (run171): عقد
قصة مخطط متحرك — ممثلون على أرضية أيزومترية
(أو مسطحة) بإسقاط محسوب (gx-gy)*cos30 و
(gx+gy)*sin30-height، وخطوات مرتبة تُبلّط المدة
رسائلها تسافر بين الممثلين بجانب سرد ومقاييس
مصدرية، وأنواع مخطط story وflowchart و
architecture وsankey مع وصولية من أول ممثل
وحفظ تدفق sankey عند العقد الوسيطة، وتخطيط
phone وchat وwide يجب أن تتسع له الأرضية
المسقطة، واحترام تقليل الحركة بخطوات ثابتة،
ومجسّات {t_s, expect_step} تُتحقق ضد الخطوة
المحسوبة، وتغطية تعليقات مقاسة. نموذج
Felix140/tritone مدروس منها (MIT per listing،
6 نجوم كما دوّن القلم؛ نص يدخل ومخططات
أيزومترية متحركة تخرج: ممثلون وخطوات ورسائل
مسافرة وسرد ومقاييس، flowchart وarchitecture
وsankey ثلاثي أو مسطح، مشغّل Back/Next وتقليل
حركة وتخطيط هاتف/محادثة وتضمين SVG SMIL؛ عقد
فقط، المضيف خارجًا) — لا مضيف ولا كود ولا نص
مضمّن، ولا يُدّعى أن تصيير المضيف أو كتابة
ملفاته شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث isostory وtritone في white_rose لم
يجد شيئًا): ``film.boardtable`` جدول لقطات
ستوري بورد، و``film.axisline`` اتجاه شاشة،
و``film.actlock`` قفل فصول مقطع مستودع؛ لا
شيء قبلها جمع إسقاطًا أيزومتريًا محسوبًا
ورسائل مسافرة ووصولية وحفظ sankey وملاءمة
تخطيط وتقليل حركة في بوابة واحدة.

- :func:`isostory_compile` تجميع العقد.
- :func:`isostory_at` حالة المخطط عند زمن.
- :func:`isostory_export_json_text` تصدير JSON.
- :func:`isostory_export_csv_text` تصدير CSV.
- :func:`isostory_png_bytes` ورقة أرضية PNG.
- :func:`isostory_svg_text` معينات SVG.
- :func:`isostory_chapters_text` تقرير مجمع
  بنوع الممثل markdown.
- :func:`isostory_manifest_text` بيان القصة.
- البوابة ``isostory_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, actors, steps, duration_s, diagram,
  view, layout, reduced_motion, flows, probes,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف tritone (MIT per listing، عقد
فقط) وتصييره وكتابة ملفات المضيف يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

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

CAPABILITY = "film.isostory"

ISOSTORY_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(Felix140/tritone, MIT per listing, 6 stars; text "
     "in, animated isometric diagrams out: actors on an "
     "isometric floor, steps and travelling messages, "
     "narration beside it, metrics; Mermaid flowchart / "
     "architecture / sankey drawn in 3D or flat; Back/"
     "Next player, reduced motion, phone/chat layout, "
     "SVG SMIL embed; house pattern contract-only, "
     "host outside, no code or text copied, and a "
     "claimed non-contract licence blocks)"),
    ("actors", "every actor is declared with id, label, "
     "kind (user/service/store/queue/external), grid "
     "gx/gy and height; the isometric projection "
     "(gx-gy)*cos30, (gx+gy)*sin30-height is computed "
     "for iso view and gx/gy for flat view; duplicate "
     "ids and two actors sharing one floor cell block, "
     "unlabelled actors warn"),
    ("steps", "steps are declared with id, label, order, "
     "start/end tiling the duration, from/to actors, a "
     "message and narration; overlaps, steps outside, "
     "unknown actors and a missing message block, gaps, "
     "out-of-order declaration and missing narration "
     "warn; a metric shown without its source warns"),
    ("messages", "each step's message travels from its "
     "source actor to its target actor over the step "
     "window; the travelled position at any time is "
     "computed in projected space and hashed, self-"
     "messages warn, and declared probes {t_s, "
     "expect_step} are verified against the computed "
     "step at that time"),
    ("diagram", "the diagram kind is story, flowchart, "
     "architecture or sankey; flowchart/architecture "
     "actors unreachable from the first actor through "
     "step edges block; sankey flows are declared "
     "from/to/value, negative flows block, and every "
     "intermediate node must conserve flow (in equals "
     "out within 1%) or it blocks"),
    ("access", "the player contract holds: view iso or "
     "flat, layout phone/chat/wide with the projected "
     "floor fitting the layout width, and reduced "
     "motion declared true forbids animated steps "
     "(they must be static); an overflowing floor or "
     "animated step under reduced motion blocks"),
    ("totals", "totals are measured: actors by kind, "
     "steps, messages, narration coverage, reachable "
     "actors, sankey in/out and imbalance, projected "
     "bounds and layout fit, probes passed, with "
     "caption coverage and reading speed measured and "
     "captions under half blocking; the per-step "
     "report, sheet, SVG, manifest and export JSON/CSV "
     "are compiled deterministically and hashed"),
)
ISOSTORY_STATUSES = ("completed", "failed")
ISOSTORY_MAX_ITEMS = 65536
ISOSTORY_ACTOR_KINDS = ("user", "service", "store",
                        "queue", "external")
ISOSTORY_DIAGRAMS = ("story", "flowchart",
                     "architecture", "sankey")
ISOSTORY_VIEWS = ("iso", "flat")
ISOSTORY_LAYOUTS = {"phone": 390, "chat": 640,
                    "wide": 1100}
ISOSTORY_MOTIONS = ("animated", "static")


def _isostory_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("isostory %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("isostory %s must be a number"
                         % what)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("isostory %s must be finite"
                         % what)
    return out


def _isostory_project(gx, gy, height, view):
    if view == "flat":
        return (round(gx, 6), round(gy, 6))
    return (round((gx - gy) * 0.8660254, 6),
            round((gx + gy) * 0.5 - height, 6))


def _isostory_state(actors, steps, t_s, view):
    """Computed diagram state at time t_s: the step
    containing it, its message travelling between the
    projected actor positions, progress and narration;
    hashed, deterministic."""
    import hashlib as _hashlib
    import json as _json
    by_id = {r["id"]: r for r in actors}
    ordered = sorted(steps, key=lambda r: r["start_s"])
    current = None
    for row in ordered:
        if row["start_s"] <= t_s < row["end_s"]:
            current = row
            break
    if current is None and ordered \
            and t_s == ordered[-1]["end_s"]:
        current = ordered[-1]
    progress = None
    pos = None
    if current is not None:
        span = max(current["end_s"]
                   - current["start_s"], 1e-9)
        progress = round(min(max(
            (t_s - current["start_s"]) / span, 0.0),
            1.0), 6)
        src = by_id.get(current["from"])
        dst = by_id.get(current["to"])
        if src is not None and dst is not None:
            pos = [round(src["px"] + (dst["px"]
                                      - src["px"])
                         * progress, 6),
                   round(src["py"] + (dst["py"]
                                      - src["py"])
                         * progress, 6)]
    state = {"t_s": round(t_s, 6),
             "step": current["id"] if current else None,
             "from": current["from"] if current else None,
             "to": current["to"] if current else None,
             "message": current["message"]
             if current else None,
             "narration": current["narration"]
             if current else None,
             "progress": progress, "pos": pos,
             "view": view}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def isostory_compile(title, actors, steps, duration_s,
                     diagram="story", view="iso",
                     layout="phone",
                     reduced_motion=False, flows=None,
                     probes=None, captions=None):
    """Compile an isometric diagram-story contract:
    actors placed on an isometric (or flat) floor with
    computed projection, ordered steps whose messages
    travel between actors beside narration and sourced
    metrics, flowchart/architecture reachability,
    sankey flow conservation, a phone/chat/wide layout
    the floor must fit, and reduced-motion honouring.
    Distinct from boardtable (shot table) and axisline
    (screen direction): this compiles the text-in
    animated-diagram story itself."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("isostory title required")
    duration = _isostory_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("isostory duration_s must be > 0")
    for name, value in (("actors", actors),
                        ("steps", steps),
                        ("flows", flows),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > ISOSTORY_MAX_ITEMS):
            raise ValueError("isostory %s must be a list"
                             % name)
    diagram = str(diagram or "").strip().lower()
    view = str(view or "").strip().lower()
    layout = str(layout or "").strip().lower()
    bad_format = []
    if diagram not in ISOSTORY_DIAGRAMS:
        bad_format.append("diagram")
    if view not in ISOSTORY_VIEWS:
        bad_format.append("view")
    if layout not in ISOSTORY_LAYOUTS:
        bad_format.append("layout")
    actor_rows, bad_actors = [], []
    cells = {}
    for item in actors or []:
        if not isinstance(item, dict):
            raise ValueError("isostory actor must be a dict")
        aid = str(item.get("id") or "")
        kind = str(item.get("kind") or "")
        gx = round(_isostory_num(item.get("gx"), "gx"), 6)
        gy = round(_isostory_num(item.get("gy"), "gy"), 6)
        height = round(_isostory_num(
            item.get("height", 0), "height"), 6)
        if not aid or kind not in ISOSTORY_ACTOR_KINDS \
                or height < 0:
            bad_actors.append(aid or "?")
        cells.setdefault((gx, gy), []).append(aid or "?")
        px, py = _isostory_project(gx, gy, height, view)
        actor_rows.append({
            "id": aid,
            "label": str(item.get("label") or ""),
            "kind": kind, "gx": gx, "gy": gy,
            "height": height, "px": px, "py": py})
    actor_ids = [r["id"] for r in actor_rows if r["id"]]
    actor_set = set(actor_ids)
    shared_cells = sorted(
        "%s,%s:%s" % (gx, gy, "/".join(ids))
        for (gx, gy), ids in cells.items()
        if len(ids) > 1)
    step_rows, bad_steps, outside = [], [], []
    unknown_ref, no_message = [], []
    no_narration, self_message = [], []
    metric_unsourced, animated = [], []
    for item in steps or []:
        if not isinstance(item, dict):
            raise ValueError("isostory step must be a dict")
        sid = str(item.get("id") or "")
        start = round(_isostory_num(
            item.get("start_s"), "start_s"), 6)
        end = round(_isostory_num(
            item.get("end_s"), "end_s"), 6)
        order = item.get("order")
        motion = str(item.get("motion")
                     or "animated").strip().lower()
        src = str(item.get("from") or "")
        dst = str(item.get("to") or "")
        message = str(item.get("message") or "").strip()
        narration = str(
            item.get("narration") or "").strip()
        metric = str(item.get("metric") or "").strip()
        metric_source = str(
            item.get("metric_source") or "").strip()
        if not sid or end <= start \
                or motion not in ISOSTORY_MOTIONS \
                or not isinstance(order, int) \
                or isinstance(order, bool):
            bad_steps.append(sid or "?")
        if start < 0 or end > duration:
            outside.append(sid or "?")
        if src not in actor_set or dst not in actor_set:
            unknown_ref.append(sid or "?")
        if not message:
            no_message.append(sid or "?")
        if not narration:
            no_narration.append(sid or "?")
        if src and src == dst:
            self_message.append(sid or "?")
        if metric and not metric_source:
            metric_unsourced.append(sid or "?")
        if motion == "animated":
            animated.append(sid or "?")
        step_rows.append({
            "id": sid,
            "label": str(item.get("label") or ""),
            "order": order if isinstance(order, int)
            and not isinstance(order, bool) else -1,
            "start_s": start, "end_s": end,
            "from": src, "to": dst, "message": message,
            "narration": narration, "metric": metric,
            "metric_source": metric_source,
            "motion": motion})
    ordered = sorted(step_rows,
                     key=lambda r: r["start_s"])
    starts = [r["start_s"] for r in step_rows]
    unsorted = starts != sorted(starts)
    orders = [r["order"] for r in ordered]
    order_break = orders != sorted(orders)
    overlaps, gaps = [], []
    for a, b in zip(ordered, ordered[1:]):
        if b["start_s"] < a["end_s"]:
            overlaps.append("%s/%s" % (a["id"], b["id"]))
        elif b["start_s"] > a["end_s"]:
            gaps.append("%s->%s" % (a["id"], b["id"]))
    if ordered and ordered[0]["start_s"] > 0:
        gaps.append("start")
    if ordered and ordered[-1]["end_s"] < duration:
        gaps.append("end")
    # reachability through step edges from first actor
    edges = {}
    for row in step_rows:
        if row["from"] in actor_set \
                and row["to"] in actor_set:
            edges.setdefault(row["from"],
                             set()).add(row["to"])
    reachable = set()
    if actor_rows:
        stack = [actor_rows[0]["id"]]
        while stack:
            node = stack.pop()
            if node in reachable:
                continue
            reachable.add(node)
            stack.extend(edges.get(node, ()))
    unreachable = sorted(actor_set - reachable) \
        if diagram in ("flowchart", "architecture") \
        else []
    flow_rows, bad_flows = [], []
    flow_in, flow_out = {}, {}
    for item in flows or []:
        if not isinstance(item, dict):
            raise ValueError("isostory flow must be a dict")
        src = str(item.get("from") or "")
        dst = str(item.get("to") or "")
        value = round(_isostory_num(
            item.get("value"), "flow value"), 6)
        if src not in actor_set or dst not in actor_set \
                or value < 0:
            bad_flows.append("%s->%s" % (src, dst))
        flow_out[src] = flow_out.get(src, 0.0) + value
        flow_in[dst] = flow_in.get(dst, 0.0) + value
        flow_rows.append({"from": src, "to": dst,
                          "value": value})
    imbalanced = []
    if diagram == "sankey":
        for node in sorted(actor_set):
            fin = flow_in.get(node, 0.0)
            fout = flow_out.get(node, 0.0)
            if fin > 0 and fout > 0 and abs(fin - fout) \
                    > 0.01 * max(fin, fout):
                imbalanced.append(
                    "%s:%s!=%s" % (node, fin, fout))
    sankey_missing = diagram == "sankey" and not flow_rows
    # projected bounds + layout fit (tile = 64px/unit)
    if actor_rows:
        min_px = min(r["px"] for r in actor_rows)
        max_px = max(r["px"] for r in actor_rows)
        min_py = min(r["py"] for r in actor_rows)
        max_py = max(r["py"] for r in actor_rows)
    else:
        min_px = max_px = min_py = max_py = 0.0
    floor_w = round((max_px - min_px + 1.0) * 64.0, 3)
    floor_h = round((max_py - min_py + 1.0) * 64.0, 3)
    layout_w = ISOSTORY_LAYOUTS.get(layout, 0)
    layout_overflow = bool(actor_rows
                           and floor_w > layout_w)
    reduced_breach = animated if reduced_motion else []

    def _dups(values):
        seen = {}
        for value in values:
            if value or value == 0:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items()
                      if v > 1)

    duplicate_actors = _dups(actor_ids)
    duplicate_steps = _dups(
        [r["id"] for r in step_rows if r["id"]])
    duplicate_orders = _dups(
        [r["order"] for r in step_rows
         if r["order"] >= 0])
    labels = {}
    for row in actor_rows:
        if row["label"]:
            labels.setdefault(row["label"].lower(),
                              []).append(row["id"])
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    step_set = {r["id"] for r in step_rows if r["id"]}
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "isostory probe must be a dict")
        t_s = round(_isostory_num(probe.get("t_s"),
                                  "probe t_s"), 6)
        expect = str(probe.get("expect_step") or "")
        row = {"t_s": t_s, "expect_step": expect,
               "passed": False, "step": None}
        if expect not in step_set:
            probe_unknown.append(expect or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (expect, t_s))
        else:
            state = _isostory_state(actor_rows, step_rows,
                                    t_s, view)
            row["step"] = state["step"]
            row["passed"] = state["step"] == expect
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s" % (expect, t_s))
        probe_rows.append(row)
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _isostory_num(scene.get("start_s"),
                              "caption start_s")
        end = _isostory_num(scene.get("end_s"),
                            "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        caption_rows.append({"start_s": round(start, 6),
                             "end_s": round(end, 6),
                             "text": text})
        cspans.append((max(start, 0.0),
                       min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(text.split()) / (end - start) > 4:
            fast_captions.append(text[:24])

    def _union(spans):
        covered_s, cur = 0.0, None
        for start, end in sorted(spans):
            if end <= start:
                continue
            if cur is None or start > cur[1]:
                if cur is not None:
                    covered_s += cur[1] - cur[0]
                cur = [start, end]
            else:
                cur[1] = max(cur[1], end)
        if cur is not None:
            covered_s += cur[1] - cur[0]
        return covered_s

    covered = _union([(r["start_s"], r["end_s"])
                      for r in step_rows])
    probes_passed = sum(1 for r in probe_rows
                        if r["passed"])
    out = {
        "title": str(title),
        "duration_s": round(duration, 6),
        "diagram": diagram, "view": view,
        "layout": layout,
        "reduced_motion": bool(reduced_motion),
        "actors": actor_rows, "steps": step_rows,
        "flows": flow_rows, "probes": probe_rows,
        "captions": caption_rows,
        "stats": {
            "actors": len(actor_rows),
            "kind_mix": {k: sum(
                1 for r in actor_rows if r["kind"] == k)
                for k in ISOSTORY_ACTOR_KINDS},
            "steps": len(step_rows),
            "messages": len(step_rows)
            - len(no_message),
            "narration": len(step_rows)
            - len(no_narration),
            "coverage": round(covered / duration, 6),
            "overlaps": overlaps, "gaps": gaps,
            "reachable": len(reachable & actor_set),
            "unreachable": unreachable,
            "flows": len(flow_rows),
            "flow_total": round(sum(
                r["value"] for r in flow_rows), 6),
            "imbalanced": imbalanced,
            "sankey_missing": sankey_missing,
            "floor_w": floor_w, "floor_h": floor_h,
            "layout_w": layout_w,
            "layout_overflow": layout_overflow,
            "reduced_breach": reduced_breach,
            "bad_format": bad_format,
            "bad_actors": sorted(set(bad_actors)),
            "bad_steps": sorted(set(bad_steps)),
            "bad_flows": sorted(set(bad_flows)),
            "shared_cells": shared_cells,
            "outside": sorted(set(outside)),
            "unknown_ref": sorted(set(unknown_ref)),
            "no_message": no_message,
            "no_narration": no_narration,
            "self_message": self_message,
            "metric_unsourced": metric_unsourced,
            "duplicate_actors": duplicate_actors,
            "duplicate_steps": duplicate_steps,
            "duplicate_orders": duplicate_orders,
            "order_break": order_break,
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(set(probe_unknown)),
            "probe_outside": probe_outside,
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in actor_rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "unsorted": unsorted,
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_actors": not actor_rows,
            "no_steps": not step_rows,
            "ship_ready": bool(
                actor_rows and step_rows
                and not bad_format and not bad_actors
                and not bad_steps and not bad_flows
                and not shared_cells and not outside
                and not unknown_ref and not no_message
                and not duplicate_actors
                and not duplicate_steps
                and not duplicate_orders
                and not order_break and not overlaps
                and not unreachable and not imbalanced
                and not sankey_missing
                and not layout_overflow
                and not reduced_breach
                and not probe_mismatches
                and not probe_unknown
                and not probe_outside
                and not timeline_outside)}}
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def isostory_at(title, actors, steps, duration_s, t_s,
                **kwargs):
    """Computed diagram state at time t_s: current
    step, travelling message position in projected
    space, progress and narration, hashed; times
    outside the duration are refused."""
    req = isostory_compile(title, actors, steps,
                           duration_s, **kwargs)
    t_n = _isostory_num(t_s, "t_s")
    if not 0 <= t_n <= req["duration_s"]:
        raise ValueError("t_s %r outside [0, %s]"
                         % (t_s, req["duration_s"]))
    state = _isostory_state(req["actors"], req["steps"],
                            t_n, req["view"])
    state["title"] = req["title"]
    state["summary"] = {
        "actors": req["stats"]["actors"],
        "steps": req["stats"]["steps"],
        "reachable": req["stats"]["reachable"],
        "probes_passed": sum(
            1 for r in req["probes"] if r["passed"]),
        "ship_ready": req["stats"]["ship_ready"]}
    return state


def isostory_export_json_text(title, actors, steps,
                              duration_s, **kwargs):
    """Isostory export as JSON text, steps grouped by
    motion plus every actor, step, flow and probe."""
    import json as _json
    req = isostory_compile(title, actors, steps,
                           duration_s, **kwargs)
    st = req["stats"]
    grouped = {m: [dict(r) for r in req["steps"]
                   if r["motion"] == m]
               for m in ISOSTORY_MOTIONS}
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "diagram": req["diagram"],
               "view": req["view"],
               "layout": req["layout"],
               "reduced_motion": req["reduced_motion"],
               "actors": st["actors"],
               "kind_mix": st["kind_mix"],
               "steps": st["steps"],
               "messages": st["messages"],
               "narration": st["narration"],
               "reachable": st["reachable"],
               "flows": st["flows"],
               "flow_total": st["flow_total"],
               "floor_w": st["floor_w"],
               "layout_w": st["layout_w"],
               "coverage": st["coverage"],
               "probes": len(req["probes"]),
               "probes_passed": sum(
                   1 for r in req["probes"]
                   if r["passed"]),
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_motion": grouped,
               "actor_rows": req["actors"],
               "step_rows": req["steps"],
               "flow_rows": req["flows"],
               "probe_rows": req["probes"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def isostory_export_csv_text(title, actors, steps,
                             duration_s, **kwargs):
    """One row per step as CSV, plus a totals row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(isostory_export_json_text(
        title, actors, steps, duration_s, **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["step", "label", "order", "from",
                     "to", "start_s", "end_s",
                     "message", "motion"])
    for row in payload["step_rows"]:
        writer.writerow([row["id"], row["label"],
                         row["order"], row["from"],
                         row["to"], row["start_s"],
                         row["end_s"], row["message"],
                         row["motion"]])
    writer.writerow(["total", payload["diagram"],
                     payload["steps"],
                     payload["actors"],
                     payload["reachable"],
                     payload["flows"],
                     payload["flow_total"],
                     payload["coverage"],
                     payload["probes_passed"]])
    return buffer.getvalue()


def isostory_chapters_text(title, actors, steps,
                           duration_s, **kwargs):
    """Per-step report markdown: one heading per actor
    kind present, one line per step with its message
    and narration, then every probe verdict."""
    req = isostory_compile(title, actors, steps,
                           duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# isostory %s %.3fs %s %s %s"
                % (req["title"], req["duration_s"],
                   req["diagram"], req["view"],
                   req["layout"])]
    for kind in ISOSTORY_ACTOR_KINDS:
        kind_actors = [a for a in req["actors"]
                       if a["kind"] == kind]
        if not kind_actors:
            continue
        out_rows.append("## kind %s (%d actors)"
                        % (kind, len(kind_actors)))
        for actor in kind_actors:
            out_rows.append(
                "- %s %s grid %.1f,%.1f iso %.2f,%.2f"
                % (actor["id"], actor["label"],
                   actor["gx"], actor["gy"],
                   actor["px"], actor["py"]))
    for step in sorted(req["steps"],
                       key=lambda r: r["order"]):
        out_rows.append(
            "step %d %s %s->%s %.1f-%.1fs %s | %s"
            % (step["order"], step["id"], step["from"],
               step["to"], step["start_s"],
               step["end_s"], step["message"],
               step["narration"]))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%.3f step %s passed %s"
            % (probe["expect_step"], probe["t_s"],
               probe["step"], probe["passed"]))
    out_rows.append(
        "actors %d steps %d reachable %d flows %d "
        "coverage %.0f%% captions %.0f%%"
        % (st["actors"], st["steps"], st["reachable"],
           st["flows"], 100 * st["coverage"],
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def isostory_manifest_text(title, actors, steps,
                           duration_s, **kwargs):
    """Isostory manifest with every actor/step/flow/
    probe row."""
    req = isostory_compile(title, actors, steps,
                           duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# isostory %s %.3fs %s %s %s "
                "actors %d steps %d reachable %d "
                "flows %d floor %.0f/%d ship %s "
                "captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   req["diagram"], req["view"],
                   req["layout"], st["actors"],
                   st["steps"], st["reachable"],
                   st["flows"], st["floor_w"],
                   st["layout_w"], st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for actor in req["actors"]:
        out_rows.append(
            "actor %s %s %s grid %.2f,%.2f h %.2f "
            "proj %.3f,%.3f"
            % (actor["id"], actor["label"],
               actor["kind"], actor["gx"], actor["gy"],
               actor["height"], actor["px"],
               actor["py"]))
    for step in req["steps"]:
        out_rows.append(
            "step %s order %d %s->%s %.3f-%.3f %s %s"
            % (step["id"], step["order"], step["from"],
               step["to"], step["start_s"],
               step["end_s"], step["message"],
               step["motion"]))
    for flow in req["flows"]:
        out_rows.append(
            "flow %s->%s %.3f"
            % (flow["from"], flow["to"], flow["value"]))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%.3f passed %s"
            % (probe["expect_step"], probe["t_s"],
               probe["passed"]))
    return "\n".join(out_rows) + "\n"


def isostory_png_bytes(title, actors, steps, duration_s,
                       **kwargs):
    """Isometric floor sheet: actor diamonds at their
    projected positions, step message arrows, and the
    computed travelling message at the middle time."""
    import io as _io
    from PIL import Image, ImageDraw
    req = isostory_compile(title, actors, steps,
                           duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "isostory %s: %d actors %d steps %s %s "
              "ship %s"
              % (req["title"], st["actors"],
                 st["steps"], req["diagram"],
                 req["view"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "reachable %d flows %d floor %.0f/%d "
              "layout %s reduced %s"
              % (st["reachable"], st["flows"],
                 st["floor_w"], st["layout_w"],
                 req["layout"], req["reduced_motion"]),
              fill=(200, 210, 230))
    colours = {"user": (233, 196, 106),
               "service": (53, 165, 140),
               "store": (120, 170, 240),
               "queue": (240, 150, 90),
               "external": (190, 140, 230)}
    if req["actors"]:
        min_px = min(r["px"] for r in req["actors"])
        max_px = max(r["px"] for r in req["actors"])
        min_py = min(r["py"] for r in req["actors"])
        max_py = max(r["py"] for r in req["actors"])
    else:
        min_px = max_px = min_py = max_py = 0.0
    span_x = max(max_px - min_px, 1e-9)
    span_y = max(max_py - min_py, 1e-9)

    def place(px, py):
        return (90.0 + 920.0 * (px - min_px) / span_x
                if span_x > 1e-8 else 550.0,
                130.0 + 300.0 * (py - min_py) / span_y
                if span_y > 1e-8 else 280.0)

    by_id = {r["id"]: r for r in req["actors"]}
    for index, step in enumerate(req["steps"]):
        src = by_id.get(step["from"])
        dst = by_id.get(step["to"])
        if src is None or dst is None:
            continue
        x1, y1 = place(src["px"], src["py"])
        x2, y2 = place(dst["px"], dst["py"])
        draw.line([x1, y1, x2, y2],
                  fill=(120, 130, 160), width=2)
        frac = 0.35 + 0.15 * (index % 3)
        draw.text((x1 + (x2 - x1) * frac,
                   y1 + (y2 - y1) * frac - 14),
                  step["message"][:28],
                  fill=(180, 190, 210))
    for row in req["actors"]:
        x, y = place(row["px"], row["py"])
        draw.polygon([(x, y - 26), (x + 44, y),
                      (x, y + 26), (x - 44, y)],
                     fill=colours.get(
                         row["kind"], (160, 160, 170)))
        draw.text((x - 30, y - 6),
                  "%s %s" % (row["id"], row["kind"]),
                  fill=(20, 20, 28))
        draw.text((x - 30, y + 30), row["label"][:18],
                  fill=(200, 210, 230))
    mid = req["duration_s"] / 2.0
    state = _isostory_state(req["actors"], req["steps"],
                            mid, req["view"])
    if state["pos"] is not None:
        x, y = place(state["pos"][0], state["pos"][1])
        draw.ellipse([x - 7, y - 7, x + 7, y + 7],
                     fill=(240, 240, 245))
    notes = ["t %.2fs step %s %s->%s progress %s "
             "captions %.0f%%"
             % (mid, state["step"], state["from"],
                state["to"], state["progress"],
                100 * st["caption_coverage"]),
             "diagram %s view %s layout %s sha %s"
             % (req["diagram"], req["view"],
                req["layout"], req["sha256"][:16])]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def isostory_svg_text(title, actors, steps, duration_s,
                      **kwargs):
    """Actors as projected diamonds with message
    arrows as SVG (SMIL-ready embed contract)."""
    req = isostory_compile(title, actors, steps,
                           duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    colours = {"user": "#e9c46a", "service": "#35a58c",
               "store": "#78aaf0", "queue": "#f0965a",
               "external": "#be8ce6"}
    if req["actors"]:
        min_px = min(r["px"] for r in req["actors"])
        max_px = max(r["px"] for r in req["actors"])
        min_py = min(r["py"] for r in req["actors"])
        max_py = max(r["py"] for r in req["actors"])
    else:
        min_px = max_px = min_py = max_py = 0.0
    span_x = max(max_px - min_px, 1e-9)
    span_y = max(max_py - min_py, 1e-9)

    def place(px, py):
        return (90.0 + 920.0 * (px - min_px) / span_x
                if span_x > 1e-8 else 550.0,
                70.0 + 260.0 * (py - min_py) / span_y
                if span_y > 1e-8 else 200.0)

    by_id = {r["id"]: r for r in req["actors"]}
    for step in req["steps"]:
        src = by_id.get(step["from"])
        dst = by_id.get(step["to"])
        if src is None or dst is None:
            continue
        x1, y1 = place(src["px"], src["py"])
        x2, y2 = place(dst["px"], dst["py"])
        out.append(
            '<line id="step-%s" x1="%.0f" y1="%.0f" '
            'x2="%.0f" y2="%.0f" stroke="#7882a0" '
            'stroke-width="2"/>'
            % (step["id"], x1, y1, x2, y2))
    for row in req["actors"]:
        x, y = place(row["px"], row["py"])
        out.append(
            '<polygon id="actor-%s" points="%.0f,%.0f '
            '%.0f,%.0f %.0f,%.0f %.0f,%.0f" '
            'fill="%s"/>'
            % (row["id"], x, y - 26, x + 44, y,
               x, y + 26, x - 44, y,
               colours.get(row["kind"], "#a0a0aa")))
        out.append(
            '<text x="%.0f" y="%.0f" fill="#14141c" '
            'font-size="12">%s %s</text>'
            % (x - 30, y + 4, row["id"], row["kind"]))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">isostory %s: %d actors, '
        '%d steps, reachable %d, flows %d</text>'
        % (req["title"], req["stats"]["actors"],
           req["stats"]["steps"],
           req["stats"]["reachable"],
           req["stats"]["flows"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _isostory_kwargs(d):
    return {"diagram": d.get("diagram", "story"),
            "view": d.get("view", "iso"),
            "layout": d.get("layout", "phone"),
            "reduced_motion": d.get(
                "reduced_motion", False),
            "flows": d.get("flows"),
            "probes": d.get("probes"),
            "captions": d.get("captions")}


def _isostory_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("isostory-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("isostory-licence", "error",
            "licence %r is not contract-only "
            "(Felix140/tritone, MIT per listing, "
            "isometric diagram-story contract; house "
            "pattern contract-only, host outside, no "
            "code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = isostory_compile(
            d.get("title"), d.get("actors"),
            d.get("steps"), d.get("duration_s"),
            **_isostory_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("isostory-invalid-input", "error", str(exc),
            "declare a diagram the compiler can hold",
            "actors")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"actors": st["actors"],
                 "steps": st["steps"],
                 "reachable": st["reachable"],
                 "flows": st["flows"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_actors"] or st["no_steps"]:
            add("isostory-empty", "error",
                "actors and steps must be declared",
                "declare the floor and the story",
                "actors")
        if st["bad_format"]:
            add("isostory-format", "error",
                "declared diagram/view/layout %s is "
                "not sane" % (st["bad_format"],),
                "story|flowchart|architecture|sankey, "
                "iso|flat, phone|chat|wide", "diagram")
        if st["duplicate_actors"] \
                or st["duplicate_steps"] \
                or st["duplicate_orders"]:
            add("isostory-duplicate-id", "error",
                "duplicate actor/step/order %s %s %s"
                % (st["duplicate_actors"],
                   st["duplicate_steps"],
                   st["duplicate_orders"]),
                "one id and order per row", "actors")
        if st["bad_actors"] or st["bad_steps"] \
                or st["bad_flows"]:
            add("isostory-bad-input", "error",
                "bad actor/step/flow %s %s %s"
                % (st["bad_actors"], st["bad_steps"],
                   st["bad_flows"]),
                "known kinds, start<end, non-negative "
                "flows on every row", "actors")
        if st["shared_cells"]:
            add("isostory-shared-cell", "error",
                "actors share a floor cell: %s"
                % (st["shared_cells"],),
                "one actor per floor cell", "actors")
        if st["outside"]:
            add("isostory-outside", "error",
                "step outside the %.3fs piece: %s"
                % (proof["duration_s"], st["outside"]),
                "keep steps inside the duration",
                "steps")
        if st["overlaps"]:
            add("isostory-overlap", "error",
                "steps overlap: %s" % (st["overlaps"],),
                "tile steps without overlap", "steps")
        if st["order_break"]:
            add("isostory-order", "error",
                "step order breaks time order",
                "order steps as they play", "steps")
        if st["unknown_ref"]:
            add("isostory-unknown-ref", "error",
                "step bound to unknown actor: %s"
                % (st["unknown_ref"],),
                "bind steps to declared actors",
                "steps")
        if st["no_message"]:
            add("isostory-no-message", "error",
                "step(s) with no travelling message %s"
                % (st["no_message"],),
                "every step sends a message", "steps")
        if st["unreachable"]:
            add("isostory-unreachable", "error",
                "actor(s) unreachable in the diagram: %s"
                % (st["unreachable"],),
                "connect every actor through steps",
                "diagram")
        if st["imbalanced"] or st["sankey_missing"]:
            add("isostory-sankey", "error",
                "sankey flow not conserved %s missing %s"
                % (st["imbalanced"],
                   st["sankey_missing"]),
                "declare flows; in equals out at "
                "intermediate nodes", "diagram")
        if st["layout_overflow"]:
            add("isostory-layout", "error",
                "projected floor %.0fpx overflows the "
                "%s layout %dpx"
                % (st["floor_w"], proof["layout"],
                   st["layout_w"]),
                "spread less or pick a wider layout",
                "access")
        if st["reduced_breach"]:
            add("isostory-reduced-motion", "error",
                "animated step(s) under reduced "
                "motion: %s" % (st["reduced_breach"],),
                "make steps static when reduced "
                "motion is declared", "access")
        if st["probe_unknown"] or st["probe_outside"]:
            add("isostory-unknown-probe", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared steps inside the "
                "duration only", "messages")
        if st["probe_mismatches"]:
            add("isostory-probe-mismatch", "error",
                "probe(s) whose computed step differs "
                "from the declared expectation: %s"
                % (st["probe_mismatches"],),
                "fix the step windows or the probe; "
                "evaluation is deterministic",
                "messages")
        if st["timeline_outside"]:
            add("isostory-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the "
                "duration", "totals")
        if st["caption_coverage"] < 0.5:
            add("isostory-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "totals")
        if st["unlabelled"]:
            add("isostory-unlabelled", "warning",
                "unlabelled actor(s) %s"
                % (st["unlabelled"],),
                "label every actor", "actors")
        if st["duplicate_label_text"]:
            add("isostory-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per actor", "actors")
        if st["unsorted"]:
            add("isostory-unsorted", "warning",
                "steps not declared in time order",
                "declare steps sorted by start_s",
                "steps")
        if st["gaps"]:
            add("isostory-gap", "warning",
                "step tiling gaps: %s" % (st["gaps"],),
                "tile the whole duration", "steps")
        if st["no_narration"]:
            add("isostory-no-narration", "warning",
                "step(s) with no narration %s"
                % (st["no_narration"],),
                "narrate beside every step", "steps")
        if st["self_message"]:
            add("isostory-self-message", "warning",
                "step(s) messaging themselves %s"
                % (st["self_message"],),
                "send messages between actors",
                "messages")
        if st["metric_unsourced"]:
            add("isostory-metric-unsourced", "warning",
                "metric shown without source on %s"
                % (st["metric_unsourced"],),
                "declare where each metric came from",
                "steps")
        if st["fast_captions"]:
            add("isostory-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("isostory-rendered-mismatch", "error",
                    "rendered isostory compile differs "
                    "from isostory_compile output",
                    "ship isostory_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ISOSTORY_STATUSES:
        add("isostory-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("isostory-output-failed", "error",
            "isostory marked failed",
            "recompile the diagram; do not ship",
            "declared")
    return findings, complete, verified, facts


def _isostory_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'isostory', raw, accepted, errors_first=True)


def _isostory_evaluate(d):
    return _gate_evaluate(_isostory_raw_findings,
                          _isostory_apply_accepted, d)


def _isostory_normalise(d):
    return _gate_normalise(
        d, 'isostory',
        ('board', 'licence', 'title', 'actors',
         'steps', 'duration_s'),
        _isostory_kwargs)


def isostory_plan(d):
    """Plan the isostory gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "actors", "steps", "duration_s", "diagram",
    "view", "layout", "reduced_motion", "flows",
    "probes", "captions",
    "rendered": <isostory_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("isostory", _isostory_normalise,
                      _isostory_evaluate, d)


def isostory_check(plan):
    """Validate a :func:`isostory_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("isostory", "an",
                       _isostory_evaluate,
                       isostory_coverage, plan)


def isostory_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(isostory_check, isostory_text,
                        plan)


def isostory_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("isostory", isostory_check, plan)


def isostory_coverage():
    """The seven isostory guarantees, all enforced,
    plus honest pipeline coverage: White Rose compiles
    and evaluates the declared isometric diagram-story
    contract itself (computed projection, travelling
    messages, narration, reachability, sankey
    conservation, layout fit, reduced motion, probes,
    caption coverage); the tritone host (MIT per
    listing, contract only), its rendering and host
    file write stay outside."""
    return _gate_coverage(
        ISOSTORY_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('actors', 'covered',
          'projection, one actor per cell'),
         ('steps', 'covered',
          'tiling, message, narration, metric'),
         ('messages', 'covered',
          'travel position, probes'),
         ('diagram', 'covered',
          'reachability, sankey conservation'),
         ('access', 'covered',
          'layout fit, reduced motion'),
         ('totals', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حكم film.isostory على حزمة معلنة.

    بحمولة فيها title وactors وsteps وduration_s
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "isostory needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("actors") is None \
                or bundle.get("steps") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "isostory needs rendered, or "
                "title+actors+steps+duration_s")
        bundle["rendered"] = isostory_compile(
            bundle["title"], bundle["actors"],
            bundle["steps"], bundle["duration_s"],
            **_isostory_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = isostory_report(isostory_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قصة المخطط الأيزومتري: ممثلون على "
        "أرضية أيزومترية أو مسطحة بإسقاط محسوب "
        "وخطوات مرتبة رسائلها تسافر بين الممثلين "
        "بجانب سرد ومقاييس مصدرية، ومخطط story أو "
        "flowchart أو architecture أو sankey مع "
        "وصولية من أول ممثل وحفظ تدفق عند العقد "
        "الوسيطة، وتخطيط phone أو chat أو wide "
        "تتسع له الأرضية واحترام تقليل الحركة "
        "ومجسّات خطوة عند زمن تُتحقق ضد المحسوب، "
        "وورقة أرضية PNG ومعينات SVG وتقرير مجمع "
        "بالنوع وبيان وتصدير JSON وCSV قبل الشحن "
        "(isostory isometric diagram story actors "
        "floor projection steps travelling message "
        "narration flowchart architecture sankey "
        "reachable conservation layout reduced "
        "motion probe ship auditable)",
        "board{name}, licence, title, actors, "
        "steps, duration_s, diagram?, view?, "
        "layout?, reduced_motion?, flows?, "
        "probes?, captions?, rendered? | "
        "title+actors+steps+duration_s, accepted?"),
}
