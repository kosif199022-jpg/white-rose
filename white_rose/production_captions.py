"""Translate reviewed local LRC timings to the production caption contract."""
import hashlib
from pathlib import Path
import re

from . import lrc, media


def load_lrc_cues(path, unit, frames, fps):
    if unit not in ("line", "word"):
        raise ValueError("lrc_unit must be line or word")
    with Path(path).open("rb") as source:
        raw = source.read(200001)
    if len(raw) > 200000:
        raise ValueError("LRC exceeds 200 kB")
    body = raw.decode("utf-8-sig")
    if "\0" in body or re.search(r"(?im)^\s*\[\s*offset\s*:", body):
        raise ValueError("LRC offset tags and NUL are unsupported; provide final timestamps")
    plan = lrc.lrc_plan(body)
    enhanced = plan["mode"] == "enhanced"
    if unit == "word" and not enhanced:
        raise ValueError("lrc_unit word needs enhanced LRC word timestamps")
    if enhanced and plan["dropped_open_words"]:
        raise ValueError("enhanced LRC needs an explicit closing timestamp")
    if enhanced and not lrc.lrc_check(plan)["ok"]:
        raise ValueError("enhanced LRC timings did not pass validation")
    cues = []
    end_policy = "source_timestamps"
    rows = plan["word_times"] if unit == "word" else plan["lines"]
    for item in rows:
        end = item["end"]
        if end is None:
            end_ms = (frames * 1000) // fps
            end_policy = "video_end_for_final_plain_line"
        else:
            end_ms = round(end * 1000)
        start_ms = round(item["start"] * 1000)
        if not 0 <= start_ms < end_ms or end_ms * fps > frames * 1000:
            raise ValueError("LRC cue is outside the production timeline")
        text = item["word"] if unit == "word" else item["text"]
        cues.append({"text": text, "start_ms": start_ms, "end_ms": end_ms})
    media.captions({"words": cues})
    return cues, {
        "format": "lrc", "mode": plan["mode"], "unit": unit,
        "cue_count": len(cues), "end_policy": end_policy,
        "timing": "authored_lrc_not_audio_alignment",
        "source_sha256": hashlib.sha256(raw).hexdigest(),
    }
