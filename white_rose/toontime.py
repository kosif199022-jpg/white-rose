"""بوابة نموذج توقيت الكرتون (film.toontime).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``toontime`` في القلم الحي (run165): عقد
جدول توقيت كرتوني معلن — أفعال بممثل وإطاري
بداية ونهاية ومراحل anticipation/action/
overshoot/settle تجمع بالضبط إلى المدة،
وتعريض على ones/twos/threes برسوم مكشوفة
وإطارات محتجزة محسوبة، ومسافات easing
linear/ease_in/ease_out/ease_in_out بمواضع
محسوبة عند الإطارات المكشوفة على القوس،
وsquash-stretch مربوط بسرعة الـeasing ومحدود
بالمعلن، وأعلام smear/moving-hold، ومجسّات
معلنة {action, frame, expect_phase, expect_x,
expect_y} تُتحقق ضد النموذج المحسوب، وتداخل
نفس الممثل يحجب، وتغطية تعليقات مقاسة. نموذج
denerFernandes/animeStudio مدروس منها (MIT
متحقق، 14 نجمة، محرك كرتون 2D/2.5D حتمي كما
دوّن القلم؛ عقد فقط، المضيف خارجًا) — لا مضيف
ولا كود ولا نص مضمّن، ولا يُدّعى أن محرك
المضيف أو مُصيِّره أو كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث toontime وanimeStudio في white_rose
لم يجد شيئًا): ``film.wordsync`` توقيت كلمات،
و``film.frameeval`` تقييم إطار طبقات نقي،
و``film.tooncraft`` حرفة كرتون؛ لا شيء قبلها
جدول توقيت مراحل/تعريض/مسافات/قوس/squash
بمجسّات مرحلة وموضع متحققة.

- :func:`toontime_compile` تجميع العقد.
- :func:`toontime_at` حالة توقيت عند إطار.
- :func:`toontime_export_json_text` تصدير JSON.
- :func:`toontime_export_csv_text` تصدير CSV.
- :func:`toontime_png_bytes` ورقة توقيت PNG.
- :func:`toontime_svg_text` كتل أفعال SVG.
- :func:`toontime_chapters_text` تقرير جدول
  توقيت markdown مجمع بالممثل.
- :func:`toontime_manifest_text` بيان التوقيت.
- البوابة ``toontime_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, actions, duration_s, probes, captions,
  fps, width, height, hold_min, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات
  بكود دقيق + سبب.

حد صريح: مضيف animeStudio (MIT، عقد فقط)
ومُصيِّره وكتابة ملفات المضيف يبقون خارجًا؛
البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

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

CAPABILITY = "film.toontime"

TOONTIME_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(denerFernandes/animeStudio, MIT verified, 14 stars, "
     "deterministic 2D/2.5D cartoon animation engine; "
     "STUDIED 263 queued slice cartoon timing model; house "
     "pattern contract-only, host outside, no code or text "
     "copied, and a claimed non-contract licence blocks)"),
    ("actions", "every action is declared with id, label, "
     "actor, start and end frame, phase frame counts, "
     "exposure, easing, from/to positions, arc and squash; "
     "duplicate ids, malformed actions and actions outside "
     "the timeline block, unlabelled actions warn"),
    ("phases", "each action's timing chart splits into "
     "anticipation, action, overshoot and settle frame "
     "counts summing exactly to its duration, with a real "
     "action phase; a phase sum that drifts, negative "
     "phases or an empty action phase block, missing "
     "anticipation and a settle shorter than the declared "
     "hold minimum warn"),
    ("exposure", "exposure is on ones, twos or threes "
     "(step 1, 2 or 3); the exposed drawing frames and the "
     "held frame each timeline frame shows are computed, "
     "so held keys and moving holds are measured, and an "
     "unknown exposure blocks"),
    ("spacing", "the spacing chart is computed, not "
     "asserted: easing linear, ease_in, ease_out or "
     "ease_in_out gives slow-in/slow-out inbetween "
     "positions at every exposed frame along the arc, "
     "velocity is derived from the easing, and the "
     "squash-stretch amount is tied to that velocity and "
     "capped by the declared squash; unknown easing, "
     "negative arc and out-of-range squash block"),
    ("overlap", "two actions of the same actor may not "
     "overlap in time, declared probes {action, frame, "
     "expect_phase, expect_x, expect_y} are verified "
     "against the computed timing model, and unknown "
     "probe references, probes outside their action and "
     "probe mismatches block"),
    ("exports", "totals are measured: actions, actors, "
     "exposed drawings, held frames, phase frame totals, "
     "exposure and easing mixes, probes passed, fps and "
     "total frames, with caption coverage and reading "
     "speed measured and captions under half blocking; "
     "the timing-chart report grouped by actor, sheet, "
     "SVG, manifest and export JSON/CSV are compiled "
     "deterministically and hashed"),
)
TOONTIME_STATUSES = ("completed", "failed")
TOONTIME_MAX_ITEMS = 65536
TOONTIME_PHASES = ("anticipation", "action", "overshoot",
                   "settle")
TOONTIME_EASINGS = ("linear", "ease_in", "ease_out",
                    "ease_in_out")
TOONTIME_EXPOSURES = {"ones": 1, "twos": 2, "threes": 3,
                      1: 1, 2: 2, 3: 3}


def _toontime_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("toontime %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("toontime %s must be a number"
                         % what)
    if out != out or out in (float("inf"), float("-inf")):
        raise ValueError("toontime %s must be finite" % what)
    return out


def _toontime_ease(easing, u):
    u = min(1.0, max(0.0, u))
    if easing == "ease_in":
        return u * u
    if easing == "ease_out":
        return 1.0 - (1.0 - u) ** 2
    if easing == "ease_in_out":
        return u * u * (3.0 - 2.0 * u)
    return u


def _toontime_phase_at(action, frame):
    cursor = action["start_frame"]
    for phase in TOONTIME_PHASES:
        span = action["phases"][phase]
        if span and cursor <= frame < cursor + span:
            return phase
        cursor += span
    return "settle"


def _toontime_state(actions, frame):
    """Computed timing state at one frame: every active
    action's phase, eased position on its arc, velocity,
    velocity-tied squash amount and the exposed drawing
    frame it holds, hashed deterministically."""
    import hashlib as _hashlib
    import json as _json
    rows = []
    for action in actions:
        if not (action["start_frame"] <= frame
                < action["end_frame"]):
            continue
        duration = action["end_frame"] - action["start_frame"]
        u = (frame - action["start_frame"]) / max(duration - 1, 1)
        eased = _toontime_ease(action["easing"], u)
        step = 1.0 / max(duration - 1, 1)
        velocity = abs(_toontime_ease(action["easing"],
                                      min(1.0, u + step))
                       - eased) / step
        fx, fy = action["from_xy"]
        tx, ty = action["to_xy"]
        x = fx + (tx - fx) * eased
        y = (fy + (ty - fy) * eased
             - action["arc"] * math.sin(math.pi * u))
        exposed = [f for f in action["exposed_frames"]
                   if f <= frame]
        rows.append({
            "action": action["id"], "actor": action["actor"],
            "phase": _toontime_phase_at(action, frame),
            "u": round(u, 6), "eased": round(eased, 6),
            "x": round(x, 4), "y": round(y, 4),
            "velocity": round(velocity, 6),
            "squash": round(min(action["squash"],
                                action["squash"] * velocity),
                            6),
            "exposure": action["exposure"],
            "held_frame": exposed[-1] if exposed
            else action["start_frame"],
            "is_exposed": frame in action["exposed_frames"],
            "smear": bool(action["smear"]
                          and velocity > 1.5)})
    rows.sort(key=lambda r: (r["actor"], r["action"]))
    state = {"frame": frame, "active": rows,
             "active_count": len(rows)}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def toontime_compile(title, actions, duration_s,
                     probes=None, captions=None, fps=24,
                     width=1080, height=1920, hold_min=4):
    """Compile a cartoon timing chart: per-action
    anticipation/action/overshoot/settle phases, exposure
    on ones/twos/threes, computed easing spacing positions
    at exposed frames, arcs and velocity-tied squash,
    same-actor overlap checks and probes verified against
    the computed model. Distinct from wordsync (word
    timing), beat_sync (music beats) and frameeval (layer
    keyframe evaluation): this is the animator's timing
    chart itself."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("toontime title required")
    duration = _toontime_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("toontime duration_s must be > 0")
    for name, value in (("actions", actions),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > TOONTIME_MAX_ITEMS):
            raise ValueError("toontime %s must be a list"
                             % name)
    fps_n = _toontime_num(fps, "fps")
    width_n = _toontime_num(width, "width")
    height_n = _toontime_num(height, "height")
    hold_n = _toontime_num(hold_min, "hold_min")
    bad_format = []
    if fps_n <= 0 or fps_n != int(fps_n):
        bad_format.append("fps")
    if width_n <= 0 or height_n <= 0:
        bad_format.append("size")
    if hold_n < 0 or hold_n != int(hold_n):
        bad_format.append("hold_min")
    total_frames = int(round(duration * fps_n)) \
        if fps_n > 0 else 0
    action_rows, bad_actions = [], []
    phase_bad, overlaps = [], []
    no_anticipation, short_settle = [], []
    for item in actions or []:
        if not isinstance(item, dict):
            raise ValueError("toontime action must be a dict")
        aid = str(item.get("id") or "")
        start = int(_toontime_num(item.get("start_frame"),
                                  "start_frame"))
        end = int(_toontime_num(item.get("end_frame"),
                                "end_frame"))
        phases_in = item.get("phases") or {}
        if not isinstance(phases_in, dict):
            raise ValueError("toontime phases must be a dict")
        phases = {phase: int(_toontime_num(
            phases_in.get(phase, 0), phase))
            for phase in TOONTIME_PHASES}
        exposure = TOONTIME_EXPOSURES.get(
            item.get("exposure", 2))
        easing = str(item.get("easing") or "ease_in_out")
        from_xy = item.get("from_xy") or (0, 0)
        to_xy = item.get("to_xy") or (0, 0)
        try:
            fx, fy = (float(from_xy[0]), float(from_xy[1]))
            tx, ty = (float(to_xy[0]), float(to_xy[1]))
        except (TypeError, ValueError, IndexError):
            raise ValueError("toontime from_xy/to_xy pairs")
        arc = round(_toontime_num(item.get("arc", 0), "arc"), 4)
        squash = round(_toontime_num(item.get("squash", 0),
                                     "squash"), 6)
        span = end - start
        if (not aid or not str(item.get("actor") or "")
                or span <= 0 or exposure is None
                or easing not in TOONTIME_EASINGS
                or arc < 0 or not 0 <= squash <= 0.9):
            bad_actions.append(aid or "?")
        if (sum(phases.values()) != span
                or any(v < 0 for v in phases.values())
                or phases["action"] <= 0):
            phase_bad.append(aid or "?")
        if phases["anticipation"] == 0:
            no_anticipation.append(aid or "?")
        if 0 < phases["settle"] < int(hold_n):
            short_settle.append(aid or "?")
        step = exposure or 1
        exposed = list(range(start, end, step)) if span > 0 \
            else []
        spacing = []
        for frame in exposed:
            u = (frame - start) / max(span - 1, 1)
            eased = _toontime_ease(easing, u)
            spacing.append({
                "frame": frame,
                "phase": _toontime_phase_at(
                    {"start_frame": start, "phases": phases},
                    frame),
                "u": round(u, 6), "eased": round(eased, 6),
                "x": round(fx + (tx - fx) * eased, 4),
                "y": round(fy + (ty - fy) * eased
                           - arc * math.sin(math.pi * u), 4)})
        action_rows.append({
            "id": aid,
            "label": str(item.get("label") or ""),
            "actor": str(item.get("actor") or ""),
            "start_frame": start, "end_frame": end,
            "duration_frames": span, "phases": phases,
            "exposure": step,
            "exposure_name": {1: "ones", 2: "twos",
                              3: "threes"}[step],
            "easing": easing,
            "from_xy": [round(fx, 4), round(fy, 4)],
            "to_xy": [round(tx, 4), round(ty, 4)],
            "arc": arc, "squash": squash,
            "smear": bool(item.get("smear")),
            "moving_hold": bool(item.get("moving_hold")),
            "exposed_frames": exposed,
            "drawings": len(exposed),
            "held_frames": max(span - len(exposed), 0),
            "spacing": spacing})
    by_actor = {}
    for row in action_rows:
        by_actor.setdefault(row["actor"], []).append(row)
    for actor, rows in by_actor.items():
        ordered = sorted(rows, key=lambda r: r["start_frame"])
        for prev, cur in zip(ordered, ordered[1:]):
            if cur["start_frame"] < prev["end_frame"]:
                overlaps.append("%s:%s/%s" % (
                    actor, prev["id"], cur["id"]))
    outside = [r["id"] for r in action_rows
               if r["start_frame"] < 0
               or r["end_frame"] > total_frames]
    by_id = {r["id"]: r for r in action_rows if r["id"]}
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError("toontime probe must be a dict")
        action_id = str(probe.get("action") or "")
        frame = int(_toontime_num(probe.get("frame"),
                                  "probe frame"))
        expect_phase = probe.get("expect_phase")
        expect_x = probe.get("expect_x")
        expect_y = probe.get("expect_y")
        tol = _toontime_num(probe.get("tolerance", 2.0),
                            "tolerance")
        row = {"action": action_id, "frame": frame,
               "expect_phase": expect_phase,
               "expect_x": expect_x, "expect_y": expect_y,
               "tolerance": tol, "passed": False,
               "phase": None, "x": None, "y": None}
        action = by_id.get(action_id)
        if action is None:
            probe_unknown.append(action_id or "?")
        elif not (action["start_frame"] <= frame
                  < action["end_frame"]):
            probe_outside.append("%s@%d" % (action_id, frame))
        else:
            state = _toontime_state([action], frame)
            got = state["active"][0]
            row.update({"phase": got["phase"],
                        "x": got["x"], "y": got["y"]})
            ok = True
            if expect_phase is not None \
                    and got["phase"] != expect_phase:
                ok = False
            if expect_x is not None and abs(
                    got["x"] - _toontime_num(expect_x,
                                             "expect_x")) > tol:
                ok = False
            if expect_y is not None and abs(
                    got["y"] - _toontime_num(expect_y,
                                             "expect_y")) > tol:
                ok = False
            row["passed"] = ok
            if not ok:
                probe_mismatches.append(
                    "%s@%d" % (action_id, frame))
        probe_rows.append(row)
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _toontime_num(scene.get("start_s"),
                              "caption start_s")
        end = _toontime_num(scene.get("end_s"),
                            "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        caption_rows.append({"start_s": round(start, 6),
                             "end_s": round(end, 6),
                             "text": text})
        cspans.append((max(start, 0.0), min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(text.split()) / (end - start) > 4:
            fast_captions.append(text[:24])

    def _union(spans):
        covered, cur = 0.0, None
        for start, end in sorted(spans):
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

    def _dups(values):
        seen = {}
        for value in values:
            if value or value == 0:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    actor_rollup = {}
    for actor, rows in sorted(by_actor.items()):
        actor_rollup[actor] = {
            "actions": len(rows),
            "frames": sum(r["duration_frames"] for r in rows),
            "drawings": sum(r["drawings"] for r in rows),
            "held_frames": sum(r["held_frames"]
                               for r in rows)}
    labels = {}
    for row in action_rows:
        if row["label"]:
            labels.setdefault(row["label"].lower(),
                              []).append(row["id"])
    duplicate_actions = _dups([r["id"] for r in action_rows])
    probes_passed = sum(1 for r in probe_rows if r["passed"])
    out = {
        "title": str(title), "duration_s": round(duration, 6),
        "fps": int(fps_n), "width": int(width_n),
        "height": int(height_n), "hold_min": int(hold_n),
        "total_frames": total_frames,
        "actions": action_rows, "probes": probe_rows,
        "captions": caption_rows,
        "stats": {
            "actions": len(action_rows),
            "actors": len(by_actor),
            "drawings": sum(r["drawings"]
                            for r in action_rows),
            "held_frames": sum(r["held_frames"]
                               for r in action_rows),
            "action_frames": sum(r["duration_frames"]
                                 for r in action_rows),
            "phase_totals": {
                phase: sum(r["phases"][phase]
                           for r in action_rows)
                for phase in TOONTIME_PHASES},
            "exposure_mix": {
                name: sum(1 for r in action_rows
                          if r["exposure_name"] == name)
                for name in ("ones", "twos", "threes")},
            "easing_mix": {
                name: sum(1 for r in action_rows
                          if r["easing"] == name)
                for name in TOONTIME_EASINGS},
            "actor_rollup": actor_rollup,
            "probes": len(probe_rows),
            "probes_passed": probes_passed,
            "probes_failed": len(probe_rows) - probes_passed,
            "total_frames": total_frames,
            "bad_format": bad_format,
            "bad_actions": sorted(set(bad_actions)),
            "phase_bad": sorted(set(phase_bad)),
            "overlaps": sorted(set(overlaps)),
            "outside": sorted(set(outside)),
            "duplicate_actions": duplicate_actions,
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(set(probe_unknown)),
            "probe_outside": probe_outside,
            "timeline_outside": sorted(set(timeline_outside)),
            "unlabelled": [r["id"] for r in action_rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "no_anticipation": sorted(set(no_anticipation)),
            "short_settle": sorted(set(short_settle)),
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_actions": not action_rows,
            "ship_ready": bool(
                action_rows and not bad_format
                and not bad_actions and not phase_bad
                and not overlaps and not outside
                and not duplicate_actions
                and not probe_mismatches
                and not probe_unknown and not probe_outside
                and not timeline_outside)}}
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def toontime_at(title, actions, duration_s, frame, **kwargs):
    """Computed timing state at one frame: each active
    action's phase, eased arc position, velocity,
    velocity-tied squash and held drawing frame, hashed;
    frames outside the timeline are refused. Evaluating
    the same frame twice, or after other frames, returns
    the identical state."""
    req = toontime_compile(title, actions, duration_s,
                           **kwargs)
    frame_n = int(_toontime_num(frame, "frame"))
    if not 0 <= frame_n < req["total_frames"]:
        raise ValueError("frame %r outside [0, %d)"
                         % (frame, req["total_frames"]))
    state = _toontime_state(req["actions"], frame_n)
    state["title"] = req["title"]
    state["fps"] = req["fps"]
    state["summary"] = {
        "actions": req["stats"]["actions"],
        "actors": req["stats"]["actors"],
        "drawings": req["stats"]["drawings"],
        "held_frames": req["stats"]["held_frames"],
        "probes_passed": req["stats"]["probes_passed"],
        "ship_ready": req["stats"]["ship_ready"]}
    return state


def toontime_export_json_text(title, actions, duration_s,
                              **kwargs):
    """Timing chart export as JSON text, actions grouped
    by actor plus every action and probe row."""
    import json as _json
    req = toontime_compile(title, actions, duration_s,
                           **kwargs)
    st = req["stats"]
    grouped = {actor: [dict(r) for r in req["actions"]
                       if r["actor"] == actor]
               for actor in sorted(st["actor_rollup"])}
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "total_frames": st["total_frames"],
               "actions": st["actions"],
               "actors": st["actors"],
               "drawings": st["drawings"],
               "held_frames": st["held_frames"],
               "phase_totals": st["phase_totals"],
               "exposure_mix": st["exposure_mix"],
               "easing_mix": st["easing_mix"],
               "probes": st["probes"],
               "probes_passed": st["probes_passed"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_actor": grouped,
               "action_rows": req["actions"],
               "probe_rows": req["probes"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def toontime_export_csv_text(title, actions, duration_s,
                             **kwargs):
    """One row per action as CSV, plus a totals row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(toontime_export_json_text(
        title, actions, duration_s, **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["action", "label", "actor", "start",
                     "end", "exposure", "easing",
                     "drawings", "held"])
    for row in payload["action_rows"]:
        writer.writerow([row["id"], row["label"],
                         row["actor"], row["start_frame"],
                         row["end_frame"],
                         row["exposure_name"], row["easing"],
                         row["drawings"],
                         row["held_frames"]])
    writer.writerow(["total", payload["fps"],
                     payload["actors"], payload["actions"],
                     payload["total_frames"],
                     payload["drawings"],
                     payload["held_frames"],
                     payload["probes_passed"],
                     payload["probes"]])
    return buffer.getvalue()


def toontime_chapters_text(title, actions, duration_s,
                           **kwargs):
    """Timing-chart report markdown grouped by actor: one
    heading per actor, one line per action naming its
    phases, exposure and easing, then every probe
    verdict."""
    req = toontime_compile(title, actions, duration_s,
                           **kwargs)
    st = req["stats"]
    out_rows = ["# toontime timing chart %s %dfps"
                % (req["title"], req["fps"])]
    for actor in sorted(st["actor_rollup"]):
        roll = st["actor_rollup"][actor]
        out_rows.append(
            "## actor %s (%d actions, %d frames, "
            "%d drawings, %d held)"
            % (actor, roll["actions"], roll["frames"],
               roll["drawings"], roll["held_frames"]))
        for row in req["actions"]:
            if row["actor"] != actor:
                continue
            phases = "/".join(str(row["phases"][p])
                              for p in TOONTIME_PHASES)
            out_rows.append(
                "- %s %s frames %d-%d phases %s on %s %s "
                "arc %s squash %s drawings %d"
                % (row["id"], row["label"],
                   row["start_frame"], row["end_frame"],
                   phases, row["exposure_name"],
                   row["easing"], row["arc"],
                   row["squash"], row["drawings"]))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%d expect %s got %s passed %s"
            % (probe["action"], probe["frame"],
               probe["expect_phase"], probe["phase"],
               probe["passed"]))
    out_rows.append(
        "actions %d actors %d drawings %d held %d "
        "probes %d/%d captions %.0f%%"
        % (st["actions"], st["actors"], st["drawings"],
           st["held_frames"], st["probes_passed"],
           st["probes"], 100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def toontime_manifest_text(title, actions, duration_s,
                           **kwargs):
    """Timing manifest with every action and probe row."""
    req = toontime_compile(title, actions, duration_s,
                           **kwargs)
    st = req["stats"]
    out_rows = ["# toontime %s %.3fs %dfps %d frames "
                "actions %d actors %d drawings %d held %d "
                "probes %d/%d ship %s captions %.0f%% "
                "sha %s"
                % (req["title"], req["duration_s"],
                   req["fps"], st["total_frames"],
                   st["actions"], st["actors"],
                   st["drawings"], st["held_frames"],
                   st["probes_passed"], st["probes"],
                   st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for actor in sorted(st["actor_rollup"]):
        roll = st["actor_rollup"][actor]
        out_rows.append(
            "actor %s actions %d frames %d drawings %d "
            "held %d" % (actor, roll["actions"],
                         roll["frames"], roll["drawings"],
                         roll["held_frames"]))
    for row in req["actions"]:
        out_rows.append(
            "action %s %s actor %s %d-%d on %s %s "
            "drawings %d held %d"
            % (row["id"], row["label"], row["actor"],
               row["start_frame"], row["end_frame"],
               row["exposure_name"], row["easing"],
               row["drawings"], row["held_frames"]))
    for probe in req["probes"]:
        out_rows.append("probe %s@%d passed %s"
                        % (probe["action"], probe["frame"],
                           probe["passed"]))
    out_rows.append(
        "phase-bad %s overlaps %s outside %s "
        "probe-mismatch %s"
        % (st["phase_bad"] or "none",
           st["overlaps"] or "none",
           st["outside"] or "none",
           st["probe_mismatches"] or "none"))
    return "\n".join(out_rows) + "\n"


def toontime_png_bytes(title, actions, duration_s, **kwargs):
    """Timing sheet: one block per actor, action ticks
    under it, and the computed state at the middle
    frame."""
    import io as _io
    from PIL import Image, ImageDraw
    req = toontime_compile(title, actions, duration_s,
                           **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "toontime %s: %dfps %d frames %d actions "
              "ship %s" % (req["title"], req["fps"],
                           st["total_frames"],
                           st["actions"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "actors %d drawings %d held %d probes %d/%d "
              "ones %d twos %d threes %d"
              % (st["actors"], st["drawings"],
                 st["held_frames"], st["probes_passed"],
                 st["probes"], st["exposure_mix"]["ones"],
                 st["exposure_mix"]["twos"],
                 st["exposure_mix"]["threes"]),
              fill=(200, 210, 230))
    actors = sorted(st["actor_rollup"])[:8]
    width = 128.0
    x = 30.0
    palette = [(53, 165, 140), (233, 196, 106),
               (120, 130, 160), (154, 134, 200),
               (42, 157, 143), (231, 111, 81),
               (90, 100, 128), (180, 180, 195)]
    for index, actor in enumerate(actors):
        roll = st["actor_rollup"][actor]
        fill = palette[index % len(palette)]
        draw.rectangle([x, 90, x + width - 8, 250],
                       fill=fill)
        draw.text((x + 6, 104), "actor %s" % actor[:12],
                  fill=(24, 24, 32))
        draw.text((x + 6, 128),
                  "actions %d" % roll["actions"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 152),
                  "drawings %d" % roll["drawings"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 176),
                  "held %d" % roll["held_frames"],
                  fill=(24, 24, 32))
        mine = [r for r in req["actions"]
                if r["actor"] == actor]
        for tick, row in enumerate(mine[:4]):
            tx = x + 6 + tick * 22
            draw.rectangle([tx, 226, tx + 16, 240],
                           fill=(24, 24, 32))
        x += width
    y = 290
    mid = max(st["total_frames"] // 2, 0)
    state = _toontime_state(req["actions"], mid)
    for row in state["active"][:8]:
        draw.text((30, y),
                  "%s %s %s x %.1f y %.1f vel %.2f "
                  "squash %.3f held %d"
                  % (row["action"][:12], row["actor"][:12],
                     row["phase"], row["x"], row["y"],
                     row["velocity"], row["squash"],
                     row["held_frame"]),
                  fill=(220, 220, 232))
        y += 22
    notes = ["frame %d active %s captions %.0f%%"
             % (mid, ",".join(r["action"]
                              for r in state["active"])
                or "none", 100 * st["caption_coverage"]),
             "toontime sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def toontime_svg_text(title, actions, duration_s, **kwargs):
    """Action blocks coloured by exposure as SVG."""
    req = toontime_compile(title, actions, duration_s,
                           **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    palette = ["#35a58c", "#e9c46a", "#7882a0",
               "#9a86c8", "#2a9d8f", "#e76f51",
               "#5a6480", "#b4b4c3"]
    x = 50.0
    for row in req["actions"][:10]:
        width = 104.0
        fill = palette[(row["exposure"] - 1) % len(palette)]
        out.append(
            '<rect id="action-%s" x="%.0f" y="80" '
            'width="%.0f" height="140" fill="%s"/>'
            % (row["id"], x, width - 12, fill))
        out.append(
            '<text x="%.0f" y="244" fill="#f0f0f5" '
            'font-size="12">%s on %s</text>'
            % (x + 4, row["id"][:12],
               row["exposure_name"]))
        out.append(
            '<text x="%.0f" y="262" fill="#a0a0af" '
            'font-size="11">%d-%d %s</text>'
            % (x + 4, row["start_frame"], row["end_frame"],
               row["easing"]))
        x += width
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">toontime %s: %dfps, %d actions, '
        'probes %d/%d</text>'
        % (req["title"], req["fps"],
           req["stats"]["actions"],
           req["stats"]["probes_passed"],
           req["stats"]["probes"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _toontime_kwargs(d):
    return {"probes": d.get("probes"),
            "captions": d.get("captions"),
            "fps": d.get("fps", 24),
            "width": d.get("width", 1080),
            "height": d.get("height", 1920),
            "hold_min": d.get("hold_min", 4)}


def _toontime_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("toontime-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("toontime-licence", "error",
            "licence %r is not contract-only "
            "(denerFernandes/animeStudio, MIT verified, "
            "cartoon timing model; house pattern "
            "contract-only, host outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = toontime_compile(
            d.get("title"), d.get("actions"),
            d.get("duration_s"), **_toontime_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("toontime-invalid-input", "error", str(exc),
            "declare a timing chart the compiler can hold",
            "actions")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"actions": st["actions"],
                 "actors": st["actors"],
                 "drawings": st["drawings"],
                 "held_frames": st["held_frames"],
                 "probes_passed": st["probes_passed"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_actions"]:
            add("toontime-empty", "error",
                "actions must be declared",
                "declare the timing chart", "actions")
        if st["bad_format"]:
            add("toontime-format", "error",
                "declared fps/size/hold_min %s is not "
                "sane" % (st["bad_format"],),
                "declare fps, width, height and hold_min "
                "honestly", "declared")
        if st["duplicate_actions"]:
            add("toontime-duplicate-id", "error",
                "duplicate action id %s"
                % (st["duplicate_actions"],),
                "one id per action", "actions")
        if st["bad_actions"]:
            add("toontime-bad-input", "error",
                "bad action %s" % (st["bad_actions"],),
                "actor, frames, exposure ones/twos/"
                "threes, known easing, arc and squash "
                "inside their ranges", "actions")
        if st["phase_bad"]:
            add("toontime-phase-sum", "error",
                "phase counts do not sum to the action "
                "duration, go negative or leave no action "
                "phase: %s" % (st["phase_bad"],),
                "anticipation+action+overshoot+settle "
                "must equal end-start", "phases")
        if st["overlaps"]:
            add("toontime-overlap", "error",
                "same-actor actions overlap: %s"
                % (st["overlaps"],),
                "one action per actor at a time",
                "overlap")
        if st["outside"]:
            add("toontime-outside", "error",
                "action outside the %d-frame timeline: %s"
                % (st["total_frames"], st["outside"]),
                "keep actions inside the duration",
                "actions")
        if st["probe_unknown"] or st["probe_outside"]:
            add("toontime-unknown-ref", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared actions inside their "
                "frames only", "overlap")
        if st["probe_mismatches"]:
            add("toontime-probe-mismatch", "error",
                "probe(s) whose computed phase/position "
                "differs from the declared expectation: "
                "%s" % (st["probe_mismatches"],),
                "fix the timing chart or the probe "
                "expectation; evaluation is deterministic",
                "overlap")
        if st["timeline_outside"]:
            add("toontime-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("toontime-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline" % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        if st["unlabelled"]:
            add("toontime-unlabelled", "warning",
                "unlabelled action(s) %s"
                % (st["unlabelled"],),
                "label every action", "actions")
        if st["duplicate_label_text"]:
            add("toontime-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per action", "actions")
        if st["no_anticipation"]:
            add("toontime-no-anticipation", "warning",
                "action(s) with no anticipation %s"
                % (st["no_anticipation"],),
                "give the move a wind-up or accept the "
                "surprise", "phases")
        if st["short_settle"]:
            add("toontime-short-settle", "warning",
                "settle shorter than the hold minimum: "
                "%s" % (st["short_settle"],),
                "hold the settle long enough to read",
                "phases")
        if st["fast_captions"]:
            add("toontime-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed", "exports")
        if complete:
            if rendered != proof:
                add("toontime-rendered-mismatch", "error",
                    "rendered toontime compile differs "
                    "from toontime_compile output",
                    "ship toontime_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TOONTIME_STATUSES:
        add("toontime-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("toontime-output-failed", "error",
            "toontime marked failed",
            "recompile the timing chart; do not ship",
            "declared")
    return findings, complete, verified, facts


def _toontime_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'toontime', raw, accepted, errors_first=True)


def _toontime_evaluate(d):
    return _gate_evaluate(_toontime_raw_findings,
                          _toontime_apply_accepted, d)


def _toontime_normalise(d):
    return _gate_normalise(
        d, 'toontime',
        ('board', 'licence', 'title', 'actions',
         'duration_s'),
        _toontime_kwargs)


def toontime_plan(d):
    """Plan the toontime gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "actions", "duration_s", "probes", "captions", "fps",
    "width", "height", "hold_min", "rendered":
    <toontime_compile output>, "status", "accepted":
    [...]}. Ready needs zero errors AND completeness AND
    verification."""
    return _gate_plan("toontime", _toontime_normalise,
                      _toontime_evaluate, d)


def toontime_check(plan):
    """Validate a :func:`toontime_plan` dict; findings are
    re-derived, never trusted."""
    return _gate_check("toontime", "a", _toontime_evaluate,
                       toontime_coverage, plan)


def toontime_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(toontime_check, toontime_text, plan)


def toontime_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("toontime", toontime_check, plan)


def toontime_coverage():
    """The seven toontime guarantees, all enforced, plus
    honest pipeline coverage: the Pen compiles and
    evaluates the declared cartoon timing chart itself
    (phases, exposure, spacing, arcs, squash, overlaps,
    probes, caption coverage); the animeStudio host (MIT
    verified, contract only), its renderer and host file
    write stay outside."""
    return _gate_coverage(
        TOONTIME_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('actions', 'covered',
          'id, label, actor, frames, arc'),
         ('phases', 'covered',
          'anticipation/action/overshoot/settle'),
         ('exposure', 'covered',
          'ones/twos/threes, held frames'),
         ('spacing', 'covered',
          'eased inbetweens, velocity squash'),
         ('overlap', 'covered',
          'same-actor overlap, probes verified'),
         ('exports', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حكم film.toontime على حزمة معلنة.

    بحمولة فيها title وactions وduration_s بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "toontime needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("actions") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "toontime needs rendered, or "
                "title+actions+duration_s")
        bundle["rendered"] = toontime_compile(
            bundle["title"], bundle["actions"],
            bundle["duration_s"],
            **_toontime_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = toontime_report(toontime_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة نموذج توقيت الكرتون: عقد جدول "
        "توقيت معلن بأفعال بممثل وإطاري بداية "
        "ونهاية ومراحل anticipation وaction "
        "وovershoot وsettle تجمع بالضبط إلى "
        "المدة وتعريض ones وtwos وthrees "
        "برسوم مكشوفة وإطارات محتجزة محسوبة "
        "ومسافات easing بمواضع على القوس "
        "وsquash مربوط بالسرعة ومجسّات مرحلة "
        "وموضع تُتحقق ضد النموذج المحسوب، "
        "وورقة توقيت PNG ومخطط SVG وتقرير "
        "جدول توقيت وبيان وتصدير JSON وCSV "
        "قبل الشحن (toontime cartoon timing "
        "chart action actor anticipation "
        "overshoot settle exposure ones twos "
        "threes easing spacing arc squash "
        "smear moving hold probe overlap "
        "storyboard ship auditable)",
        "board{name}, licence, title, actions, "
        "duration_s, probes?, captions?, fps?, "
        "width?, height?, hold_min?, rendered? | "
        "title+actions+duration_s, accepted?"),
}
