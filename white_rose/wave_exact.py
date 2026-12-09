"""Find a sample-exact offset between two copies of the same local PCM audio."""
import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import wave

_ANCHOR = 64
_COUNT = 32
_WINDOW_S = 6
_MAX_DURATION = 60


def _load(path):
    try:
        with wave.open(os.fspath(path),"rb") as src:
            channels=src.getnchannels()
            rate=src.getframerate()
            n=src.getnframes()
            if channels not in (1,2) or src.getsampwidth()!=2 or not 8000<=rate<=48000:
                raise ValueError("wave_exact requires PCM16 WAV, mono or stereo, 8–48 kHz")
            if not rate<=n<=rate*_MAX_DURATION:
                raise ValueError("wave_exact requires each WAV to last 1–60 seconds")
            raw=src.readframes(n)
            if len(raw)!=n*channels*2:
                raise ValueError("truncated PCM WAV")
    except (wave.Error,EOFError,OSError) as exc:
        raise ValueError("wave_exact requires readable PCM WAV files") from exc
    return raw,channels,rate


def _unique_anchor(data,chunk,bpf,lo,hi):
    """Locate exactly one frame-aligned occurrence inside the allowed range."""
    stop=hi+len(chunk)
    offset=data.find(chunk,lo,stop)
    found=None
    while offset>=0:
        if offset%bpf==0:
            if found is not None:
                return None
            found=offset//bpf
        offset=data.find(chunk,offset+1,stop)
    return found


def _measure(ref,target):
    a,channels,rate=ref
    b,b_channels,b_rate=target
    if (channels,rate)!=(b_channels,b_rate):
        raise ValueError("PCM format mismatch: expected the same rate and channels")
    bpf=channels*2
    na,nb=len(a)//bpf,len(b)//bpf
    max_delay=_WINDOW_S*rate
    support=defaultdict(list)
    for i in range(_COUNT):
        start=i*(na-_ANCHOR)//(_COUNT-1)
        key=a[start*bpf:(start+_ANCHOR)*bpf]
        # Silence or constant samples provide no unique timing evidence.
        if len({key[k:k+bpf] for k in range(0,len(key),bpf)})<8:
            continue
        lo=max(0,start-max_delay)
        hi=min(nb-_ANCHOR,start+max_delay)
        hit=_unique_anchor(b,key,bpf,lo*bpf,hi*bpf) if lo<=hi else None
        if hit is not None:
            support[hit-start].append(start)
    matches=[]
    for d,positions in support.items():
        if len(positions)<3 or positions[-1]-positions[0]<rate//4:
            continue
        start=max(0,-d)
        end=min(na,nb-d)
        if end-start<rate//2:
            continue
        if memoryview(a)[start*bpf:end*bpf] == memoryview(b)[(start+d)*bpf:(end+d)*bpf]:
            matches.append((d,end-start,len(positions)))
    base={"method":"exact_pcm_overlap","sample_rate":rate,"channels":channels,"search_window_s":_WINDOW_S}
    if len(matches)!=1:
        return dict(base,status="ambiguous" if matches else "no_exact_match",
                    delay_samples=None,delay_ms=None,verified_overlap_frames=0,anchors=0)
    d,n,k=matches[0]
    return dict(base,status="matched",delay_samples=d,delay_ms=round(1000*d/rate,9),
                verified_overlap_frames=n,anchors=k)


def find_delay(ref_path,target_path):
    """Positive delay means that the target copy starts its content later."""
    return _measure(_load(ref_path),_load(target_path))


def align_wav(ref_path,target_path,output):
    """Write a new target WAV on the reference timeline; never resample."""
    output=Path(output)
    if output.suffix.lower()!=".wav" or output.exists() or output.is_symlink():
        raise ValueError("expected a new .wav output file")
    ref,target=_load(ref_path),_load(target_path)
    proof=_measure(ref,target)
    if proof["status"]!="matched":
        raise ValueError("no unique exact PCM match; output was not written")
    data,channels,rate=target
    bpf=channels*2
    frame_count=len(ref[0])//bpf
    delay=proof["delay_samples"]
    first=max(0,-delay)
    source_start=max(0,delay)
    source_end=min(len(data)//bpf,source_start+frame_count-first)
    leading=bytes(first*bpf)
    trailing=bytes((frame_count-first-source_end+source_start)*bpf)
    with TemporaryDirectory(prefix=".wave-exact-",dir=output.parent) as directory:
        pending=Path(directory)/"output.wav"
        with wave.open(str(pending),"wb") as dst:
            dst.setparams((channels,2,rate,0,"NONE","not compressed"))
            dst.writeframesraw(leading)
            dst.writeframesraw(data[source_start*bpf:source_end*bpf])
            dst.writeframesraw(trailing)
        os.link(pending,output)
    return dict(proof,output_file=output.name,output_frames=frame_count,
                padded_frames=(len(leading)+len(trailing))//bpf)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference")
    parser.add_argument("target")
    parser.add_argument("--out",type=Path,help="write a new aligned WAV")
    args=parser.parse_args()
    try:
        proof=(align_wav(args.reference,args.target,args.out) if args.out else
               find_delay(args.reference,args.target))
        print(json.dumps(proof,indent=2))
    except (ValueError,OSError) as exc:
        parser.exit(2,f"{exc}\n")


if __name__=="__main__":
    main()
