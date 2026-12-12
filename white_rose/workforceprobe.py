"""بوابة عقد إيصالات مجسّات القوى العاملة (render.workforceprobe).

إعادة تنفيذ مستقلة من دراسة دلتا القلم الحي
2026-12-12 (f14deca..be98331): تحقق dec8
(CindyScript/DXOpal/Pencil Code + إعادة Pyxel)،
وdec09 (NodeBox)، وdec11 (PhysX/libfive).
الإيصال الصادق: أداة معروفة وإصدار ورخصة معلنة،
وتنفيذ أصلي بمجسّ ثابت مسجّل بلا بديل Python،
ونقاط/هندسة مقاسة وبصمات SHA-256 للمحرك والهندسة
والأثر، ونطاق محدود معلن (ليس المحرر الكامل ولا
إنتاجًا كاملًا)، وحساب تغطية يجمع بلا تضخيم
(موثّق + غير مؤهل + مرجعي فقط = الفهرس)، وحالات
unavailable/failed/not_qualified/reference_only
بسبب معلن ولا تُحسب توثيقًا. الرخص اليسارية
(GPL/AGPL مثل NodeBox GPL-2.0) عقد فقط: لا كود
ولا ملفات طرف ثالث مضمّنة ولا تُدّعى إعادة توزيع.
لا يُشغَّل أي مضيف خارجي هنا؛ البوابة تحكم على
إيصالات معلنة فقط.

الفرق عن القريب: ``render.languages`` يشغّل عمال
الوردة المشحونة ويقيس خطوطهم؛ لا شيء قبلها حكم
على إيصالات أدوات خارجية ثابتة المجسّ ببصمات
محرك/هندسة/أثر وحساب تغطية فهرس وحالات صدق.
"""

import hashlib
import json
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text_fn as _gate_text_fn
from .gate_report import gate_apply_accepted as _gate_apply_accepted
from .gate_report import gate_evaluate as _gate_evaluate
from .gate_report import gate_coverage as _gate_coverage
from .gate_report import gate_finding_adder_declared as _adder
from .gate_report import gate_normalise as _gate_normalise

CAPABILITY = "render.workforceprobe"
WORKFORCEPROBE_TOOLS = {
    "CindyScript": ("dec8", "geometry and procedural art"),
    "DXOpal": ("dec8", "2D drawing and animation"),
    "Pencil Code": ("dec8", "2D drawing and animation"),
    "Pyxel": ("dec8", "2D drawing and animation"),
    "NodeBox": ("dec09", "2D drawing and animation"),
    "PhysX": ("dec11", "3D and geometry engines"),
    "libfive": ("dec11", "3D and geometry engines"),
}
WORKFORCEPROBE_VERIFICATIONS = (
    "verified_png", "verified_raster", "unavailable",
    "failed", "not_qualified", "reference_only")
WORKFORCEPROBE_VERIFIED = ("verified_png", "verified_raster")
WORKFORCEPROBE_COPYLEFT = ("GPL", "AGPL", "LGPL")
WORKFORCEPROBE_STATUSES = ("completed", "failed")
_SHA = re.compile(r"^[0-9a-f]{64}$")
WORKFORCEPROBE_GUARANTEES = (
    ("declared", "board and contract-only licence declared; "
     "receipts name catalogued dec8/dec09/dec11 tools"),
    ("native", "a verified receipt is native, fixed-probe, "
     "registered, and never a Python fallback"),
    ("measured", "verified receipts carry version, licence, "
     "points, artifact name and 64-hex sha256 hashes"),
    ("scope", "every receipt declares a limited scope; "
     "copyleft tools are contract-only, nothing embedded"),
    ("honesty", "unavailable/failed/not_qualified/"
     "reference_only receipts carry a reason and are "
     "never counted as verified"),
    ("totals", "coverage accounting sums to the catalog, "
     "probes verify per-tool state, exports are hashed"),
)


def _sha_ok(v):
    return bool(_SHA.match(str(v or "")))


def workforceprobe_compile(receipts, totals=None, probes=None):
    """يجمّع عقد إيصالات مجسّات؛ يرفع ValueError على
    أشكال مشوّهة، والانتهاكات الدلالية في stats."""
    if not isinstance(receipts, list) or not receipts:
        raise ValueError("workforceprobe receipts must be a non-empty list")
    if len(receipts) > 65536:
        raise ValueError("workforceprobe receipts too many")
    rows, bad, dup, seen = [], [], [], set()
    fallback, unregistered, unmeasured, bad_hash = [], [], [], []
    no_scope, copyleft_embedded, dishonest = [], [], []
    for r in receipts:
        if not isinstance(r, dict):
            raise ValueError("workforceprobe receipt must be a dict")
        tool = str(r.get("tool") or "")
        ver = str(r.get("verification") or "")
        if tool in seen:
            dup.append(tool)
        seen.add(tool)
        points = r.get("points")
        row = {
            "tool": tool,
            "batch": WORKFORCEPROBE_TOOLS.get(tool, ("", ""))[0],
            "version": str(r.get("version") or ""),
            "licence": str(r.get("licence") or ""),
            "verification": ver,
            "execution_route": str(r.get("execution_route") or ""),
            "registered_probe": r.get("registered_probe") is True,
            "native": r.get("native") is True,
            "fallback": r.get("fallback") is True,
            "points": points if isinstance(points, int)
                      and not isinstance(points, bool) else None,
            "artifact": str(r.get("artifact") or ""),
            "artifact_sha256": str(r.get("artifact_sha256") or ""),
            "geometry_sha256": str(r.get("geometry_sha256") or ""),
            "engine_sha256": str(r.get("engine_sha256") or ""),
            "width": r.get("width"), "height": r.get("height"),
            "scope": str(r.get("scope") or ""),
            "reason": str(r.get("reason") or ""),
            "embedded": r.get("embedded") is True,
        }
        rows.append(row)
        if tool not in WORKFORCEPROBE_TOOLS \
                or ver not in WORKFORCEPROBE_VERIFICATIONS \
                or not row["version"] or not row["licence"]:
            bad.append(tool or "?")
        if ver in WORKFORCEPROBE_VERIFIED:
            if not row["native"] or row["fallback"]:
                fallback.append(tool)
            if row["execution_route"] != "fixed-probe" \
                    or not row["registered_probe"]:
                unregistered.append(tool)
            if not row["points"] or row["points"] <= 0 \
                    or not row["artifact"] \
                    or not isinstance(row["width"], int) \
                    or not isinstance(row["height"], int) \
                    or row["width"] < 64 or row["height"] < 64:
                unmeasured.append(tool)
            if not _sha_ok(row["artifact_sha256"]) or (
                    row["geometry_sha256"]
                    and not _sha_ok(row["geometry_sha256"])) or (
                    row["engine_sha256"]
                    and not _sha_ok(row["engine_sha256"])):
                bad_hash.append(tool)
        elif ver in WORKFORCEPROBE_VERIFICATIONS and not row["reason"]:
            dishonest.append(tool)
        if not row["scope"]:
            no_scope.append(tool)
        if any(c in row["licence"].upper()
               for c in WORKFORCEPROBE_COPYLEFT) and row["embedded"]:
            copyleft_embedded.append(tool)
    verified = sum(1 for r in rows
                   if r["verification"] in WORKFORCEPROBE_VERIFIED)
    totals_out, bad_totals = None, []
    if totals is not None:
        if not isinstance(totals, dict):
            raise ValueError("workforceprobe totals must be a dict")
        totals_out = {k: totals.get(k) for k in
                      ("catalog", "verified", "unqualified",
                       "research_only")}
        vals = list(totals_out.values())
        if any(not isinstance(v, int) or isinstance(v, bool) or v < 0
               for v in vals) \
                or totals_out["catalog"] != (
                    totals_out["verified"]
                    + totals_out["unqualified"]
                    + totals_out["research_only"]) \
                or totals_out["verified"] < verified:
            bad_totals.append("totals")
    probe_rows, probe_bad = [], []
    by_tool = {r["tool"]: r for r in rows}
    for p in probes or []:
        if not isinstance(p, dict):
            raise ValueError("workforceprobe probe must be a dict")
        tool = str(p.get("tool") or "")
        expect = p.get("expect_verification")
        got = by_tool.get(tool, {}).get("verification")
        passed = got is not None and (expect is None or expect == got)
        if not passed:
            probe_bad.append([tool, expect, got])
        probe_rows.append({"tool": tool,
                           "expect_verification": expect,
                           "verification": got, "passed": passed})
    stats = {"receipts": len(rows), "verified": verified,
             "batches": sorted({r["batch"] for r in rows if r["batch"]}),
             "points_total": sum(r["points"] or 0 for r in rows),
             "bad_receipts": bad, "duplicate_tools": dup,
             "fallback_claims": fallback,
             "unregistered_probes": unregistered,
             "unmeasured": unmeasured, "bad_hashes": bad_hash,
             "no_scope": no_scope,
             "copyleft_embedded": copyleft_embedded,
             "dishonest_states": dishonest,
             "bad_totals": bad_totals, "probe_mismatches": probe_bad}
    stats["ship_ready"] = not any(
        stats[k] for k in ("bad_receipts", "duplicate_tools",
                           "fallback_claims", "unregistered_probes",
                           "unmeasured", "bad_hashes", "no_scope",
                           "copyleft_embedded", "dishonest_states",
                           "bad_totals", "probe_mismatches")) \
        and verified > 0
    req = {"receipts": rows, "totals": totals_out,
           "probes": probe_rows, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return req


def workforceprobe_at(receipts, tool, **kw):
    """حالة أداة واحدة من الإيصالات؛ المجهولة تُرفض."""
    req = workforceprobe_compile(receipts, **kw)
    for r in req["receipts"]:
        if r["tool"] == tool:
            state = {"tool": tool, "batch": r["batch"],
                     "verification": r["verification"],
                     "native": r["native"], "fallback": r["fallback"],
                     "points": r["points"]}
            state["sha256"] = hashlib.sha256(json.dumps(
                state, sort_keys=True,
                separators=(",", ":")).encode()).hexdigest()
            return state
    raise ValueError("workforceprobe unknown tool %r" % (tool,))


def workforceprobe_export_json_text(receipts, **kw):
    return json.dumps(workforceprobe_compile(receipts, **kw),
                      indent=2, sort_keys=True) + "\n"


def workforceprobe_export_csv_text(receipts, **kw):
    req = workforceprobe_compile(receipts, **kw)
    lines = ["tool,batch,version,verification,points,artifact_sha256"]
    for r in req["receipts"]:
        lines.append("%s,%s,%s,%s,%s,%s" % (
            r["tool"], r["batch"], r["version"], r["verification"],
            r["points"], r["artifact_sha256"]))
    return "\n".join(lines) + "\n"


def workforceprobe_manifest_text(receipts, **kw):
    req = workforceprobe_compile(receipts, **kw)
    st = req["stats"]
    lines = ["workforceprobe manifest: %d receipts, %d verified"
             % (st["receipts"], st["verified"]),
             "sha256: %s" % req["sha256"]]
    for r in req["receipts"]:
        lines.append("receipt %s %s %s %s" % (
            r["tool"], r["version"], r["licence"], r["verification"]))
    return "\n".join(lines) + "\n"


def workforceprobe_svg_text(receipts, **kw):
    req = workforceprobe_compile(receipts, **kw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" '
           'height="260">',
           '<rect width="900" height="260" fill="#181820"/>']
    for i, r in enumerate(req["receipts"]):
        colour = "#35a58c" if r["verification"] in \
            WORKFORCEPROBE_VERIFIED else "#e9c46a"
        out.append('<rect x="30" y="%d" width="%d" height="18" '
                   'fill="%s"/>' % (30 + i * 28,
                                    min(600, 40 + (r["points"] or 0)),
                                    colour))
        out.append('<text x="640" y="%d" fill="#f0f0f5" '
                   'font-size="12">%s %s</text>'
                   % (44 + i * 28, r["tool"], r["verification"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def workforceprobe_png_bytes(receipts, **kw):
    import io as _io
    from PIL import Image, ImageDraw
    req = workforceprobe_compile(receipts, **kw)
    img = Image.new("RGB", (900, 320), (24, 24, 32))
    d = ImageDraw.Draw(img)
    d.text((30, 16), "workforceprobe: %d receipts, %d verified"
           % (req["stats"]["receipts"], req["stats"]["verified"]),
           fill=(240, 240, 245))
    for i, r in enumerate(req["receipts"][:8]):
        d.rectangle([30, 50 + i * 28,
                     30 + min(560, 40 + (r["points"] or 0)),
                     66 + i * 28],
                    fill=(53, 165, 140) if r["verification"] in
                    WORKFORCEPROBE_VERIFIED else (233, 196, 106))
        d.text((610, 52 + i * 28), "%s %s" % (r["tool"],
                                              r["verification"]),
               fill=(200, 210, 230))
    d.text((30, 290), "sha %s" % req["sha256"][:16],
           fill=(180, 240, 200))
    buf = _io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _kwargs(d):
    return {"totals": d.get("totals"), "probes": d.get("probes")}


def _raw(d):
    findings = []
    add = _adder(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("workforceprobe-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    if str(d.get("licence") or "").strip().lower() != "contract-only":
        add("workforceprobe-licence", "error",
            "licence %r is not contract-only (external hosts "
            "outside, no code or third-party files copied)"
            % (d.get("licence"),), "declare contract-only")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = workforceprobe_compile(d.get("receipts"), **_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("workforceprobe-invalid-input", "error", str(exc),
            "declare receipts the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"receipts": st["receipts"], "verified": st["verified"],
                 "batches": st["batches"],
                 "points_total": st["points_total"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["bad_receipts"] or st["duplicate_tools"],
             "workforceprobe-receipts",
             "bad receipt %s or duplicate tool %s"
             % (st["bad_receipts"], st["duplicate_tools"]),
             "catalogued tool, known verification, version+licence",
             "declared"),
            (st["fallback_claims"], "workforceprobe-fallback",
             "verified claim is not native or uses fallback: %s"
             % (st["fallback_claims"],),
             "native execution only; fallback is not verification",
             "native"),
            (st["unregistered_probes"], "workforceprobe-probe-route",
             "verified receipt without fixed registered probe: %s"
             % (st["unregistered_probes"],),
             "fixed-probe route, registered_probe true", "native"),
            (st["unmeasured"] or st["bad_hashes"],
             "workforceprobe-unmeasured",
             "unmeasured %s or bad sha256 %s"
             % (st["unmeasured"], st["bad_hashes"]),
             "points>0, artifact, size>=64, 64-hex hashes",
             "measured"),
            (st["no_scope"] or st["copyleft_embedded"],
             "workforceprobe-scope",
             "missing limited scope %s or copyleft embedded %s"
             % (st["no_scope"], st["copyleft_embedded"]),
             "declare limited scope; copyleft contract-only",
             "scope"),
            (st["dishonest_states"], "workforceprobe-honesty",
             "non-verified state without reason: %s"
             % (st["dishonest_states"],),
             "give the reason; never count it verified", "honesty"),
            (st["bad_totals"], "workforceprobe-totals",
             "coverage accounting does not sum or undercounts "
             "verified receipts", "catalog = verified + "
             "unqualified + research_only", "totals"),
            (st["probe_mismatches"], "workforceprobe-probe-mismatch",
             "probe differs: %s" % (st["probe_mismatches"],),
             "fix receipts or probe", "totals"),
            (st["verified"] == 0, "workforceprobe-none-verified",
             "no verified receipt in the bundle",
             "include at least one verified probe", "honesty"),
        ]
        for hit, code, msg, fix, stage in checks:
            if hit:
                add(code, "error", msg, fix, stage)
        if complete:
            if rendered != proof:
                add("workforceprobe-rendered-mismatch", "error",
                    "rendered compile differs from "
                    "workforceprobe_compile output",
                    "ship workforceprobe_compile(...) verbatim",
                    "totals")
            else:
                verified = True
    status = d.get("status", "completed") if isinstance(d, dict) \
        else "completed"
    if status not in WORKFORCEPROBE_STATUSES:
        add("workforceprobe-status-unknown", "error",
            "unknown status %r" % (status,), "completed or failed")
    elif status == "failed":
        add("workforceprobe-output-failed", "error",
            "workforceprobe marked failed", "recompile; do not ship")
    return findings, complete, verified, facts


def _evaluate(d):
    return _gate_evaluate(
        _raw,
        lambda raw, acc: _gate_apply_accepted(
            "workforceprobe", raw, acc, errors_first=True), d)


def _normalise(d):
    return _gate_normalise(d, "workforceprobe",
                           ("board", "licence", "receipts"), _kwargs)


def workforceprobe_plan(d):
    """بوابة workforceprobe على حزمة {board, licence,
    receipts, totals?, probes?, rendered?, status?,
    accepted?}."""
    return _gate_plan("workforceprobe", _normalise, _evaluate, d)


def workforceprobe_check(plan):
    return _gate_check("workforceprobe", "a", _evaluate,
                       workforceprobe_coverage, plan)


def workforceprobe_report(plan):
    return _gate_report(workforceprobe_check, workforceprobe_text, plan)


workforceprobe_text = _gate_text_fn(
    "workforceprobe", workforceprobe_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def workforceprobe_coverage():
    """ضمانات workforceprobe الست؛ المضيفون الخارجيون
    (CindyJS/DXOpal/Pencil/NodeBox/PhysX/libfive)
    يبقون خارجًا ولا يُدّعى تشغيلهم هنا."""
    return _gate_coverage(
        WORKFORCEPROBE_GUARANTEES,
        [(g[0], "covered", g[1]) for g in WORKFORCEPROBE_GUARANTEES])


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("workforceprobe needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("receipts") is None:
            raise ValueError("workforceprobe needs rendered or receipts")
        bundle["rendered"] = workforceprobe_compile(
            bundle["receipts"], **_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = workforceprobe_report(workforceprobe_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {CAPABILITY: (
    "بوابة عقد إيصالات مجسّات القوى العاملة dec8/dec09/dec11: "
    "CindyScript وDXOpal وPencil Code وPyxel وNodeBox وPhysX "
    "وlibfive بتنفيذ أصلي ومجسّ ثابت مسجّل بلا بديل وبصمات "
    "محرك وهندسة وأثر ونطاق محدود وحساب تغطية فهرس وحالات "
    "صدق بسبب معلن قبل الشحن (workforceprobe workforce probe "
    "receipt native fixed-probe no fallback CindyScript DXOpal "
    "Pencil Code NodeBox PhysX libfive coverage accounting)",
    "board{name}, licence, receipts, totals?, probes?, "
    "rendered? | receipts, accepted?")}
