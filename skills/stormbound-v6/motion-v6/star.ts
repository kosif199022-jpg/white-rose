type Pose = {gap:number, drift:number, yaw:number, flash:number};
let poses:Pose[]=[];
for(let i=0;i<72;i++){
 const t=i/24,fall=Math.min(1,t/1.25),dt=Math.max(0,t-1.25);
 const bounce=(d:number,duration:number,height:number)=> d>=0&&d<duration?4*height*d*(duration-d)/(duration**2):0;
 const gap=330*(1-fall*fall)+bounce(dt,.50,57)+bounce(dt-.50,.25,13);
 poses.push({gap,drift:100*(1-fall)*Math.cos(t*4.5),yaw:Math.PI*(1-fall)**2*1.85+.18*Math.exp(-2.3*dt)*Math.sin(12*dt),flash:Math.exp(-((t-1.25)**2)/.012)+.36*Math.exp(-((t-1.75)**2)/.009)});
}
console.log(JSON.stringify(poses));
