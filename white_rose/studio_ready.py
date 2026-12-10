"""Dependency-aware White Rose modes. No installs, external accounts or remote commands."""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path
import platform
import shutil
import sys
import subprocess
import tempfile
from .core import plan
from .knowledge import tokens, retrieve

DATA=Path(__file__).resolve().parent.parent/"docs"
MOBILE={"brief","prompt","storyboard","preview-svg","cue-plan"}
RECIPES={
 "brief": (),
 "prompt": (),
 "storyboard": (),
 "preview-svg": (),
 "cue-plan": (),
 "render-2d-mp4": ("python","ffmpeg"),
 "render-3d": ("blender","ffmpeg"),
 "render-max": ("3dsmax","ffmpeg"),
 "render-max-aps": ("3dsmax-aps","ffmpeg"),
 "render-houdini": ("houdini-karma","ffmpeg"),
 "render-unreal": ("unreal-mrq","ffmpeg"),
 "render-maya": ("maya","ffmpeg"),
 "render-c4d": ("cinema4d","ffmpeg"),
 "composite-node": ("natron",),
 "motion-web": ("node","browser-engine","ffmpeg"),
 "math-animation": ("python","manim","ffmpeg"),
 "physics-3d": ("node","rapier"),
 "audio-analysis": ("python","librosa"),
 "arabic-burn-in": ("ffmpeg","arabic-font","arabic-shaping"),
 "blend-handoff": ("blender",),
 "model-video": ("model-video",),
 "model-image": ("model-image",),
 "anime-2d": ("opentoonz",),
 "paint-layers": ("krita",),
 "pixel-animation": ("python","pyxel"),
 "remote-worker": ("remote-worker",),
}
ALIASES={
 "storyboard":"ستوري بورد لوحة مشاهد storyboard",
 "preview-svg":"معاينة sketch رسم رسمة svg",
 "cue-plan":"ترجمة كلمات توقيت خط",
 "render-2d-mp4":"فيديو ريل مونتاج mp4",
 "render-3d":"blender 3d ثلاثي ثلاثية سينمائي مجسم",
 "render-max":"3dsmax 3dmax ماكس",
 "render-max-aps":"aps",
 "render-houdini":"houdini هوديني karma",
 "render-unreal":"unreal انريل انريال",
 "render-maya":"maya مايا",
 "render-c4d":"cinema4d c4d",
 "composite-node":"natron ناترون",
 "motion-web":"remotion html متصفح canvas",
 "math-animation":"manim معادلة رياضيات",
 "physics-3d":"فيزياء ارتداد rapier",
 "audio-analysis":"إيقاع ايقاع bpm librosa",
 "arabic-burn-in":"حرق كبشن burnin",
 "blend-handoff":"blend",
 "model-video":"seedance runway",
 "model-image":"comfyui firefly dalle",
 "anime-2d":"opentoonz انيمي انمي",
 "paint-layers":"krita كريتا لوحات",
 "pixel-animation":"pyxel بكسل بيكسل pixel",
 "remote-worker":"ريموت",
}
# Explicit checks only. No imports of third-party packages or execution of binaries.
TOOLS={
 "python": dict(kind="runtime",role="النواة والحسابات",upstream="https://www.python.org/downloads/",cmd=["python","python3"]),
 "ffmpeg": dict(kind="program",role="ترميز الفيديو والمونتاج والتحقق من الوسائط",upstream="https://ffmpeg.org/download.html",all_cmd=["ffmpeg","ffprobe"]),
 "blender": dict(kind="program",role="كاميرا وإضاءة ورندر 3D وتحرير .blend",upstream="https://www.blender.org/download/",cmd=["blender"]),
 "3dsmax": dict(kind="program_with_license",role="نمذجة وتحريك 3D ورندر ملفات Max",
                upstream="https://www.autodesk.com/products/3ds-max/overview",
                platform_required="Windows",cmd=["3dsmaxcmd.exe","3dsmaxbatch.exe"],
                dependencies=["Windows version supported by the chosen 3ds Max release","valid Autodesk license for the host","compatible render engine, plugins, paths and GPU if needed"]),
 "3dsmax-aps": dict(kind="optional_cloud_service",role="تشغيل محرك 3ds Max عبر Autodesk Automation API",
                 upstream="https://aps.autodesk.com/en/docs/design-automation/v3/overview",
                 dependencies=["Autodesk Platform Services app and permissions","approved costs and asset transfer",
                               "compatible engine/script/renderer/plugin validated in APS",
                               "cloud work-item submission and status polling are not implemented"]),
 "houdini-karma": dict(kind="pro_app_and_renderer",role="محاكاة إجرائية وUSD ومؤثرات؛ Karma/husk",
                upstream="https://www.sidefx.com/docs/houdini/ref/utils/husk.html",cmd=["husk","husk.exe"],
                dependencies=["compatible Houdini installation","appropriate license","verification of chosen renderer and output format"]),
 "unreal-mrq": dict(kind="project_and_engine",role="إخراج سينمائي وألعاب في بيئة آنية؛ Movie Render Queue",
                upstream="https://dev.epicgames.com/documentation/en-us/unreal-engine/movie-render-pipeline-in-unreal-engine",
                cmd=["UnrealEditor","UnrealEditor.exe"],dependencies=["matching Unreal project","enabled render pipeline","suitable GPU and scene assets"]),
 "maya": dict(kind="program_with_license",role="نمذجة وربط وهيكل وتحريك شخصيات وحفظ مشاهد",
                upstream="https://www.autodesk.com/products/maya/overview",cmd=["maya","maya.exe","mayabatch","mayabatch.exe"],
                dependencies=["supported OS and licensed application","renderer/plugins of the project"]),
 "cinema4d": dict(kind="program_with_license",role="موشن جرافيك ثلاثي الأبعاد وأدوات MoGraph",
                upstream="https://www.maxon.net/en/cinema-4d",
                dependencies=["supported OS","Maxon license","approved render engine","test project"]),
 "natron": dict(kind="program",role="تركيب اللقطات والأقنعة والمؤثرات بعُقد",
                upstream="https://natrongithub.github.io/",cmd=["Natron","natron","NatronRenderer"],
                dependencies=["compatible OpenFX tools when needed","qualify export on the host"]),
 "node": dict(kind="runtime",role="JS/TS وأدوات الرسم في المتصفح",upstream="https://nodejs.org/",all_cmd=["node","npm"]),
 "browser-engine": dict(kind="program_or_project_package",role="تصيير Canvas وHTML على الكمبيوتر",upstream="https://playwright.dev/",cmd=["chromium","chromium-browser","google-chrome","msedge"],conditional="Chromium داخل بيئة Playwright قد يحتاج فحص المشروع نفسه"),
 "gimp": dict(kind="program",role="فتح طبقات ORA وتعديلها",upstream="https://www.gimp.org/downloads/",cmd=["gimp","gimp-console"]),
 "inkscape": dict(kind="program",role="مراجعة وتعديل SVG",upstream="https://inkscape.org/",cmd=["inkscape"]),
 "manim": dict(kind="isolated_package",role="تحريك الرياضيات والشرح",upstream="https://www.manim.community/",module="manim",dependencies=["Python","Cairo/Pango and text/font support as needed","MIT licence; optional, permission-gated heavy install"]),
 "librosa": dict(kind="isolated_package",role="قراءة الموسيقى واستخراج الإيقاع",upstream="https://librosa.org/",module="librosa",dependencies=["Python","NumPy","ISC licence; optional separate venv, core never imports it"]),
 "pyxel": dict(kind="isolated_package",role="Pixel Art وتحريك بالبكسل",upstream="https://github.com/kitao/pyxel",module="pyxel",dependencies=["Python","display or verified headless profile"]),
 "siv3d": dict(kind="sdk",role="رسم تفاعلي 2D/3D",upstream="https://github.com/Siv3D/OpenSiv3D",dependencies=["C++ toolchain","matching graphics backend"]),
 "nadesiko": dict(kind="project_package",role="رسم بالكود الياباني",upstream="https://github.com/kujirahand/nadesiko3",dependencies=["Node.js","explicit package profile"]),
 "tonyu": dict(kind="project_package",role="محرك حركة ورسم ياباني",upstream="https://github.com/hoge1e3/tonyu2-compiler",dependencies=["Node.js","matching compiler and runner"]),
 "rapier": dict(kind="project_package",role="فيزياء، تلامس وارتداد",upstream="https://rapier.rs/",dependencies=["Node.js or Rust","pinned WebAssembly/native package","MIT wrapper / Apache-2.0 engine; optional external"]),
 "remotion": dict(kind="project_package",role="موشن جرافيك بواجهات React",upstream="https://www.remotion.dev/",dependencies=["Node.js","compatible browser","separate licence: free individuals/teams<=3/non-profits, company licence may apply above; never embedded"]),
 "godot": dict(kind="program",role="مشاهد وألعاب ورسوم تفاعلية",upstream="https://godotengine.org/",cmd=["godot","godot4","godot-mono"]),
 "arabic-font": dict(kind="licensed_asset",role="خط عربي مرخص ومثبت ومجرب",dependencies=["مراجعة الترخيص وملف الخط المعتمد"]),
 "arabic-shaping": dict(kind="host_render_check",role="اختبار تشكيل RTL في برنامج التصدير نفسه",upstream="https://harfbuzz.github.io/",dependencies=["Arabic fixture that checks connected letters and RTL order"]),
 "model-image": dict(kind="optional_service_or_local_model",role="توليد صورة مرجعية أو خلفية أصلية",
                      dependencies=["approved tool and model license","cloud permissions or compatible local runtime and capacity","cost approval when applicable"]),
 "opentoonz": dict(kind="program",role="رسم وتحريك ثنائي الأبعاد بأسلوب الأنيمي",upstream="https://opentoonz.github.io/e/",cmd=["opentoonz","OpenToonz"]),
 "krita": dict(kind="program",role="رسم وطبقات وفرش وتحريك إطارات",upstream="https://krita.org/",cmd=["krita"]),
 "animeeffects": dict(kind="optional_program",role="تحريك 2D عبر مفاتيح وتشويه الطبقات",dependencies=["supported build","compatible assets and export smoke test"]),
 "comfyui": dict(kind="optional_local_model_host",role="وصفات توليد صور محلية على نماذج مرخصة",upstream="https://github.com/Comfy-Org/ComfyUI",
                 dependencies=["Python","supported accelerator or suitable CPU route","approved model weights","available model-specific memory"]),
 "model-video": dict(kind="optional_service",role="توليد فيديو بالنموذج عند الحاجة وبإذن",dependencies=["verified account","permissions","per-task budget approval"]),
 "remote-worker": dict(kind="planned_connection",role="تشغيل فعلي عن بعد من واجهة الموبايل",dependencies=["paired runtime","approved per-project folder","status/results contract"]),
 "lemo-opuscar": dict(kind="optional_connection",role="أنماط أفلام بالكود للوكلاء",upstream="https://github.com/lemomo-ai/lemo-opuscar",dependencies=["mixed licence: code MIT, guides/prompts CC BY-NC 4.0 own-film only, demo films CC BY 4.0; prompts never copied into White Rose"]),
 "pixelfx": dict(kind="optional_connection",role="تأثيرات بكسل آرت بالكود",upstream="https://github.com/patch-gg/pixelfx",dependencies=["MIT; Patch Pixel font excluded, never included"]),
 "video-shotcraft": dict(kind="optional_connection",role="بطاقات وصفات لقطات برومو",upstream="https://github.com/Vincentwei1021/video-shotcraft",dependencies=["Apache-2.0 code/docs; Remotion separate licence, external only"]),
 "blender-mcp": dict(kind="optional_connection",role="جسر اختياري لإرسال الأعمال لنسخة Blender محددة",upstream="https://github.com/ahujasid/mcp-for-blender",dependencies=["Blender","compatible add-on","explicit local permission","GPL-3.0-or-later from v2.4.0 DO-NOT-EMBED; localhost only"]),
}

def check_tool(t):
    if t.get("platform_required") and platform.system()!=t["platform_required"]:
        return "requires_compatible_windows_host"
    if t.get("all_cmd"):
        signals=[bool(shutil.which(x)) for x in t["all_cmd"]]
        return "detected_not_tested" if all(signals) else "missing_or_not_on_path"
    if t.get("cmd"):
        return "detected_not_tested" if any(shutil.which(x) for x in t["cmd"]) else "missing_or_not_on_path"
    if t.get("module"):
        return "detected_not_tested" if importlib.util.find_spec(t["module"]) is not None else "missing_in_active_python"
    if t["kind"]=="planned_connection": return "not_implemented"
    return "requires_profile_or_manual_verification"

def inventory():
    hist=json.loads((DATA/"workforce-173.json").read_text(encoding="utf-8"))
    sources=json.loads((DATA/"CAPABILITY-SOURCE-MAP.json").read_text(encoding="utf-8"))
    return {"sources":len(sources["sources"]),"workforce_catalog":hist,
            "editorial_profiles":{"mobile":sorted(MOBILE),"pro":sorted(RECIPES)},
            "tool_cards":TOOLS,
            "limit":"Source evidence is not White Rose integration or host readiness."}

def prepare(brief, mode, delivers=None, approved_rules=None):
    if not isinstance(brief,str): raise ValueError("brief must be text")
    requested=tokens(brief)
    if mode=="auto":
        mode="pro" if (bool({"اقصي","باقصي"} & requested) and "قوه" in requested) or (bool({"اقصي","باقصي"} & requested) and "قوة" in requested) or "pro" in requested or "احترافي" in requested else "mobile"
    creative=plan(brief)
    if mode not in ("mobile","pro"): raise ValueError("choose mobile or pro")
    q=tokens(brief); intents=["brief","prompt"]
    for task, kws in ALIASES.items():
        if q & tokens(kws): intents.append(task)
    if delivers is not None:
        if (not isinstance(delivers,list) or len(delivers)>len(RECIPES)
                or any(not isinstance(x,str) or x not in RECIPES for x in delivers)):
            raise ValueError("invalid delivery selection")
        intents+=delivers
    if ({"ذكاء","الذكاء","بالذكاء"} & q) and ({"اصطناعي","الاصطناعي"} & q):
        if q & tokens("صور وصور صورة خلفية مرجع"): intents.append("model-image")
        if q & tokens("فيديو وفيديو ريل موشن"): intents.append("model-video")
    intents=list(dict.fromkeys(intents))
    if mode=="mobile" and not any(x in MOBILE-{"brief","prompt"} for x in intents): intents.append("preview-svg")
    requested_3d={"render-max","render-max-aps","render-houdini","render-unreal","render-maya","render-c4d"}
    if ("3d" in q and "max" in q or "3ds" in q and "max" in q) and "render-max" not in intents:
        intents.append("render-max")
    if "render-max-aps" in intents and "render-max" in intents and not (delivers and "render-max" in delivers):
        intents.remove("render-max")
    if requested_3d.intersection(intents) and "render-3d" in intents and not (delivers and "render-3d" in delivers):
        intents.remove("render-3d")
    if (requested_3d|{"render-3d"}).intersection(intents) and "render-2d-mp4" in intents and not (delivers and "render-2d-mp4" in delivers):
        intents.remove("render-2d-mp4")
    deferred=[i for i in intents if mode=="mobile" and i not in MOBILE]
    active=[i for i in intents if i not in deferred]
    req={}
    for target in active:
        for tool in RECIPES[target]: req.setdefault(tool,[]).append(target)
    rows=[dict(id=k,required_for=v,state=check_tool(TOOLS[k]),**TOOLS[k]) for k,v in req.items()]
    missing=[r["id"] for r in rows if r["state"]!="detected_not_tested"]
    evidence=retrieve(dict(query=brief[:2000],rules=[] if approved_rules is None else approved_rules,limit=5))
    return {"type":"preflight_only","mode":mode,"host_family":platform.system(),
            "intent":active,"laptop_or_cloud_needed":deferred,"required_tools":rows,
            "missing_or_unverified":missing,"creative_plan":creative,"lesson_matches":evidence["matches"],
            "lesson_status":"matched_for_review" if evidence["matches"] else "no_approved_matching_lesson_supplied",
            "status":"prerequisites_incomplete" if missing else "plan_prepared_not_executed",
            "sequence":["interpret the goal","retrieve relevant supplied lessons","select only fit-for-purpose tools",
                        "check required dependencies","review a preview","execute authorised route","verify outputs"],
            "limits":"No tool has been installed or connected. Detection is not export verification; mobile screen is a handoff surface."}

def verify_host(tool):
    # Fixed smoke tests, explicitly opted in from CLI, never supplied by a project.
    def run(cmd, timeout=12):
        p=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE,timeout=timeout,check=False)
        if p.returncode:
            raise ValueError(tool+" failed the host smoke check: "+p.stderr[-350:].decode(errors="replace"))
        return p.stdout
    with tempfile.TemporaryDirectory(prefix="wr-host-check-") as d:
        root=Path(d)
        if tool=="ffmpeg":
            ff=shutil.which("ffmpeg");fp=shutil.which("ffprobe")
            if not ff or not fp: raise ValueError("ffmpeg and ffprobe must both be installed")
            out=root/"smoke.mp4"
            run([ff,"-v","error","-nostdin","-f","lavfi","-i","color=white:s=64x96:r=24:d=0.5","-c:v","libx264","-threads","1",str(out)])
            r=json.loads(run([fp,"-v","error","-show_entries","stream=codec_name,width,height,nb_frames","-of","json",str(out)]))
            v=r["streams"][0]
            if (v.get("codec_name"),v.get("width"),v.get("height"),v.get("nb_frames"))!=("h264",64,96,"12"):
                raise ValueError("unexpected verification stream")
            return {"tool":tool,"passed":True,"proof":"encoded and probed synthetic H.264 MP4","frames":12}
        if tool=="blender":
            b=shutil.which("blender")
            if not b: raise ValueError("Blender was not found on PATH")
            out=root/"smoke.blend"
            cmd=[b,"-b","--factory-startup","--disable-autoexec","--python-exit-code","5"]
            code=("import bpy; bpy.ops.mesh.primitive_cube_add(); bpy.context.object.name='WR_SMOKE'; "
                  "bpy.ops.wm.save_as_mainfile(filepath="+repr(str(out))+"); "
                  "bpy.ops.wm.open_mainfile(filepath="+repr(str(out))+"); assert bpy.data.objects.get('WR_SMOKE') is not None")
            run(cmd+["--python-expr",code],timeout=35)
            if not out.is_file() or out.stat().st_size<1024: raise ValueError("missing Blender scene proof")
            return {"tool":tool,"passed":True,"proof":"saved and reopened a synthetic Blender scene","rendered_video":False}
        raise ValueError("unknown bounded smoke target")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("inventory")
    probe=sub.add_parser("verify-host");probe.add_argument("tool",choices=("blender","ffmpeg"))
    pre=sub.add_parser("preflight")
    pre.add_argument("brief",nargs="?");pre.add_argument("--mode",choices=("auto","mobile","pro"),default="auto")
    pre.add_argument("--project",type=Path)
    a=p.parse_args(argv)
    try:
        if a.action=="inventory": r=inventory()
        elif a.action=="verify-host": r=verify_host(a.tool)
        elif a.project:
            with a.project.open("rb") as f: raw=f.read(700001)
            if len(raw)>700000: raise ValueError("project exceeds size limit")
            v=json.loads(raw)
            if not isinstance(v,dict): raise ValueError("project must be an object")
            r=prepare(v["brief"],v.get("mode",a.mode),v.get("deliveries"),v.get("approved_rules"))
        else: r=prepare(a.brief,a.mode)
        print(json.dumps(r,ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as e: p.exit(2,f"White Rose Studio: {e}\n")

if __name__=="__main__": main()
