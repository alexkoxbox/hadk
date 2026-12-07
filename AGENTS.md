# HADK — orientation for agents

The repository is the Claude Code plugin `hw` (marketplace `hadk`) and at the same time the process core: map, rule
registry, document schema, language packs, validators, skills. Users never edit it; they only have `.hadk/` in their
folders. Mission and principles — [MANIFESTO.md](MANIFESTO.md); design — [docs/architecture.md](docs/architecture.md);
what the process does — [docs/process-map.md](docs/process-map.md); terms — [docs/glossary.md](docs/glossary.md).

## Modules and contracts

| Module | Contract |
|---|---|
| `rules/registry.json` | Source of truth on rules: IDs `group.rule` are never renamed or reused; tightening = a new rule with a new `since`, the old one gets `deprecated_since`/`replaced_by` |
| `rules/compat.json` | Cumulative: old ID → new (`renamed`) or the reason of removal (`removed`) from any supported version |
| `tools/rules.py` | The **only** reader of settings: `locate`, `effective`, `apply`, `summary`; order — core → workspace → project, then scope → layer → deprecation → hint |
| `tools/hadk.py` | The only writer of `.hadk/*.json` (temp file + atomic replace) |
| `schema/documents.json`, `tools/docmodel.py` | Tables/columns/lists/values by anchor → canonical label → document-language pack → legacy-ru; validators use column IDs only |
| `tools/results.py`, `locales/en/messages.json` | Result = `(rule_id, subject, status, message_id, params)`; params exactly match the message placeholders |
| `tools/check-docs.py`, `tools/easyeda/audit.py`, `tools/report.py` | Statuses PASS/FAIL/MISSING/N/A; modes applied through the resolver; exit 1 — FAIL/MISSING, 2 — broken settings or a result outside the contract |
| `templates/src/`, `locales/*/strings.json`, `tools/gen-templates.py` | Templates are generated; never edit `templates/*.md` or `locales/*/templates/` by hand |
| `tools/hooks/*.py` | Run in every session on the machine: outside a project — exit 0; any own error — exit 0; never execute project files, no network |
| `skills/*/SKILL.md`, `agents/reviewer.md` | Core paths only via `${CLAUDE_PLUGIN_ROOT}`; rules only via `hadk.py`; cite rule IDs and section IDs, not headings |

## Rules of change

- After any change — `tools/tests/run.sh` (hermetic; Python 3.9+, CI — 3.9/3.10/3.12 on Ubuntu and macOS).
- A new validator result — with a rule ID from the registry and a message ID from `locales/en/messages.json`.
- A template change — edit `templates/src/`, update every `locales/*/strings.json` (`gen-templates.py --pending <lang>`,
  then `--accept`), run `gen-templates.py --write`.
- Version — in `VERSION`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `rules/registry.json` and the
  README badge at once, with a dated `CHANGELOG.md` section (a test checks it). A release = tag `vX.Y.Z` on that commit:
  the `release` workflow publishes a GitHub Release with the CHANGELOG section.
- English everywhere; Cyrillic only in `locales/ru/` and legacy test fixtures (CI checks); machine IDs ASCII-only.
- No personal names, absolute paths or names of other people's projects in files (CI checks paths).
- Documents are changed by scripts only through a temp file and an atomic replace keeping permissions (lesson of 1.0.0:
  the map shipped empty).
