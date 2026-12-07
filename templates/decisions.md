# Decision index — <device>

HADK process map template (`docs/process-map.md` in the core). The single index of all accepted decisions (the index row is the canonical
record; "Index: D-NNN" in an ADR is a convenience): big ones link an ADR, small ones live as a row here or in
`architecture.md` §6. Refer to decisions by **ID (D-NNN)** — IDs never change. An accepted ADR is not edited: a
refinement is a row in "Amendments" (was → now), a replacement is a new ADR. A proposal that contradicts an active
decision or frame (`vision.md` §7) first cancels it explicitly here. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

<!-- hadk:table=dec.index -->
| ID <!-- hadk:col=dec.id --> | Decision <!-- hadk:col=dec.text --> | Date <!-- hadk:col=dec.date --> | Status <!-- hadk:col=dec.status --> | Details <!-- hadk:col=dec.details --> |
|---|---|---|---|---|

Status: active · superseded by D-NNN · cancelled (who, date). Details — ADR-NNNN or a document section.

## Amendments

<!-- hadk:table=dec.amend -->
| Amendment <!-- hadk:col=amend.id --> | To decision <!-- hadk:col=amend.target --> | Was <!-- hadk:col=amend.was --> | Now <!-- hadk:col=amend.now --> | Decided by <!-- hadk:col=amend.by --> | Date <!-- hadk:col=amend.date --> |
|---|---|---|---|---|---|
