# Features and the acceptance rule — <device>

HADK process map template (`docs/process-map.md` in the core). Here — **what a feature gives the user and how to check that it works**;
the place on the board for candidates is in `candidates.md` (a different question).

**Acceptance rule.** A feature exists in the product only if it answers all of:
1. What **observable effect** does it create for the user (what they do and what they notice)?
2. What is noticeable **at once** after the action and what develops later — does causality stay clear?
3. What must it not degenerate into (**failure mode**) and how does one get out of it?
4. How do we verify it (method I/A/D/T or an `evaluation-log.md` record)?

Interesting as a model but without an observable effect — stays an internal implementation or is removed.

<!-- hadk:table=feat.main -->
| ID <!-- hadk:col=feat.id --> | Feature <!-- hadk:col=feat.name --> | Observable effect <!-- hadk:col=feat.effect --> | Failure mode and way out <!-- hadk:col=feat.failure --> | Verification (REQ / EV / Test ID) <!-- hadk:col=feat.check --> | Status <!-- hadk:col=feat.status --> |
|---|---|---|---|---|---|

Status: core · prototype stage (P0, P1…) · V1 · research · not in MVP · rejected (reason).
