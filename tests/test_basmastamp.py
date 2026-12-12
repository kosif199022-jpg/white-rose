import copy, hashlib, json, unittest

from white_rose import basmastamp as m

def bundle(**over):
    d={"board":{"name":"basmastamp-demo"},
       "licence":"contract-only",
       "asset":{"id":"reel1","hash":"asset-hash"},
       "chain":[
         {"id":"src","parent_id":"","hash":"src-hash"},
         {"id":"reel1","parent_id":"src",
          "hash":"asset-hash"}],
       "stamp":{"id":"@elkosif",
                "box":[0.05,0.05,0.2,0.05],
                "hash":m.basmastamp_stamp_hash(
                    "asset-hash","@elkosif")},
       "metadata":{"title":"دعاء الصباح",
                   "owner":"@elkosif",
                   "language":"ar"},
       "probes":[{"asset_id":"reel1",
                  "expect_depth":1},
                 {"asset_id":"src",
                  "expect_depth":0}]}
    d.update(over); return d

def rendered(d):
    d=copy.deepcopy(d)
    d["rendered"]=m.basmastamp_compile(
        d["asset"],chain=d["chain"],
        stamp=d["stamp"],metadata=d["metadata"],
        probes=d["probes"])
    d["status"]="completed"; return d

class BasmaStamp(unittest.TestCase):
    def test_good_ready(self):
        r=m.basmastamp_report(
            m.basmastamp_plan(rendered(bundle())))
        self.assertTrue(r["ok"],r["findings"])
        self.assertTrue(r["basmastamp_ready"])
        self.assertEqual(r["facts"]["max_depth"],1)
    def test_caption_zone_and_hash(self):
        d=bundle()
        d["stamp"]={"id":"@elkosif",
                    "box":[0.05,0.85,0.2,0.05],
                    "hash":"wrong"}
        r=m.basmastamp_report(
            m.basmastamp_plan(rendered(d)))
        codes={f["code"] for f in r["findings"]}
        self.assertIn("basmastamp-stamp",codes)
        self.assertIn("basmastamp-derivation",codes)
    def test_cycle_blocks(self):
        d=bundle(chain=[
            {"id":"a","parent_id":"b","hash":"ha"},
            {"id":"b","parent_id":"a","hash":"hb"},
            {"id":"reel1","parent_id":"a",
             "hash":"asset-hash"}])
        st=m.basmastamp_compile(
            d["asset"],chain=d["chain"],
            stamp=d["stamp"],
            metadata=d["metadata"])["stats"]
        self.assertTrue(st["cycles"])
        self.assertFalse(st["ship_ready"])
    def test_deep_chain_warning(self):
        chain=[{"id":"n0","parent_id":"",
                "hash":"h0"}]
        for i in range(1,6):
            chain.append({"id":"n%d"%i,
                          "parent_id":"n%d"%(i-1),
                          "hash":"h%d"%i})
        chain.append({"id":"reel1","parent_id":"n5",
                      "hash":"asset-hash"})
        d=bundle(chain=chain,probes=[
            {"asset_id":"reel1","expect_depth":6}])
        r=m.basmastamp_report(
            m.basmastamp_plan(rendered(d)))
        self.assertIn("basmastamp-deep-chain",
                      {f["code"]
                       for f in r["findings"]})
    def test_at_and_exports(self):
        d=bundle()
        st=m.basmastamp_at(
            d["asset"],"reel1",chain=d["chain"],
            stamp=d["stamp"],metadata=d["metadata"])
        self.assertEqual(st["depth"],1)
        with self.assertRaises(ValueError):
            m.basmastamp_at(d["asset"],"nope",
                            chain=d["chain"])
        self.assertIn("@elkosif",
                      m.basmastamp_svg_text(
                          d["asset"],chain=d["chain"],
                          stamp=d["stamp"],
                          metadata=d["metadata"]))
        self.assertIn("reel1,src,asset-hash,1",
                      m.basmastamp_export_csv_text(
                          d["asset"],chain=d["chain"],
                          stamp=d["stamp"],
                          metadata=d["metadata"]))
    def test_handler_and_coverage(self):
        r=m.HANDLERS["media.basma_stamp"](bundle())
        self.assertTrue(r["basmastamp_ready"])
        self.assertEqual(
            len(m.basmastamp_coverage()
                ["guarantees"]),7)
if __name__=="__main__":
    unittest.main()
