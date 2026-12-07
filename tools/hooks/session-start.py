#!/usr/bin/env python3
"""SessionStart hook of the HADK plugin: inside a HADK project — one status line into the context (version, project,
adopted, layer, languages, explanations, tailoring; critical tailoring loudly; an outdated activation block). Outside a project — silent. On error — silent."""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    import rules as R
    cwd = data.get("cwd") or os.getcwd()
    root = R.locate(cwd)
    if not root:
        return
    try:
        eff = R.effective(root)
        changed = [r for r, e in eff["rules"].items() if e["source"] in R.LAYER_SOURCES]
        crit = eff["critical_relaxations"]
        try:  # an extra, never worth losing the status line over
            import hadk as H
            stale = H.stale_instructions(root)
        except Exception:
            stale = []
        line = (f"HADK {eff['core_version']} · project {os.path.basename(root)} · adopted {eff['adopted']}"
                f" · layer {eff['layer']} · scope {','.join(eff['scope']) if eff['scope'] else 'all'} · documents {eff['document_locale']} · talk to the owner in "
                f"{eff['interaction_locale']} · explanations {eff['explanations']} — {R.EXPLANATIONS[eff['explanations']]}"
                f" · tailored rules {len(changed)}"
                + (f" · !! CRITICAL TAILORING: {', '.join(crit)}" if crit else "")
                + (f" · diagnostics {len(eff['diagnostics'])}: hadk.py doctor" if eff["diagnostics"] else "")
                + (" · activation block outdated: /hw:update" if stale else ""))
    except R.ConfigError as e:
        line = (f"!! HADK: settings of project {os.path.basename(root)} are broken — {e}. Gates and irreversible "
                f"actions — NO-GO until fixed.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": line}},
                     ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
