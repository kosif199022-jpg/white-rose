import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image

from white_rose import document_shot
from white_rose.produce import produce


def sample_pdf(path):
    # Page tree order is deliberately different from object order.
    pages=[b"1 0 0 rg 20 0 160 100 re f", b"0 0 1 rg 20 0 160 100 re f"]
    objs=[b"<< /Type /Catalog /Pages 2 0 R >>",
          b"<< /Type /Pages /Kids [4 0 R 3 0 R] /Count 2 >>"]
    for i in (5,6):
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 100] "
                    f"/CropBox [20 0 180 100] /Contents {i} 0 R >>".encode())
    for p in pages:
        objs.append(f"<< /Length {len(p)} >>\nstream\n".encode()+p+b"\nendstream")
    out=bytearray(b"%PDF-1.4\n")
    offsets=[]
    for i,p in enumerate(objs,1):
        offsets.append(len(out))
        out+=f"{i} 0 obj\n".encode()+p+b"\nendobj\n"
    i=len(out)
    out+=b"xref\n0 7\n0000000000 65535 f \n"
    for offset in offsets: out+=f"{offset:010} 00000 n \n".encode()
    out+=f"trailer\n<< /Root 1 0 R /Size 7 >>\nstartxref\n{i}\n%%EOF\n".encode()
    path.write_bytes(out)


TOOLS=all(shutil.which(tool) for tool in ("pdftocairo","ffmpeg","ffprobe"))
SPEC={"pdf":"notes.pdf","page":1,"camera":{"keyframes":[
    {"frame":0,"x":.5,"y":.5,"scale":1},{"frame":11,"x":.5,"y":.5,"scale":.65}]}}
PROJECT={"mode":"pro","width":144,"height":256,"fps":12,"sound":None,
         "shots":[{"kind":"document","source":"shot.json","frames":12}]*2}


def stage(root,spec=SPEC):
    sample_pdf(root/"notes.pdf")
    (root/"shot.json").write_text(json.dumps(spec))
    (root/"second.json").write_text(json.dumps({**SPEC,"page":2}))
    job={**PROJECT,"shots":[PROJECT["shots"][0],{**PROJECT["shots"][1],"source":"second.json"}]}
    (root/"project.json").write_text(json.dumps(job))


class PDFProduction(unittest.TestCase):
    @unittest.skipUnless(TOOLS,"requires Poppler and FFmpeg")
    def test_cropbox_page_order_and_full_page_to_detail_on_decoded_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);stage(root)
            movie=root/"out.mp4"
            proof=produce(root/"project.json",movie)
            a,b=[shot["document"] for shot in proof["shots"]]
            self.assertEqual([a["page"],b["page"]],[1,2])
            self.assertEqual(a["pdf_sha256"],hashlib.sha256((root/"notes.pdf").read_bytes()).hexdigest())
            self.assertAlmostEqual(a["page_raster_size"][0]/a["page_raster_size"][1],1.6,delta=.002)
            x,y,right,bot=a["paper_box"]
            self.assertAlmostEqual((right-x)/(bot-y),1.6,delta=.02)
            self.assertLess(a["last_window"][2]-a["last_window"][0],a["first_window"][2])
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(movie),"-f","rawvideo","-pix_fmt","rgb24","-"])
            n=144*256*3
            def frame(i):return Image.frombytes("RGB",(144,256),raw[i*n:(i+1)*n])
            def blue(img):
                return sum(b>180 and r<40 for r,g,b in img.getdata())
            self.assertEqual(len(raw),24*n)
            self.assertGreater(blue(frame(11)),1.5*blue(frame(0)))
            self.assertGreater(frame(12).getpixel((72,128))[0],180)
            self.assertLess(frame(12).getpixel((72,128))[2],40)

    @unittest.skipUnless(TOOLS,"requires Poppler and FFmpeg")
    def test_missing_page_rejected_and_output_not_published(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);stage(root,{**SPEC,"page":3})
            with self.assertRaises(ValueError):
                produce(root/"project.json",root/"out.mp4")
            self.assertFalse((root/"out.mp4").exists())

    def test_fake_pdf_and_invalid_matte_fail_before_renderer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"notes.pdf").write_bytes(b"not a PDF")
            kwargs=dict(root=root,width=144,height=256,frames=12,fps=12,ff="unused")
            with self.assertRaisesRegex(ValueError,"at most 16 MiB"):
                document_shot.render(SPEC,root/"out.mp4",**kwargs)
            with self.assertRaisesRegex(ValueError,"RGB hex"):
                document_shot.render({**SPEC,"matte":"blue"},root/"out.mp4",**kwargs)
