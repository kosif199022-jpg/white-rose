"""Film a page from a local PDF without re-typesetting it."""
from hashlib import sha256
from pathlib import Path
import re
import shutil
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from . import photo_camera
from .local_edit import input_file, run_tool
from .production import integer

MAX_PDF = 16 * 1024 * 1024
MAX_RASTER_EDGE = 3000


def render(spec, dest, *, root, width, height, frames, fps, ff):
    if not isinstance(spec,dict) or not {"pdf","page","camera"} <= spec.keys() <= {
            "pdf","page","camera","matte"}:
        raise ValueError("document shot needs pdf, page, camera and an optional matte")
    page = integer(spec["page"],1,1000)
    matte = spec.get("matte","#142830")
    if not isinstance(matte,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",matte):
        raise ValueError("document matte must be an RGB hex color")
    source = Path(input_file(spec["pdf"],root,{".pdf"}))
    with source.open("rb") as f:
        pdf=f.read(MAX_PDF+1)
    if len(pdf)>MAX_PDF or not pdf.startswith(b"%PDF-"):
        raise ValueError("document needs a local PDF of at most 16 MiB")
    exe = shutil.which("pdftocairo")
    if not exe:
        raise ValueError("document shot needs the trusted local Poppler pdftocairo command")
    with tempfile.TemporaryDirectory(prefix="document-shot-",dir=Path(dest).parent) as folder:
        temp=Path(folder).resolve()
        snapshot=temp/"source.pdf"
        snapshot.write_bytes(pdf)
        prefix=temp/"raster"
        run_tool(exe,["-png","-singlefile","-cropbox","-f",str(page),"-l",str(page),
                      "-scale-to",str(MAX_RASTER_EDGE),str(snapshot),str(prefix)],timeout=20)
        raster=prefix.with_suffix(".png")
        if not raster.exists():
            raise ValueError("document rasterization did not produce the selected page")
        if raster.stat().st_size>30_000_000:
            raise ValueError("document page exceeds raster size limit")
        cw,ch=width*2,height*2
        with Image.open(raster,formats=["PNG"]) as image:
            if min(image.size)<16 or max(image.size)>MAX_RASTER_EDGE+1 or image.mode!="RGB":
                raise ValueError("document page needs valid bounded RGB geometry")
            realized=list(image.size)
            paper=ImageOps.contain(image,(round(cw*.84),round(ch*.8)),Image.Resampling.LANCZOS)
        x,y=(cw-paper.width)//2,(ch-paper.height)//2
        blank=Image.new("RGB",(cw,ch),matte)
        mask=Image.new("L",(cw,ch))
        depth=max(2,round(min(cw,ch)*.019))
        ImageDraw.Draw(mask).rectangle((x,y+depth,x+paper.width-1,y+paper.height-1+depth),fill=150)
        blank.paste("#000000",(0,0,cw,ch),mask.filter(ImageFilter.GaussianBlur(depth)))
        blank.paste(paper,(x,y))
        plate=temp/"plate.png"
        blank.save(plate)
        result=photo_camera.render({"image":plate.name,"camera":spec["camera"]},dest,root=temp,
                                   width=width,height=height,frames=frames,fps=fps,ff=ff)
    return {"renderer":"Poppler pdftocairo / Pillow / FFmpeg","page":page,
            "pdf_sha256":sha256(pdf).hexdigest(),"page_raster_size":realized,
            "paper_box":[x,y,x+paper.width,y+paper.height],"plate_size":[cw,ch],
            "camera":result["camera"],"first_window":result["first_window"],
            "last_window":result["last_window"],"trajectory_sha256":result["trajectory_sha256"]}
