"""An original two-plate screening renderer for still-image camera shots."""
from hashlib import sha256
import math

from PIL import Image

INKS = {
    "coral": ((225, 59, 114), 15),
    "teal": ((23, 133, 145), 75),
    "blue": ((47, 85, 163), 45),
    "charcoal": ((40, 35, 37), 105),
}
PAPER = (248, 237, 219)


def plan(spec, size):
    if not isinstance(spec, dict) or set(spec) - {"inks", "pitch_px", "misregister_px", "seed"}:
        raise ValueError("risograph expects inks, pitch_px, misregister_px and seed")
    w, h = size
    if w*h>4_000_000:
        raise ValueError("risograph source exceeds 4 megapixels")
    inks = spec.get("inks", ["teal", "coral"])
    if (not isinstance(inks, list) or len(inks)!=2 or
            any(not isinstance(v,str) or v not in INKS for v in inks) or inks[0]==inks[1]):
        raise ValueError("risograph needs two distinct ink names")
    values = {"pitch_px": spec.get("pitch_px", 7), "misregister_px": spec.get("misregister_px", 2),
              "seed": spec.get("seed", 7)}
    for key, lo, hi in [("pitch_px",4,18),("misregister_px",0,4),("seed",0,65535)]:
        if type(values[key]) is not int or not lo <= values[key] <= hi:
            raise ValueError(f"risograph {key} must be an integer between {lo} and {hi}")
    return {"inks": list(inks), **values}


def _screen(width, degrees, pitch):
    a = math.radians(degrees)
    kx,ky = math.tau*math.cos(a)/pitch,math.tau*math.sin(a)/pitch
    u = [(math.cos(x*kx), math.sin(x*kx)) for x in range(width)]
    v = [(math.cos(-x*ky), math.sin(-x*ky)) for x in range(width)]
    return kx,ky,u,v


def render(image, spec):
    """Bake rotated halftone plates onto the source coordinates, once per shot."""
    spec = plan(spec,image.size)
    w,h = image.size
    ink1,ink2 = (INKS[key] for key in spec["inks"])
    screens = [_screen(w,ink[1],spec["pitch_px"]) for ink in (ink1,ink2)]
    d = spec["misregister_px"]
    seed = spec["seed"]
    luminance = image.convert("L").tobytes()
    shadow = [max(0., min(1.,(.79-y/255)/.79)) for y in range(256)]
    middle = [max(0.,1.-abs(y/255-.40)/.45) for y in range(256)]
    palette = []
    for code in range(4):
        for tone in range(-3,4):
            rgb = []
            for c in range(3):
                val = PAPER[c]+tone
                if code&1: val = val*ink1[0][c]//255
                if code&2: val = val*ink2[0][c]//255
                rgb.append(val)
            palette.append(bytes(rgb))
    out = bytearray()
    printed = [0,0,0]
    for y in range(h):
        row=[]
        for i,(kx,ky,u,v) in enumerate(screens):
            # Sample the second plate at (x-d,y-d) without wrapping the paper.
            z=(y-i*d)
            a=z*ky-i*d*kx
            b=z*kx+i*d*ky
            row.append((math.cos(a),math.sin(a),math.cos(b),math.sin(b),u,v))
        offset=y*w
        c0,s0,c1,s1,u1,v1=row[0]
        d0,t0,d1,t1,u2,v2=row[1]
        for x in range(w):
            lum = luminance[offset+x]
            shade=.5+.25*(u1[x][0]*c0-u1[x][1]*s0+v1[x][0]*c1-v1[x][1]*s1)
            mid=.5+.25*(u2[x][0]*d0-u2[x][1]*t0+v2[x][0]*d1-v2[x][1]*t1)
            one=shade<shadow[lum]
            two=x>=d and y>=d and mid<middle[luminance[(y-d)*w+x-d]]
            code=int(one)+2*int(two)
            printed[0]+=one
            printed[1]+=two
            printed[2]+=code==3
            grain=(((x+41)*73856093 ^ (y+73)*19349663 ^ seed*83492791) >> 8) % 7
            out.extend(palette[code*7+grain])
    return Image.frombytes("RGB",(w,h),bytes(out)), {
        **spec,"angles_deg":[ink1[1],ink2[1]],"plate_pixels":printed[:2],
        "overprint_pixels":printed[2],"print_rgb_sha256":sha256(out).hexdigest(),
        "reference_space":"oriented_source",
    }
