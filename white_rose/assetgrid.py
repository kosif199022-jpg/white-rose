"""بوابة شبكة الأصول والإصدارات (film.assetgrid).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``assetgrid`` في القلم الحي (run159): شبكة
أصول إنتاج معلنة واحدة — أصول بمعرف ووسم ونوع
وإصدار حالي وحالة مراجعة ومسؤول، وسجلات إصدارات
بأزمنة مصدر وتصدير وبصمة محتوى وحالة مراجعة،
ومخرج منشور واحد لكل أصل — تُجمَّع وتُقاس: تصدير
أقدم من مصدره بائت ويحظر، وإصدار حالي بلا سجل
يحظر، ومنشور خلف الحالي أو بصمته تغيّرت بعد
النشر يحظر، وneeds-changes على الأصل أو إصداره
الحالي يحظر، والفجوات في تسلسل الإصدارات
والمراجعات المعلّقة وبلا وسم أو مسؤول تحذّر،
وتغطية تعليقات مقاسة. نموذج Ouren/GameGrid
مدروس منها (MIT حسب القائمة، 8 نجوم كما دوّن
القلم؛ عقد فقط، المضيف خارجًا) — لا مضيف ولا
كود ولا نص مضمّن، ولا يُدّعى أن مراقبة مجلدات
أو عرضًا ثلاثي الأبعاد أو كتابة ملفات مضيف
شُغّلوا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث assetgrid في white_rose لم يجد
شيئًا): ``film.revdeck`` يربط موافقات مراجعة
بالمراجعات، و``film.gitboard`` يطبع لقطات
ومحاولات، و``film.boardtable`` يجمّع جدول
لقطات الستوري بورد؛ لا شيء قبلها جمّع متعقّب
الإنتاج نفسه — أصول وإصدارات حالية وبائتة
ومنشور وبصمات وحالة مراجعة — في حزمة واحدة
قابلة للتدقيق.

- :func:`assetgrid_compile` تجميع شبكة الأصول.
- :func:`assetgrid_at` أصل وإصداراته أو خلاصة.
- :func:`assetgrid_export_json_text` تصدير JSON.
- :func:`assetgrid_export_csv_text` تصدير CSV.
- :func:`assetgrid_png_bytes` ورقة شبكة PNG.
- :func:`assetgrid_svg_text` كتل أصول SVG.
- :func:`assetgrid_chapters_text` سطور الأصول.
- :func:`assetgrid_manifest_text` بيان الشبكة.
- البوابة ``assetgrid_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, assets, versions, published,
  duration_s, captions, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق
  + سبب.

حد صريح: مضيف Ouren/GameGrid (MIT حسب القائمة،
عقد فقط) ومراقبة المجلدات والعرض ثلاثي الأبعاد
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة
تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.assetgrid"

ASSETGRID_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (Ouren/GameGrid, MIT per "
     "listing, 8 stars; house pattern "
     "contract-only, host outside, no code "
     "or text copied, and a claimed non-contract "
     "licence blocks)"),
    ("assets", "every asset is one declared row: "
     "id, label, kind, current version, review "
     "status and assignee; duplicate ids, "
     "unknown kinds and a current version below "
     "1 block, unlabelled or unassigned assets "
     "warn"),
    ("versions", "versions are declared per "
     "asset with source and export times and a "
     "content hash; the current version must "
     "have a version record, duplicate "
     "asset+version pairs block, gaps in the "
     "version sequence warn"),
    ("stale", "an export older than its source "
     "is stale and blocks: export time must not "
     "precede source time on any version, so "
     "nobody ships an export the source has "
     "already moved past"),
    ("published", "the published output is the "
     "current approved version: every asset "
     "publishes exactly one output, a published "
     "version behind the current one blocks, "
     "and a published hash that no longer "
     "matches its version record blocks as "
     "changed after publish"),
    ("review", "review state is honest: an "
     "asset or current version marked "
     "needs-changes blocks shipping, a pending "
     "asset review warns, and pending old "
     "versions warn instead of hiding"),
    ("exports", "timeline bounds and caption "
     "coverage and reading speed are measured, "
     "captions under half block; sheet, SVG, "
     "chapters, manifest and export JSON/CSV "
     "are compiled deterministically and "
     "hashed"),
)
ASSETGRID_STATUSES = ("completed", "failed")
ASSETGRID_MAX_ITEMS = 65536
ASSETGRID_KINDS = ("character", "prop", "set",
                   "wardrobe", "vehicle", "effect",
                   "audio", "other")
ASSETGRID_REVIEWS = ("pending", "needs_changes",
                     "approved")
ASSETGRID_REVIEW_ALIASES = {
    "pending": "pending",
    "needs_changes": "needs_changes",
    "needs-changes": "needs_changes",
    "changes": "needs_changes",
    "approved": "approved",
    "approve": "approved"}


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


def _text(value):
    return str(value or "").strip()


def _opt_num(item, key, what):
    raw = item.get(key)
    return _num(raw, what) if raw is not None else None


def _review(item, default=""):
    raw = _text(item.get("review_status")
                or item.get("review")
                or default).lower()
    return ASSETGRID_REVIEW_ALIASES.get(raw, raw)


def _union_seconds(spans, duration):
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        start = max(0.0, start)
        end = min(duration, end)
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
    return covered


def _duplicates(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _mix(rows_, key):
    out = {}
    for row in rows_:
        if row[key]:
            out[row[key]] = out.get(row[key], 0) + 1
    return dict(sorted(out.items()))


def _whole(value):
    return value is not None and value >= 1 \
        and value == int(value)


def assetgrid_compile(title, assets, versions,
                      published, duration_s,
                      captions=None):
    """Compile a declared asset/version grid.

    Structural problems raise; contract
    violations are measured. Stale exports,
    changed-after-publish hashes, published
    versions behind current and needs-changes
    reviews block; unlabelled assets, version
    gaps and pending reviews warn."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("assetgrid title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("assets", assets),
                        ("versions", versions),
                        ("published", published),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > ASSETGRID_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    asset_rows, bad_assets = [], []
    for item in assets or []:
        if not isinstance(item, dict):
            raise ValueError("asset must be a dict")
        aid = _text(item.get("id"))
        kind = _text(item.get("kind")).lower()
        current = _opt_num(item, "current_version",
                           "asset current_version")
        review = _review(item)
        if not aid or kind not in ASSETGRID_KINDS \
                or not _whole(current) \
                or review not in ASSETGRID_REVIEWS:
            bad_assets.append(aid or "?")
        asset_rows.append({
            "id": aid, "label": _text(item.get("label")),
            "kind": kind,
            "current_version": int(current)
            if current is not None else None,
            "review_status": review,
            "assignee": _text(item.get("assignee"))})
    asset_by_id = {}
    for row in asset_rows:
        if row["id"] and row["id"] not in asset_by_id:
            asset_by_id[row["id"]] = row

    version_rows, bad_versions = [], []
    unknown_assets = []
    for item in versions or []:
        if not isinstance(item, dict):
            raise ValueError("version must be a dict")
        aid = _text(item.get("asset")
                    or item.get("asset_id"))
        version = _opt_num(item, "version",
                           "version number")
        source_t = _opt_num(item, "source_mtime",
                            "version source_mtime")
        export_t = _opt_num(item, "export_mtime",
                            "version export_mtime")
        digest = _text(item.get("hash")
                       or item.get("sha256"))
        review = _review(item, "approved")
        if aid and aid not in asset_by_id:
            unknown_assets.append(aid)
        if not aid or not _whole(version) \
                or source_t is None or export_t is None \
                or not digest \
                or review not in ASSETGRID_REVIEWS:
            bad_versions.append(
                "%s:v%s" % (aid or "?", version))
        version_rows.append({
            "asset": aid,
            "version": int(version)
            if version is not None else None,
            "source_mtime": source_t,
            "export_mtime": export_t,
            "hash": digest,
            "review_status": review,
            "stale": bool(source_t is not None
                          and export_t is not None
                          and export_t < source_t)})
    version_by_key = {}
    for row in version_rows:
        key = (row["asset"], row["version"])
        if row["asset"] and key not in version_by_key:
            version_by_key[key] = row

    published_rows, bad_published = [], []
    for item in published or []:
        if not isinstance(item, dict):
            raise ValueError("published must be a dict")
        aid = _text(item.get("asset")
                    or item.get("asset_id"))
        version = _opt_num(item, "version",
                           "published version")
        digest = _text(item.get("hash")
                       or item.get("sha256"))
        if aid and aid not in asset_by_id:
            unknown_assets.append(aid)
        if not aid or not _whole(version) or not digest:
            bad_published.append(aid or "?")
        published_rows.append({
            "asset": aid,
            "version": int(version)
            if version is not None else None,
            "hash": digest})
    published_by_asset = {}
    for row in published_rows:
        if row["asset"] \
                and row["asset"] not in published_by_asset:
            published_by_asset[row["asset"]] = row

    stale_exports = [
        "%s:v%d" % (r["asset"], r["version"])
        for r in version_rows if r["stale"]
        and r["version"] is not None]
    current_missing, needs_changes = [], []
    pending_review, old_pending = [], []
    version_gaps = {}
    published_missing, published_stale = [], []
    changed_after_publish = []
    for row in asset_rows:
        aid = row["id"]
        if not aid:
            continue
        have = sorted(
            r["version"] for r in version_rows
            if r["asset"] == aid
            and r["version"] is not None)
        if row["current_version"] is not None \
                and row["current_version"] not in have:
            current_missing.append(
                "%s:v%s" % (aid, row["current_version"]))
        if have:
            missing = [v for v in range(
                1, max(have) + 1) if v not in have]
            if missing:
                version_gaps[aid] = missing
        if row["review_status"] == "needs_changes":
            needs_changes.append(aid)
        elif row["review_status"] == "pending":
            pending_review.append(aid)
        cur = version_by_key.get(
            (aid, row["current_version"]))
        if cur is not None \
                and cur["review_status"] \
                == "needs_changes" \
                and aid not in needs_changes:
            needs_changes.append(aid)
        for ver in version_rows:
            if ver["asset"] == aid \
                    and ver["version"] \
                    != row["current_version"] \
                    and ver["review_status"] == "pending":
                old_pending.append(
                    "%s:v%s" % (aid, ver["version"]))
        pub = published_by_asset.get(aid)
        if pub is None:
            published_missing.append(aid)
            continue
        if pub["version"] != row["current_version"]:
            published_stale.append(
                "%s:published v%s current v%s"
                % (aid, pub["version"],
                   row["current_version"]))
        record = version_by_key.get(
            (aid, pub["version"]))
        if record is None:
            changed_after_publish.append(
                "%s:v%s no version record"
                % (aid, pub["version"]))
        elif record["hash"] != pub["hash"]:
            changed_after_publish.append(
                "%s:v%s hash %s != %s"
                % (aid, pub["version"], pub["hash"],
                   record["hash"]))

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item.get("text"))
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

    labels_by_text = {}
    for row in asset_rows:
        if row["label"]:
            labels_by_text.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    approved = [r["id"] for r in asset_rows
                if r["review_status"] == "approved"]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "assets": asset_rows,
        "versions": version_rows,
        "published": published_rows,
        "captions": caption_rows,
        "stats": {
            "assets": len(asset_rows),
            "versions": len(version_rows),
            "published": len(published_rows),
            "kind_mix": _mix(asset_rows, "kind"),
            "review_mix": _mix(asset_rows,
                               "review_status"),
            "approved_assets": len(approved),
            "stale_exports": stale_exports,
            "current_missing": current_missing,
            "published_missing": published_missing,
            "published_stale": published_stale,
            "changed_after_publish":
                changed_after_publish,
            "needs_changes": needs_changes,
            "pending_review": pending_review,
            "old_pending": old_pending,
            "version_gaps": version_gaps,
            "ship_ready": bool(
                asset_rows and not stale_exports
                and not current_missing
                and not published_missing
                and not published_stale
                and not changed_after_publish
                and not needs_changes
                and not unknown_assets
                and not bad_assets
                and not bad_versions
                and not bad_published
                and not timeline_outside),
            "unknown_assets": sorted(
                set(unknown_assets)),
            "bad_assets": sorted(set(bad_assets)),
            "bad_versions": sorted(set(bad_versions)),
            "bad_published": sorted(
                set(bad_published)),
            "duplicate_assets": _duplicates(
                [r["id"] for r in asset_rows]),
            "duplicate_versions": _duplicates(
                ["%s:v%s" % (r["asset"], r["version"])
                 for r in version_rows]),
            "duplicate_published": _duplicates(
                [r["asset"] for r in published_rows]),
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in asset_rows
                           if not r["label"]],
            "no_assignee": [r["id"] for r in asset_rows
                            if not r["assignee"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "caption_coverage": round(
                _union_seconds(cspans, duration)
                / duration, 6),
            "fast_captions": fast_captions,
            "no_assets": not asset_rows,
            "no_versions": not version_rows,
            "no_published": not published_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def assetgrid_at(title, assets, versions, published,
                 duration_s, asset_id, **kwargs):
    """Asset + its versions and published output
    (or the grid summary); unknown asset refused."""
    req = assetgrid_compile(
        title, assets, versions, published,
        duration_s, **kwargs)
    wanted = _text(asset_id)
    if wanted.lower() == "summary":
        st = req["stats"]
        return {"summary": {
            "assets": st["assets"],
            "versions": st["versions"],
            "published": st["published"],
            "approved_assets": st["approved_assets"],
            "stale_exports": st["stale_exports"],
            "published_missing":
                st["published_missing"],
            "published_stale": st["published_stale"],
            "changed_after_publish":
                st["changed_after_publish"],
            "needs_changes": st["needs_changes"],
            "ship_ready": st["ship_ready"]},
            "asset_count": st["assets"],
            "version_count": st["versions"]}
    for row in req["assets"]:
        if row["id"] == wanted:
            return {"asset": dict(row),
                    "versions": [
                        dict(v) for v in req["versions"]
                        if v["asset"] == wanted],
                    "published": [
                        dict(p)
                        for p in req["published"]
                        if p["asset"] == wanted]}
    raise ValueError("unknown asset %r" % (asset_id,))


def assetgrid_export_json_text(
        title, assets, versions, published,
        duration_s, **kwargs):
    """Asset grid export as JSON text, one row
    per asset plus versions and published."""
    req = assetgrid_compile(
        title, assets, versions, published,
        duration_s, **kwargs)
    st = req["stats"]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "assets": st["assets"],
               "versions": st["versions"],
               "published": st["published"],
               "approved_assets":
                   st["approved_assets"],
               "stale_exports": len(
                   st["stale_exports"]),
               "published_missing": len(
                   st["published_missing"]),
               "published_stale": len(
                   st["published_stale"]),
               "changed_after_publish": len(
                   st["changed_after_publish"]),
               "needs_changes": len(
                   st["needs_changes"]),
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "asset_rows": req["assets"],
               "version_rows": req["versions"],
               "published_rows": req["published"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def assetgrid_export_csv_text(
        title, assets, versions, published,
        duration_s, **kwargs):
    """One row per asset as CSV, plus a totals
    row."""
    payload = json.loads(assetgrid_export_json_text(
        title, assets, versions, published,
        duration_s, **kwargs))
    pub_by = {p["asset"]: p
              for p in payload["published_rows"]}
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["asset", "kind",
                     "current_version",
                     "review_status", "assignee",
                     "published_version",
                     "published_hash", "label"])
    for row in payload["asset_rows"]:
        pub = pub_by.get(row["id"], {})
        writer.writerow(
            [row["id"], row["kind"],
             row["current_version"],
             row["review_status"], row["assignee"],
             pub.get("version", ""),
             pub.get("hash", ""), row["label"]])
    writer.writerow(
        ["total", payload["assets"],
         payload["versions"], payload["published"],
         payload["approved_assets"],
         payload["stale_exports"],
         payload["changed_after_publish"],
         payload["ship_ready"]])
    return buffer.getvalue()


def _published_by(req):
    return {p["asset"]: p for p in req["published"]}


def assetgrid_chapters_text(
        title, assets, versions, published,
        duration_s, **kwargs):
    """Asset lines with kind, current version and
    review, plus a totals line."""
    req = assetgrid_compile(
        title, assets, versions, published,
        duration_s, **kwargs)
    pub_by = _published_by(req)
    out_rows = []
    for row in req["assets"]:
        pub = pub_by.get(row["id"], {})
        out_rows.append(
            "asset %s %s v%s %s published v%s %s"
            % (row["id"], row["kind"],
               row["current_version"],
               row["review_status"],
               pub.get("version", "-"), row["label"]))
    st = req["stats"]
    out_rows.append(
        "assets %d versions %d published %d "
        "approved %d stale %d changed %d "
        "captions %.0f%%"
        % (st["assets"], st["versions"],
           st["published"], st["approved_assets"],
           len(st["stale_exports"]),
           len(st["changed_after_publish"]),
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def assetgrid_manifest_text(
        title, assets, versions, published,
        duration_s, **kwargs):
    """Asset grid manifest with every asset's
    current version, review and published
    output, plus every version record."""
    req = assetgrid_compile(
        title, assets, versions, published,
        duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# assetgrid %s %.3fs %d assets "
                "%d versions %d published ship %s "
                "captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   st["assets"], st["versions"],
                   st["published"], st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    pub_by = _published_by(req)
    for row in req["assets"]:
        pub = pub_by.get(row["id"], {})
        out_rows.append(
            "asset %s %s current v%s %s assignee %s "
            "published v%s %s %s"
            % (row["id"], row["kind"],
               row["current_version"],
               row["review_status"],
               row["assignee"] or "-",
               pub.get("version", "-"),
               pub.get("hash", "-"), row["label"]))
    for ver in req["versions"]:
        out_rows.append(
            "version %s v%s source %s export %s "
            "stale %s %s %s"
            % (ver["asset"], ver["version"],
               ver["source_mtime"],
               ver["export_mtime"], ver["stale"],
               ver["review_status"], ver["hash"]))
    out_rows.append(
        "stale %s missing %s published-stale %s "
        "changed %s needs-changes %s"
        % (st["stale_exports"] or "none",
           st["published_missing"] or "none",
           st["published_stale"] or "none",
           st["changed_after_publish"] or "none",
           st["needs_changes"] or "none"))
    return "\n".join(out_rows) + "\n"


def assetgrid_png_bytes(
        title, assets, versions, published,
        duration_s, **kwargs):
    """Asset grid sheet: one block per asset
    coloured by review status, version ticks
    under it, published marker on top."""
    from PIL import Image, ImageDraw
    req = assetgrid_compile(
        title, assets, versions, published,
        duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "assetgrid %s: %d assets %d versions "
              "published %d ship %s"
              % (req["title"], st["assets"],
                 st["versions"], st["published"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    palette = {"approved": (53, 165, 140),
               "pending": (233, 196, 106),
               "needs_changes": (220, 90, 90)}
    pub_by = _published_by(req)
    ordered = req["assets"][:6]
    x = 30.0
    for row in ordered:
        width = 160.0
        fill = palette.get(row["review_status"],
                           (160, 160, 175))
        draw.rectangle([x, 90, x + width - 8, 250],
                       fill=fill)
        draw.text((x + 6, 104), row["id"][:16],
                  fill=(24, 24, 32))
        draw.text((x + 6, 128), row["kind"][:14],
                  fill=(24, 24, 32))
        draw.text((x + 6, 152),
                  "current v%s" % row["current_version"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 176),
                  row["review_status"][:14],
                  fill=(24, 24, 32))
        pub = pub_by.get(row["id"])
        draw.text((x + 6, 200),
                  "published v%s"
                  % (pub["version"] if pub else "-"),
                  fill=(24, 24, 32))
        ticks = [v for v in req["versions"]
                 if v["asset"] == row["id"]]
        for index, ver in enumerate(ticks[:6]):
            tx = x + 6 + index * 22
            tick_fill = (220, 90, 90) if ver["stale"] \
                else (24, 24, 32)
            draw.rectangle([tx, 226, tx + 16, 240],
                           fill=tick_fill)
        x += width
    y = 290
    for row in ordered:
        pub = pub_by.get(row["id"], {})
        draw.text((30, y),
                  "%s %s v%s %s published v%s %s"
                  % (row["id"][:18], row["kind"],
                     row["current_version"],
                     row["review_status"],
                     pub.get("version", "-"),
                     row["label"][:28]),
                  fill=(220, 220, 232))
        y += 22
    notes = [
        "stale %s changed %s needs-changes %s "
        "captions %.0f%%"
        % (st["stale_exports"] or "none",
           st["changed_after_publish"] or "none",
           st["needs_changes"] or "none",
           100 * st["caption_coverage"]),
        "assetgrid sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def assetgrid_svg_text(
        title, assets, versions, published,
        duration_s, **kwargs):
    """Asset blocks coloured by review as SVG."""
    req = assetgrid_compile(
        title, assets, versions, published,
        duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    fills = {"approved": "#35a58c",
             "pending": "#e9c46a",
             "needs_changes": "#dc5a5a"}
    pub_by = _published_by(req)
    x = 50.0
    for row in req["assets"][:6]:
        width = 160.0
        out.append(
            '<rect id="asset-%s" x="%.0f" y="80" '
            'width="%.0f" height="140" fill="%s"/>'
            % (row["id"], x, width - 12,
               fills.get(row["review_status"],
                         "#5a5a69")))
        out.append(
            '<text x="%.0f" y="244" fill="#f0f0f5" '
            'font-size="12">%s %s</text>'
            % (x + 4, row["id"], row["kind"]))
        pub = pub_by.get(row["id"], {})
        out.append(
            '<text x="%.0f" y="262" fill="#a0a0af" '
            'font-size="11">v%s published v%s</text>'
            % (x + 4, row["current_version"],
               pub.get("version", "-")))
        x += width
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">assetgrid %s: %d assets, '
        '%d versions, %d published</text>'
        % (req["title"], req["stats"]["assets"],
           req["stats"]["versions"],
           req["stats"]["published"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions")}


# (stat key, code, severity, message template,
#  hint, guarantee) — message % stat value, or
# % (a, b, ...) when the key is a tuple of keys.
_FINDING_RULES = (
    (("duplicate_assets", "duplicate_versions",
      "duplicate_published"),
     "assetgrid-duplicate-id", "error",
     "duplicate asset/version/published "
     "%s %s %s",
     "one id per asset, one record per "
     "version, one published output", "assets"),
    (("bad_assets", "bad_versions",
      "bad_published"),
     "assetgrid-bad-input", "error",
     "bad asset/version/published "
     "%s %s %s",
     "kinds, reviews, versions, times "
     "and hashes inside their ranges", "assets"),
    ("unknown_assets", "assetgrid-unknown-ref",
     "error",
     "version/published reference "
     "unknown asset(s) %s",
     "reference declared assets only", "versions"),
    ("current_missing", "assetgrid-current-missing",
     "error", "current version has no record: %s",
     "record the current version before "
     "publishing it", "versions"),
    ("stale_exports", "assetgrid-stale-export",
     "error", "export older than its source: %s",
     "re-export from the current source", "stale"),
    ("published_missing",
     "assetgrid-published-missing", "error",
     "asset(s) with no published "
     "output: %s",
     "publish the current approved "
     "version of every asset", "published"),
    ("published_stale", "assetgrid-published-stale",
     "error",
     "published version behind current: "
     "%s",
     "publish the current version, not "
     "an older one", "published"),
    ("changed_after_publish",
     "assetgrid-changed-after-publish", "error",
     "published output changed after "
     "publish: %s",
     "republish and record the new hash",
     "published"),
    ("needs_changes", "assetgrid-needs-changes",
     "error",
     "asset(s) marked needs-changes: %s",
     "fix and re-approve before shipping",
     "review"),
    ("unlabelled", "assetgrid-unlabelled",
     "warning", "unlabelled asset(s) %s",
     "label every asset", "assets"),
    ("no_assignee", "assetgrid-no-assignee",
     "warning",
     "asset(s) without an assignee %s",
     "assign an owner to every asset", "assets"),
    ("version_gaps", "assetgrid-version-gap",
     "warning", "version sequence gaps %s",
     "record every version or renumber",
     "versions"),
    ("pending_review", "assetgrid-pending-review",
     "warning",
     "asset review still pending %s",
     "approve or request changes", "review"),
    ("old_pending", "assetgrid-old-pending",
     "warning",
     "old version(s) still pending %s",
     "close out old version reviews", "review"),
    ("duplicate_label_text",
     "assetgrid-duplicate-label", "warning",
     "label(s) shared: %s",
     "one label per asset", "assets"),
    ("fast_captions", "assetgrid-fast-caption",
     "warning",
     "caption(s) over 4 words/s: %s",
     "slow captions to reading speed", "exports"),
)


def _emit_rule(add, st, rule):
    keys, code, severity, template, hint, guarantee \
        = rule
    if isinstance(keys, tuple):
        values = tuple(st[k] for k in keys)
        if any(values):
            add(code, severity, template % values,
                hint, guarantee)
    elif st[keys]:
        add(code, severity, template % (st[keys],),
            hint, guarantee)


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not _text(board.get("name")):
        add("assetgrid-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = _text(d.get("licence")).lower() \
        if isinstance(d, dict) else ""
    if licence != "contract-only":
        add("assetgrid-licence", "error",
            "licence %r is not contract-only "
            "(Ouren/GameGrid, MIT per listing, "
            "8 stars; house pattern contract-only, "
            "host outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = assetgrid_compile(
            d.get("title"), d.get("assets"),
            d.get("versions"), d.get("published"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("assetgrid-invalid-input", "error",
            str(exc),
            "declare assets/versions/published "
            "the compiler can hold",
            "assets")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"assets": st["assets"],
                 "versions": st["versions"],
                 "published": st["published"],
                 "approved_assets":
                     st["approved_assets"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_assets"] or st["no_versions"] \
                or st["no_published"]:
            add("assetgrid-empty", "error",
                "no assets, versions or published "
                "outputs declared",
                "declare the asset grid, its "
                "versions and published outputs",
                "assets")
        # Error rules first in declared order, with
        # the two computed messages
        # (timeline_outside, caption coverage)
        # slotted where the gate has always emitted
        # them: after needs-changes / before
        # warnings.
        for rule in _FINDING_RULES[:9]:
            _emit_rule(add, st, rule)
        if st["timeline_outside"]:
            add("assetgrid-timeline-outside",
                "error",
                "caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the "
                "duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("assetgrid-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        for rule in _FINDING_RULES[9:]:
            _emit_rule(add, st, rule)
        if complete:
            if rendered != proof:
                add("assetgrid-rendered-mismatch",
                    "error",
                    "rendered assetgrid compile "
                    "differs from assetgrid_compile "
                    "output",
                    "ship assetgrid_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ASSETGRID_STATUSES:
        add("assetgrid-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("assetgrid-output-failed", "error",
            "assetgrid marked failed",
            "recompile the asset grid; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'assetgrid', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'assetgrid',
        ('board', 'licence', 'title', 'assets',
         'versions', 'published', 'duration_s'),
        _compile_kwargs)


def assetgrid_plan(d):
    """Plan the assetgrid gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "assets",
    "versions", "published", "duration_s",
    "captions", "rendered": <assetgrid_compile
    output>, "status", "accepted": [...]}.
    Ready needs zero errors AND completeness AND
    verification."""
    return _gate_plan("assetgrid",
                      _normalise, _evaluate, d)


def assetgrid_check(plan):
    """Validate a :func:`assetgrid_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("assetgrid", "an",
                       _evaluate,
                       assetgrid_coverage, plan)


def assetgrid_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(assetgrid_check,
                        assetgrid_text, plan)


def assetgrid_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("assetgrid",
                      assetgrid_check, plan)


def assetgrid_coverage():
    """The seven assetgrid guarantees, all
    enforced, plus honest pipeline coverage: the
    gate compiles the declared asset grid itself
    (current versions, stale exports, published
    outputs, changed-after-publish hashes,
    review state, caption coverage); the
    GameGrid host (MIT per listing, contract
    only), folder watching, 3D viewing and host
    file write stay outside."""
    return _gate_coverage(
        ASSETGRID_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('assets', 'covered',
          'kind, current version, assignee'),
         ('versions', 'covered',
          'records, hashes, sequence gaps'),
         ('stale', 'covered',
          'export older than source blocks'),
         ('published', 'covered',
          'current approved output, hash held'),
         ('review', 'covered',
          'needs-changes blocks, pending warns'),
         ('exports', 'covered',
          'captions, sheet, manifest, renders')])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    assets, versions, published, duration_s}
    فيُجمَّع هنا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "assetgrid needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("assets") is None \
                or bundle.get("versions") is None \
                or bundle.get("published") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "assetgrid needs rendered, or "
                "title+assets+versions+published+"
                "duration_s")
        bundle["rendered"] = assetgrid_compile(
            bundle["title"], bundle["assets"],
            bundle["versions"], bundle["published"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = assetgrid_report(assetgrid_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة شبكة الأصول والإصدارات: أصول معلنة "
        "بنوع وإصدار حالي وحالة مراجعة ومسؤول "
        "وسجلات إصدارات بأزمنة مصدر وتصدير وبصمة "
        "ومخرج منشور لكل أصل، والتصدير الأقدم من "
        "مصدره بائت ويحظر والمنشور خلف الحالي أو "
        "المتغير بعد النشر يحظر وneeds-changes "
        "يحظر، وورقة شبكة PNG ومخطط SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(assetgrid asset version grid current "
        "stale export published hash review "
        "assignee production tracker auditable)",
        "board{name}, licence, title, assets, "
        "versions, published, duration_s, "
        "captions?, rendered? | "
        "title+assets+versions+published+"
        "duration_s, accepted?"),
}
