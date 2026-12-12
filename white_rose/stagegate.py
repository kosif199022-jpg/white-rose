"""
بوابة عقد خط إنتاج فيديو قصير بمراحل معتمدة
(film.stagegate).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``stagegate`` في القلم الحي: خط إنتاج كامل
من البحث إلى الجدولة في عشر مراحل مرتبة، يقف عند
كل قرار ذوق لاعتماد بشري صريح، والجدولة أخيرًا
ولا تسبق الاعتمادات. هنا تُعاد حسابات درجات
الخطافات والتوصية وخريطة النبضات وأفضل مأخذ لكل
جملة ورخصة الصوت محليًا، وتُصيَّر لوحة المراحل
محليًا. نموذج euri16/ai-skills مدروس منها
(Apache-2.0 كما دوّنها القلم في مسح الاكتشاف
run 214: مهارات وكيل قابلة لإعادة الاستخدام
تحوّله لمساعد فيديو عمودي قصير — بحث لأطروحة
وادعاءات موثقة، خطافات مسجلة موصى بواحد، سكربت
معتمد بخريطة نبضات، تحليل لقطات محلي واختيار
أفضل مأخذ لكل جملة، اقتراح مونتاج ثم تركيب
وتصيير وفحص جودة، b-roll للفجوات، موسيقى ومؤثرات
برخص معروفة، غلاف وتعليق وجدولة، مع وقوف عند كل
قرار ذوق لاعتماد بشري ومعرفة مشروع على القرص؛
عقد فقط، مهارات المضيف ومولّداته ومحرّراته
ومجدوله خارجًا) — لا كود ولا نص مضمّن، ولا
يُدّعى أن المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث stagegate وclipchat وseamstack في white_rose
لم يجد شيئًا): ``film.clipgrid`` تختار شورتات من
مصدر طويل وتخططها، و``film.shortpack`` مجلد
استوديو واحد وخطافاته تُسجَّل هناك، و``film.retake``
تختار أفضل نسخة لكل كلمة صوتيًا؛ stagegate تحكم
على خط الإنتاج كله من البحث إلى الجدولة: ترتيب
مراحل واعتمادات ذوق وخطافات مسجلة وخريطة نبضات
تبلط المدة وأفضل مأخذ لكل جملة وصوت مرخّص.

- :func:`stagegate_hook_score` درجة خطاف موزونة.
- :func:`stagegate_best_take` أفضل مأخذ مدقق.
- :func:`stagegate_compile` تجميع الخط وحكمه.
- :func:`stagegate_png_bytes` لوحة المراحل.
- :func:`stagegate_svg_text` ملخص SVG.
- :func:`stagegate_manifest_text` بيان الخط.
- :func:`stagegate_export_json_text` تصدير JSON.
- :func:`stagegate_export_csv_text` تصدير CSV.
البوابة ``stagegate_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, duration_s,
stages, hooks, beats, sentences, audio, policy,
width, height, rendered, status, accepted} بتسع
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك (طيّ تدقيق 210). تحذير
واحد خاص بالوردة: فوز الخطاف الموصى به بهامش أقل
من نقطتين عن الوصيف يجعل قرار الذوق متقاربًا
فيحذّر (القلم لا تحذير عنده؛ موثّق، ولا يغيّر
حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف euri16/ai-skills (Apache-2.0 كما
دوّنها القلم، عقد فقط) ومهاراته ومولّداته
ومحرّراته ومجدوله يبقون خارجًا؛ البوابة تحسب
وتصيّر وتحكم هنا محليًا.
"""

import csv
import hashlib
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.stagegate"

# عشر مراحل بترتيب خط الإنتاج؛ ست منها قرار ذوق
# لا تمر بلا اعتماد بشري صريح.
STAGEGATE_STAGES = ("research", "hook", "script",
                    "footage", "edit", "broll", "sound",
                    "cover", "caption", "schedule")
STAGEGATE_TASTE = ("hook", "script", "edit", "cover",
                   "caption", "schedule")
STAGEGATE_HOOK_WEIGHTS = {"curiosity": 0.4, "clarity": 0.35,
                          "promise": 0.25}
STAGEGATE_AUDIO_OK = ("CC0", "CC BY", "CC BY-SA",
                      "Pixabay", "own")
STAGEGATE_GUARANTEES = (
    ("declared", "title, duration and contract-only "
     "licence declared; a claimed non-contract licence "
     "blocks"),
    ("stages", "all ten stages present in pipeline order, "
     "each done with a hashed artifact, none done before "
     "its predecessor"),
    ("approval", "every taste stage (hook/script/edit/"
     "cover/caption/schedule) carries explicit human "
     "approval; schedule is last and needs all prior "
     "approvals"),
    ("hooks", "at least five hooks scored on curiosity/"
     "clarity/promise, weighted total recomputed, the "
     "recommended hook is the true argmax"),
    ("beats", "the beat map tiles the duration exactly, "
     "each beat names its sentence, first beat is the "
     "hook beat inside 3s"),
    ("takes", "each sentence's chosen take is the best "
     "scored audited cut (in<out inside the source)"),
    ("audio", "music/SFX licence is known (CC0/CC BY/"
     "CC BY-SA/Pixabay/own), attribution present when "
     "the licence demands it, bed on whole bars"),
    ("rendered", "the stage board is really rendered "
     "locally and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
STAGEGATE_STATUSES = ("completed", "failed")
STAGEGATE_MAX_ITEMS = 65536
STAGEGATE_HOOK_MARGIN = 2.0

_stagegate_num = _gate_num_finite_named
_stagegate_hash = _gate_hash


def stagegate_hook_score(hook):
    """مجموع خطاف موزون معاد حسابه من أجزائه الثلاثة."""
    if not isinstance(hook, dict):
        raise ValueError("hook must be a dict")
    parts = []
    for key, weight in STAGEGATE_HOOK_WEIGHTS.items():
        value = _stagegate_num(hook.get(key), key)
        if not 0 <= value <= 100:
            raise ValueError(key + " out of 0..100")
        parts.append(weight * value)
    return round(sum(parts), 6)


def stagegate_best_take(sentence):
    """أفضل مأخذ مدقق لجملة واحدة، أو مشكلاته."""
    if not isinstance(sentence, dict):
        raise ValueError("sentence must be a dict")
    source = _stagegate_num(sentence.get("source_s"),
                            "source_s")
    takes = sentence.get("takes")
    if not isinstance(takes, list) or not takes:
        return None, ["no-takes"]
    audited, problems = [], []
    for take in takes:
        if not isinstance(take, dict):
            problems.append("bad-take")
            continue
        try:
            start = _stagegate_num(take.get("in_s"), "in_s")
            end = _stagegate_num(take.get("out_s"), "out_s")
            score = _stagegate_num(take.get("score"), "score")
        except (ValueError, TypeError):
            problems.append("bad-take")
            continue
        if start < 0 or end > source or end <= start \
                or not 0 <= score <= 100:
            problems.append("unaudited-cut")
            continue
        audited.append({"id": str(take.get("id") or ""),
                        "in_s": round(start, 6),
                        "out_s": round(end, 6),
                        "score": round(score, 6)})
    if not audited:
        return None, problems or ["no-valid-take"]
    # الأعلى درجة؛ عند التعادل الأبكر دخولًا.
    best = sorted(audited,
                  key=lambda r: (-r["score"], r["in_s"]))[0]
    return best, problems


def _stagegate_stage_rows(stages):
    rows, problems = [], []
    for stage in stages:
        if not isinstance(stage, dict):
            problems.append("bad-stage")
            continue
        artifact = str(stage.get("artifact") or "")
        rows.append({
            "stage": str(stage.get("stage") or ""),
            "done": bool(stage.get("done")),
            "approved": bool(stage.get("approved")),
            "artifact_sha256": hashlib.sha256(
                artifact.encode("utf-8")).hexdigest()
            if artifact else None})
    if [r["stage"] for r in rows] != list(STAGEGATE_STAGES):
        problems.append("stage-order")
    by_name = {r["stage"]: r for r in rows}
    approvals = []
    for index, name in enumerate(STAGEGATE_STAGES):
        row = by_name.get(name)
        if row is None or not row["done"]:
            continue
        if not row["artifact_sha256"]:
            problems.append(name + "-no-artifact")
        if index and not by_name.get(
                STAGEGATE_STAGES[index - 1], {}).get("done"):
            problems.append(name + "-before-predecessor")
        if name in STAGEGATE_TASTE and not row["approved"]:
            approvals.append(name + "-not-approved")
    schedule = by_name.get("schedule", {})
    if schedule.get("done") and any(
            not by_name.get(n, {}).get("approved")
            for n in STAGEGATE_TASTE if n != "schedule"):
        approvals.append("schedule-before-approvals")
    return rows, problems, approvals


def _stagegate_hook_rows(hooks, min_hooks):
    rows, problems = [], []
    for hook in hooks or []:
        try:
            score = stagegate_hook_score(hook)
        except (ValueError, TypeError):
            problems.append("bad-hook")
            continue
        rows.append({
            "id": str(hook.get("id") or ""),
            "text": str(hook.get("text") or "").strip(),
            "score": score,
            "recommended": bool(hook.get("recommended"))})
    if len(rows) < min_hooks:
        problems.append("too-few-hooks")
    best = max(rows, key=lambda r: r["score"], default=None)
    picked = [r for r in rows if r["recommended"]]
    if len(picked) != 1:
        problems.append("recommendation-count")
    elif best and picked[0]["id"] != best["id"]:
        problems.append("recommended-not-argmax")
    if any(not r["text"] for r in rows):
        problems.append("empty-hook")
    return rows, problems, best


def _stagegate_beat_rows(beats, duration):
    rows, problems, cursor = [], [], 0.0
    for beat in beats or []:
        if not isinstance(beat, dict):
            problems.append("bad-beat")
            continue
        try:
            start = _stagegate_num(beat.get("start_s"),
                                   "start_s")
            end = _stagegate_num(beat.get("end_s"), "end_s")
        except (ValueError, TypeError):
            problems.append("bad-beat")
            continue
        if abs(start - cursor) > 1e-6 or end <= start:
            problems.append("beats-do-not-tile")
        cursor = end
        rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "sentence": str(beat.get("sentence") or ""),
            "kind": str(beat.get("kind") or "body")})
    if not rows or abs(cursor - duration) > 1e-6:
        problems.append("beats-do-not-tile")
    if rows and (rows[0]["kind"] != "hook"
                 or rows[0]["end_s"] > 3.0):
        problems.append("hook-beat-late")
    if any(not r["sentence"] for r in rows):
        problems.append("beat-no-sentence")
    return rows, problems


def _stagegate_take_rows(sentences):
    rows, problems = [], []
    for sentence in sentences or []:
        best, found = stagegate_best_take(sentence)
        problems.extend(found)
        chosen = str(sentence.get("chosen") or "") \
            if isinstance(sentence, dict) else ""
        if best is None:
            continue
        if chosen != best["id"]:
            problems.append("chosen-not-best")
        rows.append({
            "sentence": str(sentence.get("id") or ""),
            "chosen": chosen, "best": best["id"],
            "score": best["score"],
            "in_s": best["in_s"], "out_s": best["out_s"]})
    if not rows:
        problems.append("no-sentences")
    return rows, problems


def _stagegate_audio_row(audio):
    declared = audio if isinstance(audio, dict) else {}
    licence = str(declared.get("licence") or "")
    problems = []
    if licence not in STAGEGATE_AUDIO_OK:
        problems.append("unknown-audio-licence")
    if licence in ("CC BY", "CC BY-SA") and not str(
            declared.get("attribution") or "").strip():
        problems.append("attribution-missing")
    bars = declared.get("bars")
    if bars is not None:
        try:
            count = _stagegate_num(bars, "bars")
            if count != int(count) or count < 1:
                problems.append("bed-not-whole-bars")
        except (ValueError, TypeError):
            problems.append("bed-not-whole-bars")
    row = {"licence": licence,
           "attribution": str(declared.get("attribution")
                              or ""),
           "bars": bars}
    return row, problems


def stagegate_compile(title, duration_s, stages,
                      hooks=None, beats=None,
                      sentences=None, audio=None,
                      policy=None, width=540, height=960):
    """تجميع خط الإنتاج: ترتيب مراحل واعتمادات،
    أقصى خطاف، تبلط نبضات، أفضل مآخذ، رخصة صوت.
    يعيد التجميع المبصوم الذي تعيد البوابة اشتقاقه
    حرفيًا."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    duration = _stagegate_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    if not isinstance(stages, list) or not stages:
        raise ValueError("stages must be a non-empty list")
    if len(stages) > STAGEGATE_MAX_ITEMS:
        raise ValueError("too many stages")
    declared_policy = policy if isinstance(policy, dict) \
        else {}
    min_hooks = int(_stagegate_num(
        declared_policy.get("min_hooks", 5), "min_hooks"))
    width = int(_stagegate_num(width, "width"))
    height = int(_stagegate_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")

    stage_rows, stage_problems, approval_problems = \
        _stagegate_stage_rows(stages)
    hook_rows, hook_problems, best_hook = \
        _stagegate_hook_rows(hooks, min_hooks)
    beat_rows, beat_problems = _stagegate_beat_rows(
        beats, duration)
    take_rows, take_problems = _stagegate_take_rows(sentences)
    audio_row, audio_problems = _stagegate_audio_row(audio)

    problems = {
        "stage": sorted(set(stage_problems)),
        "approval": sorted(set(approval_problems)),
        "hooks": sorted(set(hook_problems)),
        "beats": sorted(set(beat_problems)),
        "takes": sorted(set(take_problems)),
        "audio": sorted(set(audio_problems))}
    done = sum(1 for r in stage_rows if r["done"])
    stats = {
        "stages": len(stage_rows), "done": done,
        "hooks": len(hook_rows),
        "best_hook": best_hook["id"] if best_hook else None,
        "best_hook_score": best_hook["score"]
        if best_hook else None,
        "beats": len(beat_rows),
        "sentences": len(take_rows),
        "problems": problems,
        "ship_ready": done == len(STAGEGATE_STAGES)
        and not any(problems.values())}
    body = {"kind": "stagegate-compile",
            "title": str(title),
            "duration_s": round(duration, 6),
            "width": width, "height": height,
            "policy": {"min_hooks": min_hooks},
            "stages": stage_rows, "hooks": hook_rows,
            "beats": beat_rows, "takes": take_rows,
            "audio": audio_row, "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        stagegate_png_bytes(title, duration_s, stages, hooks,
                            beats, sentences, audio, policy,
                            width, height,
                            _compiled=body)).hexdigest()
    body["sha256"] = _stagegate_hash(body)
    return body


def stagegate_png_bytes(title, duration_s, stages,
                        hooks=None, beats=None,
                        sentences=None, audio=None,
                        policy=None, width=540, height=960,
                        _compiled=None):
    """تصيير لوحة المراحل: الخط واعتماداته ودرجات
    الخطافات وخريطة النبضات. بكسلات حقيقية محليًا."""
    from PIL import Image, ImageDraw
    body = _compiled or stagegate_compile(
        title, duration_s, stages, hooks, beats, sentences,
        audio, policy, width, height)
    img = Image.new("RGB", (720, 900), (16, 16, 20))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "stagegate %s" % body["title"],
              fill=(255, 255, 255))
    for i, row in enumerate(body["stages"]):
        y = 48 + i * 34
        colour = (64, 140, 110) if row["done"] \
            else (90, 90, 100)
        draw.rectangle([20, y, 340, y + 28], fill=colour,
                       outline=(240, 240, 240))
        draw.text((28, y + 7),
                   "%d %s%s" % (i + 1, row["stage"],
                                " approved"
                                if row["approved"] else ""),
                   fill=(255, 255, 255))
    for i, hook in enumerate(body["hooks"][:10]):
        y = 48 + i * 34
        draw.rectangle([380, y, 380 + int(hook["score"] * 3),
                        y + 28], fill=(64, 96, 160),
                       outline=(255, 220, 120)
                       if hook["recommended"]
                       else (240, 240, 240))
        draw.text((388, y + 7),
                   "%s %.1f" % (hook["id"], hook["score"]),
                   fill=(255, 255, 255))
    total = max(body["duration_s"], 1e-9)
    for beat in body["beats"]:
        x0 = 20 + int(680 * beat["start_s"] / total)
        x1 = 20 + int(680 * beat["end_s"] / total)
        draw.rectangle([x0, 430, max(x1 - 2, x0 + 2), 480],
                       fill=(200, 120, 60)
                       if beat["kind"] == "hook"
                       else (64, 96, 160),
                       outline=(240, 240, 240))
        draw.text((x0 + 4, 448), beat["sentence"][:8],
                  fill=(255, 255, 255))
    for i, take in enumerate(body["takes"][:8]):
        draw.text((20, 510 + i * 26),
                   "%s take %s score %.1f %.1f-%.1fs"
                   % (take["sentence"], take["best"],
                      take["score"], take["in_s"],
                      take["out_s"]),
                   fill=(160, 255, 200))
    st = body["stats"]
    draw.text((20, 740),
              "done %d/%d best hook %s %.1f audio %s"
              % (st["done"], st["stages"], st["best_hook"],
                 st["best_hook_score"] or 0,
                 body["audio"]["licence"]),
              fill=(255, 220, 120))
    draw.text((20, 770), "ship_ready %s" % st["ship_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _stagegate_args(d):
    return (d.get("title"), d.get("duration_s"),
            d.get("stages"), d.get("hooks"), d.get("beats"),
            d.get("sentences"), d.get("audio"),
            d.get("policy"), d.get("width", 540),
            d.get("height", 960))


def stagegate_svg_text(title, duration_s, stages,
                       hooks=None, beats=None,
                       sentences=None, audio=None,
                       policy=None, **kw):
    proof = stagegate_compile(title, duration_s, stages,
                              hooks, beats, sentences,
                              audio, policy, **kw)
    st = proof["stats"]
    bars = []
    for i, hook in enumerate(proof["hooks"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="#4060a0"/><text x="20" y="%d" '
            'font-size="13">%s score %.1f</text>'
            % (30 + i * 30, int(hook["score"] * 4),
               44 + i * 30, hook["id"], hook["score"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">done %d ship %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), st["done"],
               st["ship_ready"]))


def stagegate_manifest_text(title, duration_s, stages,
                            hooks=None, beats=None,
                            sentences=None, audio=None,
                            policy=None, **kw):
    proof = stagegate_compile(title, duration_s, stages,
                              hooks, beats, sentences,
                              audio, policy, **kw)
    st = proof["stats"]
    lines = ["stagegate %s" % title,
             "duration %.3fs done %d/%d hooks %d beats %d"
             % (proof["duration_s"], st["done"],
                st["stages"], st["hooks"], st["beats"])]
    for row in proof["stages"]:
        lines.append("stage %s done %s approved %s"
                     % (row["stage"], row["done"],
                        row["approved"]))
    lines.append("best hook %s %.1f audio %s ship %s "
                 "render %s sha256 %s"
                 % (st["best_hook"], st["best_hook_score"] or 0,
                    proof["audio"]["licence"],
                    st["ship_ready"], proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def stagegate_export_json_text(title, duration_s, stages,
                               hooks=None, beats=None,
                               sentences=None, audio=None,
                               policy=None, **kw):
    return json.dumps(stagegate_compile(
        title, duration_s, stages, hooks, beats, sentences,
        audio, policy, **kw), indent=2, sort_keys=True) + "\n"


def stagegate_export_csv_text(title, duration_s, stages,
                              hooks=None, beats=None,
                              sentences=None, audio=None,
                              policy=None, **kw):
    proof = stagegate_compile(title, duration_s, stages,
                              hooks, beats, sentences,
                              audio, policy, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["stage", "done", "approved",
                     "artifact_sha256"])
    for row in proof["stages"]:
        writer.writerow([row["stage"], row["done"],
                         row["approved"],
                         row["artifact_sha256"]])
    return buf.getvalue()


def _stagegate_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("stagegate-invalid-input", "error",
            "stagegate bundle must be a dict",
            "declare a stagegate bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("stagegate-board-undeclared", "error",
            "stagegate name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("stagegate-licence", "error",
            "licence %r is not contract-only "
            "(euri16/ai-skills, Apache-2.0; staged short-"
            "video pipeline, scored hooks, beat map, best "
            "take, licensed audio, human taste approvals; "
            "house pattern contract-only, host skills "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = stagegate_compile(*_stagegate_args(d))
    except (ValueError, TypeError) as exc:
        add("stagegate-invalid-input", "error", str(exc),
            "declare stages/hooks the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"done": st["done"], "stages": st["stages"],
                 "hooks": st["hooks"],
                 "best_hook": st["best_hook"],
                 "best_hook_score": st["best_hook_score"],
                 "beats": st["beats"],
                 "sentences": st["sentences"],
                 "ship_ready": st["ship_ready"]}
        labels = {
            "stage": ("stagegate-stages",
                      "run all ten stages in order, each "
                      "with a hashed artifact"),
            "approval": ("stagegate-approval",
                         "a human approves every taste "
                         "stage; schedule last"),
            "hooks": ("stagegate-hooks",
                      "score >=5 hooks; recommend the "
                      "true argmax"),
            "beats": ("stagegate-beats",
                      "tile the duration; hook beat "
                      "first inside 3s"),
            "takes": ("stagegate-takes",
                      "choose the best audited take of "
                      "each sentence"),
            "audio": ("stagegate-audio",
                      "known audio licence, attribution "
                      "when demanded, whole-bar bed")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key if key in
                    ("stages", "approval", "hooks",
                     "beats", "takes", "audio") else key)
        if st["done"] < len(STAGEGATE_STAGES):
            add("stagegate-incomplete", "error",
                "only %d/%d stages done"
                % (st["done"], len(STAGEGATE_STAGES)),
                "finish every stage before shipping",
                "stages")
        scores = sorted((h["score"] for h in proof["hooks"]),
                        reverse=True)
        if len(scores) > 1 and scores[0] - scores[1] \
                < STAGEGATE_HOOK_MARGIN:
            add("stagegate-hook-margin", "warning",
                "best hook wins by only %.2f points"
                % (scores[0] - scores[1],),
                "review the runner-up hook before "
                "locking the taste decision", "hooks")
        if complete:
            if rendered != proof:
                add("stagegate-rendered-mismatch", "error",
                    "rendered stagegate compile differs "
                    "from stagegate_compile output",
                    "ship stagegate_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in STAGEGATE_STATUSES:
        add("stagegate-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("stagegate-output-failed", "error",
            "stagegate marked failed",
            "recompile the pipeline; do not ship")
    return findings, complete, verified, facts


def _stagegate_evaluate(d):
    raw, complete, verified, facts = \
        _stagegate_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "stagegate-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding "
                                     "without a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "stagegate-accept-unknown-code",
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


def _stagegate_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("stagegate bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "duration_s",
            "stages", "hooks", "beats", "sentences",
            "audio", "policy")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def stagegate_plan(d):
    """تخطّط بوابة stagegate: board/licence/title/
    duration_s/stages/hooks/beats/sentences/audio/policy
    + width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("stagegate", _stagegate_normalise,
                      _stagegate_evaluate, d)


stagegate_check = _gate_check_fn(
    "stagegate", "a", _stagegate_evaluate,
    "stagegate_coverage",
    doc="تتحقق من قاموس :func:`stagegate_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


stagegate_report = _gate_report_fn(
    "stagegate", stagegate_check,
    doc="نتيجة البوابة + عدّات لكل كود لخط إنتاج واحد.")


def stagegate_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة stagegate
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = stagegate_check(plan)
    lines = ["stagegate: %d error(s), %d warning(s), "
             "stagegate_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["stagegate_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def stagegate_coverage():
    """ضمانات stagegate التسع، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (ترتيب عشر مراحل واعتمادات ذوق والجدولة أخيرًا،
    خطافات موزونة وتوصية هي الأقصى الحقيقي، خريطة
    نبضات تبلط المدة ونبضة خطاف داخل 3 ثوانٍ، أفضل
    مأخذ مدقق لكل جملة، رخصة صوت معروفة ونسب عند
    الطلب وسرير على مقاييس كاملة)؛ مهارات المضيف
    ومولّداته ومحرّراته ومجدوله (Apache-2.0 كما
    دوّنها القلم، عقد فقط) يبقون خارجًا."""
    return _gate_coverage(STAGEGATE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in STAGEGATE_GUARANTEES])


def _handler(payload):
    """حكم film.stagegate على حزمة معلنة.

    بحمولة فيها title وduration_s وstages بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("stagegate needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("duration_s") is None \
                or bundle.get("stages") is None:
            raise ValueError(
                "stagegate needs rendered, or "
                "title+duration_s+stages")
        bundle["rendered"] = stagegate_compile(
            bundle["title"], bundle["duration_s"],
            bundle["stages"], bundle.get("hooks"),
            bundle.get("beats"), bundle.get("sentences"),
            bundle.get("audio"), bundle.get("policy"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = stagegate_report(stagegate_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد خط إنتاج فيديو قصير محليًا: عشر مراحل بترتيب خط الإنتاج كل منجزة بأثر مبصوم ولا مرحلة قبل سابقتها، وكل مرحلة ذوق (خطاف وسكربت ومونتاج وغلاف وتعليق وجدولة) باعتماد بشري صريح والجدولة أخيرًا وتحتاج كل الاعتمادات قبلها، وخمسة خطافات على الأقل مسجلة فضول ووضوح ووعد بمجموع موزون معاد حسابه والموصى به هو الأقصى الحقيقي، وخريطة نبضات تبلط المدة تمامًا وكل نبضة تسمي جملتها وأولها نبضة الخطاف داخل 3 ثوانٍ، ومأخذ كل جملة المختار هو الأفضل درجة بين القصات المدققة داخل المصدر، ورخصة موسيقى ومؤثرات معروفة ونسب حاضر عند طلب الرخصة وسرير على مقاييس كاملة، ولوحة المراحل مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (stagegate ai-skills staged pipeline taste approval hooks beat map best take licensed audio schedule ship auditable)',
        'board{name}, licence, title, duration_s, stages, hooks?, beats?, sentences?, audio?, policy?, width?, height?, rendered? | title+duration_s+stages, accepted?'),
}
