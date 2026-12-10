from io import BytesIO
import tempfile
from pathlib import Path
import unittest
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile, ZIP_STORED

from PIL import Image
from white_rose.stroke_ora import export
from test_production_strokeir import example


class StrokeOra(unittest.TestCase):
    def test_zip_format_layer_rebuild_editability_and_repeatability(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"draw.ora"
            r=export(example(),path,width=96,height=96)
            self.assertEqual((r["ink_layers"],r["paper_layer"]),(2,True))
            self.assertEqual(r["sha256"],export(example(),Path(d)/"copy.ora",width=96,height=96)["sha256"])
            with ZipFile(path) as a:
                self.assertEqual(a.namelist()[0],"mimetype")
                self.assertEqual(a.getinfo("mimetype").compress_type,ZIP_STORED)
                self.assertEqual(a.read("mimetype"),b"image/openraster")
                root=fromstring(a.read("stack.xml"))
                self.assertEqual((root.attrib["w"],root.attrib["h"],root.attrib["version"]),("96","96","0.0.6"))
                layers=list(root.find("stack"))
                self.assertEqual([n.attrib["name"] for n in layers],["Ink 02","Ink 01","Paper"])
                self.assertTrue(all(n.attrib["src"] in a.namelist() for n in layers))
                def rebuild(excluded=None):
                    out=Image.new("RGBA",(96,96))
                    for node in reversed(layers):
                        attrs=node.attrib
                        if attrs["name"]!=excluded:
                            layer=Image.open(BytesIO(a.read(attrs["src"])))
                            out.alpha_composite(layer,dest=(int(attrs["x"]),int(attrs["y"])))
                    return out
                merged=Image.open(BytesIO(a.read("mergedimage.png")))
                self.assertEqual(rebuild().tobytes(),merged.tobytes())
                edited=rebuild("Ink 02")
                self.assertNotEqual(edited.getpixel((40,60)),merged.getpixel((40,60)))
                self.assertEqual(edited.getpixel((40,25)),merged.getpixel((40,25)))
                self.assertEqual(Image.open(BytesIO(a.read("Thumbnails/thumbnail.png"))).size,(96,96))

    def test_partial_snapshot_can_be_transparent(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"partial.ora"
            p=export(example(),path,width=96,height=96,at=.5,transparent=True)
            self.assertEqual((p["ink_layers"],p["paper_layer"]),(1,False))
            with ZipFile(path) as a:
                image=Image.open(BytesIO(a.read("mergedimage.png")))
                self.assertGreater(image.getpixel((25,25))[3],0)
                self.assertEqual(image.getpixel((55,25))[3],0)
                self.assertEqual(image.getpixel((25,60))[3],0)

    def test_refuses_to_overwrite_or_publish_empty_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"tmp.ora"
            with self.assertRaisesRegex(ValueError,"no visible ink"):
                export(example(),path,width=96,height=96,at=0)
            self.assertFalse(path.exists())
            path.write_bytes(b"keep")
            with self.assertRaisesRegex(ValueError,"new .ora"):
                export(example(),path,width=96,height=96)
            self.assertEqual(path.read_bytes(),b"keep")
