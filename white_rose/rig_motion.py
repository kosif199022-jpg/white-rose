"""Deterministic multi-limb rig and diagnostics for authored motion."""
import math
import re
from . import drawing, production as p

def sample_track(points, frames):
    keys=p.seq(points,1,50); out=[]; last=-1
    for row in keys:
        k=p.integer(row["frame"],last+1,frames-1); last=k
        xy=drawing._point(row["xy"],4096)
        ease=row.get("ease","linear")
        if ease not in ("linear","smooth","hold"): raise ValueError("unknown curve")
        out.append((k,xy,ease))
    i=0; vals=[]
    for n in range(frames):
        while i+1<len(out) and n>=out[i+1][0]: i+=1
        a,xy,ease=out[i]
        if n<=a or i+1==len(out):
            vals.append(xy); continue
        b,goal,_=out[i+1]
        t=(n-a)/(b-a)
        if ease=="smooth": t=t*t*(3-2*t)
        if ease=="hold": t=0
        vals.append([u+(v-u)*t for u,v in zip(xy,goal)])
    return vals

def track(d):
    frames=p.integer(d.get("frames"),1,240)
    return {"samples":sample_track(d["keys"],frames)}

def rig(d):
    frames=p.integer(d.get("frames"),1,120)
    roots=sample_track(d["root"],frames)
    limbs={}
    for item in p.seq(d.get("limbs"),1,10):
        name=p.label(item.get("id"),40)
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*",name) or name in limbs:
            raise ValueError("limb IDs must be unique symbolic identifiers")
        anchor=drawing._point(item.get("anchor",[0,0]))
        targets=sample_track(item["targets"],frames)
        a=p.num(item["a"],.01,2000); b=p.num(item["b"],.01,2000)
        bend=p.integer(item.get("bend",1),-1,1)
        if not bend: raise ValueError("bend cannot be zero")
        if item.get("target_space","world") not in ("world","root"):
            raise ValueError("invalid target space")
        if item.get("target_space")=="root":
            targets=[[x+rx,y+ry] for (x,y),(rx,ry) in zip(targets,roots)]
        locks={}; last=0
        for lock in p.seq(item.get("locks",[]),0,20):
            start=p.integer(lock["start"],last,frames-1)
            end=p.integer(lock["stop"],start+1,frames)
            xy=drawing._point(lock.get("xy",targets[start]),4096)
            locks.update({idx:xy for idx in range(start,end)})
            last=end
        limbs[name]=(anchor,targets,a,b,bend,locks)
    seq=[]; warnings=[]
    for i,(rx,ry) in enumerate(roots):
        limbs_out={}
        for name,(anchor,targets,a,b,bend,locks) in limbs.items():
            pivot=[rx+anchor[0],ry+anchor[1]]
            target=locks.get(i,targets[i])
            pose=drawing.ik({"root":pivot,"target":target,"length_a":a,"length_b":b,"bend":bend})
            pose.update(anchor=pivot,target=target,locked=i in locks)
            if pose["locked"] and not pose["reached"]:
                warnings.append({"frame":i,"limb":name,"contact_error":pose["target_error"]})
            limbs_out[name]=pose
        seq.append({"frame":i,"root":[rx,ry],"limbs":limbs_out})
    return {"frames":seq,"contact_warnings":warnings,"frame_count":frames,
            "note":"Authored targets and world-space contact windows; not automatic gait generation."}

def diagnose(d):
    seq=p.seq(d["frames"],1,120)
    tolerance=p.num(d.get("tolerance",.05),0,100)
    counts={}; drift=[]; previous={}
    for i,fr in enumerate(seq):
        if fr["frame"]!=i or not isinstance(fr["limbs"],dict) or len(fr["limbs"])>10:
            raise ValueError("unexpected frame data")
        current={}
        for name,limb in fr["limbs"].items():
            if not limb["locked"]: continue
            xy,target=[drawing._point(limb[k],8192) for k in ("tip","target")]
            counts[name]=counts.get(name,0)+1
            e=math.dist(xy,target)
            step=0.
            if name in previous and previous[name][1]==target: step=math.dist(xy,previous[name][0])
            if max(e,step)>tolerance:
                drift.append({"frame":i,"limb":name,"target_error":e,"slide":step})
            current[name]=(xy,target)
        previous=current
    return {"evaluated_contact_frames":counts,"failures":drift,"pass":bool(counts) and not drift}

HANDLERS={"motion.track":track,"rig.solve_sequence":rig,"rig.contact_qa":diagnose}
INFO={"motion.track":("عينات مسار بنقاط مفتاحية وتخفيف الحركة","frames, keys[]"),
      "rig.solve_sequence":("تركيب أطراف متعددة وتثبيت نقاط ملامسة الأرض","frames, root[], limbs[]"),
      "rig.contact_qa":("قياس انزلاق نقاط التلامس التي حددها المستخدم","frames[], tolerance?")}

