<!-- t:dec.title -->
# Decision index — <device>

<!-- t:dec.intro -->
HADK process map template (`docs/process-map.md` in the core). The single index of all accepted decisions (the index row is the canonical
record; "Index: D-NNN" in an ADR is a convenience): big ones link an ADR, small ones live as a row here or in
`architecture.md` §6. Refer to decisions by **ID (D-NNN)** — IDs never change. An accepted ADR is not edited: a
refinement is a row in "Amendments" (was → now), a replacement is a new ADR. A proposal that contradicts an active
decision or frame (`vision.md` §7) first cancels it explicitly here. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

{{table:dec.index}}

<!-- t:dec.status -->
Status: active · superseded by D-NNN · cancelled (who, date). Details — ADR-NNNN or a document section.

<!-- t:dec.h-amend -->
## Amendments

{{table:dec.amend}}
