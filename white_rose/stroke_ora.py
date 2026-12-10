"""Export a timed ink snapshot as a portable, editable OpenRaster stack."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from xml.etree.ElementTree import Element, SubElement, tostring
from zipfile import ZipFile, ZipInfo, ZIP_STORED

from . import production_strokeir


def png(image):
    raw=io.BytesIO()
    image.save(raw,format="PNG",compress_level=6)
    return raw.getvalue()


def export(spec, output, *, width, height, at=None, transparent=False):
    from PIL import Image

    if (type(width) is not int or type(height) is not int
            or not 64<=width<=1080 or not 64<=height<=1920):
        raise ValueError("OpenRaster canvas must be within 64–1080 by 64–1920")
    if at is not None and (type(at) not in (float,int) or not 0<=at<=20):
        raise ValueError("snapshot time must be within 0–20 seconds")
    ir,(paper,ink)=production_strokeir.prepare(spec,width,height,20)
    if width*height*(ir["stroke_count"]+1)>60_000_000:
        raise ValueError("OpenRaster layer raster budget exceeded")
    instant=max(s["end_s"] for s in ir["strokes"]) if at is None else at
    output=Path(output).absolute()
    if output.suffix.lower()!=".ora" or output.exists() or output.is_symlink():
        raise ValueError("choose a new .ora output")
    root=Element("image",{"w":str(width),"h":str(height),"version":"0.0.6","name":"White Rose timed ink"})
    stack=SubElement(root,"stack")
    merged=Image.new("RGBA",(width,height),(0,0,0,0))
    entries=[]
    with tempfile.TemporaryDirectory(prefix=".white-rose-ora-",dir=output.parent) as folder:
        tmp=Path(folder)/"out.ora"
        with ZipFile(tmp,"w") as archive:
            def add(path,data):
                archive.writestr(ZipInfo(path),data,compress_type=ZIP_STORED)

            def layer(name, image, ident, offset=(0,0)):
                src=f"data/{ident}.png"
                add(src,png(image))
                merged.alpha_composite(image,dest=offset)
                entries.append({"name":name,"src":src,"x":str(offset[0]),"y":str(offset[1]),
                                "opacity":"1.0","visibility":"visible","composite-op":"svg:src-over"})

            add("mimetype",b"image/openraster")
            if not transparent:
                layer("Paper",Image.new("RGBA",(width,height),paper),"paper")
            ink_count=0
            for i,stroke in enumerate(ir["strokes"],1):
                if stroke["start_s"]>instant:
                    continue
                mask=next(production_strokeir.sampled_masks({"strokes":[stroke]},width,height,[instant]))
                rect=mask.getbbox()
                if not rect:
                    continue
                cropped=mask.crop(rect)
                paint=Image.new("RGBA",cropped.size,ink)
                paint.putalpha(cropped)
                layer(f"Ink {i:02d}",paint,f"stroke-{i:02d}",rect[:2])
                ink_count+=1
            # OpenRaster lists topmost first; compositing ran bottom-to-top.
            for attrs in reversed(entries):
                SubElement(stack,"layer",attrs)
            add("stack.xml",tostring(root,encoding="utf-8",xml_declaration=True))
            add("mergedimage.png",png(merged))
            thumb=merged.copy()
            thumb.thumbnail((256,256),Image.Resampling.LANCZOS)
            add("Thumbnails/thumbnail.png",png(thumb))
            if not ink_count:
                raise ValueError("no visible ink at the requested time")
        with tmp.open("rb") as stream:
            digest=hashlib.file_digest(stream,"sha256").hexdigest()
        os.link(tmp,output)
    return {"format":"ora","width":width,"height":height,"ink_layers":ink_count,
            "paper_layer":not transparent,"snapshot_seconds":instant,
            "width_mode":ir["width_mode"],"ir_sha256":ir["sha256"],"sha256":digest}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--width",type=int,required=True)
    p.add_argument("--height",type=int,required=True)
    p.add_argument("--at",type=float)
    p.add_argument("--transparent",action="store_true")
    a=p.parse_args()
    try:
        with a.source.open("rb") as f:
            raw=f.read(250001)
        if len(raw)>250000:
            raise ValueError("stroke source exceeds 250 KB")
        print(json.dumps(export(json.loads(raw),a.output,width=a.width,height=a.height,
                                at=a.at,transparent=a.transparent),ensure_ascii=False))
    except (OSError,ValueError) as exc:
        p.exit(2,f"{exc}\n")


if __name__=="__main__":
    main()
