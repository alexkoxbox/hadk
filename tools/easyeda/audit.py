#!/usr/bin/env python3
"""Project audits from an EasyEDA Pro snapshot (process map §9, templates/checklists.md §3) — the EasyEDA adapter.

The script writes FACT columns from .epro2 and keeps the manual columns by key when regenerating.
Status is computed from evidence fields; the word "ok" never gives PASS by itself. Where judgment is needed
(expected pin role, connector decision) an empty field = MISSING.

Commands:
  facts <snapshot> --out <project>/docs/audit [--design …] [--pcb …] [--advisory] [--json]
      footprints.csv   footprint geometry ↔ the real part (key fp_uuid)
      polarity.csv     polar parts: pad nets + evidence chain
      testpoints.csv   TP*: net, layer; probe access
      connectors.csv   1-pin, unkeyed headers, jumpers ↔ connectors-allowlist.csv (by footprint)
      pairs.csv        by pairs-map.csv (kept by a person per the convention in architecture.md)
      consistency      schematic ↔ board (Convert to PCB, designator case, duplicates) — report only
  (output baseline — tools/manifest.py)

Statuses: PASS · FAIL · MISSING · N/A. Exit code 1 on any FAIL/MISSING (--advisory → 0).
"""

import argparse
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import epro2 as ep  # noqa: E402

PLACEHOLDERS = {"", "—", "–", "-", "?", "…", "...", "tbd", "todo", "n/a", "na", "x", "ok?"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DECISION = re.compile(r"(ADR-\d{4}|[^\W\d_][\w-]*\s+\d{4}-\d{2}-\d{2})")  # ADR or "<owner> YYYY-MM-DD"
POLAR_ALL_PINS = ("D", "LED", "VD", "DB", "Q", "VT", "VTL", "BR", "PWRM", "M")
POLAR_IC = ("U", "IC", "DA")
POWER_NET = re.compile(r"^(\+|-|V(CC|EE|DD|SS|\+|-)|GND|AGND|DGND|PGND)", re.I)
NONPOLAR = {"non-polarized", "nonpolarized", "none", "无极性"}
POLAR_FP = re.compile(r"CAP-TH_BD|CAP-SMD_BD|^CP[-_]|ELEC|POLAR", re.I)


def _vocab(project=None):
    """Words of other languages (yes / no / placeholders): the project's document pack + legacy-ru (tools/docmodel.py)."""
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import docmodel
    import rules
    try:
        locale = rules.effective(rules.locate(project) if project else None)["document_locale"]
    except rules.ConfigError:
        locale = "en"  # report() prints the settings error
    return docmodel.vocab(locale)


V = _vocab()


def valid(v):
    s = (v or "").strip().lower()
    return s not in PLACEHOLDERS and not V.value("placeholder", s)


def is_yes(v):
    s = (v or "").strip().lower()
    return s in YES or V.value("yes-no", s) == "yes"


def is_no(v):
    s = (v or "").strip().lower()
    return s in NO or V.value("yes-no", s) == "no"


def na_with_reason(v):
    m = re.match(r"^\s*N/A\s*[:—–-]?\s*(.*)$", v or "", re.I)
    return bool(m) and len(m.group(1).split()) >= 3


YES = {"yes", "pass", "match"}
NO = {"no", "fail", "failed", "mismatch"}
BOOL_FIELDS = {"probe_pad_ok", "keepout_ok", "nc_confirmed"}
NUM_FIELDS = {"pitch_real", "lead_dia_real"}
NEG_FIELDS = {"access_3d", "mech", "tests", "fit_evidence", "assembly_mark"}


def evidence(row, required, auto_fail=None):
    """(status, message_id, params): FAIL on a fact or negative evidence; empty / placeholder / unclear → MISSING;
    otherwise PASS. auto_fail — (message_id, params) of a fact-based failure."""
    if auto_fail:
        return ("FAIL",) + auto_fail
    for c in required:
        v = (row.get(c) or "").strip().lower()
        if is_no(v) or (c in NEG_FIELDS and (re.match(r"^(no|fail)", v) or is_no(v.split(" ")[0]))):
            return "FAIL", "audit.negative-evidence", {"field": c, "value": row.get(c) or ""}
    bad = [c for c in required if not valid(row.get(c))]
    bad += [c for c in required if c in BOOL_FIELDS and valid(row.get(c)) and not is_yes(row[c])]
    bad += [c for c in required if c in NUM_FIELDS and valid(row.get(c)) and not na_with_reason(row[c])
            and (num(row[c]) is None or num(row[c]) <= 0)]
    if bad:
        return "MISSING", "audit.no-evidence", {"fields": bad}
    wrong_date = [c for c in required if c == "date" and not DATE.match(row[c].strip())]
    if wrong_date:
        return "MISSING", "audit.date-format", {}
    return "PASS", "", {}


def num(v):
    try:
        return float(str(v).replace(",", ".").split()[0])
    except (ValueError, IndexError):
        return None


# ───────────────────────── CSV ─────────────────────────

def merge_write(path, key_cols, fact_cols, manual_cols, rows, results, audit):
    old, dupes = {}, set()
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                k = tuple(r.get(c, "") for c in key_cols)
                if k in old:
                    dupes.add(k)
                old[k] = r
    for k in dupes:
        results.append((audit, "/".join(k), "FAIL", "audit.duplicate-key-csv", {}))
    out, seen = [], set()
    for r in rows:
        k = tuple(str(r.get(c, "")) for c in key_cols)
        if k in seen:
            results.append((audit, "/".join(k), "FAIL", "audit.duplicate-key-facts", {}))
            continue
        seen.add(k)
        prev = old.get(k, {})
        out.append({**{c: str(r.get(c, "")) for c in fact_cols}, **{c: prev.get(c, "") for c in manual_cols}})
    for k, r in old.items():
        if k not in seen and any(valid(r.get(c)) for c in manual_cols):
            results.append((audit, "/".join(k), "FAIL", "audit.row-vanished", {}))
            out.append({**{c: r.get(c, "") for c in fact_cols + manual_cols},
                        **{fact_cols[-1]: (r.get(fact_cols[-1], "") + " [STALE]").strip()}})
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fact_cols + manual_cols)
        w.writeheader()
        w.writerows(out)
    return [r for r in out if not r[fact_cols[-1]].endswith("[STALE]")]


# ───────────────────────── audits ─────────────────────────

def audit_footprints(s, out, results):
    used = {}
    for des in s.designators():
        if des in s.sch and not s.on_board(des) and des not in s.pcb:
            continue
        fp = s.footprint_of(des)
        if fp:
            used.setdefault(fp, []).append(des)
    rows = []
    for fp, refs in used.items():
        info = s.footprints.get(fp) or {}
        geo = info.get("geo") or {}
        rows.append({"fp_uuid": fp, "footprint_id": info.get("title") or "",
                     "refdes_list": " ".join(sorted(refs, key=ep.natural_key)),
                     "n_pads": geo.get("n_pads", ""), "pitch_eda": geo.get("pitch_mm") or "irregular",
                     "drills_eda": " ".join(str(d) for d in geo.get("drills_mm", [])),
                     "ring_min_eda": geo.get("ring_min_mm", "")})
    rows.sort(key=lambda r: r["footprint_id"])
    fact = ["fp_uuid", "footprint_id", "refdes_list", "n_pads", "pitch_eda", "drills_eda", "ring_min_eda"]
    manual = ["mpn_stock", "pitch_real", "lead_dia_real", "fit_evidence", "source", "who", "date", "note"]
    for r in merge_write(os.path.join(out, "footprints.csv"), ["fp_uuid"], fact, manual, rows, results, "footprints"):
        auto = None if r["n_pads"] else ("audit.fp-no-geometry", {})
        pe, pr = num(r["pitch_eda"]), num(r["pitch_real"])
        if pe is not None and pr is not None and abs(pe - pr) > 0.1:
            auto = ("audit.fp-pitch", {"eda": pe, "real": pr})
        drills = [num(d) for d in r["drills_eda"].split() if num(d)]
        lead = num(r["lead_dia_real"])
        if not auto and drills and lead is not None and lead + 0.1 > min(drills):
            auto = ("audit.fp-lead", {"lead": lead, "drill": min(drills)})
        if r["source"].strip().lower() not in ("", "datasheet", "caliper") and not auto:
            auto = ("audit.fp-source", {})
        req = ["mpn_stock", "lead_dia_real", "fit_evidence", "source", "who", "date"]
        if pe is not None and not na_with_reason(r["pitch_real"]):
            req.append("pitch_real")
        results.append(("footprints", f'{r["footprint_id"]} ({r["fp_uuid"][:6]})') + evidence(r, req, auto))


def prefix(des):
    m = re.match(r"[A-Za-z]+", des or "")
    return m.group(0).upper() if m else ""


def is_polar(s, des):
    p = prefix(des)
    if p in POLAR_ALL_PINS or p in POLAR_IC:
        return True
    if p in ("C", "CE"):
        pol = str((s.sch.get(des) or {}).get("Polarity type") or "").strip().lower()
        if pol:
            return pol not in NONPOLAR
        title = (s.footprints.get(s.footprint_of(des)) or {}).get("title") or ""
        return bool(POLAR_FP.search(title))
    return False


def audit_polarity(s, out, results):
    rows = []
    for des in s.designators():
        if not is_polar(s, des):
            continue
        if des not in s.pcb:
            why = "off-board (Convert to PCB = no) — check when wiring the harness" if not s.on_board(des) \
                else "not on the board"
            rows.append({"refdes": des, "footprint_pad": "-", "net": why, "conflict": ""})
            continue
        p = s.pcb[des]
        if not p["pin_nets"]:
            rows.append({"refdes": des, "footprint_pad": "?", "net": "", "conflict": ""})
            continue
        nums = sorted(p["pin_nets"], key=ep.natural_key)
        if prefix(des) in POLAR_IC:
            nums = [n for n in nums if n == "1" or POWER_NET.match(p["pin_nets"].get(n) or "")]
        for n in nums:
            rows.append({"refdes": des, "footprint_pad": n, "net": p["pin_nets"].get(n) or "",
                         "conflict": "yes" if n in p["conflict_pins"] else ""})
    fact = ["refdes", "footprint_pad", "net", "conflict"]
    manual = ["mpn", "physical_terminal", "expected_function", "datasheet_source", "assembly_mark",
              "nc_confirmed", "checked_by", "date", "result"]
    for r in merge_write(os.path.join(out, "polarity.csv"), ["refdes", "footprint_pad"], fact, manual, rows,
                         results, "polarity"):
        item = f'{r["refdes"]}.{r["footprint_pad"]}'
        if r["footprint_pad"] == "?":
            results.append(("polarity", item, "MISSING", "audit.polarity-no-pads", {}))
            continue
        auto = ("audit.polarity-conflict", {}) if r["conflict"] else None
        if not auto and valid(r["result"]) and r["result"].strip().lower() != "match":
            auto = ("audit.negative-evidence", {"field": "result", "value": r["result"]})
        req = ["mpn", "physical_terminal", "expected_function", "datasheet_source", "checked_by", "date", "result"]
        if r["footprint_pad"] == "-":
            req = ["assembly_mark", "checked_by", "date", "result"]
        elif not r["net"]:
            req.append("nc_confirmed")
        results.append(("polarity", item) + evidence(r, req, auto))


def audit_testpoints(s, out, results):
    tps = [d for d in s.designators() if re.match(r"TP\d", d, re.I)]
    if not tps:
        results.append(("testpoints", "*", "MISSING", "audit.tp-none", {}))
        return
    rows = []
    for des in tps:
        p = s.pcb.get(des)
        rows.append({"tp": des, "net": next((v for v in (p or {}).get("pin_nets", {}).values() if v), ""),
                     "layer": ep.layer_name(p["layer"]) if p else "no board"})
    fact = ["tp", "net", "layer"]
    manual = ["expected_value", "reference_gnd", "probe_pad_ok", "keepout_ok", "access_3d", "who", "date"]
    for r in merge_write(os.path.join(out, "testpoints.csv"), ["tp"], fact, manual, rows, results, "testpoints"):
        if r["layer"] == "bottom":
            results.append(("testpoints", r["tp"], "FAIL", "audit.tp-bottom", {}))
        elif r["layer"] != "top":
            results.append(("testpoints", r["tp"], "MISSING", "audit.tp-layer", {"layer": r["layer"]}))
        elif not r["net"]:
            results.append(("testpoints", r["tp"], "MISSING", "audit.tp-no-net", {}))
        else:
            results.append(("testpoints", r["tp"]) + evidence(r, manual))


def audit_connectors(s, out, results):
    allow = {}
    apath = os.path.join(out, "connectors-allowlist.csv")
    if os.path.exists(apath):
        with open(apath, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                allow[r.get("footprint_id", "")] = r
    rows = []
    for des in s.designators():
        if des in s.sch and not s.on_board(des) and des not in s.pcb:
            continue
        info = s.footprints.get(s.footprint_of(des)) or {}
        title, n = info.get("title") or "", (info.get("geo") or {}).get("n_pads")
        reason = ""
        if re.match(r"(TP|MH|H)\d", des, re.I):
            continue
        if re.match(r"JP\d", des, re.I):
            reason = "jumper"
        elif n == 1:
            reason = "1-pin footprint"
        elif re.search(r"dupont", title, re.I):
            reason = "Dupont"
        elif re.match(r"(HDR|PZ254|PinHeader)", title, re.I) and not re.search(r"(IDC|BOX|SHROUD|KEY)", title, re.I):
            reason = "unkeyed header"
        if reason:
            a = allow.get(title, {})
            rows.append({"refdes": des, "footprint_id": title, "n_pads": n or "", "reason": reason,
                         "allowlist": "; ".join(a.get(c, "") for c in ("type", "reason", "decision_source", "date")) if a else ""})
    fact = ["refdes", "footprint_id", "n_pads", "reason", "allowlist"]
    for r in merge_write(os.path.join(out, "connectors.csv"), ["refdes"], fact, [], rows, results, "connectors"):
        a = allow.get(r["footprint_id"])
        if not a:
            results.append(("connectors", r["refdes"], "MISSING", "audit.connector-not-allowed", {"reason": r["reason"]}))
            continue
        ev = evidence(a, ["type", "reason", "decision_source", "date"])
        if ev[0] == "PASS" and not DECISION.search(a["decision_source"]):
            ev = ("MISSING", "audit.decision-source", {})
        results.append(("connectors", r["refdes"]) + ev)


def norm_net(net, rules):
    n = net or ""
    for kind, frm, to in rules:
        if kind == "suffix" and n.endswith(frm):
            n = n[: -len(frm)] + to
        elif kind == "prefix" and n.startswith(frm):
            n = to + n[len(frm):]
    return n


def audit_pairs(s, out, results, rules):
    mpath = os.path.join(out, "pairs-map.csv")
    if not os.path.exists(mpath):
        results.append(("pairs", "*", "MISSING", "audit.pairs-map-missing", {}))
        return
    with open(mpath, encoding="utf-8", newline="") as fh:
        pmap = list(csv.DictReader(fh))
    rows = []
    for m in pmap:
        a, b = m["side_a"].strip(), m["side_b"].strip()
        pa, pb = s.pcb.get(a), s.pcb.get(b)
        fa, fb = s.footprint_of(a), s.footprint_of(b)
        if pa and pb:
            na = {k: v or "" for k, v in pa["pin_nets"].items()}
            nb = {k: norm_net(v, rules) for k, v in pb["pin_nets"].items()}
            diff = [f"{k}:{pa['pin_nets'].get(k)}≠{pb['pin_nets'].get(k)}"
                    for k in sorted(set(na) | set(nb), key=ep.natural_key) if na.get(k) != nb.get(k)]
            topo = "match" if not diff else "differ: " + ", ".join(diff)[:300]
            layer = "match" if pa["layer"] == pb["layer"] else f'{pa["layer"]}≠{pb["layer"]}'
        else:
            topo, layer = "no board", "no board"
        present = "yes" if (a in s.sch or a in s.pcb) and (b in s.sch or b in s.pcb) else "no"
        rows.append({"pair_id": m["pair_id"], "side_a": a, "side_b": b, "present": present,
                     "footprint": "match" if fa and fa == fb else f"differ ({fa}≠{fb})",
                     "layer": layer, "pin_nets": topo})
    fact = ["pair_id", "side_a", "side_b", "present", "footprint", "layer", "pin_nets"]
    manual = ["mech", "tests", "intended_asymmetry", "who", "date"]
    for r in merge_write(os.path.join(out, "pairs.csv"), ["pair_id"], fact, manual, rows, results, "pairs"):
        if r["pin_nets"] == "no board":
            results.append(("pairs", r["pair_id"], "MISSING", "audit.pairs-no-board", {}))
            continue
        bad = [c for c in ("present", "footprint", "layer", "pin_nets") if r[c] not in ("yes", "match")]
        asym = r["intended_asymmetry"]
        if bad and not (valid(asym) and DECISION.search(asym)):
            results.append(("pairs", r["pair_id"], "FAIL", "audit.pairs-differ", {"diff": [f"{c}={r[c]}" for c in bad]}))
        else:
            results.append(("pairs", r["pair_id"]) + evidence(r, ["mech", "tests", "who", "date"]))


def audit_consistency(s, results):
    for msg in s.issues:
        results.append(("consistency", "snapshot", "FAIL", "audit.snapshot-issue", {"issue": msg}))
    if not s.pcb:
        results.append(("consistency", "*", "MISSING", "audit.no-board", {}))
        return
    lower = {}
    for d in set(s.sch) | set(s.pcb):
        lower.setdefault(d.lower(), set()).add(d)
    for k, v in lower.items():
        if len(v) > 1:
            results.append(("consistency", "/".join(sorted(v)), "FAIL", "audit.case-only", {}))
    for d in s.designators():
        in_sch, in_pcb = d in s.sch, d in s.pcb
        if in_sch and s.on_board(d) and not in_pcb:
            results.append(("consistency", d, "FAIL", "audit.sch-not-board", {}))
        elif in_pcb and not in_sch:
            results.append(("consistency", d, "FAIL", "audit.board-not-sch", {}))
        elif in_sch and in_pcb and not s.on_board(d):
            results.append(("consistency", d, "FAIL", "audit.convert-no-but-board", {}))
    if not any(r[0] == "consistency" and r[2] == "FAIL" for r in results):
        results.append(("consistency", "*", "PASS", "", {}))


# ───────────────────────── commands ─────────────────────────

def cmd_facts(args):
    global V
    V = _vocab(os.path.abspath(args.project or args.out))
    try:
        s = ep.Snapshot(args.snapshot, design=args.design, pcb=args.pcb)
    except ep.SnapshotError as e:
        print(f"MISSING snapshot: {e}")
        return 1
    rules = []
    for t in args.pair_rules.split(","):
        m = re.match(r"(suffix|prefix):([^=]+)=(.*)", t.strip())
        if m:
            rules.append(m.groups())
    c = s.coverage
    if not args.json:
        print(f"# Audit {args.snapshot}\nsha256 {s.sha256}\n"
              f"design '{s.design['title']}' · pages {s.design['pages']} · board '{s.design['pcb'] or 'none'}'\n"
              f"schematic {len(s.sch)} refdes · board {c['pcb_components']} components, pads {c['pads']}, "
              f"with a net {c['pads_with_net']}, PAD_NET conflicts {c['pad_net_conflicts']}\n")
    results = []
    audit_consistency(s, results)
    audit_footprints(s, args.out, results)
    audit_polarity(s, args.out, results)
    audit_testpoints(s, args.out, results)
    audit_connectors(s, args.out, results)
    audit_pairs(s, args.out, results, rules)
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from report import report
    results = [("audit." + a, item, st, msg, params) for a, item, st, msg, params in results]
    return report("# Audit result", results, os.path.abspath(args.project or args.out), args.advisory, as_json=args.json)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("facts")
    f.add_argument("snapshot")
    f.add_argument("--out", required=True)
    f.add_argument("--project", help="HADK project root for the rules (default — from --out)")
    f.add_argument("--design")
    f.add_argument("--pcb")
    f.add_argument("--pair-rules", default="suffix:_B=_A,suffix:_R=_L,prefix:B_=A_,prefix:R_=L_",
                   help="how to map a side-B net name to side A (anchored suffix/prefix)")
    f.add_argument("--advisory", action="store_true", help="exit code 0 even on FAIL/MISSING")
    f.add_argument("--json", action="store_true", help="machine output with message IDs")
    args = ap.parse_args()
    return cmd_facts(args)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from results import ContractError
    try:
        sys.exit(main())
    except ContractError as e:  # a result outside the contract — a tool error
        print(f"!! tool error: {e}\nRESULT: TOOL ERROR (code 2)")
        sys.exit(2)
