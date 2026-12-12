import copy, hashlib, json, unittest

from white_rose import renderfleet as m

def bundle(**over):
    d={"board":{"name":"renderfleet-demo"},
       "licence":"contract-only","total_frames":240,
       "shards":[{"id":"a","start":0,"end":120},
                 {"id":"b","start":120,"end":240}],
       "workers":[
         {"id":"w1","capacity":150,
          "heartbeat_age_s":5,
          "heartbeat_limit_s":60},
         {"id":"w2","capacity":150,
          "heartbeat_age_s":10,
          "heartbeat_limit_s":60}],
       "assignments":{"a":"w1","b":"w2"},
       "leases":[
         {"id":"l1","shard_id":"a","worker_id":"w1",
          "expires_in_s":300,"attempts":1},
         {"id":"l2","shard_id":"b","worker_id":"w2",
          "expires_in_s":300,"attempts":2}],
       "completed":[{"shard_id":"a","hash":"ha"},
                    {"shard_id":"b","hash":"hb"}],
       "retry_budget":3,
       "probes":[{"frame":10,"expect_shard":"a",
                  "expect_worker":"w1"},
                 {"frame":200,"expect_shard":"b",
                  "expect_worker":"w2"}]}
    d.update(over); return d

def rendered(d):
    d=copy.deepcopy(d)
    d["rendered"]=m.renderfleet_compile(
        d["total_frames"],d["shards"],
        workers=d["workers"],
        assignments=d["assignments"],
        leases=d["leases"],completed=d["completed"],
        retry_budget=d["retry_budget"],
        probes=d["probes"])
    d["status"]="completed"; return d

class RenderFleet(unittest.TestCase):
    def test_good_ready(self):
        r=m.renderfleet_report(
            m.renderfleet_plan(rendered(bundle())))
        self.assertTrue(r["ok"],r["findings"])
        self.assertTrue(r["renderfleet_ready"])
        self.assertEqual(
            r["facts"]["completion_share"],1.0)
    def test_dead_worker_blocks(self):
        d=bundle(); d["workers"][0][
            "heartbeat_age_s"]=999
        r=m.renderfleet_report(
            m.renderfleet_plan(rendered(d)))
        codes={f["code"] for f in r["findings"]}
        self.assertIn("renderfleet-workers",codes)
        self.assertIn("renderfleet-assignment",codes)
    def test_assign_balanced(self):
        out=m.renderfleet_assign(
            [{"id":"a","start":0,"end":200},
             {"id":"b","start":200,"end":240}],
            [{"id":"w1","capacity":240},
             {"id":"w2","capacity":240}])
        self.assertNotEqual(out["a"],out["b"])
    def test_imbalance_warning(self):
        d=bundle(shards=[{"id":"a","start":0,
                          "end":200},
                         {"id":"b","start":200,
                          "end":240}],
                 assignments={"a":"w1","b":"w2"})
        d["workers"][0]["capacity"]=240
        d["workers"][1]["capacity"]=240
        r=m.renderfleet_report(
            m.renderfleet_plan(rendered(d)))
        self.assertIn("renderfleet-imbalance",
                      {f["code"]
                       for f in r["findings"]})
    def test_at_and_exports(self):
        d=bundle()
        st=m.renderfleet_at(
            d["total_frames"],d["shards"],200,
            workers=d["workers"],
            assignments=d["assignments"])
        self.assertEqual((st["shard"],st["worker"]),
                         ("b","w2"))
        with self.assertRaises(ValueError):
            m.renderfleet_at(240,d["shards"],240)
        self.assertIn("a,0,120,w1",
            m.renderfleet_export_csv_text(
                240,d["shards"],workers=d["workers"],
                assignments=d["assignments"]))
        self.assertIn("w1",m.renderfleet_svg_text(
            240,d["shards"],workers=d["workers"],
            assignments=d["assignments"]))
    def test_handler_and_coverage(self):
        r=m.HANDLERS["render.fleet"](bundle())
        self.assertTrue(r["renderfleet_ready"])
        self.assertEqual(
            len(m.renderfleet_coverage()
                ["guarantees"]),7)
if __name__=="__main__":
    unittest.main()
