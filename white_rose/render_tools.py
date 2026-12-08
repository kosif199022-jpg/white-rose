"""Offline, bounded raster, PNG integrity and frame partition helpers."""
import base64
import binascii
import hashlib
import re
import struct
import zlib

PNG = b"\x89PNG\r\n\x1a\n"
MAX_SIZE = 512


def _int(v, low, high):
    if type(v) is not int or not low <= v <= high:
        raise ValueError(f"expected integer between {low} and {high}")
    return v


def _rgb(v):
    if not isinstance(v, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",v):
        raise ValueError("color must be #RRGGBB")
    return bytes.fromhex(v[1:])


def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", binascii.crc32(kind+data) & 0xffffffff))


def stroke_png(payload):
    """Generate an opaque RGB image from round-capped polylines."""
    w,h=(_int(payload.get(k),1,MAX_SIZE) for k in ("width","height"))
    bg=_rgb(payload.get("background","#ffffff"))
    pixels=bytearray(bg*(w*h))
    strokes=payload.get("strokes")
    if not isinstance(strokes,list) or not 1<=len(strokes)<=64:
        raise ValueError("strokes must be a list of 1–64 polylines")
    budget=0
    for stroke in strokes:
        if not isinstance(stroke,dict): raise ValueError("invalid stroke")
        color=_rgb(stroke.get("color","#202040"))
        r=_int(stroke.get("radius",2),1,32)
        points=stroke.get("points")
        if not isinstance(points,list) or not 1<=len(points)<=128:
            raise ValueError("points must be a list of 1–128 coordinates")
        xy=[]
        for p in points:
            if not isinstance(p,list) or len(p)!=2: raise ValueError("expected [x,y]")
            xy.append((_int(p[0],0,w-1),_int(p[1],0,h-1)))
        # Center-line raster traversal with a circular integer stamp.
        offsets=[(x,y) for y in range(-r,r+1) for x in range(-r,r+1)
                 if x*x+y*y<=r*r]
        spans=list(zip(xy,xy[1:])) or [(xy[0],xy[0])]
        for (x,y),(ex,ey) in spans:
            dx,dy=abs(ex-x),-abs(ey-y)
            budget+=(max(dx,-dy)+1)*len(offsets)
            if budget>8_000_000: raise ValueError("stroke work budget exceeded")
            sx,sy=1 if x<ex else -1,1 if y<ey else -1
            err=dx+dy
            while True:
                for ox,oy in offsets:
                    px,py=x+ox,y+oy
                    if 0<=px<w and 0<=py<h:
                        i=(py*w+px)*3
                        pixels[i:i+3]=color
                if x==ex and y==ey: break
                e=err*2
                if e>=dy: err+=dy; x+=sx
                if e<=dx: err+=dx; y+=sy
    stride=w*3
    rows=b"".join(b"\0"+pixels[y*stride:(y+1)*stride] for y in range(h))
    blob=(PNG+_chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+
          _chunk(b"IDAT",zlib.compress(rows,6))+_chunk(b"IEND",b""))
    return {"format":"png","width":w,"height":h,
            "png_base64":base64.b64encode(blob).decode("ascii"),
            "sha256":hashlib.sha256(blob).hexdigest()}


def png_integrity(payload):
    """Check framing, CRC and RGB(A) scanline stream without displaying it."""
    s=payload.get("png_base64")
    if not isinstance(s,str) or len(s)>1_400_000:
        raise ValueError("expected bounded png_base64")
    try: raw=base64.b64decode(s,validate=True)
    except binascii.Error as exc: raise ValueError("invalid Base64") from exc
    if not raw.startswith(PNG): raise ValueError("invalid PNG signature")
    i=8; count=0; w=h=stride=0; parts=[]; ended=False; idat_closed=False
    while i+12<=len(raw):
        n=int.from_bytes(raw[i:i+4],"big")
        kind=raw[i+4:i+8]
        if i+12+n>len(raw) or not re.fullmatch(rb"[A-Za-z]{4}",kind):
            raise ValueError("invalid PNG chunk framing")
        data=raw[i+8:i+8+n]
        crc=int.from_bytes(raw[i+8+n:i+12+n],"big")
        if binascii.crc32(kind+data)&0xffffffff!=crc:
            raise ValueError("PNG chunk CRC mismatch")
        i+=12+n; count+=1
        if count>1024: raise ValueError("too many PNG chunks")
        if kind==b"IHDR":
            if count!=1 or n!=13: raise ValueError("invalid IHDR")
            w,h,bpp,mode,comp,filtering,interlace=struct.unpack(">IIBBBBB",data)
            _int(w,1,MAX_SIZE); _int(h,1,MAX_SIZE)
            if bpp!=8 or mode not in (2,6) or (comp,filtering,interlace)!=(0,0,0):
                raise ValueError("only non-interlaced 8-bit RGB or RGBA supported")
            stride=1+w*(3 if mode==2 else 4)
        elif count==1: raise ValueError("IHDR must be first")
        elif kind==b"IDAT":
            if idat_closed: raise ValueError("IDAT chunks must be contiguous")
            parts.append(data)
        elif kind==b"IEND":
            if n or not parts or i!=len(raw): raise ValueError("invalid IEND")
            ended=True
            break
        else:
            if kind[0]<97: raise ValueError("unsupported critical PNG chunk")
            idat_closed|=bool(parts)
    if not ended: raise ValueError("PNG missing IEND")
    try:
        dec=zlib.decompressobj()
        rows=dec.decompress(b"".join(parts),stride*h+1)
    except zlib.error as exc: raise ValueError("invalid PNG compression stream") from exc
    if len(rows)!=stride*h or not dec.eof or dec.unused_data or any(f>4 for f in rows[::stride]):
        raise ValueError("invalid PNG scanlines")
    return {"valid":True,"width":w,"height":h,"chunks":count,
            "sha256":hashlib.sha256(raw).hexdigest(),
            "scope":"bounded RGB/RGBA scanline integrity; not visual quality"}


def frame_shards(payload):
    """Split a frame interval into deterministic balanced half-open ranges."""
    frames=_int(payload.get("frame_count"),1,1_000_000)
    workers=_int(payload.get("workers"),1,256)
    first=_int(payload.get("first_frame",0),0,1_000_000)
    count=min(frames,workers)
    q,r=divmod(frames,count)
    ranges=[];start=first
    for i in range(count):
        end=start+q+int(i<r)
        ranges.append({"shard":i,"start_frame":start,"stop_frame_exclusive":end,
                       "frame_count":end-start})
        start=end
    return {"frame_count":frames,"ranges":ranges,"scope":"schedule only; no job started"}


HANDLERS={"render.stroke_png":stroke_png,"render.png_integrity":png_integrity,
          "render.frame_shards":frame_shards}
INFO={"render.stroke_png":("رسم خطوط دائرية الأطراف إلى PNG محلي","width, height, strokes[], background?"),
      "render.png_integrity":("فحص بنية وصحة PNG محدود الحجم","png_base64"),
      "render.frame_shards":("تقسيم الإطارات إلى نطاقات متوازنة","frame_count, workers, first_frame?")}
