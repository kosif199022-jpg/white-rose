"""Paint original foreground silhouettes for the Last Light parallax demo."""
from math import sin, cos
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw

W,H,AA=360,640,3
root=Path(__file__).parent
rng=Random(41)
for name,bases,color in [
    ("shore.png",[(262,528),(307,527),(332,552),(224,572),(196,585),(345,553)],(55,35,48)),
    ("reeds.png",[(15,601),(32,626),(46,603),(77,621),(116,635),(147,644),(3,607)],(27,22,37)),
]:
    layer=Image.new("RGBA",(W*AA,H*AA))
    draw=ImageDraw.Draw(layer)
    for x,y in bases:
        for _ in range(7):
            length=rng.uniform(45,125)
            spread=rng.uniform(-44,47)
            sway=rng.uniform(-13,23)
            curve=[]
            shade=tuple(c+rng.randrange(9) for c in color)
            alpha=rng.randrange(220,256)
            for i in range(29):
                t=i/28
                cx=x+spread*t+sway*sin(1.5*t)
                cy=y-length*t+8*t**5
                curve.append((cx,cy))
            side=[(int((cx+sign*(2*(1-i/28)+.27))*AA),int(cy*AA))
                  for sign,indices in [(1,range(29)),(-1,reversed(range(29)))]
                  for i in indices for cx,cy in [curve[i]]]
            draw.polygon(side,fill=shade+(alpha,))
            x1,y1=curve[-1]
            if rng.random()<.38:
                for j in range(9):
                    phase=j/8
                    xx=x1+2*cos(j*2.4)+spread*.12*phase
                    yy=y1-14*phase
                    lw=1.1+1.3*sin(phase*3.14)
                    draw.ellipse(((xx-lw)*AA,(yy-2.1)*AA,(xx+lw)*AA,(yy+2.1)*AA),fill=shade+(alpha,))
    with (root/name).open("xb") as dst:
        layer.resize((W,H),Image.Resampling.LANCZOS).save(dst,format="PNG")
