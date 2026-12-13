import base64, hashlib, io, unittest
from PIL import Image
from white_rose import core, agent_index

class PaperSurfaceTests(unittest.TestCase):
    def run_paper(self, **kw):
        return core.execute("visual.procedural_paper_surface",kw)["result"]
    def test_deterministic_real_images(self):
        args=dict(width=80,height=64,seed=42)
        a=self.run_paper(**args); b=self.run_paper(**args)
        self.assertEqual(a,b)
        for field,mode in (("surface_png","RGB"),("mobility_png","L")):
            v=a[field]; raw=base64.b64decode(v["base64"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(),v["sha256"])
            im=Image.open(io.BytesIO(raw))
            self.assertEqual((im.mode,im.size),(mode,(80,64)))
            self.assertGreater(len(set(im.getdata())),1)
        self.assertNotEqual(a["surface_png"]["sha256"],self.run_paper(**{**args,"seed":43})["surface_png"]["sha256"])
    def test_profiles_and_bounds(self):
        means={p:self.run_paper(profile=p,width=40,height=40)["mobility_mean"] for p in ("washi","hot_press","parchment","cold_press","midnight_vellum")}
        self.assertGreater(means["washi"],means["hot_press"])
        for mean in means.values(): self.assertTrue(0<=mean<=1)
        for kw in ({"width":769},{"seed":-1},{"profile":[]},{"height":True}):
            with self.assertRaises(ValueError): self.run_paper(**kw)
    def test_registration(self):
        self.assertEqual(agent_index.describe("visual.procedural_paper_surface")["module"],"white_rose.paper_surface")
        self.assertIn("visual.procedural_paper_surface",core.HANDLERS)

if __name__=="__main__": unittest.main()

