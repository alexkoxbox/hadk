# Process map for developing hardware products

**Version:** that of the core ([VERSION](../VERSION), [CHANGELOG.md](../CHANGELOG.md)). Developed over three rounds: draft → independent review by
two AI agents (Codex, Fable) → changes; in early field use. Examples of the problems it targets — [case-study.md](case-study.md).
**Basis:** the handbook [sources/handbook.md](sources/handbook.md) — a full catalog of practices; the map takes from it
what pays off for one developer or a small team with AI agents.
**Enforcement:** §9 and [../tools/README.md](../tools/README.md). **Core design, settings, updates, languages** —
[architecture.md](architecture.md); what the map checks and lets you tailor by ID — the registry
[`rules/registry.json`](../rules/registry.json). Terms — [glossary.md](glossary.md).

The map holds principles, layers, phases, invariants, roles. Fields, checklists, formats — [../templates/](../templates/).
The map is shared by products of any composition — from an analog circuit to a device whose main value is firmware,
DSP, FPGA logic or an algorithm ([../MANIFESTO.md](../MANIFESTO.md)); what applies to a given product is set by its
**scope**, §3. The **owner** is the person with decision authority over the product, who approves gates (in a
one-person team — the author).

Stable section IDs for skills and references: `map-principles`, `map-style`, `map-layers`, `map-phases`,
`map-gates`, `map-irreversible`, `map-disciplines`, `map-reviews`, `map-invariants`, `map-agents`, `map-enforcement`,
`map-artifacts`, `map-lessons`, `map-improvement`.

---

<a id="map-principles"></a>
## 1. Principles

1. **Design the product, not the schematic.** Function, electronics, geometry, firmware, assembly, test and service are
   reconciled continuously. Unpleasant discoveries come before boards and enclosures are ordered and before the
   platform is committed.
2. **One process, two layers.** Layer 1 (prototype development profile) — any device, including a utility for
   yourself. Layer 2 (production-release profile) is switched on by the owner's decision "we will sell" and adds the
   production procedures (§3).
3. **Iteratively, in sprints.** DfX is built in and checked at its own sub-stage (mechanical sketch / schematic /
   placement / enclosure); the delta is checked, not the whole project again.
4. **Gates protect irreversible actions; they do not re-open decisions.** Whether to build the device, its character,
   its features — the owner decides; agents do not re-open it. A gate stands before ordering a PCB, a panel, an
   enclosure, expensive parts, before the first power-on, before a repeat build.
5. **Evidence is an object:** a file, a table, a screenshot, a measurement, a log. ERC/DRC and the agreement of two
   agents are not evidence of correctness. "An empty cell is a gap" holds for `audit/*`, the mandatory ICD columns
   (PORT, IF) and the power rail table; in other tables only the core columns are mandatory.
6. **No bureaucracy.** What matters is checked; what does not apply is "N/A because…". The owner can tailor any rule
   of the registry — in the project settings (`.hadk/process.json`) with a reason; tailoring a critical rule is
   visible in every gate.
7. **The process learns.** A post-build review after each build and the owner's feedback in plain words → changes to
   the map, templates, checks (§12).

<a id="map-style"></a>
## 2. Working style

- **Large passes:** before a pass — the goal, 3–5 constraints, what the agent decides alone; inside the pass there
  are no intermediate approvals. A checkpoint only where a systematic error would repeat.
- **Inside an agreed pass** work stops only on a closed list: a wrong connection or pinout; a physical collision; a
  violation of an absolute manufacturer requirement; an unroutable placement; dangerous power / short / heat; a
  violation of a direct owner decision; a contradiction with an active product frame (`vision.md` §7) — until the
  owner explicitly cancels it. Within the pass, finished work is settled.
- This does not limit formal reviews and gates: a violated critical REQ, a missing mandatory interface or missing
  evidence gives a Blocker/Major and stops the irreversible action; fixing after a review goes through an ECO.
- **Check as much as you need; keep reports short.** An operational report has ≤ 7 items of ≤ 2 lines, each with an action (not for
  gate reports, post-build reviews and a requested full review).
- Gate names and severities live in documents; in conversation — "go on" / "stop at item N".
- **Session ritual:** at the start — check against the ROADMAP and the backlog and show the owner a session plan of
  3–6 items before working; along the way — everything that comes up and is not done now goes as a line into
  `backlog.md` at the moment it appears, and every owner decision goes into the `decisions.md` index (a D-ID, status
  accepted) in the same turn — even when the owner has frozen the documents for a review: recording their decisions
  is not changing artifacts; an ADR is assembled later from those entries, without re-asking the owner; at the end —
  a short retro (what was done, what did not fit, what was learned) in the session log, open items to the backlog
  (`templates/backlog.md`).
- **Product frames and gates are different things.** A frame (`vision.md` §7, ID `FR-NN`) is a standing constraint
  from an owner decision; it narrows the space of decisions and is cancelled only explicitly. A gate is a check
  before an irreversible action.
- **Explanations** are always understandable: terms and abbreviations in plain words, reasons and risks never
  dropped. Their depth is the owner's setting `explanations` (in the session status): `detailed` (not set) — each
  decision: what it is, why, what happens without it, the options; `brief` — concise technical points. The owner asks for
  more or less — `hadk.py explanations`.
- **Language.** Project documents are written in the project's document language (`document_locale`), the agent talks
  to the owner in `interaction_locale`; IDs, file names, `I/A/D/T`, `N/A: reason`, `PF-NNN` and verbatim quotes are
  never translated (architecture.md, "Language").

<a id="map-layers"></a>
## 3. Layers and scope

**Layer 1 — any device.** Phases 0–7, gates A–D, disciplines and DfX marked "1" (§5). Market — a short scan; unit
traceability — simplified; calibration — light (are there trimming elements → accessible in the assembled device →
the setting is recorded).

**Scope** — a closed list in `.hadk/process.json` (`hadk.py scope`): `pcb` (own board), `enclosure` (enclosure and
panel), `mechanical` (own mechanical parts and mechanisms: machining, sheet metal, printing), `mcu`, `fpga`,
`algorithm` (the main value is an algorithm/DSP), `connectivity` (USB/MIDI/network/wireless); analog and power
circuitry is covered by `pcb` — no rule depends on it alone. A registry rule may be
bound to the scope (`applies_to`): a rule that does not apply is N/A with a reason ("scope has no mcu"), not
switched off. No field — everything applies.

**Layer 2 — production.** Production/quality (assembly instructions, incoming inspection, first article inspection,
golden sample, acceptance criteria, scrap and rework records); Design for Cost (1/10/100 pcs); miniaturization and a
sheet-metal enclosure (CAD); DFM by confirmed manufacturer limits; reproducible calibration; Packaging/Shipping;
Compliance (EMC pre-compliance, UKCA/CE, RoHS, WEEE, marking); serial numbers, final unit test, ECO by serial number,
warranty and spares, customer feedback; a full market study; Gate E.

<a id="map-phases"></a>
## 4. Phases and gates

Phases overlap; the order in which evidence appears does not. Phase 5 runs in sprints (§6).

| Phase | Work | Artifacts |
|---|---|---|
| **Ph0–Ph1. Vision and market** | Main task, for whom, what we do NOT do; scan of comparable products (layer 2 — positioning, price, competitors); the **reference design**, if the device is built on one, and the deviations from it. A structured start — `/hw:interview` | `vision.md` (+ `research/`) |
| **Ph2. Product and requirements** | Scenarios (connect, power on, work, service, errors); candidates; hypotheses; requirements with a verification method; **ICD**: PORT / CTRL / IND / SVC with the numbers from the vision; features with an observable effect | `vision.md`, `candidates.md`, `features.md`, `requirements.md`, `interfaces.md`, `register.md` |
| **Ph3. Research track** (as needed) | An experiment sprint = HYP + **kill criterion** (written before the experiment) + evidence. Breadboard, SPICE, blind A/B; **a software prototype = a reference model (oracle)** with an input corpus and a tolerance — the target implementation is later checked against it. The prototype is staged: each stage tests one value hypothesis and decides whether to go on. **A new power topology — on a breadboard under real load.** The value gate before hardware (`gate.value`) — by the project's decision, off by default | logs, `register.md`, `evaluation-log.md` |
| **Ph4. Architecture** | Block diagram; function ownership (shared/L/R/independent + reason); **convention for paired sides** (refdes, net names); power tree, domains, ground, analog/digital; **HW/SW boundary** (partitioning, chip resources, safe state, updates, persistent data, **measured** budgets); **physical architecture**: numeric enclosure dimensions, board zones, boards and IF, layout sketch; FMEA of the critical; ADRs, decision index | `architecture.md`, `interfaces.md` (+IF), `adr/`, `decisions.md`, `register.md` |
| | **Gate A/platform — before committing to the platform** (MCU / DSP / FPGA / SoC, toolchain, licenses; with scope `mcu` / `fpga` / `algorithm` / `connectivity`) | |
| | **Gate A/schematic — before schematic capture** | |
| **Ph5. Detailed design** (sprints) | **5c sketch** (panel, fixing, connector zone in coordinates) frozen **before** placement → 5a schematic sheet by sheet → 5b placement → 3D check (lid, probe, cables) **before** routing → routing. **5d firmware — a parallel track from Gate A**: 5d-1 pinmap/board-config (frozen together with the schematic) → 5d-2 safe bring-up FW → 5d-3 application firmware with regression and golden → 5d-4 release build. DfX of each sub-stage — `templates/checklists.md` | schematics, PCB, 3D, `audit/`, assembly configuration register, `pinmap.csv`, `test-plan.md` |
| | **Gate B — before ordering and release** (per target: `pcb` / `panel` / `case`; `lock` — one-time chip operations; `fw` — firmware beyond the bench) | |
| **Ph6. Assembly and bring-up** | Assembly only from the assembly configuration register; first power-on — **a minimal safe configuration on the bench** (harnesses disconnected except those needed for load/safe state/feedback — listed) and, with an MCU/FPGA, **only with safe bring-up FW**; bring-up hierarchy | `as-built/SN-xxx.md` (+ FW baseline) |
| | **Gate C — before the first power-on** | |
| **Ph7. Verification and validation** | Important requirements on the as-built unit; validation of the assembled device **in its enclosure** in a real scenario (blind A/B included); post-build review | `as-built/`, `log/` |
| | **Gate D — prototype done** (into use / revision / production) | |
| **Ph8. Production** (layer 2) | §3 | |
| | **Gate E — before a repeat build / sale** | |

<a id="map-gates"></a>
**Gates.** GO / CONDITIONAL GO / NO-GO is decided by the owner only. Gates A and B have a **target** (`--target`):
A/platform, A/schematic; B/pcb, B/panel, B/case, B/lock, B/fw. The baseline depends on the event: A — revisions of
vision/requirements/ICD/architecture; B — the manifest of a specific target (source snapshot + output hashes; for
`fw`/`lock` — binary, source revision, toolchain, hardware revision); C — the pre-power configuration + test-plan
revision; D — as-built + as-tested. Required evidence — `templates/checklists.md` §2. Gate names (glossary): A —
Requirements & Architecture Baseline Review (A/platform — Platform Commitment Review), B — Design Release / Build
Authorization Review, C — Power-On Readiness Review, D — Prototype Verification & Validation Review, E — Production
Release Readiness Review. Invariants:

- **Gate A/platform:** the budgets of the HW/SW boundary are measured at worst case (limit and margin); blocking HYPs
  are closed by a kill criterion written in advance; lifecycle, licenses, NRE; programming and debugging in the
  assembled product; the platform ADR is based on data.
- **Gate A/schematic:** the number of PORTs in the ICD = the number in the vision; every scenario has a complete
  signal path to the expected source/sink; pairs IN↔OUT, send↔return — where the vision sets them; every
  PORT/CTRL/IND has a scenario and a REQ; L/R functions are justified; every power rail has a source on the board;
  power connector: voltage, polarity, protection; numeric enclosure dimensions.
- **Gate B:** completeness pass over candidates (include and footprint-only — footprint/header/insert point; reject —
  with a basis); trace of critical REQ → interface → net → test; polarity, footprint, test point and pair audits
  filled; power rails proven on a breadboard or the risk accepted; 3D: the board goes in and out, the lid closes with
  cables, the probe reaches the TPs; board-to-board pairs checked by hand; no removable Dupont/1×1 links (TPs,
  Faston, chassis lugs, wire pads — per the allowlist); Gerber/drill outside the EDA; BOM and assembly document from
  the assembly configuration register; pinmap checked against the board nets. **B/lock:** fuse/OTP/key values as a
  file, recovery tested. **B/fw:** firmware regression green, the data format at users versioned, update and recovery
  tested.
- **Gate C:** pre-power checks; a lab supply with a current limit; expectations per step written **before** power-on;
  power connector polarity with a meter; the state of every disconnected header; the safe state recorded (outputs,
  actuators, power circuits — at reset, fault, power loss); with an MCU/FPGA — only safe bring-up FW flashed.
- **Gate D:** important REQs verified on the as-built unit; validation in the enclosure; every PORT checked with a
  signal, not an indicator; defects in tech-debt; post-build review.

<a id="map-irreversible"></a>
**Irreversible actions** — ordering a PCB, a panel, an enclosure, drilling, parts with no substitute, an unusual
connector, a batch; **committing to a platform** (MCU/DSP/FPGA/SoC, toolchain, licenses); **one-time chip operations**
(fuses, OTP, read-out protection, keys); **a format of updates, presets and descriptors released to users**;
**releasing firmware beyond the bench** — only through a gate with a baseline.

<a id="map-disciplines"></a>
## 5. Disciplines and DfX

| Discipline | Layer | Phases | Essence |
|---|---|---|---|
| Systems engineering | 1 (tailored at the owner's request) | Ph2, Ph4, gates | Requirements with an I/A/D/T method; trace for the critical |
| Functional design | 1 | Ph2, Ph4 | Modes, states, **indication**: an LED for each power rail by default, modes, errors |
| Electrical architecture | 1 | Ph4 | Blocks, power, protection; the pairing rule (§7); connector zone gathered |
| Analog electronics | 1 | Ph4–Ph5 | Gain staging, headroom, noise, stability, extreme pot positions |
| Digital / MCU | 1 (with `mcu`) | Ph4–Ph5 | Clocks, levels, ground, path separation; `pinmap` — the single source of truth for pin allocation |
| PCB engineering | 1 | Ph5 | Placement by hard constraints; return currents; DRC by the manufacturer's limits profile |
| Mechanical design, 3D/CAD | 1 (sheet metal — 2) | Ph4 → Ph5 | 3D of the test board → printed test enclosure → (2) sheet metal in CAD; own parts (`mechanical`): machining, sheet metal and bending, printing — tolerances and DFM by the manufacturer's limits |
| Industrial design / UX | 1 | Ph4–Ph5 | Panel, controls, board marking — readability confirmed by a render/unit |
| Firmware / DSP / FPGA | 1 (with `mcu`/`fpga`) | Ph4–Ph5d | HW/SW boundary, measured budgets, pinmap, safe state, regression and golden, reproducible build, flashing through the SVC port in a closed enclosure, recovery and update; security — 2 |
| Algorithmic R&D | 1 (with `algorithm`) | Ph3–Ph5d | Reference model (oracle) with an input corpus and a tolerance; falsifiable hypotheses; perceptual validation — `evaluation-log.md` |
| Connectivity | 1 (with `connectivity`) | Ph4–Ph5 | USB/MIDI/network/wireless: descriptors and protocols as a format released to users; host compatibility |
| Interconnect / harness | 1 | Ph4–Ph5 | IF table: mating part, key, length, route; no Dupont |
| Power / thermal / EMC | 1 (certification — 2) | Ph3–Ph6 | Power proven before the board; the board makes its own rails; ground/chassis; EMC hygiene |
| Verification & test | 1 (what matters only) | Ph5–Ph7 | Method: conditions, limit, instrument; fixtures — layer 2 |
| Service / lifecycle | 1 | Ph4–Ph7 | Repair scenarios, spares (NOS — from the same lot), unit revisions |
| Production / quality, Compliance | 2 | Ph8 | §3 |

**Layer 1 DfX:** Testability + Diagnostics, Assembly, Serviceability + Maintainability, Manufacturability,
Reliability + Mechanical robustness, Safety, EMC/Thermal, Tolerances, Modularity + Upgradeability, Supply chain (MPN,
second source, EOL, NOS lots, supply constraints), Production traceability (simplified), Usability, Calibration
(light). **Layer 2:** Cost, Calibration (full), Packaging/Shipping, Compliance. **Excluded:** Environment,
Sustainability, Accessibility, Disassembly (from the author's experience; a project can bring them back in its
crosswalk).

<a id="map-reviews"></a>
## 6. Sprints, reviews, changes

**A sprint** = scope + 3–5 constraints + acceptance criterion/evidence + the owner's frozen decisions. A line in the
ROADMAP (may span several sessions); the log — per session in `log/`.

**Reviews:** the sprint's delta peer review (one reviewer) — the delta is checked, the result is a line in the
ROADMAP/the relevant document. A report `log/YYYY-MM-DD_REV-<type>.md` (`templates/review.md`) — only before a gate
or on a Blocker/Major; inputs frozen by a baseline.

**Severity** (how bad), **action** (what we do) and the **blocked step** (by when) are independent axes:

| Severity | What | Gate |
|---|---|---|
| Blocker | Harm, functional failure, physical incompatibility, a needed interface is missing | NO-GO |
| Major | Strong degradation, expensive rework, assembly/operation risk | NO-GO or an explicit CONDITIONAL GO by the owner |
| Minor | Ergonomics, appearance, service with a workaround | backlog |
| Observation | A proposal, an uncertainty without a defect | does not block |

Action: **fix** · **if convenient** · **check on the built unit**. Severity is lowered only with new data. The reviewer
closes a finding on the executor's evidence; a Blocker is not closed by an explanation.

Blocked step — the earliest step that must not start until the finding is closed: a Ph5 sub-stage (5a sheet NN, 5b
placement, routing) or a gate with its target (B/pcb, C). The "Gate" column above applies at the first gate at or after
that step and at every later one; a Blocker/Major with no step named counts against the nearest gate; the step moves
later only with new data. Reports start from the project's current phase, nearest step first: while sheets are being
captured, what blocks the next sheet comes first, and what blocks only the order stands under B/pcb, not in the headline.
An open owner decision goes to the backlog and an unverified claim to the register ("For gate"), each with the step it is
needed for; still open when that step's gate comes, it is a finding there.

**ECO** (layer 1 — light): for a substantial change — a "what is affected" block (`templates/checklists.md` §4) in
the log or the review. A formal ECO with serial numbers — layer 2.

<a id="map-invariants"></a>
## 7. Invariants

1. **Pairs and symmetry** (why — [case-study.md](case-study.md): one side of an interface gets real connectors,
   the other is forgotten): touched one side of a pair (input/output, L/R, A/B, send/return, connector/mate, +/−) — in the same
   pass check the other side by composition, footprint, pinout, topology, naming, mechanics and tests. Before Gate B
   — a diff of the sides by the convention in `architecture.md`. Asymmetry — only by the owner's decision.
2. **Footprint from stock, not from the library.** Pitch, hole, size, height — from the real part (datasheet or
   measurement). The package name does not prove the size.
3. **Assembly document and BOM — only from the assembly configuration register** (refdes → function → part → solder /
   socket / DNP / off-board → pair → lot → decision source; the file is chosen in the crosswalk). No decision —
   "UNDEFINED". A discrepancy during assembly — stop the assembly and mark the document.
4. **Polarity — by pad nets and the circuit's function**, not by silkscreen, symbol or ERC. The reviewer determines
   the expected pin role from the circuit's function with a justification.
5. **An unverified characteristic does not become a blocker** — a source, a condition, a consequence, or the mark
   "unverified".

<a id="map-agents"></a>
## 8. Agents

| Role | Does | Does not |
|---|---|---|
| **Executor** (Claude) | Implements the scope with acceptance criteria; keeps the artifacts; extracts facts from the netlist/snapshot; reports changed files, assumptions, questions | Silently changes requirements and interfaces; decides the product itself (features, controls, indicators, panel, character) — it offers options with consequences; explains a discrepancy instead of stopping; closes its own Blockers |
| **Reviewer** (a second agent, e.g. Codex; at key points — two independent reviewers) | Receives **the snapshot path + hash, ICD, checklist**, not a retelling; thinks in scenarios; fills the expected values (polarity, pairs) from the function; on an objection — "re-checked <file/measurement>: <result>" | "Looks good"; yields without re-checking; changes severity without data |
| **Owner** | Decides the product, approves gates, accepts risks; does what the agent cannot (placement, 3D screenshots, Gerber render, photos, measurements) | — |

Two independent reviews (two independent agents/models, e.g. Codex and `hw:reviewer` on another model): Architecture
+ Interface, Gate A/platform, Gate B, Gate E, post-build reviews of major failures; the rest — one reviewer.
Reviewers' disagreements go to the owner as dissent. **ADR** — only for an expensive rollback, a cross-domain choice
or a precedent; otherwise a line in `architecture.md`. An ADR holds only what is decided; an unverified implementation
stays outside it, marked unverified (`templates/adr.md`). Every decision goes into the `decisions.md` index with a stable
D-ID; an amendment to an accepted ADR is an index row, not an edit of its body. **Design interview** (`/hw:interview`,
Ph0–Ph2) — a structured interview of the owner with verbatim capture and a synthesis into vision, frames and backlog.
**Post-build review** after every build/revision (`templates/review.md`): defect → why → which check should have
caught it → change to the template/checklist.

<a id="map-enforcement"></a>
## 9. Enforcement

There is no standing controller agent (expensive, noisy, against §2). Mechanisms (the core is plugin `hw`,
[architecture.md](architecture.md)):

1. **Rule registry** [`rules/registry.json`](../rules/registry.json) — everything checked and tailorable, with
   permanent IDs (`icd.svc`, `audit.polarity`, `gate.b`, `review.double`…). A project's effective rules — core →
   workspace → project, then scope; shown by `tools/hadk.py show`, read only by `tools/rules.py`.
2. **Validators** [`tools/`](../tools/README.md): `check-docs.py` (project documents), `manifest.py` (output
   baselines), `easyeda/audit.py` (EasyEDA Pro snapshot; for another EDA an adapter is written). They extract **facts
   only** and compare them with hand-maintained reference documents (ICD, assembly configuration register, pair convention, expected
   polarity, pinmap); expectations are never generated from the project itself. The script computes the status from
   evidence fields: "ok" closes nothing by itself. Every result carries a rule ID and a message ID; a tailored rule
   gives WARN, an excluded one — OFF, critical tailoring is printed loudly. Exit code 1 on any FAIL / MISSING.
   Documents are read in any language: anchors `<!-- hadk:… -->` first, then labels (architecture.md, "Language").
3. **`/hw:gate`** — before an irreversible action (the applicable gates are offered as a menu): rules snapshot, baseline, validators, two
   independent reviews, report `log/YYYY-MM-DD_REV-GATE-X.md`, a short summary to the owner. The owner decides.
4. **Agent `hw:reviewer`** — sprint delta reviews and gate reviews: read-only, input — snapshot + hash, severity +
   action, answers an objection only after re-checking.
5. **Hooks** (only inside HADK projects): project status at session start; an accepted ADR changes only its status
   line — edits that bypass the hook are caught by `check-docs.py` (body hash after `--freeze-adr`).

Do not remove the `<!-- hadk:… -->` anchors from documents — tools read tables by them. Without a validator, audits
are kept by hand in the same format with "source / who / date" fields.

**Limitations:** pin nets come only from the board (schematic connectivity is not computed offline); symbol pin ↔
pad correspondence is confirmed by the reviewer; silkscreen readability, mechanics, probe access — the owner's
screenshots and renders. EDA adapter — EasyEDA Pro only (others: `audit/pin-nets.csv` and the audit CSVs by hand).

<a id="map-artifacts"></a>
## 10. Artifacts and adoption

| File | Content |
|---|---|
| `vision.md` | Vision, scan of comparable products, reference design and deviations, product: interfaces by number, scenarios, exclusions, success criteria, frames, layer and scope |
| `research/` | Full market study (layer 2) |
| `candidates.md` | Candidates (board provisions): include / footprint-only / reject (+basis) |
| `features.md` | Features and the acceptance rule: observable effect, failure mode, verification |
| `requirements.md` | Requirements with a verification method; trace for the critical |
| `interfaces.md` | ICD: PORT, CTRL, IND, SVC, IF |
| `architecture.md` | Block diagram, function ownership, pair convention, power, zones, sketch, small decisions, HW/SW boundary and budgets |
| `adr/` | Big decisions |
| `decisions.md` | Decision index (D-NNN), "was → now" amendments to accepted ADRs |
| `register.md` | HYP / ASM / RSK with kill criteria |
| `evaluation-log.md` | Evaluation log: the owner's verbatim verdict and the version of the build evaluated |
| `pinmap.csv` | Canon of MCU/FPGA pin assignment (+ safe state); checked against the board nets |
| assembly configuration register | refdes → decision (`assembly-register.csv` or your own file named in the crosswalk) |
| `tech-debt.md` | Known defects and accepted compromises |
| `audit/*.csv` | Facts from the netlist + manual expectations |
| `test-plan.md` | Procedures: bring-up (hierarchy), firmware regression and tests of what matters — conditions, limits, evidence |
| `as-built/SN-xxx.md` | The single source of truth for a unit's actual results (+ FW baseline) |
| `ideas/` | Raw ideas `YYYY-MM-DD_slug.md` before triage (optional) |
| `log/`, `backlog.md`, `status.md`, `ROADMAP.md` | Session log, open items (`templates/backlog.md`), current state, phases; reviews and post-build reviews — in `log/` |
| `.hadk/process.json`, `crosswalk.md`, `feedback.md` | HADK service files (outside `docs/`): rule settings, layer, scope, languages; mapping of files to the map; process feedback journal |

**Adopting in an existing project** — without rewriting history or renaming working files: `/hw:init` creates the
project's `.hadk/`, `.hadk/crosswalk.md` (`templates/crosswalk.md`) — the mapping of your phases, gates and files to
the map; local systems stay. New things switch on at the nearest new phase or irreversible action. Step by step —
[../ADOPTING.md](../ADOPTING.md).

<a id="map-lessons"></a>
## 11. Why all this — lessons

The mechanisms of the map answer problems typical of such projects. Examples — [case-study.md](case-study.md).

<a id="map-improvement"></a>
## 12. Improving the process

The process changes from experience, not on a schedule. Skill **`/hw:retro`**:

- **`/hw:retro`** (optionally with the remark in plain words) — the owner in their own words: "this is useless", "relax it", "why wasn't it
  caught", "add a check". The words go verbatim into the journal (`.hadk/feedback.md` of the project; not about a
  project — of the workspace; template `templates/process-feedback.md`); the agent analyzes: type, the affected rule
  (registry ID), scope, a concrete change. The owner decides. **`/hw:retro` without text** — record a remark from the
  last replies, otherwise offer to triage the accumulated ones, otherwise one question. A remark about the process
  made without the command is recorded by the agent too — in the same turn, before going on. It counts as one when
  the owner complains about the agent's explanations ("too short", "I don't understand"), about a decision the agent
  took instead of them, about a check or a document — not only when they say "process". A process or tool defect the
  agent hits itself (a crash, a wrong check) is recorded the same way, with a reproduction.
- **Triage** — by signals with evidence: open entries, **escaped defects** (post-build review, as-built: which check
  should have caught it), **noise** (FAILs and findings overruled by the owner; WARNs of tailored rules), identical
  tailoring in several projects. The result — no more than 3 changes; without a signal — "not assessed".

**Authority.** Tailoring for a project or workspace — at once, `hadk.py set` with a reason and a reference to the
entry. Changing the core is the decision of its maintainer (others — an anonymized issue, only after the
anonymization checklist and the owner's "yes"); a new automatic check — only with a basis (defect, near-miss,
repeated manual finding, external requirement) and a test that fails without it; **tightening — a new rule** with a
new ID (old projects see it as a hint until `adopted` is raised). The invariants of §7 and the rule "a gate only
before an irreversible action" — only by a direct owner decision. A core change — in `CHANGELOG.md` with a reason;
projects take new rules at the nearest phase or gate (`/hw:update`).

A retro is not a gate: journals are not checked by validators and block nothing; the agent offers a triage in one
line and only when there are untriaged entries.
