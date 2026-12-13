#!/usr/bin/env python3
"""tree_sitter_demo.py — Tree-sitter's core ideas, re-implemented from scratch
with the Python standard library only (ast + tokenize + re).

This is NOT tree-sitter itself (a C library / GLR parser generator). It is a
teaching re-implementation, in our own words, of the ideas this lesson teaches:

  1. a CONCRETE syntax tree (named nodes + anonymous punctuation tokens),
  2. node positions in bytes and row/column,
  3. a small S-expression QUERY engine with captures and predicates,
  4. INCREMENTAL re-parsing: edit the text, shift the old tree, re-parse,
     and count how many subtrees survived untouched,
  5. ERROR RECOVERY: a syntax error becomes an ERROR node; the rest of the
     file still yields a usable tree,
  6. editor features built on queries: syntax highlighting and tags
     (definitions / references) for code navigation.

Run:  python3 tree_sitter_demo.py
"""

import ast
import re
import tokenize
from io import BytesIO

# ---------------------------------------------------------------------------
# 1. Concrete syntax tree
# ---------------------------------------------------------------------------

class Node:
    """One node of a concrete syntax tree.

    `type`   -- grammar-rule name for named nodes, or the literal text
                ('def', ':', '(' ...) for anonymous (punctuation) nodes.
    `named`  -- True for rule nodes, False for literal tokens.
    `fields` -- dict field_name -> child Node (e.g. 'name', 'body').
    """

    def __init__(self, type_, start_byte, end_byte, named=True, text=""):
        self.type = type_
        self.start_byte = start_byte
        self.end_byte = end_byte
        self.named = named
        self.text = text
        self.children = []
        self.fields = {}
        self.parent = None

    def add(self, child, field=None):
        child.parent = self
        self.children.append(child)
        if field:
            self.fields[field] = child
        return child

    # -- tree-sitter-style accessors -------------------------------------
    def child_count(self):
        return len(self.children)

    def child(self, i):
        return self.children[i] if 0 <= i < len(self.children) else None

    def named_child_count(self):
        return sum(1 for c in self.children if c.named)

    def named_children(self):
        return [c for c in self.children if c.named]

    def child_by_field_name(self, name):
        return self.fields.get(name)

    def start_point(self, source):
        return byte_to_point(source, self.start_byte)

    def end_point(self, source):
        return byte_to_point(source, self.end_byte)

    def sexp(self, indent=0):
        pad = "  " * indent
        label = self.type if self.named else repr(self.type)
        s = f"{pad}({label}" if self.named else f"{pad}{label}"
        if not self.children:
            return s + (")" if self.named else "")
        inner = "\n".join(c.sexp(indent + 1) for c in self.children)
        return s + "\n" + inner + ("\n" + pad + ")" if self.named else "")

    def __repr__(self):
        return f"Node({self.type!r} {self.start_byte}-{self.end_byte})"


def byte_to_point(source, byte):
    """Byte offset -> (row, column), zero-based, like TSPoint."""
    before = source.encode()[:byte].decode(errors="replace")
    row = before.count("\n")
    col = len(before.rsplit("\n", 1)[-1].encode())
    return (row, col)


def _ast_span(node):
    return (node.col_offset, node.end_col_offset)


def parse(source):
    """Parse Python source into a concrete tree (named + anonymous nodes)."""
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    line_starts = [0]
    for ln in lines:
        line_starts.append(line_starts[-1] + len(ln.encode()))

    def byte_of(lineno, col):
        return line_starts[lineno - 1] + len(lines[lineno - 1][:col].encode())

    # anonymous tokens from the tokenizer, keyed by byte span
    tokens = []
    try:
        for tok in tokenize.tokenize(BytesIO(source.encode()).readline):
            if tok.type in (tokenize.ENCODING, tokenize.ENDMARKER,
                            tokenize.NEWLINE, tokenize.NL, tokenize.COMMENT,
                            tokenize.INDENT, tokenize.DEDENT):
                continue
            s = byte_of(tok.start[0], tok.start[1])
            e = byte_of(tok.end[0], tok.end[1])
            tokens.append((s, e, tok.string))
    except tokenize.TokenError:
        pass

    def build(anode):
        s = byte_of(anode.lineno, anode.col_offset)
        e = byte_of(anode.end_lineno, anode.end_col_offset)
        TYPE_MAP = {
            "Module": "module", "FunctionDef": "function_definition",
            "AsyncFunctionDef": "function_definition",
            "ClassDef": "class_definition", "Return": "return_statement",
            "Call": "call", "Name": "identifier", "Constant": "constant",
            "BinOp": "binary_expression", "Assign": "assignment",
            "Attribute": "attribute", "Import": "import_statement",
            "ImportFrom": "import_statement", "Expr": "expression_statement",
            "If": "if_statement", "For": "for_statement",
            "While": "while_statement",
        }
        node = Node(TYPE_MAP.get(type(anode).__name__, type(anode).__name__),
                    s, e, named=True,
                    text=source.encode()[s:e].decode(errors="replace"))
        # named children, in source order, with field names
        kids = []
        for field, value in ast.iter_fields(anode):
            if isinstance(value, ast.AST):
                if hasattr(value, "lineno"):
                    kids.append((value.lineno, value.col_offset, field, value))
            elif isinstance(value, list):
                for v in value:
                    if isinstance(v, ast.AST) and hasattr(v, "lineno"):
                        kids.append((v.lineno, v.col_offset, field, v))
        kids.sort(key=lambda t: (t[0], t[1]))
        child_nodes = [build(v) for _, _, f, v in kids]
        for (_, _, f, _), cn in zip(kids, child_nodes):
            node.add(cn, field=f if f not in ("body", "orelse", "finalbody",
                                              "args", "decorator_list") else None)
            # keep the field name for the interesting ones too
            if f in ("name", "left", "right", "value", "func", "targets",
                     "test", "iter", "attr"):
                node.fields[f] = cn
        # synthetic `identifier` nodes: in real tree-sitter the name of a
        # function/class/attribute IS a node; in ast it is a plain string.
        used_tokens = set()
        for attr in ("name", "attr"):
            value = getattr(anode, attr, None)
            if not isinstance(value, str):
                continue
            for ts, te, text in tokens:
                if text == value and s <= ts and te <= e and (ts, te) not in used_tokens:
                    if any(c.start_byte <= ts and te <= c.end_byte
                           for c in node.children):
                        continue
                    ident = Node("identifier", ts, te, named=True, text=value)
                    node.add(ident, field=attr)
                    used_tokens.add((ts, te))
                    break
        # anonymous tokens inside this node's span but outside any child
        for ts, te, text in tokens:
            if ts < s or te > e or (ts, te) in used_tokens:
                continue
            if any(c.start_byte <= ts and te <= c.end_byte
                   for c in node.children):
                continue
            node.add(Node(text, ts, te, named=False, text=text))
        node.children.sort(key=lambda c: c.start_byte)
        return node

    root = Node("Module", 0, len(source.encode()), named=True, text=source)
    for stmt in tree.body:
        root.add(build(stmt))
    return root


# ---------------------------------------------------------------------------
# 2. Query engine: S-expressions with captures and predicates
# ---------------------------------------------------------------------------

TOKEN_RE = re.compile(r'\s*(\(|\)|\[|\]|\.|"[^"]*"|[@#]?[A-Za-z0-9_\-\.\?\!:]+|\?|\*|\+)')

def tokenize_query(q):
    out, i = [], 0
    while i < len(q):
        if q[i].isspace() or q[i] == ";":
            if q[i] == ";":
                while i < len(q) and q[i] != "\n":
                    i += 1
            else:
                i += 1
            continue
        m = TOKEN_RE.match(q, i)
        if not m:
            raise ValueError(f"bad query syntax at {q[i:i+10]!r}")
        out.append(m.group(1))
        i = m.end()
    return out


class QPattern:
    """One query pattern: a node pattern plus optional predicates."""
    def __init__(self, node_pat, predicates):
        self.node_pat = node_pat          # ('node', type, [(field, child)], quant)
        self.predicates = predicates      # list of (name, [args])

    def match(self, node, source, captures):
        return match_node(self.node_pat, node, source, captures)


def parse_query(text):
    toks = tokenize_query(text)
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def next_tok():
        t = toks[pos[0]]
        pos[0] += 1
        return t

    def parse_node():
        t = next_tok()
        if t == "(":
            typ = next_tok()
            children = []
            quant = None
            while peek() != ")":
                if peek() == ".":
                    next_tok()  # anchor: adjacency, accepted, not enforced here
                    continue
                field = None
                if (peek() and not peek().startswith("(")
                        and not peek().startswith("[")
                        and not peek().startswith("@")
                        and not peek().startswith("#")
                        and peek().endswith(":")
                        and pos[0] + 1 < len(toks)):
                    field = next_tok()[:-1]
                if peek() == "[":
                    next_tok()
                    alts = []
                    while peek() != "]":
                        alts.append(parse_node())
                    next_tok()
                    children.append((field, ("alt", alts)))
                else:
                    children.append((field, parse_node()))
                if peek() in ("?", "*", "+"):
                    quant = next_tok()
            next_tok()  # ')'
            cap = None
            if peek() and peek().startswith("@"):
                cap = next_tok()[1:]
            return ("node", typ, children, quant, cap)
        if t == "_":
            cap = next_tok()[1:] if peek() and peek().startswith("@") else None
            return ("wild", cap)
        if t.startswith('"'):
            cap = next_tok()[1:] if peek() and peek().startswith("@") else None
            return ("lit", t[1:-1], cap)
        raise ValueError(f"unexpected token {t!r}")

    patterns = []
    while pos[0] < len(toks):
        if peek() and peek().startswith('"'):
            patterns.append(QPattern(parse_node(), []))
        elif peek() == "(":
            # predicate or node pattern? predicates start with (#name ...
            save = pos[0]
            next_tok()
            if peek() and peek().startswith("#"):
                name = next_tok()[1:]
                args = []
                while peek() != ")":
                    a = next_tok()
                    args.append(a[1:] if a.startswith("@") else a.strip('"'))
                next_tok()
                if patterns:
                    patterns[-1].predicates.append((name, args))
                continue
            pos[0] = save
            patterns.append(QPattern(parse_node(), []))
        else:
            raise ValueError(f"unexpected token {peek()!r}")
    return patterns


def match_node(pat, node, source, captures):
    kind = pat[0]
    if kind == "wild":
        if pat[1]:
            captures.setdefault(pat[1], []).append(node)
        return True
    if kind == "lit":
        if not node.named and node.type == pat[1]:
            if pat[2]:
                captures.setdefault(pat[2], []).append(node)
            return True
        return False
    # ("node", type, children, quant, cap)
    _, typ, children, _quant, cap = pat
    if typ != "_" and node.type != typ:
        return False
    # match child patterns against the node's children, in order
    ci = 0
    kids = node.children
    for field, cpat in children:
        if cpat[0] == "alt":
            found = False
            for alt in cpat[1]:
                for j in range(ci, len(kids)):
                    tmp = dict(captures)
                    if match_node(alt, kids[j], source, tmp):
                        captures.update(tmp)
                        ci = j + 1
                        found = True
                        break
                if found:
                    break
            if not found:
                return False
            continue
        quant = cpat[4] if cpat[0] == "node" else None
        if quant in ("*", "+"):
            n = 0
            while ci < len(kids):
                tmp = dict(captures)
                if match_node(cpat, kids[ci], source, tmp):
                    captures.update(tmp)
                    ci += 1
                    n += 1
                else:
                    break
            if quant == "+" and n == 0:
                return False
            continue
        if quant == "?":
            if ci < len(kids):
                tmp = dict(captures)
                if match_node(cpat, kids[ci], source, tmp):
                    captures.update(tmp)
                    ci += 1
            continue
        matched = False
        for j in range(ci, len(kids)):
            tmp = dict(captures)
            if match_node(cpat, kids[j], source, tmp):
                if field and node.fields.get(field) is not kids[j]:
                    continue
                captures.update(tmp)
                ci = j + 1
                matched = True
                break
        if not matched:
            return False
    if cap:
        captures.setdefault(cap, []).append(node)
    return True


def check_predicates(pattern, captures, source):
    for name, args in pattern.predicates:
        if name in ("eq?", "match?") and len(args) >= 2:
            nodes = captures.get(args[0], [])
            if not nodes:
                return False
            text = nodes[0].text
            if name == "eq?":
                if text != args[1]:
                    return False
            else:
                if not re.search(args[1], text):
                    return False
        elif name == "is-not?" and args and args[0] == "local":
            return False  # demo: no locals tracking in this pattern
    return True


def run_query(patterns, root, source):
    """Yield (pattern, captures) for every match, like ts_query_matches."""
    results = []

    def walk(node):
        for pat in patterns:
            caps = {}
            if pat.match(node, source, caps) and check_predicates(pat, caps, source):
                results.append((pat, {k: list(v) for k, v in caps.items()}))
        for c in node.children:
            walk(c)

    walk(root)
    return results


# ---------------------------------------------------------------------------
# 3. Incremental re-parsing (InputEdit + reuse counting)
# ---------------------------------------------------------------------------

def apply_edit(source, start_byte, old_end_byte, new_text):
    """Return (new_source, edit) where edit mirrors tree-sitter's InputEdit."""
    b = source.encode()
    new_b = b[:start_byte] + new_text.encode() + b[old_end_byte:]
    edit = {
        "start_byte": start_byte,
        "old_end_byte": old_end_byte,
        "new_end_byte": start_byte + len(new_text.encode()),
        "start_point": byte_to_point(source, start_byte),
        "old_end_point": byte_to_point(source, old_end_byte),
        "new_end_point": byte_to_point(new_b.decode(), start_byte + len(new_text.encode())),
    }
    return new_b.decode(), edit


def count_reused(old_root, new_root, edit):
    """Subtrees whose byte range lies fully outside the edit and whose text
    is unchanged are 'reused' -- tree-sitter re-parses only the rest.

    Mirrors the real flow: first `ts_tree_edit` shifts the OLD tree by the
    edit delta (nodes after the edit move; nodes overlapping it are dirty),
    then the re-parse reuses every shifted subtree it can."""
    delta = edit["new_end_byte"] - edit["old_end_byte"]
    old_start, old_end = edit["start_byte"], edit["old_end_byte"]
    shifted = {}

    def shift(node):
        if node.end_byte <= old_start:
            s, e = node.start_byte, node.end_byte          # before edit
            shifted[(s, e, node.type, node.text)] = True
        elif node.start_byte >= old_end:
            s, e = node.start_byte + delta, node.end_byte + delta
            shifted[(s, e, node.type, node.text)] = True
        # nodes overlapping the edit are dirty themselves, but their
        # children may still lie fully outside it, so always descend.
        for c in node.children:
            shift(c)

    shift(old_root)
    reused = total = 0

    def walk(node):
        nonlocal reused, total
        total += 1
        if (node.start_byte, node.end_byte, node.type, node.text) in shifted:
            reused += 1
            return  # whole subtree reused: do not descend
        for c in node.children:
            walk(c)

    walk(new_root)
    return reused, total



# ---------------------------------------------------------------------------
# 4. Error recovery: bad statements become ERROR nodes, the rest survives
# ---------------------------------------------------------------------------

def parse_with_recovery(source):
    """Parse top-level statement by top-level statement. A statement that
    fails to parse becomes an ERROR node instead of killing the whole file —
    the tree-sitter promise: useful results even with syntax errors."""
    try:
        return parse(source), []
    except SyntaxError:
        pass
    lines = source.splitlines(keepends=True)
    root = Node("Module", 0, len(source.encode()), named=True, text=source)
    errors = []
    # split into top-level chunks at lines with no indentation
    chunks, cur = [], []
    for ln in lines:
        if ln.strip() and not ln[0].isspace() and cur:
            chunks.append("".join(cur))
            cur = [ln]
        else:
            cur.append(ln)
    if cur:
        chunks.append("".join(cur))
    offset = 0
    for chunk in chunks:
        nbytes = len(chunk.encode())
        try:
            sub = parse(chunk)
            for child in sub.children:
                child.start_byte += offset
                child.end_byte += offset
                root.add(child)
        except SyntaxError as exc:
            err = Node("ERROR", offset, offset + nbytes, named=True, text=chunk)
            root.add(err)
            errors.append((offset, str(exc)))
        offset += nbytes
    return root, errors


# ---------------------------------------------------------------------------
# 5. Editor features on top: highlighting + tags
# ---------------------------------------------------------------------------

HIGHLIGHT_QUERY = """
(function_definition name: (identifier) @function)
(class_definition name: (identifier) @type)
"def" @keyword
"class" @keyword
"return" @keyword
"import" @keyword
(constant) @number
"""

COLORS = {"keyword": "\033[35m", "function": "\033[34m",
          "type": "\033[32m", "number": "\033[33m"}
RESET = "\033[0m"


def highlight(source, root):
    spans = []
    for _pat, caps in run_query(parse_query(HIGHLIGHT_QUERY), root, source):
        for name, nodes in caps.items():
            for n in nodes:
                spans.append((n.start_byte, n.end_byte, COLORS.get(name, "")))
    spans.sort()
    out, pos = [], 0
    for s, e, color in spans:
        if s < pos:
            continue
        b = source.encode()
        out.append(b[pos:s].decode())
        out.append(color + b[s:e].decode() + RESET)
        pos = e
    out.append(source.encode()[pos:].decode())
    return "".join(out)


TAGS_QUERY = """
(function_definition name: (identifier) @name) @definition.function
(class_definition name: (identifier) @name) @definition.class
(call func: (identifier) @name) @reference.call
"""


def tags(source, root):
    rows = []
    for _pat, caps in run_query(parse_query(TAGS_QUERY), root, source):
        for cap, nodes in caps.items():
            if cap.startswith("definition") or cap.startswith("reference"):
                name = caps.get("name", [None])[0]
                node = nodes[0]
                rows.append((name.text if name else "?",
                             cap, node.start_point(source)))
    return rows


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

SOURCE = '''import math

def area(radius):
    return math.pi * radius * radius

class Circle:
    def __init__(self, radius):
        self.radius = radius

print(area(3))
'''

BROKEN = '''def good(x):
    return x + 1

def broken(x)
    return x +

print(good(2))
'''


def main():
    print("== 1. concrete tree (named + anonymous nodes) ==")
    root = parse(SOURCE)
    print(root.sexp())
    fn = root.children[1]
    print("function node:", fn.type, "named children:",
          [c.type for c in fn.named_children()])
    print("all children (concrete):",
          [c.type for c in fn.children])
    print("field 'name':", fn.child_by_field_name("name").text)
    print("start point of fn:", fn.start_point(SOURCE),
          "end point:", fn.end_point(SOURCE))

    print("\n== 2. queries: captures + predicates ==")
    q = parse_query('''
        (function_definition name: (identifier) @name)
        (call func: (identifier) @name) @reference.call
        (identifier) @name
        (#eq? @name "radius")
    ''')
    for _pat, caps in run_query(q, root, SOURCE):
        print({k: [n.text for n in v] for k, v in caps.items()})

    print("\n== 3. incremental re-parse ==")
    old = parse(SOURCE)
    # edit: change `radius * radius` to `radius ** 2` inside area()
    start = SOURCE.index("radius * radius")
    new_source, edit = apply_edit(SOURCE, start,
                                  start + len("radius * radius"), "radius ** 2")
    new_root = parse(new_source)
    reused, total = count_reused(old, new_root, edit)
    print("edit:", edit)
    print(f"subtrees reused: {reused}/{total} "
          f"({100 * reused // total}% untouched by the edit)")
    assert reused > total // 2, "most of the tree must survive a small edit"
    assert "radius ** 2" in new_root.children[1].text

    print("\n== 4. error recovery ==")
    rec_root, errors = parse_with_recovery(BROKEN)
    print("errors:", errors)
    print("recovered tree:")
    print(rec_root.sexp())
    good = [c for c in rec_root.children if c.type == "function_definition"]
    err = [c for c in rec_root.children if c.type == "ERROR"]
    assert len(good) == 1 and len(err) == 1, "one good fn + one ERROR node"
    print("good definitions survived:", [c.child_by_field_name("name").text
                                         for c in good])

    print("\n== 5. highlighting (ANSI colours) ==")
    print(highlight(SOURCE, root))

    print("== 6. tags (code navigation) ==")
    for name, role, point in tags(SOURCE, root):
        print(f"  {name:10s} | {role:20s} | {point}")

    print("\nAll checks passed.")


if __name__ == "__main__":
    main()
