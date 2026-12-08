"""Import plain SRT cues and optionally estimate (not align) word timings."""
import argparse
import json
from pathlib import Path
import re
import unicodedata

_TIMING = re.compile(r"(\d{2}:\d{2}:\d{2},\d{3})[ \t]+-->[ \t]+(\d{2}:\d{2}:\d{2},\d{3})")

def _time(s):
    h,m,t=s.split(":")
    sec,ms=t.split(",")
    if int(m)>59 or int(sec)>59:raise ValueError("invalid SRT time")
    return ((int(h)*60+int(m))*60+int(sec))*1000+int(ms)

def import_srt(text, *, estimates=False):
    if not isinstance(text,str) or "\0" in text or len(text)>200000:
        raise ValueError("invalid subtitle input")
    text=text.lstrip("\ufeff").replace("\r\n","\n").replace("\r","\n").strip()
    blocks=re.split(r"\n[ \t]*\n",text)
    if not text or len(blocks)>2000:raise ValueError("expected 1–2000 SRT cues")
    cues=[]; tokens=[]; end=0
    for i,block in enumerate(blocks,1):
        rows=block.splitlines()
        if not rows[0].strip().isascii() or not rows[0].strip().isdigit() or int(rows[0].strip())!=i or len(rows)<3:
            raise ValueError("expected consecutive numbered SRT cues")
        t=_TIMING.fullmatch(rows[1].strip())
        if not t:raise ValueError("invalid SRT timing row")
        a,b=map(_time,t.groups())
        if a<end or b<=a or b>86_400_000:raise ValueError("overlapping or invalid cue interval")
        g="\n".join(rows[2:]).strip()
        if not g or len(g)>500:raise ValueError("invalid cue text")
        cues.append({"start_ms":a,"end_ms":b,"text":g})
        if estimates:
            words=g.split()
            span=b-a
            if len(words)>span:raise ValueError("cue too short to estimate strictly ordered words")
            weights=[max(1,sum(unicodedata.category(c)[0] in "LN" for c in w)) for w in words]
            previous=a;cum=0;total=sum(weights)
            for j,(w,wt) in enumerate(zip(words,weights),1):
                cum+=wt
                point=a+j+(span-len(words))*cum//total
                tokens.append({"start_ms":previous,"end_ms":point,"text":w,"cue":i})
                previous=point
        end=b
    return {"cues":cues,"words":tokens,"timing":"estimated_from_subtitle_intervals_not_audio" if estimates else "original_cue_intervals"}

def load_srt(path, *, estimates=False):
    with Path(path).open("rb") as f: raw=f.read(200001)
    if len(raw)>200000:raise ValueError("SRT exceeds 200 kB")
    return import_srt(raw.decode("utf-8-sig"),estimates=estimates)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path);p.add_argument("--estimate-words",action="store_true")
    a=p.parse_args()
    try:print(json.dumps(load_srt(a.input,estimates=a.estimate_words),ensure_ascii=False,indent=2))
    except (ValueError,OSError) as e:p.exit(2,f"White Rose captions: {e}\n")

if __name__=="__main__":main()

