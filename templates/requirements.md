# Requirements — <device>

HADK process map template (`docs/process-map.md` in the core). A requirement without a verification method is not approved.
Methods: **I** inspection · **A** analysis/simulation · **D** demonstration · **T** test with a limit.
Priority: critical / important / desirable. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

<!-- hadk:table=req.main -->
| REQ-ID <!-- hadk:col=req.id --> | Requirement <!-- hadk:col=req.text --> | Priority (critical / important / desirable) <!-- hadk:col=req.priority --> | Method <!-- hadk:col=req.method --> | Criterion and conditions <!-- hadk:col=req.criterion --> | Status <!-- hadk:col=req.status --> |
|---|---|---|---|---|---|

**Trace** — critical requirements only (non-critical ones are not traced), a separate table. Checked from
Gate B; the "Evidence" column is filled at Gate D (empty until then). A D/T method may cite an evaluation record (`EV-NNN`).

<!-- hadk:table=req.trace -->
| REQ-ID <!-- hadk:col=trace.req --> | Source (scenario / decision) <!-- hadk:col=trace.source --> | Design/Interface ID <!-- hadk:col=trace.design --> | Test ID <!-- hadk:col=trace.test --> | Evidence (in as-built) <!-- hadk:col=trace.evidence --> |
|---|---|---|---|---|

Example: `REQ-IO-010 · every declared input/output is on the panel and wired to its block · critical · I+T · ICD → wiring → signal · open`.
