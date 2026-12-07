# Project crosswalk with the process map — <project>

HADK process map template (`docs/process-map.md` in the core). Project file: `.hadk/crosswalk.md` (created by `/hw:init`). The local system
stays; here — only the mapping of your files and phases to the map and from which phase what applies. Layer, version
and rule tailoring — in `.hadk/process.json` (changed by `/hw:retro`, `hadk.py`), not here.
Write your own file path in the "In the project" column in backticks, relative to `docs/` (e.g. `` `my-icd.md` ``) —
`check-docs.py` takes the first such path of a row if its "Map" cell names exactly one file (one row — one artifact).
Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

**Connected to the map from:** phase/event · **Current phase:** Phx.

<!-- hadk:table=cross.map -->
| Map <!-- hadk:col=cw.map --> | In the project (phase / gate / file) <!-- hadk:col=cw.project --> | Applies from <!-- hadk:col=cw.since --> | Note <!-- hadk:col=cw.note --> |
|---|---|---|---|
| Phases 0–2, `vision.md` | | | |
| `requirements.md` | | | |
| `interfaces.md` (ICD) | | | |
| `register.md` | | | |
| `candidates.md` | | | |
| assembly configuration register (`assembly-register.csv` or your own file in `…`) | | | |
| `tech-debt.md` | | | |
| Phase 3 research track: experiments, reference model (oracle) | | | |
| `evaluation-log.md` | | | |
| Phase 4, `architecture.md` | | | |
| `adr/` | | | |
| `decisions.md` | | | |
| `features.md` (feature acceptance rule) | | | |
| Gate A/platform (scope `mcu` / `fpga` / `algorithm` / `connectivity`) | | | |
| Gate A/schematic | | | |
| `pinmap.csv` | | | |
| Firmware repository (path, release branch) | | | |
| Phase 5 sprints, `audit/` | | | |
| Gate B (pcb / panel / case / lock / fw) | | | |
| Phase 6, Gate C, `test-plan.md` | | | |
| Phase 7, Gate D, `as-built/` | | | |
| Layer 2 / Gate E | | | |
