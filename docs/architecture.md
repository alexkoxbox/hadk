# HADK architecture

**Status:** implemented in 2.0.0, extended in 2.1.0 (scope, gate targets, rule deprecation) and 3.0.0 (English core,
any project language, validator contract v3, ADR states) — 2026-10-15. Each version went through independent passes
(Codex — technical, Fable — scenarios). HADK — Hardware Agentic Discipline Kit.

Section IDs: `arch-goals`, `arch-levels`, `arch-modules`, `arch-registry`, `arch-settings`, `arch-activation`,
`arch-commands`, `arch-versions`, `arch-language`, `arch-validators`, `arch-adr`, `arch-feedback`, `arch-pitfalls`,
`arch-migration`.

<a id="arch-goals"></a>
## 0. Goals and constraints

1. **The core updates, local settings are not lost.** The author releases 3.x, a friend has 2.1 with their own
   tailoring — the update neither breaks nor overwrites it.
2. **Per-project settings.** One device — one set of rules, another — a different one; what the workspace shares —
   once.
3. **No clutter.** Everything HADK lives in `.hadk/` folders. The only exception is a block of a few lines in the
   project's `CLAUDE.md`/`AGENTS.md` (§4).
4. **Stays out of the way outside projects.** Meta work in a workspace (docs, library, brainstorming) runs without the
   process.
5. **Works for a single project** without a workspace.
6. **Simple commands** without mandatory parameters: `/hw:init`, `/hw:gate`, `/hw:interview`, `/hw:retro`,
   `/hw:update`.
7. **Python 3.9+** (on macOS — the one from the Xcode Command Line Tools), no dependencies; CI checks 3.9.
8. **One core, any language.** The core is English; contracts (rule IDs, keys, formats, anchors) do not depend on a
   language; project documents are written in the team's language (§7).

<a id="arch-levels"></a>
## 1. Levels and where things live

| Level | What | Where | Changed by | Updated |
|---|---|---|---|---|
| **Core** | Map, rule registry, templates, language packs, validators, skills, agent, hooks | Claude Code plugin `hw` (plugin cache) | the author | `/plugin update` + session restart |
| **Workspace** (optional) | Shared settings, project list, journal of general remarks | `<root>/.hadk/workshop.json`, `feedback.md` | the workspace owner | their git |
| **Project** | Settings, journal, crosswalk | `<project>/.hadk/process.json`, `feedback.md`, `crosswalk.md` | the project owner | the project's git |

```
~/workshop/
├── .hadk/                      ← workspace layer (optional)
│   ├── workshop.json           ← shared tailoring + project list (+ default languages)
│   └── feedback.md             ← remarks not about a specific project
├── pedal/
│   ├── .hadk/                  ← the project MARKER
│   │   ├── process.json        ← adopted, layer, scope, languages, workspace, tailoring
│   │   ├── feedback.md
│   │   └── crosswalk.md        ← only the mapping of files/phases to the map
│   ├── CLAUDE.md/AGENTS.md     ← + activation block (§4)
│   └── docs/ …                 ← the device's engineering artifacts (vision, ICD, audit, log, as-built)
└── … the rest of the workspace — unchanged

~/friend-synth/                 ← a single project: root = project, no workspace
├── .hadk/ (process.json, feedback.md, crosswalk.md)
└── docs/ …
```

One `.hadk/` holds **either** `workshop.json` **or** `process.json`. A project inside a project is not supported.

**The kit's author** keeps a working copy of the repository (an ordinary folder, not part of the process) and adds it
as a local marketplace with a relative plugin path: the plugin loads from it in place, edits show after
`/reload-plugins`. The plugin cache path contains the version — it is never stored (not in settings, journals or
reports).

<a id="arch-modules"></a>
## 2. Core: modules and contracts

| Module | Responsibility | Contract |
|---|---|---|
| **Rule registry** `rules/registry.json` | Everything that can be tailored | §2.1 |
| **compat** `rules/compat.json` | Renames/removals of IDs from **any** supported version to the current one | `{"ids": {old_id: {status: renamed\|removed, replacement, since, reason, issues}}}` |
| **Resolver** `tools/rules.py` | The only reader of settings | `locate(path) → project_root \| none`; `effective(project_root, pcfg?, wcfg?) → §3.4` (in-memory candidates — checked before writing); `apply`; `save_json` (atomic) |
| **CLI** `tools/hadk.py` | The only writer of `.hadk/*.json` | `init`, `init-workshop`, `set/unset`, `layer`, `scope`, `adopt`, `locale`, `anchors`, `template`, `gates`, `show/json`, `doctor`, `status`; a candidate is checked before writing |
| **Document model** `tools/docmodel.py` + `schema/documents.json` | Finds tables, columns, lists and values in project Markdown in any language | §7 |
| **Results** `tools/results.py` + `locales/en/messages.json` | Validator result contract v3 | §8 |
| **Validators** | Facts and checks | result = `rule_id` + `subject` + status + `message_id` + `params`; modes are applied afterwards |
| **Map, templates** | Explanation and forms | the map refers to rule IDs and stable section IDs; templates are generated from `templates/src/` + language packs (§7.4) |
| **Skills** `init`, `gate`, `interview`, `retro`, `update`; agent `reviewer` | Agent work | core paths — `${CLAUDE_PLUGIN_ROOT}` in skill text; rules — only through the resolver; references — to rule IDs and section IDs, never to headings |
| **Hooks** | SessionStart — project status line; PreToolUse — protection of accepted ADRs | §4.3 |
| **Versions** | `VERSION` = plugin version = registry version | consistency test |

**Modularity rule:** only the resolver reads settings; a skill never derives the set of rules from the map's text.

<a id="arch-registry"></a>
### 2.1. Rule registry

The registry holds only what is **actually checked by something**: a validator check, a gate checklist item, a
procedure with its own artifact (review, FMEA, gate). In 3.0.0 — 56 rules in 14 groups. The rest of the map is prose
and is not tailorable by ID.

| Field | Meaning |
|---|---|
| `id` | `group.rule`, ASCII; **never renamed or reused** — instead of a rename a new ID + the old one deprecated |
| `group` | A group is a registry entry too, with its own modes |
| `kind` | `check` · `procedure` · `document` · `invariant` |
| `default` | `on`; `off` — a rule the project switches on itself (`gate.value`) |
| `modes` | Allowed modes; for `relax` — its meaning ("a hint, does not block", "one review instead of two") and allowed parameters with types |
| `critical` | Tailoring a critical rule is **loud**: in the output of every validator and every gate report |
| `applies_to` | Optional: `{"any": [scope…]}` — the rule applies only if the product's scope has at least one of them; otherwise `na` with a reason |
| `deprecated_since`, `replaced_by` | A deprecated rule: with `adopted` ≥ `deprecated_since` — `na` ("replaced by X"); for older projects it works as before and the replacement is a `hint`. The ID stays in the registry (removal — not before the next major version, through compat `removed`) |
| `enforced_by` | Stable module IDs (`check-docs`, `audit`, `skill.gate`, `checklist`, `agent`) |
| `since` | Core version where it appeared. Tightening a rule, template, procedure or default = a new rule with a new `since` |

<a id="arch-settings"></a>
## 3. Settings

### 3.1. Format — JSON

The files are edited by agents (by hand — the exception), so the format is machine-oriented: `process.json`,
`workshop.json`, `registry.json`, `compat.json` — the Python standard library, a strict schema check, writing through
a temp file and an atomic replace. Every setting needs a `reason`.

```json
{
  "schema": 2,
  "adopted": "3.0",
  "layer": 1,
  "scope": ["pcb", "enclosure", "mcu"],
  "document_locale": "ru",
  "interaction_locale": "ru",
  "workshop": "..",
  "rules": {
    "series":        {"mode": "off",   "reason": "not for sale"},
    "icd.svc":       {"mode": "off",   "reason": "no service port", "ref": "PF-003"},
    "practice.fmea": {"mode": "relax", "params": {"scope": "critical"}, "reason": "power supply only"},
    "review.double": {"mode": "relax", "reason": "one review at Gate A"}
  }
}
```

`workshop` — a relative path to the workspace folder (no field — no layer). `scope` — the product composition, a
non-empty list without repeats from the closed vocabulary `pcb, enclosure, mechanical, mcu, fpga, algorithm,
connectivity` (meaning — map §3); no field — everything applies; written by `hadk.py scope`. `document_locale` /
`interaction_locale` — BCP-47 tags (§7.3). `explanations` — how the agent explains things to the owner: `detailed`
(each decision: what it is, why, what happens without it, the options) or `brief` (concise technical points, every term still
understandable, reasons and risks kept); no field — `detailed`; project → workspace → default; written by
`hadk.py explanations` (`inherit` drops it) and shown in the session status line with a fixed text (never free text);
it is the owner's preference, not a tailoring, so it takes no `reason`. Schemas 1, 2 and 3 are
read; new files are written as 2, and as 3 only when `explanations` is set — so an older core reports "update the core"
instead of unknown fields. `workshop.json` — the same without `adopted`/`layer`/`workshop`/`scope`, plus `projects` —
relative paths of connected projects (kept by `/hw:init`); its schema 2 adds the workspace's default languages, schema 3
— the default `explanations`. JSON was chosen because the files are written by
tools, not by hand, which removes the main argument for line-based files.

### 3.2. Modes

`on` (default) · `relax` (meaning and parameters — from the registry) · `off`. In prose: enabled / tailored /
excluded. **Computed:** `hint` — a rule newer than the project's `adopted` works as a hint; `na` — not applicable (not
in the scope, a layer 2 rule in a layer 1 project, deprecated); computed modes are never written to settings. A
validator result of an `na` rule is N/A with the resolver's reason.

### 3.3. Order (complete)

1. core defaults → 2. workspace groups → 3. workspace rules → 4. project groups → 5. project rules.

**The layer beats detail; detail matters only within a layer.** Example: workspace `icd.svc off`, project `icd on` →
`icd.svc` = on (project). After the layers, in order: applicability by scope (`na`) → project layer (`na`) →
deprecation (`na`) → newer than `adopted` (`hint`). An explicit setting of a rule that does not apply is kept but has
no effect (a diagnostic). A group mode is allowed only if every rule of the group supports it (otherwise — per rule).
Old IDs are translated through compat first; an old and a new ID in one layer is an error. **`hint`:** a rule newer
than `adopted` works as a hint unless it is set **by its own ID** — a group setting does not accept future rules. A new
critical rule in `hint` is printed loudly.

### 3.4. Resolver result (versioned)

`schema`, `core_version`, `adopted`, `layer`, `scope`, `document_locale`, `interaction_locale`, `explanations` (+ their
sources),
project and workspace roots, settings hashes; per rule — mode, parameters, source layer, reason, reference; separately
— **critical tailoring**; diagnostics. A gate report stores the version, hashes, deviations and critical tailoring —
without cache paths.

### 3.5. Failures

| Situation | Behavior |
|---|---|
| No `process.json` | Not a HADK project |
| `process.json` broken | The project is "broken": gates and irreversible actions — NO-GO; normal work — one loud line, rules do **not** pretend to be applied |
| `workshop` given, but the file is missing / broken | A configuration error (like a broken project) |
| Unknown ID without a compat entry | Error |
| `adopted` newer than the core (a downgrade) | Error |
| `document_locale` without a language pack | Error |

<a id="arch-activation"></a>
## 4. Installation and activation

### 4.1. Distribution

Plugin `hw` from the kit's repository (the marketplace is in the repository itself). Once per machine:
`/plugin marketplace add alexkoxbox/hadk` → `/plugin install hw@hadk`. Commands —
`/hw:init`, `/hw:gate`, `/hw:interview`, `/hw:retro`, `/hw:update` (the plugin namespace guarantees no collisions).

Why not links in `.claude/` (as in 1.x): Claude Code reads settings and hooks only from the launch folder, and skills
from parent folders only up to the git root; a workspace is often not a git repository. The plugin works the same
everywhere.

### 4.2. Activation — by the project marker

A project is "under HADK" ⇔ the nearest folder upwards with `.hadk/process.json`. The workspace marker does **not**
switch the process on.

| Launch | What happens |
|---|---|
| In a project | SessionStart: "HADK 3.x · project pedal · adopted 3.0 · layer 1 · scope pcb · documents ru · talk to the owner in ru · explanations detailed — each decision: what it is, why, what happens without it, the options · tailored rules 4"; project instructions loaded |
| In the workspace, working with a project's files | Claude Code loads the project's instructions on first access — the activation block switches the process on for those files |
| In the workspace, meta work | No process: the root instructions carry no process rules, skills don't trigger, hooks are silent; `/hw:*` without a project answers "HADK is not connected here" |
| A friend, a single project | Like the first row |
| Any other folder | The plugin stays inactive |

**Activation block** (written by `/hw:init`, the only HADK text outside `.hadk/`, between the markers
`<!-- hadk:start/end -->`) goes into the project's `AGENTS.md`; `CLAUDE.md` imports it with `@AGENTS.md` (or carries a
copy if it exists without the import). The block is conditional, so as not to be noisy on reference reading: the
project follows HADK; when **editing** engineering artifacts the map's invariants and the project's rules apply; before
an irreversible step — `/hw:gate`; talk to the owner in the project's interaction language.

"Without the process" in a conversation — only for that session and only for the agent's behavior rules; hooks and
the warning before an irreversible action stay.

### 4.3. Hooks (run in every session on the machine)

- Only code from the plugin by an absolute path; never import or execute project files; no shell eval, no network, no
  writes outside their own output; timeout and output limit.
- Outside a marked project — an immediate exit 0. Any own error — exit 0 (fail-open); block only deliberately (an edit
  of an accepted ADR body inside a project).
- The file is taken from `tool_input.file_path` (canonical path via `realpath`; for a new file — its parent folder) →
  `locate()`.
- Plugin auto-update is off; the version is pinned in the manifest; updating is an explicit decision.

<a id="arch-commands"></a>
## 5. Commands

No mandatory parameters. The project — by the marker from the launch folder or the files being worked on; several
candidates or none — one question.

| Command | What it does |
|---|---|
| `/hw:init` | Connects a project (the launch folder or an optional path; scope and languages — asked as a menu) (`hadk.py init`; workspace — `hadk.py init-workshop`): `.hadk/` (process.json with `adopted` = current version, scope and languages from the owner's answers, `workshop` if a workspace is above; `explanations` — asked after
creation when the workspace sets none), journal, crosswalk in the document language; activation block; a line in the workspace's project list. **Refuses** a folder with `workshop.json` and a folder inside another project. Finds 1.x traces — runs the migration (§12) |
| `/hw:gate` | A gate before an irreversible action. Without arguments — a menu of the gates and targets that apply (`hadk.py gates`: scope, layer, tailoring), the recommended one by phase first; arguments `[A–E] [target]` are a shortcut. Rules snapshot (§3.4) in the report |
| `/hw:interview` | The owner's design interview (Ph0–Ph2; a menu of zones when the vision is partly filled, an optional zone argument): zones, verbatim capture, synthesis into vision, frames, hypotheses, backlog |
| `/hw:retro` | Optional text — the remark itself. Without text: (1) an explicit process remark in the owner's last 3 replies, not yet recorded → record it; (2) otherwise untriaged entries → "there are N — triage?"; (3) otherwise "what in the process gets in the way or is missing?". With text — record and analyse. Result: a setting (locally) or an anonymized issue draft (globally, after the checklist and the owner's "yes") |
| `/hw:update` | Diagnostics only (the core is already updated by `/plugin update` and a restart): per project — news since `adopted`, old IDs in settings (replacement from compat), rules in `hint`, closed issues from the CHANGELOG, anchor counters; changes nothing without "yes"; raising `adopted` is the owner's decision |

<a id="arch-versions"></a>
## 6. Versions and updates

- **Every release reads all supported old IDs** (through the cumulative compat). Migration is not a condition for
  running: after `/plugin update` and a restart everything works with the old settings; `/hw:update` only suggests.
  Updating mid-session is not supported.
- **Versions:** 3.0.**x** — fixes (incl. false positives); 3.**x** — new rules; **4**.0 — removal of deprecated IDs (not
  earlier than one major version after the deprecation).
- **New rules** for a project with an old `adopted` — `hint` until the owner raises `adopted`.
- **Tightening an existing rule** — a new rule (`baseline.target` → `baseline.target-2` in 2.1); the old one is marked
  `deprecated_since`/`replaced_by` and becomes `na` for projects that adopted the new version.
- **`adopted` is not version pinning.** There is one core version per machine; an exact old one — pin the plugin to a
  tag. **Reader 3.x is backward compatible with 2.x settings:** schema 1 configs, Russian 2.x documents without anchors
  and old ADR hashes keep working.

<a id="arch-language"></a>
## 7. Language

### 7.1. What is translated and what is not

The core (map, architecture, templates, skills, tool output) is English. Never translated: rule IDs, JSON keys, file
and command names, `I/A/D/T`, `N/A: <reason>`, `PF-NNN`, `D-NNN`, `EV-NNN`, verbatim quotes in journals, paths,
anchors. Untranslated terms in every pack: gate, baseline, bring-up. English terms inside non-English prose are not
contamination.

### 7.2. Anchors — the main mechanism

Tables, columns and lists that tools read carry HTML comments that are invisible when rendered:

```markdown
<!-- hadk:table=icd.port -->
| ID <!-- hadk:col=port.id --> | Function <!-- hadk:col=port.function --> | … |
|---|---|---|

<!-- hadk:list=vision.counts -->
- Inputs: 2 <!-- hadk:key=in -->
```

A table anchor stands on the line right before the table header; a list anchor — inside the list's section. IDs are
ASCII and defined in `schema/documents.json` (tables → columns with a canonical English label and a `required` flag;
lists → keys; value vocabularies — direction, priority, verdict, ADR states…). An unknown, malformed, misplaced or
duplicate anchor is a FAIL of `docs.anchors`, without falling back to labels. Templates always contain anchors.
Accepted ADRs are never edited automatically (including anchor insertion).

**Recognition order** (per table, then per column): anchor → canonical English label → a label of the project's
document language pack → the built-in `legacy-ru` vocabulary (the exact 2.x strings, frozen in
`locales/ru/legacy.json`). Not "all installed packs". Validators work with column IDs only.

### 7.3. Languages of a project

`document_locale` — the language of project documents (needs a pack, except `en`); `interaction_locale` — the language
the agent speaks with the owner (any tag). Precedence: project → workspace → default (`adopted` < 3.0 → `ru`, the
language of 2.x documents; otherwise `en`). A new `/hw:init` asks both. `hadk.py adopt` to 3.x writes the 2.x default
explicitly. Changing the document language is a separate migration: `hadk.py locale --documents <tag>` refuses until
every recognized table and column of the project is anchored (`hadk.py anchors` — preview; `--write` — atomic
insertion); prose is then translated by the agent, anchors keep the documents machine-readable. `hadk.py doctor`
shows the counters `anchored / canonical / locale-alias / legacy-fallback`.

### 7.4. Language packs and generated templates

`locales/<lang>/pack.json`: schema, core compatibility range (`>=3.0,<4`), aliases (columns, sections, list keys,
values, crosswalk needles), placeholders, glossary (preferred / allowed / do-not-use / untranslatable terms).
`locales/<lang>/strings.json`: translations of template messages, each with the `source_hash` of the English block it
translates. Templates are generated by `tools/gen-templates.py` from `templates/src/*.md` (English text with
`<!-- t:<message_id> -->` block markers and structural placeholders `{{table:…}}`, `{{list:…}}`) into `templates/`
(en) and `locales/<lang>/templates/`. The check fails on a missing, stale (English changed — "needs review") or
orphaned translation, on changed placeholders, on words outside a marked block and on outputs that differ from the
committed files; `--accept` marks a translation reviewed. CI allows Cyrillic only in `locales/ru/`, legacy fixtures and
snapshots; machine IDs are ASCII-only. A new language = a new pack + strings + the generator; no code changes.

<a id="arch-validators"></a>
## 8. Validators — result contract v3

A result is `(rule_id, subject, status, message_id, params)`: a rule from the registry; the subject (`PORT/PORT-03`,
`D2.1`); PASS / FAIL / MISSING / N/A; a key of `locales/en/messages.json` (empty for a bare PASS); JSON-typed
parameters — exactly the placeholder set of the message (`tools/results.py` checks it on the spot). The English text
is a rendering; agents translate the explanation for the owner, keeping IDs and parameters. `--json` on
`check-docs.py` and `audit.py` gives the machine form with `note` (relax / hint). Modes are applied by `rules.apply`:
off → OFF, na → N/A with the resolver's reason, relax/hint → WARN instead of FAIL/MISSING. Exit code: 1 — FAIL/MISSING,
2 — broken settings or a result outside the contract.

<a id="arch-adr"></a>
## 9. ADR states

proposed → accepted → superseded / rejected / withdrawn; a superseded ADR names its successor in a separate
**Superseded by:** ADR-NNNN line (the 2.x inline form "<superseded> ADR-NNNN" in the status is still read). Status
words are recognized through the packs (the Russian status words of 2.x documents are synonyms from `locales/ru/legacy.json`).
Accepted, superseded, rejected and withdrawn ADRs are immutable: the hook allows only the status change accepted →
superseded (with the successor) or withdrawn (without one), as one edit. Body hashes (`docs/audit/adr-hashes.json`):
2.x entries (plain strings) are read as they are; new entries are `{"algorithm": "sha256-body-v1", "hash": …}` (the
body without the status and superseded-by lines — for 2.x files the same value).

<a id="arch-feedback"></a>
## 10. Feedback to the author

1. `/hw:retro` → an entry in the project's (or workspace's) journal. `PF-NNN` references in project settings point to
   the project journal, in workspace settings — to the workspace journal.
2. Locally — a line in the settings with `"ref": "PF-NNN"`.
3. Globally — a public issue only through: a local draft → the **anonymization checklist** (names, paths, client data,
   details of schematics and products, links to private repositories) → the owner's explicit "yes". The verbatim
   quote stays in the local PF entry. With `gh` — sent after "yes"; without — the draft + URL, the number is asked for
   after manual sending. The entry gets `Issue: owner/repo#123`.
4. The author closes an issue with a release; the CHANGELOG lists the closed issues.
5. `/hw:update` shows closed issues; matching them with one's tailoring is done by a person.

<a id="arch-pitfalls"></a>
## 11. Pitfalls the architecture closes

| Pitfall | Solution |
|---|---|
| Edits of the core in place get lost | The core is a plugin; everything of one's own is in `.hadk/` |
| Renumbering breaks settings | Permanent IDs; no renames — deprecate + new |
| Tailoring in two places | Only in settings; the crosswalk is a mapping |
| Silent tailoring | A reason is mandatory; a snapshot in every gate; critical tailoring is flagged prominently |
| An update silently tightened rules | New — with a new ID and `hint` until `adopted` |
| A new core does not understand old settings | Cumulative compat in every release; reader 3.x reads 2.x |
| Validators bound to one language | Anchors + column IDs; packs for labels; legacy-ru for 2.x documents |
| Translations drift | Source hashes, generated templates, CI check |
| Ambiguous layer order | The complete order §3.3 |
| Every module reads settings itself | One resolver |
| The process gets in the way of meta work | Activation only by the project marker; a conditional block in the project's instructions |
| A workspace accidentally became a project | `/hw:init` refuses; one role per `.hadk/` |
| Hooks across the whole machine | Fail-open, never execute project files, no network |
| A bloated registry, "unknown ID" as normal | Only checkable things in the registry |
| A cache path in documents | Never stored |

<a id="arch-migration"></a>
## 12. Migration from 2.x and 1.x

**From 2.x:** nothing is mandatory — 3.x reads 2.x settings (schema 1) and Russian documents without anchors
(legacy-ru). `/hw:update` suggests: `hadk.py scope` (otherwise firmware rules apply too); the kill-criterion column in
`register.md`; a FW baseline table or an `N/A: reason` row in every `as-built/SN-*.md`; `decisions.md` with the accepted
ADRs; `hadk.py anchors --write` (optional, needed before changing the document language); `hadk.py adopt` to 3.0
(keeps `ru` documents explicitly).

**The activation block** changes with the core, not with `adopted`: `hadk.py doctor` and the session status line report
"activation block outdated" whenever a project's block differs from the current core's; `/hw:update` offers
`hadk.py init <path>`, which rewrites only the block (settings untouched).

**From 1.x — step 0 before anything else:** remove the 1.x hook (`…/.hadk/tools/hooks/adr-guard.py`) and the links
`.claude/skills/hw-*`, `.claude/agents/hw-reviewer.md` from `.claude/settings.json`. Otherwise, once `.hadk` is
replaced, the hook will not find its file, Python returns code 2, and PreToolUse blocks **every** edit in sessions from
that folder. Then (`/hw:init` recognizes 1.x traces and guides step by step, each after "yes"):
1. the `.hadk` link → removed; a workspace layer folder takes its place;
2. `docs/process-feedback.md` → `.hadk/feedback.md`;
3. tailoring written as prose in the crosswalk → entries in `process.json` (the agent proposes, the owner confirms);
   `docs/process-crosswalk.md` → `.hadk/crosswalk.md`;
4. the process section of the root `AGENTS.md` → activation blocks in projects; in the root — one line "HADK applies
   in projects with `.hadk/`";
5. references in documents to `.hadk/docs/process-map.md` → to the map by name.
