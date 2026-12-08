import unittest
from white_rose.caption_import import import_srt
from white_rose.regional_color import rgba
from white_rose.aac_preserve import _packet_values

class SourceMigration(unittest.TestCase):
    def test_srt_keeps_phrase_text_and_intervals(self):
        s="1\r\n00:00:00,040 --> 00:00:00,960\r\nاللَّون والنور\r\n"
        r=import_srt(s,estimates=True)
        self.assertEqual(r["cues"],[{"start_ms":40,"end_ms":960,"text":"اللَّون والنور"}])
        self.assertEqual([x["text"] for x in r["words"]],["اللَّون","والنور"])
        self.assertEqual(r["words"][0]["end_ms"],r["words"][1]["start_ms"])
        self.assertEqual(r["words"][-1]["end_ms"],960)
        self.assertIn("not_audio",r["timing"])
        with self.assertRaises(ValueError):import_srt(s+"\r\n2\n00:00:00,500 --> 00:00:01,500\nتداخل")
    def test_recolor_masks_and_shading(self):
        d=bytes([100,62,51,177,83,49,40,255,100,62,51,255,100,62,51,0])
        out,n=rgba(d,4,1,"#643e33","#3b7e92",region=[0,0,2,1])
        self.assertEqual(n,2)
        self.assertEqual(out[:4],bytes([59,126,146,177]))
        self.assertLess(max(out[4:7]),max(out[:3]))
        self.assertEqual(out[8:],d[8:])
        self.assertEqual(rgba(d,4,1,"#643e33","#643e33"),(d,0))
    def test_packet_proof_checks_time_not_only_payload(self):
        a={"data_hash":"SHA256:demo","pts_time":"0.001","duration_time":"0.020"}
        self.assertNotEqual(_packet_values({"packets":[a]}),_packet_values({"packets":[{**a,"pts_time":"0.002"}]}))
        with self.assertRaises(ValueError):_packet_values({"packets":[]})

if __name__=="__main__":unittest.main()
