import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from white_rose import core, agent_index
from white_rose import local_html_capture as mod

class LocalCaptureTests(unittest.TestCase):
    def test_registry_and_contract(self):
        self.assertIn(mod.CAPABILITY, core.HANDLERS)
        self.assertEqual(agent_index.describe(mod.CAPABILITY)["module"],"white_rose.local_html_capture")
    def test_approval_required(self):
        with self.assertRaisesRegex(ValueError,"approval"):
            core.execute(mod.CAPABILITY,{})
    def test_digest_validation(self):
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            core.execute(mod.CAPABILITY,{"approved":True,"source_sha256":"bad"})
    def test_reject_options(self):
        with self.assertRaisesRegex(ValueError,"Unexpected"):
            core.execute(mod.CAPABILITY,{"approved":True,"browser":"other.exe"})
    def test_source_mismatch_no_output(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); h=p/"scene.html"; h.write_text("<p>test</p>")
            with self.assertRaisesRegex(ValueError,"mismatch"):
                core.execute(mod.CAPABILITY,{"approved":True,"source":str(h),"source_sha256":"0"*64,"output":str(p/"out")})
            self.assertFalse((p/"out").exists())
    @unittest.skipUnless(os.environ.get("WHITE_ROSE_BROWSER_SMOKE") == "1", "opt-in local browser smoke")
    def test_native_capture(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); h=p/"scene.html"
            h.write_text("""<!doctype html><style>body{margin:0}canvas{display:block}</style><canvas id=c width=320 height=180></canvas><script>const x=c.getContext('2d');window.renderFrame=(i,t)=>{x.fillStyle='#fff';x.fillRect(0,0,320,180);x.fillStyle='#234567';x.fillRect(12+i*18,60,40,40)}</script>""")
            payload={"approved":True,"source":str(h),"source_sha256":hashlib.sha256(h.read_bytes()).hexdigest(),"output":str(p/"a"),"width":320,"height":180,"fps":6,"frames":6,"encode":True}
            a=core.execute(mod.CAPABILITY,payload)["result"]
            b=core.execute(mod.CAPABILITY,{**payload,"output":str(p/"b")})["result"]
            hashes=[x["sha256"] for x in a["frames"]]
            self.assertEqual(len(set(hashes)),6)
            self.assertEqual(hashes,[x["sha256"] for x in b["frames"]])
            self.assertEqual(a["video"]["decoded_frames"],6)
            self.assertEqual(a["video"]["sha256"],b["video"]["sha256"])
            with self.assertRaises(FileExistsError):
                core.execute(mod.CAPABILITY,payload)

if __name__=="__main__":
    unittest.main()
