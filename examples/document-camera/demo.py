"""Create an original vector case-study sheet and film its detail."""
from pathlib import Path
import json

from white_rose.produce import produce


def pdf(path, stream):
    data=stream.encode("ascii")
    objs=[b"<< /Type /Catalog /Pages 2 0 R >>",
          b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
          b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 320 460] /Contents 4 0 R "
          b"/Resources << /Font << /F1 5 0 R >> >> >>",
          f"<< /Length {len(data)} >>\nstream\n".encode()+data+b"\nendstream",
          b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out=bytearray(b"%PDF-1.4\n")
    offsets=[0]
    for i,o in enumerate(objs,1):
        offsets.append(len(out))
        out+=f"{i} 0 obj\n".encode()+o+b"\nendobj\n"
    xref=len(out)
    out+=f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode()
    for a in offsets[1:]:out+=f"{a:010} 00000 n \n".encode()
    out+=f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(out)


def main():
    root=Path(__file__).resolve().parent
    rows=[
        ".96 .93 .87 rg 0 0 320 460 re f",
        ".07 .18 .18 rg 22 48 276 298 re f",
        "BT /F1 10 Tf .47 .43 .35 rg 24 429 Td (WHITE ROSE    /    FIELD NOTES 01) Tj ET",
        "BT /F1 34 Tf .09 .20 .23 rg 22 385 Td (The Night Tide) Tj ET",
        "BT /F1 12 Tf .46 .42 .34 rg 24 362 Td (A study in wave lines and tidal rhythm) Tj ET",
        "BT /F1 9 Tf .46 .42 .34 rg 24 25 Td (01  /  LINE STUDIES) Tj  195 0 Td (KOSIF STUDIO) Tj ET",
    ]
    for i in range(16):
        y=90+i*14
        r,g,b=.36+i*.027,.75-i*.01,.7-i*.022
        rows.append(f"{r:.3f} {g:.3f} {b:.3f} RG 1.1 w 40 {y} m "
                    f"95 {y+52-i} 128 {y-34+i} 172 {y} c 206 {y+34-i} "
                    f"237 {y-36+i} 280 {y} c S")
    pdf(root/"field-notes.pdf","\n".join(rows))
    shot={"pdf":"field-notes.pdf","page":1,"matte":"#18312f","camera":{"keyframes":[
        {"frame":0,"x":.5,"y":.5,"scale":1},
        {"frame":12,"x":.5,"y":.5,"scale":1},
        {"frame":72,"x":.53,"y":.59,"scale":.64},
        {"frame":83,"x":.53,"y":.59,"scale":.64}]}}
    (root/"scene.json").write_text(json.dumps(shot),encoding="utf-8")
    job={"mode":"pro","width":432,"height":768,"fps":24,"sound":None,
         "shots":[{"kind":"document","source":"scene.json","frames":84}]}
    (root/"production.json").write_text(json.dumps(job),encoding="utf-8")
    produce(root/"production.json",root/"WhiteRose_PDF_Camera.mp4")


if __name__=="__main__":
    main()
