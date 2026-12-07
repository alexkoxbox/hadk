<!-- t:reg.title -->
# Assumptions, hypotheses & risks register — <device>

<!-- t:reg.intro -->
HADK process map template (`docs/process-map.md` in the core). Hypotheses, assumptions and risks — one table. Known defects and
compromises — in `tech-debt.md`. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

<!-- t:reg.statuses -->
Statuses: **HYP** proposed / verified / refuted · **ASM** unchecked / confirmed / wrong ·
**RSK** open / reduced / accepted / closed.

<!-- t:reg.kill -->
A **kill criterion** is mandatory for hypotheses that spending depends on (gate A/platform, B, E): what exactly we will
observe to declare the hypothesis refuted and stop or change course — written **before** the experiment and never
edited afterwards (`practice.kill-criteria`). It may lead to a correction, not only to a cancellation. Optional for the
others. A hypothesis no spending or irreversible step depends on is not set for a money gate; if it is set for one
anyway — `N/A: <reason, three words or more>`, a normal answer, not a finding. A Phase 3 experiment is a sprint: HYP + kill
criterion + evidence (log, measurement, an `evaluation-log.md` record).

{{table:reg.main}}

<!-- t:reg.ext -->
Extension for critical RSKs: cause/mechanism · confidence and on what · how we will notice · residual risk.
