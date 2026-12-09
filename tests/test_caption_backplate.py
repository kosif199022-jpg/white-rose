import subprocess
import tempfile
import unittest

import test_exact_lyrics as fixtures
import json


class CaptionBackplateTest(unittest.TestCase):
    def test_bright_footage_gets_dark_plate_without_changing_lyric_timing(self):
        case=fixtures.ExactLyricsTest()
        with tempfile.TemporaryDirectory() as tmp:
            p=case.setup_files(tmp,fixtures.REFERENCE,background="#ffffff")
            path=p/"project.json"
            project=json.loads(path.read_bytes())
            project["burn_captions"]["backplate"]="dark"
            path.write_text(json.dumps(project))
            video=p/"dark-plate.mp4"
            r=fixtures.produce(path,video)
            self.assertEqual(r["lyric_review"]["visual_baseline"],"same_caption_plate_without_glyphs")
            self.assertTrue(r["burn_captions"]["edited_audio_packets_unchanged"])
            bounds=r["burn_captions"]["layout"]["plate_boxes_px"]
            self.assertEqual(len(bounds),3)
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(video),"-f","rawvideo",
                                         "-pix_fmt","gray","-threads","1","-"])
        self.assertEqual(len(raw),24*144*256)
        x,y=bounds[0][0]+2,bounds[0][1]+2
        def sample(i,x,y):return raw[(i*256+y)*144+x]
        self.assertGreater(sample(0,x,y),215)
        self.assertLess(sample(4,x,y),105)
        self.assertGreater(sample(4,10,199),215)
        for check in r["lyric_review"]["visible_samples"]:
            self.assertGreaterEqual(min(check["new_bright_pixels"]),4)

    def test_plate_rejects_missing_safe_layout_and_unknown_theme(self):
        from white_rose.burn_captions import compile_ass
        for settings in ({"backplate":"dark"},{"backplate":"light","layout":"vertical_safe"}):
            with self.subTest(settings=settings), self.assertRaisesRegex(ValueError,"caption backplate"):
                compile_ass(settings,fixtures.REFERENCE,144,256,24,24)
