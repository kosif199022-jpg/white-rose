"""
بوابة صفحة واحدة بساعة افتراضية إطارًا إطارًا
(film.frameclock).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``frameclock`` في القلم الحي (دلتا حتى نقطة
التثبيت المرشحة 684135b): أفكار سير عمل مدروسة
2026-12-12 من givemotion/givemotion (MIT كما
دوّنها القلم، عقد فقط؛ الفيديو ملف HTML/CSS/JS
واحد بلا خطوة بناء، يُشغَّل بساعة افتراضية في
Chrome بلا واجهة ويُسجَّل إطارًا إطارًا إلى MP4
محليًا بـffmpeg، صفر اعتمادات وبلا حساب وبلا
بيانات استخدام؛ الوكيل يفحص إطاراته بنفسه للنص
المبتور والحجب والإيقاع، ويراجع ورقة تماس
لقطات، وتعديل صغير يعيد تصيير الثانية أو
الثانيتين المتغيرتين فقط مع إعادة استخدام مطابقة
بايتًا في الباقي). لا كود ولا نص ولا بيانات
منسوخة. التصيير المستضاف المدفوع والحسابات
والقياس عن بُعد تبقى خارجًا: الصفحة هنا محلية
فقط. البوابة تعيد حساب كل ادعاء من الحزمة
المعلنة محليًا وتصيّر لوحة المشاهد محليًا: بصمة
الصفحة الواحدة ولا مراجع بعيدة، وشبكة إطارات
الساعة الافتراضية تبلّط المدة حتميًا، وكل إطار
مُلتقط بلا ساقط، والفحوص الذاتية الثلاثة نظيفة
ومكوث النص كافٍ، واللقطات تغطي كل مشهد، وإعادة
التصيير الجزئية تلمس المتغير فقط وتعيد الباقي
مطابقًا بايتًا، وصفر اعتمادات معلنة ومشفّر محلي.
المضيف وخدماته واعتماداته تبقى خارجًا، ولا
يُدّعى أن المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.layoutaudit`` تدقق تخطيط مشاهد
الشرح؛ frameclock تحكم عقد الصفحة الواحدة
وساعتها الافتراضية والتقاطها إطارًا إطارًا.

- :func:`frameclock_page_hash` بصمة الصفحة الواحدة.
- :func:`frameclock_total_frames` كل الإطارات معادة.
- :func:`frameclock_frame_time` زمن إطار بالساعة.
- :func:`frameclock_rerender_span` مدى إعادة التصيير.
- :func:`frameclock_compile` تجميع العقد وحكمه.
- :func:`frameclock_png_bytes` لوحة المشاهد.
- :func:`frameclock_svg_text` ملخص SVG.
- :func:`frameclock_manifest_text` بيان العقد.
- :func:`frameclock_export_json_text` تصدير JSON.
- :func:`frameclock_export_csv_text` تصدير CSV.
- :func:`frameclock_demo_bundle` حزمة العرض الواقعية.
البوابة ``frameclock_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, page, fps,
duration_s, total_frames, scenes, capture, output,
self_checks, min_text_dwell_s, texts, snapshots,
change, rerender_pad_s, segments, dependencies,
account, telemetry, encoder, compile_hash, rendered,
status, accepted} بثماني ضمانات. الإعفاءات بكود
دقيق + سبب. الفحص مربوط بمصنع ``gate_check_fn``
المشترك، ومساعدا العدد والبصمة مربوطان بالمشترك.
تحذير واحد خاص بالوردة: غياب تغيير معلن يجعل
مسار إعادة التصيير الجزئية غير مُختبَر فتحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف givemotion/givemotion (MIT كما
دوّنها القلم، عقد فقط) وتصييره المستضاف المدفوع
وحساباته وقياسه عن بُعد واعتماداته تبقى خارجًا؛
البوابة تحسب وتصيّر وتحكم هنا محليًا.
"""
import csv
import io
import json
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.frameclock"

FRAMECLOCK_GUARANTEES = (
    ("page", "one local HTML page, hash recomputes, no remote "
     "references and no build step"),
    ("clock", "virtual-clock frame grid is deterministic: "
     "total frames recompute from fps and duration"),
    ("capture", "every frame captured locally, none dropped, "
     "output size matches the page viewport"),
    ("selfcheck", "truncated-text, occlusion and pacing checks "
     "ran with zero unresolved errors; text dwell is enough"),
    ("snapshot", "snapshot contact sheet covers every scene "
     "and its hash recomputes"),
    ("rerender", "partial re-render touches only the changed "
     "range plus padding; reused segments are byte-identical"),
    ("local", "zero declared dependencies, no account, no "
     "telemetry, local encoder; hosted/paid render blocks"),
    ("ship", "compile shipped verbatim and hashed"))
FRAMECLOCK_STATUSES = ("completed", "failed")
FRAMECLOCK_LOCAL = ("local", "mock", "living-pen",
                    "chrome-local", "headless-chrome-local",
                    "ffmpeg", "canvas")
FRAMECLOCK_CHECKS = ("truncated-text", "occlusion", "pacing")
_REMOTE = re.compile(r"(?:src|href)\s*=\s*[\"']https?://", re.I)

_frameclock_num = _gate_num_finite_named
_frameclock_hash = _gate_hash


def frameclock_page_hash(page):
    """بصمة تجميد هوية الصفحة الواحدة ومحتواها."""
    return _frameclock_hash(
        {k: page.get(k) for k in
         ("file", "html", "width", "height")})


def frameclock_total_frames(bundle):
    return int(round(float(bundle.get("fps", 0))
                     * float(bundle.get("duration_s", 0))))


def frameclock_frame_time(bundle, index):
    """زمن إطار ``index`` على الساعة الافتراضية."""
    fps = _frameclock_num(bundle.get("fps", 0), "fps")
    if fps <= 0:
        raise ValueError("fps must be positive")
    return index / fps


def frameclock_rerender_span(bundle):
    """ثواني ما قد تلمسه إعادة تصيير جزئية."""
    change = bundle.get("change") or {}
    pad = float(bundle.get("rerender_pad_s", 0.5))
    start = max(0.0, float(change.get("start_s", 0)) - pad)
    end = min(float(bundle.get("duration_s", 0)),
              float(change.get("end_s", 0)) + pad)
    return (start, end)


def frameclock_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    body = {"title": title,
            "page": frameclock_page_hash(bundle.get("page")
                                         or {}),
            "fps": bundle.get("fps"),
            "duration_s": bundle.get("duration_s"),
            "total_frames": frameclock_total_frames(bundle),
            "scenes": len(bundle.get("scenes") or []),
            "snapshots": len(bundle.get("snapshots") or [])}
    body["compile_hash"] = _frameclock_hash(body)
    return body


def _frameclock_compile_bundle(b):
    return frameclock_compile(b.get("title"), b)


def frameclock_svg_text(bundle):
    scenes = bundle.get("scenes") or []
    rows = []
    for i, scene in enumerate(scenes):
        y = 60 + i * 52
        rows.append(
            '<rect x="20" y="%d" width="680" height="38" '
            'fill="#5a2e6e"/><text x="32" y="%d" fill="#fff" '
            'font-size="14">%s — %.1fs at %.1fs</text>'
            % (y, y + 24, scene["id"], scene["duration_s"],
               scene["start_s"]))
    height = 90 + max(1, len(scenes)) * 52
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#101418"/><text x="20" y="34" '
            'fill="#fff" font-size="19">frameclock %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def frameclock_png_bytes(bundle):
    from PIL import Image, ImageDraw
    scenes = bundle.get("scenes") or []
    height = 120 + max(1, len(scenes)) * 54
    img = Image.new("RGB", (720, height), (16, 20, 24))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "frameclock %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38), "scenes %d frames %d on virtual clock"
              % (len(scenes), frameclock_total_frames(bundle)),
              fill=(255, 220, 120))
    for i, scene in enumerate(scenes):
        y = 70 + i * 54
        draw.rectangle([20, y, 700, y + 40], fill=(90, 46, 110),
                       outline=(240, 240, 240))
        draw.text((32, y + 13),
                  "%s — %.1fs at %.1fs"
                  % (scene["id"], scene["duration_s"],
                     scene["start_s"]),
                  fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def frameclock_manifest_text(bundle):
    compiled = _frameclock_compile_bundle(bundle)
    lines = ["frameclock %s" % compiled["title"],
             "scenes %d frames %d fps %s"
             % (compiled["scenes"], compiled["total_frames"],
                compiled["fps"]),
             "page %s" % compiled["page"],
             "compile %s" % compiled["compile_hash"]]
    for seg in bundle.get("segments") or []:
        lines.append("segment %s %s %.1f-%.1fs"
                     % (seg["id"], seg["action"],
                        seg["start_s"], seg["end_s"]))
    return "\n".join(lines) + "\n"


def frameclock_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def frameclock_export_csv_text(bundle):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["scene", "start_s", "duration_s",
                     "snapshot_frame", "snapshot_at_s"])
    snaps = {s.get("scene"): s
             for s in bundle.get("snapshots") or []}
    for scene in bundle.get("scenes") or []:
        snap = snaps.get(scene.get("id")) or {}
        writer.writerow([scene.get("id"), scene.get("start_s"),
                         scene.get("duration_s"),
                         snap.get("frame"), snap.get("at_s")])
    return buf.getvalue()


def _frameclock_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("frameclock-invalid-input", "error",
            "frameclock bundle must be a dict",
            "declare a frameclock bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("frameclock-board-undeclared", "error",
            "frameclock name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("frameclock-licence", "error",
            "licence %r is not contract-only "
            "(givemotion/givemotion, MIT as Pen "
            "documented 2026-12-12; one page on a "
            "virtual clock captured frame by frame; "
            "house pattern contract-only, hosted "
            "paid render/accounts/telemetry outside, "
            "no code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    page = d.get("page") or {}
    if not str(page.get("file") or "").endswith(".html"):
        add("frameclock-page", "error",
            "page file %r is not a single .html file"
            % page.get("file"),
            "declare one local .html page", "page")
    if page.get("hash") != frameclock_page_hash(page):
        add("frameclock-page", "error",
            "page hash does not recompute",
            "ship the recomputed page hash", "page")
    if _REMOTE.search(str(page.get("html") or "")):
        add("frameclock-page", "error",
            "page references a remote src/href; the "
            "video page must be self-contained and local",
            "inline everything; no remote references",
            "page")
    if page.get("build_step"):
        add("frameclock-page", "error",
            "page declares a build step %r; plain "
            "HTML/CSS/JS only" % page.get("build_step"),
            "drop the build step", "page")
    fps = float(d.get("fps", 0))
    duration = float(d.get("duration_s", 0))
    if fps <= 0 or duration <= 0:
        add("frameclock-clock", "error",
            "fps %s / duration %s not positive"
            % (fps, duration),
            "declare positive fps and duration", "clock")
    total = frameclock_total_frames(d)
    if d.get("total_frames") is not None and \
            int(d["total_frames"]) != total:
        add("frameclock-clock", "error",
            "declared total_frames %s != fps*duration %d"
            % (d["total_frames"], total),
            "declare the recomputed frame total", "clock")
    scenes = d.get("scenes") or []
    if not scenes:
        add("frameclock-clock", "error",
            "no scenes declared",
            "declare the scenes", "clock")
    cursor = 0.0
    for scene in scenes:
        dur = float(scene.get("duration_s", 0))
        if dur <= 0:
            add("frameclock-clock", "error",
                "scene %s duration %s not positive"
                % (scene.get("id"), dur),
                "give every scene a positive duration",
                "clock")
        start = scene.get("start_s")
        if start is not None and abs(float(start) - cursor) > 1e-6:
            add("frameclock-clock", "error",
                "scene %s starts %s, tiling cursor is %s "
                "(gap or overlap)"
                % (scene.get("id"), start, cursor),
                "tile the scenes in order", "clock")
        cursor += dur
    if scenes and abs(cursor - duration) > 1e-6:
        add("frameclock-clock", "error",
            "scenes tile %.3fs, duration is %.3fs"
            % (cursor, duration),
            "tile the declared duration", "clock")
    capture = d.get("capture") or {}
    if capture.get("renderer") not in FRAMECLOCK_LOCAL:
        add("frameclock-capture", "error",
            "renderer %r is not local (hosted/paid "
            "render blocks)" % capture.get("renderer"),
            "capture locally", "capture")
    if int(capture.get("captured_frames", -1)) != total:
        add("frameclock-capture", "error",
            "captured_frames %s != total frames %d"
            % (capture.get("captured_frames"), total),
            "capture every frame", "capture")
    if int(capture.get("dropped_frames", 0)) != 0:
        add("frameclock-capture", "error",
            "dropped_frames %s, must be zero"
            % capture.get("dropped_frames"),
            "drop no frames", "capture")
    out = d.get("output") or {}
    if (out.get("width"), out.get("height")) != \
            (page.get("width"), page.get("height")):
        add("frameclock-capture", "error",
            "output %sx%s != page viewport %sx%s"
            % (out.get("width"), out.get("height"),
               page.get("width"), page.get("height")),
            "match the page viewport", "capture")
    if out.get("format") not in ("mp4", "webm", "mov", "gif"):
        add("frameclock-capture", "error",
            "output format %r not a local video format"
            % out.get("format"),
            "use a local video format", "capture")
    checks = {c.get("kind"): c
              for c in d.get("self_checks") or []}
    for kind in FRAMECLOCK_CHECKS:
        found = checks.get(kind)
        if found is None:
            add("frameclock-selfcheck", "error",
                "self-check %s never ran" % kind,
                "run truncated-text, occlusion and pacing",
                "selfcheck")
        elif int(found.get("unresolved", 0)) != 0:
            add("frameclock-selfcheck", "error",
                "self-check %s has %s unresolved error(s)"
                % (kind, found.get("unresolved")),
                "resolve every self-check error",
                "selfcheck")
    min_dwell = _frameclock_num(
        d.get("min_text_dwell_s", 1.2), "min_text_dwell_s")
    for text in d.get("texts") or []:
        dwell = float(text.get("end_s", 0)) \
            - float(text.get("start_s", 0))
        if dwell < min_dwell - 1e-9:
            add("frameclock-selfcheck", "error",
                "text %r on screen %.2fs, below minimum "
                "dwell %.2fs (pacing)"
                % (text.get("id"), dwell, min_dwell),
                "keep text on screen long enough",
                "selfcheck")
    snapshots = d.get("snapshots") or []
    covered = {s.get("scene") for s in snapshots}
    for scene in scenes:
        if scene.get("id") not in covered:
            add("frameclock-snapshot", "error",
                "scene %s has no snapshot on the contact "
                "sheet" % scene.get("id"),
                "snapshot every scene", "snapshot")
    for snap in snapshots:
        expect = _frameclock_hash(
            {k: snap.get(k) for k in
             ("scene", "at_s", "frame")})
        if snap.get("hash") != expect:
            add("frameclock-snapshot", "error",
                "snapshot for scene %s hash does not "
                "recompute" % snap.get("scene"),
                "ship the recomputed snapshot hash",
                "snapshot")
        if fps > 0 and snap.get("frame") is not None and \
                abs(frameclock_frame_time(d, int(snap["frame"]))
                    - float(snap.get("at_s", -1))) > 0.5 / fps:
            add("frameclock-snapshot", "error",
                "snapshot scene %s at_s %s is not frame "
                "%s on the virtual clock"
                % (snap.get("scene"), snap.get("at_s"),
                   snap.get("frame")),
                "place snapshots on the virtual clock",
                "snapshot")
    change = d.get("change")
    if change is None:
        add("frameclock-no-change", "warning",
            "no change declared; the partial re-render "
            "path is untested",
            "declare a change or accept the "
            "full-render bundle", "rerender")
    else:
        lo, hi = frameclock_rerender_span(d)
        for seg in d.get("segments") or []:
            s0 = float(seg.get("start_s", 0))
            s1 = float(seg.get("end_s", 0))
            inside = s0 >= lo - 1e-9 and s1 <= hi + 1e-9
            if seg.get("action") == "rerender" and not inside:
                add("frameclock-rerender", "error",
                    "segment %s re-renders %.2f-%.2fs "
                    "outside changed range %.2f-%.2fs "
                    "(change + padding)"
                    % (seg.get("id"), s0, s1, lo, hi),
                    "re-render only the changed range",
                    "rerender")
            if seg.get("action") == "reuse" and \
                    seg.get("hash_before") != seg.get("hash_after"):
                add("frameclock-rerender", "error",
                    "reused segment %s is not "
                    "byte-identical (hash changed)"
                    % seg.get("id"),
                    "reuse segments byte-identically",
                    "rerender")
            if seg.get("action") not in ("rerender", "reuse"):
                add("frameclock-rerender", "error",
                    "segment %s action %r unknown"
                    % (seg.get("id"), seg.get("action")),
                    "use rerender or reuse", "rerender")
    if int(d.get("dependencies", 0)) != 0:
        add("frameclock-local", "error",
            "dependencies %s declared; the page "
            "contract is zero-dependency"
            % d.get("dependencies"),
            "declare zero dependencies", "local")
    for key in ("account", "telemetry"):
        if d.get(key):
            add("frameclock-local", "error",
                "%s %r declared; no account and no usage "
                "data in the local contract"
                % (key, d.get(key)),
                "drop account and telemetry", "local")
    if d.get("encoder") not in FRAMECLOCK_LOCAL:
        add("frameclock-local", "error",
            "encoder %r is not local" % d.get("encoder"),
            "encode locally", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _frameclock_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("frameclock-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"scenes": len(scenes),
                 "frames": compiled["total_frames"],
                 "snapshots": len(snapshots),
                 "compile_hash": compiled["compile_hash"],
                 "frameclock_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("frameclock-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["frameclock_ready"] = False
        if complete:
            if rendered != compiled:
                add("frameclock-rendered-mismatch", "error",
                    "rendered frameclock compile differs "
                    "from frameclock_compile output",
                    "ship frameclock_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in FRAMECLOCK_STATUSES:
        add("frameclock-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("frameclock-output-failed", "error",
            "frameclock marked failed",
            "re-capture the frames; do not ship", "ship")
    return findings, complete, verified, facts


def _frameclock_evaluate(d):
    raw, complete, verified, facts = \
        _frameclock_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "frameclock-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "frameclock-accept-unknown-code",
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


def _frameclock_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("frameclock bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "page", "fps",
            "duration_s", "total_frames", "scenes",
            "capture", "output", "self_checks",
            "min_text_dwell_s", "texts", "snapshots",
            "change", "rerender_pad_s", "segments",
            "dependencies", "account", "telemetry",
            "encoder", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def frameclock_plan(d):
    """تخطّط بوابة frameclock: board/licence/title/
    page/fps/scenes/capture/snapshots/segments +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("frameclock", _frameclock_normalise,
                      _frameclock_evaluate, d)


frameclock_check = _gate_check_fn(
    "frameclock", "a", _frameclock_evaluate,
    "frameclock_coverage",
    doc="تتحقق من قاموس :func:`frameclock_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


frameclock_report = _gate_report_fn(
    "frameclock", frameclock_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def frameclock_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    frameclock الخاصة (الكود ثم الشدة بين قوسين)."""
    result = frameclock_check(plan)
    lines = ["frameclock: %d error(s), %d warning(s), "
             "frameclock_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["frameclock_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def frameclock_coverage():
    """ضمانات frameclock الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (صفحة HTML محلية واحدة بصمتها تعاد وبلا
    مراجع بعيدة وبلا خطوة بناء، شبكة إطارات الساعة
    الافتراضية حتمية وكل الإطارات تعاد من الإطارات
    بالثانية والمدة، كل إطار ملتقط محليًا بلا ساقط
    وحجم المخرج يطابق منفذ الصفحة، فحوص النص
    المبتور والحجب والإيقاع صفر غير محلول ومكوث
    النص كافٍ، ورقة تماس اللقطات تغطي كل مشهد
    وبصمتها تعاد، إعادة التصيير الجزئية تلمس
    المتغير وحشوه فقط والمعاد استخدامه مطابق
    بايتًا، صفر اعتمادات معلنة وبلا حساب وبلا قياس
    ومشفّر محلي)؛ تصيير المضيف المستضاف المدفوع
    وحساباته وقياسه واعتماداته
    (givemotion/givemotion، MIT كما دوّنها القلم،
    عقد فقط) تبقى خارجًا."""
    return _gate_coverage(FRAMECLOCK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in FRAMECLOCK_GUARANTEES])


def _handler(payload):
    """حكم film.frameclock على حزمة معلنة.

    بحمولة فيها title وpage بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("frameclock needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("page") is None:
            raise ValueError(
                "frameclock needs rendered, or title+page")
        bundle["rendered"] = _frameclock_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = frameclock_report(frameclock_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة صفحة واحدة بساعة افتراضية إطارًا إطارًا: صفحة HTML محلية واحدة بصمتها تعاد وبلا مراجع بعيدة وبلا خطوة بناء، وشبكة إطارات الساعة الافتراضية حتمية وكل الإطارات تعاد من الإطارات بالثانية والمدة، وكل إطار ملتقط محليًا بلا ساقط وحجم المخرج يطابق منفذ عرض الصفحة، وفحوص النص المبتور والحجب والإيقاع جرت بصفر أخطاء غير محلولة ومكوث النص كافٍ، وورقة تماس اللقطات تغطي كل مشهد وبصمتها تعاد، وإعادة التصيير الجزئية تلمس المدى المتغير وحشوه فقط والمقاطع المعاد استخدامها مطابقة بايتًا، وصفر اعتمادات معلنة وبلا حساب وبلا قياس عن بُعد ومشفّر محلي والتصيير المستضاف المدفوع يحظر، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (frameclock page clock capture selfcheck snapshot rerender local ship virtual clock frames)',
        'board{name}, licence, title, page, fps, duration_s, scenes, capture, output, self_checks, texts, snapshots, change, segments, encoder, rendered? | title+page, accepted?'),
}


def frameclock_demo_bundle():
    page = {"file": "harbour_short.html",
            "html": "<!doctype html><style>body{margin:0}"
                    ".t{font:700 90px sans-serif}</style>"
                    "<div class=t>Harbour dawn</div>",
            "width": 1080, "height": 1920}
    page["hash"] = frameclock_page_hash(page)
    scenes = [
        {"id": "hook", "start_s": 0.0, "duration_s": 4.0},
        {"id": "proof", "start_s": 4.0, "duration_s": 5.0},
        {"id": "close", "start_s": 9.0, "duration_s": 3.0}]
    snapshots = []
    for scene, at_s in (("hook", 2.0), ("proof", 6.5),
                        ("close", 10.5)):
        snap = {"scene": scene, "at_s": at_s,
                "frame": int(round(at_s * 30))}
        snap["hash"] = _frameclock_hash(
            {k: snap[k] for k in ("scene", "at_s", "frame")})
        snapshots.append(snap)
    bundle = {"board": {"name": "frameclock-harbour-demo"},
              "licence": "contract-only",
              "title": "frameclock-harbour-demo",
              "page": page, "fps": 30, "duration_s": 12.0,
              "total_frames": 360, "scenes": scenes,
              "capture": {"renderer": "headless-chrome-local",
                          "captured_frames": 360,
                          "dropped_frames": 0},
              "output": {"format": "mp4", "width": 1080,
                         "height": 1920},
              "self_checks": [{"kind": kind, "unresolved": 0}
                              for kind in FRAMECLOCK_CHECKS],
              "min_text_dwell_s": 1.2,
              "texts": [
                  {"id": "title", "start_s": 0.5, "end_s": 3.5},
                  {"id": "stat", "start_s": 4.5, "end_s": 8.5},
                  {"id": "cta", "start_s": 9.5, "end_s": 11.8}],
              "snapshots": snapshots,
              "change": {"start_s": 5.0, "end_s": 6.0},
              "rerender_pad_s": 0.5,
              "segments": [
                  {"id": "seg-a", "start_s": 0.0, "end_s": 4.5,
                   "action": "reuse",
                   "hash_before": "a" * 64,
                   "hash_after": "a" * 64},
                  {"id": "seg-b", "start_s": 4.5, "end_s": 6.5,
                   "action": "rerender",
                   "hash_before": "b" * 64,
                   "hash_after": "c" * 64},
                  {"id": "seg-c", "start_s": 6.5, "end_s": 12.0,
                   "action": "reuse",
                   "hash_before": "d" * 64,
                   "hash_after": "d" * 64}],
              "dependencies": 0, "account": None,
              "telemetry": None, "encoder": "ffmpeg"}
    compiled = _frameclock_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
