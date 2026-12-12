"""Runs inside Blender only: ``blender -b --factory-startup --python THIS -- OUT.json [render]``.

White Rose's own connection test (film.blender_connect). It reads the Blender
version and engines, makes one cube in an empty scene, removes it, optionally
renders one 32x32 Workbench frame into a temporary folder, and writes a JSON
report. It opens no socket, reads no other file and changes no user setting.
"""

import json
import os
import sys
import tempfile
import time


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        raise SystemExit("missing output path")
    out = argv[0]
    want_render = len(argv) > 1 and argv[1] == "render"
    report = {"checks": []}
    try:
        import bpy
        report["blender_version"] = bpy.app.version_string
        report["background"] = bool(bpy.app.background)
        report["checks"].append({"id": "bpy-import", "ok": True})
        # Registered engines can include abstract classes without bl_idname.
        scene = bpy.context.scene
        active = scene.render.engine
        engines = []
        try:
            for candidate in sorted({active, "BLENDER_WORKBENCH", "CYCLES",
                                     "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"}):
                if not candidate:
                    continue
                try:
                    scene.render.engine = candidate
                except (TypeError, ValueError):
                    continue
                if scene.render.engine == candidate:
                    engines.append(candidate)
        finally:
            scene.render.engine = active
        report["engines"] = engines
        before = len(bpy.data.objects)
        mesh = bpy.data.meshes.new("wr_check_mesh")
        verts = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        mesh.from_pydata(verts, [], faces)
        obj = bpy.data.objects.new("wr_check_cube", mesh)
        scene.collection.objects.link(obj)
        made = len(bpy.data.objects) == before + 1 and len(obj.data.vertices) == 8
        report["checks"].append({"id": "scene-edit", "ok": made})
        cam = None
        if want_render:
            started = time.time()
            with tempfile.TemporaryDirectory(prefix="wr-blender-check-") as tmp:
                scene.render.engine = "BLENDER_WORKBENCH"
                scene.render.resolution_x = 32
                scene.render.resolution_y = 32
                scene.render.resolution_percentage = 100
                if scene.camera is None:
                    cam = bpy.data.objects.new("wr_check_cam", bpy.data.cameras.new("wr_check_cam"))
                    cam.location = (0, -6, 0)
                    cam.rotation_euler = (1.5708, 0, 0)
                    scene.collection.objects.link(cam)
                    scene.camera = cam
                else:
                    cam = None
                path = os.path.join(tmp, "frame.png")
                scene.render.filepath = path
                bpy.ops.render.render(write_still=True)
                ok = os.path.isfile(path) and os.path.getsize(path) > 0
            report["checks"].append({"id": "render-still", "ok": ok,
                                     "seconds": round(time.time() - started, 3)})
        bpy.data.objects.remove(obj, do_unlink=True)
        if cam is not None:
            scene.camera = None
            bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.meshes.remove(mesh)
        report["checks"].append({"id": "scene-clean", "ok": len(bpy.data.objects) == before})
    except Exception as error:  # report, never hide
        report["error"] = f"{type(error).__name__}: {error}"[:400]
    report["ok"] = "error" not in report and all(c["ok"] for c in report["checks"])
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f)


if __name__ == "__main__":
    main()
