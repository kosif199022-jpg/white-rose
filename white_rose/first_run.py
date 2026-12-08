"""Interactive, opt-in setup for creative White Rose workflows."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import venv

from . import studio_ready

PACKS={
 "japanese-art": ("pyxel","siv3d","nadesiko","tonyu","animeeffects","opentoonz","krita"),
 "anime": ("opentoonz","krita","animeeffects","ffmpeg"),
 "cinema": ("blender","3dsmax","3dsmax-aps","houdini-karma","unreal-mrq","maya","cinema4d","natron","ffmpeg","node","browser-engine","arabic-font","arabic-shaping"),
 "ai": ("model-image","model-video","comfyui","ffmpeg"),
}
SETUP_NOTES={
 "pyxel":"3.0.6 اختيارية داخل بيئة Python 3.11+ منفصلة؛ المثبت هنا بملفات Wheel محققة.",
 "siv3d":"SDK رسمي يطابق النظام + مترجم C++ وبيئة رسوميات. نقترح التثبيت اليدوي، ثم اختبار رسم حقيقي.",
 "nadesiko":"Node.js وNadesiko3 في مشروع منفصل. لا تثبيت تلقائي هنا.",
 "tonyu":"Node.js ومترجم/مشغّل متوافقان؛ يحتاج ملف إعداد موثق.",
 "animeeffects":"ابحث عن النسخة المعتمدة لنظامك؛ راجع إمكان التصدير قبل الاعتماد.",
 "opentoonz":"برنامج مستقل؛ اختبر رسم إطارين وتصديرهما قبل استخدامه للإنتاج.",
 "krita":"برنامج مستقل للرسم والطبقات؛ اختبر فتح مشروع فريمات وتصديره.",
}
LOCK=Path(__file__).resolve().parent.parent/"requirements"/"pyxel-3.0.6.lock"

def setup_report(brief,mode,pack):
    if pack not in PACKS: raise ValueError("unknown setup pack")
    if mode not in {"mobile","pro"}: raise ValueError("mode is required")
    r=studio_ready.prepare(brief,mode)
    r["setup_pack"]=pack
    r["pack_tools"]=[
        dict(id=k,state=studio_ready.check_tool(studio_ready.TOOLS[k]),
             setup=SETUP_NOTES.get(k,"راجع بطاقة الأداة ومصدرها قبل تجهيزها"),
             role=studio_ready.TOOLS[k]["role"],
             upstream=studio_ready.TOOLS[k].get("upstream")) for k in PACKS[pack]
    ] if mode=="pro" else []
    r["pack_tools_are_optional_unless_required_by_deliverable"]=True
    r["automated_install_supported"]=["pyxel"] if mode=="pro" and "pyxel" in PACKS[pack] else []
    r["install_requires_explicit_approval"]=True
    return r

def install_pyxel(parent: Path):
    if sys.version_info < (3,11):
        raise ValueError("Pyxel setup requires Python 3.11 or newer")
    parent=parent.resolve(strict=True)
    if not parent.is_dir(): raise ValueError("environment parent must be an existing directory")
    target=Path(tempfile.mkdtemp(prefix="wr-pyxel-",dir=parent))
    venv.EnvBuilder(with_pip=True,clear=False,symlinks=False).create(target)
    py=target/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    def step(args,max_s):
        res=subprocess.run([str(py),*args],check=False,capture_output=True,timeout=max_s,
                           stdin=subprocess.DEVNULL)
        if res.returncode:
            raise ValueError("isolated Pyxel setup failed at "+str(target)+": "+res.stderr[-750:].decode(errors="replace"))
        return res.stdout
    step(["-m","pip","--isolated","--disable-pip-version-check","--no-input","install",
          "--require-hashes","--only-binary=:all:","--no-deps","--index-url","https://pypi.org/simple",
          "-r",str(LOCK)],140)
    version=step(["-I","-c","import pyxel; import importlib.metadata as m; img=pyxel.Image(8,8); img.pset(1,1,7); assert img.pget(1,1)==7; print(m.version('pyxel'))"],25).decode().strip()
    if version!="3.0.6": raise ValueError("unexpected installed version")
    return {"package":"pyxel","version":version,"status":"installed_and_pixel_probe_passed",
            "environment":str(target),"python":str(py),
            "limits":"Only this new environment was changed; this does not verify animation or renderer integration."}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("brief",nargs="?")
    p.add_argument("--mode",choices=("mobile","pro"))
    p.add_argument("--pack",choices=tuple(PACKS))
    p.add_argument("--install-pyxel",action="store_true",help="requires an additional interactive approval")
    p.add_argument("--env-parent",type=Path,default=Path.cwd())
    a=p.parse_args(argv)
    try:
        mode,pack,brief=a.mode,a.pack,a.brief
        if not sys.stdin.isatty() and (not mode or not brief or a.install_pyxel):
            print(json.dumps({"status":"approval_or_input_needed",
                  "question":"تبدأ خفيف من الموبايل ولا تفحص أدوات الإخراج الاحترافي على الكمبيوتر؟",
                  "choices":["mobile","pro"],
                  "note":"التثبيت يحتاج جلسة تفاعلية وموافقة إضافية؛ يجوز الفحص دون تثبيت."},ensure_ascii=False))
            return 3
        if not mode:
            choice=input("أول خطوة: ١) تجهيز خفيف للموبايل  ٢) تجهيز احترافي للكمبيوتر [1/2]: ").strip()
            mode={"1":"mobile","١":"mobile","2":"pro","٢":"pro"}.get(choice)
            if mode is None: raise ValueError("اختيار غير صالح؛ اكتب 1 أو 2")
        if mode=="pro" and not pack and sys.stdin.isatty():
            ans=input("اختَر الحزمة: ١) الرسم الياباني  ٢) الأنيمي  ٣) السينما  ٤) الذكاء الاصطناعي [1-4]: ").strip()
            pack={"1":"japanese-art","١":"japanese-art","2":"anime","٢":"anime",
                  "3":"cinema","٣":"cinema","4":"ai","٤":"ai"}.get(ans)
            if pack is None: raise ValueError("اختيار حزمة غير صالح")
        if not brief: brief=input("اكتب طلبك في سطر: ").strip()
        result=setup_report(brief,mode,pack or "japanese-art")
        print(json.dumps(result,ensure_ascii=False,indent=2))
        if a.install_pyxel:
            if "pyxel" not in result["automated_install_supported"]:
                raise ValueError("Pyxel installation is only in the professional Japanese-art pack")
            if input("تثبيت Pyxel 3.0.6 من PyPI داخل بيئة جديدة فقط؟ اكتب نعم للموافقة: ").strip()!="نعم":
                return 3
            print(json.dumps(install_pyxel(a.env_parent),ensure_ascii=False,indent=2))
        return 0
    except (ValueError,OSError,subprocess.SubprocessError,EOFError) as e:
        p.exit(2,f"White Rose setup: {e}\n")

if __name__=="__main__":
    raise SystemExit(main())
