"""لوحة لقطات: بطاقات بمرحلة وحالة وترتيب واعتماديات.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
``kosif199022-jpg/fastify-motion-bro`` عند ``cb7fbd25`` (دراسة
فقط — لا نسخ حرفي ولا استيراد):

* النموذج يبني ستوريبورد من مشاهد ``{id, start, end, title,
  text, visual, motion, sfx}`` ويكتب قائمة تحقق ``PLAN.md``
  بسطر ``- [ ]`` لكل مشهد — أي بطاقة بعنوان وزمن وعلامة
  إنجاز. اللوحة هنا تأخذ الفكرة وتعيد بناءها كبطاقات
  إنتاج كاملة: مرحلة وحالة وترتيب واعتماديات.
* مفردات المراحل التسع هي مفردات خطة الفيلم في الوردة
  (``film_plan`` — قراءة فقط، لا استيراد ولا نسخ كود):
  storyboard ثم animatic ثم animation ثم lighting ثم
  rendering ثم compositing ثم sound ثم grade ثم export.

قواعد اللوحة:

* البطاقة ``{id, title, stage, status, order, depends_on}``؛
  ``order`` ترتيب 0..n-1 بلا فجوات ولا تكرار، و``depends_on``
  قائمة معرّفات بطاقات سابقة في الترتيب — فالاعتمادية لا
  تشير أبدًا إلى بطاقة لاحقة، وبهذا يستحيل وجود دورة.
* الحالات: ``todo`` ثم ``in_progress`` ثم ``review`` ثم
  ``done``، و``blocked`` لأي بطاقة متوقفة على عائق خارجي.
* بطاقة لا تُعلَّم ``done`` قبل اكتمال كل اعتمادياتها،
  وبطاقة نشطة (قيد التنفيذ أو المراجعة أو منجزة) لا تعتمد
  على بطاقة ``blocked`` — والفحص يبلّغ لا يخترع.
* العمليات (``add``/``move``/``reorder``/``set_status``)
  تعيد لوحة جديدة ولا تغيّر اللوحة الداخلة؛ أي مخالفة
  ترفع ``ValueError`` تسمّي البطاقة والمخالفة والبديل.

المكتبة القياسية فقط. تخطيط وفحص فقط: لا رندر فعلي،
لا شبكة، لا خدمات مدفوعة، لا توليد فيديو.
"""

SHOT_BOARD_KIND = "white-rose-shot-board/1"

# المراحل التسع بالترتيب — الأسماء هي مفردات خطة الفيلم في
# الوردة؛ الوصف العربي هنا من تنفيذ الوردة.
STAGES = (
    ("storyboard", "ترتيب اللقطات وما يحدث في كل منها"),
    ("animatic", "توقيت اللقطات وعدد إطارات كل منها"),
    ("animation", "حركة الشخصيات والمشاهد"),
    ("lighting", "إضاءة كل لقطة ومزاجها"),
    ("rendering", "رسم الإطارات — تخطيط فقط بلا رندر فعلي"),
    ("compositing", "ترتيب الطبقات ودمجها"),
    ("sound", "تصميم الصوت والمزج"),
    ("grade", "تدرج الألوان"),
    ("export", "التصدير النهائي والتحقق منه"),
)

STAGE_ORDER = tuple(name for name, _p in STAGES)
STAGE_PURPOSE = dict(STAGES)

STATUSES = ("todo", "in_progress", "review", "done", "blocked")
STATUS_AR = {"todo": "لم تبدأ", "in_progress": "قيد التنفيذ",
             "review": "قيد المراجعة", "done": "منجزة",
             "blocked": "متوقفة"}


def _text(value):
    return str(value or "").strip()


def _norm_card(raw, order):
    """طبّع بطاقة خام إلى بطاقة لوحة؛ أخطاء البنية ValueError."""
    if not isinstance(raw, dict):
        raise ValueError("shot_board: each card must be a dict")
    card_id = _text(raw.get("id"))
    if not card_id:
        raise ValueError("shot_board: each card needs a non-empty id")
    title = _text(raw.get("title"))
    if not title:
        raise ValueError("shot_board: card %r needs a non-empty title"
                         % card_id)
    stage = _text(raw.get("stage"))
    if stage not in STAGE_ORDER:
        raise ValueError(
            "shot_board: card %r has unknown stage %r (use one of: %s)"
            % (card_id, stage, ", ".join(STAGE_ORDER)))
    status = _text(raw.get("status")) or "todo"
    if status not in STATUSES:
        raise ValueError(
            "shot_board: card %r has unknown status %r (use one of: %s)"
            % (card_id, status, ", ".join(STATUSES)))
    deps = raw.get("depends_on") or []
    if not isinstance(deps, list) or any(
            not isinstance(d, str) or not _text(d) for d in deps):
        raise ValueError("shot_board: card %r needs depends_on as a "
                         "list of card ids" % card_id)
    return {"id": card_id, "title": title, "stage": stage,
            "status": status, "order": order,
            "depends_on": [_text(d) for d in deps]}


def _copy_board(board):
    return {"kind": board.get("kind", SHOT_BOARD_KIND),
            "title": board.get("title", ""),
            "cards": [dict(c) for c in board.get("cards") or []]}


def _renumber(cards):
    for i, card in enumerate(cards):
        card["order"] = i
    return cards


def _find_cycle(cards):
    """أول دورة اعتماد في اللوحة (قائمة معرّفات) أو None."""
    by_id = {c["id"]: c for c in cards}
    state = {}  # 0 غير مزور، 1 في المسار الحالي، 2 منتهٍ

    def visit(card_id, path):
        state[card_id] = 1
        for dep in by_id[card_id]["depends_on"]:
            if dep not in by_id:
                continue
            if state.get(dep) == 1:
                return path + [dep]
            if state.get(dep) != 2:
                found = visit(dep, path + [dep])
                if found:
                    return found
        state[card_id] = 2
        return None

    for card in cards:
        if state.get(card["id"]) != 2:
            found = visit(card["id"], [card["id"]])
            if found:
                return found
    return None


def _check_findings(board):
    """ملاحظات اللوحة دون رفع استثناء — أساس الفحص والتقرير."""
    findings = []

    def add(code, severity, message, hint, card=""):
        findings.append({"card": card, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    cards = board.get("cards") if isinstance(board, dict) else None
    if not isinstance(cards, list) or not cards:
        add("empty-board", "error", "اللوحة بلا بطاقات",
            "أضف بطاقة واحدة على الأقل")
        return findings
    seen = {}
    for card in cards:
        if not isinstance(card, dict):
            add("bad-card", "error", "بطاقة ليست قاموسًا",
                "كل بطاقة قاموس {id, title, stage, status, order, "
                "depends_on}")
            continue
        card_id = _text(card.get("id"))
        if not card_id:
            add("empty-id", "error", "بطاقة بلا معرّف",
                "كل بطاقة تحتاج id غير فارغ")
            continue
        if card_id in seen:
            add("duplicate-id", "error",
                "معرّف %r مكرر" % card_id,
                "معرّف كل بطاقة فريد", card_id)
        seen[card_id] = card
        if not _text(card.get("title")):
            add("empty-title", "error",
                "بطاقة %r بلا عنوان" % card_id,
                "اكتب عنوانًا يصف اللقطة", card_id)
        if _text(card.get("stage")) not in STAGE_ORDER:
            add("bad-stage", "error",
                "بطاقة %r مرحلتها %r ليست من المراحل التسع"
                % (card_id, card.get("stage")),
                "استخدم إحدى المراحل: %s" % ", ".join(STAGE_ORDER),
                card_id)
        if _text(card.get("status")) not in STATUSES:
            add("bad-status", "error",
                "بطاقة %r حالتها %r غير معروفة"
                % (card_id, card.get("status")),
                "استخدم إحدى الحالات: %s" % ", ".join(STATUSES),
                card_id)
    orders = [c.get("order") for c in cards
              if isinstance(c, dict)]
    if (sorted(o for o in orders if isinstance(o, int))
            != list(range(len(cards)))
            or any(not isinstance(o, int) or isinstance(o, bool)
                   for o in orders)):
        add("order-gap", "error",
            "الترتيب ليس 0..%d بلا فجوات ولا تكرار: %s"
            % (len(cards) - 1, orders),
            "أعد ترقيم البطاقات من 0 بالترتيب", "")
    by_id = seen
    order_of = {c["id"]: c.get("order") for c in cards
                if isinstance(c, dict) and _text(c.get("id"))}
    for card in cards:
        if not isinstance(card, dict):
            continue
        card_id = _text(card.get("id"))
        if not card_id:
            continue
        deps = card.get("depends_on") or []
        if not isinstance(deps, list):
            add("bad-depends", "error",
                "بطاقة %r اعتمادياتها ليست قائمة" % card_id,
                "depends_on قائمة معرّفات", card_id)
            continue
        for dep in deps:
            dep = _text(dep)
            if dep == card_id:
                add("self-dependency", "error",
                    "بطاقة %r تعتمد على نفسها" % card_id,
                    "احذف الاعتماد على النفس", card_id)
            elif dep not in by_id:
                add("unknown-dependency", "error",
                    "بطاقة %r تعتمد على %r غير الموجودة"
                    % (card_id, dep),
                    "أضف البطاقة المفقودة أو احذف الاعتماد",
                    card_id)
            elif (isinstance(order_of.get(dep), int)
                    and isinstance(card.get("order"), int)
                    and order_of[dep] >= card["order"]):
                add("dependency-order", "error",
                    "بطاقة %r تعتمد على %r وهي لاحقة لها في "
                    "الترتيب — الاعتمادية يجب أن تسبق"
                    % (card_id, dep),
                    "انقل الاعتمادية قبل البطاقة أو أعد الترتيب",
                    card_id)
        if _text(card.get("status")) == "done":
            for dep in deps:
                dep_card = by_id.get(_text(dep))
                if dep_card is not None and _text(
                        dep_card.get("status")) != "done":
                    add("done-before-dependency", "error",
                        "بطاقة %r منجزة واعتماديتها %r حالتها %s"
                        % (card_id, dep,
                           STATUS_AR.get(_text(dep_card.get("status")),
                                         _text(dep_card.get("status")))),
                        "أنجز الاعتماديات أولًا أو أعد البطاقة إلى "
                        "قيد التنفيذ", card_id)
                    break
        if _text(card.get("status")) in ("in_progress", "review",
                                         "done"):
            for dep in deps:
                dep_card = by_id.get(_text(dep))
                if dep_card is not None and _text(
                        dep_card.get("status")) == "blocked":
                    add("blocked-dependency", "error",
                        "بطاقة %r نشطة واعتماديتها %r متوقفة"
                        % (card_id, dep),
                        "حلّ عائق الاعتمادية أو أوقف البطاقة",
                        card_id)
                    break
    cycle = _find_cycle([c for c in cards if isinstance(c, dict)
                         and _text(c.get("id"))])
    if cycle:
        add("dependency-cycle", "error",
            "دورة اعتماد: %s" % " ← ".join(cycle),
            "اكسر الدورة بحذف اعتماد واحد منها", cycle[0])
    return findings


def _validate(board):
    """ارفع ValueError على أول خطأ في اللوحة (للبناة والعمليات)."""
    findings = _check_findings(board)
    errors = [f for f in findings if f["severity"] == "error"]
    if errors:
        raise ValueError("shot_board: %s" % errors[0]["message"])


def _require_board(board):
    if (not isinstance(board, dict)
            or board.get("kind") != SHOT_BOARD_KIND
            or not isinstance(board.get("cards"), list)):
        raise ValueError("not a shot_board dict")


def shot_board_plan(cards, title=""):
    """ابنِ لوحة لقطات من بطاقات خام.

    ``cards`` قائمة ``{"id", "title", "stage", "status"?,
    "depends_on"?}``؛ ``order`` إن وُجد في كل البطاقات يجب
    أن يكون تبديلًا لـ 0..n-1 وإلا فالترتيب هو ترتيب الإدخال.
    يعيد ``{"kind", "title", "cards"}`` ببطاقات مطبّعة
    مرتبة حسب ``order``. مخالفة البنية أو الاعتماديات أو
    ترتيبها أو إنجاز بطاقة قبل اعتمادياتها: ``ValueError``.
    """
    if not isinstance(cards, list) or not cards:
        raise ValueError("shot_board: at least one card is required")
    has_order = [("order" in c) if isinstance(c, dict) else False
                 for c in cards]
    if any(has_order) and not all(has_order):
        raise ValueError("shot_board: order must be given for all "
                         "cards or for none of them")
    if all(has_order):
        orders = [c["order"] for c in cards]
        if (sorted(o for o in orders if isinstance(o, int)
                   and not isinstance(o, bool)) != list(range(len(cards)))
                or any(not isinstance(o, int)
                       or isinstance(o, bool) for o in orders)):
            raise ValueError(
                "shot_board: orders must be a permutation of 0..%d"
                % (len(cards) - 1))
        indexed = sorted(enumerate(cards), key=lambda p: p[1]["order"])
        normed = [_norm_card(c, i) for i, (_j, c) in enumerate(indexed)]
    else:
        normed = [_norm_card(c, i) for i, c in enumerate(cards)]
    ids = [c["id"] for c in normed]
    if len(set(ids)) != len(ids):
        dup = next(x for x in ids if ids.count(x) > 1)
        raise ValueError("shot_board: duplicate card id %r" % dup)
    board = {"kind": SHOT_BOARD_KIND, "title": _text(title),
             "cards": normed}
    _validate(board)
    return board


# اسم قصير للباني نفسه.
plan = shot_board_plan


def shot_board_from_shots(shots, stage="storyboard", title=""):
    """ابنِ لوحة من لقطات خطة فيلم ``{"label"|"title"}``.

    كل لقطة بطاقة ``shot-01``… بالمرحلة المعطاة، وكل بطاقة
    تعتمد على سابقتها — فسلسلة اللقطات تُنفَّذ بالترتيب.
    المرحلة يجب أن تكون من المراحل التسع.
    """
    if stage not in STAGE_ORDER:
        raise ValueError("shot_board: unknown stage %r" % stage)
    if not isinstance(shots, list) or not shots:
        raise ValueError("shot_board: at least one shot is required")
    cards = []
    for i, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError("shot_board: shot %d must be a dict" % i)
        label = _text(shot.get("label") or shot.get("title"))
        if not label:
            raise ValueError("shot_board: shot %d needs a label" % i)
        cards.append({"id": "shot-%02d" % (i + 1), "title": label,
                      "stage": stage, "status": "todo",
                      "depends_on": (["shot-%02d" % i] if i else [])})
    return shot_board_plan(cards, title=title)


def shot_board_add(board, card):
    """أضف بطاقة في نهاية اللوحة؛ يعيد لوحة جديدة.

    البطاقة الجديدة تأخذ ``order`` التالي؛ معرّف مكرر أو
    مرحلة/حالة مجهولة أو اعتماد على غير موجود أو إنجاز قبل
    الاعتماديات: ``ValueError``. اللوحة الداخلة لا تتغير.
    """
    _require_board(board)
    new = _copy_board(board)
    new["cards"].append(_norm_card(card, len(new["cards"])))
    _validate(new)
    return new


def shot_board_move(board, card_id, new_order):
    """انقل بطاقة إلى موضع جديد وأعد ترقيم الباقي.

    يعيد لوحة جديدة؛ موضع خارج 0..n-1 أو معرّف مفقود أو
    اعتماد صار لاحقًا بعد النقل: ``ValueError``.
    """
    _require_board(board)
    if not isinstance(new_order, int) or isinstance(new_order, bool):
        raise ValueError("shot_board: new_order must be an int")
    new = _copy_board(board)
    cards = new["cards"]
    if not 0 <= new_order < len(cards):
        raise ValueError("shot_board: new_order %r out of 0..%d"
                         % (new_order, len(cards) - 1))
    pos = next((i for i, c in enumerate(cards)
                if c["id"] == card_id), None)
    if pos is None:
        raise ValueError("shot_board: unknown card %r" % card_id)
    card = cards.pop(pos)
    cards.insert(new_order, card)
    _renumber(cards)
    _validate(new)
    return new


def shot_board_reorder(board, ids):
    """أعد ترتيب اللوحة كلها حسب قائمة المعرّفات المعطاة.

    يجب أن تكون تبديلًا كاملًا لمعرّفات اللوحة؛ ناقص أو
    زائد أو مكرر أو اعتماد صار لاحقًا: ``ValueError``.
    """
    _require_board(board)
    if not isinstance(ids, list) or any(
            not isinstance(x, str) for x in ids):
        raise ValueError("shot_board: ids must be a list of strings")
    current = [c["id"] for c in board["cards"]]
    if sorted(ids) != sorted(current):
        raise ValueError(
            "shot_board: reorder ids must be exactly the board ids "
            "(missing: %s; extra: %s)"
            % (sorted(set(current) - set(ids)),
               sorted(set(ids) - set(current))))
    new = _copy_board(board)
    by_id = {c["id"]: c for c in new["cards"]}
    new["cards"] = _renumber([by_id[x] for x in ids])
    _validate(new)
    return new


def shot_board_set_status(board, card_id, status):
    """غيّر حالة بطاقة؛ يعيد لوحة جديدة.

    حالة مجهولة أو بطاقة مفقودة: ``ValueError``. ``done``
    تتطلب اكتمال كل الاعتماديات؛ وإرجاع بطاقة منجزة إلى
    حالة أخرى بينما معتمدوها منجزون: ``ValueError``.
    """
    _require_board(board)
    if status not in STATUSES:
        raise ValueError(
            "shot_board: unknown status %r (use one of: %s)"
            % (status, ", ".join(STATUSES)))
    new = _copy_board(board)
    card = next((c for c in new["cards"] if c["id"] == card_id), None)
    if card is None:
        raise ValueError("shot_board: unknown card %r" % card_id)
    card["status"] = status
    _validate(new)
    return new


def shot_board_ready(board):
    """بطاقات جاهزة للبدء: حالتها ``todo`` واعتمادياتها منجزة.

    تعيد نسخ البطاقات بالترتيب؛ لوحة بلا بطاقات جاهزة
    تعيد قائمة فارغة لا خطأ.
    """
    _require_board(board)
    by_id = {c["id"]: c for c in board["cards"]}
    ready = []
    for card in board["cards"]:
        if card.get("status") != "todo":
            continue
        if all(by_id.get(d, {}).get("status") == "done"
               for d in card.get("depends_on") or []):
            ready.append(dict(card))
    return ready


def shot_board_check(board):
    """افحص لوحة؛ الأخطاء تمنع التسليم.

    يعيد ``{"ok", "errors", "warnings", "findings", "cards"}``.
    أكواد الملاحظات: ``empty-board`` و``duplicate-id`` و
    ``empty-title`` و``bad-stage`` و``bad-status`` و``order-gap``
    و``unknown-dependency`` و``self-dependency`` و
    ``dependency-order`` و``dependency-cycle`` و
    ``done-before-dependency`` و``blocked-dependency``.
    """
    _require_board(board)
    findings = _check_findings(board)
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "cards": len(board["cards"])}


def shot_board_report(board):
    """تقرير كامل: أعداد بالحالة والمرحلة + الجاهز + الفحص + نص."""
    _require_board(board)
    check = shot_board_check(board)
    by_status = {s: 0 for s in STATUSES}
    by_stage = {s: 0 for s in STAGE_ORDER}
    blocked = []
    for card in board["cards"]:
        if card.get("status") in by_status:
            by_status[card["status"]] += 1
        if card.get("stage") in by_stage:
            by_stage[card["stage"]] += 1
        if card.get("status") == "blocked":
            blocked.append(card["id"])
    by_stage = {k: v for k, v in by_stage.items() if v}
    result = {"capability": "direct.shot_board",
              "kind": SHOT_BOARD_KIND, "title": board.get("title", ""),
              "cards": len(board["cards"]), "by_status": by_status,
              "by_stage": by_stage,
              "ready": [c["id"] for c in shot_board_ready(board)],
              "blocked": blocked,
              "done": by_status["done"],
              "errors": check["errors"], "warnings": check["warnings"],
              "findings": check["findings"], "ok": check["ok"]}
    result["text"] = shot_board_text(board)
    return result


def shot_board_text(board):
    """سطر ملخص + سطر لكل بطاقة جاهزة وكل ملاحظة."""
    _require_board(board)
    check = shot_board_check(board)
    status = ("جاهزة للتسليم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["لوحة لقطات %r: %d بطاقة، %d منجزة، %s"
             % (board.get("title") or "بلا عنوان",
                len(board["cards"]),
                sum(1 for c in board["cards"]
                    if c.get("status") == "done"), status)]
    ready = shot_board_ready(board)
    if ready:
        lines.append("جاهز للبدء: %s"
                     % ", ".join("%s (%s)" % (c["id"], c["title"])
                                 for c in ready))
    for f in check["findings"]:
        lines.append("[%s] %s: %s"
                     % (f["code"], f["card"] or "اللوحة", f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _shot_board_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("shot_board needs a dict payload")
    if "board" in payload:
        _require_board(payload["board"])
        return shot_board_report(payload["board"])
    if "cards" not in payload:
        raise ValueError("shot_board needs {'cards': [...]} or "
                         "{'board': {...}}")
    return shot_board_report(shot_board_plan(payload["cards"],
                                             payload.get("title", "")))


HANDLERS = {"direct.shot_board": _shot_board_handler}
INFO = {
    "direct.shot_board": ("لوحة لقطات: بطاقات بمرحلة وحالة وترتيب "
                          "واعتماديات", "cards, title?"),
}
