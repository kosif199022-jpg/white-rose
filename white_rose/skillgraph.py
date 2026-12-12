"""بوابة رسم بطاقات المهارات واعتمادياتها (think.skillgraph).

مواصفة عامة مستنتجة من جرد 100-superskills و
kosif-atlas وkosif-atlas-private وkosif-omni:
بطاقات مهارات صريحة {id, name, tags, requires,
licence, source, mode} يختار منها بوسوم مطلوبة،
وإغلاق اعتماديات بترتيب طوبولوجي، وكشف دورات
ومتطلبات مفقودة، ورخص يسارية/طرف ثالث عقد فقط
(mode=contract-only) لا محتوى مضمّن. لا يُنسخ
محتوى أطلس ولا مهارات طرف ثالث؛ البطاقات مدخل
صريح من المالك/الوكيل، ومهاراته الخاصة يجوز
دمجها حرفيًا خارج هذه البوابة (وضع literal).

الفرق عن القريب: ``think.skill_mix`` يختار خلطة
حسب أدوار من بطاقات متاحة؛ لا شيء قبله حكم على
رسم اعتماديات كامل بدورات وترتيب طوبولوجي
وإغلاق اختيار ووضع رخصة لكل بطاقة.
"""

import hashlib
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text_fn as _gate_text_fn
from .gate_report import gate_apply_accepted as _gate_apply_accepted
from .gate_report import gate_evaluate as _gate_evaluate
from .gate_report import gate_coverage as _gate_coverage
from .gate_report import gate_finding_adder_declared as _adder
from .gate_report import gate_normalise as _gate_normalise

CAPABILITY = "think.skillgraph"
SKILLGRAPH_MODES = ("literal", "reimplemented", "contract-only")
SKILLGRAPH_COPYLEFT = ("GPL", "AGPL", "LGPL", "CC BY-NC", "CC-BY-NC")
SKILLGRAPH_STATUSES = ("completed", "failed")
SKILLGRAPH_GUARANTEES = (
    ("declared", "board and contract-only licence declared; "
     "cards carry id, name, tags, licence and source"),
    ("graph", "requires edges resolve to known cards; "
     "duplicates and missing requirements block"),
    ("acyclic", "dependency graph is acyclic with a "
     "deterministic topological order and depths"),
    ("licence", "copyleft or non-commercial cards are "
     "contract-only; literal mode needs an own source"),
    ("selection", "tag selection scores cards and closes "
     "over dependencies in topological order"),
    ("totals", "totals measured, probes verify closure "
     "membership/depth, exports hashed"),
)


def skillgraph_compile(cards, wanted_tags=None, selected=None,
                       probes=None):
    if not isinstance(cards, list) or not cards:
        raise ValueError("skillgraph cards must be a non-empty list")
    if len(cards) > 65536:
        raise ValueError("skillgraph cards too many")
    rows, bad, dup, seen = [], [], [], set()
    licence_bad, literal_bad = [], []
    for c in cards:
        if not isinstance(c, dict):
            raise ValueError("skillgraph card must be a dict")
        cid = str(c.get("id") or "")
        tags = c.get("tags") or []
        req = c.get("requires") or []
        if not isinstance(tags, list) or not isinstance(req, list):
            raise ValueError("skillgraph tags/requires must be lists")
        row = {"id": cid, "name": str(c.get("name") or ""),
               "tags": sorted({str(t) for t in tags}),
               "requires": sorted({str(r) for r in req}),
               "licence": str(c.get("licence") or ""),
               "source": str(c.get("source") or ""),
               "mode": str(c.get("mode") or "contract-only")}
        rows.append(row)
        if cid in seen:
            dup.append(cid)
        seen.add(cid)
        if not cid or not row["name"] or not row["tags"] \
                or not row["licence"] or not row["source"] \
                or row["mode"] not in SKILLGRAPH_MODES:
            bad.append(cid or "?")
        if any(x in row["licence"].upper()
               for x in SKILLGRAPH_COPYLEFT) \
                and row["mode"] != "contract-only":
            licence_bad.append(cid)
        if row["mode"] == "literal" and not row["source"].startswith(
                "kosif199022-jpg/"):
            literal_bad.append(cid)
    by_id = {r["id"]: r for r in rows}
    missing = sorted({r for row in rows for r in row["requires"]
                      if r not in by_id})
    # deterministic topo (Kahn, sorted ready set) + depths
    indeg = {r["id"]: 0 for r in rows}
    for row in rows:
        for r in row["requires"]:
            if r in indeg:
                indeg[row["id"]] += 1
    ready = sorted(i for i, d in indeg.items() if d == 0)
    order, depth = [], {i: 0 for i in indeg}
    while ready:
        node = ready.pop(0)
        order.append(node)
        for row in rows:
            if node in row["requires"]:
                depth[row["id"]] = max(depth[row["id"]],
                                       depth[node] + 1)
                indeg[row["id"]] -= 1
                if indeg[row["id"]] == 0:
                    ready.append(row["id"])
        ready.sort()
    cycle = sorted(set(by_id) - set(order))
    wanted = sorted({str(t) for t in wanted_tags or []})
    scores = {r["id"]: len(set(r["tags"]) & set(wanted))
              for r in rows}
    if selected is None:
        picked = sorted((i for i, s in scores.items() if s > 0),
                        key=lambda i: (-scores[i], i))
    else:
        if not isinstance(selected, list):
            raise ValueError("skillgraph selected must be a list")
        picked = [str(s) for s in selected]
    unknown_selected = [s for s in picked if s not in by_id]
    closure_set = set()
    stack = [s for s in picked if s in by_id]
    while stack:
        node = stack.pop()
        if node in closure_set:
            continue
        closure_set.add(node)
        stack.extend(r for r in by_id[node]["requires"]
                     if r in by_id)
    closure = [i for i in order if i in closure_set]
    probe_rows, probe_bad = [], []
    for p in probes or []:
        if not isinstance(p, dict):
            raise ValueError("skillgraph probe must be a dict")
        card = str(p.get("card") or "")
        expect_in = p.get("expect_in_closure")
        expect_depth = p.get("expect_depth")
        got_in = card in closure_set
        got_depth = depth.get(card)
        passed = card in by_id \
            and (expect_in is None or expect_in == got_in) \
            and (expect_depth is None or expect_depth == got_depth)
        if not passed:
            probe_bad.append([card, expect_in, got_in,
                              expect_depth, got_depth])
        probe_rows.append({"card": card,
                           "expect_in_closure": expect_in,
                           "in_closure": got_in,
                           "expect_depth": expect_depth,
                           "depth": got_depth, "passed": passed})
    stats = {"cards": len(rows), "edges": sum(
                 len(r["requires"]) for r in rows),
             "max_depth": max(depth.values(), default=0),
             "selected": picked, "closure": closure,
             "scores": scores, "bad_cards": bad,
             "duplicate_cards": dup, "missing_requires": missing,
             "cycle": cycle, "licence_bad": licence_bad,
             "literal_bad": literal_bad,
             "unknown_selected": unknown_selected,
             "empty_selection": not picked,
             "probe_mismatches": probe_bad}
    stats["ship_ready"] = not any(
        stats[k] for k in ("bad_cards", "duplicate_cards",
                           "missing_requires", "cycle",
                           "licence_bad", "literal_bad",
                           "unknown_selected", "empty_selection",
                           "probe_mismatches"))
    req = {"cards": rows, "wanted_tags": wanted,
           "topo_order": order, "depth": depth,
           "probes": probe_rows, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode()).hexdigest()
    return req


def skillgraph_export_json_text(cards, **kw):
    return json.dumps(skillgraph_compile(cards, **kw), indent=2,
                      sort_keys=True, ensure_ascii=False) + "\n"


def skillgraph_export_csv_text(cards, **kw):
    req = skillgraph_compile(cards, **kw)
    lines = ["id,name,licence,mode,depth,in_closure"]
    closure = set(req["stats"]["closure"])
    for r in req["cards"]:
        lines.append("%s,%s,%s,%s,%s,%s" % (
            r["id"], r["name"], r["licence"], r["mode"],
            req["depth"].get(r["id"]), r["id"] in closure))
    return "\n".join(lines) + "\n"


def skillgraph_manifest_text(cards, **kw):
    req = skillgraph_compile(cards, **kw)
    return ("skillgraph manifest: %d cards, closure %s\nsha256: %s\n"
            % (req["stats"]["cards"],
               ",".join(req["stats"]["closure"]), req["sha256"]))


def skillgraph_svg_text(cards, **kw):
    req = skillgraph_compile(cards, **kw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" '
           'height="240"><rect width="900" height="240" '
           'fill="#181820"/>']
    for i, cid in enumerate(req["topo_order"][:8]):
        out.append('<text x="30" y="%d" fill="#f0f0f5" '
                   'font-size="13">%s depth %d</text>'
                   % (40 + i * 24, cid, req["depth"][cid]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _kwargs(d):
    return {"wanted_tags": d.get("wanted_tags"),
            "selected": d.get("selected"), "probes": d.get("probes")}


def _raw(d):
    findings = []
    add = _adder(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("skillgraph-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    if str(d.get("licence") or "").strip().lower() != "contract-only":
        add("skillgraph-licence", "error",
            "licence %r is not contract-only (atlas/third-party "
            "content metadata only)" % (d.get("licence"),),
            "declare contract-only")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified, facts = False, {}
    try:
        proof = skillgraph_compile(d.get("cards"), **_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("skillgraph-invalid-input", "error", str(exc),
            "declare cards the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"cards": st["cards"], "edges": st["edges"],
                 "max_depth": st["max_depth"],
                 "closure": st["closure"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["bad_cards"] or st["duplicate_cards"],
             "skillgraph-cards",
             "bad card %s or duplicate %s"
             % (st["bad_cards"], st["duplicate_cards"]),
             "id/name/tags/licence/source/mode per card", "declared"),
            (st["missing_requires"] or st["unknown_selected"],
             "skillgraph-graph",
             "missing requires %s or unknown selected %s"
             % (st["missing_requires"], st["unknown_selected"]),
             "resolve every edge and selection", "graph"),
            (st["cycle"], "skillgraph-cycle",
             "dependency cycle: %s" % (st["cycle"],),
             "break the cycle", "acyclic"),
            (st["licence_bad"] or st["literal_bad"],
             "skillgraph-licence-mode",
             "copyleft/non-commercial not contract-only %s or "
             "literal from non-owner source %s"
             % (st["licence_bad"], st["literal_bad"]),
             "contract-only for third-party; literal own only",
             "licence"),
            (st["empty_selection"], "skillgraph-selection",
             "no card selected by wanted tags",
             "widen wanted_tags or select explicitly", "selection"),
            (st["probe_mismatches"], "skillgraph-probe-mismatch",
             "probe differs: %s" % (st["probe_mismatches"],),
             "fix cards or probe", "totals"),
        ]
        for hit, code, msg, fix, stage in checks:
            if hit:
                add(code, "error", msg, fix, stage)
        if complete:
            if rendered != proof:
                add("skillgraph-rendered-mismatch", "error",
                    "rendered compile differs from "
                    "skillgraph_compile output",
                    "ship skillgraph_compile(...) verbatim", "totals")
            else:
                verified = True
    status = d.get("status", "completed") if isinstance(d, dict) \
        else "completed"
    if status not in SKILLGRAPH_STATUSES:
        add("skillgraph-status-unknown", "error",
            "unknown status %r" % (status,), "completed or failed")
    elif status == "failed":
        add("skillgraph-output-failed", "error",
            "skillgraph marked failed", "recompile; do not ship")
    return findings, complete, verified, facts


def _evaluate(d):
    return _gate_evaluate(
        _raw, lambda raw, acc: _gate_apply_accepted(
            "skillgraph", raw, acc, errors_first=True), d)


def _normalise(d):
    return _gate_normalise(d, "skillgraph",
                           ("board", "licence", "cards"), _kwargs)


def skillgraph_plan(d):
    return _gate_plan("skillgraph", _normalise, _evaluate, d)


def skillgraph_check(plan):
    return _gate_check("skillgraph", "a", _evaluate,
                       skillgraph_coverage, plan)


def skillgraph_report(plan):
    return _gate_report(skillgraph_check, skillgraph_text, plan)


skillgraph_text = _gate_text_fn(
    "skillgraph", skillgraph_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def skillgraph_coverage():
    return _gate_coverage(
        SKILLGRAPH_GUARANTEES,
        [(g[0], "covered", g[1]) for g in SKILLGRAPH_GUARANTEES])


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("skillgraph needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("cards") is None:
            raise ValueError("skillgraph needs rendered or cards")
        bundle["rendered"] = skillgraph_compile(
            bundle["cards"], **_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = skillgraph_report(skillgraph_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {CAPABILITY: (
    "بوابة رسم بطاقات المهارات واعتمادياتها: بطاقات صريحة "
    "بوسوم ومتطلبات ورخصة ومصدر ووضع نقل، وترتيب "
    "طوبولوجي وكشف دورات ومتطلبات مفقودة واختيار بالوسوم "
    "وإغلاق اعتماديات، واليساري وغير التجاري عقد فقط "
    "والحرفي لمهارات المالك فقط قبل الشحن (skillgraph "
    "skill cards dependency graph topo cycle closure "
    "atlas superskills licence mode)",
    "board{name}, licence, cards, wanted_tags?, selected?, "
    "probes?, rendered? | cards, accepted?")}
