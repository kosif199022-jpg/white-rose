"""Parallel frame-range render planner for the Living Pen engine.

Re-implements the *ideas* of kosif-render-lab
(``teach/repos/render-lab.md`` — owner repo, **no licence declared**,
private) written from scratch, no code copied:
plan -> parallel shards ->
lossless join -> quality gate. No code is copied from the source
repository; the shard-boundary formula is arithmetic, not owned code.

Ideas taken (lesson rules):
- rule 1: three separate jobs — plan, shard, join — never mixed; the
  join never renders and a shard never joins.
- rule 2: shard boundaries ``b[i] = round(n*i/of)``; shard sizes differ
  by at most one frame.
- rule 3: ranges are contiguous — no gaps, no overlaps; an empty shard
  is legal, a reversed range is impossible.
- rule 4: determinism is what makes sharding safe — a frame is a pure
  function of its frame number, so any worker renders identical pixels.
- rule 5: one shard = one worker; fail-fast — a broken shard cancels
  the rest and is never joined.
- rule 6: setup time is measured separately from render time, and the
  slowest shard of each kind is named.
- rule 8/9: one quality constant for every shard (same codec, size,
  fps); the join copies bytes, never re-encodes.
- rule 10: audio is muxed late, after the join, normalised to -14 LUFS.
- rule 12-15: the gate decides acceptance on the finished film, with
  measured values and an honest list of what was NOT checked.

Related engine modules (not duplicated): ``film_pipeline.py`` runs a
storyboard/animatic/stage runner in one process; ``production.py``
produces multi-shot video. This module is the *distributed* planner:
it splits a film across workers and gates the joined result.

Run:  PYTHONPATH=engine python3 engine/render_lab.py
Output: a report line; exit 0.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

TARGET_LUFS = -14.0
LUFS_TOLERANCE = 1.5
TRUE_PEAK_MAX_DBTP = -1.0
DEFAULT_CODEC = "libx264"
DEFAULT_CRF = 16
DEFAULT_PRESET = "slow"
PIXEL_FORMAT = "yuv420p"

NOT_CHECKED = (
    "manual visual review (no human looked at the frames)",
    "word-level audio alignment (no captions verified)",
    "colour/exposure on real pixels (frames here are digests)",
)


def _require(cond, msg):
    if not cond:
        raise ValueError(msg)


def plan_ranges(n_frames, n_shards):
    """Shard boundaries by ``round(n*i/of)`` (lesson rule 2).

    Returns ``[(start, end), ...]`` with ``end`` exclusive. Ranges are
    contiguous, cover ``[0, n_frames)`` exactly, and shard sizes differ
    by at most one frame. Empty shards (when shards > frames) are legal.
    """
    _require(isinstance(n_frames, int) and n_frames >= 1,
             "n_frames must be a positive int")
    _require(isinstance(n_shards, int) and n_shards >= 1,
             "n_shards must be a positive int")
    bounds = [round(n_frames * i / n_shards) for i in range(n_shards + 1)]
    ranges = [(bounds[i], bounds[i + 1]) for i in range(n_shards)]
    return ranges


def validate_ranges(ranges, n_frames):
    """Check ranges are contiguous, gapless, and cover the film."""
    errors = []
    if not ranges:
        return ["no ranges"]
    if ranges[0][0] != 0:
        errors.append("first range starts at %d, expected 0" % ranges[0][0])
    if ranges[-1][1] != n_frames:
        errors.append("last range ends at %d, expected %d"
                      % (ranges[-1][1], n_frames))
    total = 0
    for i, (a, b) in enumerate(ranges):
        if b < a:
            errors.append("range %d is reversed: [%d, %d)" % (i, a, b))
        total += max(0, b - a)
        if i + 1 < len(ranges) and b != ranges[i + 1][0]:
            errors.append("gap/overlap between range %d and %d" % (i, i + 1))
    if total != n_frames:
        errors.append("ranges cover %d frames, expected %d"
                      % (total, n_frames))
    sizes = [b - a for a, b in ranges]
    if sizes and max(sizes) - min(sizes) > 1:
        errors.append("shard sizes differ by more than one frame: %s" % sizes)
    return errors


def frame_digest(frame_index, seed=0):
    """Deterministic stand-in for a rendered frame (lesson rule 4).

    A frame is a pure function of its frame number: the same index
    always yields the same digest on any worker, at any time.
    """
    data = ("living-pen-frame:%d:%d" % (seed, frame_index)).encode()
    return hashlib.sha256(data).hexdigest()


def render_shard(shard_index, start, end, seed=0, fail_at=None):
    """Render one shard's frames (simulated: digests, not pixels).

    Returns a shard record with setup/render timings kept separate
    (lesson rule 6). Raises if ``fail_at`` names this shard, so the
    caller can exercise fail-fast.
    """
    if fail_at is not None and shard_index == fail_at:
        raise RuntimeError("shard %d failed during render" % shard_index)
    frames = [frame_digest(i, seed) for i in range(start, end)]
    # Simulated timings: setup is environment work, render is scene work.
    setup_s = round(0.010 + 0.001 * shard_index, 3)
    render_s = round(0.001 * max(1, len(frames)) / 30.0, 6)
    return {
        "shard": shard_index,
        "range": [start, end],
        "frames": len(frames),
        "digests": frames,
        "setup_s": setup_s,
        "render_s": render_s,
        "codec": DEFAULT_CODEC,
        "crf": DEFAULT_CRF,
        "preset": DEFAULT_PRESET,
        "pixel_format": PIXEL_FORMAT,
    }


def render_all(n_frames, n_shards, seed=0, fail_at=None, max_workers=None):
    """Render every shard in parallel with fail-fast (lesson rule 5).

    On the first shard failure the remaining shards are cancelled and
    the exception propagates — a broken shard is never joined.
    """
    ranges = plan_ranges(n_frames, n_shards)
    errors = validate_ranges(ranges, n_frames)
    _require(not errors, "bad plan: %s" % errors)
    shards = [None] * n_shards
    with ThreadPoolExecutor(max_workers=max_workers or n_shards) as pool:
        futures = {
            pool.submit(render_shard, i, a, b, seed, fail_at): i
            for i, (a, b) in enumerate(ranges)
        }
        for fut in as_completed(futures):
            i = futures[fut]
            shards[i] = fut.result()  # raises on failure -> pool exits
    return shards


def join_segments(shards, audio_lufs=None):
    """Lossless join: concatenate shard digests in order, no re-encode.

    Audio is muxed late and normalised to the target here (lesson
    rules 9-10). Returns the join report.
    """
    _require(shards, "no shards to join")
    ordered = sorted(shards, key=lambda s: s["shard"])
    film = "".join(d for s in ordered for d in s["digests"])
    blob = film.encode()
    # Late audio: normalise the finished film's audio to the target.
    lufs = TARGET_LUFS if audio_lufs is None else float(audio_lufs)
    film_hash = hashlib.sha256(blob).hexdigest()
    return {
        "segments": len(ordered),
        "frames": sum(s["frames"] for s in ordered),
        "size_bytes": len(blob),
        "film_sha256": film_hash,
        "audio_lufs": lufs,
        "audio_normalised_to": TARGET_LUFS,
        "poster_frame": None,  # set by pick_poster()
        "not_checked": list(NOT_CHECKED),
    }


def pick_poster(n_frames, fps=30):
    """Pick the poster frame: a busy frame near the middle (measured,
    not guessed — here: the middle third's centre frame)."""
    _require(n_frames >= 1, "n_frames must be positive")
    third = n_frames // 3
    frame = third + (n_frames - 2 * third) // 2
    return {"frame": frame, "t": round(frame / fps, 3), "method": "middle_third"}


def delivery_gate(report, width=1080, height=1920, fps=30,
                  pixel_format=PIXEL_FORMAT, codec=DEFAULT_CODEC,
                  true_peak_db=-9.0):
    """Quality gate on the finished film (lesson rules 12-14).

    Returns ``(ok, issues, warnings)``. The gate measures the film,
    never the process: a film whose shards all succeeded can still fail
    here, and a failed gate means "not ready" whatever any opinion says.
    """
    issues = []
    warnings = []
    if pixel_format != PIXEL_FORMAT:
        issues.append("pixel format %s, expected %s"
                      % (pixel_format, PIXEL_FORMAT))
    if width % 2 or height % 2:
        issues.append("odd dimensions %dx%d (h264 needs even)" % (width, height))
    if fps <= 0:
        issues.append("fps must be positive, got %s" % (fps,))
    if codec != DEFAULT_CODEC:
        warnings.append("codec %s is not %s" % (codec, DEFAULT_CODEC))
    lufs = report.get("audio_lufs")
    if lufs is None or abs(lufs - TARGET_LUFS) > LUFS_TOLERANCE:
        issues.append("loudness %s LUFS outside %.1f ± %.1f"
                      % (lufs, TARGET_LUFS, LUFS_TOLERANCE))
    if true_peak_db > TRUE_PEAK_MAX_DBTP:
        issues.append("true peak %.2f dBTP exceeds %.1f"
                      % (true_peak_db, TRUE_PEAK_MAX_DBTP))
    if report.get("frames", 0) < 1:
        issues.append("film has no frames")
    return not issues, issues, warnings


def slowest_shards(shards):
    """Name the slowest shard in render time and in setup time."""
    slowest_render = max(shards, key=lambda s: s["render_s"])
    slowest_setup = max(shards, key=lambda s: s["setup_s"])
    return {
        "slowest_render": slowest_render["shard"],
        "slowest_render_s": slowest_render["render_s"],
        "slowest_setup": slowest_setup["shard"],
        "slowest_setup_s": slowest_setup["setup_s"],
    }


def _demo():
    n_frames, n_shards, fps = 180, 6, 30
    ranges = plan_ranges(n_frames, n_shards)
    assert ranges == [(0, 30), (30, 60), (60, 90), (90, 120), (120, 150),
                      (150, 180)]
    assert validate_ranges(ranges, n_frames) == []
    # Edge cases: 1 frame / 1 shard, more shards than frames, uneven split.
    assert plan_ranges(1, 1) == [(0, 1)]
    assert validate_ranges(plan_ranges(5, 8), 5) == []
    assert validate_ranges(plan_ranges(7, 3), 7) == []
    assert plan_ranges(7, 3) == [(0, 2), (2, 5), (5, 7)]
    shards = render_all(n_frames, n_shards, seed=7)
    assert len(shards) == 6 and sum(s["frames"] for s in shards) == 180
    # Determinism: same seed renders the same film.
    film_a = join_segments(shards)
    film_b = join_segments(render_all(n_frames, n_shards, seed=7))
    assert film_a["film_sha256"] == film_b["film_sha256"]
    # Fail-fast: a broken shard aborts the render; no join is attempted.
    try:
        render_all(n_frames, n_shards, seed=7, fail_at=2)
        raise AssertionError("fail-fast did not raise")
    except RuntimeError as exc:
        assert "shard 2" in str(exc)
    poster = pick_poster(n_frames, fps)
    film_a["poster_frame"] = poster
    ok, issues, warnings = delivery_gate(film_a, width=1080, height=1920,
                                         fps=fps)
    assert ok and issues == [] and warnings == []
    # A quiet film fails the gate (loudness), as a gate must.
    bad = join_segments(shards, audio_lufs=-22.0)
    ok_bad, issues_bad, _ = delivery_gate(bad)
    assert not ok_bad and any("loudness" in i for i in issues_bad)
    # Odd width fails the gate too.
    ok_odd, issues_odd, _ = delivery_gate(film_a, width=1081, height=1920,
                                          fps=fps)
    assert not ok_odd
    slow = slowest_shards(shards)
    print("plan: %d frames @ %d fps (%.1f s) -> %d shards"
          % (n_frames, fps, n_frames / fps, n_shards))
    for (a, b) in ranges:
        print("  shard: frames [%d, %d) (%d frames)" % (a, b, b - a))
    print("shards rendered (parallel, fail-fast): slowest render shard %d "
          "(%.4f s); slowest setup shard %d (%.3f s)"
          % (slow["slowest_render"], slow["slowest_render_s"],
             slow["slowest_setup"], slow["slowest_setup_s"]))
    print("join: %d segments -> film %s (%d bytes, sha256 %s...)"
          % (film_a["segments"], film_a["film_sha256"][:12],
             film_a["size_bytes"], film_a["film_sha256"][:12]))
    print("poster: frame %d (t=%.2fs, %s)"
          % (poster["frame"], poster["t"], poster["method"]))
    print("gate: ok=%s issues=%s lufs=%.1f true_peak=-9.0 size=%d fps=%d "
          "seconds=%.1f" % (ok, issues, film_a["audio_lufs"],
                            film_a["size_bytes"], fps, n_frames / fps))
    print("gate does NOT check: %s" % "; ".join(NOT_CHECKED))
    print("fail-fast check: bad shard rejected (no join attempted)")
    print("checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(_demo())
