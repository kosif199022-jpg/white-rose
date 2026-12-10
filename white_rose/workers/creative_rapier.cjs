"use strict";

// One bounded native scene. No script text or module URL comes from the brief.
async function main() {
  const [modulePath,rawFrame]=process.argv.slice(2);
  const target=Number(rawFrame);
  if (!Number.isInteger(target)||target<12||target>35) throw Error("invalid contact frame");
  const rapier=require(modulePath);
  await rapier.init();
  const steps=10, dt=1/240, maxFrame=47;
  const cameraFloor=288, ppm=100, radius=.09, height=.69, gravity=6.4;
  function simulate(launch) {
    const world=new rapier.World({x:0,y:-gravity,z:0});
    const queue=new rapier.EventQueue(true);
    try {
      world.timestep=dt;
      const body=world.createRigidBody(rapier.RigidBodyDesc.dynamic()
        .setTranslation(0,height,0).setLinvel(0,launch,0)
        .setCcdEnabled(true).setCanSleep(false));
      const ground=world.createCollider(rapier.ColliderDesc.cuboid(2,.05,2)
        .setTranslation(0,-.05,0).setRestitution(.46)
        .setActiveEvents(rapier.ActiveEvents.COLLISION_EVENTS));
      const ball=world.createCollider(rapier.ColliderDesc.ball(radius)
        .setRestitution(.46).setActiveEvents(rapier.ActiveEvents.COLLISION_EVENTS),body);
      const y=[cameraFloor-height*ppm], contacts=[];
      for (let f=1;f<=maxFrame;f++) {
        for (let i=0;i<steps;i++) {
          world.step(queue);
          queue.drainCollisionEvents((a,b,begins)=>{
            if (begins&&((a===ground.handle&&b===ball.handle)||(b===ground.handle&&a===ball.handle))) {
              if (!contacts.length||contacts.at(-1)!==f) contacts.push(f);
            }
          });
        }
        y.push(cameraFloor-body.translation().y*ppm);
      }
      return {y,contacts};
    } finally {
      queue.free();
      world.free();
    }
  }
  // Vary the initial conditions; the engine's actual contact still decides
  // the event, and no recorded time or position is moved after simulation.
  let lo=-28, hi=8, result;
  for (let i=0;i<22;i++) {
    const speed=(lo+hi)/2;
    result=simulate(speed);
    const first=result.contacts[0]??Infinity;
    if (first===target) break;
    if (first<target) lo=speed;
    else hi=speed;
  }
  if (!result||result.contacts[0]!==target) throw Error("could not meet contact clock");
  console.log(JSON.stringify({version:rapier.version(),substeps_per_frame:steps,...result}));
}
main().catch(error=>{console.error(error.message);process.exitCode=2;});
