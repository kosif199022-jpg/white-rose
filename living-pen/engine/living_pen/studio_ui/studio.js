"use strict";
const $=id=>document.getElementById(id);
const token=document.querySelector('meta[name="living-pen-session"]').content;
const buttons=[...document.querySelectorAll("[data-export]")];
let inflight=false,ready=false,formats=[],imageURL;

function message(text,error=false){
    $("status").textContent=text;
    $("status").classList.toggle("error",error);
}
async function api(path,payload){
    const headers={"X-Living-Pen-Session":token};
    if(payload!==undefined) headers["Content-Type"]="application/json";
    const response=await fetch(path,{headers,method:payload===undefined?"GET":"POST",body:payload===undefined?undefined:JSON.stringify(payload),cache:"no-store"});
    if(!response.ok) {
        const error=await response.json().catch(()=>({}));
        throw Error(error.error||"تعذّر الاتصال بالمحرك المحلي.");
    }
    return response;
}
function available() {
    $("render").disabled=inflight||!ready;
    $("paper").disabled=inflight||!ready;
    for(const b of buttons) b.disabled=inflight||!ready||!formats.includes(b.dataset.export);
}
function download(blob,name) {
    const href=URL.createObjectURL(blob);
    const a=document.createElement("a");
    a.href=href;a.download=name;
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(href),1500);
}
function setScene(s) {
    $("scene").value=JSON.stringify(s,null,2);
    $("frame").value="0";
    $("frame").max=String(Math.max(0,(s.frames||1)-1));
    $("paper").value=s.paper||"";
}
function scene() {
    const value=JSON.parse($("scene").value);
    if(!value||typeof value!=="object"||Array.isArray(value)) throw Error("المشهد لازم يكون JSON صالح.");
    return value;
}
async function output(format, preview=false) {
    if(inflight) return;
    let s,frame;
    try { s=scene();frame=Number($("frame").value); }
    catch(e){message("راجع JSON المشهد: "+e.message,true);return;}
    inflight=true;available();message("جاري التصيير بالمحرك…");
    try{
        const blob=await (await api("/api/render",{scene:s,frame,format})).blob();
        if(preview){
            const previous=imageURL;
            imageURL=URL.createObjectURL(blob);
            $("image").src=imageURL;$("image").hidden=false;$("empty").hidden=true;
            if(previous) URL.revokeObjectURL(previous);
            message("المعاينة جاهزة.");
        } else{
            download(blob,"living-pen."+format);message("تم تجهيز ملف "+format.toUpperCase()+" للتنزيل.");
        }
    }catch(e){message("تعذّر التصيير: "+e.message,true);}
    finally{inflight=false;available();}
}
async function openSample(style=""){
    try {setScene(await (await api("/api/sample"+(style==="wash"?"?style=wash":""))).json());message("تم فتح مثال جاهز للتعديل.");}
    catch(e){message(e.message,true);}
}
$("sample").addEventListener("click",()=>openSample());
$("paper-example").addEventListener("click",async()=>{await openSample("wash");$("frame").value=$("frame").max;await output("png",true);});
$("paper").addEventListener("change",async()=>{
    try{
        const s=scene(), profile=$("paper").value;
        if(profile)s.paper=profile;else delete s.paper;
        $("scene").value=JSON.stringify(s,null,2);
        await output("png",true);
    }catch(e){message("راجع JSON المشهد: "+e.message,true);}
});
$("render").addEventListener("click",()=>output("png",true));
$("load").addEventListener("click",()=>$("file").click());
$("file").addEventListener("change",async e=>{
    const f=e.target.files[0];e.target.value="";
    if(!f)return;
    try {
        if(f.size>1000000)throw Error("ملف المشروع أكبر من ١ ميجابايت.");
        setScene(JSON.parse((await f.text()).replace(/^\uFEFF/,"")));
        message("تم فتح المشروع محليًا.");
    }catch(err){message(err.message,true);}
});
$("save").addEventListener("click",()=>{
    try {download(new Blob([JSON.stringify(scene(),null,2)+"\n"],{type:"application/json"}),"living-pen-project.json");}
    catch(e){message(e.message,true);}
});
for(const b of buttons)b.addEventListener("click",()=>output(b.dataset.export));
available();
(async()=>{
    try{
        const runtime=await (await api("/api/status")).json();
        formats=runtime.formats;
        $("runtime").textContent=formats.includes("mp4")?"المحرك جاهز":"المحرك جاهز · MP4 يحتاج FFmpeg";
        ready=true;available();await openSample();await output("png",true);
    }catch(e){$("runtime").textContent="المحرك غير متاح";message(e.message,true);}
})();
