"""Document model: finds HADK tables, columns, lists and values in project Markdown, independent of language.

Recognition order (docs/architecture.md, "Language"): anchor → canonical English label → label of the project's
document locale pack → built-in legacy-ru vocabulary (the 2.x strings). Validators work with column IDs only.

  vocab(locale)                    → Vocab for a document locale (BCP-47 tag; "en" = canonical only)
  find_tables(text, table_id, v)   → [Table]
  find_list(text, list_id, v)      → (items {key: (value, how)}, malformed [key], section_how) or None
  anchor_problems(text, v)         → [(line, message_id, params)] — unknown / malformed / misplaced anchors

Python 3.9+, standard library only.
"""

import json
import os
import re

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOW = ("anchored", "canonical", "locale-alias", "legacy-fallback")
TABLE_ANCHOR = re.compile(r"^\s*<!--\s*hadk:table=([^\s]+)\s*-->\s*$")
COL_ANCHOR = re.compile(r"<!--\s*hadk:col=([^\s]+)\s*-->")
KEY_ANCHOR = re.compile(r"<!--\s*hadk:key=([^\s]+)\s*-->")
LIST_ANCHOR = re.compile(r"^\s*<!--\s*hadk:list=([^\s]+)\s*-->\s*$")
ANY_ANCHOR = re.compile(r"<!--\s*hadk:([a-z]+)=?([^\s>]*)\s*-->")
COMMENT = re.compile(r"<!--.*?-->")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9.\-]*$")
SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def _load(*parts):
    with open(os.path.join(KIT, *parts), encoding="utf-8") as fh:
        return json.load(fh)


def schema():
    return _load("schema", "documents.json")


def norm(label):
    """Label for comparison: no comments, no emphasis, lower case, single spaces."""
    s = COMMENT.sub("", label or "").replace("*", "").replace("`", "")
    return re.sub(r"\s+", " ", s).strip().lower()


class Vocab:
    """Canonical schema plus aliases of one document locale and the legacy-ru vocabulary."""

    def __init__(self, locale="en"):
        self.locale = locale
        self.schema = schema()
        self.layers = [("canonical", self._canonical())]
        base = (locale or "en").split("-")[0]  # a regional tag (de-AT) uses its base pack (de)
        if base != "en" and os.path.isfile(os.path.join(KIT, "locales", base, "pack.json")):
            self.layers.append(("locale-alias", _aliases(load_pack(base))))
        self.layers.append(("legacy-fallback", _aliases(load_pack("ru", "legacy.json"))))

    def _canonical(self):
        s = self.schema
        out = {"columns": {}, "values": {}, "sections": {}, "keys": {}}
        for tid, t in s["tables"].items():
            out["columns"][tid] = {cid: [c["label"]] for cid, c in t["columns"].items()}
            if t.get("heading"):
                out["sections"][tid] = [t["heading"]]
        for lid, l in s["lists"].items():
            out["sections"][lid] = [l["heading"]]
            out["keys"][lid] = {k: [v] for k, v in l["keys"].items()}
        for vid, vals in s["values"].items():
            out["values"][vid] = {k: list(v) for k, v in vals.items()}
        return out

    def _match(self, kind, scope, text):
        n = norm(text)
        for how, layer in self.layers:
            for key, labels in layer[kind].get(scope, {}).items():
                for lab in labels:
                    lab = lab.lower()
                    if (lab.endswith("*") and n.startswith(lab[:-1])) or n == lab:
                        return key, how
        return None, None

    def column(self, table_id, label):
        m = COL_ANCHOR.search(label or "")
        if m:
            cid = m.group(1)
            return (cid, "anchored") if cid in self.schema["tables"][table_id]["columns"] else (None, "bad-anchor")
        return self._match("columns", table_id, label)

    def value(self, vocab_id, text):
        """Canonical value of a vocabulary (direction, priority, …) or None."""
        return self._match("values", vocab_id, text)[0]

    def section(self, sid, heading):
        """Does a heading name this table/list section? (how) or None. Leading numbering "4." is ignored."""
        n = re.sub(r"^\d+(\.\d+)*\.?\s+", "", norm(heading))
        for how, layer in self.layers:
            for lab in layer["sections"].get(sid, []):
                lab = lab.lower()
                if (lab.endswith("*") and n.startswith(lab[:-1])) or n == lab or n.split(" — ")[0] == lab:
                    return how
        return None

    def list_key(self, list_id, label):
        m = KEY_ANCHOR.search(label or "")
        if m:
            k = m.group(1)
            return (k, "anchored") if k in self.schema["lists"][list_id]["keys"] else (None, "bad-anchor")
        return self._match("keys", list_id, label)


class PackError(Exception):
    """A language pack outside the contract (schema, core range, unknown IDs, empty or colliding aliases)."""


def _version_ok(spec, version):
    def t(v):
        return tuple(int(x) for x in v.split("."))[:3] + (0,) * (3 - len(v.split(".")))
    for part in (spec or "").split(","):
        m = re.match(r"^\s*(>=|<=|<|>|==)\s*([\d.]+)\s*$", part)
        if not m:
            return False
        op, v = m.groups()
        a, b = t(version), t(v)
        if not {">=": a >= b, "<=": a <= b, "<": a < b, ">": a > b, "==": a == b}[op]:
            return False
    return True


def pack_problems(lang, name="pack.json"):
    """[problem] of a language pack: schema, locale, core range (pack.json), known IDs, non-empty aliases,
    collisions — one normalized label naming two columns of a table, two keys of a list or two values."""
    try:
        p = _load("locales", lang, name)
    except (OSError, ValueError) as e:
        return [f"{lang}/{name}: unreadable: {e}"]
    out, s = [], schema()
    if p.get("schema") != 1 or p.get("locale") != lang:
        out.append(f"{lang}/{name}: schema must be 1 and locale '{lang}'")
    if name == "pack.json":
        core = open(os.path.join(KIT, "VERSION"), encoding="utf-8").read().strip()
        if not _version_ok(p.get("core", ""), core):
            out.append(f"{lang}/{name}: core range '{p.get('core')}' does not include {core}")
    a = p.get("aliases", {})

    def labels_ok(where, labels):
        if not isinstance(labels, list) or not labels or not all(isinstance(x, str) and x.strip() for x in labels):
            out.append(f"{lang}/{name}: {where}: a non-empty list of non-empty labels expected")
            return False
        return True

    for tid, cols in a.get("columns", {}).items():
        t = s["tables"].get(tid)
        if not t:
            out.append(f"{lang}/{name}: unknown table {tid}")
            continue
        seen = {norm(c["label"]): cid for cid, c in t["columns"].items()}
        for cid, labels in cols.items():
            if cid not in t["columns"]:
                out.append(f"{lang}/{name}: unknown column {tid}/{cid}")
            elif labels_ok(f"{tid}/{cid}", labels):
                for lab in labels:
                    k = norm(lab)
                    if seen.get(k, cid) != cid:
                        out.append(f"{lang}/{name}: '{lab}' names both {seen[k]} and {cid} in {tid}")
                    seen.setdefault(k, cid)
    for lid, keys in a.get("keys", {}).items():
        l = s["lists"].get(lid)
        if not l:
            out.append(f"{lang}/{name}: unknown list {lid}")
            continue
        seen = {norm(v): k for k, v in l["keys"].items()}
        for k, labels in keys.items():
            if k not in l["keys"]:
                out.append(f"{lang}/{name}: unknown key {lid}/{k}")
            elif labels_ok(f"{lid}/{k}", labels):
                for lab in labels:
                    if seen.get(norm(lab), k) != k:
                        out.append(f"{lang}/{name}: '{lab}' names both {seen[norm(lab)]} and {k} in {lid}")
                    seen.setdefault(norm(lab), k)
    known_vocab = set(s["values"]) | {"yes-no"}
    for vid, vals in a.get("values", {}).items():
        if vid not in known_vocab:
            out.append(f"{lang}/{name}: unknown value vocabulary {vid}")
            continue
        seen = {}
        for k, labels in vals.items():
            if labels_ok(f"{vid}/{k}", labels):
                for lab in labels:
                    if seen.get(norm(lab), k) != k:
                        out.append(f"{lang}/{name}: '{lab}' names both {seen[norm(lab)]} and {k} in {vid}")
                    seen.setdefault(norm(lab), k)
    for sid, labels in a.get("sections", {}).items():
        if sid not in s["tables"] and sid not in s["lists"]:
            out.append(f"{lang}/{name}: unknown section {sid}")
        else:
            labels_ok(f"sections/{sid}", labels)
    for key, labels in a.get("crosswalk", {}).items():
        if key not in s["crosswalk"]:
            out.append(f"{lang}/{name}: unknown crosswalk key {key}")
        else:
            labels_ok(f"crosswalk/{key}", labels)
    return out


def load_pack(lang, name="pack.json"):
    problems = pack_problems(lang, name)
    if problems:
        raise PackError("; ".join(problems))
    return _load("locales", lang, name)


def _aliases(pack):
    a = pack.get("aliases", {})
    return {"columns": a.get("columns", {}), "values": a.get("values", {}),
            "sections": a.get("sections", {}), "keys": a.get("keys", {})}


def vocab(locale):
    return Vocab(locale)


# ───────────────────────── Markdown ─────────────────────────

def strip_fences(lines):
    out, fence = [], False
    for line in lines:
        if re.match(r"\s*(```|~~~)", line):
            fence = not fence
            out.append("")
            continue
        out.append("" if fence else line)
    return out


def split_row(line):
    """Cells of a table row: honors \\| and `…|…`; outer pipes optional."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, cur, code, i = [], "", False, 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if ch == "`":
            code = not code
        if ch == "|" and not code:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
        i += 1
    cells.append(cur.strip())
    return cells


class Table:
    """A recognized table: id, how it was identified, column map, rows keyed by column ID (unknown columns by
    their raw label), line of the header (1-based), and width problems [(line, cells, header_cells)]."""

    def __init__(self, tid, how, cols, rows, line, wide, heading):
        self.id, self.how, self.cols, self.rows, self.line, self.wide, self.heading = tid, how, cols, rows, line, wide, heading

    def has(self, cid):
        return cid in self.cols.values()


def raw_tables(text):
    """[(line_index, header_cells, [row_cells], anchor_or_None, heading)] for every Markdown table."""
    lines = strip_fences(text.splitlines())
    out, i, heading = [], 0, ""
    while i < len(lines) - 1:
        if re.match(r"#{1,6}\s", lines[i]):
            heading = lines[i].lstrip("#").strip()
        if "|" in lines[i] and SEP.match(lines[i + 1]):
            head = split_row(lines[i])
            rows, j = [], i + 2
            while j < len(lines) and "|" in lines[j] and lines[j].strip():
                rows.append((j, split_row(lines[j])))
                j += 1
            m = TABLE_ANCHOR.match(lines[i - 1]) if i > 0 else None
            out.append((i, head, rows, m.group(1) if m else None, heading))
            i = j
        else:
            i += 1
    return out


def _identify(v, tid, head, anchor, heading):
    """How a raw table is identified as tid, or None."""
    t = v.schema["tables"][tid]
    if anchor:
        return "anchored" if anchor == tid else None
    hows = []
    if t.get("heading"):
        h = v.section(tid, heading)
        if not h:
            return None
        hows.append(h)
    if t.get("detect"):
        found = {}
        for cell in head:
            cid, how = v.column(tid, cell)
            if cid:
                found[cid] = how
        if not all(c in found for c in t["detect"]):
            return None
        hows += [found[c] for c in t["detect"]]
    if not hows:
        return None
    return max(hows, key=HOW.index)


def identify(v, kind, head, anchor, heading):
    """The table ID of a raw table among the tables of a document kind, or None."""
    for tid in _tables_of_kind(v, kind):
        if _identify(v, tid, head, anchor, heading):
            return tid
    return None


def find_tables(text, tid, v):
    out = []
    for i, head, rows, anchor, heading in raw_tables(text):
        how = _identify(v, tid, head, anchor, heading)
        if not how:
            continue
        cols = {}
        for k, cell in enumerate(head):
            cid, _ = v.column(tid, cell)
            cols[k] = cid or norm(cell) or f"#{k}"
        data, wide = [], []
        for j, cells in rows:
            if len(cells) > len(head):
                wide.append((j + 1, len(cells), len(head)))
            cells = cells + [""] * (len(head) - len(cells))
            data.append({cols[k]: cells[k] for k in range(len(head))})
        out.append(Table(tid, how, cols, data, i + 1, wide, heading))
    return out


def column_hows(text, tid, v):
    """[(column_label, how)] for every recognized column of every tid table — for doctor counters."""
    out = []
    for i, head, rows, anchor, heading in raw_tables(text):
        if not _identify(v, tid, head, anchor, heading):
            continue
        for cell in head:
            cid, how = v.column(tid, cell)
            if cid:
                out.append((cell, how))
    return out


def find_list(text, lid, v):
    """Section list "- Key: value" (vision: interfaces by number) → ({key: (value, how)}, section_how) or None.
    The section is found by its anchor (`<!-- hadk:list=… -->` inside it) or its heading; it ends at the next heading."""
    lines = strip_fences(text.splitlines())
    items, how, inside = {}, None, False
    for line in lines:
        if re.match(r"#{1,6}\s", line):
            if inside and items:
                break
            h = v.section(lid, line.lstrip("#").strip())
            inside, how = bool(h), h
            continue
        la = LIST_ANCHOR.match(line)
        if la:
            if la.group(1) == lid:
                inside, how = True, "anchored"
            continue
        if not inside:
            continue
        m = re.match(r"\s*-\s*(.+?):\s*(.*?)\s*$", COMMENT.sub("", line))
        if not m:
            continue
        key, khow = v.list_key(lid, line if KEY_ANCHOR.search(line) else m.group(1))
        if key:
            items[key] = (m.group(2), khow)
    return (items, how) if how else None


LOOSE_ANCHOR = re.compile(r"<!--\s*hadk\s*:\s*[a-z]")
STRICT_ANCHOR = re.compile(r"<!-- ?hadk:(table|col|key|list|start|end)(?:=([a-z0-9][a-z0-9.\-]*))? ?-->")


def anchor_problems(text, v, kind=None):
    """Malformed, unknown, misplaced, duplicate and foreign hadk anchors → [(line, message_id, params)].
    kind — the document kind (vision, interfaces, …, crosswalk, as-built); anchors of another kind are foreign."""
    out = []
    lines = text.splitlines()
    tables, lists = v.schema["tables"], v.schema["lists"]
    headers = {i: (head, anchor, heading) for i, head, rows, anchor, heading in raw_tables(text)}
    seen_t, seen_l, cur_list, list_keys = {}, {}, None, {}
    for n, line in enumerate(lines, 1):
        if re.match(r"#{1,6}\s", line):
            h = line.lstrip("#").strip()
            cur_list = next((lid for lid in lists if v.section(lid, h)), None)
        good = [m for m in STRICT_ANCHOR.finditer(line)]
        if len(LOOSE_ANCHOR.findall(line)) != len(good):
            out.append((n, "anchor.malformed", {"anchor": line.strip()[:80]}))
        cols_here = []
        for m in good:
            what, val, a = m.group(1), m.group(2), m.group(0)
            if what in ("start", "end"):
                continue
            if not val:
                out.append((n, "anchor.malformed", {"anchor": a}))
            elif what == "table":
                if val not in tables:
                    out.append((n, "anchor.unknown", {"anchor": a}))
                elif kind and tables[val]["document"] != kind:
                    out.append((n, "anchor.wrong-document", {"anchor": a, "document": tables[val]["document"]}))
                elif n not in headers:
                    out.append((n, "anchor.misplaced", {"anchor": a}))
                elif val in seen_t:
                    out.append((n, "anchor.duplicate", {"anchor": a, "first": seen_t[val]}))
                seen_t.setdefault(val, n)
            elif what == "list":
                if val not in lists:
                    out.append((n, "anchor.unknown", {"anchor": a}))
                elif kind and lists[val]["document"] != kind:
                    out.append((n, "anchor.wrong-document", {"anchor": a, "document": lists[val]["document"]}))
                elif val in seen_l:
                    out.append((n, "anchor.duplicate", {"anchor": a, "first": seen_l[val]}))
                else:
                    cur_list = val
                seen_l.setdefault(val, n)
            elif what == "col":
                if n - 1 not in headers:
                    out.append((n, "anchor.misplaced", {"anchor": a}))
                    continue
                head, tanchor, heading = headers[n - 1]
                tid = tanchor if tanchor in tables else (identify(v, kind, head, None, heading) if kind else None)
                if not tid:
                    out.append((n, "anchor.misplaced", {"anchor": a}))
                elif val not in tables[tid]["columns"]:
                    out.append((n, "anchor.wrong-table", {"anchor": a, "table": tid}))
                elif val in cols_here:
                    out.append((n, "anchor.duplicate", {"anchor": a, "first": n}))
                cols_here.append(val)
            elif what == "key":
                if not cur_list or not re.match(r"\s*-\s*[^:]+:", line):
                    out.append((n, "anchor.misplaced", {"anchor": a}))
                elif val not in lists[cur_list]["keys"]:
                    out.append((n, "anchor.unknown", {"anchor": a}))
                elif val in list_keys.setdefault(cur_list, {}):
                    out.append((n, "anchor.duplicate", {"anchor": a, "first": list_keys[cur_list][val]}))
                else:
                    list_keys[cur_list][val] = n
    return out


# ───────────────────────── crosswalk, ADR ─────────────────────────

def crosswalk_keys(card, v):
    """Artifact keys named in a crosswalk "Map" cell: key anchor, else needles (canonical, locale, legacy)."""
    m = KEY_ANCHOR.search(card or "")
    if m:
        return [m.group(1)] if m.group(1) in v.schema["crosswalk"] else []
    n = card.lower()
    keys = []
    for how, layer in v.layers:
        src = v.schema["crosswalk"] if how == "canonical" else layer.get("crosswalk", {})
        for key, needles in src.items():
            if key not in keys and any(x.lower() in n for x in needles):
                keys.append(key)
    return keys


ADR_HASH_ALGORITHM = "sha256-body-v1"  # body = all lines except status and superseded-by field lines
_FIELD = re.compile(r"^\s*(?:-\s*)?\*\*([^*]+?):\*\*\s*(.*?)\s*$")


def _field_lines(lines, v, field):
    """[(index, value)] of "**Label:** value" lines for an ADR field (status / superseded-by) in the first 15 lines."""
    out = []
    for i, line in enumerate(lines[:15]):
        m = _FIELD.match(line)
        if m and v.value("adr-field", m.group(1)) == field:
            out.append((i, m.group(2)))
    return out


def adr_status(lines, v):
    """(index, status text) of the first status line, or None."""
    f = _field_lines(lines, v, "status")
    return f[0] if f else None


def adr_superseded_by(lines, v):
    """ADR-NNNN that supersedes this one: the superseded-by field, or the 2.x inline form "<superseded> ADR-NNNN" in the status."""
    for _, val in _field_lines(lines, v, "superseded-by") + _field_lines(lines, v, "status"):
        m = re.search(r"ADR-\d{4}", val)
        if m:
            return m.group(0)
    return None


def adr_body_hash(lines, v):
    """SHA-256 of the body without status and superseded-by lines. For 2.x files (status only) it equals the hash
    2.x recorded, so old baselines stay valid."""
    import hashlib
    skip = {lines[i] for i, _ in _field_lines(lines, v, "status") + _field_lines(lines, v, "superseded-by")}
    body = "\n".join(l for l in lines if l not in skip)
    return hashlib.sha256(body.encode()).hexdigest()


# ───────────────────────── project documents, anchors, counters ─────────────────────────

DEFAULTS = {
    "vision": "docs/vision.md", "requirements": "docs/requirements.md",
    "interfaces": "docs/interfaces.md", "architecture": "docs/architecture.md",
    "register": "docs/register.md", "candidates": "docs/candidates.md",
    "test-plan": "docs/test-plan.md", "assembly": "docs/assembly-register.csv",
    "audit": "docs/audit", "as-built": "docs/as-built", "pinmap": "docs/pinmap.csv",
    "decisions": "docs/decisions.md", "evaluation": "docs/evaluation-log.md", "features": "docs/features.md",
}
MARKDOWN_DOCS = ("vision", "requirements", "interfaces", "architecture", "register", "candidates", "test-plan",
                 "decisions", "evaluation", "features")


def crosswalk_path(project):
    p = os.path.join(project, ".hadk", "crosswalk.md")
    return p if os.path.exists(p) else os.path.join(project, "docs", "process-crosswalk.md")  # 1.x path


def docs_path(project, p):
    """Crosswalk path → project-relative path under docs/, or None when it leaves docs/ (`..`, a symlink)."""
    p = os.path.normpath(p if p.startswith("docs/") else "docs/" + p)
    base = os.path.realpath(os.path.join(project, "docs"))
    real = os.path.realpath(os.path.join(project, p))
    inside = p.startswith("docs" + os.sep) and real.startswith(base + os.sep)
    return p if inside else None


def project_docs(project, v):
    """{key: absolute path} — defaults overridden by the crosswalk (a row naming exactly one artifact)."""
    paths = dict(DEFAULTS)
    cw = crosswalk_path(project)
    if os.path.exists(cw):
        for t in find_tables(open(cw, encoding="utf-8").read(), "cross.map", v):
            for r in t.rows:
                m = re.search(r"`([^`]+)`", r.get("cw.project", ""))
                keys = crosswalk_keys(r.get("cw.map", ""), v)
                if m and len(keys) == 1:
                    paths[keys[0]] = docs_path(project, m.group(1)) or paths[keys[0]]
    return {k: os.path.join(project, p) for k, p in paths.items()}


def markdown_files(project, v):
    """[(document kind, path)] of existing project Markdown the schema knows (ADRs are never included)."""
    docs = project_docs(project, v)
    out = [(k, docs[k]) for k in MARKDOWN_DOCS if os.path.isfile(docs[k])]
    d = docs["as-built"]
    out += [("as-built", os.path.join(d, f)) for f in sorted(os.listdir(d)) if re.match(r"SN-.+\.md$", f)] \
        if os.path.isdir(d) else []
    cw = crosswalk_path(project)
    if os.path.isfile(cw):
        out.append(("crosswalk", cw))
    return out


def _tables_of_kind(v, kind):
    return [tid for tid, t in v.schema["tables"].items() if t["document"] == kind]


def stats(text, v, kind):
    """Counter {how: n} over recognized tables, columns and list items of one document."""
    from collections import Counter
    c = Counter()
    for tid in _tables_of_kind(v, kind):
        for t in find_tables(text, tid, v):
            c["table:" + t.how] += 1
        for _, how in column_hows(text, tid, v):
            c["column:" + how] += 1
    for lid, l in v.schema["lists"].items():
        if l["document"] == kind:
            found = find_list(text, lid, v)
            if found:
                c["list:" + found[1]] += 1
                for _, (_, how) in found[0].items():
                    c["column:" + how] += 1
    return c


def anchorize(text, v, kind):
    """Text with table/column/list anchors added to everything recognized without them → (new_text, n_changes).
    Recognition is the same as for validation; nothing else in the text changes."""
    lines = text.split("\n")
    inserts, edits = {}, {}
    for tid in _tables_of_kind(v, kind):
        for i, head, rows, anchor, heading in raw_tables(text):
            if not _identify(v, tid, head, anchor, heading):
                continue
            if not anchor:
                inserts[i] = f"<!-- hadk:table={tid} -->"
            cells = split_row(lines[i])
            new = []
            for cell in cells:
                cid, how = v.column(tid, cell)
                new.append(f"{cell} <!-- hadk:col={cid} -->" if cid and how != "anchored" else cell)
            if new != cells:
                edits[i] = "| " + " | ".join(c.replace("|", "\\|") for c in new) + " |"
    for lid, l in v.schema["lists"].items():
        if l["document"] != kind:
            continue
        found = find_list(text, lid, v)
        if not found or found[1] == "anchored" and all(h == "anchored" for _, h in found[0].values()):
            continue
        heading_idx, inside = None, False
        for i, line in enumerate(lines):
            if re.match(r"#{1,6}\s", line):
                if inside:
                    break
                inside = bool(v.section(lid, line.lstrip("#").strip()))
                heading_idx = i if inside else heading_idx
                continue
            if inside:
                m = re.match(r"\s*-\s*(.+?):\s*(.*?)\s*$", COMMENT.sub("", line))
                if m and not KEY_ANCHOR.search(line):
                    key, _ = v.list_key(lid, m.group(1))
                    if key:
                        edits[i] = f"{line.rstrip()} <!-- hadk:key={key} -->"
        if found[1] != "anchored" and heading_idx is not None:
            inserts[heading_idx + 1] = f"<!-- hadk:list={lid} -->"
    if not inserts and not edits:
        return text, 0
    out = []
    for i, line in enumerate(lines):
        if i in inserts:
            out.append(inserts[i])
        out.append(edits.get(i, line))
    return "\n".join(out), len(inserts) + len(edits)
