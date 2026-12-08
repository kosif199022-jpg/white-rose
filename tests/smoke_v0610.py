import copy
import unittest
from white_rose.drawing import ink_schema, paint
from white_rose.core import HANDLERS, plan

class StrokeChoreographyTests(unittest.TestCase):
    def scene(self):
        return {"width":96,"height":64,"paper_grain":0,"background":"#ffffff",
                "stroke_schedule":{"direction":"rtl","travel_weight":0,"pause_px":5},
                "strokes":[
                    {"points":[[10,24,.2],[30,24,1]],"stage":"outline","color":"#000000"},
                    {"points":[[64,24,1],[84,24,.2]],"stage":"outline","color":"#000000"},
                    {"points":[[42,42],[52,42]],"stage":"construction","color":"#ff2200"}]}

    def test_reading_order_and_direction(self):
        scene=self.scene()
        old=copy.deepcopy(scene)
        self.assertIn("visual.stroke_schedule",HANDLERS)
        result=HANDLERS["visual.stroke_schedule"](scene)
        self.assertEqual([row["index"] for row in result["timeline"]],[2,1,0])
        items=ink_schema(scene)[-1]
        self.assertEqual(items[1][4][0],(64,24,1))
        self.assertGreater(items[0][-2],items[1][-1])
        self.assertEqual(scene,old)

    def test_actual_reveal_and_final_pixels(self):
        d=self.scene(); sc=ink_schema(d)
        manual=dict(d); manual.pop("stroke_schedule")
        self.assertEqual(paint(sc,1),paint(ink_schema(manual),1))
        data=paint(sc,.45)
        def pixel(x,y):return data[(y*96+x)*3:(y*96+x)*3+3]
        self.assertNotEqual(pixel(47,42),bytes([255]*3))
        self.assertNotEqual(pixel(66,24),bytes([255]*3))
        self.assertEqual(pixel(20,24),bytes([255]*3))

    def test_near_route_without_reversing_paths(self):
        d=self.scene();d["stroke_schedule"]={"direction":"near","origin":[1,24]}
        d["strokes"]=[{"points":[[60,24],[70,24]]},{"points":[[8,24],[14,24]]},{"points":[[32,24],[40,24]]}]
        self.assertEqual([r["index"] for r in HANDLERS["visual.stroke_schedule"](d)["timeline"]],[1,2,0])
        self.assertEqual(ink_schema(d)[-1][0][4][0],(60,24,1))

    def test_reject_ambiguous_timing(self):
        d=self.scene(); d["strokes"][0]["start"]=.2
        with self.assertRaises(ValueError):ink_schema(d)
        d=self.scene(); d["stroke_schedule"]["direction"]="mystery"
        with self.assertRaises(ValueError):ink_schema(d)
    
    def test_planner_can_find_schedule(self):
        self.assertIn("visual.stroke_schedule",{r["id"] for r in plan("ترتيب ضربات القلم وحركة الرسم")["steps"]})

class FiberSurfaceTests(unittest.TestCase):
    def test_directional_paper_render(self):
        d={"width":64,"height":48,"seed":7,"paper_grain":.13,"strokes":[{"points":[[30,24]]}]}
        d["paper_fiber"]="horizontal"
        h=paint(ink_schema(d),0)
        d["paper_fiber"]="vertical"
        v=paint(ink_schema(d),0)
        self.assertNotEqual(h,v)
        self.assertEqual(v,paint(ink_schema(d),0))
        d["paper_fiber"]="unknown"
        with self.assertRaises(ValueError):ink_schema(d)
