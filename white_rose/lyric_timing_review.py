"""Cross-check independent word timing evidence without rewriting approved captions."""
import hashlib
import json

from .handtime import caption_doc_retime
from .lyric_anchor import lyric_anchor_align


def review(path, approved, duration_ms):
    with open(path,"rb") as source:
        raw=source.read(50001)
    if len(raw)>50000:
        raise ValueError("lyric timing evidence exceeds 50 kB")
    data=json.loads(raw)
    if not isinstance(data,dict) or set(data)-{"asr_words","manual_word_indices","max_drift_ms"} or "asr_words" not in data:
        raise ValueError("lyric timing review requires asr_words and optional manual indices and drift")
    words=data["asr_words"]
    manual=data.get("manual_word_indices",[])
    limit=data.get("max_drift_ms",120)
    if not isinstance(words,list) or not 1<=len(words)<=72:
        raise ValueError("lyric timing review needs 1–72 ASR words")
    if (not isinstance(manual,list) or len(manual)>=len(approved)
            or any(type(i) is not int or not 1<=i<=len(approved) for i in manual)
            or len(manual)!=len(set(manual))):
        raise ValueError("lyric timing review needs distinct manual indices and at least one automatic word")
    if type(limit) is not int or not 20<=limit<=250:
        raise ValueError("lyric timing review max_drift_ms must be between 20 and 250")
    sequence=[]
    prev=0
    for v in words:
        if not isinstance(v,dict) or set(v)!={"text","start_ms","end_ms"}:
            raise ValueError("invalid ASR word timing record")
        token,start,end=(v[k] for k in ("text","start_ms","end_ms"))
        if (not isinstance(token,str) or not 1<=len(token)<=28 or any(c.isspace() for c in token)
                or type(start) is not int or type(end) is not int or not prev<=start<end<=duration_ms):
            raise ValueError("ASR evidence must contain single words with ordered in-bounds integer timestamps")
        sequence.append({"word":token,"start_s":start/1000,"end_s":end/1000})
        prev=end
    if approved[-1]["end_ms"]>duration_ms:
        raise ValueError("approved lyric exceeds video duration")
    result=lyric_anchor_align([v["text"] for v in approved],sequence,duration_ms/1000)
    if result["status"]!="completed":
        raise ValueError("lyric timing review found no matching words")
    manual_set=set(manual)
    doc={"kind":"caption_doc","words":[{"id":str(i),"word":w["text"],
         "start_s":w["start_ms"]/1000,"end_s":w["end_ms"]/1000} for i,w in enumerate(approved,1)]}
    proposed=[]
    audit=[]
    for i,(candidate,w) in enumerate(zip(result["timings"],approved,strict=True),1):
        start=round(candidate["start_s"]*1000)
        end=round(candidate["end_s"]*1000)
        manual_word=i in manual_set
        if not manual_word and (candidate["source"]!="anchor" or candidate["sim"]!=1.0):
            raise ValueError(f"lyric timing review needs a confident independent anchor for word {i}")
        drift=max(abs(start-w["start_ms"]),abs(end-w["end_ms"]))
        if not manual_word and drift>limit:
            raise ValueError(f"lyric timing review: word {i} drifts {drift} ms, over the {limit} ms limit")
        if candidate["source"]=="anchor":
            proposed.append({"id":str(i),"word":w["text"],"start_s":start/1000,"end_s":end/1000})
        audit.append({"word_index":i,"manual":manual_word,"estimate_ms":[start,end] if candidate["source"]=="anchor" else None,
                      "approved_ms":[w["start_ms"],w["end_ms"]],
                      "drift_ms":None if manual_word else drift})
    guarded=caption_doc_retime(doc,proposed,hand_ids=[str(i) for i in sorted(manual)])
    if guarded["conflicts"] or guarded["trimmed_count"]:
        raise ValueError("lyric timing review: automatic proposal conflicts with protected word timing")
    for i in manual:
        locked=guarded["doc"]["words"][i-1]
        if [round(1000*locked[k]) for k in ("start_s","end_s")]!=audit[i-1]["approved_ms"]:
            raise ValueError("lyric timing review did not preserve manual word times")
    return {"evidence_sha256":hashlib.sha256(raw).hexdigest(),"anchor_sha256":result["sha256"],
            "hand_sha256":guarded["hand_sha256"],"manual_word_indices":sorted(manual),
            "max_drift_ms":limit,"max_measured_drift_ms":max(a["drift_ms"] for a in audit if not a["manual"]),
            "word_checks":audit,"approved_timings_unchanged":True,
            "scope":"compares supplied ASR word timings to approved cues; does not analyze the soundtrack"}
