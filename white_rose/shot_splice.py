"""Replace a frame-exact shot in a local SDR master, leaving AAC unencoded."""
import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import tempfile

from .video_cadence import _rate, check

LOCAL = ["-protocol_whitelist", "file", "-format_whitelist", "mov,matroska,webm"]


def run(command):
    proc = subprocess.run(command, capture_output=True, encoding="utf-8", timeout=180)
    if proc.returncode or proc.stderr:
        raise ValueError("Media tool failed: " + (proc.stderr.strip()[-360:] or str(proc.returncode)))
    return proc.stdout.strip()


def streams(path):
    return json.loads(run(["ffprobe", "-v", "error", *LOCAL, "-show_streams",
                           "-of", "json", str(path)]))["streams"]


def audio_hash(path):
    return run(["ffmpeg", "-nostdin", "-v", "error", *LOCAL, "-i", str(path),
                "-map", "0:a:0", "-c:a", "copy", "-f", "hash", "-hash", "sha256", "-"])


def audio_clock(path):
    cmd = ["ffprobe", "-v", "error", *LOCAL, "-select_streams", "a:0",
           "-show_packets", "-show_streams",
           "-show_entries", "stream=time_base:packet=pts,duration",
           "-of", "json", str(path)]
    data = json.loads(run(cmd))
    tick = Fraction(data["streams"][0]["time_base"])
    try:
        return tuple((int(p["pts"])*tick, int(p["duration"])*tick) for p in data["packets"])
    except (KeyError, ValueError) as exc:
        raise ValueError("AAC packet timing unavailable") from exc


def chapter_signature(path):
    result = json.loads(run(["ffprobe", "-v", "error", *LOCAL, "-show_chapters",
                             "-of", "json", str(path)]))
    return tuple((Fraction(item["time_base"])*item["start"],
                  Fraction(item["time_base"])*item["end"], item.get("tags", {}).get("title"))
                 for item in result.get("chapters", ()))


def subtitle_signature(path):
    result = json.loads(run(["ffprobe", "-v", "error", *LOCAL,
                             "-select_streams", "s", "-show_streams", "-show_packets",
                             "-show_data_hash", "sha256", "-of", "json", str(path)]))
    signatures = {}
    for stream in result.get("streams", ()):
        if stream["codec_name"] != "mov_text":
            raise ValueError("Only embedded MP4 mov_text subtitle tracks are supported")
        signatures[stream["index"]] = (
            Fraction(stream["time_base"]),
            stream.get("tags", {}).get("language", "und"),
            stream.get("disposition", {}),
            [])
    for packet in result.get("packets", ()):
        tick, _, _, packets = signatures[packet["stream_index"]]
        packets.append((tick*packet["pts"], tick*packet["duration"], packet["data_hash"]))
    return tuple((language, disposition, tuple(packets))
                 for _, language, disposition, packets in signatures.values())


def replace_shot(master, replacement, output, *, start, end, fps):
    """Render a replacement over [start,end); never overwrite any file."""
    fps = _rate(fps)
    master, replacement = (Path(p).resolve() for p in (master, replacement))
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if output.suffix.lower() != ".mp4" or not output.parent.is_dir():
        raise ValueError("Choose a new MP4 in an existing folder")
    if type(start) is not int or type(end) is not int or start < 0 or end-start < 2:
        raise ValueError("Expected an inclusive start, exclusive end spanning at least two frames")
    original = check(master, fps=fps)
    insert = check(replacement, fps=fps, expected_frames=end-start)
    n = original["decoded_frames"]
    if not original["ok"] or original["first_pts"] != 0 or end > n:
        raise ValueError("Invalid master cadence or frame window")
    if not insert["ok"] or insert["first_pts"] != 0:
        raise ValueError("The replacement must have exactly the requested frame count and cadence")
    master_streams, insert_streams = streams(master), streams(replacement)
    def video(info):
        videos = [s for s in info if s["codec_type"] == "video" and
                  not s.get("disposition", {}).get("attached_pic", 0)]
        if len(videos) != 1 or sum(s["codec_type"] == "video" for s in info) != 1:
            raise ValueError("Expected exactly one picture stream and no attached picture")
        return videos[0]
    a, b = video(master_streams), video(insert_streams)
    if (a["width"], a["height"]) != (b["width"], b["height"]):
        raise ValueError("Match the replacement dimensions to the master")
    if any(v.get("color_transfer") in {"smpte2084", "arib-std-b67"} or
           any(side.get("rotation", 0) for side in v.get("side_data_list", []))
           for v in (a, b)):
        raise ValueError("HDR and video rotation metadata are outside this SDR path")
    audio = [s for s in master_streams if s["codec_type"] == "audio"]
    if len(audio) != 1 or audio[0]["codec_name"] != "aac":
        raise ValueError("Master must have exactly one AAC stream")
    signature = audio_hash(master)
    clock = audio_clock(master)
    chapters = chapter_signature(master)
    subtitles = subtitle_signature(master)
    fps_str = str(fps)
    parts = ([(0, 0, start)] if start else []) + [(1, 0, end-start)] + (
        [(0, end, n)] if end < n else [])
    graph = []
    sar = a.get("sample_aspect_ratio", "1:1")
    if sar in ("N/A", "0:1"):
        sar = "1:1"
    sar_n, sar_d = map(int, sar.split(":"))
    if sar_n <= 0 or sar_d <= 0:
        raise ValueError("Invalid sample aspect ratio")
    for i, (source, first, last) in enumerate(parts):
        graph.append(f"[{source}:v:0]trim=start_frame={first}:end_frame={last},"
                     f"settb=expr={1/fps},setpts=N,setsar={sar_n}/{sar_d},format=yuv420p[p{i}]")
    graph.append("".join(f"[p{i}]" for i in range(len(parts))) +
                 f"concat=n={len(parts)}:v=1:a=0[v]")
    tags = []
    for field, option in (("color_space", "-colorspace"), ("color_transfer", "-color_trc"),
                          ("color_primaries", "-color_primaries"), ("color_range", "-color_range")):
        x, y = a.get(field), b.get(field)
        known = lambda value: value not in {None, "unknown", "unspecified"}
        if known(x) and known(y) and x != y:
            raise ValueError("Replacement and master color tags must match")
        if known(x):
            tags += [option, x]
    with tempfile.TemporaryDirectory(prefix="white-rose-shot-", dir=output.parent) as tmp:
        candidate = Path(tmp) / "master.mp4"
        run(["ffmpeg", "-nostdin", "-n", "-xerror", "-v", "error", *LOCAL,
             "-i", str(master), *LOCAL, "-i", str(replacement),
             "-filter_complex_threads", "2", "-filter_complex", ";".join(graph), "-map", "[v]",
             "-map", "0:a:0", "-map", "0:s?", "-map_metadata:g", "-1", "-map_chapters", "0",
             "-c:v", "libx264", "-preset", "fast", "-crf", "17",
             "-threads", "4", "-r", fps_str, "-c:a", "copy", "-c:s", "copy", *tags,
             "-movflags", "+faststart", str(candidate)])
        final = check(candidate, fps=fps, expected_frames=n)
        if (not final["ok"] or audio_hash(candidate) != signature or
                audio_clock(candidate) != clock):
            raise ValueError("Output failed frame cadence or original AAC signature check")
        if chapter_signature(candidate) != chapters or subtitle_signature(candidate) != subtitles:
            raise ValueError("Output changed the master chapters or subtitle tracks")
        run(["ffmpeg", "-nostdin", "-xerror", "-v", "error", *LOCAL, "-i",
             str(candidate), "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"])
        os.link(candidate, output)
    return {"output": str(output), "frames": n, "fps": fps_str,
            "replaced_from": start, "replaced_until_exclusive": end,
            "audio_preserved": True, "audio_packet_timestamps_preserved": True,
            "subtitle_tracks_preserved": len(subtitles), "chapters_preserved": len(chapters), "aac_sha256": signature.split("=", 1)[1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master")
    parser.add_argument("replacement")
    parser.add_argument("output")
    parser.add_argument("--start", required=True, type=int)
    parser.add_argument("--end", required=True, type=int)
    parser.add_argument("--fps", required=True)
    args = parser.parse_args()
    print(json.dumps(replace_shot(**vars(args)), ensure_ascii=False))


if __name__ == "__main__":
    main()
