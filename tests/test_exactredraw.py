import copy, hashlib, json, unittest

from white_rose import exactredraw as m

def bundle(**over):
    d={"board":{"name":"exactredraw-demo"},
       "licence":"contract-only",
       "reference":{"id":"ref1","hash":"ref-hash",
                    "width":1080,"height":1920},
       "regions":[
         {"id":"left","box":[0,0,0.5,1],
          "target":"#204060","colour_error":0.01,
          "tolerance":0.05},
         {"id":"right","box":[0.5,0,0.5,1],
          "target":"#c04040","colour_error":0.02,
          "tolerance":0.05}],
       "strokes":[
         {"id":"s1","region_id":"left",
          "points":[[0.1,0.1],[0.4,0.9]]},
         {"id":"s2","region_id":"right",
          "points":[[0.6,0.1],[0.9,0.9]]}],
       "judge":{"score":0.95,"threshold":0.9,
                "hash":"judge-hash"},
       "probes":[{"x":0.25,"y":0.5,
                  "expect_region":"left"},
                 {"x":0.75,"y":0.5,
                  "expect_region":"right"}]}
    d.update(over); return d

def rendered(d):
    d=copy.deepcopy(d)
    d["rendered"]=m.exactredraw_compile(
        d["reference"],d["regions"],
        strokes=d["strokes"],judge=d["judge"],
        probes=d["probes"])
    d["status"]="completed"; return d

class ExactRedraw(unittest.TestCase):
    def test_good_ready(self):
        r=m.exactredraw_report(
            m.exactredraw_plan(rendered(bundle())))
        self.assertTrue(r["ok"],r["findings"])
        self.assertTrue(r["exactredraw_ready"])
        self.assertEqual(r["facts"]["regions"],2)
        self.assertEqual(r["facts"]["probes_passed"],2)
    def test_bad_colour_and_licence(self):
        d=bundle(licence="MIT")
        d["regions"][0]["colour_error"]=0.5
        r=m.exactredraw_report(
            m.exactredraw_plan(rendered(d)))
        codes={f["code"] for f in r["findings"]}
        self.assertIn("exactredraw-licence",codes)
        self.assertIn("exactredraw-colour",codes)
        self.assertFalse(r["exactredraw_ready"])
    def test_overlap_and_outside_stroke(self):
        d=bundle(); d["regions"][1]["box"]=[0.4,0,0.6,1]
        d["strokes"][0]["points"]=[[0.9,0.5]]
        st=m.exactredraw_compile(
            d["reference"],d["regions"],
            strokes=d["strokes"],judge=d["judge"])["stats"]
        self.assertTrue(st["overlaps"])
        self.assertEqual(st["strokes_outside"],["s1"])
        self.assertFalse(st["ship_ready"])
    def test_warn_close_and_waiver(self):
        d=bundle()
        for reg in d["regions"]:
            reg["colour_error"]=0.045
        r=m.exactredraw_report(
            m.exactredraw_plan(rendered(d)))
        self.assertEqual(r["warnings"],1)
        d2=rendered(d); d2["accepted"]=[{
            "code":"exactredraw-colour-close",
            "reason":"owner accepted near-tolerance"}]
        r2=m.exactredraw_report(m.exactredraw_plan(d2))
        self.assertEqual(r2["warnings"],0)
        self.assertIn("exactredraw-colour-close",
                      r2["waived"])
    def test_at_deterministic_and_exports(self):
        d=bundle()
        a=m.exactredraw_at(d["reference"],d["regions"],
                           0.25,0.5,strokes=d["strokes"],
                           judge=d["judge"])
        self.assertEqual(a["region"],"left")
        self.assertEqual(len(a["sha256"]),64)
        with self.assertRaises(ValueError):
            m.exactredraw_at(d["reference"],
                             d["regions"],1.5,0.5)
        svg=m.exactredraw_svg_text(
            d["reference"],d["regions"],
            strokes=d["strokes"],judge=d["judge"])
        self.assertIn("left",svg)
        csv=m.exactredraw_export_csv_text(
            d["reference"],d["regions"],
            strokes=d["strokes"],judge=d["judge"])
        self.assertIn("#204060",csv)
        j1=m.exactredraw_export_json_text(
            d["reference"],d["regions"],
            strokes=d["strokes"],judge=d["judge"],
            probes=d["probes"])
        self.assertEqual(
            json.loads(j1)["sha256"],
            rendered(d)["rendered"]["sha256"])
    def test_handler_measure_and_coverage(self):
        r=m.HANDLERS["visual.exact_redraw"](bundle())
        self.assertEqual(r["mode"],"measure")
        self.assertTrue(r["exactredraw_ready"])
        cov=m.exactredraw_coverage()
        self.assertEqual(len(cov["guarantees"]),7)
if __name__=="__main__":
    unittest.main()
