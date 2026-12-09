"""تاريخ تعديلات المشهد مع تراجع/إعادة (edit.scene_history).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
kosif199022-jpg/kosif-studio @ c9fce48e (نموذج فقط، لا نسخ
حرفي للكود ولا استيراد): المشهد قاموس فيه ``strokes`` (قايمة)
و``look``، وكل عملية تعديل تُسجَّل في مكدس تراجع، والتراجع
يعيد المشهد لحالته السابقة بالظبط، والإعادة تعيد تطبيق
العملية.

المدخل: مشهد ``{"strokes": [...], "look": ...}`` — كل stroke
قاموس فيه ``"id"`` (نص) و``"points"`` (قايمة [x, y]) —
وقايمة عمليات، كل عملية قاموس فيه ``"op"``:

* ``add_stroke`` — ``{"op": "add_stroke", "stroke": {...}}``
* ``move_stroke`` — ``{"op": "move_stroke", "id": ..., "dx": ..., "dy": ...}``
  يزيح كل نقاط الـ stroke بمقدار (dx, dy).
* ``delete_stroke`` — ``{"op": "delete_stroke", "id": ...}``
* ``set_look`` — ``{"op": "set_look", "look": ...}``
* ``reorder_strokes`` — ``{"op": "reorder_strokes", "order": [ids...]}``
  ترتيب جديد يجب أن يكون تبديلًا كاملًا لمعرّفات الموجودين.

الخرج: خطة ``scene_history_plan`` فيها المشهد النهائي، ونتيجة
كل عملية (ناجحة/فاشلة مع رسالة الخطأ)، وعمق مكدسي التراجع
والإعادة، والتاريخ الكامل القابل للتسلسل؛ وتقرير
``scene_history_report`` جاهز لـ JSON مع ملخص نصي عربي.

القيود:

* المكتبة القياسية فقط؛ كل شيء JSON-serializable.
* التراجع لقطة كاملة للمشهد (deep copy) قبل كل عملية،
  فيعيد المشهد لحالته السابقة بالظبط — لا إعادة حساب جزئية.
* عملية فاشلة (معرّف غير موجود، معرّف مكرر، ترتيب ناقص،
  عملية مجهولة) ترفع ``ValueError`` برسالة واضحة ولا تلمس
  المشهد ولا المكدسات؛ وفي الخطة تُسجَّل فاشلة ويُكمَل الباقي.
* تراجع أو إعادة عند مكدس فارغ آمن: يعيد ``False`` ولا يغيّر شيئًا.
* أي عملية جديدة بعد تراجع تمسح مكدس الإعادة (لا إعادة
  لعملية تجاوزتها عملية أحدث).
* ``move_stroke`` يطلب نقاطًا رقمية؛ ``set_look`` يقبل أي
  قيمة JSON-able؛ ``reorder_strokes`` يطلب كل المعرّفات مرة
  واحدة بلا زيادة ولا نقصان ولا تكرار.

طريقة القبول: ``python3 -m unittest discover -s tests -p
'test_scene_history.py' -v`` — كل عملية + تراجع يعيد المشهد
بالظبط، إعادة بعد تراجع، تراجع عند مكدس فارغ آمن، تسلسل
وإعادة تحميل يحافظان على التاريخ (والتراجع يعمل بعد التحميل)،
حذف stroke غير موجود يفشل بأدب (``ValueError``).
"""

import copy
import json

HISTORY_KIND = "white-rose-scene-history/1"

_OPS = ("add_stroke", "move_stroke", "delete_stroke",
        "set_look", "reorder_strokes")


def new_scene(strokes=None, look=None):
    """مشهد جديد: strokes قايمة (افتراضيًا فارغة)، look أي قيمة."""
    return {"strokes": list(strokes) if strokes is not None else [],
            "look": look}


def _validate_scene(scene):
    if not isinstance(scene, dict):
        raise ValueError("scene_history: scene must be a dict")
    if "strokes" not in scene or "look" not in scene:
        raise ValueError("scene_history: scene needs 'strokes' and "
                         "'look'")
    if not isinstance(scene["strokes"], list):
        raise ValueError("scene_history: scene['strokes'] must be a "
                         "list")
    seen = set()
    for stroke in scene["strokes"]:
        if not isinstance(stroke, dict) or "id" not in stroke:
            raise ValueError("scene_history: every stroke needs an "
                             "'id'")
        if not isinstance(stroke["id"], str):
            raise ValueError("scene_history: stroke id must be a "
                             "string")
        if stroke["id"] in seen:
            raise ValueError("scene_history: duplicate stroke id %r"
                             % stroke["id"])
        seen.add(stroke["id"])
    return scene


def _find_stroke(scene, stroke_id):
    for i, stroke in enumerate(scene["strokes"]):
        if stroke["id"] == stroke_id:
            return i
    return None


def _apply_to_scene(scene, op):
    """طبّق عملية على نسخة من المشهد وأعد النسخة الجديدة.

    لا يلمس المشهد الأصلي؛ أي خطأ يرفع ``ValueError`` قبل
    أي تغيير.
    """
    if not isinstance(op, dict) or "op" not in op:
        raise ValueError("scene_history: op must be a dict with 'op'")
    name = op["op"]
    if name not in _OPS:
        raise ValueError("scene_history: unknown op %r" % (name,))
    new = copy.deepcopy(scene)

    if name == "add_stroke":
        stroke = op.get("stroke")
        if not isinstance(stroke, dict) or "id" not in stroke:
            raise ValueError("scene_history: add_stroke needs a "
                             "stroke dict with 'id'")
        if _find_stroke(new, stroke["id"]) is not None:
            raise ValueError("scene_history: stroke id %r already "
                             "exists" % stroke["id"])
        new["strokes"].append(copy.deepcopy(stroke))

    elif name == "move_stroke":
        stroke_id = op.get("id")
        dx, dy = op.get("dx"), op.get("dy")
        if not isinstance(dx, (int, float)) or isinstance(dx, bool) \
                or not isinstance(dy, (int, float)) \
                or isinstance(dy, bool):
            raise ValueError("scene_history: move_stroke needs "
                             "numeric dx and dy")
        i = _find_stroke(new, stroke_id)
        if i is None:
            raise ValueError("scene_history: no stroke with id %r"
                             % (stroke_id,))
        points = new["strokes"][i].get("points")
        if not isinstance(points, list) or not points:
            raise ValueError("scene_history: stroke %r has no "
                             "points to move" % (stroke_id,))
        moved = []
        for point in points:
            if (not isinstance(point, (list, tuple))
                    or len(point) != 2
                    or not all(isinstance(v, (int, float))
                               and not isinstance(v, bool)
                               for v in point)):
                raise ValueError("scene_history: stroke %r has a "
                                 "bad point %r" % (stroke_id, point))
            moved.append([point[0] + dx, point[1] + dy])
        new["strokes"][i]["points"] = moved

    elif name == "delete_stroke":
        i = _find_stroke(new, op.get("id"))
        if i is None:
            raise ValueError("scene_history: no stroke with id %r "
                             "to delete" % (op.get("id"),))
        del new["strokes"][i]

    elif name == "set_look":
        if "look" not in op:
            raise ValueError("scene_history: set_look needs 'look'")
        new["look"] = copy.deepcopy(op["look"])

    elif name == "reorder_strokes":
        order = op.get("order")
        if not isinstance(order, list):
            raise ValueError("scene_history: reorder_strokes needs "
                             "'order' as a list of ids")
        current = [s["id"] for s in new["strokes"]]
        if sorted(order) != sorted(current) or len(order) != len(set(order)):
            raise ValueError("scene_history: reorder 'order' must "
                             "list every stroke id exactly once")
        by_id = {s["id"]: s for s in new["strokes"]}
        new["strokes"] = [by_id[sid] for sid in order]

    return new


def new_history(scene):
    """تاريخ جديد من مشهد: نسخة عميقة، مكدسان فارغان، سجل فارغ."""
    _validate_scene(scene)
    return {"kind": HISTORY_KIND,
            "scene": copy.deepcopy(scene),
            "undo": [], "redo": [], "log": []}


def history_scene(history):
    """المشهد الحالي من التاريخ (نسخة عميقة — تعديلها لا يضر)."""
    _require_history(history)
    return copy.deepcopy(history["scene"])


def apply_op(history, op):
    """طبّق عملية: لقطة قبلها في مكدس التراجع، ومسح الإعادة.

    عملية فاشلة ترفع ``ValueError`` ولا تلمس شيئًا.
    يعيد التاريخ نفسه.
    """
    _require_history(history)
    new_scene_state = _apply_to_scene(history["scene"], op)
    history["undo"].append(copy.deepcopy(history["scene"]))
    history["redo"] = []
    history["scene"] = new_scene_state
    history["log"].append(copy.deepcopy(op))
    return history


def undo(history):
    """تراجع خطوة: يعيد المشهد لحالته السابقة بالظبط.

    يعيد ``True`` إن تراجع، و``False`` عند مكدس فارغ (آمن).
    """
    _require_history(history)
    if not history["undo"]:
        return False
    history["redo"].append(copy.deepcopy(history["scene"]))
    history["scene"] = history["undo"].pop()
    return True


def redo(history):
    """إعادة خطوة بعد تراجع: يعيد تطبيق العملية.

    يعيد ``True`` إن أعاد، و``False`` عند مكدس فارغ (آمن).
    """
    _require_history(history)
    if not history["redo"]:
        return False
    history["undo"].append(copy.deepcopy(history["scene"]))
    history["scene"] = history["redo"].pop()
    return True


def scene_history_serialize(history):
    """سلسل التاريخ كاملًا (مشهد + مكدسان + سجل) إلى نص JSON."""
    _require_history(history)
    return json.dumps(history, ensure_ascii=False, sort_keys=True)


def scene_history_deserialize(data):
    """أعد تحميل تاريخ مسلسل؛ نوع خاطئ أو بنية ناقصة خطأ صريح."""
    if isinstance(data, str):
        try:
            history = json.loads(data)
        except ValueError as exc:
            raise ValueError("scene_history: bad JSON: %s" % exc)
    elif isinstance(data, dict):
        history = copy.deepcopy(data)
    else:
        raise ValueError("scene_history: expected JSON text or dict")
    _require_history(history)
    _validate_scene(history["scene"])
    for snap in history["undo"] + history["redo"]:
        _validate_scene(snap)
    return history


def _require_history(history):
    if (not isinstance(history, dict)
            or history.get("kind") != HISTORY_KIND
            or "scene" not in history
            or "undo" not in history
            or "redo" not in history
            or "log" not in history):
        raise ValueError("not a scene_history dict")


def scene_history_plan(scene, ops):
    """طبّق عمليات على مشهد إلى خطة (تاريخ + نتائج كل عملية).

    العملية الفاشلة تُسجَّل فاشلة مع رسالتها ويُكمَل الباقي؛
    المشهد النهائي والتاريخ الكامل في الخطة.
    """
    if not isinstance(ops, (list, tuple)):
        raise ValueError("scene_history: ops must be a list")
    history = new_history(scene)
    results = []
    for op in ops:
        try:
            apply_op(history, op)
            results.append({"op": copy.deepcopy(op), "ok": True,
                            "error": None})
        except ValueError as exc:
            results.append({"op": copy.deepcopy(op), "ok": False,
                            "error": str(exc)})
    applied = sum(1 for r in results if r["ok"])
    return {"kind": HISTORY_KIND,
            "scene": copy.deepcopy(history["scene"]),
            "ops": results,
            "op_count": len(results),
            "applied": applied,
            "failed": len(results) - applied,
            "undo_depth": len(history["undo"]),
            "redo_depth": len(history["redo"]),
            "can_undo": bool(history["undo"]),
            "can_redo": bool(history["redo"]),
            "history": history}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != HISTORY_KIND
            or "scene" not in plan or "ops" not in plan):
        raise ValueError("not a scene_history_plan dict")


def scene_history_check(plan):
    """افحص خطة: عملية فاشلة خطأ تمنع التسليم، ومشهد مكسور خطأ.

    تحذير واحد: خطة بلا أي عملية ناجحة (لا شيء يُسلَّم أصلًا).
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    for r in plan["ops"]:
        if not r["ok"]:
            add("op-failed", "error",
                "op %r failed: %s" % (r["op"].get("op"), r["error"]),
                "fix the op (check the stroke id / order) and retry")
    try:
        _validate_scene(plan["scene"])
    except ValueError as exc:
        add("bad-scene", "error", str(exc),
            "the final scene must have strokes with unique string ids")
    if plan.get("applied", 0) == 0 and plan.get("op_count", 0) > 0:
        add("no-op-applied", "warning",
            "no op applied — nothing changed",
            "send at least one valid op")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def scene_history_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + المشهد + التاريخ، جاهز لـ JSON."""
    _require_plan(plan)
    check = scene_history_check(plan)
    result = {"capability": "edit.scene_history",
              "kind": HISTORY_KIND,
              "scene": copy.deepcopy(plan["scene"]),
              "op_count": plan["op_count"],
              "applied": plan["applied"],
              "failed": plan["failed"],
              "undo_depth": plan["undo_depth"],
              "redo_depth": plan["redo_depth"],
              "can_undo": plan["can_undo"],
              "can_redo": plan["can_redo"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "history": copy.deepcopy(plan["history"])}
    result["text"] = scene_history_text(plan)
    return result


def scene_history_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = scene_history_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    scene = plan["scene"]
    lines = ["المشهد: %d stroke، look=%r، %d عملية (%d ناجحة، "
             "%d فاشلة)، تراجع %s، إعادة %s — %s"
             % (len(scene["strokes"]), scene["look"],
                plan["op_count"], plan["applied"], plan["failed"],
                "متاح (%d)" % plan["undo_depth"]
                if plan["can_undo"] else "غير متاح",
                "متاحة (%d)" % plan["redo_depth"]
                if plan["can_redo"] else "غير متاحة",
                status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _scene_history_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("scene_history needs a payload dict")
    if "history" in payload:
        history = scene_history_deserialize(payload["history"])
        results = []
        for op in payload.get("ops", []):
            try:
                apply_op(history, op)
                results.append({"op": copy.deepcopy(op), "ok": True,
                                "error": None})
            except ValueError as exc:
                results.append({"op": copy.deepcopy(op), "ok": False,
                                "error": str(exc)})
        applied = sum(1 for r in results if r["ok"])
        plan = {"kind": HISTORY_KIND,
                "scene": copy.deepcopy(history["scene"]),
                "ops": results,
                "op_count": len(results),
                "applied": applied,
                "failed": len(results) - applied,
                "undo_depth": len(history["undo"]),
                "redo_depth": len(history["redo"]),
                "can_undo": bool(history["undo"]),
                "can_redo": bool(history["redo"]),
                "history": history}
        return scene_history_report(plan)
    if "scene" not in payload:
        raise ValueError("scene_history needs {'scene': ..., "
                         "'ops': [...]}")
    return scene_history_report(
        scene_history_plan(payload["scene"],
                           payload.get("ops", [])))


HANDLERS = {"edit.scene_history": _scene_history_handler}
INFO = {
    "edit.scene_history": ("عدّل مشهدًا (strokes + look) مع تراجع "
                           "وإعادة كاملين", "scene, ops"),
}
