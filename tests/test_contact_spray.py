import unittest
from PIL import Image
from white_rose import contact_spray as m

class ContactSprayTests(unittest.TestCase):
    def test_contact_frame_origin_and_mask(self):
        plan = m.make_plan((160,120),24,[{"frame":8,"x":80,"y":92,"speed":3.1,"seed":1}])
        self.assertIsNone(m.render_frame(plan,7).getbbox())
        self.assertEqual(m.render_frame(plan,8).getbbox(),(78,90,83,95))
        self.assertIsNotNone(m.render_frame(plan,11).getbbox())
        self.assertIsNone(m.render_frame(plan,11,Image.new("L",(160,120),255)).getbbox())
        self.assertGreater(m.render_frame(plan,11,Image.new("L",(160,120),127)).getchannel("A").getextrema()[1],0)
        self.assertIsNone(m.render_frame(plan,90).getbbox())

    def test_rational_time_and_determinism(self):
        event={"frame":8,"x":80,"y":92,"speed":2,"seed":5}
        a=m.make_plan((160,120),24,[event])
        b=m.make_plan((160,120),48,[dict(event,frame=16)])
        self.assertEqual(m.render_frame(a,13).tobytes(),m.render_frame(b,26).tobytes())

    def test_invalid_inputs(self):
        for data in ([], [{"frame":True,"x":80,"y":92,"speed":3,"seed":1}],
                     [{"frame":8,"x":160,"y":92,"speed":3,"seed":1}],
                     [{"frame":8,"x":80,"y":92,"speed":-3,"seed":1}]):
            with self.assertRaises(ValueError):
                m.make_plan((160,120),24,data)
        plan=m.make_plan((160,120),24,[{"frame":8,"x":80,"y":92,"speed":3,"seed":1}])
        with self.assertRaises(ValueError):
            m.render_frame(plan,11,Image.new("L",(159,120)))
