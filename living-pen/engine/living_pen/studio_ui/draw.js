"use strict";
const $=id=>document.getElementById(id);
const token=document.querySelector('meta[name="living-pen-session"]').content;
const W=800,H=600;
const live=$("live"),ctx=live.getContext("2d");
let layers=[{name:"طبقة 1",blend:"normal",visible:true,ops:[]}],active=0;
let undone=[],history=[];            // history: [{layer, op}] in draw order
let current=null,busy=false,again=false,imageURL=null;

function message(text,error=false){$("status").textContent=text;$("status").classList.toggle("error",error);}
async function api(path,payload){
    const headers={"X-Living-Pen-Session":token};
    if(payload!==undefined)headers["Content-Type"]="application/json";
    const r=await fetch(path,{headers,method:payload===undefined?"GET":"POST",body:payload===undefined?undefined:JSON.stringify(payload),cache:"no-store"});
    if(!r.ok){const e=await r.json().catch(()=>({}));throw Error(e.error||"تعذّر الاتصال بالمحرك المحلي.");}
    return r;
}
function rgb(hex){return [1,3,5].map(i=>parseInt(hex.slice(i,i+2),16));}
function guideOp(){
    const g=$("guides").value;
    if(!g)return null;
    if(g==="perspective")return {op:"guides",kind:g,horizon:H*0.42,vanishing_points:[-W*0.25,W*1.25],rays:14};
    return {op:"guides",kind:g};
}
function documentJSON(){
    const doc={version:1,width:W,height:H,seed:1,layers:layers.map(l=>({name:l.name,blend:l.blend,visible:l.visible,ops:l.ops}))};
    if($("paper").value)doc.paper={preset:$("paper").value};
    const g=guideOp();
    if(g)doc.layers.push({name:"guides",ops:[g]});
    return doc;
}
async function refresh(){
    if(busy){again=true;return;}
    busy=true;
    try{
        const blob=await (await api("/api/pro/render",{document:documentJSON(),format:"png"})).blob();
        if(imageURL)URL.revokeObjectURL(imageURL);
        imageURL=URL.createObjectURL(blob);
        $("engine").src=imageURL;
        ctx.clearRect(0,0,W,H);
        message("الرسم من المحرك · "+history.length+" عملية");
    }catch(e){message(e.message,true);}
    finally{busy=false;if(again){again=false;refresh();}}
}
function renderLayers(){
    const ul=$("layers");ul.textContent="";
    layers.forEach((l,i)=>{
        const li=document.createElement("li");if(i===active)li.className="active";
        const name=document.createElement("button");name.className="name";name.textContent=l.name+" · "+l.ops.length;
        name.addEventListener("click",()=>{active=i;$("blend").value=l.blend;renderLayers();});
        const eye=document.createElement("button");eye.textContent=l.visible?"ظاهرة":"مخفية";eye.setAttribute("aria-pressed",String(l.visible));
        eye.addEventListener("click",()=>{l.visible=!l.visible;renderLayers();refresh();});
        li.append(name,eye);ul.append(li);
    });
}
function push(op){
    layers[active].ops.push(op);history.push({layer:active,op});undone=[];renderLayers();refresh();
}
function position(e){
    const r=live.getBoundingClientRect();
    return [Math.round((e.clientX-r.left)*W/r.width*10)/10,Math.round((e.clientY-r.top)*H/r.height*10)/10];
}
function baseOp(){
    const op={op:"stroke",brush:$("brush").value,color:rgb($("color").value),size:Number($("size").value)};
    if(Number($("opacity").value)<1)op.opacity=Number($("opacity").value);
    const s=$("symmetry").value;
    if(s){op.symmetry={mode:s,center:[W/2,H/2]};if(s==="radial"||s==="mandala")op.symmetry.count=Math.max(2,Math.min(32,Number($("count").value)||8));}
    return op;
}
live.addEventListener("pointerdown",e=>{
    if(e.button!==0)return;
    const p=position(e),tool=$("tool").value;
    if(tool==="fill"){push({op:"fill",at:p,color:rgb($("color").value),tolerance:40,gap:2});return;}
    live.setPointerCapture(e.pointerId);
    current={points:[p],pressure:[e.pressure||0.5],pen:e.pointerType==="pen"};
});
live.addEventListener("pointermove",e=>{
    if(!current)return;
    const list=e.getCoalescedEvents?e.getCoalescedEvents():[];
    const events=list.length?list:[e];
    for(const ev of events){
        const p=position(ev),last=current.points[current.points.length-1];
        if(Math.hypot(p[0]-last[0],p[1]-last[1])<1.5)continue;
        ctx.strokeStyle=$("color").value;ctx.lineCap="round";
        ctx.lineWidth=Math.max(1,Number($("size").value)*2*(current.pen?Math.max(0.15,ev.pressure):1));
        ctx.globalAlpha=0.6;ctx.beginPath();ctx.moveTo(last[0],last[1]);ctx.lineTo(p[0],p[1]);ctx.stroke();
        current.points.push(p);current.pressure.push(ev.pressure||0.5);
    }
});
function finish(){
    if(!current)return;
    const c=current;current=null;
    if(c.points.length>4000){const k=Math.ceil(c.points.length/4000);c.points=c.points.filter((_,i)=>i%k===0);c.pressure=c.pressure.filter((_,i)=>i%k===0);}
    if($("tool").value==="wash"){
        push({op:"wash",points:c.points.length>1?c.points:[c.points[0],[c.points[0][0]+1,c.points[0][1]]],radius:Math.max(4,Number($("size").value)*3),pigment:$("pigment").value,amount:0.5,steps:40});
        return;
    }
    const op=baseOp();op.points=c.points;
    if($("snap").checked&&c.points.length>2)op.snap_shape=true;
    else if(c.pen&&c.points.length>1)op.pressure=c.pressure.map(v=>Math.round(Math.min(1,Math.max(0.05,v))*100)/100);
    else{op.simulate_pressure=true;const s=Number($("stabilize").value);if(s>0)op.stabilize=s;}
    push(op);
}
live.addEventListener("pointerup",finish);
live.addEventListener("pointercancel",finish);
function undo(){
    const h=history.pop();if(!h)return;
    const ops=layers[h.layer].ops,i=ops.lastIndexOf(h.op);if(i>=0)ops.splice(i,1);
    undone.push(h);renderLayers();refresh();
}
function redo(){
    const h=undone.pop();if(!h)return;
    layers[h.layer].ops.push(h.op);history.push(h);renderLayers();refresh();
}
$("undo").addEventListener("click",undo);
$("redo").addEventListener("click",redo);
document.addEventListener("keydown",e=>{
    if(!(e.ctrlKey||e.metaKey)||e.target.matches("input[type=search]"))return;
    const k=e.key.toLowerCase();
    if(k==="z"&&!e.shiftKey){e.preventDefault();undo();}
    else if(k==="y"||(k==="z"&&e.shiftKey)){e.preventDefault();redo();}
});
$("clear").addEventListener("click",()=>{
    const removed=layers[active].ops;if(!removed.length)return;
    layers[active].ops=[];history=history.filter(h=>h.layer!==active);undone=[];renderLayers();refresh();
});
$("add-layer").addEventListener("click",()=>{
    if(layers.length>=12){message("الحد الأقصى ١٢ طبقة.",true);return;}
    layers.push({name:"طبقة "+(layers.length+1),blend:"normal",visible:true,ops:[]});active=layers.length-1;$("blend").value="normal";renderLayers();
});
$("blend").addEventListener("change",()=>{layers[active].blend=$("blend").value;refresh();});
for(const id of ["paper","guides"])$(id).addEventListener("change",refresh);
for(const id of ["size","opacity","stabilize"])$(id).addEventListener("input",()=>{$(id+"-out").textContent=$(id).value;});
function download(blob,name){
    const href=URL.createObjectURL(blob),a=document.createElement("a");
    a.href=href;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(href),1500);
}
for(const b of document.querySelectorAll("[data-export]"))b.addEventListener("click",async()=>{
    try{download(await (await api("/api/pro/render",{document:documentJSON(),format:b.dataset.export})).blob(),"living-pen-drawing."+b.dataset.export);}
    catch(e){message(e.message,true);}
});
$("save").addEventListener("click",()=>download(new Blob([JSON.stringify(documentJSON(),null,1)+"\n"],{type:"application/json"}),"living-pen-drawing.json"));
$("open").addEventListener("click",()=>$("file").click());
$("file").addEventListener("change",async e=>{
    const f=e.target.files[0];e.target.value="";if(!f)return;
    try{
        if(f.size>900000)throw Error("ملف المشروع أكبر من ٩٠٠ كيلوبايت.");
        const d=JSON.parse((await f.text()).replace(/^﻿/,""));
        if(d.width!==W||d.height!==H||!Array.isArray(d.layers))throw Error("المشروع لازم يكون "+W+"×"+H+" وفيه طبقات.");
        layers=d.layers.filter(l=>l.name!=="guides").map((l,i)=>({name:String(l.name||"طبقة "+(i+1)),blend:l.blend||"normal",visible:l.visible!==false,ops:Array.isArray(l.ops)?l.ops:[]}));
        if(!layers.length)layers=[{name:"طبقة 1",blend:"normal",visible:true,ops:[]}];
        active=layers.length-1;history=[];undone=[];
        layers.forEach((l,i)=>l.ops.forEach(op=>history.push({layer:i,op})));
        $("paper").value=d.paper&&d.paper.preset||"";renderLayers();refresh();
    }catch(err){message(err.message,true);}
});
$("ask").addEventListener("submit",async e=>{
    e.preventDefault();
    const q=$("query").value.trim(),ol=$("rules");if(!q)return;
    ol.textContent="";
    try{
        const res=await (await api("/api/pro/advise",{query:q,k:6})).json();
        if(!res.rules.length){const li=document.createElement("li");li.textContent=res.indexed?"مفيش قاعدة مطابقة.":"دروس الكتب مش موجودة على الجهاز (مجلد teach).";ol.append(li);return;}
        for(const r of res.rules){
            const li=document.createElement("li"),t=document.createElement("strong"),s=document.createElement("small"),p=document.createElement("p");
            t.textContent=r.title;s.textContent=r.file+" · "+r.number;p.textContent=r.body;li.append(t,p,s);ol.append(li);
        }
    }catch(err){message(err.message,true);}
});
(async()=>{
    try{
        const info=await (await api("/api/pro/brushes")).json();
        for(const name of Object.keys(info.brushes)){
            if(name==="smudge")continue;
            const o=document.createElement("option");o.value=name;o.textContent=name.replace(/_/g," ");$("brush").append(o);
        }
        $("brush").value="ink_pen";
        $("brush").addEventListener("change",()=>{const b=info.brushes[$("brush").value];$("size").value=b.radius;$("size-out").textContent=b.radius;});
        renderLayers();await refresh();message("ارسم على اللوحة. الرسم النهائي بيطلع من المحرك بعد كل ضربة.");
    }catch(e){message(e.message,true);}
})();
