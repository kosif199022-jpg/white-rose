from unittest.mock import patch
from white_rose import studio_ready as s
i=s.inventory()
c=i["workforce_catalog"]
assert i["sources"]==40
assert len(c["entries"])==173==len({v["name"] for v in c["entries"]})
assert sum(e["evidence"]=="verified_in_pinned_linux_receipt" for e in c["entries"])==71
with patch.object(s.shutil,"which",return_value=None):
 a=s.prepare("شغّل الوردة بأقصى قوة، اعمل مشهد Blender ثلاثي الأبعاد", "auto")
 assert a["mode"]=="pro" and set(a["missing_or_unverified"])=={"ffmpeg","blender"}
 b=s.prepare("معاينة SVG لفيلم Blender ثلاثي الأبعاد", "mobile")
 assert b["mode"]=="mobile" and "render-3d" in b["laptop_or_cloud_needed"] and not b["required_tools"]
with patch.object(s.shutil,"which",return_value="/fake/command"):
 a=s.prepare("اكتب مشهد Blender سينمائي فيه ضوء", "pro",approved_rules=[
   {"id":"light-1","title":"ضوء","text":"ضع ضوء التعبئة بعيدًا عن محور الكاميرا.","source":"مرجع تجريبي صريح"}])
 assert a["status"]=="plan_prepared_not_executed" and a["lesson_matches"][0]["id"]=="light-1"
 assert all(x["state"]=="detected_not_tested" for x in a["required_tools"])
a=s.prepare("إخراج فيديو", "pro",["remote-worker"])
assert "remote-worker" in a["missing_or_unverified"]
code={c for c in s.RECIPES.values() if c}
assert all(t in s.TOOLS for cs in code for t in cs)
print("White Rose inventory and preflight checks passed")
