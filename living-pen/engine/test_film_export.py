"""Tests for film_export. Run: python3 -m pytest test_film_export.py
or: python3 test_film_export.py"""
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_export import (VERTICAL_9_16, WIDESCREEN_16_9, export_preset,
                         ffmpeg_available, ffprobe_info, frames_to_mp4,
                         verify_output)


def _tiny_preset():
    return {"width": 64, "height": 96, "fps": 24,
            "vcodec": "libx264", "pix_fmt": "yuv420p", "crf": 20,
            "acodec": "aac", "audio_bitrate": "192k"}


def _frames(n=6, w=64, h=96):
    out = []
    for i in range(n):
        f = np.zeros((h, w, 3), dtype=np.uint8)
        f[:, :, 1] = 100 + i * 10
        f[10 + i * 5:30 + i * 5, 10:40] = (255, 220, 120)
        out.append(f)
    return out


def test_presets_have_expected_sizes():
    assert (VERTICAL_9_16["width"], VERTICAL_9_16["height"]) == (1080, 1920)
    assert (WIDESCREEN_16_9["width"], WIDESCREEN_16_9["height"]) == (1920, 1080)
    assert VERTICAL_9_16["fps"] == 24
    assert VERTICAL_9_16["vcodec"] == "libx264"
    assert VERTICAL_9_16["pix_fmt"] == "yuv420p"


def test_export_preset_known_and_unknown():
    assert export_preset("9:16")["width"] == 1080
    assert export_preset("16:9")["height"] == 1080
    try:
        export_preset("4:3")
    except ValueError:
        return
    raise AssertionError("unknown preset accepted")


def test_ffmpeg_available():
    assert ffmpeg_available()


def test_frames_to_mp4_and_ffprobe():
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "t.mp4")
        frames_to_mp4(_frames(), path, _tiny_preset())
        assert os.path.getsize(path) > 1000
        info = ffprobe_info(path)
        assert info["width"] == 64 and info["height"] == 96
        assert abs(info["fps"] - 24.0) < 0.5
        assert info["video_codec"] == "h264"
        assert not info["has_audio"]
        assert info["duration_s"] is not None and info["duration_s"] > 0.2


def test_verify_output_ok_and_bad():
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "t.mp4")
        frames_to_mp4(_frames(), path, _tiny_preset())
        report = verify_output(path, _tiny_preset(), expect_audio=False,
                               min_duration_s=0.2)
        assert report["ok"], report["checks"]
        bad = verify_output(path, VERTICAL_9_16, expect_audio=False)
        assert not bad["ok"]
        assert not bad["checks"]["resolution"]


def test_frames_to_mp4_rejects_empty():
    with tempfile.TemporaryDirectory() as d:
        try:
            frames_to_mp4([], os.path.join(d, "t.mp4"), _tiny_preset())
        except ValueError:
            return
        raise AssertionError("empty frames accepted")


def test_frames_to_mp4_rejects_wrong_shape():
    with tempfile.TemporaryDirectory() as d:
        bad = [np.zeros((10, 10, 3), dtype=np.uint8)]
        try:
            frames_to_mp4(bad, os.path.join(d, "t.mp4"), _tiny_preset())
        except ValueError:
            return
        raise AssertionError("wrong frame shape accepted")


def test_ffprobe_missing_file_raises():
    try:
        ffprobe_info("/tmp/does-not-exist-film-export.mp4")
    except RuntimeError:
        return
    raise AssertionError("missing file did not raise")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
