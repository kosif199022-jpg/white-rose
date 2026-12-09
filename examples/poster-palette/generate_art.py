"""Create the original 'Last Light' test artwork; uses Pillow and no remote assets."""
from math import exp, hypot, sin
from pathlib import Path
from PIL import Image

W,H=360,640
out=Image.new("RGB",(W,H))
for y in range(H):
    row=y/H
    for x in range(W):
        col=x/W
        dist=hypot(x-234,y-227)
        halo=exp(-dist/55)
        pixel=(46+126*row+96*halo,68+37*row+65*halo,116-19*row+12*halo)
        if dist<=41:
            pixel=(252,212+12*(1-dist/41),145)
        if row>.48+.08*sin(col*5.1)+.025*sin(col*16):
            pixel=(94+34*sin(col*3)+30*row,79+16*row,105+9*sin(col*17))
        if row>.67+.06*sin(col*6.5+1)+.018*sin(col*14):
            pixel=(72+22*col+43*row,49+27*row,67+12*row)
        if row>.79+.08*sin(col*6.8-1):
            light=exp(-((col-.52)*2.3)**2)
            ripple=4*sin(row*190+11*sin(col*4))
            pixel=(37+44*light+ripple,37+21*light+ripple,52+19*light)
        out.putpixel((x,y),tuple(round(max(0,min(255,c))) for c in pixel))
p=Path(__file__).with_name("last-light.png")
with p.open("xb") as f:
    out.save(f,format="PNG")
