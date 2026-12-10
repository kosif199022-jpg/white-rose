import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import wave

from white_rose.produce import produce
from white_rose.sound_stage import mix

RATE = 48000


def write_cue(path, tone=False):
    samples = [round(18000*math.sin(i*2*math.pi*500/RATE)) if tone else 20000
               for i in range(12000)]
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(struct.pack("<12000h", *samples))


def cue(frame, distance, lateral):
    return dict(file="tone.wav", frame=frame, distance_m=distance, lateral_m=lateral, level_db=0)


class PictureSound(unittest.TestCase):
    def test_pcm_delay_gain_balance_and_edges(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_cue(root/"tone.wav")
            path = root/"stage.wav"
            result = mix([cue(0,1,-1), cue(6,2,0), cue(12,4,4)], root, 24, 12, path)
            self.assertEqual([r["delay_samples"] for r in result["events"]], [140,280,560])
            with wave.open(str(path)) as wav:
                raw = wav.readframes(wav.getnframes())
            frames = list(struct.iter_unpack("<hh", raw))
            self.assertEqual(len(frames), 96000)
            for start, expected in [(140,(20000,0)), (24280,(7071,7071)), (48560,(0,5000))]:
                self.assertEqual(frames[start-1:start+1], [(0,0)]*2)
                self.assertEqual(frames[start+240], expected)
                self.assertEqual(frames[start+11999:start+12001], [(0,0)]*2)

    def test_invalid_geometry_truncated_tail_and_clipping_fail_before_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_cue(root/"tone.wav")
            path = root/"out.wav"
            for cues, error in [([cue(0, 1, 2)], "number must"),
                                ([cue(23, 100, 0)], "fit after"),
                                ([cue(0, 1, -1)]*2, "would clip")]:
                with self.subTest(error=error):
                    with self.assertRaisesRegex(ValueError, error):
                        mix(cues,root,24,12,path)
                    self.assertFalse(path.exists())
            wav = root/"tone.wav"
            wav.write_bytes(wav.read_bytes()[:-100])
            with self.assertRaisesRegex(ValueError, "truncated"):
                mix([cue(0, 1, -1)],root,24,12,path)
            self.assertFalse(path.exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"needs FFmpeg")
    def test_final_decoded_mp4_retains_stereo_cue_direction_and_picture_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_cue(root/"tone.wav",tone=True)
            (root/"scene.json").write_text(json.dumps(
                {"width":96,"height":128,"background":"#434058","paper_grain":0,"strokes":[]}))
            job={"mode":"pro","width":96,"height":128,"fps":12,
                 "shots":[{"kind":"draw","source":"scene.json","frames":12}]*2,
                 "sound_stage":[cue(2,1,-1), cue(14,2,2)]}
            path=root/"job.json"
            path.write_text(json.dumps(job))
            mp4=root/"out.mp4"
            result=produce(path,mp4)
            self.assertFalse(result["source_audio_preserved"])
            self.assertEqual(result["frames"],24)
            self.assertEqual(result["shots"][1]["start_frame"],12)
            audio=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp4),"-vn","-f","s16le","-"])
            frames=list(struct.iter_unpack("<hh",audio))
            def rms(start,channel):
                return math.sqrt(sum(x[channel]**2 for x in frames[start:start+4000])/4000)
            self.assertGreater(rms(9000,0),10000)
            self.assertLess(rms(9000,1),200)
            self.assertGreater(rms(58000,1),5000)
            self.assertLess(rms(58000,0),200)
            path.write_text(json.dumps({**job,"sound":"original.m4a"}))
            with self.assertRaisesRegex(ValueError,"only one"):
                produce(path,root/"conflict.mp4")
