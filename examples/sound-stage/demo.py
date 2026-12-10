"""Create and export an original three-shot picture-cue demo."""
from math import cos, exp, pi, sin
import argparse
from pathlib import Path
import json
import struct
import wave

from white_rose.produce import produce


def scene(x, y, tint):
    strokes = []
    for j, r in enumerate([12, 24, 42, 61, 84]):
        strokes.append({"points": [[x+r*cos(a*pi/36), y+.58*r*sin(a*pi/36), .62]
                                   for a in range(73)],
                        "color": tint, "radius": 2.5-j*.36, "opacity": .92-j*.12,
                        "brush":"ink"})
    for i in range(20):
        a = i * 2*pi/20
        t = 65+(i*13)%28
        strokes.append({"points":[[x+t*cos(a),y+.58*t*sin(a),.4]],
                        "radius":1.3,"color":"#e5c99d","brush":"ink"})
    return {"width":288,"height":512,"background":"#172a37","paper_grain":.075,
            "seed":146,"strokes":strokes}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bed", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    job = {"mode":"pro","width":288,"height":512,"fps":24,"shots":[],"sound_stage":[]}
    for i, (x,y,color,d,l,hz) in enumerate([
            (84,224,"#e8a76c",1,-1,514), (204,260,"#82ddd0",2,2,663),
            (144,212,"#cbb0ed",3,0,827)]):
        image, sound = f"ripple-{i}.json",f"chime-{i}.wav"
        (root/image).write_text(json.dumps(scene(x,y,color)),encoding="utf-8")
        samples=[round(26300*exp(-6*t)*(0.78*sin(2*pi*hz*t)+.22*sin(2*pi*2.1*hz*t)))
                 for t in (k/48000 for k in range(33600))]
        with wave.open(str(root/sound),"wb") as wav:
            wav.setparams((1,2,48000,0,"NONE","not compressed"))
            wav.writeframes(struct.pack("<33600h",*samples))
        job["shots"].append({"kind":"draw","source":image,"frames":24})
        job["sound_stage"].append(
            dict(file=sound,frame=i*24,distance_m=d,lateral_m=l,level_db=0))
    name="WhiteRose_Stereo_Ripples.mp4"
    if args.bed:
        pad = bytearray()
        for k in range(3*48000):
            t=k/48000
            edge=min(1,t/.08,(3-t)/.15)
            core=.55*sin(2*pi*196*t)+.25*sin(2*pi*293.66*t)
            pad += struct.pack("<hh",round(5800*edge*(core+.2*sin(2*pi*392*t))),
                               round(5800*edge*(core+.2*sin(2*pi*440*t))))
        with wave.open(str(root/"pad.wav"),"wb") as wav:
            wav.setparams((2,2,48000,0,"NONE","not compressed"))
            wav.writeframes(pad)
        job["sound_stage"] = {"cues":job["sound_stage"],"bed":"pad.wav","duck_db":-15}
        name="WhiteRose_Stage_With_Music.mp4"
    path = root/"production.json"
    path.write_text(json.dumps(job,indent=2)+"\n",encoding="utf-8")
    produce(path,root/name)


if __name__ == "__main__":
    main()
