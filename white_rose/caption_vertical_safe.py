"""Proof of shaped subtitle placement inside a fixed 9:16 editing guide."""
from math import ceil, floor
from pathlib import Path
import re
import tempfile

from . import local_edit

LUMA_THRESHOLD = 40


def prepare(width, height, count):
    if width * 16 != height * 9 or width < 144 or height < 256:
        raise ValueError("vertical_safe captions require a 9:16 canvas at least 144×256")
    if not 1 <= count <= 96 or count * width * height > 200_000_000:
        raise ValueError("vertical_safe caption audit exceeds the frame budget")
    return {"preset": "vertical_safe", "canvas_px": [width, height],
            "safe_box_px": [ceil(width*.12), ceil(height*.55),
                            floor(width*.88)-1, floor(height*.70)-1]}


def _stamp(seconds):
    return f"0:{seconds//60:02d}:{seconds%60:02d}.00"


def _mask_ass(text, count, *, opaque=False):
    # Use the identical layout/shaping, but let the dark border and shadow
    # count by painting every style component white over black.
    output = []
    i = 0
    for line in text.splitlines():
        if line.startswith("Style: Caption,"):
            cells = line.split(",")
            cells[3:7] = ["&H00FFFFFF"] * 4
            line = ",".join(cells)
        elif line.startswith("Dialogue: 0,"):
            layer, _, _, payload = line.split(",", 3)
            if opaque:
                # Only renderer-generated alpha overrides exist in this mode.
                payload = re.sub(r"\\alpha&H[0-9A-F]{2}&", "", payload)
            line = ",".join((layer, _stamp(i), _stamp(i+1), payload))
            i += 1
        output.append(line)
    if i != count:
        raise ValueError("vertical_safe caption audit has a cue count mismatch")
    return "\n".join(output)+"\n"


def _boxes(metadata, count, safe_box):
    rows = {}
    index = None
    coord = re.compile(r"lavfi\.bbox\.(x1|y1|x2|y2)=(\d+)")
    for line in metadata.splitlines():
        header = re.match(r"frame:\s*(\d+)\b", line)
        if header:
            index = int(header[1])
            if index in rows:
                raise ValueError("vertical_safe has duplicate cue frames")
            rows[index] = {}
        elif index is not None and (hit := coord.fullmatch(line.strip())):
            rows[index][hit[1]] = int(hit[2])
    if set(rows) != set(range(count)):
        raise ValueError("vertical_safe cannot verify a visible raster for each cue")
    out = []
    l, t, r, b = safe_box
    for index in range(count):
        try:
            x0,y0,x1,y1 = [rows[index][k] for k in ("x1","y1","x2","y2")]
        except KeyError as exc:
            raise ValueError("vertical_safe caption audit did not return full raster bounds") from exc
        if not (l<=x0<=x1<=r and t<=y0<=y1<=b):
            raise ValueError(f"vertical_safe caption {index+1} leaves the safe region; shorten or split the cue")
        out.append([x0,y0,x1,y1])
    return out


def verify(ff, ass, layout, count, *, opaque=False):
    width,height = layout["canvas_px"]
    with tempfile.TemporaryDirectory(prefix="vertical-caption-", dir=ass.parent) as d:
        mask = Path(d)/"proof.ass"
        mask.write_text(_mask_ass(ass.read_text(encoding="utf-8"), count, opaque=opaque), encoding="utf-8")
        raw = local_edit.run_tool(ff, ["-nostdin","-v","error","-filter_threads","1",
                                       "-f","lavfi","-i",f"color=c=black:s={width}x{height}:r=1",
                                       "-vf","ass=filename=proof.ass:shaping=complex,"
                                       f"bbox=min_val={LUMA_THRESHOLD},metadata=mode=print:file=-",
                                       "-frames:v",str(count),"-an","-f","null","-"],
                                  stdout=True, timeout=45, cwd=mask.parent)
    return _boxes(raw.decode("utf-8"), count, layout["safe_box_px"])
