"""بوابة عقد اتصال Blender MCP (film.blendermcp).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
ahujasid/mcp-for-blender (سابقًا blender-mcp؛
أعيد ترخيصه MIT ← GPL-3.0-or-later من الإصدار
2.4.0 بتاريخ 2026-11-29، والإصدارات حتى 2.3.4
تبقى MIT؛ متحقق 2026-12-10 عند الالتزام
7bb4106): جسر MCP يحرّك مشهد Blender حيًّا عبر
إضافة داخل Blender وخادم محلي. GPL يعني
DO-NOT-EMBED نهائيًا: لا كود منسوخ ولا مضمّن،
رابط خارجي اختياري فقط. Blender نفسه غير مثبّت
على هذه الآلة وقت الدمج، فالعقد هنا مواصفة
اتصال وفحص صحة معلنة تُختبر حدودها محليًا،
ولا يُدّعى أن مشهدًا بُني أو رُندر.

الفرق عن القدرات القريبة: ``studio_ready`` يفحص
مضيف الاستوديو عمومًا؛ هذه وحدها تعقد اتصال
Blender MCP تحديدًا: مضيف محلي فقط، منفذ معلن،
قائمة أدوات مسموحة، ورفض تنفيذ كود حر غير معلن.

- :func:`blendermcp_compile` عقد الاتصال والفحص.
- :func:`blendermcp_probe` فحص TCP صريح اختياري.
- البوابة ``blendermcp_plan/check/report/text/
  coverage`` بست ضمانات.

حد صريح: تنفيذ bpy حر داخل Blender بلا صندوق
رمل؛ لذلك العقد يرفض المضيف غير المحلي والأدوات
غير المعلنة، والتشغيل الفعلي بإذن صاحب الجهاز
ومع نسخة احتياطية من المشهد.
"""

import hashlib
import json
import shutil
import socket

CAPABILITY = "film.blendermcp"

BLENDERMCP_GUARANTEES = (
    ("declared", "film, licence and source link "
     "declared; GPL-3.0-or-later source is "
     "DO-NOT-EMBED, external link only"),
    ("localhost-only", "connection host must be "
     "localhost/127.0.0.1/::1; remote hosts "
     "refused, port declared and bounded"),
    ("tools-allowlisted", "only declared MCP tools "
     "may be used; free code execution must be "
     "explicitly declared or it is refused"),
    ("health-spec", "health-check steps declared: "
     "blender present, addon enabled, socket "
     "answering, scene backup taken"),
    ("honest-absence", "Blender/addon presence "
     "probed and reported; absence degrades to "
     "contract only, never a claimed scene"),
    ("pinned", "contract sha256 pinned; changing "
     "host/port/tools changes the hash"),
)
BLENDERMCP_STATUSES = ("completed", "failed")
_LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")
_KNOWN_TOOLS = (
    "get_scene_info", "get_object_info",
    "create_object", "modify_object",
    "set_material", "get_viewport_screenshot",
    "execute_blender_code", "render_image",
    "import_asset", "set_camera", "set_lighting",
)


def blendermcp_external_status():
    return {
        "tool": "blender + mcp-for-blender",
        "blender_cli": shutil.which("blender"),
        "available": bool(shutil.which("blender")),
        "licence": "GPL-3.0-or-later (from v2.4.0; "
                   "<=2.3.4 MIT); Blender GPL",
        "install": "optional, permission-gated; "
                   "Blender 3.0+ plus addon and "
                   "local MCP server; never embedded",
    }


def blendermcp_probe(host="127.0.0.1", port=9876,
                     timeout=0.5):
    """Explicit TCP probe; only ever to localhost."""
    if host not in _LOCAL_HOSTS:
        raise ValueError("probe host must be local")
    if isinstance(port, bool) \
            or not isinstance(port, int) \
            or not 1024 <= port <= 65535:
        raise ValueError("port must be int 1024-65535")
    try:
        with socket.create_connection(
                (host, port), timeout=timeout):
            return {"host": host, "port": port,
                    "answering": True}
    except OSError as exc:
        return {"host": host, "port": port,
                "answering": False,
                "error": type(exc).__name__}


def blendermcp_compile(config):
    """Validate a Blender MCP connection contract."""
    if not isinstance(config, dict):
        raise ValueError("config must be a dict")
    host = config.get("host", "127.0.0.1")
    if host not in _LOCAL_HOSTS:
        raise ValueError(
            "host must be localhost only, got %r"
            % (host,))
    port = config.get("port", 9876)
    if isinstance(port, bool) \
            or not isinstance(port, int) \
            or not 1024 <= port <= 65535:
        raise ValueError("port must be int 1024-65535")
    tools = config.get("tools")
    if not isinstance(tools, (list, tuple)) \
            or not 1 <= len(tools) <= len(_KNOWN_TOOLS):
        raise ValueError("tools needs 1-%d items"
                         % len(_KNOWN_TOOLS))
    unknown = [t for t in tools if t not in _KNOWN_TOOLS]
    if unknown:
        raise ValueError("unknown tools: "
                         + ", ".join(map(str, unknown)))
    if len(set(tools)) != len(tools):
        raise ValueError("tools repeat")
    free_code = bool(config.get("allow_free_code",
                                False))
    if "execute_blender_code" in tools \
            and not free_code:
        raise ValueError(
            "execute_blender_code requires explicit "
            "allow_free_code declaration")
    backup = bool(config.get("scene_backup", False))
    result = {
        "host": host, "port": port,
        "transport": "stdio MCP server + Blender "
                     "addon socket",
        "tools": list(tools),
        "allow_free_code": free_code,
        "scene_backup": backup,
        "health_steps": [
            "blender installed and open",
            "addon enabled in Blender",
            "socket answering on %s:%d" % (host, port),
            "scene backup taken before edits"
            if backup else
            "scene backup NOT declared",
            "tools allowlist enforced client-side",
        ],
        "external": blendermcp_external_status(),
    }
    result["sha256"] = hashlib.sha256(json.dumps(
        {k: v for k, v in result.items()
         if k != "external"},
        sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def blendermcp_plan(bundle):
    if not isinstance(bundle, dict):
        raise ValueError(
            "blendermcp needs a dict bundle")
    return dict(bundle)


def blendermcp_check(plan):
    findings = []

    def err(code, msg):
        findings.append({"code": code,
                         "severity": "error",
                         "message": msg})

    def warn(code, msg):
        findings.append({"code": code,
                         "severity": "warning",
                         "message": msg})

    film = plan.get("film") or {}
    if not isinstance(film, dict) \
            or not film.get("name"):
        err("film-undeclared", "film.name is required")
    if not plan.get("licence"):
        err("licence-undeclared",
            "licence must be declared")
    source = plan.get("source") or {}
    if not isinstance(source, dict) \
            or source.get("link_mode") != \
            "optional-external":
        err("link-mode",
            "GPL source link_mode must be "
            "optional-external (DO-NOT-EMBED)")
    if plan.get("status") not in BLENDERMCP_STATUSES:
        err("status", "status must be completed/failed")
    rendered = plan.get("rendered")
    if not isinstance(rendered, dict):
        err("not-rendered",
            "rendered blendermcp_compile output "
            "required")
    else:
        if not rendered.get("sha256"):
            err("unpinned", "contract sha256 missing")
        if rendered.get("host") not in _LOCAL_HOSTS:
            err("remote-host",
                "host is not localhost")
        if not rendered.get("scene_backup"):
            warn("no-backup",
                 "scene backup not declared before "
                 "agent edits")
        external = rendered.get("external") or {}
        if plan.get("claimed_scene") \
                and not external.get("available"):
            err("claimed-scene-absent",
                "scene claimed but Blender absent")
        if not external.get("available"):
            warn("external-absent",
                 "Blender not installed here; "
                 "contract only, no scene claimed")
    accepted = plan.get("accepted") or []
    accepted_codes = {i["code"] for i in accepted
                      if isinstance(i, dict)
                      and i.get("code") and i.get("reason")}
    live = [f for f in findings
            if f["code"] not in accepted_codes]
    errors = sum(1 for f in live
                 if f["severity"] == "error")
    warnings = sum(1 for f in live
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": live,
            "blendermcp_ready": errors == 0}


def blendermcp_report(plan):
    result = blendermcp_check(plan)
    result["text"] = blendermcp_text(plan)
    return result


def blendermcp_text(plan):
    result = blendermcp_check(plan)
    lines = ["blendermcp: %d error(s), %d warning(s), "
             "blendermcp_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["blendermcp_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"],
                                  f["message"]))
    return "\n".join(lines)


def blendermcp_coverage():
    return {"total": len(BLENDERMCP_GUARANTEES),
            "enforced": len(BLENDERMCP_GUARANTEES),
            "guarantees": [g[0] for g
                           in BLENDERMCP_GUARANTEES],
            "pipeline": [
                {"stage": g[0], "status": "covered",
                 "note": g[1]}
                for g in BLENDERMCP_GUARANTEES]}


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError(
            "blendermcp needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("config"):
            raise ValueError(
                "blendermcp needs rendered, or config")
        bundle["rendered"] = blendermcp_compile(
            bundle["config"])
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = blendermcp_report(blendermcp_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد Blender MCP: اتصال محلي فقط "
        "بمنفذ معلن وقائمة أدوات مسموحة وخطوات فحص "
        "صحة ونسخة احتياطية، مع رفض المضيف البعيد "
        "والكود الحر غير المعلن؛ المصدر GPL فلا "
        "يُضمَّن أبدًا وBlender غائب يُعلن بصدق",
        "film, licence, source{link_mode:"
        "optional-external}, config{host,port,"
        "tools[],allow_free_code,scene_backup} "
        "or rendered, status, accepted[]"),
}
