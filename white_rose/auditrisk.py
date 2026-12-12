"""بوابة نموذج مخاطر المراجعة (audit.riskmodel).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
عقد ملف المراجعة المهني والمخاطر في
kosif199022-jpg/moon @ 52baec7a (خريطة المصادر:
«ملف مراجعة مهني وأهمية نسبية ومخاطر» لم تُنقل
بعد؛ الأهمية النسبية نُقلت في ``materiality.py``
وبقي نموذج المخاطر) ودراسة عقد سجل المراجع في
kosif199022-jpg/kosif-audit-studio @ 60352af4
(المعايير المهنية كاملة خارجًا — عقد فقط، لا نص
معايير مضمّن). لا كود ولا نص منقول من أي مصدر؛
النموذج حسابي عام: مخاطر المراجعة = المخاطر
الكامنة × مخاطر الرقابة × مخاطر الاكتشاف.

الفرق عن القدرات القريبة (تحقّق بالبحث في
white_rose: لا risk_model ولا inherent_risk ولا
detection_risk): ``materiality.py`` درجة مخاطر
لكل حساب من الحجم والتغيّر فقط، و``audit.py``
ميزان مراجعة وتسوية، و``audit_controls.py``
عينات قابلة لإعادة الإنتاج وأعلام قيود؛ لا شيء
قبلها حلّ معادلة المخاطر لاستخراج مخاطر
الاكتشاف المطلوبة لكل منطقة تأكيد وربطها
بإجراءات الاستجابة وحجم التأكيد المطلوب.

- :func:`auditrisk_compile` تجميع النموذج.
- :func:`auditrisk_export_json_text` تصدير JSON.
- :func:`auditrisk_export_csv_text` تصدير CSV.
- البوابة ``auditrisk_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  target_audit_risk, areas, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: نموذج حسابي حتمي بأسلوب stdlib فقط؛
ليس قرار مراجعة مهنيًا ولا يغني عن حكم المراجع
ولا ينتج رأي مراجعة. تحويل النطاقات النوعية
إلى أرقام افتراض نموذج معلن هنا، لا معيار مهني.
"""

import csv
import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text_fn as _gate_text_fn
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

CAPABILITY = "audit.riskmodel"

AUDITRISK_GUARANTEES = (
    ("declared", "board name and contract-only "
     "licence are declared; a claimed "
     "non-contract licence blocks"),
    ("target", "target audit risk is a number in "
     "(0, 1); an out-of-range target blocks"),
    ("areas", "every assertion area has a unique "
     "id and inherent/control risk in (0, 1] as a "
     "number or a declared qualitative band; a "
     "duplicate or out-of-range area blocks"),
    ("model", "risk of material misstatement is "
     "inherent x control and required detection "
     "risk solves target = RMM x DR (capped at "
     "1); a planned detection risk whose achieved "
     "audit risk exceeds the target blocks"),
    ("response", "every area carries at least one "
     "response procedure and a high-RMM area "
     "carries a substantive procedure; an "
     "unanswered area blocks"),
    ("totals", "totals are measured: areas, max "
     "RMM, min required detection risk, assurance "
     "units -ln(DR), over-target count; compile "
     "and JSON/CSV exports are deterministic and "
     "hashed"),
)
AUDITRISK_STATUSES = ("completed", "failed")
AUDITRISK_MAX_ITEMS = 65536
# افتراض نموذج معلن: تحويل النطاق النوعي إلى رقم.
AUDITRISK_BANDS = {"low": 0.30, "medium": 0.60,
                   "high": 0.90, "maximum": 1.00}
AUDITRISK_PROCEDURE_KINDS = ("substantive",
                             "controls",
                             "analytical")
AUDITRISK_HIGH_RMM = 0.60


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("auditrisk %s must be a "
                         "number" % what)
    out = float(value)
    if not math.isfinite(out):
        raise ValueError("auditrisk %s must be "
                         "finite" % what)
    return out


def _risk_value(value):
    """رقم في (0,1] أو نطاق نوعي معلن؛ غير ذلك None."""
    if isinstance(value, str):
        return AUDITRISK_BANDS.get(
            value.strip().lower())
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        return None
    out = float(value)
    if not math.isfinite(out) or not 0 < out <= 1:
        return None
    return out


def auditrisk_compile(areas, target_audit_risk=0.05):
    """تجمّع نموذج مخاطر المراجعة: لكل منطقة
    تأكيد مخاطر كامنة ورقابة (رقم أو نطاق)،
    RMM = IR x CR، ومخاطر اكتشاف مطلوبة تحل
    target = RMM x DR بسقف 1، ووحدات تأكيد
    ‎-ln(DR)‎، ومخاطر محققة إن أُعلنت مخاطر
    اكتشاف مخططة، وإجراءات استجابة بأنواعها.
    ترجع مجاميع مقاسة وقوائم صفوف سيئة وبصمة
    محتوى. ترفع ValueError على أشكال مشوّهة؛
    الانتهاكات الدلالية تهبط في ``stats``."""
    if not isinstance(areas, list):
        raise ValueError("auditrisk areas must be "
                         "a list")
    if len(areas) > AUDITRISK_MAX_ITEMS:
        raise ValueError("auditrisk areas too many")
    target = _num(target_audit_risk,
                  "target_audit_risk")
    bad_target = not 0 < target < 1
    rows, bad_areas, duplicates = [], [], []
    seen = set()
    unanswered, high_without_substantive = [], []
    over_target = []
    for index, raw in enumerate(areas):
        if not isinstance(raw, dict):
            bad_areas.append("areas[%d]" % index)
            continue
        area_id = str(raw.get("id") or "").strip()
        inherent = _risk_value(raw.get("inherent"))
        control = _risk_value(raw.get("control"))
        planned = raw.get("planned_detection")
        planned_val = None
        if planned is not None:
            planned_val = _risk_value(planned)
        procedures = raw.get("procedures") or []
        kinds = []
        if isinstance(procedures, list):
            for proc in procedures:
                if isinstance(proc, dict):
                    kinds.append(str(
                        proc.get("kind") or "")
                        .strip().lower())
                elif isinstance(proc, str):
                    kinds.append(proc.strip().lower())
        if not area_id or inherent is None \
                or control is None \
                or (planned is not None
                    and planned_val is None) \
                or not isinstance(procedures, list) \
                or any(k not in
                       AUDITRISK_PROCEDURE_KINDS
                       for k in kinds):
            bad_areas.append(area_id
                             or "areas[%d]" % index)
            continue
        if area_id in seen:
            duplicates.append(area_id)
            continue
        seen.add(area_id)
        rmm = inherent * control
        required = 1.0 if bad_target else min(
            1.0, target / rmm)
        achieved = None
        if planned_val is not None:
            achieved = rmm * planned_val
            if not bad_target \
                    and achieved > target + 1e-12:
                over_target.append(area_id)
        if not kinds:
            unanswered.append(area_id)
        if rmm >= AUDITRISK_HIGH_RMM \
                and "substantive" not in kinds:
            high_without_substantive.append(area_id)
        rows.append({
            "id": area_id,
            "assertion": str(
                raw.get("assertion") or ""),
            "inherent": round(inherent, 6),
            "control": round(control, 6),
            "rmm": round(rmm, 6),
            "required_detection": round(required, 6),
            "assurance_units": round(
                -math.log(required), 6)
            if required > 0 else None,
            "planned_detection": (
                round(planned_val, 6)
                if planned_val is not None else None),
            "achieved_audit_risk": (
                round(achieved, 6)
                if achieved is not None else None),
            "procedures": kinds})
    rows.sort(key=lambda r: r["id"])
    stats = {
        "bad_target": bad_target,
        "bad_areas": sorted(bad_areas),
        "duplicate_areas": sorted(duplicates),
        "unanswered": sorted(unanswered),
        "high_without_substantive": sorted(
            high_without_substantive),
        "over_target": sorted(over_target),
        "areas": len(rows),
        "max_rmm": max((r["rmm"] for r in rows),
                       default=0.0),
        "min_required_detection": min(
            (r["required_detection"] for r in rows),
            default=None),
        "total_assurance_units": round(sum(
            r["assurance_units"] or 0 for r in rows), 6),
        "high_rmm_areas": sum(
            1 for r in rows
            if r["rmm"] >= AUDITRISK_HIGH_RMM)}
    out = {"target_audit_risk": target,
           "areas": rows, "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def auditrisk_export_json_text(compiled):
    """تصدير JSON حتمي للمجمّع."""
    return json.dumps(compiled, sort_keys=True,
                      indent=1, ensure_ascii=False)


def auditrisk_export_csv_text(compiled):
    """تصدير CSV حتمي: سطر لكل منطقة تأكيد."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["id", "assertion", "inherent",
                     "control", "rmm",
                     "required_detection",
                     "assurance_units",
                     "planned_detection",
                     "achieved_audit_risk",
                     "procedures"])
    for row in compiled["areas"]:
        writer.writerow([
            row["id"], row["assertion"],
            row["inherent"], row["control"],
            row["rmm"], row["required_detection"],
            row["assurance_units"],
            row["planned_detection"],
            row["achieved_audit_risk"],
            "+".join(row["procedures"])])
    return buf.getvalue()


def _auditrisk_kwargs(d):
    return {"target_audit_risk": d.get(
        "target_audit_risk", 0.05)}


def _auditrisk_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    name = board.get("name") if isinstance(
        board, dict) else None
    if not str(name or "").strip():
        add("auditrisk-board-missing", "error",
            "board name is not declared",
            "declare board{name}")
    licence = d.get("licence") \
        if isinstance(d, dict) else None
    if licence != "contract-only":
        add("auditrisk-licence", "error",
            "licence %r is not contract-only"
            % (licence,),
            "declare licence contract-only; "
            "professional standards text stays out")
    rendered = d.get("rendered") \
        if isinstance(d, dict) else None
    areas = d.get("areas") if isinstance(d, dict) \
        else None
    complete = isinstance(rendered, dict) \
        and isinstance(areas, list) and bool(areas)
    verified = False
    facts = {}
    if isinstance(areas, list) and areas:
        try:
            proof = auditrisk_compile(
                areas, **_auditrisk_kwargs(d))
        except ValueError as exc:
            add("auditrisk-shape", "error", str(exc),
                "fix the declared areas/target shape",
                "areas")
            proof = None
        if proof is not None:
            st = proof["stats"]
            facts = {"areas": st["areas"],
                     "max_rmm": st["max_rmm"],
                     "min_required_detection":
                         st["min_required_detection"],
                     "total_assurance_units":
                         st["total_assurance_units"],
                     "sha256": proof["sha256"]}
            checks = [
                (st["bad_target"],
                 "auditrisk-target-range",
                 "target audit risk %s outside (0, 1)"
                 % proof["target_audit_risk"],
                 "set a target in (0, 1), e.g. 0.05",
                 "target"),
                (st["bad_areas"],
                 "auditrisk-bad-area",
                 "bad area %s (id, inherent/control "
                 "in (0, 1] or band, procedure kind)"
                 % (st["bad_areas"],),
                 "fix each area declaration", "areas"),
                (st["duplicate_areas"],
                 "auditrisk-duplicate-area",
                 "duplicate area id %s"
                 % (st["duplicate_areas"],),
                 "one row per assertion area",
                 "areas"),
                (st["over_target"],
                 "auditrisk-over-target",
                 "planned detection leaves achieved "
                 "audit risk above target in %s"
                 % (st["over_target"],),
                 "lower planned detection risk to "
                 "the required level or below",
                 "model"),
                (st["unanswered"],
                 "auditrisk-unanswered",
                 "area(s) with no response "
                 "procedure: %s" % (st["unanswered"],),
                 "add a response procedure per area",
                 "response"),
                (st["high_without_substantive"],
                 "auditrisk-high-rmm-response",
                 "high-RMM area(s) without a "
                 "substantive procedure: %s"
                 % (st["high_without_substantive"],),
                 "answer high RMM substantively, "
                 "not by controls/analytical alone",
                 "response"),
            ]
            for hit, code, message, fix, stage \
                    in checks:
                if hit:
                    add(code, "error", message, fix,
                        stage)
            if st["areas"] and all(
                    r["required_detection"] >= 1.0
                    for r in proof["areas"]):
                add("auditrisk-no-assurance-needed",
                    "warning",
                    "every area solves to required "
                    "detection risk 1.0; the model "
                    "asks for no substantive "
                    "assurance",
                    "re-check inherent/control "
                    "assessments before relying on "
                    "this", "model")
            if complete:
                if rendered != proof:
                    add("auditrisk-rendered-mismatch",
                        "error",
                        "rendered auditrisk compile "
                        "differs from "
                        "auditrisk_compile output",
                        "ship auditrisk_compile(...) "
                        "verbatim", "totals")
                else:
                    verified = True
    elif areas is not None:
        add("auditrisk-areas-empty", "error",
            "areas must be a non-empty list",
            "declare at least one assertion area",
            "areas")
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in AUDITRISK_STATUSES:
        add("auditrisk-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("auditrisk-output-failed", "error",
            "auditrisk marked failed",
            "recompile the risk model; do not ship")
    return findings, complete, verified, facts


def _auditrisk_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "auditrisk", raw, accepted, errors_first=True)


def _auditrisk_evaluate(d):
    return _gate_evaluate(_auditrisk_raw_findings,
                          _auditrisk_apply_accepted, d)


def _auditrisk_normalise(d):
    return _gate_normalise(
        d, "auditrisk", ("board", "licence", "areas"),
        _auditrisk_kwargs)


def auditrisk_plan(d):
    """تخطّط بوابة auditrisk. ``d`` هي {"board":
    {"name"}, "licence": "contract-only",
    "target_audit_risk"?, "areas",
    "rendered": <auditrisk_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("auditrisk",
                      _auditrisk_normalise,
                      _auditrisk_evaluate, d)


def auditrisk_check(plan):
    """تتحقق من قاموس :func:`auditrisk_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("auditrisk", "an",
                       _auditrisk_evaluate,
                       auditrisk_coverage, plan)


def auditrisk_report(plan):
    """نتيجة البوابة + عدّات لكل كود."""
    return _gate_report(auditrisk_check,
                        auditrisk_text, plan)


auditrisk_text = _gate_text_fn(
    "auditrisk", auditrisk_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def auditrisk_coverage():
    """ضمانات auditrisk الست، كلها مفروضة: الوردة
    البيضاء تحل معادلة مخاطر المراجعة محليًا لكل
    منطقة تأكيد وتربطها بإجراءات الاستجابة؛ نص
    المعايير المهنية وحكم المراجع يبقيان خارجًا."""
    return _gate_coverage(
        AUDITRISK_GUARANTEES,
        [("declared", "covered",
          "board, contract-only licence"),
         ("target", "covered", "target in (0, 1)"),
         ("areas", "covered",
          "unique areas, risk in (0, 1] or band"),
         ("model", "covered",
          "RMM = IR x CR, required DR solved"),
         ("response", "covered",
          "procedures per area, substantive at "
          "high RMM"),
         ("totals", "covered",
          "measured totals, hashed exports")])


def _handler(payload):
    """حكم audit.riskmodel على حزمة معلنة.

    بحمولة فيها areas بلا rendered يُجمَّع
    النموذج هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("auditrisk needs a dict "
                         "payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("areas") is None:
            raise ValueError("auditrisk needs "
                             "rendered, or areas")
        bundle["rendered"] = auditrisk_compile(
            bundle["areas"],
            **_auditrisk_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = auditrisk_report(auditrisk_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة نموذج مخاطر المراجعة: مخاطر "
        "المراجعة = الكامنة × الرقابة × الاكتشاف "
        "لكل منطقة تأكيد، وحل مخاطر الاكتشاف "
        "المطلوبة من الهدف، ووحدات تأكيد ‎-ln(DR)‎، "
        "وإجراءات استجابة لكل منطقة وإجراء موضوعي "
        "عند RMM مرتفع، وتصدير JSON وCSV مبصوم قبل "
        "الشحن (auditrisk audit risk model inherent "
        "control detection RMM assertion response "
        "procedures assurance moon audit-studio)",
        "board{name}, licence, "
        "target_audit_risk?, areas, rendered? | "
        "areas, accepted?"),
}
