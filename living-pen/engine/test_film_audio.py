"""Tests for film_audio. Run: python3 -m pytest test_film_audio.py
or: python3 test_film_audio.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_audio import (beat_grid, db_to_gain, ffmpeg_mux_command,
                        impact, mix_plan, mix_tracks, music_bed,
                        whoosh, write_wav)


def test_beat_grid_spacing_and_count():
    beats = beat_grid(120.0, 2.0)
    assert beats[0] == 0.0
    assert len(beats) == 4  # 0, 0.5, 1.0, 1.5
    assert all(abs(b - a - 0.5) < 1e-6
               for a, b in zip(beats, beats[1:]))


def test_beat_grid_rejects_bad_bpm():
    try:
        beat_grid(0.0, 2.0)
    except ValueError:
        return
    raise AssertionError("zero bpm accepted")


def test_db_to_gain_values():
    assert abs(db_to_gain(0.0) - 1.0) < 1e-9
    assert abs(db_to_gain(-20.0) - 0.1) < 1e-9
    assert abs(db_to_gain(20.0) - 10.0) < 1e-9


def test_music_bed_length_level_deterministic():
    sr = 8000
    a = music_bed(bpm=120.0, duration=2.0, sr=sr)
    b = music_bed(bpm=120.0, duration=2.0, sr=sr)
    assert len(a) == 2 * sr
    assert np.array_equal(a, b)
    assert np.max(np.abs(a)) <= 0.5 + 1e-9
    assert np.max(np.abs(a)) > 0.05  # actually sounds


def test_whoosh_shape_and_length():
    sr = 8000
    w = whoosh(duration=0.6, sr=sr)
    assert len(w) == int(0.6 * sr)
    assert abs(w[0]) < 0.05 and abs(w[-1]) < 0.05  # fades in and out
    assert np.max(np.abs(w)) > 0.1


def test_impact_decays():
    sr = 8000
    y = impact(duration=0.5, sr=sr)
    assert len(y) == int(0.5 * sr)
    first = np.max(np.abs(y[:100]))
    last = np.max(np.abs(y[-100:]))
    assert first > last * 3


def test_mix_plan_ordering():
    plan = mix_plan()
    assert plan["voice"] > plan["sfx"] > plan["music"]
    assert plan["voice_db"] == -12.0


def test_mix_tracks_offsets_and_no_clip():
    sr = 8000
    music = np.full(sr, 0.5)
    sfx = np.full(sr // 2, 0.5)
    mix = mix_tracks({"music": (music, 0.0), "sfx": (sfx, 0.5)}, sr=sr)
    assert len(mix) == sr
    assert np.max(np.abs(mix)) <= 0.89 + 1e-9
    # The second half has both tracks, so it is louder than the first.
    assert np.max(np.abs(mix[sr // 2:])) >= np.max(np.abs(mix[:sr // 2]))


def test_write_wav_round_trip(tmp_path=None):
    import tempfile
    from scipy.io import wavfile
    sr = 8000
    y = music_bed(bpm=120.0, duration=0.5, sr=sr)
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "t.wav")
        write_wav(path, y, sr)
        sr2, data = wavfile.read(path)
        assert sr2 == sr and len(data) == len(y)
        assert data.dtype == np.int16


def test_ffmpeg_mux_command_shape():
    cmd = ffmpeg_mux_command("v.mp4", "a.wav", "out.mp4")
    assert cmd[0] == "ffmpeg" and cmd[-1] == "out.mp4"
    assert "-c:v" in cmd and "copy" in cmd
    assert "-c:a" in cmd and "aac" in cmd
    assert "+faststart" in " ".join(cmd)


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
