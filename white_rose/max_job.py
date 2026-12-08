"""Build a bounded render command plan for a licensed, separately approved Windows worker."""
from __future__ import annotations
import argparse
import json
from pathlib import Path, PureWindowsPath
import re

def intn(d,k,lo,hi):
    v=d.get(k)
    if type(v) is not int or not lo<=v<=hi:
        raise ValueError(k+" outside its allowed range")
    return v

def symbolic(v,suffix):
    if not isinstance(v,str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,54}\."+suffix,v,re.I) is None:
        raise ValueError("use a plain project filename with ."+suffix)
    w=PureWindowsPath(v)
    if w.is_reserved(): raise ValueError("reserved Windows name")
    return v

def prepare(d):
    if not isinstance(d,dict): raise ValueError("expected JSON object")
    if d.keys()-{"scene","sequence","width","height","fps","start_frame","end_frame"}:
        raise ValueError("unsupported job field")
    scene=symbolic(d.get("scene"),"max")
    seq=symbolic(d.get("sequence"),"png")
    w=intn(d,"width",64,2160);h=intn(d,"height",64,3840)
    fps=intn(d,"fps",12,60);a=intn(d,"start_frame",0,100000)
    end=intn(d,"end_frame",a,min(a+179,100000))
    argv=["3dsmaxcmd.exe",f"-outputName:render/{seq}",f"-w:{w}",f"-h:{h}",
          f"-frames:{a}-{end}",scene]
    return {"type":"max_worker_plan_not_executed","host":"supported licensed Windows host",
            "argv_preview":argv,"frame_count_target":end-a+1,"start_frame":a,"end_frame":end,
            "output_folder":"render","fps_for_assembly":fps,
            "must_be_confirmed":["trusted scene and plugins; do not open untrusted scene files",
                                  "Autodesk and renderer license permits this worker",
                                  "Windows workstation reachable and workspace authorized",
                                  "textures and any external assets exist within approved workspace",
                                  "render one frame and inspect it; then render the intended sequence"],
            "note":"No worker connection, installation, license verification or render was performed. FPS is for assembly; this does not change the Max scene FPS."}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("project",type=Path)
    a=p.parse_args(argv)
    try:
        with a.project.open("rb") as f: raw=f.read(12001)
        if len(raw)>12000: raise ValueError("job JSON too large")
        print(json.dumps(prepare(json.loads(raw)),ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError) as e:
        p.exit(2,"White Rose Max worker: "+str(e)+"\n")
if __name__=="__main__":main()
