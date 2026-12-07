---
name: gate
description: A gate of the HADK process map (A/platform — before committing to an MCU/DSP/FPGA platform, A/schematic — before schematic capture, B — before ordering a PCB/panel/enclosure, one-time chip operations or a firmware release, C — before the first power-on, D — prototype done, E — production) with a snapshot of the project's effective rules. Use when the owner asks for a "gate", "check before ordering", "can we order?", "ready for the first power-on?", "can the firmware go out?" (in any language), and ON YOUR OWN before any irreversible step in a project with `.hadk/process.json` — exporting Gerbers for an order, ordering a board/panel/enclosure, choosing the platform, writing fuses/OTP/keys, releasing firmware beyond the bench, the first power-on. Do not trigger outside a HADK project.
argument-hint: "(optional) [A|B|C|D|E] [platform|schematic|pcb|panel|case|lock|fw|release]"
---

# Gate

Arguments: `$ARGUMENTS` (optional — normally empty: the skill offers the applicable gates as a menu). Core — `${CLAUDE_PLUGIN_ROOT}`: the map
`docs/process-map.md` (sections `map-gates`, `map-irreversible`, `map-enforcement`), checklists
`templates/checklists.md` §2. Run commands as separate calls, without assigning variables (so permissions let them
through). The skill gathers evidence and a draft decision; **GO / CONDITIONAL GO / NO-GO is decided by the owner
only**. Do not re-open product decisions. Talk to the owner in the project's interaction language (`hadk.py status`);
write the report in its document language; keep rule IDs, message IDs and statuses as they are.

## Steps

1. **Project.** `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" locate` from the working folder or from the files
   being worked on. Not a project (e.g. a workspace root) → candidates from `hadk.py doctor`: one — take it and say
   so in one line; several — an `AskUserQuestion` menu "Which project?" (up to 4, the one the recent work touched
   first); none — "HADK is not connected here — `/hw:init`".
2. **Rules.** `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" show "<project>" --md` — the snapshot for the report.
   Broken settings → NO-GO.
3. **Which gate.** The normal call is a bare `/hw:gate`; letters and targets in the arguments are only a shortcut.
   - Options: `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" gates "<project>" --json` — only the gates and targets
     that apply (scope, layer, tailoring); never offer anything outside this list.
   - **Arguments given** (`A`, `B pcb`, …) — take them; a gate that needs a target and has none, or a choice outside
     the list → the menu below.
   - **The irreversible step at hand is unambiguous** (you are about to export Gerbers for an order, write fuses,
     hand out firmware, power the board up) — run the matching gate at once with one line "gate B/pcb — before the
     order; say if you need another".
   - **Otherwise — a menu, not a question in prose:** one `AskUserQuestion` call "Which gate?", up to 4 options from
     the list: first the recommended one by the project's phase (`.hadk/crosswalk.md`, current phase) and the work in
     progress, labeled "(Recommended)"; then the nearest alternatives (the next gate, the other target of the same
     gate). Label — the gate in plain words in the owner's language with the ID in brackets (e.g. "Before the PCB
     order (B/pcb) (Recommended)"), description — what it protects from the list. Anything else — via "Other".
   - The chosen gate in mode `relax` — the short variant from the snapshot; tell the owner in one line.
   - A gate with `"advisory": true` (mode `hint` — the rule is newer than the project's `adopted`) — mark it
     "advisory" in the menu; it runs as advice: its findings go into the report as WARN-level advice and never make
     the recommendation NO-GO by themselves (the GO rules of step 5 apply to non-advisory gates).
   - Validators get exactly the `check_docs_args` of the chosen option, appended to the invocation of step 5: C and D
     have no target; A, B and E do (E — `release`); an advisory gate carries `--advisory`.
4. **Baseline.** The exact source of the target (EDA snapshot) — from the owner or the crosswalk, never "the latest
   by date". For B and E:
   `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/manifest.py" create --target <t> --snapshot "<source>" --role gerber=… --role drill=… --role bom=… --out "<project>/docs/audit/manifest-<t>-YYYY-MM-DD.json" [--prev <previous>]`
   (roles: pcb — gerber, drill, bom; panel — panel; case — cad; E — `--target release` with roles bom (production),
   instructions, test-records; `fw` — fw-binary, `lock` — fw-binary and lock-config, both without a snapshot, with
   `--meta source_rev=… --meta toolchain=… --meta hw_rev=…`).
5. **Validators** (strict: exit ≠ 0 on any FAIL/MISSING; rule modes apply by themselves):
   - `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/check-docs.py" "<project>" --gate <X> [--target <t>] [--snapshot "<snapshot>"] [--manifest <json>]`
     (`--target` exactly as in the chosen option; none for C and D)
     (for B/pcb with an MCU/FPGA the snapshot — or `docs/audit/pin-nets.csv` — is needed for the pinmap check too)
   - for B and EasyEDA Pro: `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/easyeda/audit.py" facts "<snapshot>" --out "<project>/docs/audit"`
     (several designs/boards — `--design` / `--pcb` here and in `check-docs.py --snapshot`).
   A non-zero exit, an exception or a missing CSV = MISSING; recommending GO with any FAIL/MISSING of a non-advisory
   gate is forbidden.
   WARN — tailored rules: into the report, they do not block. Manual audit columns are filled by whoever measured or
   decided — the agent never invents them and never writes "ok". `--json` gives message IDs and parameters.
6. **Report.** `<project>/docs/log/YYYY-MM-DD_REV-GATE-<X>.md` from the review template
   (`hadk.py template review.md` — in the document language): rules snapshot (step 2), baseline (manifest, source
   sha), scope, the gate's section of `checklists.md` §2 — each item with PASS / FAIL / MISSING / N/A / WARN and a
   link to evidence. An item without evidence — MISSING. **Critical tailoring** — a separate block at the top.
7. **Review.** For B, E and A/platform (and Architecture + Interface at A/schematic) — two independent agents review
   the sources, the baseline and the report (`review.double`; with `relax` — one). The second agent — `hw:reviewer`
   or another model (Codex — `docs/codex-advisor.md`). Findings — into the report with severity, action and blocked step;
   disagreements — as dissent.
8. **Summary to the owner** — every Blocker/Major as a list: first what blocks this gate (its step is this gate,
   an earlier step, or not named), then later steps, nearest first (`map-reviews`). An open decision or an unverified
   claim needed for this gate makes its checklist item MISSING. An open Blocker that blocks a non-advisory gate — the
   recommendation is NO-GO; findings of later steps don't block this one. The rest ≤ 7 lines; a recommendation GO / CONDITIONAL
   GO / NO-GO. Add the owner's decision to the report ("decided: <name>, date"); with CONDITIONAL GO or an overruled
   FAIL/finding — the reason. The owner called a check noise or useless, or remarked on the process or on the
   agent's explanations — an entry in the process journal in the same turn (`/hw:retro`).

## Don't

- Don't declare a gate passed yourself; don't lower severity or move a blocked step later
  without new data.
- Don't block work inside an agreed pass — a gate only before an irreversible action.
- Don't generate expected values (polarity, pairs, pinmap) from the project itself.
- Don't change rule settings to pass a gate — only the owner, through `/hw:retro`.
- Don't run validators with `--advisory` for a gate (only for hints along the way) — except an advisory gate, whose
  `check_docs_args` already carry it.
