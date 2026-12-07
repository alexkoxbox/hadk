# Feature candidates (board provisions) — <device>

HADK process map template (`docs/process-map.md` in the core). Before Gate B each candidate has a verdict and a basis (for include /
footprint-only — where its place on the board is: footprint, header, insert point; for reject — why). What a
feature gives the user is in `features.md`. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

<!-- hadk:table=cand.main -->
| ID <!-- hadk:col=cand.id --> | Candidate <!-- hadk:col=cand.name --> | Verdict <!-- hadk:col=cand.verdict --> | Basis / place <!-- hadk:col=cand.basis --> | Decided (owner, date) <!-- hadk:col=cand.decided --> |
|---|---|---|---|---|

Verdict: `include` · `footprint-only` · `reject`. Decided: "<owner> YYYY-MM-DD" or ADR-NNNN.
