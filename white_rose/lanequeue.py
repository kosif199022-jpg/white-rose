"""
بوابة عقد مسارات إنتاج متوازية بلا تصادم
(film.lanequeue).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``lanequeue`` في القلم الحي: مسارات متوازية
كثيرة على فيلم واحد، لكل مسار مساحة عمل وفرع
خاصان ومجموعة ملفات منفصلة عن غيره، واختبارات
تُطابَق واحدًا تلو الآخر بلا تداخل، ومراجعة من
نموذج غير المؤلف حكمها مربوط برأس المسار الدقيق،
ودمج مرتب واحدًا تلو الآخر بعد الاختبارات
والمراجعة مع فحص نشر، ومسح بقايا قديمة يُعايَن
أولًا ولا يُزال إلا المدمج النظيف القديم بما
يكفي. نموذج mestrecs/skills مدروس منها (MIT
موثّقة في مسح الاكتشاف run 215 كما دوّنها القلم:
خمس مهارات وكيل لتشغيل محادثات برمجة ذكاء اصطناعي
كثيرة على مستودع واحد — شجرة عمل لكل محادثة،
طابور اختبارات، طلب سحب لكل واحدة، مراجعة عبر
النماذج حكمها صالح لالتزام واحد، طابور دمج واحدًا
تلو الآخر، توجيه نماذج، ومسح تنظيف أشجار وفروع
وطلبات قديمة يعاين أولًا ويزيل الآمن فقط؛ عقد
فقط، وكلاء المضيف واستضافة git والنماذج خارجًا)
— لا كود ولا نص مضمّن، ولا يُدّعى أن المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث lanequeue وmestrecs في white_rose لم يجد
شيئًا): ``film.stagegate`` مراحل خط إنتاج واحد
وموافقاته؛ lanequeue تحكم مسارات متوازية تندمج
بأمان. و``film.coedit`` تحرير مشترك؛ lanequeue
عزل مسارات وطوابير اختبار ودمج وتنظيف آمن.

- :func:`lanequeue_safe_cleanup` مجموعة الإزالة الآمنة.
- :func:`lanequeue_compile` عزل وطوابير ومراجعة ودمج.
- :func:`lanequeue_png_bytes` لوحة المسارات.
- :func:`lanequeue_svg_text` ملخص SVG.
- :func:`lanequeue_manifest_text` بيان المسارات.
- :func:`lanequeue_export_json_text` تصدير JSON.
- :func:`lanequeue_export_csv_text` تصدير CSV.
البوابة ``lanequeue_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, lanes,
cleanup, policy, width, height, rendered, status,
accepted} بثماني ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك (طيّ تدقيق
210). تحذير واحد خاص بالوردة: مسارات جاهزة بلا
مسح بقايا قديمة معلن تُشحن والبقايا تتراكم فيحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة: كلتاهما فيها مسح معايَن).

حد صريح: مضيف mestrecs/skills (MIT كما دوّنها
القلم، عقد فقط) ووكلاؤه واستضافة git ونماذجه
يبقون خارجًا؛ البوابة تعيد حساب العزل والطوابير
والمراجعة والتنظيف وتصيّر وتحكم هنا محليًا.
"""

import csv
import hashlib
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.lanequeue"

LANEQUEUE_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("isolation", "every lane has its own workspace and "
     "branch and lane file sets are pairwise disjoint"),
    ("testqueue", "tests run one at a time: queued<=start<"
     "finish, intervals never overlap, every lane passed"),
    ("review", "a different model than the author approved, "
     "and the verdict is bound to the lane's exact head"),
    ("mergequeue", "merge orders are 1..n, merges happen "
     "one at a time in order after tests+review, deploy ok"),
    ("cleanup", "stale sweep previewed first; only merged, "
     "clean, old-enough items are removed"),
    ("rendered", "the lane board is really rendered locally "
     "and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
LANEQUEUE_STATUSES = ("completed", "failed")
LANEQUEUE_MAX_ITEMS = 65536

_lanequeue_num = _gate_num_finite_named
_lanequeue_hash = _gate_hash


def lanequeue_safe_cleanup(items, min_age_days=14):
    """إعادة حساب أي البقايا آمنة الإزالة: مدمجة ونظيفة
    وعمرها لا يقل عن الحد؛ إزالة غير آمنة أو ترك آمن
    مشكلتان معلنتان بالاسم."""
    safe, problems = [], []
    for item in items or []:
        if not isinstance(item, dict):
            problems.append("bad-item")
            continue
        name = str(item.get("name") or "")
        try:
            age = _lanequeue_num(item.get("age_days"),
                                 "age_days")
        except (ValueError, TypeError):
            problems.append("bad-item")
            continue
        ok = bool(item.get("merged")) and not item.get(
            "dirty") and age >= min_age_days
        if ok:
            safe.append(name)
        if item.get("remove") and not ok:
            problems.append("unsafe-removal:" + name)
        if ok and not item.get("remove"):
            problems.append("safe-not-removed:" + name)
    return sorted(safe), sorted(set(problems))


def lanequeue_compile(title, lanes, cleanup=None,
                      policy=None, width=540, height=960):
    """تجميع مسارات متوازية: عزل مساحات وفروع وملفات،
    اختبارات متسلسلة، مراجعة عبر النماذج مربوطة
    بالرأس، دمج مرتب، تنظيف بقايا آمن. يعيد التجميع
    المبصوم الذي تعيد البوابة اشتقاقه حرفيًا."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(lanes, list) or not lanes:
        raise ValueError("lanes must be a non-empty list")
    if len(lanes) > LANEQUEUE_MAX_ITEMS:
        raise ValueError("too many lanes")
    pol = policy if isinstance(policy, dict) else {}
    min_age = _lanequeue_num(pol.get("min_age_days", 14),
                             "min_age_days")
    width = int(_lanequeue_num(width, "width"))
    height = int(_lanequeue_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")

    rows = []
    iso, test_p, review_p, merge_p = [], [], [], []
    workspaces, branches, file_owner = set(), set(), {}
    intervals = []
    for lane in lanes:
        if not isinstance(lane, dict):
            iso.append("bad-lane")
            continue
        lid = str(lane.get("id") or "")
        ws = str(lane.get("workspace") or "")
        br = str(lane.get("branch") or "")
        head = str(lane.get("head") or "")
        if not lid or not ws or not br or not head:
            iso.append("lane-undeclared:" + lid)
        if ws in workspaces:
            iso.append("shared-workspace:" + ws)
        if br in branches:
            iso.append("shared-branch:" + br)
        workspaces.add(ws)
        branches.add(br)
        files = [str(f) for f in lane.get("files") or []]
        if not files:
            iso.append("lane-no-files:" + lid)
        for f in files:
            if f in file_owner and file_owner[f] != lid:
                iso.append("file-collision:" + f)
            file_owner[f] = lid
        tests = lane.get("tests") or {}
        try:
            queued = _lanequeue_num(tests.get("queued_at"),
                                    "queued_at")
            start = _lanequeue_num(tests.get("started_at"),
                                   "started_at")
            finish = _lanequeue_num(tests.get("finished_at"),
                                    "finished_at")
        except (ValueError, TypeError):
            queued = start = finish = -1.0
            test_p.append("bad-test-times:" + lid)
        if not queued <= start < finish:
            test_p.append("test-order:" + lid)
        if not tests.get("passed"):
            test_p.append("tests-not-passed:" + lid)
        intervals.append((start, finish, lid))
        review = lane.get("review") or {}
        author = str(lane.get("author_model") or "")
        reviewer = str(review.get("reviewer_model") or "")
        if not author or not reviewer or reviewer == author:
            review_p.append("review-not-cross-model:" + lid)
        if str(review.get("verdict") or "") != "approve":
            review_p.append("review-not-approved:" + lid)
        if str(review.get("head") or "") != head:
            review_p.append("verdict-stale-head:" + lid)
        merge = lane.get("merge") or {}
        try:
            order = int(_lanequeue_num(merge.get("order"),
                                       "order"))
            merged_at = _lanequeue_num(
                merge.get("merged_at"), "merged_at")
        except (ValueError, TypeError):
            order, merged_at = -1, -1.0
            merge_p.append("bad-merge:" + lid)
        if merged_at < finish:
            merge_p.append("merged-before-tests:" + lid)
        if not merge.get("deploy_ok"):
            merge_p.append("deploy-not-checked:" + lid)
        rows.append({
            "id": lid, "workspace": ws, "branch": br,
            "head": head, "files": sorted(files),
            "author_model": author,
            "reviewer_model": reviewer,
            "test_start": round(start, 6),
            "test_finish": round(finish, 6),
            "merge_order": order,
            "merged_at": round(merged_at, 6)})
    intervals.sort()
    for (_, f0, a), (s1, _, b) in zip(intervals,
                                       intervals[1:]):
        if s1 < f0:
            test_p.append("test-queue-overlap:%s/%s" % (a, b))
    orders = sorted(r["merge_order"] for r in rows)
    if orders != list(range(1, len(rows) + 1)):
        merge_p.append("merge-orders-not-1-to-n")
    by_order = sorted(rows, key=lambda r: r["merge_order"])
    for prev, cur in zip(by_order, by_order[1:]):
        if cur["merged_at"] <= prev["merged_at"]:
            merge_p.append("merges-not-one-at-a-time")

    clean = cleanup if isinstance(cleanup, dict) else {}
    safe, clean_p = lanequeue_safe_cleanup(
        clean.get("items"), min_age)
    if clean.get("items") and not clean.get("previewed"):
        clean_p.append("cleanup-not-previewed")
    problems = {
        "isolation": sorted(set(iso)),
        "testqueue": sorted(set(test_p)),
        "review": sorted(set(review_p)),
        "mergequeue": sorted(set(merge_p)),
        "cleanup": sorted(set(clean_p))}
    stats = {"lanes": len(rows), "files": len(file_owner),
             "safe_cleanup": safe,
             "merge_sequence": [r["id"] for r in by_order],
             "problems": problems,
             "ship_ready": not any(problems.values())}
    body = {"kind": "lanequeue-compile", "title": str(title),
            "width": width, "height": height,
            "policy": {"min_age_days": min_age},
            "lanes": rows,
            "cleanup_items": clean.get("items") or [],
            "cleanup_previewed": bool(clean.get("previewed")),
            "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        lanequeue_png_bytes(title, lanes, cleanup, policy,
                            width, height,
                            _compiled=body)).hexdigest()
    body["sha256"] = _lanequeue_hash(body)
    return body


def lanequeue_png_bytes(title, lanes, cleanup=None,
                        policy=None, width=540, height=960,
                        _compiled=None):
    """تصيير لوحة المسارات: المسارات بترتيب الدمج،
    فترات الاختبار، لحظات الدمج، والتنظيف الآمن.
    بكسلات حقيقية مرسومة محليًا."""
    from PIL import Image, ImageDraw
    body = _compiled or lanequeue_compile(
        title, lanes, cleanup, policy, width, height)
    img = Image.new("RGB", (720, 900), (16, 16, 20))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "lanequeue %s" % body["title"],
              fill=(255, 255, 255))
    rows = sorted(body["lanes"],
                  key=lambda r: r["merge_order"])
    t_max = max([r["merged_at"] for r in rows] + [1.0])
    for i, row in enumerate(rows[:14]):
        y = 48 + i * 44
        draw.rectangle([20, y, 300, y + 36],
                       fill=(64, 140, 110),
                       outline=(240, 240, 240))
        draw.text((28, y + 4),
                   "#%d %s %s" % (row["merge_order"],
                                  row["id"], row["branch"]),
                   fill=(255, 255, 255))
        draw.text((28, y + 20),
                   "%s -> %s files %d"
                   % (row["author_model"],
                      row["reviewer_model"],
                      len(row["files"])),
                   fill=(220, 240, 220))
        x0 = 330 + int(360 * row["test_start"] / t_max)
        x1 = 330 + int(360 * row["test_finish"] / t_max)
        draw.rectangle([x0, y + 4, max(x1, x0 + 3), y + 16],
                       fill=(64, 96, 160),
                       outline=(240, 240, 240))
        xm = 330 + int(360 * row["merged_at"] / t_max)
        draw.rectangle([xm, y + 20, xm + 4, y + 34],
                       fill=(255, 220, 120))
    st = body["stats"]
    draw.text((20, 700),
              "lanes %d files %d sequence %s"
              % (st["lanes"], st["files"],
                 ">".join(st["merge_sequence"])),
              fill=(255, 220, 120))
    draw.text((20, 730),
              "safe cleanup %s" % ",".join(st["safe_cleanup"]),
              fill=(160, 255, 200))
    draw.text((20, 760), "ship_ready %s" % st["ship_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _lanequeue_args(d):
    return (d.get("title"), d.get("lanes"),
            d.get("cleanup"), d.get("policy"),
            d.get("width", 540), d.get("height", 960))


def lanequeue_svg_text(title, lanes, cleanup=None,
                       policy=None, **kw):
    proof = lanequeue_compile(title, lanes, cleanup,
                              policy, **kw)
    bars = []
    for i, row in enumerate(sorted(
            proof["lanes"], key=lambda r: r["merge_order"])):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="#408c6e"/><text x="20" y="%d" '
            'font-size="13">#%d %s</text>'
            % (30 + i * 30, 60 + 40 * len(row["files"]),
               44 + i * 30, row["merge_order"], row["id"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">lanes %d ship %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), proof["stats"]["lanes"],
               proof["stats"]["ship_ready"]))


def lanequeue_manifest_text(title, lanes, cleanup=None,
                            policy=None, **kw):
    proof = lanequeue_compile(title, lanes, cleanup,
                              policy, **kw)
    st = proof["stats"]
    lines = ["lanequeue %s" % title,
             "lanes %d files %d sequence %s"
             % (st["lanes"], st["files"],
                ">".join(st["merge_sequence"]))]
    for row in sorted(proof["lanes"],
                      key=lambda r: r["merge_order"]):
        lines.append("lane %s order %d branch %s head %s"
                     % (row["id"], row["merge_order"],
                        row["branch"], row["head"]))
    lines.append("safe cleanup %s ship %s render %s "
                 "sha256 %s"
                 % (",".join(st["safe_cleanup"]),
                    st["ship_ready"], proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def lanequeue_export_json_text(title, lanes, cleanup=None,
                               policy=None, **kw):
    return json.dumps(lanequeue_compile(
        title, lanes, cleanup, policy, **kw),
        indent=2, sort_keys=True) + "\n"


def lanequeue_export_csv_text(title, lanes, cleanup=None,
                              policy=None, **kw):
    proof = lanequeue_compile(title, lanes, cleanup,
                              policy, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["lane", "merge_order", "branch",
                     "head", "files"])
    for row in sorted(proof["lanes"],
                      key=lambda r: r["merge_order"]):
        writer.writerow([row["id"], row["merge_order"],
                         row["branch"], row["head"],
                         len(row["files"])])
    return buf.getvalue()


def _lanequeue_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("lanequeue-invalid-input", "error",
            "lanequeue bundle must be a dict",
            "declare a lanequeue bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("lanequeue-board-undeclared", "error",
            "lanequeue name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("lanequeue-licence", "error",
            "licence %r is not contract-only "
            "(mestrecs/skills, MIT; parallel lanes, test "
            "queue, cross-model review bound to one head, "
            "merge queue, safe stale cleanup; house pattern "
            "contract-only, host agents outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = lanequeue_compile(*_lanequeue_args(d))
    except (ValueError, TypeError) as exc:
        add("lanequeue-invalid-input", "error", str(exc),
            "declare lanes the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"lanes": st["lanes"], "files": st["files"],
                 "merge_sequence": st["merge_sequence"],
                 "safe_cleanup": st["safe_cleanup"],
                 "ship_ready": st["ship_ready"]}
        labels = {
            "isolation": ("lanequeue-isolation",
                          "own workspace+branch per lane, "
                          "disjoint file sets"),
            "testqueue": ("lanequeue-testqueue",
                          "serial test queue, all passed"),
            "review": ("lanequeue-review",
                       "cross-model approval bound to "
                       "the exact head"),
            "mergequeue": ("lanequeue-mergequeue",
                           "ordered one-at-a-time merges "
                           "after tests, deploy checked"),
            "cleanup": ("lanequeue-cleanup",
                        "preview first, remove only "
                        "merged clean old items")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        clean = d.get("cleanup") \
            if isinstance(d.get("cleanup"), dict) else {}
        if not clean.get("items") \
                and not st["problems"]["cleanup"]:
            add("lanequeue-no-cleanup-sweep", "warning",
                "no stale cleanup sweep declared for %d "
                "lanes" % st["lanes"],
                "preview a stale sweep, or waive "
                "with a reason", "cleanup")
        if complete:
            if rendered != proof:
                add("lanequeue-rendered-mismatch", "error",
                    "rendered lanequeue compile differs "
                    "from lanequeue_compile output",
                    "ship lanequeue_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in LANEQUEUE_STATUSES:
        add("lanequeue-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("lanequeue-output-failed", "error",
            "lanequeue marked failed",
            "recompile the lanes; do not ship")
    return findings, complete, verified, facts


def _lanequeue_evaluate(d):
    raw, complete, verified, facts = \
        _lanequeue_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "lanequeue-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding "
                                     "without a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "lanequeue-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _lanequeue_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("lanequeue bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "lanes",
            "cleanup", "policy")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def lanequeue_plan(d):
    """تخطّط بوابة lanequeue: board/licence/title/lanes/
    cleanup/policy + width/height/rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("lanequeue", _lanequeue_normalise,
                      _lanequeue_evaluate, d)


lanequeue_check = _gate_check_fn(
    "lanequeue", "a", _lanequeue_evaluate,
    "lanequeue_coverage",
    doc="تتحقق من قاموس :func:`lanequeue_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


lanequeue_report = _gate_report_fn(
    "lanequeue", lanequeue_check,
    doc="نتيجة البوابة + عدّات لكل كود لمسارات متوازية.")


def lanequeue_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة lanequeue
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = lanequeue_check(plan)
    lines = ["lanequeue: %d error(s), %d warning(s), "
             "lanequeue_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["lanequeue_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def lanequeue_coverage():
    """ضمانات lanequeue الثماني، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد حساب العزل والطوابير
    والمراجعة والتنظيف وتصيّر بنفسها (مساحة وفرع
    خاصان وملفات منفصلة، اختبارات واحدًا تلو الآخر
    بلا تداخل وكلها ناجحة، موافقة نموذج غير المؤلف
    مربوطة بالرأس الدقيق، دمج 1..n واحدًا تلو الآخر
    بعد الاختبارات والمراجعة ونشر مفحوص، مسح معايَن
    يزيل المدمج النظيف القديم فقط)؛ وكلاء المضيف
    واستضافة git ونماذجه (MIT كما دوّنها القلم، عقد
    فقط) يبقون خارجًا."""
    return _gate_coverage(LANEQUEUE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in LANEQUEUE_GUARANTEES])


def _handler(payload):
    """حكم film.lanequeue على حزمة معلنة.

    بحمولة فيها title وlanes بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("lanequeue needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("lanes") is None:
            raise ValueError(
                "lanequeue needs rendered, or title+lanes")
        bundle["rendered"] = lanequeue_compile(
            bundle["title"], bundle["lanes"],
            bundle.get("cleanup"), bundle.get("policy"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = lanequeue_report(lanequeue_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد مسارات إنتاج متوازية بلا تصادم محليًا: كل مسار له مساحة عمل وفرع خاصان ومجموعات ملفات المسارات منفصلة زوجيًا، واختبارات تُشغَّل واحدًا تلو الآخر طابورها قبل بدئها قبل انتهائها وفتراتها لا تتداخل أبدًا وكل مسار ناجح، ونموذج مختلف عن المؤلف وافق وحكمه مربوط برأس المسار الدقيق، وترتيب الدمج 1..n والدمج واحدًا تلو الآخر بالترتيب بعد الاختبارات والمراجعة والنشر سليم، ومسح بقايا قديمة معايَن أولًا ولا يُزال إلا المدمج النظيف القديم بما يكفي، ولوحة المسارات مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (lanequeue parallel lanes worktree branch isolation test queue cross-model review merge queue safe stale cleanup ship auditable)',
        'board{name}, licence, title, lanes, cleanup?, policy?, width?, height?, rendered? | title+lanes, accepted?'),
}
