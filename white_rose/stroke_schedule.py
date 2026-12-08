"""Schedule drawing order separately from stroke compositing order."""
import math
from . import production as p

STAGES=("construction","outline","detail","fill","accent")

def schedule(rows, strokes, options):
    if not isinstance(options,dict) or set(options)-{"direction","origin","travel_weight","pause_px","hold"}:
        raise ValueError("invalid stroke_schedule options")
    mode=options.get("direction","near")
    if mode not in ("near","rtl","ltr","source"):
        raise ValueError("unknown stroke schedule direction")
    origin=options.get("origin",[0,0])
    if not isinstance(origin,list) or len(origin)!=2:
        raise ValueError("origin requires x and y")
    origin=tuple(p.num(x,-2048,2048) for x in origin)
    pen=origin
    weight=p.num(options.get("travel_weight",.4),0,4)
    pause=p.num(options.get("pause_px",4),0,100)
    hold=p.num(options.get("hold",0),0,.9)
    groups=[[] for _ in STAGES]
    for i,row in enumerate(rows):
        if "start" in row or "end" in row:
            raise ValueError("auto schedule and explicit stroke times cannot be combined")
        stage=row.get("stage","outline")
        if stage not in STAGES:
            raise ValueError("unknown stroke stage")
        groups[STAGES.index(stage)].append(i)
    paths=[s[4] for s in strokes]
    def xmid(i):
        return sum(x for x,_,_ in paths[i])/len(paths[i])
    time=0.0
    raw=[]
    for stage, remaining in zip(STAGES,groups):
        while remaining:
            if mode=="near":
                i=min(remaining,key=lambda j:(math.dist(pen,paths[j][0][:2]),j))
            elif mode in ("ltr","rtl"):
                i=min(remaining,key=lambda j:((-1 if mode=="rtl" else 1)*xmid(j),j))
            else:
                i=remaining[0]
            remaining.remove(i)
            pts=paths[i]
            gap=math.dist(pen,pts[0][:2])
            if raw:
                time+=pause+weight*gap
            draw=sum(math.dist(a[:2],b[:2]) for a,b in zip(pts,pts[1:]))
            start=time
            time+=max(1.0,draw)
            raw.append((i,stage,start,time,draw,gap if raw else 0))
            pen=pts[-1][:2]
    stretch=(1-hold)/time if time else 0
    return {"direction":mode,"layer_order_preserved":True,"hold":hold,
            "pen_up_px":round(sum(r[-1] for r in raw),6),
            "timeline":[{"index":i,"stage":stage,"start":a*stretch,"end":min(1-hold,b*stretch),
                         "length_px":round(draw,6)} for i,stage,a,b,draw,_ in raw]}
