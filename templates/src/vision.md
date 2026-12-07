<!-- t:vis.title -->
# <Device> — vision and product

<!-- t:vis.intro -->
HADK process map template (`docs/process-map.md` in the core). One file for Phases 0–2 (the product part). The full market study of layer 2 —
in `research/`. A structured start — `/hw:interview`.

<!-- t:vis.vision -->
## 1. Vision
Main task · for whom · why this device.

<!-- t:vis.scan -->
## 2. Scan of comparable products and references
What already exists · what we take · how we differ (layer 1 — briefly).

<!-- t:vis.reference -->
**Reference design** (only if the device is built on an existing one; otherwise delete down to §3): name · revision ·
source · what it covers · a built unit at hand or documents only · known errata. Within its scope everything stays as in
the reference — record that as a frame in §7; only deviations are discussed (`RDEV-NN`, each with the D-ID of the
decision). Inherited numbers, interfaces and
requirements are still written down (§4, ICD, requirements) with the reference as the source. Deviations in circuit
details stay with the schematic sheet; here — those that change the product or the architecture.

{{table:vision.deviations}}

<!-- t:vis.bounds -->
## 3. Boundaries and exclusions
What the device deliberately does NOT do · power · format (rack / desktop / Eurorack) · size.

<!-- t:vis.counts -->
## 4. Interfaces by number
Checked against the ICD; keep the `<!-- hadk:… -->` comments, replace N with numbers (send/return — in pairs).

{{list:vision.counts}}

<!-- t:vis.scenarios -->
## 5. Scenarios
Connecting · switching on · playing/working · switching off · service · misuse
(wrong power, shorted cable, input overload).

<!-- t:vis.success -->
## 6. Success criteria
What "it worked" means (the owner decides; the value gate before hardware is optional, `gate.value`).

<!-- t:vis.frames -->
## 7. Product frames
Standing constraints that follow from the owner's decisions (not a gate: they check nothing, they narrow the space of
decisions). A proposal that contradicts an active frame first needs the owner to cancel it explicitly (status
"cancelled, who, date"), then the rest changes.

{{table:vision.frames}}

<!-- t:vis.layer -->
## 8. Layer and scope
Layer: 1 (any device) / 2 (production) — the owner's decision, date. Product scope: `pcb` · `enclosure` ·
`mechanical` · `mcu` · `fpga` · `algorithm` · `connectivity` — set with `hadk.py scope`; it decides which rules apply.
