import json
import shutil
from pathlib import Path
import tempfile
import unittest
from white_rose.produce import produce

LANGS=["cpp","c","perl","javascript","tcl"]
def job(root, languages=LANGS):
    (root/"source.json").write_text(json.dumps({"width":120,"height":212,"background":"#131a32",
                    "layers":[{"language":l,"seed":43} for l in languages]}))
    (root/"job.json").write_text(json.dumps({"mode":"pro","fps":16,"width":120,"height":212,
        "shots":[{"kind":"language","source":"source.json","frames":16}],"sound":None}))
    return root/"job.json"

class LanguageWorkers(unittest.TestCase):
    @unittest.skipUnless(all(shutil.which(x) for x in ("node","gcc","g++","perl","tclsh","ffmpeg","ffprobe")),
                         "optional native runtimes not installed")
    def test_five_native_workers_make_one_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); out=p/"result.mp4"
            try:
                r=produce(job(p),out)
            except ValueError as exc:
                self.fail(str(exc))
            layers=r["shots"][0]["language_workers"]
            self.assertEqual([x["language"] for x in layers],LANGS)
            self.assertEqual(len({x["stroke_sha256"] for x in layers}),5)
            self.assertTrue(all(x["strokes"]>0 for x in layers))
            self.assertTrue(r["decode_verified"])
            self.assertEqual(r["frames"],16)
            self.assertGreater(out.stat().st_size,1800)

    def test_unknown_runtime_is_rejected_without_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            with self.assertRaisesRegex(ValueError,"unknown bundled language"):
                produce(job(p,["/tmp/command"]),p/"result.mp4")
            self.assertFalse((p/"result.mp4").exists())
