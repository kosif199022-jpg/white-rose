"""بوابة بصمة الوسائط وسلسلة المصدر (media.basma_stamp).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
سطح ``app`` (kosif199022-jpg/app @ 4fa8a7c2؛
دليل الخريطة basma_media.py — سطح فقط، لم يُقرأ
الملف في هذه الجولة بسبب حدّ GitHub 429، ولم
يُفتح أي ملف أسرار). لا كود ولا وسائط منسوخة
والعقد contract-only: أصل ببصمة، وسلسلة اشتقاق
أب→مشتق بلا دورات وكل حلقة مبصومة، وختم بصمة
(علامة/معرّف) في صندوق مُطبّع داخل منطقة آمنة
لا يغطي منطقة التعليقات، وبيانات وصفية (عنوان،
صاحب، لغة)، وتحقق أن بصمة الختم مشتقة حتميًا
من بصمة الأصل والمعرّف، ومجسّات {asset_id,
expect_depth}. لا يُختم بكسل ولا تُقرأ وسائط
هنا؛ العقد يحكم على الإعلان واتساقه.

الفرق عن القدرات القريبة (بحث white_rose: لا
basma، وwatermark مذكورة فقط كسلبية برومبت في
director): ``edit.media_manifest`` بيان وسائط
وبصمات ملفات، و``edit.reencode`` إعادة ترميز؛
لا شيء قبلها جمّع سلسلة اشتقاق وختمًا في منطقة
آمنة وبصمة ختم مشتقة وبيانات وصفية في بوابة.

- :func:`basmastamp_compile` تجميع العقد.
- :func:`basmastamp_stamp_hash` بصمة ختم مشتقة.
- :func:`basmastamp_at` عمق/سلسلة أصل.
- تصدير JSON/CSV وSVG وبيان.
- البوابة ``basmastamp_plan/check/report/text/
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

CAPABILITY = "media.basma_stamp"
BASMASTAMP_GUARANTEES = (
    ("declared", "board, contract-only licence, "
     "asset id/hash and stamp id declared"),
    ("chain", "derivation chain: known parents, "
     "no cycles, every link hashed, root present"),
    ("stamp", "stamp box normalized inside frame, "
     "inside safe margins, clear of caption zone"),
    ("metadata", "title, owner handle and language "
     "declared; language ar/en/other"),
    ("derivation", "stamp hash equals deterministic "
     "derivation from asset hash + stamp id"),
    ("probes", "probes {asset_id,expect_depth} "
     "verify against computed depth; hashed"),
    ("totals", "totals measured, exports "
     "JSON/CSV/SVG/manifest deterministic"),
)
BASMASTAMP_STATUSES = ("completed", "failed")
BASMASTAMP_MAX_ITEMS = 65536
BASMASTAMP_LANGUAGES = ("ar", "en", "other")
# caption zone: bottom band y in [0.78, 1.0]
CAPTION_ZONE_Y = 0.78
SAFE_MARGIN = 0.02


def _num(value, what):
    if isinstance(value, bool) or not isinstance(
            value, (int, float)):
        raise ValueError(
            "basmastamp %s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError(
            "basmastamp %s must be finite" % what)
    return out


def _rows(value, what):
    if value is None:
        return []
    if not isinstance(value, list) or len(
            value) > BASMASTAMP_MAX_ITEMS:
        raise ValueError(
            "basmastamp %s bounded list" % what)
    return value


def basmastamp_stamp_hash(asset_hash, stamp_id):
    """بصمة ختم حتمية من بصمة الأصل ومعرّف الختم."""
    return hashlib.sha256(
        ("basma:%s:%s" % (asset_hash, stamp_id))
        .encode()).hexdigest()


def _depths(chain):
    by_id = {r["id"]: r for r in chain}
    depths, cycles = {}, []

    def walk(aid, trail):
        if aid in depths:
            return depths[aid]
        if aid in trail:
            cycles.append(aid)
            return -1
        parent = by_id[aid]["parent_id"]
        if not parent:
            depths[aid] = 0
        elif parent not in by_id:
            depths[aid] = -1
        else:
            up = walk(parent, trail + [aid])
            depths[aid] = up + 1 if up >= 0 else -1
        return depths[aid]

    for r in chain:
        walk(r["id"], [])
    return depths, cycles


def _state(req, asset_id):
    state = {"asset_id": asset_id,
             "depth": req["depths"].get(asset_id),
             "known": asset_id in req["depths"]}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def basmastamp_compile(asset, chain=None, stamp=None,
                       metadata=None, probes=None):
    if not isinstance(asset, dict):
        raise ValueError("basmastamp asset dict")
    asset_out = {"id": str(asset.get("id") or ""),
                 "hash": str(asset.get("hash") or "")}
    chain_rows, bad_chain, dup = [], [], []
    seen = set()
    for row in _rows(chain, "chain"):
        if not isinstance(row, dict):
            raise ValueError("basmastamp chain dict")
        aid = str(row.get("id") or "")
        parent = str(row.get("parent_id") or "")
        chash = str(row.get("hash") or "")
        if aid in seen:
            dup.append(aid)
        seen.add(aid)
        if not aid or not chash:
            bad_chain.append(aid or "?")
        chain_rows.append({"id": aid,
                           "parent_id": parent,
                           "hash": chash})
    ids = {r["id"] for r in chain_rows}
    unknown_parents = sorted(
        r["parent_id"] for r in chain_rows
        if r["parent_id"] and r["parent_id"] not in ids)
    roots = [r["id"] for r in chain_rows
             if not r["parent_id"]]
    depths, cycles = _depths(chain_rows)
    asset_in_chain = asset_out["id"] in ids
    stamp_out, bad_stamp = None, []
    if isinstance(stamp, dict):
        box = stamp.get("box") or []
        if not isinstance(box, list) or len(box) != 4:
            raise ValueError(
                "basmastamp stamp box [x,y,w,h]")
        box = [round(_num(v, "stamp box"), 6)
               for v in box]
        stamp_out = {
            "id": str(stamp.get("id") or ""),
            "box": box,
            "hash": str(stamp.get("hash") or "")}
        if (not stamp_out["id"]
                or box[0] < SAFE_MARGIN
                or box[1] < SAFE_MARGIN
                or box[2] <= 0 or box[3] <= 0
                or box[0] + box[2] > 1 - SAFE_MARGIN
                or box[1] + box[3] > CAPTION_ZONE_Y):
            bad_stamp.append(stamp_out["id"] or "?")
    else:
        bad_stamp.append("missing")
    expected_hash = basmastamp_stamp_hash(
        asset_out["hash"],
        stamp_out["id"] if stamp_out else "")
    hash_mismatch = bool(
        stamp_out and stamp_out["hash"]
        and stamp_out["hash"] != expected_hash)
    hash_missing = bool(
        stamp_out and not stamp_out["hash"])
    meta_out, bad_meta = None, []
    if isinstance(metadata, dict):
        meta_out = {
            "title": str(metadata.get("title") or ""),
            "owner": str(metadata.get("owner") or ""),
            "language": str(
                metadata.get("language") or "")}
        if (not meta_out["title"]
                or not meta_out["owner"]
                or meta_out["language"]
                not in BASMASTAMP_LANGUAGES):
            bad_meta.append("metadata")
    else:
        bad_meta.append("missing")
    probe_rows, probe_bad, probe_mismatch = [], [], []
    for row in _rows(probes, "probes"):
        if not isinstance(row, dict):
            raise ValueError("basmastamp probe dict")
        aid = str(row.get("asset_id") or "")
        expect = row.get("expect_depth")
        if aid not in ids:
            probe_bad.append(aid)
            probe_rows.append({
                "asset_id": aid, "depth": None,
                "expect_depth": expect,
                "passed": False})
            continue
        depth = depths.get(aid)
        passed = expect is None or expect == depth
        if not passed:
            probe_mismatch.append([aid, expect, depth])
        probe_rows.append({
            "asset_id": aid, "depth": depth,
            "expect_depth": expect, "passed": passed})
    bad_asset = ([] if asset_out["id"]
                 and asset_out["hash"] else ["asset"])
    stats = {
        "chain_links": len(chain_rows),
        "roots": len(roots),
        "max_depth": max(
            (d for d in depths.values() if d >= 0),
            default=0),
        "asset_in_chain": asset_in_chain,
        "bad_asset": bad_asset,
        "no_chain": not chain_rows,
        "bad_chain": bad_chain,
        "duplicate_links": dup,
        "unknown_parents": unknown_parents,
        "cycles": sorted(set(cycles)),
        "bad_stamp": bad_stamp,
        "stamp_hash_mismatch": hash_mismatch,
        "stamp_hash_missing": hash_missing,
        "bad_metadata": bad_meta,
        "probe_unknown": probe_bad,
        "probe_mismatches": probe_mismatch,
    }
    stats["ship_ready"] = not any((
        bad_asset, stats["no_chain"], bad_chain, dup,
        unknown_parents, stats["cycles"],
        not roots, not asset_in_chain, bad_stamp,
        hash_mismatch, hash_missing, bad_meta,
        probe_bad, probe_mismatch))
    req = {"asset": asset_out, "chain": chain_rows,
           "depths": {k: depths[k]
                      for k in sorted(depths)},
           "stamp": stamp_out,
           "expected_stamp_hash": expected_hash,
           "metadata": meta_out,
           "probes": probe_rows, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def basmastamp_at(asset, asset_id, **kw):
    req = basmastamp_compile(asset, **kw)
    if asset_id not in req["depths"]:
        raise ValueError(
            "basmastamp unknown asset %r" % asset_id)
    return _state(req, asset_id)


def basmastamp_svg_text(asset, **kw):
    req = basmastamp_compile(asset, **kw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="540" height="960">',
           '<rect width="540" height="960" '
           'fill="#181820"/>',
           '<rect x="0" y="749" width="540" '
           'height="211" fill="#343848"/>']
    if req["stamp"]:
        x, y, w, h = req["stamp"]["box"]
        out.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="#e9c46a"/>'
            % (x * 540, y * 960, w * 540, h * 960))
        out.append(
            '<text x="%.1f" y="%.1f" fill="#181820" '
            'font-size="13">%s</text>'
            % (x * 540 + 4, y * 960 + 16,
               req["stamp"]["id"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def basmastamp_manifest_text(asset, **kw):
    req = basmastamp_compile(asset, **kw)
    st = req["stats"]
    lines = ["basmastamp manifest: %s"
             % req["asset"]["id"],
             "chain: %d roots: %d max_depth: %d"
             % (st["chain_links"], st["roots"],
                st["max_depth"]),
             "stamp_hash: %s"
             % req["expected_stamp_hash"],
             "sha256: %s" % req["sha256"]]
    for r in req["chain"]:
        lines.append("link %s parent %s %s depth %s"
                     % (r["id"], r["parent_id"] or "-",
                        r["hash"],
                        req["depths"].get(r["id"])))
    return "\n".join(lines) + "\n"


def basmastamp_export_json_text(asset, **kw):
    return json.dumps(basmastamp_compile(asset, **kw),
                      indent=2, sort_keys=True) + "\n"


def basmastamp_export_csv_text(asset, **kw):
    req = basmastamp_compile(asset, **kw)
    lines = ["id,parent_id,hash,depth"]
    for r in req["chain"]:
        lines.append("%s,%s,%s,%s"
                     % (r["id"], r["parent_id"],
                        r["hash"],
                        req["depths"].get(r["id"])))
    return "\n".join(lines) + "\n"


def _kwargs(d):
    return {"chain": d.get("chain"),
            "stamp": d.get("stamp"),
            "metadata": d.get("metadata"),
            "probes": d.get("probes")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) or not str(
            board.get("name") or "").strip():
        add("basmastamp-board-undeclared", "error",
            "board name not declared",
            "declare board {name}", "declared")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("basmastamp-licence", "error",
            "licence %r is not contract-only (app "
            "repo surface only; no code/media/secrets "
            "copied)" % (d.get("licence"),),
            "declare contract-only", "declared")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified, facts = False, {}
    try:
        proof = basmastamp_compile(
            d.get("asset"), **_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("basmastamp-invalid-input", "error",
            str(exc), "declare a compilable contract",
            "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"chain_links": st["chain_links"],
                 "max_depth": st["max_depth"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["bad_asset"] or st["no_chain"],
             "basmastamp-empty",
             "asset/chain missing",
             "declare hashed asset and chain",
             "declared"),
            (st["bad_chain"] or st["duplicate_links"]
             or st["unknown_parents"] or st["cycles"]
             or not st["roots"]
             or not st["asset_in_chain"],
             "basmastamp-chain",
             "bad %s dup %s unknown parents %s "
             "cycles %s roots %d asset_in_chain %s"
             % (st["bad_chain"],
                st["duplicate_links"],
                st["unknown_parents"], st["cycles"],
                st["roots"], st["asset_in_chain"]),
             "acyclic hashed chain containing asset",
             "chain"),
            (st["bad_stamp"], "basmastamp-stamp",
             "stamp missing/outside safe zone/"
             "over caption zone",
             "stamp inside margins, above captions",
             "stamp"),
            (st["bad_metadata"],
             "basmastamp-metadata",
             "title/owner/language missing or bad",
             "declare metadata", "metadata"),
            (st["stamp_hash_mismatch"]
             or st["stamp_hash_missing"],
             "basmastamp-derivation",
             "stamp hash missing or not derived "
             "from asset hash + stamp id",
             "use basmastamp_stamp_hash",
             "derivation"),
            (st["probe_unknown"],
             "basmastamp-unknown-probe",
             "probe asset unknown %s"
             % st["probe_unknown"],
             "probe known assets", "probes"),
            (st["probe_mismatches"],
             "basmastamp-probe-mismatch",
             "probe depth differs %s"
             % st["probe_mismatches"],
             "fix chain or probe", "probes"),
        ]
        for hit, code, msg, fix, stage in checks:
            if hit:
                add(code, "error", msg, fix, stage)
        if st["max_depth"] >= 5:
            add("basmastamp-deep-chain", "warning",
                "derivation depth %d" % st["max_depth"],
                "consider flattening provenance",
                "chain")
        if complete:
            if rendered != proof:
                add("basmastamp-rendered-mismatch",
                    "error", "rendered differs",
                    "ship compile output verbatim",
                    "totals")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in BASMASTAMP_STATUSES:
        add("basmastamp-status-unknown", "error",
            "unknown status %r" % (status,),
            "completed or failed", "declared")
    elif status == "failed":
        add("basmastamp-output-failed", "error",
            "marked failed", "recompile; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply(raw, accepted):
    return _gate_apply_accepted(
        "basmastamp", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings, _apply, d)


def _normalise(d):
    return _gate_normalise(
        d, "basmastamp",
        ("board", "licence", "asset"), _kwargs)


def basmastamp_plan(d):
    return _gate_plan("basmastamp", _normalise,
                      _evaluate, d)


def basmastamp_check(plan):
    return _gate_check("basmastamp", "a", _evaluate,
                       basmastamp_coverage, plan)


def basmastamp_report(plan):
    return _gate_report(basmastamp_check,
                        basmastamp_text, plan)


basmastamp_text = _gate_text_fn(
    "basmastamp", basmastamp_check)


def basmastamp_coverage():
    return _gate_coverage(
        BASMASTAMP_GUARANTEES,
        [(g[0], "covered", g[1][:48])
         for g in BASMASTAMP_GUARANTEES])


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("basmastamp needs dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("asset") is None:
            raise ValueError(
                "basmastamp needs rendered, or asset")
        bundle["rendered"] = basmastamp_compile(
            bundle["asset"], **_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = basmastamp_report(basmastamp_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {CAPABILITY: (
    "بوابة بصمة الوسائط وسلسلة المصدر: أصل مبصوم، "
    "سلسلة اشتقاق بلا دورات وكل حلقة مبصومة، ختم "
    "بصمة في منطقة آمنة لا يغطي التعليقات، بيانات "
    "وصفية عنوان وصاحب ولغة، بصمة ختم مشتقة حتميًا "
    "من بصمة الأصل، ومجسات عمق قبل الشحن "
    "(media fingerprint basma stamp provenance "
    "chain watermark safe zone caption zone "
    "metadata derived hash probes app)",
    "board{name}, licence, asset, chain?, stamp?, "
    "metadata?, probes?, rendered? | asset, "
    "accepted?")}
