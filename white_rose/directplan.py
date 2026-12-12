"""عقد خطة المخرج بلا تصيير (direct.directplan).

نقل حرفي مكيّف بأمر المالك 2026-12-12 من
``engine/rose_direct_v71.py`` في القلم الحي
(دلتا f14deca..be98331): مدخل عام plan-only
للمخرج — موجز 1–4000 حرف، نوع من KINDS، مدة
مطلوبة في (0,600] ثانية تُسجَّل في الخطة فقط،
1–8 وسوم أسلوب كل منها ≤80 حرفًا مفصولة بـ +
تُدمج تفضيلًا لا محمّل عرض، والناتج موسوم
schema=living-pen.director-plan.v1 و
result_type=plan_only بلا ادعاء تصيير. التكييف
الوحيد: الاستيراد من ``.director`` في الوردة
البيضاء (direct/KINDS موجودان بنفس العقد) بدل
pen_director، وإضافة بوابة تحكم على الخطة
المعلنة (تشريح برومبت، قفل الشخصيتين، منع
النص، تجاوزات مسجلة بقواعدها).

الفرق عن القريب: ``direct.director_rules``
يولّد الخطة؛ لا شيء قبله حكم على مغلف
plan-only المعلن وحدود مدخلاته وصدق عدم
التصيير في بوابة واحدة.
"""

import argparse
import hashlib
import json
import math

from .director import KINDS, direct
from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text_fn as _gate_text_fn
from .gate_report import gate_apply_accepted as _gate_apply_accepted
from .gate_report import gate_evaluate as _gate_evaluate
from .gate_report import gate_coverage as _gate_coverage
from .gate_report import gate_finding_adder_declared as _adder
from .gate_report import gate_normalise as _gate_normalise

CAPABILITY = "direct.directplan"
DIRECTPLAN_SCHEMA = "living-pen.director-plan.v1"
DIRECTPLAN_STATUSES = ("completed", "failed")
DIRECTPLAN_GUARANTEES = (
    ("declared", "board and contract-only licence declared; "
     "brief is 1-4000 chars and kind is a director kind"),
    ("bounds", "requested duration is in (0,600] seconds and "
     "styles are 1-8 labels of at most 80 chars joined by +"),
    ("plan_only", "result is schema-stamped plan_only with no "
     "rendered artifact or render claim"),
    ("prompt", "image prompt carries anatomy labels, both "
     "locked characters, and the no-text exclusion"),
    ("overrides", "every override records the rules it touches"),
    ("totals", "totals measured, probes verify plan fields, "
     "exports hashed and deterministic"),
)


# --- literal-adapted rose_direct_v71 entry point ---
def _duration(arg):
    try:
        seconds = float(arg)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "expected a number of seconds") from exc
    if not math.isfinite(seconds) or not 0 < seconds <= 600:
        raise argparse.ArgumentTypeError(
            "duration must be in (0, 600] seconds")
    return seconds


def _styles(arg):
    styles = [part.strip() for part in arg.split("+")]
    if not styles or len(styles) > 8 \
            or any(not s or len(s) > 80 for s in styles):
        raise argparse.ArgumentTypeError(
            "use 1–8 non-empty style labels separated by +")
    return styles


def direct_plan_result(brief, kind="portrait", seconds=None,
                       styles=None):
    """خطة مخرج plan-only من موجز (نقل حرفي مكيّف)."""
    brief = str(brief or "").strip()
    if not brief or len(brief) > 4000:
        raise ValueError("direct: expected a brief of "
                         "1–4000 characters")
    if seconds is not None:
        seconds = _duration(str(seconds))
    styles = list(styles or [])
    if styles:
        styles = _styles("+".join(styles))
    options = {"style": " + ".join(styles)} if styles else {}
    result = direct(brief, kind=kind, **options)
    result.update(schema=DIRECTPLAN_SCHEMA,
                  result_type="plan_only",
                  requested_duration_seconds=seconds,
                  requested_styles=styles)
    return result


def register(subparsers):
    cmd = subparsers.add_parser(
        "direct",
        help="plan a shot with the director (no render)")
    cmd.add_argument("brief",
                     help="what the shot should communicate")
    cmd.add_argument("--kind", choices=KINDS, default="portrait")
    cmd.add_argument("--seconds", type=_duration,
                     help="desired shot length recorded in the plan")
    cmd.add_argument("--styles", type=_styles,
                     help="style preferences separated by +")
    cmd.set_defaults(ext_func=_run)
    return cmd


def _run(args):
    try:
        result = direct_plan_result(
            args.brief, kind=args.kind, seconds=args.seconds,
            styles=args.styles)
    except ValueError as exc:
        print("direct: %s" % exc)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


# --- gate over a declared plan ---
def directplan_compile(brief, plan, kind="portrait", seconds=None,
                       styles=None, probes=None):
    """يجمّع عقد خطة معلنة ويقيس صدقها؛ ValueError
    على أشكال مشوّهة، والانتهاكات في stats."""
    if not isinstance(plan, dict):
        raise ValueError("directplan plan must be a dict")
    brief_out = str(brief or "").strip()
    styles_out = [str(s).strip() for s in styles or []]
    prompt = str(plan.get("image_prompt") or "")
    low = prompt.casefold()
    overrides = plan.get("overrides") or []
    if not isinstance(overrides, list):
        raise ValueError("directplan overrides must be a list")
    bad_brief = [] if 1 <= len(brief_out) <= 4000 else ["brief"]
    bad_kind = [] if kind in KINDS else [str(kind)]
    bad_seconds = []
    if seconds is not None and (
            isinstance(seconds, bool)
            or not isinstance(seconds, (int, float))
            or not math.isfinite(seconds)
            or not 0 < seconds <= 600):
        bad_seconds.append(seconds)
    bad_styles = [s for s in styles_out if not s or len(s) > 80]
    if len(styles_out) > 8:
        bad_styles.append("too_many")
    plan_only_bad = []
    if plan.get("schema") != DIRECTPLAN_SCHEMA:
        plan_only_bad.append("schema")
    if plan.get("result_type") != "plan_only":
        plan_only_bad.append("result_type")
    for key in ("rendered_url", "rendered_path", "video_url",
                "image_url"):
        if plan.get(key):
            plan_only_bad.append(key)
    if plan.get("requested_duration_seconds") != seconds:
        plan_only_bad.append("requested_duration_seconds")
    if list(plan.get("requested_styles") or []) != styles_out:
        plan_only_bad.append("requested_styles")
    anatomy = [label for label in
               ("role:", "subject:", "characters:", "action:",
                "camera:", "format:") if label not in low]
    characters_bad = []
    chars = plan.get("characters") or {}
    if not isinstance(chars, dict) or not chars.get("girl") \
            or not chars.get("boy"):
        characters_bad.append("characters")
    elif str(chars["girl"]).casefold() not in low \
            or str(chars["boy"]).casefold() not in low:
        characters_bad.append("prompt_characters")
    no_text_bad = [] if "no on-screen text" in low else ["no_text"]
    override_bad = [str(o.get("option") or "?") for o in overrides
                    if not isinstance(o, dict)
                    or not o.get("option")
                    or not isinstance(o.get("rules_touched"), list)]
    probe_rows, probe_bad = [], []
    for p in probes or []:
        if not isinstance(p, dict):
            raise ValueError("directplan probe must be a dict")
        field = str(p.get("field") or "")
        expect = p.get("expect")
        got = plan.get(field)
        passed = field in plan and (expect is None or expect == got)
        if not passed:
            probe_bad.append([field, expect, got])
        probe_rows.append({"field": field, "expect": expect,
                           "value": got, "passed": passed})
    stats = {"brief_chars": len(brief_out), "kind": kind,
             "styles": len(styles_out),
             "rules_applied": len(plan.get("rules_applied") or []),
             "overrides": len(overrides),
             "bad_brief": bad_brief, "bad_kind": bad_kind,
             "bad_seconds": bad_seconds, "bad_styles": bad_styles,
             "plan_only_bad": plan_only_bad, "anatomy_missing": anatomy,
             "characters_bad": characters_bad,
             "no_text_bad": no_text_bad, "override_bad": override_bad,
             "probe_mismatches": probe_bad}
    stats["ship_ready"] = not any(
        stats[k] for k in ("bad_brief", "bad_kind", "bad_seconds",
                           "bad_styles", "plan_only_bad",
                           "anatomy_missing", "characters_bad",
                           "no_text_bad", "override_bad",
                           "probe_mismatches"))
    req = {"brief": brief_out, "kind": kind, "seconds": seconds,
           "styles": styles_out, "plan": plan,
           "probes": probe_rows, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode()).hexdigest()
    return req


def directplan_export_json_text(brief, plan, **kw):
    return json.dumps(directplan_compile(brief, plan, **kw),
                      indent=2, sort_keys=True,
                      ensure_ascii=False) + "\n"


def directplan_manifest_text(brief, plan, **kw):
    req = directplan_compile(brief, plan, **kw)
    return ("directplan manifest: %s kind=%s seconds=%s styles=%s\n"
            "sha256: %s\n" % (req["brief"][:60], req["kind"],
                               req["seconds"],
                               "+".join(req["styles"]), req["sha256"]))


def directplan_svg_text(brief, plan, **kw):
    req = directplan_compile(brief, plan, **kw)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="900" '
            'height="160"><rect width="900" height="160" '
            'fill="#181820"/><text x="30" y="60" fill="#f0f0f5" '
            'font-size="14">directplan %s: %d rules, %d overrides, '
            'plan_only</text></svg>\n'
            % (req["kind"], req["stats"]["rules_applied"],
               req["stats"]["overrides"]))


def _kwargs(d):
    return {"kind": d.get("scene_kind", "portrait"),
            "seconds": d.get("seconds"),
            "styles": d.get("styles"), "probes": d.get("probes")}


def _raw(d):
    findings = []
    add = _adder(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("directplan-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    if str(d.get("licence") or "").strip().lower() != "contract-only":
        add("directplan-licence", "error",
            "licence %r is not contract-only (plan contract; "
            "no render claimed)" % (d.get("licence"),),
            "declare contract-only")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified, facts = False, {}
    try:
        proof = directplan_compile(d.get("brief"), d.get("plan"),
                                   **_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("directplan-invalid-input", "error", str(exc),
            "declare a plan the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"brief_chars": st["brief_chars"], "kind": st["kind"],
                 "styles": st["styles"],
                 "rules_applied": st["rules_applied"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["bad_brief"] or st["bad_kind"],
             "directplan-declared",
             "brief outside 1-4000 chars or unknown kind %s"
             % (st["bad_kind"],), "brief 1-4000, kind in KINDS",
             "declared"),
            (st["bad_seconds"] or st["bad_styles"],
             "directplan-bounds",
             "seconds %s outside (0,600] or bad styles %s"
             % (st["bad_seconds"], st["bad_styles"]),
             "seconds (0,600], 1-8 styles <=80 chars", "bounds"),
            (st["plan_only_bad"], "directplan-plan-only",
             "plan-only envelope broken: %s" % (st["plan_only_bad"],),
             "schema + result_type plan_only, no rendered "
             "artifact, requested fields recorded", "plan_only"),
            (st["anatomy_missing"] or st["characters_bad"]
             or st["no_text_bad"], "directplan-prompt",
             "anatomy missing %s, characters %s, no-text %s"
             % (st["anatomy_missing"], st["characters_bad"],
                st["no_text_bad"]),
             "full prompt anatomy, locked characters, no text",
             "prompt"),
            (st["override_bad"], "directplan-overrides",
             "override without recorded rules: %s"
             % (st["override_bad"],),
             "record rules_touched per override", "overrides"),
            (st["probe_mismatches"], "directplan-probe-mismatch",
             "probe differs: %s" % (st["probe_mismatches"],),
             "fix plan or probe", "totals"),
        ]
        for hit, code, msg, fix, stage in checks:
            if hit:
                add(code, "error", msg, fix, stage)
        if complete:
            if rendered != proof:
                add("directplan-rendered-mismatch", "error",
                    "rendered compile differs from "
                    "directplan_compile output",
                    "ship directplan_compile(...) verbatim", "totals")
            else:
                verified = True
    status = d.get("status", "completed") if isinstance(d, dict) \
        else "completed"
    if status not in DIRECTPLAN_STATUSES:
        add("directplan-status-unknown", "error",
            "unknown status %r" % (status,), "completed or failed")
    elif status == "failed":
        add("directplan-output-failed", "error",
            "directplan marked failed", "replan; do not ship")
    return findings, complete, verified, facts


def _evaluate(d):
    return _gate_evaluate(
        _raw, lambda raw, acc: _gate_apply_accepted(
            "directplan", raw, acc, errors_first=True), d)


def _normalise(d):
    return _gate_normalise(d, "directplan",
                           ("board", "licence", "brief", "plan", "scene_kind"),
                           _kwargs)


def directplan_plan(d):
    return _gate_plan("directplan", _normalise, _evaluate, d)


def directplan_check(plan):
    return _gate_check("directplan", "a", _evaluate,
                       directplan_coverage, plan)


def directplan_report(plan):
    return _gate_report(directplan_check, directplan_text, plan)


directplan_text = _gate_text_fn(
    "directplan", directplan_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def directplan_coverage():
    return _gate_coverage(
        DIRECTPLAN_GUARANTEES,
        [(g[0], "covered", g[1]) for g in DIRECTPLAN_GUARANTEES])


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("directplan needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("brief"):
            raise ValueError("directplan needs rendered or brief")
        if not isinstance(bundle.get("plan"), dict):
            bundle["plan"] = direct_plan_result(
                bundle["brief"], kind=bundle.get("scene_kind", "portrait"),
                seconds=bundle.get("seconds"),
                styles=bundle.get("styles"))
        bundle["rendered"] = directplan_compile(
            bundle["brief"], bundle["plan"], **_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = directplan_report(directplan_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
        report["plan"] = bundle["plan"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {CAPABILITY: (
    "بوابة عقد خطة المخرج بلا تصيير rose_direct: موجز 1-4000 "
    "حرف ونوع مشهد ومدة مطلوبة في (0,600] و1-8 أساليب "
    "مفصولة بـ + ومغلف plan_only مختوم بالمخطط وتشريح "
    "برومبت وقفل الشخصيتين ومنع النص وتجاوزات بقواعدها "
    "قبل الشحن (directplan director plan plan_only brief "
    "kind seconds styles rose_direct no render)",
    "board{name}, licence, brief, plan?, scene_kind?, "
    "seconds?, styles?, probes?, rendered? | brief, accepted?")}
