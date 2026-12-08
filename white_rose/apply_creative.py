"""Approved-data-only workflow across directing, timing and graphics."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from . import core, studio_ready, cinema

def _jsonhash(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def apply(d):
    if not isinstance(d,dict): raise ValueError("expected JSON object")
    brief=d["brief"]
    if not isinstance(brief,str) or not 1<=len(brief.strip())<=1500: raise ValueError("brief must be 1..1500 characters")
    mode=d.get("mode")
    if mode not in ("mobile","pro"): raise ValueError("select mobile or pro via start.py before running")
    approved=d.get("approved_rules",[])
    allowed={"brief","mode","approved_rules","identity","ratio","seconds","words","duration_ms","painting","rig","deliveries","cinema"}
    if d.keys()-allowed: raise ValueError("unknown project fields: "+", ".join(sorted(d.keys()-allowed)))
    if mode=="mobile" and any(k in d for k in ("painting","rig","cinema")):
        raise ValueError("painting, rig and cinema execution require pro mode and a computer")
    pre=studio_ready.prepare(brief,mode,d.get("deliveries"),approved)
    steps=[]; outputs={}; inspected=[]
    def go(name,inp,label):
        result=core.execute(name,inp)["result"]
        outputs[label]=result
        steps.append({"id":name,"input_sha256":_jsonhash(inp),"result_sha256":_jsonhash(result),"status":"executed"})
        return result
    directive={k:d[k] for k in ("brief","identity","ratio","seconds","words","duration_ms") if k in d}
    directive["rules"]=approved
    go("direct.production_brief",directive,"brief")
    if "cinema" in d:
        c=cinema.track(d["cinema"])
        outputs["camera_track"]=c
        steps.append({"id":"cinema.camera_track","input_sha256":_jsonhash(d["cinema"]),"result_sha256":_jsonhash(c),"status":"executed"})
    if "words" in d:
        # The brief already emits caption text; the separate output is useful for an actual SRT step.
        go("edit.srt",{"words":d["words"]},"subtitles")
    if "painting" in d:
        image=go("visual.pressure_png",d["painting"],"drawing")
        if image["width"]<=512 and image["height"]<=512 and len(image["png_base64"])<=1400000:
            go("render.png_integrity",{"png_base64":image["png_base64"]},"image_integrity")
        else:
            inspected.append("PNG drawing exceeds separate integrity-check limits")
    if "rig" in d:
        rig=go("rig.solve_sequence",d["rig"],"rig")
        go("rig.contact_qa",{"frames":rig["frames"]},"contact_report")
    return {"mode":mode,"type":"bounded_local_workflow_executed","status":"needs_review",
            "preflight":pre,"steps_executed":steps,"result":outputs,"limitations":inspected,
            "not_executed":["external rendering", "media generation accounts", "remote device jobs"],
            "approval":"No shell, network, publish, package installation or implicit remote rendering."}

def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("project",type=Path)
    a=cli.parse_args(argv)
    try:
        with a.project.open("rb") as f: raw=f.read(900001)
        if len(raw)>900000: raise ValueError("project JSON too large")
        print(json.dumps(apply(json.loads(raw)),ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError) as e:
        cli.exit(2,f"White Rose workflow: {e}\n")
if __name__=="__main__":main()
