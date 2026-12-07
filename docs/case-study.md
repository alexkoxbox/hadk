# Examples of problems the map is meant to catch

Typical problems of a hardware project run by a process carried over from software (vision, features, ADRs, roadmap,
reviews), with AI agents doing much of the work. The circuit can be correct and the device still awkward or impossible
to assemble, test and repair. The examples are generalized from practice; they do not describe one particular device.

| Possible problem | What it leads to | Map mechanism |
|---|---|---|
| One side of an interface gets real connectors, the other stays on pin headers | Temporary wiring; testing through workarounds | ICD with numbers taken from the vision; Gate A: every scenario is a full signal path, IN↔OUT; `check-docs.py` cross-checks the numbers (§4, §7 item 1) |
| Functions duplicated per channel without a reason; paired channels wired differently | A more complex harness, assembly errors | Function ownership (Phase 4), pair convention; `audit.py` compares the two sides of a pair net by net |
| Connectors scattered over the board; panel controls on loose jumper wires | A dense harness; the enclosure does not close | The mechanical sketch (Phase 5c) is frozen before placement; 3D with cables before routing; `audit.connectors` + allowlist |
| Footprints taken from the library, not from the real parts | Parts do not fit or sit on bent leads | Invariant "footprint from stock"; `footprints.csv` requires a measurement or datasheet and `fit_evidence` |
| The assembly document is built from library default values | Wrong parts are fitted; the discrepancy gets explained away instead of stopping the assembly | The assembly configuration register is the single source of the BOM; "UNDEFINED" instead of defaults |
| Polarized parts reversed; ERC is green | Rework, time lost on diagnosis | Polarity is checked by pad nets and function; `polarity.csv` shows the net of every pad |
| No test points, no access for a probe | Slow diagnosis, wires soldered to the board | Testability at each sub-stage: TPs on the top layer, access with the lid removed (`testpoints.csv`) |
| Board marking too small or in the wrong orientation | Connection errors | Marking is checked on a 1:1 Gerber render or on the first article |
| A new power circuit goes to the board without a breadboard test | A missing or unstable rail | A new power topology is tested on a breadboard under load before Gate B; rail table |
| The first power-on happens inside the enclosure | No access for measurement or rework | Gate C: a minimal safe configuration on the bench, expectations written down in advance |
| Controls are held only by solder; knobs do not match the shafts | Unreliable in use | The control is fixed to the panel with a nut; shaft ↔ knob, torque, retention |
| The reviewer yields to the executor without re-checking | The error reaches the board | §8: an objection is answered only after re-checking the source; the reviewer closes the finding |
| Every small step is negotiated with the owner | Loss of pace, fatigue | §2: one large pass, a closed list of stop conditions, a report of ≤ 7 items |

**What matters here.** Two agents agreeing is not evidence. Electrical correctness does not guarantee that the device can
be assembled, closed, tested and repaired. The map shifts verification from "the circuit is correct" to "the whole device
is correct" and requires **objective evidence artifacts** instead of the word "checked".
