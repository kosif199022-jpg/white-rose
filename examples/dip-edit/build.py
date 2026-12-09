"""Build a local original AAC score and two scene inputs; nothing is downloaded."""
import json
from pathlib import Path
import shutil
import sys

from white_rose.local_edit import run_tool
from white_rose.produce import _score

def build(folder):
    folder.mkdir()
    examples=Path(__file__).resolve().parents[1]
    scene=json.loads((examples/"camera-2d"/"scene.json").read_text())
    scene["camera_2d"]["keyframes"][1]["frame"]=11
    scene["camera_2d"]["keyframes"][2]["frame"]=23
    (folder/"mountain.json").write_text(json.dumps(scene))
    (folder/"night.json").write_bytes((examples/"night-rain.json").read_bytes())
    _score(folder/"score.wav",48,16,[0,24])
    ff=shutil.which("ffmpeg")
    if not ff: raise ValueError("FFmpeg required")
    run_tool(ff,["-v","error","-nostdin","-i",str(folder/"score.wav"),
                 "-c:a","aac","-b:a","96k",str(folder/"score.m4a")])
    job={"mode":"pro","width":320,"height":480,"fps":16,"sound":"score.m4a",
         "shots":[{"kind":"draw","source":"mountain.json","frames":24},
                  {"kind":"draw","source":"night.json","frames":24}],
         "transitions":[{"after_shot":1,"type":"dip_black","frames":4}],
         "words":[{"start_ms":300,"end_ms":1420,"text":"رحلةٌ بين الجبال"},
                  {"start_ms":1580,"end_ms":2820,"text":"ثم أضاء المطرُ الليل"}]}
    (folder/"production.json").write_text(json.dumps(job,ensure_ascii=False,indent=2)+"\n")

if __name__=="__main__":
    build(Path(sys.argv[1]))
