"""v3 tools: each gate gets a passing case and a failing case it must catch.

Run: python3 -m unittest discover -s tests
"""
import copy, json, math, os, subprocess as sp, sys, tempfile, unittest

import numpy as np

SCRIPTS = os.path.join(os.path.dirname(__file__), '..', 'scripts')
sys.path.insert(0, SCRIPTS)
import chain_kit as ck, clearance as cl, contact_track as ct
import review_tools as rt, two_view as tv, visible_weights as vw


def cli(tool, job):
    """Run a tool's CLI on a job dict; return (exit code, report or None)."""
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(job, f)
    try:
        r = sp.run([sys.executable, os.path.join(SCRIPTS, tool + '.py'), f.name], capture_output=True, text=True)
    finally:
        os.unlink(f.name)
    return r.returncode, (json.loads(r.stdout) if r.stdout.strip() else None)


class ContactTrack(unittest.TestCase):
    def test_rotating_scaling_frame_holds(self):
        r = ct.audit(ct.example())
        self.assertTrue(r['passed'])
        self.assertLess(r['checks'][0]['max_error'], 0.01)
        self.assertEqual(r['checks'][0]['offset_space'], 'anchor_frame')

    def test_slip_is_caught_with_ranges(self):
        job = ct.example()
        job['checks'][0]['end'] = 24             # the star slides 0.6 px per frame from frame 18
        c = ct.audit(job)['checks'][0]
        self.assertFalse(c['passed'])
        self.assertEqual(c['slip_ranges'], [[20, 23]])     # 1.8 px at frame 20 > 1.5 px
        self.assertEqual(c['worst_frame'], 23)
        self.assertAlmostEqual(c['max_error'], 3.6, places=2)

    def test_image_offset_would_miss_the_rotation(self):
        job = ct.example()
        del job['checks'][0]['direction']        # same data, but the offset no longer turns with the hand
        job['checks'][0]['offset'] = [40, -20]
        self.assertFalse(ct.audit(job)['passed'])

    def test_missing_evidence_fails(self):
        job = ct.example()
        job['tracks']['star'][5] = job['tracks']['star'][6] = None
        c = ct.audit(job)['checks'][0]
        self.assertFalse(c['passed'])
        self.assertEqual(c['missing_ranges'], [[5, 6]])
        self.assertEqual(c['slip_ranges'], [])

    def test_cli_exit_codes(self):
        self.assertEqual(cli('contact_track', ct.example())[0], 0)
        bad = ct.example(); bad['checks'][0]['end'] = 24
        self.assertEqual(cli('contact_track', bad)[0], 1)


class TwoView(unittest.TestCase):
    def test_agreement_and_wraparound(self):
        self.assertAlmostEqual(tv.angle_diff(359, 1), 2)
        self.assertAlmostEqual(tv.angle_diff(-179, 179), 2)
        r = tv.gate(tv.example())                # the hand bone crosses +-180
        self.assertTrue(r['passed']); self.assertLess(r['rms_deg'], 3)

    def test_warn_passes_fail_fails(self):
        base = {'front': {'bones': {'arm': [10.0] * 20}}, 'side': {'bones': {'arm': [10.0] * 20}}}
        warn = copy.deepcopy(base); warn['side']['bones']['arm'][3] = 17.0
        r = tv.gate(warn)
        self.assertTrue(r['passed']); self.assertEqual(r['bones'][0]['status'], 'warn')
        self.assertEqual(len(r['warnings']), 1)
        fail = copy.deepcopy(base); fail['side']['bones']['arm'][3] = 21.0
        r = tv.gate(fail)
        self.assertFalse(r['passed']); self.assertEqual(r['bones'][0]['worst_frame'], 3)

    def test_rms_gate(self):
        job = {'front': {'bones': {'arm': [0.0] * 20}}, 'side': {'bones': {'arm': [4.0] * 20}}}
        r = tv.gate(job)                         # never above the 5 deg warning, but RMS 4 > 3
        self.assertEqual(r['bones'][0]['status'], 'ok'); self.assertFalse(r['passed'])

    def test_missing_bone_fails(self):
        job = tv.example(); del job['side']['bones']['hand']
        self.assertFalse(tv.gate(job)['passed'])

    def test_tracks_from_two_views(self):
        # one 3D bone (dx, dy, dz) seen from the front (x, y) and the side (z, y)
        n = 10
        vec = [(math.cos(i / 9), 0.5 + 0.05 * i, math.sin(i / 9)) for i in range(n)]
        front = {'a': [[0, 0]] * n, 'b': [[v[0], v[1]] for v in vec]}
        side = {'a': [[0, 0]] * n, 'b': [[v[2], v[1]] for v in vec]}
        job = {'front_tracks': front, 'side_tracks': side, 'bones': {'arm': ['a', 'b']}}
        r = tv.gate(job)
        self.assertTrue(r['passed']); self.assertAlmostEqual(r['worst_deg'], 0, places=6)
        side['b'] = [[p[0], p[1] + 0.45] for p in side['b']]   # the side drawing lifts the wrist
        self.assertFalse(tv.gate(job)['passed'])
        self.assertAlmostEqual(tv.bone_angles({'a': [[0, 0]], 'b': [[0, 2]]}, {'k': ['a', 'b']})['k'][0], 90)


class VisibleWeights(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mask = vw.load_mask(vw.EXAMPLE)      # palm + two fingers with a 9 px gap
        cls.bones = vw.EXAMPLE['bones']
        cls.V, cls.T = vw.grid_mesh(cls.mask, 5)
        cls.W = vw.visible_weights(cls.V, cls.T, cls.bones, cls.mask)
        cls.plain = vw.distance_weights(cls.V, cls.bones)
        V = cls.V
        cls.finger_a = (V[:, 0] <= 40) & (V[:, 1] <= 50)   # index finger, above the knuckles

    def test_mesh_stays_inside_mask(self):
        xy = self.V.astype(int)
        self.assertTrue(self.mask[xy[:, 1], xy[:, 0]].all())
        self.assertGreater(self.finger_a.sum(), 20)

    def test_rows_are_valid_weights(self):
        self.assertGreaterEqual(self.W.min(), 0)
        np.testing.assert_allclose(self.W.sum(1), 1, atol=1e-12)
        self.assertGreater(self.W.max(1).min(), 0.3)       # every vertex keeps a real bone

    def test_neighbour_finger_bone_is_cut_off(self):
        middle = 2
        self.assertLess(self.W[self.finger_a, middle].max(), 1e-9)
        self.assertGreater(self.plain[self.finger_a, middle].max(), 0.15)   # plain distance bleeds

    def test_bending_one_finger_leaves_the_other_still(self):
        M = vw.pose_transforms(self.bones, {'middle': 0.4})
        moved = np.linalg.norm(vw.skin(self.V, self.W, M) - self.V, axis=1)
        moved_plain = np.linalg.norm(vw.skin(self.V, self.plain, M) - self.V, axis=1)
        self.assertLess(moved[self.finger_a].max(), 1e-9)
        self.assertGreater(moved_plain[self.finger_a].max(), 1.0)           # pixels of unwanted pull
        self.assertGreater(moved.max(), 10)                                 # the bent finger did move

    def test_blind_vertex_keeps_nearest_bone(self):
        mask = np.zeros((20, 60), bool); mask[:, :20] = mask[:, 40:] = True   # two islands
        V, T = vw.grid_mesh(mask, 5)
        bones = [{'name': 'left', 'head': [5, 5], 'tail': [5, 15]}]           # nobody on the right sees it
        W = vw.visible_weights(V, T, bones, mask)
        np.testing.assert_allclose(W, 1)

    def test_rigidity_gate(self):
        self.assertAlmostEqual(vw.rigidity(self.V, self.T, self.V + 7), 0)
        turn = vw.skin(self.V, np.ones((len(self.V), 1)), [vw.bone_rotation((50, 50), 0.7)])
        self.assertLess(vw.rigidity(self.V, self.T, turn), 1e-9)              # a pure rotation is rigid
        self.assertGreater(vw.rigidity(self.V, self.T, self.V * [1.3, 1.0]), 0.05)

    def test_cli_pass_and_stretch_fail(self):
        code, r = cli('visible_weights', vw.EXAMPLE)
        self.assertEqual(code, 0); self.assertEqual(r['forbid'][0]['max_weight'], 0)
        bad = dict(vw.EXAMPLE, pose={'middle': 2.6})       # folding a finger flat tears the knuckle
        code, r = cli('visible_weights', bad)
        self.assertEqual(code, 1); self.assertGreater(r['rigidity'], r['max_rigidity'])


class Clearance(unittest.TestCase):
    def test_example_clear(self):
        r = cl.run(cl.example())
        self.assertTrue(r['passed'])
        self.assertAlmostEqual(r['spheres']['checks'][0]['min_gap'], 0.02)

    def test_overlap_reported(self):
        job = cl.example()['spheres']
        job['positions']['star'] = [[0, 1.0 - 0.09 * f, 0] for f in range(12)]   # keeps falling
        c = cl.spheres(job)['checks'][0]
        self.assertLess(c['min_gap'], 0)
        self.assertEqual(c['overlap_ranges'][0][1], 11)
        self.assertGreater(c['overlap_ranges'][0][0], 9)
        self.assertFalse(cl.spheres(job)['passed'])

    def test_substeps_catch_a_pass_through(self):
        job = {'radii': {'a': 0.1, 'b': 0.1}, 'checks': [{'id': 'x', 'a': 'a', 'b': 'b'}],
               'positions': {'a': [[0, 0, 0]] * 3, 'b': [[-1, 0, 0], [-0.5, 0, 0], [0.5, 0, 0]]}}
        self.assertTrue(cl.spheres(job)['passed'])          # frame samples alone miss it
        r = cl.spheres(dict(job, substeps=8))
        self.assertFalse(r['passed'])
        self.assertEqual(r['checks'][0]['worst_frame'], 1.5)

    def test_silhouette_overlap_and_visibility(self):
        a = np.zeros((4, 40, 40), np.uint8); b = a.copy()
        a[:, 5:15, 5:15] = 255
        for i in range(4):
            b[i, 5:15, 30 - 6 * i:40 - 6 * i] = 255         # slides left into a
        r = cl.silhouettes(a, b)
        self.assertEqual(r['overlap_pixels'], [0, 0, 0, 30])
        self.assertFalse(r['passed']); self.assertEqual(r['overlap_ranges'], [[3, 3]])
        self.assertTrue(cl.silhouettes(a[:3], b[:3], require_visible=[[0, 2]])['passed'])
        b[1] = 0                                             # the prop vanishes for a frame
        r = cl.silhouettes(a[:3], b[:3], require_visible=[[0, 2]])
        self.assertFalse(r['passed']); self.assertEqual(r['missing_visibility_ranges'], [[1, 1]])

    def test_png_folders(self):
        import cv2
        with tempfile.TemporaryDirectory() as d:
            for name, x in (('a', 2), ('b', 6)):
                os.mkdir(os.path.join(d, name))
                for i in range(2):
                    img = np.zeros((16, 16, 4), np.uint8); img[4:12, x:x + 6, 3] = 255
                    cv2.imwrite(os.path.join(d, name, f'frame_{i:06d}.png'), img)
            job = {'silhouettes': {'a': os.path.join(d, 'a'), 'b': os.path.join(d, 'b')}}
            code, r = cli('clearance', job)
            self.assertEqual(code, 1); self.assertEqual(r['silhouettes']['overlap_pixels'], [16, 16])
            job['silhouettes']['allowed_overlap'] = 16
            self.assertEqual(cli('clearance', job)[0], 0)


class ChainKit(unittest.TestCase):
    def test_fabrik_reaches_and_keeps_lengths(self):
        src = np.array([[0, 0], [0.3, 0], [0.6, 0], [0.9, 0], [1.2, 0]], float)
        p, it = ck.fabrik(src, (0.7, -0.6))
        self.assertLess(np.linalg.norm(p[-1] - (0.7, -0.6)), 1e-6)
        np.testing.assert_allclose(np.linalg.norm(np.diff(p, axis=0), axis=1), 0.3, atol=1e-12)
        np.testing.assert_allclose(p[0], 0); self.assertLess(it, 50)

    def test_fabrik_unreachable_is_straight(self):
        p, it = ck.fabrik([[0, 0], [1, 0], [2, 0]], (0, 10))
        np.testing.assert_allclose(p, [[0, 0], [0, 1], [0, 2]], atol=1e-12)
        code, r = cli('chain_kit', {'fabrik': {'points': [[0, 0], [1, 0], [2, 0]], 'target': [1.5, 1], 'max_iter': 1, 'tol': 1e-12}})
        self.assertEqual(code, 1)                           # reachable, but 1 iteration is not enough

    def test_follow_is_frame_rate_independent(self):
        x, v, goal = np.array([0.0, 2.0]), np.array([1.5, -0.5]), np.array([3.0, 1.0])
        one = ck.critically_damped_follow(x, v, goal, 0.2, 1 / 24)
        half = ck.critically_damped_follow(x, v, goal, 0.2, 1 / 48)
        two = ck.critically_damped_follow(*half, goal, 0.2, 1 / 48)
        np.testing.assert_allclose(one[0], two[0], atol=1e-12)
        np.testing.assert_allclose(one[1], two[1], atol=1e-12)

    def test_follow_half_life_and_no_overshoot(self):
        x, _ = ck.critically_damped_follow(0.0, 0.0, 1.0, 0.25, 0.25)
        self.assertAlmostEqual(float(x), 0.5, places=9)
        xs, pos, vel = [], 0.0, 0.0
        for _ in range(200):
            pos, vel = ck.critically_damped_follow(pos, vel, 1.0, 0.1, 1 / 24)
            xs.append(float(pos))
        self.assertLessEqual(max(xs), 1.0); self.assertAlmostEqual(xs[-1], 1.0, places=6)

    def test_strand_lengths_and_colliders(self):
        r = ck.run(ck.example())
        self.assertTrue(r['passed'], r['errors'])
        self.assertLess(r['strand']['max_length_error'], 0.02)
        self.assertEqual(r['strand']['max_penetration'], 0)
        s = ck.Strand((0, 0), n=8, length=1.0, direction=(1, 0))    # starts sideways, falls
        s.add_collider((0.35, 0.45), 0.2)
        for _ in range(240):
            s.step(1 / 48)
            self.assertLessEqual(s.penetration(), 1e-9)
        self.assertLess(s.length_error(), 0.02)
        self.assertGreater(s.p[-1][1], 0.5)                          # it did fall (y is down)

    def test_strand_is_deterministic_and_gate_catches_stretch(self):
        self.assertEqual(ck.run(ck.example()), ck.run(ck.example()))
        job = {'strand': dict(ck.example()['strand'], max_length_error=1e-6)}
        self.assertEqual(cli('chain_kit', job)[0], 1)


class ReviewTools(unittest.TestCase):
    def test_flash_slow_pulses_pass(self):
        r = rt.flash_rate(rt.example()['flash']['luma'], 24)
        self.assertTrue(r['passed']); self.assertEqual(r['flashes'], 2)

    def test_flash_strobe_fails(self):
        strobe = [0.2 if (i // 2) % 2 == 0 else 0.8 for i in range(48)]    # 6 flashes per second
        r = rt.flash_rate(strobe, 24)
        self.assertFalse(r['passed']); self.assertGreater(r['max_per_second'], 3)

    def test_flash_ignores_small_or_one_way_changes(self):
        self.assertEqual(rt.flash_rate([0.5 + 0.04 * (i % 2) for i in range(48)], 24)['flashes'], 0)
        self.assertEqual(rt.flash_rate([i / 47 for i in range(48)], 24)['flashes'], 0)   # a fade is no flash
        self.assertEqual(cli('review_tools', {'flash': {'luma': [0.1, 0.9] * 24, 'fps': 24}})[0], 1)

    def test_seek_gate_pure_function_passes(self):
        def render(n):
            y, x = np.mgrid[0:8, 0:8]
            return ((x * 7 + y * 3 + n * 11) % 256).astype(np.uint8)
        r = rt.seek_gate(render, range(6), fresh=lambda: render)
        self.assertTrue(r['passed']); self.assertEqual(r['frames'], 6)

    def test_seek_gate_catches_hidden_state(self):
        state = {'calls': 0}
        def render(n):                               # depends on how often it was called
            state['calls'] += 1
            return bytes([n, state['calls'] % 256])
        r = rt.seek_gate(render, range(6))
        self.assertFalse(r['passed']); self.assertTrue(r['mismatches'])
        self.assertTrue(rt.seek_compare(['a'], ['a'], ['a'])['passed'])
        self.assertFalse(rt.seek_compare(['a', 'b'], ['a', 'c'], ['a', 'b'])['passed'])

    def test_event_board_from_real_review(self):
        import whiterose_qa as wr
        with tempfile.TemporaryDirectory() as d:
            video = os.path.join(d, 'cut.mp4')
            sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x202020:s=160x90:r=24:d=0.5',
                    '-f', 'lavfi', '-i', 'color=c=0xe0e0e0:s=160x90:r=24:d=0.5', '-filter_complex',
                    '[0][1]concat=n=2:v=1', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', video], check=True)
            report = wr.review(wr.decode(video), planned_cuts=[12, 20])
            kinds = {e['kind']: e['frame'] for e in rt.collect_events(report)}
            self.assertEqual(kinds['planned_cut_detected'], 12)
            self.assertEqual(kinds['planned_cut_missing'], 20)
            out = os.path.join(d, 'board.html')
            r = rt.event_board(video, report, out)
            with open(out, encoding='utf-8') as fh:
                page = fh.read()
            self.assertEqual(r['events'], len(rt.collect_events(report)))
            for f in (11, 12, 13, 19, 20, 21):
                self.assertIn(f, r['thumbnail_frames'])
                self.assertIn(f'frame {f}</figcaption>', page)
            self.assertIn('data:image/jpeg;base64,/9j/', page)      # embedded JPEG, no links out
            self.assertNotIn('http', page.replace('http-equiv', ''))
            self.assertIn('before · frame 11', page); self.assertIn('after · frame 13', page)
            with self.assertRaises(ValueError):
                rt.event_board(os.path.join(d, 'nope.mp4'), report, out)


class ExamplesRun(unittest.TestCase):
    def test_every_example_job_passes_its_own_cli(self):
        for tool in ('contact_track', 'two_view', 'visible_weights', 'clearance', 'chain_kit', 'review_tools'):
            printed = sp.run([sys.executable, os.path.join(SCRIPTS, tool + '.py'), '--example'],
                             capture_output=True, text=True, check=True).stdout
            code, report = cli(tool, json.loads(printed))
            self.assertEqual(code, 0, tool); self.assertTrue(report['passed'], tool)


if __name__ == '__main__':
    unittest.main(verbosity=2)
