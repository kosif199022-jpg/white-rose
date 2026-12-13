"""Material and reveal integration tests for the active scene, not a parallel renderer."""
from copy import deepcopy
import unittest
import numpy as np
from living_pen.global_media import diffuse
from living_pen.unified_scene import LivingPenScene
from living_pen.frame_exchange import make_packet
from living_pen.studio import render

BASE=dict(version=1,width=120,height=88,fps=12,frames=12,seed=17,layers=[
    dict(id="wash",strokes=[dict(id="rose",points=[[15,45],[60,33],[105,45]],
         color=[145,30,58],radius=5,medium="watercolor")])])

class Materials(unittest.TestCase):
    def test_paper_determinism_and_real_png(self):
        a=deepcopy(BASE);a["paper"]="washi"
        b=deepcopy(a);b["seed"]=18
        c=deepcopy(a);c["paper"]="cold_press"
        frame=render(a,4,"png")
        self.assertEqual(frame,render(a,4,"png"))
        self.assertNotEqual(frame,render(b,4,"png"))
        self.assertNotEqual(frame,render(c,4,"png"))
        self.assertNotEqual(frame,render(BASE,4,"png"))
        self.assertIn("paper:washi",make_packet(LivingPenScene(a),4)["approximations"])

    def test_absorbency_transport_conserves_mass(self):
        src=np.zeros((22,32));src[10,13]=1
        m=np.broadcast_to(np.linspace(.02,1,32),src.shape)
        a=diffuse(src,.19,12,mobility=m)
        b=diffuse(src,.19,12,mobility=np.ones(src.shape))
        self.assertAlmostEqual(float(a.sum()),1,places=12)
        self.assertAlmostEqual(float(b.sum()),1,places=12)
        self.assertTrue((a>=0).all())
        self.assertFalse(np.allclose(a,b))
        with self.assertRaises(ValueError):
            diffuse(src,.19,12,mobility=np.ones((1,1)))

    def test_progressive_mark_same_in_native_scene_and_exchange(self):
        a=deepcopy(BASE);a["layers"][0]["strokes"][0]["reveal"]=[2,9]
        s=LivingPenScene(a)
        self.assertEqual(s.render_frame(2)[1],0)
        self.assertEqual(make_packet(s,2)["paths"],[])
        middle=make_packet(s,5)["paths"][0]
        end=make_packet(s,9)["paths"][0]
        self.assertEqual(middle["id"],end["id"])
        self.assertTrue(len(middle["points"])<len(end["points"]))
        self.assertGreater(s.render_frame(5)[1],0)
        np.testing.assert_array_equal(s.render_frame(9)[0],LivingPenScene(BASE).render_frame(9)[0])

    def test_invalid_options_fail_closed(self):
        a=deepcopy(BASE);a["paper"]="/etc/passwd"
        with self.assertRaises(ValueError): LivingPenScene(a)
        a=deepcopy(BASE);a["layers"][0]["strokes"][0]["reveal"]=[9,2]
        with self.assertRaises(ValueError): LivingPenScene(a)

    def test_studio_wash_example_is_real_scene(self):
        from living_pen.studio import sample, status
        a=sample("wash")
        self.assertIn(a["paper"],status()["paper_profiles"])
        data=render(a,0,"png")
        self.assertTrue(data.startswith(b"\x89PNG"))
        self.assertEqual(make_packet(LivingPenScene(a),0)["paths"],[])
        self.assertGreater(len(make_packet(LivingPenScene(a),71)["paths"]),5)
