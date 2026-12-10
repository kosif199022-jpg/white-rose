"""Production receipt preserves the approved lyrics and timing across a cut."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from white_rose.lyric_timing_review import review
from white_rose.produce import produce


WORDS=[{"text":"يا","start_ms":6900,"end_ms":7210},
       {"text":"نور","start_ms":7460,"end_ms":7990},
       {"text":"نور","start_ms":8050,"end_ms":8610},
       {"text":"قريب","start_ms":8900,"end_ms":9450}]
ASR=[{"text":"يَا","start_ms":6910,"end_ms":7200},
     {"text":"نور","start_ms":7470,"end_ms":7940},
     {"text":"نور","start_ms":8080,"end_ms":8630},
     {"text":"قريب","start_ms":8920,"end_ms":9510}]


class LyricTimingReview(unittest.TestCase):
    def test_missing_repeat_excessive_drift_and_hand_overlap_are_rejected(self):
        wrong=([ASR[0],ASR[1],ASR[3]],
               [*ASR[:3],{**ASR[3],"end_ms":9800}],
               [ASR[0],{**ASR[1],"end_ms":8070},*ASR[2:]])
        with TemporaryDirectory() as d:
            p=Path(d)/"asr.json"
            for proposal,msg in zip(wrong,("independent anchor","drifts","protected word timing"),strict=True):
                with self.subTest(proposal=proposal):
                    p.write_text(json.dumps({"asr_words":proposal,"manual_word_indices":[3]}))
                    with self.assertRaisesRegex(ValueError,msg):review(p,WORDS,16000)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe") and shutil.which("fc-match"),
                         "production caption renderer needed")
    def test_matching_repeats_across_a_cut_keep_hand_timing_and_final_srt(self):
        with TemporaryDirectory() as d:
            p=Path(d)
            for i,c in enumerate(("0x163344","0x1d263a")):
                subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"color=c={c}:size=144x256:rate=12",
                                "-t","8","-c:v","libx264",str(p/f"shot{i}.mp4")],check=True)
            approved=p/"approved.json"
            approved.write_text(json.dumps({"words":WORDS}))
            evidence=p/"asr.json"
            evidence.write_text(json.dumps({"asr_words":ASR,"manual_word_indices":[3],"max_drift_ms":120}))
            job=p/"project.json"
            job.write_text(json.dumps({"mode":"pro","fps":12,"width":144,"height":256,
                "shots":[{"kind":"clip","source":f"shot{i}.mp4","frames":96} for i in range(2)],
                "sound":"synthetic","words":WORDS,"lyric_reference":approved.name,
                "lyric_timing_review":evidence.name,
                "burn_captions":{"style":"white","layout":"vertical_safe"}}))
            mp4=p/"out.mp4"
            result=produce(job,mp4)
            self.assertEqual(result["frames"],192)
            self.assertTrue(result["lyric_review"]["exact_words_and_times"])
            proof=result["lyric_timing_review"]
            self.assertTrue(proof["approved_timings_unchanged"])
            self.assertEqual(proof["max_measured_drift_ms"],60)
            self.assertEqual(proof["manual_word_indices"],[3])
            self.assertEqual(proof["word_checks"][2]["approved_ms"],[8050,8610])
            self.assertEqual(proof["word_checks"][2]["estimate_ms"],[8080,8630])
            self.assertEqual(proof["evidence_sha256"],hashlib.sha256(evidence.read_bytes()).hexdigest())
            self.assertTrue(result["burn_captions"]["edited_audio_packets_unchanged"])
            self.assertEqual(mp4.with_suffix(".srt").read_text().count("نور"),2)
            self.assertLess(max(result["lyric_review"]["visible_samples"][1]["frames"]),96)
            self.assertGreaterEqual(min(result["lyric_review"]["visible_samples"][2]["frames"]),96)
