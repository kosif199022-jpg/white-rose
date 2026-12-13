"""Native procedural paper study from Living Pen paper_surface concepts.
Original implementation using only the core Pillow dependency.
"""
import base64
import hashlib
import io
import random
from PIL import Image
from .drawing_dynamics import integer

PROFILES = {
    "parchment": ((245, 237, 218), 0.065, 0.20, 0.52),
    "cold_press": ((250, 248, 242), 0.11, 0.17, 0.70),
    "washi": ((246, 242, 231), 0.05, 0.50, 0.86),
    "hot_press": ((252, 251, 248), 0.026, 0.06, 0.38),
    "midnight_vellum": ((19, 24, 40), 0.07, 0.29, 0.46),
}

def noise(rng, width, height, dx, dy):
    grid = [[rng.uniform(-1, 1) for _ in range(width//dx+2)]
            for _ in range(height//dy+2)]
    for y in range(height):
        iy, ry = divmod(y, dy)
        v = ry/dy
        for x in range(width):
            ix, rx = divmod(x, dx)
            u = rx/dx
            top = grid[iy][ix]*(1-u)+grid[iy][ix+1]*u
            bot = grid[iy+1][ix]*(1-u)+grid[iy+1][ix+1]*u
            yield top*(1-v)+bot*v

def png(image):
    buf=io.BytesIO()
    image.save(buf,format="PNG")
    raw=buf.getvalue()
    return {"base64":base64.b64encode(raw).decode("ascii"),
            "sha256":hashlib.sha256(raw).hexdigest()}

def paper(payload):
    width=integer(payload.get("width",256),"width",16,768)
    height=integer(payload.get("height",256),"height",16,768)
    seed=integer(payload.get("seed",0),"seed",0,2**32-1)
    profile=payload.get("profile","cold_press")
    if not isinstance(profile,str) or profile not in PROFILES:
        raise ValueError("unknown paper profile")
    rgb,amplitude,fiber_weight,base_mobility=PROFILES[profile]
    rng=random.Random(seed)
    pixels=[]; mobility=[]
    for fine,coarse,fiber in zip(noise(rng,width,height,3,3),
                                noise(rng,width,height,19,17),
                                noise(rng,width,height,29,2)):
        tooth=max(-1,min(1,.7*fine+.3*coarse+fiber_weight*fiber))
        pixels.append(tuple(max(0,min(255,round(c+max(c,76)*amplitude*tooth))) for c in rgb))
        mobility.append(round(255*max(.05,min(1,base_mobility+.15*tooth))))
    surface=Image.new("RGB",(width,height)); surface.putdata(pixels)
    mask=Image.new("L",(width,height)); mask.putdata(mobility)
    return {"width":width,"height":height,"seed":seed,"profile":profile,
            "surface_png":png(surface),"mobility_png":png(mask),
            "mobility_mean":sum(mobility)/(255*len(mobility)),
            "mobility_range":[min(mobility)/255,max(mobility)/255],
            "model":"artistic procedural substrate, not calibrated physical paper"}

HANDLERS={"visual.procedural_paper_surface":paper}
INFO={"visual.procedural_paper_surface":("Generate seeded paper texture and grayscale pigment mobility map","width?, height?, seed?, profile?")}

