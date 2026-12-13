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

    def test_invalid_late_mask_does_not_leave_partial_output(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        project={"size":[160,120],"fps":24,"frames":3,
                 "contacts":[{"frame":1,"x":80,"y":92,"speed":3.1,"seed":1}]}
        with TemporaryDirectory() as work:
            root=Path(work)
            masks=root/"masks"
            masks.mkdir()
            for index in range(3):
                size=(159,120) if index==2 else (160,120)
                Image.new("L",size,0).save(masks/f"frame_{index:06}.png")
            with self.assertRaisesRegex(ValueError,"frame 2"):
                m.export(project,root/"result",masks)
            self.assertFalse((root/"result").exists())
            self.assertEqual(set(root.iterdir()),{masks})
            Image.new("L",(160,120),0).save(masks/"frame_000002.png")
            receipt=m.export(project,root/"result",masks)
            self.assertEqual([s["visible"] for s in receipt["samples"]],[False,True,True])
            with self.assertRaises(FileExistsError):
                m.export(project,root/"result",masks)
