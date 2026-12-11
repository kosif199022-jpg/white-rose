"""Compose licensed, nonrepeating local clips under unchanged AAC."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from fractions import Fraction

from .dua_delivery import GateError, _input, _sound, _tool


def _video(path, *, count=False):
    flags = ["-count_frames"] if count else []
    result, _ = _tool("ffprobe", [
        "-v", "error", "-protocol_whitelist", "file", "-f", "mov",
        "-select_streams", "v:0", *flags, "-show_entries",
        "stream=width,height,duration,nb_read_frames,avg_frame_rate,sample_aspect_ratio:"
        "stream_disposition=attached_pic", "-of", "json", path,
    ], timeout=90)
    streams = json.loads(result).get("streams", [])
    if len(streams) != 1 or streams[0].get("disposition", {}).get("attached_pic", 0):
        raise GateError("expected one readable video track, not a cover image")
    return streams[0]


def _fingerprint(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _video_fingerprint(path):
    """Identify copied video payload even in a different MP4/MOV container."""
    stdout, _ = _tool("ffmpeg", [
        "-v", "error", "-nostdin", "-xerror", "-protocol_whitelist", "file",
        "-f", "mov", "-i", path, "-map", "0:v:0", "-c:v", "copy",
        "-f", "streamhash", "-hash", "sha256", "-",
    ], timeout=90)
    match = re.fullmatch(r"0,v,SHA256=([0-9a-f]{64})", stdout.strip())
    if not match or match[1] == hashlib.sha256(b"").hexdigest():
        raise GateError("background has no verifiable video payload")
    return match[1]


def _history(values):
    # JSON callers should pass lists, not a string representing one digest.
    if isinstance(values, (str, bytes, dict)):
        raise GateError("usage history must be a sequence of digests")
    values = tuple(values)
    if len(values) > 10000:
        raise GateError("usage history exceeds 10000 digests")
    if any(not isinstance(v, str) or not re.fullmatch("[0-9a-f]{64}", v) for v in values):
        raise GateError("used hashes must be lowercase SHA-256 digests")
    return set(values)


def _segments(files, frames, fps, used, used_video):
    candidates = []
    seen = set(used)
    seen_video = set(used_video)
    for file in files:
        path = _input(file)
        digest = _fingerprint(path)
        if digest in seen:
            continue
        seen.add(digest)
        info = _video(path)
        if info.get("sample_aspect_ratio") not in (None, "N/A", "1:1"):
            raise GateError("background pixels must be square")
        if not 16 <= min(info["width"],info["height"]) or max(info["width"],info["height"])>4096:
            raise GateError("background dimensions must be within 16–4096 pixels")
        duration = Fraction(str(info["duration"]))
        video_digest = _video_fingerprint(path)
        if video_digest in seen_video:
            continue
        seen_video.add(video_digest)
        candidates.append((path, digest, duration, video_digest))
    picked = []
    for n in frames:
        index = min((i for i, c in enumerate(candidates)
                     if c[2] >= Fraction(n, fps)),
                    key=lambda i: candidates[i][2], default=None)
        if index is None:
            raise GateError("not enough unused, sufficiently long background clips")
        path, digest, _, video_digest = candidates.pop(index)
        picked.append((path, digest, n, video_digest))
    return picked


def render(source, files, frame_counts, output, *, fps=25, used=(), used_video=()):
    """Hard cuts, no text or branding. Files are local and explicitly selected."""
    if type(fps) is not int or fps not in (24, 25, 30):
        raise GateError("fps must be 24, 25 or 30")
    if not 1 <= len(frame_counts) <= 12 or not len(frame_counts) <= len(files) <= 48:
        raise GateError("use 1–12 segments and no more than 48 candidate files")
    if any(type(n) is not int or n <= 0 for n in frame_counts) or sum(frame_counts)>fps*90:
        raise GateError("segment frame counts must be positive and total at most 90 seconds")
    path = Path(output)
    if path.suffix.lower() != ".mp4" or path.exists() or path.is_symlink():
        raise GateError("choose a new .mp4 destination")
    source = _input(source)
    orig = _sound(source)
    # Require the original audio to finish within a frame of the picture.
    end = orig[1][-1][0] + orig[1][-1][1]
    if abs(end - Fraction(sum(frame_counts),fps)) > Fraction(1,fps):
        raise GateError("picture and original audio durations differ by more than one frame")
    used, used_video = _history(used), _history(used_video)
    selected = _segments(files, frame_counts, fps, used, used_video)
    cumulative = sorted(used | {slot[1] for slot in selected})
    cumulative_video = sorted(used_video | {slot[3] for slot in selected})
    if max(len(cumulative), len(cumulative_video)) > 10000:
        raise GateError("usage history exceeds 10000 digests")
    inputs, graph = [], []
    for i, (file, _, n, _) in enumerate(selected):
        inputs.extend(["-threads","2","-f","mov","-i", file])
        graph.append(
            f"[{i}:v]setpts=PTS-STARTPTS,fps={fps},"
            "scale=1080:1920:force_original_aspect_ratio=increase:force_divisible_by=2,"
            f"crop=1080:1920,setsar=1,format=yuv420p,trim=end_frame={n},"
            f"setpts=N/({fps}*TB)[v{i}]"
        )
    graph.append("".join(f"[v{i}]" for i in range(len(selected))) +
                 f"concat=n={len(selected)}:v=1:a=0[out]")
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".dua-bg-") as work:
        temporary = Path(work)/"body.mp4"
        _tool("ffmpeg", ["-v","error","-nostdin","-xerror","-protocol_whitelist","file",
              "-filter_complex_threads","2", *inputs,"-f","mov","-i",source,
              "-filter_complex",";".join(graph),"-map","[out]",
              "-map",f"{len(selected)}:a:0","-map_metadata","-1","-map_chapters","-1",
              "-c:v","libx264","-threads","2","-preset","fast","-crf","18",
              "-fps_mode","cfr","-r",str(fps),"-c:a","copy","-movflags","+faststart",
              str(temporary)], timeout=360)
        measured = _video(str(temporary),count=True)
        if (measured.get("width"),measured.get("height"),int(measured["nb_read_frames"]),
            Fraction(measured["avg_frame_rate"])) != (1080,1920,sum(frame_counts),fps):
            raise GateError("exported dimensions, frame count or frame rate did not match")
        if _sound(str(temporary)) != orig:
            raise GateError("original AAC changed; no export was saved")
        if any(_fingerprint(file) != digest for file,digest,_,_ in selected):
            raise GateError("a clip changed while rendering; no export was saved")
        os.link(temporary,path)  # Never overwrite even if another process races us.
    cut = 0
    shots = []
    for _, digest, n, video_digest in selected:
        shots.append({"sha256":digest,"video_sha256":video_digest,
                      "start_frame":cut,"end_frame_exclusive":cut+n})
        cut += n
    return {"ok":True,"width":1080,"height":1920,"frames":cut,"fps":fps,
            "audio_packets":len(orig[1]),"audio_unchanged":True,"shots":shots,
            "used_sha256":cumulative,"used_video_sha256":cumulative_video}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("clips", type=Path, nargs="+")
    parser.add_argument("--frames", required=True,
                        help="comma-separated numbers of frames in each shot")
    parser.add_argument("--fps", type=int, default=25)
    parser.add_argument("--used-manifest", type=Path,
                        help="previous report; all its shots are excluded")
    args = parser.parse_args(argv)
    try:
        used, used_video = [], []
        if args.used_manifest:
            with args.used_manifest.open("rb") as f:
                data = f.read(1048577)
            if len(data)>1048576:
                raise GateError("previous manifest exceeds 1 MiB")
            manifest = json.loads(data)
            used = manifest.get("used_sha256")
            if used is None:
                used = [s["sha256"] for s in manifest["shots"]]
            used_video = manifest.get("used_video_sha256", [])
            if not isinstance(used,list) or not isinstance(used_video,list):
                raise GateError("usage history must be a list")
        value = render(args.source,args.clips,[int(x) for x in args.frames.split(",")],
                       args.output,fps=args.fps,used=used,used_video=used_video)
    except (OSError,ValueError,KeyError,TypeError,AttributeError,ZeroDivisionError) as exc:
        print(json.dumps({"ok":False,"unverified":str(exc)},ensure_ascii=False))
        return 2
    print(json.dumps(value,indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

