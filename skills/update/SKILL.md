---
name: update
description: What changed after a HADK core update and what to do in projects — new rules, outdated names in settings, closed issues, migration steps, 1.x traces. Use when the owner asks (in any language) to "update the process / HADK", "what's new in the kit", after `/plugin update`, or when the session status reports diagnostics.
argument-hint: "[project or workspace path]"
---

# Updating HADK

Diagnostics and proposals only; nothing changes without the owner's "yes". Commands — without assigning variables.
Talk to the owner in the project's interaction language.

1. **The core** is updated by Claude Code itself (`/plugin update hw@hadk`, then a new session). Mention it only if the
   owner asks to update or asks how; not in the report. Every version reads old settings, so projects don't break
   before step 3.
2. **Report** — `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" doctor [path]`: in a workspace — for every project of
   its list, in a project — for it. Briefly to the owner: core version; per project — news since `adopted`, rules in
   hint mode, outdated/removed IDs in settings, broken settings, anchor counters, 1.x traces; closed issues — "check
   tailoring with these references".
3. **Proposals** — one `AskUserQuestion` with `multiSelect` "What shall I do now?", only the proposals that apply to
   this project (up to 4, the safest first; the rest in the next menu); nothing is done without being selected:
   - "activation block outdated" in the report (any version — the block changes with the core) →
     `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" init "<path>"`: refreshes only the block in AGENTS.md/CLAUDE.md,
     settings untouched; the safest — first in the menu;
   - an outdated ID → `hadk.py unset <old>` + `hadk.py set <new> …` with the same reason;
   - tailoring that is no longer needed (issue closed) — `unset`; the journal entry → "done in <version>";
   - raising the project's `adopted` — at the nearest phase or gate, by the owner's decision:
     `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" adopt --reason "<owner's decision>" [--path P]` (to the current
     core version); rules from hints become normal — the list comes from the step 2 report;
   - **2.0 → 2.1+**: product scope — `hadk.py scope <list>` (without it firmware rules apply too); the kill-criterion
     column in `register.md`; a FW baseline table or an `N/A: reason` row in every `as-built/SN-*.md`; `decisions.md`
     with the accepted ADRs;
   - **2.x → 3.0**: nothing is mandatory — Russian documents without anchors are read (legacy); `hadk.py adopt` keeps
     the document language explicitly; anchors — `hadk.py anchors` (preview), `--write` after "yes" (needed before
     changing the document language with `hadk.py locale --documents`);
   - 1.x traces — migration from `docs/architecture.md` (section `arch-migration`), **first** — the 1.x hook in
     `.claude/settings.json`.

If the owner edited core files by hand (the author's working copy is the exception) — stop: save the change (patch),
move what settings can express into `.hadk/`, the rest — an issue; never carry it over automatically.
