# Glossary

<a id="glossary"></a>
Terms used by the HADK core (map, registry, templates, tools). Where a standard term exists it is used and its
source is named: ISO/IEC/IEEE 15288:2023 (system life cycle processes), ISO/IEC/IEEE 24748-1:2024 (life cycle
management), INCOSE Systems Engineering Handbook v5, ISO 9000:2015 (quality vocabulary), IEC 60812:2018 (FMEA).
HADK uses these terms in their plain engineering sense; it does not claim conformance to any of the standards.

Machine identifiers (rule IDs, JSON keys, file names, `I/A/D/T`, `N/A: <reason>`, `PF-NNN`) are never translated.
Terms marked *untranslated* stay in English in every language pack: **gate**, **baseline**, **bring-up**.

| Term | Meaning in HADK | Source / note |
|---|---|---|
| **owner** | The person with decision authority over the product: decides scope and character, approves gates (GO / CONDITIONAL GO / NO-GO), accepts risks. In a one-person team — the author. | ISO 15288 "decision authority"; HADK keeps the shorter word |
| **objective evidence** | A file, table, measurement, log, screenshot or evaluation record that shows a requirement or check is met. Agreement of people or agents, ERC/DRC passing, or the word "ok" are not evidence. | ISO 9000 3.8.3 |
| **gate** *(untranslated)* | A review held **before an irreversible action** (ordering a board, committing to a platform, one-time chip operations, releasing firmware, first power-on). Not a re-review of product decisions. | Decision gate, ISO 15288 / INCOSE |
| **Gate A — Requirements & Architecture Baseline Review** | Before committing: target `A/platform` = **Platform Commitment Review** (MCU/DSP/FPGA/SoC, toolchain, licenses); target `A/schematic` = before schematic capture. | |
| **Gate B — Design Release / Build Authorization Review** | Before releasing a design to manufacture or users; one gate per target: `pcb`, `panel`, `case`, `lock` (one-time chip operations), `fw` (firmware beyond the bench). | |
| **Gate C — Power-On Readiness Review** | Before the first power-on of a built unit. | |
| **Gate D — Prototype Verification & Validation Review** | The prototype is done: important requirements verified on the as-built unit, validated in its enclosure. | |
| **Gate E — Production Release Readiness Review** | Before a repeat build or sale (layer 2). | |
| **EVT / DVT / PVT** | Industry build stages (engineering / design / production validation test). HADK does not use them as gates; mapping only: EVT ≈ prototype to Gate D, DVT ≈ Gate D on the revised design, PVT ≈ Gate E. | Mapping only |
| **baseline** *(untranslated)*, **configuration baseline** | The frozen, identified set of inputs a review or release refers to: revisions of documents, the EDA snapshot and the SHA-256 of outputs (`manifest.py`). | ISO 15288 configuration management |
| **tailoring**, **process tailoring** | Adapting a rule of the registry to a project or workspace with a recorded reason: modes `on` (enabled), `relax` (tailored), `off` (excluded). Tailoring a critical design rule is shown in every gate. | ISO 15288 Annex A; JSON mode names stay `on/relax/off` |
| **critical design rule** | A registry rule whose tailoring is reported loudly in every validator run and gate report (`critical: true`). | |
| **prototype development profile** (layer 1) | The process for any device, including a one-off for oneself. | |
| **production-release profile** (layer 2) | Layer 1 plus production, compliance, cost, packaging, Gate E — switched on by the owner's decision to sell. | |
| **scope** | The composition of the product (`pcb`, `enclosure`, `mechanical`, `mcu`, `fpga`, `algorithm`, `connectivity`); rules bound to an absent element are `N/A` with a reason. Analog circuitry is part of `pcb`. | |
| **workspace** | Optional folder holding several projects with shared settings (`.hadk/workshop.json`) and a shared feedback journal. Activates nothing by itself. | File name kept for compatibility |
| **project** | A folder with `.hadk/process.json`; the process applies only here. | |
| **assembly configuration register** | `refdes → function → part → solder / socket / DNP / off-board → pair → lot → decision source`; the only source of the BOM and assembly documents. Undecided entries read `UNDEFINED`. | |
| **assumptions, hypotheses & risks register** | `register.md`: HYP (hypothesis), ASM (assumption), RSK (risk) in one table, with a kill criterion for money-blocking hypotheses. | INCOSE risk & opportunity management |
| **kill criterion** | What will be observed to declare a hypothesis refuted and stop or change course; written before the experiment and never edited afterwards. | |
| **candidate (board provision) register** | `candidates.md`: feature candidates with verdict include / footprint-only / reject and the place reserved on the board. | |
| **decision index** | `decisions.md`: every accepted decision with a stable `D-NNN`; amendments to accepted ADRs as "was → now" rows. | |
| **ADR** | Architecture decision record; states proposed → accepted → superseded / rejected / withdrawn; accepted ADR bodies are immutable. | |
| **evaluation record** | `evaluation-log.md`: subjective validation (listening, playing, A/B) with the owner's verbatim verdict and the version of the build evaluated. | |
| **reference design** | An existing design the device is built on (`vision.md` §2): everything in its scope stays as is except the recorded deviations. Conformity to it does not prove correctness. Not the reference model below. | |
| **reference model (oracle)** | A software model with an input corpus and a numeric tolerance; the target implementation is checked for equivalence against it. | |
| **delta peer review** | The sprint review: one reviewer checks only the change (the delta) against the checklist. | |
| **post-build review** (lessons-learned review, postmortem) | After each build or revision: defect → why → which check should have caught it → change to template or checklist. | |
| **process-to-artifact mapping** (crosswalk) | `.hadk/crosswalk.md`: which file, phase and gate of the project corresponds to which element of the map. | |
| **ECR / ECO / ECN** | Engineering change request → order (the decided change, with "what is affected") → notice (communicated to users of the affected baseline). Layer 1 uses a light ECO block; layer 2 adds serial numbers. | |
| **first article inspection** | Full check of the first unit of a production batch against the released baseline. No claim of AS9102 compliance. | |
| **hardware bring-up** | Staged first power-on and functional start of a unit, step by step with expectations written beforehand. | |
| **safe state** | What outputs do at reset, fault, brownout, before firmware runs and on watchdog — recorded per pin in `pinmap.csv`. | |
| **frame** (product frame) | A standing constraint derived from an owner's decision (`FR-NN` in `vision.md`); narrows the space of decisions until explicitly cancelled. Not a gate. | |
