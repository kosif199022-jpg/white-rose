"""
بوابة فيلم صلصال مكتوب نصًا عاديًا
(film.clayscript).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``clayscript`` في القلم الحي (blob مصدرها
المحلي bd66a138): أفكار سير عمل مدروسة 2026-12-12
من xIBBAx/clayvoyant (MIT كما دوّنها القلم، عقد
فقط؛ أفلام صلصال ستوب-موشن تُكتب نصًا عاديًا: ملف
استوديو وملف لكل مشهد، وطاقم منحوت بحقل مسافة
موقّع وغرف تبنيها الشيفرة، وكل لقطة تتغير بسطر
واحد؛ والمحرك يمسك كل رسم بمقاييس حركة — لا جسد
داخل شيء ولا أحد عائم ولا قدم تنزلق — قبل رسم أي
إطار؛ ويُصوَّر على اثنين في Blender، مع مصيّر
بطاقات بلا Blender يحوّل النصوص نفسها إلى فيلم
مُعنوَن بشخصيات مرسومة تتكلم وترمش). لا كود ولا
نص ولا مشهد ولا منحوتة منسوخة عدا بيانات الإثبات
الاصطناعية نفسها التي هي العقد. Blender المضيف
وأي مضيف صوت يبقيان خارجًا: لا يُشغَّل هنا ولا
يُدمج. البوابة تحلّل النص العادي فعلًا، وتجمّع
خط اللقطات الزمني، وتأخذ عينات كل خطوة وضعية
لقياس التداخل والقدم العائمة وانزلاقها، وتوقّت
الحوار ضد طول المشهد، وتبني بديل البطاقات (قطع
الترجمة ونوافذ الكلام وجدول الرمش)، وتبصم كل
مشهد فلا يعاد تصيير إلا المتغير. حقل رخصة الصلصال
في حزمة القلم (``licence`` قاموس) يُحمل هنا باسم
``clay_licence`` لأن ``licence`` في نمط الوردة هو
عقد النقل نفسه؛ تصدير JSON بصيغة حزمة القلم يعيد
التسمية، ولا تتغير أي بصمة إثبات. بصمة البوابة
UTF-8 بلا هروب ASCII لأن الحوار العربي داخل بصمات
المشاهد، وبها تتطابق بصمات إثبات القلم حرفيًا.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.blendermcp`` تحكم عقد اتصال Blender MCP؛
و``film.animatic`` لوحات ستوري بورد تبلّط الخط
الزمني؛ و``motion.cartoon_timing`` شبكة توقيت
ones/twos/threes؛ clayscript تحكم فيلم صلصال
كاملًا مكتوبًا نصًا: تحليل وقياس حركة لكل وضعية
وتوقيت حوار وبطاقات بديلة وذاكرة مشاهد مبصومة.

- :func:`clayscript_parse` تحليل النص العادي.
- :func:`clayscript_pose_rate` وضعيات بالثانية.
- :func:`clayscript_position` موضع عند كسر حركة.
- :func:`clayscript_measure_scene` عينات وضعيات مشهد.
- :func:`clayscript_line_seconds` زمن سطر من كلماته.
- :func:`clayscript_captions` قطع ترجمة موقوتة.
- :func:`clayscript_cards` بطاقات كلام ورمش.
- :func:`clayscript_scene_hash` بصمة مشهد واحد.
- :func:`clayscript_cache` إعادة تصيير المتغير فقط.
- :func:`clayscript_timeline` خط المشاهد الزمني.
- :func:`clayscript_compile` تجميع العقد وحكمه.
- :func:`clayscript_png_bytes` لوحة المشاهد.
- :func:`clayscript_outputs` المخرجات وبصماتها.
- :func:`clayscript_manifest_text` بيان العقد.
- :func:`clayscript_export_json_text` تصدير JSON.
- :func:`clayscript_export_csv_text` تصدير CSV.
- :func:`clayscript_demo_bundle` حزمة العرض الواقعية.
البوابة ``clayscript_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
script, measures, cards, captions, previous_hashes,
cache, renderer, voice, clay_licence, account,
telemetry, api_key, remote_asset, outputs,
compile_hash, rendered, status, accepted} بثماني
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك ومساعد العدد
بالمشترك؛ البصمة UTF-8 محلية كما علاه. تحذير واحد
خاص بالوردة: مصيّر blender-local يجعل مسار مضيف
Blender غير مُختبَر هنا (المقيس هو البطاقات)
فتحذّر (القلم لا تحذير عنده؛ موثّق، ولا يغيّر
حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف xIBBAx/clayvoyant (MIT كما دوّنها
القلم، عقد فقط) وBlender وأي صوت مستضاف تبقى
خارجًا؛ البوابة تحسب وتصيّر وتحكم هنا محليًا فقط،
ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import hashlib
import io
import json
import math
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named

CAPABILITY = "film.clayscript"

CLAYSCRIPT_GUARANTEES = (
    ("script", "the film is plain text: one studio header, "
     "cast with body radii, one block per scene; it parses "
     "or it does not ship"),
    ("motion", "every pose step is sampled before rendering: "
     "no body inside anything, nobody floating, no foot "
     "sliding — measured, not promised"),
    ("voice", "dialogue is timed from its words and must fit "
     "its scene; captions chunk to readable lines"),
    ("cards", "the same script compiles to a no-Blender cards "
     "film: drawn cast who talk and blink, captioned"),
    ("cache", "each scene hashes; only changed scenes "
     "re-render, unchanged scenes are reused verbatim"),
    ("licence", "contract MIT; no sculpt, scene, font or "
     "sample script bundled or copied here"),
    ("local", "parse, measure and compile run locally; "
     "no account, no telemetry, no hosted voice"),
    ("ship", "compile shipped verbatim and hashed"))
CLAYSCRIPT_STATUSES = ("completed", "failed")
CLAYSCRIPT_LOCAL = ("local", "mock", "living-pen",
                    "clayscript-local", "cards-local",
                    "blender-local")
CLAYSCRIPT_CARD_STYLES = ("sketch", "flat", "paper")
CLAYSCRIPT_WORDS_PER_SECOND = 2.5
CLAYSCRIPT_MAX_STEP = 0.6
CLAYSCRIPT_CAPTION_MAX = 42

_clayscript_num = _gate_num_finite_named


def _clayscript_hash(obj):
    """بصمة JSON قانونية UTF-8 (بلا هروب ASCII):
    الحوار العربي داخل بصمات المشاهد، وبها تتطابق
    بصمات إثبات القلم."""
    canon = json.dumps(obj, separators=(",", ":"),
                       sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canon.encode()).hexdigest()


def clayscript_parse(text):
    """تحليل نص الصلصال العادي إلى قاموس فيلم:
    عنوان وfps وعلى-اثنين وطاقم بأنصاف أقطار
    ومشاهد بسطور حوار وحركات."""
    film = {"title": None, "fps": None, "on_twos": None,
            "cast": {}, "scenes": []}
    scene = None
    for raw in str(text or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("film:"):
            film["title"] = line[5:].strip()
        elif line.startswith("fps:"):
            film["fps"] = int(line[4:].strip())
        elif line.startswith("on_twos:"):
            film["on_twos"] = line[8:].strip().lower() \
                in ("true", "yes", "1")
        elif line.startswith("cast:"):
            match = re.match(r"cast:\s*(\S+)\s+radius\s+"
                             r"([0-9.]+)$", line)
            if not match:
                raise ValueError("bad cast line %r" % line)
            film["cast"][match.group(1)] = \
                float(match.group(2))
        elif line.startswith("scene:"):
            match = re.match(r"scene:\s*(\S+)\s+room\s+"
                             r"(\S+)\s+seconds\s+"
                             r"([0-9.]+)$", line)
            if not match:
                raise ValueError("bad scene line %r" % line)
            scene = {"id": match.group(1),
                     "room": match.group(2),
                     "seconds": float(match.group(3)),
                     "lines": [], "moves": []}
            film["scenes"].append(scene)
        elif line.startswith("say:"):
            if scene is None:
                raise ValueError("say outside a scene")
            match = re.match(r'say:\s*(\S+)\s+at\s+'
                             r'([0-9.]+)\s+"([^"]*)"$', line)
            if not match:
                raise ValueError("bad say line %r" % line)
            scene["lines"].append(
                {"who": match.group(1),
                 "at": float(match.group(2)),
                 "text": match.group(3)})
        elif line.startswith("move:"):
            if scene is None:
                raise ValueError("move outside a scene")
            match = re.match(
                r"move:\s*(\S+)\s+from\s+(-?[0-9.]+),"
                r"(-?[0-9.]+)\s+to\s+(-?[0-9.]+),"
                r"(-?[0-9.]+)\s+foot\s+(-?[0-9.]+)\s+"
                r"steps\s+(\d+)$", line)
            if not match:
                raise ValueError("bad move line %r" % line)
            scene["moves"].append({
                "who": match.group(1),
                "from": [float(match.group(2)),
                         float(match.group(3))],
                "to": [float(match.group(4)),
                       float(match.group(5))],
                "foot": float(match.group(6)),
                "steps": int(match.group(7))})
        else:
            raise ValueError("unknown script line %r" % line)
    if not film["title"] or not film["cast"] \
            or not film["scenes"]:
        raise ValueError("script needs film, cast and scenes")
    return film


def clayscript_pose_rate(film):
    """وضعيات بالثانية: على اثنين ينصّف معدل الإطارات."""
    fps = film.get("fps") or 24
    return fps / 2.0 if film.get("on_twos") else float(fps)


def clayscript_position(move, frac):
    """موضع حركة عند كسر من مسارها المستقيم."""
    return [move["from"][i] + (move["to"][i] -
            move["from"][i]) * frac for i in range(2)]


def clayscript_measure_scene(film, scene):
    """عينات كل خطوة وضعية في مشهد: أصغر فجوة بين
    الأجساد وأسوأ لحظة وأطوال الخطوات وارتفاعات
    الأقدام."""
    rate = clayscript_pose_rate(film)
    steps = max(1, int(round(scene["seconds"] * rate)))
    min_gap = None
    worst = None
    for step in range(steps + 1):
        frac = step / steps
        pos = {mv["who"]: clayscript_position(mv, frac)
               for mv in scene["moves"]}
        names = sorted(pos)
        for i, name in enumerate(names):
            for other in names[i + 1:]:
                gap = math.dist(pos[name], pos[other]) - (
                    film["cast"][name] + film["cast"][other])
                if min_gap is None or gap < min_gap:
                    min_gap = gap
                    worst = [name, other,
                             round(step / rate, 3)]
    slides, floats = {}, {}
    for mv in scene["moves"]:
        dist = math.dist(mv["from"], mv["to"])
        if dist <= 1e-9:
            slides[mv["who"]] = 0.0
        elif mv["steps"] <= 0:
            slides[mv["who"]] = round(dist, 4)
        else:
            slides[mv["who"]] = round(dist / mv["steps"], 4)
        floats[mv["who"]] = mv["foot"]
    return {"scene": scene["id"], "poses": steps,
            "min_gap": None if min_gap is None
            else round(min_gap, 4),
            "worst": worst, "step_lengths": slides,
            "foot_heights": floats}


def clayscript_line_seconds(text):
    """زمن سطر حوار من عدد كلماته."""
    words = len(str(text).split())
    return round(words / CLAYSCRIPT_WORDS_PER_SECOND, 3)


def clayscript_captions(film):
    """قطع ترجمة لكل سطر منطوق، موقوتة ومحدودة
    الطول، على خط الفيلم كله."""
    out, t0 = [], 0.0
    for scene in film["scenes"]:
        for line in scene["lines"]:
            chunks, cur = [], ""
            for word in line["text"].split():
                trial = (cur + " " + word).strip()
                if len(trial) > CLAYSCRIPT_CAPTION_MAX \
                        and cur:
                    chunks.append(cur)
                    cur = word
                else:
                    cur = trial
            if cur:
                chunks.append(cur)
            span = clayscript_line_seconds(line["text"])
            per = span / max(1, len(chunks))
            for i, chunk in enumerate(chunks):
                out.append({
                    "scene": scene["id"], "who": line["who"],
                    "start": round(t0 + line["at"] +
                                   i * per, 3),
                    "end": round(t0 + line["at"] +
                                 (i + 1) * per, 3),
                    "text": chunk})
        t0 += scene["seconds"]
    return out


def clayscript_cards(film, style):
    """بديل البطاقات: نوافذ كلام ورمش حتمي لكل
    فرد طاقم، بلا Blender."""
    if style not in CLAYSCRIPT_CARD_STYLES:
        raise ValueError("card style %r" % style)
    total = sum(s["seconds"] for s in film["scenes"])
    talk, t0 = [], 0.0
    for scene in film["scenes"]:
        for line in scene["lines"]:
            talk.append({
                "who": line["who"],
                "start": round(t0 + line["at"], 3),
                "end": round(t0 + line["at"] +
                             clayscript_line_seconds(
                                 line["text"]), 3)})
        t0 += scene["seconds"]
    blinks = {}
    for name in film["cast"]:
        offset = (int(_clayscript_hash(name)[:4], 16)
                  % 160) / 100.0
        times, t = [], 1.2 + offset
        while t < total:
            times.append(round(t, 3))
            t += 3.2
        blinks[name] = times
    return {"style": style, "seconds": round(total, 3),
            "talk": talk, "blinks": blinks,
            "captions": len(clayscript_captions(film))}


def clayscript_scene_hash(scene):
    """بصمة مشهد واحد: هويته وغرفته وزمنه وسطوره
    وحركاته."""
    return _clayscript_hash({
        "id": scene["id"], "room": scene["room"],
        "seconds": scene["seconds"],
        "lines": scene["lines"], "moves": scene["moves"]})


def clayscript_cache(film, previous):
    """أي مشاهد يعاد تصييرها ضد بصمات سابقة، وأيها
    يعاد استعماله حرفيًا."""
    hashes = {s["id"]: clayscript_scene_hash(s)
              for s in film["scenes"]}
    rerender = [sid for sid, h in hashes.items()
                if (previous or {}).get(sid) != h]
    reused = [sid for sid in hashes if sid not in rerender]
    return {"hashes": hashes, "rerender": rerender,
            "reused": reused}


def clayscript_timeline(film):
    """خط المشاهد: بداية ونهاية ووضعيات لكل مشهد."""
    out, t0 = [], 0.0
    for scene in film["scenes"]:
        out.append({"scene": scene["id"],
                    "room": scene["room"],
                    "start": round(t0, 3),
                    "end": round(t0 + scene["seconds"], 3),
                    "poses": int(round(
                        scene["seconds"] *
                        clayscript_pose_rate(film)))})
        t0 += scene["seconds"]
    return out


def clayscript_png_bytes(bundle):
    """لوحة: بطاقة لكل مشهد، والطاقم عند مواضع
    نهايات حركاته فوق أرضية الغرفة."""
    from PIL import Image, ImageDraw
    film = clayscript_parse(bundle["script"])
    cell_w, cell_h, label = 220, 190, 24
    img = Image.new("RGB", (cell_w * len(film["scenes"]),
                            cell_h + label), (240, 232, 216))
    draw = ImageDraw.Draw(img)
    draw.text((8, 5), "clayscript %s on twos"
              % film["title"], fill=(60, 45, 35))
    colours = [(176, 96, 72), (90, 110, 150),
               (110, 150, 90), (170, 140, 60)]
    names = sorted(film["cast"])
    for i, scene in enumerate(film["scenes"]):
        ox = i * cell_w
        draw.rectangle([ox + 4, label + 4,
                        ox + cell_w - 4, label + cell_h - 4],
                       outline=(140, 115, 90), width=2)
        draw.text((ox + 10, label + 8),
                  "%s %s %.0fs" % (scene["id"],
                                   scene["room"],
                                   scene["seconds"]),
                  fill=(60, 45, 35))
        ground = label + cell_h - 34
        draw.line([ox + 8, ground, ox + cell_w - 8, ground],
                  fill=(120, 95, 70), width=2)
        for mv in scene["moves"]:
            x = ox + cell_w / 2 + mv["to"][0] * 55
            r = film["cast"][mv["who"]] * 55
            col = colours[names.index(mv["who"]) %
                          len(colours)]
            draw.ellipse([x - r, ground - 2 * r - mv["foot"]
                          * 55, x + r,
                          ground - mv["foot"] * 55],
                         fill=col)
            draw.text((x - r, ground + 4), mv["who"],
                      fill=(60, 45, 35))
        if scene["lines"]:
            draw.text((ox + 10, label + 26),
                      scene["lines"][0]["text"][:26],
                      fill=(90, 70, 55))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def clayscript_outputs(bundle):
    """لوحة + CSV مشاهد + ملف فيلم، بصمات معادة
    من البايتات والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    film = clayscript_parse(bundle["script"])
    return {
        "board": {"file": stem + "_board.png",
                  "hash": _clayscript_hash(
                      clayscript_png_bytes(bundle).hex())},
        "scenes": {"file": stem + "_scenes.csv",
                   "hash": _clayscript_hash(
                       clayscript_export_csv_text(bundle))},
        "film": {"file": stem + ".clayscript.json",
                 "hash": _clayscript_hash({
                     "title": film["title"],
                     "scenes": [clayscript_scene_hash(s)
                                for s in film["scenes"]]})}}


def clayscript_compile(title, bundle):
    """تجميع العقد: مشاهد وثوانٍ ووضعيات وأصغر
    فجوة وترجمات ومخرجات، مبصومًا."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    film = clayscript_parse(bundle["script"])
    gaps = [clayscript_measure_scene(film, s)["min_gap"]
            for s in film["scenes"]]
    body = {"title": title,
            "scenes": len(film["scenes"]),
            "seconds": round(sum(s["seconds"] for s in
                                 film["scenes"]), 3),
            "poses": sum(t["poses"] for t in
                         clayscript_timeline(film)),
            "min_gap": min((g for g in gaps
                            if g is not None), default=None),
            "captions": len(clayscript_captions(film)),
            "outputs": {k: v["file"] for k, v in
                        clayscript_outputs(bundle).items()}}
    body["compile_hash"] = _clayscript_hash(body)
    return body


def _clayscript_compile_bundle(b):
    return clayscript_compile(b.get("title"), b)


def clayscript_manifest_text(bundle):
    compiled = _clayscript_compile_bundle(bundle)
    outputs = clayscript_outputs(bundle)
    film = clayscript_parse(bundle["script"])
    lines = ["clayscript %s" % compiled["title"],
             "scenes %d seconds %.1f poses %d captions %d"
             % (compiled["scenes"], compiled["seconds"],
                compiled["poses"], compiled["captions"])]
    for row in clayscript_timeline(film):
        lines.append("scene %s %s %.1f-%.1fs poses %d"
                     % (row["scene"], row["room"],
                        row["start"], row["end"],
                        row["poses"]))
    for kind in ("board", "scenes", "film"):
        lines.append("%s %s %s" % (kind,
                                   outputs[kind]["file"],
                                   outputs[kind]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def clayscript_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def clayscript_export_csv_text(bundle):
    film = clayscript_parse(bundle["script"])
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["scene", "room", "start", "end",
                     "poses", "min_gap"])
    for row, scene in zip(clayscript_timeline(film),
                          film["scenes"]):
        measure = clayscript_measure_scene(film, scene)
        writer.writerow([row["scene"], row["room"],
                         row["start"], row["end"],
                         row["poses"], measure["min_gap"]])
    return buf.getvalue()


def _clayscript_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("clayscript-invalid-input", "error",
            "clayscript bundle must be a dict",
            "declare a clayscript bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("clayscript-board-undeclared", "error",
            "clayscript name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("clayscript-licence", "error",
            "licence %r is not contract-only "
            "(xIBBAx/clayvoyant, MIT as Pen documented "
            "2026-12-12; clay film written as plain text; "
            "house pattern contract-only, Blender and any "
            "voice host outside, no code, text, scene or "
            "sculpt copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    film = None
    try:
        film = clayscript_parse(d.get("script"))
    except (ValueError, TypeError) as exc:
        add("clayscript-script", "error",
            "script does not parse: %s" % exc,
            "write a parseable plain-text script", "script")
    if film is not None:
        if len(film["cast"]) < 2:
            add("clayscript-script", "error",
                "%d cast; a cast, not a monologue"
                % len(film["cast"]),
                "declare at least two cast", "script")
        if len(film["scenes"]) < 2:
            add("clayscript-script", "error",
                "%d scenes; a film, not a shot"
                % len(film["scenes"]),
                "declare at least two scenes", "script")
        if film["fps"] not in (12, 24, 25, 30):
            add("clayscript-script", "error",
                "fps %r undeclared or unusual" % film["fps"],
                "declare fps 12, 24, 25 or 30", "script")
        if not film["on_twos"]:
            add("clayscript-script", "error",
                "on_twos not declared; clay is filmed "
                "on twos, poses held",
                "declare on_twos: true", "script")
        rooms = {s["room"] for s in film["scenes"]}
        if len(rooms) < 2:
            add("clayscript-script", "error",
                "rooms %r; rooms are built by code, "
                "use more than one" % sorted(rooms),
                "build more than one room", "script")
        for scene in film["scenes"]:
            for who in [l["who"] for l in scene["lines"]] \
                    + [m["who"] for m in scene["moves"]]:
                if who not in film["cast"]:
                    add("clayscript-script", "error",
                        "scene %s names %r, not in the cast"
                        % (scene["id"], who),
                        "name only declared cast", "script")
        try:
            measures = [clayscript_measure_scene(film, s)
                        for s in film["scenes"]]
        except (KeyError, TypeError, ValueError) as exc:
            add("clayscript-motion", "error",
                "pose sampling fails: %s" % exc,
                "declare measurable moves", "motion")
            measures = []
        declared_measures = d.get("measures") or []
        if len(declared_measures) != len(measures):
            add("clayscript-motion", "error",
                "%d declared measures for %d scenes"
                % (len(declared_measures), len(measures)),
                "declare one measure per scene", "motion")
        for scene, measure, declared in zip(
                film["scenes"], measures, declared_measures):
            if declared.get("min_gap") != measure["min_gap"] \
                    or declared.get("poses") \
                    != measure["poses"]:
                add("clayscript-motion", "error",
                    "scene %s declares %r, sampling "
                    "measures %r"
                    % (scene["id"], declared, measure),
                    "ship the sampled measures", "motion")
            if measure["min_gap"] is not None \
                    and measure["min_gap"] < -0.02:
                add("clayscript-motion", "error",
                    "scene %s bodies overlap by %.3f "
                    "at %r; no body inside anything"
                    % (scene["id"], -measure["min_gap"],
                       measure["worst"]),
                    "separate the bodies", "motion")
            for who, foot in measure["foot_heights"].items():
                if foot > 0.02:
                    add("clayscript-motion", "error",
                        "scene %s %s foot at %.3f; "
                        "nobody floating"
                        % (scene["id"], who, foot),
                        "plant every foot", "motion")
            for who, step in measure["step_lengths"].items():
                if step > CLAYSCRIPT_MAX_STEP:
                    add("clayscript-motion", "error",
                        "scene %s %s step length %.3f; "
                        "the foot slides — declare real "
                        "steps" % (scene["id"], who, step),
                        "declare real steps", "motion")
        for scene in film["scenes"]:
            spoken = {}
            for line in scene["lines"]:
                span = clayscript_line_seconds(line["text"])
                if line["at"] + span \
                        > scene["seconds"] + 1e-9:
                    add("clayscript-voice", "error",
                        "scene %s %s line needs %.2fs "
                        "from %.2fs, scene is %.2fs"
                        % (scene["id"], line["who"], span,
                           line["at"], scene["seconds"]),
                        "fit dialogue inside its scene",
                        "voice")
                prev = spoken.get(line["who"])
                if prev is not None and line["at"] < prev:
                    add("clayscript-voice", "error",
                        "scene %s %s lines overlap"
                        % (scene["id"], line["who"]),
                        "sequence each speaker", "voice")
                spoken[line["who"]] = line["at"] + span
        captions = clayscript_captions(film)
        if (d.get("captions") or {}).get("count") \
                != len(captions):
            add("clayscript-voice", "error",
                "captions declare %r, script chunks to %d"
                % ((d.get("captions") or {}).get("count"),
                   len(captions)),
                "ship the chunked caption count", "voice")
        for cap in captions:
            if len(cap["text"]) > CLAYSCRIPT_CAPTION_MAX:
                add("clayscript-voice", "error",
                    "caption %r too long to read"
                    % cap["text"],
                    "chunk captions to readable lines",
                    "voice")
        cards = d.get("cards") or {}
        try:
            built = clayscript_cards(film, cards.get("style"))
            if cards.get("talk") != len(built["talk"]) \
                    or cards.get("blinks") != sum(
                        len(v)
                        for v in built["blinks"].values()):
                add("clayscript-cards", "error",
                    "cards declare %r, fallback builds "
                    "%d talk windows and %d blinks"
                    % (cards, len(built["talk"]),
                       sum(len(v)
                           for v in built["blinks"].values())),
                    "ship the built cards counts", "cards")
            if not built["talk"] or not any(
                    built["blinks"].values()):
                add("clayscript-cards", "error",
                    "cards cast must talk and blink",
                    "give the cards cast talk and blinks",
                    "cards")
        except ValueError as exc:
            add("clayscript-cards", "error", str(exc),
                "use a declared card style", "cards")
        cache = clayscript_cache(film,
                                 d.get("previous_hashes"))
        declared_cache = d.get("cache") or {}
        if declared_cache.get("rerender") \
                != cache["rerender"] \
                or declared_cache.get("reused") \
                != cache["reused"]:
            add("clayscript-cache", "error",
                "cache declares %r, scene hashes say "
                "rerender %r reused %r"
                % (declared_cache, cache["rerender"],
                   cache["reused"]),
                "re-render only changed scenes", "cache")
    clay_licence = d.get("clay_licence") or {}
    if clay_licence.get("code") != "MIT":
        add("clayscript-clay-licence", "error",
            "clay licence %r; contract is MIT"
            % clay_licence,
            "keep the MIT contract separate", "licence")
    if clay_licence.get("assets_bundled"):
        add("clayscript-clay-licence", "error",
            "sculpt/scene/font assets bundled; the gate "
            "carries the contract, not the film",
            "do not bundle assets", "licence")
    try:
        outputs = clayscript_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("clayscript-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared = d.get("outputs") or {}
    for kind in ("board", "scenes", "film"):
        got = declared.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("clayscript-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write board + scenes + film", "ship")
        elif got.get("hash") != want.get("hash"):
            add("clayscript-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in CLAYSCRIPT_LOCAL:
        add("clayscript-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    elif d.get("renderer") == "blender-local":
        add("clayscript-blender-host", "warning",
            "renderer is blender-local; the Blender host "
            "path is untested here, only the cards "
            "fallback is measured",
            "render with cards-local or accept the "
            "untested host path", "local")
    if d.get("voice") not in (None, "local", "cards-local",
                              "recorded-local"):
        add("clayscript-local", "error",
            "voice %r; hosted voice stays outside"
            % d.get("voice"),
            "keep voice local", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("clayscript-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry, api key and "
                "remote asset", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _clayscript_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("clayscript-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold",
            "ship")
        compiled = None
    if compiled is not None:
        facts = {"scenes": compiled["scenes"],
                 "seconds": compiled["seconds"],
                 "poses": compiled["poses"],
                 "captions": compiled["captions"],
                 "compile_hash": compiled["compile_hash"],
                 "clayscript_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("clayscript-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["clayscript_ready"] = False
        if complete:
            if rendered != compiled:
                add("clayscript-rendered-mismatch", "error",
                    "rendered clayscript compile differs "
                    "from clayscript_compile output",
                    "ship clayscript_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CLAYSCRIPT_STATUSES:
        add("clayscript-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("clayscript-output-failed", "error",
            "clayscript marked failed",
            "recompile the film; do not ship", "ship")
    return findings, complete, verified, facts


def _clayscript_evaluate(d):
    raw, complete, verified, facts = \
        _clayscript_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "clayscript-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "clayscript-accept-unknown-code",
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


def _clayscript_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("clayscript bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "script",
            "measures", "cards", "captions",
            "previous_hashes", "cache", "renderer",
            "voice", "clay_licence", "account",
            "telemetry", "api_key", "remote_asset",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def clayscript_plan(d):
    """تخطّط بوابة clayscript: board/licence/title/
    stem/script/measures/cards/captions/cache/
    renderer/voice/clay_licence + rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("clayscript", _clayscript_normalise,
                      _clayscript_evaluate, d)


clayscript_check = _gate_check_fn(
    "clayscript", "a", _clayscript_evaluate,
    "clayscript_coverage",
    doc="تتحقق من قاموس :func:`clayscript_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


clayscript_report = _gate_report_fn(
    "clayscript", clayscript_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def clayscript_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    clayscript الخاصة (الكود ثم الشدة بين قوسين)."""
    result = clayscript_check(plan)
    lines = ["clayscript: %d error(s), %d warning(s), "
             "clayscript_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["clayscript_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def clayscript_coverage():
    """ضمانات clayscript الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (الفيلم نص عادي: ترويسة استوديو واحدة
    وطاقم بأنصاف أقطار أجساد وكتلة لكل مشهد، يحلَّل
    أو لا يُشحن، كل خطوة وضعية تؤخذ عينتها قبل
    التصيير فلا جسد داخل شيء ولا أحد عائم ولا قدم
    تنزلق — مقيسًا لا موعودًا، الحوار يوقَّت من
    كلماته ويجب أن يسع مشهده والترجمة تُقطع أسطرًا
    مقروءة، النص نفسه يجمَّع فيلم بطاقات بلا
    Blender: طاقم مرسوم يتكلم ويرمش مُعنوَنًا، كل
    مشهد يُبصم فالمتغير وحده يعاد تصييره وغير
    المتغير يعاد استعماله حرفيًا، عقد MIT وبلا
    منحوتة أو مشهد أو خط أو نص عينة مدمج أو منسوخ
    هنا، تحليل وقياس وتجميع محلية وبلا حساب ولا
    قياس ولا صوت مستضاف)؛ Blender المضيف وأي مضيف
    صوت (xIBBAx/clayvoyant، MIT كما دوّنها القلم،
    عقد فقط) يبقيان خارجًا."""
    return _gate_coverage(CLAYSCRIPT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in CLAYSCRIPT_GUARANTEES])


def _handler(payload):
    """حكم film.clayscript على حزمة معلنة.

    بحمولة فيها title وscript بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("clayscript needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("script") is None:
            raise ValueError(
                "clayscript needs rendered, or "
                "title+script")
        bundle["rendered"] = \
            _clayscript_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = clayscript_report(clayscript_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة فيلم صلصال مكتوب نصًا عاديًا: الفيلم نص عادي بترويسة استوديو واحدة وطاقم بأنصاف أقطار أجساد وكتلة لكل مشهد فيحلَّل أو لا يُشحن، وكل خطوة وضعية تؤخذ عينتها قبل التصيير فلا جسد داخل شيء ولا أحد عائم ولا قدم تنزلق مقيسًا لا موعودًا، والحوار يوقَّت من كلماته ويجب أن يسع مشهده والترجمة تُقطع أسطرًا مقروءة، والنص نفسه يجمَّع فيلم بطاقات بلا Blender بطاقم مرسوم يتكلم ويرمش مُعنوَنًا، وكل مشهد يُبصم فالمتغير وحده يعاد تصييره وغير المتغير يعاد استعماله حرفيًا، وعقد MIT وبلا منحوتة أو مشهد أو خط أو نص عينة مدمج أو منسوخ هنا، وتحليل وقياس وتجميع محلية وبلا حساب ولا قياس عن بُعد ولا صوت مستضاف، والتجميع يُشحن حرفيًا مبصومًا ولوحة مشاهد PNG وبيان وتصدير JSON وCSV قبل الشحن (clayscript script motion voice cards cache licence local ship clay stop-motion on-twos)',
        'board{name}, licence, title, stem, script, measures, cards, captions, previous_hashes, cache, renderer, voice, clay_licence, account, telemetry, api_key, remote_asset, outputs, compile_hash, rendered? | title+script, accepted?'),
}

CLAYSCRIPT_DEMO_SCRIPT = """\
# harbour tea, written as plain text
film: harbour-tea
fps: 24
on_twos: true
cast: girl radius 0.45
cast: boy radius 0.45
scene: s1 room kitchen seconds 4
say: girl at 0.5 "صباح الخير، الشاي جاهز على النار"
move: girl from -1.4,0 to -0.2,0 foot 0 steps 3
move: boy from 1.4,0 to 0.9,0 foot 0 steps 2
say: boy at 1.9 "جاي حالا، خلصت الشغل كله"
scene: s2 room harbour seconds 5
say: boy at 0.4 "بص على المركب وهي راجعة"
move: boy from -0.9,0 to 0.1,0 foot 0 steps 3
move: girl from 1.3,0 to 1.05,0 foot 0 steps 1
say: girl at 2.6 "النهارده البحر هادي وجميل"
scene: s3 room kitchen seconds 3
say: girl at 0.4 "نشرب الشاي ونبدأ اليوم"
move: girl from -0.6,0 to -0.55,0 foot 0 steps 1
move: boy from 0.6,0 to 0.55,0 foot 0 steps 1
"""


def clayscript_demo_bundle():
    film = clayscript_parse(CLAYSCRIPT_DEMO_SCRIPT)
    bundle = {
        "board": {"name": "clayscript-harbour-demo"},
        "licence": "contract-only",
        "title": "clayscript-harbour-demo",
        "stem": "clay/harbour-tea",
        "script": CLAYSCRIPT_DEMO_SCRIPT,
        "renderer": "cards-local",
        "voice": "local",
        "clay_licence": {"code": "MIT",
                         "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = [
        {k: clayscript_measure_scene(film, s)[k]
         for k in ("min_gap", "poses")}
        for s in film["scenes"]]
    cards = clayscript_cards(film, "paper")
    bundle["cards"] = {
        "style": "paper", "talk": len(cards["talk"]),
        "blinks": sum(len(v) for v in
                      cards["blinks"].values())}
    bundle["captions"] = {
        "count": len(clayscript_captions(film))}
    previous = {s["id"]: clayscript_scene_hash(s)
                for s in film["scenes"]}
    previous["s2"] = "0" * 64
    bundle["previous_hashes"] = previous
    cache = clayscript_cache(film, previous)
    bundle["cache"] = {"rerender": cache["rerender"],
                       "reused": cache["reused"]}
    bundle["outputs"] = clayscript_outputs(bundle)
    compiled = _clayscript_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
