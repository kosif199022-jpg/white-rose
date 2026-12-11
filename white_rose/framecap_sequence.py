"""Produce byte-exact review stills from a rendered White Rose PNG sequence."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import BadZipFile, ZIP_STORED, ZipFile

from PIL import Image

from .framecap import framecap_compile

MAX_ARCHIVE = 128 * 1024 * 1024
MAX_PNG = 12 * 1024 * 1024
MAX_STILLS = 128
MAX_MANIFEST = 64 * 1024


def _sequence(z):
    entries = z.infolist()
    if not 2 <= len(entries) <= 721 or any(
            e.compress_type != ZIP_STORED or e.flag_bits & 1 for e in entries):
        raise ValueError("expected a White Rose PNG sequence archive")
    meta = z.getinfo("sequence.json")
    if meta.file_size > MAX_MANIFEST:
        raise ValueError("sequence manifest too large")
    manifest = json.loads(z.read(meta))
    if not isinstance(manifest, dict):
        raise ValueError("invalid sequence manifest")
    n, fps, xy = (manifest.get(k) for k in ("frames", "fps", "canvas"))
    if not (type(n) is int and 1 <= n <= 720 and type(fps) is int and 1 <= fps <= 120
            and isinstance(xy, list) and len(xy) == 2
            and all(type(v) is int and 16 <= v <= 4096 for v in xy)
            and xy[0] * xy[1] <= 8_500_000
            and manifest.get("codec") == "png" and manifest.get("alpha") is True):
        raise ValueError("invalid PNG sequence rate, canvas or frame count")
    expected = ["sequence.json"] + [f"frames/frame-{i:06d}.png" for i in range(1, n + 1)]
    if sorted(expected) != sorted(z.namelist()):
        raise ValueError("sequence entries do not match frame count")
    return n, fps, tuple(xy)


def _plan(job, n, fps, xy):
    if not isinstance(job, dict) or not isinstance(job.get("jobs"), list) or not 1 <= len(job["jobs"]) <= 16:
        raise ValueError("a review requires 1–16 capture jobs")
    duration = n / fps
    jobs = []
    for row in job["jobs"]:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not re.fullmatch(
                r"[A-Za-z][A-Za-z0-9_-]{0,31}", row["id"]):
            raise ValueError("invalid review job ID")
        start, end = row.get("start_s"), row.get("end_s")
        if not (type(start) in (int, float) and type(end) in (int, float)
                and 0 <= start < end <= duration):
            raise ValueError("capture window outside the sequence")
        times = row.get("requested_times")
        if not (isinstance(times, list) and 1 <= len(times) <= MAX_STILLS
                and all(type(t) in (int, float) and 0 <= t < duration for t in times)):
            raise ValueError("expected explicit capture times inside the sequence")
        jobs.append({"id": row["id"], "start_s": start, "end_s": end,
                     "requested_times": times, "width": xy[0], "height": xy[1]})
    if sum(len(x["requested_times"]) for x in jobs) > MAX_STILLS:
        raise ValueError("review exceeds 128 stills")
    result = framecap_compile(job.get("title"), jobs, duration, fps=fps)
    blocking = ("quantise_over", "duplicate_captures", "out_of_range", "collisions",
                "unsafe_names", "duplicate_jobs", "outside")
    bad = [k for k in blocking if result["stats"][k]]
    if bad:
        raise ValueError("invalid capture schedule: " + ", ".join(bad))
    return result


def export_review_frames(job, source, output):
    """Write a new review ZIP; source PNG bytes are never re-encoded."""
    source, output = Path(source), Path(output)
    if (source.suffix.lower() != ".zip" or not source.is_file()
            or source.stat().st_size > MAX_ARCHIVE):
        raise ValueError("expected a local PNG sequence ZIP no larger than 128 MiB")
    if output.suffix.lower() != ".zip" or output.exists():
        raise ValueError("pick a new .zip output")
    with ZipFile(source) as sequence:
        n, fps, xy = _sequence(sequence)
        plan = _plan(job, n, fps, xy)
        report = {"fps": fps, "canvas": list(xy), "source_frames": n,
                  "plan_sha256": plan["sha256"], "frames": []}
        written = 0
        with output.open("xb") as target:
            try:
                with ZipFile(target, "w") as archive:
                    for row in plan["schedule"]:
                        entry = sequence.getinfo(f"frames/frame-{row['frame']+1:06d}.png")
                        written += entry.file_size
                        if entry.file_size > MAX_PNG or written > MAX_ARCHIVE:
                            raise ValueError("selected PNGs exceed the review byte budget")
                        raw = sequence.read(entry)
                        with Image.open(BytesIO(raw), formats=["PNG"]) as image:
                            if image.size != xy or image.mode != "RGBA" or image.is_animated:
                                raise ValueError("selected PNG differs from the sequence canvas or RGBA contract")
                            image.load()
                        archive.writestr(row["filename"], raw)
                        report["frames"].append({
                            "filename": row["filename"], "frame": row["frame"],
                            "time_s": row["frame"] / fps, "job": row["job_id"],
                            "sha256": hashlib.sha256(raw).hexdigest(),
                        })
                    archive.writestr("review.json", json.dumps(report, ensure_ascii=False))
            except Exception:
                target.close()
                output.unlink(missing_ok=True)
                raise
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as job:
            data = job.read(MAX_MANIFEST + 1)
        if len(data) > MAX_MANIFEST:
            raise ValueError("review job JSON exceeds 64 KiB")
        report = export_review_frames(json.loads(data), args.source, args.output)
        print(json.dumps(report, ensure_ascii=False))
    except (OSError, ValueError, KeyError, BadZipFile) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
