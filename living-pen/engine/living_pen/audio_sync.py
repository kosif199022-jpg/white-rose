"""Stage 7, real part: when does each lyric word appear? From the reel's own captions, plus voice onsets.

What worked on 10 delivered song reels (2026-11-25/26):

* Whisper garbles singing, so the WORDS come from the reference's burnt-in captions (read by a
  person or a vision model from the crops this module writes), never from the transcript and
  never from lyrics fetched from the web.
* The TIMES come from the captions themselves: a white-pixel count in the caption band jumps
  when a caption (or one stacked word row) appears or leaves.  ``caption_events`` gives one
  window per caption, ``caption_rows`` gives on / fully-visible / fading / off per row of a
  stacked layout (one word per row, the «الدنيا / بنعيشا / مرّة» style).
* Inside a caption window, word onsets come from Whisper word timestamps when the counts line
  up (``whisper_words``, optional faster-whisper), otherwise they are spread by letter count.

    ev = caption_events("ref.mp4")                         # [(on, off), ...]
    words = align_lines(["اول حب يعدي علينا", ...], ev, whisper=whisper_words("a.m4a"))
    # [{"w": "اول", "t": 0.35, "line": 0}, ...]

numpy + ffmpeg. Writes nothing except crops when asked (``crops(..., approved=True)``).
"""
from __future__ import annotations

import json
import os
import subprocess

import numpy as np


def _probe(video):
    d = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height,r_frame_rate", "-of", "json", video]))["streams"][0]
    n, m = d["r_frame_rate"].split("/")
    return int(d["width"]), int(d["height"]), float(n) / float(m or 1)


def default_band(w, h):
    """The usual lyric band: a little below the middle, 64 % wide."""
    return int(w * .18) // 2 * 2, int(h * .52) // 2 * 2, int(w * .64) // 2 * 2, int(h * .10) // 2 * 2


def _band_frames(video, band, fps):
    x, y, w, h = [int(v) // 2 * 2 for v in band]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={fps},crop={w}:{h}:{x}:{y},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def caption_events(video, band=None, fps=10, white=235, min_len=0.3):
    """Caption windows [(on, off)] from the band's white pixels: a window ends when text leaves (rows that
    are added one by one stay in the same window)."""
    W, H, _ = _probe(video)
    band = band or default_band(W, H)
    f = _band_frames(video, band, fps)
    m = f > white
    thr = max(200, int(m.shape[1] * m.shape[2] * .004))
    events, on = [], None
    for i in range(1, len(m)):
        lost = int((m[i - 1] & ~m[i]).sum())          # old text leaving; a new stacked row only ADDS pixels
        lit = int(m[i].sum()) > thr
        if lit and on is None:
            on = i
        if on is not None and (not lit or lost > thr) and (i - on) / fps >= min_len:
            events.append((round(on / fps, 2), round(i / fps, 2)))
            on = i if lit else None
    if on is not None and (len(m) - on) / fps >= min_len:
        events.append((round(on / fps, 2), round(len(m) / fps, 2)))
    return events


def caption_rows(video, band, rows, fps=None, white=215, min_count=100, min_peak=200):
    """Stacked captions: per row band [(y0, y1) inside `band`], every appearance as a dict
    {row, on, full, out, off, peak}: on = first light frame, full = reaches 85 % of its peak,
    out = last frame at 85 %, off = gone.  Rows with peak < min_peak are descender spill."""
    if fps is None:
        fps = _probe(video)[2]
    f = _band_frames(video, band, fps)
    m = f > white
    counts = np.array([[int(m[i, a:b].sum()) for a, b in rows] for i in range(len(m))])
    segs = []
    for r in range(len(rows)):
        on = None
        for i in range(len(counts) + 1):
            v = i < len(counts) and counts[i, r] > min_count
            if v and on is None:
                on = i
            if not v and on is not None:
                if i - on > 4:
                    pk = counts[on:i, r].max()
                    full = [j for j in range(on, i) if counts[j, r] > .85 * pk]
                    if pk >= min_peak:
                        segs.append(dict(row=r, on=round(on / fps, 3), full=round(full[0] / fps, 3),
                                         out=round(full[-1] / fps, 3), off=round(i / fps, 3), peak=int(pk)))
                on = None
    segs.sort(key=lambda s: (s["on"], s["row"]))
    return segs


def group_rows(segs, gap=0.25):
    """Rows that share a caption: a new group starts when row 0 lights again after the others left."""
    groups, cur = [], []
    for s in segs:
        if cur and s["row"] == 0 and s["on"] > max(c["off"] for c in cur) - gap:
            groups.append(cur)
            cur = []
        cur.append(s)
    if cur:
        groups.append(cur)
    return groups


def whisper_words(audio, model="small", language="ar"):
    """[(word, start)] from faster-whisper, or [] when it is not installed (it is optional)."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return []
    segs, _ = WhisperModel(model, device="cpu", compute_type="int8").transcribe(audio, language=language,
                                                                                word_timestamps=True)
    return [(w.word.strip(), round(w.start, 2)) for s in segs for w in s.words]


def align_lines(lines, events, whisper=None, lead=0.05):
    """Word onsets: line k gets caption window k; inside it, Whisper starts when the number of Whisper
    words in the window equals the number of words in the line, else a spread by letter count."""
    if len(lines) != len(events):
        raise ValueError(f"{len(lines)} lines but {len(events)} caption windows: fix the band or merge windows")
    out = []
    for k, (line, (a, b)) in enumerate(zip(lines, events)):
        words = line.split()
        inside = [t for _, t in (whisper or []) if a - .4 <= t < b]
        if len(inside) == len(words):
            ts = [max(a - lead, t) for t in inside]
        else:
            n = [max(1, len(w)) for w in words]
            span = max(.2, (b - a) * .8)
            acc, ts = 0, []
            for c in n:
                ts.append(a + span * acc / sum(n))
                acc += c
        for w, t in zip(words, ts):
            out.append(dict(w=w, t=round(float(t), 3), line=k))
    return out


def crops(video, events, band, out_dir, approved=False):
    """One PNG per caption (middle of its window, band grown 40 %) to read the exact words."""
    if not approved:
        raise PermissionError("approved=True required to write crops")
    os.makedirs(out_dir, exist_ok=True)
    x, y, w, h = band
    paths = []
    for i, (a, b) in enumerate(events):
        p = os.path.join(out_dir, f"cap_{i:02d}_{(a + b) / 2:.1f}.png")
        if os.path.exists(p):
            raise FileExistsError(p)
        subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(a + b) / 2:.3f}", "-i", video, "-frames:v", "1", "-vf",
                        f"crop={w}:{int(h * 1.4) // 2 * 2}:{x}:{max(0, y - int(h * .2))}", p], check=True)
        paths.append(p)
    return paths
