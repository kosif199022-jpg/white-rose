"""Original deterministic edit assembly and precise timeline clock."""
from fractions import Fraction
import re

ID=re.compile(r"[\w.-]{1,80}",re.UNICODE)

def _integer(value,low,high):
    if type(value) is not int or not low<=value<=high:
        raise ValueError("invalid integer")
    return value

def _name(value):
    if not isinstance(value,str) or not ID.fullmatch(value):
        raise ValueError("use a bounded symbolic ID, not a path")
    return value

def edl(data):
    assets=data.get("assets"); cuts=data.get("cuts")
    if not isinstance(assets,dict) or not 1<=len(assets)<=500 or not isinstance(cuts,list) or not 1<=len(cuts)<=3000:
        raise ValueError("assets and cuts are required")
    known={_name(k):_integer(v,1,86_400_000) for k,v in assets.items()}
    cursor=0; out=[]
    for cut in cuts:
        if not isinstance(cut,dict): raise ValueError("cut must be an object")
        src=_name(cut.get("asset"))
        if src not in known: raise ValueError("unknown asset ID")
        start=_integer(cut.get("in_ms"),0,known[src]-1)
        end=_integer(cut.get("out_ms"),start+1,known[src])
        duration=end-start
        if cursor+duration>86_400_000: raise ValueError("timeline exceeds 24 hours")
        out.append({"asset":src,"in_ms":start,"out_ms":end,
                    "timeline_in_ms":cursor,"timeline_out_ms":cursor+duration})
        cursor+=duration
    return {"type":"edit_decision_list","cuts":out,"duration_ms":cursor,
            "limits":"جدول مونتاج فقط؛ لا فتح لملفات الوسائط أو رندر"}

def rebase_words(data):
    cut=data.get("cut")
    if not isinstance(cut,dict): raise ValueError("cut is required")
    start=_integer(cut.get("in_ms"),0,86_399_999)
    end=_integer(cut.get("out_ms"),start+1,86_400_000)
    dest=_integer(cut.get("timeline_in_ms"),0,86_400_000-(end-start))
    words=data.get("words")
    if not isinstance(words,list) or len(words)>3000: raise ValueError("expected a word list")
    mapped=[]; last=0; trimmed=0
    for item in words:
        if not isinstance(item,dict): raise ValueError("invalid word")
        lo=_integer(item.get("start_ms"),last,86_399_999)
        hi=_integer(item.get("end_ms"),lo+1,86_400_000)
        word=item.get("text");last=hi
        if not isinstance(word,str) or not word.strip() or len(word)>500:
            raise ValueError("expected nonempty bounded word text")
        a,b=max(start,lo),min(end,hi)
        if a>=b: continue
        trimmed+=int(a!=lo or b!=hi)
        mapped.append({"text":word,"start_ms":dest+a-start,"end_ms":dest+b-start})
    return {"type":"mapped_words","words":mapped,"edge_trimmed_count":trimmed,
            "limits":"يستخدم توقيتًا مقدمًا ولا يستمع للصوت"}

def frame_clock(data):
    fps=data.get("fps","24")
    if not isinstance(fps,str) or not re.fullmatch(r"[0-9]{1,6}(/[0-9]{1,6})?",fps): raise ValueError("fps must be a positive rational string")
    try: rate=Fraction(fps)
    except ZeroDivisionError as e: raise ValueError("invalid fps ratio") from e
    if not 1<=rate<=240: raise ValueError("fps outside bounds")
    ts=data.get("times_ms")
    if not isinstance(ts,list) or len(ts)>20000: raise ValueError("invalid time list")
    rows=[]
    for value in ts:
        ms=_integer(value,0,86_400_000); index=(ms*rate)//1000
        exact=(index*1000)/rate
        rows.append({"time_ms":ms,"frame":index,"frame_start_ms":float(exact)})
    return {"fps":str(rate),"frame_rule":"floor, zero-based","rows":rows}

HANDLERS={"edit.edl":edl,"edit.rebase_words":rebase_words,"edit.frame_clock":frame_clock}
INFO={"edit.edl":("ترتيب قصّات المونتاج دون قراءة الوسائط","assets{id:duration_ms}, cuts[{asset,in_ms,out_ms}]"),
      "edit.rebase_words":("إعادة توقيت الكلمات المعتمدة بعد قصّ لقطة","cut{in_ms,out_ms,timeline_in_ms}, words[]"),
      "edit.frame_clock":("تحويل أجزاء الثانية إلى رقم إطار بمعدل كسري دقيق","fps:string, times_ms[]")}
