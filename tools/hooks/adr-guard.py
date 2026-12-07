#!/usr/bin/env python3
"""PreToolUse hook (Edit|Write|MultiEdit|NotebookEdit): an ADR that is accepted / superseded / rejected / withdrawn
is immutable (process map §8). One change is allowed: the status line "accepted" replaced by "superseded" (with the
superseding ADR — a "Superseded by: ADR-NNNN" line in the same edit, or the 2.x inline form "<superseded> ADR-NNNN" in the status) or by
"withdrawn" (without a superseded-by). Status words are recognized in any language pack (tools/docmodel.py).
Blocking — exit 2 with an explanation on stderr.

A plugin hook runs in every session on the machine, so it acts only inside a HADK project (nearest .hadk/process.json
upwards, tools/rules.py) and when rule `adr.frozen` = on. The path is normalized (relative — from the hook's cwd,
symlinks resolved). Any own error — exit 0 (fail-open). Edits through Bash are not seen — tools/check-docs.py
catches them (ADR body hash).
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ADR_NAME = re.compile(r"^\d{4}-[^/]+\.md$")
IMMUTABLE = {"accepted", "superseded", "rejected", "withdrawn"}


def block(path, why):
    print(f"ADR {os.path.basename(path)}: {why} (process map §8). A changed decision is a new ADR.", file=sys.stderr)
    return 2


def transition_ok(old, new, lines, v):
    """Exactly one status line accepted → superseded (+ target) or withdrawn (no target)."""
    import docmodel as DM
    st = DM.adr_status(lines, v)
    if not st or old.strip() != lines[st[0]].strip() or "\n" in old.strip():
        return False
    if v.value("adr-status", st[1]) != "accepted":
        return False
    new_lines = new.strip("\n").split("\n")
    if len(new_lines) not in (1, 2):
        return False
    nst = DM.adr_status(new_lines[:1], v)
    if not nst or nst[0] != 0:
        return False
    target = v.value("adr-status", nst[1])
    inline = re.search(r"ADR-\d{4}", nst[1])
    extra = DM._field_lines(new_lines[1:], v, "superseded-by")
    if len(new_lines) == 2 and not (extra and re.fullmatch(r"ADR-\d{4}", extra[0][1].strip())):
        return False
    if target == "superseded":
        return bool(inline) != bool(extra)  # exactly one way of naming the superseding ADR
    if target == "withdrawn":
        return not inline and not extra
    return False


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    inp = data.get("tool_input") or {}
    raw = inp.get("file_path") or inp.get("notebook_path") or ""
    if not raw:
        return 0
    base = data.get("cwd") or os.getcwd()
    path = os.path.realpath(raw if os.path.isabs(raw) else os.path.join(base, raw))
    if os.path.basename(os.path.dirname(path)) != "adr" or not ADR_NAME.match(os.path.basename(path)):
        return 0
    import docmodel as DM
    import rules as R
    project = R.locate(path)
    if not project:
        return 0
    locale = "ru"
    try:
        eff = R.effective(project)
        if eff["rules"]["adr.frozen"]["mode"] != "on":
            return 0
        locale = eff["document_locale"]
    except R.ConfigError:
        pass  # broken settings — the guard stays on
    if not os.path.isfile(path):
        return 0
    v = DM.vocab(locale)
    lines = open(path, encoding="utf-8").read().splitlines()
    st = DM.adr_status(lines, v)
    if not st or v.value("adr-status", st[1]) not in IMMUTABLE:
        return 0
    tool = data.get("tool_name", "")
    edits = [inp] if tool == "Edit" else (inp.get("edits") or []) if tool == "MultiEdit" else None
    if edits is None:
        return block(path, "accepted and immutable — overwriting the file is not allowed")
    if len(edits) != 1 or not transition_ok(edits[0].get("old_string", ""), edits[0].get("new_string", ""), lines, v):
        return block(path, "accepted and immutable — only the status may change: accepted → superseded "
                           "(with 'Superseded by: ADR-NNNN') or withdrawn")
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except Exception:  # fail-open: a hook error never blocks work
        code = 0
    sys.exit(code)
