import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.burn_captions import compile_ass
from white_rose.caption_import import load_srt
from white_rose.produce import produce


WORDS=[{"text":"شَمْس","start_ms":0,"end_ms":500},
       {"text":"بَحْر","start_ms":500,"end_ms":1000},
       {"text":"بَعِيد","start_ms":1000,"end_ms":1500}]
OPT={"style":"white","layout":"vertical_safe","backplate":"dark","word_highlight":[3]}


class WordHighlight(unittest.TestCase):
    def test_rejects_mismatches_and_noncontiguous_words(self):
        with self.assertRaisesRegex(ValueError,"word_highlight.*cover"):
            compile_ass({**OPT,"word_highlight":[2]},WORDS,216,384,24,36)
        with self.assertRaisesRegex(ValueError,"word_highlight.*contiguous"):
            compile_ass(OPT,[WORDS[0],{**WORDS[1],"start_ms":540},WORDS[2]],216,384,24,36)

    @unittest.skipUnless(all(shutil.which(c) for c in ("ffmpeg","ffprobe","fc-match")),"needs FFmpeg and Fontconfig")
    def test_color_moves_right_to_left_with_stable_caption_box_and_exact_srt(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder); w,h=216,384
            j={"mode":"pro","width":w,"height":h,"fps":24,"sound":"synthetic",
               "shots":[{"kind":"draw","source":"scene.json","frames":36}],
               "words":WORDS,"lyric_reference":"reference.json","burn_captions":OPT}
            (p/"project.json").write_text(json.dumps(j))
            (p/"reference.json").write_text(json.dumps({"words":WORDS}))
            (p/"scene.json").write_text(json.dumps({"width":w,"height":h,"background":"#1e2935","strokes":[]}))
            result=produce(p/"project.json",p/"out.mp4")
            burn=result["burn_captions"]
            self.assertEqual(burn["word_highlight"]["page_sizes"],[3])
            self.assertTrue(burn["edited_audio_packets_unchanged"])
            self.assertEqual(load_srt(p/"out.srt")["cues"],WORDS)
            self.assertTrue(result["lyric_review"]["exact_words_and_times"])
            b=burn["layout"]["cue_boxes_px"]
            self.assertEqual(b[0],b[1]);self.assertEqual(b[1],b[2])
            data=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),"-an","-f","rawvideo",
                                          "-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(data),36*w*h*3)
            def yellow_center(frame):
                coords=[]
                for y in range(b[0][1],b[0][3]+1):
                    for x in range(b[0][0],b[0][2]+1):
                        n=((frame*h+y)*w+x)*3
                        r,g,blue=data[n:n+3]
                        if r>165 and g>140 and r-blue>68 and g-blue>58:
                            coords.append(x)
                self.assertGreaterEqual(len(coords),10)
                return sum(coords)/len(coords)
            centers=[yellow_center(f) for f in (5,17,29)]
            self.assertGreater(centers[0]-centers[1],12)
            self.assertGreater(centers[1]-centers[2],12)
            j.pop("lyric_reference")
            (p/"project.json").write_text(json.dumps(j))
            with self.assertRaisesRegex(ValueError,"word_highlight.*lyric_reference"):
                produce(p/"project.json",p/"unchecked.mp4")
            self.assertFalse((p/"unchecked.mp4").exists())
