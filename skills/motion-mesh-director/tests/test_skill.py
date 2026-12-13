import math, os, subprocess as sp, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from mmd_kit import motion_kit as mk, qa_gates as qa, mesh_director_edl as md

class Motion(unittest.TestCase):
    def test_eases_endpoints(self):
        for name,f in mk.EASES.items():
            self.assertAlmostEqual(f(0),0,places=6,msg=name)
            self.assertAlmostEqual(f(1),1,places=6,msg=name)
    def test_spring_settles_and_overshoots(self):
        m=mk.spring_metrics(stiffness=120,damping=8)
        self.assertGreater(m['overshoot'],0); self.assertLess(m['settle_s'],3)
        self.assertAlmostEqual(mk.spring_value(5,stiffness=120,damping=8),1,places=3)
    def test_spring_critical_no_overshoot(self):
        m=mk.spring_metrics(stiffness=100,damping=20)
        self.assertAlmostEqual(m['overshoot'],0,places=6)
    def test_sequence_tiling(self):
        r=mk.spring_sequence(420,48,[(0,96,120,14),(96,188,90,12),(188,420,140,16)])
        self.assertTrue(r['tiles_exactly']); self.assertEqual(len(r['values']),420)
        self.assertFalse(mk.spring_sequence(420,48,[(0,100,1,1)])['tiles_exactly'])
    def test_squash_volume(self):
        sx,sy=mk.squash_stretch(0.25); self.assertAlmostEqual(sx*sy,1)
    def test_ik_reaches(self):
        knee,end=mk.two_bone_ik((0,0),(1,0),0.8,0.8)
        self.assertAlmostEqual(math.hypot(*end),1,places=6)
        self.assertAlmostEqual(math.hypot(knee[0],knee[1]),0.8,places=6)
    def test_gait_counterphase(self):
        g=mk.gait_pose(0.25); self.assertAlmostEqual(g['foot_l'][0],-g['foot_r'][0],places=6)
    def test_camera_and_cage(self):
        self.assertAlmostEqual(mk.parallax_shift(1,10),5)
        self.assertEqual(mk.handheld(1.0),mk.handheld(1.0))
        self.assertTrue(mk.cage_ok([(0,0),(1,0),(1,1),(0,1)]))
        self.assertFalse(mk.cage_ok([(0,0),(1,1),(1,0),(0,1)]))
    def test_beat_snap_and_tokens(self):
        self.assertAlmostEqual(mk.snap_to_beat(1.02,120),1.0)
        self.assertEqual(mk.motion_tokens(reduced=True)['shake_amp'],0.0)
    def test_track_and_jerk(self):
        keys=[(0,0,'linear'),(1,10,'out_quad')]
        self.assertAlmostEqual(mk.sample_track(keys,1),10)
        straight=[(i,0) for i in range(10)]
        self.assertAlmostEqual(mk.jerk_metric(straight,48),0)

class MeshDirectorEdl(unittest.TestCase):
    def test_mesh(self):
        v=[(0,0,0),(1,0,0),(1,1,0),(0,1,0)]
        r=md.mesh_preflight(v,[(0,1,2),(0,2,3)],uvs=v)
        self.assertTrue(r['ok']); self.assertAlmostEqual(r['total_area'],1)
        self.assertFalse(md.mesh_preflight(v,[(0,1,1)])['ok'])
    def test_ray_and_skin(self):
        t=md.ray_triangle((.5,.5,1),(0,0,-1),(0,0,0),(1,0,0),(1,1,0))
        self.assertAlmostEqual(t,1)
        self.assertEqual(md.linear_blend_skin((0,0,0),[(1,(1,0,0)),(1,(0,2,0))]),(0.5,1.0,0.0))
    def test_notan(self):
        r=md.notan_shares([[0,255],[0,255]],levels=2)
        self.assertEqual(r['shares'],[0.5,0.5])
    def test_critique(self):
        shots=[{'start':0,'end':96,'subject_box':[0.2,0.2,0.5,0.5]},
               {'start':96,'end':100,'text':'x'*100,'fg':(0,0,0),'bg':(10,10,10)}]
        r=md.critique_board(shots)
        rules={f['rule'] for f in r['findings']}
        self.assertIn('text_reading_time',rules); self.assertIn('contrast',rules)
        self.assertFalse(r['ok'])
    def test_edl_manifest_sample_movelib(self):
        edl={'shots':[{'start':0,'end':96},{'start':96,'end':420}]}
        self.assertTrue(md.edl_validate(edl,420)['ok'])
        self.assertEqual(md.capture_manifest(420,48)['duration_s'],8.75)
        self.assertTrue(md.sample_approval({'fps':48},10,True)['ok'])
        self.assertTrue(md.movelib_entry('gait','hook',95,100,0.5)['ok'])
        self.assertFalse(md.movelib_entry('gait','hook',50,100,0.9)['ok'])

class QaOnGeneratedVideo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir=tempfile.mkdtemp()
        cls.src=os.path.join(cls.dir,'src.mp4'); cls.out=os.path.join(cls.dir,'out.mp4')
        # 48fps, 96 frames, moving test pattern + AAC tone (our own fixture)
        sp.run(['ffmpeg','-v','error','-y','-f','lavfi',
                '-i','testsrc2=size=320x180:rate=48:duration=2',
                '-f','lavfi','-i','sine=frequency=440:duration=2',
                '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',
                '-shortest',cls.src],check=True)
        # re-encode video, stream-copy audio (the StarParcel rule)
        sp.run(['ffmpeg','-v','error','-y','-i',cls.src,'-c:v','libx264',
                '-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',
                cls.out],check=True)
    def test_full_qa(self):
        r=qa.full_qa(self.out,expected_fps=48,expected_frames=96,
                     planned_cuts=[],audio_source=self.src)
        self.assertTrue(r['cadence']['ok'],r['cadence'])
        self.assertTrue(r['audio_stream_copy']['ok'],r['audio_stream_copy'])
        self.assertTrue(r['audio_md5_match'])
        self.assertTrue(r['container']['faststart_moov_before_mdat'])
        self.assertEqual(r['temporal']['black_frames'],[])
    def test_cadence_detects_wrong_fps(self):
        r=qa.cadence(self.out,expected_fps=24,expected_frames=96)
        self.assertFalse(r['ok'])

class FingerRig(unittest.TestCase):
    def test_example_rig(self):
        import finger_rig as fr
        rows, err = fr.build(fr.EXAMPLE)
        self.assertLess(err, 1e-9)
        self.assertEqual(len(rows), 72)
        onset = [next(i for i, r in enumerate(rows) if r['roll'][j] > .5) for j in range(4)]
        self.assertEqual(onset, sorted(onset, reverse=True))  # little finger closes first
        self.assertLess(max(abs(c[1]) for r in rows for c in r['f']), .7)

    def test_warp_is_local(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest('numpy missing')
        import finger_rig as fr
        y, x = np.mgrid[0:1:109j, 0:1:193j]
        rows, _ = fr.build(fr.EXAMPLE)
        chains = list(zip(fr.EXAMPLE['fingers'], rows[-1]['f']))
        dx, dy = fr.finger_warp(x, y, chains, fr.EXAMPLE['aspect'])
        self.assertGreater(np.abs(dy).max(), .005)
        self.assertLess(np.abs(dy[:, :120]).max(), 1e-6)  # left of the hand stays put


class GroundLockTest(unittest.TestCase):
    def test_dolly_slip_removed(self):
        import ground_lock as gl
        def cam(n, x, y):
            z = 1 + .002 * n
            return 1920 * (.5 + (x - .5) * z + .0004 * n), 1080 * (.5 + (y - .5) * z)
        lock = gl.GroundLock(cam, (600, 800))
        foot = (600, 800)
        def foot_px(n, locked):
            return lock.apply(n, *foot) if locked else foot
        r = lock.slip_report(foot_px, [list(range(0, 12)), list(range(12, 24))])
        self.assertGreater(r['max_slip_px_unlocked'], 5)
        self.assertLess(r['max_slip_px_locked'], .01)
        self.assertTrue(r['ok'])


class WhiteRoseReview(unittest.TestCase):
    def test_planned_cut(self):
        import whiterose_qa as wr
        a, b = bytes([20]) * 4096, bytes([220]) * 4096
        samples = [(i / 24, (a if i < 12 else b)[:-1] + bytes([i])) for i in range(24)]
        r = wr.review(samples, hold=.25, planned_cuts=[12])
        self.assertEqual(r['planned_cuts_not_detected'], [])
        self.assertTrue(any(e['kind'] == 'planned_cut_detected' and e['frame'] == 12 for e in r['events']))


if __name__=='__main__':
    unittest.main(verbosity=2)
