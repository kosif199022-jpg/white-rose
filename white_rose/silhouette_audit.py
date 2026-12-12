"""Check overlap, occlusion, or safe-zone coverage of already-projected RGBA silhouettes."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re

from PIL import Image, ImageChops

_NAME = re.compile(r"frame_(\d{6})\.png", re.ASCII)
_MAX_FRAMES = 2000
_MAX_PIXELS = 16_777_216
_MAX_PIXEL_FRAMES = 1_200_000_000


def _sequence(folder):
    folder = Path(folder)
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("choose a regular directory for each silhouette sequence")
    frames = {}
    for path in folder.iterdir():
        if path.suffix.lower() != ".png":
            continue
        match = _NAME.fullmatch(path.name)
        if not match or path.is_symlink() or not path.is_file():
            raise ValueError("expected regular frame_000000.png-style inputs")
        frames[int(match[1])] = path
        if len(frames) > _MAX_FRAMES:
            raise ValueError("frame count exceeds limit")
    ids = sorted(frames)
    if not ids or any(b != a+1 for a,b in zip(ids, ids[1:])):
        raise ValueError("silhouette sequence must be nonempty and contiguous")
    return frames


def _coverage(path, size, frame_count, table):
    with Image.open(path, formats=("PNG",)) as png:
        w, h = png.size
        area = w*h
        if not 0 < area <= _MAX_PIXELS or area*frame_count > _MAX_PIXEL_FRAMES:
            raise ValueError("silhouette pixel budget exceeded")
        if size is not None and size != png.size:
            raise ValueError("all frames and both silhouettes need the same canvas")
        if png.mode != "RGBA" or getattr(png, "n_frames", 1) != 1:
            raise ValueError("expected a single-frame RGBA PNG")
        return png.size, png.getchannel("A").point(table)


def _ranges(frames):
    runs = []
    for frame in frames:
        if runs and frame == runs[-1][1]+1:
            runs[-1][1] = frame
        else:
            runs.append([frame,frame])
    return runs


def _required_frames(spans, lo, hi):
    if not isinstance(spans, (list, tuple)) or len(spans) > _MAX_FRAMES:
        raise ValueError("expected a bounded list of required frame ranges")
    required = set()
    for span in spans:
        if (not isinstance(span, (list, tuple)) or len(span) != 2
                or any(type(n) is not int for n in span)
                or not lo <= span[0] <= span[1] <= hi):
            raise ValueError("required visibility range must fit inside the sequence")
        required.update(range(span[0], span[1]+1))
    return required


def scan(left, right, *, threshold=160, allowed_overlap=0, require_visible=()):
    if type(threshold) is not int or not 1 <= threshold <= 255:
        raise ValueError("threshold must be an integer 1..255")
    if type(allowed_overlap) is not int or not 0 <= allowed_overlap <= _MAX_PIXELS:
        raise ValueError("allowed overlap must be a bounded pixel count")
    a,b = _sequence(left),_sequence(right)
    if a.keys() != b.keys():
        raise ValueError("silhouette sequences must contain the same frame numbers")
    ids=sorted(a)
    required=_required_frames(require_visible,ids[0],ids[-1])
    missing=[]
    table=[255*(n>=threshold) for n in range(256)]
    size=None
    failures=[]
    max_overlap=both=0
    for i in ids:
        size,u=_coverage(a[i],size,len(ids),table)
        _,v=_coverage(b[i],size,len(ids),table)
        box1,box2=u.getbbox(),v.getbbox()
        if box1 is None or box2 is None:
            if i in required:
                missing.append(i)
            continue
        both+=1
        x0,y0=max(box1[0],box2[0]),max(box1[1],box2[1])
        x1,y1=min(box1[2],box2[2]),min(box1[3],box2[3])
        if x0>=x1 or y0>=y1:
            continue
        roi=x0,y0,x1,y1
        overlap=ImageChops.multiply(u.crop(roi),v.crop(roi))
        count=overlap.histogram()[255]
        max_overlap=max(max_overlap,count)
        if count>allowed_overlap:
            x,y,xx,yy=overlap.getbbox()
            failures.append({"frame":i,"overlap_pixels":count,
                             "bbox_xyxy":[x+x0,y+y0,xx+x0,yy+y0]})
    status=("overlap" if failures else "required_visibility_missing" if missing
            else "clear" if both else "no_common_visibility")
    return {"schema":"white-rose.silhouette-audit.v1", "status":status,
            "clear":status=="clear", "frame_count":len(ids), "frame_span":[ids[0],ids[-1]],
            "frames_with_both":both, "canvas":list(size), "alpha_threshold":threshold,
            "allowed_overlap_pixels":allowed_overlap, "max_overlap_pixels":max_overlap,
            "required_visibility_ranges":_ranges(sorted(required)),
            "missing_visibility_ranges":_ranges(missing),
            "fail_ranges":_ranges(v["frame"] for v in failures),"violations":failures}


def scan_safe_zone(folder, safe, *, threshold=160, require_visible=None):
    """Check actual opaque-enough pixels against an inclusive-exclusive rectangle."""
    if type(threshold) is not int or not 1 <= threshold <= 255:
        raise ValueError("threshold must be an integer 1..255")
    if (not isinstance(safe, (list, tuple)) or len(safe) != 4 or
            any(type(v) is not int for v in safe)):
        raise ValueError("expected safe zone x0 y0 x1 y1 as integers")
    frames = _sequence(folder)
    ids = sorted(frames)
    required = (set(ids) if require_visible is None else
                _required_frames(require_visible, ids[0], ids[-1]))
    x0, y0, x1, y1 = safe
    table = [255*(n >= threshold) for n in range(256)]
    size = None
    missing, violations = [], []
    visible = 0
    for frame in ids:
        size, mask = _coverage(frames[frame], size, len(ids), table)
        if not (0 <= x0 < x1 <= size[0] and 0 <= y0 < y1 <= size[1]):
            raise ValueError("safe zone must fit inside the canvas")
        box = mask.getbbox()
        if box is None:
            if frame in required:
                missing.append(frame)
            continue
        visible += 1
        left, top, right, bottom = box
        overshoot = [max(0, x0-left), max(0, y0-top),
                     max(0, right-x1), max(0, bottom-y1)]
        if any(overshoot):
            outside = mask.histogram()[255] - mask.crop(safe).histogram()[255]
            violations.append({"frame": frame, "bbox_xyxy": list(box),
                               "overshoot_ltrb": overshoot, "outside_pixels": outside})
    return {"schema": "white-rose.silhouette-safe-zone.v1",
            "passed": bool(visible) and not missing and not violations,
            "frame_span": [ids[0], ids[-1]], "frame_count": len(ids),
            "canvas": list(size), "safe_xyxy": list(safe), "alpha_threshold": threshold,
            "visible_frames": visible, "required_visibility_ranges": _ranges(sorted(required)),
            "missing_ranges": _ranges(missing),
            "intrusion_ranges": _ranges(item["frame"] for item in violations),
            "violations": violations}


def scan_visibility(actor, front, *, min_visible, threshold=160, required=None):
    """Measure attenuation of a thresholded actor by a declared front alpha layer."""
    if type(min_visible) is not int or not 1 <= min_visible <= 100:
        raise ValueError("minimum visible percent must be an integer 1..100")
    if type(threshold) is not int or not 1 <= threshold <= 255:
        raise ValueError("threshold must be an integer 1..255")
    a, b = _sequence(actor), _sequence(front)
    if a.keys() != b.keys():
        raise ValueError("actor and front sequences must contain the same frame numbers")
    ids = sorted(a)
    selected = ids if required is None else sorted(_required_frames(required, ids[0], ids[-1]))
    if not selected:
        raise ValueError("visibility selection must be nonempty")
    actor_table = [255*(n >= threshold) for n in range(256)]
    front_table = list(range(256))
    missing, failed, samples = [], [], []
    worst, worst_frame, size = None, None, None
    for frame in selected:
        size, mask = _coverage(a[frame], size, len(ids), actor_table)
        _, foreground = _coverage(b[frame], size, len(ids), front_table)
        box = mask.getbbox()
        if box is None:
            missing.append(frame)
            continue
        mask = mask.crop(box)
        capacity = 255 * mask.histogram()[255]
        covered = ImageChops.multiply(mask, foreground.crop(box))
        blocked = sum(i*n for i, n in enumerate(covered.histogram()))
        remaining = capacity - blocked
        percent = Fraction(100 * remaining, capacity)
        if worst is None or percent < worst:
            worst, worst_frame = percent, frame
        if percent < min_visible:
            failed.append(frame)
        samples.append({"frame": frame, "coverage_units": capacity,
                        "blocked_units": blocked, "visible_percent": round(float(percent), 4)})
    return {"schema": "white-rose.layer-visibility.v1", "passed": not missing and not failed,
            "canvas": list(size), "actor_alpha_threshold": threshold,
            "min_visible_percent": min_visible, "required_ranges": _ranges(selected),
            "missing_ranges": _ranges(missing), "occlusion_ranges": _ranges(failed),
            "worst_frame": worst_frame, "samples": samples}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a",type=Path)
    parser.add_argument("b",type=Path,nargs="?")
    parser.add_argument("--safe-zone",type=int,nargs=4,metavar=("X0","Y0","X1","Y1"))
    parser.add_argument("--min-visible",type=int,help="measure actor visibility behind the second layer")
    parser.add_argument("--threshold",type=int,default=160)
    parser.add_argument("--allowed-overlap",type=int,default=0)
    parser.add_argument("--require-visible",nargs=2,type=int,action="append",default=[],
                        metavar=("START","END"),help="require mask(s) visible on inclusive frame IDs; repeatable")
    opts=parser.parse_args(argv)
    if (opts.b is None) == (opts.safe_zone is None):
        parser.error("choose a second sequence or --safe-zone, not both")
    if opts.min_visible is not None and (opts.safe_zone is not None or opts.allowed_overlap):
        parser.error("--min-visible requires two layers and no --allowed-overlap")
    if opts.safe_zone is not None and opts.allowed_overlap:
        parser.error("--allowed-overlap is only for two-sequence overlap")
    try:
        if opts.min_visible is not None:
            report=scan_visibility(opts.a,opts.b,min_visible=opts.min_visible,
                                   threshold=opts.threshold,required=opts.require_visible or None)
        elif opts.safe_zone is None:
            report=scan(opts.a,opts.b,threshold=opts.threshold,allowed_overlap=opts.allowed_overlap,
                        require_visible=opts.require_visible)
        else:
            report=scan_safe_zone(opts.a,opts.safe_zone,threshold=opts.threshold,
                                  require_visible=opts.require_visible or None)
    except (OSError,ValueError,Image.DecompressionBombError) as exc:
        parser.exit(2,f"{exc}\n")
    print(json.dumps(report))
    return 0 if report.get("passed", report.get("clear")) else 1


if __name__=="__main__":
    raise SystemExit(main())
