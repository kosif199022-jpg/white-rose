"""Recover a transparent plate from registered renders on pure black and white."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile

from PIL import Image


class MatteMismatch(ValueError):
    def __init__(self, proof):
        super().__init__("the pair does not match a single RGBA plate at the requested tolerance")
        self.proof = proof


def _read(path):
    path = Path(path).resolve(strict=True)
    if path.suffix.lower() != ".png" or not path.is_file() or path.stat().st_size > 20*1024**2:
        raise ValueError("use a local PNG of at most 20 MiB")
    with Image.open(path, formats=["PNG"]) as image:
        w,h = image.size
        if not 1 <= w <= 4096 or not 1 <= h <= 4096 or w*h > 4096*2160:
            raise ValueError("image dimensions exceed the supported canvas")
        if image.mode != "RGB" or image.n_frames != 1:
            raise ValueError("use single-frame 8-bit RGB composites, not indexed or transparent files")
        return image.size, image.tobytes(), image.info.get("icc_profile")


def recover(black, white, output, *, tolerance=0):
    """Check both backgrounds by re-compositing each reconstructed pixel."""
    if type(tolerance) is not int or not 0 <= tolerance <= 2:
        raise ValueError("tolerance must be 0, 1 or 2 channel levels")
    dst = Path(output)
    if dst.suffix.lower() != ".png" or dst.exists() or dst.is_symlink():
        raise ValueError("choose a new .png destination")
    size,b,b_profile = _read(black)
    w_size,w,w_profile = _read(white)
    if size != w_size or b_profile != w_profile:
        raise ValueError("the two composites must be aligned and match in size and ICC profile")
    count=size[0]*size[1]
    art=bytearray(count*4)
    checked=bad=impure=opaque=transparent=maximum=spread_max=0
    first_bad=None
    for off in range(0,len(b),3):
        d0,d1,d2=(w[off]-b[off],w[off+1]-b[off+1],w[off+2]-b[off+2])
        low,high=min(d0,d1,d2),max(d0,d1,d2)
        spread_max=max(high-low,spread_max)
        a = 255-max(0,min(255,d0+d1+d2-low-high))
        bg = 255-a
        i=4*checked
        art[i+3]=a
        err=0
        for c in range(3):
            x,y=b[off+c],w[off+c]
            # Split the quantization discrepancy across both observations.
            premul=max(0,min(a,(x+y-bg+1)//2))
            col=(premul*255+a//2)//a if a else 0
            art[i+c]=col
            comp=(col*a+127)//255
            err=max(err,abs(comp-x),abs(comp+bg-y))
        maximum=max(maximum,err)
        if a==0: transparent+=1
        elif a==255: opaque+=1
        else: impure+=1
        if err>tolerance:
            bad+=1
            if first_bad is None:
                first_bad=[checked % size[0],checked // size[0]]
        checked+=1
    proof=dict(ok=not bad,width=size[0],height=size[1],pixels_checked=checked,
               exact_recomposition=maximum==0, max_channel_error=maximum,
               tolerance=tolerance,pixels_outside_tolerance=bad,first_failed_pixel=first_bad,
               fully_transparent=transparent,fully_opaque=opaque,partially_transparent=impure,
               max_background_delta_spread=spread_max)
    if bad:
        raise MatteMismatch(proof)
    image=Image.frombytes("RGBA",size,bytes(art))
    with tempfile.TemporaryDirectory(dir=dst.parent,prefix=".dua-matte-") as directory:
        tmp=Path(directory)/"plate.png"
        kwargs={"icc_profile":b_profile} if b_profile else {}
        image.save(tmp,format="PNG",**kwargs)
        # Verify the exact bytes that the compositing stage will read.
        with Image.open(tmp) as saved:
            if saved.mode!="RGBA" or saved.size!=size or saved.tobytes()!=bytes(art):
                raise ValueError("written plate differs from the verified pixels")
        os.link(tmp,dst)
    return proof


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("black",type=Path)
    p.add_argument("white",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--tolerance",type=int,default=0)
    args=p.parse_args(argv)
    try:
        r=recover(args.black,args.white,args.output,tolerance=args.tolerance)
    except MatteMismatch as exc:
        print(json.dumps(exc.proof,indent=2))
        return 1
    except (OSError,ValueError,Image.DecompressionBombError) as exc:
        print(json.dumps({"ok":False,"unverified":str(exc)},ensure_ascii=False))
        return 2
    print(json.dumps(r,indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())

