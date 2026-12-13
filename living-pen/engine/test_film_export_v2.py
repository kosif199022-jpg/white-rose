"""Tests for film_export YouTube / formats / loudness (v2 additions).

Run: python3 -m pytest test_film_export_v2.py
or: python3 test_film_export_v2.py
"""
import hashlib
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_export import (  # noqa: E402
    EXPORT_DOCTOR_APPS, EXPORT_DOCTOR_ENCODERS, EXPORT_DOCTOR_FILTERS,
    EXPORT_DOCTOR_TOOLS, LOUDNORM_LRA, LOUDNORM_TP, MASTER_LUFS,
    NARRATION_LUFS, ONE_PIECE_MANY_FORMATS, QUIET_MIX_LUFS,
    RENDER_TIME_TABLE, TIKTOK_HD_60, TIKTOK_HD_120,
    TIKTOK_HD_MAX_SIZE_BYTES, YOUTUBE_H264, YOUTUBE_H265,
    calibrate_render_time, delivery_loudnorm_command,
    export_doctor_check, export_doctor_plan, export_doctor_probe,
    export_doctor_report, export_doctor_text,
    export_preset, ffprobe_info, frames_to_mp4,
    loudnorm_apply_filter, loudnorm_measure_filter, reframe_plan,
    render_time_estimate, rtl_drawtext_filter,
    tiktok_hd_downsample_command, tiktok_hd_plan,
    verify_loop, verify_tiktok_hd, youtube_export_command, mux_audio,
)
from film_check import loop_plan, loopcheck  # noqa: E402

_MEASURED = {"measured_I": -18.5, "measured_TP": -3.2,
             "measured_LRA": 8.0, "measured_thresh": -30.0,
             "offset": 0.5}


def test_youtube_h264_preset_values():
    assert YOUTUBE_H264["vcodec"] == "libx264"
    assert YOUTUBE_H264["bitrate"] == "50M"
    assert YOUTUBE_H264["color_tag"] == "Rec.709-A"
    assert YOUTUBE_H264["color_primaries"] == "bt709"
    assert YOUTUBE_H264["color_trc"] == "bt709"
    assert YOUTUBE_H264["colorspace"] == "bt709"
    assert YOUTUBE_H264["acodec"] == "aac"
    assert YOUTUBE_H264["audio_bitrate"] == "320k"
    assert YOUTUBE_H264["audio_rate"] == 48000


def test_youtube_h265_preset_values():
    assert YOUTUBE_H265["vcodec"] == "libx265"
    assert YOUTUBE_H265["bitrate"] == "30M"
    assert YOUTUBE_H265["color_tag"] == "Rec.709-A"
    assert YOUTUBE_H265["audio_bitrate"] == "320k"
    assert YOUTUBE_H265["audio_rate"] == 48000


def test_youtube_export_command_h264():
    cmd = youtube_export_command("in.mp4", "out.mp4", codec="h264",
                                 audio_path="mix.wav")
    assert cmd[:3] == ["ffmpeg", "-y", "-i"]
    assert "libx264" in cmd and "50M" in cmd
    assert "bt709" in cmd and "320k" in cmd and "48000" in cmd
    assert cmd[-1] == "out.mp4"


def test_youtube_export_command_video_only():
    cmd = youtube_export_command("in.mp4", "out.mp4", codec="h264")
    assert "libx264" in cmd and "50M" in cmd and "bt709" in cmd
    assert "320k" not in cmd  # no audio mapped without an audio path


def test_youtube_export_command_h265_with_audio():
    cmd = youtube_export_command("in.mp4", "out.mp4", codec="h265",
                                 audio_path="mix.wav")
    assert "libx265" in cmd and "30M" in cmd
    assert "mix.wav" in cmd and "aac" in cmd


def test_youtube_export_command_h264_colour_params():
    """The H.264 export writes bt709 through -x264-params too.

    ffmpeg 8.1.2 drops -color_primaries/-color_trc from x264's VUI,
    so without this the export lands with no primaries/transfer.
    """
    cmd = youtube_export_command("in.mp4", "out.mp4", codec="h264")
    assert "-x264-params" in cmd
    params = cmd[cmd.index("-x264-params") + 1]
    assert "colorprim=bt709" in params
    assert "transfer=bt709" in params
    assert "colormatrix=bt709" in params
    assert "-x265-params" not in cmd


def test_youtube_export_command_h265_colour_params():
    """The H.265 export writes bt709 through -x265-params too."""
    cmd = youtube_export_command("in.mp4", "out.mp4", codec="h265")
    assert "-x265-params" in cmd
    params = cmd[cmd.index("-x265-params") + 1]
    assert "colorprim=bt709" in params
    assert "transfer=bt709" in params
    assert "colormatrix=bt709" in params
    assert "-x264-params" not in cmd


def test_youtube_export_colour_lands():
    """End to end: both YouTube codecs land bt709 in ffprobe."""
    import subprocess

    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "src.mp4")
        frames_to_mp4(_stable_frames(), src, _stable_preset())
        for codec in ("h264", "h265"):
            out = os.path.join(d, "yt_%s.mp4" % codec)
            cmd = youtube_export_command(src, out, codec=codec)
            proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE)
            assert proc.returncode == 0, proc.stderr.decode(
                "utf-8", "replace")[-2000:]
            info = ffprobe_info(out)
            assert info["color_primaries"] == "bt709", (codec, info)
            assert info["color_transfer"] == "bt709", (codec, info)
            assert info["color_space"] == "bt709", (codec, info)


def test_encoder_colour_args_unifies_x264_params():
    """_encoder_colour_args is the one place x264/x265 params live.

    Audit/refactor (6th run): _ffmpeg_video_cmd and
    tiktok_hd_downsample_command used to build the same
    base+colour string inline. The helper carries the libx264 base
    params first, then the colour parts, in the same order, so the
    commands — and the bytes they encode — are unchanged.
    """
    from film_export import _encoder_colour_args

    args = _encoder_colour_args("libx264", TIKTOK_HD_60)
    assert args[0] == "-x264-params"
    assert args[1] == (TIKTOK_HD_60["x264_params"]
                       + ":colorprim=bt709:transfer=bt709"
                       ":colormatrix=bt709")
    assert _encoder_colour_args("libx264", YOUTUBE_H264) == [
        "-x264-params",
        "colorprim=bt709:transfer=bt709:colormatrix=bt709"]
    assert _encoder_colour_args("libx265", YOUTUBE_H265) == [
        "-x265-params",
        "colorprim=bt709:transfer=bt709:colormatrix=bt709"]
    assert _encoder_colour_args("libx264", {"vcodec": "libx264"}) == []
    assert _encoder_colour_args("libvpx-vp9", YOUTUBE_H264) == []
    cmd = tiktok_hd_downsample_command("m.mp4", "d.mp4")
    assert cmd[cmd.index("-x264-params") + 1] == args[1]


def test_youtube_export_command_bad_codec_raises():
    try:
        youtube_export_command("in.mp4", "out.mp4", codec="vp9")
    except ValueError:
        return
    raise AssertionError("bad codec accepted")


def test_export_preset_youtube():
    preset = export_preset("youtube")
    assert preset["bitrate"] == "50M"
    assert export_preset("youtube-h265")["bitrate"] == "30M"


def test_one_piece_many_formats():
    assert ONE_PIECE_MANY_FORMATS == ("9:16", "1:1", "4:5", "16:9")


def test_reframe_plan_never_cropped_vertical_master():
    plan = reframe_plan(1080, 1920)
    assert plan["9:16"] == {"canvas": (1080, 1920),
                            "content": (1080, 1920), "pad": (0, 0),
                            "scale": 1.0}
    assert plan["1:1"]["canvas"] == (1080, 1080)
    assert plan["1:1"]["content"] == (606, 1080)
    assert plan["1:1"]["pad"] == (237, 0)
    assert plan["4:5"]["canvas"] == (1080, 1350)
    assert plan["4:5"]["content"] == (758, 1350)
    assert plan["16:9"]["canvas"] == (1920, 1080)
    assert plan["16:9"]["content"] == (606, 1080)
    # Content always fits inside its canvas (never cropped).
    for name, entry in plan.items():
        cw, ch = entry["canvas"]
        pw, ph = entry["content"]
        assert pw <= cw and ph <= ch
        assert entry["scale"] <= 1.0


def test_reframe_plan_widescreen_master():
    plan = reframe_plan(1920, 1080)
    assert plan["16:9"]["content"] == (1920, 1080)
    assert plan["16:9"]["scale"] == 1.0
    assert plan["9:16"]["content"] == (1080, 606)
    assert plan["9:16"]["pad"] == (0, 657)


def test_loudness_constants():
    assert MASTER_LUFS == -14.0
    assert QUIET_MIX_LUFS == -18.0
    assert NARRATION_LUFS == -15.0
    assert LOUDNORM_TP == -1.5
    assert LOUDNORM_LRA == 11.0


def test_loudnorm_measure_filter():
    filt = loudnorm_measure_filter()
    assert filt == ("loudnorm=I=-14.0:TP=-1.5:LRA=11.0"
                    ":print_format=json")
    assert loudnorm_measure_filter(-15.0).startswith("loudnorm=I=-15.0:")


def test_loudnorm_apply_filter():
    filt = loudnorm_apply_filter(_MEASURED)
    assert filt.startswith("loudnorm=I=-14.0:TP=-1.5:LRA=11.0")
    assert "measured_I=-18.50" in filt
    assert "measured_TP=-3.20" in filt
    assert "measured_LRA=8.00" in filt
    assert "measured_thresh=-30.00" in filt
    assert "offset=0.50" in filt
    assert filt.endswith(":linear=true")


def test_loudnorm_apply_filter_missing_measured_raises():
    try:
        loudnorm_apply_filter({"measured_I": -18.5})
    except ValueError:
        return
    raise AssertionError("incomplete measured loudnorm accepted")


def test_delivery_loudnorm_command():
    cmd = delivery_loudnorm_command("in.wav", "out.m4a", _MEASURED)
    assert cmd[:3] == ["ffmpeg", "-y", "-i"]
    assert "-ar" in cmd and "48000" in cmd
    assert "loudnorm" in " ".join(cmd)
    assert cmd[-1] == "out.m4a"


def _stable_preset():
    return {"width": 64, "height": 96, "fps": 24,
            "vcodec": "libx264", "pix_fmt": "yuv420p", "crf": 20,
            "acodec": "aac", "audio_bitrate": "192k"}


def _stable_frames(n=6, w=64, h=96):
    out = []
    for i in range(n):
        f = np.zeros((h, w, 3), dtype=np.uint8)
        f[:, :, 1] = 100 + i * 10
        f[10 + i * 5:30 + i * 5, 10:40] = (255, 220, 120)
        out.append(f)
    return out


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def test_all_video_encodes_are_single_threaded():
    """Every video encode in film_export is single-threaded.

    libx264/libx265 threaded lookahead / rate control varies with
    thread scheduling on a shared-CPU machine, so a multi-threaded
    encode of identical frames can land on different bytes run to
    run -- caught in film_pipeline.py 2026-12-07, when the
    turntable double-render hash failed about 1 time in 3 while
    every frame hash stayed identical. This scan pins the flag at
    every encode site in this module so a future export cannot
    reintroduce the flake.
    """
    import re

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "film_export.py")
    src = open(path, encoding="utf-8").read()
    sites = [m.start() for m in re.finditer(r'"-c:v"', src)]
    assert len(sites) >= 2, "expected at least 2 video encode sites"
    for pos in sites:
        window = src[pos:pos + 120]
        assert '"-threads", "1"' in window, (
            "video encode without -threads 1 near offset %d" % pos)


def test_youtube_export_command_is_single_threaded():
    for codec in ("h264", "h265"):
        cmd = youtube_export_command("in.mp4", "out.mp4", codec=codec,
                                     audio_path="mix.wav")
        assert "-threads" in cmd, codec
        assert cmd[cmd.index("-threads") + 1] == "1", codec


def test_frames_to_mp4_bytes_are_stable():
    """Two encodes of the same frames land on identical bytes."""
    with tempfile.TemporaryDirectory() as d:
        hashes = []
        for name in ("a.mp4", "b.mp4", "c.mp4", "d.mp4"):
            path = os.path.join(d, name)
            frames_to_mp4(_stable_frames(), path, _stable_preset())
            hashes.append(_sha256(path))
        assert hashes[0] == hashes[1] == hashes[2] == hashes[3], hashes


def test_ffprobe_info_reports_audio_layout_and_colour():
    """ffprobe_info now measures colour + audio layout + stream times."""
    import math
    import struct
    import wave

    from film_export import ffprobe_info
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "tone.wav")
        with wave.open(wav, "wb") as fh:
            fh.setnchannels(2)
            fh.setsampwidth(2)
            fh.setframerate(48000)
            frames = b"".join(
                struct.pack("<hh", int(8000 * math.sin(
                    2.0 * math.pi * 440.0 * i / 48000)),
                    int(8000 * math.sin(
                        2.0 * math.pi * 440.0 * i / 48000)))
                for i in range(48000))
            fh.writeframes(frames)
        info = ffprobe_info(wav)
        assert info["has_audio"] is True
        assert info["audio_codec"] == "pcm_s16le"
        assert info["sample_rate_hz"] == 48000
        assert info["channels"] == 2
        assert abs(info["duration_s"] - 1.0) < 0.02, info
        assert abs((info["audio_duration_s"] or 0) - 1.0) < 0.02
        assert info["stream_count"] == 1
        mp4 = os.path.join(d, "clip.mp4")
        frames_to_mp4(_stable_frames(), mp4, _stable_preset())
        clip = ffprobe_info(mp4)
        assert clip["has_audio"] is False
        assert clip["video_codec"] == "h264"
        assert clip["stream_count"] == 1
        assert clip["video_duration_s"] is not None
        assert "color_space" in clip and "bitrate_kbps" in clip
        assert clip["size_bytes"] and clip["size_bytes"] > 0
        try:
            ffprobe_info(os.path.join(d, "missing.mp4"))
        except RuntimeError:
            pass
        else:
            raise AssertionError("missing file probed without error")


def _loop_frames(positions, w=64, h=96):
    """Tiny RGB frames: a bright bar at x=positions[i]."""
    frames = []
    for x in positions:
        f = np.zeros((h, w, 3), dtype=np.uint8)
        f[20:60, int(x):int(x) + 8, :] = 255
        frames.append(f)
    return frames


def test_verify_loop_hold_pass_and_fail():
    plan = loop_plan("hold", 0.5, fps=24, hold_frames=2)
    good = _loop_frames([0, 8, 16, 24, 32, 40, 32, 24, 16, 8, 0, 0])
    assert verify_loop(good, plan)["pass"] is True
    bad = _loop_frames([0, 8, 16, 24, 32, 40, 32, 24, 16, 8, 0, 8])
    r = verify_loop(bad, plan)
    assert r["pass"] is False and r["failures"]
    assert loopcheck(good, plan)["pass"] is True  # same verdict, no import


def test_frames_to_mp4_loop_gate_encodes_good_refuses_bad():
    plan = loop_plan("hold", 0.5, fps=24, hold_frames=2)
    good = _loop_frames([0, 8, 16, 24, 32, 40, 32, 24, 16, 8, 0, 0])
    bad = _loop_frames([0, 8, 16, 24, 32, 40, 32, 24, 16, 8, 0, 8])
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "loop.mp4")
        frames_to_mp4(good, out, _stable_preset(), loop=plan)
        assert os.path.exists(out) and os.path.getsize(out) > 0
        refused = os.path.join(d, "refused.mp4")
        try:
            frames_to_mp4(bad, refused, _stable_preset(), loop=plan)
            raise AssertionError("bad loop encoded without refusal")
        except ValueError as e:
            assert "loop check failed" in str(e)
        assert not os.path.exists(refused)


def test_tiktok_hd_120_preset_values():
    assert TIKTOK_HD_120["width"] == 1080
    assert TIKTOK_HD_120["height"] == 1920
    assert TIKTOK_HD_120["fps"] == 120
    assert TIKTOK_HD_120["crf"] == 14
    assert TIKTOK_HD_120["audio_bitrate"] == "320k"
    assert TIKTOK_HD_120["audio_rate"] == 48000
    assert TIKTOK_HD_120["color_primaries"] == "bt709"
    assert TIKTOK_HD_120["encoder_preset"] == "slow"


def test_tiktok_hd_60_preset_values():
    assert TIKTOK_HD_60["width"] == 1080
    assert TIKTOK_HD_60["height"] == 1920
    assert TIKTOK_HD_60["fps"] == 60
    assert TIKTOK_HD_60["profile"] == "high"
    assert TIKTOK_HD_60["level"] == "4.2"
    assert TIKTOK_HD_60["encoder_preset"] == "slow"
    assert TIKTOK_HD_60["crf"] == 15
    assert TIKTOK_HD_60["maxrate"] == "15M"
    assert TIKTOK_HD_60["bufsize"] == "24M"
    assert TIKTOK_HD_60["gop"] == 120
    assert TIKTOK_HD_60["keyint_min"] == 120
    assert TIKTOK_HD_60["sc_threshold"] == 0
    assert TIKTOK_HD_60["bf"] == 2
    assert TIKTOK_HD_60["x264_params"] == (
        "aq-mode=3:aq-strength=1.1:deblock=-1,-1:psy-rd=1.05,0.10")
    assert TIKTOK_HD_60["video_filter"] == "unsharp=3:3:0.32:3:3:0.0"
    assert TIKTOK_HD_60["audio_bitrate"] == "256k"
    assert TIKTOK_HD_60["audio_rate"] == 48000
    assert TIKTOK_HD_60["audio_channels"] == 2
    assert TIKTOK_HD_MAX_SIZE_BYTES == 72 * 1024 * 1024


def test_tiktok_hd_plan_shape():
    plan = tiktok_hd_plan()
    assert plan["archive"]["fps"] == 120
    assert plan["delivery"]["fps"] == 60
    assert plan["archive"]["fps"] == 2 * plan["delivery"]["fps"]
    assert plan["max_size_bytes"] == 72 * 1024 * 1024
    assert plan["archive_suffix"] == "_120fps_fhd.mp4"
    assert plan["delivery_suffix"] == "_TIKTOK_HD_60FPS.mp4"
    assert "tmix=frames=2" in plan["downsample_filter"]
    assert "select='not(mod(n,2))'" in plan["downsample_filter"]
    budgeted = tiktok_hd_plan(60.0)
    assert budgeted["duration_s"] == 60.0
    # 72 MiB over 60 s is ~10.07 Mb/s of headroom.
    assert abs(budgeted["delivery_budget_mbps"] - 10.066) < 0.01
    try:
        tiktok_hd_plan(0)
    except ValueError:
        pass
    else:
        raise AssertionError("zero duration accepted")


def test_export_preset_tiktok():
    assert export_preset("tiktok-hd-120")["fps"] == 120
    assert export_preset("tiktok-hd-60")["fps"] == 60
    assert export_preset("tiktok-hd-60")["crf"] == 15


def test_tiktok_hd_downsample_command():
    cmd = tiktok_hd_downsample_command("master.mp4", "out.mp4")
    assert cmd[:3] == ["ffmpeg", "-y", "-i"]
    joined = " ".join(cmd)
    assert "tmix=frames=2:weights='2 1'" in joined
    assert "select='not(mod(n,2))'" in joined
    assert "unsharp=3:3:0.32:3:3:0.0" in joined
    assert "-threads" in cmd and cmd[cmd.index("-threads") + 1] == "1"
    assert "high" in cmd and "4.2" in cmd and "slow" in cmd
    assert "15" in cmd and "15M" in cmd and "24M" in cmd
    assert "120" in cmd and "bt709" in cmd
    assert "aq-mode=3" in joined and "psy-rd=1.05,0.10" in joined
    assert "+faststart" in cmd and "+bitexact" in cmd
    assert "isom" in cmd and "-1" in cmd  # map_metadata -1
    assert cmd[-1] == "out.mp4"


def test_tiktok_hd_downsample_command_with_audio():
    cmd = tiktok_hd_downsample_command("master.mp4", "out.mp4",
                                       audio_path="mix.wav")
    assert "mix.wav" in cmd
    assert "256k" in cmd and "48000" in cmd
    assert cmd[cmd.index("-ac") + 1] == "2"


def _tiktok_frames(n=6, w=270, h=480):
    out = []
    for i in range(n):
        f = np.zeros((h, w, 3), dtype=np.uint8)
        f[:, :, 0] = 30 + i * 8
        f[:, :, 1] = 120
        f[:, :, 2] = 200 - i * 6
        f[100 + i * 10:140 + i * 10, 100:170] = (255, 220, 120)
        out.append(f)
    return out


def test_frames_to_mp4_tiktok_60_small():
    """The 60 fps preset wires through frames_to_mp4 (small canvas)."""
    preset = dict(TIKTOK_HD_60)
    preset["width"] = 270
    preset["height"] = 480
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "tiktok60.mp4")
        frames_to_mp4(_tiktok_frames(), out, preset)
        info = ffprobe_info(out)
        assert info["fps"] == 60.0, info
        assert info["video_codec"] == "h264"
        assert info["profile"] == "High", info
        assert info["level"] is not None and info["level"] <= 42, info
        assert info["color_primaries"] == "bt709", info
        assert info["color_space"] == "bt709", info


def test_tiktok_hd_end_to_end_full_res():
    """120 fps master -> tmix downsample -> verify_tiktok_hd passes."""
    import subprocess

    with tempfile.TemporaryDirectory() as d:
        master = os.path.join(d, "clip_120fps_fhd.mp4")
        frames = []
        for i in range(12):
            f = np.zeros((1920, 1080, 3), dtype=np.uint8)
            f[:, :, 0] = 30 + i * 8
            f[:, :, 1] = 120
            f[:, :, 2] = 200 - i * 6
            f[400 + i * 40:480 + i * 40, 300:500] = (255, 220, 120)
            frames.append(f)
        frames_to_mp4(frames, master, TIKTOK_HD_120)
        minfo = ffprobe_info(master)
        assert minfo["fps"] == 120.0, minfo
        assert minfo["width"] == 1080 and minfo["height"] == 1920
        delivery = os.path.join(d, "clip_TIKTOK_HD_60FPS.mp4")
        cmd = tiktok_hd_downsample_command(master, delivery)
        proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)
        assert proc.returncode == 0, proc.stderr.decode(
            "utf-8", "replace")[-2000:]
        report = verify_tiktok_hd(delivery, min_duration_s=0.05)
        assert report["ok"], report
        assert report["info"]["size_bytes"] < TIKTOK_HD_MAX_SIZE_BYTES
        assert abs(report["info"]["duration_s"] - 0.1) < 0.05, report


def test_verify_tiktok_hd_rejects_wrong_size():
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "small.mp4")
        frames_to_mp4(_stable_frames(), out, _stable_preset())
        report = verify_tiktok_hd(out)
        assert report["ok"] is False
        assert report["checks"]["resolution"] is False
        assert report["checks"]["fps"] is False


def test_render_time_table_values():
    assert RENDER_TIME_TABLE["pen-code"]["s_per_frame"] == (1.6, 1.6)
    assert RENDER_TIME_TABLE["threejs"]["s_per_frame"] == (0.4, 0.7)
    assert RENDER_TIME_TABLE["eevee"]["s_per_frame"] == (30.0, 30.0)
    assert RENDER_TIME_TABLE["cycles"]["s_per_frame"] == (50.0, 160.0)


def test_render_time_estimate_pen_code():
    est = render_time_estimate(10.0, fps=24, renderer="pen-code")
    assert est["frames"] == 240
    assert est["total_s"] == (384.0, 384.0)
    assert est["pixel_scale"] == 1.0


def test_render_time_estimate_pixel_scale():
    full = render_time_estimate(10.0, fps=24, renderer="pen-code")
    quarter = render_time_estimate(10.0, fps=24, renderer="pen-code",
                                   width=540, height=960)
    assert quarter["pixel_scale"] == 0.25
    assert quarter["total_s"][0] == full["total_s"][0] / 4
    assert quarter["total_s"][1] == full["total_s"][1] / 4


def test_render_time_estimate_fps_cost():
    at24 = render_time_estimate(10.0, fps=24, renderer="threejs")
    at30 = render_time_estimate(10.0, fps=30, renderer="threejs")
    assert at30["frames"] == 300
    assert abs(at30["total_s"][0] / at24["total_s"][0] - 1.25) < 1e-9
    assert abs(at30["total_s"][1] / at24["total_s"][1] - 1.25) < 1e-9


def test_render_time_estimate_measured_override():
    est = render_time_estimate(10.0, fps=24, renderer="pen-code",
                               measured_s_per_frame=(2.0, 3.0))
    assert est["total_s"] == (480.0, 720.0)
    assert est["source"] == "calibrated on this machine"


def test_render_time_estimate_unknown_renderer():
    try:
        render_time_estimate(10.0, renderer="no-such-renderer")
    except ValueError:
        return
    raise AssertionError("unknown renderer was accepted")


def test_calibrate_render_time():
    cal = calibrate_render_time(frames=4, width=160, height=90, fps=24)
    assert cal["frames"] == 4
    assert cal["measured_s_per_frame"] > 0
    assert cal["elapsed_s"] > 0
    assert cal["at_1080x1920_s_per_frame"] > cal["measured_s_per_frame"]
    assert cal["ffprobe"]["fps"] == 24.0
    assert cal["note"] == "encode only, not frame rendering"


def test_mux_audio_end_to_end():
    # Audit 2026-12-08 (run 6/6): mux_audio was public API (__all__)
    # with no caller and no test. Mux the demo's own silent mp4 with
    # its own wav: video stream copied, audio lands, ffprobe agrees.
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "film_demo_out")
    video = os.path.join(out_dir, "export_demo.mp4")
    audio = os.path.join(out_dir, "audio_demo.wav")
    if not (os.path.exists(video) and os.path.exists(audio)):
        raise AssertionError("demo media missing: %s %s" % (video, audio))
    before = ffprobe_info(video)
    assert before["video_codec"] == "h264"
    assert before["has_audio"] is False
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "muxed.mp4")
        assert mux_audio(video, audio, out) == out
        assert os.path.exists(out) and os.path.getsize(out) > 0
        info = ffprobe_info(out)
        assert info["video_codec"] == before["video_codec"]
        assert info["has_audio"] is True
        assert info["audio_codec"] == "aac"
        assert abs(info["duration_s"] - before["duration_s"]) < 0.05


# --- Export doctor (kajisho5/ffmpeg-skill study) -------------------------

def _fake_probe(ffmpeg="8.1.2", ffprobe="8.1.2", encoders=None,
                filters=None, apps=None):
    """A probe dict as export_doctor_probe returns it, fully present
    unless a part is overridden (None = the tool/list could not be
    probed; False = probed and absent)."""
    return {"ffmpeg": ffmpeg, "ffprobe": ffprobe,
            "encoders": (encoders if encoders is not None
                         else {e: True for e in EXPORT_DOCTOR_ENCODERS}),
            "filters": (filters if filters is not None
                        else {f: True for f in EXPORT_DOCTOR_FILTERS}),
            "apps": (apps if apps is not None
                     else {a: False for a in EXPORT_DOCTOR_APPS}),
            "notes": []}


def test_export_doctor_plan_defaults_and_unknown_tool():
    plan = export_doctor_plan()
    assert set(plan["tools"]) == set(EXPORT_DOCTOR_TOOLS)
    assert set(plan["encoders"]) == set(EXPORT_DOCTOR_ENCODERS)
    assert set(plan["filters"]) == set(EXPORT_DOCTOR_FILTERS)
    assert plan["apps"] == list(EXPORT_DOCTOR_APPS)
    small = export_doctor_plan(tools=["mux_audio"], include_apps=False)
    assert small["tools"] == ["mux_audio"]
    assert small["encoders"] == ["aac"]
    assert small["filters"] == []
    assert small["apps"] == []
    try:
        export_doctor_plan(tools=["nope"])
    except ValueError as exc:
        assert "nope" in str(exc)
    else:
        raise AssertionError("expected ValueError for unknown tool")


def test_export_doctor_all_present_is_ok():
    plan = export_doctor_plan()
    check = export_doctor_check(plan, _fake_probe())
    assert check["ok"] is True
    assert check["findings"] == []
    for name, tool in check["tools"].items():
        assert tool["usable"] is True, name
        assert tool["missing"] == [] and tool["unknown"] == []
    report = export_doctor_report(plan, check)
    assert report["ok"] is True
    assert report["components"]["ffmpeg"] == "8.1.2"
    assert report["components"]["encoders"]["libx264"] is True
    assert report["summary"].startswith("8/8 export tools usable")
    assert export_doctor_text(report).startswith("Done: ")
    import json as _json
    _json.dumps(report)  # the report must be JSON-serialisable


def test_export_doctor_ffmpeg_missing_is_unknown_not_missing():
    # ffmpeg absent: the binary itself is knowable missing, so a
    # tool that needs it is unusable — but the encoder/filter lists
    # were never read, so those components are unknown (None), not
    # missing (False): the ffmpeg-skill rule. ffprobe is still
    # present, so its tools stay usable.
    probe = _fake_probe(ffmpeg=None,
                        encoders={e: None for e in EXPORT_DOCTOR_ENCODERS},
                        filters={f: None for f in EXPORT_DOCTOR_FILTERS})
    plan = export_doctor_plan()
    check = export_doctor_check(plan, probe)
    assert check["ok"] is False
    assert check["tools"]["frames_to_mp4"]["usable"] is False
    assert check["tools"]["frames_to_mp4"]["missing"] == ["ffmpeg"]
    assert check["tools"]["frames_to_mp4"]["unknown"] == ["libx264"]
    assert check["tools"]["verify_output"]["usable"] is True
    assert check["tools"]["ffprobe_info"]["usable"] is True
    kinds = {f["tool"]: f["kind"] for f in check["findings"]}
    assert kinds["frames_to_mp4"] == "tool-unusable"
    assert "verify_output" not in kinds
    # Pure unknown: ffmpeg answers, but the encoder listing could
    # not be read — then nothing is missing, the tool is unknown,
    # and the finding is a warning, not an error.
    probe2 = _fake_probe(
        encoders={e: None for e in EXPORT_DOCTOR_ENCODERS})
    check2 = export_doctor_check(plan, probe2)
    assert check2["tools"]["frames_to_mp4"]["usable"] == "unknown"
    assert check2["tools"]["frames_to_mp4"]["missing"] == []
    assert check2["tools"]["frames_to_mp4"]["unknown"] == ["libx264"]
    assert check2["tools"]["youtube_export"]["usable"] == "unknown"
    kinds2 = {f["tool"]: (f["kind"], f["severity"])
              for f in check2["findings"]}
    assert kinds2["frames_to_mp4"] == ("tool-unknown", "warning")
    text2 = export_doctor_text(export_doctor_report(plan, check2))
    assert text2.startswith("Failed: ")
    assert "frames_to_mp4: UNKNOWN (could not probe libx264)" in text2


def test_export_doctor_libx264_missing_blocks_only_its_tools():
    encoders = {e: True for e in EXPORT_DOCTOR_ENCODERS}
    encoders["libx264"] = False
    plan = export_doctor_plan()
    check = export_doctor_check(plan, _fake_probe(encoders=encoders))
    assert check["ok"] is False
    assert check["tools"]["frames_to_mp4"]["usable"] is False
    assert check["tools"]["frames_to_mp4"]["missing"] == ["libx264"]
    # youtube_export falls back to the libx265 alternative.
    assert check["tools"]["youtube_export"]["usable"] is True
    # tiktok_hd has no alternative for libx264.
    assert check["tools"]["tiktok_hd"]["usable"] is False
    # loudnorm and mux need only the loudnorm filter / aac.
    assert check["tools"]["delivery_loudnorm"]["usable"] is True
    assert check["tools"]["mux_audio"]["usable"] is True
    kinds = {f["tool"]: (f["kind"], f["severity"])
             for f in check["findings"]}
    assert kinds["frames_to_mp4"] == ("tool-unusable", "error")
    text = export_doctor_text(export_doctor_report(plan, check))
    assert "frames_to_mp4: UNUSABLE (missing libx264)" in text


def test_export_doctor_loudnorm_filter_missing():
    filters = {f: True for f in EXPORT_DOCTOR_FILTERS}
    filters["loudnorm"] = False
    plan = export_doctor_plan()
    check = export_doctor_check(plan, _fake_probe(filters=filters))
    assert check["tools"]["delivery_loudnorm"]["usable"] is False
    assert check["tools"]["delivery_loudnorm"]["missing"] == ["loudnorm"]
    assert check["tools"]["frames_to_mp4"]["usable"] is True
    assert check["tools"]["tiktok_hd"]["usable"] is True


def test_export_doctor_ffprobe_missing_blocks_only_probe_tools():
    plan = export_doctor_plan()
    check = export_doctor_check(plan, _fake_probe(ffprobe=None))
    assert check["tools"]["verify_output"]["usable"] is False
    assert check["tools"]["ffprobe_info"]["usable"] is False
    assert check["tools"]["calibrate_render_time"]["usable"] is False
    assert check["tools"]["frames_to_mp4"]["usable"] is True
    assert check["tools"]["mux_audio"]["usable"] is True


def test_export_doctor_text_names_apps_and_findings():
    probe = _fake_probe(apps={"blender": True, "natron": False,
                              "opentoonz": False, "synfig": False,
                              "krita": True, "manim": False})
    plan = export_doctor_plan()
    text = export_doctor_text(export_doctor_report(
        plan, export_doctor_check(plan, probe)))
    assert "local film apps present: blender, krita" in text
    bad = _fake_probe(ffmpeg=None,
                      encoders={e: None for e in EXPORT_DOCTOR_ENCODERS},
                      filters={f: None for f in EXPORT_DOCTOR_FILTERS})
    bad["notes"] = ["ffmpeg not found on PATH"]
    bad_text = export_doctor_text(export_doctor_report(
        plan, export_doctor_check(plan, bad)))
    assert "note: ffmpeg not found on PATH" in bad_text
    assert "local film apps present: none" in bad_text


def test_rtl_drawtext_filter_burns_shaped_visual_text():
    from film_typography import rtl_caption_ffmpeg_text
    text = "اللهم صل على محمد"
    filt = rtl_drawtext_filter(text)
    assert filt.startswith("drawtext=text='")
    assert rtl_caption_ffmpeg_text(text) in filt
    assert "اللهم صل على محمد" not in filt  # never the raw logical text
    assert "fontsize=60" in filt
    assert "fontcolor=white" in filt
    filt = rtl_drawtext_filter(text, fontfile="/usr/share/fonts/amiri.ttf",
                               fontsize=72, x="100", y="1200")
    assert "fontfile='/usr/share/fonts/amiri.ttf'" in filt
    assert "fontsize=72" in filt and "x=100" in filt and "y=1200" in filt


def test_rtl_drawtext_filter_latin_passes_through_and_escapes():
    filt = rtl_drawtext_filter("Hello: world 50%")
    assert "text='Hello\\: world 50\\%'" in filt
    assert rtl_drawtext_filter("Plain line") == (
        "drawtext=text='Plain line':fontsize=60:"
        "x=(w-text_w)/2:y=h*0.62:fontcolor=white:borderw=2:"
        "bordercolor=black")


def test_export_doctor_live_probe_on_this_machine():
    # The real probe on this VM: ffmpeg/ffprobe 8.1.2 with every
    # encoder and filter the export path needs, so the live report
    # must be ok — and the probe must never report a component as
    # unknown once ffmpeg has answered.
    plan = export_doctor_plan()
    probe = export_doctor_probe(plan)
    assert probe["ffmpeg"] is not None, probe
    assert probe["ffprobe"] is not None, probe
    assert probe["encoders"]["libx264"] is True, probe
    assert probe["encoders"]["libx265"] is True, probe
    assert probe["encoders"]["aac"] is True, probe
    assert probe["filters"]["loudnorm"] is True, probe
    assert probe["filters"]["tmix"] is True, probe
    assert probe["filters"]["select"] is True, probe
    assert probe["filters"]["unsharp"] is True, probe
    assert all(v is not None for v in probe["encoders"].values())
    assert all(v is not None for v in probe["filters"].values())
    check = export_doctor_check(plan, probe)
    assert check["ok"] is True, check
    assert check["findings"] == []


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
