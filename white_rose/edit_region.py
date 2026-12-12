"""Check whether a rendered edit changed any pixels outside its declared region."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops

from .silhouette_audit import _MAX_PIXELS, _MAX_PIXEL_FRAMES, _ranges, _sequence


def _load(path, size, count):
    with Image.open(path, formats=("PNG",)) as img:
        area = img.width*img.height
        if not 0 < area <= _MAX_PIXELS or area*count*2 > _MAX_PIXEL_FRAMES:
            raise ValueError("paired sequence exceeds pixel budget")
        if size is not None and img.size != size:
            raise ValueError("all images must have the same canvas")
        if img.mode != "RGBA" or getattr(img, "n_frames", 1) != 1:
            raise ValueError("expected an individual RGBA PNG")
        return img.copy()


def _changed(a,b,table):
    channels = ImageChops.difference(a,b).split()
    greatest = channels[0]
    for c in channels[1:]:
        greatest = ImageChops.lighter(greatest,c)
    return greatest.point(table)


def audit(before, after, rectangle, *, allowed_frames=None, tolerance=0, on_violation=None):
    if type(tolerance) is not int or not 0 <= tolerance <= 31:
        raise ValueError("tolerance must be 0–31 channel levels")
    if (not isinstance(rectangle,(tuple,list)) or len(rectangle)!=4 or
            any(type(v) is not int for v in rectangle)):
        raise ValueError("declare a rectangle x0 y0 x1 y1 using integers")
    a,b = _sequence(before),_sequence(after)
    if a.keys()!=b.keys():
        raise ValueError("both sequences must contain the same frame numbers")
    ids=sorted(a)
    window = (ids[0],ids[-1]) if allowed_frames is None else allowed_frames
    if (not isinstance(window,(tuple,list)) or len(window)!=2 or
            any(type(x) is not int for x in window) or not ids[0]<=window[0]<=window[1]<=ids[-1]):
        raise ValueError("allowed frame range must fit the sequence")
    table = [255*(v>tolerance) for v in range(256)]
    x0,y0,x1,y1 = rectangle
    size = None
    outside = inside = 0
    violations, changed = [], []
    for frame in ids:
        a_img = _load(a[frame],size,len(ids))
        size = a_img.size
        b_img = _load(b[frame],size,len(ids))
        if not (0<=x0<x1<=size[0] and 0<=y0<y1<=size[1]):
            raise ValueError("rectangle must fit the common canvas")
        mask = _changed(a_img,b_img,table)
        if mask.getbbox() is None:
            continue
        changed.append(frame)
        if window[0]<=frame<=window[1]:
            inside += mask.crop(rectangle).histogram()[255]
            mask.paste(0,tuple(rectangle))
        box = mask.getbbox()
        if box is not None:
            count = mask.histogram()[255]
            outside += count
            finding = {"frame": frame, "outside_pixels": count, "outside_bbox_xyxy": list(box)}
            violations.append(finding)
            if on_violation is not None:
                on_violation(finding.copy(), a_img, b_img, mask)
    return {"schema":"white-rose.edit-region.v1","passed":inside>0 and not violations,
            "status":"outside_change" if violations else ("confined" if inside else "no_change"),
            "canvas":list(size),"frame_count":len(ids),"allowed_xyxy":list(rectangle),
            "allowed_frames":list(window),"channel_tolerance":tolerance,
            "changed_ranges":_ranges(changed),"fail_ranges":_ranges(v["frame"] for v in violations),
            "inside_changed_pixels":inside,"outside_changed_pixels":outside,"violations":violations}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before",type=Path)
    p.add_argument("after",type=Path)
    p.add_argument("--region",nargs=4,required=True,type=int,metavar=("X0","Y0","X1","Y1"))
    p.add_argument("--frames",nargs=2,type=int,metavar=("FIRST","LAST"))
    p.add_argument("--tolerance",type=int,default=0)
    args=p.parse_args(argv)
    try:
        result=audit(args.before,args.after,args.region,allowed_frames=args.frames,
                     tolerance=args.tolerance)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        p.error(str(exc))
    print(json.dumps(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

