# HADK Manifesto

**HADK is a platform of engineering discipline for developing hardware products of any type, domain and scale,
run by a person and AI agents together.** It is not the process of one class of devices but an umbrella: from a
breadboard utility to a production product, from an analog circuit to a device whose main value is firmware, DSP,
FPGA logic or an algorithm.

## What we believe

1. **We design the product, not a single artifact.** Function, electronics, mechanics, software, assembly, test and
   service are reconciled continuously; unpleasant discoveries come before irreversible steps.
2. **"Verified" means objective evidence** — a file, a table, a measurement, a log, an evaluation record — not the
   agreement of people or agents, and not a green ERC/DRC.
3. **Gates protect irreversible actions; they do not re-open decisions.** Ordering a board, an enclosure, a part with
   no substitute, committing to a platform, one-time chip operations, releasing firmware to users — yes; "do we like
   the idea" is the owner's decision, not a procedure.
4. **One process, many profiles.** Shared phases, gates and invariants; which rules apply is set by the product's
   composition (scope) and layer (prototype / production release), not by a separate process per domain.
5. **The process adapts instead of being imposed.** Any rule can be tailored for a project — with a reason, visibly
   and reversibly; tailoring a critical rule is visible in every gate.
6. **The process learns.** Every escaped defect and every useless check is a signal; the retro turns experience into
   changes of the core, each with a test that fails without the change.
7. **Agents are full participants, but a person decides.** An executor, independent reviewers working from sources,
   dissent instead of silent agreement; GO / NO-GO belongs to the owner only.
8. **One core, any user language.** Contracts (rule IDs, keys, formats) do not depend on language; project documents
   are written in the team's language.

## Where our practices come from

Not from one book. The platform **absorbs what works from any engineering discipline** and widens the umbrella of
domains as experience grows:

- systems engineering (ISO/IEC/IEEE 15288, INCOSE), quality (ISO 9000), reliability (FMEA);
- electronics: circuit design, PCB, power, EMC, testability;
- software and firmware: architecture, resource budgets, CI and regression, reproducible builds, update and
  recovery, security;
- DSP, FPGA and algorithmic R&D: reference models, falsifiable hypotheses, perceptual validation;
- mechanics, 3D modeling and CAD, machining, sheet metal and bending, enclosures, 3D printing;
- manufacturing: DFM/DFA, incoming inspection, first article, golden sample, packaging;
- product work: vision, interviews, feature acceptance by observable effect.

A new practice enters the core if it solves a real problem of product development, is verifiable, and does not turn
the process into bureaucracy. The handbook [`docs/sources/handbook.md`](docs/sources/handbook.md) is one of the
sources, not the only one.

## What we don't do

- We don't transplant big-company processes wholesale: only what pays off for one developer or a small team with
  agents.
- We don't multiply documents for their own sake: one topic — one home.
- We don't bind to one tool: EDA, CAD and programming languages are adapters, not the foundation.

## Where we are going

From a discipline to an environment for developing hardware projects: process, checks, knowledge and tools in one
place, for any domain. Every step comes with evidence that it helps make better products.
