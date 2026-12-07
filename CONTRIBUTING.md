# Contributing

HADK is maintained by one person; contributions that keep it small and checkable are welcome.

## Feedback about the process

The easiest way is `/hw:retro` in your own project: it records your remark locally, and if the change belongs in the
core it drafts an anonymized issue with the "Process feedback" template — you review it against the anonymization
checklist and say "yes" before anything is posted. You can also open the issue by hand.

A core change needs a basis — an escaped defect, a near-miss, a repeated manual finding or an external requirement —
and, for a new automatic check, a test that fails without it. Tightening a rule is a new rule with a new ID; existing
IDs are never renamed (`docs/architecture.md`, sections `arch-registry`, `arch-versions`).

## Code and documents

- `tools/tests/run.sh` must stay green (Python 3.9+, no dependencies).
- Every validator result has a rule ID (`rules/registry.json`) and a message ID (`locales/en/messages.json`).
- Templates are generated: edit `templates/src/`, then translations (`tools/gen-templates.py --pending ru`, review,
  `--accept ru <id>…`), then `tools/gen-templates.py --write`.
- English everywhere except `locales/<lang>/` and legacy test fixtures.

## A new language

1. `locales/<lang>/pack.json` — aliases for columns, sections, list keys and values, placeholders, glossary (see
   `locales/ru/pack.json`).
2. `locales/<lang>/strings.json` — a translation of every template message with its `source_hash`
   (`gen-templates.py --pending <lang>` lists the English blocks).
3. `tools/gen-templates.py --write` and `tools/tests/run.sh`. No code changes are needed.

## Licenses

By contributing you agree that code is released under MIT and documents under CC BY 4.0 (`LICENSE`, `LICENSE-docs.md`).
