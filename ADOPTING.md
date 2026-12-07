# Adopting HADK

Nothing is rewritten retroactively: a project connects at the **nearest new phase or irreversible action**. Design —
[docs/architecture.md](docs/architecture.md).

## 1. Install the plugin (once per machine)

In Claude Code:

```
/plugin marketplace add alexkoxbox/hadk
/plugin install hw@hadk
```

and a new session. The plugin is loaded in any folder but stays **inactive** where there is no HADK project.

Skills call the core's scripts (`python3 -I <plugin>/tools/hadk.py`, `check-docs.py`, `manifest.py`,
`easyeda/audit.py`). Approve these calls as they come, or allow them permanently in `/permissions` **per script, by the
full path** the prompt shows. Do not add a blanket rule such as `Bash(python3 -I:*)`: it allows any Python code
(`python3 -I -c …`), not only the kit's tools.

> [!NOTE]
> **Not using Claude Code?** Codex and other agents can use HADK in manual mode: clone the repository and run the tools
> directly — the commands are in the README, [Agent support](README.md#agent-support). Slash commands, menus and hooks
> are Claude Code only; the skills in `skills/` can still be followed step by step by any agent.

## 2. Workspace or a single project

- **Single project** (folder = device): go to step 3.
- **Workspace** (a folder with several devices and other things): optionally — a shared settings layer and a journal of
  remarks "about the process in general" (`/hw:init` will offer it; by hand — `hadk.py init-workshop <root>`). The
  workspace root does **not** switch the process on: meta work (docs, library, brainstorming) runs without it.

## 3. Connect a project — `/hw:init`

In the project folder (or with a path). The agent asks three things — the product scope (`pcb`, `enclosure`,
`mechanical`, `mcu`, `fpga`, `algorithm`, `connectivity`), the language of documents and the language to talk in — and
creates:
- `.hadk/process.json` — rules version (`adopted`), layer (1 — for yourself, 2 — production), scope, languages, the
  workspace link, tailoring; changed only by commands (`/hw:retro`, `hadk.py`);
- `.hadk/crosswalk.md` — how your files and phases map to the map (your own names stay);
- `.hadk/feedback.md` — the journal of process remarks;
- the activation block in the project's `CLAUDE.md` or `AGENTS.md` — so the agent learns about the process even when
  the session starts in the workspace.

## 4. A new device: from vision to the first gate

Device documents live in `<project>/docs/` (the crosswalk may rename a file but not move it out of `docs/`). Templates
in your language — `hadk.py template <name>`.

1. `/hw:interview` → `vision.md` with "Interfaces by number", scenarios, frames.
2. `interfaces.md` (ICD): ports, controls, indicators, service, board-to-board.
3. `requirements.md` (with an I/A/D/T verification method), `register.md` (hypotheses with kill criteria, assumptions,
   risks), `features.md`.
4. `architecture.md`: function ownership, pair convention, power, board zones, sketch; with an MCU/FPGA/algorithm —
   the HW/SW boundary with measured budgets (§7) and the platform gate (`/hw:gate` offers A/platform) before committing.
5. Checks along the way — the agent runs the validators in hint mode.
6. Before schematic capture — `/hw:gate` (it offers A/schematic). Every command works bare and offers its options as
   a menu; arguments such as `/hw:gate B pcb` are optional shortcuts.

Keep the `<!-- hadk:… -->` comments in documents: tools read tables by them, so headings and column names can be
worded freely, in any language.

## 5. An existing project

Don't rewrite history. Start with what is closest in time:
- assembly/bring-up is going on → `test-plan.md`, `as-built/SN-xxx.md`, a post-build review;
- a board order is coming → ICD, assembly configuration register, snapshot audit, `/hw:gate` (B/pcb);
- the project is at the concept stage → crosswalk and vision.

Documents written for HADK 2.x (Russian, without anchors) are read as they are; `hadk.py anchors` shows what would be
anchored, `--write` does it (accepted ADRs are never touched).

## 6. Accepted ADRs

Record existing accepted ADRs once — ask the agent to "freeze the ADRs" (`check-docs.py <project> --freeze-adr`). After
that an edit of the body is caught by both the hook and the check. Hashes — in `<project>/docs/audit/adr-hashes.json`:
committed, never edited by hand. An accepted ADR is refined through the decision index (`decisions.md`, "Amendments").

## 7. Tailor the process — `/hw:retro`

A rule gets in the way, a check is noisy, something was not caught — `/hw:retro` (or `/hw:retro <in your own words>`). The agent
records it verbatim and proposes a change: for your project or workspace — tailoring a rule with a reason at once; for
everyone — an anonymized issue to the core's author (only after an anonymization checklist and your "yes").
`/hw:retro` without text — triage of the accumulated remarks (no more than three changes).

## 8. Updating the core — `/hw:update`

`/plugin update hw@hadk` → a new session → `/hw:update`: what's new, which settings are outdated, which new rules only
hint for now, migration steps. New rules switch on in a project when its owner raises `adopted` (at the nearest phase
or gate). Your settings are never touched by an update.

## 9. Coming from HADK 1.x

`/hw:init` and `/hw:update` find 1.x traces (a `.hadk` link, links in `.claude/`, a hook in `.claude/settings.json`,
`docs/process-crosswalk.md`) and guide through [docs/architecture.md](docs/architecture.md) (section `arch-migration`).
**Remove the 1.x hook first**, otherwise once the `.hadk` link is replaced it blocks every edit.

## FAQ

- **Is this bureaucracy?** No: gates stand only before irreversible steps; inside the work — a delta review without
  separate documents. The owner can tailor any rule of the registry with a reason; rules that don't apply to your
  product's scope are N/A by themselves.
- **Not EasyEDA.** Document checks and manifests work with any EDA; the snapshot audit needs an adapter
  (`tools/README.md`); until then the same CSVs (and `audit/pin-nets.csv` for the pinmap) are kept by hand.
- **No Codex.** The second review can be done by the `hw:reviewer` agent or another model — what matters is an
  independent check from the sources, not a specific tool.
- **My language is not bundled.** Write the documents in English or add a pack (`locales/<lang>/pack.json`,
  `strings.json`) — no code changes; see `CONTRIBUTING.md`.
