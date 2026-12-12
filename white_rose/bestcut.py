"""بوابة عقد اختيار أفضل اللحظات (film.bestcut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``bestcut`` في القلم الحي: محرر محلي يقوده
وكيل يجد أفضل اللحظات في تسجيلات طويلة (لعب أو
كاميرا حركة أو رياضة أو حديث أو 360) — تسجيل
بمعرّف ووسم ونوع ومدة وبصمة بلا مساس، والمعدَّل
أو بلا بصمة يحظر والنموذج المستضاف يحظر لأن
التحليل محلي والأصول لا تتغيّر أبدًا؛ مرشحون
يحملون إشارات صوت وصورة وكلام بين صفر وواحد،
والدرجة المعلنة يجب أن تطابق المحسوبة مرجّحة
0.4/0.4/0.2 والترتيب محسوب بالدرجة ثم الأبكر؛
المختار يجب أن يكون قمة الترتيب داخل سقف
المقاطع والحد الأدنى للدرجة، وتخطّي الأعلى بلا
تجاوز مسمّى يحظر، والتجميع زمني والتداخل يحظر
وانحراف الهدف فوق عُشر ثانية يحظر؛ لا قصّ
بصرامة داخل مدى حوار أو حدث محمي؛ مقاطع 360
تحتاج انحرافًا وميلًا ومجال رؤية، والتصدير
العمودي يحتاج قصّ أو إعادة تأطير 9:16 لكل
مقطع؛ مجسّات {t_s, expect_clip} تُتحقق، وحالة
أي زمن (مقطع وزمن مصدر وترتيب ودرجة وكلمة
تعليق) حتمية ومُجزّأة، وتغطية التعليقات
وسرعتها تُقاسان. نموذج FerventOrange/cutpoint
مدروس منها (MIT، 10 نجوم كما دوّن القلم؛ عقد
فقط، المضيف خارجًا) — لا مضيف ولا كود ولا نص
مضمّن، ولا يُدّعى أن محرر المضيف أو تحليله أو
نماذجه أو كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث bestcut وcutpoint في white_rose لم
يجد شيئًا): ``film.cutlist`` قائمة قص غير
مدمّرة بمقاطع محفوظة ومحذوف مصنّف،
و``film.talkingcut`` يصنّف مقاطع تفريغ،
و``film.retake`` يلحم أخذات، و``film.scrubqa``
فحص تنقّل؛ لا شيء قبلها جمّع عقد اختيار
الأفضل كاملًا: تسجيل بلا مساس محلي فقط ومرشحون
بإشارات ودرجة مرجّحة وترتيب محسوب واختيار قمة
بحدود ومديات محمية من القص وإعادة تأطير عمودي
و360 في عقد واحد.

- :func:`bestcut_compile` تجميع العقد.
- :func:`bestcut_at` حالة التجميع عند زمن.
- :func:`bestcut_export_json_text` تصدير JSON.
- :func:`bestcut_export_csv_text` تصدير CSV.
- :func:`bestcut_png_bytes` ورقة اختيار PNG.
- :func:`bestcut_svg_text` أشرطة اختيار SVG.
- :func:`bestcut_chapters_text` فصول المقاطع.
- :func:`bestcut_manifest_text` بيان الاختيار.
- البوابة ``bestcut_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, recording, candidates, selected,
  protected, exports, local, target_s, max_clips,
  min_score, fps, declared_duration_s, probes,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف FerventOrange/cutpoint (MIT، عقد
فقط) ومحرره وتحليله ونماذجه وكتابة ملفات
المضيف يبقون خارجًا؛ البوابة تجمّع وتقيّم
وتحكم هنا محليًا.
"""

import hashlib
import json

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

CAPABILITY = "film.bestcut"

BESTCUT_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(FerventOrange/cutpoint, MIT, 10 stars; a local "
     "agent-driven editor that finds the best moments "
     "in long recordings -- house pattern "
     "contract-only, host outside, no code or text "
     "copied, and a claimed non-contract licence "
     "blocks)"),
    ("recording", "the recording is declared with id, "
     "label, kind, duration and hash and stays "
     "untouched, hosted models stay off and "
     "originals never change; a modified, unhashed "
     "or hosted recording blocks"),
    ("ranking", "candidates carry audio, visual and "
     "speech signals in 0..1, the declared score "
     "must match the computed weighted 0.4/0.4/0.2 "
     "score and ranking is computed score-then-"
     "earliest"),
    ("selection", "selected clips are the top of the "
     "ranking within max_clips and min_score, a "
     "skipped higher candidate without a named "
     "override blocks, assembly is chronological, "
     "overlaps block and target drift over a tenth "
     "of a second blocks"),
    ("protected", "no cut falls strictly inside a "
     "protected dialogue or event span"),
    ("reframe", "360 clips carry yaw, pitch and fov "
     "and a vertical export needs a 9:16 crop or "
     "reframe per selected clip; probes "
     "{t_s, expect_clip} are verified, bestcut_at "
     "is deterministic and hashed, out-of-range "
     "refused"),
    ("totals", "totals are measured: candidates, "
     "selected, mean and best score, compression, "
     "caption coverage under half blocks and over "
     "4 words/s warns; report, sheet, SVG, chapters, "
     "manifest and export JSON/CSV are compiled "
     "deterministically and hashed"),
)
BESTCUT_STATUSES = ("completed", "failed")
BESTCUT_MAX_ITEMS = 65536
BESTCUT_KINDS = ("gameplay", "action_cam", "sport",
                 "talk", "360", "other")
BESTCUT_PROTECTED_KINDS = ("dialogue", "event")
BESTCUT_EXPORTS = ("final_mp4", "clips", "transcript",
                   "vertical")
BESTCUT_SIGNALS = ("audio", "visual", "speech")


def _bestcut_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("bestcut %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("bestcut %s must be a number"
                         % what)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("bestcut %s must be finite"
                         % what)
    return out


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _merged(spans):
    ranges, cur = [], None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                ranges.append(cur)
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        ranges.append(cur)
    return ranges


def _union(spans):
    return sum(end - start for start, end in _merged(spans))


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _caption_word(captions, t_s):
    caption = None
    for row in captions:
        if row["start_s"] <= t_s < row["end_s"]:
            words = row["words"]
            span = max(row["end_s"] - row["start_s"],
                       1e-9)
            idx = min(int((t_s - row["start_s"]) / span
                          * len(words)),
                      len(words) - 1) if words else -1
            caption = {"word_index": idx,
                       "word": words[idx]
                       if idx >= 0 else ""}
    return caption


def _bestcut_state(req, t_s):
    """Computed assembly state at t_s: clip, source
    time, rank, score, recording kind and the
    caption word; hashed, deterministic."""
    hit = None
    for row in sorted(req["clips"],
                      key=lambda r: (r["start_s"],
                                     r["id"])):
        if row["start_s"] <= t_s < row["end_s"] or (
                t_s == row["end_s"]
                == req["output_duration_s"]
                and row["start_s"] <= t_s):
            hit = row
    state = {"t_s": round(t_s, 6),
             "clip": hit["id"] if hit else None,
             "source_t": round(
                 hit["in_s"] + t_s - hit["start_s"], 6)
             if hit else None,
             "rank": hit["rank"] if hit else None,
             "score": hit["score"] if hit else None,
             "kind": req["recording"]["kind"],
             "caption": _caption_word(req["captions"],
                                      t_s)}
    state["sha256"] = _digest(state)
    return state


def bestcut_compile(title, recording, candidates,
                    selected, fps=30, protected=None,
                    exports=None, local=None,
                    target_s=None, max_clips=None,
                    min_score=None, probes=None,
                    captions=None,
                    declared_duration_s=None):
    """Compile a highlight-selection contract:
    untouched local recording, signal-scored
    candidates with computed ranking, top-of-ranking
    chronological selection, protected spans and
    reframe rows."""
    if not str(title or "").strip():
        raise ValueError("bestcut title required")
    fps = _bestcut_num(fps, "fps")
    for name, value in (("candidates", candidates),
                        ("selected", selected),
                        ("protected", protected),
                        ("exports", exports),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > BESTCUT_MAX_ITEMS):
            raise ValueError("bestcut %s must be a list"
                             % name)
    bad_format = ["fps"] if fps not in (24, 25, 30, 60) \
        else []
    recording = recording or {}
    if not isinstance(recording, dict):
        raise ValueError(
            "bestcut recording must be a dict")
    rec = {"id": str(recording.get("id") or ""),
           "label": str(recording.get("label") or ""),
           "kind": str(recording.get("kind")
                       or "").strip().lower(),
           "duration_s": round(_bestcut_num(
               recording.get("duration_s"),
               "duration_s"), 6),
           "hash": str(recording.get("hash") or ""),
           "untouched": bool(recording.get("untouched"))}
    kind_bad = rec["kind"] not in BESTCUT_KINDS
    bad_recording = [rec["id"] or "?"] if (
        not rec["id"] or rec["duration_s"] <= 0
        or not rec["hash"] or not rec["untouched"]) \
        else []
    local = local or {}
    if not isinstance(local, dict):
        raise ValueError("bestcut local must be a dict")
    local_row = {
        "hosted_models": bool(local.get("hosted_models")),
        "originals_unchanged": bool(
            local.get("originals_unchanged", True))}
    hosted_on = local_row["hosted_models"]
    originals_changed = not local_row["originals_unchanged"]
    candidate_rows, bad_candidates = [], []
    score_mismatch, missing_signals = [], []
    for item in candidates or []:
        if not isinstance(item, dict):
            raise ValueError(
                "bestcut candidate must be a dict")
        cid = str(item.get("id") or "")
        in_s = round(_bestcut_num(item.get("in_s"),
                                  "in_s"), 6)
        out_s = round(_bestcut_num(item.get("out_s"),
                                   "out_s"), 6)
        signals_in = item.get("signals") or {}
        if not isinstance(signals_in, dict):
            raise ValueError(
                "bestcut signals must be a dict")
        signals = {}
        for name in BESTCUT_SIGNALS:
            if signals_in.get(name) is None:
                missing_signals.append(cid or "?")
                signals[name] = 0.0
            else:
                signals[name] = round(_bestcut_num(
                    signals_in.get(name),
                    "signal %s" % name), 6)
        score = round(0.4 * signals["audio"]
                      + 0.4 * signals["visual"]
                      + 0.2 * signals["speech"], 6)
        declared_score = item.get("score")
        declared_score = round(_bestcut_num(
            declared_score, "score"), 6) \
            if declared_score is not None else score
        if abs(declared_score - score) > 1e-6:
            score_mismatch.append(cid or "?")
        if not cid or in_s < 0 or out_s <= in_s \
                or out_s > rec["duration_s"] \
                or any(not 0.0 <= signals[name] <= 1.0
                       for name in BESTCUT_SIGNALS):
            bad_candidates.append(cid or "?")
        reframe_in = item.get("reframe") or {}
        if not isinstance(reframe_in, dict):
            raise ValueError(
                "bestcut reframe must be a dict")
        reframe = {
            "mode": str(reframe_in.get("mode")
                        or "").strip().lower(),
            "aspect": str(reframe_in.get("aspect")
                          or ""),
            "yaw": round(_bestcut_num(
                reframe_in.get("yaw"), "yaw"), 6)
            if reframe_in.get("yaw") is not None
            else None,
            "pitch": round(_bestcut_num(
                reframe_in.get("pitch"), "pitch"), 6)
            if reframe_in.get("pitch") is not None
            else None,
            "fov": round(_bestcut_num(
                reframe_in.get("fov"), "fov"), 6)
            if reframe_in.get("fov") is not None
            else None}
        candidate_rows.append({
            "id": cid,
            "label": str(item.get("label") or ""),
            "in_s": in_s, "out_s": out_s,
            "signals": signals, "score": score,
            "declared_score": declared_score,
            "override_reason": str(
                item.get("override_reason") or ""),
            "reframe": reframe, "rank": 0})
    ranked = sorted(candidate_rows,
                    key=lambda r: (-r["score"],
                                   r["in_s"], r["id"]))
    for index, row in enumerate(ranked):
        row["rank"] = index + 1
    by_id = {r["id"]: r for r in candidate_rows if r["id"]}
    selected_ids = [str(value or "")
                    for value in selected or []]
    unknown_selected = sorted(
        {value or "?" for value in selected_ids
         if value not in by_id})
    chosen = [by_id[value] for value in selected_ids
              if value in by_id]
    chosen_ids = {r["id"] for r in chosen}
    selected_out = [r["id"] for r in sorted(
        chosen, key=lambda r: r["rank"])]
    max_clips = int(_bestcut_num(max_clips, "max_clips")) \
        if max_clips is not None else len(candidate_rows)
    min_score = round(_bestcut_num(min_score,
                                   "min_score"), 6) \
        if min_score is not None else 0.0
    over_max = len(chosen) > max_clips
    below_min = sorted(r["id"] for r in chosen
                       if r["score"] < min_score)
    skipped_higher = []
    if chosen:
        worst_rank = max(r["rank"] for r in chosen)
        skipped_higher = sorted(
            r["id"] for r in candidate_rows
            if r["id"] not in chosen_ids
            and r["rank"] < worst_rank
            and not r["override_reason"].strip())
    clips, cursor = [], 0.0
    for row in sorted(chosen,
                      key=lambda r: (r["in_s"],
                                     r["id"])):
        clip = dict(row)
        clip["start_s"] = round(cursor, 6)
        cursor += max(row["out_s"] - row["in_s"], 0.0)
        clip["end_s"] = round(cursor, 6)
        clips.append(clip)
    output = round(cursor, 6)
    overlaps = []
    ordered = sorted(chosen,
                     key=lambda r: (r["in_s"], r["id"]))
    for i, a in enumerate(ordered):
        for b in ordered[i + 1:]:
            if b["in_s"] < a["out_s"]:
                overlaps.append("%s/%s" % (a["id"],
                                           b["id"]))
    protected_rows, bad_protected = [], []
    protected_cuts = []
    for item in protected or []:
        if not isinstance(item, dict):
            raise ValueError(
                "bestcut protected must be a dict")
        pid = str(item.get("id") or "")
        kind = str(item.get("kind") or "").strip().lower()
        in_s = round(_bestcut_num(item.get("in_s"),
                                  "protected in_s"), 6)
        out_s = round(_bestcut_num(item.get("out_s"),
                                   "protected out_s"), 6)
        if not pid or kind not in BESTCUT_PROTECTED_KINDS \
                or in_s < 0 or out_s <= in_s \
                or out_s > rec["duration_s"]:
            bad_protected.append(pid or "?")
        for row in chosen:
            if in_s < row["in_s"] < out_s \
                    or in_s < row["out_s"] < out_s:
                protected_cuts.append(
                    "%s/%s" % (row["id"], pid or "?"))
        protected_rows.append({
            "id": pid, "kind": kind,
            "label": str(item.get("label") or ""),
            "in_s": in_s, "out_s": out_s})
    export_rows = [str(value or "").strip().lower()
                   for value in exports or []]
    bad_exports = sorted({value or "?"
                          for value in export_rows
                          if value not in BESTCUT_EXPORTS})
    no_final = "final_mp4" not in export_rows
    bad_reframe, missing_reframe = [], []
    for row in chosen:
        reframe = row["reframe"]
        if rec["kind"] == "360" and (
                reframe["yaw"] is None
                or reframe["pitch"] is None
                or reframe["fov"] is None):
            bad_reframe.append(row["id"])
        if "vertical" in export_rows:
            if not reframe["mode"] \
                    and not reframe["aspect"]:
                missing_reframe.append(row["id"])
            elif reframe["aspect"] != "9:16":
                bad_reframe.append(row["id"])
    target = round(_bestcut_num(target_s, "target_s"), 6) \
        if target_s is not None else output
    target_drift = round(abs(output - target), 6)
    declared = round(_bestcut_num(
        declared_duration_s, "declared_duration_s"), 6) \
        if declared_duration_s is not None else output
    duration_mismatch = abs(declared - output) > 1e-6
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _bestcut_num(scene.get("start_s"),
                             "caption start_s")
        end = _bestcut_num(scene.get("end_s"),
                           "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        words = text.split()
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words": words})
        cspans.append((max(start, 0.0),
                       min(end, output)))
        if start < 0 or end > output:
            timeline_outside.append(text[:24] or "?")
        if len(words) / (end - start) > 4:
            fast_captions.append(text[:24])
    out = {
        "title": str(title), "recording": rec,
        "output_duration_s": output,
        "declared_duration_s": declared,
        "target_s": target, "fps": fps,
        "frames": int(round(output * fps)),
        "candidates": candidate_rows, "clips": clips,
        "selected": selected_out,
        "protected": protected_rows,
        "exports": export_rows, "local": local_row,
        "probes": [], "captions": caption_rows,
        "stats": {}}
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "bestcut probe must be a dict")
        t_s = round(_bestcut_num(probe.get("t_s"),
                                 "probe t_s"), 6)
        expect_clip = str(probe.get("expect_clip") or "")
        row = {"t_s": t_s, "expect_clip": expect_clip,
               "passed": False, "clip": None,
               "source_t": None}
        if not expect_clip or expect_clip not in by_id:
            probe_unknown.append(expect_clip or "?")
        elif t_s < 0 or t_s > output:
            probe_outside.append("%s@%s" % (expect_clip,
                                            t_s))
        else:
            state = _bestcut_state(out, t_s)
            row["clip"] = state["clip"]
            row["source_t"] = state["source_t"]
            row["passed"] = bool(
                expect_clip == state["clip"])
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s" % (expect_clip, t_s))
        probe_rows.append(row)
    out["probes"] = probe_rows
    out["stats"] = {
        "candidates": len(candidate_rows),
        "selected": len(chosen),
        "protected": len(protected_rows),
        "output_duration_s": output,
        "mean_selected_score": round(
            sum(r["score"] for r in chosen)
            / len(chosen), 6) if chosen else 0.0,
        "best_score": max(
            [r["score"] for r in candidate_rows],
            default=0.0),
        "compression_ratio": round(
            output / rec["duration_s"], 6)
        if rec["duration_s"] > 0 else 0.0,
        "target_drift": target_drift,
        "bad_format": bad_format,
        "kind_bad": kind_bad,
        "bad_recording": bad_recording,
        "hosted_on": hosted_on,
        "originals_changed": originals_changed,
        "bad_candidates": sorted(set(bad_candidates)),
        "score_mismatch": sorted(set(score_mismatch)),
        "missing_signals": sorted(set(missing_signals)),
        "unknown_selected": unknown_selected,
        "over_max": over_max,
        "below_min": below_min,
        "skipped_higher": skipped_higher,
        "overlaps": overlaps,
        "bad_protected": sorted(set(bad_protected)),
        "protected_cuts": sorted(set(protected_cuts)),
        "bad_exports": bad_exports,
        "no_final": no_final,
        "bad_reframe": sorted(set(bad_reframe)),
        "missing_reframe": sorted(set(missing_reframe)),
        "duration_mismatch": duration_mismatch,
        "duplicate_candidates": _dups(
            [r["id"] for r in candidate_rows]),
        "duplicate_selected": _dups(selected_ids),
        "unlabelled": [r["id"] for r in candidate_rows
                       if not r["label"]],
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "probe_outside": probe_outside,
        "timeline_outside": sorted(
            set(timeline_outside)),
        "caption_coverage": round(
            _union(cspans) / output, 6)
        if output > 0 else 0.0,
        "fast_captions": fast_captions,
        "no_candidates": not candidate_rows,
        "no_selection": not chosen,
        "ship_ready": bool(
            candidate_rows and chosen
            and not bad_format and not kind_bad
            and not bad_recording and not hosted_on
            and not originals_changed
            and not bad_candidates
            and not score_mismatch
            and not missing_signals
            and not unknown_selected and not over_max
            and not below_min and not skipped_higher
            and not overlaps and not bad_protected
            and not protected_cuts and not bad_exports
            and not no_final and not bad_reframe
            and not missing_reframe
            and not duration_mismatch
            and not probe_mismatches
            and not probe_unknown
            and not probe_outside
            and not timeline_outside)}
    out["sha256"] = _digest(out)
    return out


def bestcut_at(title, recording, candidates, selected,
               t_s, **kwargs):
    """Deterministic assembly state at t_s (clip,
    source time, rank, score, caption word), hashed;
    out-of-range refused."""
    req = bestcut_compile(title, recording, candidates,
                          selected, **kwargs)
    t_s = _bestcut_num(t_s, "t_s")
    if t_s < 0 or t_s > req["output_duration_s"]:
        raise ValueError(
            "bestcut t_s outside output duration")
    return _bestcut_state(req, t_s)


def bestcut_export_json_text(title, recording, candidates,
                             selected, **kwargs):
    """The compiled selection contract as
    deterministic JSON."""
    req = bestcut_compile(title, recording, candidates,
                          selected, **kwargs)
    return json.dumps(req, sort_keys=True,
                      indent=2) + "\n"


def bestcut_export_csv_text(title, recording, candidates,
                            selected, **kwargs):
    """One CSV row per assembled clip."""
    req = bestcut_compile(title, recording, candidates,
                          selected, **kwargs)
    lines = ["id,rank,score,in_s,out_s,start_s,end_s"]
    for r in req["clips"]:
        lines.append("%s,%d,%.3f,%.3f,%.3f,%.3f,%.3f"
                     % (r["id"], r["rank"], r["score"],
                        r["in_s"], r["out_s"],
                        r["start_s"], r["end_s"]))
    return "\n".join(lines) + "\n"


def bestcut_chapters_text(title, recording, candidates,
                          selected, **kwargs):
    """Chapter lines at each clip start."""
    req = bestcut_compile(title, recording, candidates,
                          selected, **kwargs)
    lines = []
    for r in req["clips"]:
        lines.append("%02d:%02d %s %s rank %d "
                     "score %.2f" % (
                         int(r["start_s"]) // 60,
                         int(r["start_s"]) % 60,
                         r["id"], r["label"] or r["id"],
                         r["rank"], r["score"]))
    return "\n".join(lines) + "\n"


def bestcut_manifest_text(title, recording, candidates,
                          selected, **kwargs):
    """Manifest: recording, selection, scores,
    exports, hash."""
    req = bestcut_compile(title, recording, candidates,
                          selected, **kwargs)
    st = req["stats"]
    return ("bestcut %s\n"
            "recording %s %s %ss untouched %s\n"
            "candidates %d selected %d output %.3fs "
            "frames %d mean score %.3f best %.3f\n"
            "compression %.3f target drift %.3f "
            "exports %s captions %.0f%%\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["recording"]["id"],
               req["recording"]["kind"],
               req["recording"]["duration_s"],
               req["recording"]["untouched"],
               st["candidates"], st["selected"],
               st["output_duration_s"], req["frames"],
               st["mean_selected_score"],
               st["best_score"],
               st["compression_ratio"],
               st["target_drift"],
               ",".join(req["exports"]),
               100 * st["caption_coverage"],
               st["ship_ready"], req["sha256"]))


def bestcut_png_bytes(title, recording, candidates,
                      selected, **kwargs):
    """Selection sheet: candidate bars on the
    recording timeline, assembled clips, protected
    spans and the mid-time state."""
    import io as _io
    from PIL import Image, ImageDraw
    req = bestcut_compile(title, recording, candidates,
                          selected, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "bestcut %s: recording %s %s output %.1fs "
              "frames %d ship %s"
              % (req["title"], req["recording"]["id"],
                 req["recording"]["kind"],
                 req["output_duration_s"], req["frames"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "candidates %d selected %d mean %.3f "
              "best %.3f compression %.3f captions %.0f%%"
              % (st["candidates"], st["selected"],
                 st["mean_selected_score"],
                 st["best_score"],
                 st["compression_ratio"],
                 100 * st["caption_coverage"]),
              fill=(200, 210, 230))
    span = max(req["recording"]["duration_s"], 1e-9)
    colours = [(53, 165, 140), (120, 170, 240),
               (233, 196, 106), (190, 140, 220)]
    chosen = {r["id"] for r in req["clips"]}
    draw.text((30, 86), "candidates",
              fill=(200, 210, 230))
    for i, r in enumerate(req["candidates"]):
        x1 = 170 + 890 * r["in_s"] / span
        x2 = 170 + 890 * r["out_s"] / span
        y = 80 + (i % 3) * 34
        draw.rectangle(
            [x1, y, max(x2, x1 + 3), y + 28],
            fill=colours[i % len(colours)]
            if r["id"] in chosen else (90, 90, 105))
        draw.text((x1 + 4, y + 7), "%s #%d" % (
            r["id"][:10], r["rank"]),
            fill=(20, 20, 28))
    dur = max(req["output_duration_s"], 1e-9)
    draw.text((30, 216), "clips", fill=(200, 210, 230))
    for i, r in enumerate(req["clips"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        y = 210 + (i % 3) * 34
        draw.rectangle([x1, y, max(x2, x1 + 3), y + 28],
                       fill=colours[i % len(colours)])
        draw.text((x1 + 4, y + 7), "%s %.2f" % (
            r["id"][:10], r["score"]),
            fill=(20, 20, 28))
    draw.text((30, 336), "protected",
              fill=(200, 210, 230))
    for r in req["protected"]:
        x1 = 170 + 890 * r["in_s"] / span
        x2 = 170 + 890 * r["out_s"] / span
        draw.rectangle([x1, 330, max(x2, x1 + 3), 358],
                       fill=(220, 80, 80))
    mid = req["output_duration_s"] / 2.0
    state = _bestcut_state(req, mid)
    draw.text((30, 492),
              "t %.2fs clip %s rank %s score %s "
              "source_t %s"
              % (mid, state["clip"], state["rank"],
                 state["score"], state["source_t"]),
              fill=(180, 240, 200))
    draw.text((30, 516), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _fmt_num(value):
    return "%g" % value


def bestcut_svg_text(title, recording, candidates,
                     selected, **kwargs):
    """Candidate, clip and protected bars as SVG."""
    req = bestcut_compile(title, recording, candidates,
                          selected, **kwargs)
    colours = ["#35a58c", "#78aaf0", "#e9c46a",
               "#be8cdc"]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    span = max(req["recording"]["duration_s"], 1e-9)
    chosen = {r["id"] for r in req["clips"]}
    for i, r in enumerate(req["candidates"]):
        x1 = 170 + 890 * r["in_s"] / span
        x2 = 170 + 890 * r["out_s"] / span
        y = 40 + (i % 3) * 40
        out.append(
            '<rect id="candidate-%s" x="%.0f" y="%d" '
            'width="%.0f" height="32" fill="%s"/>'
            % (r["id"], x1, y, max(x2 - x1, 3),
               colours[i % len(colours)]
               if r["id"] in chosen else "#5a5a69"))
        out.append('<text x="%.0f" y="%d" '
                   'fill="#14141c" font-size="12">'
                   '%s #%d %.2f</text>'
                   % (x1 + 4, y + 20, r["id"],
                      r["rank"], r["score"]))
    dur = max(req["output_duration_s"], 1e-9)
    for i, r in enumerate(req["clips"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        y = 190 + (i % 3) * 40
        out.append(
            '<rect id="clip-%s" x="%.0f" y="%d" '
            'width="%.0f" height="32" fill="%s"/>'
            % (r["id"], x1, y, max(x2 - x1, 3),
               colours[i % len(colours)]))
        out.append('<text x="%.0f" y="%d" '
                   'fill="#14141c" font-size="12">'
                   '%s %s-%s</text>'
                   % (x1 + 4, y + 20, r["id"],
                      _fmt_num(r["in_s"]),
                      _fmt_num(r["out_s"])))
    for r in req["protected"]:
        x1 = 170 + 890 * r["in_s"] / span
        x2 = 170 + 890 * r["out_s"] / span
        out.append(
            '<rect id="protected-%s" x="%.0f" y="330" '
            'width="%.0f" height="32" fill="#dc5050"/>'
            % (r["id"], x1, max(x2 - x1, 3)))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">bestcut %s: %d selected of %d, '
        'output %ss, mean score %.2f</text>'
        % (req["title"], req["stats"]["selected"],
           req["stats"]["candidates"],
           req["output_duration_s"],
           req["stats"]["mean_selected_score"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _bestcut_kwargs(d):
    return {"fps": d.get("fps", 30),
            "protected": d.get("protected"),
            "exports": d.get("exports"),
            "local": d.get("local"),
            "target_s": d.get("target_s"),
            "max_clips": d.get("max_clips"),
            "min_score": d.get("min_score"),
            "probes": d.get("probes"),
            "captions": d.get("captions"),
            "declared_duration_s":
                d.get("declared_duration_s")}


def _bestcut_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("bestcut-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("bestcut-licence", "error",
            "licence %r is not contract-only "
            "(FerventOrange/cutpoint, MIT, "
            "highlight-selection contract; house "
            "pattern contract-only, host outside, no "
            "code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = bestcut_compile(
            d.get("title"), d.get("recording"),
            d.get("candidates"), d.get("selected"),
            **_bestcut_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("bestcut-invalid-input", "error", str(exc),
            "declare a selection the compiler can hold",
            "ranking")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"candidates": st["candidates"],
                 "selected": st["selected"],
                 "frames": proof["frames"],
                 "output_duration_s":
                     proof["output_duration_s"],
                 "mean_selected_score":
                     st["mean_selected_score"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_candidates"] or st["no_selection"]:
            add("bestcut-empty", "error",
                "candidates and a selection must be "
                "declared",
                "declare the ranked candidates and "
                "the selected clips", "ranking")
        if st["bad_format"]:
            add("bestcut-format", "error",
                "declared format %s is not sane"
                % (st["bad_format"],),
                "fps 24|25|30|60", "ranking")
        if st["duplicate_candidates"] \
                or st["duplicate_selected"]:
            add("bestcut-duplicate-id", "error",
                "duplicate candidate/selected %s %s"
                % (st["duplicate_candidates"],
                   st["duplicate_selected"]),
                "one id per row", "ranking")
        if st["kind_bad"] or st["bad_recording"] \
                or st["hosted_on"] \
                or st["originals_changed"]:
            add("bestcut-recording", "error",
                "recording %r is modified, unhashed, "
                "hosted or of unknown kind"
                % (proof["recording"]["id"],),
                "originals untouched, hashed, local "
                "only", "recording")
        if st["bad_candidates"] \
                or st["missing_signals"] \
                or st["score_mismatch"]:
            add("bestcut-bad-candidate", "error",
                "bad candidate/signal/score %s %s %s "
                "(signals 0..1, declared score = "
                "0.4/0.4/0.2 weighted)"
                % (st["bad_candidates"],
                   st["missing_signals"],
                   st["score_mismatch"]),
                "fix the candidate rows", "ranking")
        if st["unknown_selected"] or st["over_max"] \
                or st["below_min"] \
                or st["skipped_higher"] \
                or st["overlaps"]:
            add("bestcut-selection", "error",
                "selection is not the top of the "
                "ranking within its limits: unknown "
                "%s, below min %s, skipped higher %s, "
                "overlaps %s"
                % (st["unknown_selected"],
                   st["below_min"],
                   st["skipped_higher"],
                   st["overlaps"]),
                "select the top, or name the override",
                "selection")
        if st["target_drift"] > 0.1 \
                or st["duration_mismatch"]:
            add("bestcut-duration", "error",
                "assembly %ss drifts %.3fs from the "
                "target or declared duration"
                % (proof["output_duration_s"],
                   st["target_drift"]),
                "assemble to the target duration",
                "selection")
        if st["bad_protected"] or st["protected_cuts"]:
            add("bestcut-protected", "error",
                "cut(s) strictly inside protected "
                "spans or bad protected rows: %s %s"
                % (st["protected_cuts"],
                   st["bad_protected"]),
                "keep cuts out of dialogue and events",
                "protected")
        if st["bad_exports"] or st["no_final"]:
            add("bestcut-exports", "error",
                "exports %s lack the finished video "
                "or name unknown kinds"
                % (proof["exports"],),
                "export final_mp4 with the batch",
                "reframe")
        if st["bad_reframe"] or st["missing_reframe"]:
            add("bestcut-reframe", "error",
                "clip(s) missing 360 yaw/pitch/fov or "
                "a 9:16 vertical reframe: %s %s"
                % (st["bad_reframe"],
                   st["missing_reframe"]),
                "reframe every selected clip",
                "reframe")
        if st["probe_unknown"] or st["probe_outside"]:
            add("bestcut-unknown-probe", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared clips inside the "
                "assembly", "reframe")
        if st["probe_mismatches"]:
            add("bestcut-probe-mismatch", "error",
                "probe clip not assembled at its "
                "time: %s" % (st["probe_mismatches"],),
                "fix clip windows or the probe; "
                "evaluation is deterministic",
                "reframe")
        if st["timeline_outside"]:
            add("bestcut-timeline-outside", "error",
                "caption outside the %.3fs assembly: "
                "%s" % (proof["output_duration_s"],
                        st["timeline_outside"][:8]),
                "keep captions inside the assembly",
                "totals")
        if st["caption_coverage"] < 0.5:
            add("bestcut-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "assembly"
                % (100 * st["caption_coverage"],),
                "caption at least half the assembly",
                "totals")
        if st["unlabelled"]:
            add("bestcut-unlabelled", "warning",
                "unlabelled candidate(s) %s"
                % (st["unlabelled"],),
                "label every candidate moment",
                "ranking")
        if st["fast_captions"]:
            add("bestcut-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("bestcut-rendered-mismatch", "error",
                    "rendered bestcut compile differs "
                    "from bestcut_compile output",
                    "ship bestcut_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BESTCUT_STATUSES:
        add("bestcut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("bestcut-output-failed", "error",
            "bestcut marked failed",
            "recompile the selection; do not ship",
            "declared")
    return findings, complete, verified, facts


def _bestcut_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "bestcut", raw, accepted, errors_first=True)


def _bestcut_evaluate(d):
    return _gate_evaluate(_bestcut_raw_findings,
                          _bestcut_apply_accepted, d)


def _bestcut_normalise(d):
    return _gate_normalise(
        d, "bestcut",
        ("board", "licence", "title", "recording",
         "candidates", "selected"),
        _bestcut_kwargs)


def bestcut_plan(d):
    """Plan the bestcut gate. Ready needs zero errors
    AND completeness AND verification."""
    return _gate_plan("bestcut", _bestcut_normalise,
                      _bestcut_evaluate, d)


def bestcut_check(plan):
    """Validate a bestcut_plan dict; findings are
    re-derived, never trusted."""
    return _gate_check("bestcut", "a",
                       _bestcut_evaluate,
                       bestcut_coverage, plan)


def bestcut_report(plan):
    """Gate result + per-code counts for one
    selection."""
    return _gate_report(bestcut_check, bestcut_text,
                        plan)


def bestcut_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("bestcut", bestcut_check, plan)


def bestcut_coverage():
    """The seven bestcut guarantees, all enforced,
    plus honest pipeline coverage: White Rose
    compiles and evaluates the declared
    highlight-selection contract itself; the
    FerventOrange/cutpoint host editor (MIT,
    contract only), its analysis, models and host
    file write stay outside."""
    return _gate_coverage(
        BESTCUT_GUARANTEES,
        [("declared", "covered",
          "storyboard, contract-only licence"),
         ("recording", "covered",
          "untouched original, local only"),
         ("ranking", "covered",
          "weighted score, computed rank"),
         ("selection", "covered",
          "top of ranking, chronological"),
         ("protected", "covered",
          "no cut through dialogue/event"),
         ("reframe", "covered",
          "360 yaw/pitch/fov, vertical crop"),
         ("totals", "covered",
          "measured totals, captions")])


def _handler(payload):
    """حكم film.bestcut على حزمة معلنة.

    بحمولة فيها title وrecording وcandidates
    وselected بلا rendered يُجمَّع العقد هنا أولًا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("bestcut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("recording") is None \
                or bundle.get("candidates") is None \
                or bundle.get("selected") is None:
            raise ValueError(
                "bestcut needs rendered, or "
                "title+recording+candidates+selected")
        bundle["rendered"] = bestcut_compile(
            bundle["title"], bundle["recording"],
            bundle["candidates"], bundle["selected"],
            **_bestcut_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = bestcut_report(bestcut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد اختيار أفضل اللحظات: تسجيل طويل "
        "ببصمة بلا مساس وتحليل محلي بلا نماذج "
        "مستضافة، ومرشحون بإشارات صوت وصورة وكلام "
        "ودرجة مرجّحة 0.4/0.4/0.2 وترتيب محسوب "
        "بالدرجة ثم الأبكر، واختيار قمة الترتيب "
        "داخل سقف المقاطع والحد الأدنى وتجميع "
        "زمني وانحراف هدف مقاس، ولا قصّ داخل مدى "
        "حوار أو حدث محمي، وإعادة تأطير 9:16 "
        "للعمودي وانحراف وميل ومجال رؤية ل360، "
        "ومجسّات مقطع عند زمن تُتحقق ضد المحسوب، "
        "وورقة PNG وأشرطة SVG وفصول وبيان وتصدير "
        "JSON وCSV قبل الشحن (bestcut highlights "
        "ranking score selected protected reframe "
        "vertical 360 local ship auditable)",
        "board{name}, licence, title, recording, "
        "candidates, selected, fps?, protected?, "
        "exports?, local?, target_s?, max_clips?, "
        "min_score?, probes?, captions?, "
        "declared_duration_s?, rendered? | "
        "title+recording+candidates+selected, "
        "accepted?"),
}
