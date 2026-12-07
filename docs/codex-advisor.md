# Codex as an independent advisor and reviewer

Protocol for a second agent (OpenAI Codex CLI) working alongside the main executor (Claude Code). Codex works
**read-only** and does not edit files: it looks for gaps, contradictions and failure modes, while the executor decides
what to accept and shows disagreements to the owner as a dissent.

## Invocation

The first consultation of a work stage starts a new session:

```bash
codex exec -m <model> -c model_reasoning_effort="high" -s read-only \
  --output-last-message /tmp/codex-<project>.md "[advisor] <question, context, file paths>" </dev/null
```

Further consultations within the same stage continue **the same** session (the advisor accumulates the stage's context).
The session ID is shown in the output of the first run (`session id: …`); save it. `--last` is safe only if nobody else
runs Codex from this directory:

```bash
codex exec resume <SESSION_ID> -c model="<model>" -c model_reasoning_effort="high" \
  -c sandbox_mode="read-only" --output-last-message /tmp/codex-<project>.md "[advisor] <question>" </dev/null
```

- Start a new session at a stage boundary (phase closed, gate) or when the advisor has started to drift.
- `</dev/null` is mandatory: without it `codex exec` waits for stdin and hangs.
- Outside a git repository, add `--skip-git-repo-check`.
- A marker at the start of the prompt (e.g. `[advisor]`) can conveniently be tied to an instruction in `~/.codex/AGENTS.md`
  that switches Codex into advisor mode.

## When to call it

- the owner explicitly asks;
- an ADR-level decision: architecture, precedent, irreversible action;
- a fork between viable approaches;
- a non-obvious bug;
- a review before a gate (two independent reviews where the map requires them — section `map-agents`, rule `review.double`).

## How to ask

- Question + minimal context + **file paths** and the baseline (Codex reads the repository itself).
- Paste diffs into the prompt in full; do not paste whole files.
- Ask for findings with a severity (Blocker / Major / Minor / Observation) and a **specific fix**.
- Triage the answer: what you agree with, what you don't, and why. Report disagreement to the owner as a dissent; never
  silently adopt either your own position or the advisor's.
