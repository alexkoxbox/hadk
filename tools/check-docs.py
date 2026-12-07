#!/usr/bin/env python3
"""Check project documents against the process map (§9) and the templates.

Checks structure and the presence of evidence, not engineering content: artifacts required by the gate and
target, the ICD (counts from vision, core columns of PORT/CTRL/IND/SVC/IF, unique IDs), dangling REQ/TEST
references, the trace of critical requirements, `N/A` without a reason, candidate verdicts, the assembly
configuration register ↔ refdes, pinmap ↔ board nets, platform budgets, FW baseline in as-built, kill criteria,
the decision index, the evaluation log, immutability of accepted ADRs, output baselines (--manifest), anchors.

Usage:
  check-docs.py <project> [--gate A|B|C|D|E] [--target <target>] [--snapshot <.epro2> [--design …] [--pcb …]]
                [--manifest <json>] [--freeze-adr] [--advisory] [--json]

Gate targets (GATE_TARGETS): A — platform | schematic; B — pcb | panel | case | lock | fw; E — release.
Required evidence — EVIDENCE[(gate, target)]. Documents are recognized in any language (tools/docmodel.py):
anchor → canonical English label → the project's document_locale pack → legacy-ru. File names come from
.hadk/crosswalk.md (one artifact per row, first `path` in the "In the project" column), otherwise the defaults.
Results carry rule IDs of rules/registry.json and message IDs of locales/en/messages.json; project rule modes
are applied (tools/rules.py). Exit code: 1 — FAIL/MISSING (--advisory → 0); 2 — broken settings or tool error.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "easyeda")]
import docmodel as DM  # noqa: E402
from results import Collector  # noqa: E402

DEFAULTS = {
    "vision": "docs/vision.md", "requirements": "docs/requirements.md",
    "interfaces": "docs/interfaces.md", "architecture": "docs/architecture.md",
    "register": "docs/register.md", "candidates": "docs/candidates.md",
    "test-plan": "docs/test-plan.md", "assembly": "docs/assembly-register.csv",
    "audit": "docs/audit", "as-built": "docs/as-built", "pinmap": "docs/pinmap.csv",
    "decisions": "docs/decisions.md", "evaluation": "docs/evaluation-log.md",
}
FOLDERS = ("audit", "as-built")  # crosswalk artifacts that are folders
GATE_TARGETS = {"A": ("platform", "schematic"), "B": ("pcb", "panel", "case", "lock", "fw"),
                "C": (), "D": (), "E": ("release",)}
DEFAULT_TARGET = {"A": "schematic", "E": "release"}
_B_DOCS = ["vision", "requirements", "interfaces", "architecture", "register", "test-plan"]
EVIDENCE = {  # (gate, target) → required artifacts; special checks run in main()
    ("A", "platform"): ["vision", "requirements", "interfaces", "architecture", "register"],
    ("A", "schematic"): ["vision", "requirements", "interfaces", "architecture", "register"],
    ("B", "pcb"): _B_DOCS + ["candidates", "audit", "assembly"],
    ("B", "panel"): _B_DOCS,
    ("B", "case"): _B_DOCS,
    ("B", "lock"): ["requirements", "architecture", "test-plan"],
    ("B", "fw"): ["requirements", "architecture", "test-plan"],
    ("B", None): _B_DOCS + ["candidates"],
    ("C", None): ["test-plan", "as-built"],
    ("D", None): ["requirements", "test-plan", "as-built"],
    ("E", "release"): ["requirements", "test-plan", "as-built", "assembly"],
}
AUDIT_NEEDS = {"pcb": ["footprints.csv", "polarity.csv", "testpoints.csv", "connectors.csv"]}
ICD = {"icd.port": "PORT", "icd.ctrl": "CTRL", "icd.ind": "IND", "icd.svc": "SVC", "icd.if": "IF"}
ICD_RULE = {"icd.port": "icd.port", "icd.ctrl": "icd.ctrl", "icd.ind": "icd.ind", "icd.svc": "icd.svc", "icd.if": "icd.if"}
VISION_RULE = {"service": "icd.svc", "controls": "icd.ctrl", "indicators": "icd.ind"}  # others → icd.vision
PLACEHOLDERS = {"", "—", "–", "-", "?", "…", "...", "tbd", "todo", "n/a", "na", "x"}
MOUNTS = {"solder", "socket", "dnp", "off-board"}
PIN_DIRECTIONS = {"in", "out", "io", "power", "analog", "nc"}
SAFE_STATE_NEEDED = {"out", "io"}
PINMAP_CORE = ["refdes", "pad", "net", "signal", "function", "direction"]
MONEY_GATE = re.compile(r"A/platform|\bB\b|\bB/|\bE\b")
DECISION = re.compile(r"(ADR-\d{4}|[^\W\d_][\w-]*\s+\d{4}-\d{2}-\d{2})")  # ADR or "<owner> YYYY-MM-DD"

R = Collector()
V = None  # docmodel.Vocab of the project's document locale


def res(rule, subject, status, msg="", **params):
    R.add(rule, subject, status, msg, **params)


def filled(v):
    s = (v or "").strip().lower()
    return s not in PLACEHOLDERS and not V.value("placeholder", s)


def na_with_reason(v):
    m = re.match(r"^\s*N/A\s*[:—–-]?\s*(.*)$", v or "", re.I)
    return bool(m) and len(m.group(1).split()) >= 3


def ok_cell(v):
    return filled(v) or na_with_reason(v)


def read(path):
    return open(path, encoding="utf-8").read() if path and os.path.isfile(path) else None


def rel(path, project):
    return os.path.relpath(path, project)


def tables_of(text, tid):
    """Recognized tables of a document; width problems → docs.tables."""
    found = DM.find_tables(text, tid, V) if text else []
    for t in found:
        for line, n, w in t.wide:
            res("docs.tables", f"{tid}:{line}", "FAIL", "table.too-wide", cells=n, header=w)
    return found


def first_table(text, tid):
    t = tables_of(text, tid)
    return t[0] if t else None


def missing_cols(t, tid, only_required=True):
    cols = DM.schema()["tables"][tid]["columns"]
    return [c["label"] for cid, c in cols.items() if (c.get("required") or not only_required) and not t.has(cid)]


def required_ids(tid):
    return [cid for cid, c in DM.schema()["tables"][tid]["columns"].items() if c.get("required")]


def label(tid, cid):
    return DM.schema()["tables"][tid]["columns"][cid]["label"]


# ───────────────────────── paths ─────────────────────────

def resolve(project):
    paths = dict(DEFAULTS)
    cw = os.path.join(project, ".hadk/crosswalk.md")
    if not os.path.exists(cw):  # 1.x path
        cw = os.path.join(project, "docs/process-crosswalk.md")
    if os.path.exists(cw):
        res("docs.crosswalk", rel(cw, project), "PASS")
        for t in tables_of(open(cw, encoding="utf-8").read(), "cross.map"):
            for r in t.rows:
                card, mine = r.get("cw.map", ""), r.get("cw.project", "")
                m = re.search(r"`([^`]+)`", mine)
                keys = DM.crosswalk_keys(card, V)
                if not m or len(keys) != 1:  # a path is taken only from a row naming exactly one artifact
                    continue
                p = DM.docs_path(project, m.group(1))
                if p is None:
                    res("docs.crosswalk", keys[0], "FAIL", "crosswalk.outside-docs", path=m.group(1),
                        default=DEFAULTS[keys[0]])
                    continue
                if keys[0] in FOLDERS and os.path.isfile(os.path.join(project, p)):
                    # a folder artifact mapped to a file: tools would write into it — keep the default folder
                    res("docs.crosswalk", keys[0], "FAIL", "crosswalk.folder-is-file", path=p, default=DEFAULTS[keys[0]])
                    continue
                paths[keys[0]] = p
    else:
        res("docs.crosswalk", ".hadk/crosswalk.md", "MISSING", "crosswalk.missing")
    return {k: os.path.join(project, v) for k, v in paths.items()}


def check_presence(paths, gate, project, target):
    if not os.path.isfile(os.path.join(project, ".hadk", "process.json")):
        res("docs.crosswalk", ".hadk/process.json", "MISSING", "project.not-adopted")
    for key in EVIDENCE.get((gate, target), EVIDENCE.get((gate, None), [])):
        p = paths[key]
        if key == "audit":
            for f in AUDIT_NEEDS.get(target, []):
                q = os.path.join(p, f)
                ok = os.path.isfile(q) and len(open(q, encoding="utf-8").read().splitlines()) > 1
                res("docs.presence", f"audit/{f}", "PASS" if ok else "MISSING", "" if ok else "presence.audit-missing")
        elif key == "as-built":
            sns = [f for f in (sorted(os.listdir(p)) if os.path.isdir(p) else [])
                   if re.match(r"SN-.+\.md$", f) and os.path.getsize(os.path.join(p, f))]
            if sns:
                res("docs.presence", key, "PASS", "presence.found", files=sns)
            else:
                res("docs.presence", key, "MISSING", "presence.as-built-missing")
        elif os.path.isfile(p) and os.path.getsize(p):
            res("docs.presence", key, "PASS", "presence.found", files=[rel(p, project)])
        else:
            res("docs.presence", key, "MISSING", "presence.missing", path=rel(p, project))


# ───────────────────────── anchors ─────────────────────────

def check_anchors(paths, project):
    """docs.anchors over every Markdown document of the project the schema knows (crosswalk and as-built included)."""
    for kind, path in DM.markdown_files(project, V):
        for line, msg, params in DM.anchor_problems(open(path, encoding="utf-8").read(), V, kind):
            res("docs.anchors", f"{rel(path, project)}:{line}", "FAIL", msg, **params)


# ───────────────────────── ICD ─────────────────────────

def check_icd(paths, project):
    icd = read(paths["interfaces"])
    vision = read(paths["vision"])
    want = {}
    if vision is not None:
        lst = DM.find_list(vision, "vision.counts", V)
        items = lst[0] if lst else {}
        for key in DM.schema()["lists"]["vision.counts"]["keys"]:
            if key not in items:
                res("icd.vision", f"vision/{key}", "MISSING", "vision.count-missing")
                continue
            n = re.fullmatch(r"\s*(\d+)\s*(\(.*\))?\s*", items[key][0])
            if n:
                want[key] = int(n.group(1))
            else:
                res("icd.vision", f"vision/{key}", "FAIL", "vision.count-malformed")
    if icd is None:
        return {}
    tabs = {}
    for tid, name in ICD.items():
        t = first_table(icd, tid)
        tabs[tid] = t
        rule = ICD_RULE[tid]
        if t is None:
            res(rule, name, "MISSING", "icd.section-missing", section=name)
            continue
        absent = missing_cols(t, tid)
        if absent:
            res(rule, name, "FAIL", "table.core-columns-missing", columns=absent)
        if not t.rows:
            res(rule, name, "MISSING", "icd.table-empty")
            continue
        idc = f"{tid.split('.')[1]}.id"
        for r in t.rows:
            rid = r.get(idc) or "?"
            if na_with_reason(rid):
                res(rule, f"{name}/N/A", "N/A", "row.na", reason=rid)
                continue
            empty = [label(tid, c) for c in required_ids(tid) if t.has(c) and not ok_cell(r.get(c))]
            if empty:
                res(rule, f"{name}/{rid}", "FAIL", "cells.empty", columns=empty)
            else:
                res(rule, f"{name}/{rid}", "PASS")
    seen = {}
    for tid, t in tabs.items():
        idc = f"{tid.split('.')[1]}.id"
        for r in (t.rows if t else []):
            rid = r.get(idc, "")
            if filled(rid) and not na_with_reason(rid):
                if rid in seen:
                    res("icd.unique-id", rid, "FAIL", "icd.duplicate-id", first=ICD[seen[rid]], second=ICD[tid])
                seen[rid] = tid
    if vision is None:
        return tabs
    rows = [r for r in (tabs["icd.port"].rows if tabs.get("icd.port") else []) if not na_with_reason(r.get("port.id"))]
    got = {"in": 0, "out": 0, "send": 0, "return": 0, "power": 0, "?": 0}
    for r in rows:
        got[V.value("direction", r.get("port.direction", "")) or "?"] += 1

    def count(tid):
        return len([r for r in (tabs[tid].rows if tabs.get(tid) else [])
                    if not na_with_reason(r.get(f"{tid.split('.')[1]}.id"))])

    have = {"in": got["in"], "out": got["out"], "power": got["power"], "send-return": min(got["send"], got["return"]),
            "controls": count("icd.ctrl"), "indicators": count("icd.ind"), "service": count("icd.svc")}
    if got["send"] != got["return"]:
        res("icd.sendreturn", "send/return", "FAIL", "icd.sendreturn-unpaired", send=got["send"], ret=got["return"])
    if got["?"]:
        res("icd.port", "PORT/direction", "FAIL", "icd.direction-unknown", count=got["?"])
    for k, n in want.items():
        rule = VISION_RULE.get(k, "icd.vision")
        if have[k] == n:
            res(rule, f"vision/{k}", "PASS")
        else:
            res(rule, f"vision/{k}", "FAIL", "icd.count-mismatch", vision=n, icd=have[k])
    return tabs


# ───────────────────────── requirements, tests, trace ─────────────────────────

def ref_tokens(cell):
    if not filled(cell) or na_with_reason(cell):
        return []
    return [t for t in re.split(r"[,;\s·]+", cell) if t]


def check_refs(paths, tabs, gate, project):
    req_text, tp_text = read(paths["requirements"]), read(paths["test-plan"])
    req_ids, critical, trace = set(), set(), {}
    if req_text is not None:
        mains = tables_of(req_text, "req.main")
        if not mains:
            res("req.table", "*", "FAIL", "req.table-missing")
        for t in mains:
            absent = missing_cols(t, "req.main")
            if absent:
                res("req.table", "*", "FAIL", "table.core-columns-missing", columns=absent)
            if not t.rows:
                res("req.table", "*", "MISSING", "req.table-empty")
            for r in t.rows:
                rid = r.get("req.id", "")
                if not re.fullmatch(r"REQ-[A-Z0-9]+(-[A-Z0-9]+)*", rid.strip()):
                    res("req.table", rid or "?", "FAIL", "req.id-format")
                if rid in req_ids:
                    res("req.table", rid, "FAIL", "id.duplicate")
                req_ids.add(rid)
                if V.value("priority", r.get("req.priority", "")) == "critical":
                    critical.add(rid)
                gaps = [k if k not in t.cols.values() else label("req.main", k)
                        for k in r if k != "req.status" and not filled(r.get(k))]
                if gaps:
                    res("req.fields", rid, "FAIL", "cells.empty", columns=gaps)
                if t.has("req.method") and not re.fullmatch(r"[IADT](\s*\+\s*[IADT])*", r.get("req.method", "").strip()):
                    res("req.method", rid, "FAIL", "req.method-invalid", method=r.get("req.method", ""))
        for t in tables_of(req_text, "req.trace"):
            for r in t.rows:
                trace[r.get("trace.req", "")] = r
    test_ids = set()
    for t in tables_of(tp_text, "test.tests") + tables_of(tp_text, "test.fw"):
        idc = "test.id" if t.id == "test.tests" else "fwtest.id"
        for r in t.rows:
            tid = r.get(idc, "")
            if not filled(tid):
                continue
            if tid in test_ids:
                res("req.test-ids", tid, "FAIL", "id.duplicate")
            test_ids.add(tid)
            for ref in ref_tokens(r.get("test.req", "")):
                if req_text is not None and ref not in req_ids:
                    res("req.refs", f"{tid}→{ref}", "FAIL", "ref.not-in", target="requirements")
    icd_ids = {r.get(f"{tid.split('.')[1]}.id") for tid, t in (tabs or {}).items() if t for r in t.rows}
    arch = read(paths["architecture"]) or ""
    for rid in (sorted(critical) if gate in ("B", "D", "E") else []):
        t = trace.get(rid)
        if not t:
            res("req.trace", rid, "MISSING", "trace.row-missing")
            continue
        gaps = [label("req.trace", c) for c in ("trace.source", "trace.design", "trace.test") if not filled(t.get(c))]
        if gaps:
            res("req.trace", rid, "FAIL", "cells.empty", columns=gaps)
        else:
            res("req.trace", rid, "PASS")
        for did in ref_tokens(t.get("trace.design", "")):
            if did not in icd_ids and not arch.count(did):
                res("req.refs", f"{rid}→{did}", "FAIL", "ref.not-in", target="ICD / architecture.md")
        for tid in ref_tokens(t.get("trace.test", "")):
            if tp_text is not None and tid not in test_ids:
                res("req.refs", f"{rid}→{tid}", "FAIL", "ref.not-in", target="test-plan")
    for tid_, t in (tabs or {}).items():
        if not t:
            continue
        pre = tid_.split(".")[1]
        for r in t.rows:
            for col, known, text, target in ((f"{pre}.req", req_ids, req_text, "requirements"),
                                             (f"{pre}.test", test_ids, tp_text, "test-plan")):
                if text is None:
                    continue
                for ref in ref_tokens(r.get(col, "")):
                    if ref not in known:
                        res("req.refs", f'{r.get(f"{pre}.id")}→{ref}', "FAIL", "ref.not-in", target=target)


def check_placeholders(paths):
    for key in ("vision", "requirements", "interfaces", "architecture", "register", "candidates", "test-plan"):
        text = read(paths[key])
        if not text:
            continue
        kind = {"test-plan": "test-plan"}.get(key, key)
        for i, head, rows, anchor, heading in DM.raw_tables(text):
            tid = DM.identify(V, kind, head, anchor, heading)
            names = [(V.column(tid, c)[0] if tid else None) or DM.norm(c) for c in head]
            for j, cells in rows:
                for col, v in zip(names, cells):
                    if re.match(r"^\s*N/A\b", v or "", re.I) and not na_with_reason(v):
                        res("docs.na-reason", f"{key}:{j + 1}/{col}", "FAIL", "na.no-reason")


def check_candidates(paths, gate, target):
    text = read(paths["candidates"])
    if text is None or gate not in ("B", "E") or (gate == "B" and target not in ("pcb", None)):
        return
    found = tables_of(text, "cand.main")
    if not found:
        res("candidates.verdict", "*", "MISSING", "candidates.no-verdict-column")
    for t in found:
        for r in t.rows:
            name = r.get("cand.id") or "?"
            v = V.value("verdict", r.get("cand.verdict", ""))
            if not v:
                res("candidates.verdict", name, "MISSING", "candidates.verdict-invalid", verdict=r.get("cand.verdict", ""))
            elif not ok_cell(r.get("cand.basis")):
                res("candidates.verdict", name, "MISSING", "candidates.no-basis")
            elif not DECISION.search(r.get("cand.decided", "")):
                res("candidates.verdict", name, "MISSING", "candidates.no-decision")
            else:
                res("candidates.verdict", name, "PASS")


# ───────────────────────── snapshot: assembly, pinmap ─────────────────────────

def load_snapshot(snapshot, design, pcb):
    if not snapshot:
        return None
    import epro2 as ep
    try:
        return ep.Snapshot(snapshot, design=design, pcb=pcb)
    except ep.SnapshotError as e:
        res("assembly.register", "snapshot", "MISSING", "snapshot.unreadable", error=str(e))
        return False


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        return list(rd.fieldnames or []), list(rd)


def check_assembly(paths, s, project):
    if not s:
        return
    import epro2 as ep
    p = paths["assembly"]
    if not os.path.isfile(p):
        res("assembly.register", "*", "MISSING", "assembly.register-missing", path=rel(p, project))
        return
    if not p.endswith(".csv"):
        res("assembly.register", "*", "MISSING", "assembly.register-not-csv", path=rel(p, project))
        return
    reg = {}
    _, rows = read_csv(p)
    for r in rows:
        d = (r.get("refdes") or "").strip()
        if not d:
            res("assembly.register", "?", "FAIL", "assembly.no-refdes")
        elif d in reg:
            res("assembly.register", d, "FAIL", "id.duplicate")
        reg[d] = r
    bom = set(s.pcb) | {d for d in s.sch if str(s.sch[d].get("Add into BOM", "yes")).lower() not in ("no", "false", "0")}
    for d in sorted(bom, key=ep.natural_key):
        r = reg.get(d)
        if not r:
            res("assembly.register", d, "MISSING", "assembly.not-in-register")
        elif any(V.value("undefined", v or "") for v in r.values()) or not filled(r.get("decision_source")):
            res("assembly.register", d, "MISSING", "assembly.undecided")
        elif (r.get("mount") or "").strip().lower() not in MOUNTS:
            res("assembly.register", d, "FAIL", "assembly.mount-invalid", mount=r.get("mount") or "", allowed=sorted(MOUNTS))
        elif not filled(r.get("function")) or not ok_cell(r.get("mpn_default")):
            res("assembly.register", d, "MISSING", "assembly.no-function-mpn")
        else:
            res("assembly.register", d, "PASS")
    for d in sorted(set(reg) - bom, key=ep.natural_key):
        if d:
            res("assembly.register", d, "FAIL", "assembly.not-in-design")
    pm = os.path.join(paths["audit"], "pairs-map.csv")
    declared = {(d, (r.get("paired_refdes") or "").strip()) for d, r in reg.items() if filled(r.get("paired_refdes"))}
    if declared:
        mapped = set()
        if os.path.isfile(pm):
            for r in read_csv(pm)[1]:
                mapped |= {(r["side_a"].strip(), r["side_b"].strip()), (r["side_b"].strip(), r["side_a"].strip())}
        for a, b in sorted(declared):
            if (a, b) not in mapped:
                res("assembly.pairs", f"{a}↔{b}", "MISSING", "assembly.pair-not-mapped")


def board_nets(s, paths):
    """Pad nets: from the EDA snapshot or, without an adapter, from a hand-made audit/pin-nets.csv (refdes,pad,net)."""
    if s:
        return {d: p.get("pin_nets", {}) for d, p in s.pcb.items()}
    f = os.path.join(paths["audit"], "pin-nets.csv")
    if not os.path.isfile(f):
        return None
    out = {}
    for r in read_csv(f)[1]:
        out.setdefault((r.get("refdes") or "").strip(), {})[(r.get("pad") or "").strip()] = (r.get("net") or "").strip()
    return out


def check_pinmap(paths, s, gate, target, project):
    """fw.pinmap: the canon docs/pinmap.csv ↔ pad nets of the board (facts from the snapshot)."""
    p = paths["pinmap"]
    at_gate = gate == "B" and target == "pcb"
    if not os.path.isfile(p):
        if at_gate:
            res("fw.pinmap", "pinmap", "MISSING", "presence.missing", path=rel(p, project))
        return
    head, rows = read_csv(p)
    absent = [c for c in PINMAP_CORE if c not in head]
    if absent:
        res("fw.pinmap", "pinmap", "FAIL", "table.core-columns-missing", columns=absent)
        return
    if not rows:
        res("fw.pinmap", "pinmap", "MISSING", "pinmap.empty")
        return
    seen, by_ref = set(), {}
    for r in rows:
        key = ((r.get("refdes") or "").strip(), (r.get("pad") or "").strip())
        item = f"{key[0]}.{key[1]}"
        gaps = [c for c in PINMAP_CORE if not ok_cell(r.get(c))]
        if gaps:
            res("fw.pinmap", item, "FAIL", "cells.empty", columns=gaps)
            continue
        if key in seen:
            res("fw.pinmap", item, "FAIL", "id.duplicate")
            continue
        d = r["direction"].strip().lower()
        if d not in PIN_DIRECTIONS:
            res("fw.pinmap", item, "FAIL", "pinmap.direction-invalid", direction=r["direction"], allowed=sorted(PIN_DIRECTIONS))
            continue
        if d in SAFE_STATE_NEEDED and not ok_cell(r.get("safe_state")):
            res("fw.pinmap", item, "FAIL", "pinmap.no-safe-state")
            continue
        seen.add(key)
        by_ref.setdefault(key[0], {})[key[1]] = r
    board = board_nets(s, paths)
    if board is None:
        if at_gate:
            res("fw.pinmap", "snapshot", "MISSING", "pinmap.snapshot-needed")
        return
    for ref, pins in sorted(by_ref.items()):
        if ref not in board:
            res("fw.pinmap", ref, "FAIL", "pinmap.refdes-not-on-board")
            continue
        nets = board[ref]
        for pad, r in sorted(pins.items()):
            want, got = r["net"].strip(), nets.get(pad) or ""
            if na_with_reason(want):
                if got:
                    res("fw.pinmap", f"{ref}.{pad}", "FAIL", "pinmap.na-but-net", net=got)
                else:
                    res("fw.pinmap", f"{ref}.{pad}", "PASS")
            elif pad not in nets:
                res("fw.pinmap", f"{ref}.{pad}", "FAIL", "pinmap.no-such-pad")
            elif got != want:
                res("fw.pinmap", f"{ref}.{pad}", "FAIL", "pinmap.net-mismatch", pinmap=want, board=got or "(no net)")
            else:
                res("fw.pinmap", f"{ref}.{pad}", "PASS")
        for pad, net in sorted(nets.items()):
            if pad not in pins:
                res("fw.pinmap", f"{ref}.{pad}", "MISSING", "pinmap.pad-not-described", net=net or "(no net)")


# ───────────────────────── 2.1: platform, register, FW, decisions, value ─────────────────────────

def check_budgets(paths):
    text = read(paths["architecture"])
    if text is None:
        return
    t = first_table(text, "arch.budgets")
    if not t:
        res("gate.a-platform", "budgets", "MISSING", "budgets.table-missing")
        return
    absent = missing_cols(t, "arch.budgets")
    if absent:
        res("gate.a-platform", "budgets", "FAIL", "table.core-columns-missing", columns=absent)
        return
    if not t.rows:
        res("gate.a-platform", "budgets", "MISSING", "budgets.table-empty")
    for r in t.rows:
        gaps = [label("arch.budgets", c) for c in required_ids("arch.budgets") if not ok_cell(r.get(c))]
        name = r.get("budget.resource") or "?"
        if gaps:
            res("gate.a-platform", f"budget/{name}", "FAIL", "cells.empty", columns=gaps)
        else:
            res("gate.a-platform", f"budget/{name}", "PASS")


def check_register(paths, gate, target):
    """practice.kill-criteria: money-blocking HYP (for A/platform, B, E) carry a kill criterion, whatever the status.
    gate.a-platform: HYP for A/platform are closed (verified / refuted)."""
    text = read(paths["register"])
    if text is None:
        return
    t = first_table(text, "reg.main")
    if not t or not t.has("reg.gate"):
        res("practice.kill-criteria", "register", "FAIL", "register.structure-missing")
        return
    for r in t.rows:
        if (r.get("reg.type") or "").strip().upper() != "HYP":
            continue
        rid, g = r.get("reg.id") or "?", r.get("reg.gate") or ""
        if MONEY_GATE.search(g):
            if not t.has("reg.kill"):
                res("practice.kill-criteria", rid, "FAIL", "register.kill-column-missing")
            elif not ok_cell(r.get("reg.kill")):
                res("practice.kill-criteria", rid, "FAIL", "register.kill-missing")
            else:
                res("practice.kill-criteria", rid, "PASS")
        if gate == "A" and target == "platform" and "A/platform" in g:
            st = (r.get("reg.status") or "").strip()
            if V.value("hyp-closed", st):
                res("gate.a-platform", f"hyp/{rid}", "PASS")
            else:
                res("gate.a-platform", f"hyp/{rid}", "FAIL", "register.hyp-open", state=st or "—")


def check_fw_baseline(paths, gate):
    if gate not in ("C", "D", "E"):
        return
    d = paths["as-built"]
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not re.match(r"SN-.+\.md$", f):
            continue
        t = first_table(open(os.path.join(d, f), encoding="utf-8").read(), "asbuilt.fw")
        if not t or not t.rows:
            res("fw.release-trace", f, "MISSING", "fw.baseline-missing")
            continue
        absent = missing_cols(t, "asbuilt.fw")
        if absent:
            res("fw.release-trace", f, "FAIL", "table.core-columns-missing", columns=absent)
            continue
        for r in t.rows:
            if na_with_reason(r.get("fw.component")):
                res("fw.release-trace", f"{f}/N/A", "N/A", "row.na", reason=r["fw.component"])
                continue
            gaps = [label("asbuilt.fw", c) for c in required_ids("asbuilt.fw") if not ok_cell(r.get(c))]
            subj = f"{f}/{r.get('fw.component') or '?'}"
            if gaps:
                res("fw.release-trace", subj, "FAIL", "cells.empty", columns=gaps)
            else:
                res("fw.release-trace", subj, "PASS")


def accepted_adrs(project):
    out = []
    for path, status in adr_files(project):
        if V.value("adr-status", status) in IMMUTABLE:
            out.append(os.path.basename(path))
    return out


def check_decisions(paths, project, gate):
    text = read(paths["decisions"])
    adrs = accepted_adrs(project)
    if text is None:
        if adrs and gate:
            res("decisions.index", "decisions.md", "MISSING", "decisions.index-missing", count=len(adrs))
        return
    ids = {}
    for t in tables_of(text, "dec.index"):
        for r in t.rows:
            did = (r.get("dec.id") or "").strip().strip("*")
            if not re.fullmatch(r"D-\d{3,}", did):
                res("decisions.unique-id", did or "?", "FAIL", "decisions.id-format")
            elif did in ids:
                res("decisions.unique-id", did, "FAIL", "id.duplicate")
            ids[did] = r
    indexed = " ".join(" ".join(r.values()) for r in ids.values())
    for f in adrs:
        num = "ADR-" + f[:4]
        if re.search(rf"\b{num}\b", indexed):
            res("decisions.index", num, "PASS")
        else:
            res("decisions.index", num, "FAIL", "decisions.adr-not-indexed")
    for t in tables_of(text, "dec.amend"):
        for r in t.rows:
            target = (r.get("amend.target") or "").strip()
            ok = target in ids or (bool(re.fullmatch(r"ADR-\d{4}", target)) and target in indexed)
            subj = f"{r.get('amend.id') or '?'}→{target or '?'}"
            if ok:
                res("decisions.index", subj, "PASS")
            else:
                res("decisions.index", subj, "FAIL", "decisions.amendment-target-unknown")


def check_value_gate(paths, project, gate, target, eff):
    if gate != "A" or not eff or eff["rules"]["gate.value"]["mode"] == "off":
        return
    text = read(paths["evaluation"])
    rows = [r for t in tables_of(text, "eval.log") for r in t.rows
            if filled(r.get("ev.id")) and filled(r.get("ev.build")) and filled(r.get("ev.verdict"))]
    if rows:
        res("gate.value", "evaluation-log", "PASS", "value.records", count=len(rows))
    else:
        res("gate.value", "evaluation-log", "MISSING", "value.no-record")


# ───────────────────────── ADR ─────────────────────────

IMMUTABLE = {"accepted", "superseded", "rejected", "withdrawn"}


def adr_files(project):
    """[(path, status_text)] for docs/adr/NNNN-*.md of the project (not ARCHIVE/, tmp/)."""
    out = []
    for root, _, files in os.walk(project):
        parts = os.path.relpath(root, project).split(os.sep)
        if "ARCHIVE" in parts or "tmp" in parts or parts[-2:] != ["docs", "adr"]:
            continue
        for f in sorted(files):
            if re.match(r"\d{4}-.*\.md$", f):
                path = os.path.join(root, f)
                lines = open(path, encoding="utf-8").read().splitlines()
                st = DM.adr_status(lines, V)
                out.append((path, st[1] if st else ""))
    return out


def check_adr(project, audit_dir, freeze):
    """An accepted / superseded / rejected / withdrawn ADR is unchanged except its status and superseded-by
    lines (body hash in audit/adr-hashes.json; old plain-string hashes are read as they are)."""
    import manifest
    store = os.path.join(audit_dir, "adr-hashes.json")
    known = json.load(open(store, encoding="utf-8")) if os.path.isfile(store) else {}
    changed, seen = False, set()
    for path, status in adr_files(project):
        st = V.value("adr-status", status)
        r = rel(path, project)
        if st not in IMMUTABLE:
            continue
        lines = open(path, encoding="utf-8").read().splitlines()
        h = DM.adr_body_hash(lines, V)
        seen.add(r)
        rec = known.get(r)
        old = rec if isinstance(rec, str) else (rec or {}).get("hash")
        if rec is None and freeze:
            known[r] = {"algorithm": DM.ADR_HASH_ALGORITHM, "hash": h}
            changed = True
            res("adr.frozen", r, "PASS", "adr.frozen-now")
        elif rec is None:
            res("adr.frozen", r, "MISSING", "adr.no-baseline")
        elif isinstance(rec, dict) and rec.get("algorithm") != DM.ADR_HASH_ALGORITHM:
            res("adr.frozen", r, "FAIL", "adr.unknown-algorithm", algorithm=str(rec.get("algorithm")))
        elif old != h:
            res("adr.frozen", r, "FAIL", "adr.body-changed")
        else:
            res("adr.frozen", r, "PASS")
        if st == "superseded" and not DM.adr_superseded_by(lines, V):
            res("adr.frozen", r, "FAIL", "adr.superseded-without-target")
    for r in sorted(set(known) - seen):
        res("adr.frozen", r, "FAIL", "adr.vanished")
    if changed:
        manifest.write_json_atomic(store, known)


def check_manifest(path, target):
    import manifest
    for role, st, msg, params in manifest.verify_manifest(path, target):
        res("baseline.manifest", role, st, msg, **params)


# ───────────────────────── main ─────────────────────────

def effective(project):
    import rules
    try:
        return rules.effective(rules.locate(project))
    except rules.ConfigError:
        return None  # report() prints the configuration error and exits 2


def main():
    global V
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--gate", choices=list(GATE_TARGETS))
    ap.add_argument("--target", choices=sorted({t for ts in GATE_TARGETS.values() for t in ts} | {"power"}))
    ap.add_argument("--snapshot")
    ap.add_argument("--design")
    ap.add_argument("--pcb")
    ap.add_argument("--manifest")
    ap.add_argument("--freeze-adr", action="store_true", help="record bodies of accepted ADRs (owner's decision)")
    ap.add_argument("--advisory", action="store_true")
    ap.add_argument("--json", action="store_true", help="machine output: results with message IDs and params")
    args = ap.parse_args()
    eff = effective(args.project)
    V = DM.vocab(eff["document_locale"] if eff else "en")
    paths = resolve(args.project)
    target = args.target
    if args.gate and target and target not in GATE_TARGETS[args.gate]:
        res("baseline.target-2", args.gate, "FAIL", "target.invalid", target=target,
            allowed=list(GATE_TARGETS[args.gate]))
    elif args.gate in ("A", "B"):
        if not target:
            res("baseline.target-2", args.gate, "MISSING", "target.missing", allowed=list(GATE_TARGETS[args.gate]))
        else:
            res("baseline.target-2", f"{args.gate}/{target}", "PASS")
    if args.gate == "B" and not target:
        res("baseline.target", "B", "MISSING", "target.missing", allowed=list(GATE_TARGETS["B"]))
    if args.gate in DEFAULT_TARGET and not target:
        target = DEFAULT_TARGET[args.gate]
    if args.gate:
        check_presence(paths, args.gate, args.project, target)
    if args.gate == "A" and target == "platform":
        check_budgets(paths)
    check_anchors(paths, args.project)
    tabs = check_icd(paths, args.project)
    check_refs(paths, tabs, args.gate, args.project)
    check_placeholders(paths)
    check_candidates(paths, args.gate, target)
    snap = load_snapshot(args.snapshot, args.design, args.pcb)
    check_assembly(paths, snap, args.project)
    check_pinmap(paths, snap, args.gate, target, args.project)
    check_register(paths, args.gate, target)
    check_fw_baseline(paths, args.gate)
    check_decisions(paths, args.project, args.gate)
    check_value_gate(paths, args.project, args.gate, target, eff)
    check_adr(args.project, paths["audit"], args.freeze_adr)
    if args.manifest:
        check_manifest(args.manifest, target if args.gate in ("B", "E") else args.target)
    elif args.gate in ("B", "E"):
        res("baseline.manifest", "*", "MISSING", "manifest.needed")

    from report import report
    title = f"# check-docs {args.project}" + (f" · gate {args.gate}" + (f"/{target}" if target else "") if args.gate else "")
    return report(title, R.items, args.project, args.advisory, as_json=args.json)


if __name__ == "__main__":
    from results import ContractError
    try:
        sys.exit(main())
    except (ContractError, DM.PackError) as e:  # a result or a language pack outside the contract — a tool error
        print(f"!! tool error: {e}\nRESULT: TOOL ERROR (code 2)")
        sys.exit(2)
