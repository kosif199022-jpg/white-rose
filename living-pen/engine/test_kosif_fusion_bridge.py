import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
from living_pen.kosif_fusion_bridge import *
class FusionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.src=self.root/'src';self.dst=self.root/'dst'
        for p in (self.src,self.dst):
            (p/'living_pen').mkdir(parents=True);(p/'rose.py').write_text('pass');(p/'living_pen/cli.py').write_text('pass')
    def tearDown(self):self.tmp.cleanup()
    def test_root(self):
        self.assertEqual(source_root(self.src),self.src.resolve())
        with self.assertRaises(ValueError):source_root(self.root)
    def test_registry(self):
        with patch('living_pen.kosif_fusion_bridge._run',return_value='[{"id":"a"},{"id":"a"}]'):
            with self.assertRaises(ValueError):capability_rows(self.src)
    def test_audit(self):
        with patch('living_pen.kosif_fusion_bridge.capability_rows',side_effect=[{'a':{'ready':True},'b':{}},{'b':{}}]):
            r=audit(self.src,self.dst);self.assertEqual(r['source_only_ids'],['a']);self.assertEqual(r['shared_ids'],1)
    def test_lesson(self):
        def fake(root,args):
            Path(args[args.index('--out')+1]).write_text(json.dumps({'native_execution':True,'fallback':False,'lesson':'camera','values':list(range(16)),'curve_sha256':hashlib.sha256(json.dumps(list(range(16)),separators=(',',':')).encode()).hexdigest()}))
            return ''
        with patch('living_pen.kosif_fusion_bridge._run',side_effect=fake):
            self.assertEqual(len(lesson(self.src,'camera',16)['receipt']['values']),16)
            with self.assertRaises(ValueError):lesson(self.src,'unknown')
    def test_evidence(self):
        f=self.root/'a';f.write_text('ok');m=self.root/'manifest.json'
        row={'name':'x','fresh':True,'exit_code':0,'program':str(f),'artifact':str(f),'program_sha256':digest(f),'artifact_sha256':digest(f)}
        m.write_text(json.dumps({'results':{'x':row}}))
        self.assertEqual(production_evidence(self.root,m)['verified_files'],1)
        f.write_text('changed');self.assertEqual(production_evidence(self.root,m)['verified_files'],0)
    def test_outside(self):
        with self.assertRaises(ValueError):production_evidence(self.src,self.root/'outside.json')
    def test_approval(self):
        p=argparse.ArgumentParser();register(p.add_subparsers(required=True))
        a=p.parse_args(['kosif-fusion','lesson','--source',str(self.src),'--lesson','camera'])
        self.assertEqual(a.ext_func(a),3)


    def test_dua_rejection(self):
        p=self.root/'job.json';p.write_text('{}');(self.src/'rose_dua_gate_v69.py').write_text('pass')
        with patch('living_pen.kosif_fusion_bridge._run',return_value='{"ok":false}'):
            with self.assertRaises(ValueError):dua_check(self.src,p)
        with patch('living_pen.kosif_fusion_bridge._run',return_value='{"ok":true}'):
            self.assertTrue(dua_check(self.src,p)['source_gate_passed'])
