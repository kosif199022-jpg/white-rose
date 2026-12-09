'use strict';
const k=Number(process.argv[2])%9;
for(let j=0;j<4;j++){
  const pts=[];
  for(let i=0;i<=24;i++){
    const a=.40+j*.59+i*.089;
    pts.push((91+k+Math.cos(a)*(33+j*9)).toFixed(3),(117+Math.sin(a)*(19+j*10)).toFixed(3));
  }
  const colors=['#e7a687','#ce8a8e','#ad7a96','#8e7099'];
  console.log([colors[j],1.45-j*.19,.29+j*.07,.61+j*.07,...pts].join(' '));
}
