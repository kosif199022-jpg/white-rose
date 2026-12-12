"""
بوابة صفحة واحدة هي الفيلم كله (film.onepage).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``onepage`` في القلم الحي (blob 8a92315c
مطابق لريموته عند c15314a): أفكار سير عمل مدروسة
2026-12-12 من vawe-hq/vawe (Apache-2.0 و26 نجمة
كما دوّنها القلم، عقد فقط؛ الفيلم صفحة HTML
واحدة عادية تعلن مدتها ورسالتها في meta، وحركتها
CSS keyframes أو element.animate موقوفة يقودها
الطلب الزمني seek لا التشغيل، وساعة افتراضية
تُثبَّت قبل سكربتات الصفحة، وصفحة واحدة تتخطط
لخمس نسب 16:9 و9:16 و1:1 و4:5 و4:3، ووسوم
صوت بـdata-at وdata-gain وdata-fade-out تُمزج
دون اتصال، وفحص anim-traps لطرق كسر الحركة
المطلوبة زمنيًا بصمت، ونقد من جلسة جديدة يسمّي
اللقطة والإطار والإصلاح، ولا شحن إلا بموافقة
المالك ما لم يضبط المالك نفسه unattended،
وتصيير دفعة صفحة واحدة على صفوف بيانات كثيرة
والصفوف المتماثلة تُصيَّر مرة واحدة). لا كود
ولا نص ولا بيانات منسوخة. التصيير المستضاف
المدفوع والحسابات والقياس عن بُعد تبقى خارجًا.
البوابة هنا تحلّل الصفحة المعلنة فعلًا (meta
والحركات ووسوم الصوت)، وتمسحها فعلًا بحثًا عن
فخاخ الطلب الزمني، وتعيد حساب تخطيطات النسب
وذروة مزج الصوت دون اتصال وإزالة تكرار الدفعة.
المضيف وخدماته تبقى خارجًا، ولا يُدّعى أن
المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.frameclock`` تحكم صفحة بساعة
افتراضية تُلتقط إطارًا إطارًا؛ onepage تحكم
عقد الصفحة-الفيلم نفسها: فخاخ الطلب الزمني،
ونقاء الحركة كدالة في زمن الطلب، والنسب
الخمس، ومزج الصوت، والدفعة، والنقد والموافقة.

- :func:`onepage_parse` تحليل عقد الصفحة من HTML.
- :func:`onepage_traps` مسح فخاخ الطلب الزمني.
- :func:`onepage_progress` تقدّم حركة عند زمن طلب.
- :func:`onepage_layout` صندوق العنوان لنسبة ما.
- :func:`onepage_mix_peak` ذروة مزج الصوت معادة.
- :func:`onepage_batch` خطة دفعة بلا تكرار متماثل.
- :func:`onepage_compile` تجميع العقد وحكمه.
- :func:`onepage_png_bytes` لوحة النسب.
- :func:`onepage_svg_text` ملخص SVG.
- :func:`onepage_manifest_text` بيان العقد.
- :func:`onepage_export_json_text` تصدير JSON.
- :func:`onepage_export_csv_text` تصدير CSV.
- :func:`onepage_demo_bundle` حزمة العرض الواقعية.
البوابة ``onepage_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, author,
page_html, aspects, title_frac, mix_peak,
batch_rows, batch_renders, critique, approval,
renderer, account, telemetry, compile_hash,
rendered, status, accepted} بعشر ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعدا العدد والبصمة
مربوطان بالمشترك. تحذير واحد خاص بالوردة:
غياب صفوف دفعة معلنة يجعل مسار إزالة التكرار
غير مُختبَر فتحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف vawe-hq/vawe (Apache-2.0 كما
دوّنها القلم، عقد فقط) وتصييره المستضاف المدفوع
وحساباته وقياسه عن بُعد تبقى خارجًا؛ البوابة
تحلّل وتمسح وتحسب وتصيّر وتحكم هنا محليًا.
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

CAPABILITY = "film.onepage"

ONEPAGE_GUARANTEES = (
    ("page", "a single HTML page declares its duration "
     "and message in meta and parses as the whole film"),
    ("traps", "anim-traps scan is clean: no wall clock, "
     "unseeded random, timer/raf-driven motion, "
     "infinite iteration, remote asset or transition"),
    ("seek", "each animation is a pure function of seek "
     "time, delay+duration inside the film and sampled"),
    ("aspects", "the one page lays out for 16:9, 9:16, "
     "1:1, 4:5 and 4:3, title inside the safe area"),
    ("audio", "audio tags mix offline as written: starts, "
     "gains and fades inside the film, peak <= 1.0"),
    ("batch", "batch rows run in name order and identical "
     "rows render once, deduped by content hash"),
    ("critique", "fresh-session critique, critic is not "
     "the author, findings name shot/frame/fix, resolved"),
    ("approval", "shipping needs owner approval or "
     "owner-set unattended, never agent-set; exit code "
     "and next line declared"),
    ("local", "local renderer only, no account, no "
     "telemetry; hosted/paid render blocks"),
    ("ship", "compile shipped verbatim and hashed"))
ONEPAGE_STATUSES = ("completed", "failed")
ONEPAGE_LOCAL = ("local", "mock", "living-pen",
                 "headless-local", "ffmpeg", "chrome-local")
ONEPAGE_ASPECTS = {"16:9": (1920, 1080), "9:16": (1080, 1920),
                   "1:1": (1080, 1080), "4:5": (1080, 1350),
                   "4:3": (1440, 1080)}
ONEPAGE_TRAPS = (
    ("wall-clock", r"Date\.now|new Date\(|performance\.now"),
    ("unseeded-random", r"Math\.random"),
    ("timer-driven", r"setInterval|setTimeout"),
    ("raf-state", r"requestAnimationFrame"),
    ("infinite-iteration", r"infinite"),
    ("remote-asset", r"https?://|//cdn"),
    ("transition", r"transition\s*:"))
ONEPAGE_EASINGS = ("linear", "ease", "ease-in", "ease-out",
                   "ease-in-out")
ONEPAGE_EXIT_CODES = {0: "ok", 1: "other", 2: "bad-flag",
                      3: "contract", 4: "render-slot",
                      5: "io", 6: "gate-refused"}
_DEFAULT_TITLE_FRAC = (0.08, 0.40, 0.84, 0.12)

_onepage_num = _gate_num_finite_named
_onepage_hash = _gate_hash


def onepage_parse(html):
    """استخراج عقد الصفحة-الفيلم من HTML حقيقي."""
    meta = dict(re.findall(
        r'<meta\s+name="([^"]+)"\s+content="([^"]*)"', html))
    animations = []
    for name, dur, timing, delay in re.findall(
            r"animation:\s*([\w-]+)\s+([\d.]+)s\s+"
            r"(linear|ease-in-out|ease-in|ease-out|ease)"
            r"(?:\s+both)?(?:\s+([\d.]+)s)?", html):
        animations.append({
            "name": name, "duration_s": float(dur),
            "easing": timing,
            "delay_s": float(delay) if delay else 0.0})
    audio = []
    for tag in re.findall(r"<audio\b([^>]*)>", html):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        audio.append({
            "src": attrs.get("src"),
            "synth": attrs.get("data-synth"),
            "at_s": float(attrs.get("data-at", 0)),
            "gain_db": float(attrs.get("data-gain", 0)),
            "fade_out_s": float(attrs.get("data-fade-out", 0)),
            "loop": "loop" in tag.split()})
    return {"duration_s": float(meta.get("duration", 0)),
            "message": meta.get("message", ""),
            "animations": animations,
            "keyframes": re.findall(r"@keyframes\s+([\w-]+)",
                                    html),
            "audio": audio}


def onepage_traps(html):
    """عدّ كل فخ طلب زمني موجود في الصفحة."""
    found = {}
    for name, pattern in ONEPAGE_TRAPS:
        count = len(re.findall(pattern, html))
        if count:
            found[name] = count
    return found


def onepage_progress(animation, t):
    """تقدّم حركة واحدة مُيسَّرًا عند زمن طلب ``t``."""
    start = animation["delay_s"]
    span = animation["duration_s"]
    if t <= start:
        return 0.0
    if t >= start + span:
        return 1.0
    u = (t - start) / span
    easing = animation["easing"]
    if easing == "ease-in":
        return u * u
    if easing == "ease-out":
        return 1 - (1 - u) ** 2
    if easing in ("ease", "ease-in-out"):
        return u * u * (3 - 2 * u)
    return u


def onepage_layout(aspect, title_frac=_DEFAULT_TITLE_FRAC):
    """صندوق العنوان بالبكسل لنسبة؛ الأمان هامش 5%."""
    width, height = ONEPAGE_ASPECTS[aspect]
    x, y, w, h = title_frac
    box = {"x": round(x * width), "y": round(y * height),
           "w": round(w * width), "h": round(h * height)}
    box["safe"] = (box["x"] >= 0.05 * width
                   and box["y"] >= 0.05 * height
                   and box["x"] + box["w"] <= 0.95 * width
                   and box["y"] + box["h"] <= 0.95 * height)
    return box


def onepage_mix_peak(audio, duration_s):
    """أسوأ مجموع كسب خطي لوسوم صوت متداخلة."""
    moments = sorted({tag["at_s"] for tag in audio}
                     | {0.0, duration_s})
    peak = 0.0
    for t in moments:
        total = 0.0
        for tag in audio:
            end = duration_s if tag["loop"] \
                else tag["at_s"] + 4.0
            if tag["at_s"] <= t < end:
                total += 10 ** (tag["gain_db"] / 20.0)
        peak = max(peak, total)
    return round(peak, 4)


def onepage_batch(rows):
    """خطة دفعة بترتيب الاسم؛ المتماثل يُصيَّر مرة."""
    seen, plan = {}, []
    for row in sorted(rows, key=lambda r: r["name"]):
        digest = _onepage_hash(row["data"])
        plan.append({"name": row["name"], "hash": digest,
                     "render": digest not in seen,
                     "reuse_of": seen.get(digest)})
        seen.setdefault(digest, row["name"])
    return plan


def onepage_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    parsed = onepage_parse(bundle.get("page_html") or "")
    body = {"title": title,
            "page": _onepage_hash(bundle.get("page_html")
                                  or ""),
            "duration_s": parsed["duration_s"],
            "animations": len(parsed["animations"]),
            "audio": len(parsed["audio"]),
            "aspects": sorted(bundle.get("aspects") or []),
            "batch_renders": sum(
                1 for r in onepage_batch(
                    bundle.get("batch_rows") or [])
                if r["render"])}
    body["compile_hash"] = _onepage_hash(body)
    return body


def _onepage_compile_bundle(b):
    return onepage_compile(b.get("title"), b)


def onepage_svg_text(bundle):
    aspects = sorted(bundle.get("aspects") or [])
    rows = []
    for i, aspect in enumerate(aspects):
        y = 60 + i * 52
        width, height = ONEPAGE_ASPECTS[aspect]
        rows.append(
            '<rect x="20" y="%d" width="680" height="38" '
            'fill="#1e5a6e"/><text x="32" y="%d" fill="#fff" '
            'font-size="14">%s — %dx%d</text>'
            % (y, y + 24, aspect, width, height))
    height = 90 + max(1, len(aspects)) * 52
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#101418"/><text x="20" y="34" '
            'fill="#fff" font-size="19">onepage %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def onepage_png_bytes(bundle):
    from PIL import Image, ImageDraw
    aspects = sorted(bundle.get("aspects") or [])
    height = 120 + max(1, len(aspects)) * 54
    img = Image.new("RGB", (720, height), (16, 20, 24))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "onepage %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38), "one page, one film, five aspects",
              fill=(255, 220, 120))
    for i, aspect in enumerate(aspects):
        y = 70 + i * 54
        width, h = ONEPAGE_ASPECTS[aspect]
        draw.rectangle([20, y, 700, y + 40],
                       fill=(30, 90, 110),
                       outline=(240, 240, 240))
        draw.text((32, y + 13),
                  "%s — %dx%d" % (aspect, width, h),
                  fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def onepage_manifest_text(bundle):
    compiled = _onepage_compile_bundle(bundle)
    lines = ["onepage %s" % compiled["title"],
             "duration %ss animations %d audio %d"
             % (compiled["duration_s"],
                compiled["animations"], compiled["audio"]),
             "aspects %s" % ",".join(compiled["aspects"]),
             "batch renders %d" % compiled["batch_renders"],
             "page %s" % compiled["page"],
             "compile %s" % compiled["compile_hash"]]
    return "\n".join(lines) + "\n"


def onepage_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def onepage_export_csv_text(bundle):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["aspect", "width", "height",
                     "title_x", "title_y", "safe"])
    for aspect in sorted(bundle.get("aspects") or []):
        width, height = ONEPAGE_ASPECTS[aspect]
        box = onepage_layout(
            aspect, tuple(bundle.get("title_frac")
                          or _DEFAULT_TITLE_FRAC))
        writer.writerow([aspect, width, height,
                         box["x"], box["y"], box["safe"]])
    return buf.getvalue()


def _onepage_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("onepage-invalid-input", "error",
            "onepage bundle must be a dict",
            "declare a onepage bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("onepage-board-undeclared", "error",
            "onepage name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("onepage-licence", "error",
            "licence %r is not contract-only "
            "(vawe-hq/vawe, Apache-2.0 as Pen "
            "documented 2026-12-12; one page is the "
            "whole film, seek-driven; house pattern "
            "contract-only, hosted paid render/"
            "accounts/telemetry outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    html = d.get("page_html") or ""
    try:
        parsed = onepage_parse(html)
    except (TypeError, ValueError) as exc:
        add("onepage-page", "error",
            "page does not parse: %s" % exc,
            "declare a parseable one-page film", "page")
        parsed = {"duration_s": 0.0, "message": "",
                  "animations": [], "keyframes": [],
                  "audio": []}
    duration = parsed["duration_s"]
    if duration <= 0:
        add("onepage-page", "error",
            "meta duration %s not positive" % duration,
            "declare meta duration", "page")
    if not parsed["message"].strip():
        add("onepage-page", "error",
            "meta message missing; one page, one film "
            "needs its message declared",
            "declare meta message", "page")
    if not parsed["animations"]:
        add("onepage-page", "error",
            "page declares no animations",
            "declare CSS animations", "page")
    for trap, count in onepage_traps(html).items():
        add("onepage-traps", "error",
            "anim-trap %s found %d time(s); a seeked "
            "animation breaks silently on it"
            % (trap, count),
            "remove the seek trap", "traps")
    for anim in parsed["animations"]:
        if anim["name"] not in parsed["keyframes"]:
            add("onepage-seek", "error",
                "animation %s has no @keyframes rule"
                % anim["name"],
                "declare the @keyframes rule", "seek")
        if anim["delay_s"] + anim["duration_s"] > \
                duration + 1e-9:
            add("onepage-seek", "error",
                "animation %s ends at %.2fs, past the "
                "%.2fs film" % (anim["name"],
                                anim["delay_s"]
                                + anim["duration_s"],
                                duration),
                "end animations inside the film", "seek")
        if onepage_progress(anim, duration) != 1.0:
            add("onepage-seek", "error",
                "animation %s not at its end state at "
                "the final seek" % anim["name"],
                "finish at the final seek", "seek")
    aspects = d.get("aspects") or []
    if sorted(aspects) != sorted(ONEPAGE_ASPECTS):
        add("onepage-aspects", "error",
            "aspects %s are not all five %s"
            % (aspects, sorted(ONEPAGE_ASPECTS)),
            "lay out for all five aspects", "aspects")
    for aspect in aspects:
        if aspect in ONEPAGE_ASPECTS and not \
                onepage_layout(aspect,
                               tuple(d.get("title_frac")
                                     or _DEFAULT_TITLE_FRAC)
                               )["safe"]:
            add("onepage-aspects", "error",
                "title box leaves the safe area at %s"
                % aspect,
                "keep the title in the safe area",
                "aspects")
    for tag in parsed["audio"]:
        if not 0 <= tag["at_s"] < duration:
            add("onepage-audio", "error",
                "audio at %.2fs outside the film"
                % tag["at_s"],
                "start audio inside the film", "audio")
        if tag["fade_out_s"] < 0 or \
                tag["at_s"] + tag["fade_out_s"] > duration:
            add("onepage-audio", "error",
                "audio fade-out runs past the film",
                "fade out inside the film", "audio")
        if tag["src"] and "://" in tag["src"]:
            add("onepage-audio", "error",
                "audio src %r is remote" % tag["src"],
                "keep audio local", "audio")
        if tag["loop"] and not tag["src"]:
            add("onepage-audio", "error",
                "loop marks a music file the user "
                "gives; a synth tag cannot loop",
                "loop only a given music file", "audio")
    peak = onepage_mix_peak(parsed["audio"], duration)
    if peak > 1.0:
        add("onepage-audio", "error",
            "offline mix peaks at %.3f > 1.0; gains "
            "clip as written" % peak,
            "lower the gains", "audio")
    if d.get("mix_peak") is not None and \
            abs(_onepage_num(d["mix_peak"], "mix_peak")
                - peak) > 1e-6:
        add("onepage-audio", "error",
            "declared mix peak %s does not recompute "
            "(%.4f)" % (d["mix_peak"], peak),
            "declare the recomputed mix peak", "audio")
    rows = d.get("batch_rows") or []
    if not rows:
        add("onepage-no-batch", "warning",
            "no batch rows declared; the dedup path "
            "is untested",
            "declare batch rows or accept the "
            "single-page bundle", "batch")
    batch = onepage_batch(rows)
    renders = sum(1 for r in batch if r["render"])
    if d.get("batch_renders") is not None and \
            int(d["batch_renders"]) != renders:
        add("onepage-batch", "error",
            "declared batch renders %s, dedup "
            "recomputes %d" % (d["batch_renders"], renders),
            "declare the deduped render count", "batch")
    critique = d.get("critique") or {}
    if not critique.get("critic") or \
            critique.get("critic") == d.get("author"):
        add("onepage-critique", "error",
            "critique must come from a fresh "
            "session, not the page author",
            "critique from a fresh session", "critique")
    for finding in critique.get("findings") or []:
        if not all(str(finding.get(k) or "").strip()
                   for k in ("shot", "fix")) or \
                finding.get("frame") is None:
            add("onepage-critique", "error",
                "finding %r does not name shot, "
                "frame and fix" % finding.get("shot"),
                "name shot, frame and fix", "critique")
        if not finding.get("resolved"):
            add("onepage-critique", "error",
                "critique finding on %s unresolved"
                % finding.get("shot"),
                "resolve every critique finding",
                "critique")
    approval = d.get("approval") or {}
    unattended = approval.get("unattended_by")
    if not approval.get("owner_approved") and \
            unattended != "owner":
        add("onepage-approval", "error",
            "ship without owner approval and "
            "without owner-set unattended (set by %r)"
            % unattended,
            "get owner approval or owner-set "
            "unattended", "approval")
    if approval.get("exit_code") not in ONEPAGE_EXIT_CODES:
        add("onepage-approval", "error",
            "exit code %r not in the declared "
            "code table" % approval.get("exit_code"),
            "declare a known exit code", "approval")
    elif approval.get("exit_code") != 0:
        add("onepage-approval", "error",
            "ship exit code %s (%s), not ok"
            % (approval["exit_code"],
               ONEPAGE_EXIT_CODES[approval["exit_code"]]),
            "ship with exit code 0", "approval")
    if not str(approval.get("next") or "").strip():
        add("onepage-approval", "error",
            "command printed no next: line",
            "print the next: line", "approval")
    if d.get("renderer") not in ONEPAGE_LOCAL:
        add("onepage-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    for key in ("account", "telemetry"):
        if d.get(key):
            add("onepage-local", "error",
                "%s %r declared; no account and no "
                "usage data in the local contract"
                % (key, d.get(key)),
                "drop account and telemetry", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _onepage_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("onepage-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold",
            "ship")
        compiled = None
    if compiled is not None:
        facts = {"duration_s": compiled["duration_s"],
                 "animations": compiled["animations"],
                 "audio": compiled["audio"],
                 "batch_renders": compiled["batch_renders"],
                 "compile_hash": compiled["compile_hash"],
                 "onepage_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("onepage-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["onepage_ready"] = False
        if complete:
            if rendered != compiled:
                add("onepage-rendered-mismatch", "error",
                    "rendered onepage compile differs "
                    "from onepage_compile output",
                    "ship onepage_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ONEPAGE_STATUSES:
        add("onepage-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("onepage-output-failed", "error",
            "onepage marked failed",
            "re-render the page; do not ship", "ship")
    return findings, complete, verified, facts


def _onepage_evaluate(d):
    raw, complete, verified, facts = \
        _onepage_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "onepage-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "onepage-accept-unknown-code",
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


def _onepage_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("onepage bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "author",
            "page_html", "aspects", "title_frac",
            "mix_peak", "batch_rows", "batch_renders",
            "critique", "approval", "renderer",
            "account", "telemetry", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def onepage_plan(d):
    """تخطّط بوابة onepage: board/licence/title/
    author/page_html/aspects/batch/critique/
    approval/renderer + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("onepage", _onepage_normalise,
                      _onepage_evaluate, d)


onepage_check = _gate_check_fn(
    "onepage", "a", _onepage_evaluate,
    "onepage_coverage",
    doc="تتحقق من قاموس :func:`onepage_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


onepage_report = _gate_report_fn(
    "onepage", onepage_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def onepage_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    onepage الخاصة (الكود ثم الشدة بين قوسين)."""
    result = onepage_check(plan)
    lines = ["onepage: %d error(s), %d warning(s), "
             "onepage_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["onepage_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def onepage_coverage():
    """ضمانات onepage العشر، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تحلّل وتمسح
    وتعيد الحساب بنفسها (صفحة HTML واحدة تعلن
    مدتها ورسالتها وتُحلَّل كالفيلم كله، مسح
    anim-traps نظيف بلا ساعة حائط ولا عشوائية
    بلا بذرة ولا حركة بمؤقّت أو raf ولا تكرار
    لا نهائي ولا أصل بعيد ولا transition، كل
    حركة دالة نقية في زمن الطلب داخل الفيلم،
    الصفحة تتخطط للنسب الخمس والعنوان داخل
    الأمان، وسوم الصوت تُمزج دون اتصال وذروتها
    لا تتجاوز 1.0، صفوف الدفعة بترتيب الاسم
    والمتماثل يُصيَّر مرة، نقد جلسة جديدة لا
    المؤلف ونتائجه تسمّي لقطة وإطارًا وإصلاحًا
    ومحلولة، الشحن بموافقة المالك أو unattended
    ضبطه المالك وكود خروج وسطر next معلنان،
    مصيّر محلي وبلا حساب وبلا قياس)؛ تصيير
    المضيف المستضاف المدفوع وحساباته وقياسه
    (vawe-hq/vawe، Apache-2.0 كما دوّنها القلم،
    عقد فقط) تبقى خارجًا."""
    return _gate_coverage(ONEPAGE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in ONEPAGE_GUARANTEES])


def _handler(payload):
    """حكم film.onepage على حزمة معلنة.

    بحمولة فيها title وpage_html بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("onepage needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("page_html") is None:
            raise ValueError(
                "onepage needs rendered, or title+page_html")
        bundle["rendered"] = _onepage_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = onepage_report(onepage_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة صفحة واحدة هي الفيلم كله: صفحة HTML واحدة تعلن مدتها ورسالتها في meta وتُحلَّل كالفيلم كله، ومسح anim-traps نظيف بلا ساعة حائط ولا عشوائية بلا بذرة ولا حركة بمؤقّت أو raf ولا تكرار لا نهائي ولا أصل بعيد ولا transition، وكل حركة دالة نقية في زمن الطلب وتأخيرها ومدتها داخل الفيلم وتُعيَّن، والصفحة الواحدة تتخطط لخمس نسب 16:9 و9:16 و1:1 و4:5 و4:3 والعنوان داخل منطقة الأمان كل مرة، ووسوم الصوت تُمزج دون اتصال كما كُتبت بداياتها وكسبها وتلاشيها داخل الفيلم وذروة مجموعها لا تتجاوز 1.0، وصفوف الدفعة تُصيَّر بترتيب الاسم والمتماثلة مرة واحدة بإزالة تكرار بصمة المحتوى، ونقد من جلسة جديدة ليس المؤلف وكل نتيجة تسمّي اللقطة والإطار والإصلاح ومحلولة، والشحن بموافقة المالك أو unattended ضبطه المالك لا الوكيل وكود الخروج وسطر next معلنان، ومصيّر محلي فقط وبلا حساب وبلا قياس عن بُعد والتصيير المستضاف المدفوع يحظر، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (onepage page traps seek aspects audio batch critique approval local ship one page one film)',
        'board{name}, licence, title, author, page_html, aspects, title_frac, mix_peak, batch_rows, batch_renders, critique, approval, renderer, rendered? | title+page_html, accepted?'),
}

ONEPAGE_DEMO_HTML = """<!doctype html>
<meta name="duration" content="6">
<meta name="message" content="one page, one film">
<style>
  body { margin: 0; background: #0b0d12; color: #f4f6fb; }
  h1 { position: absolute; left: 8%; top: 40%;
       animation: rise 0.6s ease-out both 0.4s; }
  .sub { animation: fade 0.8s ease-in-out both 1.2s; }
  @keyframes rise { from { transform: translateY(40px);
    opacity: 0 } to { transform: none; opacity: 1 } }
  @keyframes fade { from { opacity: 0 } to { opacity: 1 } }
</style>
<h1>one page, one film</h1>
<p class="sub">seeked, not played</p>
<audio data-synth="chime" data-at="0.4" data-gain="-6"></audio>
<audio src="music/theme.mp3" loop data-at="0"
       data-gain="-18" data-fade-out="1.0"></audio>
"""


def onepage_demo_bundle():
    parsed = onepage_parse(ONEPAGE_DEMO_HTML)
    rows = [{"name": "rows/01.json",
             "data": {"title": "Harbour"}},
            {"name": "rows/02.json",
             "data": {"title": "Desert"}},
            {"name": "rows/03.json",
             "data": {"title": "Harbour"}}]
    bundle = {"board": {"name": "onepage-title-demo"},
              "licence": "contract-only",
              "title": "onepage-title-demo",
              "author": "pen-agent",
              "page_html": ONEPAGE_DEMO_HTML,
              "aspects": sorted(ONEPAGE_ASPECTS),
              "title_frac": [0.08, 0.40, 0.84, 0.12],
              "mix_peak": onepage_mix_peak(parsed["audio"],
                                           6.0),
              "batch_rows": rows,
              "batch_renders": 2,
              "critique": {
                  "critic": "fresh-session",
                  "findings": [
                      {"shot": "title", "frame": 24,
                       "fix": "raise title into safe area",
                       "resolved": True},
                      {"shot": "sub", "frame": 72,
                       "fix": "hold sub 0.4s longer",
                       "resolved": True}]},
              "approval": {"owner_approved": True,
                           "unattended_by": None,
                           "exit_code": 0,
                           "next": "ship --aspect all"},
              "renderer": "chrome-local",
              "account": None, "telemetry": None}
    compiled = _onepage_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
