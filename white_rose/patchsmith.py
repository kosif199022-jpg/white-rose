"""
بوابة تحريك بكسل برقَع إحداثية
(film.patchsmith).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``patchsmith`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-12 من lightvu25/pixelsmith (MIT كما
دوّنها القلم من قوائم الويب، عقد فقط؛ إنتاج فن
بكسل حتمي على شبكات نص مفهرسة، وإطارات مشتقة
برقَع معنونة بالإحداثيات بدل إعادة الرسم، وتشخيص
اضطراب زمني ووميض A-B-A، وإعادة استعمال صارمة
لـPASS: لا يُعاد استعمال النجاح إلا بصفر تغيّر في
المدخلات ذات الصلة). لا كود ولا نص ولا شبكة ولا
أصل منسوخ عدا بيانات الإثبات الاصطناعية نفسها
التي هي العقد. البوابة تطبّق كل رقعة فعلًا إطارًا
بإطار، وتقيس الاضطراب والوميض وثبات المرساة
وانحراف الصورة الظلية، وتصيّر الورقة، وتعيد حساب
إيصال PASS من JSON القانوني فأي تغيّر مدخل يُبطل
النجاح القديم. حقل رخصة الكود في حزمة القلم
(``licence`` قاموس) يُحمل هنا باسم
``patchsmith_licence`` لأن ``licence`` في نمط
الوردة هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة
القلم يعيد التسمية ويحذف حقول الوردة، ولا تتغير
أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل): ``film.partpose``
تقص رسمة معتمدة إلى أجزاء وتضعها؛ و``film.keeplist``
تحكم ما تفقده ورقة السبرايت بين الإطارات؛
و``film.gridforge`` تلتقط الشبكة الأصلية من رسم
مفرط العيّنة؛ و``film.cosprite`` و
``film.sprite_manifest`` دفاتر وبيانات سبرايت؛
patchsmith تشتق كل إطار برقَع إحداثية على الإطار
السابق من شبكة رئيسة واحدة، وتقيس الاضطراب
والوميض والمرساة، وتختم بإيصال PASS صارم.

- :func:`patchsmith_frames` كل إطار بتطبيق الرقَع.
- :func:`patchsmith_measure` قياسات الرقَع والزمن.
- :func:`patchsmith_receipt` إيصال PASS الصارم.
- :func:`patchsmith_png_bytes` ورقة الإطارات الحقيقية.
- :func:`patchsmith_outputs` المخرجات وبصماتها.
- :func:`patchsmith_compile` تجميع العقد وحكمه.
- :func:`patchsmith_manifest_text` بيان العقد.
- :func:`patchsmith_export_json_text` تصدير JSON.
- :func:`patchsmith_export_csv_text` تصدير CSV.
- :func:`patchsmith_demo_bundle` حزمة العرض الواقعية.
البوابة ``patchsmith_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
palette, base, patches, anchors, ceilings, scale,
renderer, patchsmith_licence, account, telemetry,
api_key, remote_asset, measures, pass_receipt,
outputs, compile_hash, rendered, status, accepted}
بتسع ضمانات. الإعفاءات بكود دقيق + سبب. الفحص
مربوط بمصنع ``gate_check_fn`` المشترك، ومساعد
البصمة مربوط بالمشترك. تحذير واحد خاص بالوردة:
سقف اضطراب معلن أكبر من ربع خلايا الإطار يترك
الرقَع تتنكر إعادةَ رسم فتحذّر (القلم لا تحذير
عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف lightvu25/pixelsmith (MIT كما
دوّنها القلم، عقد فقط) وكوده وشبكاته وأصوله تبقى
خارجًا؛ البوابة ترقّع وتحكم هنا محليًا فقط، ولا
يُدّعى أن المضيف شُغّل.
"""
import csv
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.patchsmith"

PATCHSMITH_GUARANTEES = (
    ("base", "one master text grid + palette; every symbol "
     "resolves, rows are rectangular, '.' is transparent"),
    ("patch", "frames are derived by patching, never "
     "redrawn: each frame is a list of coordinate patches "
     "applied to the previous frame, in bounds, on-palette, "
     "no no-op or duplicate-coordinate patches"),
    ("churn", "temporal churn is measured per frame "
     "transition; every transition really changes pixels "
     "and none exceeds the declared churn ceiling"),
    ("flicker", "A-B-A flicker pixels (a pixel that changes "
     "and immediately changes back) are counted against a "
     "declared ceiling"),
    ("anchor", "declared anchor pixels (mast, joint, "
     "attachment points) keep their symbol in every frame; "
     "silhouette opaque-count drift stays within ceiling"),
    ("receipt", "strict PASS reuse: the pass receipt hash "
     "recomputes from canonical JSON of palette, base, "
     "patches, anchors and ceilings — any input change "
     "invalidates the old pass"),
    ("licence", "contract MIT; no code, grid or asset "
     "bundled or copied"),
    ("local", "patching and checks run locally; no "
     "account, telemetry or hosted generator"),
    ("ship", "compile shipped verbatim and hashed"))
PATCHSMITH_STATUSES = ("completed", "failed")
PATCHSMITH_LOCAL = ("local", "mock", "living-pen",
                    "patchsmith-local", "browser-local")

_patchsmith_hash = _gate_hash


def _base(bundle):
    palette = bundle.get("palette") or {}
    rows = bundle.get("base") or []
    if not rows or not all(isinstance(r, str) for r in rows):
        raise ValueError("base grid missing")
    width = len(rows[0])
    if width < 2 or any(len(r) != width for r in rows):
        raise ValueError("base grid not rectangular")
    for row in rows:
        for sym in row:
            if sym not in palette:
                raise ValueError(
                    "base symbol %r not in palette" % sym)
    return rows, palette


def patchsmith_frames(bundle):
    """كل شبكة إطار: الأساس ثم كل قائمة رقَع مطبّقة."""
    rows, palette = _base(bundle)
    height, width = len(rows), len(rows[0])
    grid = [list(r) for r in rows]
    frames = [["".join(r) for r in grid]]
    for index, patches in enumerate(
            bundle.get("patches") or []):
        for patch in patches:
            x, y, sym = int(patch[0]), int(patch[1]), patch[2]
            if not (0 <= x < width and 0 <= y < height):
                raise ValueError(
                    "frame %d patch (%d,%d) out of bounds"
                    % (index + 1, x, y))
            if sym not in palette:
                raise ValueError(
                    "frame %d patch symbol %r not in palette"
                    % (index + 1, sym))
            grid[y][x] = sym
        frames.append(["".join(r) for r in grid])
    if len(frames) < 3:
        raise ValueError("need base + at least 2 patch frames")
    return frames


def _patch_stats(bundle):
    rows, _palette = _base(bundle)
    grid = [list(r) for r in rows]
    noop = dup = total = 0
    for patches in bundle.get("patches") or []:
        seen = set()
        for patch in patches:
            x, y, sym = int(patch[0]), int(patch[1]), patch[2]
            total += 1
            if (x, y) in seen:
                dup += 1
            seen.add((x, y))
            if 0 <= y < len(grid) and 0 <= x < len(grid[0]):
                if grid[y][x] == sym:
                    noop += 1
                grid[y][x] = sym
    return total, noop, dup


def patchsmith_measure(bundle):
    """قياسات الرقَع والاضطراب والوميض والمرساة
    المعادة من الإطارات المرقّعة نفسها."""
    frames = patchsmith_frames(bundle)
    height, width = len(frames[0]), len(frames[0][0])
    churns = [
        sum(1 for ra, rb in zip(a, b)
            for ca, cb in zip(ra, rb) if ca != cb)
        for a, b in zip(frames, frames[1:])]
    aba = sum(
        1 for i in range(2, len(frames))
        for y in range(height) for x in range(width)
        if frames[i][y][x] == frames[i - 2][y][x]
        != frames[i - 1][y][x])
    anchor_moves = 0
    for ax, ay in bundle.get("anchors") or []:
        want = frames[0][int(ay)][int(ax)]
        anchor_moves += sum(
            1 for f in frames[1:]
            if f[int(ay)][int(ax)] != want)
    opaque = [sum(1 for r in f for sym in r if sym != ".")
              for f in frames]
    total, noop, dup = _patch_stats(bundle)
    scale = int(bundle.get("scale") or 0)
    return {
        "frame_w": width, "frame_h": height,
        "frames": len(frames), "patches": total,
        "noop_patches": noop, "dup_patches": dup,
        "min_churn": min(churns), "max_churn": max(churns),
        "aba_pixels": aba, "anchor_moves": anchor_moves,
        "silhouette_drift": max(opaque) - min(opaque),
        "scale": scale,
        "render_w": width * len(frames) * scale,
        "render_h": height * scale}


def _rgba(palette, sym):
    colour = list(palette[sym])
    return tuple(colour + [255] * (4 - len(colour)))


def patchsmith_png_bytes(bundle):
    """ورقة الإطارات الحقيقية جنبًا إلى جنب،
    بمقياس أقرب جار صحيح."""
    from PIL import Image
    _rows, palette = _base(bundle)
    frames = patchsmith_frames(bundle)
    height, width = len(frames[0]), len(frames[0][0])
    img = Image.new("RGBA", (width * len(frames), height))
    img.putdata([_rgba(palette, frames[f][y][x])
                 for y in range(height)
                 for f in range(len(frames))
                 for x in range(width)])
    scale = int(bundle.get("scale") or 1)
    if scale > 1:
        img = img.resize(
            (width * len(frames) * scale, height * scale),
            Image.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def patchsmith_receipt(bundle):
    """إيصال PASS: بصمة JSON القانوني للمدخلات،
    فأي تغيّر يُبطل إعادة الاستعمال."""
    core = {k: bundle.get(k) for k in (
        "palette", "base", "patches", "anchors",
        "ceilings", "scale")}
    return _patchsmith_hash(json.dumps(core, sort_keys=True))


def patchsmith_outputs(bundle):
    """الورقة وبصمتها المعادة من البايتات الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {"sheet": {
        "file": stem + "_sheet.png",
        "hash": _patchsmith_hash(
            patchsmith_png_bytes(bundle).hex())}}


def patchsmith_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = patchsmith_measure(bundle)
    body = {"title": title,
            "frame": [m["frame_w"], m["frame_h"]],
            "frames": m["frames"], "patches": m["patches"],
            "max_churn": m["max_churn"],
            "aba_pixels": m["aba_pixels"],
            "receipt": patchsmith_receipt(bundle),
            "outputs": {k: v["file"] for k, v in
                        patchsmith_outputs(bundle).items()}}
    body["compile_hash"] = _patchsmith_hash(body)
    return body


def _patchsmith_compile_bundle(b):
    return patchsmith_compile(b.get("title"), b)


def patchsmith_manifest_text(bundle):
    compiled = _patchsmith_compile_bundle(bundle)
    outputs = patchsmith_outputs(bundle)
    lines = ["patchsmith %s" % compiled["title"],
             "frame %dx%d frames %d patches %d churn_max %d "
             "aba %d"
             % (compiled["frame"][0], compiled["frame"][1],
                compiled["frames"], compiled["patches"],
                compiled["max_churn"],
                compiled["aba_pixels"]),
             "receipt %s" % compiled["receipt"],
             "sheet %s %s" % (outputs["sheet"]["file"],
                              outputs["sheet"]["hash"]),
             "compile %s" % compiled["compile_hash"]]
    return "\n".join(lines) + "\n"


def patchsmith_export_json_text(bundle):
    """تصدير JSON بصيغة حزمة القلم: حقول الوردة
    (board/licence/rendered/status/accepted) تُحذف
    و``patchsmith_licence`` تعود ``licence``، فتطابق
    البصمة بصمة القلم؛ حزمة بصيغة القلم أصلًا
    تُصدَّر كما هي."""
    out = dict(bundle)
    if "patchsmith_licence" in out:
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            out.pop(key, None)
        out["licence"] = out.pop("patchsmith_licence")
    return json.dumps(out, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def patchsmith_export_csv_text(bundle):
    m = patchsmith_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _patchsmith_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("patchsmith-invalid-input", "error",
            "patchsmith bundle must be a dict",
            "declare a patchsmith bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("patchsmith-board-undeclared", "error",
            "patchsmith name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("patchsmith-licence", "error",
            "licence %r is not contract-only "
            "(lightvu25/pixelsmith, MIT as Pen documented "
            "2026-12-12; frames derived by coordinate "
            "patches on indexed text grids with strict "
            "PASS reuse; house pattern contract-only, "
            "host code/grids/assets outside, no code or "
            "text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = patchsmith_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("patchsmith-patch", "error",
            "patches do not apply: %s" % exc,
            "declare patches that apply in bounds, "
            "on-palette", "patch")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in ("frame_w", "frame_h", "frames", "patches",
                "noop_patches", "dup_patches", "min_churn",
                "max_churn", "aba_pixels", "anchor_moves",
                "silhouette_drift", "scale", "render_w",
                "render_h"):
        if declared.get(key) != m[key]:
            add("patchsmith-churn", "error",
                "measures declare %s=%r, smith measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "churn")
    if m["noop_patches"]:
        add("patchsmith-patch", "error",
            "%d no-op patches change nothing; a patch "
            "must earn its place" % m["noop_patches"],
            "drop no-op patches", "patch")
    if m["dup_patches"]:
        add("patchsmith-patch", "error",
            "%d duplicate-coordinate patches in one "
            "frame; last-writer-wins hides intent"
            % m["dup_patches"],
            "patch each coordinate once per frame", "patch")
    ceilings = d.get("ceilings") or {}
    if m["min_churn"] < 1:
        add("patchsmith-churn", "error",
            "a frame transition changes 0 pixels; the "
            "animation stalls",
            "change at least one pixel per transition",
            "churn")
    cap = int(ceilings.get("max_churn") or 0)
    if not cap or m["max_churn"] > cap:
        add("patchsmith-churn", "error",
            "max churn %d exceeds ceiling %r; patching "
            "degenerated into a redraw"
            % (m["max_churn"], ceilings.get("max_churn")),
            "patch, do not redraw", "churn")
    elif cap > m["frame_w"] * m["frame_h"] // 4:
        add("patchsmith-loose-churn", "warning",
            "churn ceiling %s exceeds a quarter of the "
            "frame; patches could disguise a redraw"
            % (cap,),
            "declare a tight churn ceiling or accept "
            "the loose one", "churn")
    aba_cap = ceilings.get("max_aba")
    if aba_cap is None or m["aba_pixels"] > int(aba_cap):
        add("patchsmith-flicker", "error",
            "%d A-B-A flicker pixels, ceiling %r"
            % (m["aba_pixels"], aba_cap),
            "keep flicker under its ceiling", "flicker")
    if not d.get("anchors"):
        add("patchsmith-anchor", "error",
            "no anchors declared; attachment points "
            "must be pinned",
            "declare anchor pixels", "anchor")
    if m["anchor_moves"]:
        add("patchsmith-anchor", "error",
            "anchor pixels moved in %d frame checks; "
            "joints must not drift" % m["anchor_moves"],
            "pin anchors in every frame", "anchor")
    drift_cap = ceilings.get("max_drift")
    if drift_cap is None \
            or m["silhouette_drift"] > int(drift_cap):
        add("patchsmith-anchor", "error",
            "silhouette drift %d, ceiling %r"
            % (m["silhouette_drift"], drift_cap),
            "keep silhouette drift under its ceiling",
            "anchor")
    if m["scale"] < 1 or d.get("scale") != m["scale"]:
        add("patchsmith-base", "error",
            "scale %r; integer nearest scale only"
            % d.get("scale"),
            "scale by a whole number", "base")
    if d.get("pass_receipt") != patchsmith_receipt(d):
        add("patchsmith-receipt", "error",
            "pass receipt does not recompute; inputs "
            "changed since the PASS, reuse refused",
            "re-pass the changed inputs", "receipt")
    try:
        if patchsmith_png_bytes(d) != patchsmith_png_bytes(d):
            add("patchsmith-receipt", "error",
                "re-render differs; same patches must "
                "give same pixels",
                "make the sheet render deterministic",
                "receipt")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("patchsmith-receipt", "error",
            "sheet does not re-render: %s" % exc,
            "render the sheet locally", "receipt")
    smith_licence = d.get("patchsmith_licence") or {}
    if smith_licence.get("code") != "MIT":
        add("patchsmith-licence", "error",
            "patchsmith licence %r; contract is MIT"
            % (smith_licence,),
            "declare the MIT contract", "licence")
    if smith_licence.get("assets_bundled"):
        add("patchsmith-licence", "error",
            "code/grid assets bundled; the gate carries "
            "the contract, not the drawing",
            "bundle no code, grid or asset", "licence")
    try:
        outputs = patchsmith_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("patchsmith-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    got = (d.get("outputs") or {}).get("sheet") or {}
    want = outputs.get("sheet") or {}
    if got.get("file") != want.get("file"):
        add("patchsmith-ship", "error",
            "sheet output %r, gate writes %r"
            % (got.get("file"), want.get("file")),
            "write the sheet", "ship")
    elif got.get("hash") != want.get("hash"):
        add("patchsmith-ship", "error",
            "sheet hash does not recompute from the "
            "real bytes",
            "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in PATCHSMITH_LOCAL:
        add("patchsmith-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "patch and check locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("patchsmith-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _patchsmith_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("patchsmith-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"frames": compiled["frames"],
                 "patches": compiled["patches"],
                 "max_churn": compiled["max_churn"],
                 "aba_pixels": compiled["aba_pixels"],
                 "receipt": compiled["receipt"],
                 "compile_hash": compiled["compile_hash"],
                 "patchsmith_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("patchsmith-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["patchsmith_ready"] = False
        if complete:
            if rendered != compiled:
                add("patchsmith-rendered-mismatch", "error",
                    "rendered patchsmith compile differs "
                    "from patchsmith_compile output",
                    "ship patchsmith_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in PATCHSMITH_STATUSES:
        add("patchsmith-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("patchsmith-output-failed", "error",
            "patchsmith marked failed",
            "recompile the patches; do not ship", "ship")
    return findings, complete, verified, facts


def _patchsmith_evaluate(d):
    raw, complete, verified, facts = \
        _patchsmith_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "patchsmith-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "patchsmith-accept-unknown-code",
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


def _patchsmith_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("patchsmith bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem",
            "palette", "base", "patches", "anchors",
            "ceilings", "scale", "renderer",
            "patchsmith_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "pass_receipt", "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def patchsmith_plan(d):
    """تخطّط بوابة patchsmith: board/licence/title/
    stem/palette/base/patches/anchors/ceilings/scale/
    renderer/patchsmith_licence + rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("patchsmith", _patchsmith_normalise,
                      _patchsmith_evaluate, d)


patchsmith_check = _gate_check_fn(
    "patchsmith", "a", _patchsmith_evaluate,
    "patchsmith_coverage",
    doc="تتحقق من قاموس :func:`patchsmith_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


patchsmith_report = _gate_report_fn(
    "patchsmith", patchsmith_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def patchsmith_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    patchsmith الخاصة (الكود ثم الشدة بين قوسين)."""
    result = patchsmith_check(plan)
    lines = ["patchsmith: %d error(s), %d warning(s), "
             "patchsmith_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["patchsmith_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def patchsmith_coverage():
    """ضمانات patchsmith التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (شبكة نص رئيسة واحدة ولوحة وكل رمز
    يُحلّ والصفوف مستطيلة و'.' شفاف، إطارات مشتقة
    بالترقيع لا إعادة رسم وكل إطار قائمة رقَع
    إحداثية على السابق داخل الحدود وعلى اللوحة
    وبلا رقَع عديمة الأثر أو مكررة الإحداثيات،
    اضطراب زمني مقاس لكل انتقال وكل انتقال يغيّر
    بكسلات فعلًا ولا يتجاوز سقف الاضطراب المعلن،
    بكسلات وميض A-B-A محسوبة ضد سقف معلن، بكسلات
    مرساة معلنة تحتفظ برمزها في كل إطار وانحراف
    عدد معتمات الصورة الظلية داخل سقف، إعادة
    استعمال PASS صارمة وبصمة إيصال النجاح تعاد من
    JSON القانوني للوحة والأساس والرقَع والمراسي
    والسقوف فأي تغيّر مدخل يُبطل النجاح القديم،
    عقد MIT ولا كود ولا شبكة ولا أصل مدمج أو
    منسوخ، ترقيع وفحوص محليًا وبلا حساب ولا قياس
    ولا مولّد مستضاف)؛ كود المضيف وشبكاته وأصوله
    (lightvu25/pixelsmith، MIT كما دوّنها القلم،
    عقد فقط) تبقى خارجًا."""
    return _gate_coverage(PATCHSMITH_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in PATCHSMITH_GUARANTEES])


def _handler(payload):
    """حكم film.patchsmith على حزمة معلنة.

    بحمولة فيها title وbase بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("patchsmith needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("base") is None:
            raise ValueError(
                "patchsmith needs rendered, or title+base")
        bundle["rendered"] = _patchsmith_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = patchsmith_report(patchsmith_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة تحريك بكسل برقَع إحداثية: شبكة نص رئيسة واحدة ولوحة وكل رمز يُحلّ والصفوف مستطيلة والنقطة شفافة، وإطارات مشتقة بالترقيع لا إعادة رسم وكل إطار قائمة رقَع إحداثية مطبّقة على السابق داخل الحدود وعلى اللوحة وبلا رقَع عديمة الأثر أو مكررة الإحداثيات، واضطراب زمني مقاس لكل انتقال إطار وكل انتقال يغيّر بكسلات فعلًا ولا يتجاوز سقف الاضطراب المعلن، وبكسلات وميض A-B-A التي تتغير وترجع فورًا محسوبة ضد سقف معلن، وبكسلات مرساة معلنة كالصاري والمفصل ونقاط الربط تحتفظ برمزها في كل إطار وانحراف عدد معتمات الصورة الظلية داخل سقف، وإعادة استعمال PASS صارمة وبصمة إيصال النجاح تعاد من JSON القانوني للوحة والأساس والرقَع والمراسي والسقوف فأي تغيّر مدخل يُبطل النجاح القديم، وعقد MIT ولا كود ولا شبكة ولا أصل مدمج أو منسوخ، وترقيع وفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والتجميع يُشحن حرفيًا مبصومًا وورقة إطارات PNG وبيان وتصدير JSON وCSV قبل الشحن (patchsmith base patch churn flicker anchor receipt pass reuse indexed grid sprite)',
        'board{name}, licence, title, stem, palette, base, patches, anchors, ceilings, scale, renderer, patchsmith_licence, account, telemetry, api_key, remote_asset, measures, pass_receipt, outputs, compile_hash, rendered? | title+base, accepted?'),
}


def patchsmith_demo_bundle():
    # قارب شراعي صغير: العلم يرفرف والشراع يتظلل
    # وبريق يسافر على الماء — كل إطار مرقّع،
    # لا إطار معاد رسمه.
    palette = {
        ".": [0, 0, 0, 0], "K": [40, 32, 24, 255],
        "W": [250, 244, 230, 255], "s": [214, 200, 178, 255],
        "R": [150, 40, 60, 255], "r": [110, 30, 45, 255],
        "B": [50, 110, 160, 255], "b": [90, 150, 190, 255],
        "Y": [255, 220, 120, 255]}
    base = [
        ".......KR.....",
        ".......KRR....",
        ".......KWW....",
        "....K..KWWW...",
        "...KWK.KWWWW..",
        "...KWWKKWWWW..",
        "..KKKKKKKKKK..",
        "...KRRRRRRK...",
        "....KKKKKK....",
        ".BbBbBbBbBbBb.",
        "bBbBbBbBbBbBbB"]
    patches = [
        [[10, 1, "R"], [2, 9, "Y"]],
        [[10, 1, "."], [9, 0, "R"], [2, 9, "B"],
         [4, 9, "Y"], [12, 5, "s"]],
        [[9, 0, "."], [4, 9, "b"], [6, 9, "Y"],
         [11, 4, "s"]],
        [[9, 1, "."], [10, 0, "R"], [6, 9, "B"],
         [8, 9, "Y"], [10, 3, "s"]],
        [[10, 0, "."], [9, 1, "R"], [8, 9, "b"],
         [10, 9, "Y"], [12, 5, "W"]],
        [[10, 9, "b"], [12, 9, "Y"], [11, 4, "W"],
         [10, 3, "W"], [5, 7, "r"]]]
    bundle = {
        "board": {"name": "patchsmith-sailboat-demo"},
        "licence": "contract-only",
        "title": "patchsmith-sailboat-demo",
        "stem": "patchsmith/sailboat",
        "palette": palette, "base": base,
        "patches": patches,
        "anchors": [[7, 0], [7, 7], [3, 3]],
        "ceilings": {"max_churn": 6, "max_aba": 8,
                     "max_drift": 2},
        "scale": 6,
        "renderer": "patchsmith-local",
        "patchsmith_licence": {"code": "MIT",
                               "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = patchsmith_measure(bundle)
    bundle["pass_receipt"] = patchsmith_receipt(bundle)
    bundle["outputs"] = patchsmith_outputs(bundle)
    compiled = _patchsmith_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
