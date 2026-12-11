"""Demo: film_export — encode frames to MP4 and verify with ffprobe.

Run:  python3 demo_film_export.py
Out:  film_demo_out/export_demo.mp4 (12 frames, small preset) + report,
      film_demo_out/export_loop_demo.mp4 (12-frame hold loop, checked
      with loopcheck before encoding) + export_loop_report.json,
      film_demo_out/tiktok_hd_120_master.mp4 (60 frames, 120 fps) +
      film_demo_out/tiktok_hd_60_delivery.mp4 (tmix 2:1 downsample)
      + tiktok_hd_report.json,
      film_demo_out/youtube_h264_delivery.mp4 (the export demo
      re-encoded with youtube_export_command) + youtube_report.json
      with the bt709 colour tags ffprobe reads back,
      film_demo_out/render_time_report.json (codefilm render-time
      table + this machine's encode calibration + 15 s @ 30 fps
      estimates for pen-code and three.js),
      film_demo_out/export_doctor_report.json (the export doctor:
      which export tools can run on this machine, per-tool usable
      vs overall ok, unknown-is-not-missing).
"""
import hashlib
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_check import loop_plan, loopcheck
from film_export import (ffprobe_info, frames_to_mp4, mux_audio,
                         verify_loop, verify_output)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "film_demo_out")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    preset = {"width": 270, "height": 480, "fps": 24,
              "vcodec": "libx264", "pix_fmt": "yuv420p", "crf": 20,
              "acodec": "aac", "audio_bitrate": "192k"}
    frames = []
    for i in range(12):
        f = np.zeros((480, 270, 3), dtype=np.uint8)
        f[:, :, 0] = 30 + i * 8
        f[:, :, 1] = 120
        f[:, :, 2] = 200 - i * 6
        f[100 + i * 10:140 + i * 10, 100:170] = (255, 220, 120)
        frames.append(f)
    out = os.path.join(OUT_DIR, "export_demo.mp4")
    frames_to_mp4(frames, out, preset)
    info = ffprobe_info(out)
    print("ffprobe:", info)
    report = verify_output(out, preset, expect_audio=False,
                           min_duration_s=0.4)
    print("verify:", report["ok"], report["checks"])
    assert report["ok"], report
    print("wrote", out)

    # --- loop demo: a hold loop that closes pixel-exactly ---------------
    # A bar slides out and back, then the film holds on frame 0 for the
    # last 2 frames (the lockup). The encode refuses a broken loop.
    plan = loop_plan("hold", 0.5, fps=24, hold_frames=2)
    loop_frames = []
    for x in [0, 10, 20, 30, 40, 50, 40, 30, 20, 10, 0, 0]:
        f = np.zeros((480, 270, 3), dtype=np.uint8)
        f[:, :, 0] = 30
        f[:, :, 1] = 120
        f[:, :, 2] = 200
        f[200:280, 100 + x:140 + x] = (255, 220, 120)
        loop_frames.append(f)
    check = verify_loop(loop_frames, plan)
    print("loopcheck (hold):", check)
    assert check["pass"], check
    # A cycle loop: one whole sine pulse over 12 frames, seam as smooth
    # as any other instant.
    cycle_plan = loop_plan("cycle", 0.5, fps=24, periods_frames=(12,))
    cycle_frames = []
    for i in range(12):
        v = int(round(128 + 100 * math.sin(2.0 * math.pi * i / 12)))
        cycle_frames.append(np.full((480, 270, 3), v, dtype=np.uint8))
    cycle_check = loopcheck(cycle_frames, cycle_plan)
    print("loopcheck (cycle):", cycle_check)
    assert cycle_check["pass"], cycle_check
    loop_out = os.path.join(OUT_DIR, "export_loop_demo.mp4")
    frames_to_mp4(loop_frames, loop_out, preset, loop=plan)
    loop_info = ffprobe_info(loop_out)
    loop_report = verify_output(loop_out, preset, expect_audio=False,
                                min_duration_s=0.4)
    assert loop_report["ok"], loop_report
    with open(loop_out, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    report_path = os.path.join(OUT_DIR, "export_loop_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump({"hold_loop": check, "cycle_loop": cycle_check,
                   "loop_plan": plan, "cycle_plan": cycle_plan,
                   "mp4_sha256": sha, "ffprobe": loop_info,
                   "verify": loop_report["checks"]},
                  fh, indent=2, sort_keys=True)
    print("wrote", loop_out, sha)
    print("wrote", report_path)

    # --- TikTok HD two-master delivery (lyricsenrai model) -----------
    # A 120 fps archive master, then the tmix 2:1 downsample to a
    # 60 fps delivery, verified against the delivery spec.
    import subprocess

    from film_export import (TIKTOK_HD_120, TIKTOK_HD_60,
                             tiktok_hd_downsample_command,
                             tiktok_hd_plan, verify_tiktok_hd)
    plan = tiktok_hd_plan(0.5)
    master_frames = []
    for i in range(60):
        f = np.zeros((1920, 1080, 3), dtype=np.uint8)
        f[:, :, 0] = 30 + i * 2
        f[:, :, 1] = 120
        f[:, :, 2] = 200 - i
        f[400 + i * 12:480 + i * 12, 300:500] = (255, 220, 120)
        master_frames.append(f)
    master_out = os.path.join(OUT_DIR, "tiktok_hd_120_master.mp4")
    frames_to_mp4(master_frames, master_out, TIKTOK_HD_120)
    master_info = ffprobe_info(master_out)
    print("tiktok master:", master_info["fps"], "fps",
          master_info["width"], "x", master_info["height"])
    assert master_info["fps"] == 120.0, master_info
    delivery_out = os.path.join(OUT_DIR, "tiktok_hd_60_delivery.mp4")
    cmd = tiktok_hd_downsample_command(master_out, delivery_out)
    proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE)
    assert proc.returncode == 0, proc.stderr.decode(
        "utf-8", "replace")[-2000:]
    delivery_info = ffprobe_info(delivery_out)
    check = verify_tiktok_hd(delivery_out, min_duration_s=0.4)
    print("tiktok delivery:", check["ok"], check["checks"])
    assert check["ok"], check
    with open(delivery_out, "rb") as fh:
        delivery_sha = hashlib.sha256(fh.read()).hexdigest()
    with open(master_out, "rb") as fh:
        master_sha = hashlib.sha256(fh.read()).hexdigest()
    tiktok_report_path = os.path.join(OUT_DIR, "tiktok_hd_report.json")
    with open(tiktok_report_path, "w", encoding="utf-8") as fh:
        json.dump({"plan": plan,
                   "master_sha256": master_sha,
                   "delivery_sha256": delivery_sha,
                   "master_ffprobe": master_info,
                   "delivery_ffprobe": delivery_info,
                   "verify": check["checks"]},
                  fh, indent=2, sort_keys=True)
    print("wrote", master_out, master_sha)
    print("wrote", delivery_out, delivery_sha)
    print("wrote", tiktok_report_path)

    # --- YouTube export: colour tags must land in ffprobe ------------
    # youtube_export_command re-encodes the export demo; the
    # -x264-params colour write is what makes ffprobe report bt709
    # primaries/transfer (ffmpeg 8.1.2 drops the plain flags).
    from film_export import youtube_export_command
    yt_out = os.path.join(OUT_DIR, "youtube_h264_delivery.mp4")
    yt_cmd = youtube_export_command(out, yt_out, codec="h264")
    yt_proc = subprocess.run(yt_cmd, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE)
    assert yt_proc.returncode == 0, yt_proc.stderr.decode(
        "utf-8", "replace")[-2000:]
    yt_info = ffprobe_info(yt_out)
    yt_checks = {"color_primaries_bt709":
                 yt_info["color_primaries"] == "bt709",
                 "color_transfer_bt709":
                 yt_info["color_transfer"] == "bt709",
                 "color_space_bt709":
                 yt_info["color_space"] == "bt709",
                 "video_codec_h264":
                 yt_info["video_codec"] == "h264"}
    print("youtube delivery:", yt_checks)
    assert all(yt_checks.values()), yt_info
    with open(yt_out, "rb") as fh:
        yt_sha = hashlib.sha256(fh.read()).hexdigest()
    yt_report_path = os.path.join(OUT_DIR, "youtube_report.json")
    with open(yt_report_path, "w", encoding="utf-8") as fh:
        json.dump({"command": yt_cmd, "sha256": yt_sha,
                   "ffprobe": yt_info, "checks": yt_checks},
                  fh, indent=2, sort_keys=True)
    print("wrote", yt_out, yt_sha)
    print("wrote", yt_report_path)

    # --- Render-time estimate + calibration (codefilm model) -----------
    # Calibrate at 540x960 (quarter pixels of 1080x1920): the pixel-scale
    # extrapolation is honest near the target size, while a tiny frame
    # inflates it with fixed encode overhead.
    from film_export import (RENDER_TIME_TABLE, calibrate_render_time,
                             render_time_estimate)
    cal = calibrate_render_time(frames=8, width=540, height=960, fps=24)
    est_pen = render_time_estimate(15.0, fps=30, renderer="pen-code")
    est_three = render_time_estimate(15.0, fps=30, renderer="threejs")
    print("calibration (encode only):",
          round(cal["measured_s_per_frame"], 4), "s/frame at 540x960;",
          round(cal["at_1080x1920_s_per_frame"], 4),
          "s/frame scaled to 1080x1920")
    print("15 s @ 30 fps pen-code:", est_pen["total_s"], "s")
    print("15 s @ 30 fps three.js:", est_three["total_s"], "s")
    render_report_path = os.path.join(OUT_DIR, "render_time_report.json")
    with open(render_report_path, "w", encoding="utf-8") as fh:
        json.dump({"table": {k: {"s_per_frame": list(v["s_per_frame"]),
                                 "source": v["source"]}
                            for k, v in RENDER_TIME_TABLE.items()},
                   "calibration": cal,
                   "estimate_15s_30fps_pen_code": est_pen,
                   "estimate_15s_30fps_threejs": est_three},
                  fh, indent=2, sort_keys=True)
    print("wrote", render_report_path)

    # --- Mux audio over the silent export demo (audit 2026-12-08) -----
    # mux_audio was public API with no caller: the demo's own silent
    # mp4 + its own wav, video stream copied, audio lands as AAC.
    mux_out = os.path.join(OUT_DIR, "mux_audio_demo.mp4")
    mux_audio(out, os.path.join(OUT_DIR, "audio_demo.wav"), mux_out)
    mux_info = ffprobe_info(mux_out)
    print("muxed:", mux_info["video_codec"],
          "+ audio:", mux_info["audio_codec"],
          "has_audio:", mux_info["has_audio"])
    assert mux_info["has_audio"] is True
    assert mux_info["video_codec"] == info["video_codec"]
    with open(mux_out, "rb") as fh:
        mux_sha = hashlib.sha256(fh.read()).hexdigest()
    mux_report_path = os.path.join(OUT_DIR, "mux_audio_report.json")
    with open(mux_report_path, "w", encoding="utf-8") as fh:
        json.dump({"video": "export_demo.mp4",
                   "audio": "audio_demo.wav",
                   "sha256": mux_sha,
                   "ffprobe_before": info,
                   "ffprobe_after": mux_info},
                  fh, indent=2, sort_keys=True)
    print("wrote", mux_out, mux_sha)
    print("wrote", mux_report_path)

    # --- Export doctor: which export tools can run here ---------------
    # The doctor probes this machine (ffmpeg/ffprobe versions, the
    # encoders and filters the export path actually shells to, the
    # local film apps) and reports per-tool usable vs overall ok.
    # On this machine every tool must be usable — ffmpeg 8.1.2 with
    # libx264/libx265/aac + loudnorm/tmix/select/unsharp.
    from film_export import (export_doctor_check, export_doctor_plan,
                             export_doctor_report, export_doctor_text)
    doctor_plan = export_doctor_plan()
    doctor_check = export_doctor_check(doctor_plan)
    doctor_report = export_doctor_report(doctor_plan, doctor_check)
    print(export_doctor_text(doctor_report))
    assert doctor_report["ok"], doctor_report
    doctor_report_path = os.path.join(OUT_DIR, "export_doctor_report.json")
    with open(doctor_report_path, "w", encoding="utf-8") as fh:
        json.dump(doctor_report, fh, indent=2, sort_keys=True)
    print("wrote", doctor_report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
