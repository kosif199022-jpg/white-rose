"""Render a synthetic, reproducible White Rose music-proof into a new folder."""
import argparse
import json
from pathlib import Path
import shutil

from white_rose import beat_map, local_edit
from white_rose.produce import produce


def demo(folder):
    ff=shutil.which("ffmpeg")
    if not ff:
        raise ValueError("FFmpeg is required")
    folder=Path(folder).resolve()
    folder.mkdir(parents=True,exist_ok=False)
    media=Path(__file__).resolve().parents[1]/"examples"/"night-rain.json"
    shutil.copyfile(media,folder/"scene.json")
    beat_map.write_click_wav(folder/"demo.wav",seconds=4,first_beat=.5)
    local_edit.run_tool(ff,["-v","error","-nostdin","-i",str(folder/"demo.wav"),
                          "-c:a","aac","-b:a","96k",str(folder/"demo.m4a")])
    config={"mode":"pro","width":240,"height":416,"fps":16,"sound":"demo.m4a",
            "shots":[{"kind":"draw","source":"scene.json","frames":64}],
            "audio_pulse":{"mode":"beat_grid","strength":.10},
            "words":[{"start_ms":670,"end_ms":2600,"text":"الإيقاع والضوء"}]}
    job=folder/"project.json"
    job.write_text(json.dumps(config,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return produce(job,folder/"White-Rose-Beat-Grid.mp4")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("new_folder",type=Path)
    args=cli.parse_args()
    print(json.dumps(demo(args.new_folder),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
