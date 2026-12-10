"""مشاهد الفيلم المستخرجة: ست قدرات إطار حتمية.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نماذج
القلم الحي عند نقطة التثبيت 3a9a48c (``film_word_timeline``،
``film_wireframe_reveal``، ``film_evidence_wall``،
``film_painting_reveal``، ``film_pov_shot``،
``film_storyboard``): الفكرة العامة المشتركة — خطة موقّتة
مفحوصة الحدود، ثم إطار دالة نقية في الزمن ``t`` وحده،
فيعطي نفس ``t`` نفس الإطار دائمًا (seek حتمي).

التنفيذ هنا من الصفر وبالمكتبة القياسية فقط: لا استيراد من
القلم، لا نسخ حرفي، لا PIL ولا ffmpeg. الناتج وصف إطار JSON
(عناصر بإحداثيات وشفافية ونص) يرسمه أي محرّك لاحقًا؛
الوردة عندها ``film_render`` و``production_storyboard``
أصلًا فلا يُكرَّران هنا — هذه المشاهد الناقصة فقط.
"""

import math

# ---------------------------------------------------------- أدوات مشتركة

def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(float(v))


def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _smooth(x):
    x = _clamp(x)
    return x * x * (3.0 - 2.0 * x)


def _lerp(a, b, f):
    return a + (b - a) * f


def _r(v):
    return round(float(v), 4)


def _frame(capability, t, width, height, elements, extra=None):
    """غلاف إطار موحّد + فحص حدود كل عنصر وشفافيته."""
    findings = []
    for el in elements:
        x, y = el.get("x", 0.0), el.get("y", 0.0)
        w, h = el.get("w", 0.0), el.get("h", 0.0)
        if x < -0.01 or y < -0.01 or x + w > width + 0.01 \
                or y + h > height + 0.01:
            findings.append({"code": "out-of-bounds", "severity": "error",
                             "element": el.get("id"),
                             "message": "العنصر %r خارج الإطار"
                                        % el.get("id")})
        op = el.get("opacity", 1.0)
        if not 0.0 <= op <= 1.0:
            findings.append({"code": "bad-opacity", "severity": "error",
                             "element": el.get("id"),
                             "message": "شفافية %r خارج [0,1]"
                                        % el.get("id")})
    out = {"capability": capability, "t": _r(t),
           "width": int(width), "height": int(height),
           "elements": elements,
           "check": {"ok": not findings, "findings": findings}}
    if extra:
        out.update(extra)
    return out


def _el(eid, kind, x, y, w, h, opacity=1.0, **kw):
    el = {"id": str(eid), "kind": kind, "x": _r(x), "y": _r(y),
          "w": _r(w), "h": _r(h), "opacity": _r(_clamp(opacity))}
    el.update(kw)
    return el


def _check_canvas(fps, width, height, who):
    if int(fps) <= 0:
        raise ValueError("%s: fps must be positive" % who)
    if int(width) <= 0 or int(height) <= 0:
        raise ValueError("%s: width/height must be positive" % who)


def _words_of_line(text, start, end):
    """قسّم سطرًا إلى كلمات موقّتة بالتساوي داخل [start, end]."""
    toks = str(text).split()
    if not toks:
        return []
    step = (end - start) / len(toks)
    return [{"w": tok, "start": _r(start + i * step),
             "end": _r(start + (i + 1) * step)}
            for i, tok in enumerate(toks)]


def _caption_elements(words, t, width, y, prefix="cap"):
    """عناصر كلمات تظهر تباعًا؛ المنطوقة الآن مميّزة."""
    if not words:
        return []
    widths = [max(28.0, 13.0 * len(w["w"]) + 14.0) for w in words]
    total = sum(widths) + 8.0 * (len(words) - 1)
    scale = min(1.0, (width - 32.0) / total) if total > 0 else 1.0
    x = (width - total * scale) / 2.0
    out = []
    for i, (word, ww) in enumerate(zip(words, widths)):
        wpx = ww * scale
        if t < word["start"]:
            state, op = "upcoming", 0.35
        elif t < word["end"]:
            state, op = "active", 1.0
        else:
            state, op = "spoken", 0.9
        out.append(_el("%s-%d" % (prefix, i), "word", x, y, wpx, 34,
                       op, text=word["w"], state=state))
        x += wpx + 8.0 * scale
    return out


# ------------------------------------------------- 1) الخط الزمني للكلمات

def word_timeline_plan(scenes, cues=None, fps=24, width=540, height=960):
    """عمود فقري واحد: مشاهد متلاصقة، كلمات داخل مشهدها تنطق سطرها.

    ``cues`` إشارات مربوطة بكلمة: ``{"scene", "word_index", "label"}``.
    """
    _check_canvas(fps, width, height, "word_timeline")
    if not scenes:
        raise ValueError("word_timeline: at least one scene is required")
    rows, seen, prev_end = [], set(), None
    for scene in scenes:
        sid = str(scene.get("scene", "")).strip()
        if not sid or sid in seen:
            raise ValueError("word_timeline: scene ids unique/non-empty")
        seen.add(sid)
        say = str(scene.get("say", "")).strip()
        if not say:
            raise ValueError("word_timeline: scene %s needs say" % sid)
        start, end = scene.get("start"), scene.get("end")
        if not _is_num(start) or not _is_num(end) \
                or not 0 <= float(start) < float(end):
            raise ValueError("word_timeline: scene %s needs "
                             "0 <= start < end" % sid)
        start, end = float(start), float(end)
        if prev_end is not None and abs(start - prev_end) > 0.001:
            raise ValueError("word_timeline: scene %s must start where "
                             "the previous ended" % sid)
        prev_end = end
        words = scene.get("words") or []
        if not words:
            raise ValueError("word_timeline: scene %s needs words" % sid)
        wrows, last = [], start
        for word in words:
            ws, we = word.get("start"), word.get("end")
            if not str(word.get("w", "")).strip() or not _is_num(ws) \
                    or not _is_num(we) or not start <= float(ws) \
                    < float(we) <= end or float(ws) < last - 0.001:
                raise ValueError("word_timeline: scene %s words must be "
                                 "ordered inside the scene" % sid)
            last = float(we)
            wrows.append({"w": str(word["w"]), "start": _r(ws),
                          "end": _r(we)})
        if [w["w"] for w in wrows] != say.split():
            raise ValueError("word_timeline: scene %s words must spell "
                             "the say line" % sid)
        rows.append({"scene": sid, "say": say, "start": _r(start),
                     "end": _r(end), "words": wrows,
                     "mouth": str(scene.get("mouth", "open"))})
    cue_rows = []
    by_id = {r["scene"]: r for r in rows}
    for cue in cues or []:
        sid = str(cue.get("scene", ""))
        idx = cue.get("word_index")
        if sid not in by_id or not isinstance(idx, int) \
                or not 0 <= idx < len(by_id[sid]["words"]) \
                or not str(cue.get("label", "")).strip():
            raise ValueError("word_timeline: cue needs a real scene, "
                             "word_index and label")
        cue_rows.append({"scene": sid, "word_index": idx,
                         "label": str(cue["label"]),
                         "at": by_id[sid]["words"][idx]["start"]})
    return {"capability": "edit.word_timeline", "fps": int(fps),
            "width": int(width), "height": int(height),
            "duration_s": rows[-1]["end"], "scenes": rows,
            "cues": cue_rows,
            "drives": ["captions", "animation_cues", "sfx",
                       "mouth_shapes"]}


def check_word_alignment(plan, measured, tolerance=0.04):
    """قارن توقيتات مقاسة بالعمود: وسيط الخطأ ونسبة المطابقة."""
    planned = [w for s in plan["scenes"] for w in s["words"]]
    if not measured:
        raise ValueError("word_timeline: measured must be non-empty")
    errors, matched = [], 0
    for i, row in enumerate(measured):
        if i >= len(planned) or not _is_num(row.get("start")):
            continue
        err = abs(float(row["start"]) - planned[i]["start"])
        errors.append(err)
        if str(row.get("w", "")) == planned[i]["w"] \
                and err <= float(tolerance):
            matched += 1
    errors.sort()
    median = errors[len(errors) // 2] if errors else None
    return {"planned": len(planned), "measured": len(measured),
            "matched": matched,
            "match_ratio": _r(matched / len(planned)) if planned else 0,
            "median_error_s": _r(median) if median is not None else None,
            "tolerance_s": float(tolerance),
            "ok": bool(planned) and matched == len(planned)}


def word_timeline_frame(plan, t):
    """إطار: شريحة المشهد + كلماته بحالاتها + وميض إشارة + فم."""
    t = _clamp(float(t), 0.0, plan["duration_s"])
    scene = next((s for s in plan["scenes"] if t < s["end"]),
                 plan["scenes"][-1])
    w, h = plan["width"], plan["height"]
    els = [_el("backdrop", "backdrop", 0, 0, w, h, 1.0),
           _el("scene-chip", "chip", 24, 40, 180, 36, 0.95,
               text=scene["scene"])]
    els += _caption_elements(scene["words"], t, w, h * 0.62)
    active = next((i for i, wd in enumerate(scene["words"])
                   if wd["start"] <= t < wd["end"]), None)
    if active is not None:
        cap = els[2 + active]
        els.append(_el("active-underline", "underline", cap["x"],
                       cap["y"] + 40, cap["w"], 4, 1.0))
        for cue in plan["cues"]:
            if cue["scene"] == scene["scene"] \
                    and cue["word_index"] == active:
                frac = (t - scene["words"][active]["start"]) / max(
                    0.001, scene["words"][active]["end"]
                    - scene["words"][active]["start"])
                els.append(_el("cue", "cue-chip", w / 2 - 70, h * 0.3,
                               140, 40, 0.55 + 0.45 * math.sin(
                                   math.pi * _clamp(frac)),
                               text=cue["label"]))
    els.append(_el("mouth", "mouth", w / 2 - 30, h * 0.45, 60, 24,
                   1.0, shape=scene["mouth"] if active is not None
                   else "closed"))
    return _frame("edit.word_timeline", t, w, h, els,
                  {"scene": scene["scene"], "active_word": active})


# ------------------------------------------------- 2) كشف الوايرفريم

_WF_KINDS = ("panel", "button", "progress")


def wireframe_reveal_plan(elements, fps=60, width=1920, height=1080,
                          draw_seconds=3.0, land_seconds=2.0,
                          hold_seconds=3.0):
    """واجهة ترسم نفسها: محيط كل عنصر ثم هبوط زجاجه ثم ثبات للقراءة."""
    _check_canvas(fps, width, height, "wireframe_reveal")
    if float(draw_seconds) <= 0 or float(land_seconds) <= 0:
        raise ValueError("wireframe_reveal: draw/land must be positive")
    if float(hold_seconds) < 1.0:
        raise ValueError("wireframe_reveal: hold must be at least 1s")
    if not elements:
        raise ValueError("wireframe_reveal: at least one element")
    rows, seen = [], set()
    for el in elements:
        eid = str(el.get("id", "")).strip()
        kind = str(el.get("kind", "panel"))
        x, y, ew, eh = (el.get(k) for k in ("x", "y", "w", "h"))
        if not eid or eid in seen or kind not in _WF_KINDS:
            raise ValueError("wireframe_reveal: ids unique, kind in %s"
                             % (_WF_KINDS,))
        seen.add(eid)
        if not all(_is_num(v) for v in (x, y, ew, eh)) \
                or float(ew) <= 0 or float(eh) <= 0 \
                or float(x) < 0 or float(y) < 0 \
                or float(x) + float(ew) > width \
                or float(y) + float(eh) > height:
            raise ValueError("wireframe_reveal: element %s must sit "
                             "inside the frame" % eid)
        rows.append({"id": eid, "kind": kind, "x": _r(x), "y": _r(y),
                     "w": _r(ew), "h": _r(eh),
                     "label": str(el.get("label", ""))})
    n = len(rows)
    for i, row in enumerate(rows):
        row["draw_start"] = _r(draw_seconds * i / n)
        row["draw_end"] = _r(draw_seconds * (i + 1) / n)
        row["land_start"] = row["draw_end"]
        row["land_end"] = _r(row["draw_end"] + land_seconds / n)
    total = float(draw_seconds) + float(land_seconds) \
        + float(hold_seconds)
    return {"capability": "visual.wireframe_reveal", "fps": int(fps),
            "width": int(width), "height": int(height),
            "duration_s": _r(total),
            "phases": {"draw_end": _r(draw_seconds),
                       "land_end": _r(draw_seconds + land_seconds),
                       "hold_end": _r(total)},
            "elements": rows,
            "total_frames": int(round(total * int(fps)))}


def wireframe_reveal_frame(plan, t):
    """إطار: محيط يُرسم بطوله، زجاج يهبط بعده، كنس/امتلاء في الثبات."""
    t = _clamp(float(t), 0.0, plan["duration_s"])
    w, h = plan["width"], plan["height"]
    hold_start = plan["phases"]["land_end"]
    els = [_el("ground", "backdrop", 0, 0, w, h, 1.0)]
    for row in plan["elements"]:
        span = max(0.001, row["draw_end"] - row["draw_start"])
        draw_frac = _clamp((t - row["draw_start"]) / span)
        perim = 2.0 * (row["w"] + row["h"])
        els.append(_el(row["id"] + ":outline", "outline",
                       row["x"], row["y"], row["w"], row["h"],
                       1.0 if draw_frac > 0 else 0.0,
                       draw_frac=_r(draw_frac),
                       drawn_length=_r(perim * draw_frac),
                       perimeter=_r(perim)))
        lspan = max(0.001, row["land_end"] - row["land_start"])
        land = _smooth((t - row["land_start"]) / lspan) \
            if draw_frac >= 1.0 else 0.0
        shrink = (1.0 - land) * 0.06
        els.append(_el(row["id"] + ":glass", row["kind"],
                       row["x"] + row["w"] * shrink / 2,
                       row["y"] + row["h"] * shrink / 2,
                       row["w"] * (1 - shrink),
                       row["h"] * (1 - shrink), land,
                       text=row["label"], landed=land >= 1.0))
        if t >= hold_start and row["kind"] in ("button", "progress"):
            hf = _clamp((t - hold_start)
                        / max(0.001, plan["duration_s"] - hold_start))
            if row["kind"] == "progress":
                els.append(_el(row["id"] + ":fill", "progress-fill",
                               row["x"], row["y"], row["w"] * hf,
                               row["h"], 0.9, fill_frac=_r(hf)))
            else:
                sx = row["x"] + (row["w"] - 40) * hf
                els.append(_el(row["id"] + ":sweep", "light-sweep",
                               sx, row["y"], 40, row["h"],
                               0.5 * math.sin(math.pi * hf)))
    return _frame("visual.wireframe_reveal", t, w, h, els,
                  {"phase": "draw" if t < plan["phases"]["draw_end"]
                   else "land" if t < hold_start else "hold"})


# ------------------------------------------------- 3) جدار الأدلة

_EW_KINDS = ("photo", "clipping", "document", "card", "counter",
             "stamp", "map", "title")
_EW_VIEW_W, _EW_VIEW_H, _EW_EASE_S = 0.45, 0.5333, 0.8


def evidence_wall_plan(lines, items, strings=None, fps=24, width=540,
                       height=960):
    """جدار أدلة: كاميرا واحدة تتنقل بين أبطال الأسطر، خيوط وعلامات.

    إحداثيات العناصر كسور من الجدار [0,1]. كل سطر
    ``{"text","start","end","hero"}`` وبطله عنصر موجود؛
    سنوات الأبطال لا تتراجع (فحص تسلسل زمني).
    """
    _check_canvas(fps, width, height, "evidence_wall")
    if not items or not lines:
        raise ValueError("evidence_wall: items and lines required")
    rows, seen = [], set()
    for item in items:
        iid = str(item.get("id", "")).strip()
        kind = str(item.get("kind", "card"))
        x, y, iw, ih = (item.get(k) for k in ("x", "y", "w", "h"))
        if not iid or iid in seen or kind not in _EW_KINDS:
            raise ValueError("evidence_wall: ids unique, kind known")
        seen.add(iid)
        if not all(_is_num(v) for v in (x, y, iw, ih)) \
                or not 0 <= float(x) < 1 or not 0 <= float(y) < 1 \
                or float(iw) <= 0 or float(ih) <= 0 \
                or float(x) + float(iw) > 1 \
                or float(y) + float(ih) > 1:
            raise ValueError("evidence_wall: item %s outside wall" % iid)
        row = {"id": iid, "kind": kind, "x": _r(x), "y": _r(y),
               "w": _r(iw), "h": _r(ih),
               "label": str(item.get("label", ""))}
        if _is_num(item.get("year")):
            row["year"] = int(item["year"])
        if _is_num(item.get("value")):
            row["value"] = float(item["value"])
        rows.append(row)
    by_id = {r["id"]: r for r in rows}
    line_rows, prev_end, last_year = [], 0.0, None
    for line in lines:
        text = str(line.get("text", "")).strip()
        start, end = line.get("start"), line.get("end")
        hero = str(line.get("hero", ""))
        if not text or hero not in by_id or not _is_num(start) \
                or not _is_num(end) or not prev_end <= float(start) \
                < float(end):
            raise ValueError("evidence_wall: lines ordered with a "
                             "real hero each")
        year = by_id[hero].get("year")
        if year is not None and last_year is not None \
                and year < last_year:
            raise ValueError("evidence_wall: hero years must not run "
                             "backwards (%s)" % hero)
        if year is not None:
            last_year = year
        prev_end = float(end)
        line_rows.append({"text": text, "start": _r(start),
                          "end": _r(end), "hero": hero,
                          "words": _words_of_line(text, float(start),
                                                  float(end))})
    string_rows = []
    for pair in strings or []:
        a, b = str(pair[0]), str(pair[1])
        if a not in by_id or b not in by_id or a == b:
            raise ValueError("evidence_wall: strings join real items")
        string_rows.append([a, b])
    return {"capability": "visual.evidence_wall", "fps": int(fps),
            "width": int(width), "height": int(height),
            "duration_s": line_rows[-1]["end"], "items": rows,
            "lines": line_rows, "strings": string_rows}


def _ew_centre(item):
    cx = _clamp(item["x"] + item["w"] / 2,
                _EW_VIEW_W / 2, 1 - _EW_VIEW_W / 2)
    cy = _clamp(item["y"] + item["h"] / 2,
                _EW_VIEW_H / 2, 1 - _EW_VIEW_H / 2)
    return cx, cy


def evidence_wall_frame(plan, t):
    """إطار: كاميرا تنساب لبطل السطر، عناصر مقصوصة، بقعة ضوء، ترجمة."""
    t = _clamp(float(t), 0.0, plan["duration_s"])
    w, h = plan["width"], plan["height"]
    by_id = {r["id"]: r for r in plan["items"]}
    idx = next((i for i, ln in enumerate(plan["lines"])
                if t < ln["end"]), len(plan["lines"]) - 1)
    line = plan["lines"][idx]
    cur = _ew_centre(by_id[line["hero"]])
    if idx == 0:
        cam = cur
    else:
        prev = _ew_centre(by_id[plan["lines"][idx - 1]["hero"]])
        f = _smooth((t - line["start"]) / _EW_EASE_S)
        cam = (_lerp(prev[0], cur[0], f), _lerp(prev[1], cur[1], f))
    left, top = cam[0] - _EW_VIEW_W / 2, cam[1] - _EW_VIEW_H / 2

    def project(item):
        x = (item["x"] - left) / _EW_VIEW_W * w
        y = (item["y"] - top) / _EW_VIEW_H * h
        return x, y, item["w"] / _EW_VIEW_W * w, \
            item["h"] / _EW_VIEW_H * h

    els = [_el("wall", "backdrop", 0, 0, w, h, 1.0)]
    for a, b in plan["strings"]:
        ax, ay, aw, ah = project(by_id[a])
        bx, by, bw, bh = project(by_id[b])
        x1 = _clamp(ax + aw / 2, 0, w)
        y1 = _clamp(ay + ah / 2, 0, h)
        x2 = _clamp(bx + bw / 2, 0, w)
        y2 = _clamp(by + bh / 2, 0, h)
        els.append(_el("string:%s-%s" % (a, b), "string",
                       min(x1, x2), min(y1, y2),
                       abs(x2 - x1), abs(y2 - y1), 0.9,
                       x2=_r(x2), y2=_r(y2)))
    for item in plan["items"]:
        x, y, iw, ih = project(item)
        if x + iw < 0 or y + ih < 0 or x > w or y > h:
            continue
        cx, cy = max(0.0, x), max(0.0, y)
        cw = min(w, x + iw) - cx
        ch = min(h, y + ih) - cy
        kw = {"text": item["label"], "hero": item["id"] == line["hero"],
              "clipped": bool(cx != x or cy != y or cw != iw or ch != ih)}
        if item["kind"] == "counter" and "value" in item:
            roll = _smooth((t - line["start"]) / 0.9) \
                if item["id"] == line["hero"] else \
                (1.0 if t >= line["start"] else 0.0)
            kw["counter_value"] = _r(item["value"] * roll)
        if item["kind"] == "stamp":
            pop = _clamp((t - line["start"]) / 0.25) \
                if item["id"] == line["hero"] else 1.0
            kw["pop_scale"] = _r(1.6 - 0.6 * _smooth(pop))
            kw["landed"] = pop >= 1.0
        els.append(_el(item["id"], item["kind"], cx, cy, cw, ch,
                       1.0 if kw["hero"] else 0.82, **kw))
    hx, hy, hw, hh = project(by_id[line["hero"]])
    sx, sy = _clamp(hx + hw / 2 - 190, 0, w - 380), \
        _clamp(hy + hh / 2 - 190, 0, h - 380)
    els.append(_el("spotlight", "spotlight", sx, sy, 380, 380, 0.35,
                   hero=line["hero"]))
    els += _caption_elements(line["words"], t, w, h - 90)
    return _frame("visual.evidence_wall", t, w, h, els,
                  {"line": idx, "hero": line["hero"],
                   "camera": {"cx": _r(cam[0]), "cy": _r(cam[1])}})


# ------------------------------------------------- 4) كشف اللوحة

_PR_LIVING = ("sway", "shimmer", "drift")


def painting_reveal_plan(strokes, washes=None, living=None, lines=None,
                         fps=24, width=540, height=960, duration_s=8.0,
                         pencil_frac=0.35, colour_frac=0.4):
    """لوحة ترسم نفسها: رصاص من الأعلى، لون يصعد، خطوط تذوب، حياة.

    نقاط الضربات كسور من اللوحة؛ الغسلات مستطيلات/بيضاويات
    بكسور أيضًا؛ ``lines`` ترجمة موقّتة اختيارية.
    """
    _check_canvas(fps, width, height, "painting_reveal")
    if float(duration_s) <= 0 or not 0 < float(pencil_frac) < 1 \
            or not 0 < float(colour_frac) < 1 \
            or float(pencil_frac) + float(colour_frac) >= 1:
        raise ValueError("painting_reveal: duration positive, phase "
                         "fractions inside (0,1) leaving a living tail")
    if not strokes:
        raise ValueError("painting_reveal: at least one stroke")
    srows, seen = [], set()
    for stroke in strokes:
        sid = str(stroke.get("id", "")).strip()
        pts = stroke.get("points") or []
        if not sid or sid in seen or len(pts) < 2 or any(
                len(p) != 2 or not all(_is_num(v) for v in p)
                or not 0 <= float(p[0]) <= 1
                or not 0 <= float(p[1]) <= 1 for p in pts):
            raise ValueError("painting_reveal: stroke %s needs >=2 "
                             "points inside the canvas" % sid)
        seen.add(sid)
        srows.append({"id": sid,
                      "points": [[_r(p[0]), _r(p[1])] for p in pts],
                      "top": min(float(p[1]) for p in pts)})
    srows.sort(key=lambda r: (r["top"], r["id"]))  # جزر من الأعلى
    pencil_end = float(duration_s) * float(pencil_frac)
    for i, row in enumerate(srows):
        row["draw_start"] = _r(pencil_end * i / len(srows))
        row["draw_end"] = _r(pencil_end * (i + 1) / len(srows))
        del row["top"]
    wrows = []
    for wash in washes or []:
        kind = str(wash.get("kind", "rect"))
        x, y, ww, wh = (wash.get(k) for k in ("x", "y", "w", "h"))
        if kind not in ("rect", "ellipse") or not all(
                _is_num(v) for v in (x, y, ww, wh)) \
                or float(x) < 0 or float(y) < 0 or float(ww) <= 0 \
                or float(wh) <= 0 or float(x) + float(ww) > 1 \
                or float(y) + float(wh) > 1:
            raise ValueError("painting_reveal: wash inside canvas")
        wrows.append({"id": str(wash.get("id", "wash-%d" % len(wrows))),
                      "kind": kind, "x": _r(x), "y": _r(y),
                      "w": _r(ww), "h": _r(wh),
                      "color": str(wash.get("color", "gold"))})
    lrows = []
    for live in living or []:
        kind = str(live.get("kind", "sway"))
        if kind not in _PR_LIVING or not all(
                _is_num(live.get(k)) for k in ("x", "y", "r")) \
                or not 0 <= float(live["x"]) <= 1 \
                or not 0 <= float(live["y"]) <= 1 \
                or not 0 < float(live["r"]) <= 0.25:
            raise ValueError("painting_reveal: living shape invalid")
        lrows.append({"id": str(live.get("id", "live-%d" % len(lrows))),
                      "kind": kind, "x": _r(live["x"]),
                      "y": _r(live["y"]), "r": _r(live["r"])})
    line_rows = []
    for line in lines or []:
        if not str(line.get("text", "")).strip() \
                or not _is_num(line.get("start")) \
                or not _is_num(line.get("end")) \
                or not 0 <= float(line["start"]) < float(line["end"]) \
                <= float(duration_s):
            raise ValueError("painting_reveal: lines inside duration")
        line_rows.append({"text": str(line["text"]),
                          "start": _r(line["start"]),
                          "end": _r(line["end"]),
                          "words": _words_of_line(
                              line["text"], float(line["start"]),
                              float(line["end"]))})
    return {"capability": "visual.painting_reveal", "fps": int(fps),
            "width": int(width), "height": int(height),
            "duration_s": _r(duration_s),
            "phases": {"pencil_end": _r(pencil_end),
                       "colour_end": _r(pencil_end + float(duration_s)
                                         * float(colour_frac))},
            "strokes": srows, "washes": wrows, "living": lrows,
            "lines": line_rows}


def _partial_polyline(points, frac):
    """أول ``frac`` من طول الخط المتعدد، بنقطة قطع مستوفاة."""
    if frac <= 0:
        return []
    segs = [math.hypot(points[i + 1][0] - points[i][0],
                       points[i + 1][1] - points[i][1])
            for i in range(len(points) - 1)]
    target = sum(segs) * _clamp(frac)
    out, walked = [list(points[0])], 0.0
    for i, seg in enumerate(segs):
        if walked + seg <= target:
            out.append(list(points[i + 1]))
            walked += seg
        else:
            f = (target - walked) / seg if seg else 0.0
            out.append([_lerp(points[i][0], points[i + 1][0], f),
                        _lerp(points[i][1], points[i + 1][1], f)])
            break
    return [[_r(x), _r(y)] for x, y in out]


def painting_reveal_frame(plan, t):
    """إطار: ضربات جزئية، غسلات تحت خط ماء صاعد، ذوبان، حياة، زوم."""
    t = _clamp(float(t), 0.0, plan["duration_s"])
    w, h = plan["width"], plan["height"]
    p_end, c_end = plan["phases"]["pencil_end"], \
        plan["phases"]["colour_end"]
    colour_f = _smooth((t - p_end) / max(0.001, c_end - p_end))
    waterline = 1.0 - colour_f          # اللون يصعد من الأسفل
    zoom = 1.0 + 0.12 * _smooth(t / plan["duration_s"])

    def px(fx, fy):
        return _clamp((fx - 0.5) * zoom + 0.5) * w, \
            _clamp((fy - 0.5) * zoom + 0.5) * h

    els = [_el("paper", "backdrop", 0, 0, w, h, 1.0)]
    for wash in plan["washes"]:
        visible_top = max(wash["y"], waterline)
        if visible_top >= wash["y"] + wash["h"]:
            continue
        x1, y1 = px(wash["x"], visible_top)
        x2, y2 = px(wash["x"] + wash["w"], wash["y"] + wash["h"])
        els.append(_el(wash["id"], "wash-" + wash["kind"], x1, y1,
                       max(0.0, x2 - x1), max(0.0, y2 - y1),
                       0.25 + 0.75 * colour_f, color=wash["color"],
                       waterline=_r(waterline)))
    for live in plan["living"]:
        alive = _smooth((t - c_end)
                        / max(0.001, plan["duration_s"] - c_end))
        phase = 2 * math.pi * t / 2.4 + live["x"] * 6.0
        dx = 0.012 * math.sin(phase) * alive \
            if live["kind"] in ("sway", "drift") else 0.0
        dy = -0.01 * alive if live["kind"] == "drift" else 0.0
        cx, cy = px(live["x"] + dx, live["y"] + dy)
        r = live["r"] * w * zoom
        op = 0.55 + 0.45 * alive if live["kind"] != "shimmer" else \
            0.4 + 0.6 * abs(math.sin(phase)) * max(alive, 0.2)
        els.append(_el(live["id"], "living-" + live["kind"],
                       _clamp(cx - r, 0, w), _clamp(cy - r, 0, h),
                       min(2 * r, w - _clamp(cx - r, 0, w)),
                       min(2 * r, h - _clamp(cy - r, 0, h)), op))
    pencil_op = 1.0 - 0.85 * colour_f  # الخطوط تذوب مع اللون
    for stroke in plan["strokes"]:
        span = max(0.001, stroke["draw_end"] - stroke["draw_start"])
        frac = _clamp((t - stroke["draw_start"]) / span)
        if frac <= 0:
            continue
        pts = _partial_polyline(stroke["points"], frac)
        xs = [px(p[0], p[1])[0] for p in pts]
        ys = [px(p[0], p[1])[1] for p in pts]
        els.append(_el(stroke["id"], "pencil-stroke", min(xs), min(ys),
                       max(xs) - min(xs), max(ys) - min(ys), pencil_op,
                       points=[[ _r(x), _r(y)] for x, y in zip(xs, ys)],
                       draw_frac=_r(frac)))
    line = next((ln for ln in plan["lines"] if ln["start"] <= t
                 < ln["end"]), None)
    if line:
        els += _caption_elements(line["words"], t, w, h - 90)
    phase = "pencil" if t < p_end else "colour" if t < c_end \
        else "living"
    return _frame("visual.painting_reveal", t, w, h, els,
                  {"phase": phase, "zoom": _r(zoom),
                   "waterline": _r(waterline)})


# ------------------------------------------------- 5) لقطة وجهة النظر

_POV_EXPRESSIONS = ("neutral", "smile", "sad", "cry", "shock", "angry")
_POV_PROPS = ("pan", "letter", "mug", "lantern", "pick")


def safe_area_check(elements, grips, margin=0.05):
    """رؤوس/أيدٍ/أغراض داخل منطقة الأمان، والأيدي تمسك ما تحمله.

    الإحداثيات كسور من الإطار؛ ``grips`` ثلاثيات
    ``(hand_id, prop_id, max_dist)``.
    """
    if not 0 <= float(margin) < 0.5:
        raise ValueError("pov_shot: margin in [0, 0.5)")
    pos = {}
    for el in elements:
        eid = str(el.get("id", "")).strip()
        kind = str(el.get("kind", ""))
        x, y = el.get("x"), el.get("y")
        if not eid or eid in pos or kind not in (
                "head", "hand", "prop", "caption"):
            raise ValueError("pov_shot: element ids unique, kind known")
        if not _is_num(x) or not _is_num(y) \
                or not margin <= float(x) <= 1 - margin \
                or not margin <= float(y) <= 1 - margin:
            raise ValueError("pov_shot: element outside safe area: %s"
                             % eid)
        pos[eid] = (kind, float(x), float(y))
    if not pos:
        raise ValueError("pov_shot: need at least one element")
    checked = []
    for hand, prop, max_dist in grips or []:
        if hand not in pos or prop not in pos \
                or pos[hand][0] != "hand" or pos[prop][0] != "prop":
            raise ValueError("pov_shot: grip pairs a hand with a prop")
        dist = math.hypot(pos[hand][1] - pos[prop][1],
                          pos[hand][2] - pos[prop][2])
        if dist > float(max_dist):
            raise ValueError("pov_shot: hand %s too far from %s"
                             % (hand, prop))
        checked.append({"hand": hand, "prop": prop,
                        "distance": _r(dist)})
    return {"ok": True, "elements": len(pos), "grips": checked,
            "margin": float(margin)}


def pov_shot_plan(lines, duration_s, fps=24, width=540, height=960,
                  margin=0.05):
    """الكاميرا هي الشخصية: وجه يقابلها يتفاعل، يدا المشاهد تمسكان غرضًا."""
    _check_canvas(fps, width, height, "pov_shot")
    if float(duration_s) <= 0 or not lines:
        raise ValueError("pov_shot: duration positive, lines required")
    rows, prev_end = [], 0.0
    for line in lines:
        text = str(line.get("text", "")).strip()
        start, end = line.get("start"), line.get("end")
        expr = str(line.get("expression", "neutral"))
        prop = str(line.get("prop", "letter"))
        if not text or expr not in _POV_EXPRESSIONS \
                or prop not in _POV_PROPS or not _is_num(start) \
                or not _is_num(end) or not prev_end <= float(start) \
                < float(end) <= float(duration_s):
            raise ValueError("pov_shot: lines ordered inside duration "
                             "with known expression/prop")
        prev_end = float(end)
        rows.append({"text": text, "start": _r(start), "end": _r(end),
                     "expression": expr, "prop": prop,
                     "words": _words_of_line(text, float(start),
                                             float(end))})
    geometry = [
        {"id": "head", "kind": "head", "x": 0.5, "y": 0.34},
        {"id": "hand-left", "kind": "hand", "x": 0.36, "y": 0.88},
        {"id": "hand-right", "kind": "hand", "x": 0.64, "y": 0.88},
        {"id": "prop", "kind": "prop", "x": 0.5, "y": 0.86},
        {"id": "caption", "kind": "caption", "x": 0.5, "y": 0.62},
    ]
    check = safe_area_check(
        geometry, [("hand-left", "prop", 0.2),
                   ("hand-right", "prop", 0.2)], margin)
    return {"capability": "direct.pov_shot", "fps": int(fps),
            "width": int(width), "height": int(height),
            "duration_s": _r(duration_s), "margin": float(margin),
            "geometry": geometry, "safe_area": check, "lines": rows}


_MOUTH = {"neutral": ("flat", 0.0), "smile": ("arc-up", 0.6),
          "sad": ("arc-down", -0.5), "cry": ("arc-down", -0.8),
          "shock": ("open-o", 1.0), "angry": ("flat", -0.3)}


def pov_shot_frame(plan, t):
    """إطار: وجه بتعبير السطر، يدان على الغرض، كلمات تظهر تباعًا."""
    t = _clamp(float(t), 0.0, plan["duration_s"])
    w, h = plan["width"], plan["height"]
    line = next((ln for ln in plan["lines"]
                 if ln["start"] <= t < ln["end"]), None)
    # التفاعل يقع على أول كلمة: قبلها وجه محايد
    expr = line["expression"] if line and t >= line["start"] + 0.12 \
        else "neutral"
    push = 1.0 + 0.06 * _smooth(
        (t - line["start"]) / max(0.001, line["end"] - line["start"])) \
        if line else 1.0
    face_r = 0.21 * w * push
    els = [_el("backdrop", "backdrop", 0, 0, w, h, 1.0),
           _el("face", "face", w / 2 - face_r, 0.34 * h - face_r,
               2 * face_r, 2 * face_r, 1.0, expression=expr)]
    eye_dy = -0.03 * h if expr == "shock" else 0.0
    for side, ex in (("left", 0.42), ("right", 0.58)):
        els.append(_el("eye-" + side, "eye", ex * w - 12,
                       0.32 * h + eye_dy - 8, 24, 16, 1.0,
                       tear=expr == "cry"))
    shape, curve = _MOUTH[expr]
    els.append(_el("mouth", "mouth", w / 2 - 34, 0.42 * h, 68, 22,
                   1.0, shape=shape, curve=curve))
    prop = line["prop"] if line else plan["lines"][0]["prop"]
    els.append(_el("prop", "prop", w / 2 - 70, 0.80 * h, 140, 90,
                   1.0, prop=prop))
    for side, hx in (("left", 0.36), ("right", 0.64)):
        els.append(_el("hand-" + side, "hand", hx * w - 34,
                       0.88 * h - 26, 68, 52, 1.0, gripping="prop"))
    if line:
        els += _caption_elements(line["words"], t, w, 0.62 * h)
    return _frame("direct.pov_shot", t, w, h, els,
                  {"expression": expr, "prop": prop,
                   "push_in": _r(push)})


# ------------------------------------------------- 6) نواة الستوري بورد

TRANSITIONS = ("cut", "crossfade", "wipe-left", "wipe-right",
               "wipe-up", "wipe-down", "fade-black")
_TRANSITION_S = 0.5


def storyboard_core_plan(shots, title="", fps=24, width=1080,
                         height=1920):
    """قائمة لقطات موقّتة بإطارات دقيقة: مجموعها = round(total*fps).

    ``transition`` هي كيفية خروج اللقطة إلى التالية؛ أول لقطة
    يمكن أن تكون ملصق الفيلم (إطار صفر).
    """
    _check_canvas(fps, width, height, "storyboard_core")
    if not shots:
        raise ValueError("storyboard_core: at least one shot")
    rows, seen = [], set()
    for shot in shots:
        sid = str(shot.get("shot_id", "")).strip()
        dur = shot.get("duration")
        trans = str(shot.get("transition", "cut"))
        if not sid or sid in seen or not _is_num(dur) \
                or float(dur) <= 0 or trans not in TRANSITIONS \
                or not str(shot.get("description", "")).strip():
            raise ValueError("storyboard_core: shots need unique id, "
                             "description, positive duration, known "
                             "transition")
        seen.add(sid)
        rows.append({"shot_id": sid,
                     "description": str(shot["description"]),
                     "duration": _r(dur), "transition": trans,
                     "camera": dict(shot.get("camera") or {}),
                     "notes": str(shot.get("notes", "")),
                     "poster": bool(shot.get("poster", False))})
    total = sum(r["duration"] for r in rows)
    total_frames = int(round(total * int(fps)))
    frame = 0
    for row in rows:
        n = int(round(row["duration"] * int(fps)))
        row.update({"start_frame": frame, "end_frame": frame + n,
                    "frames": n, "start_s": _r(frame / int(fps)),
                    "end_s": _r((frame + n) / int(fps))})
        frame += n
    drift = total_frames - frame
    if drift:
        last = rows[-1]
        last["frames"] += drift
        last["end_frame"] += drift
        last["end_s"] = _r(last["end_frame"] / int(fps))
    return {"capability": "direct.storyboard_core",
            "title": str(title), "fps": int(fps),
            "width": int(width), "height": int(height),
            "duration_s": _r(total_frames / int(fps)),
            "total_frames": total_frames, "shots": rows}


def storyboard_core_frame(plan, t):
    """إطار أنيماتيك: بطاقة اللقطة الحالية وخلط الانتقال في ذيلها."""
    t = _clamp(float(t), 0.0, plan["duration_s"])
    w, h = plan["width"], plan["height"]
    idx = next((i for i, s in enumerate(plan["shots"])
                if t < s["end_s"]), len(plan["shots"]) - 1)
    shot = plan["shots"][idx]
    progress = _clamp((t - shot["start_s"])
                      / max(0.001, shot["end_s"] - shot["start_s"]))
    els = [_el("shot:" + shot["shot_id"], "shot-card", 0, 0, w, h, 1.0,
               text=shot["description"],
               camera=str(shot["camera"].get("kind", "static")),
               poster=shot["poster"], progress=_r(progress))]
    trans = shot["transition"]
    tail = shot["end_s"] - t
    if idx + 1 < len(plan["shots"]) and trans != "cut" \
            and tail < _TRANSITION_S:
        f = _smooth(1.0 - tail / _TRANSITION_S)
        nxt = plan["shots"][idx + 1]
        if trans == "crossfade":
            els.append(_el("next:" + nxt["shot_id"], "shot-card",
                           0, 0, w, h, f, text=nxt["description"]))
        elif trans == "fade-black":
            els.append(_el("fade", "fade-black", 0, 0, w, h, f))
        else:
            horiz = trans in ("wipe-left", "wipe-right")
            size = (w if horiz else h) * f
            x = 0 if trans in ("wipe-right", "wipe-down") else w - size
            y = 0 if trans in ("wipe-right", "wipe-down") else h - size
            els.append(_el("next:" + nxt["shot_id"], "shot-card",
                           x if horiz else 0, 0 if horiz else y,
                           size if horiz else w,
                           h if horiz else size, 1.0,
                           text=nxt["description"], wipe_frac=_r(f)))
    els.append(_el("progress-bar", "progress", 0, h - 8,
                   w * _clamp(t / plan["duration_s"]), 8, 0.9))
    return _frame("direct.storyboard_core", t, w, h, els,
                  {"shot_id": shot["shot_id"], "shot_index": idx,
                   "frame": min(plan["total_frames"] - 1,
                                int(t * plan["fps"]))})


# ---------------------------------------------------------- ربط السجل

def _handler(plan_fn, frame_fn, required):
    def handle(payload):
        if not isinstance(payload, dict) \
                or any(k not in payload for k in required):
            raise ValueError("film_scenes needs {%s}"
                             % ", ".join(required))
        kwargs = {k: v for k, v in payload.items() if k != "t"}
        plan = plan_fn(**kwargs)
        t = payload.get("t", plan["duration_s"] / 2.0)
        return {"plan": plan, "frame": frame_fn(plan, t)}
    return handle


HANDLERS = {
    "edit.word_timeline": _handler(word_timeline_plan,
                                   word_timeline_frame, ("scenes",)),
    "visual.wireframe_reveal": _handler(wireframe_reveal_plan,
                                        wireframe_reveal_frame,
                                        ("elements",)),
    "visual.evidence_wall": _handler(evidence_wall_plan,
                                     evidence_wall_frame,
                                     ("lines", "items")),
    "visual.painting_reveal": _handler(painting_reveal_plan,
                                       painting_reveal_frame,
                                       ("strokes",)),
    "direct.pov_shot": _handler(pov_shot_plan, pov_shot_frame,
                                ("lines", "duration_s")),
    "direct.storyboard_core": _handler(storyboard_core_plan,
                                       storyboard_core_frame,
                                       ("shots",)),
}
INFO = {
    "edit.word_timeline": ("عمود كلمات موقّت يقود الترجمة والإشارات والفم",
                           "scenes, cues?, t?"),
    "visual.wireframe_reveal": ("واجهة ترسم محيطها ثم يهبط زجاجها وتثبت",
                                "elements, draw_seconds?, t?"),
    "visual.evidence_wall": ("جدار أدلة بكاميرا واحدة وبطل لكل سطر",
                             "lines, items, strings?, t?"),
    "visual.painting_reveal": ("لوحة رصاص تتلون من الأسفل ثم تحيا",
                               "strokes, washes?, living?, lines?, t?"),
    "direct.pov_shot": ("لقطة وجهة نظر: وجه يتفاعل ويدان تمسكان غرضًا",
                        "lines, duration_s, t?"),
    "direct.storyboard_core": ("نواة ستوري بورد: لقطات بإطارات دقيقة وانتقالات",
                               "shots, title?, fps?, t?"),
}
