# HADK (Hardware Agentic Discipline Kit)

<p align="center">
  <img src="assets/hadk-banner.svg" alt="HADK (Hardware Agentic Discipline Kit). Design the device, not just the schematic." width="100%">
</p>

[![version](https://img.shields.io/badge/version-3.1.0-blue.svg)](CHANGELOG.md)
[![tests](https://github.com/alexkoxbox/hadk/actions/workflows/test.yml/badge.svg)](https://github.com/alexkoxbox/hadk/actions/workflows/test.yml)
[![code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-lightgrey.svg)](LICENSE-docs.md)

An engineering discipline for developing hardware products **by one person or a small team together with AI agents**
(Claude Code as the executor, Codex or a second agent as an independent reviewer). It installs as the **Claude Code
plugin `hw`**: in your folders only `.hadk/` with settings appears, plus a short block in the project's `AGENTS.md`.

> **Status: early.** Field use so far is one connected project, and no gate has ended in GO on a real device yet. The
> range of domains and scales below is the design goal, not field validation. Feedback is welcome — open an issue.

The kit was born from practice: a process carried over from software (vision, features, ADRs, roadmap, reviews) can
produce a working circuit and still an awkward device — forgotten connectors, loose wiring, a lid that does not close,
no test points, reversed parts. Examples — [docs/case-study.md](docs/case-study.md). The kit is designed to close that gap:
**design the device, not just the schematic**, and "verified" always means objective evidence.

Why and where it is going — [MANIFESTO.md](MANIFESTO.md): a platform for developing hardware products of any type,
domain and scale — analog, PCB, enclosure and mechanics, MCU/DSP/FPGA firmware, algorithms — absorbing practices from
every engineering discipline.

> [!IMPORTANT]
> **Built for Claude Code.** The full experience — `/hw:*` commands, menus, the session status line and the ADR guard
> hook — comes from the Claude Code plugin `hw`.
> **Codex and other agents: the core works, the integration is manual.** The process map, templates and every tool
> (`tools/hadk.py`, `tools/check-docs.py`, `tools/manifest.py`, the EDA audit) are plain documents and Python scripts
> that any agent or a person can run; there is no plugin, no slash commands and no hooks for them yet.
> See [Agent support](#agent-support).

## How it works

- **Process map** — phases 0–8, gates A–E before irreversible steps (committing to a platform, ordering a
  PCB/panel/enclosure, one-time chip operations, releasing firmware, the first power-on), a firmware track,
  invariants (pairs, footprint from stock, assembly only from the register, polarity by pad nets).
- **Rule registry** — everything checkable has a permanent ID (`icd.svc`, `audit.polarity`, `gate.b`…). Projects and
  workspaces tailor rules in their settings with a reason: `on` / `relax` / `off`. Tailoring a critical rule shows in
  every gate.
- **Scope** — `pcb`, `enclosure`, `mechanical`, `mcu`, `fpga`, `algorithm`, `connectivity`: rules that don't apply are
  N/A with a reason, not switched off.
- **Validators** read documents and the EDA snapshot themselves: "the vision says 2 outputs, the ICD has 1" → FAIL;
  "ok" without evidence → not PASS. Every result carries a rule ID and a message ID.
- **Any language.** The core is English; your documents can be in your language — tools read them by invisible
  anchors (`<!-- hadk:table=icd.port -->`), templates come in every bundled language (English, Russian), the agent
  talks to you in yours.
- **The process switches on by a project marker** (`.hadk/process.json`): in a workspace root and outside projects
  (docs, library, brainstorming) there is no process.
- **The core updates, local settings stay**: new rules in an old project only hint until you accept them.

## Commands

| Command | What it does |
|---|---|
| `/hw:init` | Connect a project: `.hadk/` (settings, journal, crosswalk), scope and languages, activation block in `CLAUDE.md`/`AGENTS.md` |
| `/hw:interview` | The owner's design interview (phases 0–2): verbatim capture, synthesis into vision, frames, hypotheses, backlog |
| `/hw:gate` | A gate before an irreversible step: offers the gates that apply to your project as a menu (A/platform, A/schematic, B/pcb·panel·case·lock·fw, C, D, E), then rules snapshot, baseline, validators, two independent reviews, report; the owner decides |
| `/hw:retro` | A process remark in your own words ("useless", "relax it", "not caught") → journal → change; without text — record what was said or offer a triage; `review` — triage the backlog of remarks |
| `/hw:update` | After a core update: what's new, outdated rule names, new rules as hints, migration steps |

Reviewer agent — `hw:reviewer`. All commands work without parameters: options are offered as menus; arguments (a path, a gate letter and target, a zone, your remark) are optional shortcuts.

## Install

In Claude Code (once per machine):

```
/plugin marketplace add alexkoxbox/hadk
/plugin install hw@hadk
```

A new session → in the project folder `/hw:init`. Next — [ADOPTING.md](ADOPTING.md). Requirements: Python 3.9+
(on macOS — from the Xcode Command Line Tools), no dependencies; Codex CLI — optional.

<a id="agent-support"></a>
## Agent support

| | Claude Code | Codex and other agents |
|---|---|---|
| Install | `/plugin install hw@hadk` | `git clone` the repository |
| Process map, templates, checklists | ✅ | ✅ (plain Markdown; `hadk.py template <name>`) |
| Validators and CLI (`hadk.py`, `check-docs.py`, `manifest.py`, audit) | ✅ called by the skills | ✅ run them directly (`python3 -I <kit>/tools/…`) |
| Commands `/hw:init`, `/hw:gate`, `/hw:interview`, `/hw:retro`, `/hw:update` | ✅ with menus | ❌ — ask the agent to follow `skills/<name>/SKILL.md` by hand |
| Session status line, ADR guard hook | ✅ | ❌ — `hadk.py status`; `check-docs.py --freeze-adr` still catches edits of accepted ADRs |
| Activation block in the project's `AGENTS.md` | ✅ | ✅ (Codex reads `AGENTS.md`) |
| Independent reviewer | `hw:reviewer` agent or Codex | Codex itself — [docs/codex-advisor.md](docs/codex-advisor.md) |

**Manual mode in brief** (any agent, or by hand):

```bash
python3 -I <kit>/tools/hadk.py init <project> --scope pcb,mcu --documents en --interaction en
python3 -I <kit>/tools/hadk.py template vision.md --path <project>    # templates in the project's language
python3 -I <kit>/tools/hadk.py gates <project>                        # which gates apply
python3 -I <kit>/tools/check-docs.py <project> --gate A --target schematic
```

A Codex plugin is not planned before there is demand — open an issue if you need it.

## What is where

| Path | What |
|---|---|
| [MANIFESTO.md](MANIFESTO.md) | Mission and principles of the platform, where its practices come from |
| [AGENTS.md](AGENTS.md) | Orientation for agents studying or changing the repository: modules, contracts, checks |
| [docs/process-map.md](docs/process-map.md) | **Process map**: principles, layers and scope, phases and gates, disciplines and DfX, invariants, agent roles, enforcement, improving the process |
| [docs/architecture.md](docs/architecture.md) | **Core architecture**: plugin, levels core → workspace → project, registry and resolver, activation, versions, languages, validator contract |
| [docs/glossary.md](docs/glossary.md) | Terms (owner, objective evidence, tailoring, gates A–E, baseline…) with their standard sources |
| [rules/](rules/) | `registry.json` — rule registry; `compat.json` — ID renames/removals between versions |
| [schema/](schema/), [locales/](locales/) | Document structure (tables, columns, anchors) and language packs (`en` messages; `ru` pack, strings, templates, legacy 2.x vocabulary) |
| [skills/](skills/), [agents/](agents/), [hooks/](hooks/) | Skills `init`, `gate`, `interview`, `retro`, `update`; agent `reviewer`; hooks (session status, ADR guard) |
| [tools/](tools/README.md) | Resolver, CLI `hadk.py`, validators `check-docs.py`, `manifest.py`, `easyeda/audit.py`, document model, template generator, hooks, tests |
| [templates/](templates/) | Vision (with frames), requirements, architecture (with the HW/SW boundary), ICD, pinmap, register, candidates, features, decision index, evaluation log, ADR, review, checklists, test plan, as-built, backlog, crosswalk, feedback journal; sources in `templates/src/` |
| [docs/case-study.md](docs/case-study.md) | Examples of possible problems → which mechanism catches them |
| [docs/codex-advisor.md](docs/codex-advisor.md) | Protocol for Codex as an independent advisor and reviewer |
| [docs/sources/handbook.md](docs/sources/handbook.md) | A full handbook on engineering development of a device — one source of the map |
| [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md), [VERSION](VERSION) | How to contribute, version history |

## Language and license

The core is English; machine IDs, file names, columns and commands are ASCII. Project documents — in any language
with a pack (bundled: English, Russian; a new language is a pack, not code — `docs/architecture.md`, "Language").
Code — MIT ([LICENSE](LICENSE)), documents and templates — CC BY 4.0 ([LICENSE-docs.md](LICENSE-docs.md)).
