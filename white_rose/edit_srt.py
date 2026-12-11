"""Export reviewed silencecut/talkingcut captions at their edited times."""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import tempfile

MAX_PLAN = 8 * 1024 * 1024


def _time(value):
    if type(value) not in (int,float):
        raise ValueError("caption times must be numbers")
    t=Fraction(str(value))
    if not 0 <= t <= 24*3600:
        raise ValueError("caption time is outside the supported timeline")
    return t


def _stamp(ms):
    secs, ms = divmod(ms,1000)
    mins, s = divmod(secs,60)
    h, m = divmod(mins,60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def export(plan, output):
    output = Path(output)
    if output.suffix.lower() != ".srt" or output.exists() or output.is_symlink():
        raise ValueError("choose a new SRT destination")
    if not isinstance(plan,dict):
        raise ValueError("expected a compiled edit plan")
    payload = {k:v for k,v in plan.items() if k!="sha256"}
    raw = json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if len(raw) > MAX_PLAN or hashlib.sha256(raw).hexdigest()!=plan.get("sha256"):
        raise ValueError("compiled edit plan hash does not match")
    try:
        if not (("cuts" in plan and "max_cut_fraction" in plan) or
                ("drops" in plan and "max_drop_fraction" in plan)):
            raise ValueError("expected silencecut or talkingcut output")
        stats, captions = plan["stats"], plan["remapped_captions"]
        if (not isinstance(captions,list) or not 1 <= len(captions) <= 4096):
            raise ValueError("need 1–4096 remapped caption cues")
        if stats["captions_dropped"] or stats["captions_clamped"] or any(
                cue["clamped"] is not False for cue in captions):
            raise ValueError("review dropped or clipped captions before export")
        duration = _time(stats["output_duration_s"])
        cues = []
        for cue in captions:
            start,end = (_time(cue[k]) for k in ("output_start_s","output_end_s"))
            if not 0 <= start < end <= duration:
                raise ValueError("caption is outside the edited timeline")
            start,end = round(start*1000),round(end*1000)
            if start>=end:
                raise ValueError("caption is too short to represent in SRT")
            value = cue["text"]
            if not isinstance(value,str) or "\x00" in value or "\r" in value or any(
                    not line.strip() for line in value.split("\n")):
                raise ValueError("caption lines must be nonblank, with LF separators")
            cues.append((start,end,value))
    except (KeyError,TypeError) as exc:
        raise ValueError("malformed compiled caption plan") from exc
    cues.sort(key=lambda cue:cue[:2])
    if any(a[1] > b[0] for a,b in zip(cues,cues[1:])):
        raise ValueError("review overlapping captions before export")
    data = "".join(f"{i}\n{_stamp(a)} --> {_stamp(b)}\n{text}\n\n"
                   for i,(a,b,text) in enumerate(cues,1)).encode("utf-8")
    with tempfile.TemporaryDirectory(dir=output.parent,prefix=".edit-srt-") as work:
        stage = Path(work)/"captions.srt"
        stage.write_bytes(data)
        os.link(stage,output)
    return {"cues":len(cues),"sha256":hashlib.sha256(data).hexdigest(),
            "last_end_ms":cues[-1][1],"plan_sha256":plan["sha256"]}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args(argv)
    try:
        with args.plan.open("rb") as src:
            raw=src.read(MAX_PLAN+1)
        if len(raw)>MAX_PLAN:
            raise ValueError("edit plan exceeds 8 MiB")
        proof=export(json.loads(raw),args.output)
    except (ValueError,OSError) as exc:
        p.exit(2,f"edit-srt: {exc}\n")
    print(json.dumps(proof))


if __name__=="__main__":
    main()
