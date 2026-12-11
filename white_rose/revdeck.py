"""بوابة رزمة مراجعة بالتمرير (film.revdeck).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``revdeck`` في القلم الحي (run155): رزمة
مراجعة معلنة ببطاقات (لقطة شاشة، فيديو، قبل/بعد،
رابط حي) لكل منها مراجعة ثابتة ومرجع وسائط
ومسند ومشروع، وقرارات تمرير (موافقة، تغييرات،
لاحقًا) مربوطة بالمراجعة التي رُوجعت بالضبط فلا
تنتقل موافقة قديمة لنسخة أحدث، وقائمة تنظيف
وسائط قابلة للحذف متى تقررت بطاقتها أو استُبدلت،
ودفعة تصدير مجمَّعة للبطاقات المقررة جاهزة
للمطالبة والتأكيد والتحقق — التغييرات المطلوبة
والبطاقات غير المقررة والموافقات البائتة يحظرون
قبل الشحن، و«لاحقًا» تحذّر فقط. نموذج
OMrice8383/reviewdeck مدروس منها (MIT حسب
القائمة، أُنشئ 2026-11-30؛ نمط البيت يبقي المضيف
خارجًا كما دوّن القلم) — عقد فقط، لا مضيف ولا
كود ولا نص مضمّن، ولا يُدّعى أن واجهة تمرير أو
تخزين وسائط شُغّلا ولا أن ملف مضيف كُتب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث revdeck/review deck/approval revision لم
يجد مكافئًا): ``film.gitboard`` يطبع لقطات بدمج
فروع، و``film.contmem`` ذاكرة استمرارية إنتاج،
و``film.approval_board`` لوحة ملاحظات استشارية؛
لا شيء قبلها ربط موافقة بشرية بالمراجعة الثابتة
التي رُوجعت مع رفض الموافقة البائتة وتنظيف
الوسائط ودفعة تصدير في رزمة واحدة قابلة للتدقيق.

- :func:`revdeck_compile` تجميع رزمة المراجعة.
- :func:`revdeck_at` بطاقة وقرارها أو ملخص التصدير.
- :func:`revdeck_export_json_text` تصدير JSON.
- :func:`revdeck_export_csv_text` تصدير CSV.
- :func:`revdeck_png_bytes` ورقة بطاقات PNG.
- :func:`revdeck_svg_text` كتل بطاقات SVG.
- :func:`revdeck_chapters_text` فصول البطاقات.
- :func:`revdeck_manifest_text` بيان الرزمة.
- البوابة ``revdeck_plan/check/report/text/
  coverage`` تحكم على الحزمة {deck, licence,
  title, cards, decisions, duration_s,
  current_revision, captions, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف reviewdeck (MIT حسب القائمة، عقد
فقط بنمط البيت) وواجهة التمرير وتخزين الوسائط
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

CAPABILITY = "film.revdeck"

REVDECK_GUARANTEES = (
    ("declared", "review deck named and licence "
     "contract-only (OMrice8383/reviewdeck, MIT per "
     "listing, created 2026-11-30; house pattern "
     "keeps the host outside, no code or text "
     "copied, and a claimed non-contract licence "
     "blocks)"),
    ("cards", "every review card declares an id, "
     "label, kind screenshot|video|before_after|"
     "live_link, an immutable revision, a media "
     "reference, an assignee and a project; a card "
     "missing its revision or media blocks"),
    ("binding", "every decision binds to the exact "
     "revision it reviewed: a decision whose "
     "revision differs from the card revision is a "
     "stale approval and blocks, so an old approval "
     "never applies to a newer version"),
    ("verdicts", "verdicts are approve, changes or "
     "later, one decision per card; changes "
     "requested and undecided cards block shipping, "
     "a later verdict only warns as pending, and "
     "unknown or double decisions block"),
    ("cleanup", "disposable media is listed for "
     "deletion once its card is decided or "
     "superseded by a newer revision, so review "
     "media never outlives the decision it served"),
    ("export", "decided cards compile into a "
     "structured export batch ready to claim, ack "
     "and verify, one row per card with its verdict "
     "and bound revision"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; "
     "sheet, SVG, chapters, manifest and export "
     "JSON/CSV are compiled deterministically and "
     "hashed"),
)
REVDECK_STATUSES = ("completed", "failed")
REVDECK_MAX_ITEMS = 65536
REVDECK_KINDS = ("screenshot", "video",
                 "before_after", "live_link")
REVDECK_VERDICTS = ("approve", "changes", "later")
REVDECK_VERDICT_ALIASES = {
    "like": "approve", "approved": "approve",
    "request-changes": "changes",
    "request_changes": "changes",
    "changes-requested": "changes"}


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


def revdeck_compile(title, cards, decisions,
                    duration_s, captions=None,
                    current_revision=None):
    """Compile a declared swipe-review deck.

    Searched first: gitboard prints takes by
    merging branches and contmem holds production
    memory, but nothing binds a human approval to
    the immutable revision that was reviewed:
    review cards (screenshot, video, before/after,
    live link), swipe verdicts approve, changes or
    later, stale-approval refusal when the decision
    revision differs from the card revision,
    disposable-media cleanup and a claimable export
    batch. This gate does that deterministically.
    Structural problems raise; contract violations
    are measured. Changes requested, undecided
    cards and stale approvals block; later warns."""
    import hashlib as _hashlib
    if not isinstance(title, str) or not title.strip():
        raise ValueError("revdeck title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    current = str(current_revision or "").strip() or None
    for name, value in (("cards", cards),
                        ("decisions", decisions),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > REVDECK_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    card_rows, bad_cards = [], []
    missing_revision, missing_media = [], []
    for item in cards or []:
        if not isinstance(item, dict):
            raise ValueError("card must be a dict")
        cid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        kind = str(item.get("kind") or "").strip().lower()
        revision = str(item.get("revision") or "").strip()
        media = str(item.get(
            "media_ref", item.get(
                "media", item.get("media_url")))
            or "").strip()
        assignee = str(item.get("assignee") or "").strip()
        project = str(item.get("project") or "").strip()
        superseded_by = str(
            item.get("superseded_by") or "").strip()
        bad = False
        if kind not in REVDECK_KINDS:
            bad = True
        if not cid:
            bad = True
        if not revision:
            bad = True
            missing_revision.append(cid or "?")
        if not media:
            bad = True
            missing_media.append(cid or "?")
        if bad:
            bad_cards.append(cid or "?")
        card_rows.append({
            "id": cid, "label": label, "kind": kind,
            "revision": revision, "media_ref": media,
            "assignee": assignee, "project": project,
            "superseded_by": superseded_by,
            "verdict": None, "decision_revision": None,
            "note": "", "bound": False,
            "state": "undecided"})
    card_by_id = {}
    for row in card_rows:
        if row["id"] and row["id"] not in card_by_id:
            card_by_id[row["id"]] = row

    decision_rows, bad_decisions = [], []
    unknown_cards, double_decisions = [], []
    stale_approvals, stale_decisions = [], []
    seen_cards = {}
    for item in decisions or []:
        if not isinstance(item, dict):
            raise ValueError("decision must be a dict")
        cid = str(item.get(
            "card", item.get("card_id")) or "").strip()
        verdict = str(item.get("verdict") or ""
                      ).strip().lower()
        verdict = REVDECK_VERDICT_ALIASES.get(
            verdict, verdict)
        revision = str(item.get("revision") or "").strip()
        note = str(item.get("note") or "").strip()
        reviewer = str(item.get("reviewer") or "").strip()
        bad = False
        if verdict not in REVDECK_VERDICTS:
            bad = True
        if not cid or not revision:
            bad = True
        if bad:
            bad_decisions.append(cid or "?")
        seen_cards[cid] = seen_cards.get(cid, 0) + 1
        if seen_cards[cid] > 1 and cid:
            double_decisions.append(cid)
        card = card_by_id.get(cid)
        bound = bool(card is not None and revision
                     and revision == card["revision"])
        if cid and card is None:
            unknown_cards.append(cid)
        if card is not None and revision \
                and not bound:
            stale_decisions.append(
                "%s:%s!=%s" % (cid, revision,
                               card["revision"]))
            if verdict == "approve":
                stale_approvals.append(
                    "%s:%s!=%s" % (cid, revision,
                                   card["revision"]))
        row = {"card": cid, "verdict": verdict,
               "revision": revision, "note": note,
               "reviewer": reviewer, "bound": bound}
        decision_rows.append(row)
        if card is not None and seen_cards[cid] == 1:
            card["verdict"] = verdict
            card["decision_revision"] = revision
            card["note"] = note
            card["bound"] = bound
            card["state"] = (
                verdict if bound else "stale")

    superseded = [
        r["id"] for r in card_rows
        if r["superseded_by"] or (
            current is not None and r["revision"]
            and r["revision"] != current)]
    cleanup = []
    for row in card_rows:
        if not row["media_ref"]:
            continue
        if row["id"] in superseded:
            cleanup.append({
                "card": row["id"],
                "media_ref": row["media_ref"],
                "reason": "superseded"})
        elif row["verdict"] in ("approve", "changes"):
            cleanup.append({
                "card": row["id"],
                "media_ref": row["media_ref"],
                "reason": "decided"})
    export_batch = [
        {"card": r["id"], "kind": r["kind"],
         "verdict": r["verdict"],
         "revision": r["revision"],
         "assignee": r["assignee"],
         "project": r["project"], "note": r["note"]}
        for r in card_rows
        if r["verdict"] in ("approve", "changes")
        and r["bound"]]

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
    for row in card_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])

    def _mix(rows, key):
        out = {}
        for row in rows:
            if row[key]:
                out[row[key]] = out.get(row[key], 0) + 1
        return dict(sorted(out.items()))

    def _rollup(key):
        out = {}
        for row in card_rows:
            name = row[key] or "(none)"
            lane = out.setdefault(name, {
                "cards": 0, "approve": 0,
                "changes": 0, "later": 0,
                "undecided": 0})
            lane["cards"] += 1
            state = row["state"]
            lane[state if state in lane
                 else "undecided"] += 1
        return dict(sorted(out.items()))

    approved = [r["id"] for r in card_rows
                if r["state"] == "approve"]
    changes = [r["id"] for r in card_rows
               if r["state"] == "changes"]
    later = [r["id"] for r in card_rows
             if r["state"] == "later"]
    undecided = [r["id"] for r in card_rows
                 if r["verdict"] is None]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "current_revision": current,
        "cards": card_rows,
        "decisions": decision_rows,
        "captions": caption_rows,
        "stats": {
            "cards": len(card_rows),
            "decisions": len(decision_rows),
            "kind_mix": _mix(card_rows, "kind"),
            "verdict_mix": _mix(decision_rows,
                                "verdict"),
            "approved": approved,
            "changes_requested": changes,
            "later": later,
            "undecided": undecided,
            "decided": len(approved) + len(changes),
            "approval_rate": round(
                len(approved) / len(card_rows), 6)
            if card_rows else 0.0,
            "ship_ready": bool(
                card_rows
                and len(approved) == len(card_rows)
                and not stale_approvals),
            "export_batch": export_batch,
            "export_ready": len(export_batch),
            "cleanup_media": cleanup,
            "cleanup_count": len(cleanup),
            "superseded_cards": sorted(set(superseded)),
            "stale_approvals": sorted(
                set(stale_approvals)),
            "stale_decisions": sorted(
                set(stale_decisions)),
            "unknown_cards": sorted(set(unknown_cards)),
            "double_decisions": sorted(
                set(double_decisions)),
            "bad_cards": sorted(set(bad_cards)),
            "bad_decisions": sorted(set(bad_decisions)),
            "missing_revision": sorted(
                set(missing_revision)),
            "missing_media": sorted(set(missing_media)),
            "duplicate_cards": _dups(
                [r["id"] for r in card_rows]),
            "projects": _rollup("project"),
            "assignees": _rollup("assignee"),
            "no_assignee": [r["id"] for r in card_rows
                            if not r["assignee"]],
            "no_project": [r["id"] for r in card_rows
                           if not r["project"]],
            "changes_without_note": [
                r["id"] for r in card_rows
                if r["state"] == "changes"
                and not r["note"]],
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in card_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "no_cards": not card_rows,
            "no_decisions": not decision_rows}}
    import json as _json
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def revdeck_at(title, cards, decisions, duration_s,
               card_id, **kwargs):
    """Card row + its decision (or the export batch
    summary); unknown card refused."""
    req = revdeck_compile(
        title, cards, decisions, duration_s, **kwargs)
    wanted = str(card_id or "").strip()
    if wanted.lower() == "export":
        st = req["stats"]
        return {"export": {
            "batch": st["export_batch"],
            "ready": st["export_ready"],
            "cleanup_media": st["cleanup_media"],
            "ship_ready": st["ship_ready"],
            "stale_approvals": st["stale_approvals"],
            "changes_requested":
                st["changes_requested"],
            "undecided": st["undecided"]},
            "card_count": st["cards"],
            "decision_count": st["decisions"]}
    for row in req["cards"]:
        if row["id"] == wanted:
            return {"card": dict(row),
                    "decisions": [
                        dict(d) for d in req["decisions"]
                        if d["card"] == wanted]}
    raise ValueError("unknown card %r" % (card_id,))


def revdeck_export_json_text(
        title, cards, decisions, duration_s, **kwargs):
    """Structured review export as JSON text, one
    row per decided card plus the cleanup list."""
    import json as _json
    req = revdeck_compile(
        title, cards, decisions, duration_s, **kwargs)
    st = req["stats"]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "current_revision":
                   req["current_revision"],
               "cards": st["cards"],
               "decisions": st["decisions"],
               "approved": len(st["approved"]),
               "changes_requested":
                   len(st["changes_requested"]),
               "later": len(st["later"]),
               "undecided": len(st["undecided"]),
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "export_batch": st["export_batch"],
               "cleanup_media": st["cleanup_media"],
               "card_rows": req["cards"],
               "decision_rows": req["decisions"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def revdeck_export_csv_text(
        title, cards, decisions, duration_s, **kwargs):
    """One row per review card as CSV, plus a
    totals row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(revdeck_export_json_text(
        title, cards, decisions, duration_s, **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["card", "kind", "verdict",
                     "revision", "bound", "assignee",
                     "project", "media_ref"])
    for row in payload["card_rows"]:
        writer.writerow(
            [row["id"], row["kind"],
             row["verdict"] or "undecided",
             row["revision"], row["bound"],
             row["assignee"], row["project"],
             row["media_ref"]])
    writer.writerow(
        ["total", payload["cards"],
         payload["decisions"], payload["approved"],
         payload["changes_requested"],
         payload["later"], payload["undecided"],
         payload["ship_ready"]])
    return buffer.getvalue()


def revdeck_chapters_text(
        title, cards, decisions, duration_s, **kwargs):
    """One chapter line per card + totals line."""
    req = revdeck_compile(
        title, cards, decisions, duration_s, **kwargs)
    rows = []
    for row in req["cards"]:
        rows.append(
            "card %s %s verdict %s revision %s "
            "bound %s assignee %s %s"
            % (row["id"], row["kind"],
               row["verdict"] or "undecided",
               row["revision"], row["bound"],
               row["assignee"] or "none",
               row["label"]))
    st = req["stats"]
    rows.append(
        "cards %d decisions %d approve %d changes %d "
        "later %d undecided %d export %d cleanup %d "
        "captions %.0f%%"
        % (st["cards"], st["decisions"],
           len(st["approved"]),
           len(st["changes_requested"]),
           len(st["later"]), len(st["undecided"]),
           st["export_ready"], st["cleanup_count"],
           100 * st["caption_coverage"]))
    return "\n".join(rows) + "\n"


def revdeck_manifest_text(
        title, cards, decisions, duration_s, **kwargs):
    """Review-deck manifest with the bound verdict
    per card and the cleanup list."""
    req = revdeck_compile(
        title, cards, decisions, duration_s, **kwargs)
    st = req["stats"]
    rows = ["# revdeck %s %.3fs %d cards "
            "%d decisions approve %d ship %s "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["cards"], st["decisions"],
               len(st["approved"]), st["ship_ready"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["cards"]:
        rows.append(
            "card %s %s revision %s media %s "
            "verdict %s bound %s assignee %s "
            "project %s %s"
            % (row["id"], row["kind"],
               row["revision"], row["media_ref"],
               row["verdict"] or "undecided",
               row["bound"],
               row["assignee"] or "none",
               row["project"] or "none",
               row["label"]))
    for item in st["cleanup_media"]:
        rows.append(
            "cleanup %s %s %s"
            % (item["card"], item["reason"],
               item["media_ref"]))
    rows.append(
        "deck stale-approvals %s changes %s "
        "undecided %s unknown-cards %s "
        "double-decisions %s"
        % (st["stale_approvals"] or "none",
           st["changes_requested"] or "none",
           st["undecided"] or "none",
           st["unknown_cards"] or "none",
           st["double_decisions"] or "none"))
    return "\n".join(rows) + "\n"


def revdeck_png_bytes(
        title, cards, decisions, duration_s, **kwargs):
    """Card columns + verdict lanes."""
    import io as _io
    from PIL import Image, ImageDraw
    req = revdeck_compile(
        title, cards, decisions, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "revdeck %s: %d cards %d decisions "
              "approve %d changes %d later %d"
              % (req["title"], st["cards"],
                 st["decisions"], len(st["approved"]),
                 len(st["changes_requested"]),
                 len(st["later"])),
              fill=(240, 240, 245))
    rows = req["cards"][:7]
    col_w = 1000 // max(1, len(rows))
    palette = {"approve": (53, 165, 140),
               "changes": (190, 90, 70),
               "later": (233, 196, 106),
               "stale": (200, 60, 60)}
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        draw.rectangle([x, 60, x + col_w - 12, 330],
                       outline=(240, 240, 245), width=1)
        fill = palette.get(row["state"],
                           (90, 90, 105))
        draw.rectangle(
            [x + 8, 170, x + col_w - 20, 260],
            fill=fill)
        draw.text((x + 8, 70), row["id"][:16],
                  fill=(240, 240, 245))
        draw.text((x + 8, 90), row["kind"][:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 110),
                  (row["verdict"] or "undecided")[:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 130),
                  "rev %s" % row["revision"][:12],
                  fill=(200, 200, 215))
        draw.text((x + 8, 268),
                  "bound %s" % row["bound"],
                  fill=(160, 160, 175))
        draw.text((x + 8, 286), row["label"][:16],
                  fill=(160, 160, 175))
    y = 356
    lane_rows = req["cards"][:8]
    lane_w = 860 // max(1, len(lane_rows))
    for verdict in REVDECK_VERDICTS + ("undecided",):
        draw.text((50, y), verdict,
                  fill=(240, 240, 245))
        for index, card in enumerate(lane_rows):
            x = 190 + index * lane_w
            state = card["state"]
            if state == verdict or (
                    verdict == "undecided"
                    and card["verdict"] is None):
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    fill=palette.get(
                        state, (90, 90, 105)))
            else:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    outline=(90, 90, 105), width=1)
        y += 22
    notes = [
        "ship %s export %d cleanup %d captions %.0f%%"
        % (st["ship_ready"], st["export_ready"],
           st["cleanup_count"],
           100 * st["caption_coverage"]),
        "revdeck sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def revdeck_svg_text(
        title, cards, decisions, duration_s, **kwargs):
    """Card blocks + verdicts as SVG."""
    req = revdeck_compile(
        title, cards, decisions, duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    rows = req["cards"][:7]
    col_w = 1000 // max(1, len(rows))
    fills = {"approve": "#35a58c",
             "changes": "#be5a46",
             "later": "#e9c46a", "stale": "#c83c3c"}
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        out.append(
            '<rect id="card-%s" x="%d" y="80" '
            'width="%d" height="140" fill="%s"/>'
            % (row["id"], x, col_w - 12,
               fills.get(row["state"], "#5a5a69")))
        out.append(
            '<text x="%d" y="244" fill="#f0f0f5" '
            'font-size="12">%s %s</text>'
            % (x + 4, row["id"],
               row["verdict"] or "undecided"))
        out.append(
            '<text x="%d" y="262" fill="#a0a0af" '
            'font-size="11">%s rev %s</text>'
            % (x + 4, row["kind"],
               row["revision"][:12]))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">revdeck %s: %d cards, '
        '%d decisions, approve %d</text>'
        % (req["title"], req["stats"]["cards"],
           req["stats"]["decisions"],
           len(req["stats"]["approved"])))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "current_revision":
                d.get("current_revision")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    deck = d.get("deck") if isinstance(d, dict) \
        else None
    if not isinstance(deck, dict) \
            or not str(deck.get("name") or "").strip():
        add("revdeck-deck-undeclared", "error",
            "review deck name not declared",
            "declare deck {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("revdeck-licence", "error",
            "licence %r is not contract-only "
            "(OMrice8383/reviewdeck, MIT per listing; "
            "house pattern keeps the host outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = revdeck_compile(
            d.get("title"), d.get("cards"),
            d.get("decisions"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("revdeck-invalid-input", "error",
            str(exc),
            "declare cards/decisions the "
            "compiler can hold",
            "cards")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"cards": st["cards"],
                 "decisions": st["decisions"],
                 "approved": len(st["approved"]),
                 "export_ready": st["export_ready"],
                 "cleanup_count": st["cleanup_count"],
                 "sha256": proof["sha256"]}
        if st["no_cards"] or st["no_decisions"]:
            add("revdeck-empty", "error",
                "no cards or decisions declared",
                "declare cards and decisions",
                "cards")
        if st["duplicate_cards"]:
            add("revdeck-duplicate-id", "error",
                "duplicate card id(s) %s"
                % (st["duplicate_cards"],),
                "one id per review card", "cards")
        if st["bad_cards"] or st["bad_decisions"]:
            add("revdeck-bad-input", "error",
                "bad card/decision %s %s, missing "
                "revision %s, missing media %s"
                % (st["bad_cards"], st["bad_decisions"],
                   st["missing_revision"],
                   st["missing_media"]),
                "ids, kinds, revision and media on "
                "cards; verdict and revision on "
                "decisions",
                "cards")
        if st["unknown_cards"]:
            add("revdeck-unknown-card", "error",
                "decision on unknown card(s) %s"
                % (st["unknown_cards"],),
                "decide declared cards only",
                "decisions")
        if st["double_decisions"]:
            add("revdeck-double-decision", "error",
                "card(s) decided twice %s"
                % (st["double_decisions"],),
                "one decision per card", "verdicts")
        if st["stale_approvals"] \
                or st["stale_decisions"]:
            add("revdeck-stale-approval", "error",
                "decision revision differs from "
                "card revision %s"
                % (st["stale_decisions"],),
                "re-review the current revision; "
                "old approvals never carry over",
                "binding")
        if st["changes_requested"]:
            add("revdeck-changes-requested", "error",
                "changes requested on %s"
                % (st["changes_requested"],),
                "fix and re-register a new card "
                "revision", "verdicts")
        if st["undecided"]:
            add("revdeck-undecided", "error",
                "undecided card(s) %s"
                % (st["undecided"],),
                "swipe every card before shipping",
                "verdicts")
        if st["timeline_outside"]:
            add("revdeck-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "captioned")
        if st["caption_coverage"] < 0.5:
            add("revdeck-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("revdeck-unlabelled", "warning",
                "unlabelled card(s) %s"
                % (st["unlabelled"],),
                "label every review card", "cards")
        if st["later"]:
            add("revdeck-later-pending", "warning",
                "later verdict pending on %s"
                % (st["later"],),
                "return to the deferred cards",
                "verdicts")
        if st["no_assignee"] or st["no_project"]:
            add("revdeck-unassigned", "warning",
                "no assignee %s, no project %s"
                % (st["no_assignee"],
                   st["no_project"]),
                "assign every card to a person "
                "and a project", "cards")
        if st["changes_without_note"]:
            add("revdeck-changes-no-note", "warning",
                "changes requested without a note "
                "on %s"
                % (st["changes_without_note"],),
                "say what must change", "verdicts")
        if st["superseded_cards"]:
            add("revdeck-superseded", "warning",
                "superseded card(s) %s; their media "
                "is on the cleanup list"
                % (st["superseded_cards"],),
                "delete disposable media of "
                "superseded cards", "cleanup")
        if st["duplicate_labels"]:
            add("revdeck-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per review card",
                "cards")
        if st["fast_captions"]:
            add("revdeck-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("revdeck-rendered-mismatch", "error",
                    "rendered revdeck compile differs "
                    "from revdeck_compile output",
                    "ship revdeck_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in REVDECK_STATUSES:
        add("revdeck-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("revdeck-output-failed", "error",
            "revdeck marked failed",
            "recompile the deck; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'revdeck', raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'revdeck',
        ('deck', 'licence', 'title', 'cards',
         'decisions', 'duration_s',
         'current_revision'),
        _compile_kwargs)


def revdeck_plan(d):
    """Plan the revdeck gate. ``d`` is
    {"deck": {"name"}, "licence":
    "contract-only", "title", "cards",
    "decisions", "duration_s",
    "current_revision", "captions",
    "rendered": <revdeck_compile output>,
    "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("revdeck",
                      _normalise,
                      _evaluate, d)


def revdeck_check(plan):
    """Validate a :func:`revdeck_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("revdeck", "a",
                       _evaluate,
                       revdeck_coverage, plan)


def revdeck_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(revdeck_check,
                        revdeck_text, plan)


def revdeck_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("revdeck",
                      revdeck_check, plan)


def revdeck_coverage():
    """The seven revdeck guarantees, all enforced,
    plus honest pipeline coverage: the Pen compiles
    the declared review deck itself (cards with
    immutable revisions, verdicts bound to the
    reviewed revision, stale-approval refusal,
    disposable-media cleanup, claimable export
    batch, caption coverage); the reviewdeck host
    (MIT per listing, contract only by house
    pattern), swipe UI, media storage and host
    file write stay outside."""
    return _gate_coverage(
        REVDECK_GUARANTEES,
        [('declared', 'covered',
          'review deck, contract-only licence'),
         ('cards', 'covered',
          'kinds, revision, media, assignee'),
         ('binding', 'covered',
          'stale approval blocks'),
         ('verdicts', 'covered',
          'approve, changes, later, undecided'),
         ('cleanup', 'covered',
          'decided or superseded media listed'),
         ('export', 'covered',
          'claimable batch, JSON/CSV rows'),
         ('captioned', 'covered',
          'coverage, reading speed, renders')])


def _handler(payload):
    """حزمة كاملة، أو {deck, licence, title,
    cards, decisions, duration_s} فيُجمَّع هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "revdeck needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("cards") is None \
                or bundle.get("decisions") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "revdeck needs rendered, or "
                "title+cards+decisions+duration_s")
        bundle["rendered"] = revdeck_compile(
            bundle["title"], bundle["cards"],
            bundle["decisions"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = revdeck_report(revdeck_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة رزمة مراجعة بالتمرير: بطاقات "
        "لقطة وفيديو وقبل/بعد ورابط حي بمراجعات "
        "ثابتة ومراجع وسائط ومسندين ومشاريع، "
        "وقرارات موافقة وتغييرات ولاحقًا مربوطة "
        "بالمراجعة المراجعة بالضبط فالموافقة "
        "البائتة تحظر، وتنظيف وسائط مقررة أو "
        "مستبدلة، ودفعة تصدير جاهزة للمطالبة، "
        "وورقة بطاقات PNG ومخطط SVG وفصول وبيان "
        "وتصدير JSON وCSV قبل الشحن (revdeck "
        "review deck swipe card verdict approve "
        "changes later revision binding stale "
        "approval cleanup export batch auditable)",
        "deck{name}, licence, title, cards, "
        "decisions, duration_s, "
        "current_revision?, captions?, rendered? "
        "| title+cards+decisions+duration_s, "
        "accepted?"),
}
