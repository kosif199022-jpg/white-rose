"""بوابة تفكيك السيناريو (film.scriptbreak).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``scriptbreak`` في القلم الحي (run151): مشاهد
معلنة بسطر موقع (داخلي/خارجي، موقع، ليل/نهار)
وصفحات أو أثمان صفحة وتمثيل وعناصر موسومة بفئات
(إكسسوار، ملابس، مركبة، مؤثرات، خلفية، ديكور،
مكياج، صوت، مجازفة، حيوان، أخرى) مع أدلة نصية،
وشخصيات ومواقع وإكسسوارات بطلة بتغطية «bible»،
ولقطات تغطية بداية (من النص أو starter)، تُجمَّع
إلى ممرات حضور لكل شخصية وعدّات فئات ومشاهد كل
عنصر وتغطية bible ولقطات لكل مشهد وجدول تفكيك
JSON وCSV. نموذج wassermanproductions/scriptbreak
مدروس منها (رخصة UNVERIFIED، قيادة سجلية فقط كما
دوّن القلم؛ نمط البيت يبقي المضيف خارجًا) — عقد
فقط، لا مضيف ولا كود مضمّن، ولا يُدّعى أن ملف
مضيف كُتب ولا أن نص سيناريو حُلّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.stripboard`` لوحة شرائط وDOOD،
و``film.shootcal`` تقويم أيام تصوير،
و``film.blockingroom`` حجب وبريفيز،
و``film.storycanvas`` كانفس عقدي؛ لا شيء قبلها
جمّع سطور موقع بأثمان صفحة وعناصر بفئات وأدلة
وممرات حضور وتغطية bible ولقطات بداية في ورقة
تفكيك واحدة مع تغطية تعليقات.

- :func:`scriptbreak_compile` تجميع التفكيك المعلن.
- :func:`scriptbreak_at` صف مشهد واحد.
- :func:`scriptbreak_scenes_json_text` جدول JSON.
- :func:`scriptbreak_scenes_csv_text` جدول CSV.
- :func:`scriptbreak_png_bytes` ورقة مشاهد PNG.
- :func:`scriptbreak_svg_text` كتل المشاهد SVG.
- :func:`scriptbreak_chapters_text` فصول المشاهد.
- :func:`scriptbreak_manifest_text` بيان المجاميع.
- البوابة ``scriptbreak_plan/check/report/text/
  coverage`` تحكم على الحزمة {breakdown, licence,
  title, scenes, characters, locations, hero_props,
  coverage, duration_s, captions, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف wassermanproductions/scriptbreak
(رخصة UNVERIFIED، قيادة سجلية فقط، عقد فقط بنمط
البيت) وتحليل نصوص السيناريو وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا
محليًا.
"""

import csv
import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text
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

CAPABILITY = "film.scriptbreak"

SCRIPTBREAK_GUARANTEES = (
    ("declared", "breakdown named and licence "
     "contract-only (wassermanproductions/"
     "scriptbreak, licence UNVERIFIED, record-only "
     "lead; the house pattern keeps the host "
     "outside, no code copied, and a claimed "
     "non-contract licence blocks)"),
    ("scenes", "every scene declares an id, label, "
     "slugline int/ext, location and day/night, "
     "plus pages or page-eighths; bad sluglines "
     "and bad page counts are measured, and the "
     "int/ext and day/night mix is compiled"),
    ("cast", "scene cast lists compile into "
     "per-character presence lanes: scenes, first "
     "and last appearance, span and gaps; unknown "
     "cast and double-listed cast are measured"),
    ("elements", "tagged elements by category "
     "(prop, wardrobe, vehicle, vfx, background, "
     "set dressing, makeup, sound, stunt, animal, "
     "other) with optional evidence quotes compile "
     "into per-category counts and scenes per "
     "element; bad elements are measured"),
    ("bibles", "character, location and hero-prop "
     "bible coverage is compiled: entries used "
     "without a bible, bible entries never used "
     "and unknown location references are "
     "measured, never guessed"),
    ("coverage", "starter coverage shots per scene "
     "(source script or starter) are compiled; a "
     "scene with zero coverage blocks, because a "
     "breakdown with no shot to shoot is not a "
     "shootable breakdown; unknown scene or "
     "element references are measured"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half "
     "block; sheet, SVG, chapters, manifest and "
     "breakdown-sheet JSON/CSV are compiled "
     "deterministically and hashed"),
)
SCRIPTBREAK_STATUSES = ("completed", "failed")
SCRIPTBREAK_MAX_ITEMS = 65536
SCRIPTBREAK_CATEGORIES = (
    "prop", "wardrobe", "vehicle", "vfx",
    "background", "set_dressing", "makeup",
    "sound", "stunt", "animal", "other")
SCRIPTBREAK_INT_EXT = ("INT", "EXT", "INT/EXT",
                       "EXT/INT")
SCRIPTBREAK_DAY_NIGHT = ("DAY", "NIGHT", "DAWN",
                         "DUSK", "CONTINUOUS",
                         "LATER", "MORNING",
                         "AFTERNOON", "EVENING")


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def scriptbreak_compile(title, scenes, characters,
                        locations, hero_props,
                        coverage, duration_s,
                        captions=None):
    """Compile a declared screenplay-breakdown
    contract.

    Searched first: stripboard covers stripboard/
    DOOD and shootcal covers calendar days, but
    nothing compiled sluglines with page-eighths,
    element tagging by category with evidence,
    character-presence lanes, character/location/
    hero-prop bible coverage and starter coverage
    shot lists into a breakdown sheet. This gate
    does that deterministically. Structural
    problems raise; contract violations are
    measured. A scene with zero coverage blocks;
    a missing bible only warns."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("scriptbreak title required")
    duration = _num(duration_s,
                                "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("scenes", scenes),
                        ("characters", characters),
                        ("locations", locations),
                        ("hero_props", hero_props),
                        ("coverage", coverage),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > SCRIPTBREAK_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    def _ids(value):
        if value is None:
            return []
        if isinstance(value, str):
            return [value.strip()] if value.strip() else []
        if isinstance(value, (list, tuple)):
            return [str(v).strip() for v in value
                    if str(v).strip()]
        return [str(value).strip()]

    def _bible_rows(items, kind):
        rows, bad = [], []
        for item in items or []:
            if not isinstance(item, dict):
                raise ValueError(
                    "%s must be a dict" % kind)
            rid = str(item.get("id") or "").strip()
            label = str(item.get("label") or "").strip()
            bible = item.get("bible", item.get("notes"))
            has_bible = bool(
                bible.strip() if isinstance(bible, str)
                else bible)
            if not rid:
                bad.append(rid or "?")
            rows.append({"id": rid, "label": label,
                         "bible": has_bible,
                         "scene_ids": []})
        return rows, bad

    char_rows, bad_chars = _bible_rows(
        characters, "character")
    loc_rows, bad_locs = _bible_rows(
        locations, "location")
    hero_rows, bad_heroes = _bible_rows(
        hero_props, "hero prop")

    def _by_id(rows):
        out = {}
        for row in rows:
            if row["id"] and row["id"] not in out:
                out[row["id"]] = row
        return out

    char_by_id = _by_id(char_rows)
    loc_by_id = _by_id(loc_rows)
    hero_by_id = _by_id(hero_rows)

    scene_rows, bad_scenes, bad_elements = [], [], []
    unknown_cast, unknown_locations = [], []
    double_cast, no_elements, no_cast = [], [], []
    evidence_missing = []
    element_index = {}
    for pos, item in enumerate(scenes or []):
        if not isinstance(item, dict):
            raise ValueError("scene must be a dict")
        sid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        slug = item.get("slugline") or {}
        if not isinstance(slug, dict):
            raise ValueError("slugline must be a dict")
        int_ext = str(item.get(
            "int_ext", slug.get("int_ext")) or ""
            ).strip().upper().replace(".", "")
        location = str(item.get(
            "location", slug.get("location")) or ""
            ).strip()
        day_night = str(item.get(
            "day_night", slug.get("day_night")) or ""
            ).strip().upper()
        pages_raw = item.get("pages")
        eighths_raw = item.get(
            "eighths", item.get("page_eighths"))
        pages = (_num(pages_raw,
                                  "scene pages")
                 if pages_raw is not None else None)
        eighths = (_num(
            eighths_raw, "scene eighths")
            if eighths_raw is not None else None)
        bad = False
        if pages is None and eighths is None:
            bad = True
            pages, eighths = 0.0, 0.0
        elif pages is None:
            pages = eighths / 8.0
        elif eighths is None:
            eighths = pages * 8.0
        elif abs(pages * 8.0 - eighths) > 0.51:
            bad = True
        if pages <= 0 or eighths <= 0:
            bad = True
        if int_ext not in SCRIPTBREAK_INT_EXT:
            bad = True
        if day_night not in SCRIPTBREAK_DAY_NIGHT:
            bad = True
        if not sid or not location:
            bad = True
        if bad:
            bad_scenes.append(sid or "?")
        members = _ids(item.get("cast"))
        seen = set()
        for cid in members:
            if cid in seen:
                double_cast.append(
                    "%s:%s" % (sid or "?", cid))
            seen.add(cid)
            if cid not in char_by_id:
                unknown_cast.append(
                    "%s:%s" % (sid or "?", cid))
            elif sid not in char_by_id[cid]["scene_ids"]:
                char_by_id[cid]["scene_ids"].append(sid)
        if location and location not in loc_by_id:
            unknown_locations.append(
                "%s:%s" % (sid or "?", location))
        elif location:
            loc_by_id[location]["scene_ids"].append(sid)
        raw_elements = item.get("elements") or []
        flat = []
        if isinstance(raw_elements, dict):
            for category, entries in raw_elements.items():
                for entry in entries or []:
                    if isinstance(entry, dict):
                        flat.append(dict(
                            entry, category=category))
                    else:
                        flat.append({"id": entry,
                                     "category": category})
        elif isinstance(raw_elements, (list, tuple)):
            for entry in raw_elements:
                if isinstance(entry, dict):
                    flat.append(entry)
                else:
                    flat.append({"id": entry})
        else:
            raise ValueError("elements must be a "
                             "list or dict")
        elements, seen_el = [], set()
        for entry in flat:
            eid = str(entry.get("id") or "").strip()
            category = str(entry.get("category") or ""
                           ).strip().lower().replace(
                               "-", "_").replace(
                                   " ", "_")
            elabel = str(entry.get("label") or "").strip()
            evidence = str(entry.get("evidence") or ""
                           ).strip()
            hero = bool(entry.get("hero"))
            if not eid or category not in \
                    SCRIPTBREAK_CATEGORIES or \
                    (category, eid) in seen_el:
                bad_elements.append(
                    "%s:%s:%s" % (sid or "?", category
                                  or "?", eid or "?"))
                continue
            seen_el.add((category, eid))
            elements.append({
                "id": eid, "category": category,
                "label": elabel, "evidence": evidence,
                "hero": hero})
            key = (category, eid)
            slot = element_index.setdefault(key, {
                "id": eid, "category": category,
                "label": elabel, "hero": hero,
                "scene_ids": []})
            if sid not in slot["scene_ids"]:
                slot["scene_ids"].append(sid)
            if hero and eid in hero_by_id and sid not in \
                    hero_by_id[eid]["scene_ids"]:
                hero_by_id[eid]["scene_ids"].append(sid)
            if not evidence:
                evidence_missing.append(
                    "%s:%s" % (sid or "?", eid))
        if not elements:
            no_elements.append(sid or "?")
        if not members:
            no_cast.append(sid or "?")
        scene_rows.append({
            "id": sid, "label": label, "index": pos,
            "int_ext": int_ext, "location": location,
            "day_night": day_night,
            "slugline": "%s. %s - %s" % (
                int_ext or "?", location or "?",
                day_night or "?"),
            "pages": round(pages, 6),
            "eighths": round(eighths, 6),
            "cast": members, "elements": elements,
            "coverage_ids": [], "coverage_count": 0})
    scene_by_id = _by_id(scene_rows)

    coverage_rows, bad_coverage = [], []
    unknown_scenes, unknown_elements = [], []
    bad_source = []
    for item in coverage or []:
        if not isinstance(item, dict):
            raise ValueError("coverage must be a dict")
        cid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        scene_id = str(item.get(
            "scene", item.get("scene_id")) or "").strip()
        source = str(item.get("source") or ""
                     ).strip().lower()
        shot = str(item.get("shot") or "").strip()
        refs = _ids(item.get("elements"))
        if not cid or not scene_id:
            bad_coverage.append(cid or "?")
        if source not in ("script", "starter"):
            bad_source.append(cid or "?")
        scene = scene_by_id.get(scene_id)
        if scene_id and scene is None:
            unknown_scenes.append(
                "%s:%s" % (cid or "?", scene_id))
        known = {e["id"] for e in
                 (scene["elements"] if scene else [])}
        for ref in refs:
            if scene is not None and ref not in known:
                unknown_elements.append(
                    "%s:%s" % (cid or "?", ref))
        coverage_rows.append({
            "id": cid, "label": label,
            "scene": scene_id, "source": source,
            "shot": shot, "elements": refs})
        if scene is not None:
            scene["coverage_ids"].append(cid)
    for scene in scene_rows:
        scene["coverage_count"] = len(
            scene["coverage_ids"])
    no_coverage = [r["id"] for r in scene_rows
                   if not r["coverage_count"]]
    starter_only = []
    for scene in scene_rows:
        sources = [c["source"] for c in coverage_rows
                   if c["scene"] == scene["id"]]
        if sources and all(s == "starter"
                           for s in sources):
            starter_only.append(scene["id"])

    lanes = []
    for row in char_rows:
        idx = [scene_by_id[s]["index"]
               for s in row["scene_ids"]
               if s in scene_by_id]
        gaps = []
        if idx:
            present = set(idx)
            gaps = [scene_rows[i]["id"]
                    for i in range(min(idx), max(idx) + 1)
                    if i not in present]
        lanes.append({
            "id": row["id"], "label": row["label"],
            "scene_ids": list(row["scene_ids"]),
            "scene_count": len(row["scene_ids"]),
            "first": (row["scene_ids"][0]
                      if row["scene_ids"] else None),
            "last": (row["scene_ids"][-1]
                     if row["scene_ids"] else None),
            "span": (max(idx) - min(idx) + 1
                     if idx else 0),
            "gaps": gaps})

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                                 "caption start_s")
        end = _num(item.get("end_s"),
                               "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(item.get("text") or "").strip()
        if start < 0 or end > duration + 1e-9:
            timeline_outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        cspans.append((start, end))
        if wps > 4.0:
            fast_captions.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(cspans):
        start, end = max(0.0, start), min(duration, end)
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    labels = {}
    for row in scene_rows + char_rows + loc_rows + \
            hero_rows + coverage_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])

    def _mix(key):
        out = {}
        for row in scene_rows:
            if row[key]:
                out[row[key]] = out.get(row[key], 0) + 1
        return dict(sorted(out.items()))

    category_counts = {}
    for scene in scene_rows:
        for element in scene["elements"]:
            cat = element["category"]
            category_counts[cat] = \
                category_counts.get(cat, 0) + 1

    def _bible_stats(rows, kind):
        used = [r["id"] for r in rows if r["scene_ids"]]
        return {
            "declared": len(rows),
            "with_bible": [r["id"] for r in rows
                           if r["bible"]],
            "without_bible": [r["id"] for r in rows
                              if not r["bible"]],
            "used": used,
            "used_without_bible": [
                r["id"] for r in rows
                if r["scene_ids"] and not r["bible"]],
            "unused_bible": [
                r["id"] for r in rows
                if r["bible"] and not r["scene_ids"]],
            "unused": [r["id"] for r in rows
                       if not r["scene_ids"]]}

    hero_used_no_bible = sorted({
        e["id"] for s in scene_rows
        for e in s["elements"] if e["hero"]
        and e["id"] not in hero_by_id})
    bible = {
        "characters": _bible_stats(char_rows, "char"),
        "locations": _bible_stats(loc_rows, "loc"),
        "hero_props": _bible_stats(hero_rows, "hero")}
    missing_bible = sorted(
        bible["characters"]["used_without_bible"]
        + bible["locations"]["used_without_bible"]
        + bible["hero_props"]["used_without_bible"]
        + hero_used_no_bible)
    unused_bible = sorted(
        bible["characters"]["unused_bible"]
        + bible["locations"]["unused_bible"]
        + bible["hero_props"]["unused_bible"])
    element_rows = [element_index[k]
                    for k in sorted(element_index)]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "scenes": scene_rows,
        "characters": char_rows,
        "locations": loc_rows,
        "hero_props": hero_rows,
        "coverage": coverage_rows,
        "lanes": lanes,
        "elements": element_rows,
        "bibles": bible,
        "captions": caption_rows,
        "stats": {
            "scenes": len(scene_rows),
            "characters": len(char_rows),
            "locations": len(loc_rows),
            "hero_props": len(hero_rows),
            "coverage_shots": len(coverage_rows),
            "total_pages": round(sum(
                r["pages"] for r in scene_rows), 6),
            "total_eighths": round(sum(
                r["eighths"] for r in scene_rows), 6),
            "int_ext_mix": _mix("int_ext"),
            "day_night_mix": _mix("day_night"),
            "category_counts": dict(sorted(
                category_counts.items())),
            "elements": len(element_rows),
            "element_tags": sum(category_counts.values()),
            "scenes_per_element": {
                "%s:%s" % (r["category"], r["id"]):
                len(r["scene_ids"])
                for r in element_rows},
            "coverage_per_scene": {
                r["id"]: r["coverage_count"]
                for r in scene_rows},
            "no_coverage": no_coverage,
            "starter_only": starter_only,
            "missing_bible": missing_bible,
            "unused_bible": unused_bible,
            "hero_without_bible": hero_used_no_bible,
            "unknown_cast": sorted(set(unknown_cast)),
            "unknown_locations": sorted(
                set(unknown_locations)),
            "unknown_scenes": sorted(set(unknown_scenes)),
            "unknown_elements": sorted(
                set(unknown_elements)),
            "double_cast": sorted(set(double_cast)),
            "bad_scenes": sorted(set(bad_scenes)),
            "bad_elements": sorted(set(bad_elements)),
            "bad_coverage": sorted(set(bad_coverage)),
            "bad_source": sorted(set(bad_source)),
            "bad_characters": sorted(set(bad_chars)),
            "bad_locations": sorted(set(bad_locs)),
            "bad_hero_props": sorted(set(bad_heroes)),
            "duplicate_scenes": _dups(
                [r["id"] for r in scene_rows]),
            "duplicate_characters": _dups(
                [r["id"] for r in char_rows]),
            "duplicate_locations": _dups(
                [r["id"] for r in loc_rows]),
            "duplicate_hero_props": _dups(
                [r["id"] for r in hero_rows]),
            "duplicate_coverage": _dups(
                [r["id"] for r in coverage_rows]),
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in
                           scene_rows + char_rows
                           + loc_rows + hero_rows
                           + coverage_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "no_elements": no_elements,
            "no_cast": no_cast,
            "evidence_missing": evidence_missing,
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "no_scenes": not scene_rows}}
    import json as json
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def scriptbreak_at(title, scenes, characters,
                   locations, hero_props, coverage,
                   duration_s, scene_id, **kwargs):
    """Breakdown-sheet row for one scene (or the
    cast lanes); unknown scene refused."""
    req = scriptbreak_compile(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs)
    wanted = str(scene_id or "").strip()
    if wanted.lower() == "lanes":
        return {"lanes": req["lanes"],
                "scene_count": req["stats"]["scenes"]}
    for row in req["scenes"]:
        if row["id"] == wanted:
            return {"scene": dict(row)}
    raise ValueError("unknown scene %r" % (scene_id,))


def scriptbreak_scenes_json_text(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs):
    """Breakdown sheet as JSON text."""
    import json as json
    req = scriptbreak_compile(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "scenes": req["stats"]["scenes"],
               "total_pages":
                   req["stats"]["total_pages"],
               "total_eighths":
                   req["stats"]["total_eighths"],
               "int_ext_mix":
                   req["stats"]["int_ext_mix"],
               "day_night_mix":
                   req["stats"]["day_night_mix"],
               "category_counts":
                   req["stats"]["category_counts"],
               "no_coverage":
                   req["stats"]["no_coverage"],
               "sha256": req["sha256"],
               "scene_rows": req["scenes"],
               "lanes": req["lanes"],
               "element_rows": req["elements"],
               "bibles": req["bibles"],
               "coverage_rows": req["coverage"]}
    return json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def scriptbreak_scenes_csv_text(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs):
    """One breakdown-sheet row per scene as CSV."""
    import csv as csv
    import io as io
    import json as json
    payload = json.loads(scriptbreak_scenes_json_text(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["scene", "label", "int_ext",
                     "location", "day_night", "pages",
                     "eighths", "cast", "elements",
                     "coverage"])
    for row in payload["scene_rows"]:
        writer.writerow(
            [row["id"], row["label"], row["int_ext"],
             row["location"], row["day_night"],
             row["pages"], row["eighths"],
             " ".join(row["cast"]),
             " ".join("%s:%s" % (e["category"],
                                 e["id"])
                      for e in row["elements"]),
             row["coverage_count"]])
    writer.writerow(
        ["total", "", "", "", "",
         payload["total_pages"],
         payload["total_eighths"], "", "",
         sum(r["coverage_count"]
             for r in payload["scene_rows"])])
    return buffer.getvalue()


def scriptbreak_chapters_text(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs):
    """One chapter line per scene + totals line."""
    req = scriptbreak_compile(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs)
    rows = []
    for row in req["scenes"]:
        rows.append(
            "scene %s %s pages %.2f eighths %.0f "
            "cast %s elements %d coverage %d %s"
            % (row["id"], row["slugline"],
               row["pages"], row["eighths"],
               ",".join(row["cast"]) or "none",
               len(row["elements"]),
               row["coverage_count"], row["label"]))
    st = req["stats"]
    rows.append(
        "scenes %d pages %.2f eighths %.0f "
        "int/ext %s day/night %s no-coverage %s "
        "captions %.0f%%"
        % (st["scenes"], st["total_pages"],
           st["total_eighths"], st["int_ext_mix"],
           st["day_night_mix"],
           st["no_coverage"] or "none",
           100 * st["caption_coverage"]))
    return "\n".join(rows) + "\n"


def scriptbreak_manifest_text(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs):
    """Breakdown manifest with lanes and bibles."""
    req = scriptbreak_compile(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs)
    st = req["stats"]
    rows = ["# scriptbreak %s %.3fs %d scenes "
            "pages %.2f eighths %.0f elements %d "
            "coverage %d captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["scenes"], st["total_pages"],
               st["total_eighths"], st["elements"],
               st["coverage_shots"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["scenes"]:
        rows.append(
            "scene %s %s pages %.2f cast %s "
            "elements %s coverage %s %s"
            % (row["id"], row["slugline"],
               row["pages"],
               ",".join(row["cast"]) or "none",
               ",".join("%s:%s" % (e["category"],
                                   e["id"])
                        for e in row["elements"])
               or "none",
               ",".join(row["coverage_ids"]) or "none",
               row["label"]))
    for lane in req["lanes"]:
        rows.append(
            "lane %s scenes %s first %s last %s "
            "span %d gaps %s"
            % (lane["id"],
               ",".join(lane["scene_ids"]) or "none",
               lane["first"] or "-",
               lane["last"] or "-", lane["span"],
               ",".join(lane["gaps"]) or "none"))
    rows.append(
        "categories %s missing-bible %s "
        "unused-bible %s no-coverage %s"
        % (st["category_counts"],
           st["missing_bible"] or "none",
           st["unused_bible"] or "none",
           st["no_coverage"] or "none"))
    return "\n".join(rows) + "\n"


def scriptbreak_png_bytes(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs):
    """Scene columns + cast presence lanes."""
    import io as io
    from PIL import Image, ImageDraw
    req = scriptbreak_compile(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "scriptbreak %s: %d scenes pages %.1f "
              "eighths %.0f elements %d coverage %d"
              % (req["title"], st["scenes"],
                 st["total_pages"],
                 st["total_eighths"], st["elements"],
                 st["coverage_shots"]),
              fill=(240, 240, 245))
    rows = req["scenes"][:7]
    col_w = 1000 // max(1, len(rows))
    palette = [(43, 76, 155), (46, 127, 168),
               (53, 165, 140), (127, 176, 105),
               (233, 196, 106), (190, 90, 70),
               (130, 90, 170)]
    peak = max([r["pages"] for r in rows] + [1.0])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        draw.rectangle([x, 60, x + col_w - 12, 330],
                       outline=(240, 240, 245), width=1)
        bar_h = int(90 * row["pages"] / peak)
        draw.rectangle(
            [x + 8, 260 - bar_h, x + col_w - 20, 260],
            fill=palette[index % len(palette)])
        draw.text((x + 8, 70),
                  "%s %s" % (row["id"], row["int_ext"]),
                  fill=(240, 240, 245))
        draw.text((x + 8, 90),
                  row["location"][:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 110),
                  "%s %.1fpp" % (row["day_night"],
                                 row["pages"]),
                  fill=(200, 200, 215))
        draw.text((x + 8, 130),
                  "cast %s" % (",".join(row["cast"])
                               [:16] or "none"),
                  fill=(200, 200, 215))
        draw.text((x + 8, 268),
                  "el %d cov %d"
                  % (len(row["elements"]),
                     row["coverage_count"]),
                  fill=(160, 160, 175))
        draw.text((x + 8, 286),
                  row["label"][:16],
                  fill=(160, 160, 175))
    y = 356
    lane_w = 860 // max(1, len(rows))
    for lane in req["lanes"][:5]:
        draw.text((50, y),
                  "lane %s" % lane["id"],
                  fill=(240, 240, 245))
        for index, row in enumerate(rows):
            x = 190 + index * lane_w
            if row["id"] in lane["scene_ids"]:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    fill=(53, 165, 140))
            else:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    outline=(90, 90, 105), width=1)
        y += 22
    notes = [
        "categories %s missing-bible %s "
        "no-coverage %s captions %.0f%%"
        % (st["category_counts"],
           st["missing_bible"] or "none",
           st["no_coverage"] or "none",
           100 * st["caption_coverage"]),
        "scriptbreak sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def scriptbreak_svg_text(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs):
    """Scene blocks + lanes as SVG."""
    req = scriptbreak_compile(
        title, scenes, characters, locations,
        hero_props, coverage, duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    rows = req["scenes"][:7]
    col_w = 1000 // max(1, len(rows))
    peak = max([r["pages"] for r in rows] + [1.0])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        bar_h = int(140 * row["pages"] / peak)
        out.append(
            '<rect id="scene-%s" x="%d" y="%d" '
            'width="%d" height="%d" fill="#2e7fa8"/>'
            % (row["id"], x, 220 - bar_h,
               col_w - 12, bar_h))
        out.append(
            '<text x="%d" y="244" fill="#f0f0f5" '
            'font-size="12">%s %s %.1fpp</text>'
            % (x + 4, row["id"], row["int_ext"],
               row["pages"]))
        out.append(
            '<text x="%d" y="262" fill="#a0a0af" '
            'font-size="11">%s cov %d</text>'
            % (x + 4, row["day_night"],
               row["coverage_count"]))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">scriptbreak %s: %d scenes, '
        'pages %.1f, elements %d, coverage %d</text>'
        % (req["title"], req["stats"]["scenes"],
           req["stats"]["total_pages"],
           req["stats"]["elements"],
           req["stats"]["coverage_shots"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    breakdown = d.get("breakdown") if isinstance(d, dict) \
        else None
    if not isinstance(breakdown, dict) \
            or not str(breakdown.get("name") or "").strip():
        add("scriptbreak-breakdown-undeclared", "error",
            "breakdown name not declared",
            "declare breakdown {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("scriptbreak-licence", "error",
            "licence %r is not contract-only "
            "(wassermanproductions/scriptbreak, "
            "licence UNVERIFIED, record-only lead; "
            "house pattern keeps the host outside, "
            "no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = scriptbreak_compile(
            d.get("title"), d.get("scenes"),
            d.get("characters"), d.get("locations"),
            d.get("hero_props"), d.get("coverage"),
            d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("scriptbreak-invalid-input", "error",
            str(exc),
            "declare scenes/characters/locations/"
            "hero_props/coverage the compiler can "
            "hold", "scenes")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"],
                 "total_pages": st["total_pages"],
                 "total_eighths": st["total_eighths"],
                 "elements": st["elements"],
                 "coverage_shots":
                     st["coverage_shots"],
                 "sha256": proof["sha256"]}
        if st["no_scenes"]:
            add("scriptbreak-empty", "error",
                "no scenes declared",
                "declare scenes", "scenes")
        dup = (st["duplicate_scenes"]
               + st["duplicate_characters"]
               + st["duplicate_locations"]
               + st["duplicate_hero_props"]
               + st["duplicate_coverage"])
        if dup:
            add("scriptbreak-duplicate-id", "error",
                "duplicate id(s) %s" % (dup,),
                "one id per scene/character/location/"
                "hero prop/coverage shot", "scenes")
        if st["bad_scenes"] or st["bad_characters"] \
                or st["bad_locations"] \
                or st["bad_hero_props"] \
                or st["bad_coverage"] \
                or st["bad_source"]:
            add("scriptbreak-bad-input", "error",
                "bad scene/character/location/hero/"
                "coverage %s %s %s %s %s %s"
                % (st["bad_scenes"],
                   st["bad_characters"],
                   st["bad_locations"],
                   st["bad_hero_props"],
                   st["bad_coverage"],
                   st["bad_source"]),
                "ids, slugline int/ext + day/night, "
                "pages or eighths > 0 agreeing, "
                "coverage source script|starter",
                "scenes")
        if st["bad_elements"]:
            add("scriptbreak-bad-element", "error",
                "bad element(s) %s"
                % (st["bad_elements"],),
                "element id + known category, once "
                "per scene", "elements")
        if st["unknown_cast"]:
            add("scriptbreak-unknown-cast", "error",
                "scene cast not declared %s"
                % (st["unknown_cast"],),
                "declare every character", "cast")
        if st["unknown_locations"]:
            add("scriptbreak-unknown-location",
                "error",
                "scene location not declared %s"
                % (st["unknown_locations"],),
                "declare every location", "bibles")
        if st["unknown_scenes"]:
            add("scriptbreak-unknown-scene", "error",
                "coverage on unknown scene %s"
                % (st["unknown_scenes"],),
                "cover a declared scene", "coverage")
        if st["unknown_elements"]:
            add("scriptbreak-unknown-element",
                "error",
                "coverage element not in scene %s"
                % (st["unknown_elements"],),
                "reference tagged elements only",
                "coverage")
        if st["double_cast"]:
            add("scriptbreak-double-cast", "error",
                "cast double-listed in scene(s) %s"
                % (st["double_cast"],),
                "one entry per character per scene",
                "cast")
        if st["no_coverage"]:
            add("scriptbreak-no-coverage", "error",
                "scene(s) with zero coverage %s"
                % (st["no_coverage"],),
                "add script or starter coverage "
                "for every scene", "coverage")
        if st["timeline_outside"]:
            add("scriptbreak-timeline-outside",
                "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "captioned")
        if st["caption_coverage"] < 0.5:
            add("scriptbreak-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("scriptbreak-unlabelled", "warning",
                "unlabelled id(s) %s"
                % (st["unlabelled"],),
                "label every scene/character/"
                "location/hero prop/coverage shot",
                "scenes")
        if st["missing_bible"]:
            add("scriptbreak-missing-bible",
                "warning",
                "used without a bible entry %s"
                % (st["missing_bible"],),
                "write character/location/hero-prop "
                "bible notes", "bibles")
        if st["unused_bible"]:
            add("scriptbreak-unused-bible",
                "warning",
                "bible entr(ies) never used %s"
                % (st["unused_bible"],),
                "use or drop unused bible entries",
                "bibles")
        if st["duplicate_labels"]:
            add("scriptbreak-duplicate-label",
                "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per breakdown row",
                "scenes")
        if st["no_elements"]:
            add("scriptbreak-no-elements",
                "warning",
                "scene(s) with no tagged elements %s"
                % (st["no_elements"],),
                "tag props/wardrobe/vehicles/vfx/"
                "background per scene", "elements")
        if st["no_cast"]:
            add("scriptbreak-no-cast", "warning",
                "scene(s) with no cast %s"
                % (st["no_cast"],),
                "declare who is present, or accept "
                "an empty scene", "cast")
        if st["evidence_missing"]:
            add("scriptbreak-evidence-missing",
                "warning",
                "element(s) without evidence %s"
                % (st["evidence_missing"][:8],),
                "quote the script line that tags "
                "each element", "elements")
        if st["starter_only"]:
            add("scriptbreak-starter-only",
                "warning",
                "scene(s) covered only by starter "
                "shots %s" % (st["starter_only"],),
                "confirm starter coverage against "
                "the script", "coverage")
        if st["fast_captions"]:
            add("scriptbreak-fast-caption",
                "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("scriptbreak-rendered-mismatch",
                    "error",
                    "rendered scriptbreak compile "
                    "differs from scriptbreak_compile "
                    "output",
                    "ship scriptbreak_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SCRIPTBREAK_STATUSES:
        add("scriptbreak-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("scriptbreak-output-failed", "error",
            "scriptbreak marked failed",
            "recompile the breakdown; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "scriptbreak", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "scriptbreak",
        ("breakdown", "licence", "title", "scenes",
         "characters", "locations", "hero_props",
         "coverage", "duration_s"),
        _compile_kwargs)


def scriptbreak_plan(d):
    """Plan the scriptbreak gate. ``d`` is
    {"breakdown": {"name"}, "licence":
    "contract-only", "title", "scenes",
    "characters", "locations", "hero_props",
    "coverage", "duration_s", "captions",
    "rendered": <scriptbreak_compile output>,
    "status", "accepted": [...]}. Ready needs
    zero errors AND completeness AND
    verification."""
    return _gate_plan("scriptbreak", _normalise,
                      _evaluate, d)


def scriptbreak_check(plan):
    """Validate a :func:`scriptbreak_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("scriptbreak", "a",
                       _evaluate,
                       scriptbreak_coverage, plan)


def scriptbreak_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(scriptbreak_check,
                        scriptbreak_text, plan)


def scriptbreak_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("scriptbreak",
                      scriptbreak_check, plan)


def scriptbreak_coverage():
    """The seven scriptbreak guarantees, all
    enforced, plus honest pipeline coverage: the
    Pen compiles the declared breakdown itself
    (sluglines, page-eighths, element categories
    with evidence, presence lanes, bible
    coverage, starter coverage, breakdown-sheet
    JSON/CSV, caption coverage); the scriptbreak
    host (wassermanproductions/scriptbreak,
    licence UNVERIFIED, contract only by house
    pattern), screenplay parsing and host file
    write stay outside."""
    return _gate_coverage(
        SCRIPTBREAK_GUARANTEES, [
            ("declared", "covered",
          "breakdown, contract-only licence"),
         ("scenes", "covered",
          "sluglines, pages/eighths, mix"),
         ("cast", "covered",
          "presence lanes, spans, gaps"),
         ("elements", "covered",
          "categories, evidence, scenes each"),
         ("bibles", "covered",
          "character/location/hero coverage"),
         ("coverage", "covered",
          "script/starter shots, zero blocks"),
         ("captioned", "covered",
          "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {breakdown, licence, title,
    scenes, characters, locations, hero_props,
    coverage, duration_s} فيُجمَّع هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "scriptbreak needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("scenes") is None \
                or bundle.get("characters") is None \
                or bundle.get("locations") is None \
                or bundle.get("hero_props") is None \
                or bundle.get("coverage") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "scriptbreak needs rendered, or "
                "title+scenes+characters+locations+"
                "hero_props+coverage+duration_s")
        bundle["rendered"] = scriptbreak_compile(
            bundle["title"], bundle["scenes"],
            bundle["characters"], bundle["locations"],
            bundle["hero_props"], bundle["coverage"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = scriptbreak_report(
        scriptbreak_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تفكيك السيناريو: مشاهد معلنة بسطور "
        "موقع داخلي/خارجي وليل/نهار وصفحات وأثمان "
        "صفحة وتمثيل وعناصر بفئات وأدلة وشخصيات "
        "ومواقع وإكسسوارات بطلة بتغطية bible ولقطات "
        "تغطية من النص أو starter تُجمَّع إلى ممرات "
        "حضور وعدّات فئات ومشاهد كل عنصر وورقة "
        "تفكيك JSON وCSV، والمجهول والمكرر وبلا "
        "تغطية وخارج الخط يحظرون، وورقة مشاهد PNG "
        "ومخطط SVG وفصول وبيان قبل الشحن "
        "(scriptbreak screenplay breakdown slugline "
        "int ext day night pages eighths elements "
        "categories evidence presence lanes bible "
        "coverage starter hero prop breakdown sheet)",
        "breakdown{name}, licence, title, scenes, "
        "characters, locations, hero_props, "
        "coverage, duration_s, captions?, "
        "rendered? | title+scenes+characters+"
        "locations+hero_props+coverage+duration_s, "
        "accepted?"),
}
