import tempfile
import unittest
from pathlib import Path

from white_rose.edit_srt import export
from white_rose.silencecut import silencecut_compile
from white_rose.talkingcut import talkingcut_compile


class EditSrtTests(unittest.TestCase):
    def setUp(self):
        scratch=tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.out=Path(scratch.name)/"out.srt"
        self.cue={"start_s":2.2,"end_s":2.8,"text":"بَعْدُ\nالسَّلامُ"}

    def silence(self,captions):
        return silencecut_compile("proof",[{"start_s":1,"end_s":2,"label":"pause"}],3,
                                  keep_pad_s=.125,captions=captions)

    def test_silencecut_exports_exact_arabic_with_new_times(self):
        p=self.silence([self.cue])
        proof=export(p,self.out)
        self.assertEqual(self.out.read_bytes(),
                         "1\n00:00:01,325 --> 00:00:01,925\nبَعْدُ\nالسَّلامُ\n\n".encode())
        self.assertEqual(proof["cues"],1)

    def test_talkingcut_exports_exact_arabic_with_new_times(self):
        p=talkingcut_compile("proof",[{"start_s":0,"end_s":1,"kind":"talking","text":"قبل"},
                                      {"start_s":1,"end_s":2,"kind":"silence"},
                                      {"start_s":2,"end_s":3,"kind":"talking","text":"بعد"}],
                             3,captions=[self.cue])
        export(p,self.out)
        self.assertEqual(self.out.read_bytes(),
                         "1\n00:00:01,200 --> 00:00:01,800\nبَعْدُ\nالسَّلامُ\n\n".encode())

    def test_tampering_and_existing_file_are_rejected(self):
        p=self.silence([self.cue])
        p["remapped_captions"][0]["output_end_s"]=9
        with self.assertRaisesRegex(ValueError,"hash"):
            export(p,self.out)
        self.assertFalse(self.out.exists())
        self.out.write_text("keep")
        with self.assertRaisesRegex(ValueError,"new"):
            export(self.silence([self.cue]),self.out)
        self.assertEqual(self.out.read_text(),"keep")

    def test_clipped_text_requires_editor_review(self):
        p=self.silence([{"start_s":.8,"end_s":1.5,"text":"الجزء المقطوع"}])
        with self.assertRaisesRegex(ValueError,"review"):
            export(p,self.out)
        self.assertFalse(self.out.exists())

    def test_blank_line_cannot_break_srt_blocks(self):
        p=self.silence([{**self.cue,"text":"أول\n\nثانٍ"}])
        with self.assertRaisesRegex(ValueError,"lines"):
            export(p,self.out)
        self.assertFalse(self.out.exists())
