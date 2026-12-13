"""Submit one Grok Imagine 2.0 image per scene through the Higgsfield direct API (PAID: owner's «أيوه» first).

usage: python3 gen.py scenes.json OUTDIR --ref URL --ref URL --ref URL [--only N] [--dry-run]
       python3 poll.py OUTDIR            # downloads OUTDIR/img/n1.png ...

scenes.json: {"cast": "el-ragel-wel-sit", "mood": "...", "aspect": "9:16", "scenes": ["...", ...]}
--ref: the cast's CHARACTER reference images as https URLs (couple first). They are not in this
repo on purpose. No key in this file: a Claude cloud session's proxy injects it; elsewhere HF_KEY="<id>:<secret>".
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from living_pen.cast import load, prompt  # noqa: E402

API = "https://api.higgsfield.ai/xai/grok-imagine-image-2.0"


def bodies(spec, refs):
    cast = load(spec.get("cast", "el-ragel-wel-sit"))
    return [{"prompt": prompt(cast, s, spec.get("mood", "")), "image_urls": refs, "aspect_ratio": spec.get("aspect", "9:16")}
            for s in spec["scenes"]]


def main(argv):
    spec, out = argv[0], argv[1]
    refs = [argv[i + 1] for i, a in enumerate(argv) if a == "--ref"]
    only = int(argv[argv.index("--only") + 1]) if "--only" in argv else None
    with open(spec, encoding="utf-8") as f:
        B = bodies(json.load(f), refs)
    if "--dry-run" in argv:
        print(json.dumps(B, ensure_ascii=False, indent=1))
        return 0
    if len(refs) < 1:
        print("give the character references with --ref (couple, man, woman): without them the faces drift")
        return 2
    os.makedirs(out, exist_ok=True)
    subp = os.path.join(out, "sub.json")
    sub = json.load(open(subp)) if os.path.exists(subp) else {}
    key = os.environ.get("HF_KEY", "dummy:dummy")
    for i, body in enumerate(B, 1):
        if only and i != only:
            continue
        r = subprocess.run(["curl", "-s", "-m", "60", "-X", "POST", API, "-H", f"Authorization: Key {key}",
                            "-H", "Content-Type: application/json", "-d", json.dumps(body)],
                           capture_output=True, text=True).stdout
        sub[str(i)] = json.loads(r)["request_id"]
        img = os.path.join(out, "img", f"n{i}.png")
        if os.path.exists(img):
            os.remove(img)                       # a resubmitted scene is downloaded again
        print(i, sub[str(i)])
    with open(subp, "w") as f:
        json.dump(sub, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
