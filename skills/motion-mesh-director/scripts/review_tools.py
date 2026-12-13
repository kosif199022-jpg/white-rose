#!/usr/bin/env python3
"""Review tools: flash rate, seek determinism and an offline event board.

* flash_rate(luma_series, fps) - photosensitivity screen in the style of WCAG 2.3.1. A
  flash is a pair of opposing luminance transitions (up then down, or down then up), each
  at least `min_change` (0.10 of full range). More than 3 flashes inside any one second
  fails. This is a screen on mean frame luminance, not a medical certificate: it does
  not measure flash area or saturated red.
* seek_gate(render_frame, frames) - renders the same frames in forward order, in reverse
  order and cold, and requires byte-identical results. Passing proves the animation is a
  pure function of the frame number (safe to render in parallel, resume or re-render one
  shot). It proves repeatability, not that the picture is right.
* event_board(video, events, out_html) - one offline HTML page with before / at / after
  JPEG thumbnails for every flagged event from `whiterose_qa.review` or
  `director_qa.py`, each stamped with its real frame number. No network, no scripts.

Job (JSON) for the CLI (any block may be left out):
  {"flash": {"luma": [0..1 per frame], "fps": 24}     # or {"video": "out.mp4"}
   "seek":  {"forward": [sha, ...], "reverse": [...], "cold": [...]},   # per-frame hashes
   "board": {"video": "out.mp4", "report": "director-qa.json", "out": "events.html"}}
Run with --example for a working job. Exit code 1 when a gate fails.
"""
import argparse
import base64
import hashlib
import html
import json
import sys


def flash_rate(luma_series, fps, max_per_second=3, min_change=0.10):
    luma = [float(v) for v in luma_series]
    if fps <= 0 or min_change <= 0 or any(not 0 <= v <= 1 for v in luma):
        raise ValueError("fps and min_change must be > 0, luma within 0..1")
    transitions, going = [], 0            # going: +1 after a rise, -1 after a fall
    lo = hi = ref = luma[0] if luma else 0.0
    for i, v in enumerate(luma):
        if going == 0:                    # before the first transition: watch the range so far
            lo, hi = min(lo, v), max(hi, v)
            if v - lo >= min_change or hi - v >= min_change:
                going, ref = (1 if v - lo >= min_change else -1), v
                transitions.append(i)
        elif (v - ref) * going > 0:       # still moving the same way: follow the extreme
            ref = v
        elif abs(v - ref) >= min_change:  # turned back far enough: opposing transition
            going, ref = -going, v
            transitions.append(i)
    flashes = [transitions[k] for k in range(1, len(transitions), 2)]   # frame closing each pair
    worst, worst_start = 0, None
    for k, f in enumerate(flashes):
        inside = sum(1 for g in flashes[k:] if g - f < fps)
        if inside > worst:
            worst, worst_start = inside, f
    return {"passed": worst <= max_per_second, "flashes": len(flashes), "flash_frames": flashes,
            "max_per_second": worst, "worst_window_start_frame": worst_start,
            "limit": max_per_second, "min_change": min_change,
            "method": "mean-luminance transition pairs (WCAG 2.3.1-style screen)"}


def video_luma(video):
    """Mean luminance (0..1) of every frame, decoded in order with OpenCV."""
    import cv2
    cap, out = cv2.VideoCapture(str(video)), []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        out.append(float(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).mean()) / 255.0)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    if not out:
        raise ValueError(f"no frames decoded from {video}")
    return out, fps


def _digest(frame):
    if hasattr(frame, "tobytes"):          # numpy array: shape and dtype are part of the identity
        frame = repr((frame.shape, str(frame.dtype))).encode() + frame.tobytes()
    return hashlib.sha256(bytes(frame)).hexdigest()


def seek_compare(forward, reverse, cold):
    """Compare three per-frame hash lists (same frame order). Used by seek_gate and the CLI."""
    if not forward or not len(forward) == len(reverse) == len(cold):
        raise ValueError("need three hash lists of the same, non-zero length")
    bad = [{"index": i, "differs": [n for n, h in (("reverse", r), ("cold", c)) if h != f]}
           for i, (f, r, c) in enumerate(zip(forward, reverse, cold)) if not f == r == c]
    return {"passed": not bad, "frames": len(forward), "mismatches": bad}


def seek_gate(render_frame, frames, fresh=None):
    """`render_frame(n)` returns bytes or a numpy array. `fresh()` (optional) builds a brand
    new renderer for the cold pass; without it the cold pass reuses `render_frame`, starting
    from the middle frame, and the report says so."""
    frames = list(frames)
    forward = {n: _digest(render_frame(n)) for n in frames}
    reverse = {n: _digest(render_frame(n)) for n in reversed(frames)}
    if fresh is not None:
        cold = {n: _digest(fresh()(n)) for n in frames}
    else:
        half = len(frames) // 2
        cold = {n: _digest(render_frame(n)) for n in frames[half:] + frames[:half]}
    report = seek_compare(*([d[n] for n in frames] for d in (forward, reverse, cold)))
    for m in report["mismatches"]:
        m["frame"] = frames[m.pop("index")]
    report["cold_pass"] = "fresh renderer per frame" if fresh is not None else "same renderer, shuffled start"
    return report


def collect_events(report):
    """Events from a whiterose_qa.review() report, a director_qa.py JSON, or a plain list."""
    if isinstance(report, list):
        return report
    body = report.get("temporal", report)
    events = list(body.get("events", []))
    events += [{"kind": "planned_cut_missing", "frame": f} for f in body.get("planned_cuts_not_detected", [])]
    events += [{"kind": "cut_masked_by_flash", "frame": m["frame"]} for m in body.get("planned_cuts_masked_by_flash", [])]
    return sorted(events, key=lambda e: e["frame"])


def event_board(video, events, out_html, limit=40, width=256):
    import cv2
    events = collect_events(events)[:limit]
    rows = []
    for e in events:
        a, b = int(e["frame"]), int(e.get("last_frame", e["frame"]))
        rows.append((e, list(dict.fromkeys(f for f in (a - 1, a, b, b + 1) if f >= 0))))
    wanted = {f for _, fs in rows for f in fs}
    cap, thumbs, n = cv2.VideoCapture(str(video)), {}, 0
    while wanted and n <= max(wanted):          # decode in order: frame numbers are exact
        ok, frame = cap.read()
        if not ok:
            break
        if n in wanted:
            h = max(2, round(frame.shape[0] * width / frame.shape[1]))
            small = cv2.resize(frame, (width, h), interpolation=cv2.INTER_AREA)
            cv2.rectangle(small, (0, 0), (74, 20), (0, 0, 0), -1)
            cv2.putText(small, f"f{n}", (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            done, jpg = cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, 82])
            if done:
                thumbs[n] = base64.b64encode(jpg.tobytes()).decode()
        n += 1
    cap.release()
    if wanted and not thumbs:
        raise ValueError(f"could not decode review frames from {video}")
    page = ['<!doctype html><html lang="en"><meta charset="utf-8">',
            "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; img-src data:; style-src 'unsafe-inline'\">",
            "<title>Motion Mesh Director - event board</title>",
            "<style>body{background:#14181f;color:#e8edf4;font:15px/1.5 system-ui,sans-serif;margin:24px}"
            "section{background:#1f2733;border-radius:10px;padding:12px;margin:12px 0}h2{font-size:1rem;margin:0 0 8px;color:#f0b35e}"
            ".row{display:flex;gap:10px;flex-wrap:wrap}figure{margin:0}figcaption{font-size:.8rem;color:#b8c4d4}"
            "img{display:block;border-radius:6px}</style>",
            f"<h1>Event board</h1><p>{len(rows)} event(s). Frame numbers start at 0. "
            "A flag is a place to look, not a verdict.</p>"]
    if not rows:
        page.append("<p>No flagged events.</p>")
    missing = []
    for e, fs in rows:
        a, b = int(e["frame"]), int(e.get("last_frame", e["frame"]))
        label = str(a) if a == b else f"{a}-{b}"
        page.append(f"<section><h2>{html.escape(str(e.get('kind', 'event')))} · frame {label}</h2><div class=\"row\">")
        for f in fs:
            tag = "before" if f < a else "after" if f > b else "at"
            if f not in thumbs:
                missing.append(f)
                page.append(f"<figure><figcaption>{tag} · frame {f} (past the end of the clip)</figcaption></figure>")
                continue
            page.append(f'<figure><img alt="{tag}, frame {f}" src="data:image/jpeg;base64,{thumbs[f]}">'
                        f"<figcaption>{tag} · frame {f}</figcaption></figure>")
        page.append("</div></section>")
    page.append("</html>")
    with open(out_html, "w", encoding="utf-8") as fh:
        fh.write("\n".join(page) + "\n")
    return {"path": str(out_html), "events": len(rows), "thumbnail_frames": sorted(thumbs),
            "frames_past_end": sorted(set(missing))}


def run(job):
    out = {}
    if "flash" in job:
        f = job["flash"]
        luma, fps = (f["luma"], f["fps"]) if "luma" in f else video_luma(f["video"])
        out["flash"] = flash_rate(luma, f.get("fps", fps), f.get("max_per_second", 3), f.get("min_change", 0.10))
    if "seek" in job:
        out["seek"] = seek_compare(job["seek"]["forward"], job["seek"]["reverse"], job["seek"]["cold"])
    if "board" in job:
        b = job["board"]
        events = b["events"] if "events" in b else json.load(open(b["report"]))
        out["board"] = event_board(b["video"], events, b["out"])
    if not out:
        raise ValueError("job needs a 'flash', 'seek' or 'board' block")
    out["passed"] = all(v.get("passed", True) for v in out.values())
    return out


def example():
    """Two soft pulses in one second (allowed) and three frame hashes that agree."""
    luma = [0.2] * 6 + [0.6] * 3 + [0.2] * 6 + [0.6] * 3 + [0.2] * 6
    hashes = [hashlib.sha256(bytes([n])).hexdigest()[:16] for n in range(3)]
    return {"flash": {"luma": luma, "fps": 24}, "seek": {"forward": hashes, "reverse": hashes, "cold": hashes}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", nargs="?")
    ap.add_argument("--example", action="store_true", help="print a working job and exit")
    a = ap.parse_args(argv)
    if a.example or not a.job:
        print(json.dumps(example()))
        return 0
    try:
        report = run(json.load(open(a.job)))
    except (KeyError, TypeError, ValueError, OSError) as e:
        print(f"bad job: {e}", file=sys.stderr)
        return 2
    print(json.dumps(report))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
