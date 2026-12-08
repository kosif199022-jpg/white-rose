"""Generate an original coded flower study as White Rose JSON."""
import json
from pathlib import Path
import math
D=Path(__file__).resolve().parent
strokes=[]
def add(pts, stage, color, radius, brush="ink", opacity=1):
    strokes.append(dict(points=pts,stage=stage,color=color,radius=radius,brush=brush,opacity=opacity))
def curve(fn,n=16):
    return [[*map(lambda v:round(v,2),fn(t/(n-1))[:2]),round(fn(t/(n-1))[2],3)] for t in range(n)]
# Stem guides and fine botanical curves; authoring order is also the final paint stack.
for x,y in [(132,112),(66,180),(189,209)]:
    add(curve(lambda t:(130+(x-130)*t+12*math.sin(4*t),381+(y-381)*t,.24+.45*math.sin(math.pi*t))),"construction","#2f695b",3)
for j,(cx,cy,scale) in enumerate([(132,112,1),(66,180,.64),(189,209,.55)]):
    for k in range(7):
        a=math.tau*k/7+.37*j
        def petal(t):
            angle=a+.61*math.sin(2*math.pi*t)
            r=scale*(8+(39+6*math.sin(k*2))*math.sin(math.pi*t)**.75)
            return cx+r*math.cos(angle),cy+.91*r*math.sin(angle),.31+.43*math.sin(math.pi*t)
        add(curve(petal),"outline",["#884457","#a3575f","#a36447"][j],2.6)
    for k in range(5):
        a=(k+.64*j)*math.tau/5
        add(curve(lambda t:(cx+scale*(5+25*t)*math.cos(a+.35*t),cy+scale*(5+22*t)*math.sin(a+.35*t),.3+.55*math.sin(math.pi*t)),12),"fill",["#cf776e","#d08b7d","#df9c68"][j],7,"wash",.78)
    for k in range(5):
        a=k*math.tau/5
        add([[cx+scale*7*math.cos(a),cy+scale*7*math.sin(a),.84]],"accent","#ad6e36",2.8)
for x,y,direction in [(99,250,-1),(138,290,1),(135,334,-1),(159,265,1)]:
    add(curve(lambda t:(x+direction*(50*math.sin(math.pi*t)*.8+16*t),y-(31*t+14*math.sin(math.pi*t)),.38+.53*math.sin(math.pi*t))),"detail","#468875",2.3)
D.joinpath("rose.json").write_text(json.dumps(dict(width=252,height=448,seed=112,background="#f7e9d4",paper_grain=.12,paper_fiber="horizontal",stroke_schedule=dict(direction="near",travel_weight=.20,pause_px=2,hold=.13),strokes=strokes)),encoding="utf-8")
D.joinpath("production.json").write_text(json.dumps(dict(mode="pro",width=252,height=448,fps=20,shots=[dict(kind="draw",source="rose.json",frames=72)],sound=None)),encoding="utf-8")
