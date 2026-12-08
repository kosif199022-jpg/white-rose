import json
from pathlib import Path
from white_rose.core import execute, HANDLERS
def run(cap,data):return execute(cap,data)["result"]
d=json.loads(Path("examples/rig-step.json").read_text())
rig=d["rig"]|{"frames":d["frames"]}
r=run("rig.solve_sequence",rig)
q=run("rig.contact_qa",{"frames":r["frames"]})
assert q["pass"] and q["evaluated_contact_frames"]=={"leftLeg":32,"rightLeg":29}
assert {len(f["limbs"]) for f in r["frames"]}=={4}
rig["limbs"][0]["locks"][0]["xy"]=[-300,176]
b=run("rig.solve_sequence",rig)
assert b["contact_warnings"] and not run("rig.contact_qa",{"frames":b["frames"]})["pass"]
k=run("motion.track",{"frames":5,"keys":[{"frame":0,"xy":[0,0],"ease":"hold"},{"frame":4,"xy":[8,2]}]})
assert k["samples"]==[[0,0]]*4+[[8,2]]
assert {r["id"] for r in json.loads(Path("docs/capabilities.v0.5.json").read_text())} <= set(HANDLERS)
print("5 rig smoke checks passed")
