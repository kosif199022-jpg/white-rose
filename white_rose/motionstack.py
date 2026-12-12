"""
بوابة عقد اختيار مكدّس الحركة (film.motionstack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``motionstack`` في القلم الحي: الحركة قرار
مكدّس لا إحساس — كل مهمة تعلن هدفًا ووظيفة حركة
ومكدّسها يساوي التوصية المحسوبة (مكاني إلى threejs،
تفاعلي إلى rive، فيديو/ gif مصيّر إلى remotion،
كوريغرافيا تمرير إلى gsap، حلقة محمولة إلى lottie،
حالة واجهة منتج إلى motion)، ورموز توقيت مرتبة
micro<standard<emphasis وتخفيف cubic-bezier صالح
وتدرّج محدود، وسلوك حركة مخفّضة معلن يكرّم
prefers-reduced-motion ولا يطول عن القياسي، وكتالوج
كل مكدّس مستخدم فيه مدخل يربط مصدره الأساسي بنبضة
مؤرخة طازجة (180 يومًا على الأكثر)، ومهارات مثبّتة
ممسوحة ومبصومة ولا تُثبّت إلا لمهمة معلنة وأحكامها
معلنة، وتدقيق حركة ويب يغطي animation وtransition
وscroll وhover وreduced-motion وperformance، ومتوسط
روبرك 4 على الأقل بلا محور تحت 3 والتقاط مبصوم لكل
مهمة ومجسّات تطابق المكدّس. نموذج
frankxai/awesome-motion-design-agent-skills مدروس
منها (CC0-1.0 موثقة ببحث ويب 2026-12-12 كما دوّنها
القلم؛ خمس مهارات SKILL.md قابلة للتثبيت فوق كتالوج
منسّق GSAP وMotion وRemotion وRive وLottie وThree.js
كل مدخل فيه يربط مصدره الأساسي بنبضة مؤرخة، وحزم
الطرف الثالث تُمسح قبل أن تصل ملفًا حيًا؛ عقد فقط،
مضيفو الوكلاء وأوقات التشغيل والمتصفحات والمُصيِّرون
خارجًا) — لا كود ولا نص مضمّن، ولا يُدّعى أن المضيف
أو أوقات تشغيله شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛ بحث
motionstack وawesome-motion في white_rose لم يجد
شيئًا): ``film.motionpack`` طبقات قابلة للتحرير
ومصفوفة تسليم، و``film.springseq`` كوريغرافيا
نوابض؛ لا شيء قبلها ربط توصية هدف-إلى-مكدّس محسوبة
وكتالوج مصدر أساسي مؤرخ ومسحًا قبل التثبيت ورموز
توقيت وتدقيقًا وروبرك في بوابة واحدة.

- :func:`motionstack_recommend` المكدّس المحسوب لهدف.
- :func:`motionstack_ease` قيمة تخفيف cubic-bezier.
- :func:`motionstack_compile` تجميع العقد. -
:func:`motionstack_at` حالة مهمة عند تقدّم. -
:func:`motionstack_png_bytes` ورقة مهام PNG. -
:func:`motionstack_svg_text` أشرطة مهام SVG. -
:func:`motionstack_chapters_text` فصول المهام. -
:func:`motionstack_manifest_text` بيان المكدّس. -
:func:`motionstack_export_json_text` تصدير JSON. -
:func:`motionstack_export_csv_text` تصدير CSV. -
البوابة ``motionstack_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, jobs, tokens,
catalog, skills, audit, rubric, as_of, captures,
probes, rendered, status, accepted} بثماني ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك (تدقيق القلم 198)، ومساعد
العدد المحدود مربوط بالمشترك (تدقيق القلم 180).

تدقيق القلم 204 (طيّ 36 تعريف مساعد بوابة متطابق
البايتات داخل film_check.py في 10 أجسام _gate_*
مشتركة): الوردة لا ملف film_check فيها، وأسلاك
بواباتها مطوية أصلًا بمصانع gate_report (تدقيقات
186/192/198 وما قبلها)، ومساعداتها الخاصة لكل وحدة
ليست متطابقة البايتات (تحقّق 2026-12-12: _*_num
‏36 تعريفًا في 35 صيغة، _*_sha ‏11 في 6، _*_hash
‏11 في 11) — فلا مكافئ يُطوى هنا بلا تغيير، وموثّق
بلا قدرة جديدة للتدقيق.

حد صريح: مضيف
frankxai/awesome-motion-design-agent-skills
(CC0-1.0 كما دوّنها القلم، عقد فقط) ومضيفو وكلائه
وأوقات تشغيله ومتصفحاته ومُصيِّروه يبقون خارجًا؛
البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json
import math
from datetime import date

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named

CAPABILITY = "film.motionstack"

MOTIONSTACK_GUARANTEES = (
    ("declared", "title and contract-only licence declared; a "
     "claimed non-contract licence blocks"),
    ("stack", "every job declares target and motion job, and "
     "its stack equals the computed recommendation"),
    ("tokens", "timing tokens ordered micro<standard<emphasis, "
     "easing is a valid cubic-bezier, stagger bounded"),
    ("reduced", "reduced-motion behaviour declared, honours "
     "prefers-reduced-motion, never longer than standard"),
    ("catalog", "every used stack has a catalog entry linking "
     "its primary source with a fresh dated pulse"),
    ("skills", "installed skills are scanned, hashed, "
     "installed only for a declared job, verdicts declared"),
    ("audit", "web-motion audit covers animation, transition, "
     "scroll, hover, reduced-motion and performance"),
    ("ship", "rubric average >= 4 with no axis under 3, "
     "hashed capture per job, probes match the stack"))
MOTIONSTACK_TARGETS = ("product-ui", "landing-page",
                       "social-video", "gif", "prototype",
                       "embedded-asset")
MOTIONSTACK_JOBS = ("guide-attention", "explain-state",
                    "delight", "teach-concept", "express-brand")
MOTIONSTACK_STACKS = ("motion", "gsap", "remotion", "rive",
                      "lottie", "threejs")
MOTIONSTACK_AUDIT = ("animation", "transition", "scroll",
                     "hover", "reduced-motion", "performance")
MOTIONSTACK_RUBRIC = ("timing", "easing", "choreography",
                      "reduced-motion", "performance")
MOTIONSTACK_STATUSES = ("completed", "failed")
MOTIONSTACK_MAX_ITEMS = 65536
MOTIONSTACK_PULSE_MAX_DAYS = 180




_motionstack_num = _gate_num_finite_named


def _motionstack_sha(v):
    return isinstance(v, str) and len(v) == 64 and all(
        c in "0123456789abcdef" for c in v.lower())


def _motionstack_hash(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True, separators=(",", ":"),
        default=str).encode()).hexdigest()


def motionstack_recommend(target, interactive=False,
                          spatial=False, scroll=False):
    """Computed stack for a motion target: spatial work goes
    to threejs, interactive state machines to rive, rendered
    video/gif to remotion, scroll choreography to gsap,
    portable loops to lottie, product UI state to motion."""
    if target not in MOTIONSTACK_TARGETS:
        raise ValueError("unknown motion target %r" % (target,))
    if spatial:
        return "threejs"
    if interactive:
        return "rive"
    if target in ("social-video", "gif"):
        return "remotion"
    if scroll or target == "landing-page":
        return "gsap"
    if target == "embedded-asset":
        return "lottie"
    return "motion"


def motionstack_ease(bezier, progress):
    """Cubic-bezier easing value at *progress* (Newton solve
    of x(t), then y(t)); progress outside 0..1 is refused."""
    x1, y1, x2, y2 = [_motionstack_num(v, "bezier") for v in bezier]
    p = _motionstack_num(progress, "progress")
    if not 0 <= p <= 1:
        raise ValueError("progress %r outside 0..1" % (p,))
    if p in (0.0, 1.0):
        return p
    t = p
    for _ in range(32):
        mt = 1 - t
        x = 3 * mt * mt * t * x1 + 3 * mt * t * t * x2 + t ** 3
        dx = (3 * mt * mt * x1 + 6 * mt * t * (x2 - x1)
              + 3 * t * t * (1 - x2))
        if abs(x - p) < 1e-9 or dx == 0:
            break
        t -= (x - p) / dx
        t = min(max(t, 0.0), 1.0)
    mt = 1 - t
    return round(3 * mt * mt * t * y1 + 3 * mt * t * t * y2
                 + t ** 3, 6)


def motionstack_compile(title, jobs, tokens, catalog, skills,
                        audit, rubric, as_of=None,
                        captures=None, probes=None):
    """Compile a motion-stack contract. Raises ValueError on
    malformed shapes; semantic violations land in ``stats``."""
    if not str(title or "").strip():
        raise ValueError("motionstack title required")
    for name, v in (("jobs", jobs), ("catalog", catalog),
                    ("skills", skills), ("audit", audit),
                    ("captures", captures), ("probes", probes)):
        if v is not None and not isinstance(v, list):
            raise ValueError("motionstack %s must be a list"
                             % name)
        if isinstance(v, list) and len(v) > MOTIONSTACK_MAX_ITEMS:
            raise ValueError("motionstack %s too large" % name)
    try:
        as_of_d = date.fromisoformat(str(as_of))
    except Exception:
        as_of_d = None
    job_rows, bad_jobs, wrong_stack, job_ids = [], [], [], set()
    used_stacks = set()
    for j in jobs or []:
        if not isinstance(j, dict) \
                or not str(j.get("id") or "").strip() \
                or j["id"] in job_ids \
                or j.get("target") not in MOTIONSTACK_TARGETS \
                or j.get("job") not in MOTIONSTACK_JOBS \
                or j.get("stack") not in MOTIONSTACK_STACKS:
            bad_jobs.append(str(j.get("id"))
                            if isinstance(j, dict) else repr(j))
            continue
        job_ids.add(j["id"])
        want = motionstack_recommend(
            j["target"], bool(j.get("interactive")),
            bool(j.get("spatial")), bool(j.get("scroll")))
        if j["stack"] != want:
            wrong_stack.append("%s:%s!=%s"
                               % (j["id"], j["stack"], want))
        if not str(j.get("rationale") or "").strip():
            bad_jobs.append(j["id"] + ":no-rationale")
        used_stacks.add(j["stack"])
        job_rows.append({
            "id": j["id"], "target": j["target"],
            "job": j["job"], "stack": j["stack"],
            "recommended": want,
            "interactive": bool(j.get("interactive")),
            "spatial": bool(j.get("spatial")),
            "scroll": bool(j.get("scroll")),
            "rationale": str(j.get("rationale") or "")})
    tok = tokens if isinstance(tokens, dict) else {}
    bad_tokens, timing, bezier = [], {}, []
    try:
        timing = {k: _motionstack_num(tok.get(k + "_ms"), k)
                  for k in ("micro", "standard", "emphasis")}
        stagger = _motionstack_num(tok.get("stagger_ms"), "stagger")
        bezier = [_motionstack_num(v, "bezier")
                  for v in tok.get("easing_bezier") or []]
    except Exception:
        stagger = 0
        bad_tokens.append("tokens")
    if timing and not (0 < timing["micro"] <= 200
                       < timing["standard"] <= 600
                       < timing["emphasis"] <= 1500
                       and timing["micro"] < timing["standard"]
                       < timing["emphasis"]):
        bad_tokens.append("timing-order")
    if len(bezier) != 4 or not (0 <= bezier[0] <= 1
                                and 0 <= bezier[2] <= 1
                                and -0.5 <= bezier[1] <= 1.5
                                and -0.5 <= bezier[3] <= 1.5):
        bad_tokens.append("easing-bezier")
    if not 0 <= stagger <= 120:
        bad_tokens.append("stagger")
    red = tok.get("reduced_motion") \
        if isinstance(tok.get("reduced_motion"), dict) else {}
    bad_reduced = []
    try:
        red_ms = _motionstack_num(red.get("max_ms"), "reduced max_ms")
    except Exception:
        red_ms = -1
    if red.get("mode") not in ("static", "crossfade") \
            or red.get("honours_prefers") is not True \
            or red_ms < 0 \
            or (timing and red_ms > timing["standard"]):
        bad_reduced.append("reduced-motion")
    cat_rows, bad_catalog, stale_pulse, covered = [], [], [], set()
    seen_cat = set()
    for c in catalog or []:
        if not isinstance(c, dict) \
                or not str(c.get("name") or "").strip() \
                or c["name"] in seen_cat \
                or c.get("stack") not in MOTIONSTACK_STACKS \
                or not str(c.get("source_url") or "") \
                .startswith("https://") \
                or not str(c.get("licence") or "").strip():
            bad_catalog.append(str(c.get("name"))
                               if isinstance(c, dict)
                               else repr(c))
            continue
        seen_cat.add(c["name"])
        try:
            pulse = date.fromisoformat(str(c.get("pulse_date")))
        except Exception:
            pulse = None
            bad_catalog.append(c["name"] + ":pulse-date")
        if pulse is not None and as_of_d is not None:
            age = (as_of_d - pulse).days
            if age < 0 or age > MOTIONSTACK_PULSE_MAX_DAYS:
                stale_pulse.append(c["name"])
        covered.add(c["stack"])
        cat_rows.append({"name": c["name"], "stack": c["stack"],
                         "source_url": c["source_url"],
                         "pulse_date": c.get("pulse_date"),
                         "licence": c["licence"]})
    uncovered = sorted(used_stacks - covered)
    skill_rows, bad_skills, warn_skills = [], [], []
    for s in skills or []:
        if not isinstance(s, dict) \
                or not str(s.get("name") or "").strip() \
                or s.get("job_id") not in job_ids \
                or not _motionstack_sha(s.get("skill_md_sha256")) \
                or not str(s.get("install_target") or "").strip() \
                or s.get("scanned") is not True \
                or s.get("verdict") not in ("pass", "warn"):
            bad_skills.append(str(s.get("name"))
                              if isinstance(s, dict) else repr(s))
            continue
        if s["verdict"] == "warn":
            warn_skills.append(s["name"])
        skill_rows.append({
            "name": s["name"], "job_id": s["job_id"],
            "skill_md_sha256": s["skill_md_sha256"],
            "install_target": s["install_target"],
            "scanned": True, "verdict": s["verdict"]})
    audit_rows, bad_audit, seen_audit = [], [], set()
    for a in audit or []:
        if not isinstance(a, dict) \
                or a.get("check") not in MOTIONSTACK_AUDIT \
                or a["check"] in seen_audit \
                or a.get("status") not in ("pass", "fail") \
                or not _motionstack_sha(a.get("evidence_sha256")):
            bad_audit.append(str(a.get("check"))
                             if isinstance(a, dict) else repr(a))
            continue
        seen_audit.add(a["check"])
        if a["status"] == "fail":
            bad_audit.append(a["check"] + ":fail")
        audit_rows.append({"check": a["check"],
                           "status": a["status"],
                           "evidence_sha256":
                               a["evidence_sha256"]})
    missing_audit = [c for c in MOTIONSTACK_AUDIT
                     if c not in seen_audit]
    rub = rubric if isinstance(rubric, dict) else {}
    scores, bad_rubric = {}, []
    for axis in MOTIONSTACK_RUBRIC:
        try:
            scores[axis] = _motionstack_num(rub.get(axis), axis)
        except Exception:
            scores[axis] = 0
            bad_rubric.append(axis)
    avg = round(sum(scores.values()) / len(scores), 4) \
        if scores else 0
    if avg < 4 or any(v < 3 or v > 5 for v in scores.values()):
        bad_rubric.append("rubric-score")
    cap_rows, bad_captures, captured = [], [], set()
    for cap in captures or []:
        if not isinstance(cap, dict) \
                or cap.get("job_id") not in job_ids \
                or cap.get("kind") not in ("screenshot", "video") \
                or not _motionstack_sha(cap.get("sha256")):
            bad_captures.append(str(cap.get("job_id"))
                                if isinstance(cap, dict)
                                else repr(cap))
            continue
        captured.add(cap["job_id"])
        cap_rows.append({"job_id": cap["job_id"],
                         "kind": cap["kind"],
                         "sha256": cap["sha256"]})
    missing_captures = sorted(job_ids - captured)
    probe_unknown, probe_mismatch = [], []
    by_id = {r["id"]: r for r in job_rows}
    for pr in probes or []:
        if not isinstance(pr, dict) \
                or pr.get("job_id") not in by_id:
            probe_unknown.append(str(pr))
            continue
        if by_id[pr["job_id"]]["stack"] \
                != pr.get("expect_stack"):
            probe_mismatch.append(pr["job_id"])
    stats = {
        "bad_jobs": bad_jobs, "wrong_stack": wrong_stack,
        "bad_tokens": bad_tokens, "bad_reduced": bad_reduced,
        "bad_catalog": bad_catalog, "stale_pulse": stale_pulse,
        "uncovered_stacks": uncovered,
        "bad_skills": bad_skills, "warn_skills": warn_skills,
        "bad_audit": bad_audit, "missing_audit": missing_audit,
        "bad_rubric": bad_rubric,
        "bad_captures": bad_captures,
        "missing_captures": missing_captures,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatch,
        "jobs": len(job_rows), "stacks": sorted(used_stacks),
        "catalog": len(cat_rows), "skills": len(skill_rows),
        "audit_checks": len(audit_rows), "rubric_avg": avg,
        "ease_mid": motionstack_ease(bezier, 0.5)
        if len(bezier) == 4 and not bad_tokens else None}
    stats["ship_ready"] = not any(stats[k] for k in (
        "bad_jobs", "wrong_stack", "bad_tokens", "bad_reduced",
        "bad_catalog", "stale_pulse", "uncovered_stacks",
        "bad_skills", "bad_audit", "missing_audit",
        "bad_rubric", "bad_captures", "missing_captures",
        "probe_unknown", "probe_mismatches")) \
        and bool(job_rows and cat_rows and skill_rows) \
        and as_of_d is not None
    req = {"title": title, "jobs": job_rows,
           "tokens": {"timing_ms": timing, "stagger_ms": stagger,
                      "easing_bezier": bezier,
                      "reduced_motion": {
                          "mode": red.get("mode"),
                          "max_ms": red_ms,
                          "honours_prefers":
                              red.get("honours_prefers")}},
           "catalog": cat_rows, "skills": skill_rows,
           "audit": audit_rows, "rubric": scores,
           "as_of": as_of, "captures": cap_rows,
           "probes": probes or [], "stats": stats}
    req["sha256"] = _motionstack_hash(req)
    return req


def _motionstack_state(req, job_id, progress, reduced=False):
    job = next((r for r in req["jobs"] if r["id"] == job_id),
               None)
    if job is None:
        raise ValueError("unknown motionstack job %r"
                         % (job_id,))
    tok = req["tokens"]
    duration = tok["reduced_motion"]["max_ms"] if reduced \
        else tok["timing_ms"].get("standard", 0)
    out = {"job_id": job_id, "stack": job["stack"],
           "target": job["target"], "progress": progress,
           "eased": motionstack_ease(tok["easing_bezier"],
                                     progress)
           if not reduced else progress,
           "duration_ms": duration, "reduced": bool(reduced)}
    out["sha256"] = _motionstack_hash(out)
    return out


def motionstack_at(title, jobs, tokens, catalog, skills, audit,
                   rubric, job_id, progress, **kw):
    reduced = kw.pop("reduced", False)
    req = motionstack_compile(title, jobs, tokens, catalog,
                              skills, audit, rubric, **kw)
    return _motionstack_state(req, job_id, _motionstack_num(progress, "progress"),
                  reduced)


def motionstack_png_bytes(title, jobs, tokens, catalog, skills,
                          audit, rubric, **kw):
    import io
    from PIL import Image, ImageDraw
    req = motionstack_compile(title, jobs, tokens, catalog,
                              skills, audit, rubric, **kw)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    d = ImageDraw.Draw(img)
    d.text((30, 16), "motionstack %s" % req["title"][:52],
           fill=(240, 240, 245))
    cols = [(53, 165, 140), (233, 196, 106), (120, 160, 230),
            (220, 120, 140), (160, 220, 160), (200, 160, 240)]
    for i, r in enumerate(req["jobs"]):
        y = 56 + i * 34
        d.rectangle([150, y, 760, y + 22], fill=cols[i % 6])
        d.text((158, y + 5), "%s -> %s" % (r["id"], r["stack"]),
               fill=(20, 20, 28))
    st = req["stats"]
    d.text((30, 320), "jobs %d stacks %s rubric %s ease-mid %s"
           % (st["jobs"], ",".join(st["stacks"]),
              st["rubric_avg"], st["ease_mid"]),
           fill=(180, 240, 200))
    d.text((30, 350), "catalog %d skills %d sha %s"
           % (st["catalog"], st["skills"], req["sha256"][:16]),
           fill=(180, 240, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def motionstack_svg_text(title, jobs, tokens, catalog, skills,
                         audit, rubric, **kw):
    req = motionstack_compile(title, jobs, tokens, catalog,
                              skills, audit, rubric, **kw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
           'height="300">',
           '<rect width="1100" height="300" fill="#181820"/>']
    for i, r in enumerate(req["jobs"]):
        y = 40 + i * 34
        out.append('<rect x="150" y="%d" width="610" '
                   'height="24" fill="#35a58c"/>'
                   '<text x="158" y="%d" fill="#f0f0f5" '
                   'font-size="11">%s -&gt; %s</text>'
                   % (y, y + 16, r["id"], r["stack"]))
    st = req["stats"]
    out.append('<text x="30" y="270" fill="#b4f0c8" '
               'font-size="13">motionstack %s: %d jobs, '
               'rubric %s</text>'
               % (req["title"], st["jobs"], st["rubric_avg"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def motionstack_chapters_text(title, jobs, tokens, catalog,
                              skills, audit, rubric, **kw):
    req = motionstack_compile(title, jobs, tokens, catalog,
                              skills, audit, rubric, **kw)
    return "\n".join(
        ["# motionstack chapters: %s" % req["title"]]
        + ["%s %s %s -> %s" % (r["id"], r["target"], r["job"],
                               r["stack"])
           for r in req["jobs"]]) + "\n"


def motionstack_manifest_text(title, jobs, tokens, catalog,
                              skills, audit, rubric, **kw):
    req = motionstack_compile(title, jobs, tokens, catalog,
                              skills, audit, rubric, **kw)
    st = req["stats"]
    return "\n".join(
        ["motionstack manifest: %s" % req["title"],
         "jobs: %d stacks: %s rubric: %s"
         % (st["jobs"], ",".join(st["stacks"]),
            st["rubric_avg"]),
         "sha256: %s" % req["sha256"]]
        + ["job %s stack %s" % (r["id"], r["stack"])
           for r in req["jobs"]]) + "\n"


def motionstack_export_json_text(title, jobs, tokens, catalog,
                                 skills, audit, rubric, **kw):
    return json.dumps(motionstack_compile(
        title, jobs, tokens, catalog, skills, audit, rubric,
        **kw), indent=2, sort_keys=True) + "\n"


def motionstack_export_csv_text(title, jobs, tokens, catalog,
                                skills, audit, rubric, **kw):
    req = motionstack_compile(title, jobs, tokens, catalog,
                              skills, audit, rubric, **kw)
    return "\n".join(
        ["job,target,motion_job,stack,recommended"]
        + ["%s,%s,%s,%s,%s" % (r["id"], r["target"], r["job"],
                               r["stack"], r["recommended"])
           for r in req["jobs"]]) + "\n"


def _motionstack_kwargs(d):
    return {k: d.get(k)
            for k in ("as_of", "captures", "probes")}


def _motionstack_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("motionstack-board-undeclared", "error",
            "motionstack name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("motionstack-licence", "error",
            "licence %r is not contract-only "
            "(frankxai/awesome-motion-design-agent-skills, "
            "CC0-1.0; motion-stack choice contract; house "
            "pattern contract-only, hosts/runtimes outside, "
            "no code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = motionstack_compile(
            d.get("title"), d.get("jobs"), d.get("tokens"),
            d.get("catalog"), d.get("skills"), d.get("audit"),
            d.get("rubric"), **_motionstack_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("motionstack-invalid-input", "error", str(exc),
            "declare a motionstack the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"jobs": st["jobs"], "stacks": st["stacks"],
                 "catalog": st["catalog"],
                 "skills": st["skills"],
                 "rubric_avg": st["rubric_avg"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("motionstack-bad-job", st["bad_jobs"],
             "bad jobs %s" % (st["bad_jobs"],),
             "unique jobs with target, motion job, rationale",
             "stack"),
            ("motionstack-wrong-stack", st["wrong_stack"],
             "stack is not the computed recommendation %s"
             % (st["wrong_stack"],),
             "use motionstack_recommend for the target",
             "stack"),
            ("motionstack-bad-tokens", st["bad_tokens"],
             "timing/easing/stagger tokens invalid %s"
             % (st["bad_tokens"],),
             "ordered timing tokens, valid cubic-bezier",
             "tokens"),
            ("motionstack-bad-reduced", st["bad_reduced"],
             "reduced-motion behaviour invalid",
             "static/crossfade, honours prefers, <= standard",
             "reduced"),
            ("motionstack-bad-catalog", st["bad_catalog"],
             "catalog entries broken %s"
             % (st["bad_catalog"],),
             "primary https source, licence, dated pulse",
             "catalog"),
            ("motionstack-stale-pulse", st["stale_pulse"],
             "catalog pulses stale/future %s"
             % (st["stale_pulse"],),
             "refresh the dated pulse", "catalog"),
            ("motionstack-uncovered-stack",
             st["uncovered_stacks"],
             "used stacks without a catalog entry %s"
             % (st["uncovered_stacks"],),
             "catalogue every used stack", "catalog"),
            ("motionstack-bad-skill", st["bad_skills"],
             "skills unscanned/unhashed/unneeded %s"
             % (st["bad_skills"],),
             "scan before install, install only what a job "
             "needs", "skills"),
            ("motionstack-bad-audit", st["bad_audit"],
             "audit checks broken/failed %s"
             % (st["bad_audit"],),
             "pass every audit check with evidence", "audit"),
            ("motionstack-missing-audit", st["missing_audit"],
             "audit checks missing %s"
             % (st["missing_audit"],),
             "cover animation..performance", "audit"),
            ("motionstack-bad-rubric", st["bad_rubric"],
             "rubric under the bar %s" % (st["bad_rubric"],),
             "average >= 4, no axis under 3", "ship"),
            ("motionstack-bad-capture", st["bad_captures"],
             "bad captures %s" % (st["bad_captures"],),
             "hashed screenshot/video per job", "ship"),
            ("motionstack-missing-capture",
             st["missing_captures"],
             "jobs without a capture %s"
             % (st["missing_captures"],),
             "capture every job before scoring", "ship"),
            ("motionstack-probe-unknown", st["probe_unknown"],
             "probes name unknown jobs", "probe a job", "ship"),
            ("motionstack-probe-mismatch",
             st["probe_mismatches"],
             "probe mismatches %s"
             % (st["probe_mismatches"],),
             "fix stack or probe", "ship"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        if st["warn_skills"]:
            add("motionstack-warn-skill", "warning",
                "skills scanned with warnings %s"
                % (st["warn_skills"],),
                "review the scanner warnings", "skills")
        if complete:
            if rendered != proof:
                add("motionstack-rendered-mismatch", "error",
                    "rendered motionstack compile differs from "
                    "motionstack_compile output",
                    "ship motionstack_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in MOTIONSTACK_STATUSES:
        add("motionstack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("motionstack-output-failed", "error",
            "motionstack marked failed",
            "recompile the motionstack; do not ship")
    return findings, complete, verified, facts


def _motionstack_evaluate(d):
    raw, complete, verified, facts = _motionstack_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "motionstack-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding without "
                                     "a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "motionstack-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts



def _motionstack_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("motionstack bundle must be a dict")
    out = {k: d.get(k) for k in (
        "board", "licence", "title", "jobs", "tokens",
        "catalog", "skills", "audit", "rubric")}
    out.update(_motionstack_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def motionstack_plan(d):
    """تخطّط بوابة motionstack: board/licence/title/jobs/
    tokens/catalog/skills/audit/rubric + as_of/captures/
    probes/rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("motionstack", _motionstack_normalise,
                      _motionstack_evaluate, d)


motionstack_check = _gate_check_fn(
    "motionstack", "a", _motionstack_evaluate,
    "motionstack_coverage",
    doc="تتحقق من قاموس :func:`motionstack_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


motionstack_report = _gate_report_fn(
    "motionstack", motionstack_check,
    doc="نتيجة البوابة + عدّات لكل كود لقطعة واحدة.")


def motionstack_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة motionstack
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = motionstack_check(plan)
    lines = ["motionstack: %d error(s), %d warning(s), "
             "motionstack_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["motionstack_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                      f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def motionstack_coverage():
    """ضمانات motionstack الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم عقد
    اختيار مكدّس الحركة المعلن بنفسها (توصية هدف-إلى-
    مكدّس محسوبة، رموز توقيت وتخفيف، حركة مخفّضة،
    كتالوج مصدر أساسي مؤرخ، مسح قبل التثبيت، تدقيق
    وروبرك)؛ مضيفو الوكلاء وأوقات التشغيل والمتصفحات
    والمُصيِّرون (CC0-1.0 كما دوّنها القلم، عقد فقط)
    يبقون خارجًا."""
    return _gate_coverage(MOTIONSTACK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in MOTIONSTACK_GUARANTEES])


def _handler(payload):
    """حكم film.motionstack على حزمة معلنة.

    بحمولة فيها title وjobs وtokens وcatalog وskills
    وaudit وrubric بلا rendered يُجمَّع العقد هنا أولًا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "motionstack needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("jobs") is None \
                or bundle.get("tokens") is None \
                or bundle.get("catalog") is None \
                or bundle.get("skills") is None \
                or bundle.get("audit") is None \
                or bundle.get("rubric") is None:
            raise ValueError(
                "motionstack needs rendered, or "
                "title+jobs+tokens+catalog+skills+"
                "audit+rubric")
        bundle["rendered"] = motionstack_compile(
            bundle["title"], bundle["jobs"],
            bundle["tokens"], bundle["catalog"],
            bundle["skills"], bundle["audit"],
            bundle["rubric"], **_motionstack_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = motionstack_report(motionstack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد اختيار مكدّس الحركة محليًا: كل مهمة تعلن هدفًا ووظيفة حركة ومكدّسها يساوي التوصية المحسوبة (مكاني threejs وتفاعلي rive وفيديو مصيّر remotion وتمرير gsap وحلقة محمولة lottie وحالة واجهة motion)، ورموز توقيت مرتبة micro وstandard وemphasis وتخفيف cubic-bezier صالح وتدرّج محدود، وحركة مخفّضة معلنة تكرّم prefers-reduced-motion ولا تطول عن القياسي، وكتالوج كل مكدّس مستخدم يربط مصدره الأساسي بنبضة مؤرخة طازجة، ومهارات ممسوحة ومبصومة لا تُثبّت إلا لمهمة معلنة، وتدقيق حركة ويب animation وtransition وscroll وhover وreduced-motion وperformance، وروبرك متوسطه 4 على الأقل بلا محور تحت 3 والتقاط مبصوم لكل مهمة ومجسّات مكدّس تتحقق ضد المحسوب، وورقة PNG وأشرطة SVG وفصول وبيان وتصدير JSON وCSV قبل الشحن (motionstack awesome motion design stack recommend tokens easing reduced catalog pulse scan audit rubric probes ship auditable)',
        'board{name}, licence, title, jobs, tokens, catalog, skills, audit, rubric, as_of?, captures?, probes?, rendered? | title+jobs+tokens+catalog+skills+audit+rubric, accepted?'),
}
