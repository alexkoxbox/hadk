#!/usr/bin/env python3
"""Output baseline of a target (process map §4): which files went to manufacture or release, with their sha256.

  manifest.py create --target <target> [--snapshot <source>] --role name=path … [--meta key=value …] --out <json> [--prev <json>]
  manifest.py verify <json> [--target …]      recompute hashes, check the schema, required roles and meta
  With --prev, create prints "~ role" for roles whose file changed against the previous baseline.

Targets (TARGETS): roles, required meta fields, whether a source snapshot is required.
  pcb — gerber, drill, bom; panel — panel; case — cad; power — asbuilt, testplan (snapshot required);
  release (Gate E, production) — bom, instructions, test-records;
  fw (Gate B/fw, firmware released beyond the bench) — fw-binary + meta source_rev, toolchain, hw_rev;
  lock (Gate B/lock, one-time chip operations) — fw-binary, lock-config + the same meta.
Paths are stored relative to the manifest file. Exit code 1 on any FAIL/MISSING.
"""

import argparse
import datetime
import hashlib
import json
import os
import sys

FW_META = ["source_rev", "toolchain", "hw_rev"]
TARGETS = {
    "pcb": {"roles": ["gerber", "drill", "bom"], "meta": [], "snapshot": True},
    "panel": {"roles": ["panel"], "meta": [], "snapshot": True},
    "case": {"roles": ["cad"], "meta": [], "snapshot": True},
    "power": {"roles": ["asbuilt", "testplan"], "meta": [], "snapshot": True},
    "release": {"roles": ["bom", "instructions", "test-records"], "meta": [], "snapshot": True},
    "fw": {"roles": ["fw-binary"], "meta": FW_META, "snapshot": False},
    "lock": {"roles": ["fw-binary", "lock-config"], "meta": FW_META, "snapshot": False},
}
TARGET_ROLES = {t: v["roles"] for t, v in TARGETS.items()}


def required_roles(target):
    spec = TARGETS[target]
    return (["snapshot"] if spec["snapshot"] else []) + spec["roles"]


def write_json_atomic(path, data):
    """Temp file in the same folder → permissions of the old file → fsync → os.replace."""
    import tempfile
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644)
        os.replace(tmp, path)
        tmp = None
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cmd_manifest(args):
    roles = {}
    for r in args.role or []:
        k, _, v = r.partition("=")
        if k in roles:
            print(f"FAIL role '{k}' given twice")
            return 1
        roles[k] = v
    if args.snapshot:
        roles["snapshot"] = args.snapshot
    meta = {}
    for m in args.meta or []:
        k, _, v = m.partition("=")
        if not v.strip() or k in meta or k not in TARGETS[args.target]["meta"]:
            print(f"FAIL meta '{k}': no value, repeated, or not one of {TARGETS[args.target]['meta']}")
            return 1
        meta[k] = v.strip()
    missing = [k for k in required_roles(args.target) if k not in roles]
    missing += [f"meta {k}" for k in TARGETS[args.target]["meta"] if k not in meta]
    if missing:
        print(f"MISSING for target {args.target}: {', '.join(missing)}")
        return 1
    files = {}
    for k, p in roles.items():
        if not os.path.isfile(p):
            print(f"MISSING {k}: no file {p}")
            return 1
        files[k] = {"path": os.path.relpath(os.path.abspath(p), os.path.dirname(os.path.abspath(args.out))),
                    "sha256": sha256(p)}
    man = {"schema": 1, "created": datetime.datetime.now().isoformat(timespec="seconds"),
           "target": args.target, "files": files}
    if meta:
        man["meta"] = meta
    write_json_atomic(args.out, man)
    print(f"manifest {args.target} → {args.out}")
    for k, f in files.items():
        print(f"  {f['sha256'][:16]}  {k}: {f['path']}")
    if args.prev:
        with open(args.prev, encoding="utf-8") as fh:
            old = json.load(fh)["files"]
        for k in sorted(set(old) | set(files)):
            if k not in old or k not in files or old[k]["sha256"] != files[k]["sha256"]:
                print(f"  ~ {k}")
    return 0


def verify_manifest(path, expected_target=None):
    """[(role, status, message_id, params)] — schema, target, required roles and meta, recomputed hashes
    (paths relative to the manifest). Messages — locales/en/messages.json."""
    try:
        with open(path, encoding="utf-8") as fh:
            man = json.load(fh)
    except (OSError, ValueError) as e:
        return [("manifest", "MISSING", "manifest.unreadable", {"error": str(e)})]
    if not isinstance(man, dict):
        return [("manifest", "FAIL", "manifest.shape", {})]
    out, target, files = [], man.get("target"), man.get("files")
    if man.get("schema") != 1 or target not in TARGETS:
        return [("manifest", "FAIL", "manifest.unknown", {"schema": str(man.get("schema")), "target": str(target)})]
    meta = man.get("meta", {})
    shape_ok = isinstance(files, dict) and isinstance(meta, dict) and all(
        isinstance(f, dict) and isinstance(f.get("path"), str) and isinstance(f.get("sha256"), str)
        and len(f["sha256"]) == 64 for f in files.values()) and all(isinstance(v, str) for v in meta.values())
    if not shape_ok:
        return [("manifest", "FAIL", "manifest.shape", {})]
    extra = sorted(set(meta) - set(TARGETS[target]["meta"]))
    if extra:
        out.append(("manifest", "FAIL", "manifest.extra-meta", {"target": target, "keys": extra}))
    if expected_target and target != expected_target:
        out.append(("manifest", "FAIL", "manifest.target-mismatch", {"target": target, "expected": expected_target}))
    for k in required_roles(target):
        if k not in files:
            out.append((k, "MISSING", "manifest.role-missing", {}))
    for k in TARGETS[target]["meta"]:
        v = meta.get(k)
        if isinstance(v, str) and v.strip():
            out.append((f"meta.{k}", "PASS", "", {}))
        else:
            out.append((f"meta.{k}", "MISSING", "manifest.meta-missing", {}))
    base = os.path.dirname(os.path.abspath(path))
    for k, f in files.items():
        p = os.path.join(base, f.get("path", ""))
        if not os.path.isfile(p):
            out.append((k, "MISSING", "manifest.file-missing", {"path": f.get("path", "")}))
        elif sha256(p) != f["sha256"]:
            out.append((k, "FAIL", "manifest.file-changed", {"path": f.get("path", "")}))
        else:
            out.append((k, "PASS", "", {}))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create")
    c.add_argument("--target", required=True, choices=sorted(TARGETS))
    c.add_argument("--snapshot")
    c.add_argument("--role", action="append", help="name=path")
    c.add_argument("--meta", action="append", help="key=value")
    c.add_argument("--out", required=True)
    c.add_argument("--prev")
    v = sub.add_parser("verify")
    v.add_argument("manifest")
    v.add_argument("--target")
    args = ap.parse_args()
    if args.cmd == "create":
        return cmd_manifest(args)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from results import render
    res = verify_manifest(args.manifest, args.target)
    for k, st, msg, params in res:
        print(f"{st:7s} {k} {render(msg, params)}".rstrip())
    return 0 if res and all(st == "PASS" for _, st, _, _ in res) else 1


if __name__ == "__main__":
    sys.exit(main())
