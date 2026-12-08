"""Original deterministic media building blocks: prompts, cues and edit timelines."""
import math
import re


def _text(v, limit=4000):
    if not isinstance(v,str) or not 1<=len(v.strip())<=limit or "\0" in v:
        raise ValueError("expected nonempty text")
    return v.strip()


def _ms(v):
    if type(v) is not int or not 0 <= v <= 86_400_000:
        raise ValueError("time must be integer milliseconds from 0 to 86400000")
    return v


def shot(payload):
    brief=_text(payload.get("brief"))
    ratio=payload.get("ratio","9:16")
    if ratio not in ("9:16","16:9","1:1"): raise ValueError("unsupported ratio")
    sec=payload.get("seconds",10)
    if type(sec) not in (int,float) or not math.isfinite(sec) or not 1<=sec<=120:
        raise ValueError("seconds must be between 1 and 120")
    calm=bool(re.search(r"هاد[ئي]|تأمل|quiet|calm|slow",brief,re.I))
    move="اقتراب بطيء من غير اهتزاز" if calm else "ثبات يخلي الحدث واضح؛ حرّك الكاميرا عند تغيّر نقطة الانتباه فقط"
    return {"type":"shot_plan","brief":brief,"ratio":ratio,"duration_seconds":sec,
            "coverage":[{"part":"open","fraction":[0,.25],"frame":"واسعة تحدد المكان والاتجاه"},
                        {"part":"action","fraction":[.25,.8],"frame":"متوسطة تُظهر الفعل بوضوح"},
                        {"part":"resolve","fraction":[.8,1],"frame":"قرب بصري على نتيجة الفعل أو رد الفعل"}],
            "camera":move,"composition":"حافظ على اتجاه النظر ومساحة واضحة للنص في المونتاج",
            "limits":"خطة لقطة داخلية؛ لا توليد أو رندر فيديو"}


def prompt(payload):
    brief=_text(payload.get("brief"))
    identity=payload.get("identity",[])
    if not isinstance(identity,list) or len(identity)>16: raise ValueError("identity must be a list up to 16 traits")
    traits=[_text(v,150) for v in identity]
    camera=shot(payload)
    return {"type":"prompt_bundle","concept":brief,"identity_invariants":traits,
            "reference_role":"conditioning_only","initial_frame":None,
            "image_reference_prompt":f"{brief}. المقاس {camera['ratio']}. ثبّت السمات: {', '.join(traits) or 'حسب المراجع المعتمدة'}.",
            "video_prompt":f"{brief}. {camera['camera']}. مدة {camera['duration_seconds']} ثانية. لا تعرض الصور المرجعية كفريمات.",
            "camera_prompt":camera["camera"],"negative":["شعارات أو نص مدمج داخل التوليد","تغيّر الملامح بين اللقطات"],
            "limits":"برومبتات فقط؛ لا إرسال للأدوات الخارجية"}


def _spans(rows,field):
    if not isinstance(rows,list) or not 1<=len(rows)<=3000:
        raise ValueError("expected 1–3000 spans")
    out=[];end=0
    for row in rows:
        if not isinstance(row,dict): raise ValueError("span must be an object")
        start,stop=_ms(row.get("start_ms")),_ms(row.get("end_ms"))
        if start<end or stop<=start: raise ValueError("overlapping, unsorted or empty spans")
        label=_text(row.get(field),500)
        out.append({"start_ms":start,"end_ms":stop,field:label});end=stop
    return out


def timeline(payload):
    clips=_spans(payload.get("clips"),"label")
    cuts=[j["start_ms"] for j in clips[1:]]
    words=_spans(payload["words"],"text") if "words" in payload else []
    duration=clips[-1]["end_ms"]
    if words and words[-1]["end_ms"]>duration: raise ValueError("captions extend beyond video")
    gaps=[]; last=0
    for clip in clips:
        if clip["start_ms"]>last: gaps.append([last,clip["start_ms"]])
        last=clip["end_ms"]
    crossing=[w for w in words if any(w["start_ms"]<cut<w["end_ms"] for cut in cuts)]
    return {"type":"edit_timeline","duration_ms":duration,"cuts_ms":cuts,"gaps_ms":gaps,
            "words_crossing_cut":crossing,"clips":clips,"word_count":len(words),
            "limits":"حساب الخط الزمني؛ لا قص وسائط ولا محاذاة صوت تلقائية"}


def captions(payload):
    cues=_spans(payload.get("words"),"text")
    def time(t):
        return f"{t//3600000:02d}:{t//60000%60:02d}:{t//1000%60:02d},{t%1000:03d}"
    if any("\r" in c["text"] or "\n" in c["text"] for c in cues):
        raise ValueError("caption text must occupy one line")
    lines=[f"{i}\n{time(c['start_ms'])} --> {time(c['end_ms'])}\n{c['text']}" for i,c in enumerate(cues,1)]
    return {"type":"srt","srt":"\n\n".join(lines)+"\n","cue_count":len(cues),
            "limits":"النص والتوقيت مدخلات؛ لا استخراج كلمات أو تعديل الصوت"}


HANDLERS={"direct.shot_plan":shot,"prompt.stages":prompt,"edit.timeline":timeline,"edit.srt":captions}
