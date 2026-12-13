import json
from pathlib import Path
import tempfile
import unittest
from capture_local_html import capture

BROWSER = next((str(p) for p in [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
] if p.is_file()), None)

class CaptureSmoke(unittest.TestCase):
    def test_repeat_and_encode(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            h=p/"scene.html"
            h.write_text("""<!doctype html><style>body{margin:0}canvas{display:block}</style><canvas id=c width=320 height=180></canvas><script>const x=c.getContext('2d');window.renderFrame=(i,t)=>{x.fillStyle='#fff';x.fillRect(0,0,320,180);x.fillStyle='#234567';x.fillRect(12+i*18,60,40,40)}</script>""")
            a=capture(h,p/"a",width=320,height=180,frames=6,fps=6,browser=BROWSER,encode=True)
            b=capture(h,p/"b",width=320,height=180,frames=6,fps=6,browser=BROWSER,encode=True)
            hashes=[x["sha256"] for x in a["frames"]]
            self.assertEqual(hashes,[x["sha256"] for x in b["frames"]])
            self.assertEqual(len(set(hashes)),6)
            self.assertEqual(a["video"]["decoded_frames"],6)
            self.assertEqual(a["video"]["sha256"],b["video"]["sha256"])
            with self.assertRaises(FileExistsError):
                capture(h,p/"a",browser=BROWSER)
    def test_missing_callback(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); h=p/"bad.html"; h.write_text("<p>no renderer</p>")
            with self.assertRaises(ValueError):
                capture(h,p/"out",width=320,height=180,frames=1,browser=BROWSER)
            self.assertFalse((p/"out").exists())

if __name__=="__main__":
    unittest.main()
