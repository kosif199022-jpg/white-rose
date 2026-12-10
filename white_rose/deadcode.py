"""بوابة تدقيق الكود الميت (film.deadcode).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``deadcode`` في القلم الحي (تشغيل تدقيق):
دالة خاصة على المستوى الأعلى لا يظهر اسمها في أي
موضع آخر من وحدتها (ولا في نص خارجي معلن) ميتة،
واسم معرّف مرتين على المستوى الأعلى تظليل. الدوال
العامة API أبدًا لا تُعدّ ميتة. متحفظة بالبناء:
اسم مذكور في سلسلة أو docstring يُعدّ مرجعيًا،
فالبوابة تُنقص الإبلاغ بدل اتهام كود حي. نموذج
فقط، لا محلّل خارجي منسوخ ولا مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
بوابات الوردة الأخرى تحكم على مخرجات إنتاج، هذه
وحدها تدقق نص مصدر بايثون نفسه بحثًا عن دوال
خاصة ميتة وتعريفات مظلِّلة.

- :func:`dead_code_audit` تدقيق نص مصدر وحقائقه
  وهاشه.
- :func:`deadcode_png_bytes` ورقة تدقيق PNG.
- البوابة ``deadcode_plan/check/report/text/coverage``
  تحكم على الحزمة {film, module, source_text,
  external_texts, allow, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق +
  سبب؛ التحذيرات (مسموح ميت/allow عتيق) لا
  تسحب الجاهزية في هذه البوابة كما في القلم.

حد صريح: الإرسال الديناميكي بأسماء محسوبة غير
مرئي، ولهذا تُعدّ ذكرات السلاسل مراجع.
"""

import ast
import hashlib
import io
import re

CAPABILITY = "film.deadcode"

DEADCODE_GUARANTEES = (
    ("declared", "film and module declared; source text "
     "supplied, never read from disk by the gate"),
    ("parsed", "source parsed with ast; syntax errors "
     "surfaced, never guessed around"),
    ("private", "only private top-level functions judged; "
     "public API never counted dead"),
    ("referenced", "a name in any string/docstring/external "
     "text counts as referenced (conservative)"),
    ("duplicates", "top-level names defined twice surfaced "
     "as shadowing"),
    ("output", "audit re-derived, source sha pinned, done"),
)
DEADCODE_STATUSES = ("completed", "failed")
DEADCODE_MIN_DEFS = 3
DEADCODE_MAX_DEFS = 5000
DEADCODE_MAX_SOURCE_CHARS = 4000000


def dead_code_audit(source, module="film_check",
                    external_texts=(), allow=()):
    """Audit Python *source* text for dead private code.

    Returns facts: top-level/private def counts, dead private
    functions (name, line span, lines) whose identifier occurs
    nowhere else in the source or *external_texts*, allowed
    dead names (declared in *allow*, reported apart), stale
    allow entries, duplicate top-level definitions, and the
    source sha256. Raises ValueError on bad input/syntax."""
    if not isinstance(source, str) or not source.strip():
        raise ValueError("source must be non-empty text")
    if len(source) > DEADCODE_MAX_SOURCE_CHARS:
        raise ValueError("source over budget: %d chars"
                         % len(source))
    if not isinstance(module, str) or not module.strip():
        raise ValueError("module must be declared")
    external_texts = tuple(external_texts or ())
    allow = tuple(allow or ())
    for text in external_texts:
        if not isinstance(text, str):
            raise ValueError("external_texts must be text")
    for name in allow:
        if not isinstance(name, str) or not name:
            raise ValueError("allow entries must be names")
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        raise ValueError("source does not parse: %s" % exc)
    defs = [n for n in tree.body
            if isinstance(n, (ast.FunctionDef,
                              ast.AsyncFunctionDef))]
    if len(defs) > DEADCODE_MAX_DEFS:
        raise ValueError("too many defs: %d" % len(defs))
    counts = {}
    for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*",
                             source):
        counts[token] = counts.get(token, 0) + 1
    for text in external_texts:
        for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*",
                                 text):
            counts[token] = counts.get(token, 0) + 1
    seen = {}
    duplicates = []
    for node in defs:
        if node.name in seen:
            duplicates.append(
                {"name": node.name,
                 "first_line": seen[node.name],
                 "line": node.lineno})
        else:
            seen[node.name] = node.lineno
    dead, allowed_dead = [], []
    private = 0
    for node in defs:
        name = node.name
        if not name.startswith("_") \
                or name.startswith("__"):
            continue
        private += 1
        if counts.get(name, 0) > 1:
            continue
        entry = {"name": name, "line": node.lineno,
                 "end_line": node.end_lineno,
                 "lines": node.end_lineno - node.lineno + 1}
        if name in allow:
            allowed_dead.append(entry)
        else:
            dead.append(entry)
    dead_names = {e["name"] for e in dead + allowed_dead}
    stale_allow = sorted(set(allow) - dead_names)
    return {
        "module": module,
        "source_chars": len(source),
        "source_lines": source.count("\n") + 1,
        "top_level_defs": len(defs),
        "private_defs": private,
        "dead": dead,
        "dead_count": len(dead),
        "dead_lines": sum(e["lines"] for e in dead),
        "allowed_dead": allowed_dead,
        "stale_allow": stale_allow,
        "duplicates": duplicates,
        "duplicate_count": len(duplicates),
        "sha256": hashlib.sha256(
            source.encode("utf-8")).hexdigest(),
    }


def deadcode_png_bytes(source, **kwargs):
    """Audit sheet: def counts, dead/duplicate verdict."""
    from PIL import Image, ImageDraw
    audit = dead_code_audit(source, **kwargs)
    width, height = 960, 420
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((40, 12),
              "deadcode audit: %s, %d top-level def(s), "
              "%d private" % (audit["module"],
                              audit["top_level_defs"],
                              audit["private_defs"]),
              fill=(235, 235, 240))
    clean = audit["dead_count"] == 0 \
        and audit["duplicate_count"] == 0
    draw.rectangle([40, 70, width - 40, 130],
                   fill=(90, 200, 140) if clean
                   else (220, 90, 90))
    draw.text((56, 92),
              "CLEAN - no dead private code, no shadowing"
              if clean else
              "DEAD %d (%d lines), DUPLICATES %d"
              % (audit["dead_count"], audit["dead_lines"],
                 audit["duplicate_count"]),
              fill=(16, 16, 20))
    y = 160
    for entry in audit["dead"][:8]:
        draw.text((40, y), "dead %s (line %d, %d lines)"
                  % (entry["name"], entry["line"],
                     entry["lines"]),
                  fill=(230, 180, 80))
        y += 26
    draw.text((40, height - 44),
              "%d source line(s), sha256 %s"
              % (audit["source_lines"],
                 audit["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _deadcode_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("deadcode-film-undeclared", "error",
            "film name not declared",
            "declare film {name}")
    module = d.get("module")
    if not isinstance(module, str) or not module.strip():
        add("deadcode-module-undeclared", "error",
            "module not declared", "declare the module name")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = dead_code_audit(
            d.get("source_text"), module=module or "module",
            external_texts=d.get("external_texts") or (),
            allow=d.get("allow") or ())
    except (ValueError, TypeError) as exc:
        add("deadcode-invalid-input", "error", str(exc),
            "supply parseable Python source text")
        proof = None
    if proof is not None:
        facts = {k: proof[k] for k in (
            "module", "source_lines", "top_level_defs",
            "private_defs", "dead_count", "dead_lines",
            "duplicate_count", "sha256")}
        if proof["top_level_defs"] < DEADCODE_MIN_DEFS:
            add("deadcode-too-few-defs", "error",
                "only %d top-level def(s)"
                % proof["top_level_defs"],
                "audit a real module, not a fragment")
        if proof["dead_count"]:
            add("deadcode-dead-private", "error",
                "dead private function(s): %s"
                % ", ".join(e["name"]
                            for e in proof["dead"][:8]),
                "delete them or wire them in; declare "
                "allow only with a reason")
        if proof["duplicate_count"]:
            add("deadcode-duplicate-defs", "error",
                "top-level name(s) defined twice: %s"
                % ", ".join(e["name"]
                            for e in proof["duplicates"][:8]),
                "keep one definition; the later shadows "
                "the earlier")
        if proof["allowed_dead"]:
            add("deadcode-allowed-dead", "warning",
                "allowed dead function(s): %s"
                % ", ".join(e["name"]
                            for e in proof["allowed_dead"]),
                "delete when the reason expires")
        if proof["stale_allow"]:
            add("deadcode-stale-allow", "warning",
                "allow entr(ies) not dead: %s"
                % ", ".join(proof["stale_allow"]),
                "prune the allow list")
        if complete:
            if rendered != proof:
                add("deadcode-rendered-mismatch", "error",
                    "rendered audit differs from "
                    "dead_code_audit output",
                    "ship dead_code_audit(...) verbatim")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in DEADCODE_STATUSES:
        add("deadcode-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("deadcode-output-failed", "error",
            "audit run marked failed",
            "re-run the audit; do not ship a failed audit")
    return findings, complete, verified, facts


def _deadcode_apply_accepted(raw, accepted):
    final, waived = [], []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "deadcode-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "deadcode-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _deadcode_evaluate(d):
    raw, complete, verified, facts = \
        _deadcode_raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _deadcode_apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _deadcode_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("deadcode bundle must be a dict")
    return {"film": d.get("film"),
            "module": d.get("module"),
            "source_text": d.get("source_text"),
            "external_texts": list(
                d.get("external_texts") or ()),
            "allow": list(d.get("allow") or ()),
            "rendered": d.get("rendered"),
            "status": d.get("status", "completed"),
            "accepted": d.get("accepted") or []}


def deadcode_plan(d):
    """Plan the dead-code audit gate. ``d`` is {"film":
    {"name"}, "module", "source_text", "external_texts",
    "allow", "rendered": <dead_code_audit output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification (audit + sha re-derived)."""
    normalised = _deadcode_normalise(d)
    findings, waived, complete, verified, facts = \
        _deadcode_evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "deadcode", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "deadcode_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "deadcode_verified": verified,
        "facts": facts})
    return normalised


def deadcode_check(plan):
    """Validate a :func:`deadcode_plan` dict; findings are
    re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "deadcode":
        raise ValueError("not a deadcode_plan dict")
    findings, waived, complete, verified, facts = \
        _deadcode_evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "deadcode_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "deadcode_verified": verified,
            "facts": facts,
            "coverage": deadcode_coverage()}


def deadcode_report(plan):
    """Gate result + per-code counts for one job."""
    result = deadcode_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = deadcode_text(plan)
    return result


def deadcode_text(plan):
    """One-line summary + one line per finding."""
    result = deadcode_check(plan)
    lines = ["deadcode: %d error(s), %d warning(s), "
             "deadcode_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["deadcode_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def deadcode_coverage():
    """The six deadcode guarantees, all enforced, plus honest
    pipeline coverage: dead_code_audit really parses the
    source and counts references; dynamic dispatch through
    computed names stays invisible, which is why string and
    docstring mentions count as references."""
    return {"total": len(DEADCODE_GUARANTEES),
            "enforced": len(DEADCODE_GUARANTEES),
            "guarantees": [g[0] for g in DEADCODE_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, module, source declared"},
                {"stage": "parsed", "status": "covered",
                 "note": "ast parse, syntax surfaced"},
                {"stage": "private", "status": "covered",
                 "note": "public API never judged"},
                {"stage": "referenced", "status": "covered",
                 "note": "strings/externals count, "
                         "conservative"},
                {"stage": "duplicates", "status": "covered",
                 "note": "shadowing surfaced"},
                {"stage": "output", "status": "covered",
                 "note": "audit re-derived, sha pinned"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, module, source_text, ...}
    فيُدقَّق هنا (mode: "measure")؛ بلا مخرج وبلا
    مصدر تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("deadcode needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("source_text"):
            raise ValueError(
                "deadcode needs rendered, or source_text")
        bundle["rendered"] = dead_code_audit(
            bundle["source_text"],
            module=bundle.get("module") or "module",
            external_texts=bundle.get("external_texts") or (),
            allow=bundle.get("allow") or ())
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = deadcode_report(deadcode_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تدقيق الكود الميت: دالة خاصة على "
        "المستوى الأعلى لا يظهر اسمها في موضع آخر "
        "من وحدتها ولا في نص خارجي معلن ميتة، واسم "
        "معرّف مرتين تظليل يُظهَر، والعامة API أبدًا "
        "لا تُعدّ ميتة، وذكر السلسلة مرجع متحفظ — "
        "تحكم على نص المصدر نفسه قبل الشحن",
        "film{name}, module, source_text, "
        "external_texts?, allow?, rendered? | "
        "source_text, accepted?"),
}
