# ADR-NNNN — <decision in one line>

HADK process map template (`docs/process-map.md` in the core). Created only for an expensive rollback, a cross-domain choice or a precedent;
otherwise — a line in `architecture.md`. Immutable: a changed decision is a new ADR; the old one changes only its
status. File name `adr/NNNN-slug.md`.

**Status:** proposed

<!-- Statuses: proposed → accepted → superseded | rejected | withdrawn. A superseded ADR gets a line
**Superseded by:** ADR-NNNN under the status. After "accepted" the body is immutable (hook + check-docs.py
--freeze-adr). A refinement of an accepted decision is an "Amendment" row of the decision index (`decisions.md`). -->
**Date:** YYYY-MM-DD · **Decided by:** owner · **Index:** D-NNN
**Cost of rollback:** now — … · after the next stage — …

## Context and constraints

## Alternatives (2–4, including "change nothing")

## Criteria

## Facts vs assumptions

## Decision and why the others were rejected

Only what is decided. An implementation (topology, parts, values, connector) not yet verified by a schematic, a breadboard
or a measurement — a calculation or a model alone does not verify it — is not part of the decision: it lives in
`architecture.md` (or your own file), marked unverified, its open claims as ASM/HYP in the register; it changes without
a new ADR while the decision holds.

## New requirements and risks (IDs in requirements / register)

## What refutes it / trigger for revisiting
