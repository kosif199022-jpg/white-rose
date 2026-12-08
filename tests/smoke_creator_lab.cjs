const assert=require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm');
const src=fs.readFileSync('web/creator-lab.html','utf8');
const script=[...src.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
const json=script.find(m=>m[1].includes('application/json'))[2];
const code=script.find(m=>!m[1])[2];
const data=JSON.parse(json);
assert.equal(new Set(data.videos.map(v=>v.id)).size,30);
assert.equal(data.videos.filter(v=>v.review.includes("الوصف")||v.review.includes("وصف الفيديو")).length,7);
assert.equal(data.videos.flatMap(v=>v.resources).filter(r=>r.url.startsWith('https://docs.google.com/')).length,6);
function element(id,newTag){
 return {
   value:id==='mode'?'pro':id==='workflow'?'cinema':'',checked:false,children:[],fires:{},tag:newTag,
   append(el){this.children.push(el)},replaceChildren(){this.children=[]},
   addEventListener(evt,f){this.fires[evt]=f},click(){},
 };
}
const elems={};const doc={getElementById(id){return elems[id]??=(element(id))},createElement(t){return element(undefined,t)}};
doc.getElementById('data').textContent=json;
vm.runInNewContext(code,{document:doc});
assert.equal(elems.library.children.length,30);
elems.query.value="قابلية لا يوجد";elems.query.fires.input();assert.equal(elems.library.children.length,0);
elems.query.value="موشن";elems.query.fires.input();assert.ok(elems.library.children.length>0);
doc.getElementById('brief').value="مشهد سينمائي في Blender مع كاميرا";elems.make.fires.submit({preventDefault(){}});
const without=JSON.parse(elems.out.textContent);assert.equal(without.approved_rules.length,0);
elems.accept.checked=true;elems.make.fires.submit({preventDefault(){}});
const sample=JSON.parse(elems.out.textContent);assert.ok(sample.approved_rules.length>0);
assert.equal(sample.mode,'pro');assert.deepEqual(sample.deliveries,['render-3d']);
fs.writeFileSync(process.argv[2],elems.out.textContent);
console.log("Creator Lab checks passed");
