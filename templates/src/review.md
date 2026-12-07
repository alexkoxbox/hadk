<!-- t:rev.title -->
# REV-<type> — <device> — YYYY-MM-DD

<!-- t:rev.intro -->
HADK process map template (`docs/process-map.md` in the core). Written to `log/YYYY-MM-DD_REV-<type>.md` only before a gate or on a
Blocker/Major. Types: SRR · ARCH · INTERFACE · PLATFORM · SCH · PCB · PHYS · FW · GATE-A..E · POSTMORTEM.

<!-- t:rev.fields -->
**Baseline (frozen inputs):** snapshot path + hash, ICD/requirements revisions.
**Scope:** what is reviewed · what is explicitly out.
**Reviewers:** two independent agents/models (e.g. Codex and `hw:reviewer`), working from sources.

<!-- t:rev.h-checklist -->
## Checklist

<!-- t:rev.checklist -->
Items — from `templates/checklists.md` for this type: status (PASS / FAIL / MISSING / N/A) + evidence.

<!-- t:rev.h-findings -->
## Findings

{{table:review.findings}}

<!-- t:rev.severity -->
Severity: Blocker · Major · Minor · Observation. Action: fix · if convenient · check on the built unit. Blocks step: the
earliest step that must not start until it is closed — a sub-stage (5a sheet NN, 5b placement, routing) or a gate
(B/pcb, C); "—" only for Minor/Observation: a Blocker/Major with no step named blocks the nearest gate. Open owner
decisions go to the backlog and unverified claims to the register, not here — unless still open at their gate.
The reviewer closes a finding on the executor's evidence.

<!-- t:rev.h-decision -->
## Decision (gates only)

<!-- t:rev.decision -->
GO / CONDITIONAL GO / NO-GO · conditions · accepted residual risks (IDs) · **decided by: owner**, date.

<!-- t:rev.h-postmortem -->
## Post-build review (POSTMORTEM only)

{{table:review.postmortem}}
