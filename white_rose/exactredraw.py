"""بوابة إعادة الرسم طبق الأصل من مرجع (visual.exact_redraw).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
سطح ``kosif-studio`` (kosif199022-jpg/kosif-studio
@ c9fce48e؛ أدلة الخريطة edit_pack.py وjudge.py،
والباقي المعلن: «إعادة الرسم من الصور طبق الأصل
كاملًا»). لا كود ولا وسائط ولا صور منسوخة، ولا
رخصة معلنة في الخريطة فالعقد contract-only:
مرجع مُعلن ببصمة ومقاس، ومناطق مُطبّعة تغطي
الإطار بلا تداخل، ولكل منطقة لون هدف وخطأ لون
مقاس وحدّ تسامح، وضربات إعادة رسم نقاطها داخل
منطقتها، وحكم قاضٍ بدرجة وحدّ نجاح، ومجسّات
{x, y, expect_region} تُتحقق ضد المنطقة الحاوية.
لا تُفتح صورة ولا يُدّعى قياس بكسلات حقيقي؛
الأخطاء والدرجات قياسات مُعلنة يحكم العقد على
اتساقها وحدودها فقط.

الفرق عن القدرات القريبة (تحقّق بالبحث في
white_rose: لا exact_redraw ولا طبق الأصل):
``edit.scene_history`` تراجع/إعادة تعديلات،
و``visual.stroke_reveal`` كشف ضربات، وcosprite
إعادة رسم سبرايت أثناء التحرير؛ لا شيء قبلها
جمّع مناطق مرجع مبلطة وخطأ لون لكل منطقة
وضربات محصورة فيها وحكم قاضٍ ومجسات منطقة في
بوابة شحن واحدة.

- :func:`exactredraw_compile` تجميع العقد.
- :func:`exactredraw_at` منطقة عند نقطة مُطبّعة.
- تصدير JSON/CSV وSVG وبيان.
- البوابة ``exactredraw_plan/check/report/text/
  coverage`` بسبع ضمانات؛ الإعفاءات بكود دقيق
  + سبب.
"""

import hashlib
import json
import re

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

CAPABILITY = "visual.exact_redraw"
EXACTREDRAW_GUARANTEES = (
    ("declared", "board, contract-only licence, "
     "reference id/hash/size and judge threshold "
     "are declared"),
    ("regions", "normalized regions tile the frame "
     "without overlap or gaps beyond tolerance, "
     "each with a target colour"),
    ("colour", "every region colour error is at "
     "or under its tolerance; worst error measured"),
    ("strokes", "redraw strokes bind known regions "
     "and every point lies inside its region; "
     "every region has at least one stroke"),
    ("judge", "judge score meets the declared "
     "threshold and judge hash is present"),
    ("probes", "probes {x,y,expect_region} verify "
     "against the containing region; state hashed"),
    ("totals", "totals measured and exports "
     "JSON/CSV/SVG/manifest deterministic hashed"),
)
EXACTREDRAW_STATUSES = ("completed", "failed")
EXACTREDRAW_MAX_ITEMS = 65536
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _num(value, what):
    if isinstance(value, bool) or not isinstance(
            value, (int, float)):
        raise ValueError(
            "exactredraw %s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError(
            "exactredraw %s must be finite" % what)
    return out


def _rows(value, what):
    if value is None:
        return []
    if not isinstance(value, list) or len(
            value) > EXACTREDRAW_MAX_ITEMS:
        raise ValueError(
            "exactredraw %s must be a bounded list"
            % what)
    return value


def _state(req, x, y):
    hit = None
    for r in req["regions"]:
        bx, by, bw, bh = r["box"]
        if bx <= x < bx + bw and by <= y < by + bh:
            hit = r
            break
    state = {"x": round(x, 6), "y": round(y, 6),
             "region": hit["id"] if hit else None,
             "target": hit["target"] if hit else None}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def exactredraw_compile(reference, regions,
                        strokes=None, judge=None,
                        probes=None, tile_tol=0.02):
    """تجمّع عقد إعادة رسم طبق الأصل. الانتهاكات
    الدلالية تهبط في ``stats``؛ الأشكال المشوّهة
    ترفع ValueError."""
    if not isinstance(reference, dict):
        raise ValueError(
            "exactredraw reference must be a dict")
    ref = {"id": str(reference.get("id") or ""),
           "hash": str(reference.get("hash") or ""),
           "width": _num(reference.get("width"),
                         "reference width"),
           "height": _num(reference.get("height"),
                          "reference height")}
    tile_tol = _num(tile_tol, "tile_tol")
    region_rows, bad_regions, dup = [], [], []
    colour_over, seen = [], set()
    area = 0.0
    for row in _rows(regions, "regions"):
        if not isinstance(row, dict):
            raise ValueError(
                "exactredraw region must be a dict")
        box = row.get("box") or []
        if not isinstance(box, list) or len(box) != 4:
            raise ValueError(
                "exactredraw region box [x,y,w,h]")
        box = [round(_num(v, "region box"), 6)
               for v in box]
        rid = str(row.get("id") or "")
        target = str(row.get("target") or "")
        err = round(_num(row.get("colour_error"),
                         "colour_error"), 6)
        tol = round(_num(row.get("tolerance"),
                         "tolerance"), 6)
        if rid in seen:
            dup.append(rid)
        seen.add(rid)
        if (not rid or not _HEX.match(target)
                or box[0] < 0 or box[1] < 0
                or box[2] <= 0 or box[3] <= 0
                or box[0] + box[2] > 1 + 1e-6
                or box[1] + box[3] > 1 + 1e-6
                or err < 0 or tol < 0):
            bad_regions.append(rid or "?")
        if err > tol:
            colour_over.append(rid or "?")
        area += box[2] * box[3]
        region_rows.append({
            "id": rid, "box": box, "target": target,
            "colour_error": err, "tolerance": tol})
    overlaps = []
    for i, a in enumerate(region_rows):
        for b in region_rows[i + 1:]:
            ox = min(a["box"][0] + a["box"][2],
                     b["box"][0] + b["box"][2]) \
                - max(a["box"][0], b["box"][0])
            oy = min(a["box"][1] + a["box"][3],
                     b["box"][1] + b["box"][3]) \
                - max(a["box"][1], b["box"][1])
            if ox > 1e-9 and oy > 1e-9:
                overlaps.append([a["id"], b["id"]])
    region_by_id = {r["id"]: r for r in region_rows}
    stroke_rows, bad_strokes, outside = [], [], []
    covered = set()
    for row in _rows(strokes, "strokes"):
        if not isinstance(row, dict):
            raise ValueError(
                "exactredraw stroke must be a dict")
        sid = str(row.get("id") or "")
        rid = str(row.get("region_id") or "")
        points = row.get("points") or []
        if not isinstance(points, list) or not points:
            raise ValueError(
                "exactredraw stroke points required")
        pts = []
        for p in points:
            if not isinstance(p, list) or len(p) != 2:
                raise ValueError(
                    "exactredraw point [x,y]")
            pts.append([round(_num(p[0], "point x"), 6),
                        round(_num(p[1], "point y"), 6)])
        if not sid or rid not in region_by_id:
            bad_strokes.append(sid or "?")
        else:
            covered.add(rid)
            bx, by, bw, bh = region_by_id[rid]["box"]
            if any(not (bx - 1e-9 <= x <= bx + bw + 1e-9
                        and by - 1e-9 <= y
                        <= by + bh + 1e-9)
                   for x, y in pts):
                outside.append(sid)
        stroke_rows.append({"id": sid,
                            "region_id": rid,
                            "points": pts})
    judge_out, bad_judge = None, []
    if isinstance(judge, dict):
        judge_out = {
            "score": round(_num(judge.get("score"),
                                "judge score"), 6),
            "threshold": round(_num(
                judge.get("threshold"),
                "judge threshold"), 6),
            "hash": str(judge.get("hash") or "")}
        if (not 0 <= judge_out["score"] <= 1
                or not 0 <= judge_out["threshold"] <= 1
                or judge_out["score"]
                < judge_out["threshold"]
                or not judge_out["hash"]):
            bad_judge.append("judge")
    else:
        bad_judge.append("missing")
    probe_rows, probe_bad, probe_mismatch = [], [], []
    for row in _rows(probes, "probes"):
        if not isinstance(row, dict):
            raise ValueError(
                "exactredraw probe must be a dict")
        x = round(_num(row.get("x"), "probe x"), 6)
        y = round(_num(row.get("y"), "probe y"), 6)
        expect = row.get("expect_region")
        if not (0 <= x < 1 and 0 <= y < 1):
            probe_bad.append([x, y])
            probe_rows.append({"x": x, "y": y,
                               "expect_region": expect,
                               "region": None,
                               "passed": False})
            continue
        st = _state({"regions": region_rows}, x, y)
        passed = expect is None or expect == st["region"]
        if not passed:
            probe_mismatch.append(
                [x, y, expect, st["region"]])
        probe_rows.append({"x": x, "y": y,
                           "expect_region": expect,
                           "region": st["region"],
                           "passed": passed})
    uncovered = sorted(set(region_by_id) - covered)
    bad_ref = ([] if ref["id"] and ref["hash"]
               and ref["width"] > 0
               and ref["height"] > 0 else ["reference"])
    stats = {
        "regions": len(region_rows),
        "strokes": len(stroke_rows),
        "area": round(area, 6),
        "worst_colour_error": max(
            (r["colour_error"] for r in region_rows),
            default=0.0),
        "no_regions": not region_rows,
        "bad_reference": bad_ref,
        "bad_regions": bad_regions,
        "duplicate_regions": dup,
        "overlaps": overlaps,
        "tiling_gap": round(abs(1.0 - area), 6),
        "colour_over": colour_over,
        "bad_strokes": bad_strokes,
        "strokes_outside": outside,
        "uncovered_regions": uncovered,
        "bad_judge": bad_judge,
        "probe_unknown": probe_bad,
        "probe_mismatches": probe_mismatch,
    }
    stats["ship_ready"] = not any((
        stats["no_regions"], bad_ref, bad_regions,
        dup, overlaps, stats["tiling_gap"] > tile_tol,
        colour_over, bad_strokes, outside, uncovered,
        bad_judge, probe_bad, probe_mismatch))
    req = {"reference": ref, "regions": region_rows,
           "strokes": stroke_rows, "judge": judge_out,
           "probes": probe_rows, "tile_tol": tile_tol,
           "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def exactredraw_at(reference, regions, x, y, **kw):
    req = exactredraw_compile(reference, regions, **kw)
    x, y = _num(x, "x"), _num(y, "y")
    if not (0 <= x < 1 and 0 <= y < 1):
        raise ValueError("exactredraw point outside frame")
    return _state(req, x, y)


def exactredraw_svg_text(reference, regions, **kw):
    req = exactredraw_compile(reference, regions, **kw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="640" height="640">',
           '<rect width="640" height="640" '
           'fill="#181820"/>']
    for r in req["regions"]:
        x, y, w, h = [v * 600 for v in r["box"]]
        out.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="%s"/>'
            % (20 + x, 20 + y, w, h, r["target"]))
        out.append(
            '<text x="%.1f" y="%.1f" fill="#f0f0f5" '
            'font-size="12">%s</text>'
            % (24 + x, 36 + y, r["id"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def exactredraw_manifest_text(reference, regions, **kw):
    req = exactredraw_compile(reference, regions, **kw)
    st = req["stats"]
    lines = ["exactredraw manifest: %s"
             % req["reference"]["id"],
             "regions: %d strokes: %d area: %.3f "
             "worst_colour_error: %.3f"
             % (st["regions"], st["strokes"],
                st["area"], st["worst_colour_error"]),
             "sha256: %s" % req["sha256"]]
    for r in req["regions"]:
        lines.append("region %s %s err %.3f tol %.3f"
                     % (r["id"], r["target"],
                        r["colour_error"],
                        r["tolerance"]))
    return "\n".join(lines) + "\n"


def exactredraw_export_json_text(reference, regions,
                                 **kw):
    return json.dumps(
        exactredraw_compile(reference, regions, **kw),
        indent=2, sort_keys=True) + "\n"


def exactredraw_export_csv_text(reference, regions,
                                **kw):
    req = exactredraw_compile(reference, regions, **kw)
    lines = ["id,target,colour_error,tolerance"]
    for r in req["regions"]:
        lines.append("%s,%s,%.6f,%.6f"
                     % (r["id"], r["target"],
                        r["colour_error"],
                        r["tolerance"]))
    return "\n".join(lines) + "\n"


def _kwargs(d):
    return {"strokes": d.get("strokes"),
            "judge": d.get("judge"),
            "probes": d.get("probes"),
            "tile_tol": d.get("tile_tol", 0.02)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) or not str(
            board.get("name") or "").strip():
        add("exactredraw-board-undeclared", "error",
            "board name not declared",
            "declare board {name}", "declared")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("exactredraw-licence", "error",
            "licence %r is not contract-only "
            "(kosif-studio, no licence declared; "
            "contract only, no code/media copied)"
            % (d.get("licence"),),
            "declare contract-only", "declared")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified, facts = False, {}
    try:
        proof = exactredraw_compile(
            d.get("reference"), d.get("regions"),
            **_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("exactredraw-invalid-input", "error",
            str(exc), "declare a compilable contract",
            "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"regions": st["regions"],
                 "strokes": st["strokes"],
                 "area": st["area"],
                 "worst_colour_error":
                     st["worst_colour_error"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_regions"] or st["bad_reference"],
             "exactredraw-empty",
             "reference/regions missing %s"
             % st["bad_reference"],
             "declare hashed reference and regions",
             "declared"),
            (st["bad_regions"]
             or st["duplicate_regions"]
             or st["overlaps"]
             or st["tiling_gap"] > proof["tile_tol"],
             "exactredraw-regions",
             "bad %s duplicate %s overlap %s "
             "tiling gap %.3f"
             % (st["bad_regions"],
                st["duplicate_regions"],
                st["overlaps"], st["tiling_gap"]),
             "tile frame, no overlap", "regions"),
            (st["colour_over"], "exactredraw-colour",
             "colour error over tolerance: %s"
             % st["colour_over"],
             "redraw or widen tolerance honestly",
             "colour"),
            (st["bad_strokes"]
             or st["strokes_outside"]
             or st["uncovered_regions"],
             "exactredraw-strokes",
             "bad %s outside %s uncovered %s"
             % (st["bad_strokes"],
                st["strokes_outside"],
                st["uncovered_regions"]),
             "one in-region stroke per region",
             "strokes"),
            (st["bad_judge"], "exactredraw-judge",
             "judge missing/failing/unhashed",
             "judge score >= threshold with hash",
             "judge"),
            (st["probe_unknown"],
             "exactredraw-unknown-probe",
             "probe outside frame %s"
             % st["probe_unknown"],
             "probe inside frame", "probes"),
            (st["probe_mismatches"],
             "exactredraw-probe-mismatch",
             "probe region differs %s"
             % st["probe_mismatches"],
             "fix regions or probe", "probes"),
        ]
        for hit, code, msg, fix, stage in checks:
            if hit:
                add(code, "error", msg, fix, stage)
        if st["worst_colour_error"] > 0 and all(
                r["colour_error"] > 0.8 * r["tolerance"]
                for r in proof["regions"]
                if r["tolerance"] > 0) \
                and proof["regions"]:
            add("exactredraw-colour-close", "warning",
                "all regions near colour tolerance",
                "consider another redraw pass",
                "colour")
        if complete:
            if rendered != proof:
                add("exactredraw-rendered-mismatch",
                    "error",
                    "rendered differs from compile",
                    "ship compile output verbatim",
                    "totals")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in EXACTREDRAW_STATUSES:
        add("exactredraw-status-unknown", "error",
            "unknown status %r" % (status,),
            "completed or failed", "declared")
    elif status == "failed":
        add("exactredraw-output-failed", "error",
            "marked failed", "recompile; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply(raw, accepted):
    return _gate_apply_accepted(
        "exactredraw", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings, _apply, d)


def _normalise(d):
    return _gate_normalise(
        d, "exactredraw",
        ("board", "licence", "reference", "regions"),
        _kwargs)


def exactredraw_plan(d):
    return _gate_plan("exactredraw", _normalise,
                      _evaluate, d)


def exactredraw_check(plan):
    return _gate_check("exactredraw", "an", _evaluate,
                       exactredraw_coverage, plan)


def exactredraw_report(plan):
    return _gate_report(exactredraw_check,
                        exactredraw_text, plan)


exactredraw_text = _gate_text_fn(
    "exactredraw", exactredraw_check)


def exactredraw_coverage():
    return _gate_coverage(
        EXACTREDRAW_GUARANTEES,
        [(g[0], "covered", g[1][:48])
         for g in EXACTREDRAW_GUARANTEES])


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("exactredraw needs dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("reference") is None \
                or bundle.get("regions") is None:
            raise ValueError(
                "exactredraw needs rendered, or "
                "reference+regions")
        bundle["rendered"] = exactredraw_compile(
            bundle["reference"], bundle["regions"],
            **_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = exactredraw_report(exactredraw_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {CAPABILITY: (
    "بوابة إعادة الرسم طبق الأصل من صورة مرجعية: "
    "مناطق مُطبّعة تبلط الإطار بلا تداخل، لون هدف "
    "وخطأ لون وتسامح لكل منطقة، ضربات محصورة في "
    "مناطقها، حكم قاضٍ بدرجة وحدّ نجاح وبصمة، "
    "ومجسات منطقة عند نقطة قبل الشحن "
    "(exact redraw reference image regions colour "
    "error tolerance strokes judge score probes "
    "kosif-studio)",
    "board{name}, licence, reference, regions, "
    "strokes?, judge?, probes?, tile_tol?, "
    "rendered? | reference+regions, accepted?")}
