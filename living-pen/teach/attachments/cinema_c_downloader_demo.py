#!/usr/bin/env python3
"""Cinema C V31 download-plan verifier (original demo for the Living Pen).

Implements one key idea from the Cinema C downloader: before any download
runs, build the exact yt-dlp command, validate the output directory, and
after a file lands, verify its streams with ffprobe when present, falling
back to container-header parsing when ffprobe is absent.

This is an original implementation written for the lesson; it does not
copy the shell script. It performs no network download: it plans the
command, then verifies a locally generated sample clip the same way a
real download would be verified.
"""

import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

# --- Selectors (same *idea* as Cinema C: prefer separate best video+audio
# merged to mp4, with graceful fallbacks) --------------------------------
BEST_SELECTOR = (
    "bv*[ext=mp4][vcodec^=avc1]+ba[ext=m4a]"
    "/bv*[ext=mp4]+ba/b[ext=mp4]/best"
)


def selector_for_height(height: int) -> str:
    """Height-capped selector: never silently exceed the requested cap."""
    return (
        f"bv*[height<={height}][ext=mp4][vcodec^=avc1]+ba[ext=m4a]"
        f"/bv*[height<={height}][ext=mp4]+ba"
        f"/b[height<={height}][ext=mp4]/b[height<={height}]"
    )


def validate_url(url: str) -> str:
    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError(f"invalid URL (must start with http:// or https://): {url!r}")
    return url


def validate_output_dir(path: str) -> Path:
    """Accept a relative or absolute dir; normalise to absolute and create it."""
    p = Path(path).expanduser()
    if not p.is_absolute():
        p = Path.cwd() / p
    p.mkdir(parents=True, exist_ok=True)
    if not os.access(p, os.W_OK):
        raise PermissionError(f"output directory is not writable: {p}")
    return p


def build_command(url: str, selector: str, out_dir: Path,
                  cookies: str | None = None,
                  allow_insecure_ssl: bool = True) -> list[str]:
    """Build the yt-dlp command for one download plan.

    The SSL workaround: on networks whose proxy presents a self-signed
    certificate, yt-dlp's verification fails. Adding the no-check flag
    keeps the same BEST selector while letting the download proceed.
    Use it only on networks you control/trust.
    """
    template = str(out_dir / "%(title).120B [%(id)s].%(ext)s")
    cmd = [
        "yt-dlp",
        "--no-playlist", "--continue", "--newline", "--no-part",
        "--concurrent-fragments", "8",
        "--retries", "10", "--fragment-retries", "10",
        "--extractor-retries", "3",
        "--socket-timeout", "30",
        "-f", selector,
        "-o", template,
        "--merge-output-format", "mp4",
    ]
    if allow_insecure_ssl:
        cmd.append("--no-check-certificates")
    if cookies:
        cookie_path = Path(cookies).expanduser()
        if not cookie_path.is_absolute():
            cookie_path = Path.cwd() / cookie_path
        if not cookie_path.is_file():
            raise FileNotFoundError(f"cookies file not found: {cookie_path}")
        first = cookie_path.read_text(errors="replace").splitlines()[0] \
            if cookie_path.stat().st_size else ""
        if first not in ("# Netscape HTTP Cookie File", "# HTTP Cookie File"):
            raise ValueError("cookies file must start with a Netscape/Mozilla header")
        cmd += ["--cookies", str(cookie_path)]
    cmd.append(url)
    return cmd


def parse_container_header(path: Path) -> dict:
    """Fallback verification without ffprobe: read the file's box headers.

    Returns the container brand (e.g. 'isom' for MP4) plus the size and
    whether a video track box ('trak' with 'vide' handler) is present.
    """
    data = path.read_bytes()[:1_048_576]
    info = {"container": None, "size_bytes": path.stat().st_size,
            "has_video_track": False}
    if len(data) >= 8:
        box_size, box_type = struct.unpack(">I4s", data[:8])
        if box_type == b"ftyp":
            info["container"] = data[8:12].decode("latin-1", "replace")
    # crude scan for a video handler box inside the first megabyte
    info["has_video_track"] = b"vide" in data
    return info


def verify_file(path: Path) -> dict:
    """Verify a downloaded file: ffprobe when available, headers otherwise."""
    if not path.is_file():
        return {"ok": False, "error": f"file does not exist: {path}"}
    if path.stat().st_size == 0:
        return {"ok": False, "error": "file is empty"}
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        proc = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries",
             "stream=codec_type,codec_name,width,height",
             "-show_entries", "format=format_name,duration",
             "-of", "json", str(path)],
            capture_output=True, text=True)
        if proc.returncode == 0:
            report = json.loads(proc.stdout or "{}")
            streams = report.get("streams", [])
            kinds = {s.get("codec_type") for s in streams}
            return {
                "ok": "video" in kinds,
                "method": "ffprobe",
                "format": report.get("format", {}).get("format_name"),
                "duration_s": report.get("format", {}).get("duration"),
                "streams": [(s.get("codec_type"), s.get("codec_name"),
                             s.get("width"), s.get("height")) for s in streams],
            }
        return {"ok": False, "method": "ffprobe",
                "error": proc.stderr.strip()[:200]}
    header = parse_container_header(path)
    return {"ok": header["container"] is not None and header["has_video_track"],
            "method": "header-parse (no ffprobe)", **header}


def make_sample_clip(path: Path) -> bool:
    """Generate a 1-second test clip with ffmpeg if available (local only)."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    proc = subprocess.run(
        [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
         "-f", "lavfi", "-i", "testsrc=duration=1:size=320x180:rate=30",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
         "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", str(path)],
        capture_output=True, text=True)
    return proc.returncode == 0 and path.is_file()


def main() -> int:
    url = "https://www.tiktok.com/@example/video/1234567890"
    out_dir = validate_output_dir("/tmp/cinema_c_demo_downloads")

    print("== Cinema C download-plan verifier ==")
    print(f"URL: {validate_url(url)}")
    print(f"Output dir (absolute): {out_dir}")

    best = build_command(url, BEST_SELECTOR, out_dir)
    print("\n[1] BEST plan command:")
    print("  " + " ".join(best))
    assert "--no-check-certificates" in best, "SSL workaround flag missing"
    assert BEST_SELECTOR in best, "BEST selector missing"
    print("  -> SSL workaround present, BEST selector present")

    capped = build_command(url, selector_for_height(480), out_dir)
    print("\n[2] 480p-capped plan selector:")
    print("  " + selector_for_height(480))
    assert "height<=480" in capped[capped.index("-f") + 1]
    assert "/best" not in " ".join(capped), "capped plan must not fall back to /best"
    print("  -> height cap respected, no bare /best fallback")

    sample = out_dir / "sample_clip.mp4"
    made = make_sample_clip(sample)
    print(f"\n[3] Sample clip generated by ffmpeg: {made} -> {sample}")
    report = verify_file(sample)
    print(f"    verification: {report}")
    assert report["ok"], f"sample clip failed verification: {report}"

    # Header-parse fallback path, exercised on the same file.
    header = parse_container_header(sample)
    print(f"\n[4] Header-parse fallback on the same file: {header}")
    assert header["container"] == "isom" and header["has_video_track"]

    print("\nAll checks passed (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
