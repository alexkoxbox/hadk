<!-- t:req.title -->
# Requirements — <device>

<!-- t:req.intro -->
HADK process map template (`docs/process-map.md` in the core). A requirement without a verification method is not approved.
Methods: **I** inspection · **A** analysis/simulation · **D** demonstration · **T** test with a limit.
Priority: critical / important / desirable. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

{{table:req.main}}

<!-- t:req.trace-intro -->
**Trace** — critical requirements only (non-critical ones are not traced), a separate table. Checked from
Gate B; the "Evidence" column is filled at Gate D (empty until then). A D/T method may cite an evaluation record (`EV-NNN`).

{{table:req.trace}}

<!-- t:req.example -->
Example: `REQ-IO-010 · every declared input/output is on the panel and wired to its block · critical · I+T · ICD → wiring → signal · open`.
