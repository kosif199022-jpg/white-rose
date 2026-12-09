"""Compare authored words and measure actual subtitle pixels before publication."""
import hashlib
import json
from math import ceil

from . import caption_import, local_edit


def _sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def reference(path, cues):
    with open(path,"rb") as f:
        raw = f.read(50001)
    if len(raw)>50000:
        raise ValueError("lyric reference exceeds 50 kB")
    obj = json.loads(raw)
    if not isinstance(obj,dict) or set(obj)!={"words"}:
        raise ValueError("lyric reference requires an object with words")
    expected = obj["words"]
    if not isinstance(expected,list) or not 1<=len(expected)<=48:
        raise ValueError("lyric reference needs 1–48 timed words")
    previous = 0
    for cue in expected:
        if not isinstance(cue,dict) or set(cue)!={"text","start_ms","end_ms"}:
            raise ValueError("lyric reference needs exact text, start_ms and end_ms for each word")
        text,a,b=cue["text"],cue["start_ms"],cue["end_ms"]
        if (not isinstance(text,str) or not 1<=len(text)<=28 or any(c.isspace() for c in text)
                or type(a) is not int or type(b) is not int or not previous<=a<b<=20000):
            raise ValueError("lyric reference needs single words and ordered integer timestamps")
        previous=b
    if cues!=expected:
        raise ValueError("lyric reference mismatch: exact word sequence or timestamps changed")
    return expected, hashlib.sha256(raw).hexdigest()


def _frames(ff, video, indices, w, h):
    pick = "+".join(f"eq(n\\,{i})" for i in indices)
    raw=local_edit.run_tool(ff,["-v","error","-xerror","-nostdin","-protocol_whitelist","file",
                    "-f","mov","-i",str(video),"-map","0:v:0","-an","-sn","-dn","-filter_threads","1",
                    "-vf",f"select={pick},scale={w}:{h}:flags=area,format=gray",
                    "-frames:v",str(len(indices)),"-fps_mode","passthrough","-pix_fmt","gray",
                    "-threads","1","-f","rawvideo","-"],stdout=True,timeout=90)
    stride=w*h
    if len(raw)!=stride*len(indices):
        raise ValueError("lyric visibility audit could not extract exact frames")
    return {i:raw[k*stride:(k+1)*stride] for k,i in enumerate(indices)}


def report(ff, unburned, final, sidecar, approved, burn):
    expected,ref_hash=approved
    if caption_import.load_srt(sidecar)["cues"]!=expected:
        raise ValueError("lyric reference mismatch: exported subtitle sidecar differs")
    layout=burn["layout"]
    boxes=layout["cue_boxes_px"]
    ranges=burn["cue_frame_ranges"]
    w0,h0=layout["canvas_px"]
    w=min(w0,192)
    h=ceil(h0*w/w0)
    samples=[sorted({a,(a+b-1)//2,b-1}) for a,b in ranges]
    indices=sorted({i for row in samples for i in row})
    pristine=_frames(ff,unburned,indices,w,h)
    burned=_frames(ff,final,indices,w,h)
    checks=[]
    for n,(box,frames) in enumerate(zip(boxes,samples),1):
        x0,y0,x1,y1=box
        l,t=x0*w//w0,y0*h//h0
        r,b=ceil((x1+1)*w/w0),ceil((y1+1)*h/h0)
        deltas=[]
        for i in frames:
            before,after=pristine[i],burned[i]
            lit=sum(after[y*w+x]-before[y*w+x]>=42 for y in range(t,b) for x in range(l,r))
            if lit<max(4,(r-l)*(b-t)//45):
                raise ValueError(f"lyric visibility audit failed for cue {n} at frame {i}; improve contrast")
            deltas.append(lit)
        checks.append({"cue":n,"frames":frames,"new_bright_pixels":deltas})
    return {"exact_words_and_times":True,"cue_count":len(expected),"reference_sha256":ref_hash,
            "video_sha256":_sha(final),"subtitle_sha256":_sha(sidecar),
            "visible_samples":checks,"sample_canvas_px":[w,h],"luma_delta_threshold":42,
            "visual_baseline":("same_caption_plate_without_glyphs" if "backplate" in burn else "unburned"),
            "scope":"checks authorized text/timing and sampled visual contrast; not OCR or audio alignment"}
