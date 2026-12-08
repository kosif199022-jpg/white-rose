import json
import unittest
from pathlib import Path
from white_rose.apply_creative import apply
from white_rose.cinema import track

class Cinema(unittest.TestCase):
    def test_shot(self):
        p=track({"move":"orbit","frames":24,"fps":12})
        poses=p["poses"]
        self.assertEqual(p["seconds"],2)
        self.assertEqual(poses[0]["position"],poses[2]["position"])
        self.assertEqual(poses[-1]["position"],poses[-3]["position"])
        self.assertNotEqual(poses[0]["position"],poses[-1]["position"])
        self.assertTrue(all(x["aim"]==poses[0]["aim"] for x in poses))
        self.assertEqual([x["frame"] for x in poses],list(range(1,25)))
    def test_routes_are_distinct(self):
        a=[track({"move":m})["poses"] for m in ("push","orbit","reveal","locked")]
        self.assertEqual(len(set(tuple(p[-1]["position"]) for p in a)),4)
        self.assertEqual(len(set(p["position"] for p in a[-1])),1)
    def test_pipeline(self):
        raw=json.loads((Path(__file__).parents[1]/"examples/cinema-proof.json").read_text())
        out=apply(raw)
        self.assertEqual(out["result"]["camera_track"]["move"],"orbit")
        self.assertIn("cinema.camera_track",[x["id"] for x in out["steps_executed"]])
        with self.assertRaises(ValueError): apply({**raw,"mode":"mobile"})
    def test_rejects_malformed_config(self):
        for c in ([],{"move":"unknown"},{"frames":True},{"fps":0},{"script":"no"}):
            with self.assertRaises(ValueError): track(c)

if __name__=="__main__": unittest.main()
