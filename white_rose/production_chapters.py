"""Authored chapter markers on the final picture timeline, not a new edit."""
import json
from unicodedata import category


def titles(spec, count):
    if not isinstance(spec, list) or len(spec) != count or spec[0] is None:
        raise ValueError("chapters needs one title or null per shot; title the first shot")
    for title in spec:
        if title is None:
            continue
        if (not isinstance(title, str) or not title.strip() or len(title) > 120
                or any(category(c)[0] == "C" or category(c) in {"Zl", "Zp"} for c in title)
                or len(title.encode("utf-8")) > 240):
            raise ValueError("chapter title must be nonblank single-line text within 120 characters and 240 bytes")
        if title.endswith("\\"):
            raise ValueError("chapter title cannot end with a backslash")
    return spec


def _escape(text):
    return "".join("\\" + char if char in "\\=;#" else char for char in text)


def remux(run, ff, fp, source, out, chapter_titles, cut_ranges, fps):
    marks = [(shot["start_frame"], title)
             for shot, title in zip(cut_ranges, chapter_titles, strict=True) if title is not None]
    ends = [frame for frame, _ in marks[1:]] + [cut_ranges[-1]["end_frame_exclusive"]]
    expected = []
    meta = [";FFMETADATA1"]
    for (start, title), end in zip(marks, ends, strict=True):
        start_ms, end_ms = [(2*frame*1000+fps)//(2*fps) for frame in (start, end)]
        meta.extend(("[CHAPTER]", "TIMEBASE=1/1000", f"START={start_ms}", f"END={end_ms}",
                     f"title={_escape(title)}"))
        expected.append({"title": title, "start_frame": start, "end_frame_exclusive": end,
                         "start_ms": start_ms, "end_ms": end_ms})
    metadata = out.with_suffix(".ffmetadata")
    metadata.write_text("\n".join(meta)+"\n", encoding="utf-8")
    opts = ["-protocol_whitelist", "file"]
    run(ff, ["-v", "error", "-nostdin", *opts, "-f", "mov", "-i", str(source),
             *opts, "-f", "ffmetadata", "-i", str(metadata),
             "-map", "0:v:0", "-map", "0:a:0?", "-map_chapters", "1",
             "-c", "copy", "-movflags", "+faststart", str(out)], timeout=45)
    result = json.loads(run(fp, ["-v", "error", *opts, "-f", "mov", "-show_chapters",
                                "-of", "json", str(out)], stdout=True))
    actual = result.get("chapters", [])
    if len(actual) != len(expected):
        raise ValueError("exported chapter count differs from the plan")
    for entry, want in zip(actual, expected, strict=True):
        if (entry.get("time_base") != "1/1000"
                or entry.get("start") != want["start_ms"]
                or entry.get("end") != want["end_ms"]
                or entry.get("tags", {}).get("title") != want["title"]):
            raise ValueError("exported chapter timing or title differs from the plan")
    return expected
