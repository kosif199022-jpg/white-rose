#!/usr/bin/env python3
"""Director QA gate for 2.5D projected textured-mesh animation and shot replacement.

Verifies:
  1. Stream format (resolution, frame count, exact FPS, A/V edge alignment <= 25 ms).
  2. Error-free full FFmpeg decode (-xerror).
  3. Frame-level PTS cadence (first_pts == 0, max_cadence_error_ms, bad frames).
  4. Optional bit-exact audio bitstream SHA-256 verification for stream-copied audio.
  5. OpenCV temporal motion check (no frozen/duplicate frames, peak luma/chroma delta,
     and planned-cut detection).
  6. Optional curves.sha256 lock verification.
  7. Visual review contact sheet generation (review.jpg, 4x5 tile).
"""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys

import cv2
import numpy as np


def _run_json(cmd):
    return json.loads(sp.check_output(cmd, text=True))


def _audio_bitstream_sha256(video_path: Path) -> str:
    """Hash raw demuxed audio packets (bit-exact across MP4 remuxes with -c:a copy)."""
    proc = sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(video_path),
            "-map",
            "0:a:0",
            "-c:a",
            "copy",
            "-f",
            "adts",
            "pipe:1",
        ],
        stdout=sp.PIPE,
        stderr=sp.PIPE,
    )
    if proc.returncode == 0 and proc.stdout:
        return hashlib.sha256(proc.stdout).hexdigest()
    # Fallback for non-AAC audio codecs: hash raw packet payloads via framehash.
    out = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(video_path),
            "-map",
            "0:a:0",
            "-c:a",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ],
        text=True,
    ).strip()
    return out.split("=")[-1]


def verify_cadence(video_path: Path, expected_frames: int, expected_fps: Fraction, tol_ms: float = 0.5):
    """Inspect per-frame PTS spacing via ffprobe."""
    probe = _run_json(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=time_base,avg_frame_rate:frame=pts,pts_time",
            "-of",
            "json",
            str(video_path),
        ]
    )
    stream = probe["streams"][0]
    frames = probe.get("frames", [])
    time_base = stream["time_base"]
    tb_frac = Fraction(time_base)
    expected_step_sec = float(1 / expected_fps)

    pts_list = [int(f["pts"]) for f in frames if "pts" in f]
    first_pts = pts_list[0] if pts_list else None
    decoded_frames = len(frames)

    bad_indices = []
    max_err_ms = 0.0
    for idx in range(1, len(pts_list)):
        dt_sec = float((pts_list[idx] - pts_list[idx - 1]) * tb_frac)
        err_ms = abs(dt_sec - expected_step_sec) * 1000.0
        if err_ms > max_err_ms:
            max_err_ms = err_ms
        if err_ms > tol_ms:
            bad_indices.append(idx)

    frame_count_ok = decoded_frames == expected_frames
    cadence_ok = (first_pts == 0) and (len(bad_indices) == 0)
    return {
        "fps": str(expected_fps),
        "time_base": time_base,
        "decoded_frames": decoded_frames,
        "first_pts": first_pts,
        "frame_count_ok": frame_count_ok,
        "cadence_ok": cadence_ok,
        "ok": frame_count_ok and cadence_ok,
        "max_cadence_error_ms": round(max_err_ms, 4),
        "first_bad_frame_indices": bad_indices[:10],
        "bad_frame_count": len(bad_indices),
    }


def analyze_temporal(video_path: Path, fps_float: float, planned_cuts, cut_threshold: float):
    """Compute adjacent frame luma/chroma deltas and verify planned cuts."""
    cap = cv2.VideoCapture(str(video_path))
    deltas = []
    chroma_deltas = []
    last_bgr = None
    last_ycrcb = None
    count = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        small = cv2.resize(frame, (480, 270), interpolation=cv2.INTER_AREA)
        ycrcb = cv2.cvtColor(small, cv2.COLOR_BGR2YCrCb)
        if last_bgr is not None:
            deltas.append(float(cv2.absdiff(small, last_bgr).mean()))
            chroma_deltas.append(float(cv2.absdiff(ycrcb[:, :, 1:], last_ycrcb[:, :, 1:]).mean()))
        last_bgr = small
        last_ycrcb = ycrcb
        count += 1
    cap.release()

    events = []
    not_detected = []
    for cut_frame in planned_cuts:
        # Delta at index (cut_frame - 1) compares frame (cut_frame - 1) -> cut_frame.
        d_idx = cut_frame - 1
        if 0 <= d_idx < len(deltas) and deltas[d_idx] >= cut_threshold:
            sec = round(cut_frame / fps_float, 6)
            events.append(
                {
                    "kind": "planned_cut_detected",
                    "frame": cut_frame,
                    "seconds": sec,
                    "last_frame": cut_frame,
                    "last_seconds": sec,
                    "mean_delta": round(deltas[d_idx], 3),
                }
            )
        else:
            not_detected.append(cut_frame)

    return {
        "frames": count,
        "last_seconds": (count - 1) / fps_float if count else 0.0,
        "minimum_adjacent_mean_abs_diff_480x270": min(deltas) if deltas else 0.0,
        "peak_mean_delta": round(max(deltas), 3) if deltas else 0.0,
        "peak_chroma_delta": round(max(chroma_deltas), 3) if chroma_deltas else 0.0,
        "events": events,
        "planned_cuts_not_detected": not_detected,
        "visual_review_required": True,
        "_deltas": deltas,
    }


def resolve_masked_cuts(temporal, masked_specs, cut_threshold):
    """A cut placed under a planned flash/whiteout has no visible edge at its own frame;
    the detector sees the flash rising and falling instead. Accept such a cut only when
    both a rising and a falling spike fall inside the declared window (FRAME:LO-HI)."""
    deltas = temporal.pop("_deltas")
    masked = []
    for spec in masked_specs:
        frame, window = spec.split(":")
        lo, hi = (int(v) for v in window.split("-"))
        frame = int(frame)
        if frame not in temporal["planned_cuts_not_detected"]:
            continue
        spikes = [i + 1 for i in range(max(0, lo - 1), min(len(deltas), hi)) if deltas[i] >= cut_threshold * .5]
        if spikes and spikes[0] < frame < spikes[-1] and spikes[-1] - spikes[0] >= 2:
            masked.append({"frame": frame, "window": [lo, hi], "edge_frames": [spikes[0], spikes[-1]]})
            temporal["planned_cuts_not_detected"].remove(frame)
    temporal["planned_cuts_masked_by_flash"] = masked
    return temporal


def make_review_sheet(video_path: Path, out_path: Path, total_frames: int, frame_indices=None):
    """Render a 4x5 (20-frame) 320x180 contact sheet for mandatory visual review."""
    if not frame_indices:
        frame_indices = sorted(
            {int(round(i * (total_frames - 1) / 19)) for i in range(20)}
        )
    expr = "+".join(f"eq(n,{idx})" for idx in frame_indices)
    sp.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(video_path),
            "-vf",
            f"select='{expr}',scale=320:180,tile=4x5",
            "-frames:v",
            "1",
            str(out_path),
        ],
        check=True,
    )


def main():
    ap = argparse.ArgumentParser(description="Director QA & Audit Gate for 2.5D Motion Films")
    ap.add_argument("video", type=Path, help="Path to rendered MP4 video")
    ap.add_argument("--frames", type=int, required=True, help="Expected total video frames")
    ap.add_argument("--fps", type=str, required=True, help="Expected FPS (e.g. 24, 48, 30000/1001)")
    ap.add_argument("--width", type=int, default=1920, help="Expected width (default: 1920)")
    ap.add_argument("--height", type=int, default=1080, help="Expected height (default: 1080)")
    ap.add_argument("--planned-cuts", type=str, default="", help="Comma-separated planned cut frame indices")
    ap.add_argument("--cut-threshold", type=float, default=12.0, help="Mean abs delta threshold for cut detection")
    ap.add_argument("--masked-cut", type=str, default="", help="Planned cuts hidden under a flash, FRAME:LO-HI[,..], e.g. 132:126-138")
    ap.add_argument("--require-bt709", action="store_true", help="Fail unless the video carries BT.709 colour tags")
    ap.add_argument("--new-shot-range", type=str, default="", help="Inclusive replaced frame range, e.g. 96,187")
    ap.add_argument("--source-audio-video", type=Path, default=None, help="Source video to verify bit-exact audio copy")
    ap.add_argument("--expected-audio-sha256", type=str, default=None, help="Expected audio bitstream SHA-256")
    ap.add_argument("--curves-sha256", type=Path, default=None, help="Optional curves.sha256 checksum file to verify")
    ap.add_argument("--image-method", type=str, default="2.5D projected textured mesh, not fully modelled 3D")
    ap.add_argument("--executed", type=str, default="", help="Comma-separated stages executed in this build")
    ap.add_argument("--reused", type=str, default="", help="Comma-separated reused/inherited assets")
    ap.add_argument("--review-out", type=Path, default=None, help="Output path for 4x5 review.jpg contact sheet")
    ap.add_argument("--review-frames", type=str, default="", help="Optional comma-separated 20 frame indices for review sheet")
    ap.add_argument("--out", type=Path, default=None, help="Optional JSON output file path")
    args = ap.parse_args()

    errors = []
    video_path = args.video
    expected_fps = Fraction(args.fps)

    # 1. File SHA-256 + FFprobe stream format & A/V edges
    file_sha256 = hashlib.sha256(video_path.read_bytes()).hexdigest()
    streams_data = _run_json(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-show_streams",
            "-of",
            "json",
            str(video_path),
        ]
    )
    v_stream = next((s for s in streams_data["streams"] if s["codec_type"] == "video"), None)
    a_stream = next((s for s in streams_data["streams"] if s["codec_type"] == "audio"), None)
    if v_stream is None:
        errors.append("missing video stream")
    else:
        actual_sig = (
            v_stream["width"],
            v_stream["height"],
            int(v_stream["nb_read_frames"]),
            Fraction(v_stream["avg_frame_rate"]),
        )
        expected_sig = (args.width, args.height, args.frames, expected_fps)
        if actual_sig != expected_sig:
            errors.append(f"video format mismatch: got {actual_sig}, expected {expected_sig}")

    av_edge_deltas = None
    audio_codec = None
    if a_stream is not None and v_stream is not None:
        audio_codec = a_stream.get("codec_name")
        v_start, v_dur = float(v_stream["start_time"]), float(v_stream["duration"])
        a_start, a_dur = float(a_stream["start_time"]), float(a_stream["duration"])
        av_edge_deltas = [round(a_start - v_start, 6), round((a_start + a_dur) - (v_start + v_dur), 6)]
        if max(abs(a_start - v_start), abs(a_dur - v_dur)) > 0.025:
            errors.append(f"A/V edge mismatch > 25 ms: {av_edge_deltas}")

    # 2. Full error-free FFmpeg decode
    decode_res = sp.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(video_path), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    if decode_res.returncode != 0:
        errors.append(f"ffmpeg decode error: {decode_res.stderr.strip()}")

    # 3. Cadence & PTS audit
    cadence = verify_cadence(video_path, args.frames, expected_fps)
    if not cadence["ok"]:
        errors.append(f"cadence failed: {cadence}")

    # 4. Audio bitstream SHA-256 check
    audio_sha256 = _audio_bitstream_sha256(video_path) if a_stream is not None else None
    audio_verified = None
    if args.source_audio_video is not None and audio_sha256 is not None:
        src_sha = _audio_bitstream_sha256(args.source_audio_video)
        audio_verified = audio_sha256 == src_sha
        if not audio_verified:
            errors.append(f"audio bitstream SHA-256 mismatch vs source ({audio_sha256} != {src_sha})")
    elif args.expected_audio_sha256 is not None and audio_sha256 is not None:
        audio_verified = audio_sha256 == args.expected_audio_sha256
        if not audio_verified:
            errors.append(f"audio bitstream SHA-256 mismatch vs expected ({audio_sha256})")

    # 5. Temporal motion & planned cut detection
    planned_cuts = [int(x) for x in args.planned_cuts.split(",") if x.strip()]
    temporal = analyze_temporal(video_path, float(expected_fps), planned_cuts, args.cut_threshold)
    temporal = resolve_masked_cuts(temporal, [m for m in args.masked_cut.split(",") if m.strip()], args.cut_threshold)
    if args.require_bt709 and v_stream is not None:
        tags = {k: v_stream.get(k) for k in ("color_space", "color_transfer", "color_primaries")}
        if any(v != "bt709" for v in tags.values()):
            errors.append(f"BT.709 colour tags missing or wrong: {tags}")
    if temporal["frames"] != args.frames:
        errors.append(f"OpenCV read {temporal['frames']} frames, expected {args.frames}")
    if temporal["minimum_adjacent_mean_abs_diff_480x270"] <= 0.0:
        errors.append("frozen/duplicate adjacent frame detected (min diff == 0)")
    if temporal["planned_cuts_not_detected"]:
        errors.append(f"planned cuts not detected: {temporal['planned_cuts_not_detected']}")

    # 6. Optional curves.sha256 lock verification
    curves_ok = None
    if args.curves_sha256 is not None:
        chk = sp.run(
            ["sha256sum", "-c", args.curves_sha256.name],
            cwd=str(args.curves_sha256.parent),
            capture_output=True,
            text=True,
        )
        curves_ok = chk.returncode == 0
        if not curves_ok:
            errors.append(f"curves checksum failed: {chk.stdout.strip()} {chk.stderr.strip()}")

    # 7. Optional review contact sheet
    if args.review_out is not None:
        rev_frames = [int(x) for x in args.review_frames.split(",") if x.strip()]
        make_review_sheet(video_path, args.review_out, args.frames, rev_frames or None)

    report = {
        "name": video_path.name,
        "sha256": file_sha256,
        "audio": audio_codec,
        "audio_sha256": audio_sha256,
        "original_aac_bitstream_verified": audio_verified,
        "stream_edge_deltas_seconds": av_edge_deltas,
        "curves_sha256_ok": curves_ok,
        "new_shot_frames_inclusive": [int(x) for x in args.new_shot_range.split(",") if x.strip()] or None,
        "image_method": args.image_method,
        "executed": [s.strip() for s in args.executed.split(",") if s.strip()],
        "reused": [s.strip() for s in args.reused.split(",") if s.strip()],
        "cadence": cadence,
        "temporal": temporal,
        "opencv": cv2.__version__,
        "passed": len(errors) == 0,
        "errors": errors,
    }

    payload = json.dumps(report, indent=2)
    if args.out is not None:
        args.out.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    sys.exit(0 if not errors else 1)


if __name__ == "__main__":
    main()
