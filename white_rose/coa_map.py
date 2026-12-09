"""تعيين أسماء حسابات لدليل قياسي + تحقق.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
مستودع ميزان المراجعة الذكي (smart-trial-balance-review @
9b646fd7 — قواعد الكلمات المفتاحية والتصنيف التحليلي في
js/mapping.js — نموذج فقط، لا نسخ حرفي ولا استيراد):

* الدليل القياسي هنا خمس مجموعات: أصول / خصوم / حقوق ملكية /
  إيرادات / مصروفات، بأسماء عربية وإنجليزية شائعة ومرادفات.
* المطابقة بتطبيع التوكنات: تجريد التشكيل والتطويل وتوحيد
  أإآ إلى ا، وتجريد «ال» التعريف من التوكن، واستبعاد كلمة
  «حساب» العامة، ثم مطابقة تامة، أو احتواء توكنات، أو تداخل
  توكنات بحد أدنى 0.50 من توكنات الحساب القياسي.
* التقرير: المطابَق (مع درجته وطريقته) وغير المطابَق مع
  اقتراحات مرتبة بالدرجة؛ التحقق: لا تعيين مكرر لنفس الحساب
  القياسي إلا بقائمة مسموحة صريحة يمررها المتصل.

المكتبة القياسية فقط. كل البيانات المدخلة تركيبية في
الاختبارات والـ demo — لا سجلات أعمال حقيقية هنا أبدًا.
لا تُخمَّن مطابقة: غير المطابَق يبقى غير مطابَق مع اقتراحات.
"""

import re

COA_MAP_KIND = "white-rose-coa-map/1"

# حد التداخل الأدنى لقبول مطابقة بالتوكنات (من توكنات القياسي)
_MIN_OVERLAP = 0.50
# حد الاقتراح الأدنى لغير المطابَق
_MIN_SUGGEST = 0.33

# كلمات عامة لا تحمل معنى تمييزيًا في اسم حساب
_STOPWORDS = frozenset({"حساب", "حسابات"})

_TASHKEEL = re.compile(r"[\u064b-\u0652\u0670\u0640]")
_ALEF = {"\u0623": "\u0627", "\u0625": "\u0627", "\u0622": "\u0627"}
_NONWORD = re.compile(r"[^\w]+", re.UNICODE)

# الدليل القياسي: (الكود، المجموعة، الاسم العربي، الاسم الإنجليزي،
# المرادفات الشائعة — عربي وإنجليزي)
STANDARD_CHART = [
    # أصول
    ("AST-CASH", "أصول", "النقدية والصندوق",
     "Cash and cash equivalents",
     ["نقدية", "صندوق", "النقدية", "الصندوق", "نقدية بالصندوق",
      "cash", "cash on hand", "petty cash"]),
    ("AST-BANK", "أصول", "البنك",
     "Bank accounts",
     ["حساب بنكي", "حسابات بنكية", "لدى البنك", "بالبنك",
      "حساب جاري", "bank", "bank account"]),
    ("AST-RECV", "أصول", "ذمم مدينة",
     "Accounts receivable",
     ["عملاء", "مدينون", "مدينين", "أوراق قبض",
      "accounts receivable", "customers", "trade receivables"]),
    ("AST-INV", "أصول", "المخزون",
     "Inventory",
     ["مخزون", "بضاعة", "بضائع", "مواد خام", "مخزون بضاعة",
      "inventory", "stock", "goods"]),
    ("AST-PREPAID", "أصول", "مصروفات مقدمة",
     "Prepaid expenses",
     ["مصروفات مدفوعة مقدما", "مدفوعة مقدما", "مصروف مقدم",
      "prepaid expenses", "prepayments"]),
    ("AST-PPE", "أصول", "ممتلكات ومعدات",
     "Property, plant and equipment",
     ["أصول ثابتة", "مباني", "آلات", "أثاث", "سيارات", "معدات",
      "تركيبات", "property plant and equipment", "fixed assets"]),
    ("AST-LAND", "أصول", "أراضي",
     "Land",
     ["أرض", "اراضي", "أراضي", "land"]),
    ("AST-INTANG", "أصول", "أصول غير ملموسة",
     "Intangible assets",
     ["برامج", "تراخيص", "سمعة تجارية", "شهرة",
      "intangible assets", "software", "goodwill"]),
    ("AST-INVEST", "أصول", "استثمارات",
     "Investments",
     ["عقارات استثمارية", "استثمارات مالية", "أسهم",
      "investments", "shares"]),
    # خصوم
    ("LIA-PAY", "خصوم", "ذمم دائنة",
     "Accounts payable",
     ["دائنون", "موردون", "موردين", "أوراق دفع",
      "accounts payable", "suppliers", "trade payables"]),
    ("LIA-LOAN-ST", "خصوم", "قروض قصيرة الأجل",
     "Short-term loans",
     ["قرض قصير", "قروض قصيرة", "تسهيلات بنكية قصيرة",
      "short-term loans", "short term borrowings"]),
    ("LIA-LOAN-LT", "خصوم", "قروض طويلة الأجل",
     "Long-term loans",
     ["قرض طويل", "قروض طويلة", "تسهيلات طويلة",
      "long-term loans", "long term borrowings"]),
    ("LIA-ACCRUED", "خصوم", "مستحقات",
     "Accrued expenses",
     ["رواتب مستحقة", "أجور مستحقة", "مستحقات موظفين",
      "accrued expenses", "accruals"]),
    ("LIA-TAX", "خصوم", "ضرائب مستحقة",
     "Taxes payable",
     ["ضريبة مستحقة", "ضريبة القيمة المضافة", "زكاة مستحقة",
      "ضريبة دخل مستحقة", "taxes payable", "vat payable", "zakat"]),
    ("LIA-ADV", "خصوم", "دفعات مقدمة من العملاء",
     "Advances from customers",
     ["دفعات مقدمة", "إيراد مقدم", "مقدمات عملاء",
      "advances from customers", "unearned revenue"]),
    # حقوق ملكية
    ("EQ-CAPITAL", "حقوق ملكية", "رأس المال",
     "Capital",
     ["راس المال", "capital"]),
    ("EQ-RESERVE", "حقوق ملكية", "احتياطيات",
     "Reserves",
     ["احتياطي", "احتياطيات", "reserves"]),
    ("EQ-RETAINED", "حقوق ملكية", "أرباح مدورة",
     "Retained earnings",
     ["أرباح محتجزة", "ربح مدور", "الأرباح المدورة",
      "retained earnings"]),
    ("EQ-DRAW", "حقوق ملكية", "مسحوبات الشركاء",
     "Partners' drawings",
     ["مسحوبات", "جاري الشركاء", "مسحوبات شخصية",
      "drawings", "partners drawings"]),
    # إيرادات
    ("REV-SALES", "إيرادات", "مبيعات",
     "Sales revenue",
     ["إيراد المبيعات", "إيرادات المبيعات", "مبيعات بضاعة",
      "sales", "sales revenue"]),
    ("REV-SERVICE", "إيرادات", "إيرادات خدمات",
     "Service revenue",
     ["إيراد خدمات", "رسوم خدمات", "إيرادات الخدمات",
      "service revenue", "fees"]),
    ("REV-OTHER", "إيرادات", "إيرادات أخرى",
     "Other income",
     ["عمولات مكتسبة", "إيرادات متنوعة", "other income"]),
    # مصروفات
    ("EXP-SALARY", "مصروفات", "رواتب وأجور",
     "Salaries and wages",
     ["رواتب", "أجور", "رواتب موظفين", "أجور موظفين",
      "salaries", "wages", "payroll"]),
    ("EXP-RENT", "مصروفات", "إيجارات",
     "Rent expense",
     ["إيجار", "إيجارات", "rent", "rent expense"]),
    ("EXP-UTIL", "مصروفات", "مرافق",
     "Utilities",
     ["كهرباء", "مياه", "اتصالات", "هاتف", "إنترنت",
      "utilities", "electricity", "water"]),
    ("EXP-DEPR", "مصروفات", "إهلاك",
     "Depreciation",
     ["إهلاك أصول", "استهلاك الأصول", "إهلاكات",
      "depreciation", "amortisation", "amortization"]),
    ("EXP-MARKET", "مصروفات", "تسويق وإعلان",
     "Marketing and advertising",
     ["تسويق", "إعلان", "دعاية", "إعلانات",
      "marketing", "advertising"]),
    ("EXP-OTHER", "مصروفات", "مصروفات أخرى",
     "Other expenses",
     ["مصروفات متنوعة", "مصروفات إدارية", "مصاريف أخرى",
      "other expenses", "miscellaneous expenses"]),
]

_FINDING_CODES = ("empty-name", "duplicate-standard",
                  "unmatched-account", "no-accounts")


def normalize_name(name):
    """طبّع اسم حساب: تجريد التشكيل والتطويل، توحيد أإآ إلى ا،
    صغّر الإنجليزي، ووحّد الفواصل إلى فراغ واحد."""
    if not isinstance(name, str):
        raise ValueError("coa_map: account name must be a string")
    text = _TASHKEEL.sub("", name)
    text = "".join(_ALEF.get(ch, ch) for ch in text)
    text = text.lower()
    text = _NONWORD.sub(" ", text)
    return " ".join(text.split())


def _tokens(normalized):
    """توكنات الاسم المطبّع: بلا «ال» التعريف وبلا الكلمات
    العامة؛ التوكن الفارغ بعد التجريد يُسقَط."""
    out = []
    for token in normalized.split():
        if len(token) > 3 and token.startswith("ال"):
            token = token[2:]
        if token and token not in _STOPWORDS:
            out.append(token)
    return out


def _score(source_tokens, standard_tokens):
    """درجة تداخل التوكنات: المشتركة / توكنات القياسي."""
    if not standard_tokens:
        return 0.0
    shared = set(source_tokens) & set(standard_tokens)
    return len(shared) / len(standard_tokens)


def _standard_variants(entry):
    """كل الصيغ المطابِقة لحساب قياسي: اسمه العربي والإنجليزي
    ومرادفاته، مطبّعة."""
    _, _, name_ar, name_en, aliases = entry
    out = [normalize_name(name_ar), normalize_name(name_en)]
    out.extend(normalize_name(a) for a in aliases)
    return out


def _best_match(source_norm):
    """أفضل حساب قياسي لاسم مطبّع، أو None.

    يعيد (entry, score, method): مطابقة تامة 1.0، احتواء توكنات
    0.9، تداخل ≥ 0.50 بدرجته. التعادل يُحسم بالكود الأبجدي
    ليبقى الناتج حتميًا.
    """
    source_tokens = _tokens(source_norm)
    best = None  # (score, code, entry, method)
    for entry in STANDARD_CHART:
        for variant in _standard_variants(entry):
            if not variant:
                continue
            if source_norm == variant:
                cand = (1.0, entry[0], entry, "exact")
            else:
                variant_tokens = _tokens(variant)
                if not variant_tokens or not source_tokens:
                    continue
                vset = set(variant_tokens)
                sset = set(source_tokens)
                if vset <= sset or sset <= vset:
                    cand = (0.9, entry[0], entry, "token-containment")
                else:
                    shared = sset & vset
                    # توكن واحد مشترك لا يكفي للتداخل: المتغير
                    # أحادي التوكن يغطيه الاحتواء أصلًا، والثنائي
                    # يطابق زائفًا بأي كلمة عامة مشتركة
                    if len(shared) < 2:
                        continue
                    score = len(shared) / len(variant_tokens)
                    if score < _MIN_OVERLAP:
                        continue
                    cand = (round(score, 3), entry[0], entry,
                            "token-overlap")
            if best is None or (cand[0], _neg_code(cand[1])) > (
                    best[0], _neg_code(best[1])):
                best = cand
    if best is None:
        return None
    return best[2], best[0], best[3]


def _neg_code(code):
    """ترتيب عكسي للكود ليُحسم التعادل أبجديًا تصاعديًا."""
    return tuple(-ord(c) for c in code)


def _suggestions(source_norm, limit=3):
    """أفضل اقتراحات لاسم غير مطابَق، بدرجة ≥ 0.34."""
    source_tokens = _tokens(source_norm)
    scored = []
    for entry in STANDARD_CHART:
        top = 0.0
        for variant in _standard_variants(entry):
            top = max(top, _score(source_tokens, _tokens(variant)))
        if top >= _MIN_SUGGEST:
            scored.append((round(top, 3), entry))
    scored.sort(key=lambda item: (-item[0], item[1][0]))
    return [{"standard_code": entry[0],
             "standard_name_ar": entry[2],
             "group": entry[1], "score": score}
            for score, entry in scored[:limit]]


def coa_map_plan(payload):
    """عيّن قائمة حسابات ``{"accounts": [{code, name}], ...}``
    إلى الدليل القياسي.

    ``allowlist`` اختيارية: أكواد قياسية يُسمَح بتعيين أكثر من
    حساب مصدر لها. كل حساب مصدر بلا اسم خطأ صريح؛ الحساب بلا
    مطابقة يبقى غير مطابَق مع اقتراحات — لا يُخمَّن له تعيين.
    """
    if not isinstance(payload, dict):
        raise ValueError("coa_map: payload must be a dict")
    accounts = payload.get("accounts")
    if not isinstance(accounts, list):
        raise ValueError("coa_map: payload needs {'accounts': [...]}")
    allowlist = payload.get("allowlist") or []
    if not isinstance(allowlist, list):
        raise ValueError("coa_map: allowlist must be a list")
    allowed = set(allowlist)
    matched = []
    unmatched = []
    for account in accounts:
        if not isinstance(account, dict):
            raise ValueError("coa_map: each account must be a dict")
        code = account.get("code")
        name = account.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("coa_map: account %r has no name"
                             % (code,))
        norm = normalize_name(name)
        found = _best_match(norm)
        if found is None:
            unmatched.append({"code": code, "name": name,
                              "suggestions": _suggestions(norm)})
            continue
        entry, score, method = found
        matched.append({"code": code, "name": name,
                        "standard_code": entry[0],
                        "standard_name_ar": entry[2],
                        "standard_name_en": entry[3],
                        "group": entry[1], "score": score,
                        "method": method})
    return {"kind": COA_MAP_KIND,
            "accounts": accounts, "allowlist": sorted(allowed),
            "matched": matched, "unmatched": unmatched,
            "account_count": len(accounts),
            "matched_count": len(matched),
            "unmatched_count": len(unmatched)}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != COA_MAP_KIND
            or "matched" not in plan or "unmatched" not in plan):
        raise ValueError("not a coa_map_plan dict")


def coa_map_check(plan):
    """افحص خطة التعيين؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    تعيين مكرر لنفس الحساب القياسي خطأ ما لم يكن الكود في
    القائمة المسموحة؛ الحساب غير المطابَق تحذير؛ قائمة فارغة
    خطأ.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    if not plan["account_count"]:
        add("no-accounts", "error", "no accounts given",
            "pass at least one account to map")
    seen = {}
    for item in plan["matched"]:
        std = item["standard_code"]
        if std in seen:
            if std not in set(plan["allowlist"]):
                add("duplicate-standard", "error",
                    "standard account %s is mapped twice: %s and %s"
                    % (std, seen[std], item["code"]),
                    "merge the two source accounts or add %s to "
                    "the allowlist if the split is intentional" % std)
        else:
            seen[std] = item["code"]
    for item in plan["unmatched"]:
        add("unmatched-account", "warning",
            "account %s (%s) has no standard match"
            % (item["code"], item["name"]),
            "map it by hand or add an alias to the standard chart")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def coa_map_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + مطابَق وغير مطابَق،
    جاهز لـ JSON."""
    _require_plan(plan)
    check = coa_map_check(plan)
    by_group = {}
    for item in plan["matched"]:
        by_group[item["group"]] = by_group.get(item["group"], 0) + 1
    result = {"capability": "audit.coa_map",
              "kind": COA_MAP_KIND,
              "account_count": plan["account_count"],
              "matched_count": plan["matched_count"],
              "unmatched_count": plan["unmatched_count"],
              "matched_by_group": by_group,
              "allowlist": plan["allowlist"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "matched": plan["matched"],
              "unmatched": plan["unmatched"]}
    result["text"] = coa_map_text(plan)
    return result


def coa_map_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = coa_map_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["تعيين دليل حسابات: %d حسابًا (%d مطابَق، %d غير "
             "مطابَق)، %s"
             % (plan["account_count"], plan["matched_count"],
                plan["unmatched_count"], status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def standard_chart():
    """الدليل القياسي كقوائم جاهزة لـ JSON (للقراءة فقط)."""
    return [{"code": code, "group": group, "name_ar": name_ar,
             "name_en": name_en, "aliases": list(aliases)}
            for code, group, name_ar, name_en, aliases
            in STANDARD_CHART]


# ---------------------------------------------------------- ربط السجل

def _coa_map_handler(payload):
    if not isinstance(payload, dict) or "accounts" not in payload:
        raise ValueError("coa_map needs {'accounts': [...]}")
    return coa_map_report(coa_map_plan(payload))


HANDLERS = {"audit.coa_map": _coa_map_handler}
INFO = {
    "audit.coa_map": ("عيّن أسماء حسابات لدليل قياسي — مطابقة "
                      "بتطبيع التوكنات مع تقرير المطابَق وغير "
                      "المطابَق وتحقق من التعيين المكرر",
                      "accounts"),
}
