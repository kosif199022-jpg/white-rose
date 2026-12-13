"""Living Pen — film_export: ffmpeg export and ffprobe verification.

Delivery formats (free tools only — ffmpeg + ffprobe):

- ``VERTICAL_9_16`` — 1080x1920, 24 fps, H.264 yuv420p + AAC, faststart
  (the reel / Shorts format).
- ``WIDESCREEN_16_9`` — 1920x1080, 24 fps, same codecs.

Frames are piped to ffmpeg as raw RGB video (no intermediate image
files needed), audio is muxed in a second pass when given, and the
result is verified with ``ffprobe``: resolution, fps, duration,
codecs and audio presence are read back from the file itself — the
export is only reported as done when ffprobe confirms it.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import time

import numpy as np

__all__ = [
    "VERTICAL_9_16",
    "WIDESCREEN_16_9",
    "export_preset",
    "frames_to_mp4",
    "mux_audio",
    "ffprobe_info",
    "verify_output",
    "ffmpeg_available",
    # YouTube delivery + one-piece-many-formats + loudness
    # (open-video-edit-skills / video-talkcraft studies).
    "YOUTUBE_H264",
    "YOUTUBE_H265",
    "ONE_PIECE_MANY_FORMATS",
    "MASTER_LUFS",
    "QUIET_MIX_LUFS",
    "NARRATION_LUFS",
    "LOUDNORM_TP",
    "LOUDNORM_LRA",
    "youtube_export_command",
    "reframe_plan",
    "loudnorm_measure_filter",
    "loudnorm_apply_filter",
    "delivery_loudnorm_command",
    # TikTok HD two-master delivery (enraidev/lyricsenrai study):
    # a 120 fps archive master downsampled to a 60 fps delivery.
    "TIKTOK_HD_120",
    "TIKTOK_HD_60",
    "TIKTOK_HD_MAX_SIZE_BYTES",
    "TIKTOK_HD_DOWNSAMPLE_FILTER",
    "tiktok_hd_plan",
    "tiktok_hd_downsample_command",
    "verify_tiktok_hd",
    # RTL captions (alfaris/full-production-studio arabic-captions):
    # burn the shaped visual string, never the raw logical text.
    "rtl_drawtext_filter",
    # Loop verification (motion-launch-videos loopcheck model):
    # a looping reel is checked before it is encoded.
    "verify_loop",
    # Render-time estimate + calibration (codefilm-skill study):
    # say how long a render will take before it starts.
    "RENDER_TIME_TABLE",
    "render_time_estimate",
    "calibrate_render_time",
    # Export doctor (kajisho5/ffmpeg-skill study): which export tools
    # can actually run on this machine, and why not when they cannot.
    "EXPORT_DOCTOR_ENCODERS",
    "EXPORT_DOCTOR_FILTERS",
    "EXPORT_DOCTOR_APPS",
    "EXPORT_DOCTOR_TOOLS",
    "export_doctor_plan",
    "export_doctor_probe",
    "export_doctor_check",
    "export_doctor_report",
    "export_doctor_text",
]

VERTICAL_9_16 = {"width": 1080, "height": 1920, "fps": 24,
                 "vcodec": "libx264", "pix_fmt": "yuv420p",
                 "crf": 20, "acodec": "aac", "audio_bitrate": "192k"}
WIDESCREEN_16_9 = {"width": 1920, "height": 1080, "fps": 24,
                   "vcodec": "libx264", "pix_fmt": "yuv420p",
                   "crf": 20, "acodec": "aac", "audio_bitrate": "192k"}
_PRESETS = {"9:16": VERTICAL_9_16, "16:9": WIDESCREEN_16_9,
            "vertical": VERTICAL_9_16, "widescreen": WIDESCREEN_16_9}


# ---------------------------------------------------------------------------
# YouTube delivery, one-piece-many-formats, loudness.
#
# YouTube export (open-video-edit-skills study): H.264 at 50 Mb/s or
# H.265 at 30 Mb/s, Rec.709-A colour, AAC 320 kb/s at 48 kHz.
# One master, many formats: 9:16 / 1:1 / 4:5 / 16:9 from the same
# piece, scaled to fit — never cropped.
# Loudness: -14 LUFS master (the -14 family, 11th confirmation);
# -18 LUFS is the quiet-mix variant (music under voice); the
# narration-film delivery number -15 LUFS is kept as a named variant.
# ---------------------------------------------------------------------------

# YouTube export presets (Rec.709-A colour tags on both).
YOUTUBE_H264 = {"width": 1920, "height": 1080, "fps": 30,
                "vcodec": "libx264", "pix_fmt": "yuv420p",
                "bitrate": "50M", "color_tag": "Rec.709-A",
                "color_primaries": "bt709", "color_trc": "bt709",
                "colorspace": "bt709", "acodec": "aac",
                "audio_bitrate": "320k", "audio_rate": 48000}
YOUTUBE_H265 = {"width": 1920, "height": 1080, "fps": 30,
                "vcodec": "libx265", "pix_fmt": "yuv420p",
                "bitrate": "30M", "color_tag": "Rec.709-A",
                "color_primaries": "bt709", "color_trc": "bt709",
                "colorspace": "bt709", "acodec": "aac",
                "audio_bitrate": "320k", "audio_rate": 48000}
_PRESETS["youtube"] = YOUTUBE_H264
_PRESETS["youtube-h264"] = YOUTUBE_H264
_PRESETS["youtube-h265"] = YOUTUBE_H265

# One piece, many formats — every format the master is delivered in.
ONE_PIECE_MANY_FORMATS = ("9:16", "1:1", "4:5", "16:9")
_FORMAT_CANVAS = {"9:16": (1080, 1920), "1:1": (1080, 1080),
                  "4:5": (1080, 1350), "16:9": (1920, 1080)}

# Loudness targets (LUFS): master -14, quiet mix -18, narration -15.
MASTER_LUFS = -14.0
QUIET_MIX_LUFS = -18.0
NARRATION_LUFS = -15.0
LOUDNORM_TP = -1.5
LOUDNORM_LRA = 11.0


def _encoder_colour_args(vcodec, preset):
    """Encoder-side colour tags for libx264/libx265 (does not run).

    ffmpeg 8.1.2 drops ``-color_primaries``/``-color_trc`` from the
    x264/x265 VUI (verified live 2026-12-08: only ``-colorspace``
    lands in ffprobe for both encoders), so the colour is also
    written through the encoder's own params option, which ffprobe
    then reports as bt709. Returns the extra ffmpeg argument list
    (empty for other encoders or colourless presets).
    """
    flag = {"libx264": "-x264-params",
            "libx265": "-x265-params"}.get(vcodec)
    if flag is None:
        return []
    # A libx264 preset may carry base encoder params (TikTok HD 60:
    # aq-mode/deblock/psy-rd) — they go first, then the colour parts,
    # in one colon-joined value, exactly as the old inline code built
    # it in _ffmpeg_video_cmd and tiktok_hd_downsample_command.
    parts = ([preset["x264_params"]]
             if vcodec == "libx264" and "x264_params" in preset else [])
    if "color_primaries" in preset:
        parts.append("colorprim=" + preset["color_primaries"])
    if "color_trc" in preset:
        parts.append("transfer=" + preset["color_trc"])
    if "colorspace" in preset:
        parts.append("colormatrix=" + preset["colorspace"])
    if not parts:
        return []
    return [flag, ":".join(parts)]


def youtube_export_command(input_path, output_path, codec="h264",
                           audio_path=None):
    """ffmpeg command for a YouTube export (does not run it).

    ``codec`` is ``"h264"`` (50 Mb/s) or ``"h265"`` (30 Mb/s); both
    carry Rec.709-A colour tags and AAC 320 kb/s at 48 kHz. Returns
    the argument list.
    """
    preset = YOUTUBE_H264 if codec == "h264" else None
    if preset is None and codec == "h265":
        preset = YOUTUBE_H265
    if preset is None:
        raise ValueError("codec must be 'h264' or 'h265'")
    cmd = ["ffmpeg", "-y", "-i", str(input_path)]
    if audio_path:
        cmd += ["-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0"]
    cmd += ["-c:v", preset["vcodec"], "-b:v", preset["bitrate"],
            "-threads", "1",
            "-pix_fmt", preset["pix_fmt"],
            "-color_primaries", preset["color_primaries"],
            "-color_trc", preset["color_trc"],
            "-colorspace", preset["colorspace"]]
    # ffmpeg 8.1.2 drops -color_primaries/-color_trc from the
    # x264/x265 VUI (verified live 2026-12-08) — write the colour
    # through the encoder params too, or the export lands with
    # color_primaries/color_transfer unset in ffprobe.
    cmd += _encoder_colour_args(preset["vcodec"], preset)
    cmd += ["-r", str(preset["fps"])]
    if audio_path:
        cmd += ["-c:a", preset["acodec"], "-b:a",
                preset["audio_bitrate"], "-ar",
                str(preset["audio_rate"])]
    cmd += ["-movflags", "+faststart", str(output_path)]
    return cmd


def reframe_plan(master_w, master_h):
    """One-piece-many-formats reframe plan: scale to fit, never crop.

    For each of 9:16 / 1:1 / 4:5 / 16:9, returns ``{"canvas",
    "content", "pad", "scale"}`` — the target canvas size, the
    content size after scaling the master to fit inside it, the
    (pad_x, pad_y) centring offsets, and the scale factor (<= 1, the
    master is never upscaled). The full master frame always fits;
    the leftover space is padding, never a crop.
    """
    mw, mh = int(master_w), int(master_h)
    if mw <= 0 or mh <= 0:
        raise ValueError("master size must be positive")
    plan = {}
    for name in ONE_PIECE_MANY_FORMATS:
        cw, ch = _FORMAT_CANVAS[name]
        scale = min(cw / mw, ch / mh, 1.0)
        # Even dimensions (H.264 yuv420p needs them).
        content_w = int(mw * scale) // 2 * 2
        content_h = int(mh * scale) // 2 * 2
        plan[name] = {"canvas": (cw, ch),
                      "content": (content_w, content_h),
                      "pad": ((cw - content_w) // 2,
                              (ch - content_h) // 2),
                      "scale": round(scale, 6)}
    return plan


def _drawtext_escape(value):
    """Escape a drawtext value for an ffmpeg filter argument: the
    filter parser splits on ``:`` and ``'``, ``\\`` escapes, and
    ``%`` starts an expansion."""
    return (str(value).replace("\\", "\\\\").replace("'", "\\'")
            .replace(":", "\\:").replace("%", "\\%"))


def rtl_drawtext_filter(text, fontfile=None, fontsize=60,
                        x="(w-text_w)/2", y="h*0.62",
                        fontcolor="white", borderw=2,
                        bordercolor="black"):
    """ffmpeg drawtext filter string for one caption line (does not
    run it). The text is passed through
    :func:`film_typography.rtl_caption_ffmpeg_text` first, so an
    Arabic line is burned as shaped visual text — the fix for the
    ffmpeg default-caption bug (raw logical text renders
    disconnected and reversed, a Latin term jumps to the end and
    the question mark lands mid-sentence). Latin-only lines pass
    through unchanged. ``fontfile`` is required for Arabic: without
    a font that carries the presentation forms, the shaped text
    has nothing to draw with."""
    from film_typography import rtl_caption_ffmpeg_text
    safe = rtl_caption_ffmpeg_text(text)
    parts = ["drawtext=text='%s'" % _drawtext_escape(safe),
             "fontsize=%d" % int(fontsize),
             "x=%s" % _drawtext_escape(x),
             "y=%s" % _drawtext_escape(y),
             "fontcolor=%s" % _drawtext_escape(fontcolor),
             "borderw=%d" % int(borderw),
             "bordercolor=%s" % _drawtext_escape(bordercolor)]
    if fontfile is not None:
        parts.insert(1, "fontfile='%s'" % _drawtext_escape(fontfile))
    return ":".join(parts)


def loudnorm_measure_filter(target_lufs=MASTER_LUFS):
    """First pass of two-pass loudnorm: the measure filter string.

    ``loudnorm=I=<target>:TP=-1.5:LRA=11:print_format=json`` — the
    measure pass prints the measured values; the apply pass uses
    them. One pass is dynamic mode and crushes SFX transients, so
    delivery always uses two passes.
    """
    return ("loudnorm=I=%.1f:TP=%.1f:LRA=%.1f:print_format=json"
            % (float(target_lufs), LOUDNORM_TP, LOUDNORM_LRA))


def loudnorm_apply_filter(measured, target_lufs=MASTER_LUFS):
    """Second pass of two-pass loudnorm: the linear apply filter.

    ``measured`` is the dict from the measure pass (``measured_I``,
    ``measured_TP``, ``measured_LRA``, ``measured_thresh``,
    ``offset``). Returns the filter string with ``linear=true``.
    """
    for key in ("measured_I", "measured_TP", "measured_LRA",
                "measured_thresh", "offset"):
        if key not in measured:
            raise ValueError("measured loudnorm is missing %r" % key)
    return ("loudnorm=I=%.1f:TP=%.1f:LRA=%.1f"
            ":measured_I=%.2f:measured_TP=%.2f:measured_LRA=%.2f"
            ":measured_thresh=%.2f:offset=%.2f:linear=true"
            % (float(target_lufs), LOUDNORM_TP, LOUDNORM_LRA,
               float(measured["measured_I"]),
               float(measured["measured_TP"]),
               float(measured["measured_LRA"]),
               float(measured["measured_thresh"]),
               float(measured["offset"])))


def delivery_loudnorm_command(input_path, output_path, measured,
                              target_lufs=MASTER_LUFS):
    """ffmpeg command for the delivery loudnorm pass (does not run it).

    Applies the two-pass loudnorm filter and resamples to 48 kHz
    (loudnorm upsamples internally to 192 kHz, so without ``-ar``
    96 kHz leaks into the AAC).
    """
    filt = loudnorm_apply_filter(measured, target_lufs)
    return ["ffmpeg", "-y", "-i", str(input_path),
            "-af", filt, "-ar", "48000",
            "-c:a", "aac", "-b:a", "192k", str(output_path)]


# ---------------------------------------------------------------------------
# TikTok HD delivery (enraidev/lyricsenrai study, MIT): two masters.
#
# Archive master ``*_120fps_fhd.mp4``: 1080x1920 at 120 fps, CRF 14,
# AAC 320 kb/s. Delivery ``*_TIKTOK_HD_60FPS.mp4``: the same frames
# downsampled 120 -> 60 fps with a 2:1 weighted shutter blend
# (tmix), micro-sharpened, H.264 High Profile Level 4.2, preset
# slow, CRF 15, capped at 15 Mb/s (24 Mb/s buffer), GOP 120,
# bt709 colour, AAC-LC 256 kb/s at 48 kHz stereo, faststart, and
# under the 72 MB Android wall. No paid service, ffmpeg only.
# ---------------------------------------------------------------------------

TIKTOK_HD_MAX_SIZE_BYTES = 72 * 1024 * 1024
TIKTOK_HD_120 = {"width": 1080, "height": 1920, "fps": 120,
                 "vcodec": "libx264", "pix_fmt": "yuv420p",
                 "crf": 14, "acodec": "aac", "audio_bitrate": "320k",
                 "audio_rate": 48000,
                 "color_primaries": "bt709", "color_trc": "bt709",
                 "colorspace": "bt709", "color_range": "tv",
                 "encoder_preset": "slow"}
TIKTOK_HD_60 = {"width": 1080, "height": 1920, "fps": 60,
                "vcodec": "libx264", "pix_fmt": "yuv420p",
                "crf": 15, "acodec": "aac", "audio_bitrate": "256k",
                "audio_rate": 48000, "audio_channels": 2,
                "profile": "high", "level": "4.2",
                "encoder_preset": "slow",
                "maxrate": "15M", "bufsize": "24M",
                "gop": 120, "keyint_min": 120, "sc_threshold": 0,
                "bf": 2,
                "x264_params": ("aq-mode=3:aq-strength=1.1:"
                                "deblock=-1,-1:psy-rd=1.05,0.10"),
                "video_filter": "unsharp=3:3:0.32:3:3:0.0",
                "color_primaries": "bt709", "color_trc": "bt709",
                "colorspace": "bt709", "color_range": "tv"}
_PRESETS["tiktok-hd-120"] = TIKTOK_HD_120
_PRESETS["tiktok-hd-60"] = TIKTOK_HD_60

# 120 -> 60 fps shutter blend: tmix blends each frame pair 2:1,
# select keeps every second frame, unsharp micro-sharpens.
TIKTOK_HD_DOWNSAMPLE_FILTER = (
    "tmix=frames=2:weights='2 1',select='not(mod(n,2))',"
    "unsharp=3:3:0.32:3:3:0.0")


def tiktok_hd_plan(duration_s=None):
    """Two-master TikTok HD delivery plan (JSON-able).

    ``{"archive", "delivery", "downsample_filter",
    "max_size_bytes", "archive_suffix", "delivery_suffix"}`` — the
    archive is the 120 fps master, the delivery is the 60 fps
    downsample, and the delivery must stay under 72 MB. With
    ``duration_s`` the plan also carries the delivery bitrate
    budget in Mb/s implied by the 72 MB wall.
    """
    plan = {"archive": dict(TIKTOK_HD_120),
            "delivery": dict(TIKTOK_HD_60),
            "downsample_filter": TIKTOK_HD_DOWNSAMPLE_FILTER,
            "max_size_bytes": TIKTOK_HD_MAX_SIZE_BYTES,
            "archive_suffix": "_120fps_fhd.mp4",
            "delivery_suffix": "_TIKTOK_HD_60FPS.mp4"}
    if duration_s is not None:
        if float(duration_s) <= 0:
            raise ValueError("duration_s must be positive")
        plan["duration_s"] = float(duration_s)
        plan["delivery_budget_mbps"] = round(
            TIKTOK_HD_MAX_SIZE_BYTES * 8 / float(duration_s)
            / 1_000_000, 3)
    return plan


def tiktok_hd_downsample_command(master_path, output_path,
                                 audio_path=None):
    """ffmpeg command: 120 fps archive master -> 60 fps TikTok HD.

    Applies the 2:1 tmix shutter blend, drops every second frame,
    micro-sharpens, and encodes H.264 High at Level 4.2, preset
    slow, CRF 15, maxrate 15M / bufsize 24M, GOP 120, bt709,
    AAC-LC 256 kb/s 48 kHz stereo, faststart, metadata stripped.
    Does not run it. Single-threaded, like every other export in
    this module, so the encode is byte-stable.
    """
    cmd = ["ffmpeg", "-y", "-i", str(master_path)]
    if audio_path:
        cmd += ["-i", str(audio_path)]
    cmd += ["-vf", TIKTOK_HD_DOWNSAMPLE_FILTER,
            "-r", "60", "-vsync", "cfr",
            "-c:v", "libx264", "-threads", "1",
            "-profile:v", "high", "-level", "4.2",
            "-preset", "slow", "-crf", "15",
            "-maxrate", "15M", "-bufsize", "24M",
            "-g", "120", "-keyint_min", "120",
            "-sc_threshold", "0", "-bf", "2"]
    # Colour (and the aq-mode/deblock/psy-rd base) through
    # x264-params via the shared helper: ffmpeg 8.1.2 drops
    # -color_primaries/-color_trc from x264's VUI (only
    # -colorspace/-color_range land), so without this the delivery
    # fails verify_tiktok_hd's colour check.
    cmd += _encoder_colour_args("libx264", TIKTOK_HD_60)
    cmd += ["-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", "-color_range", "tv"]
    if audio_path:
        cmd += ["-map", "0:v:0", "-map", "1:a:0",
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                "-ac", "2"]
    cmd += ["-movflags", "+faststart", "-map_metadata", "-1",
            "-fflags", "+bitexact", "-brand", "isom",
            str(output_path)]
    return cmd


def _faststart_ok(path):
    """True when the moov atom sits before the mdat atom."""
    with open(path, "rb") as fh:
        head = fh.read(8 * 1024 * 1024)
    moov = head.find(b"moov")
    mdat = head.find(b"mdat")
    return moov != -1 and (mdat == -1 or moov < mdat)


def verify_tiktok_hd(path, expect_audio=False, min_duration_s=0.0):
    """Verify a file against the TikTok HD 60 fps delivery spec.

    Returns ``{"ok", "checks", "info"}`` with one named boolean
    per rule: 1080x1920, 60 fps, H.264 High at Level <= 4.2, bt709
    colour, AAC 48 kHz stereo when audio is expected, under the
    72 MB wall, and moov before mdat (faststart).
    """
    info = ffprobe_info(path)
    checks = {
        "exists": os.path.exists(path),
        "resolution": (info["width"] == 1080
                       and info["height"] == 1920),
        "fps": (info["fps"] is not None
                and abs(info["fps"] - 60.0) < 0.5),
        "video_codec": info["video_codec"] == "h264",
        "profile": info["profile"] == "High",
        "level": (info["level"] is not None
                  and info["level"] <= 42),
        "color": (info["color_primaries"] == "bt709"
                  and info["color_transfer"] == "bt709"
                  and info["color_space"] == "bt709"),
        "audio_present": (info["has_audio"] if expect_audio else True),
        "audio_codec": (info["audio_codec"] == "aac"
                        if expect_audio else True),
        "audio_rate": (info["sample_rate_hz"] == 48000
                       if expect_audio else True),
        "audio_channels": (info["channels"] == 2
                           if expect_audio else True),
        "size_under_72mb": (info["size_bytes"] is not None
                            and info["size_bytes"]
                            < TIKTOK_HD_MAX_SIZE_BYTES),
        "faststart": _faststart_ok(path),
        "duration": (info["duration_s"] is not None
                     and info["duration_s"] >= min_duration_s),
    }
    return {"ok": all(checks.values()), "checks": checks, "info": info}


def ffmpeg_available():
    """True when ffmpeg and ffprobe are on PATH."""
    import shutil
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def export_preset(name="9:16"):
    """A copy of a named preset dict (``9:16`` or ``16:9``)."""
    if name not in _PRESETS:
        raise ValueError(f"unknown preset: {name!r}")
    return dict(_PRESETS[name])


def _ffmpeg_video_cmd(output_path, preset, audio_path=None):
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{preset['width']}x{preset['height']}",
           "-r", str(preset["fps"]), "-i", "-"]
    if audio_path:
        cmd += ["-i", str(audio_path)]
    cmd += ["-map", "0:v:0"]
    if audio_path:
        cmd += ["-map", "1:a:0"]
    if "video_filter" in preset:
        cmd += ["-vf", preset["video_filter"]]
    # "-threads 1": libx264/libx265 threaded lookahead and rate
    # control vary with thread scheduling on a shared-CPU machine,
    # so a multi-threaded encode of identical frames can land on
    # different bytes run to run (caught in film_pipeline.py
    # 2026-12-07: the turntable double-render hash failed about
    # 1 time in 3 while every frame hash stayed identical). One
    # thread makes identical frames land on identical bytes.
    cmd += ["-c:v", preset["vcodec"], "-threads", "1",
            "-pix_fmt", preset["pix_fmt"]]
    if "profile" in preset:
        cmd += ["-profile:v", preset["profile"]]
    if "level" in preset:
        cmd += ["-level", str(preset["level"])]
    if "encoder_preset" in preset:
        cmd += ["-preset", preset["encoder_preset"]]
    if "maxrate" in preset:
        cmd += ["-maxrate", str(preset["maxrate"])]
    if "bufsize" in preset:
        cmd += ["-bufsize", str(preset["bufsize"])]
    if "gop" in preset:
        cmd += ["-g", str(preset["gop"])]
    if "keyint_min" in preset:
        cmd += ["-keyint_min", str(preset["keyint_min"])]
    if "sc_threshold" in preset:
        cmd += ["-sc_threshold", str(preset["sc_threshold"])]
    if "bf" in preset:
        cmd += ["-bf", str(preset["bf"])]
    # Encoder-side colour tags (and any x264 base params) via the
    # one shared helper — ffmpeg 8.1.2 drops -color_primaries/
    # -color_trc from the x264/x265 VUI, so the colour is also
    # written through the encoder params (see _encoder_colour_args).
    cmd += _encoder_colour_args(preset.get("vcodec"), preset)
    for key, flag in (("color_primaries", "-color_primaries"),
                      ("color_trc", "-color_trc"),
                      ("colorspace", "-colorspace"),
                      ("color_range", "-color_range")):
        if key in preset:
            cmd += [flag, preset[key]]
    if "bitrate" in preset:  # YouTube presets: fixed bitrate, no CRF
        cmd += ["-b:v", preset["bitrate"]]
    else:
        cmd += ["-crf", str(preset["crf"])]
    cmd += ["-r", str(preset["fps"])]
    if audio_path:
        cmd += ["-c:a", preset["acodec"], "-b:a",
                preset["audio_bitrate"], "-shortest"]
        if "audio_rate" in preset:
            cmd += ["-ar", str(preset["audio_rate"])]
        if "audio_channels" in preset:
            cmd += ["-ac", str(preset["audio_channels"])]
    cmd += ["-movflags", "+faststart", str(output_path)]
    return cmd


def verify_loop(frames, plan):
    """Check a loop's frames against its plan before export.

    Thin wrapper over :func:`film_check.loopcheck` (imported lazily
    so the export module stays importable on its own). Returns the
    loopcheck report dict unchanged.
    """
    from film_check import loopcheck

    return loopcheck(list(frames), plan)


def frames_to_mp4(frames, output_path, preset=None, audio_path=None,
                  loop=None):
    """Encode an iterable of RGB uint8 frames to MP4 via ffmpeg.

    Frames are streamed to ffmpeg's stdin as raw RGB; no image files
    are written. Each frame must match the preset size. When ``loop``
    is a :func:`film_check.loop_plan` dict, the frames are checked
    with :func:`verify_loop` first and the encode is refused
    (``ValueError``) when the loop does not close — a looping reel
    that jumps at the seam is never exported. Returns the output
    path. Raises ``RuntimeError`` if ffmpeg fails.
    """
    if loop is not None:
        frames = list(frames)
        report = verify_loop(frames, loop)
        if not report["pass"]:
            raise ValueError("loop check failed: "
                             + "; ".join(report["failures"]))
    preset = dict(preset or VERTICAL_9_16)
    w, h = preset["width"], preset["height"]
    cmd = _ffmpeg_video_cmd(output_path, preset, audio_path)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    count = 0
    try:
        for f in frames:
            arr = np.asarray(f)
            if arr.shape != (h, w, 3):
                raise ValueError(
                    f"frame {count} has shape {arr.shape}, "
                    f"expected {(h, w, 3)}")
            proc.stdin.write(np.ascontiguousarray(arr, dtype=np.uint8)
                             .tobytes())
            count += 1
    except BrokenPipeError:
        pass
    finally:
        proc.stdin.close()
    err = proc.stderr.read()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(
            "ffmpeg failed: " + err.decode("utf-8", "replace")[-2000:])
    if count == 0:
        raise ValueError("no frames to export")
    return str(output_path)


def mux_audio(video_path, audio_path, output_path):
    """Mux an audio file over an existing video (video stream copied)."""
    from film_audio import ffmpeg_mux_command

    cmd = ffmpeg_mux_command(video_path, audio_path, output_path)
    proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE)
    if proc.returncode != 0:
        raise RuntimeError(
            "ffmpeg mux failed: "
            + proc.stderr.decode("utf-8", "replace")[-2000:])
    return str(output_path)


def ffprobe_info(path):
    """Read a media file's facts back with ffprobe (JSON).

    Returns ``{"width", "height", "fps", "duration_s", "video_codec",
    "audio_codec", "has_audio", "size_bytes", "color_space",
    "color_primaries", "color_transfer", "sample_rate_hz",
    "channels", "bitrate_kbps", "video_duration_s",
    "audio_duration_s", "stream_count", "profile", "level"}`` -- the probe-first facts
    an edit must decide from (kajisho5/ffmpeg-skill model, MIT):
    the measured duration, frame size and rate, colour, and the
    audio layout (codec, sample rate, channels), plus each stream's
    own duration so a short audio track cannot hide behind the
    container duration. Raises ``RuntimeError`` when ffprobe cannot
    read the file.
    """
    cmd = ["ffprobe", "-v", "quiet", "-print_format", "json",
           "-show_streams", "-show_format", str(path)]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE)
    if proc.returncode != 0:
        raise RuntimeError(
            "ffprobe failed: " + proc.stderr.decode("utf-8", "replace"))
    data = json.loads(proc.stdout.decode("utf-8"))
    info = {"width": None, "height": None, "fps": None,
            "duration_s": None, "video_codec": None,
            "audio_codec": None, "has_audio": False,
            "size_bytes": None, "color_space": None,
            "color_primaries": None, "color_transfer": None,
            "sample_rate_hz": None, "channels": None,
            "bitrate_kbps": None, "video_duration_s": None,
            "audio_duration_s": None, "stream_count": 0,
            "profile": None, "level": None}
    fmt = data.get("format", {})
    if fmt.get("duration"):
        info["duration_s"] = float(fmt["duration"])
    if fmt.get("size"):
        info["size_bytes"] = int(fmt["size"])
    if fmt.get("bit_rate"):
        try:
            info["bitrate_kbps"] = int(fmt["bit_rate"]) // 1000
        except (TypeError, ValueError):
            pass
    streams = data.get("streams", [])
    info["stream_count"] = len(streams)
    for stream in streams:
        if stream.get("codec_type") == "video":
            info["width"] = int(stream["width"])
            info["height"] = int(stream["height"])
            info["video_codec"] = stream.get("codec_name")
            info["profile"] = stream.get("profile")
            if stream.get("level") is not None:
                try:
                    info["level"] = int(stream["level"])
                except (TypeError, ValueError):
                    pass
            num, den = stream.get("r_frame_rate", "0/1").split("/")
            if int(den):
                info["fps"] = int(num) / int(den)
            info["color_space"] = stream.get("color_space")
            info["color_primaries"] = stream.get("color_primaries")
            info["color_transfer"] = stream.get("color_transfer")
            if stream.get("duration"):
                info["video_duration_s"] = float(stream["duration"])
        elif stream.get("codec_type") == "audio":
            info["has_audio"] = True
            info["audio_codec"] = stream.get("codec_name")
            if stream.get("sample_rate"):
                info["sample_rate_hz"] = int(stream["sample_rate"])
            if stream.get("channels"):
                info["channels"] = int(stream["channels"])
            if stream.get("duration"):
                info["audio_duration_s"] = float(stream["duration"])
    return info


def verify_output(path, preset=None, expect_audio=True,
                  min_duration_s=0.0):
    """Verify an exported file against its preset; returns a report.

    ``{"ok": bool, "checks": {...}, "info": {...}}`` — every check is
    a named boolean, so a failure says exactly what is wrong.
    """
    preset = dict(preset or VERTICAL_9_16)
    info = ffprobe_info(path)
    checks = {
        "exists": os.path.exists(path),
        "resolution": (info["width"] == preset["width"]
                       and info["height"] == preset["height"]),
        "fps": (info["fps"] is not None
                and abs(info["fps"] - preset["fps"]) < 0.5),
        "video_codec": info["video_codec"] == "h264",
        "audio_present": (info["has_audio"] if expect_audio else True),
        "audio_codec": (info["audio_codec"] == "aac"
                        if expect_audio else True),
        "duration": (info["duration_s"] is not None
                     and info["duration_s"] >= min_duration_s),
    }
    return {"ok": all(checks.values()), "checks": checks, "info": info}


# ---------------------------------------------------------------------------
# Render-time estimate + on-machine calibration (codefilm-skill study,
# sannatkrdev-art/codefilm-skill, MIT — model + measured numbers only,
# no code copied). Before a render starts, the Pen says how long it
# will take; calibrate replaces the study's table with numbers measured
# on this machine.
# ---------------------------------------------------------------------------

# Measured seconds per frame at 1080x1920, 24 fps.
# codefilm (Apple M4, 14 s @ 24 fps, 1080x1920): three.js/WebGL
# 0.4-0.7 s/frame, Blender EEVEE ~30 s/frame, Cycles 50-160 s/frame;
# 30 fps costs 25% more than 24 fps for the same duration (more frames).
# pen-code: the Pen's own measured code-only render, ~1.6 s/frame at
# 1080p on this VM (2026-12-04). The encode step is measured separately
# by calibrate_render_time and is NOT inside these numbers.
RENDER_TIME_TABLE = {
    "pen-code": {"s_per_frame": (1.6, 1.6),
                 "source": "pen measured 2026-12-04, this VM, 1080p"},
    "threejs": {"s_per_frame": (0.4, 0.7),
                "source": "codefilm study, Apple M4, 1080x1920"},
    "eevee": {"s_per_frame": (30.0, 30.0),
              "source": "codefilm study, Apple M4, 1080x1920"},
    "cycles": {"s_per_frame": (50.0, 160.0),
               "source": "codefilm study, Apple M4, 1080x1920"},
}
_RENDER_TIME_REF_PIXELS = 1080 * 1920


def render_time_estimate(duration_s, fps=30, renderer="pen-code",
                         width=1080, height=1920,
                         measured_s_per_frame=None):
    """Estimate render time for a film of duration_s at fps.

    Returns {"renderer", "frames", "s_per_frame": (low, high),
    "pixel_scale", "total_s": (low, high), "total_h": (low, high),
    "source"}. The per-frame cost scales with pixel count vs the
    1080x1920 reference; 30 fps costs 25% more than 24 fps for the
    same duration because it has 25% more frames. Pass
    measured_s_per_frame=(low, high) from calibrate_render_time to
    replace the table with this machine's numbers.
    """
    if duration_s <= 0 or fps <= 0 or width <= 0 or height <= 0:
        raise ValueError(
            "duration_s, fps, width and height must be positive")
    if measured_s_per_frame is not None:
        low = float(measured_s_per_frame[0])
        high = float(measured_s_per_frame[1])
        source = "calibrated on this machine"
    else:
        if renderer not in RENDER_TIME_TABLE:
            raise ValueError(
                "unknown renderer: %r (known: %s)"
                % (renderer, ", ".join(sorted(RENDER_TIME_TABLE))))
        low, high = RENDER_TIME_TABLE[renderer]["s_per_frame"]
        source = RENDER_TIME_TABLE[renderer]["source"]
    frames = int(round(duration_s * fps))
    pixel_scale = (width * height) / _RENDER_TIME_REF_PIXELS
    total_low = frames * low * pixel_scale
    total_high = frames * high * pixel_scale
    return {"renderer": renderer, "frames": frames,
            "s_per_frame": (low, high), "pixel_scale": pixel_scale,
            "total_s": (total_low, total_high),
            "total_h": (total_low / 3600.0, total_high / 3600.0),
            "source": source}


def calibrate_render_time(frames=8, width=270, height=480, fps=24):
    """Measure this machine's encode cost through the real export path.

    Renders ``frames`` small frames with frames_to_mp4 and times it.
    Returns {"frames", "width", "height", "fps", "elapsed_s",
    "measured_s_per_frame", "at_1080x1920_s_per_frame", "ffprobe",
    "note"}. This is the ENCODE cost only, not the frame-render cost:
    use it to sanity-check the encode step, and pass the
    at_1080x1920 value as measured_s_per_frame only when the film's
    frames are already rendered and only encoding remains.
    """
    if frames < 1:
        raise ValueError("frames must be >= 1")
    preset = {"width": width, "height": height, "fps": fps,
              "vcodec": "libx264", "pix_fmt": "yuv420p", "crf": 20,
              "acodec": "aac", "audio_bitrate": "192k"}
    frame_list = []
    for i in range(frames):
        f = np.zeros((height, width, 3), dtype=np.uint8)
        f[:, :, 0] = 30 + i * 4
        f[:, :, 1] = 120
        f[:, :, 2] = 200 - i * 3
        frame_list.append(f)
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "calibrate.mp4")
        start = time.monotonic()
        frames_to_mp4(frame_list, out, preset)
        elapsed = time.monotonic() - start
        info = ffprobe_info(out)
    per_frame = elapsed / frames
    scale = _RENDER_TIME_REF_PIXELS / (width * height)
    return {"frames": frames, "width": width, "height": height,
            "fps": fps, "elapsed_s": elapsed,
            "measured_s_per_frame": per_frame,
            "at_1080x1920_s_per_frame": per_frame * scale,
            "ffprobe": info,
            "note": "encode only, not frame rendering"}


# ---------------------------------------------------------------------------
# Export doctor (kajisho5/ffmpeg-skill study, MIT — model + discipline
# only, no code copied): which of the Pen's own film-export tools can
# actually run on this machine, and why not when they cannot.
#
# ffmpeg-skill's doctor reads ``ffmpeg -encoders/-decoders/-filters``
# and reports which components each tool needs. Two of its rules are
# kept here: (1) overall ``ok`` and per-tool ``usable`` are different
# signals — one broken tool does not hide the working ones; (2)
# unknown is not missing — when ffmpeg itself is absent, whether
# libx264 or loudnorm exists cannot be probed, so those components
# report ``unknown`` (None), never ``missing`` (False). A missing
# binary on PATH is knowable and reports False; a component list that
# could not be read reports None.
# ---------------------------------------------------------------------------

# Encoders and filters the export path actually shells to.
EXPORT_DOCTOR_ENCODERS = ("libx264", "libx265", "aac")
EXPORT_DOCTOR_FILTERS = ("loudnorm", "tmix", "select", "unsharp")
# Local film apps the standing orders name for the Hollywood track.
# Informational only: no export tool needs them, so they never gate
# ``ok`` — they say which local app is installed for a human to use.
EXPORT_DOCTOR_APPS = ("blender", "natron", "opentoonz", "synfig",
                      "krita", "manim")

# Each Pen export capability and what it needs, as groups of
# alternatives: a group is met when any member is present. A member
# is a binary ("ffmpeg"/"ffprobe"), an encoder, or a filter — the
# probe decides which list it comes from. Grounded in the commands
# this module actually builds: _ffmpeg_video_cmd (libx264),
# youtube_export_command (libx264/libx265 + aac),
# delivery_loudnorm_command (loudnorm + aac),
# tiktok_hd_downsample_command (libx264 + tmix + select + unsharp),
# ffmpeg_mux_command in film_audio (aac), ffprobe_info (ffprobe).
EXPORT_DOCTOR_TOOLS = {
    "frames_to_mp4": (("ffmpeg",), ("libx264",)),
    "youtube_export": (("ffmpeg",), ("libx264", "libx265"), ("aac",)),
    "delivery_loudnorm": (("ffmpeg",), ("loudnorm",), ("aac",)),
    "tiktok_hd": (("ffmpeg",), ("libx264",), ("tmix",),
                  ("select",), ("unsharp",), ("aac",)),
    "mux_audio": (("ffmpeg",), ("aac",)),
    "verify_output": (("ffprobe",),),
    "ffprobe_info": (("ffprobe",),),
    "calibrate_render_time": (("ffmpeg",), ("libx264",), ("ffprobe",)),
}

_EXPORT_DOCTOR_PROBE_TIMEOUT_S = 15
_ENCODER_LINE_RE = re.compile(r"^\s*[A-Z.]{6}\s+([A-Za-z][A-Za-z0-9_]*)")
_FILTER_LINE_RE = re.compile(r"^\s+[A-Z.]{2,3}\s+([a-z][a-z0-9_]*)")
_VERSION_RE = re.compile(r"^(?:ffmpeg|ffprobe) version (\S+)")


def export_doctor_plan(tools=None, include_apps=True):
    """Plan: which Pen export capabilities to check, and what each needs.

    ``tools`` is a subset of :data:`EXPORT_DOCTOR_TOOLS` keys (default
    all). Returns ``{"tools", "encoders", "filters", "apps"}`` — the
    encoders/filters/apps lists are the union of what the chosen
    tools need (apps only when ``include_apps``). Raises
    ``ValueError`` on an unknown tool name.
    """
    names = (list(EXPORT_DOCTOR_TOOLS) if tools is None
             else list(tools))
    unknown = [t for t in names if t not in EXPORT_DOCTOR_TOOLS]
    if unknown:
        raise ValueError("unknown export tool: %r" % (unknown[0],))
    encoders = sorted({m for t in names for g in EXPORT_DOCTOR_TOOLS[t]
                       for m in g if m in EXPORT_DOCTOR_ENCODERS})
    filters = sorted({m for t in names for g in EXPORT_DOCTOR_TOOLS[t]
                      for m in g if m in EXPORT_DOCTOR_FILTERS})
    apps = list(EXPORT_DOCTOR_APPS) if include_apps else []
    return {"tools": names, "encoders": encoders, "filters": filters,
            "apps": apps}


def _doctor_run(cmd, timeout_s=_EXPORT_DOCTOR_PROBE_TIMEOUT_S):
    """Run one probe command; return ``(ok, stdout, error_note)``.

    Never raises for a missing binary or a failed probe — a probe
    failure is data (the component is ``unknown``), not a crash.
    """
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=timeout_s)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, "", str(exc)
    if proc.returncode != 0:
        note = proc.stderr.decode("utf-8", "replace").strip()
        return False, "", note or "exit %d" % proc.returncode
    return True, proc.stdout.decode("utf-8", "replace"), ""


def _doctor_version(cmd):
    """First-line ``<tool> version X`` or None when it cannot be read."""
    ok, out, _note = _doctor_run([cmd, "-version"])
    if not ok:
        return None
    for line in out.splitlines():
        match = _VERSION_RE.match(line.strip())
        if match:
            return match.group(1)
    return None


def _doctor_list(cmd, flag, line_re, want_arrow=False):
    """Parse an ``ffmpeg -encoders`` / ``-filters`` listing.

    Returns a ``set`` of names, or None when the listing could not be
    read at all (ffmpeg absent or the command failed) — unknown, not
    an empty set. Header/legend lines never match the regexes: an
    encoder line is six flag characters then a name, a filter line
    is two or three flag characters then a name, and a filter entry
    always carries ``->``.
    """
    ok, out, _note = _doctor_run([cmd, flag])
    if not ok:
        return None
    names = set()
    for line in out.splitlines():
        if want_arrow and "->" not in line:
            continue
        match = line_re.match(line)
        if match:
            names.add(match.group(1))
    return names


def export_doctor_probe(plan, timeout_s=_EXPORT_DOCTOR_PROBE_TIMEOUT_S):
    """Probe this machine for the doctor plan (runs subprocesses).

    Returns ``{"ffmpeg", "ffprobe", "encoders", "filters", "apps",
    "notes"}``: versions are strings or None; encoder/filter values
    are True/False when ffmpeg answered the listing, None
    (``unknown``) when it could not — e.g. ffmpeg absent, so the
    lists were never read. ``apps`` are plain booleans (on PATH or
    not). ``notes`` records every probe failure in plain words.
    """
    notes = []
    ffmpeg_version = _doctor_version("ffmpeg")
    ffprobe_version = _doctor_version("ffprobe")
    if ffmpeg_version is None and shutil.which("ffmpeg") is None:
        notes.append("ffmpeg not found on PATH")
    elif ffmpeg_version is None:
        notes.append("ffmpeg -version could not be read")
    if ffprobe_version is None and shutil.which("ffprobe") is None:
        notes.append("ffprobe not found on PATH")
    elif ffprobe_version is None:
        notes.append("ffprobe -version could not be read")
    encoders = {}
    filters = {}
    if ffmpeg_version is not None:
        found = _doctor_list("ffmpeg", "-encoders", _ENCODER_LINE_RE)
        if found is None:
            notes.append("ffmpeg -encoders could not be read")
        else:
            encoders = {name: name in found
                        for name in plan["encoders"]}
        found = _doctor_list("ffmpeg", "-filters", _FILTER_LINE_RE,
                             want_arrow=True)
        if found is None:
            notes.append("ffmpeg -filters could not be read")
        else:
            filters = {name: name in found
                       for name in plan["filters"]}
    else:
        encoders = {name: None for name in plan["encoders"]}
        filters = {name: None for name in plan["filters"]}
    apps = {name: shutil.which(name) is not None
            for name in plan["apps"]}
    return {"ffmpeg": ffmpeg_version, "ffprobe": ffprobe_version,
            "encoders": encoders, "filters": filters, "apps": apps,
            "notes": notes}


def _doctor_component_state(name, probe):
    """True/False/None for one component name in a probe.

    Binaries are knowable (on PATH or not); encoder/filter entries
    come from the probe, and a name the probe never listed is
    ``unknown`` rather than invented.
    """
    if name == "ffmpeg":
        return probe.get("ffmpeg") is not None
    if name == "ffprobe":
        return probe.get("ffprobe") is not None
    if name in probe.get("encoders", {}):
        return probe["encoders"][name]
    if name in probe.get("filters", {}):
        return probe["filters"][name]
    return None


def export_doctor_check(plan, probe=None):
    """Evaluate a plan against a probe (``probe=None`` runs the real one).

    Returns ``{"ok", "tools", "findings", "probe"}``. Each tool gets
    ``{"usable": True/False/"unknown", "missing": [...],
    "unknown": [...]}``: ``True`` when every need group has a present
    member, ``False`` when some group has only missing members,
    ``"unknown"`` when no group is missing but some member could not
    be probed. ``ok`` is True only when every tool is usable — it is
    a different signal from any one tool's ``usable``. Findings are
    one per unusable/unknown tool: ``tool-unusable`` (error) names
    the missing components, ``tool-unknown`` (warning) names the
    unprobed ones.
    """
    if probe is None:
        probe = export_doctor_probe(plan)
    tools = {}
    findings = []
    for name in plan["tools"]:
        missing = []
        unknown = []
        for group in EXPORT_DOCTOR_TOOLS[name]:
            states = [_doctor_component_state(m, probe) for m in group]
            if any(s is True for s in states):
                continue
            if any(s is None for s in states):
                unknown.extend(m for m, s in zip(group, states)
                               if s is None)
            else:
                missing.extend(m for m, s in zip(group, states)
                               if s is False)
        if missing:
            usable = False
        elif unknown:
            usable = "unknown"
        else:
            usable = True
        tools[name] = {"usable": usable,
                       "missing": sorted(set(missing)),
                       "unknown": sorted(set(unknown))}
        if usable is False:
            findings.append({
                "kind": "tool-unusable", "severity": "error",
                "tool": name,
                "message": "%s cannot run: missing %s"
                           % (name, ", ".join(sorted(set(missing))))})
        elif usable == "unknown":
            findings.append({
                "kind": "tool-unknown", "severity": "warning",
                "tool": name,
                "message": "%s may not run: could not probe %s"
                           % (name, ", ".join(sorted(set(unknown))))})
    ok = all(t["usable"] is True for t in tools.values())
    return {"ok": ok, "tools": tools, "findings": findings,
            "probe": probe}


def export_doctor_report(plan, check):
    """Report dict for a doctor plan + check (JSON-serialisable).

    ``{"ok", "tools", "components", "apps", "findings", "notes",
    "summary"}`` — ``components`` carries the ffmpeg/ffprobe
    versions and the encoder/filter states, ``apps`` the local film
    apps found, ``summary`` one plain sentence.
    """
    probe = check["probe"]
    usable = sum(1 for t in check["tools"].values()
                 if t["usable"] is True)
    unknown = sum(1 for t in check["tools"].values()
                  if t["usable"] == "unknown")
    total = len(check["tools"])
    summary = ("%d/%d export tools usable"
               % (usable, total))
    if unknown:
        summary += ", %d unknown" % unknown
    if total - usable - unknown:
        summary += ", %d unusable" % (total - usable - unknown)
    summary += " (ffmpeg %s, ffprobe %s)" % (
        probe.get("ffmpeg") or "missing",
        probe.get("ffprobe") or "missing")
    return {"ok": check["ok"], "tools": check["tools"],
            "components": {"ffmpeg": probe.get("ffmpeg"),
                           "ffprobe": probe.get("ffprobe"),
                           "encoders": probe.get("encoders", {}),
                           "filters": probe.get("filters", {})},
            "apps": probe.get("apps", {}),
            "findings": check["findings"],
            "notes": probe.get("notes", []),
            "summary": summary}


def export_doctor_text(report):
    """One-label human text for a doctor report (ffmpeg-skill rule).

    First line is ``Done: ...`` when every tool is usable, else
    ``Failed: ...``; then one line per tool and one line naming the
    local film apps found (or that none were found). The label is
    the verdict; the lines after it are the evidence.
    """
    if report["ok"]:
        lines = ["Done: " + report["summary"] + "."]
    else:
        lines = ["Failed: " + report["summary"] + "."]
    for name in sorted(report["tools"]):
        tool = report["tools"][name]
        if tool["usable"] is True:
            lines.append("  %s: usable" % name)
        elif tool["usable"] == "unknown":
            lines.append("  %s: UNKNOWN (could not probe %s)"
                         % (name, ", ".join(tool["unknown"])))
        else:
            lines.append("  %s: UNUSABLE (missing %s)"
                         % (name, ", ".join(tool["missing"])))
    present = sorted(a for a, ok in report["apps"].items() if ok)
    if present:
        lines.append("  local film apps present: " + ", ".join(present))
    else:
        lines.append("  local film apps present: none")
    for finding in report["findings"]:
        lines.append("  %s: %s" % (finding["severity"],
                                   finding["message"]))
    for note in report["notes"]:
        lines.append("  note: " + note)
    return "\n".join(lines)
