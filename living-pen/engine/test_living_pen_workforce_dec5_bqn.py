import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_proof, workforce_dec5_bqn


class BqnProbe(unittest.TestCase):
    def test_registered_once(self):
        self.assertEqual(workforce_proof.PROBES.count('BQN'), 1)

    def test_missing_is_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                workforce_dec5_bqn.geometry('BQN', Path(tmp), None)

    def test_altered_binary_is_not_executed(self):
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp)
            (work/'dec5-bqn').mkdir()
            (work/'dec5-bqn/BQN').write_bytes(b'untrusted executable')
            with self.assertRaisesRegex(ValueError,'SHA-256'):
                workforce_dec5_bqn.geometry('BQN',work,work)

    @unittest.skipUnless(os.environ.get('PEN_DEC5_PROFILES'), 'isolated runtime profile required')
    def test_real_workforce_art(self):
        from hashlib import sha256
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'proof'
            result=workforce_proof.qualify(['BQN'],out=out,approved=True,
                          extension_profiles=Path(os.environ['PEN_DEC5_PROFILES']))
            row=next(r for r in result['entries'] if r['name']=='BQN')
            self.assertEqual(row['verification'],'verified_png',row)
            self.assertEqual(row['points'],66)
            self.assertFalse(row['fallback'])
            self.assertEqual(row['artifact_sha256'],sha256((out/row['artifact']).read_bytes()).hexdigest())
