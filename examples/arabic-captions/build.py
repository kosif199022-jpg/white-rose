"""Local Arabic render example with original footage and sound."""
import json
from pathlib import Path
import runpy
import sys

if __name__=="__main__":
    p=Path(sys.argv[1])
    runpy.run_path(str(Path(__file__).resolve().parents[1]/"audio-pulse"/"build.py"))["build"](p)
    job=p/"production.json"
    d=json.loads(job.read_text())
    d.update(width=288,height=512,burn_captions={"style":"warm"},srt_file="approved.srt")
    d.pop("words")
    job.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (p/"approved.srt").write_text(
        "1\n00:00:00,250 --> 00:00:01,375\nفي هُدوءِ الجِبال\n\n"
        "2\n00:00:01,625 --> 00:00:02,875\nيَرسُمُ المطرُ ضوءَ الليل\n",encoding="utf-8")
