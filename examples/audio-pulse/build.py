"""Produce a local trial source: three original, short musical accents."""
import json
import math
from pathlib import Path
import shutil
import struct
import sys
import wave

from white_rose.local_edit import run_tool

def build(folder):
    folder.mkdir()
    examples=Path(__file__).resolve().parents[1]
    scene=json.loads((examples/"camera-2d"/"scene.json").read_text())
    scene["camera_2d"]["keyframes"][1]["frame"]=11
    scene["camera_2d"]["keyframes"][2]["frame"]=23
    (folder/"mountain.json").write_text(json.dumps(scene))
    (folder/"night.json").write_bytes((examples/"night-rain.json").read_bytes())
    sr=24000
    accents=[(9/16,392),(29/16,493.883),(40/16,587.33)]
    bed=bytearray()
    for i in range(3*sr):
        t=i/sr
        v=.015*math.sin(math.tau*130.81*t)*min(1,t*10,(3-t)*10)
        for onset,hz in accents:
            x=t-onset
            if 0<=x<.24:
                v+=.52*min(1,x/.003)*math.exp(-9*x)*(math.sin(math.tau*hz*x)+.2*math.sin(math.tau*2*hz*x))
        bed+=struct.pack("<h",round(v*32767))
    with wave.open(str(folder/"score.wav"),"wb") as handle:
        handle.setparams((1,2,sr,0,"NONE","not compressed"))
        handle.writeframes(bed)
    ff=shutil.which("ffmpeg")
    if not ff: raise ValueError("FFmpeg required")
    run_tool(ff,["-v","error","-nostdin","-i",str(folder/"score.wav"),
                 "-c:a","aac","-b:a","96k",str(folder/"score.m4a")])
    job={"mode":"pro","fps":16,"width":320,"height":480,"sound":"score.m4a",
         "shots":[{"kind":"draw","source":"mountain.json","frames":24},
                  {"kind":"draw","source":"night.json","frames":24}],
         "transitions":[{"after_shot":1,"type":"dip_black","frames":3}],
         "words":[{"start_ms":440,"end_ms":1400,"text":"بين الجبال"},
                  {"start_ms":1700,"end_ms":2810,"text":"وفي الليل يبدأ المطر"}],
         "audio_pulse":{"strength":.12}}
    (folder/"production.json").write_text(json.dumps(job,ensure_ascii=False,indent=2)+"\n")
    job.pop("audio_pulse")
    (folder/"baseline.json").write_text(json.dumps(job,ensure_ascii=False,indent=2)+"\n")

if __name__=="__main__":
    build(Path(sys.argv[1]))
