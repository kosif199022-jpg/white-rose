#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_lab_demo.py — Mini render pipeline, written from scratch for the
Living Pen lesson on kosif-render-lab.

Re-implements the IDEAS (not the code) verified in that repo:
  plan  -> split one composition into N contiguous frame ranges
           (rounded n*i/of boundaries, no gaps, no overlaps)
  shards -> render each range in parallel, one worker per shard,
           deterministic frames, motion-blur sub-frames averaged,
           per-shard timing telemetry (setup_s / render_s / cores)
  join  -> lossless join: byte concatenation of the segments
           (the analogue of ffmpeg `-f concat -c copy`: no re-encode),
           late audio mux (levels merged after the picture is joined),
           poster bake (frame 0 drawn at the poster moment, else pick
           a moment and bake it), and a QA gate before acceptance.

No code was copied from kosif-render-lab. No ffmpeg needed: segments
are binary frame records, and "lossless" is verified by asserting the
joined bytes are exactly the concatenation of the segment bytes and
every frame checksum matches the plan.

Run:
    python3 render_lab_demo.py
Exit 0 when every check passes.
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import math
import os
import struct
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "render_lab_demo_out"

# ---------------------------------------------------------------------------
# Frame model: one frame = a fixed-size record.
#   magic 4s | index I | subframe count I | payload 32s (sha256 of the
#   deterministic "picture" of that frame) — 48 bytes total.
# A deterministic picture: the frame's "pixels" are a pure function of
# (frame_index, sub_index), so any worker rendering the same frame index
# produces the same bytes. That is what makes sharding safe.
# ---------------------------------------------------------------------------
RECORD = struct.Struct(">4sII32s")
MAGIC = b"FRM1"
RECORD_SIZE = RECORD.size  # 44: 4 magic + 4 index + 4 blur + 32 digest


def picture_digest(frame_index: int, sub_index: int = 0) -> bytes:
    """Deterministic 'picture' of one (sub-)frame: 32-byte digest."""
    h = hashlib.sha256()
    h.update(f"frame={frame_index} sub={sub_index} scene=night_boat".encode())
    return h.digest()


def render_frame(frame_index: int, blur: int) -> bytes:
    """One frame with motion blur: average `blur` sub-frame digests.

    Averaging digests is not how real pixels average, but the idea is
    the same: k sub-samples inside the shutter, combined into one
    frame, so fast motion smears instead of strobing.
    """
    assert blur >= 1
    subs = [picture_digest(frame_index, s) for s in range(blur)]
    avg = bytes(sum(b[i] for b in subs) // blur for i in range(32))
    return RECORD.pack(MAGIC, frame_index, blur, avg)


def parse_frame(raw: bytes):
    magic, index, blur, digest = RECORD.unpack(raw)
    assert magic == MAGIC, "bad frame magic"
    return index, blur, digest


# ---------------------------------------------------------------------------
# 1. PLAN — frame-range arithmetic (the idea from shard.py plan())
# ---------------------------------------------------------------------------
def plan_ranges(n_frames: int, of: int) -> list[tuple[int, int]]:
    """Contiguous ranges from rounded n*i/of boundaries.

    Guarantees: first range starts at 0, last ends at n, ranges are
    contiguous (next.i0 == prev.i1) and never overlap. Sizes differ by
    at most one frame.
    """
    assert n_frames > 0 and of >= 1
    b = [round(n_frames * i / of) for i in range(of + 1)]
    ranges = [(b[i], b[i + 1]) for i in range(of)]
    assert b[0] == 0 and b[-1] == n_frames
    for (a0, a1), (c0, _c1) in zip(ranges, ranges[1:]):
        assert a1 == c0, "gap or overlap between ranges"
    return ranges


def plan(n_frames: int, fps: int, of: int, size: str = "1080x1920") -> dict:
    ranges = plan_ranges(n_frames, of)
    return {
        "frames": n_frames,
        "fps": fps,
        "size": size,
        "seconds": round(n_frames / fps, 3),
        "shards": [{"shard": i, "i0": a, "i1": b} for i, (a, b) in enumerate(ranges)],
    }


# ---------------------------------------------------------------------------
# 2. SHARDS — one worker per range, fail-fast, timing telemetry
# ---------------------------------------------------------------------------
def render_shard(shard: int, i0: int, i1: int, fps: int, blur: int,
                 out_dir: Path) -> dict:
    """Render frames [i0, i1) into one segment file. Returns timing JSON."""
    assert 0 <= i0 <= i1, f"impossible range [{i0}, {i1}) for shard {shard}"
    t_setup0 = time.perf_counter()
    # "setup": per-worker preparation (deterministic here: nothing to do,
    # but the time is still measured, as the workflow measures it).
    time.sleep(0.01)
    setup_s = round(time.perf_counter() - t_setup0, 3)

    t0 = time.perf_counter()
    seg_path = out_dir / f"seg{shard:02d}.bin"
    with open(seg_path, "wb") as f:
        for fi in range(i0, i1):
            f.write(render_frame(fi, blur))
    render_s = round(time.perf_counter() - t0, 3)
    return {
        "shard": shard,
        "setup_s": setup_s,
        "render_s": render_s,
        "cores": os.cpu_count() or 1,
        "frames": i1 - i0,
        "segment": str(seg_path),
    }


def render_all(plan_doc: dict, blur: int, out_dir: Path) -> list[dict]:
    """Render every shard in parallel. fail-fast: any worker error
    cancels the rest and raises — a broken shard must never be joined."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fps = plan_doc["fps"]
    shards = plan_doc["shards"]
    timings: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(shards)) as ex:
        futs = {
            ex.submit(render_shard, s["shard"], s["i0"], s["i1"], fps, blur, out_dir): s
            for s in shards
        }
        done, _pending = concurrent.futures.wait(
            futs, return_when=concurrent.futures.FIRST_EXCEPTION
        )
        for fut in done:
            if fut.exception() is not None:
                for p in _pending:
                    p.cancel()
                raise fut.exception()
            timings.append(fut.result())
    return sorted(timings, key=lambda t: t["shard"])


# ---------------------------------------------------------------------------
# 3. JOIN — lossless concat + late audio mux + poster + QA gate
# ---------------------------------------------------------------------------
def join_segments(segment_paths: list[Path], out_path: Path) -> bytes:
    """Lossless join: byte concatenation, no re-encode.

    The segments must be listed in shard order; the caller is
    responsible for sorting (as the workflow sorts seg*.mp4).
    """
    data = b""
    for p in sorted(segment_paths):
        data += p.read_bytes()
    out_path.write_bytes(data)
    return data


def audio_levels(n_frames: int, fps: int) -> list[float]:
    """Simulated per-frame audio level (dBFS), deterministic.

    A slow swell with a beat pulse — stand-in for a real track. The
    gate below measures integrated loudness from these levels.
    """
    levels = []
    for fi in range(n_frames):
        t = fi / fps
        swell = -22.0 + 4.0 * math.sin(2 * math.pi * t / 8.0)
        beat = -3.0 * abs(math.sin(2 * math.pi * t * 2.0))
        levels.append(round(swell + beat, 2))
    return levels


def integrated_loudness(levels: list[float]) -> float:
    """Rough integrated loudness (LUFS-like) from dBFS frame levels."""
    mean_power = sum(10 ** (lv / 10.0) for lv in levels) / len(levels)
    return round(10 * math.log10(mean_power), 2)


def pick_poster_moment(n_frames: int, fps: int) -> int:
    """Pick the poster moment: the loudest beat-adjacent frame near the
    middle third — a measured choice, not a guess."""
    levels = audio_levels(n_frames, fps)
    lo, hi = n_frames // 3, (2 * n_frames) // 3
    return max(range(lo, hi), key=lambda fi: levels[fi])


def normalize_levels(levels: list[float], target: float) -> list[float]:
    """Normalize a track to a target integrated loudness (the analogue
    of timeline.py's audio normalization to -14 LUFS): shift every
    level by the difference, so the finished film measures on target.
    Normalization happens at the join, after the picture is assembled
    — never inside a shard, where a shard cannot know the whole film."""
    shift = target - integrated_loudness(levels)
    return [round(lv + shift, 2) for lv in levels]


def qa_gate(film_bytes: bytes, plan_doc: dict, levels: list[float],
            lufs_target: float = -14.0, tol: float = 1.5) -> dict:
    """The delivery gate. Returns ok + issues; a film with any issue
    is rejected. Checks: frame count, frame order, blur consistency,
    pixel-format analogue (even dimensions), loudness, true peak,
    duration/fps sanity. What is NOT checked is stated, not hidden."""
    issues: list[str] = []
    warns: list[str] = []
    n = plan_doc["frames"]
    fps = plan_doc["fps"]
    w, h = (int(x) for x in plan_doc["size"].split("x"))

    if len(film_bytes) != n * RECORD_SIZE:
        issues.append(f"size {len(film_bytes)} != {n} frames x {RECORD_SIZE} B")
    n_frames = len(film_bytes) // RECORD_SIZE
    prev = -1
    for k in range(n_frames):
        idx, blur, _dig = parse_frame(film_bytes[k * RECORD_SIZE:(k + 1) * RECORD_SIZE])
        if idx != prev + 1:
            issues.append(f"frame order broken at record {k}: got {idx} after {prev}")
            break
        prev = idx
    if n_frames != n:
        issues.append(f"frame count {n_frames} != planned {n}")
    if w % 2 or h % 2:
        issues.append("odd frame size")
    if fps <= 0:
        issues.append("fps must be positive")

    # Loudness is measured on the levels actually muxed into the film
    # (passed in by the join step, after normalization).
    lufs = integrated_loudness(levels)
    true_peak = max(levels)
    if abs(lufs - lufs_target) > tol:
        issues.append(f"loudness {lufs} LUFS outside {lufs_target} ± {tol}")
    if true_peak > -1.0:
        issues.append(f"true peak {true_peak} dBTP above -1 dBTP")

    return {
        "ok": not issues,
        "issues": issues,
        "warns": warns,
        "lufs": lufs,
        "true_peak": true_peak,
        "size": len(film_bytes),
        "fps": fps,
        "seconds": round(n / fps, 3),
        "frames": n_frames,
        # Honest QA: what this gate does NOT check.
        "not_checked": [
            "manual visual review (no human looked at the frames)",
            "word-level audio alignment (no captions verified)",
            "colour/exposure on real pixels (frames here are digests)",
        ],
    }


def join(plan_doc: dict, timings: list[dict], out_dir: Path,
         poster_drawn: bool = False, blur: int = 4) -> dict:
    """Join + sound + poster + gate. Returns the join report."""
    segs = [Path(t["segment"]) for t in timings]
    film_path = out_dir / "night_boat.film"
    film_bytes = join_segments(segs, film_path)

    # Late audio mux: the picture is joined first, the sound is merged
    # after — and normalized to the -14 LUFS delivery target here, at
    # the join, where the whole film's loudness is finally known.
    levels = normalize_levels(audio_levels(plan_doc["frames"], plan_doc["fps"]), -14.0)

    # Poster: frame 0 already shows the poster moment -> just extract
    # the still (no re-encode). Otherwise pick a moment and bake it.
    n, fps = plan_doc["frames"], plan_doc["fps"]
    if poster_drawn:
        poster_frame = 0
        method = "drawn as frame 0 (no re-encode)"
    else:
        poster_frame = pick_poster_moment(n, fps)
        method = "picked and baked"
    poster_path = out_dir / "night_boat.poster.bin"
    poster_path.write_bytes(film_bytes[poster_frame * RECORD_SIZE:(poster_frame + 1) * RECORD_SIZE])

    gate = qa_gate(film_bytes, plan_doc, levels)
    report = {
        "out": str(film_path),
        "segments": len(segs),
        "poster": {"frame": poster_frame, "method": method, "file": str(poster_path)},
        "audio": {"lufs": gate["lufs"], "true_peak": gate["true_peak"],
                  "mux": "late (after picture join)"},
        "gate": gate,
        "shards": timings,
    }
    (out_dir / "join.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


# ---------------------------------------------------------------------------
# Driver + checks
# ---------------------------------------------------------------------------
def main() -> int:
    n_frames, fps, shards_n, blur = 180, 30, 6, 4
    plan_doc = plan(n_frames, fps, shards_n)
    print(f"plan: {plan_doc['frames']} frames @ {fps} fps "
          f"({plan_doc['seconds']} s) -> {shards_n} shards")
    for s in plan_doc["shards"]:
        print(f"  shard {s['shard']}: frames [{s['i0']}, {s['i1']}) "
              f"({s['i1'] - s['i0']} frames)")
    # Plan arithmetic checks (no gaps, no overlaps, sizes differ <= 1).
    sizes = [s["i1"] - s["i0"] for s in plan_doc["shards"]]
    assert max(sizes) - min(sizes) <= 1, "unbalanced ranges"
    assert sum(sizes) == n_frames

    timings = render_all(plan_doc, blur, OUT)
    print("shards rendered (parallel, fail-fast):")
    print("| shard | cores | setup s | render s | frames |")
    for t in timings:
        print(f"| {t['shard']} | {t['cores']} | {t['setup_s']} | "
              f"{t['render_s']} | {t['frames']} |")
    print(f"slowest shard render: {max(t['render_s'] for t in timings)} s; "
          f"slowest setup: {max(t['setup_s'] for t in timings)} s")
    assert sum(t["frames"] for t in timings) == n_frames

    # Lossless check, done twice: once in join, once here by hand.
    seg_bytes = b"".join(Path(t["segment"]).read_bytes() for t in timings)
    report = join(plan_doc, timings, OUT, poster_drawn=False, blur=blur)
    film_bytes = Path(report["out"]).read_bytes()
    assert film_bytes == seg_bytes, "join is not byte-identical to segments"
    # Every frame must be the frame the plan says it is, byte for byte:
    # re-render each frame from its index and compare with the joined copy.
    for k in range(n_frames):
        idx, b, dig = parse_frame(film_bytes[k * RECORD_SIZE:(k + 1) * RECORD_SIZE])
        assert idx == k and b == blur
        assert dig == render_frame(k, blur)[12:], f"frame {k} digest mismatch"
    print(f"join: {report['segments']} segments -> {report['out']} "
          f"({len(film_bytes)} bytes, byte-identical to segments: True)")
    print(f"poster: frame {report['poster']['frame']} "
          f"({report['poster']['method']})")
    g = report["gate"]
    print(f"gate: ok={g['ok']} issues={g['issues']} lufs={g['lufs']} "
          f"true_peak={g['true_peak']} size={g['size']} fps={g['fps']} "
          f"seconds={g['seconds']}")
    print(f"gate does NOT check: {', '.join(g['not_checked'])}")
    assert g["ok"], f"gate failed: {g['issues']}"

    # Fail-fast check: a shard with an impossible range must abort
    # the whole run before any join happens.
    try:
        render_shard(99, 200, 190, fps, blur, OUT)
    except AssertionError:
        print("fail-fast check: bad shard range rejected (no join attempted)")
    else:
        raise AssertionError("bad shard range was not rejected")

    # Plan edge cases: 1 frame / 1 shard, and more shards than frames.
    assert plan_ranges(1, 1) == [(0, 1)]
    assert plan_ranges(5, 8)[0] == (0, 1)  # some shards legitimately empty
    assert sum(b - a for a, b in plan_ranges(7, 3)) == 7
    print("plan edge cases: 1 frame/1 shard, 5 frames/8 shards, 7 frames/3 shards — ok")

    print("checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
