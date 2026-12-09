"""استخراج نص PDF بمكتبة قياسية فقط.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
قارئ PDF في kosif199022-jpg/mafateeh-al-tharwa @ a182735f
(دراسة النموذج فقط — لا نسخ حرفي ولا استيراد):

* المدخل: بايتات ملف PDF (``bytes``) أو مسار ملف.
* الخرج: خطة ``pdf_text_plan`` ثم تقرير ``pdf_text_report``
  فيه نص كل صفحة والنص الكامل وعدد الصفحات وملاحظات الفحص.
* الطريقة: مسح مبسط للكائنات (``N G obj … endobj``) وقراءة
  جدول الـ xref إن كان سليمًا والرجوع لمسح الكائنات إن كان
  مكسورًا، فك ضغط ``FlateDecode`` بـ ``zlib``، واستخراج النص
  من معاملَي ``Tj`` و``TJ`` في تيارات المحتوى.
* الترميز: خريطة ``WinAnsiEncoding`` للإنجليزية والأرقام،
  ودعم ``ToUnicode CMap`` (``bfchar``/``bfrange``) إن وُجد
  في الخط — به يُستخرج العربي؛ وبدونه تُفكّ بايتات السلسلة
  النصية بـ WinAnsi كأفضل جهد ممكن ويُسجَّل القيد في التقرير.

القيود (مسجَّلة بصراحة في التقرير):
* لا يُقرأ نص الصور (PDF ممسوح ضوئيًا بلا طبقة نص يعطي
  نصًا فارغًا مع تحذير، لا نصًا مخمَّنًا).
* لا دعم لـ ``ASCII85Decode`` ولا ``LZWDecode`` ولا تيارات
  كائنات مضغوطة (``ObjStm``) ولا تشفير ``Encrypt`` — ملف
  يستخدمها يُرفَض برسالة واضحة أو يُستخرج منه ما أمكن مع
  تسجيل القيد، ولا يُخمَّن نص أبدًا.
* ترتيب الصفحات بترتيب أرقام الكائنات، لا بشجرة ``/Pages``
  الكاملة؛ والتخطيط (أعمدة/جداول) لا يُعاد بناؤه — النص
  يُستخرج بترتيب معاملاته مع سطر جديد عند ``T*`` و``Td``.
* خط بلا ``ToUnicode`` ولا ``WinAnsi`` يُفكّ بـ WinAnsi
  كأفضل جهد، وقد تظهر رموز بديلة (U+FFFD) للحروف غير
  المعرَّفة — وتُسجَّل في الملاحظات.

القبول: اختبارات ``tests/test_pdf_text.py`` تبني PDF
تركيبيًا مصغَّرًا (مضغوط بـ FlateDecode) وتتحقق من استخراج
نص إنجليزي، ومعاملات ``TJ`` المتعددة، و``ToUnicode`` عربي،
ورفض ملف ليس PDF وملف تالف، وعدد الصفحات.
المكتبة القياسية فقط (``re`` و``zlib`` و``hashlib``).
"""

import hashlib
import re
import zlib

PDF_TEXT_KIND = "white-rose-pdf-text/1"

# خريطة WinAnsiEncoding للبايتات 0x80–0x9F (الباقي = Latin-1).
_WINANSI_HIGH = {
    0x80: "€", 0x82: "‚", 0x83: "ƒ", 0x84: "„", 0x85: "…",
    0x86: "†", 0x87: "‡", 0x88: "ˆ", 0x89: "‰", 0x8A: "Š",
    0x8B: "‹", 0x8C: "Œ", 0x8E: "Ž", 0x91: "‘", 0x92: "’",
    0x93: "“", 0x94: "”", 0x95: "•", 0x96: "–", 0x97: "—",
    0x98: "˜", 0x99: "™", 0x9A: "š", 0x9B: "›", 0x9C: "œ",
    0x9E: "ž", 0x9F: "Ÿ",
}

_OBJ_RE = re.compile(rb"(\d+)\s+(\d+)\s+obj\b")
_REF_RE = re.compile(rb"/(\w+)\s+(\d+)\s+(\d+)\s+R\b")
_STARTXREF_RE = re.compile(rb"startxref\s*(\d+)")
_HEX_RE = re.compile(rb"<([0-9A-Fa-f\s]+)>")
_BFCHAR_RE = re.compile(
    rb"beginbfchar(.*?)endbfchar", re.S)
_BFRANGE_RE = re.compile(
    rb"beginbfrange(.*?)endbfrange", re.S)
_BFCHAR_LINE_RE = re.compile(
    rb"<([0-9A-Fa-f]+)>\s+<([0-9A-Fa-f]+)>")
_BFRANGE_LINE_RE = re.compile(
    rb"<([0-9A-Fa-f]+)>\s+<([0-9A-Fa-f]+)>\s+<([0-9A-Fa-f]+)>")
_BFRANGE_ARR_RE = re.compile(
    rb"<([0-9A-Fa-f]+)>\s+<([0-9A-Fa-f]+)>\s+\[([^\]]*)\]")


def _winansi_decode(raw):
    """فكّ بايتات سلسلة نصية بخريطة WinAnsi."""
    out = []
    for byte in raw:
        if byte < 0x80 or byte >= 0xA0:
            out.append(chr(byte))
        elif byte in _WINANSI_HIGH:
            out.append(_WINANSI_HIGH[byte])
        else:
            out.append("�")
    return "".join(out)


def _hex_to_bytes(hextext):
    cleaned = re.sub(rb"\s+", b"", hextext)
    if len(cleaned) % 2:
        cleaned += b"0"
    return bytes.fromhex(cleaned.decode("ascii"))


def _parse_tounicode(stream):
    """حلّل ToUnicode CMap → {رمز الحرف: نص يونيكود}."""
    mapping = {}
    for block in _BFCHAR_RE.findall(stream):
        for src, dst in _BFCHAR_LINE_RE.findall(block):
            mapping[int(src, 16)] = _hex_to_bytes(dst).decode(
                "utf-16-be", errors="replace")
    for block in _BFRANGE_RE.findall(stream):
        for src, end, dst in _BFRANGE_LINE_RE.findall(block):
            start, last = int(src, 16), int(end, 16)
            base = int(dst, 16)
            for i, code in enumerate(range(start, last + 1)):
                mapping[code] = chr(base + i)
        for src, end, arr in _BFRANGE_ARR_RE.findall(block):
            start = int(src, 16)
            for i, item in enumerate(
                    re.findall(rb"<([0-9A-Fa-f]+)>", arr)):
                mapping[start + i] = _hex_to_bytes(item).decode(
                    "utf-16-be", errors="replace")
    return mapping


def _parse_objects(data):
    """مسح الكائنات: {(رقم، جيل): بايتات الكائن}."""
    objects = {}
    for match in _OBJ_RE.finditer(data):
        num = int(match.group(1))
        gen = int(match.group(2))
        end = data.find(b"endobj", match.end())
        if end < 0:
            continue
        objects[(num, gen)] = data[match.end():end]
    return objects


def _check_xref(data, objects):
    """تحقق مبسط من جدول xref: يعيد (سليم؟، عدد الإدخالات)."""
    match = _STARTXREF_RE.search(data)
    if not match:
        return False, 0
    offset = int(match.group(1))
    if data[offset:offset + 4] != b"xref":
        return False, 0
    entries = 0
    ok = True
    for line in data[offset + 4:offset + 20000].splitlines():
        line = line.strip()
        if not line:
            continue
        if line == b"trailer":
            break
        parts = line.split()
        if len(parts) == 2 and all(p.isdigit() for p in parts):
            continue  # رأس قسم فرعي: أول كائن + العدد
        if len(parts) == 3 and parts[2] in (b"n", b"f"):
            entries += 1
            if parts[2] == b"n":
                off = int(parts[0])
                if not re.match(rb"\d+\s+\d+\s+obj\b",
                                data[off:off + 20]):
                    ok = False
            continue
        if line.startswith(b"<<"):
            break
    return ok and entries > 0, entries


def _stream_bytes(obj_raw):
    """استخرج بايتات تيار كائن (بعد فك FlateDecode إن وُجد)."""
    start = obj_raw.find(b"stream")
    if start < 0:
        return None
    after = start + len(b"stream")
    if obj_raw[after:after + 2] == b"\r\n":
        after += 2
    elif obj_raw[after:after + 1] in (b"\n", b"\r"):
        after += 1
    end = obj_raw.find(b"endstream", after)
    if end < 0:
        raise ValueError("pdf: stream without endstream")
    raw = obj_raw[after:end]
    # أزل سطرًا فارغًا زائدًا قبل endstream إن وُجد
    if raw.endswith(b"\r\n"):
        raw = raw[:-2]
    elif raw.endswith(b"\n") or raw.endswith(b"\r"):
        raw = raw[:-1]
    header = obj_raw[:start]
    if b"/FlateDecode" in header:
        try:
            return zlib.decompress(raw)
        except zlib.error:
            raise ValueError("pdf: FlateDecode stream is corrupt")
    if b"/ASCII85Decode" in header or b"/LZWDecode" in header:
        raise ValueError("pdf: unsupported stream filter "
                         "(ASCII85Decode/LZWDecode)")
    if b"/Filter" in header:
        raise ValueError("pdf: unsupported stream filter")
    return raw


def _resolve(obj_ref, objects):
    """حلّ مرجع ``(num, gen)`` إلى بايتات كائنه أو None."""
    if obj_ref is None:
        return None
    return objects.get(obj_ref)


def _find_ref(raw, key):
    """ابحث عن ``/Key N G R`` في رأس كائن؛ يعيد (N, G) أو None."""
    match = re.search(rb"/" + re.escape(key) + rb"\s+(\d+)\s+(\d+)\s+R",
                      raw)
    if match:
        return (int(match.group(1)), int(match.group(2)))
    return None


def _find_refs(raw, key):
    """ابحث عن ``/Key [N G R …]`` أو ``/Key N G R``؛ قائمة مراجع."""
    match = re.search(rb"/" + re.escape(key) + rb"\s*\[([^\]]*)\]",
                      raw)
    if match:
        return [(int(n), int(g)) for n, g in
                re.findall(rb"(\d+)\s+(\d+)\s+R", match.group(1))]
    single = _find_ref(raw, key)
    return [single] if single else []


def _font_map(font_raw, objects):
    """خريطة ترميز خط: ToUnicode إن وُجد، وإلا WinAnsi."""
    if font_raw is None:
        return {"tounicode": None}
    tounicode_ref = _find_ref(font_raw, b"ToUnicode")
    mapping = None
    if tounicode_ref is not None:
        cmap_raw = _resolve(tounicode_ref, objects)
        if cmap_raw is not None:
            try:
                stream = _stream_bytes(cmap_raw)
            except ValueError:
                stream = None
            if stream is not None:
                mapping = _parse_tounicode(stream)
    return {"tounicode": mapping}


def _decode_with_mapping(raw, mapping):
    """فكّ بايتات بخريطة ToUnicode؛ جرّب ثنائي البايت ثم أحاديه.

    يعيد (نص، عدد الرموز المجهولة) لأفضل فكّ (أقل مجهولًا)؛
    فكٌّ بلا مجهول يُقبل فورًا. هذا يميّز CMap بمفاتيح
    0x0041 (سلسلة ثنائية البايت) عن CMap بمفاتيح 0x41.
    """
    best = None
    for size in (2, 1):
        if size == 2 and len(raw) % 2:
            continue
        out = []
        unknown = 0
        for i in range(0, len(raw), size):
            code = (raw[i] if size == 1
                    else (raw[i] << 8) | raw[i + 1])
            if code in mapping:
                out.append(mapping[code])
            else:
                out.append("�")
                unknown += 1
        if best is None or unknown < best[1]:
            best = ("".join(out), unknown)
        if unknown == 0:
            break
    return best if best is not None else ("", 0)


def _decode_string(raw, font):
    """فكّ بايتات سلسلة نصية حسب خطها الحالي.

    يعيد (نص، رموز مجهولة بلا ToUnicode، بايتات ≥ 0x80 فُكّت
    بـ WinAnsi كأفضل جهد).
    """
    mapping = font.get("tounicode") if font else None
    if mapping:
        text, unknown = _decode_with_mapping(raw, mapping)
        return text, unknown, 0
    if raw[:2] == b"\xfe\xff":
        return raw[2:].decode("utf-16-be", errors="replace"), 0, 0
    high = sum(1 for byte in raw if byte >= 0x80)
    return _winansi_decode(raw), 0, high


# ------------------------------------------------------- تحليل تيار محتوى

def _tokenize(content):
    """رمّز تيار محتوى إلى رموز: (نوع، قيمة).

    الأنواع: 'str' بايتات سلسلة حرفية، 'hex' بايتات سلسلة
    سداسية، 'name' اسم، 'num' عدد، 'arr' قائمة رموز، 'op'
    معامل.
    """
    tokens = []
    i = 0
    n = len(content)
    while i < n:
        ch = content[i:i + 1]
        if ch in b" \t\r\n\x00\x0c":
            i += 1
        elif ch == b"%":
            end = content.find(b"\n", i)
            i = n if end < 0 else end + 1
        elif ch == b"(":
            depth = 1
            j = i + 1
            buf = bytearray()
            while j < n and depth:
                c = content[j:j + 1]
                if c == b"\\":
                    nxt = content[j + 1:j + 2]
                    if nxt in b"nrtbf":
                        buf += {b"n": b"\n", b"r": b"\r", b"t": b"\t",
                                b"b": b"\b", b"f": b"\f"}[nxt]
                        j += 2
                    elif nxt in b"()\\":
                        buf += nxt
                        j += 2
                    elif nxt.isdigit():
                        k = j + 1
                        octal = bytearray()
                        while k < n and len(octal) < 3 \
                                and content[k:k + 1].isdigit():
                            octal += content[k:k + 1]
                            k += 1
                        buf.append(int(bytes(octal), 8) & 0xFF)
                        j = k
                    elif nxt in (b"\n", b"\r"):
                        j += 2
                        if nxt == b"\r" and content[j:j + 1] == b"\n":
                            j += 1
                    else:
                        buf += nxt
                        j += 2
                elif c == b"(":
                    depth += 1
                    buf += c
                    j += 1
                elif c == b")":
                    depth -= 1
                    if depth:
                        buf += c
                    j += 1
                else:
                    buf += c
                    j += 1
            tokens.append(("str", bytes(buf)))
            i = j
        elif ch == b"<":
            if content[i:i + 2] == b"<<":
                depth = 1
                j = i + 2
                while j < n and depth:
                    if content[j:j + 2] == b"<<":
                        depth += 1
                        j += 2
                    elif content[j:j + 2] == b">>":
                        depth -= 1
                        j += 2
                    else:
                        j += 1
                i = j  # قاموس مضمَّن في المحتوى: يُتخطَّى
            else:
                end = content.find(b">", i)
                if end < 0:
                    break
                tokens.append(("hex", _hex_to_bytes(
                    content[i + 1:end])))
                i = end + 1
        elif ch == b"[":
            depth = 1
            j = i + 1
            inner = bytearray()
            while j < n and depth:
                c = content[j:j + 1]
                if c == b"[":
                    depth += 1
                elif c == b"]":
                    depth -= 1
                    if not depth:
                        break
                inner += c
                j += 1
            tokens.append(("arr", _tokenize(bytes(inner))))
            i = j + 1
        elif ch == b"/":
            j = i + 1
            while j < n and content[j:j + 1] not in \
                    b" \t\r\n\x00\x0c()<>[]{}/%":
                j += 1
            tokens.append(("name", content[i + 1:j].decode(
                "latin-1")))
            i = j
        elif ch.isdigit() or ch in b"+-.":
            j = i
            while j < n and content[j:j + 1] not in \
                    b" \t\r\n\x00\x0c()<>[]{}/%":
                j += 1
            word = content[i:j]
            try:
                tokens.append(("num", float(word)))
            except ValueError:
                tokens.append(("op", word.decode("latin-1")))
            i = j
        else:
            j = i
            while j < n and content[j:j + 1] not in \
                    b" \t\r\n\x00\x0c()<>[]{}/%":
                j += 1
            word = content[i:j].decode("latin-1")
            tokens.append(("op", word))
            i = j
    return tokens


def _extract_from_tokens(tokens, fonts):
    """استخرج النص من رموز تيار محتوى.

    يعيد (نص، رموز مجهولة، بايتات ≥ 0x80 فُكّت بـ WinAnsi).
    """
    parts = []
    stack = []
    current_font = {"tounicode": None}
    unknown = 0
    winansi_high = 0
    at_line_start = True

    def flush_newline():
        nonlocal at_line_start
        if not at_line_start:
            parts.append("\n")
            at_line_start = True

    for kind, value in tokens:
        if kind == "op":
            if value == "Tj":
                string = next((v for k, v in reversed(stack)
                               if k in ("str", "hex")), None)
                if string is not None:
                    text, unk, high = _decode_string(
                        string, current_font)
                    unknown += unk
                    winansi_high += high
                    parts.append(text)
                    at_line_start = False
                stack = []
            elif value == "TJ":
                array = next((v for k, v in reversed(stack)
                              if k == "arr"), None)
                if array is not None:
                    for sub_kind, sub_val in array:
                        if sub_kind in ("str", "hex"):
                            text, unk, high = _decode_string(
                                sub_val, current_font)
                            unknown += unk
                            winansi_high += high
                            parts.append(text)
                            at_line_start = False
                stack = []
            elif value == "Tf":
                name = next((v for k, v in reversed(stack)
                             if k == "name"), None)
                if name is not None and name in fonts:
                    current_font = fonts[name]
                stack = []
            elif value in ("T*", "Td", "TD"):
                flush_newline()
                stack = []
            else:
                stack = []
        else:
            stack.append((kind, value))
    return "".join(parts), unknown, winansi_high


def _page_fonts(page_raw, objects):
    """خطوط صفحة: {اسم الخط: خريطة ترميزه}."""
    fonts = {}
    resources_raw = page_raw
    res_ref = _find_ref(page_raw, b"Resources")
    if res_ref is not None:
        resolved = _resolve(res_ref, objects)
        if resolved is not None:
            resources_raw = resolved
    match = re.search(rb"/Font\s*<<(.+?)>>", resources_raw, re.S)
    if not match:
        return fonts
    for name, num, gen in re.findall(
            rb"/(\w+)\s+(\d+)\s+(\d+)\s+R", match.group(1)):
        font_raw = objects.get((int(num), int(gen)))
        fonts[name.decode("latin-1")] = _font_map(font_raw, objects)
    return fonts


def _page_text(page_raw, objects):
    """نص صفحة واحدة من تيار/تيارات محتواها.

    يعيد (نص، رموز مجهولة، بايتات ≥ 0x80 فُكّت بـ WinAnsi).
    """
    fonts = _page_fonts(page_raw, objects)
    refs = _find_refs(page_raw, b"Contents")
    texts = []
    unknown = 0
    winansi_high = 0
    for ref in refs:
        content_raw = _resolve(ref, objects)
        if content_raw is None:
            continue
        stream = _stream_bytes(content_raw)
        if stream is None:
            continue
        text, unk, high = _extract_from_tokens(
            _tokenize(stream), fonts)
        texts.append(text)
        unknown += unk
        winansi_high += high
    if not refs:
        # تيار محتوى مضمَّن مباشرة في كائن الصفحة نفسه
        stream = _stream_bytes(page_raw)
        if stream is not None:
            text, unknown, winansi_high = _extract_from_tokens(
                _tokenize(stream), fonts)
            texts.append(text)
    return "\n".join(t for t in texts if t), unknown, winansi_high


# ------------------------------------------------------------- الخطة

def pdf_text_plan(pdf_bytes):
    """حلّل بايتات PDF إلى خطة نص.

    ``pages``: قائمة ``{page, text, chars}``؛ ``text``: النص
    الكامل؛ ``findings``: ملاحظات (منها قيود الاستخراج).
    ملف ليس PDF أو تالف: ``ValueError`` برسالة عربية واضحة.
    """
    if not isinstance(pdf_bytes, (bytes, bytearray)):
        raise ValueError("pdf_text: pdf_bytes must be bytes")
    data = bytes(pdf_bytes)
    if not data.startswith(b"%PDF-"):
        raise ValueError("pdf_text: هذا ليس ملف PDF — يبدأ بـ "
                         "%PDF-؛ أرسل ملف PDF صحيحًا")
    if b"/Encrypt" in data[:20000] and b"/Encrypt" in data:
        # فحص سريع: قاموس trailer يحمل Encrypt
        trailer = data.rfind(b"trailer")
        if trailer >= 0 and b"/Encrypt" in data[trailer:]:
            raise ValueError("pdf_text: ملف PDF مشفّر — لا يمكن "
                             "استخراج نصه من دون كلمة المرور")
    objects = _parse_objects(data)
    if not objects:
        raise ValueError("pdf_text: ملف PDF تالف — لم تُعثَر على "
                         "أي كائنات (obj) صالحة")
    xref_ok, xref_entries = _check_xref(data, objects)
    findings = []
    if not xref_ok:
        findings.append({"code": "xref-unreadable", "severity": "warning",
                         "message": "xref table is unreadable; "
                         "objects recovered by scanning",
                         "hint": "أُعيد بناء بنية الملف بمسح "
                         "الكائنات؛ النتيجة صحيحة لكن أعد "
                         "حفظ الملف إن تكرر التحذير"})
    page_refs = []
    for (num, gen), raw in sorted(objects.items()):
        header = raw.split(b"stream", 1)[0]
        if re.search(rb"/Type\s*/Page(?!s)", header):
            page_refs.append((num, gen, raw))
    if not page_refs:
        raise ValueError("pdf_text: ملف PDF تالف — لم تُعثَر على "
                         "أي صفحة (/Type /Page)")
    pages = []
    total_unknown = 0
    total_winansi_high = 0
    for index, (num, gen, raw) in enumerate(page_refs, 1):
        try:
            text, unknown, high = _page_text(raw, objects)
        except ValueError as exc:
            raise ValueError("pdf_text: صفحة %d تالفة — %s"
                             % (index, exc))
        total_unknown += unknown
        total_winansi_high += high
        pages.append({"page": index, "text": text,
                      "chars": len(text)})
    if total_unknown:
        findings.append({"code": "unknown-glyph-codes",
                         "severity": "warning",
                         "message": "%d glyph code(s) had no "
                         "ToUnicode mapping and became �"
                         % total_unknown,
                         "hint": "أضِف ToUnicode CMap للخط في "
                         "الملف المصدر لاستخراج تلك الحروف"})
    empty_pages = sum(1 for p in pages if not p["text"])
    if empty_pages:
        findings.append({"code": "no-text-on-page", "severity": "warning",
                         "message": "%d page(s) yielded no text "
                         "(scanned image or vector-only page)"
                         % empty_pages,
                         "hint": "صفحات الصور تحتاج OCR؛ هذا "
                         "القارئ يستخرج نص PDF فقط"})
    if total_winansi_high:
        findings.append({"code": "winansi-best-effort",
                         "severity": "warning",
                         "message": "%d byte(s) >= 0x80 decoded "
                         "with WinAnsiEncoding (best effort); a "
                         "font without ToUnicode may mis-decode "
                         "non-Latin text" % total_winansi_high,
                         "hint": "للعربي استخدم خطًا يحمل "
                         "ToUnicode CMap"})
    full_text = "\n".join(p["text"].rstrip("\n") for p in pages
                         if p["text"])
    return {"kind": PDF_TEXT_KIND,
            "page_count": len(pages),
            "pages": pages,
            "text": full_text,
            "char_count": len(full_text),
            "xref_ok": xref_ok,
            "xref_entries": xref_entries,
            "findings": findings,
            "limits": [
                "لا يُقرأ نص الصور (PDF ممسوح بلا طبقة نص)",
                "لا دعم لـ ASCII85Decode/LZWDecode/ObjStm/Encrypt",
                "ترتيب الصفحات بأرقام الكائنات؛ التخطيط "
                "(أعمدة/جداول) لا يُعاد بناؤه",
                "خط بلا ToUnicode يُفكّ بـ WinAnsi كأفضل جهد",
            ]}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != PDF_TEXT_KIND
            or "pages" not in plan or "text" not in plan):
        raise ValueError("not a pdf_text_plan dict")


def pdf_text_check(plan):
    """افحص خطة PDF؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل."""
    _require_plan(plan)
    findings = list(plan.get("findings", []))
    if plan["page_count"] == 0:
        findings.append({"code": "no-pages", "severity": "error",
                         "message": "no pages found",
                         "hint": "أرسل ملف PDF يحمل صفحات"})
    if plan["char_count"] == 0:
        findings.append({"code": "no-text-extracted",
                         "severity": "warning",
                         "message": "no text extracted from any "
                         "page (scanned or image-only PDF)",
                         "hint": "استخدم OCR لصفحات الصور؛ هذا "
                         "القارئ للنص المضمَّن فقط"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def pdf_text_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + نص الصفحات، جاهز لـ JSON."""
    _require_plan(plan)
    check = pdf_text_check(plan)
    result = {"capability": "reader.pdf_text",
              "kind": PDF_TEXT_KIND,
              "page_count": plan["page_count"],
              "char_count": plan["char_count"],
              "xref_ok": plan["xref_ok"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "limits": plan["limits"],
              "pages": plan["pages"],
              "text": plan["text"]}
    result["summary"] = pdf_text_text(plan)
    return result


def pdf_text_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = pdf_text_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["PDF: %d صفحة، %d حرفًا، %s"
             % (plan["page_count"], plan["char_count"], status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def extract_text(pdf_bytes):
    """اختصار: بايتات PDF → النص الكامل (سلسلة واحدة).

    ملف ليس PDF أو تالف يرفع ``ValueError`` برسالة عربية
    واضحة. نص فارغ (PDF ممسوح) يعيد ``""`` — لا يُخمَّن نص.
    """
    return pdf_text_plan(pdf_bytes)["text"]


def pdf_text_from_path(path):
    """اقرأ ملف PDF من مسار وأعِد تقريره."""
    with open(path, "rb") as handle:
        return pdf_text_report(pdf_text_plan(handle.read()))


# ---------------------------------------------------------- ربط السجل

def _pdf_text_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("pdf_text needs {'pdf_bytes': ...} "
                         "or {'pdf_base64': ...}")
    if "pdf_bytes" in payload:
        data = payload["pdf_bytes"]
        if isinstance(data, str):
            data = data.encode("latin-1")
    elif "pdf_base64" in payload:
        import base64
        try:
            data = base64.b64decode(payload["pdf_base64"],
                                    validate=True)
        except Exception:
            raise ValueError("pdf_text: pdf_base64 is not valid "
                             "base64")
    else:
        raise ValueError("pdf_text needs {'pdf_bytes': ...} "
                         "or {'pdf_base64': ...}")
    return pdf_text_report(pdf_text_plan(data))


HANDLERS = {"reader.pdf_text": _pdf_text_handler}
INFO = {
    "reader.pdf_text": ("استخرج نص ملف PDF بمكتبة قياسية فقط — "
                        "FlateDecode وTj/TJ وWinAnsi وToUnicode",
                        "pdf_bytes"),
}
