"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { createRequire } = require("node:module");
const profile = process.argv[2];
const pinned = {
  "@react-three/rapier": "2.2.0",
  "@react-three/fiber": "9.8.2",
  "@react-three/test-renderer": "9.1.1",
  "@dimforge/rapier3d-compat": "0.19.2",
  react: "19.2.0",
  "react-dom": "19.2.0",
  three: "0.181.1",
};
for (const [name, version] of Object.entries(pinned)) {
  const meta = JSON.parse(fs.readFileSync(path.join(profile, "node_modules", name, "package.json"), "utf8"));
  if (meta.version !== version) throw new Error("unexpected profile version: " + name);
}
const req = createRequire(path.join(profile, "runtime.cjs"));
const React = req("react");
const { Physics, RigidBody, CuboidCollider, useRapier } = req("@react-three/rapier");
const { create } = req("@react-three/test-renderer");
const h = React.createElement;
const stepCount = 121;
let prepare;
const ready = new Promise((resolve) => { prepare = resolve; });
const shape = React.createRef();
function Observe() {
  const { step, rapier } = useRapier();
  React.useEffect(() => { prepare({ step, rapier }); }, [step, rapier]);
  return null;
}
function World() {
  return h(React.Suspense, { fallback: null },
    h(Physics, { gravity: [0, -9.81, 0], paused: true, colliders: false, timeStep: 1/60 },
      h(RigidBody, { type:"fixed", position:[0,-0.125,0] },
        h(CuboidCollider, { args:[5,0.125,5], restitution:0.3 })),
      h(RigidBody, { ref: shape, position:[0,3,0], canSleep:false, enabledRotations:[false,false,false] },
        h(CuboidCollider, { args:[0.25,0.25,0.25], restitution:0.3 })),
      h(Observe)));
}
async function main() {
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;
  const renderer = await create(h(World));
  let timeout;
  try {
    const { step, rapier } = await Promise.race([ready, new Promise((_, reject) => {
      timeout=setTimeout(() => reject(new Error("Rapier React physics context unavailable")),12000);
    })]);
    const poses=[];
    for (let i=0; i<stepCount; i++) {
      const {x,y,z}=shape.current.translation();
      poses.push([x,y,z]);
      if (i+1 < stepCount) step(1/60);
    }
    console.log(JSON.stringify({schema:"living-pen.rapier-native.v1",backend:"react-three-rapier",version:pinned["@react-three/rapier"],rapier:rapier.version(),fps:60,poses}));
  } finally {
    clearTimeout(timeout);
    await renderer.unmount();
  }
}
main().catch(error => { console.error(error.message); process.exitCode=1; });
