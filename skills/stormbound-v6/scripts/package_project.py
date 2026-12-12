"""Pack a Stormbound production into a reproducible project ZIP.

    python3 package_project.py PROJECT_DIR OUT.zip [--include-media]

Adds, if missing, setup.sh (venv + requirements), run.sh (TEST=1 for a
3-frame preview, BAKED=1 to skip regenerating curves), and SHA256SUMS
covering every packed file.  Media (png/jpg/mp4/wav) is left out unless
--include-media is given, because plates may show a real person.
Fonts and secrets are always refused.
"""
import hashlib, os, sys, zipfile

REFUSE_EXT = (".ttf", ".otf", ".woff", ".woff2", ".pem", ".key")
REFUSE_NAMES = ("settings.json", ".env", "credentials.json")
MEDIA_EXT = (".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".wav", ".mp3", ".m4a")
SKIP_DIRS = ("__pycache__", ".git", ".venv", "node_modules", "prev", "out")

SETUP = """#!/bin/sh
set -e
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
"""
RUN = """#!/bin/sh
# TEST=1: render 3 preview frames.  BAKED=1: use the curves already in curves/.
set -e
[ -f .venv/bin/activate ] && . .venv/bin/activate
if [ -z "$BAKED" ] && [ -f regenerate.sh ]; then sh regenerate.sh; fi
if [ -n "$TEST" ]; then
  python3 plate_motion.py preview spec.json prev 0 $(python3 -c "import json;s=json.load(open('spec.json'));n=sum(x['frames'] for x in s['shots']);print(n//2, n-1)")
else
  A=""; [ -f audio.wav ] && A="--audio audio.wav"
  python3 plate_motion.py render spec.json film.mp4 $A
fi
"""


def files(root, media):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in fs:
            p = os.path.join(d, f)
            low = f.lower()
            if low.endswith(REFUSE_EXT) or low in REFUSE_NAMES:
                continue
            if low.endswith(MEDIA_EXT) and not media:
                continue
            yield p, os.path.relpath(p, root)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    root, out, media = argv[1], argv[2], "--include-media" in argv
    extra = {}
    if not os.path.exists(os.path.join(root, "setup.sh")):
        extra["setup.sh"] = SETUP
    if not os.path.exists(os.path.join(root, "run.sh")):
        extra["run.sh"] = RUN
    if not os.path.exists(os.path.join(root, "requirements.txt")):
        extra["requirements.txt"] = "numpy\nopencv-python-headless\n"
    sums, n = [], 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p, rel in sorted(files(root, media)):
            data = open(p, "rb").read()
            z.writestr(rel, data)
            sums.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
            n += 1
        for rel, text in extra.items():
            z.writestr(rel, text)
            sums.append(f"{hashlib.sha256(text.encode()).hexdigest()}  {rel}")
            n += 1
        z.writestr("SHA256SUMS", "\n".join(sums) + "\n")
    print({"out": out, "files": n + 1, "media": media})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
