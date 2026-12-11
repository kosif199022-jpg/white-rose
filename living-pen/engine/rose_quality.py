"""Render quality gates for finished Red Rose / Living Pen pieces.

Distils the *criteria* of the owner's repo
``teach/repos/red-rose-outputs.md`` —
kosif199022-jpg/red-rose-outputs (private; **no licence declared** —
criteria only, written from scratch, no code or media copied).

The source repo is an outputs/trials archive: no source code, no
verified media file was ever retrieved from it. What is taken is the
quality-gate discipline documented in the lesson: a finished piece is
judged by measurement against a recorded reference, the gate reports
honestly what it did NOT check, and a gate that never rejects is not
a gate.

Checks implemented here (measurements on files the caller supplies;
no media is copied into the engine):
- file exists, is non-empty, and is a readable image or video;
- frame count matches the expected count (video, via ffprobe);
- resolution matches the expected size exactly, and width/height are
  even (video encoders require even dimensions);
- aspect ratio matches the expected ratio within tolerance;
- audio stream presence matches the expectation (video);
- first frame is not black (mean luminance of the decoded first
  frame above a small threshold);
- still images: size, even dimensions, and not-black check via PIL.

The report carries ``not_checked`` honestly: when ffprobe/ffmpeg is
absent, video checks are reported as not checked rather than passed.
``ok=True`` means "passed everything that was checked", never "perfect".

Stdlib + ffprobe/ffmpeg when available + Pillow for images.
Deterministic. Strict input validation.

Run:  PYTHONPATH=engine python3 engine/rose_quality.py
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

IMAGE_EXTS = frozenset({".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"})
VIDEO_EXTS = frozenset({".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"})
BLACK_LUMA_THRESHOLD = 8.0      # mean luma below this counts as black
ASPECT_TOLERANCE = 0.002


@dataclass
class GateReport:
    """A quality-gate verdict: ok / issues / warns / not_checked / details."""

    ok: bool
    issues: list = field(default_factory=list)
    warns: list = field(default_factory=list)
    not_checked: list = field(default_factory=list)
    details: dict = field(default_factory=dict)

    def as_dict(self):
        return {"ok": self.ok, "issues": list(self.issues),
                "warns": list(self.warns),
                "not_checked": list(self.not_checked),
                "details": dict(self.details)}


def _validate_path(path):
    if isinstance(path, (str, os.PathLike)):
        p = Path(path)
    else:
        raise ValueError("path must be a string or Path")
    if not p.is_file():
        raise FileNotFoundError(f"no such file: {p}")
    if p.stat().st_size == 0:
        raise ValueError(f"file is empty: {p}")
    return p


def _probe_video(path):
    """ffprobe JSON for one video file. Raises RuntimeError if unavailable."""
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        raise RuntimeError("ffprobe is not available")
    cmd = [ffprobe, "-v", "error", "-count_frames", "-show_entries",
           "format=duration:stream=index,codec_type,codec_name,width,height,"
           "avg_frame_rate,nb_read_frames",
           "-of", "json", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {proc.stderr.strip()[:200]}")
    return json.loads(proc.stdout)


def _first_frame_mean_luma(path):
    """Decode the first video frame and return its mean luminance (0-255).

    Returns None when ffmpeg is unavailable or decoding fails.
    """
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        return None
    try:
        from PIL import Image
    except ImportError:
        return None
    with tempfile.TemporaryDirectory(prefix="rose_quality_") as tmp:
        frame = os.path.join(tmp, "first.png")
        cmd = [ffmpeg, "-v", "error", "-y", "-i", str(path),
               "-frames:v", "1", frame]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if proc.returncode != 0 or not os.path.exists(frame):
            return None
        with Image.open(frame) as img:
            grey = img.convert("L")
            pixels = list(grey.getdata())
        return sum(pixels) / len(pixels) if pixels else None


def _image_mean_luma(path):
    from PIL import Image
    with Image.open(path) as img:
        grey = img.convert("L")
        pixels = list(grey.getdata())
    return sum(pixels) / len(pixels) if pixels else 0.0


def _check_even_dimensions(width, height, issues):
    if width % 2 or height % 2:
        issues.append(
            f"odd dimension {width}x{height}: video encoders require "
            "even width and height (yuv420p)")


def gate_video(path, *, expected_width=None, expected_height=None,
               expected_frames=None, expected_audio=None,
               expected_fps=None, check_first_frame=True):
    """Quality-gate one video file. Returns a :class:`GateReport`.

    ``expected_audio``: True means an audio stream must be present,
    False means there must be none, None means do not check.
    """
    p = _validate_path(path)
    for name, value in (("expected_width", expected_width),
                        ("expected_height", expected_height),
                        ("expected_frames", expected_frames)):
        if value is not None and (not isinstance(value, int) or isinstance(value, bool)
                                  or value <= 0):
            raise ValueError(f"{name} must be a positive int or None")
    if expected_fps is not None and (not isinstance(expected_fps, (int, float))
                                     or isinstance(expected_fps, bool)
                                     or expected_fps <= 0):
        raise ValueError("expected_fps must be a positive number or None")
    if expected_audio is not None and not isinstance(expected_audio, bool):
        raise ValueError("expected_audio must be bool or None")

    issues, warns, not_checked, details = [], [], [], {}
    try:
        data = _probe_video(p)
    except RuntimeError as exc:
        not_checked.append(f"video probe unavailable: {exc}")
        return GateReport(ok=False, issues=["video could not be probed"],
                          not_checked=not_checked, details=details)

    streams = data.get("streams", [])
    videos = [s for s in streams if s.get("codec_type") == "video"]
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    if len(videos) != 1:
        issues.append(f"expected exactly one video stream, found {len(videos)}")
        return GateReport(ok=False, issues=issues, not_checked=not_checked,
                          details=details)
    v = videos[0]
    width, height = int(v["width"]), int(v["height"])
    details["size"] = (width, height)
    details["codec"] = v.get("codec_name")
    if data.get("format", {}).get("duration"):
        details["duration_s"] = float(data["format"]["duration"])

    # Frame count.
    raw_frames = v.get("nb_read_frames")
    frames = int(raw_frames) if raw_frames not in (None, "N/A") else None
    if frames is None:
        not_checked.append("frame count (ffprobe did not report nb_read_frames)")
    else:
        details["frames"] = frames
        if expected_frames is not None and frames != expected_frames:
            issues.append(f"frame count {frames} != expected {expected_frames}")

    # Frame rate.
    try:
        fps = float(Fraction(v["avg_frame_rate"]))
    except (KeyError, ValueError, ZeroDivisionError):
        fps = None
    if fps is None or not math.isfinite(fps) or fps <= 0:
        not_checked.append("frame rate (unreadable avg_frame_rate)")
    else:
        details["fps"] = fps
        if expected_fps is not None and abs(fps - expected_fps) > 0.02:
            issues.append(f"fps {fps} != expected {expected_fps}")

    # Resolution: exact match, even dimensions, aspect ratio.
    if expected_width is not None and width != expected_width:
        issues.append(f"width {width} != expected {expected_width}")
    if expected_height is not None and height != expected_height:
        issues.append(f"height {height} != expected {expected_height}")
    _check_even_dimensions(width, height, issues)
    if expected_width and expected_height:
        expected_aspect = expected_width / expected_height
        aspect = width / height
        details["aspect"] = round(aspect, 4)
        if abs(aspect - expected_aspect) > ASPECT_TOLERANCE:
            issues.append(f"aspect {aspect:.4f} != expected {expected_aspect:.4f}")

    # Audio stream presence.
    details["has_audio"] = len(audios) > 0
    if expected_audio is True and not audios:
        issues.append("expected an audio stream but found none")
    if expected_audio is False and audios:
        issues.append("expected no audio stream but found one")

    # First frame must not be black.
    if check_first_frame:
        luma = _first_frame_mean_luma(p)
        if luma is None:
            not_checked.append("first-frame black check (ffmpeg/Pillow unavailable)")
        else:
            details["first_frame_mean_luma"] = round(luma, 2)
            if luma < BLACK_LUMA_THRESHOLD:
                issues.append(
                    f"first frame is black (mean luma {luma:.1f} < "
                    f"{BLACK_LUMA_THRESHOLD})")

    return GateReport(ok=not issues, issues=issues, warns=warns,
                      not_checked=not_checked, details=details)


def gate_image(path, *, expected_width=None, expected_height=None,
               check_not_black=True):
    """Quality-gate one still image (PIL). Returns a :class:`GateReport`."""
    p = _validate_path(path)
    for name, value in (("expected_width", expected_width),
                        ("expected_height", expected_height)):
        if value is not None and (not isinstance(value, int) or isinstance(value, bool)
                                  or value <= 0):
            raise ValueError(f"{name} must be a positive int or None")
    issues, warns, not_checked, details = [], [], [], {}
    try:
        from PIL import Image
    except ImportError:
        return GateReport(ok=False, issues=["Pillow is not available"],
                          not_checked=["image checks need Pillow"])
    try:
        with Image.open(p) as img:
            width, height = img.size
            fmt = img.format
    except Exception as exc:  # unreadable image file
        return GateReport(ok=False, issues=[f"unreadable image: {exc}"],
                          not_checked=not_checked, details=details)
    details["size"] = (width, height)
    details["format"] = fmt
    if expected_width is not None and width != expected_width:
        issues.append(f"width {width} != expected {expected_width}")
    if expected_height is not None and height != expected_height:
        issues.append(f"height {height} != expected {expected_height}")
    _check_even_dimensions(width, height, issues)
    if check_not_black:
        luma = _image_mean_luma(p)
        details["mean_luma"] = round(luma, 2)
        if luma < BLACK_LUMA_THRESHOLD:
            issues.append(f"image is black (mean luma {luma:.1f} < "
                          f"{BLACK_LUMA_THRESHOLD})")
    return GateReport(ok=not issues, issues=issues, warns=warns,
                      not_checked=not_checked, details=details)


def gate_piece(path, **kwargs):
    """Dispatch by extension: video files to :func:`gate_video`,
    images to :func:`gate_image`. Raises ValueError for other types."""
    p = _validate_path(path)
    suffix = p.suffix.lower()
    if suffix in VIDEO_EXTS:
        return gate_video(p, **kwargs)
    if suffix in IMAGE_EXTS:
        # Video-only kwargs are not accepted for images.
        video_only = {"expected_frames", "expected_audio", "expected_fps",
                      "check_first_frame"}
        bad = video_only & set(kwargs)
        if bad:
            raise ValueError(f"video-only options for an image: {sorted(bad)}")
        return gate_image(p, **kwargs)
    raise ValueError(f"unsupported media type: {suffix or '(no extension)'}")


# ---------------------------------------------------------------------------
# Demo / self-check
# ---------------------------------------------------------------------------

def _demo():
    from PIL import Image, ImageDraw

    out = Path(__file__).resolve().parent / "rose_quality_demo_out"
    out.mkdir(exist_ok=True)
    checks = []

    # Good image: 1080x1920, dark ground, bright text-like bar (not black).
    good = out / "good.png"
    img = Image.new("RGB", (1080, 1920), (26, 18, 11))
    draw = ImageDraw.Draw(img)
    draw.rectangle([100, 900, 980, 1100], fill=(212, 175, 55))
    img.save(good)
    report = gate_piece(good, expected_width=1080, expected_height=1920)
    assert report.ok, report.as_dict()
    checks.append(f"gate good image: ok=True size={report.details['size']} "
                  f"mean_luma={report.details['mean_luma']}")

    # Bad image: odd width, black.
    bad = out / "bad.png"
    Image.new("RGB", (1081, 1920), (0, 0, 0)).save(bad)
    report = gate_piece(bad, expected_width=1080, expected_height=1920)
    assert not report.ok and len(report.issues) >= 3, report.as_dict()
    checks.append(f"gate bad image: ok=False issues={len(report.issues)}")
    for issue in report.issues:
        checks.append(f"  ISSUE: {issue}")

    # Video: 2s, 24 fps, 640x360, colour bars (not black), no audio.
    video = out / "test.mp4"
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        cmd = [ffmpeg, "-v", "error", "-y", "-f", "lavfi",
               "-i", "testsrc=duration=2:size=640x360:rate=24",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        assert proc.returncode == 0, proc.stderr[:300]
        report = gate_piece(video, expected_width=640, expected_height=360,
                            expected_frames=48, expected_audio=False,
                            expected_fps=24)
        assert report.ok, report.as_dict()
        checks.append(f"gate good video: ok=True frames={report.details['frames']} "
                      f"fps={report.details['fps']} "
                      f"first_frame_luma={report.details['first_frame_mean_luma']}")
        # Wrong expectation must fail the gate.
        report = gate_piece(video, expected_frames=24, expected_audio=True)
        assert not report.ok and len(report.issues) == 2, report.as_dict()
        checks.append(f"gate video wrong expectations: ok=False issues={report.issues}")
    else:
        checks.append("ffmpeg missing: video checks skipped (reported honestly)")

    for line in checks:
        print(line)
    print("checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(_demo())
