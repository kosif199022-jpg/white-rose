"""Apply a compiled silencecut plan to local 16-bit PCM WAV, without re-encoding."""
from __future__ import annotations

import argparse
from array import array
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import tempfile
import wave

MAX_WAV = 256 * 1024 * 1024
MAX_PLAN = 8 * 1024 * 1024
BLOCK_FRAMES = 8192
# Peak, not RMS: a single loud sample fails the quiet-only guard (-40 dBFS).
QUIET_PEAK = 327


def _samples(seconds, rate):
    if type(seconds) not in (int, float):
        raise ValueError("edit times must be numeric")
    return round(Fraction(str(seconds)) * rate)


def _schedule(plan, rate, total):
    if not isinstance(plan, dict):
        raise ValueError("expected a compiled silencecut plan")
    payload = {k: v for k, v in plan.items() if k != "sha256"}
    packed = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if len(packed) > MAX_PLAN or hashlib.sha256(packed).hexdigest() != plan.get("sha256"):
        raise ValueError("compiled plan hash does not match")
    if not 0 < total or _samples(plan["duration_s"], rate) != total:
        raise ValueError("source WAV duration does not match the plan")
    cuts, kept, speech = (plan[key] for key in ("cuts", "kept", "speech"))
    if not all(isinstance(rows,list) and len(rows) <= 4096 for rows in (cuts,kept,speech)):
        raise ValueError("invalid edit schedule")

    def span(row, a, b):
        lo, hi = (_samples(row[k],rate) for k in (a,b))
        if not 0 <= lo < hi <= total:
            raise ValueError("edit span outside the source or shorter than one sample")
        return lo, hi

    removed = [span(row,"source_start_s","source_end_s") for row in cuts]
    retained = [span(row,"source_start_s","source_end_s") for row in kept]
    spoken = [span(row,"start_s","end_s") for row in speech]
    if not retained:
        raise ValueError("plan would remove all audio")
    previous = 0
    expected = []
    for a,b in removed:
        if a < previous:
            raise ValueError("cuts overlap or are out of order")
        if a > previous:
            expected.append((previous,a))
        if any(a < end and start < b for start,end in spoken):
            raise ValueError("cut overlaps protected speech")
        previous = b
    if previous < total:
        expected.append((previous,total))
    if retained != expected:
        raise ValueError("kept spans do not match the complement of the cuts")
    limit = Fraction(str(plan["max_cut_fraction"]))
    if not 0 < limit <= 1 or sum(b-a for a,b in removed) > limit * total + 1:
        raise ValueError("cuts exceed the plan's removal limit")
    return retained, removed


def _blocks(src, start, end, frame_bytes):
    src.setpos(start)
    while start < end:
        n = min(end-start, BLOCK_FRAMES)
        data = src.readframes(n)
        if len(data) != n*frame_bytes:
            raise ValueError("WAV data ended before the declared timeline")
        start += n
        yield data


def render(source, plan, output):
    source, output = Path(source), Path(output)
    if output.suffix.lower() != ".wav" or output.exists() or output.is_symlink():
        raise ValueError("choose a new WAV destination")
    if source.suffix.lower() != ".wav" or not source.is_file() or not 44 <= source.stat().st_size <= MAX_WAV:
        raise ValueError("expected a local WAV up to 256 MiB")
    try:
        with wave.open(str(source), "rb") as src:
            channels, rate, total = src.getnchannels(), src.getframerate(), src.getnframes()
            if (src.getcomptype() != "NONE" or src.getsampwidth() != 2 or
                    channels not in (1,2) or not 8000 <= rate <= 96000 or total*channels*2 > MAX_WAV):
                raise ValueError("expected 16-bit mono or stereo PCM WAV at 8–96 kHz")
            kept, cuts = _schedule(plan,rate,total)
            frame_bytes = channels*2
            peak = 0
            for a,b in cuts:
                for block in _blocks(src,a,b,frame_bytes):
                    values = array("h", block)
                    peak = max(peak,max(map(abs,values)))
                    if peak > QUIET_PEAK:
                        raise ValueError("a proposed cut is not quiet enough; review its endpoints")
            digest = hashlib.sha256()
            with tempfile.TemporaryDirectory(dir=output.parent,prefix=".silence-wav-") as folder:
                stage = Path(folder)/"trim.wav"
                frames = sum(b-a for a,b in kept)
                with wave.open(str(stage), "wb") as dst:
                    dst.setparams((channels,2,rate,frames,"NONE","not compressed"))
                    for a,b in kept:
                        for block in _blocks(src,a,b,frame_bytes):
                            dst.writeframesraw(block)
                            digest.update(block)
                with wave.open(str(stage), "rb") as proof:
                    reread = hashlib.sha256()
                    for block in _blocks(proof,0,frames,frame_bytes):
                        reread.update(block)
                    if ((proof.getnchannels(),proof.getsampwidth(),proof.getframerate(),proof.getnframes())
                            != (channels,2,rate,frames) or reread.digest() != digest.digest()):
                        raise ValueError("exported WAV did not preserve kept samples")
                os.link(stage,output)
    except (wave.Error,EOFError,KeyError,TypeError) as exc:
        raise ValueError("malformed WAV or compiled edit plan") from exc
    return {"frames":frames,"sample_rate":rate,"channels":channels,"removed_frames":total-frames,
            "spans":[list(x) for x in kept],"pcm_sha256":digest.hexdigest(),"removed_peak_pcm16":peak}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("plan", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args(argv)
    try:
        with args.plan.open("rb") as f:
            raw = f.read(MAX_PLAN+1)
        if len(raw) > MAX_PLAN:
            raise ValueError("plan exceeds 8 MiB")
        result = render(args.source,json.loads(raw),args.output)
    except (ValueError,OSError) as exc:
        p.exit(2,f"silencecut: {exc}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
