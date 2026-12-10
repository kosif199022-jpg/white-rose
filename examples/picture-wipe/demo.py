"""Build original twilight and dawn matte paintings for a timed wipe."""
from math import exp, sin
from pathlib import Path
import json
import random

from PIL import Image, ImageDraw
from white_rose.produce import produce


def plate(path, dawn):
    w,h=576,1024
    sky0,sky1=((33,38,75),(242,134,99)) if dawn else ((8,19,44),(53,112,125))
    px=bytearray()
    for y in range(h):
        t=min(1,(y/h)**1.4*1.5)
        rgb=[round(a+(b-a)*t) for a,b in zip(sky0,sky1)]
        for x in range(w):
            light=exp(-((x-310)/195)**2-((y-454)/170)**2)
            px.extend(min(255,round(v+light*d)) for v,d in zip(rgb,(37,23,16)))
    im=Image.frombytes("RGB",(w,h),bytes(px))
    draw=ImageDraw.Draw(im)
    rng=random.Random(42)
    if not dawn:
        for _ in range(165):
            x,y=rng.randrange(10,w-10),rng.randrange(16,450)
            r=rng.choice([1,1,1,2])
            draw.ellipse((x-r,y-r,x+r,y+r),fill=rng.choice(
                [(126,170,177),(177,220,219),(208,225,214)]))
    draw.ellipse((240,333,358,451),fill=(255,197,126) if dawn else (235,223,173))
    if not dawn:
        draw.ellipse((275,319,372,430),fill=(27,62,77))
    slopes=[(505,34),(600,37),(700,46),(796,58)]
    colors=("#92819e","#6f627f","#4b435f","#272c49") if dawn else (
            "#32566f","#244b67","#1f3a59","#102138")
    for i,((base,amplitude),color) in enumerate(zip(slopes,colors)):
        top=[(x,round(base+amplitude*sin(x/71+i)+amplitude*.47*sin(x/37+i)))
             for x in range(w)]
        draw.polygon(top+[(w-1,h-1),(0,h-1)],fill=color)
    im.save(path)


def main():
    root=Path(__file__).resolve().parent
    project={"mode":"pro","width":288,"height":512,"fps":24,"sound":None,"shots":[],
             "transitions":[{"after_shot":1,"type":"wipe","frames":22,"direction":"from_left"}]}
    for i in range(2):
        png=f"landscape-{i}.png"
        plate(root/png,bool(i))
        camera={"keyframes":[{"frame":0,"x":.5,"y":.5,"scale":1.0},
                              {"frame":47,"x":.52,"y":.5,"scale":.92}]}
        name=f"shot-{i}.json"
        (root/name).write_text(json.dumps({"image":png,"camera":camera}))
        project["shots"].append({"kind":"photo","source":name,"frames":48})
    job=root/"production.json"
    job.write_text(json.dumps(project))
    produce(job,root/"WhiteRose_Night_to_Dawn.mp4")


if __name__=="__main__":
    main()
