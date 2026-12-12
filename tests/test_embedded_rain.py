"""Regression checks against the original Stormbound V4 SQLite CLI stroke digest."""
import os
import unittest
from unittest.mock import patch

from white_rose import language_layers as ll, languages


class RainTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"WHITE_ROSE_SQLITE3": ""})
        env.start()
        self.addCleanup(env.stop)

    def test_cli_preferred(self):
        with patch.object(ll, "_candidates", return_value=iter(["/example/sqlite3"])):
            self.assertEqual(ll._runtime("sql", "sqlite3"), "/example/sqlite3")

    def test_bad_override_is_not_hidden(self):
        with patch.dict(os.environ, {"WHITE_ROSE_SQLITE3": "relative-file"}):
            self.assertIsNone(ll._runtime("sql", "sqlite3"))

    def test_no_sqlite_support(self):
        with patch.dict("sys.modules", {"sqlite3": None}), patch.object(ll.shutil, "which", return_value=None):
            self.assertIsNone(ll._runtime("sql", "sqlite3"))

    def test_only_original_query(self):
        with self.assertRaises(ValueError):
            ll._embedded_rain("SELECT __SEED__", 31)

    @patch.object(ll.shutil, "which", return_value=None)
    def test_stormbound_reference(self, _):
        def run(seed):
            return languages.states({"languages":["sql"], "test":True, "seed":seed})["languages"][0]
        row = run(31)
        self.assertEqual(row["state"], "tested_ok")
        self.assertEqual(row["command"], "python:sqlite3")
        self.assertEqual(row["strokes"], 24)
        spec = {"width":480, "height":270, "layers":[{"language":"sql","seed":31}]}
        proof = languages.layers({"scene":spec})["workers"][0]
        self.assertEqual(proof["runtime"], "python:sqlite3")
        self.assertEqual(proof["stroke_sha256"], "1ca21ad69779170c5f436e9e6d7d58d2d125e7df01174d6994539ff066ee7a1e")
        self.assertEqual(row, run(31))
        self.assertNotEqual(row["stroke_sha256"], run(32)["stroke_sha256"])
