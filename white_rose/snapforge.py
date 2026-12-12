"""
بوابة التقاط العيّنات الخشنة إلى شبكة حقيقية
(film.snapforge).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``snapforge`` في القلم الحي (blob 1d1a8de4،
sha256 813f0e1a): أفكار سير عمل مدروسة 2026-12-13
من m4bwav/pixelwright (MIT كما دوّنها القلم من
قائمة الويب، 6 نجوم، عقد فقط؛ فن بكسل يُصنع
ويُحرَّك بالكود ويُثبت ببوابات: التقاط شبكة
حقيقية وقفل لوحة وتنظيف وبلاطات وحركة مقنّعة
وورقة واختيار بشري على صفحة نقر). لا كود ولا نص
ولا وصفة ولا عينة ولا رسم منسوخ عدا بيانات
الإثبات الاصطناعية نفسها التي هي العقد. البوابة
تلتقط فعلًا عيّنات مبعثرة بإحداثيات عشرية على
الشبكة المعلنة، وتقفل كل لون على أقرب لون في
اللوحة المقفلة، وتنظّف البكسلات المعزولة، وتثبت
أن الحركة تتغير داخل القناع فقط، وتصيّر الورقة،
وتبني صفحة الاختيار البشري. حقل رخصة الكود في
حزمة القلم (``licence`` قاموس) يُحمل هنا باسم
``snapforge_licence`` لأن ``licence`` في نمط
الوردة هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة
القلم يعيد التسمية ويجرّد حقول الوردة، ولا تتغير
أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.gridforge`` تكتشف خلية سبرايت مفرط العيّنة
وتلتقطها بالأغلبية أو المركز وتكمّم للوحة مقفلة؛
و``film.pixelfx`` مؤثر أصلي على شبكة ولوحة
مقفلة؛ و``film.pgrid`` فحص شبكة نص ضد لوحة
مقفلة؛ و``film.keeplist`` و``film.cosprite``
و``film.sprite_manifest`` دفاتر وسجلات سبرايت؛
و``film.snaplook`` نظرة قصّ من صورة. snapforge
تلتقط عيّنات خشنة عشرية الإحداثيات إلى شبكة
حقيقية معلنة مع قفل لوحة وتنظيف معزول وحركة
مقنّعة واختيار بشري بين مرشحين على صفحة نقر.

- :func:`snapforge_frames` الشبكات المنظّفة وإحصاؤها.
- :func:`snapforge_measure` قياسات الالتقاط والقفل.
- :func:`snapforge_png_bytes` ورقة الإطارات الحقيقية.
- :func:`snapforge_pick_html` صفحة الاختيار البشري.
- :func:`snapforge_outputs` المخرجات وبصماتها.
- :func:`snapforge_compile` تجميع العقد وحكمه.
- :func:`snapforge_manifest_text` بيان العقد.
- :func:`snapforge_export_json_text` تصدير JSON.
- :func:`snapforge_export_csv_text` تصدير CSV.
- :func:`snapforge_demo_bundle` حزمة العرض الواقعية.
البوابة ``snapforge_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
palette, grid, cell, frames_samples, mask, ceilings,
candidates, chosen, scale, renderer,
snapforge_licence, account, telemetry, api_key,
remote_asset, measures, outputs, compile_hash,
rendered, status, accepted} بثماني ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعد البصمة يطابق
``gate_hash`` المشترك على ASCII ويبصم utf8
كبصمة القلم على غيره (صفحة الاختيار فيها —). تحذير واحد خاص بالوردة: سقف التقاط
معلن أكبر من ربع خلية يترك العيّنات بعيدة عن
مراكز خلاياها فتحذّر (القلم لا تحذير عنده؛
موثّق، ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف m4bwav/pixelwright (MIT كما دوّنها
القلم، عقد فقط) ووصفاته وعيناته ورسمه تبقى
خارجًا؛ البوابة تلتقط وتقفل وتنظّف وتحكم هنا
محليًا فقط، ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import hashlib
import html
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.snapforge"

SNAPFORGE_GUARANTEES = (
    ("snap", "every rough sample snaps to exactly one cell "
     "of the declared true grid; snap error (distance to "
     "the cell centre, in cell units) is measured against "
     "a ceiling, and duplicate-cell samples are counted"),
    ("lock", "palette lock: every sample colour is locked "
     "to its nearest locked-palette colour; the largest "
     "lock distance is measured against a ceiling so a "
     "wild colour cannot silently become another one"),
    ("cleanup", "cleanup removes isolated opaque pixels "
     "(no opaque 4-neighbour) after snapping; the removed "
     "count is measured against a ceiling"),
    ("mask", "masked animation: pixels outside the "
     "animation mask are identical in every frame, and "
     "pixels inside it really change each transition"),
    ("pick", "a human picks: at least two candidates are "
     "offered on a generated click page and the chosen "
     "candidate is one of them, marked on the page"),
    ("licence", "contract MIT; no code, recipe or asset "
     "bundled or copied"),
    ("local", "snapping, locking, cleanup and checks run "
     "locally; no account, telemetry or hosted generator"),
    ("ship", "sheet and pick page shipped verbatim and "
     "hashed; re-render is byte-identical"))
SNAPFORGE_STATUSES = ("completed", "failed")
SNAPFORGE_LOCAL = ("local", "mock", "living-pen",
                   "snapforge-local", "browser-local")

def _snapforge_hash(obj):
    """بصمة قانونية utf8 كبصمة القلم
    (gate_hash_utf8): تطابق gate_hash المشترك على
    ASCII، ولا تهرّب غير ASCII كما يفعل، فصفحة
    الاختيار (فيها —) تبصم كبصمة القلم تمامًا."""
    canon = json.dumps(obj, sort_keys=True,
                       separators=(",", ":"),
                       ensure_ascii=False, default=str)
    if canon.isascii():
        return _gate_hash(obj)
    return hashlib.sha256(canon.encode()).hexdigest()


def _palette(bundle):
    pal = bundle.get("palette") or {}
    solid = {k: v for k, v in pal.items() if k != "."}
    if len(solid) < 2:
        raise ValueError("locked palette needs >=2 colours")
    return pal, solid


def _nearest(solid, rgb):
    best, best_d = None, None
    for sym in sorted(solid):
        c = solid[sym]
        d = math.sqrt(sum((int(rgb[i]) - int(c[i])) ** 2
                          for i in range(3)))
        if best_d is None or d < best_d:
            best, best_d = sym, d
    return best, best_d


def snapforge_frames(bundle):
    """الشبكات المنظّفة وإحصاء الالتقاط والقفل الخام.

    كل عيّنة خشنة تلتقط خليتها، وتقفل على أقرب لون
    مقفل، والمكررة في خلية واحدة تُعدّ ويبقى الأقرب
    لمركز الخلية، ثم تُزال المعزولة بلا جار معتم.
    """
    _pal, solid = _palette(bundle)
    gw, gh = (int(v) for v in bundle.get("grid") or (0, 0))
    cell = float(bundle.get("cell") or 0)
    if gw < 2 or gh < 2 or cell <= 0:
        raise ValueError("grid/cell not declared")
    frames_in = bundle.get("frames_samples") or []
    if len(frames_in) < 2:
        raise ValueError("need at least 2 sample frames")
    stats = {"samples": 0, "duplicates": 0, "off_palette": 0,
             "max_snap": 0.0, "max_palette_dist": 0.0,
             "cleaned": 0}
    frames = []
    for fi, samples in enumerate(frames_in):
        cells = {}
        for s in samples:
            x, y, rgb = float(s[0]), float(s[1]), s[2]
            cx, cy = int(x // cell), int(y // cell)
            if not (0 <= cx < gw and 0 <= cy < gh):
                raise ValueError(
                    "frame %d sample (%.1f,%.1f) snaps "
                    "outside the %dx%d grid"
                    % (fi, x, y, gw, gh))
            snap = math.hypot(x - (cx + 0.5) * cell,
                              y - (cy + 0.5) * cell) / cell
            sym, dist = _nearest(solid, rgb)
            stats["samples"] += 1
            stats["max_snap"] = max(stats["max_snap"], snap)
            stats["max_palette_dist"] = max(
                stats["max_palette_dist"], dist)
            if dist > 0:
                stats["off_palette"] += 1
            if (cx, cy) in cells:
                stats["duplicates"] += 1
                if snap >= cells[(cx, cy)][0]:
                    continue
            cells[(cx, cy)] = (snap, sym)
        grid = [["."] * gw for _ in range(gh)]
        for (cx, cy), (_snap, sym) in cells.items():
            grid[cy][cx] = sym
        for y in range(gh):
            for x in range(gw):
                if grid[y][x] == ".":
                    continue
                neigh = [(x + dx, y + dy) for dx, dy in
                         ((1, 0), (-1, 0), (0, 1), (0, -1))
                         if 0 <= x + dx < gw
                         and 0 <= y + dy < gh]
                if all(grid[ny][nx] == "." for nx, ny in neigh):
                    grid[y][x] = "."
                    stats["cleaned"] += 1
        frames.append(["".join(r) for r in grid])
    return frames, stats


def snapforge_measure(bundle):
    """قياسات الالتقاط والقفل والتنظيف والقناع
    المعادة من الشبكات الملتقطة نفسها."""
    frames, st = snapforge_frames(bundle)
    gw, gh = len(frames[0][0]), len(frames[0])
    mask = bundle.get("mask") or []
    if len(mask) != gh or any(len(r) != gw for r in mask):
        raise ValueError("mask does not match the grid")
    outside = 0
    for f in frames[1:]:
        for y in range(gh):
            for x in range(gw):
                if mask[y][x] != "#" \
                        and f[y][x] != frames[0][y][x]:
                    outside += 1
    inside = []
    for a, b in zip(frames, frames[1:]):
        inside.append(sum(
            1 for y in range(gh) for x in range(gw)
            if mask[y][x] == "#" and a[y][x] != b[y][x]))
    scale = int(bundle.get("scale") or 0)
    return {
        "grid_w": gw, "grid_h": gh, "frames": len(frames),
        "samples": st["samples"],
        "duplicates": st["duplicates"],
        "off_palette": st["off_palette"],
        "max_snap": round(st["max_snap"], 4),
        "max_palette_dist": round(st["max_palette_dist"], 2),
        "cleaned": st["cleaned"],
        "outside_changes": outside,
        "min_mask_change": min(inside),
        "max_mask_change": max(inside),
        "candidates": len(bundle.get("candidates") or []),
        "scale": scale,
        "render_w": gw * len(frames) * scale,
        "render_h": gh * scale}


def _rgba(pal, ch):
    c = list(pal[ch])
    return tuple(c + [255] * (4 - len(c)))


def snapforge_png_bytes(bundle):
    """ورقة الإطارات الملتقطة الحقيقية جنبًا لجنب،
    بمقياس أقرب جار صحيح."""
    from PIL import Image
    pal, _solid = _palette(bundle)
    frames, _st = snapforge_frames(bundle)
    gh, gw = len(frames[0]), len(frames[0][0])
    img = Image.new("RGBA", (gw * len(frames), gh))
    img.putdata([_rgba(pal, frames[f][y][x])
                 for y in range(gh)
                 for f in range(len(frames))
                 for x in range(gw)])
    scale = int(bundle.get("scale") or 1)
    if scale > 1:
        img = img.resize((gw * len(frames) * scale,
                          gh * scale), Image.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def snapforge_pick_html(bundle):
    """صفحة نقر الاختيار البشري: زر لكل مرشح
    والمختار معلَّم مضغوطًا."""
    cands = bundle.get("candidates") or []
    chosen = bundle.get("chosen")
    rows = []
    for c in cands:
        cid = html.escape(str(c.get("id")), quote=True)
        label = html.escape(str(c.get("label")))
        pressed = "true" if c.get("id") == chosen else "false"
        rows.append(
            '<button data-candidate="%s" aria-pressed="%s">'
            "%s</button>" % (cid, pressed, label))
    return ("<!doctype html><title>%s — pick one</title>"
            "<h1>%s</h1>%s\n"
            % (html.escape(str(bundle.get("title"))),
               html.escape(str(bundle.get("title"))),
               "".join(rows)))


def snapforge_outputs(bundle):
    """ورقة + صفحة اختيار، بصمات معادة من البايتات
    والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _snapforge_hash(
                      snapforge_png_bytes(bundle).hex())},
        "pick": {"file": stem + "_pick.html",
                 "hash": _snapforge_hash(
                     snapforge_pick_html(bundle))}}


def snapforge_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = snapforge_measure(bundle)
    body = {"title": title,
            "grid": [m["grid_w"], m["grid_h"]],
            "frames": m["frames"], "samples": m["samples"],
            "cleaned": m["cleaned"],
            "outside_changes": m["outside_changes"],
            "chosen": bundle.get("chosen"),
            "outputs": {k: v["file"] for k, v in
                        snapforge_outputs(bundle).items()}}
    body["compile_hash"] = _snapforge_hash(body)
    return body


def _snapforge_compile_bundle(b):
    return snapforge_compile(b.get("title"), b)


def snapforge_manifest_text(bundle):
    compiled = _snapforge_compile_bundle(bundle)
    outputs = snapforge_outputs(bundle)
    lines = ["snapforge %s" % compiled["title"],
             "grid %dx%d frames %d samples %d cleaned %d "
             "outside %d chosen %s"
             % (compiled["grid"][0], compiled["grid"][1],
                compiled["frames"], compiled["samples"],
                compiled["cleaned"],
                compiled["outside_changes"],
                compiled["chosen"]),
             "sheet %s %s" % (outputs["sheet"]["file"],
                              outputs["sheet"]["hash"]),
             "pick %s %s" % (outputs["pick"]["file"],
                             outputs["pick"]["hash"]),
             "compile %s" % compiled["compile_hash"]]
    return "\n".join(lines) + "\n"


def snapforge_export_json_text(bundle):
    """تصدير JSON بصيغة حزمة القلم: حقول الوردة
    (board/licence العقد/rendered/status/accepted)
    تُجرَّد و``snapforge_licence`` يعاد تسميته
    ``licence``، فتطابق البصمة بصمة القلم؛ حزمة
    بصيغة القلم أصلًا تُصدَّر كما هي."""
    body = dict(bundle)
    if "snapforge_licence" in body:
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            body.pop(key, None)
        body["licence"] = body.pop("snapforge_licence")
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def snapforge_export_csv_text(bundle):
    m = snapforge_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _snapforge_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("snapforge-invalid-input", "error",
            "snapforge bundle must be a dict",
            "declare a snapforge bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("snapforge-board-undeclared", "error",
            "snapforge name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("snapforge-licence", "error",
            "licence %r is not contract-only "
            "(m4bwav/pixelwright, MIT as Pen documented "
            "2026-12-13; rough samples to a true grid "
            "with palette lock, cleanup, masked "
            "animation and a human pick; house pattern "
            "contract-only, host recipes/samples/art "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = snapforge_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("snapforge-snap", "error",
            "samples do not snap: %s" % exc,
            "declare samples the true grid can hold",
            "snap")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in ("grid_w", "grid_h", "frames", "samples",
                "duplicates", "off_palette", "max_snap",
                "max_palette_dist", "cleaned",
                "outside_changes", "min_mask_change",
                "max_mask_change", "candidates", "scale",
                "render_w", "render_h"):
        if declared.get(key) != m[key]:
            add("snapforge-snap", "error",
                "measures declare %s=%r, forge "
                "measures %r" % (key, declared.get(key),
                                 m[key]),
                "ship the recomputed measures", "snap")
    ceilings = d.get("ceilings") or {}
    cap = ceilings.get("max_snap")
    if cap is None or m["max_snap"] > float(cap):
        add("snapforge-snap", "error",
            "max snap error %s cells, ceiling %r; "
            "samples are not on the true grid"
            % (m["max_snap"], cap),
            "snap samples onto the true grid", "snap")
    elif float(cap) > 0.25:
        add("snapforge-loose-snap", "warning",
            "snap ceiling %s cells lets samples sit far "
            "from their cell centres; a tight forge "
            "snaps true" % (cap,),
            "declare a snap ceiling of a quarter cell "
            "or accept the drift", "snap")
    if m["duplicates"]:
        add("snapforge-snap", "error",
            "%d duplicate-cell samples; two rough "
            "samples claim one cell" % m["duplicates"],
            "one rough sample per cell", "snap")
    cap = ceilings.get("max_palette_dist")
    if cap is None or m["max_palette_dist"] > float(cap):
        add("snapforge-lock", "error",
            "palette lock distance %s, ceiling %r; "
            "a colour is too far from the locked palette"
            % (m["max_palette_dist"], cap),
            "lock colours to the declared palette", "lock")
    cap = ceilings.get("max_cleaned")
    if cap is None or m["cleaned"] > int(cap):
        add("snapforge-cleanup", "error",
            "cleanup removed %d isolated "
            "pixels, ceiling %r; the rough art is noise"
            % (m["cleaned"], cap),
            "clean the rough art before forging",
            "cleanup")
    if m["outside_changes"]:
        add("snapforge-mask", "error",
            "%d pixels changed outside the "
            "animation mask; masked animation leaked"
            % m["outside_changes"],
            "keep animation inside the mask", "mask")
    floor = ceilings.get("min_mask_change")
    if floor is None or m["min_mask_change"] < int(floor):
        add("snapforge-mask", "error",
            "inside-mask change %d, floor %r; the "
            "masked region does not really animate"
            % (m["min_mask_change"], floor),
            "animate the masked region for real", "mask")
    cands = d.get("candidates") or []
    ids = [c.get("id") for c in cands]
    if len(cands) < 2 or len(set(ids)) != len(ids):
        add("snapforge-pick", "error",
            "candidates %r; a human pick needs "
            ">=2 distinct candidates" % (ids,),
            "offer at least two distinct candidates",
            "pick")
    if d.get("chosen") not in ids:
        add("snapforge-pick", "error",
            "chosen %r is not one of the offered "
            "candidates" % (d.get("chosen"),),
            "choose one of the offered candidates", "pick")
    page = snapforge_pick_html(d)
    if 'data-candidate="%s" aria-pressed="true"' \
            % html.escape(str(d.get("chosen")), quote=True) \
            not in page:
        add("snapforge-pick", "error",
            "pick page does not mark the chosen "
            "candidate",
            "mark the chosen candidate on the page",
            "pick")
    if m["scale"] < 1 or d.get("scale") != m["scale"]:
        add("snapforge-snap", "error",
            "scale %r; integer nearest scale only"
            % d.get("scale"),
            "scale by a whole number", "snap")
    try:
        if snapforge_png_bytes(d) != snapforge_png_bytes(d):
            add("snapforge-ship", "error",
                "re-render differs; same samples must "
                "give same pixels",
                "make the sheet render deterministic",
                "ship")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("snapforge-ship", "error",
            "sheet does not re-render: %s" % exc,
            "render the sheet locally", "ship")
    snap_licence = d.get("snapforge_licence") or {}
    if snap_licence.get("code") != "MIT":
        add("snapforge-licence", "error",
            "snapforge licence %r; contract is MIT"
            % (snap_licence,),
            "declare the MIT contract", "licence")
    if snap_licence.get("assets_bundled"):
        add("snapforge-licence", "error",
            "code/recipe assets bundled; the "
            "gate carries the contract, not the drawing",
            "bundle no code, recipe or art", "licence")
    try:
        outputs = snapforge_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("snapforge-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "pick"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("snapforge-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet + pick page", "ship")
        elif got.get("hash") != want.get("hash"):
            add("snapforge-ship", "error",
                "%s hash does not recompute from "
                "the real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in SNAPFORGE_LOCAL:
        add("snapforge-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "snap and lock locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("snapforge-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _snapforge_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("snapforge-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"grid": compiled["grid"],
                 "frames": compiled["frames"],
                 "samples": compiled["samples"],
                 "cleaned": compiled["cleaned"],
                 "outside_changes":
                     compiled["outside_changes"],
                 "chosen": compiled["chosen"],
                 "compile_hash": compiled["compile_hash"],
                 "snapforge_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("snapforge-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["snapforge_ready"] = False
        if complete:
            if rendered != compiled:
                add("snapforge-rendered-mismatch", "error",
                    "rendered snapforge compile differs "
                    "from snapforge_compile output",
                    "ship snapforge_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SNAPFORGE_STATUSES:
        add("snapforge-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("snapforge-output-failed", "error",
            "snapforge marked failed",
            "recompile the forge; do not ship", "ship")
    return findings, complete, verified, facts


def _snapforge_evaluate(d):
    raw, complete, verified, facts = \
        _snapforge_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "snapforge-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "snapforge-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _snapforge_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("snapforge bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem",
            "palette", "grid", "cell", "frames_samples",
            "mask", "ceilings", "candidates", "chosen",
            "scale", "renderer", "snapforge_licence",
            "account", "telemetry", "api_key",
            "remote_asset", "measures", "outputs",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def snapforge_plan(d):
    """تخطّط بوابة snapforge: board/licence/title/
    stem/palette/grid/cell/frames_samples/mask/
    ceilings/candidates/chosen/scale/renderer/
    snapforge_licence + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("snapforge", _snapforge_normalise,
                      _snapforge_evaluate, d)


snapforge_check = _gate_check_fn(
    "snapforge", "a", _snapforge_evaluate,
    "snapforge_coverage",
    doc="تتحقق من قاموس :func:`snapforge_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


snapforge_report = _gate_report_fn(
    "snapforge", snapforge_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def snapforge_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    snapforge الخاصة (الكود ثم الشدة بين قوسين)."""
    result = snapforge_check(plan)
    lines = ["snapforge: %d error(s), %d warning(s), "
             "snapforge_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["snapforge_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def snapforge_coverage():
    """ضمانات snapforge الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (كل عيّنة خشنة تلتقط خلية واحدة بالضبط
    من الشبكة الحقيقية المعلنة وخطأ الالتقاط —
    البعد عن مركز الخلية بوحدات الخلية — يقاس ضد
    سقف والعيّنات المكررة الخلية تُعدّ، قفل
    اللوحة: كل لون عيّنة يقفل على أقرب لون في
    اللوحة المقفلة وأكبر بعد قفل يقاس ضد سقف فلا
    يصير لون شارد لونًا آخر بصمت، التنظيف يزيل
    البكسلات المعتمة المعزولة بلا جار معتم رباعي
    بعد الالتقاط وعدد المزال يقاس ضد سقف، الحركة
    المقنّعة: بكسلات خارج قناع الحركة مطابقة في
    كل إطار وداخله تتغير فعلًا كل انتقال، إنسان
    يختار: مرشحان على الأقل على صفحة نقر مولّدة
    والمختار واحد منهما معلَّم على الصفحة، عقد MIT
    ولا كود ولا وصفة ولا عينة مدمجة أو منسوخة،
    التقاط وقفل وتنظيف وفحوص محليًا وبلا حساب ولا
    قياس ولا مولّد مستضاف)؛ وصفات المضيف وعيناته
    ورسمه (m4bwav/pixelwright، MIT كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(SNAPFORGE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SNAPFORGE_GUARANTEES])


def _handler(payload):
    """حكم film.snapforge على حزمة معلنة.

    بحمولة فيها title وframes_samples بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")؛
    حزمة داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("snapforge needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("frames_samples") is None:
            raise ValueError(
                "snapforge needs rendered, or "
                "title+frames_samples")
        bundle["rendered"] = _snapforge_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = snapforge_report(snapforge_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة التقاط العيّنات الخشنة إلى شبكة حقيقية: كل عيّنة خشنة بإحداثيات عشرية تلتقط خلية واحدة بالضبط من الشبكة الحقيقية المعلنة وخطأ الالتقاط عن مركز الخلية بوحدات الخلية يقاس ضد سقف والعيّنات المكررة الخلية تُعدّ وتحظر، وقفل اللوحة يقفل كل لون عيّنة على أقرب لون في اللوحة المقفلة وأكبر بعد قفل يقاس ضد سقف فلا يصير لون شارد لونًا آخر بصمت، والتنظيف يزيل البكسلات المعتمة المعزولة بلا جار معتم رباعي بعد الالتقاط وعدد المزال يقاس ضد سقف، والحركة المقنّعة تبقي بكسلات خارج القناع مطابقة في كل إطار وداخله تتغير فعلًا كل انتقال، وإنسان يختار بين مرشحين اثنين على الأقل على صفحة نقر مولّدة والمختار واحد منهما معلَّم مضغوطًا على الصفحة، وعقد MIT ولا كود ولا وصفة ولا عينة مدمجة أو منسوخة، والتقاط وقفل وتنظيف وفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، وورقة الإطارات وصفحة الاختيار تُشحنان حرفيًا مبصومتين وإعادة التصيير مطابقة بايتًا وورقة PNG وبيان وتصدير JSON بصيغة حزمة القلم وCSV قبل الشحن (snapforge snap true grid palette lock cleanup isolated mask animation pick candidate click sheet)',
        'board{name}, licence, title, stem, palette, grid, cell, frames_samples, mask, ceilings, candidates, chosen, scale, renderer, snapforge_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+frames_samples, accepted?'),
}


def snapforge_demo_bundle():
    # فانوس: عيّنات مهتزة ومزاحة اللون تلتقط
    # وتقفل عائدة إلى الشبكة الحقيقية؛ اللهب وحده
    # (داخل القناع) يتحرك؛ وبكسل شارد واحد يُنظَّف.
    palette = {
        ".": [0, 0, 0, 0], "K": [36, 30, 26, 255],
        "W": [246, 238, 220, 255], "R": [154, 44, 58, 255],
        "Y": [255, 214, 96, 255], "O": [232, 126, 44, 255],
        "B": [52, 96, 140, 255]}
    body = [
        ".....KK.....",
        "....KRRK....",
        "...KWWWWK...",
        "...KWYYWK...",
        "...KWYOWK...",
        "...KWOOWK...",
        "...KWWWWK...",
        "....KRRK....",
        "...KBBBBK...",
        "..KKKKKKKK.."]
    flames = [
        [(3, 5, "O"), (4, 6, "Y")],
        [(3, 6, "O"), (5, 5, "Y"), (4, 5, "O")],
        [(4, 6, "O"), (3, 5, "Y"), (5, 6, "Y")]]
    cell = 10.0
    frames_samples = []
    for fi, flame in enumerate(flames):
        grid = [list(r) for r in body]
        for y, x, sym in flame:
            grid[y][x] = sym
        samples = []
        for y, row in enumerate(grid):
            for x, sym in enumerate(row):
                if sym == ".":
                    continue
                jx = (((x * 7 + y * 13 + fi * 3) % 5) - 2) \
                    * 0.07 * cell
                jy = (((x * 11 + y * 5 + fi) % 5) - 2) \
                    * 0.07 * cell
                c = palette[sym]
                rgb = [max(0, min(255, c[0] + 6)),
                       max(0, min(255, c[1] - 5)),
                       max(0, min(255, c[2] + 4))]
                samples.append([(x + 0.5) * cell + jx,
                                (y + 0.5) * cell + jy, rgb])
        samples.append([0.5 * cell, 0.5 * cell,
                        [250, 210, 90]])
        frames_samples.append(samples)
    bundle = {
        "board": {"name": "snapforge-lantern-demo"},
        "licence": "contract-only",
        "title": "snapforge-lantern-demo",
        "stem": "snapforge/lantern",
        "palette": palette, "grid": [12, 10], "cell": cell,
        "frames_samples": frames_samples,
        "mask": ["............"] * 3
                + [".....##....."] * 3
                + ["............"] * 4,
        "ceilings": {"max_snap": 0.25,
                     "max_palette_dist": 16.0,
                     "max_cleaned": 3, "min_mask_change": 2},
        "candidates": [
            {"id": "lantern-a", "label": "Lantern A"},
            {"id": "lantern-b", "label": "Lantern B"},
            {"id": "lantern-c", "label": "Lantern C"}],
        "chosen": "lantern-b",
        "scale": 8,
        "renderer": "snapforge-local",
        "snapforge_licence": {"code": "MIT",
                              "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = snapforge_measure(bundle)
    bundle["outputs"] = snapforge_outputs(bundle)
    compiled = _snapforge_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
