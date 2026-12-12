import {readFile} from 'node:fs/promises';
import {createContext, SourceTextModule} from 'node:vm';
const wrapper = await readFile(new URL('./vendor/physx-js-webidl.mjs', import.meta.url),'utf8');
const wasmBinary = await readFile(new URL('./vendor/physx-js-webidl.wasm', import.meta.url));
const host = createContext({window: {}, URL, TextDecoder, TextEncoder});
const module = new SourceTextModule(wrapper, {context:host});
await module.link(() => { throw Error('Unexpected dependency'); });
await module.evaluate();
const p = await module.namespace.default({wasmBinary,locateFile: () => 'file:///physx-js-webidl.wasm'});
const version = p.PHYSICS_VERSION;
const versionString = [24,16,8].map(n => (version >>> n) & 255).join('.');
if (versionString !== '5.12.0') throw Error('Unexpected PhysX engine');
const foundation = p.CreateFoundation(version, new p.PxDefaultAllocator(), new p.PxDefaultErrorCallback());
const scale = new p.PxTolerancesScale();
const core = p.CreatePhysics(version, foundation, scale);
const desc = new p.PxSceneDesc(scale);
desc.set_gravity(new p.PxVec3(0,-9.81,0));
desc.set_cpuDispatcher(p.DefaultCpuDispatcherCreate(0));
desc.set_filterShader(p.DefaultFilterShader());
const stage = core.createScene(desc);
const flags = new p.PxShapeFlags(p.PxShapeFlagEnum.eSIMULATION_SHAPE | p.PxShapeFlagEnum.eSCENE_QUERY_SHAPE);
const mat = core.createMaterial(0,0,.8);
const pose = (x,y) => {
  const t = new p.PxTransform(p.PxIDENTITYEnum.PxIdentity);
  t.set_p(new p.PxVec3(x,y,0));
  return t;
};
function attach(actor, geometry) {
  const shape = core.createShape(geometry,mat,true,flags);
  shape.setSimulationFilterData(new p.PxFilterData(1,1,0,0));
  if (!actor.attachShape(shape)) throw Error('Could not attach shape');
}
const floor = core.createRigidStatic(pose(0,-.5));
attach(floor, new p.PxBoxGeometry(30,.5,5));
stage.addActor(floor);
const bead = core.createRigidDynamic(pose(-3,3.5));
attach(bead, new p.PxSphereGeometry(.3));
bead.setLinearVelocity(new p.PxVec3(2,0,0));
stage.addActor(bead);
const points = [];
for (let step=0; step<=144; step++) {
  const v = bead.getGlobalPose().get_p();
  points.push([v.get_x(), v.get_y()]);
  if (step !== 144) {
    stage.simulate(1/60);
    if (!stage.fetchResults(true)) throw Error('Simulation did not complete');
  }
}
console.log(JSON.stringify({version:versionString,points}));
