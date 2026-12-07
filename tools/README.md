# Tools — enforcing the process map

Map — [../docs/process-map.md](../docs/process-map.md) §9. Validators extract **facts** and compare them with manual
canons; they never invent decisions or expected values. Run with `python3 -I <script>` (no dependencies, Python 3.9+).
In Claude Code the core path is `${CLAUDE_PLUGIN_ROOT}/tools`.

| File | What it does |
|---|---|
| `rules.py` | Resolver — the only reader of settings: `locate`, `effective` (core → workspace → project, scope, languages), `apply` (modes on/relax/off/hint/na on results), `summary` |
| `hadk.py` | CLI and the only writer of `.hadk/*.json`: `init [--scope --documents --interaction]`, `init-workshop`, `set/unset`, `layer`, `scope`, `adopt`, `locale`, `anchors [--write]`, `template`, `gates [--json]`, `show [--md]`, `json`, `doctor`, `status` |
| `docmodel.py` | Document model: tables, columns, lists and values in any language — anchor → canonical label → pack → legacy-ru; anchor insertion and counters |
| `results.py` | Result contract v3 `(rule_id, subject, status, message_id, params)` and the English rendering (`../locales/en/messages.json`) |
| `report.py` | Common validator output: rules snapshot, critical tailoring loudly, FAIL/MISSING block, WARN does not; `--json` |
| `check-docs.py <project> [--gate A..E] [--target …] [--snapshot …] [--manifest …] [--freeze-adr] [--json]` | Documents: presence per the `(gate, target)` table (audits by CSV name, as-built — SN-*.md), anchors, ICD (vision counts, core of every table, placeholders, IDs), requirements (core, I/A/D/T method), trace of the critical (from Gate B), dangling REQ/TEST/Design IDs, "N/A" without a reason, candidates, assembly register ↔ refdes and pairs, A/platform budgets, pinmap ↔ board nets, FW baseline in as-built, kill criteria, decision index, evaluation log (`gate.value`), immutability of accepted ADRs, baselines |
| `manifest.py create\|verify` | Target baseline: required roles and meta (pcb — gerber, drill, bom; panel; case; power; release; fw and lock — binary + source revision, toolchain, hardware revision, no snapshot), sha256, paths relative to the manifest; atomic write |
| `gen-templates.py --check\|--write\|--accept\|--pending` | Templates of every language from `../templates/src/` + `../locales/*/strings.json`; fails on missing/stale/orphan translations and unmarked text |
| `easyeda/epro2.py` | Strict offline reading of an EasyEDA Pro `.epro2` snapshot for one design (SCH ↔ BOARD ↔ PCB): device attributes, board, pad nets, geometry, conflicts, coverage. Ambiguity — refusal |
| `easyeda/audit.py facts <snapshot> --out <project>/docs/audit [--design …] [--pcb …] [--json]` | Audits `consistency`, `footprints` (key fp_uuid, `fit_evidence`), `polarity`, `testpoints`, `connectors` (+ `connectors-allowlist.csv`), `pairs` (by `pairs-map.csv`). Status from evidence fields; negative evidence — FAIL |
| `hooks/adr-guard.py` | PreToolUse hook: in an accepted ADR of a HADK project — only the status change accepted → superseded (with the successor) / withdrawn; outside a project and on its own error — lets everything through |
| `hooks/session-start.py` | SessionStart hook: in a HADK project — a status line (version, adopted, layer, languages, tailoring; critical tailoring is flagged prominently); outside — silent |
| `tests/run.sh` | Hermetic regression: legacy RU fixtures, EN/RU anchored and mixed fixtures, synthetic snapshot, manifest, hooks, resolver, `hadk.py`, generator, document integrity, plugin manifest, versions, Cyrillic allowlist |

Validators are strict: exit 1 on any FAIL/MISSING; `--advisory` is for hints along the way only. Every result carries
a rule ID from `../rules/registry.json` and a message ID; project rule modes apply automatically.

Skills — `../skills/`, the review agent — `../agents/reviewer.md`, hooks — `../hooks/hooks.json`.

**A new EDA adapter** (KiCad and others): a folder `tools/<eda>/` with the same contract — extract facts (refdes,
footprint and its pads, pad nets, layer) and write the same CSVs with the same manual columns. Without an adapter, the
pinmap check reads `docs/audit/pin-nets.csv` (`refdes,pad,net`).

**Conventions the scripts rely on:** test points — refdes `TPn`; keep the `<!-- hadk:… -->` anchors in documents;
pairs — `docs/audit/pairs-map.csv` (`pair_id,side_a,side_b`) by the convention in `architecture.md`; the assembly
register — `docs/assembly-register.csv` (or the file named in `.hadk/crosswalk.md`); owner decisions — "ADR-NNNN" or
"Name YYYY-MM-DD".

**Limitations:** nets come only from the board (schematic connectivity is not computed), so polarity, pairs and
consistency come after importing the schematic into the PCB; symbol pin ↔ pad correspondence is not extracted (the
reviewer confirms it in the polarity evidence chain); silkscreen readability, mechanics and probe access are not
automated (Gerber render, 3D screenshots — the owner); ADR edits through Bash are caught only by check-docs, not the hook.
