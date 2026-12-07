"""Common output of HADK validators."""
import json


def report(title, results, project, advisory, as_json=False):
    """Print validator results with the project's rule modes applied (tools/rules.py); CRITICAL tailoring loudly.
    Text is English (rendered from message IDs); --json gives the machine form.
    Exit code: 0 — PASS or --advisory; 1 — FAIL/MISSING; 2 — broken settings or a result outside the contract
    (--advisory does not mask 2)."""
    import results as RS
    import rules as R
    try:
        eff = R.effective(R.locate(project) if project else None)
    except R.ConfigError as e:
        print(f"{title}\n!! HADK: project settings are broken — {e}\nRESULT: SETTINGS ERROR (code 2)")
        return 2
    try:
        results = R.apply(results, eff)
    except RS.ContractError as e:
        print(f"{title}\n!! tool error: {e}\nRESULT: TOOL ERROR (code 2)")
        return 2
    bad = sorted((r for r in results if r[2] in R.BAD), key=lambda r: r[2] != "FAIL")
    if as_json:
        print(json.dumps({"schema": 1, "title": title, "core_version": eff["core_version"], "summary": R.summary(eff),
                          "results": [{"rule": r, "subject": s, "status": st, "message_id": m, "params": p,
                                       "note": n, "text": RS.render(m, p)} for r, s, st, m, p, n in results],
                          "open": len(bad)}, ensure_ascii=False, indent=1))
        return 0 if advisory or not bad else 1
    print(title)
    for line in R.summary(eff):
        print(line)
    counts = {}
    for rule, _, st, _, _, _ in results:
        counts.setdefault(rule, {}).setdefault(st, 0)
        counts[rule][st] += 1
    for rule, n in counts.items():
        print(f"{rule:22s} " + " · ".join(f"{k} {v}" for k, v in sorted(n.items())))
    warn = [r for r in results if r[2] == "WARN"]

    def line(r):
        rule, subject, st, msg, params, note = r
        text = RS.render(msg, params)
        return f"  {st:7s} {rule}/{subject}: " + (f"[{note}] " if note else "") + text

    if bad:
        print("\nOpen:")
        for r in bad[:80]:
            print(line(r))
        if len(bad) > 80:
            print(f"  … {len(bad) - 80} more")
    if warn:
        print("\nHints (tailored, not blocking):")
        for r in warn[:30]:
            print(line(r))
        if len(warn) > 30:
            print(f"  … {len(warn) - 30} more")
    print(f"\nRESULT: {'OPEN' if bad else 'PASS'} ({len(bad)} FAIL/MISSING)")
    return 0 if advisory or not bad else 1
