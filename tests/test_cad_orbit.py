import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from white_rose import native_cad_orbit as orbit


class CADOrbit(unittest.TestCase):
    def test_config_is_fixed_recipe_only(self):
        good={"petals":8,"finish":"brass","arc_deg":72}
        self.assertEqual(orbit._settings(good,216,384,48),(8,"brass",72))
        for change in [{"petals":True},{"arc_deg":91},{"finish":"file:///tmp/a"},{"file":"project.stl"}]:
            with self.assertRaisesRegex(ValueError,"CAD orbit"):
                orbit._settings({**good,**change},216,384,48)
        with self.assertRaisesRegex(ValueError,"CAD orbit"):
            orbit._settings(good,1920,1080,48)

    def test_rejects_truncated_stl(self):
        with TemporaryDirectory() as d:
            path=Path(d)/"mesh.stl"
            path.write_bytes(bytes(85))
            with self.assertRaisesRegex(ValueError,"CAD orbit"):
                orbit._mesh_info(path)

    @unittest.skipUnless(shutil.which("openscad"), "native OpenSCAD mesh")
    def test_solid_cutouts_reduce_measurable_volume(self):
        with TemporaryDirectory() as d:
            folder=Path(d)
            solid=orbit._build_mesh(shutil.which("openscad"),folder,0)
            cut=orbit._build_mesh(shutil.which("openscad"),folder,8)
            self.assertGreater(solid["volume"],8000)
            self.assertLess(cut["volume"],solid["volume"]-500)
            self.assertGreater(cut["triangles"],solid["triangles"])
            self.assertEqual(cut["bounds"][0][2],0)
            self.assertEqual(cut["bounds"][1][2],3)
            self.assertNotEqual(solid["sha256"],cut["sha256"])
