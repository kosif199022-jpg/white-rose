import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from white_rose.review_tools import execute, HANDLERS, INFO


class OwnerToolsTest(unittest.TestCase):
    def test_beat_sheet_and_continuity(self):
        for seconds, fps in [(3,12),(11.8,25),(30,30),(120,30),(600,120)]:
            sheet=execute("direct.beat_sheet",{"seconds":seconds,"fps":fps})
            shots=sheet["shots"]
            self.assertEqual(shots[-1]["end_frame"],round(seconds*fps))
            self.assertLessEqual(shots[0]["end_frame"],1.5*fps)
            for shot in shots:
                shot["subject_motion"]="movement described by director"
            self.assertTrue(execute("direct.continuity_check",sheet)["pass"])
        sheet["shots"][1]["start_frame"]+=2
        sheet["shots"][0]["state"]={"coat":"blue"}
        sheet["shots"][1]["state"]={"coat":"gold"}
        r=execute("direct.continuity_check",sheet)
        self.assertFalse(r["pass"])
        self.assertTrue({"timeline_gap","continuity_drift"} <= {i["code"] for i in r["issues"]})

    def test_hypothesis_and_bayes(self):
        r=execute("think.hypotheses",{"hypotheses":["A","B"],"evidence":[{"ratings":{"H1":"C","H2":"II"}}]})
        self.assertEqual(r["leader"],"H1")
        self.assertEqual(r["linchpin_evidence"],["E1"])
        self.assertAlmostEqual(execute("think.bayes",{"prior":0.2,"likelihood_ratios":[2,3]})["posterior"],0.6)

    def test_premortem_and_critical_path(self):
        r=execute("think.premortem",{"risks":[{"cause":"missing audio","impact":5,"likelihood":3}]})
        self.assertFalse(r["ready"])
        tasks=[{"id":"draw","minutes":15},{"id":"record","minutes":8},
               {"id":"edit","minutes":10,"after":["draw","record"]}]
        r=execute("think.critical_path",{"tasks":tasks})
        self.assertEqual(r["critical_path"],["draw","edit"])
        self.assertEqual(r["expected_minutes"],25)
        self.assertEqual(r["slack_minutes"]["record"],7)
        tasks[0]["after"]=["edit"]
        with self.assertRaisesRegex(ValueError,"cycle"):
            execute("think.critical_path",{"tasks":tasks})

    def test_arabic_script_cues_preserve_text_and_flag_interpolation(self):
        words=[{"word":w,"start_ms":s,"end_ms":e} for w,s,e in [
            ("اللهم",120,260),("ارحمنا",320,600),("يا",680,810),("رب",830,1080)
        ]]
        text="اللّهُمَّ @{pray}ارحمنا@{/pray} || @{start!}يا رب"
        p={"script":text,"words":words,"fps":25}
        r=execute("edit.speech_sync",p)
        self.assertEqual(r["ranges"]["pray"]["start_frame"],8)
        self.assertEqual(r["moments"]["start"],{"at_ms":680,"frame":17,"estimated":False})
        self.assertIn("اللّهُمَّ",r["srt"])
        p["words"].pop(1)
        self.assertTrue(execute("edit.speech_sync",p)["ranges"]["pray"]["estimated"])
        with self.assertRaises(ValueError):
            execute("edit.speech_sync",{**p,"script":"@{cue}يا رب"})

    def test_bank_bridge_and_ambiguous_groups(self):
        def row(i,v,ref=""):
            return {"id":i,"date":"2026-12-01","amount":v,"ref":ref}
        p={"bank":[row("b1","100.00","INV-12"),row("b2","10.00"),row("b3","1.01")],
           "ledger":[row("l1","100.00","inv12"),row("l2","4.00"),row("l3","6.00"),
                     row("l4","6.00")]}
        r=execute("audit.bank_match",p)
        self.assertTrue(r["bridge"]["holds"])
        self.assertTrue(r["bridge"]["requires_human_review"])
        self.assertEqual(r["totals"]["difference_bank_minus_ledger"],"-4.99")
        self.assertEqual(r["matches"][1]["rule"],"many_ledger_to_one_bank")
        self.assertTrue(r["matches"][1]["ambiguous"])
        p["bank"][0]["amount"]=100.00
        with self.assertRaisesRegex(ValueError,"floats"):
            execute("audit.bank_match",p)

    def test_cli_and_allowlist(self):
        self.assertEqual(set(HANDLERS),set(INFO))
        self.assertEqual(len(HANDLERS),9)
        with self.assertRaisesRegex(ValueError,"unknown"):
            execute("publish.all",{})
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"plan.json"
            path.write_text('{"seconds":12,"fps":25}',encoding="utf-8")
            raw=subprocess.check_output([sys.executable,"-m","white_rose.review_tools",
                                         "direct.beat_sheet",str(path)])
            self.assertEqual(json.loads(raw)["duration_frames"],300)

    def test_metrics_do_not_mix_units_or_average_conflicts(self):
        rows=[dict(metric="sales",source=str(i),basis="December",unit=unit,value=v)
              for i,(unit,v) in enumerate([("SAR","101.00"),("SAR","102.00"),("USD","27.00")])]
        r=execute("audit.metric_reconcile",{"claims":rows,"primary_basis":{"sales":"december"}})
        m=r["metrics"][0]
        self.assertFalse(m["comparable"])
        self.assertIsNone(m["final_value"])
        self.assertEqual(m["primary"]["status"],"primary_basis_multiple_units")
        self.assertEqual(m["groups"][0]["status"],"conflict")
        self.assertFalse(r["evidence_independently_verified"])
