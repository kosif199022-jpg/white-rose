import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce


def make(p, modify=None):
    spec={"nodes":["الفكرة","الرسم","التحريك"],"edges":[[0,1],[1,2]],
          "stages":[{"frame":0,"active":[0]},{"frame":8,"active":[1]},{"frame":17,"active":[2]}]}
    if modify:
        modify(spec)
    (p/"chart.json").write_text(json.dumps(spec))
    (p/"project.json").write_text(json.dumps({"mode":"pro","width":120,"height":212,"fps":12,
       "sound":None,"shots":[{"kind":"diagram","source":"chart.json","frames":24}]}))
    return produce(p/"project.json",p/"out.mp4")


class GraphValidation(unittest.TestCase):
    def test_non_data_attributes_and_cycle_are_rejected(self):
        cases=[lambda s:s.update(url="file:///not-supported"),lambda s:s["edges"].append([2,0]),
               lambda s:s["nodes"].__setitem__(0,'<ANGLE>'),lambda s:s["stages"][1].update(frame=24)]
        for c in cases:
            with tempfile.TemporaryDirectory() as td:
                p=Path(td)
                with self.assertRaisesRegex(ValueError,"diagram"):
                    make(p,c)
                self.assertFalse((p/"out.mp4").exists())


@unittest.skipUnless(all(shutil.which(x) for x in ("dot","ffmpeg","ffprobe")),"needs optional Graphviz and FFmpeg")
class NativeGraphProof(unittest.TestCase):
    def test_native_layout_moves_highlight_not_the_graph(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            r=make(p)
            v=r["shots"][0]["diagram"]
            self.assertIn("graphviz",v["renderer"].lower())
            self.assertEqual(v["nodes"],3)
            self.assertEqual(v["edges"],2)
            self.assertEqual([x["start_frame"] for x in v["stages"]],[0,8,17])
            data=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),"-an",
                  "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(data),24*120*212*3)
            def brightness_cluster(f):
                d=data[f*120*212*3:(f+1)*120*212*3]
                gold=[i//120 for i in range(120*212)
                      if d[3*i]>175 and d[3*i]>d[3*i+2]+50]
                self.assertGreater(len(gold),100)
                return sum(gold)/len(gold)
            y=[brightness_cluster(i) for i in [0,7,8,16,17,23]]
            self.assertLess(abs(y[0]-y[1]),1)
            self.assertLess(abs(y[2]-y[3]),1)
            self.assertLess(abs(y[4]-y[5]),1)
            self.assertLess(y[1]+35,y[2])
            self.assertLess(y[3]+35,y[4])
