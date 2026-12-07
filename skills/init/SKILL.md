---
name: init
description: Connect a project (or a workspace) to the HADK process — create `.hadk/` with settings, journal and crosswalk, the activation block in the project's CLAUDE.md/AGENTS.md; carry over HADK 1.x traces. Use when the owner asks (in any language) to "connect the project to the process / HADK", starts a new device or a new phase of an existing project.
argument-hint: "[project path]"
---

# Connecting to HADK

Arguments: `$ARGUMENTS` (optional — a path). Run commands as separate calls without assigning variables.
Architecture — `${CLAUDE_PLUGIN_ROOT}/docs/architecture.md` (sections `arch-levels`, `arch-activation`,
`arch-language`, `arch-migration`). Talk to the owner in their language.

## Steps

1. **Where.** The path from the arguments; without it — the launch folder. A workspace above and already connected
   projects are shown by `hadk.py doctor` (not `ls ..` — folders outside the Claude Code working area may be denied).
   The launch folder is a workspace root or there is doubt — an `AskUserQuestion` menu "Which folder to connect?"
   (subfolders that look like devices and are not connected yet, up to 4; any other path via "Other"). A project
   inside a project and a workspace as a project are forbidden (the script refuses).
2. **1.x traces** — `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" doctor "<path>"` (and for the workspace root).
   Found — first the migration from `architecture.md` (section `arch-migration`), each step after the owner's "yes".
   **First** — remove the 1.x hook from `.claude/settings.json` (`…/.hadk/tools/hooks/adr-guard.py`): once the
   `.hadk` link is replaced it blocks every edit.
3. **Workspace** (several projects in one folder, the owner wants shared settings) —
   `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" init-workshop "<root>"`; not needed for a single project.
4. **Ask before creating** — one `AskUserQuestion` call with up to three questions:
   - product scope (multi-select): `pcb`, `enclosure`, `mechanical`, `mcu`, `fpga`, `algorithm`, `connectivity` —
     always ask: without a scope every rule applies, firmware ones included; `all` only by the owner's explicit choice;
   - the language of project documents (`ru`, `en`, …; a pack is needed — `locales/`);
   - the language to talk to the owner in (usually the same).
5. **Project** — `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" init "<path>" --scope <list> --documents <tag> --interaction <tag>`:
   `.hadk/process.json` (adopted = current version, layer 1, scope, languages, workspace link), `.hadk/feedback.md`,
   `.hadk/crosswalk.md` (in the document language), the activation block, a line in the workspace's project list.
   Running it again is safe (scope and languages of an existing project — `hadk.py scope` / `hadk.py locale`).
6. **Fill with the owner**, briefly:
   - explanations — only if `init` printed "explanations detailed (default)" (the workspace sets none): an
     `AskUserQuestion` "How shall I explain?" — `detailed` (each decision: what it is, why, what happens without it,
     the options; first) or `brief` (concise technical points) — `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" explanations <style> --path "<path>"`;
   - layer: 1 (for oneself) or 2 (production) — `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" layer <1|2> --reason "<owner's decision>"`;
   - crosswalk: their files and phases ↔ the map (`.hadk/crosswalk.md`), the phase to connect from — only what is
     known; no guesses and no notes like "empty for now";
   - tailoring the owner names right away — `python3 -I "${CLAUDE_PLUGIN_ROOT}/tools/hadk.py" set <rule> <relax|off> --reason "…"`.
   Templates for new documents — `hadk.py template <name> --path <project>` (in the document language).
7. **Summary to the owner** — 3 lines: what was created, layer and scope, what's next (the nearest phase/gate; a new
   device — `/hw:interview`).

## Don't

- Don't connect without an explicit request; don't connect a workspace root as a project.
- Don't edit `.hadk/*.json` by hand: rules — `hadk.py set/unset`, layer — `hadk.py layer`, scope — `hadk.py scope`,
  languages — `hadk.py locale`, explanations — `hadk.py explanations`.
- Don't move or delete 1.x files without the owner's "yes".
