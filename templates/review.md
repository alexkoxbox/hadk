# REV-<type> — <device> — YYYY-MM-DD

HADK process map template (`docs/process-map.md` in the core). Written to `log/YYYY-MM-DD_REV-<type>.md` only before a gate or on a
Blocker/Major. Types: SRR · ARCH · INTERFACE · PLATFORM · SCH · PCB · PHYS · FW · GATE-A..E · POSTMORTEM.

**Baseline (frozen inputs):** snapshot path + hash, ICD/requirements revisions.
**Scope:** what is reviewed · what is explicitly out.
**Reviewers:** two independent agents/models (e.g. Codex and `hw:reviewer`), working from sources.

## Checklist

Items — from `templates/checklists.md` for this type: status (PASS / FAIL / MISSING / N/A) + evidence.

## Findings

<!-- hadk:table=review.findings -->
| ID <!-- hadk:col=find.id --> | Severity <!-- hadk:col=find.severity --> | Action <!-- hadk:col=find.action --> | Blocks step <!-- hadk:col=find.step --> | Fact and consequence <!-- hadk:col=find.fact --> | Evidence <!-- hadk:col=find.evidence --> | Fix and what to re-check <!-- hadk:col=find.fix --> | Closed (by whom, with what) <!-- hadk:col=find.closed --> |
|---|---|---|---|---|---|---|---|

Severity: Blocker · Major · Minor · Observation. Action: fix · if convenient · check on the built unit. Blocks step: the
earliest step that must not start until it is closed — a sub-stage (5a sheet NN, 5b placement, routing) or a gate
(B/pcb, C); "—" only for Minor/Observation: a Blocker/Major with no step named blocks the nearest gate. Open owner
decisions go to the backlog and unverified claims to the register, not here — unless still open at their gate.
The reviewer closes a finding on the executor's evidence.

## Decision (gates only)

GO / CONDITIONAL GO / NO-GO · conditions · accepted residual risks (IDs) · **decided by: owner**, date.

## Post-build review (POSTMORTEM only)

<!-- hadk:table=review.postmortem -->
| Defect <!-- hadk:col=pm.defect --> | Why it happened <!-- hadk:col=pm.why --> | Which check should have caught it <!-- hadk:col=pm.check --> | Change to template / checklist <!-- hadk:col=pm.fix --> |
|---|---|---|---|
