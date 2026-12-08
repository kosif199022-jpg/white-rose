from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
data=json.loads((root/"docs/zane-hoyer-source-index.json").read_text(encoding="utf-8"))
safe=json.dumps(data,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e")
template=(root/"tools/creator-lab.template.html").read_text(encoding="utf-8")
assert template.count("__CREATOR_LAB_DATA__")==1
(root/"web/creator-lab.html").write_text(template.replace("__CREATOR_LAB_DATA__",safe),encoding="utf-8")
