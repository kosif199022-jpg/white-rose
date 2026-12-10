"""كتابة برومو + برومبت Midjourney — إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء.

النموذج المدروس (دراسة فقط، لا نسخ ولا استيراد):
* كتابة البرومو من دراسة ميدانية لمجموعة عامة — 340 منشورًا و278 تعليقًا
  مقروءًا: الصورة أولًا، سطر عنوان واحد قصير، طلب واحد، القيمة مخفية
  خلف بوابة في التعليقات، هاشتاجات مكدّسة في النهاية، بلا روابط أو أسعار
  في المتن. والقواعد 26–31 من المسح الموسّع: بوابة رسائل خاصة، سلسلة
  مسمّاة باسم ثابت، عنوان من كلمة واحدة يكفي مع صورة قوية، سؤال هوية
  بدل البوابة، وتسامح إملائي لكلمة البوابة (30) ولخطاف العنوان (31).
* صياغة برومبت Midjourney من دراسة ميدانية لمجموعة عامة — 62 منشورًا
  و81 تعليقًا: الموضوع أولًا، فكرة واحدة في جملة واحدة، ثم الصفات
  والمكان والإضاءة والأسلوب والكاميرا، ثم البارامترات في النهاية
  بترتيب ثابت (--ar أولًا، --v دائمًا، النفي في --no فقط).

المكتبة القياسية فقط. نصوص فقط: لا نشر فعلي ولا توليد صور.
"""

import re

# ---------------------------------------------------------- حدود مقيسة
TITLE_LIMIT = 60          # العنوان سطر واحد قصير
BODY_SOFT_LIMIT = 300     # نص أطول من هذا بلا صورة هو الشكل الفاشل
BODY_HARD_LIMIT = 1300    # نص بهذا الطول جدار لا يُقرأ
KEYWORD_LIMIT = 12        # كلمة البوابة كلمة واحدة سهلة
VALUE_SPLIT_LIMIT = 300   # قيمة أطول من هذا تُقسَّم إلى أجزاء
STYLIZE_MIN, STYLIZE_MAX = 0, 1000
CHAOS_MIN, CHAOS_MAX = 0, 100

AR_ORDERS = ("جرب", "علق", "تابع", "اكتب", "احفظ", "شارك",
             "شاهد", "اسمع", "اطلب", "خمن")
EN_ORDERS = ("try", "comment", "follow", "grab", "get", "tap", "drop",
             "save", "share", "ask", "see", "make", "create", "check",
             "look", "watch", "download", "claim", "type", "write")
ASK_WORDS_AR = ("علق", "تابع", "شارك", "اشترك")
ASK_WORDS_EN = ("comment", "follow", "share", "subscribe", "like")
REACH_TAGS = ("everyone", "followers", "highlights", "followme", "الجميع")
GATES = ("comment", "follow", "dm", "identity")

# قواعد 26-31 كبيانات قابلة للقياس (الفحوص في _check_promo_plan
# وkeyword_matches و_title_hook_ok).
PROMO_RULES_26_31 = {
    26: "بوابة الرسائل الخاصة تجلب أعلى التعليقات — تُسمّى صراحة في سطر الطلب",
    27: "سلسلة مسمّاة باسم ثابت يظهر في العنوان أو المشهد",
    28: "عنوان من كلمة واحدة يكفي مع صورة قوية، لا بلا صورة",
    29: "سؤال هوية بدل البوابة — سؤال فعلي وبلا كلمة بوابة منافسة",
    30: "تحمّل إملاء كلمة البوابة: تشكيل وتطويل وهمزات وتاء مربوطة وخطأ حرف واحد",
    31: "تحمّل خطأ خطاف العنوان: فعل أمر بخطأ حرف واحد يبقى خطافًا",
}
# ترتيب البوابات بعدد التعليقات المتوقع (26: الرسائل الخاصة أولًا).
GATE_COMMENT_RANK = {"dm": 1, "comment": 2, "identity": 3, "follow": 4}

_LINK_RX = re.compile(r"https?://|www\.|t\.me/|bit\.ly/", re.IGNORECASE)
_PRICE_RX = re.compile(
    r"[$€£¥]\s?\d|\d+\s?(USD|EUR|GBP|EGP|SAR)\b|السعر|اشتر|ادفع|buy now"
    r"|price\s*:|فقط\s+\d+\s?(جنيه|ريال|دولار)",
    re.IGNORECASE)
_TAG_RX = re.compile(r"#([A-Za-z0-9_\u0600-\u06FF]+)")
_WORD_RX = re.compile(r"[A-Za-z\u0600-\u06FF][A-Za-z\u0600-\u06FF'\-]*")

# ترتيب البارامترات القانوني في ذيل برومبت Midjourney.
_PARAM_ORDER = ("ar", "v", "profile", "stylize", "chaos", "raw", "no")
_PARAM_ALIAS = {"s": "stylize", "c": "chaos"}
_PARAM_SHAPE = {
    "ar": "ratio", "v": "version", "profile": "code",
    "stylize": "int", "chaos": "int", "raw": "flag", "no": "words",
    "style": "word", "iw": "number", "seed": "int", "q": "number",
    "weird": "int", "niji": "word", "tile": "flag",
    "stop": "int", "repeat": "int", "video": "flag",
    "hd": "flag", "cref": "token", "sref": "token",
}
_RATIO_RX = re.compile(r"^\d+:\d+$")
_VERSION_RX = re.compile(r"^\d+(\.\d+)?$")
_CODE_RX = re.compile(r"^[A-Za-z0-9]{3,12}$")
_INT_RX = re.compile(r"^-?\d+$")
_NUM_RX = re.compile(r"^\d+(\.\d+)?$")
# النفي داخل النص: Midjourney لا يفهمه، فيُنقل إلى --no.
_NEG_RX = re.compile(
    r"\b(?:not|no|without)\s+([a-z]+(?:-[a-z]+)?"
    r"(?:\s+[a-z]+(?:-[a-z]+)?)?)",
    re.IGNORECASE)
_NEG_WORD_RX = re.compile(r"\b(?:not|no|without|don't|never)\b",
                          re.IGNORECASE)
# أوامر إجرائية: Midjourney يقرأ وصفًا لا تعليمات.
_PROC_RX = re.compile(
    r"\b(?:use\s+(?:the|this|that|a|an)|make\s+sure|ensure|do\s+not"
    r"|step\s*\d+|instead\s+of|keep\s+(?:the|it|this)"
    r"|change\s+(?:the|it|this))\b",
    re.IGNORECASE)
_PARAM_RX = re.compile(r"--\w+")


def _note(code, severity, message):
    return {"code": code, "severity": severity, "message": message}


def _strip_marks(text):
    """جرّد التشكيل والتطويل للمقارنة المتسامحة (قاعدة 30)."""
    text = str(text or "").replace("\u0640", "")
    return "".join(ch for ch in text
                   if not ("\u064b" <= ch <= "\u0652"))


_FOLD = str.maketrans({"\u0629": "\u0647", "\u0649": "\u064a",
                       "\u0623": "\u0627", "\u0625": "\u0627",
                       "\u0622": "\u0627", "\u0624": "\u0648",
                       "\u0626": "\u064a"})


def _fold_word(word):
    """طيّ إملائي عربي متسامح (قاعدة 30): ة/ه، ى/ي، الهمزات،
    بلا تشكيل ولا تطويل، وبأحرف صغيرة."""
    return _strip_marks(word).strip().casefold().translate(_FOLD)


def _keyword_key(word):
    """مفتاح كلمة البوابة بعد الطيّ الإملائي المتسامح (قاعدة 30)."""
    return _fold_word(word)


def _edit_distance(a, b):
    """مسافة تحرير بسيطة (إدخال/حذف/استبدال) — مكتبة قياسية فقط."""
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _near(word, target, min_len=4):
    """قرب إملائي: تطابق بعد الطيّ، أو خطأ حرف واحد لكلمة من
    أربعة أحرف فأكثر (الأقصر من ذلك يلتبس بغيره)."""
    a, b = _fold_word(word), _fold_word(target)
    if a == b:
        return True
    return len(b) >= min_len and _edit_distance(a, b) <= 1


def keyword_matches(comment, keyword):
    """هل تعليق الجمهور يطابق كلمة البوابة بتسامح قاعدة 30؟

    يقبل التشكيل والتطويل وحالة الأحرف وبدائل ة/ه وى/ي والهمزات،
    وخطأ حرف واحد في كلمة من أربعة أحرف فأكثر، سواء جاءت الكلمة
    وحدها في التعليق أو ضمن كلماته. كلمة بوابة فارغة لا تطابق شيئًا.
    """
    key = _fold_word(keyword)
    if not key:
        return False
    tokens = _WORD_RX.findall(_strip_marks(comment))
    return any(_near(tok, key) for tok in tokens)


def promo_gate_rank(gate):
    """رتبة البوابة بعدد التعليقات المتوقع (قاعدة 26: dm أولًا)."""
    if gate not in GATE_COMMENT_RANK:
        raise ValueError("promo_post: gate must be one of %s, got %r"
                         % (list(GATES), gate))
    return GATE_COMMENT_RANK[gate]


def _clean_tags(hashtags):
    if hashtags is None:
        return ()
    if isinstance(hashtags, str):
        hashtags = [hashtags]
    out = []
    for tag in hashtags:
        tag = str(tag).strip()
        if not tag:
            continue
        if not tag.startswith("#"):
            tag = "#" + tag
        out.append(tag)
    return tuple(out)


def _first_word(text):
    words = _WORD_RX.findall(_strip_marks(text).lower())
    return words[0] if words else ""


# ============================================================ البرومو

def _ask_line(gate, keyword, question):
    arrow = " \U0001f447"
    if gate == "comment":
        line = ("علّق بكلمة %s وسيصلك البرومبت" % keyword.strip()
                if keyword.strip() else "علّق وسيصلك البرومبت")
    elif gate == "follow":
        line = "تابعني وسيصلك البرومبت"
    elif gate == "dm":
        line = ("علّق بكلمة %s وسأرسلها لك في رسالتك" % keyword.strip()
                if keyword.strip() else "علّق وسأرسلها لك في رسالتك")
    else:  # identity
        line = (question or "").strip()
    return line + arrow


def promo_post_plan(title, image="", value="", gate="comment", keyword="",
                    hashtags=(), seasonal=None, series=None,
                    identity_question=None, has_image=True, signature=None,
                    value_in="comments", repost_of=None, extra="",
                    ask_line=None):
    """خطط منشور برومو واحد بقواعد الدراسة الميدانية.

    ``title`` سطر عنوان واحد قصير. ``image`` وصف حسي قصير للصورة
    المعروضة أولًا. ``value`` القيمة المخفية (البرومبت أو التفاصيل)
    — مكانها التعليقات دائمًا ما لم يُضبط ``value_in`` على
    ``"body"`` (وهو الخطأ الذي يرصده الفحص). ``gate`` الطلب الوحيد:
    ``"comment"`` أو ``"follow"`` أو ``"dm"`` (بوابة رسائل خاصة،
    قاعدة 26) أو ``"identity"`` (سؤال هوية بدل البوابة، قاعدة 29).
    ``keyword`` كلمة البوابة الواحدة السهلة. ``series`` اسم السلسلة
    الثابت (قاعدة 27) ويجب أن يظهر في العنوان أو المشهد.
    ``hashtags`` تُكدَّس في نهاية المتن. ``seasonal`` المناسبة
    الجارية ويجب أن تظهر في العنوان أو المشهد. ``signature``
    الهاشتاج الثابت الذي يتكرر في معظم المنشورات. ``repost_of``
    يُسجَّل فقط لتوثيق إعادة نشر حرفية يرصدها الفحص.
    الأخطاء ترفع ``ValueError`` وتسمّي البديل.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("promo_post: title must be a non-empty string")
    if gate not in GATES:
        raise ValueError("promo_post: gate must be one of %s, got %r"
                         % (list(GATES), gate))
    if gate == "identity" and not (identity_question or "").strip():
        raise ValueError("promo_post: identity gate needs "
                         "identity_question")
    if value_in not in ("comments", "body"):
        raise ValueError("promo_post: value_in must be 'comments' "
                         "or 'body'")
    for name, val in (("image", image), ("value", value),
                      ("keyword", keyword), ("extra", extra)):
        if not isinstance(val, str):
            raise ValueError("promo_post: %s must be a string" % name)
    for name, val in (("seasonal", seasonal), ("series", series),
                      ("identity_question", identity_question),
                      ("signature", signature), ("repost_of", repost_of),
                      ("ask_line", ask_line)):
        if val is not None and not isinstance(val, str):
            raise ValueError("promo_post: %s must be a string or None"
                             % name)

    title = title.strip()
    scene = image.strip()
    tags = _clean_tags(hashtags)
    sign = None
    if signature:
        sign = signature.strip()
        if not sign.startswith("#"):
            sign = "#" + sign
    ask = (ask_line.strip() if ask_line is not None
           else _ask_line(gate, keyword, identity_question))
    plan = {
        "kind": "promo_post",
        "title": title,
        "scene_line": scene,
        "image_description": scene,
        "has_image": bool(has_image),
        "gate": gate,
        "gate_comment_rank": GATE_COMMENT_RANK[gate],
        "gate_keyword": keyword.strip(),
        "keyword_key": _keyword_key(keyword),
        "ask_line": ask,
        "value": value,
        "value_in": value_in,
        "hashtags": tags,
        "signature_hashtag": sign,
        "seasonal_tie": (seasonal.strip() if seasonal else None),
        "series_name": (series.strip() if series else None),
        "identity_question": ((identity_question or "").strip() or None),
        "repost_of": (repost_of.strip() if repost_of else None),
        "body_extra": extra.strip(),
        "body": "",
        "findings": [],
        "ok": None,
    }
    plan["body"] = render_promo_post(plan)
    plan["findings"] = promo_post_check(plan)
    plan["ok"] = not [f for f in plan["findings"]
                      if f["severity"] == "error"]
    return plan


def render_promo_post(plan):
    """ركّب متن المنشور: عنوان، مشهد، سطر الطلب، القيمة (إن وُضعت
    خطأً في المتن)، نص إضافي، ثم الهاشتاجات في النهاية."""
    parts = [plan["title"]]
    if plan.get("scene_line"):
        parts.append(plan["scene_line"])
    if plan.get("ask_line"):
        parts.append(plan["ask_line"])
    if plan.get("value_in") == "body" and plan.get("value"):
        parts.append(plan["value"])
    if plan.get("body_extra"):
        parts.append(plan["body_extra"])
    if plan.get("hashtags"):
        parts.append(" ".join(plan["hashtags"]))
    return "\n".join(parts)


def _title_hook_ok(title, ask, has_image):
    """الخطاف: فعل أمر أولًا أو سهم للأسفل؛ وعنوان من كلمة واحدة
    يكفي مع صورة قوية (قاعدة 28)؛ وخطأ حرف واحد في فعل الأمر
    لا يكسر الخطاف (قاعدة 31)."""
    plain = _strip_marks(title)
    if len(plain.split()) <= 1 and has_image:
        return True
    first = _first_word(title)
    if first in AR_ORDERS or first in EN_ORDERS:
        return True
    # قاعدة 31: فعل أمر بخطأ حرف واحد يبقى خطافًا.
    if first and any(_near(first, order, min_len=3)
                     for order in AR_ORDERS + EN_ORDERS):
        return True
    if "\U0001f447" in title or "\u2193" in title \
            or "\U0001f447" in ask or "\u2193" in ask:
        return True
    return False


def _asks_in(text):
    """أفعال الطلب المذكورة في نص (بلا تشكيل)."""
    plain = _strip_marks(text).lower()
    found = []
    for verb in ASK_WORDS_AR + ASK_WORDS_EN:
        if re.search(r"(?:^|[\s.,!؟،؛:])%s(?:$|[\s.,!؟،؛:])"
                     % re.escape(verb), plain):
            found.append(verb)
    return found


def _check_promo_plan(plan):
    findings = []
    title = plan.get("title", "") or ""
    body = plan.get("body") or render_promo_post(plan)
    scene = plan.get("scene_line", "") or ""
    ask = plan.get("ask_line", "") or ""
    keyword = plan.get("gate_keyword", "") or ""
    tags = plan.get("hashtags") or ()
    gate = plan.get("gate", "comment")

    if "\n" in title or len(title) > TITLE_LIMIT:
        findings.append(_note(
            "title-long", "error",
            "العنوان %d حرفًا (الحد %d) أو ممتد على سطور"
            % (len(title), TITLE_LIMIT)))
    if not _title_hook_ok(title, ask, plan.get("has_image", True)):
        findings.append(_note(
            "hook-weak", "warning",
            "العنوان بلا فعل أمر وبلا سهم للأسفل",
            ))
    verbs = _asks_in(ask)
    if len(set(verbs)) > 1:
        findings.append(_note(
            "too-many-asks", "error",
            "سطر الطلب يطلب %s معًا — طلب واحد فقط"
            % " + ".join(sorted(set(verbs)))))
    if gate in ("comment", "dm"):
        if not keyword:
            findings.append(_note(
                "keyword-missing", "error",
                "بوابة %s بلا كلمة" % gate))
        elif " " in keyword.strip() \
                or len(keyword.strip()) > KEYWORD_LIMIT:
            findings.append(_note(
                "keyword-hard", "error",
                "كلمة البوابة %r ليست كلمة واحدة سهلة" % keyword))
    # قاعدة 26: بوابة الرسائل الخاصة تُسمّى صراحة في سطر الطلب،
    # وإلا لم يعرف الجمهور أين تصله القيمة فلا يعلّق.
    if gate == "dm" and not any(
            w in _fold_word(ask)
            for w in ("رسال", "خاص", "dm", "private", "message")):
        findings.append(_note(
            "dm-gate-unstated", "error",
            "بوابة رسائل خاصة بلا ذكر للرسالة في سطر الطلب"))
    # قاعدة 29: سؤال الهوية سؤال فعلي، وبلا كلمة بوابة منافسة.
    if gate == "identity":
        if keyword:
            findings.append(_note(
                "identity-with-keyword", "error",
                "سؤال هوية مع كلمة بوابة %r — طلبان متنافسان" % keyword))
        question = plan.get("identity_question") or ask
        if "؟" not in question and "?" not in question:
            findings.append(_note(
                "identity-not-question", "warning",
                "سؤال الهوية بلا علامة استفهام"))
    # قاعدة 28: كلمة واحدة بلا صورة لا تحمل المنشور.
    if len(_strip_marks(title).split()) <= 1 \
            and not plan.get("has_image", True):
        findings.append(_note(
            "one-word-no-image", "warning",
            "عنوان من كلمة واحدة بلا صورة — الكلمة تكفي مع صورة فقط"))
    if plan.get("value_in") == "body" and plan.get("value"):
        findings.append(_note(
            "value-exposed", "error",
            "القيمة في المتن بدل التعليقات"))
    if tags:
        block = " ".join(tags)
        before = body.rstrip()
        if before.endswith(block):
            before = before[:-len(block)].rstrip()
        stray = _TAG_RX.findall(before)
        if stray:
            findings.append(_note(
                "hashtags-mid-text", "error",
                "هاشتاجات %s قبل الكتلة الأخيرة"
                % ", ".join("#" + t for t in stray[:3])))
    if _LINK_RX.search(body):
        findings.append(_note(
            "link-or-price", "error",
            "المتن فيه رابط والقيمة مبوَّبة"))
    if _PRICE_RX.search(body):
        findings.append(_note(
            "link-or-price", "error",
            "المتن فيه سعر أو كلمة شراء"))
    if not plan.get("has_image", True) and len(body) > BODY_SOFT_LIMIT:
        findings.append(_note(
            "long-text-no-image", "error",
            "المتن %d حرفًا بلا صورة" % len(body)))
    elif len(body) > BODY_SOFT_LIMIT:
        findings.append(_note(
            "long-text-no-image", "warning",
            "المتن %d حرفًا — القصير يفوز" % len(body)))
    if len(body) > BODY_HARD_LIMIT and not plan.get("has_image", True):
        findings.append(_note(
            "body-too-long", "error",
            "المتن %d حرفًا من نص عارٍ" % len(body)))
    if plan.get("repost_of"):
        findings.append(_note(
            "verbatim-repost", "error",
            "المنشور يكرر %s حرفيًا" % plan["repost_of"]))
    reach = [t for t in tags
             if t.lstrip("#").lower() in REACH_TAGS]
    if reach:
        findings.append(_note(
            "reach-hashtag", "warning",
            "هاشتاج الوصول %s يبدو سبام" % ", ".join(reach)))
    if not scene:
        findings.append(_note(
            "no-scene-line", "warning",
            "لا سطر مشهد يصف الصورة قبل الطلب"))
    for field, label in (("seasonal_tie", "المناسبة"),
                         ("series_name", "اسم السلسلة")):
        named = plan.get(field)
        if named and _fold_word(named) not in \
                _fold_word(title + " " + scene):
            findings.append(_note(
                "named-thing-missing", "warning",
                "%s %r لا تظهر في المنشور" % (label, named)))
    signature = plan.get("signature_hashtag")
    if signature and signature not in tags:
        findings.append(_note(
            "signature-missing", "warning",
            "هاشتاج التوقيع %s غائب عن المنشور" % signature))
    if plan.get("value") and len(plan["value"]) > VALUE_SPLIT_LIMIT:
        findings.append(_note(
            "value-too-long", "warning",
            "القيمة %d حرفًا — قسّمها إلى أجزاء متتابعة"
            % len(plan["value"])))
    return findings


def _check_promo_text(text):
    findings = []
    lines = [ln for ln in text.splitlines() if ln.strip()]
    title = lines[0] if lines else ""
    if "\n" in title or len(title) > TITLE_LIMIT:
        findings.append(_note(
            "title-long", "error",
            "العنوان %d حرفًا (الحد %d) أو ممتد على سطور"
            % (len(title), TITLE_LIMIT)))
    if not _title_hook_ok(title, text, True):
        findings.append(_note(
            "hook-weak", "warning",
            "العنوان بلا فعل أمر وبلا سهم للأسفل"))
    verbs = _asks_in(text)
    if len(set(verbs)) > 1:
        findings.append(_note(
            "too-many-asks", "error",
            "المنشور يطلب %s معًا — طلب واحد فقط"
            % " + ".join(sorted(set(verbs)))))
    if not verbs:
        findings.append(_note(
            "too-many-asks", "warning",
            "المنشور لا يسمّي أي طلب"))
    tag_spots = [(m.start(), m.group(0))
                 for m in _TAG_RX.finditer(text)]
    if tag_spots:
        tail = lines[-1] if lines else ""
        tail_tags = set(_TAG_RX.findall(tail))
        stray = [t for _, t in tag_spots
                 if t.lstrip("#") not in tail_tags
                 or text.count(t) > tail.count(t)]
        if stray:
            findings.append(_note(
                "hashtags-mid-text", "error",
                "هاشتاجات %s قبل الكتلة الأخيرة"
                % ", ".join(sorted(set(stray))[:3])))
    if _LINK_RX.search(text):
        findings.append(_note(
            "link-or-price", "error",
            "المتن فيه رابط والقيمة مبوَّبة"))
    if _PRICE_RX.search(text):
        findings.append(_note(
            "link-or-price", "error",
            "المتن فيه سعر أو كلمة شراء"))
    if len(text) > BODY_HARD_LIMIT:
        findings.append(_note(
            "body-too-long", "error",
            "المتن %d حرفًا من نص عارٍ" % len(text)))
    reach = [t for _, t in tag_spots
             if t.lstrip("#").lower() in REACH_TAGS]
    if reach:
        findings.append(_note(
            "reach-hashtag", "warning",
            "هاشتاج الوصول %s يبدو سبام" % ", ".join(sorted(set(reach)))))
    return findings


def promo_post_check(plan_or_text):
    """افحص منشور برومو بقواعد الدراسة: خطة (قاموس) أو نص خام.

    ترجع قائمة ملاحظات ``{"code", "severity", "message"}``؛
    القائمة الفارغة تعني أن المنشور يتبع القواعد. الأخطاء هي
    الفحوص القابلة للقياس: طول العنوان، طلب واحد، كلمة بوابة
    واحدة سهلة، القيمة مخفية، الهاشتاجات في النهاية فقط، بلا
    رابط أو سعر في المتن، بلا نص طويل بلا صورة، بلا إعادة نشر
    حرفية. والتحذيرات للخطاف وسطر المشهد والمناسبة واسم
    السلسلة وهاشتاج التوقيع وهاشتاجات الوصول.
    """
    if isinstance(plan_or_text, dict):
        findings = _check_promo_plan(plan_or_text)
        if "ok" in plan_or_text and plan_or_text["ok"] is not None:
            expected = not [f for f in findings
                            if f["severity"] == "error"]
            if bool(plan_or_text["ok"]) != expected:
                findings.append(_note(
                    "ok-mismatch", "error",
                    "راية ok=%r تخالف %d خطأ"
                    % (plan_or_text["ok"],
                       len([f for f in findings
                            if f["severity"] == "error"]))))
        return findings
    if isinstance(plan_or_text, str):
        return _check_promo_text(plan_or_text)
    raise ValueError("promo_post_check takes a plan dict or a text string")


def promo_post_report(plan_or_text):
    """تقرير كامل لمنشور برومو: نجاح/فشل وعدّادات وملاحظات ونص."""
    findings = promo_post_check(plan_or_text)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    report = {"capability": "prompt.promo_post",
              "ok": errors == 0, "errors": errors,
              "warnings": warnings, "findings": findings}
    report["text"] = promo_post_text(plan_or_text)
    return report


def promo_post_text(plan_or_text):
    """سطر ملخص + سطر لكل ملاحظة."""
    findings = promo_post_check(plan_or_text)
    errors = sum(1 for f in findings if f["severity"] == "error")
    lines = ["منشور برومو: %d خطأ / %d تحذير — %s"
             % (errors, len(findings) - errors,
                "يُسلَّم" if errors == 0 else "ممنوع التسليم")]
    for f in findings:
        lines.append("[%s] %s: %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


# =================================================== برومبت Midjourney

def _move_negations(text):
    """انقل النفي من النص إلى قائمة استثناءات (--no).

    «قطة، ليست سوداء» تصبح نصًا «قطة» واستثناءً «سوداء» —
    النفي مكانه --no لا متن الوصف.
    """
    moved = []
    cleaned = text
    while True:
        m = _NEG_RX.search(cleaned)
        if not m:
            break
        moved.append(m.group(1).strip().lower())
        cleaned = cleaned[:m.start()] + cleaned[m.end():]
    cleaned = re.sub(r"\s*,\s*,", ", ", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip(" ,"), moved


def _fill_slots(text, slots):
    """املأ [خانة] من قاموس الخانات؛ وارجع الخانات غير المملوءة."""
    if not slots:
        return text, sorted(set(re.findall(r"\[([A-Za-z_][A-Za-z0-9_]*)\]",
                                           text)))
    filled = text
    for name, val in slots.items():
        filled = filled.replace("[%s]" % name, str(val))
    return filled, sorted(set(re.findall(r"\[([A-Za-z_][A-Za-z0-9_]*)\]",
                                         filled)))


def _check_ratio(ratio):
    if ratio is None:
        return None
    if not isinstance(ratio, str) or not _RATIO_RX.match(ratio.strip()):
        raise ValueError("mj_prompt: aspect_ratio must look like '9:16', "
                         "got %r" % (ratio,))
    return ratio.strip()


def _check_version(version, field="version"):
    if version is None:
        return None
    if not isinstance(version, str) or not _VERSION_RX.match(version):
        raise ValueError("mj_prompt: %s must look like '6.0' or '8.2', "
                         "got %r" % (field, version))
    return version


def _check_profiles(profiles):
    if profiles is None:
        return ()
    if isinstance(profiles, str):
        profiles = [profiles]
    out = []
    for code in profiles:
        code = str(code).strip()
        if not _CODE_RX.match(code):
            raise ValueError("mj_prompt: profile code must be 3-12 "
                             "letters/digits, got %r" % code)
        out.append(code)
    return tuple(out)


def _check_int(value, lo, hi, field):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("mj_prompt: %s must be an integer, got %r"
                         % (field, value))
    if value < lo or value > hi:
        raise ValueError("mj_prompt: %s must be %d-%d, got %d"
                         % (field, lo, hi, value))
    return value


def mj_prompt_plan(subject, details=(), place="", light="", style="",
                   camera="", ratio=None, version=None, profiles=(),
                   stylize=None, chaos=None, raw=False, exclude=(),
                   slots=None, versions=None, reference=None):
    """ابنِ برومبت Midjourney موثّقًا: الموضوع أولًا ثم البارامترات.

    ``subject`` الموضوع نفسه أول الكلام. ``details`` صفاته،
    ``place`` مكانه، ``light`` إضاءته، ``style`` أسلوبه،
    ``camera`` العدسة والعمق. المتن يضمّها بهذا الترتيب مفصولة
    بفواصل، ثم البارامترات في النهاية بالترتيب: ``--ar`` ثم
    ``--v`` ثم ``--profile`` ثم ``--stylize`` / ``--chaos`` /
    ``--raw`` ثم ``--no``. ``ratio`` مثل ``"9:16"``، و``version``
    مثل ``"6.0"``. ``stylize`` من 0 إلى 1000 (400 الوسط الآمن)،
    و``chaos`` من 0 إلى 100 (4–5 خفيف، 20–75 غريب). ``exclude``
    تصبح ``--no``؛ والنفي المكتوب في النص (``not black``) يُنقل
    تلقائيًا إلى ``--no`` ويُسجَّل في ``moved_to_no``. ``slots``
    يملأ قوالب مثل ``[character]``؛ خانة بلا قيمة ترفع
    ``ValueError``. ``versions`` قائمة تبديلات: تُبنى نسخة
    لكل إصدار في ``variants``. ``reference`` رمز مرجع صورة
    يُقدَّم قبل النص. تعليمات إجرائية في أي جزء ترفع
    ``ValueError`` — الوصف فقط، لا الأوامر.
    """
    if not isinstance(subject, str) or not subject.strip():
        raise ValueError("mj_prompt: subject must be a non-empty string")
    for name, val in (("place", place), ("light", light),
                      ("style", style), ("camera", camera)):
        if not isinstance(val, str):
            raise ValueError("mj_prompt: %s must be a string" % name)
    if details is None:
        details = ()
    if isinstance(details, str):
        details = [details]
    details = [str(d) for d in details]
    if exclude is None:
        exclude = ()
    if isinstance(exclude, str):
        exclude = [exclude]
    exclude = [str(e).strip() for e in exclude if str(e).strip()]
    ratio = _check_ratio(ratio)
    version = _check_version(version)
    if versions is not None:
        if isinstance(versions, str):
            versions = [versions]
        versions = tuple(_check_version(v, "versions entry")
                         for v in versions)
        if not versions:
            raise ValueError("mj_prompt: versions must not be empty")
    profiles = _check_profiles(profiles)
    stylize = _check_int(stylize, STYLIZE_MIN, STYLIZE_MAX, "stylize")
    chaos = _check_int(chaos, CHAOS_MIN, CHAOS_MAX, "chaos")
    if not isinstance(raw, bool):
        raise ValueError("mj_prompt: raw must be a boolean")
    if reference is not None and not isinstance(reference, str):
        raise ValueError("mj_prompt: reference must be a string or None")
    if slots is not None and not isinstance(slots, dict):
        raise ValueError("mj_prompt: slots must be a dict or None")

    parts = [subject.strip()] + [d.strip() for d in details if d.strip()]
    for extra in (place, light, style, camera):
        if extra.strip():
            parts.append(extra.strip())
    text = ", ".join(parts)
    text, unresolved = _fill_slots(text, slots)
    if unresolved:
        raise ValueError("mj_prompt: template slots left unfilled: %s"
                         % ", ".join(unresolved))
    text, moved = _move_negations(text)
    exclude = list(exclude)
    for word in moved:
        if word not in exclude:
            exclude.append(word)
    bad = _PROC_RX.search(text)
    if bad:
        raise ValueError("mj_prompt: procedural instruction %r — "
                         "describe the picture instead"
                         % bad.group(0))
    if not text:
        raise ValueError("mj_prompt: prompt text is empty after cleaning")

    plan = {
        "kind": "mj_prompt",
        "subject": subject.strip(),
        "details": tuple(d.strip() for d in details if d.strip()),
        "place": place.strip(),
        "light": light.strip(),
        "style": style.strip(),
        "camera": camera.strip(),
        "ratio": ratio,
        "version": version,
        "versions": versions,
        "profiles": profiles,
        "stylize": stylize,
        "chaos": chaos,
        "raw": bool(raw),
        "exclude": tuple(exclude),
        "moved_to_no": tuple(moved),
        "reference": (reference.strip() if reference else None),
        "slots": dict(slots) if slots else {},
        "text": text,
        "prompt": "",
        "variants": [],
        "findings": [],
        "ok": None,
    }
    plan["prompt"] = render_mj_prompt(plan)
    if versions:
        plan["variants"] = [render_mj_prompt(plan, version=v)
                            for v in versions]
    plan["findings"] = mj_prompt_check(plan)
    plan["ok"] = not [f for f in plan["findings"]
                      if f["severity"] == "error"]
    return plan


def _param_tail(plan, version=None):
    parts = []
    if plan.get("ratio"):
        parts.append("--ar %s" % plan["ratio"])
    ver = version if version is not None else plan.get("version")
    if ver:
        parts.append("--v %s" % ver)
    for code in plan.get("profiles") or ():
        parts.append("--profile %s" % code)
    if plan.get("stylize") is not None:
        parts.append("--stylize %d" % plan["stylize"])
    if plan.get("chaos") is not None:
        parts.append("--chaos %d" % plan["chaos"])
    if plan.get("raw"):
        parts.append("--raw")
    if plan.get("exclude"):
        parts.append("--no %s" % ", ".join(plan["exclude"]))
    return " ".join(parts)


def render_mj_prompt(plan, version=None):
    """ركّب البرومبت الكامل: الوصف أولًا ثم البارامترات في النهاية
    بالترتيب. ``version`` يبدّل الإصدار (للتبديلات). رمز المرجع،
    إن وُجد، يتصدّر النص."""
    text = plan.get("text", "") or ""
    if plan.get("reference"):
        text = "%s %s" % (plan["reference"], text)
    tail = _param_tail(plan, version=version)
    if tail:
        return "%s %s" % (text, tail)
    return text


def _check_tail(tail):
    """افحص ذيل البارامترات مقطعًا بمقطع: بارامتر معروف بقيمة
    سليمة، وبالترتيب القانوني."""
    findings = []
    seen_order = -1
    for raw_seg in tail.split("--"):
        seg = raw_seg.strip()
        if not seg:
            continue
        bits = seg.split(None, 1)
        name = bits[0].lower()
        value = bits[1].strip() if len(bits) > 1 else ""
        canon = _PARAM_ALIAS.get(name, name)
        if canon not in _PARAM_SHAPE:
            findings.append(_note(
                "params-at-end", "error",
                "بارامتر غير معروف --%s" % name))
            continue
        order = _PARAM_ORDER.index(canon) if canon in _PARAM_ORDER \
            else len(_PARAM_ORDER)
        if order < seen_order:
            findings.append(_note(
                "params-out-of-order", "error",
                "--%s بعد بارامتر يأتي بعده في الترتيب" % name))
        seen_order = max(seen_order, order)
        shape = _PARAM_SHAPE[canon]
        if shape == "words":
            if not value:
                findings.append(_note(
                    "params-at-end", "error",
                    "--%s بلا قيمة" % name))
        elif shape == "flag":
            if value:
                findings.append(_note(
                    "params-at-end", "error",
                    "--%s لا يأخذ قيمة، وُجد %r" % (name, value)))
        elif not value:
            findings.append(_note(
                "params-at-end", "error",
                "--%s بلا قيمة" % name))
        elif shape == "ratio" and not _RATIO_RX.match(value):
            findings.append(_note(
                "ar-bad", "error",
                "--ar %r ليست N:N" % value))
        elif shape == "version" and not _VERSION_RX.match(value):
            findings.append(_note(
                "version-bad", "error",
                "--v %r ليست رقم إصدار" % value))
        elif shape == "code" and not _CODE_RX.match(value):
            findings.append(_note(
                "profile-code", "error",
                "كود البروفايل %r ليس رمزًا قصيرًا" % value))
        elif shape == "int":
            if not _INT_RX.match(value):
                findings.append(_note(
                    "params-at-end", "error",
                    "--%s قيمتها ليست عددًا" % name))
            else:
                num = int(value)
                lo, hi = ((STYLIZE_MIN, STYLIZE_MAX)
                          if canon == "stylize"
                          else (CHAOS_MIN, CHAOS_MAX)
                          if canon == "chaos" else (None, None))
                if lo is not None and not (lo <= num <= hi):
                    findings.append(_note(
                        "param-range", "error",
                        "--%s %d خارج %d-%d" % (name, num, lo, hi)))
        elif shape in ("word", "token") and len(value.split()) > 1:
            findings.append(_note(
                "params-at-end", "error",
                "نص %r تسرب بعد --%s" % (value[:40], name)))
        elif shape == "number" and not _NUM_RX.match(value):
            findings.append(_note(
                "params-at-end", "error",
                "--%s قيمتها ليست عددًا" % name))
    return findings


def _split_text_params(prompt):
    idx = prompt.find(" --")
    if idx < 0:
        return prompt.strip(), ""
    return prompt[:idx].strip(), prompt[idx:].strip()


def _check_mj_plan(plan):
    findings = []
    text = plan.get("text", "") or ""
    subject = plan.get("subject", "") or ""
    if subject and not text.startswith(subject.split(",")[0].strip()):
        findings.append(_note(
            "subject-not-first", "error",
            "النص لا يبدأ بالموضوع %r" % subject))
    if not plan.get("ratio"):
        findings.append(_note(
            "ar-missing", "error",
            "لا --ar في الخطة"))
    elif not _RATIO_RX.match(plan["ratio"]):
        findings.append(_note(
            "ar-bad", "error",
            "--ar %r ليست N:N" % plan["ratio"]))
    if not plan.get("version") and not plan.get("versions"):
        findings.append(_note(
            "version-missing", "error",
            "لا --v في الخطة"))
    if _NEG_WORD_RX.search(text):
        findings.append(_note(
            "negation-in-text", "error",
            "النص ما زال فيه كلمة نفي — مكانها --no"))
    if re.search(r"\brealistic\b", text, re.IGNORECASE):
        findings.append(_note(
            "realistic-word", "warning",
            "النص يقول 'realistic' بدل وصف صورة حقيقية"))
    bad = _PROC_RX.search(text)
    if bad:
        findings.append(_note(
            "procedural", "error",
            "تعليم إجرائي %r في النص" % bad.group(0)))
    if _PARAM_RX.search(text):
        findings.append(_note(
            "params-at-end", "error",
            "بارامتر داخل نص الوصف"))
    stylize = plan.get("stylize")
    if stylize is not None and not (STYLIZE_MIN <= stylize <= STYLIZE_MAX):
        findings.append(_note(
            "param-range", "error",
            "--stylize %d خارج %d-%d"
            % (stylize, STYLIZE_MIN, STYLIZE_MAX)))
    chaos = plan.get("chaos")
    if chaos is not None and not (CHAOS_MIN <= chaos <= CHAOS_MAX):
        findings.append(_note(
            "param-range", "error",
            "--chaos %d خارج %d-%d" % (chaos, CHAOS_MIN, CHAOS_MAX)))
    body = text.rstrip().rstrip(".")
    if "." in body:
        findings.append(_note(
            "one-idea", "warning",
            "النص فيه أكثر من جملة — فكرة واحدة لكل برومبت"))
    if text.lower().count(" and ") >= 4:
        findings.append(_note(
            "one-idea", "warning",
            "النص يربط عبارات كثيرة بـ 'and'"))
    for code in plan.get("profiles") or ():
        if not _CODE_RX.match(code):
            findings.append(_note(
                "profile-code", "error",
                "كود البروفايل %r ليس رمزًا قصيرًا" % code))
    return findings


def _check_mj_text(text):
    findings = []
    body, tail = _split_text_params(text)
    if not body:
        findings.append(_note(
            "subject-not-first", "error",
            "لا نص وصفي قبل البارامترات"))
    if body.startswith("--"):
        findings.append(_note(
            "subject-not-first", "error",
            "البرومبت يبدأ ببارامتر لا بالموضوع"))
    if not re.search(r"--ar\s+\d+:\d+", tail):
        findings.append(_note(
            "ar-missing", "error",
            "لا --ar في البرومبت"))
    if not re.search(r"--v\s+[\d.]+", tail):
        findings.append(_note(
            "version-missing", "error",
            "لا --v في البرومبت"))
    if _NEG_WORD_RX.search(body):
        findings.append(_note(
            "negation-in-text", "error",
            "النص فيه كلمة نفي — مكانها --no"))
    if re.search(r"\brealistic\b", body, re.IGNORECASE):
        findings.append(_note(
            "realistic-word", "warning",
            "النص يقول 'realistic' بدل وصف صورة حقيقية"))
    bad = _PROC_RX.search(body)
    if bad:
        findings.append(_note(
            "procedural", "error",
            "تعليم إجرائي %r في النص" % bad.group(0)))
    if _PARAM_RX.search(body):
        findings.append(_note(
            "params-at-end", "error",
            "بارامتر داخل نص الوصف"))
    if tail:
        findings.extend(_check_tail(tail))
    body_stripped = body.rstrip().rstrip(".")
    if "." in body_stripped:
        findings.append(_note(
            "one-idea", "warning",
            "النص فيه أكثر من جملة — فكرة واحدة لكل برومبت"))
    if body.lower().count(" and ") >= 4:
        findings.append(_note(
            "one-idea", "warning",
            "النص يربط عبارات كثيرة بـ 'and'"))
    return findings


def mj_prompt_check(plan_or_text):
    """افحص برومبت Midjourney بقواعد الدراسة: خطة (قاموس) أو نص خام.

    ترجع قائمة ملاحظات ``{"code", "severity", "message"}``؛
    القائمة الفارغة تعني أن البرومبت يتبع القواعد. الأخطاء هي
    الفحوص القابلة للقياس: الموضوع أولًا، --ar موجود أول
    البارامترات، --v موجود دائمًا، بلا نفي في النص، بلا تعليمات
    إجرائية، البارامترات في النهاية بالترتيب وبقيم سليمة،
    و--stylize و--chaos في مداهما. والتحذيرات لكلمة
    'realistic' ولفكرة واحدة في البرومبت.
    """
    if isinstance(plan_or_text, dict):
        findings = _check_mj_plan(plan_or_text)
        if "ok" in plan_or_text and plan_or_text["ok"] is not None:
            expected = not [f for f in findings
                            if f["severity"] == "error"]
            if bool(plan_or_text["ok"]) != expected:
                findings.append(_note(
                    "ok-mismatch", "error",
                    "راية ok=%r تخالف %d خطأ"
                    % (plan_or_text["ok"],
                       len([f for f in findings
                            if f["severity"] == "error"]))))
        return findings
    if isinstance(plan_or_text, str):
        return _check_mj_text(plan_or_text)
    raise ValueError("mj_prompt_check takes a plan dict or a text string")


def mj_prompt_report(plan_or_text):
    """تقرير كامل لبرومبت Midjourney: نجاح/فشل وعدّادات وملاحظات."""
    findings = mj_prompt_check(plan_or_text)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    report = {"capability": "prompt.mj_prompt",
              "ok": errors == 0, "errors": errors,
              "warnings": warnings, "findings": findings}
    report["text"] = mj_prompt_text(plan_or_text)
    return report


def mj_prompt_text(plan_or_text):
    """سطر ملخص + سطر لكل ملاحظة."""
    findings = mj_prompt_check(plan_or_text)
    errors = sum(1 for f in findings if f["severity"] == "error")
    lines = ["برومبت Midjourney: %d خطأ / %d تحذير — %s"
             % (errors, len(findings) - errors,
                "يُسلَّم" if errors == 0 else "ممنوع التسليم")]
    for f in findings:
        lines.append("[%s] %s: %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _promo_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("promo_post needs a payload dict")
    title = payload.get("title") or payload.get("topic")
    if not title:
        raise ValueError("promo_post needs {'title': ...} "
                         "or {'topic': ...}")
    return promo_post_report(promo_post_plan(
        title,
        image=payload.get("image", ""),
        value=payload.get("value", ""),
        gate=payload.get("gate", "comment"),
        keyword=payload.get("keyword", ""),
        hashtags=payload.get("hashtags", ()),
        seasonal=payload.get("seasonal"),
        series=payload.get("series"),
        identity_question=payload.get("identity_question"),
        has_image=payload.get("has_image", True),
        signature=payload.get("signature"),
        value_in=payload.get("value_in", "comments"),
        repost_of=payload.get("repost_of"),
        extra=payload.get("extra", ""),
        ask_line=payload.get("ask_line")))


def _mj_handler(payload):
    if not isinstance(payload, dict) or "subject" not in payload:
        raise ValueError("mj_prompt needs {'subject': ...}")
    return mj_prompt_report(mj_prompt_plan(
        payload["subject"],
        details=payload.get("details", ()),
        place=payload.get("place", ""),
        light=payload.get("lighting", ""),
        style=payload.get("style", ""),
        camera=payload.get("camera", ""),
        ratio=payload.get("aspect_ratio"),
        version=payload.get("version"),
        profiles=payload.get("profiles", ()),
        stylize=payload.get("stylize"),
        chaos=payload.get("chaos"),
        raw=payload.get("raw", False),
        exclude=payload.get("exclusions", ()),
        slots=payload.get("slots"),
        versions=payload.get("versions"),
        reference=payload.get("reference")))


HANDLERS = {"prompt.promo_post": _promo_handler,
            "prompt.mj_prompt": _mj_handler}
INFO = {
    "prompt.promo_post": ("اكتب منشور برومو بقواعد الدراسة الميدانية",
                          "topic, image?"),
    "prompt.mj_prompt": ("اصغ برومبت Midjourney بترتيب الموضوع "
                         "ثم البارامترات",
                         "subject, style?"),
}
