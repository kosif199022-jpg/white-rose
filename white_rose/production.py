"""Offline, bounded creative and editorial primitives."""
import base64
import hashlib
import io
import math
import re
import wave
from array import array
import sys
from . import knowledge

def integer(v, lo, hi):
    if type(v) is not int or not lo <= v <= hi:
        raise ValueError(f"integer must be in {lo}..{hi}")
    return v

def num(v, lo, hi):
    if type(v) not in (float,int) or not lo <= v <= hi:
        raise ValueError(f"number must be in {lo}..{hi}")
    return v

def seq(v, lo, hi):
    if not isinstance(v,list) or not lo <= len(v) <= hi:
        raise ValueError("invalid list size")
    return v

def label(v, n=256):
    if not isinstance(v,str) or not v.strip() or len(v)>n:
        raise ValueError("expected bounded text")
    return v

def shot_beats(d):
    """Use every supplied cue verbatim; no interpolation of missing speech."""
    cues=seq(d.get("words"),1,1200)
    dur=integer(d.get("duration_ms"),1,300000)
    max_len=integer(d.get("max_shot_ms",10000),500,30000)
    last=0; out=[]
    for c in cues:
        start=integer(c["start_ms"],last,dur-1)
        end=integer(c["end_ms"],start+1,dur)
        word=label(c["text"],1000)
        current={"start_ms":start,"end_ms":end,"text":word}
        last=end
        if not out or end-out[-1]["start_ms"]>max_len:
            out.append({"start_ms":start,"end_ms":end,"cues":[],"identity_reference_only":True,
                        "over_target":end-start>max_len})
        out[-1]["end_ms"]=end
        out[-1]["cues"].append(current)
    return {"shots":out,"silent_gaps_preserved":True,"timing_source":"provided cues, not automatic transcription"}

def compare_options(d):
    """Compare user-supplied scores with explicit weights and missing-evidence gate."""
    criteria=seq(d.get("criteria"),1,20); rows=seq(d.get("options"),1,30)
    weights={}
    for c in criteria:
        k=label(c["id"],60)
        if k in weights: raise ValueError("duplicate criterion")
        weights[k]=num(c["weight"],0.001,1000)
    report=[]; seen=set()
    for r in rows:
        k=label(r["id"],60)
        if k in seen: raise ValueError("duplicate option")
        seen.add(k)
        ratings=r["ratings"]
        if not isinstance(ratings,dict) or not ratings.keys()<=weights.keys(): raise ValueError("unknown criterion")
        values={}
        for c, rate in ratings.items():
            values[c]={"score":num(rate["score"],0,10),"evidence":label(rate["evidence"],1000)}
        gaps=sorted(weights.keys()-values.keys())
        report.append({"id":k,"missing":gaps,"ratings":values,"score":None if gaps else
                       round(math.fsum(weights[c]*values[c]["score"] for c in weights)/math.fsum(weights.values()),6)})
    return {"options":sorted(report,key=lambda x:(x["score"] is None,-(x["score"] or 0),x["id"])),
            "limits":"الترتيب يعتمد على تقييمات وأدلة قدمها المستخدم؛ لا يثبت صحتها"}

def skill_mix(d):
    """Select a blend covering requested roles and report any missing role."""
    intent=label(d.get("brief"),3000); roles=seq(d.get("roles"),1,12)
    cards=seq(d.get("cards"),1,250)
    q=knowledge.tokens(intent); mix=[]; missing=[]; seen=set(); by_role={}
    for c in cards:
        cid=label(c["id"],100)
        if cid in seen: raise ValueError("duplicate card")
        seen.add(cid)
        role=label(c["role"],60)
        tags=knowledge.tokens(label(c["tags"],300))
        req=seq(c.get("requires",[]),0,15)
        required={label(r,60) for r in req}
        by_role.setdefault(role,[]).append((cid,tags,required))
    ready={label(r,60) for r in seq(d.get("available",[]),0,80)}
    for role in dict.fromkeys(label(r,60) for r in roles):
        candidates=[(len(q&tags),cid,sorted(q&tags)) for cid,tags,req in by_role.get(role,[]) if req<=ready]
        candidates.sort(key=lambda r:(-r[0],r[1]))
        if not candidates or not candidates[0][0]:
            missing.append(role);continue
        score,cid,matches=candidates[0];mix.append({"role":role,"id":cid,"matches":matches,"score":score})
    return {"mix":mix,"missing_roles":missing,"usable":not missing,"status":"recommendation_only"}

def _wav(s):
    if not isinstance(s,str) or len(s)>1_700_000: raise ValueError("bounded PCM WAV Base64 required")
    raw=base64.b64decode(s,validate=True)
    try:
        with wave.open(io.BytesIO(raw),"rb") as f:
            if f.getnchannels()!=1 or f.getsampwidth()!=2 or not 8000<=f.getframerate()<=48000:
                raise ValueError("only PCM mono WAV 16-bit, 8–48 kHz")
            rate=f.getframerate()
            n=f.getnframes()
            if not 1<=n<=620000: raise ValueError("WAV duration exceeds budget")
            frames=f.readframes(n)
    except (EOFError,wave.Error) as e: raise ValueError("invalid PCM WAV") from e
    if len(frames)!=2*n: raise ValueError("truncated WAV")
    result=array("h");result.frombytes(frames)
    if sys.byteorder!="little": result.byteswap()
    return rate,result

def audio_mix(d):
    """Mix two passed PCM buffers, using a short deterministic duck envelope."""
    rate,voice=_wav(d.get("voice_wav_base64"))
    rate2,bed=_wav(d.get("bed_wav_base64"))
    if rate2!=rate: raise ValueError("sample rates must match")
    gain=num(d.get("bed_gain",0.22),0,1)
    quiet=num(d.get("duck_gain",0.25),0,1)
    threshold=integer(d.get("threshold",800),1,32760)
    alpha=1-math.exp(-1/(rate*0.035)); release=1-math.exp(-1/(rate*0.19))
    mix=array("h"); duck=1.;clipped=0
    for i,x in enumerate(voice):
        target=quiet if abs(x)>=threshold else 1.
        duck+=(target-duck)*(alpha if target<duck else release)
        y=round(x+gain*duck*bed[i%len(bed)])
        clipped+=not -32768<=y<=32767
        mix.append(max(-32768,min(32767,y)))
    if sys.byteorder!="little": mix.byteswap()
    buf=io.BytesIO()
    with wave.open(buf,"wb") as f:
        f.setparams((1,2,rate,len(voice),"NONE","not compressed"))
        f.writeframes(mix.tobytes())
    raw=buf.getvalue()
    return {"wav_base64":base64.b64encode(raw).decode(),"sample_rate":rate,
            "sample_count":len(voice),"clipped_samples":clipped,"sha256":hashlib.sha256(raw).hexdigest()}

def peaks(d):
    rate,pcm=_wav(d.get("wav_base64"))
    block_ms=integer(d.get("block_ms",50),20,500)
    step=max(1,round(rate*block_ms/1000));out=[]
    for start in range(0,len(pcm),step):
        samples=pcm[start:start+step]
        rms=math.sqrt(sum(v*v for v in samples)/len(samples))
        out.append({"time_ms":round(1000*start/rate,5),"peak":max(map(abs,samples)),
                    "rms_dbfs":round(20*math.log10(rms/32768),3) if rms else None})
    return {"sample_rate":rate,"windows":out,"sample_count":len(pcm)}

def scale_poses(d):
    """Sample Bézier-free camera move with zero velocity at both ends."""
    def pose(p):
        return [num(p["x"],-2,2),num(p["y"],-2,2),num(p["scale"],0.05,12)]
    start,end=pose(d["start"]),pose(d["end"])
    frames=integer(d.get("frames"),2,1200); output=[]
    for i in range(frames):
        t=i/(frames-1); w=t*t*(3-2*t)
        vals=[round(x+(y-x)*w,8) for x,y in zip(start,end)]
        output.append(dict(zip(("frame","x","y","scale"),(i,*vals))))
    return {"poses":output,"coordinate_space":"normalized_centre","ease":"smoothstep"}

def rollforward(d):
    """Compute integer minor units grouped by tenant, currency and account."""
    rows=seq(d.get("rows"),1,20000); group={}; seen=set()
    for r in rows:
        tenant=label(r["tenant"],80);account=label(r["account"],80)
        period=label(r["period"],7); cur=label(r["currency"],3)
        if not re.fullmatch(r"[A-Z]{3}",cur) or not re.fullmatch(r"\d{4}-(?:0[1-9]|1[0-2])",period):
            raise ValueError("expected ISO currency label and YYYY-MM")
        key=(tenant,cur,account)
        if (key,period) in seen: raise ValueError("duplicate month/account")
        seen.add((key,period))
        debit=integer(r["debit_minor"],0,10**16); credit=integer(r["credit_minor"],0,10**16)
        opening=integer(r["opening_minor"],-10**16,10**16)
        group.setdefault(key,[]).append((period,opening,debit,credit))
    result=[]
    for (tenant,cur,account), values in sorted(group.items()):
        prior=None
        for period,opening,debit,credit in sorted(values):
            y,m=map(int,period.split("-"));month=y*12+m
            consecutive=prior is not None and prior[0]+1==month
            closing=opening+debit-credit
            result.append(dict(tenant=tenant,currency=cur,account=account,period=period,
                               closing_minor=closing,prior_period_adjacent=consecutive,
                               opening_break_minor=opening-prior[1] if consecutive else None))
            prior=month,closing
    return {"balances":result,"limits":"arithmetic only; does not certify completeness"}

HANDLERS={"direct.word_shots":shot_beats,"think.compare_options":compare_options,
          "think.skill_mix":skill_mix,"audio.mix_wav":audio_mix,"audio.waveform":peaks,
          "direct.camera_motion":scale_poses,"audit.rollforward":rollforward}
INFO={
 "direct.word_shots":("بناء لقطات حسب توقيت الكلمات المقدم بلا تغيير النص","words[], duration_ms, max_shot_ms?"),
 "think.compare_options":("مقارنة خيارات بمعايير موزونة وأدلة صريحة","criteria[], options[]"),
 "think.skill_mix":("اختيار خلطة من بطاقات مهارات مع فصل المفقود","brief, roles[], cards[], available[]?"),
 "audio.mix_wav":("مزج PCM محليّ فعلي مع خفض موسيقى الخلفية","voice_wav_base64, bed_wav_base64, bed_gain?, duck_gain?, threshold?"),
 "audio.waveform":("قراءة ذروة ومستوى صوت WAV محلي","wav_base64, block_ms?"),
 "direct.camera_motion":("حساب حركة كاميرا مقيسة بإطارات","start, end, frames"),
 "audit.rollforward":("ترحيل الأرصدة بفصل الشركة والعملة والحساب","rows[]"),
}
