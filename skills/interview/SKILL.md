---
name: interview
description: The owner's design interview for a device (phases 0–2 of the HADK map) — a structured interview by zones (vector and character → people and scenarios → interfaces and hands → frames and what we do NOT do → success and failure criteria → risks and hypotheses → service and life → layer and scope), verbatim capture, synthesis into vision, frames, hypotheses and backlog. Use when the owner asks (in any language) to "run an interview", "pin down the vision", "product questions", "check the vector", starts a new device, or /hw:interview [zone].
argument-hint: "[zone]"
---

# Design interview

Arguments: `$ARGUMENTS` (optional — one zone). Map — `${CLAUDE_PLUGIN_ROOT}/docs/process-map.md` (section
`map-phases`, Ph0–Ph2); templates — `hadk.py template <name>` (`vision.md`, `features.md`, `register.md`,
`backlog.md`, `decisions.md`) in the project's document language. The goal is to draw out the owner's **intent and
feel** ("what I want to do with my hands, what I want to hear/see") and turn them into recorded understanding. This
is not collecting requirements for formulas and not an acceptance. Ask in the owner's language
(`interaction_locale`); write the protocol in the document language; quote the owner verbatim in their words.

## Preparation

The project is not connected to HADK (`hadk.py locate` — not a project) — `/hw:init` first, then the interview.
Read what exists: the project's instructions, `docs/vision.md`, `docs/decisions.md`, `docs/backlog.md`,
`docs/evaluation-log.md`, the latest session log. Don't ask what is already answered — check it: "the documents say
this, is it still true?".

## Choosing zones

With an argument — only that zone. Without one: nothing about the product is recorded yet — a full pass in order;
the vision is partly filled — one `AskUserQuestion` menu "What shall we go through?" with up to 4 options: the zones
still empty or contradictory (the first one "(Recommended)"), "Full pass"; other zones via "Other".

## Zones

1. **Vector and character:** is it built on a reference design (which one, what stays as is — then zones 3–4 discuss
   only deviations, the other zones in full); what it is in one sentence; one property that must be there; one loss you are ready to
   accept; a sign of failure ("if after a month X — the idea did not work").
2. **People and scenarios:** who besides you; a real episode of use from connecting to switching off; mistakes.
3. **Interfaces and hands:** what connects, what is turned and pressed, what is seen; numbers ("Interfaces by number").
4. **Frames and what we do NOT do:** standing constraints (`vision.md` §7, FR-IDs); what is deliberately excluded.
5. **Success and failure:** how we will know it worked; what we will see to declare the value hypothesis refuted — and
   whether that stops the project or only leads to corrections ("I build it anyway" is a complete answer, don't press).
6. **Risks and hypotheses:** what is unknown and what is most expensive to learn late (HYPs; a kill criterion where
   spending depends on the answer).
7. **Service and life:** repair, updates, calibration, what changes over time.
8. **Layer and scope:** for oneself or production; is there an MCU / FPGA / algorithm / own mechanical parts (scope).

## How to run it

- One zone per turn: `AskUserQuestion`, up to 4 questions; each — one thought in plain words. Answer options inside a
  zone are prompts, not a closed list; "Other" is a welcome answer; never mark them "(Recommended)" — the interviewer has
  no opinion on answers (the zone-selection menu above is the only place with a recommendation).
- One layer deeper: an evaluative answer ("cool", "unclear") → a question about a concrete moment.
- After a zone — a reflection in one or two sentences "I heard it this way: …"; the owner corrects at once.
- Separate a **decision** ("we do it this way"), a **wish/hypothesis** ("I'd like to") and an **observation**
  ("yesterday I noticed"); a decision has evidence, a cost and a check. A moment's irritation is not a decision:
  irreversible things (ADR, cutting a mechanism) — only after a check on the prototype.
- Don't propose solutions during the interview; the interviewer's ideas go to notes.
- Explain a question at the depth of `explanations` (`hadk.py status`): the owner may not know the domain — a term
  without plain words is not a question. "Shorter" / "I don't understand" — offer `hadk.py explanations`, and record
  the remark in the process journal in the same turn.

## Capture (as you go)

`docs/log/YYYY-MM-DD_design-interview.md`, appended after each zone:

```
## Zone N — name
**Question.** …
**Owner:** verbatim (quotes).
**Mark:** decision / wish / observation · interviewer's note.
**Reflection:** one sentence — confirmed / corrected.
```

## Synthesis (a separate pass after the last zone)

1. `vision.md`: vision, reference design and deviations (§2), scenarios, interfaces by number, frames (FR-IDs), success criteria, layer and scope.
2. `register.md`: hypotheses, with kill criteria where spending depends on them; `features.md`: features with an observable effect and a failure mode.
3. `backlog.md`: new questions and tasks; `decisions.md`: the owner's decisions with D-IDs.
4. An independent review of the synthesis (a second agent): contradictions with decisions and frames, unspoken
   risks — dissent to the owner.
5. Show the owner the vision and the list of decisions for confirmation; record decisions only after that.

## Don't

- Don't run it "by the script" if the owner went into an important topic: follow them, pick the zone up later.
- Don't turn the interview into a feature list: the value is in reasons and feelings; features come later.
- Don't record decisions without the owner's confirmation.
