# Changes

## 3.2.0 — 2026-12-07

- README rewritten for a first-time reader: install and what to know before it, a real check output, the gates as a table,
  what stays manual. New banner, logo, small icon and social preview in `assets/`.
- `check-docs.py`: a folder artifact (`audit/`, `as-built/`) mapped in the crosswalk to a file is a FAIL of
  `docs.crosswalk` with a clear message, and the default folder is used — before, `--freeze-adr` crashed with
  `FileExistsError` (field remark: the tool could not freeze an ADR).
- The activation block, the map and the retro skill: a process or tool defect the agent hits itself (a crash, a wrong
  check, a misleading template) is recorded in the journal in the same turn too, "Who: agent", with a reproduction —
  a workaround in the project does not replace the entry.
- Owner decisions are recorded at once: the activation block and the session ritual (`map-style`) — every owner
  decision goes into the `decisions.md` index in the same turn (status accepted, the ADR later); a frozen-documents
  instruction does not stop recording decisions; an ADR is assembled from those entries without asking the owner to
  re-confirm them (field remark: a long brainstorm's decisions were lost at the session close).
- An ADR holds only what is decided: an implementation nobody verified (topology, parts, values) stays outside it, marked
  unverified — ADR template, map, activation block, reviewer (field remark: hypotheses were presented as accepted decisions).
- Findings name the step they block — a sub-stage or a gate with its target: optional column "Blocks step" in the review
  template, `map-reviews`, the reviewer, the gate summary (nearest step first). Open owner decisions and unverified
  claims are not findings (field remark: everything was a "PCB blocker" while the schematic was still being captured).
- Kill criterion: it may lead to a correction, not only to a cancellation; a hypothesis no spending depends on is not set
  for a money gate or gets `N/A: reason` — a normal answer. The validator already accepted it; tests pin it.
- Reference design: an optional block and a deviations table in `vision.md` §2, asked first in the interview; only
  deviations are discussed, inherited interfaces and requirements are still recorded; "reusing a proven circuit" refers to it
  and keeps the checks for errata, Safety and the invariants.
- A crosswalk path that leaves `docs/` (`..`, a symlink) is a FAIL of `docs.crosswalk` and the default is used — before,
  `--freeze-adr` and `anchors --write` could write outside the project.
- Skills quote paths in commands; a GitHub Release is published only after the tests pass on its tag; the plugin
  manifest names both licenses and the bundled document languages.
- CI: tests no longer pipe into `grep -q` under `pipefail` (random broken-pipe failures); the Ubuntu runner is pinned to
  24.04, which still has Python 3.9.
- `docs/case-study.md` is now a list of generalized examples of possible problems; the handbook states its origin.
- English edit: American spelling, straight quotes, clearer wording; the hygiene checks cover every file and file name.

## 3.1.0 — 2026-10-17

- Agent support made explicit: HADK is built for Claude Code; Codex and other agents use the core in manual mode
  (README callout and "Agent support" table, ADOPTING note); the project activation block names both ways to run a gate.
- The owner decides the product: the activation block and the map (`map-agents`) forbid the agent to decide features,
  controls, indicators, panel or character itself — it offers options with consequences (field remark).
- Process remarks are recorded in the same turn: the activation block (always in context) now says so — before, the
  rule lived only in the map and the retro skill, and a session's remarks went unrecorded; `map-improvement` and the
  retro skill list what counts (complaints about explanations, a decision the agent took instead of the owner); no
  menu for such a record.
- Explanations setting `explanations`: `detailed` (default — each decision: what it is, why, what happens without it,
  the options) or `brief` (concise technical points); any answer stays understandable. `hadk.py explanations
  <detailed|brief|inherit> [--workshop]`, `init --explanations`, project → workspace → default, shown in the session
  status line with a fixed text; settings schema 3, written only when the field is set; `/hw:init` asks it after
  creation, the interview explains questions at that depth.
- Outdated activation block is detected: `hadk.py doctor` and the session status line report it whenever a project's
  block differs from the current core's; `/hw:update` offers `hadk.py init` (refreshes only the block) for any version,
  not only on 2.0 → 2.1 — before, a project on 3.0 never got a changed block.

## 3.0.1 — 2026-10-15

- Commands are used bare: `/hw:gate` offers the gates and targets that apply to the project as a menu (new
  `hadk.py gates`: scope, layer, tailoring), the recommended one by phase first; `/hw:interview` offers the zones still
  empty; arguments stay optional shortcuts. Docs show the bare commands.
- Menus everywhere: choosing the project (gate), the folder (init), what to do (retro without text), which update
  proposals to apply (update, multi-select). Gate A/schematic applies only with `pcb` in the scope; gates newer than
  `adopted` are offered as advisory and never cause NO-GO alone; C and D run without a target.
- Versions on GitHub: a `release` workflow publishes a GitHub Release with the CHANGELOG section for every tag
  `vX.Y.Z` (the tag must match `VERSION`); a version badge in README; a test keeps VERSION, manifests, registry,
  badge and CHANGELOG in sync.
- ADOPTING: no blanket `Bash(python3 -I:*)` permission — approve calls or allow each kit script by its path.

## 3.0.0 — 2026-10-15

English core, project documents in any language. Reader 3.x is backward compatible with 2.x settings and documents.
- **Everything in the core is English**: process map, architecture, handbook, manifesto, skills, agent, tool output,
  rule titles. New `docs/glossary.md` (terms with their sources: ISO/IEC/IEEE 15288:2023, 24748-1:2024, INCOSE SE
  Handbook v5, ISO 9000, IEC 60812): owner, objective evidence, process tailoring, critical design rule, workspace,
  gates A–E with their review names, EVT/DVT/PVT as a mapping only.
- **Anchors** `<!-- hadk:table=… -->`, `<!-- hadk:col=… -->`, `<!-- hadk:list=… -->`, `<!-- hadk:key=… -->` and the
  structural schema `schema/documents.json`; `tools/docmodel.py` recognizes tables and columns by anchor → canonical
  English label → the project's document-language pack → built-in `legacy-ru` (the frozen 2.x vocabulary). New rule
  `docs.anchors` (malformed / unknown / misplaced / duplicate anchors). Stable section IDs in the map and architecture;
  skills cite IDs, not headings.
- **Languages of a project:** `document_locale` and `interaction_locale` in `process.json` / `workshop.json`
  (schema 2); missing with `adopted` < 3.0 → `ru`. `hadk.py init --documents --interaction`, `hadk.py locale` (changing
  the document language requires all tables anchored), `hadk.py anchors [--write]`, `hadk.py template`, anchor
  counters in `hadk.py doctor`; the session status tells the agent which language to speak.
- **Language packs:** `locales/ru/pack.json` (aliases, placeholders, glossary: preferred / allowed / do-not-use /
  untranslatable), `locales/ru/strings.json`, `locales/ru/legacy.json`.
- **Generated templates:** `templates/src/*.md` + packs → `templates/` (en) and `locales/ru/templates/` by
  `tools/gen-templates.py`; message IDs with source hashes — a changed English block makes its translations "stale"
  and fails the check until reviewed (`--accept`).
- **Validator result contract v3:** `(rule_id, subject, status, message_id, params)`, English rendering from
  `locales/en/messages.json`, parameters checked against placeholders (`tools/results.py`); `--json` on `check-docs.py`
  and `audit.py`.
- **ADR states:** proposed → accepted → superseded / rejected / withdrawn, a separate "Superseded by: ADR-NNNN" field;
  Russian status words are synonyms; the hook checks the status change as one edit; 2.x body hashes are read as they
  are, new ones carry `algorithm`.
- **`/hw:retro` → public issue** only through a local draft, the anonymization checklist and the owner's "yes"; issue
  templates; `CONTRIBUTING.md`.
- Public-release preparation: README with one-command install and badges, licenses, CI with a Cyrillic allowlist and
  the template check.
- Hardening after review: a strict anchor scanner (malformed forms, unknown keys, foreign documents, columns of another
  table, duplicates — in every project document); validated language packs (schema, core range, known IDs, collisions);
  regional tags use their base pack (`de-AT` → `de`); `hadk.py locale --workshop`; the EasyEDA audit reads yes/no words of
  the project's language; a result or pack outside the contract exits 2; Russian ADR status words of 2.x and 3.0 are
  recognized whatever the document language.
- Tested: 142 hermetic tests (Python 3.9.6 and 3.14); fixtures — legacy RU without anchors, RU anchored, EN anchored
  (the same project — identical results), mixed, a Russian ADR with a 2.x hash; `claude plugin validate`; a live
  end-to-end run through `claude -p` (gate on an English and a Russian project, retro, init with languages, status);
  a Codex review (1 Blocker, 6 Major — fixed) and a scenario review by Fable (2 Major — fixed; Minor fixed except style).

## 2.1.0 — 2026-10-15

Universality: a process for products of any composition, not PCB-first only (manifesto — `MANIFESTO.md`).
- **Product scope** in `.hadk/process.json` (schema 2; schema 1 is read): `pcb, enclosure, mechanical, mcu, fpga,
  algorithm, connectivity`; rules carry `applies_to`; a rule that does not apply is N/A with a reason, not `off`;
  `hadk.py scope`, `hadk.py init --scope`; `show` explains N/A.
- **Gate targets:** A/platform (before committing to MCU/DSP/FPGA/SoC, toolchain, licenses — measured budgets, closed
  blocking hypotheses) and A/schematic; B/pcb, panel, case, **lock** (fuses/OTP/keys), **fw** (firmware beyond the
  bench). `check-docs.py` — a `(gate, target) → evidence` table. `manifest.py` — targets `fw` and `lock` with meta
  fields (source revision, toolchain, hardware revision), atomic write.
- **New rules (9):** `gate.a-platform` (critical), `gate.value` (off by default), `fw.pinmap` (critical;
  `docs/pinmap.csv` ↔ board nets), `fw.release-trace`, `practice.safe-state` (critical), `practice.kill-criteria`,
  `decisions.index`, `decisions.unique-id`, `baseline.target-2`.
- **Rule deprecation:** registry fields `deprecated_since`/`replaced_by`; `baseline.target` replaced by
  `baseline.target-2` (a target is mandatory for A too). Rules may be off by default.
- **Map:** phase 3 — a research track (hypothesis + kill criterion + evidence; a software prototype is a reference
  model); the HW/SW boundary in phase 4; the firmware track 5d from Gate A; an extended list of irreversible actions
  (platform, chip operations, data format at users, firmware release); product frames and the stop item "contradicts a
  frame"; the session ritual; disciplines of mechanics/3D/CAD, algorithmic R&D, connectivity.
- **Templates:** new `pinmap.csv`, `evaluation-log.md`, `decisions.md`, `features.md`, `backlog.md`;
  `architecture.md` §7 (HW/SW boundary, budget table), `register.md` (kill criterion), `checklists.md` (5d,
  A/platform, B/lock, B/fw, items of C/D/E/ECO), `test-plan.md` (firmware regression), `as-built.md` (FW baseline),
  `adr.md` (cost of rollback, index), `vision.md` (frames, scope), `review.md` (PLATFORM, FW), `crosswalk.md`.
- **Skill `/hw:interview`** — the owner's design interview (phases 0–2).
- The pinmap is checked against board nets from the EDA snapshot or, without an adapter, a hand-made
  `audit/pin-nets.csv`.
- `/hw:update`: steps from 2.0 to 2.1; `hadk.py doctor` warns about an unset scope.
- Tested: 103 hermetic tests (Python 3.9.6 and 3.14; new fixture `fixture-21`), `claude plugin validate`; a Codex review
  (13 findings, 9 Major — fixed: init with repeated scope entries, an explicit setting cancelling a deprecation, one
  artifact per crosswalk row, the pinmap contract, bypassing kill criteria by renaming a header, as-built without
  firmware, an incomplete evaluation record, a fragile manifest verify, double review at A/platform) and a scenario
  review by Fable (2 Major — the 2.0→2.1 migration path, `gate.value` already at A/platform; 8 Minor fixed).

## 2.0.0 — 2026-10-15

Architecture — [docs/architecture.md](docs/architecture.md).
- **Claude Code plugin `hw`** (marketplace `hadk` in the repository itself) instead of `install.sh` and links in
  `.claude/`: works when launched in a workspace and in a project; commands `/hw:init`, `/hw:gate`, `/hw:retro`,
  `/hw:update`, agent `hw:reviewer`; all without mandatory parameters.
- **Rule registry** `rules/registry.json` (46 rules, 12 groups) with permanent IDs; `rules/compat.json` for renames.
  Every validator result carries a rule ID.
- **Settings layers** core → workspace (`.hadk/workshop.json`) → project (`.hadk/process.json`); modes
  `on/relax/off`, computed `hint` (a rule newer than `adopted`) and `na` (a layer 2 rule in a layer 1 project); a reason
  is mandatory; critical tailoring — loudly in validators, the status line and gate reports.
- **Resolver** `tools/rules.py` — the only reader of settings; **CLI** `tools/hadk.py` — the only writer.
- **Activation by the project marker**: hooks and rules act only inside projects with `.hadk/process.json`; meta work in
  a workspace runs without the process. Hooks are fail-open.
- The retro journal — `.hadk/feedback.md` of the project and the workspace; the crosswalk — `.hadk/crosswalk.md`, a
  mapping only.
- Python 3.9 support (the macOS Xcode Command Line Tools version); CI — 3.9/3.10/3.12.
- Migration from 1.x — `docs/architecture.md` (remove the 1.x hook first).
- Repository: `AGENTS.md` — orientation for agents.
- Tested: 70 hermetic tests (Python 3.9.6 and 3.14), `claude plugin validate`, a live run of 7 scenarios through
  `claude -p` with the plugin, a Codex code review (2 Blocker, 8 Major — fixed).

## 1.1.0 — 2026-10-15

- **Improving the process (map §12):** skill `/hw-retro` — the owner's feedback in plain words ("relax it", "useless",
  "why wasn't it caught", "add a check") and triage by signals (`/hw-retro review`); the journal
  `templates/process-feedback.md`; rules for who changes the process and on what basis.
- Crosswalk: a "kit version" line; tailoring with a reference to a journal entry.
- `/hw-gate`: the reason of a CONDITIONAL GO and of an overruled FAIL go into the report; "the check is useless" — into
  the process journal.
- `install.sh` connects `hw-retro`.

## 1.0.1 — 2026-10-15

- **Fixed:** in 1.0.0 `docs/process-map.md` was published empty (the editing script opened the file for writing before
  reading it). The map is restored.
- Tests: integrity check (no empty `.md`, every section of the map exactly once) and a repeated `install.sh` into a
  temporary workspace.

## 1.0.0 — 2026-10-15

First version.
- Process map: principles, layers 1/2, phases 0–8, gates A–E, disciplines and DfX, invariants, agent roles, enforcement.
- Handbook on engineering development of a device; case study "a test board without a map".
- Templates: vision, requirements, architecture, interfaces (ICD), register, candidates, adr, review, checklists,
  test-plan, as-built, crosswalk.
- Validators: `check-docs.py`, `manifest.py`, `easyeda/audit.py` (EasyEDA Pro); ADR hook; 28 hermetic tests.
- Claude Code: skill `/hw-gate`, agent `hw-reviewer`; the Codex advisor protocol; `install.sh`.
