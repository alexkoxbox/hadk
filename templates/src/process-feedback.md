<!-- t:pf.title -->
# Process feedback journal — <workspace>

<!-- t:pf.intro -->
Kept by `/hw:retro` (map §12). About the **process**: map, templates, validators, skills, agents. Device
defects — in the post-build review, `tech-debt.md`, backlog. New entries on top. Not a gate: the journal blocks nothing.

<!-- t:pf.fields -->
Fields: **Who** — owner / agent. **Context** — direct / gate (link to the report) / post-build review (link) /
validator (command or reproduction). **Project / phase** — phase from the crosswalk, otherwise "—". **Type** — escaped
defect / noise / friction / gap / wish. **Element** — rule ID from the registry (`rules/registry.json`) or a file of
the map/template/skill. **Scope** — local (project or workspace settings, `hadk.py set`) / global (core, issue).
**Status** — new / accepted / done / rejected / deferred / proposed to the core. **Issue** — `owner/repo#N` for
global ones (only after the anonymization checklist and the owner's "yes"; the verbatim quote stays here).

---

<!-- t:pf.example-h -->
## PF-001 · YYYY-MM-DD · <about what, 3–7 words>

<!-- t:pf.example -->
- **Who:** owner · **Context:** direct · **Project / phase:** <project> / Ph5
- **Type:** noise · **Element:** <rule ID, e.g. `icd.svc`, or a file>
- **Scope:** local · **Proposal:** <a concrete change: file, what changes>
- **Status:** new · **Done in:** — · **Issue:** — · **Decision:** <who, date; for "rejected" — why>

<!-- t:pf.example-quote -->
> <the owner's words verbatim; for an agent's entry — "Observation:" and facts with links>
