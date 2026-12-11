"""بوابة مكدّس التراجع في قصّ التخطي
(film.undostack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``undostack`` في القلم الحي (run 113):
الوحدة هنا هي عملية التحرير المعلنة نفسها —
عمليات بمعرّف ونوع وامتداد وعنوان (قصّ وتخطٍّ
وتشذيب وتقسيم ودمج ونقل) تُعاد تشغيلها بترتيب
سجلّ معلن عبر نموذج مكدّس تراجع/إعادة: التراجع
يستعيد الخط الزمني السابق بالضبط، والإعادة
تطبّق من جديد، وتطبيق عملية جديدة بعد التراجع
يمسح مكدّس الإعادة (يُعدّ ويُسمّى)، والتراجع أو
الإعادة على مكدّس فارغ يُرفضان ويُعدّان، وقائمة
قرارات التحرير النهائية تربط المصدر الباقي
بالخرج، وزمنا المصدر والخرج يبحث كلٌّ منهما عن
الآخر عبر القائمة، والتعليقات تُعاد خريطتها إلى
زمن الخرج فما وقع داخل ساقط يسقط وما امتدّ عبره
يُقصّ وكلاهما يُعدّ، وتغطية التعليقات وسرعة
القراءة تُقاس، وورقة PNG وخريطة SVG وفصول
وبيان تُجمَّع حتميًا وتُهشَّم. نموذج ScreenGlow
مدروس منها (ترخيصه غير موثّق كما دوّنه القلم؛
المضيف نفسه غير مضمّن ولا أي رندر MP4) — عقد
فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.silencecut`` و``film.talkingcut`` قصّ
تصنيفي بمرور واحد (صمت/كلام)، و``film.tracklay``
يضع مسارات، و``film.retake`` يلحم أخذات صوتية
مقابل نص؛ لا شيء قبلها أعاد تشغيل عمليات تحرير
معلنة عبر مكدّس تراجع/إعادة: قصّ وتخطٍّ وتشذيب
وتقسيم ودمج ونقل، مع استعادة دقيقة ومسح إعادة
معدود ورفض المكدّس الفارغ.

- :func:`undostack_compile` إعادة تشغيل العمليات
  والسجلّ وبناء قائمة القرارات وقياسها.
- :func:`undostack_at` زمن المصدر/الخرج عبر القائمة.
- :func:`undostack_png_bytes` ورقة اتصال PNG.
- :func:`undostack_svg_text` خريطة العمليات
  والساقط والباقي SVG.
- :func:`undostack_chapters_text` فصول المقاطع الباقية.
- :func:`undostack_manifest_text` بيان القصّ والمكدّس.
- البوابة ``undostack_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, ops, duration_s, fps, history, captions,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف ScreenGlow وأي رندر MP4 يبقون
خارجًا، والعمليات والسجلّ معلنة فقط (لا تحرير
تفاعلي هنا)؛ البوابة تعيد التشغيل وتربط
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

CAPABILITY = "film.undostack"

UNDOSTACK_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (ScreenGlow licence unverified; "
     "recorder host stays outside, no code copied)"),
    ("tracked", "edit operations carry id, kind, "
     "span and label; unlabelled, outside, "
     "duplicate-id, out-of-order and duplicate-start "
     "operations named"),
    ("edited", "cut/skip remove a span, trim keeps "
     "only a span, split divides a segment, merge "
     "joins segments across a span, move reinserts "
     "a span at an output position; the final edit "
     "decision list maps kept source to output"),
    ("stacked", "declared history actions replay "
     "deterministically: undo restores the exact "
     "prior timeline, redo reapplies, applying a "
     "new operation after undo clears the redo "
     "stack (counted and named), undo/redo on an "
     "empty stack are refused and counted"),
    ("remapped", "source and output time look up "
     "each other through the final edit list; a "
     "source time inside a drop names the drop and "
     "its reason, out-of-range times refused"),
    ("captioned", "captions remap into output time "
     "through the final edit list; captions inside "
     "drops drop and straddling captions clamp, "
     "both counted; output caption coverage and "
     "reading speed measured"),
    ("rendered", "contact sheet, SVG map, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
UNDOSTACK_STATUSES = ("completed", "failed")
UNDOSTACK_MAX_OPS = 65536
UNDOSTACK_KINDS = ("cut", "skip", "trim", "split",
                   "merge", "move")
UNDOSTACK_ACTIONS = ("apply", "undo", "redo")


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


def _parse_ops(ops, duration):
    if ops is None:
        ops = []
    if not isinstance(ops, (list, tuple)):
        raise ValueError("ops must be a list")
    if len(ops) > UNDOSTACK_MAX_OPS:
        raise ValueError("too many ops")
    parsed, by_id, duplicate_ids = [], {}, []
    starts, duplicate_starts, out_of_order = set(), 0, 0
    prev_start = None
    for index, raw in enumerate(ops):
        if not isinstance(raw, dict):
            raise ValueError("op must be a dict")
        oid = str(raw.get("id")
                  or "op-%d" % (index + 1)).strip()
        if oid in by_id:
            duplicate_ids.append(oid)
        start = _num(raw.get("start_s",
                             raw.get("start")), "start_s")
        end_raw = raw.get("end_s", raw.get("end"))
        kind = str(raw.get("kind") or "cut").strip().lower()
        if kind not in UNDOSTACK_KINDS:
            raise ValueError("unknown op kind %r" % kind)
        end = start if end_raw is None and kind == "split" \
            else _num(end_raw, "end_s")
        if kind == "split":
            if end < start:
                raise ValueError("split span invalid")
        elif end <= start:
            raise ValueError("op span invalid")
        to_raw = raw.get("to_s")
        to_s = None if to_raw is None else _num(
            to_raw, "to_s")
        if kind == "move" and to_s is None:
            raise ValueError("move op needs to_s")
        if prev_start is not None and start < prev_start:
            out_of_order += 1
        prev_start = start
        if round(start, 6) in starts:
            duplicate_starts += 1
        starts.add(round(start, 6))
        op = {"id": oid, "kind": kind,
              "label": str(raw.get("label") or "").strip(),
              "start_s": round(start, 6),
              "end_s": round(end, 6),
              "to_s": None if to_s is None
              else round(to_s, 6),
              "outside": start < 0 or end > duration}
        parsed.append(op)
        by_id.setdefault(oid, op)
    return parsed, by_id, duplicate_ids, \
        duplicate_starts, out_of_order


def _timeline_snapshot(state):
    return [(round(a, 6), round(b, 6), lab)
            for a, b, lab in state]


def _timeline_hash(state):
    return hashlib.sha256(json.dumps(
        _timeline_snapshot(state),
        separators=(",", ":")).encode()).hexdigest()


def _kept_seconds(state):
    return round(sum(b - a for a, b, _ in state), 6)


def _excise(state, lo, hi):
    """cut/skip: remove the span from every segment."""
    out = []
    for a, b, lab in state:
        if b <= lo or a >= hi:
            out.append((a, b, lab))
            continue
        if a < lo:
            out.append((a, lo, lab))
        if hi < b:
            out.append((hi, b, lab))
    return out


def _merge_span(state, op, lo, hi):
    hit_at = [i for i, seg in enumerate(state)
              if seg[1] > lo and seg[0] < hi]
    if len(hit_at) < 2:
        return list(state)
    hit = [state[i] for i in hit_at]
    merged = (min(s[0] for s in hit),
              max(s[1] for s in hit),
              op["label"] or hit[0][2])
    out, placed = [], False
    for i, seg in enumerate(state):
        if i in hit_at:
            if not placed:
                out.append(merged)
                placed = True
        else:
            out.append(seg)
    return out


def _move_span(state, op, lo, hi):
    """Extract the span pieces and reinsert them at
    the declared output position ``to_s``."""
    pieces, rest = [], []
    for a, b, lab in state:
        if b <= lo or a >= hi:
            rest.append((a, b, lab))
            continue
        pieces.append((max(a, lo), min(b, hi), lab))
        if a < lo:
            rest.append((a, lo, lab))
        if hi < b:
            rest.append((hi, b, lab))
    if not pieces:
        return list(state)
    target = max(0.0, op["to_s"])
    out, cursor, placed = [], 0.0, False
    for a, b, lab in rest:
        if not placed and cursor + (b - a) >= target:
            cut_at = a + (target - cursor)
            if cut_at > a:
                out.append((a, cut_at, lab))
            out.extend(pieces)
            if b > cut_at:
                out.append((cut_at, b, lab))
            placed = True
        else:
            out.append((a, b, lab))
        cursor += b - a
    if not placed:
        out.extend(pieces)
    return out


def _apply_operation(state, op, duration):
    lo = max(0.0, op["start_s"])
    hi = min(duration, op["end_s"])
    kind = op["kind"]
    if kind in ("cut", "skip"):
        return _excise(state, lo, hi)
    if kind == "trim":
        return [(max(a, lo), min(b, hi), lab)
                for a, b, lab in state
                if min(b, hi) > max(a, lo)]
    if kind == "split":
        out = []
        for a, b, lab in state:
            if a < lo < b:
                out.append((a, lo, lab))
                out.append((lo, b, lab))
            else:
                out.append((a, b, lab))
        return out
    if kind == "merge":
        return _merge_span(state, op, lo, hi)
    return _move_span(state, op, lo, hi)


def _parse_history(history, parsed):
    if history is None:
        history = [{"action": "apply", "op": op["id"]}
                   for op in parsed]
    if not isinstance(history, (list, tuple)):
        raise ValueError("history must be a list")
    if len(history) > UNDOSTACK_MAX_OPS:
        raise ValueError("too many history actions")
    actions = []
    for raw in history:
        if isinstance(raw, str):
            raw = {"action": raw}
        if not isinstance(raw, dict):
            raise ValueError("history action must be a dict")
        act = str(raw.get("action") or "").strip().lower()
        if act not in UNDOSTACK_ACTIONS:
            raise ValueError(
                "unknown history action %r" % act)
        actions.append({"action": act,
                        "op": str(raw.get("op") or "")
                        .strip() or None})
    return actions


def _replay(actions, by_id, duration):
    """Replay declared history through the undo/redo
    stack model; returns final state plus bookkeeping."""
    state = [(0.0, duration, "")]
    undo_stack, redo_stack, applied, log = [], [], [], []
    undos = redos = empty_undo = empty_redo = 0
    redo_cleared, duplicate_apply, noop_ops = [], [], []
    undo_exact = True
    for step, act in enumerate(actions):
        name = act["action"]
        if name == "apply":
            oid = act["op"]
            if oid is None or oid not in by_id:
                raise ValueError(
                    "apply names unknown op %r" % (oid,))
            if oid in applied:
                duplicate_apply.append(oid)
                log.append({"step": step + 1,
                            "action": name, "op": oid,
                            "result": "duplicate-apply",
                            "kept_s": _kept_seconds(state)})
                continue
            if redo_stack:
                redo_cleared.extend(redo_stack)
                redo_stack = []
            prior, prior_hash = list(state), \
                _timeline_hash(state)
            new_state = _apply_operation(
                state, by_id[oid], duration)
            if _timeline_snapshot(new_state) \
                    == _timeline_snapshot(state):
                noop_ops.append(oid)
            state = new_state
            undo_stack.append((oid, prior, prior_hash))
            applied.append(oid)
            result = "applied"
        elif name == "undo":
            if not undo_stack:
                empty_undo += 1
                log.append({"step": step + 1,
                            "action": name, "op": None,
                            "result": "empty-undo-refused",
                            "kept_s": _kept_seconds(state)})
                continue
            oid, prior, prior_hash = undo_stack.pop()
            state = list(prior)
            if _timeline_hash(state) != prior_hash:
                undo_exact = False
            applied.remove(oid)
            redo_stack.append(oid)
            undos += 1
            result = "undone"
        else:  # redo
            if not redo_stack:
                empty_redo += 1
                log.append({"step": step + 1,
                            "action": name, "op": None,
                            "result": "empty-redo-refused",
                            "kept_s": _kept_seconds(state)})
                continue
            oid = redo_stack.pop()
            prior, prior_hash = list(state), \
                _timeline_hash(state)
            state = _apply_operation(
                state, by_id[oid], duration)
            undo_stack.append((oid, prior, prior_hash))
            applied.append(oid)
            redos += 1
            result = "redone"
        log.append({"step": step + 1, "action": name,
                    "op": oid, "result": result,
                    "kept_s": _kept_seconds(state),
                    "undo_depth": len(undo_stack),
                    "redo_depth": len(redo_stack)})
    return {"state": state, "log": log,
            "applied": applied, "undos": undos,
            "redos": redos, "empty_undo": empty_undo,
            "empty_redo": empty_redo,
            "redo_cleared": redo_cleared,
            "duplicate_apply": duplicate_apply,
            "noop_ops": noop_ops,
            "undo_exact": undo_exact,
            "undo_depth": len(undo_stack),
            "redo_depth": len(redo_stack)}


def _final_edl(state):
    kept, cursor = [], 0.0
    for a, b, lab in state:
        if b <= a:
            continue
        kept.append({
            "id": "keep-%d" % (len(kept) + 1),
            "label": lab,
            "source_start_s": round(a, 6),
            "source_end_s": round(b, 6),
            "output_start_s": round(cursor, 6),
            "output_end_s": round(cursor + b - a, 6),
            "duration_s": round(b - a, 6)})
        cursor += b - a
    return kept, round(cursor, 6)


def _drop_complement(kept, duration, applied, by_id):
    """Drops are the source complement of the kept
    intervals; the last applied cut/skip/trim whose
    span holds the midpoint names the reason."""
    intervals = sorted((k["source_start_s"],
                        k["source_end_s"]) for k in kept)
    spans, edge = [], 0.0
    for a, b in intervals:
        if a > edge:
            spans.append((edge, a))
        edge = max(edge, b)
    if edge < duration:
        spans.append((edge, duration))
    drops = []
    for a, b in spans:
        mid = (a + b) / 2.0
        reason, op_id = "removed", None
        for oid in applied:
            op = by_id[oid]
            if op["kind"] in ("cut", "skip", "trim") \
                    and op["start_s"] <= mid < op["end_s"]:
                reason = op["kind"]
                op_id = oid
        drops.append({
            "id": "drop-%d" % (len(drops) + 1),
            "op_id": op_id, "reason": reason,
            "source_start_s": round(a, 6),
            "source_end_s": round(b, 6),
            "duration_s": round(b - a, 6)})
    return drops


def _parse_captions(captions, duration):
    spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"), "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if start < 0 or end <= start or end > duration:
            raise ValueError("caption span invalid")
        spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text") or "").strip()})
    return spans


def _remap_captions(caption_spans, kept):
    remapped, dropped_caps, clamped_caps = [], [], []
    for cap in caption_spans:
        pieces = []
        for seg in kept:
            lo = max(cap["start_s"],
                     seg["source_start_s"])
            hi = min(cap["end_s"], seg["source_end_s"])
            if hi > lo:
                pieces.append((lo, hi, seg))
        if not pieces:
            dropped_caps.append(
                cap["text"][:24] or "caption")
            continue
        pieces.sort(key=lambda p: p[2]["output_start_s"])
        kept_len = sum(hi - lo for lo, hi, _ in pieces)
        first, last = pieces[0], pieces[-1]
        out_start = first[2]["output_start_s"] + (
            first[0] - first[2]["source_start_s"])
        out_end = last[2]["output_start_s"] + (
            last[1] - last[2]["source_start_s"])
        if out_end < out_start:
            out_start, out_end = out_end, out_start
        was_clamped = kept_len < (
            cap["end_s"] - cap["start_s"]) - 1e-9
        if was_clamped:
            clamped_caps.append(
                cap["text"][:24] or "caption")
        remapped.append({
            "text": cap["text"],
            "source_start_s": cap["start_s"],
            "source_end_s": cap["end_s"],
            "output_start_s": round(out_start, 6),
            "output_end_s": round(out_end, 6),
            "clamped": was_clamped})
    cursor_t = covered = 0.0
    for cap in sorted(remapped,
                      key=lambda c: c["output_start_s"]):
        if cap["output_end_s"] > cursor_t:
            covered += cap["output_end_s"] - max(
                cursor_t, cap["output_start_s"])
            cursor_t = cap["output_end_s"]
    fast = [c["text"][:24] for c in remapped
            if c["text"] and len(c["text"].split())
            / max(c["output_end_s"]
                  - c["output_start_s"], 1e-9) > 4.0]
    return remapped, dropped_caps, clamped_caps, \
        covered, fast


def undostack_compile(title, ops, duration_s, fps=30,
                      history=None, captions=None):
    """Compile a skip-cut edit + undo/redo stack;
    structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("undostack title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    if duration <= 0 or fps <= 0:
        raise ValueError("duration/fps > 0")
    parsed, by_id, duplicate_ids, duplicate_starts, \
        out_of_order = _parse_ops(ops, duration)
    actions = _parse_history(history, parsed)
    replay = _replay(actions, by_id, duration)
    kept, output_duration = _final_edl(replay["state"])
    drops = _drop_complement(
        kept, duration, replay["applied"], by_id)
    dropped_s = round(
        sum(d["duration_s"] for d in drops), 6)
    caption_spans = _parse_captions(captions, duration)
    remapped, dropped_caps, clamped_caps, covered, \
        fast = _remap_captions(caption_spans, kept)
    kinds = {}
    for op in parsed:
        kinds[op["kind"]] = kinds.get(op["kind"], 0) + 1
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "ops": parsed, "history": actions,
        "log": replay["log"], "kept": kept,
        "drops": drops, "captions": caption_spans,
        "remapped_captions": remapped,
        "stats": {
            "ops": len(parsed), "kinds": kinds,
            "history_actions": len(actions),
            "applied_final": list(replay["applied"]),
            "undos": replay["undos"],
            "redos": replay["redos"],
            "empty_undo": replay["empty_undo"],
            "empty_redo": replay["empty_redo"],
            "redo_cleared": replay["redo_cleared"],
            "redo_cleared_count":
                len(replay["redo_cleared"]),
            "duplicate_apply": replay["duplicate_apply"],
            "noop_ops": replay["noop_ops"],
            "undo_exact": replay["undo_exact"],
            "undo_depth": replay["undo_depth"],
            "redo_depth": replay["redo_depth"],
            "kept_segments": len(kept),
            "dropped_segments": len(drops),
            "duration_s": round(duration, 6),
            "kept_s": output_duration,
            "output_duration_s": output_duration,
            "dropped_s": dropped_s,
            "drop_fraction": round(
                dropped_s / duration, 6),
            "captions": len(caption_spans),
            "captions_dropped": dropped_caps,
            "captions_clamped": clamped_caps,
            "caption_coverage": round(
                covered / output_duration, 6)
            if output_duration else 0.0,
            "fast_captions": fast,
            "unlabelled": [o["id"] for o in parsed
                           if not o["label"]],
            "outside_ops": [o["id"] for o in parsed
                            if o["outside"]],
            "duplicate_ids": duplicate_ids,
            "duplicate_starts": duplicate_starts,
            "out_of_order": out_of_order,
            "no_ops": not parsed,
            "no_kept": not kept
            or output_duration <= 0}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def undostack_at(title, ops, duration_s, time_s,
                 direction="source", **kwargs):
    """Map one time through the final edit list, either
    direction; a source time inside a drop names the
    drop, its reason and the output join point."""
    req = undostack_compile(title, ops, duration_s,
                            **kwargs)
    t = _num(time_s, "time")
    if direction == "source":
        if t < 0 or t >= req["duration_s"]:
            raise ValueError("time %ss outside 0..%ss"
                             % (t, req["duration_s"]))
        for seg in req["kept"]:
            if seg["source_start_s"] <= t \
                    < seg["source_end_s"]:
                return {"direction": direction,
                        "source_s": round(t, 6),
                        "output_s": round(
                            seg["output_start_s"] + (
                                t - seg["source_start_s"]),
                            6),
                        "kept": True,
                        "keep_id": seg["id"],
                        "drop_id": None,
                        "label": seg["label"]}
        for drop in req["drops"]:
            if drop["source_start_s"] <= t \
                    < drop["source_end_s"]:
                join = sum(
                    s["duration_s"] for s in req["kept"]
                    if s["source_end_s"]
                    <= drop["source_start_s"] + 1e-9)
                return {"direction": direction,
                        "source_s": round(t, 6),
                        "output_s": round(join, 6),
                        "kept": False, "keep_id": None,
                        "drop_id": drop["id"],
                        "op_id": drop["op_id"],
                        "reason": drop["reason"]}
        raise ValueError("time %ss unmapped" % t)
    if direction == "output":
        total = req["stats"]["output_duration_s"]
        if t < 0 or t >= total:
            raise ValueError("time %ss outside 0..%ss"
                             % (t, total))
        for seg in req["kept"]:
            if seg["output_start_s"] <= t \
                    < seg["output_end_s"]:
                return {"direction": direction,
                        "output_s": round(t, 6),
                        "source_s": round(
                            seg["source_start_s"] + (
                                t - seg["output_start_s"]),
                            6),
                        "kept": True,
                        "keep_id": seg["id"],
                        "drop_id": None,
                        "label": seg["label"]}
        raise ValueError("time %ss unmapped" % t)
    raise ValueError("direction must be source or output")


def undostack_chapters_text(title, ops, duration_s,
                            **kwargs):
    """One chapter line per kept segment."""
    req = undostack_compile(title, ops, duration_s,
                            **kwargs)
    lines = [
        "%s out %.3f..%.3f src %.3f..%.3f %.2fs %s"
        % (s["id"], s["output_start_s"],
           s["output_end_s"], s["source_start_s"],
           s["source_end_s"], s["duration_s"],
           s["label"])
        for s in req["kept"]]
    return "\n".join(lines) + ("\n" if lines else "")


def undostack_manifest_text(title, ops, duration_s,
                            **kwargs):
    """Skip-cut undo-stack edit manifest."""
    req = undostack_compile(title, ops, duration_s,
                            **kwargs)
    st = req["stats"]
    lines = ["# undostack %s %.3fs -> %.3fs dropped "
             "%.3fs (%.0f%%) %d kept %d dropped "
             "undo %d redo %d cleared %d captions "
             "%.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["output_duration_s"], st["dropped_s"],
                100 * st["drop_fraction"],
                st["kept_segments"],
                st["dropped_segments"], st["undos"],
                st["redos"], st["redo_cleared_count"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for entry in req["log"]:
        lines.append(
            "step %d %s %s %s kept %.3fs"
            % (entry["step"], entry["action"],
               entry["op"], entry["result"],
               entry["kept_s"]))
    for drop in req["drops"]:
        lines.append(
            "drop %s %s %s src %.3f..%.3f"
            % (drop["id"], drop["op_id"], drop["reason"],
               drop["source_start_s"],
               drop["source_end_s"]))
    for seg in req["kept"]:
        lines.append(
            "keep %s src %.3f..%.3f out %.3f..%.3f %s"
            % (seg["id"], seg["source_start_s"],
               seg["source_end_s"], seg["output_start_s"],
               seg["output_end_s"], seg["label"]))
    for cap in req["remapped_captions"]:
        lines.append(
            "caption out %.3f..%.3f %s%s"
            % (cap["output_start_s"], cap["output_end_s"],
               cap["text"],
               " clamped" if cap["clamped"] else ""))
    lines.append(
        "applied %s redo-cleared %s undo-exact %s"
        % (st["applied_final"], st["redo_cleared"],
           st["undo_exact"]))
    return "\n".join(lines) + "\n"


_KIND_RGB = {"cut": (220, 70, 70),
             "skip": (232, 179, 75),
             "trim": (200, 120, 220),
             "split": (150, 190, 255),
             "merge": (160, 230, 140),
             "move": (95, 209, 201)}
_KIND_HEX = {"cut": "#dc4646", "skip": "#e8b34b",
             "trim": "#c878dc", "split": "#96beff",
             "merge": "#a0e68c", "move": "#5fd1c9"}


def undostack_png_bytes(title, ops, duration_s, **kwargs):
    """Contact sheet: ops/drops, output kept, stack."""
    from PIL import Image, ImageDraw
    req = undostack_compile(title, ops, duration_s,
                            **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "undostack %s: %.1fs -> %.1fs dropped "
              "%.2fs (%.0f%%) undo %d redo %d"
              % (req["title"], st["duration_s"],
                 st["output_duration_s"], st["dropped_s"],
                 100 * st["drop_fraction"], st["undos"],
                 st["redos"]),
              fill=(240, 240, 245))
    total = max(st["duration_s"], 1e-9)
    draw.text((90, 60), "source ops", fill=(180, 180, 195))
    draw.rectangle([90, 84, 1010, 150], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for op in req["ops"]:
        x0 = 90 + max(op["start_s"], 0) / total * 920
        x1 = 90 + min(max(op["end_s"], op["start_s"] + 0.2),
                      total) / total * 920
        draw.rectangle([x0, 84, x1, 118],
                       fill=_KIND_RGB[op["kind"]])
        draw.text((x0 + 4, 92),
                  "%s %s" % (op["id"], op["kind"]),
                  fill=(20, 20, 28))
    for drop in req["drops"]:
        x0 = 90 + drop["source_start_s"] / total * 920
        x1 = 90 + drop["source_end_s"] / total * 920
        draw.rectangle([x0, 124, x1, 150],
                       fill=(220, 70, 70))
        draw.text((x0 + 4, 130), drop["reason"],
                  fill=(255, 255, 255))
    for cap in req["captions"]:
        x0 = 90 + cap["start_s"] / total * 920
        x1 = 90 + cap["end_s"] / total * 920
        draw.rectangle([x0, 164, x1, 184],
                       outline=(150, 190, 255), width=1)
    draw.text((90, 210), "output", fill=(180, 180, 195))
    draw.rectangle([90, 234, 1010, 300], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    out_total = max(st["output_duration_s"], 1e-9)
    for seg in req["kept"]:
        x0 = 90 + seg["output_start_s"] / out_total * 920
        x1 = 90 + seg["output_end_s"] / out_total * 920
        draw.rectangle([x0, 234, x1, 300],
                       fill=(95, 209, 201))
        draw.text((x0 + 4, 242),
                  "%s src %.1f..%.1f"
                  % (seg["id"], seg["source_start_s"],
                     seg["source_end_s"]),
                  fill=(20, 20, 28))
    for cap in req["remapped_captions"]:
        x0 = 90 + cap["output_start_s"] / out_total * 920
        x1 = 90 + cap["output_end_s"] / out_total * 920
        draw.rectangle([x0, 314, x1, 334],
                       outline=(150, 190, 255), width=1)
        draw.text((x0 + 3, 318), cap["text"][:18],
                  fill=(180, 210, 255))
    lines = [
        "applied %s undo %d redo %d cleared %s "
        "empty undo/redo %d/%d"
        % (st["applied_final"], st["undos"], st["redos"],
           st["redo_cleared"], st["empty_undo"],
           st["empty_redo"]),
        "captions %.0f%% of output, undo restores "
        "exact prior timeline: %s"
        % (100 * st["caption_coverage"],
           st["undo_exact"]),
        "red = cut/drop, amber = skip, blue = split",
        "undostack sha %s" % req["sha256"][:16]]
    y = 380
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def undostack_svg_text(title, ops, duration_s, **kwargs):
    """Ops/drops/kept timeline as SVG."""
    req = undostack_compile(title, ops, duration_s,
                            **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="420">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>']
    total = max(st["duration_s"], 1e-9)
    parts.append('<rect x="40" y="50" width="880" '
                 'height="60" fill="#262c42"/>')
    for op in req["ops"]:
        x = 40 + max(op["start_s"], 0) / total * 880
        w = max((min(op["end_s"], total)
                 - max(op["start_s"], 0)) / total * 880,
                3.0)
        parts.append(
            '<rect x="%.1f" y="50" width="%.1f" '
            'height="32" fill="%s"/>'
            '<text x="%.1f" y="68" fill="#14141c" '
            'font-size="12">%s %s</text>'
            % (x, w, _KIND_HEX[op["kind"]], x + 4,
               op["id"], op["kind"]))
    for drop in req["drops"]:
        x = 40 + drop["source_start_s"] / total * 880
        w = drop["duration_s"] / total * 880
        parts.append(
            '<rect x="%.1f" y="82" width="%.1f" '
            'height="28" fill="#dc4646"/>'
            '<text x="%.1f" y="100" fill="#ffffff" '
            'font-size="12">%s</text>'
            % (x, w, x + 4, drop["reason"]))
    out_total = max(st["output_duration_s"], 1e-9)
    parts.append('<rect x="40" y="160" width="880" '
                 'height="60" fill="#262c42"/>')
    for seg in req["kept"]:
        x = 40 + seg["output_start_s"] / out_total * 880
        w = seg["duration_s"] / out_total * 880
        parts.append(
            '<rect x="%.1f" y="160" width="%.1f" '
            'height="60" fill="#5fd1c9"/>'
            '<text x="%.1f" y="184" fill="#14141c" '
            'font-size="12">%s src %.1f..%.1f</text>'
            % (x, w, x + 4, seg["id"],
               seg["source_start_s"],
               seg["source_end_s"]))
    parts.append(
        '<text x="40" y="280" fill="#b4b4c3" '
        'font-size="13">undostack %s: %.1fs -&gt; '
        '%.1fs, dropped %.2fs (%.0f%%), undo %d '
        'redo %d cleared %d, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["output_duration_s"], st["dropped_s"],
           100 * st["drop_fraction"], st["undos"],
           st["redos"], st["redo_cleared_count"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "history": d.get("history"),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("undostack-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("undostack-licence", "error",
            "licence %r is not contract-only "
            "(ScreenGlow licence unverified; "
            "contract only, host outside)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = undostack_compile(
            d.get("title"), d.get("ops"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("undostack-invalid-input", "error", str(exc),
            "declare ops/history the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"ops": st["ops"],
                 "kept_segments": st["kept_segments"],
                 "dropped_segments":
                     st["dropped_segments"],
                 "dropped_s": st["dropped_s"],
                 "output_duration_s":
                     st["output_duration_s"],
                 "undos": st["undos"],
                 "redos": st["redos"],
                 "sha256": proof["sha256"]}
        if st["no_ops"]:
            add("undostack-no-ops", "error",
                "no edit operations declared",
                "declare the skip-cut operations",
                "tracked")
        if st["no_kept"]:
            add("undostack-no-kept", "error",
                "nothing kept after the edit stack",
                "keep some timeline", "edited")
        if st["duplicate_ids"]:
            add("undostack-duplicate-id", "error",
                "duplicate op id(s) %s"
                % (st["duplicate_ids"],),
                "one id per op", "tracked")
        if st["outside_ops"]:
            add("undostack-op-outside", "error",
                "op(s) %s outside the clip"
                % (st["outside_ops"],),
                "keep ops inside the duration",
                "tracked")
        if st["caption_coverage"] < 0.5:
            add("undostack-caption-coverage", "error",
                "remapped captions cover only %.0f%% of "
                "the output"
                % (100 * st["caption_coverage"]),
                "caption at least half the output",
                "captioned")
        if st["unlabelled"]:
            add("undostack-unlabelled", "warning",
                "unlabelled op(s) %s"
                % (st["unlabelled"],),
                "label every op", "tracked")
        if st["empty_undo"]:
            add("undostack-empty-undo", "warning",
                "%d undo(s) on an empty stack refused"
                % st["empty_undo"],
                "undo only applied ops", "stacked")
        if st["empty_redo"]:
            add("undostack-empty-redo", "warning",
                "%d redo(s) on an empty stack refused"
                % st["empty_redo"],
                "redo only undone ops", "stacked")
        if st["redo_cleared"]:
            add("undostack-redo-cleared", "warning",
                "apply after undo cleared redo stack: %s"
                % (st["redo_cleared"],),
                "redo before applying new ops", "stacked")
        if st["undos"] > 6:
            add("undostack-many-undos", "warning",
                "%d undos is a churny edit history"
                % st["undos"],
                "settle the edit before shipping",
                "stacked")
        if st["duplicate_apply"]:
            add("undostack-duplicate-apply", "warning",
                "op(s) applied while already applied: %s"
                % (st["duplicate_apply"],),
                "apply each op once", "stacked")
        if st["noop_ops"]:
            add("undostack-noop-op", "warning",
                "op(s) changed nothing: %s"
                % (st["noop_ops"],),
                "drop no-op operations", "edited")
        if st["captions_dropped"]:
            add("undostack-caption-dropped", "warning",
                "caption(s) dropped inside drops: %s"
                % (st["captions_dropped"],),
                "move captions onto kept time",
                "captioned")
        if st["captions_clamped"]:
            add("undostack-caption-clamped", "warning",
                "caption(s) clamped by drops: %s"
                % (st["captions_clamped"],),
                "check straddling captions",
                "captioned")
        if st["fast_captions"]:
            add("undostack-fast-caption", "warning",
                "caption(s) over 4 words/s after remap: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("undostack-out-of-order", "warning",
                "%d op(s) out of start order"
                % st["out_of_order"],
                "sort the op list", "tracked")
        if st["duplicate_starts"]:
            add("undostack-duplicate-start", "warning",
                "%d duplicate op start(s)"
                % st["duplicate_starts"],
                "one op per time", "tracked")
        if complete:
            if rendered != proof:
                add("undostack-rendered-mismatch", "error",
                    "rendered edit list differs from "
                    "undostack_compile output",
                    "ship undostack_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in UNDOSTACK_STATUSES:
        add("undostack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("undostack-output-failed", "error",
            "undostack marked failed",
            "recompile the edit list; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "undostack", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "undostack bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "ops": d.get("ops"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def undostack_plan(d):
    """Plan the skip-cut undo-stack gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "ops", "duration_s", "fps", "history",
    "captions", "rendered": <undostack_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("undostack", _normalise,
                      _evaluate, d)


def undostack_check(plan):
    """Validate a :func:`undostack_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("undostack", "a", _evaluate,
                       undostack_coverage, plan)


def undostack_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(undostack_check,
                        undostack_text, plan)


def undostack_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("undostack",
                      undostack_check, plan)


def undostack_coverage():
    """The seven skip-cut undo-stack guarantees, all
    enforced, plus honest pipeline coverage: this
    module replays declared edit operations through
    an undo/redo stack, emits the final edit list,
    remaps captions and compiles chapters/manifest
    itself; the ScreenGlow recorder host (licence
    unverified, contract only) and any MP4 render
    stay outside."""
    return _gate_coverage(UNDOSTACK_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "edit operations declared"),
        ("edited", "covered",
         "cut/skip/trim/split/merge/move, EDL"),
        ("stacked", "covered",
         "undo exact, redo, redo-clear counted"),
        ("remapped", "covered",
         "source/output lookup through the list"),
        ("captioned", "covered",
         "drop/clamp counted, coverage, speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, ops,
    duration_s} فيُجمَّع البناء هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "undostack needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("ops") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "undostack needs rendered, or "
                "title+ops+duration_s")
        bundle["rendered"] = undostack_compile(
            bundle["title"], bundle["ops"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = undostack_report(
        undostack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مكدّس التراجع في قصّ التخطي: "
        "عمليات تحرير معلنة (قصّ وتخطٍّ وتشذيب "
        "وتقسيم ودمج ونقل) تُعاد تشغيلها بترتيب "
        "سجلّ معلن عبر مكدّس تراجع/إعادة، "
        "فالتراجع يستعيد الخط الزمني السابق "
        "بالضبط والإعادة تطبّق من جديد وتطبيق "
        "جديد بعد التراجع يمسح مكدّس الإعادة "
        "معدودًا ومسمّى والتراجع أو الإعادة على "
        "فارغ يُرفضان ويُعدّان، وقائمة قرارات "
        "التحرير النهائية تربط المصدر بالخرج، "
        "والتعليقات تُعاد خريطتها فالساقط داخل "
        "قصّ يسقط والممتد يُقصّ وكلاهما معدود، "
        "وورقة PNG وخريطة SVG وفصول وبيان قبل "
        "الشحن",
        "board{name}, licence, title, ops, "
        "duration_s, fps?, history?, captions?, "
        "rendered? | title+ops+duration_s, "
        "accepted?"),
}
