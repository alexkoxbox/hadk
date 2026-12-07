# HADK (Hardware Agentic Discipline Kit)

<p align="center">
  <img src="assets/hadk-banner.svg" alt="HADK (Hardware Agentic Discipline Kit). Design the device, not just the schematic." width="100%">
</p>

[![version](https://img.shields.io/badge/version-3.2.0-blue.svg)](CHANGELOG.md)
[![tests](https://github.com/alexkoxbox/hadk/actions/workflows/test.yml/badge.svg)](https://github.com/alexkoxbox/hadk/actions/workflows/test.yml)
[![code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-lightgrey.svg)](LICENSE-docs.md)

HADK is an engineering process for building hardware **alone or in a small team, together with AI agents**. It installs
as a Claude Code plugin. You and the agent keep a set of Markdown documents about the device (templates included); HADK
cross-checks them and has the agent run a review, a **gate**, before the steps you cannot undo: ordering a board,
burning fuses, the first power-on.

**Why.** AI agents and a process borrowed from software can give you a working circuit and still an awkward device:
forgotten connectors, loose wiring, a lid that does not close, no test points, reversed parts
([examples](docs/case-study.md)). HADK is built to surface these before you order or power on, and "verified" in it
always means evidence, not agreement.

> [!NOTE]
> **Status: early.** Field use so far is one connected project, and no gate has ended in GO on a real device yet. Support
> for every product type, from analog boards to FPGA and algorithms, is the design goal, not field validation. Feedback
> is welcome: open an issue.

## Install

In Claude Code, once per machine:

```
/plugin marketplace add alexkoxbox/hadk
/plugin install hw@hadk
```

Start a new session in your project folder and run `/hw:init`. It adds a `.hadk/` folder with settings and a short block
in the project's `CLAUDE.md` or `AGENTS.md`. Next steps: [ADOPTING.md](ADOPTING.md).

Before you install:

- **Requirements:** macOS or Linux (Windows is untested) and Python 3.9+, which on macOS comes with the Xcode Command Line
  Tools. No other dependencies.
- **Hooks:** the plugin adds two small hooks that start in every Claude Code session on the machine. Outside a HADK
  project they exit silently; they never use the network.
- **Permissions:** Claude Code will ask before running the kit's scripts. [ADOPTING.md](ADOPTING.md) shows how to allow
  them one by one; do not allow all of `python3`.
- **Another agent?** See [Agent support](#agent-support).

## What a check looks like

Before schematic capture, the validator compares the vision, the interface document and the requirements. This is real
output, shortened, from a test project in this repository (run it from a clone):

```
$ python3 -I tools/check-docs.py tools/tests/fixture-en --gate A --target schematic

  FAIL    icd.port/PORT/PORT-03: empty or placeholder: Connector MPN
  FAIL    icd.vision/vision/out: vision says 2, the ICD has 1
  FAIL    req.refs/PORT-04→REQ-IO-099: not in requirements
  MISSING docs.presence/architecture: no docs/architecture.md
  ...

RESULT: OPEN (12 FAIL/MISSING)
```

The device was meant to have two outputs, and the interface document (ICD) lists one. Here it costs a line of text; after
the order it can cost a new board.

## How it works

The process runs in phases from idea to production. **Gates** stand only before steps that are expensive or impossible
to undo:

| Gate | Before |
|---|---|
| **A** | committing to an MCU/DSP/FPGA platform (if there is one); starting the schematic |
| **B** | ordering a PCB, panel or enclosure; one-time chip operations; releasing firmware |
| **C** | the first power-on |
| **D** | accepting the prototype: putting it into use, revising it or moving to production |
| **E** | repeat builds or sale (production projects only) |

- **You decide.** At a gate the agent collects evidence, runs the validators, gets an independent review from a second
  agent or model (two reviews where mistakes cost most) and recommends. GO or NO-GO is yours.
- **Hardware rules, not generic advice.** Paired channels are compared net by net, footprints are checked against the
  real parts, assembly follows one register of parts, and polarity is checked by pad nets, not by the symbol.
- **Only what applies.** You state what the product consists of (`pcb`, `enclosure`, `mechanical`, `mcu`, `fpga`,
  `algorithm`, `connectivity`); rules for the rest do not apply.
- **Rules can be relaxed, visibly.** Each rule has a permanent ID and can be relaxed or switched off with a reason.
  Changes to critical rules show up at every gate.
- **Your language.** The core is English; templates and document checks come in English and Russian, and another
  language is a translation pack, not code. Keep the `<!-- hadk:... -->` comments in documents: the tools read by them.
- **Safe updates.** Your settings stay, and new rules are only hints until you accept them.

Board facts are extracted from an exported EasyEDA Pro snapshot (`.epro2`); measurements and judgments stay manual. For
other EDA tools the same tables are filled in by hand for now. The full process is in the [process map](docs/process-map.md).

## Commands

Unfamiliar terms are in the [glossary](docs/glossary.md).

| Command | What it does |
|---|---|
| `/hw:init` | Connect a project: `.hadk/` (settings, journal, crosswalk), scope and languages, activation block in `CLAUDE.md`/`AGENTS.md` |
| `/hw:interview` | The owner's design interview (phases 0–2): verbatim capture, synthesis into vision, frames, hypotheses, backlog |
| `/hw:gate` | A gate before an irreversible step: offers the gates that apply to your project as a menu (A/platform, A/schematic, B/pcb·panel·case·lock·fw, C, D, E), then rules snapshot, baseline, validators, independent review, report; the owner decides |
| `/hw:retro` | A process remark in your own words ("useless", "relax it", "not caught") → journal → change; without text — record what was said or offer a triage; `review` — triage the backlog of remarks. Nothing is posted publicly without your explicit "yes" |
| `/hw:update` | After a core update: what's new, outdated rule names, new rules as hints, migration steps |

Reviewer agent — `hw:reviewer`. All commands work without parameters: options are offered as menus; arguments (a path, a gate letter and target, a zone, your remark) are optional shortcuts.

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

## Documentation

| Read | To learn |
|---|---|
| [ADOPTING.md](ADOPTING.md) | How to connect a new or existing project, step by step |
| [docs/process-map.md](docs/process-map.md) | The process itself: phases, gates, checks, agent roles |
| [docs/case-study.md](docs/case-study.md) | Typical problems and the mechanism meant to catch each |
| [docs/glossary.md](docs/glossary.md) | Terms and the standards they come from |
| [docs/sources/handbook.md](docs/sources/handbook.md) | A long handbook on device development, one source of the map |
| [MANIFESTO.md](MANIFESTO.md) | Principles and where the project is going |
| [docs/architecture.md](docs/architecture.md), [tools/README.md](tools/README.md) | How the core and its tools are built |
| [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) | How to contribute; orientation for agents changing this repository |
| [CHANGELOG.md](CHANGELOG.md) | Version history |

## License

Code is MIT ([LICENSE](LICENSE)); documents and templates are CC BY 4.0 ([LICENSE-docs.md](LICENSE-docs.md)).
