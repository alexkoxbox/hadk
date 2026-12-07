---
name: retro
description: Feedback about the HADK process itself — relax a rule, add a check, remove something useless, fix a template; triage of accumulated remarks. Use when the owner writes "/hw:retro" (with or without text), complains about the process (in any language: "this check again", "this is useless", "why wasn't it caught"), asks to relax or tighten a rule, or asks for a retrospective. Not a gate and not a mandatory procedure.
argument-hint: "[in your own words, what gets in the way or is missing | review]"
---

# Process retrospective

Arguments: `$ARGUMENTS` (optional; `review` — triage at once). Commands — separate calls without assigning
variables. Map — `docs/process-map.md` (section `map-improvement`), registry — `rules/registry.json`, journal
template — `hadk.py template process-feedback.md` (all in `${CLAUDE_PLUGIN_ROOT}`). This is about the **process**
(map, rules, templates, validators, skills), not the device: device defects — post-build review, `tech-debt.md`,
backlog. Talk in the owner's language; journal entries in the document language; the owner's words — verbatim.

**Journals:** project — `<project>/.hadk/feedback.md`; a remark not about a specific project —
`<workspace>/.hadk/feedback.md` (no workspace — the project journal). Project and workspace —
`python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" locate` / `doctor`.

## Without text — a menu

One `AskUserQuestion` "What shall we do?" with the options that apply (up to 4), the most likely first "(Recommended)":
- "Record: <the remark in a few words>" — an explicit, not yet recorded process remark in the owner's last 3 replies;
- "Triage N new entries" — the journals have entries with status "new";
- "Show the journal" — entries exist;
- "Tell what gets in the way" — the owner types the remark in "Other".
Nothing applies except the last — ask that one question directly.

Don't go through the whole conversation; don't record old things again.

## With text — record and analyse

1. Entry `PF-NNN` (the next number in this journal) per the template: the owner's words **verbatim** in a quote.
   Phase — from `.hadk/crosswalk.md`, none — "—".
2. Analysis: type (escaped defect / noise / friction / gap / wish); what is affected — a **rule ID** from the
   registry (or a file of the map/template/skill if there is no rule); scope; a concrete change.
   - **Locally** (project): `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" set <rule> <relax|off> --reason '<short>' --ref PF-NNN`
     (`unset` — undo). For the whole workspace — with `--workshop`; the reference then points to the workspace journal.
   - **Globally** (core) — a public issue, only in three steps:
     1. a local draft in English: what, why, a proposal, a minimal reproduction;
     2. the **anonymization checklist**, item by item, shown to the owner: no person names or handles; no absolute
        paths, host or user names; no project, product or client names; no schematic, netlist, firmware or product
        details beyond what the issue needs; no links to private repositories or documents; no verbatim quotes from
        the journal (the quote stays in the local PF entry);
     3. the owner's explicit "yes" to the exact text. With `gh` — `gh issue create -R alexkoxbox/hadk`
        (issue template "Process feedback"); without — show the draft and the URL
        `https://github.com/alexkoxbox/hadk/issues/new?template=process-feedback.md`,
        ask for the number after sending. Into the entry — `Issue: owner/repo#N`.
   - Validator noise is fixed globally; locally — tailoring the rule or the owner overruling the FAIL in the gate report.
   - **The owner already said what to do** ("relax it", "switch it off") — do it at once (with `--ref`), don't ask again;
     if the analysis shows a different rule or a document is the cause — say so in one line and offer it as well.
3. Answer to the owner — 3–5 lines: recorded, proposal, what it will take. The owner decides; small accepted things
   (tailoring in settings, a change of one core file up to ~30 lines with a test — if the owner is the core's author) —
   at once, status "done" and "Done in".

A remark about the process made in conversation without the command — recorded at once, without the menu: a short
entry (quote, type, project; the rest "—" until triage); one line to the owner "recorded PF-NNN". It counts when the
owner complains about the agent's explanations or about a decision the agent took instead of them, too. A process or
tool defect the agent hits itself (a crash, a wrong check, a misleading template) — the same, "Who: agent", with the
reproduction in "Context"; working around it in the project does not replace the entry.

## Triage (`/hw:retro review` or "yes" to the offer)

Signals — only with evidence:
- entries "new" in the journals;
- **escaped defects**: post-build reviews, `as-built/`, `tech-debt.md` — found later, no check caught it;
- **noise**: in `docs/log/*REV-GATE*` — FAILs/findings overruled by the owner, reasons of CONDITIONAL GO, WARNs of
  tailored rules;
- identical tailoring in several projects (`hadk.py doctor` in the workspace) — a reason to lift it to the workspace or
  the core;
- in projects connected to HADK — a procedure applicable by phase but not used. Events before connecting are not a signal.

The result — **no more than 3 changes** (signal → change → cost), the rest as a list of IDs. Without a signal — "not
assessed". A new signal not in the journal — a new entry (Who: agent).

## Rules of change

- Tailoring — with a reason and a reference to the entry; critical rules can be tailored, but it shows in every gate.
- **A new automatic check** (core): a confirmed defect, a near-miss, a repeated manual finding or an external
  requirement — and a test in `tools/tests/` that fails without the change. **Changing an existing one** (threshold,
  message, noise): one reproduced trigger; update the fixture and the expected output. **Tightening = a new rule** with
  a new ID and `since` (the old one only gets fixed).
- The invariants of the map (section `map-invariants`) and "a gate only before an irreversible action" — only by a
  direct owner decision recorded in the journal.
- A core change: `CHANGELOG.md` → `## Unreleased` (create it on top if missing) with the issue number and an
  anonymized reason; tests `tools/tests/run.sh` green.

## Don't

- Don't turn it into a gate: journals are not checked by validators and block nothing.
- Don't offer a retro on a schedule: one line — only when a phase closes, after a gate or a post-build review **and** if
  there are untriaged entries; don't repeat until a new entry.
- Don't duplicate gate reports; don't re-open product decisions disguised as process improvement.
- Don't edit `.hadk/*.json` by hand — only `hadk.py`.
- Never publish anything without the anonymization checklist and the owner's "yes".
