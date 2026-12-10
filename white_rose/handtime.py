"""بوابة عدم الكتابة فوق التوقيت اليدوي (film.handtime).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``handtime`` في القلم الحي (هبطت على main بعد ``b180079``
حتى ``ae327b6``): إعادة تشغيل ASR/المحاذاة على مستند ترجمة
دعاء/كلمات يجب ألا تدمّر أبدًا الكلمات التي وقّتها إنسان
بيده. هنا دمج توقيت فقط من الصفر: الكلمات اليدوية (معرّفات
``hand_ids`` المعلنة و/أو كلمات مختومة ``"hand": True`` في
المستند) تحتفظ بنصها وبدايتها ونهايتها حرفيًا، والتوقيت
الآلي لها يُسجَّل في التدقيق مُهمَلًا لا مطبَّقًا أبدًا.
التوقيتات الآلية تُطابَق بمعرّف ثابت (تغطية جزئية مسموحة،
وغير الملموس يحتفظ بتوقيته) أو بالترتيب (واحد لكل كلمة
بالضبط)؛ وخلط الطريقتين والمجهول والمكرر كلها ترفع. التداخل
عند حد يدوي/آلي يُحلّ بقصّ الحافة الآلية فقط؛ وكلمة آلية
تُعصر تحت الحد الأدنى للمدة (أو تُبتلع كاملة داخل كتلة
يدوية) تعارض مُبلَّغ يحتفظ بتوقيته الأصلي — لا تشويه صامت
ولا تحريك لكتلة يدوية — والبوابة تمنع الشحن حتى يحلّه
إنسان. نص الترجمة للمؤلف ولا يعيد كتابته المرور الآلي
أبدًا (اختلاف كلمة آلية يُدقَّق تحذيرًا). الفكرة والعتبات
مدروسة من مرجع القلم؛ الكود هنا من الصفر بمكتبة قياسية
فقط، بلا استيراد من القلم وبلا نسخ حرفي وبلا أي مسار مدفوع.

الفرق عن القدرات القريبة: ``film.wordcaps`` تجمّد المستند
القابل للتحرير وتطبّق التعديلات المعلنة وتقيس غطاء الكلام،
و``film.word_caption`` تجمّع التوقيتات إلى VTT/SRT،
و``film.lyric_anchor`` تصنع التوقيتات من نص معروف. هذه
تضيف عقد الدمج نفسه: توقيت آلي جديد حول كتل يدوية لا
تُمسّ، بتدقيق لكل كلمة وهاشين مثبّتين.

- :func:`caption_doc_retime` الدمج نفسه: مستند مدمج +
  تدقيق (kept-hand/retimed/trimmed-edge/unchanged/conflict)
  + تعارضات + عدّادات + ``sha256`` على المستند والتدقيق
  والتعارضات ومعرّفات اليد، و``hand_sha256`` على الكتل
  اليدوية كما بقيت. المستند المدخل لا يُمسّ أبدًا،
  والمدمج يختم الكلمات اليدوية فيحميها الدمج التالي دون
  إعادة إعلان.
- البوابة ``handtime_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source{timings, doc, auto_timings,
  hand_ids, min_duration_s}, measured, accepted} بست
  ضمانات: إعلان، يد محفوظة، إعادة توقيت لغير اليدوي فقط،
  حواف مقصوصة وترتيب نظيف، لا معصور ولا مبتلع، ومخرج
  معاد اشتقاقه بهاش مثبّت. الإعفاءات ``accepted`` بكود
  دقيق + سبب مكتوب؛ التحذير وحده يسحب ``handtime_verified``
  وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: حلّ التعارض يبقى تعديلًا إنسانيًا (ثم إعادة دمج)،
ودقة التوقيتات الآلية نفسها مسؤولية مصدرها المعلن لا هذه
البوابة؛ الدمج توقيت فقط ولا يولّد صوتًا ولا نصًا.
"""

import copy
import hashlib
import json

from .wordcaps import caption_doc_build

CAPABILITY = "film.handtime"

HANDTIME_GUARANTEES = (
    ("declared", "الفيلم ومصدر التوقيت الآلي واليدوي معلنة"),
    ("hand_kept", "نص اليدوي وبدايته ونهايته حرفية"),
    ("retimed", "التوقيت الآلي لغير اليدوي فقط"),
    ("edges", "الحواف الآلية مقصوصة والترتيب بلا تداخل"),
    ("conflicts", "لا كلمة آلية معصورة ولا مبتلعة"),
    ("output", "الدمج معاد اشتقاقه والهاش مثبّت ومكتمل"),
)
HANDTIME_STATUSES = ("completed", "failed")
HANDTIME_MIN_DURATION_S = 0.10
HANDTIME_HAND_SHARE_WARN = 0.50
HANDTIME_TRIMS_WARN = 4


def _round6(value):
    return round(float(value), 6)


def _validate_doc(doc):
    """تحقق من مستند caption_doc وأعد كلماته ومعرّفاته."""
    if not isinstance(doc, dict) \
            or doc.get("kind") != "caption_doc":
        raise ValueError("not a caption_doc document")
    words = doc.get("words")
    if not isinstance(words, list) or not words:
        raise ValueError("caption document needs >=1 word")
    ids = []
    prev_end = None
    for word in words:
        if not isinstance(word, dict) or not word.get("id") \
                or not str(word.get("word", "") or "").strip():
            raise ValueError("every word needs an id and text")
        start = float(word["start_s"])
        end = float(word["end_s"])
        if start < 0 or end <= start:
            raise ValueError(
                "word %r has bad timing" % (word["id"],))
        if prev_end is not None and start < prev_end:
            raise ValueError(
                "document words must be ordered, "
                "non-overlapping")
        prev_end = end
        ids.append(word["id"])
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate word ids in document")
    return words, ids


def _parse_auto(auto_timings, ids, word_count):
    """حلّل التوقيتات الآلية وطابِقها بمعرّف أو بالترتيب."""
    parsed = []
    for item in list(auto_timings or []):
        if isinstance(item, dict):
            parsed.append({
                "id": item.get("id"),
                "word": (str(item["word"]).strip()
                         if item.get("word") else None),
                "start_s": float(item["start_s"]),
                "end_s": float(item["end_s"])})
        else:
            word, start, end = item
            parsed.append({
                "id": None,
                "word": str(word).strip() or None,
                "start_s": float(start),
                "end_s": float(end)})
    for cand in parsed:
        if cand["start_s"] < 0 \
                or cand["end_s"] <= cand["start_s"]:
            raise ValueError("auto timings need 0<=start<end")
        cand["start_s"] = _round6(cand["start_s"])
        cand["end_s"] = _round6(cand["end_s"])
    with_id = [c for c in parsed if c["id"] is not None]
    if with_id and len(with_id) != len(parsed):
        raise ValueError(
            "auto timings mix id and order matching")
    auto = {}
    if with_id:
        for cand in parsed:
            if cand["id"] not in ids:
                raise ValueError(
                    "unknown auto word id %r" % (cand["id"],))
            if cand["id"] in auto:
                raise ValueError(
                    "duplicate auto timing for %r"
                    % (cand["id"],))
            auto[cand["id"]] = cand
    elif parsed:
        if len(parsed) != word_count:
            raise ValueError(
                "order-matched auto timings need exactly "
                "one per word (%d given, %d words)"
                % (len(parsed), word_count))
        auto = {wid: cand for wid, cand in zip(ids, parsed)}
    return auto


def caption_doc_retime(doc, auto_timings, hand_ids=(),
                       min_duration_s=HANDTIME_MIN_DURATION_S):
    """ادمج توقيتات آلية جديدة دون الكتابة فوق اليدوي أبدًا.

    ``doc`` مستند ``caption_doc`` (انظر
    ``wordcaps.caption_doc_build``)؛ ``auto_timings`` إما
    قواميس بمعرّف ثابت ``id`` (مع ``start_s``/``end_s``
    وكلمة اختيارية) تُطابَق بالمعرّف، أو ثلاثيات
    ``(word, start_s, end_s)``/قواميس بلا معرّف تُطابَق
    بالترتيب (واحد لكل كلمة بالضبط). اليدوي هو ``hand_ids``
    زائد أي كلمة مختومة ``"hand": True``؛ والمدمج يختمها
    فيحميها الدمج التالي دون إعادة إعلان. يعيد
    ``{"status", "doc", "audit", "conflicts", "hand_ids",
    عدّادات..., "sha256", "hand_sha256"}`` والتدقيق يسمّي
    كل كلمة kept-hand/retimed/trimmed-edge/unchanged/
    conflict بتوقيت قبل/آلي/بعد. المستند المدخل لا يُمسّ."""
    words, ids = _validate_doc(doc)
    min_duration_s = float(min_duration_s)
    if not 0 < min_duration_s <= 1.0:
        raise ValueError(
            "min_duration_s must be within (0, 1.0]")
    declared = list(hand_ids or ())
    if len(set(declared)) != len(declared):
        raise ValueError("duplicate hand word id")
    for wid in declared:
        if wid not in ids:
            raise ValueError("unknown hand word id %r" % (wid,))
    hand = {w["id"] for w in words if w.get("hand") is True}
    hand.update(declared)
    hand_ids_out = [wid for wid in ids if wid in hand]
    auto = _parse_auto(auto_timings, ids, len(words))

    original = {w["id"]: (float(w["start_s"]),
                           float(w["end_s"])) for w in words}
    # الكلمات اليدوية وغير الملموسة مراسٍ ثابتة؛ الآلية
    # تُقصّ حوافها فقط بين مرساتين. المعصورة تحت الحد
    # تصبح مرساة تعارض بتوقيتها الأصلي ويُعاد الحل، فيبقى
    # المدمج مرتبًا بلا تداخل دائمًا.
    anchors = set(hand)
    anchors.update(wid for wid in ids if wid not in auto)
    conflicts = []
    while True:
        final, trimmed = {}, set()
        prev_end, squeezed = 0.0, None
        for i, word in enumerate(words):
            wid = word["id"]
            if wid in anchors:
                final[wid] = original[wid]
                prev_end = original[wid][1]
                continue
            upper = next(
                (original[later["id"]][0]
                 for later in words[i + 1:]
                 if later["id"] in anchors), None)
            cand = auto[wid]
            start = _round6(max(cand["start_s"], prev_end))
            end = _round6(cand["end_s"] if upper is None
                          else min(cand["end_s"], upper))
            if end - start < min_duration_s - 1e-9:
                squeezed = wid
                break
            if (start, end) != (cand["start_s"],
                                cand["end_s"]):
                trimmed.add(wid)
            final[wid] = (start, end)
            prev_end = end
        if squeezed is None:
            break
        cand = auto[squeezed]
        conflicts.append({
            "id": squeezed,
            "auto_start_s": cand["start_s"],
            "auto_end_s": cand["end_s"],
            "kept_start_s": original[squeezed][0],
            "kept_end_s": original[squeezed][1],
            "min_duration_s": min_duration_s,
            "reason": "auto timing squeezed below %.2fs "
                      "by neighbouring hand/kept words; "
                      "original timing kept" % min_duration_s})
        anchors.add(squeezed)
    conflict_ids = {c["id"] for c in conflicts}

    new = copy.deepcopy(doc)
    audit = []
    counts = {"kept_hand": 0, "retimed": 0, "trimmed": 0,
              "unchanged": 0, "conflicts": len(conflicts)}
    for word in new["words"]:
        wid = word["id"]
        cand = auto.get(wid)
        start, end = final[wid]
        if wid in hand:
            action = "kept-hand"
            counts["kept_hand"] += 1
            word["hand"] = True
        elif wid in conflict_ids:
            action = "conflict"
        elif wid in trimmed:
            action = "trimmed-edge"
            counts["trimmed"] += 1
        elif cand is not None and (start, end) != original[wid]:
            action = "retimed"
            counts["retimed"] += 1
        else:
            action = "unchanged"
            counts["unchanged"] += 1
        word["start_s"] = _round6(start)
        word["end_s"] = _round6(end)
        entry = {
            "id": wid, "action": action, "hand": wid in hand,
            "before": {"start_s": original[wid][0],
                       "end_s": original[wid][1]},
            "auto": ({"start_s": cand["start_s"],
                      "end_s": cand["end_s"]}
                     if cand else None),
            "after": {"start_s": word["start_s"],
                      "end_s": word["end_s"]},
            "trimmed_s": _round6(
                (cand["end_s"] - cand["start_s"]) - (end - start))
            if wid in trimmed else 0.0}
        if cand is not None and cand["word"] \
                and cand["word"] != word["word"]:
            entry["auto_word"] = cand["word"]
            entry["text_kept"] = word["word"]
        if wid in hand and cand is not None and (
                cand["start_s"], cand["end_s"]) != original[wid]:
            entry["auto_ignored"] = True
        audit.append(entry)

    hand_blocks = [{"id": w["id"], "word": w["word"],
                    "start_s": w["start_s"],
                    "end_s": w["end_s"]}
                   for w in new["words"] if w["id"] in hand]
    canonical = json.dumps(
        {"doc": new, "audit": audit, "conflicts": conflicts,
         "hand_ids": hand_ids_out},
        ensure_ascii=False, sort_keys=True)
    return {"status": "completed",
            "doc": new, "audit": audit, "conflicts": conflicts,
            "hand_ids": hand_ids_out,
            "word_count": len(words),
            "hand_count": len(hand_ids_out),
            "hand_share": round(
                len(hand_ids_out) / len(words), 6),
            "kept_hand_count": counts["kept_hand"],
            "retimed_count": counts["retimed"],
            "trimmed_count": counts["trimmed"],
            "unchanged_count": counts["unchanged"],
            "conflict_count": counts["conflicts"],
            "min_duration_s": min_duration_s,
            "hand_sha256": hashlib.sha256(json.dumps(
                hand_blocks, ensure_ascii=False,
                sort_keys=True).encode("utf-8")).hexdigest(),
            "sha256": hashlib.sha256(
                canonical.encode("utf-8")).hexdigest()}


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    doc = source.get("doc")
    doc = doc if isinstance(doc, dict) else {}
    declared_hand = source.get("hand_ids") or []
    marked_hand = [w.get("id") for w in doc.get("words", [])
                   if isinstance(w, dict)
                   and w.get("hand") is True]
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("handtime-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("timings", "") or "").strip():
        add("handtime-source-undeclared", "error",
            "auto timing source not declared",
            "declare source.timings", "declared")
        complete = False
    if not declared_hand and not marked_hand:
        add("handtime-no-hand-words", "error",
            "no hand-timed words declared or stamped",
            "declare source.hand_ids", "declared")
        complete = False
    expected = None
    try:
        expected = caption_doc_retime(
            doc, source.get("auto_timings") or [],
            hand_ids=declared_hand,
            min_duration_s=source.get(
                "min_duration_s", HANDTIME_MIN_DURATION_S))
    except (ValueError, TypeError, KeyError) as exc:
        add("handtime-merge-bad", "error",
            "declared document/auto timings do not merge: %s"
            % (exc,),
            "declare a valid doc and auto timings", "declared")
        complete = False
    facts = {
        "word_count": expected["word_count"] if expected else 0,
        "hand_ids": expected["hand_ids"] if expected else [],
        "hand_count": expected["hand_count"] if expected else 0,
        "hand_share": expected["hand_share"]
        if expected else None,
        "retimed_count": expected["retimed_count"]
        if expected else 0,
        "trimmed_count": expected["trimmed_count"]
        if expected else 0,
        "conflict_count": expected["conflict_count"]
        if expected else 0,
        "sha256": measured.get("sha256")}
    if expected is not None:
        hand = set(expected["hand_ids"])
        before = {w["id"]: w for w in doc.get("words", [])
                  if isinstance(w, dict)}
        shipped_doc = measured.get("doc")
        shipped_doc = shipped_doc if isinstance(
            shipped_doc, dict) else {}
        shipped = shipped_doc.get("words")
        shipped = shipped if isinstance(shipped, list) else []
        changed_hand = []
        for word in shipped:
            if not isinstance(word, dict) \
                    or word.get("id") not in hand:
                continue
            orig = before.get(word["id"], {})
            if (word.get("word"), word.get("start_s"),
                    word.get("end_s")) != (
                    orig.get("word"), orig.get("start_s"),
                    orig.get("end_s")):
                changed_hand.append(word["id"])
        shipped_ids = [w.get("id") for w in shipped
                       if isinstance(w, dict)]
        if hand - set(shipped_ids):
            changed_hand.extend(sorted(hand - set(shipped_ids)))
        if changed_hand:
            add("handtime-hand-changed", "error",
                "hand word(s) %s changed text/start/end"
                % ", ".join(changed_hand),
                "hand timing is never overwritten", "hand_kept")
        audit = measured.get("audit")
        audit = audit if isinstance(audit, list) else []
        retimed_hand = [a.get("id") for a in audit
                        if isinstance(a, dict)
                        and a.get("id") in hand
                        and (a.get("action") != "kept-hand"
                             or a.get("after")
                             != a.get("before"))]
        if retimed_hand:
            add("handtime-hand-retimed", "error",
                "auto timing applied to hand word(s) %s"
                % ", ".join(retimed_hand),
                "audit hand words as kept-hand only",
                "hand_kept")
        if audit != expected["audit"]:
            add("handtime-audit-bad", "error",
                "audit is not the re-derived merge audit",
                "ship caption_doc_retime(...) verbatim",
                "retimed")
        if shipped_ids != [w["id"]
                           for w in doc.get("words", [])]:
            add("handtime-order-broken", "error",
                "shipped word order/ids differ from the "
                "declared document",
                "retiming never reorders words", "edges")
        overlap = 0
        prev_end = None
        for word in shipped:
            if not isinstance(word, dict):
                overlap += 1
                continue
            try:
                start = float(word["start_s"])
                end = float(word["end_s"])
            except (KeyError, TypeError, ValueError):
                overlap += 1
                continue
            if end <= start or (prev_end is not None
                                and start < prev_end - 1e-9):
                overlap += 1
            prev_end = end
        if overlap:
            add("handtime-overlap", "error",
                "%d shipped word(s) overlap or run "
                "zero-length" % overlap,
                "trim auto edges, never hand blocks", "edges")
        if expected["conflicts"] or measured.get("conflicts"):
            ids = [c.get("id") for c in expected["conflicts"]]
            add("handtime-conflicts", "error",
                "%d auto word(s) squeezed/swallowed by "
                "hand blocks: %s"
                % (len(expected["conflicts"]), ", ".join(ids)),
                "resolve by hand, then retime again",
                "conflicts")
        if expected["hand_share"] > HANDTIME_HAND_SHARE_WARN:
            add("handtime-many-hand", "warning",
                "%d of %d words hand-timed (%.0f%%)"
                % (expected["hand_count"],
                   expected["word_count"],
                   100 * expected["hand_share"]),
                "mostly hand timing means fix the aligner",
                "hand_kept")
        if expected["trimmed_count"] >= HANDTIME_TRIMS_WARN:
            add("handtime-many-edge-trims", "warning",
                "%d auto word(s) edge-trimmed against "
                "hand blocks" % expected["trimmed_count"],
                "auto pass disagrees with hand timing often",
                "edges")
        text_diffs = [a["id"] for a in expected["audit"]
                      if "auto_word" in a]
        if text_diffs:
            add("handtime-auto-text-differs", "warning",
                "auto text differs on %s; caption text kept"
                % ", ".join(text_diffs),
                "check the ASR hearing, edit by hand",
                "retimed")
        if measured.get("doc") != expected["doc"] \
                or measured.get("hand_ids") \
                != expected["hand_ids"]:
            add("handtime-measured-mismatch", "error",
                "shipped merged document is not the "
                "re-derived merge",
                "ship caption_doc_retime(...) verbatim",
                "output")
        if measured.get("sha256") != expected["sha256"]:
            add("handtime-sha-mismatch", "error",
                "sha256 does not pin doc+audit+conflicts",
                "pin the exact shipped bundle", "output")
            complete = False
        if measured.get("hand_sha256") \
                != expected["hand_sha256"]:
            add("handtime-hand-sha-mismatch", "error",
                "hand_sha256 does not pin the hand blocks",
                "pin the hand words as kept", "output")
            complete = False
    status = measured.get("status")
    if status not in HANDTIME_STATUSES:
        add("handtime-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("handtime-output-failed", "error",
            "the retime merge failed",
            "fix the merge before shipping", "output")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "handtime-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "handtime-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("handtime bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": {"timings": source.get("timings"),
                       "doc": source.get("doc"),
                       "auto_timings": source.get("auto_timings"),
                       "hand_ids": source.get("hand_ids"),
                       "min_duration_s": source.get(
                           "min_duration_s",
                           HANDTIME_MIN_DURATION_S)},
            "measured": dict(bundle.get("measured") or {}),
            "accepted": accepted}


def handtime_plan(bundle):
    """خطّط بوابة handtime. ``bundle`` هو ``{"film": {"name"},
    "source": {"timings", "doc", "auto_timings", "hand_ids",
    "min_duration_s"}, "measured": <مخرج caption_doc_retime>,
    "accepted": [...]}``. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا (يد محفوظة وتدقيق وحواف وتعارضات وهاش معاد
    اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "handtime", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "handtime_ready": errors == 0 and complete and verified,
        "complete": complete,
        "handtime_verified": verified,
        "facts": facts})
    return normalised


def handtime_check(plan):
    """تحقق من قاموس :func:`handtime_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "handtime":
        raise ValueError("not a handtime_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "handtime_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "handtime_verified": verified,
            "facts": facts,
            "coverage": handtime_coverage()}


def handtime_report(plan):
    """نتيجة البوابة + عدّ لكل كود لدمج توقيت واحد."""
    result = handtime_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = handtime_text(plan)
    return result


def handtime_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = handtime_check(plan)
    lines = ["handtime: %d error(s), %d warning(s), "
             "handtime_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["handtime_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def handtime_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    wordcaps تبني المستند وتعدّله يدويًا، caption_doc_retime
    يدمج التوقيت الآلي حول الكتل اليدوية، وهذه البوابة تحكم
    على وفاء اليد والحواف والتعارضات؛ حلّ التعارض يبقى
    تعديلًا إنسانيًا."""
    pipeline = [
        ("declared", "covered",
         "الفيلم والمصدر الآلي واليدوي معلنة"),
        ("hand_kept", "covered", "نص اليدوي وبدايته ونهايته حرفية"),
        ("retimed", "covered", "الآلي لغير اليدوي فقط"),
        ("edges", "covered", "قصّ حواف آلية وترتيب نظيف"),
        ("conflicts", "covered", "المعصور مُبلَّغ لا مشوَّه"),
        ("output", "covered", "الدمج معاد اشتقاقه والهاش مثبّت"),
        ("resolve", "new", "حلّ التعارض يبقى إنسانيًا"),
    ]
    return {"total": len(HANDTIME_GUARANTEES),
            "enforced": len(HANDTIME_GUARANTEES),
            "guarantees": [g[0] for g in HANDTIME_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {doc|words, auto_timings, hand_ids?,
    film, source|timings, min_duration_s?} فيُدمج هنا
    (mode: "retime")؛ بلا قياس وبلا مستند/كلمات تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("handtime needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        source = dict(bundle.get("source") or {})
        doc = bundle.get("doc", source.get("doc"))
        if doc is None and isinstance(
                bundle.get("words"), list) and bundle["words"]:
            doc = caption_doc_build(bundle["words"])
        if doc is None:
            raise ValueError("handtime needs measured, or doc")
        source.setdefault("doc", doc)
        if "auto_timings" in bundle:
            source.setdefault("auto_timings",
                              bundle["auto_timings"])
        if "hand_ids" in bundle:
            source.setdefault("hand_ids", bundle["hand_ids"])
        if "timings" in bundle:
            source.setdefault("timings", bundle["timings"])
        if "min_duration_s" in bundle:
            source.setdefault("min_duration_s",
                              bundle["min_duration_s"])
        bundle["source"] = source
        bundle["measured"] = caption_doc_retime(
            source["doc"], source.get("auto_timings") or [],
            hand_ids=source.get("hand_ids") or (),
            min_duration_s=source.get(
                "min_duration_s", HANDTIME_MIN_DURATION_S))
        mode = "retime"
    report = handtime_report(handtime_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "retime":
        report["doc"] = bundle["measured"]["doc"]
        report["audit"] = bundle["measured"]["audit"]
        report["conflicts"] = bundle["measured"]["conflicts"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عدم الكتابة فوق التوقيت اليدوي: ادمج توقيتات "
        "آلية جديدة حول كلمات وقّتها إنسان بيده فتبقى حرفية، "
        "وقصّ الحواف الآلية فقط، وبلّغ المعصور تعارضًا لا "
        "تشويهًا صامتًا، بهاش على الدمج وهاش على الكتل "
        "اليدوية — بخلاف wordcaps التي تعدّل المستند، هذه "
        "تحمي اليدوي من إعادة المحاذاة",
        "film{name}, source{timings, doc, auto_timings, "
        "hand_ids, min_duration_s?}, measured? | doc|words[] "
        "+ auto_timings + hand_ids?, accepted?"),
}
