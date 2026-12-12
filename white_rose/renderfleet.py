"""بوابة عمال التصيير الموزعين (render.fleet).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
سطح ``kosif-render-lab`` (kosif199022-jpg/
kosif-render-lab @ 1e0b9d9a؛ أدلة الخريطة
scripts/render.py وسير عمل GitHub، والباقي
المعلن: «العمال الموزعون»). لا كود منسوخ ولا
رخصة معلنة فالعقد contract-only، ولا يُشغَّل
عامل ولا سير عمل خارجي هنا: شرائح إطارات تبلط
القطعة، وعمال بسعة ونبضة قلب وحدّ عمر، وإسناد
كل شريحة لعامل حيّ واحد ضمن سعته، وإيجارات
بمهلة، وميزانية إعادة محاولة، وبصمة إتمام لكل
شريحة منتهية، ومجسّات {frame, expect_shard,
expect_worker}. اقتراح إسناد متوازن حتمي
بالسعة متاح محليًا.

الفرق عن القدرات القريبة (بحث white_rose: لا
fleet ولا heartbeat ولا distributed):
``render.job_retry`` إعادة محاولة خطوات متتابعة
في عملية واحدة، و``render.frame_shards`` تقسيم
إطارات، وshard_join ضمّ MP4 محلية بلا إعادة
ترميز؛ لا شيء قبلها حكم على إسناد الشرائح
لعمال أحياء بسعات وإيجارات ونبضات.

- :func:`renderfleet_compile` تجميع العقد.
- :func:`renderfleet_assign` إسناد متوازن مقترح.
- :func:`renderfleet_at` شريحة/عامل عند إطار.
- تصدير JSON/CSV وSVG وبيان.
- البوابة ``renderfleet_plan/check/report/text/
  coverage`` بسبع ضمانات.
"""

import hashlib
import json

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

CAPABILITY = "render.fleet"
RENDERFLEET_GUARANTEES = (
    ("declared", "board, contract-only licence, "
     "total frames and retry budget declared"),
    ("shards", "frame shards tile [0,total) "
     "without gaps or overlaps"),
    ("workers", "workers declare capacity and a "
     "heartbeat age within its limit (alive)"),
    ("assignment", "every shard assigned to one "
     "known alive worker within capacity; load "
     "imbalance measured"),
    ("leases", "leases bind known shard/worker, "
     "not expired, attempts within retry budget"),
    ("completion", "completed shards carry a hash; "
     "completion share measured"),
    ("totals", "probes {frame,expect_shard,"
     "expect_worker} verify, state hashed, "
     "exports deterministic"),
)
RENDERFLEET_STATUSES = ("completed", "failed")
RENDERFLEET_MAX_ITEMS = 65536


def _num(value, what):
    if isinstance(value, bool) or not isinstance(
            value, (int, float)):
        raise ValueError(
            "renderfleet %s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError(
            "renderfleet %s must be finite" % what)
    return out


def _rows(value, what):
    if value is None:
        return []
    if not isinstance(value, list) or len(
            value) > RENDERFLEET_MAX_ITEMS:
        raise ValueError(
            "renderfleet %s bounded list" % what)
    return value


def renderfleet_assign(shards, workers):
    """إسناد حتمي: أكبر شريحة أولًا لأقل عامل
    حملًا نسبةً لسعته. يرجع {shard_id: worker_id}."""
    loads = {str(w["id"]): 0.0 for w in workers}
    caps = {str(w["id"]): max(float(w["capacity"]), 1)
            for w in workers}
    if not loads:
        raise ValueError("renderfleet no workers")
    out = {}
    for s in sorted(shards, key=lambda r: (
            -(r["end"] - r["start"]), str(r["id"]))):
        wid = min(sorted(loads),
                  key=lambda w: loads[w] / caps[w])
        out[str(s["id"])] = wid
        loads[wid] += s["end"] - s["start"]
    return out


def _state(req, frame):
    hit = None
    for s in req["shards"]:
        if s["start"] <= frame < s["end"]:
            hit = s
            break
    state = {"frame": frame,
             "shard": hit["id"] if hit else None,
             "worker": req["assignments"].get(
                 hit["id"]) if hit else None}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def renderfleet_compile(total_frames, shards,
                        workers=None, assignments=None,
                        leases=None, completed=None,
                        retry_budget=3, probes=None):
    total = _num(total_frames, "total_frames")
    retry_budget = _num(retry_budget, "retry_budget")
    shard_rows, bad_shards, dup = [], [], []
    seen = set()
    for row in _rows(shards, "shards"):
        if not isinstance(row, dict):
            raise ValueError("renderfleet shard dict")
        sid = str(row.get("id") or "")
        start = _num(row.get("start"), "shard start")
        end = _num(row.get("end"), "shard end")
        if sid in seen:
            dup.append(sid)
        seen.add(sid)
        if not sid or end <= start or start < 0 \
                or end > total:
            bad_shards.append(sid or "?")
        shard_rows.append({"id": sid, "start": start,
                           "end": end})
    shard_rows.sort(key=lambda r: (r["start"], r["id"]))
    tiling, cursor = [], 0.0
    for r in shard_rows:
        if r["start"] != cursor:
            tiling.append(r["id"])
        cursor = max(cursor, r["end"])
    if shard_rows and cursor != total:
        tiling.append("end")
    worker_rows, bad_workers, dead = [], [], []
    for row in _rows(workers, "workers"):
        if not isinstance(row, dict):
            raise ValueError("renderfleet worker dict")
        wid = str(row.get("id") or "")
        cap = _num(row.get("capacity"), "capacity")
        age = _num(row.get("heartbeat_age_s"),
                   "heartbeat_age_s")
        limit = _num(row.get("heartbeat_limit_s"),
                     "heartbeat_limit_s")
        if not wid or cap < 1 or age < 0 or limit <= 0:
            bad_workers.append(wid or "?")
        if age > limit:
            dead.append(wid or "?")
        worker_rows.append({
            "id": wid, "capacity": cap,
            "heartbeat_age_s": age,
            "heartbeat_limit_s": limit})
    worker_ids = {w["id"] for w in worker_rows}
    assign = {}
    if isinstance(assignments, dict):
        assign = {str(k): str(v)
                  for k, v in assignments.items()}
    elif assignments is not None:
        raise ValueError(
            "renderfleet assignments must be a dict")
    shard_ids = {s["id"] for s in shard_rows}
    unassigned = sorted(shard_ids - set(assign))
    bad_assign = sorted(
        k for k, v in assign.items()
        if k not in shard_ids or v not in worker_ids
        or v in dead)
    load = {w["id"]: 0.0 for w in worker_rows}
    for s in shard_rows:
        if assign.get(s["id"]) in load:
            load[assign[s["id"]]] += s["end"] - s["start"]
    over_capacity = sorted(
        w["id"] for w in worker_rows
        if load[w["id"]] > w["capacity"])
    imbalance = round(
        (max(load.values()) - min(load.values()))
        / total, 6) if load and total > 0 else 0.0
    lease_rows, bad_leases = [], []
    for row in _rows(leases, "leases"):
        if not isinstance(row, dict):
            raise ValueError("renderfleet lease dict")
        lid = str(row.get("id") or "")
        sid = str(row.get("shard_id") or "")
        wid = str(row.get("worker_id") or "")
        expires = _num(row.get("expires_in_s"),
                       "expires_in_s")
        attempts = _num(row.get("attempts", 1),
                        "attempts")
        if (not lid or sid not in shard_ids
                or wid not in worker_ids
                or assign.get(sid) != wid
                or expires <= 0 or attempts < 1
                or attempts > retry_budget):
            bad_leases.append(lid or "?")
        lease_rows.append({
            "id": lid, "shard_id": sid,
            "worker_id": wid,
            "expires_in_s": expires,
            "attempts": attempts})
    done_rows, bad_done = [], []
    for row in _rows(completed, "completed"):
        if not isinstance(row, dict):
            raise ValueError(
                "renderfleet completed dict")
        sid = str(row.get("shard_id") or "")
        chash = str(row.get("hash") or "")
        if sid not in shard_ids or not chash:
            bad_done.append(sid or "?")
        done_rows.append({"shard_id": sid,
                          "hash": chash})
    probe_rows, probe_bad, probe_mismatch = [], [], []
    for row in _rows(probes, "probes"):
        if not isinstance(row, dict):
            raise ValueError("renderfleet probe dict")
        frame = _num(row.get("frame"), "probe frame")
        if not 0 <= frame < total:
            probe_bad.append(frame)
            probe_rows.append({
                "frame": frame, "shard": None,
                "worker": None, "passed": False,
                "expect_shard":
                    row.get("expect_shard"),
                "expect_worker":
                    row.get("expect_worker")})
            continue
        st = _state({"shards": shard_rows,
                     "assignments": assign}, frame)
        passed = True
        if row.get("expect_shard") is not None:
            passed = passed and \
                row["expect_shard"] == st["shard"]
        if row.get("expect_worker") is not None:
            passed = passed and \
                row["expect_worker"] == st["worker"]
        if not passed:
            probe_mismatch.append(
                [frame, row.get("expect_shard"),
                 st["shard"],
                 row.get("expect_worker"),
                 st["worker"]])
        probe_rows.append({
            "frame": frame, "shard": st["shard"],
            "worker": st["worker"], "passed": passed,
            "expect_shard": row.get("expect_shard"),
            "expect_worker": row.get("expect_worker")})
    stats = {
        "shards": len(shard_rows),
        "workers": len(worker_rows),
        "leases": len(lease_rows),
        "completed": len(done_rows),
        "completion_share": round(
            len({r["shard_id"] for r in done_rows}
                & shard_ids) / len(shard_rows), 6)
        if shard_rows else 0.0,
        "imbalance": imbalance,
        "load": {k: load[k] for k in sorted(load)},
        "no_shards": not shard_rows,
        "no_workers": not worker_rows,
        "bad_format": (["total"] if total <= 0
                       else [])
        + (["retry"] if retry_budget < 1 else []),
        "bad_shards": bad_shards,
        "duplicate_shards": dup,
        "tiling": tiling,
        "bad_workers": bad_workers,
        "dead_workers": dead,
        "unassigned": unassigned,
        "bad_assignments": bad_assign,
        "over_capacity": over_capacity,
        "bad_leases": bad_leases,
        "bad_completed": bad_done,
        "probe_unknown": probe_bad,
        "probe_mismatches": probe_mismatch,
    }
    stats["ship_ready"] = not any((
        stats["no_shards"], stats["no_workers"],
        stats["bad_format"], bad_shards, dup, tiling,
        bad_workers, dead, unassigned, bad_assign,
        over_capacity, bad_leases, bad_done,
        probe_bad, probe_mismatch))
    req = {"total_frames": total,
           "retry_budget": retry_budget,
           "shards": shard_rows,
           "workers": worker_rows,
           "assignments": {k: assign[k]
                           for k in sorted(assign)},
           "leases": lease_rows,
           "completed": done_rows,
           "probes": probe_rows, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def renderfleet_at(total_frames, shards, frame, **kw):
    req = renderfleet_compile(total_frames, shards, **kw)
    frame = _num(frame, "frame")
    if not 0 <= frame < req["total_frames"]:
        raise ValueError(
            "renderfleet frame outside piece")
    return _state(req, frame)


def renderfleet_svg_text(total_frames, shards, **kw):
    req = renderfleet_compile(total_frames, shards, **kw)
    total = max(req["total_frames"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="900" height="160">',
           '<rect width="900" height="160" '
           'fill="#181820"/>']
    for s in req["shards"]:
        x = 20 + 860 * s["start"] / total
        w = max(860 * (s["end"] - s["start"])
                / total, 2)
        out.append(
            '<rect x="%.1f" y="40" width="%.1f" '
            'height="34" fill="#35a58c"/>' % (x, w))
        out.append(
            '<text x="%.1f" y="62" fill="#f0f0f5" '
            'font-size="11">%s:%s</text>'
            % (x + 3, s["id"],
               req["assignments"].get(s["id"], "?")))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def renderfleet_manifest_text(total_frames, shards,
                              **kw):
    req = renderfleet_compile(total_frames, shards, **kw)
    st = req["stats"]
    lines = ["renderfleet manifest: %d frames"
             % req["total_frames"],
             "shards: %d workers: %d completed: %.0f%% "
             "imbalance: %.3f"
             % (st["shards"], st["workers"],
                100 * st["completion_share"],
                st["imbalance"]),
             "sha256: %s" % req["sha256"]]
    for s in req["shards"]:
        lines.append("shard %s %d-%d worker %s"
                     % (s["id"], s["start"], s["end"],
                        req["assignments"].get(
                            s["id"], "?")))
    return "\n".join(lines) + "\n"


def renderfleet_export_json_text(total_frames, shards,
                                 **kw):
    return json.dumps(renderfleet_compile(
        total_frames, shards, **kw),
        indent=2, sort_keys=True) + "\n"


def renderfleet_export_csv_text(total_frames, shards,
                                **kw):
    req = renderfleet_compile(total_frames, shards, **kw)
    lines = ["shard,start,end,worker"]
    for s in req["shards"]:
        lines.append("%s,%d,%d,%s"
                     % (s["id"], s["start"], s["end"],
                        req["assignments"].get(
                            s["id"], "")))
    return "\n".join(lines) + "\n"


def _kwargs(d):
    return {"workers": d.get("workers"),
            "assignments": d.get("assignments"),
            "leases": d.get("leases"),
            "completed": d.get("completed"),
            "retry_budget": d.get("retry_budget", 3),
            "probes": d.get("probes")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) or not str(
            board.get("name") or "").strip():
        add("renderfleet-board-undeclared", "error",
            "board name not declared",
            "declare board {name}", "declared")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("renderfleet-licence", "error",
            "licence %r is not contract-only "
            "(kosif-render-lab, no licence declared; "
            "no worker/workflow executed here)"
            % (d.get("licence"),),
            "declare contract-only", "declared")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified, facts = False, {}
    try:
        proof = renderfleet_compile(
            d.get("total_frames"), d.get("shards"),
            **_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("renderfleet-invalid-input", "error",
            str(exc), "declare a compilable contract",
            "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"shards": st["shards"],
                 "workers": st["workers"],
                 "completion_share":
                     st["completion_share"],
                 "imbalance": st["imbalance"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_shards"] or st["no_workers"]
             or st["bad_format"],
             "renderfleet-empty",
             "shards/workers/format missing %s"
             % st["bad_format"],
             "declare shards and workers", "declared"),
            (st["bad_shards"]
             or st["duplicate_shards"]
             or st["tiling"], "renderfleet-shards",
             "bad %s duplicate %s tiling %s"
             % (st["bad_shards"],
                st["duplicate_shards"], st["tiling"]),
             "tile [0,total) exactly", "shards"),
            (st["bad_workers"] or st["dead_workers"],
             "renderfleet-workers",
             "bad %s dead(heartbeat) %s"
             % (st["bad_workers"],
                st["dead_workers"]),
             "alive workers with capacity", "workers"),
            (st["unassigned"]
             or st["bad_assignments"]
             or st["over_capacity"],
             "renderfleet-assignment",
             "unassigned %s bad %s over capacity %s"
             % (st["unassigned"],
                st["bad_assignments"],
                st["over_capacity"]),
             "assign every shard within capacity",
             "assignment"),
            (st["bad_leases"], "renderfleet-leases",
             "expired/mismatched/over-retry leases %s"
             % st["bad_leases"],
             "live leases within retry budget",
             "leases"),
            (st["bad_completed"],
             "renderfleet-completion",
             "completed without hash/unknown %s"
             % st["bad_completed"],
             "hash every completed shard",
             "completion"),
            (st["probe_unknown"],
             "renderfleet-unknown-probe",
             "probe frame outside %s"
             % st["probe_unknown"],
             "probe inside piece", "totals"),
            (st["probe_mismatches"],
             "renderfleet-probe-mismatch",
             "probe shard/worker differs %s"
             % st["probe_mismatches"],
             "fix assignment or probe", "totals"),
        ]
        for hit, code, msg, fix, stage in checks:
            if hit:
                add(code, "error", msg, fix, stage)
        if st["imbalance"] > 0.5:
            add("renderfleet-imbalance", "warning",
                "load imbalance %.0f%% of piece"
                % (100 * st["imbalance"]),
                "rebalance with renderfleet_assign",
                "assignment")
        if complete:
            if rendered != proof:
                add("renderfleet-rendered-mismatch",
                    "error", "rendered differs",
                    "ship compile output verbatim",
                    "totals")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in RENDERFLEET_STATUSES:
        add("renderfleet-status-unknown", "error",
            "unknown status %r" % (status,),
            "completed or failed", "declared")
    elif status == "failed":
        add("renderfleet-output-failed", "error",
            "marked failed", "recompile; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply(raw, accepted):
    return _gate_apply_accepted(
        "renderfleet", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings, _apply, d)


def _normalise(d):
    return _gate_normalise(
        d, "renderfleet",
        ("board", "licence", "total_frames", "shards"),
        _kwargs)


def renderfleet_plan(d):
    return _gate_plan("renderfleet", _normalise,
                      _evaluate, d)


def renderfleet_check(plan):
    return _gate_check("renderfleet", "a", _evaluate,
                       renderfleet_coverage, plan)


def renderfleet_report(plan):
    return _gate_report(renderfleet_check,
                        renderfleet_text, plan)


renderfleet_text = _gate_text_fn(
    "renderfleet", renderfleet_check)


def renderfleet_coverage():
    return _gate_coverage(
        RENDERFLEET_GUARANTEES,
        [(g[0], "covered", g[1][:48])
         for g in RENDERFLEET_GUARANTEES])


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("renderfleet needs dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("total_frames") is None \
                or bundle.get("shards") is None:
            raise ValueError(
                "renderfleet needs rendered, or "
                "total_frames+shards")
        bundle["rendered"] = renderfleet_compile(
            bundle["total_frames"], bundle["shards"],
            **_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = renderfleet_report(renderfleet_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {CAPABILITY: (
    "بوابة عمال التصيير الموزعين: شرائح إطارات تبلط "
    "القطعة، عمال بسعة ونبضة قلب حية، إسناد كل "
    "شريحة لعامل ضمن سعته مع قياس عدم التوازن، "
    "إيجارات بمهلة وميزانية إعادة محاولة، بصمة "
    "إتمام لكل شريحة، ومجسات إطار وشريحة وعامل "
    "قبل الشحن (distributed render workers fleet "
    "shards heartbeat lease capacity assignment "
    "retry completion hash probes kosif-render-lab)",
    "board{name}, licence, total_frames, shards, "
    "workers?, assignments?, leases?, completed?, "
    "retry_budget?, probes?, rendered? | "
    "total_frames+shards, accepted?")}
