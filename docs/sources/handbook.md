# Engineering Development of an Electronic Device
## A complete reference on design domains, reviews, verification, engineering artifacts and control points

**Version:** 1.0 · **Date:** 15 October 2026  
**Purpose:** self-audit of an existing process, designing a development process from scratch, work by a single engineer or a small team with AI agents.  
**Scope:** electronic devices, PCBs, analog and digital audio equipment, embedded firmware, enclosures and cable assemblies; adaptable from a one-off prototype to a small production run.

> **Document status.** This is a practical methodological reference and a proposed process architecture, not the text of a standard and not a list of legally mandatory checks. The PDR/CDR/TRR, verification/validation, DFM and similar terminology follows generally accepted engineering practice; the names of some local reviews, abbreviations and templates are proposed here for convenience. Which standards and laws apply is determined by the specific product and market.
>
> **Origin.** Compiled by an AI agent at the maintainer's request, to collect engineering practices and learn from typical problems. It is not a normative source: check requirements against the original standards and laws.

---

# 1. How to use this document

This reference serves four functions at once:

1. **Catalog of design domains:** what an engineer must take into account besides the schematic and the PCB layout.
2. **Catalog of checks:** when and in what form to check the design, before fabrication and after.
3. **Model of a controlled process:** inputs, outputs, decision owners, criteria for moving between stages.
4. **Audit checklist:** a tool for finding gaps in an existing workflow.

**Recommended way to apply it:** first go through sections 2-4 and compare them with your own process; then assess coverage using section 13; add the missing checks and artifacts without copying the whole structure literally. Assess each item not by whether a document exists, but by whether there is **verifiable evidence**.

**Three levels of rigor:**

- **L0 - exploratory / personal prototype.** Minimal requirements, an interface list, a layout sketch, control of critical risks and a brief test log are sufficient.
- **L1 - serious one-off product.** Requires schematic and mechanical consistency, assembly and service, a test matrix, a BOM, revisions, clear gates and confirmation of critical decisions.
- **L2 - small series / commercial product.** Adds repeatable manufacturing and testing, production documentation, supplier control, a change procedure, quality, packaging, regulatory compliance, and a warranty/service process.

**Principle:** apply a check according to risk, not because an abbreviation for it exists. A high cost of change, hazards, complex interfaces, new technologies and external suppliers all increase the required depth.

# 2. Basic ontology: do not mix up four different things

| Entity | What it is about | Example | Output |
|---|---|---|---|
| **Design domain / discipline** | A part of the design work | Power design, mechanical layout, firmware | Schematics, calculations, models, specifications |
| **Design for X (DfX)** | A cross-cutting property of the product | Serviceability, Manufacturing, Testability | Constraints, design rules, evidence |
| **Engineering review** | A point of independent/formal checking | Schematic Review, PDR, PCB Layout Review | Findings, decisions, action items |
| **Gate / milestone** | Permission to proceed to the next irreversible step | Release to PCB fabrication | Go / Conditional Go / No-Go |
| **Verification** | Evidence that a stated requirement is met | THD+N measured under specified conditions | Record and pass/fail result |
| **Validation** | Evidence that the thing is fit for the real task | Controls are convenient in the assembled enclosure | Scenario test, observations |

**Important:** having a separate "Serviceability Review" does not replace designing for serviceability. Conversely, well-thought-out connectors without an evidence-based check do not guarantee that the product can actually be disassembled.

## 2.1. What Design for X is

**Design for X** is a family of practices in which a requirement on a product property is built into the design itself: for example, designing *for* assembly, testing, repair, reliability. Classic and commonly used terms: DFM, DFA, DFT, DFR. Abbreviations for the other domains are not standardized: it is better to write the full English name so as not to multiply ambiguous acronyms.

## 2.2. What evidence is

Evidence is not the phrase "checked", but an object from which the check can be reconstructed: a 3D assembly snapshot with dimension chains; a DRC/ERC report; a test-point map; an oscilloscope measurement; a Gerber and BOM revision; a record of fitting the board into the enclosure; a video of the disassembly procedure; a registered risk with an accepted decision.

## 2.3. What counts as done

**Readiness is not the percentage of finished drawings but the absence of unverified critical assumptions.** Example: the entire schematic may be finished, but if it has not been verified that the board can physically be removed from the enclosure with the pots installed, it is too early to move to fabricating the mechanics.

# 3. Complete map of engineering design domains

Instead of a long list of abbreviations, it is useful to divide the work into **subject disciplines** and **cross-cutting DfX qualities**.

## 3.1. Subject disciplines

| Discipline | Main tasks | Typical result |
|---|---|---|
| **Systems engineering** | Needs, product boundaries, requirements, architecture, trade-offs, risks | Requirements baseline; system diagram; verification plan |
| **Functional design** | Functions, modes, states, indication, transitions | Functional map, state diagram, use cases |
| **Electrical architecture** | Power, domains, protection, interfaces, signal chains | Block diagram, power tree, interface specifications |
| **Analog electronics** | Gain, filtering, noise, bias, overload, stability | Schematics, SPICE, budgets, lab measurements |
| **Digital electronics** | MCU/DSP, clocking, buses, logic levels, memory | Schematics, timing/memory budgets, pin allocation |
| **PCB engineering** | Stackup, placement, return currents, routing, DRC, manufacturing constraints | PCB layout, fabrication outputs |
| **Mechanical design** | Geometry, enclosure, fasteners, clearances, supports, loads | 3D assembly, drawings, mechanical parts BOM |
| **Industrial design / UX** | Legibility, placement of controls, tactile feel | Panel, ergonomic mock-up, user scenarios |
| **Firmware / DSP / software** | Firmware architecture, algorithms, boot, errors, updates | Code, binaries, tests, release notes |
| **Interconnect / harness design** | Cables, connectors, pinouts, lengths, retention, routing | Cable schedule, pinout, harness drawing |
| **Power / thermal / EMC** | Power budget, thermal behavior, electromagnetic compatibility | Calculations, test reports, mitigations |
| **Verification and test engineering** | Verification strategy, measurements, fixtures, automation | Test plan, procedures, test fixtures, results |
| **Production / quality engineering** | Procurement, production flow, inspection, yield, traceability | BOM/AVL, work instructions, QC criteria |
| **Service / lifecycle engineering** | Diagnostics, disassembly, repair, updates, end-of-life | Service manual, spare parts plan, ECO process |
| **Compliance engineering** | Identifying applicable regulations and demonstrating compliance | Compliance matrix, technical file |

## 3.2. Design for X catalog

| Practice (full name) | What it optimizes | Question to check | Typical evidence |
|---|---|---|---|
| **Design for Manufacturing (DFM)** | Fabrication of components, PCB and enclosure | Can the chosen supplier make this consistently? | DFM feedback and confirmed process limits |
| **Design for Assembly (DFA)** | Speed, unambiguity and safety of assembly | Can an assembler build the product without tricky operations? | Assembly route, trial assembly, operation time |
| **Design for Testability (DFT)** | Observability and diagnostics in production | Can the required nodes be measured in the assembled product? | Test-point map, fixture, test coverage |
| **Design for Reliability (DFR)** | Probability of failure and service life | Will the product survive load, time and variation? | Derating, FMEA, tests / justifications |
| **Design for Serviceability** | Ease of service operations | What must be disassembled to replace a typical failed part? | Disassembly walkthrough, service procedure |
| **Design for Maintainability** | Keeping the product in working condition | How quickly and reproducibly is a failure fixed? | Diagnostic scenarios, spare parts, MTTR as a target |
| **Design for Diagnostics** | Fault localization | Can typical causes of the same symptom be told apart? | Decision tree and control measurements |
| **Design for Calibration** | Calibratability and stability of adjustment | Can the unit be adjusted without reworking the board? | Calibration procedure, software trims, access |
| **Design for Cost** | Total cost of ownership/product | Are not only parts but also assembly, tests, scrap and repair accounted for? | Costed BOM, labour, yield assumptions |
| **Design for Supply Chain** | Availability of materials and alternatives | Is there an EOL/single-source/unobtainable part? | AVL, second-source analysis, lifecycle status |
| **Design for Modularity** | Separation of subsystems | Can a block be replaced without reworking the rest? | Interface contracts, module boundaries |
| **Design for Upgradeability** | Updates and evolution | Can the firmware be updated or a unit replaced safely? | Update/recovery process, version compatibility |
| **Design for Safety** | Safety of people and property | What happens on a single fault or user error? | Hazard analysis, protective measures, tests |
| **Design for EMC** | Emissions and immunity | What happens with ESD, long cables, supply noise? | EMC plan, pre-compliance results |
| **Design for Thermal Performance** | Thermal behavior | What are the worst-case temperatures and power margin? | Thermal calculations/measurements |
| **Design for Mechanical Robustness** | Strength, fatigue, vibration resistance | Will the jacks and knobs survive years of use? | Load cases, tests, choice of fasteners |
| **Design for Tolerances** | Assembly under dimensional variation | Will holes and shafts line up at worst-case tolerances? | Tolerance stack-up, critical dimension list |
| **Design for Usability / Human Factors** | Legibility, control, error prevention | Can the instrument be used without guesswork and traps? | Mock-up, task observations, labeling check |
| **Design for Accessibility** | Use by people with different abilities | Are the main functions accessible to the target audience? | Analysis of user requirements and the mock-up |
| **Design for Environment / Operating Conditions** | Resistance to the environment | Does the product work at the specified temperature and humidity? | Environmental test plan |
| **Design for Sustainability** | Resources and environmental impact | Can the wear part be replaced and waste reduced? | Material/repairability review |
| **Design for Disassembly** | Disassembly and disposal | Can materials and components be separated without destruction? | Reverse assembly plan |
| **Design for Compliance** | Demonstrating applicable regulations | Are the market requirements and the evidence plan clear? | Standards applicability matrix |
| **Design for Packaging / Shipping** | Survival in transport | Will the device survive drops and impacts in its packaging? | Pack-out plan, transport test |
| **Design for Production Traceability** | Linking units to revisions and tests | Can you find out what a specific unit was built from? | Serial/revision register, test record |

**Do not create a separate document for every DfX.** In a small project one cross-functional review with sections on the qualities that really matter is enough. For example, the absence of programmable calibration does not require a "Calibration Review" if nothing is adjustable and this is justified.

# 4. Life cycle: development stages and gates

Below is an adapted sequence. Stages may overlap, but the order in which **evidence-based readiness** is reached must be preserved.

| Stage / Gate | Main work | Required result | Gate: you may proceed when… |
|---|---|---|---|
| **0. Intent / Discovery** | Purpose, constraints, scenarios, unknowns | Product brief, use cases, risk hypotheses | It is clear what the device must do and what it must not |
| **G0. Feasibility decision** | Comparison of approaches, critical experiments | Feasibility evidence, architecture candidates | Risky principles are shown to be physically/economically feasible |
| **1. Requirements / SRR** | Functions, interfaces, performance, mechanics, power | Requirements with ID, test method, priority | No critical user functions are missing |
| **2. Architecture / PDR** | Decomposition, interfaces, modularity, procurement | Block diagrams, interface contracts, architecture ADRs | Subsystem interactions and important constraints are agreed |
| **3. Detailed design** | Schematic, PCB, CAD, firmware, cables, test plan | A complete, mutually consistent design | Every critical physical/electrical interface has been verified |
| **G1. Release to fabrication / CDR** | Final reviews + engineering release | Frozen manufacturing package, BOM, drawings | No open blocking issues; a bring-up plan exists |
| **4. Build / Bring-up** | Fabrication and first start-up | As-built record, bring-up logs, defects | The device starts up safely, basic functions confirmed |
| **5. Engineering verification / EVT** | Verification of the architecture and measurable parameters | Evidence against requirements, rework log | Main technical risks closed or consciously deferred |
| **6. Integrated validation / DVT** | Real scenarios, enclosure, reliability, usability | Validation report, revision decisions | The product is fit for its intended use |
| **7. Production preparation / PRR** | Assembly operations, QC, test fixtures, suppliers | Work instructions, test limits, production BOM | Repeatable assembly and final inspection are reproducible |
| **8. Pilot build / PVT** | Pilot batch and process verification | Yield/rework/cycle time, ECO list | The process delivers the required stability and quality |
| **9. Release / Operations** | Release, operation, support, feedback | Released configuration, serials, support process | The supported revision, verification status and limitations are known |
| **10. Maintenance / End of life** | ECOs, fixes, part substitutions, end of production | Change history, service data, EOL plan | Changes are controlled; users do not receive incompatible builds |

**Distinguishing the names.** SRR, PDR, CDR, TRR, PRR are traditional types of engineering reviews. EVT/DVT/PVT are common names in hardware product development, but their content varies between companies. G0/G1 and the detailed table above are a proposed adaptation, not a mandatory universal sequence.

## 4.1. How to organize phase 0: the product before the schematic

- Formulate the **primary job**: who the device is for and what task it solves.
- List the **operational scenarios** (including connecting, powering on, powering off, maintenance and misuse).
- Record the **exclusions**: what the device intentionally does not support.
- Define the **boundaries**: power, inputs/outputs, placement, user contact, host systems.
- Set budget/space constraints and criteria for sound/operational quality.
- Identify the **assumptions that need experiment**: noise of a specific chip, availability of a rare part, shaft torque, temperature swings, etc.

**Typical failure:** treating the device as a set of electronic functions while leaving the physical controls, connectors and service scheme "for later".

## 4.2. Control of irreversible decisions

Irreversible or expensive actions: ordering a PCB, fabricating front panels, placing holes for controls, ordering expensive components with no substitute, potting, choosing a non-standard connector, launching a small series. Each needs a gate with specific criteria and a version of the input data.

Software and silicon have their own irreversible actions, easy to miss because they cost nothing at the moment they happen: committing to a platform (MCU/DSP/FPGA/SoC, toolchain, licenses — everything after is built on it); one-time chip operations (fuses, OTP, read-out protection, programming keys); releasing a data format to users (presets, calibration files, update packages, USB/MIDI descriptors — after the first user has them, every later firmware must read them); releasing firmware beyond the bench. They need the same gate discipline: a baseline (binary hash, source revision, toolchain, hardware revision) and evidence that recovery works.

# 5. Catalog of engineering reviews

A review must be an **event with an input and an output**, not a vague "the agent looked at the project". Each one has a scope, an independent viewpoint, a findings list, actions and a decision.

| Review | When | What is checked | Typical participants/roles | Key output |
|---|---|---|---|---|
| **Concept / Feasibility Review** | Before architecture | Physical feasibility, key unknowns, alternatives | Author + skeptical reviewer | Go with conditions, or an experiment |
| **System Requirements Review (SRR)** | Before detailed design | Completeness/clarity of requirements, constraints, scenarios, verifiability | Author + systems reviewer | Requirements baseline |
| **Architecture Review** | After the blocks are chosen | Subsystem interactions, power, clock, mech/elec interfaces | Analog/digital/mechanical | Architecture decisions |
| **Preliminary Design Review (PDR)** | Before expensive detailing | Architecture, rough layout, risks, trade-offs | Cross-disciplinary | Permission to detail |
| **Interface Review** | Before schematics/CAD are complete | All cables, levels, pinouts, connector types, tolerances, mechanics | EE + ME + FW | Interface control matrix |
| **Schematic Review** | Per subsystem + as a whole | Electrical errors, tolerances, levels, protection, BOM | Independent EE | Electrical findings |
| **PCB Layout Review** | Before Gerber release | Return currents, power loops, critical nets, access | Layout reviewer | Layout approval |
| **Physical Integration Review** | Before PCB+enclosure release | Compatibility of enclosure, board, fasteners, knobs, cables | EE + ME | 3D assembly evidence |
| **Manufacturability / DFM Review** | Before ordering parts | PCB fab constraints, SMT/THT, enclosure, panels | Manufacturing/supplier | DFM report |
| **Assembly / DFA Review** | Before assembly, then on the prototype | Assembly order, tool access, mistake-proofing | Assembler | Assembly plan |
| **Serviceability & Diagnostics Review** | Before geometric freeze | Disassembly, access, replacement, control measurements | Service reviewer | Service route |
| **Testability & Calibration Review** | Before layout freeze | Test points, fixtures, test limits, calibration | Test engineer | DFT/calibration plan |
| **Reliability / FMEA Review** | Before freeze + after defects | Errors, single-point failures, service life, derating | EE + ME + system | Risk actions |
| **Safety / EMC / Thermal Review** | Before fabrication and after EVT | Harm prevention, ESD, emissions/immunity, heating | Specialist reviewer | Hazards/mitigations |
| **Critical Design Review (CDR)** | Before the "freeze" | Overall design maturity and readiness for fabrication | Decision authority | Controlled design baseline |
| **Test Readiness Review (TRR)** | Before a test campaign | Samples, procedures, instruments, criteria, safety | Test owner + reviewer | Permission to test |
| **Build / Bring-up Readiness Review** | Before first power-on | Power checks, power-on sequence, protection, safe limits | EE / test | Bring-up checklist |
| **Engineering Verification / EVT Review** | After the first tests | What has actually been proven, what problems remain | Team | EVT findings + revision plan |
| **Validation / DVT Review** | After scenario testing | Real performance in the enclosure, UX, environmental | User/independent reviewer | Validation acceptance |
| **Production Readiness Review (PRR)** | Before series production | Materials, operations, instructions, inspection, suppliers | Production + quality | Ready to pilot |
| **Release / Configuration Review** | Before releasing any revision | Consistency of sources, BOM, firmware, test data, marking | Release owner | Signed release package |
| **Engineering Change Review (ECR/ECO)** | On a change | Impact of the change on adjacent subsystems | Affected owners | Approved change & re-test scope |
| **Postmortem / Lessons Learned** | After a build/revision | Why defects arose, which checks failed | Author + reviewer | Process changes |

For a small project several rows can be one **Cross-Functional Design Review**, but each significant area must leave evidence. Holding PDR/CDR "all at once" without prior specialized checks is pointless.

## 5.1. Template for a single review

- **ID, date, type, revision, items:** e.g. `REV-PCB-004`, schematic `rB`, PCB `rB`, case `mech-r3`.
- **Scope:** what is assessed and what is explicitly out of scope.
- **Inputs:** specific versions of sources, datasheets, BOM, check calculations.
- **Checklist + evidence:** item, status, link to a measurement/file/screenshot.
- **Findings:** ID, severity, observation, impact, how to reproduce, owner, due, fix verification.
- **Decision:** Go / Conditional Go / No-Go with the name of the responsible person.
- **Residual risk:** which risks are consciously accepted and why.
- **Closure:** evidence of the fix for each blocker; a separate re-review of the affected part.

## 5.2. Finding severity levels

| Severity | Definition | Gate |
|---|---|---|
| **Blocker** | Risk of injury/damage, functional failure, unmanufacturability, physical incompatibility or a missing essential interface | No-Go |
| **Major** | Serious degradation of performance, expensive rework, high assembly/operation risk | Usually No-Go, or an explicitly approved Conditional Go |
| **Minor** | Non-critical ergonomics, formatting errors, imperfect serviceability with an existing workaround | May go to the backlog with an owner |
| **Observation** | Suggestion, preference, uncertainty without an established defect | Not blocking; an experiment if needed |

**Rule:** a high risk cannot be "closed" by relabeling a Major as a Minor. Reclassification requires a new justification/data.

# 6. Detailed checklists for key areas

The questions below are meant for engineering analysis, not mechanical tick-boxes. The list scales with the L0/L1/L2 level.

## 6.1. Requirements Completeness / System Definition

**Goal:** not to lose parts of the product between the functional description and the physical implementation.

**Check:**
- All inputs/outputs, power, user controls, indication, adjustment controls, mounting and service interfaces are in the inventory.
- Every physical element has a purpose, an electrical assignment, a mechanical location and a verification path.
- Required and forbidden modes, start/stop, power loss/recovery, and abnormal connections are defined.
- Non-functional requirements include dimensions, noise, power, ergonomics, mounting, safety, service life, test and service.
- Requirements are atomic, do not contradict each other, and include measurement conditions and a pass/fail criterion.
- A "nice-to-have" feature is not presented as a mandatory requirement without agreement.

**Output:** requirement register + port/control inventory + scenarios + traceability.  
**Red flag:** schematics of two channels are visible, but the requirement register lacks a physical send/return, and there is no single jack → net → panel position table.

## 6.2. System Architecture / Partitioning

**Check:**
- Functions are allocated to blocks; links are defined by direction, levels, protocols, interference, constraints.
- There is a power tree, analog/digital boundaries, a return-current scheme, reset/startup behavior.
- The chosen architecture is backed by a trade study for risky options.
- The places for calibration, measurement, programming, protection and user intervention are known.
- The consequences of one node failing for the others, and the independence of channels/modules, are assessed.
- Consistent terms and interface names are kept across the schematic, CAD, firmware and documentation.

**Output:** architecture + interface contracts + ADRs + risk register.  
**Red flag:** the schematic is "logical", but two modules need access to the same space, or two incompatible definitions of the Drive level are in use.

## 6.3. Schematic & Circuit Review

**Check:**
- Polarities, pins, pin-1/footprint mapping, supply limits, absolute maximums, input protection are checked.
- Every active node has worst-case supply, power, thermal behavior and parameters within the datasheet.
- For audio: headroom, nominal/max level, gain staging, clipping, input/output impedance, DC blocking, noise floor, stability.
- Operation is checked with pots at their extreme positions, with incorrect connection, at power-on/power-off.
- Analog/digital return paths are not taken on faith from the name `GND`; the physical current topology is analyzed.
- ERC is run and error suppressions are documented; symbol, footprint and datasheet are cross-checked against the specific part number.
- R/C values and tolerances correspond to real available series; for critical RC networks the effect of spread is assessed.
- Measurement points, pre-flight checks and test signals are documented.

**Output:** reviewed schematic, annotated ERC, circuit calculations, risks.  
**Red flag:** a schematic copied from an example does not confirm that a specific audio chip is stable with the actual load and cable capacitance.

## 6.4. PCB Layout / Signal Integrity / Return Paths

**Check:**
- Stackup and process constraints are approved before routing; trace/space/vias/drills/mask/clearances match the fab.
- Placement first satisfies hard requirements: outline, connectors, mounting, height, service access.
- High-current and switching loops are compact, decoupling is physically close; return-current paths are adequate.
- High-impedance/low-level audio nodes are separated from noisy ones; LED, power and processor currents do not cross sensitive return paths without analysis.
- Critical lengths/impedances and routing constraints are checked where they are actually needed.
- Test points are labeled and accessible after assembly; probes on them do not short adjacent nodes.
- Mounting holes, copper-to-edge, courtyard, assembly clearances and support points are checked.
- DRC is run with the real manufacturer's profile; exceptions are justified and recorded.
- Fabrication outputs are reviewed independently of the EDA tool: drill, slots, soldermask, silkscreen, Gerber/ODB++, pick-and-place.

**Output:** reviewed PCB + manufacturer constraints + annotated DRC + release previews.  
**Red flag:** service test points are under a screwed-on shield or a potentiometer knob.

## 6.5. Physical Integration / 3D Mechanical Review

**Check:**
- A **single 3D model** is assembled: enclosure, PCB, fasteners, connectors, knobs, lids, cables, heatsinks, elastic parts.
- Real component heights, fits, connector keys, cable bend radii and tolerances are taken into account.
- The orientation of all panel controls, the pitch between knobs, and the allowable forces on jack bodies are checked.
- There is an operation for inserting and removing the PCB, not just a static "the board fits".
- Fasteners are reachable with a screwdriver; no impossible nut/knob/inner-board sequence is required.
- Shielding, chassis contact, washers, gaskets, latches and ventilation are resolved.
- The enclosure stays functional under real dimensional variation (see tolerance review).

**Output:** assembly CAD, interference check, assembly motion/sequence, critical dimensions.  
**Red flag:** the PCB fits between the standoffs, but it cannot be installed once the jack sockets are soldered.

## 6.6. Interfaces & Cable Harness Review

**Check:**
- For each connector the `interface ID`, housing, contact, mating half, pin count, pin numbers, keying, gender, pitch, rated current/voltage are defined.
- For each wire the net/signal, color or label, AWG/cross-section, length, shielding/twisting, strain relief and route are defined.
- Reverse-connection protection and mechanical retention are provided for all connectors that will be disconnected during service.
- Connectors cannot be mixed up even when they have the same shape; if they can, unambiguous coding is provided.
- Tolerance to ground mismatch and pickup on long signal lines is checked.
- It is clear exactly where and how the cable is fixed; it does not touch hot components, sharp edges or moving parts.
- Disconnecting a cable does not require soldering if regular maintenance is expected.

**Output:** interface matrix, wiring/harness drawing, mating BOM, routing images.  
**Red flag:** a white three-pin connector is labeled "JST" without a series, part number and the matching mating half.

## 6.7. DFM: Manufacturing / Component Manufacturability

**Check:**
- The PCB fab has confirmed the process class: minimum widths/clearances, annular rings, holes, slots, board thickness, stackup, surface finish.
- Components are available in real packages, and footprints match the specifications of the chosen line.
- All THT/SMT, partial manual operations, panelization and assembly order are worked out.
- The enclosure/panel is designed for the actual process: milling, laser, 3D print, sheet metal, bending with a correct K-factor and tolerances.
- The chosen manufacturer has confirmed questionable features; do not rely on a generic DRC.
- The complete fabrication package is self-contained: drawing notes, revision, units, finish, tolerance, fabrication files, BOM/PNP.

**Output:** manufacturing package + supplier DFM feedback.  
**Red flag:** the enclosure drawing does not specify material or tolerances, even though the holes must line up with rigidly mounted controls.

## 6.8. DFA: Assembly & Poka-yoke

**Check:**
- An unambiguous assembly sequence with intermediate inspection states is defined.
- All fasteners, washers, nuts, wires, thermal materials, adhesives/threadlockers and process tooling are kitted.
- A sensitive part cannot accidentally be oriented the wrong way; either the error is prevented by design or it is caught by a test.
- Tightening torque is specified for critical fasteners; overtightening does not destroy the PCB/panel.
- Wires are not pinched when the lid is closed; there is tool access for soldering/crimping.
- Labor-intensive operations and the possibility of removing/combining them are assessed; there is a build trial.

**Output:** step-by-step assembly instructions + build issues + tool list.  
**Red flag:** assembly is only possible with a "third hand" temporarily holding the lid with soldered-in wires.

## 6.9. Design for Serviceability / Maintainability

**Check:**
- Typical repair scenarios are defined: replacing a jack, pot, button, PCB, cable, fuse, PSU.
- **Reverse assembly** has been walked through: open the enclosure, safely disconnect power, disconnect the interfaces, remove the replaceable unit.
- Replacing a frequently failing part does not require breaking adhesive, desoldering a cable loom or dismantling unrelated boards.
- Test points and programming are accessible without hazardous connection to exposed mains circuits.
- Parts have revisions/numbers; service diagnostics start from an observable symptom and branch to measurements.
- For units with hazardous residual charges there is discharge guidance and safe service rules.
- Spare parts, consumables and re-sealing/re-fixing where needed are provided for.

**Output:** disassembly route, replaceable-unit list, service manual outline, demonstrated service trial.  
**Red flag:** a glued lid hides the only connector through which the front panel can be replaced.

**Difference:** *serviceability* is the actual accessibility and simplicity of operations; *maintainability* is how effectively the system as a whole is maintained/restored, taking diagnostics, time, documentation and spares into account.

## 6.10. Design for Testability / Diagnostics

**Check:**
- For every critical requirement a method and an observation point are assigned before layout freeze.
- Measurements are made with the board installed, not on a convenient circuit lying on the bench.
- For each test point the expected ranges, instrument type, reference/ground and access limitations are known.
- For a production test, functions can be checked without 50 manual cable swaps.
- On a failure, the test helps to separate power, clocking, the analog path, a connector, firmware and mechanics.
- There is no "false pass": e.g. the LED lights up, but the audio send/return path has not actually been tested.
- Test firmware, fixture versions and measurement equipment are linked to the product version.

**Output:** verification matrix, test-point map, bring-up plan, functional/end-of-line test.  
**Red flag:** the schematic provides 25 measurement nodes, but only 4 can be reached inside the enclosure.

## 6.11. Calibration / Parametric Performance

**Check:**
- It is decided whether calibration is needed at all and at which stage (production, user, service).
- Input conditions, test signals, set values, sequence and stop criteria are recorded.
- Component tolerances, temperature drift and aging are accounted for in the target ranges.
- Accidental adjustment is either inaccessible to the user, or safe and recoverable.
- If calibration is in software, there is coefficient storage, backup/recovery, versions and a factory reset.

**Output:** calibration plan / explicit 'not needed' rationale, test limits.  
**Red flag:** the trimmer is inaccessible once the product is closed, yet calibration is scheduled as the final operation.

## 6.12. Reliability / Mechanical & Electrical Derating

**Check:**
- Thermal cycles, potentiometer and jack life, fatigue of cables and fasteners are analyzed.
- Component voltage, current, power and temperature have reasonable margins relative to real conditions.
- Inrush, wrong power-on order, brownout, DC fault, output short, hot-plug are checked.
- Vulnerable connections have strain relief and panel mounting, not just soldering to the PCB.
- Heavy parts and transformers are secured with transport shocks in mind.
- The FMEA has considered failure detectability and the possibility of safe degradation.

**Output:** reliability risks, derating notes, stress tests, corrective actions.  
**Red flag:** a heavy audio transformer is held only by its PCB leads.

## 6.13. Safety / EMC / ESD / Grounding

**Check:**
- Hazards are identified: mains voltage (if any), fire, overheating, short circuit, sharp edges, charged capacitors.
- An external low-voltage supply is not taken as an automatic exemption from all safety and EMC requirements.
- Reverse-polarity protection, ESD on user ports, and acceptable open-input states are provided.
- For a metal enclosure, chassis/functional ground, shielding, the way it connects to signal ground and the absence of hazardous loops are worked out.
- The auxiliary digital/switching section does not create audible hum/click/whine in the analog circuits.
- For sales, an applicability matrix of the regulations of specific markets and a compliance demonstration plan are prepared.

**Output:** hazard log, EMC/ESD strategy, grounding scheme, pre-compliance results.  
**Red flag:** a long cable is connected to a sensitive MCU pin without input protection/justification of robustness.

## 6.14. Cost, Supply Chain & Obsolescence

**Check:**
- Cost is calculated for 1 / 10 / 100 units, including PCB assembly, mechanics, labor, test, shipping, scrap, spare parts, taxes/duties.
- The BOM states the **manufacturer part number**, correct footprint, status, preferred supplier and alternatives.
- Critical items are flagged as single-source, EOL, long lead, counterfeit risk.
- Substituting an "equivalent" part requires assessing the impact on sound, heat, geometry, EMC and calibration.
- Availability is assessed as of the purchase date, not from an old catalog.

**Output:** costed BOM, approved vendor list (AVL), lifecycle register.  
**Red flag:** the circuit depends on one IC whose production is unstable, but the project has no stock/risk plan.

## 6.15. Usability, Packaging & Lifecycle

**Check:**
- All controls have clear labels, an adequate grip zone, legibility, unambiguous feedback.
- Cables can be connected with the product installed; knobs do not interfere with each other or with nearby connectors.
- Real user actions are tested on a physical mock-up: connect, adjust, switch off, pack away.
- During storage and transport, knobs, connectors and protruding parts are protected from impacts.
- There is a scheme for serial numbers, configurations, revision labels, firmware, and repair documentation.
- A controlled change/end of support for the product is provided for.

**Output:** user scenario report, label artwork, packaging plan, lifecycle strategy.  
**Red flag:** all inputs fit on the rear panel, but once the unit is installed in a rack they cannot be reached.

## 6.16. Firmware / Embedded Software / DSP

**Check:**
- Boot time, safe startup state, watchdog/reset, recovery after power loss and fault state are defined.
- There is an MCU/DSP budget: CPU, RAM, memory, latency, sample rate, buffer overrun, worst-case execution.
- GPIO/pin multiplexing does not contradict the electrical schematic; there is a board support/config version.
- Changes to the DSP algorithm do not break headroom, gain, stability, timing, clipping in extreme modes.
- Reproducible build, version stamping, a programming interface and recovery after a failed flash are provided where required.
- Tests include timing/stress/power cycling, not only the happy path.
- Development and flashing tools are supported long enough, or there is an exit plan.

**Output:** FW architecture, versioned build, test suite, update/recovery procedure.  
**Red flag:** the device cannot be reflashed once the PCB is installed in the closed enclosure.

## 6.17. Firmware release, security and hardware-in-the-loop

**Check:**
- A reference model (software oracle) exists for the algorithm, with an input corpus and a numeric tolerance; the target implementation is checked for equivalence against it on every release.
- Hardware-in-the-loop (HIL) or an equivalent bench runs the regression on the real target: timing, I/O, power cycling, brownout, interrupted update.
- The update path is designed for failure: an interrupted or wrong update leaves the device recoverable (a bootloader that is never overwritten, A/B slots or a recovery mode).
- Persistent data (presets, calibration) carries a format version; new firmware migrates old data and refuses unknown versions safely.
- Security is decided, not assumed: what is protected (IP, users, the device), read-out protection, signed updates, where keys live and what happens if they are lost — a one-table threat model is enough for small products.
- One-time operations (fuses, OTP, lock bits) are rehearsed on a sacrificial sample and recorded as a file, not typed by hand.
- Every unit records which firmware it carries (source revision, binary hash, toolchain, hardware revision).

**Output:** release manifest, regression report on the target, threat model, recovery procedure.  
**Red flag:** a firmware release whose binary cannot be traced to a source revision, or a lock operation done without a tested recovery path.

# 7. Verification, Validation and test strategy

## 7.1. Four different kinds of checking

| Check | Question | Example |
|---|---|---|
| **Requirements quality review** | Is the requirement well formulated? | "Low noise" is replaced by a limit at a specified bandwidth/level |
| **Design verification** | Can the design meet the requirement by calculation/model? | Power calculation, thermal margin, SPICE |
| **Product verification** | Does the manufactured sample meet the requirement? | Noise floor or current draw measured |
| **Product validation** | Does the finished instrument satisfy the user's need? | The user can conveniently get the required effect |

A successful ERC/DRC cannot be taken as evidence that the architecture is correct, nor a listening impression as a substitute for measuring the specification. Conversely, excellent lab figures do not prove ease of use.

## 7.2. Requirements must have a test method

Recommended methods:
- **I / Inspection:** visual or documentary examination.
- **A / Analysis:** calculation, simulation, tolerances, worst-case analysis.
- **D / Demonstration:** observable execution of a scenario without detailed measurements.
- **T / Test:** measurement under specified conditions with a pass/fail limit.

A requirement should not be approved without at least a preliminary verification method. The values below are **illustrative** and are not the technical specification of any particular device.

| Req ID | Requirement text | Method | Conditions and evidence |
|---|---|---|---|
| `REQ-IO-010` | Every declared input/output must be present on the physical panel and connected to the required block | I + T | Inventory → wiring → functional signal test |
| `REQ-SVC-020` | A replaceable jack must be removable without desoldering other modules | D | Disassembly demonstration on an assembled device |
| `REQ-PWR-030` | A short-circuit fault on a user output must not lead to hazardous heating | A + T | Preliminary risk assessment and a controlled test |
| `REQ-AUD-040` | The audio path must meet the specified noise limit in the specified bandwidth | T | Input termination, gain, bandwidth, weighting, load, limit are stated |
| `REQ-MEC-050` | The board can be installed and removed without dismantling unrelated units | D | Full sequence, tools, photo/video |

## 7.3. Traceability matrix

Minimal route:

`Need → Requirement → Subsystem / Component → Design artifact → Verification method → Evidence → Result → Revision`

**Bidirectional traceability:** from any physical connector you can find why it exists, and from any mandatory user scenario, which parts and tests ensure it is met. It reveals both "orphaned" functions and forgotten nodes.

## 7.4. A useful test hierarchy

1. **Pre-power:** visual inspection, short-to-ground, part orientation, continuity, resistance on the rails.
2. **Controlled first power:** current-limited bench PSU, staged power application, expected current/temperature.
3. **Subsystem bring-up:** power, clocks, MCU, analog stages, controls, IO independently.
4. **Integration test:** subsystems working together, supply/ground coupling, cross-talk.
5. **Characterisation:** levels, noise, THD+N (if applicable), frequency response, dynamics, timing, thermal measurements.
6. **Stress / edge cases:** extreme positions, power cycles, load, cables, temperature conditions, handling.
7. **Usability / validation:** at a real workplace, the full user scenario.
8. **End-of-line test:** a short repeatable sequence for every unit produced.

**Difference between characterisation and acceptance test:** the former explores properties (including unexpected ones), the latter checks pre-defined limits. Requirements must not be fitted to the measurements after the fact without a registered requirement change.

# 8. Risks, FMEA and engineering trade-offs

## 8.1. Register of assumptions, unknowns and risks

For each significant statement, record:

| Field | Content |
|---|---|
| ID | `RSK-001` or `HYP-001` |
| Statement | The statement or the possible failure |
| Cause / mechanism | Why it would occur |
| Impact | What will break, suffer or be delayed |
| Likelihood / uncertainty | How much confidence, and on what basis |
| Detection | When and how it will be noticed |
| Mitigation | Preventive design action |
| Experiment / evidence | What to measure / show / check |
| Owner / deadline / gate | Who must approve it, and by when |
| Residual risk | What remains after mitigation |

## 8.2. FMEA: apply it substantively

FMEA (Failure Mode and Effects Analysis) links **function → failure mode → cause → effect → existing controls → additional actions**. Severity/occurrence/detection scores, if used, are an internal prioritization technique, not evidence of safety. Do not close a severe failure just because the RPN product came out small.

| Item | Possible failure | Effect | Action before freeze |
|---|---|---|---|
| Panel potentiometer | Shift/solder joint fracture due to external load | Intermittent control, repair | Mechanical fixing to the panel, strain relief |
| Internal cable | Disconnects when the lid is opened | Channel failure | Keyed connector + route/length |
| Power supply | Adapter polarity error | Component damage | Input protection, test |
| Audio output | Short circuit | Driver overheating | Check output protection and worst case |
| Testing | No access to a node under a shield | Inconclusive diagnosis | Test point relocation / service port |

## 8.3. Trade studies / ADR

A formal choice is needed when the consequences of the alternatives differ significantly. Minimal ADR record:

- context and constraints;
- 2–4 real alternatives, including "change nothing";
- criteria and their weight: performance, noise, cost, availability, service, schedule;
- confirmed facts vs assumptions;
- the chosen alternative, the rejected options and the reasons;
- what new requirements and risks the decision creates;
- a trigger for revisiting it.

**Do not use false precision:** a numerical score of 87/100 without data is weaker than a clear rationale with ranges and an experiment.

# 9. Change, interface and configuration management

## 9.1. Baselines

Minimal controlled snapshots:

- **Requirements baseline:** which set of requirements we are designing to.
- **Architecture baseline:** the accepted blocks and interfaces.
- **Design baseline:** schematic, PCB, CAD, BOM, firmware, harness for a specific revision.
- **As-built baseline:** what was physically assembled and which manual fixes were made.
- **As-tested baseline:** what exactly was measured and with which versions.
- **Released baseline:** what is allowed to be reproduced and delivered to the user.

Design versions and physical units are not the same thing. Prototype `SN-001` may be built on PCB rev A with ECO wire patch P1 and FW v0.3; such a unit must not silently be treated as equivalent to PCB rev B.

## 9.2. Engineering Change Request / Order

An ECR is a proposed change with an impact analysis; an ECO is an approved change instruction (these meanings are common, but company names vary). Minimal Impact Checklist:

- requirements, user scenario, signal flow;
- schematic/netlist, footprint, pinout, voltage/current;
- PCB placement/routing/grounding/thermal;
- case geometry, stack-ups, assembly, service;
- BOM/AVL/cost/lead times;
- firmware/DSP/configuration;
- tests/limits/fixtures/acceptance;
- regulatory/safety/EMC evidence;
- already built units, spare parts, documentation.

**Rule:** changing one component reopens checks only in the affected areas, but the list of possible impacts is checked every time.

## 9.3. Interface Control Document (ICD) - a mandatory linking layer

An ICD can be a single table. For connectors and inter-block connections, store:

`IF-ID | From | To | Function | Signal/Net | Electrical limits | Pinout | Connector MPN | Mate MPN | Mechanical position | Harness | Test | Version`

For a panel control:

`CTRL-ID | User function | Physical type | Panel coordinate | Mechanical MPN | Circuit node | Firmware binding | Test case | Service route`

This layer prevents the typical problem where the schematic, the enclosure and the instructions live as independent projects.

# 10. Working practice with two AI agents

**Goal:** get the benefit of generation and cross-criticism without turning agreement between agents into evidence of physical correctness.

## 10.1. Roles

| Role | Function | What it must not do |
|---|---|---|
| **Design executor** | Implements the approved scope, updates the model and artifacts | Quietly change system requirements and interfaces |
| **Independent reviewer / advisor** | Looks for gaps, contradictions, failure modes; demands evidence | Limit itself to "looks good" or repeat the executor's self-assessment |
| **Human design authority** | Approves criteria, accepts risks, gates, physically checks the device | Treat automated reports as sufficient for important physical/safety decisions |

Independence means **different checks against one frozen version of the sources**. Two agents taking turns restating the same conclusion do not replace an independent test.

## 10.2. Minimal task protocol

1. The executor is given a **scope and acceptance criteria** with IDs.
2. The executor reports changed files, interfaces, test status, unresolved questions.
3. The reviewer receives the **source files**, the requirements matrix and a specific checklist, not just the executor's summary.
4. The reviewer produces findings and checks completeness against the inventory of all controls/ports.
5. The executor fixes, documents the diff and the regression scope.
6. A human approves the gate; **ambiguities stay open** until checked.

## 10.3. Guarding against characteristic failures

| Agentic development risk | Prevention mechanism |
|---|---|
| Output/send/return and service connectors forgotten | Physical Port Inventory + REQ↔IO↔SCHEM↔PANEL traceability |
| Panel electronics prevent removing the lid | Full assembly model + disassembly demonstration |
| Scattered Dupont connections | Harness review, part-numbered mates, strain relief |
| Duplicated controls on two channels without a clear reason | Function ownership matrix + UX/architecture review |
| The schematic is done, but service is impossible | Serviceability gate before mechanical freeze |
| A physical problem is proposed to be "fixed" by instructions only | Require an explicit design mitigation or an accepted residual risk |
| Reviewer confirms the author's erroneous assumptions | Source-first review, datasheet/3D/test evidence, adversarial questions |
| BOM/tests/drawings out of date after edits | ECO impact checklist + release consistency audit |

## 10.4. The reviewer must think in scenarios

Bad question: "Are all the connectors there?"  
Good question: "Show the audio signal path from the input jack to the output jack, the physical position of both sockets, the pinout, the test and the procedure for replacing one socket after full assembly."

Bad question: "Is assembly convenient?"  
Good question: "In what order are the pot nuts, board, lid, cable and washers installed? Which tool physically fits between the parts?"

# 11. A concrete end-to-end example: a desktop audio effect

**Starting scenario:** a two-channel desktop audio instrument. The potentiometers are mounted on the lid; the boards are in the base; there are inputs/outputs and additional send/return ports; the internal connections were originally planned as wires.

## 11.1. Before the schematic

- Create `PORT-001…` for each input/output, `CTRL-001…` for each control, `PWR-001…` for power.
- Show both channels and all user paths on a **functional diagram**; mark intentional mirroring or shared blocks.
- Define the electrical nominal/max levels of each interface and the load types.
- Place the real jacks/controls in approximate 3D geometry before fixing the board.

## 11.2. Before ordering the PCB

- Walk `PORT inventory → schematic symbols → netlist → footprints → 3D placement → test cases` without gaps.
- Confirm that the lid can be lifted high enough without straining the wires, and that the power circuits disconnect safely.
- Where possible, choose unambiguous keyed connectors instead of many loose wires; provide retention/marking.
- Simulate removing the board and replacing one pot/jack; check access to nuts/screws.
- Approve the pinouts, supply limits, mechanical outline, mounting holes and the allowable bending load on connectors.
- Prepare the test-point layout and the bring-up plan: power first, then each channel's path, then send/return.

## 11.3. On the first prototype

- Photograph all intermediate assembly states and record deviations from CAD.
- Do a full service walkthrough **before cosmetic finishing**: open, disconnect, remove, replace, reassemble.
- Measure noise/pickup in each channel and with different positions of the internal harnesses.
- Record each manual jumper/wire patch as a separate as-built change.
- After fixes, test the scenarios potentially affected by the change, not just the one failed node.

## 11.4. What this example should produce

`requirements.csv`, `ports-and-controls.csv`, `interfaces.csv`, `assembly.step` (or CAD model), `harness.md`, `serviceability-review.md`, `test-plan.md`, `REV-CDR.md`, `as-built-SN001.md`, `test-results-SN001.md`.

It does not matter what the folder is called. What matters is that no important element exists **only** in the engineer's head or in a single discussion thread with an agent.

# 12. Minimal system of engineering artifacts

## 12.1. What to store and where

```text
project/
  README.md
  00_product/
    product-brief.md
    use-cases.md
    requirements.csv
    ports-and-controls.csv
  01_system/
    architecture.md
    interface-control.csv
    risks.csv
    decisions/ADR-0001.md
  02_electrical/
    schematics/           # native EDA source
    pcb/                  # native PCB source
    calculations/
    datasheet-index.md
  03_mechanical/
    assembly/             # CAD source
    drawings/
    harness.csv
  04_firmware/
    src/
    test/
    build-notes.md
  05_reviews/
    REV-001-SRR.md
    REV-002-PDR.md
    REV-003-INTERFACES.md
    REV-004-CDR.md
    findings.csv
  06_verification/
    verification-matrix.csv
    bringup.md
    test-procedures/
    test-results/
  07_manufacturing/
    bom.csv
    approved-parts.csv
    work-instructions.md
    release-packages/
  08_configuration/
    revision-history.md
    change-requests/
    as-built/
  09_service/
    disassembly.md
    fault-isolation.md
    spares.md
```

This is a guideline, not a hard requirement. What matters is that the native EDA/CAD files and the released outputs unambiguously correspond to the same version.

## 12.2. Minimal set of records for L1

| Artifact | When needed | Minimal content |
|---|---|---|
| Product brief | Always | Purpose, user, constraints, boundaries |
| Requirements register | Always | ID, requirement, priority, method, status |
| Port/control inventory | For devices with physical interfaces | ID, location, function, assignments, test |
| System/block diagram | Always | Subsystems, flows, power, external boundaries |
| Interface matrix | For any multi-block device | Pinout, electrical/mechanical contracts |
| Risk/assumption register | Always | Serious unknowns and how they are closed |
| ADR / trade-off record | For expensive/ambiguous decisions | Alternatives, evidence, consequences |
| 3D physical assembly | When there is an enclosure/mounting | Real dimensions/fits and assembly routes |
| BOM + manufacturer PN | Before procurement | Part number, quantity, alternates, revision |
| Design review report | Before an irreversible order | Evidence and open findings |
| Verification matrix + bring-up | Before fabrication | How and with what each critical function is verified |
| As-built / As-tested log | For each prototype | Actual fixes, versions, results |
| Service route | For a complex/closed enclosure | Sequence of access to parts and diagnostics |
| Release package | Before re-fabrication | Consistent source/output revisions |

## 12.3. Formats for agentic audit

- **CSV / Markdown:** convenient for automatically comparing inventories and finding unclosed links.
- **Native EDA/CAD:** the source of truth for editing, not a screenshot and not just a PDF export.
- **Gerber / STEP / PDF drawing:** released manufacturing representations that must be reproducible from the source revision.
- **JSON/YAML:** useful for automated link checking, but not an end in itself.
- **Measurements and photos:** link evidence to the test UID, SN, revision, instrument settings and date.

# 13. Auditing an existing engineering process

## 13.1. Coverage assessment

Assign each item **0 / 1 / 2 / N/A**:

- `0` - the practice does not exist, or its existence cannot be proven.
- `1` - applied occasionally/informally, without reproducible evidence.
- `2` - there is an explicit owner, a point of application, a verifiable result and a rule for what to do on fail.
- `N/A` - justified non-applicability (state the reason; do not use it to bypass problems).

**Do not add the scores up into a single "engineering maturity percentage" for release to fabrication.** One zero in critical safety or mechanical compatibility matters more than dozens of twos in documentation. The summary score is good for finding gaps; it does not replace gates.

## 13.2. Control questions (64 items)

### A. Concept and requirements

- [ ] **A01** There is a short statement of purpose and the main user scenarios.
- [ ] **A02** What is intentionally excluded from scope is defined.
- [ ] **A03** Requirements have unique IDs and priorities.
- [ ] **A04** Non-functional requirements include mechanics, test and service.
- [ ] **A05** Every critical requirement has a verification method.
- [ ] **A06** All physical ports and controls are listed in the inventory.
- [ ] **A07** Risky hypotheses are explicitly separated from verified facts.
- [ ] **A08** A procedure for changing requirements is agreed.

### B. Architecture and interfaces

- [ ] **B01** All blocks are visible on a single diagram.
- [ ] **B02** Electrical constraints and direction are defined for the links.
- [ ] **B03** The pinout is fixed with specific connector MPNs.
- [ ] **B04** There is a table of physical and software owners of each control.
- [ ] **B05** The power scheme and startup/shutdown modes are documented.
- [ ] **B06** Key architectural decisions have alternatives/rationale.
- [ ] **B07** Block boundaries and field-replaceable parts are identified.
- [ ] **B08** When an interface changes, it is known what else must be checked.

### C. Electrical, PCB, firmware

- [ ] **C01** Schematics have passed an independent review beyond ERC.
- [ ] **C02** Symbols/footprints/pin numbers are cross-checked against the datasheet/MPN.
- [ ] **C03** Worst-case supply, levels and allowable operating modes are calculated.
- [ ] **C04** Protection against typical incorrect connections is considered.
- [ ] **C05** PCB stackup/DRC match the chosen manufacturer.
- [ ] **C06** Sensitive signals and return paths are considered physically.
- [ ] **C07** Test nodes are accessible in the chosen layout.
- [ ] **C08** Firmware boot/reset/update and edge modes are verifiable.

### D. Mechanics and assembly

- [ ] **D01** A single assembly CAD with boards and fasteners exists.
- [ ] **D02** Connectors and controls have real models/dimensions.
- [ ] **D03** Geometric interferences and critical tolerances are checked.
- [ ] **D04** The PCB can physically be installed/removed.
- [ ] **D05** The assembly sequence is written down and tried out.
- [ ] **D06** Cables have a route, length, retention, mating connectors.
- [ ] **D07** Tool access to nuts, screws and solder points is checked.
- [ ] **D08** Fasteners withstand the expected loads and transport.

### E. DfX: service, test, reliability

- [ ] **E01** There is a disassembly scenario for the closed product.
- [ ] **E02** Frequently replaced parts are accessible without unjustified dismantling.
- [ ] **E03** There is a map of measurement points and expected readings.
- [ ] **E04** The test plan covers every declared physical port.
- [ ] **E05** Test coverage includes abnormal and limit states.
- [ ] **E06** Calibration is either described or explicitly recognized as unnecessary.
- [ ] **E07** There is an FMEA/risk analysis of critical failures.
- [ ] **E08** Thermal, ESD, EMC and mechanical threats are recorded.

### F. Manufacturing and supply

- [ ] **F01** The BOM contains real manufacturer part numbers and a revision.
- [ ] **F02** Critical parts have a lifecycle/availability assessment.
- [ ] **F03** The fabrication package is checked independently of the EDA source.
- [ ] **F04** The constraints of the real supplier are confirmed.
- [ ] **F05** Special fabrication and assembly operations are described.
- [ ] **F06** PCB fab, assembly, test, rework, labor and scrap costs are accounted for.
- [ ] **F07** Substitutions for EOL / single-source parts are analyzed.
- [ ] **F08** For series production there are acceptance criteria and yield recording.

### G. Reviews, gates, configuration

- [ ] **G01** The list of gates before expensive/irreversible actions is known.
- [ ] **G02** A review has input versions, a scope and a reviewer.
- [ ] **G03** Findings have a severity, an owner and evidence of closure.
- [ ] **G04** Blockers actually prevent release without an explicit decision.
- [ ] **G05** An impact analysis is done after a change.
- [ ] **G06** Source / output / BOM / firmware revisions are consistent.
- [ ] **G07** As-built deviations are recorded per unit.
- [ ] **G08** The gate decision is made by a human, not by an AI agent.

### H. Testing, release and learning

- [ ] **H01** There are separate bring-up and acceptance procedures.
- [ ] **H02** Measurement methods include conditions/limits/equipment.
- [ ] **H03** Tests are linked to requirements and revisions.
- [ ] **H04** Verification and validation are not merged into one tick-box.
- [ ] **H05** Failed tests generate a defect and a regression scope.
- [ ] **H06** Where needed, there is a regulatory compliance/marking plan.
- [ ] **H07** The release package makes it possible to reproduce a specific build.
- [ ] **H08** After each revision the process is refined: why the checklist missed the defect.

## 13.3. How to interpret the result

- **Any 0 in A06/B03/D01/D04/E01/E03/G04/G06** for a complex enclosed device are the first candidates for process fixes.
- **A 0 in a safety-relevant item** is a potential gate blocker regardless of the other scores.
- Many items at `1` means the practice relies on memory and personal attentiveness; automation will amplify the chaos unless traceability and versions are added.
- Many formal documents with weak data on physical assembly means the process documents intentions, not evidence.

# 14. A lightweight process: a sensible minimum for a single engineer

**L1** does not need a corporate committee. Five "evidence packages" are enough:

1. **Product completeness:** brief + REQ + physical port/control inventory.
2. **Architecture integrity:** block diagram + interface contracts + short ADRs and risks.
3. **Physical integration:** 3D assembly + assembly/disassembly walkthrough + harness.
4. **Pre-fabrication release:** schematic/layout reviews, supplier constraints, testability, BOM and an explicit Go.
5. **As-built/verification loop:** actual changes, measurements, failure/fix, re-tests.

### Minimal mandatory control events

| Event | Sufficient for L1 |
|---|---|
| **Gate A: before detailed design** | List of functions and ports + block diagram + key risks |
| **Gate B: before the PCB/CAD order** | 3D compatibility, schematic/PCB review, assembly/service/test paths, BOM |
| **Gate C: before first power** | Check of supply, shorts, polarity, lab plan and safety |
| **Gate D: before declaring the prototype complete** | Test matrix, integrated validation, deviations, open risks |
| **Gate E: before a repeat build/sale** | Release baseline + repeatable test and documentation set |

Separate formal PDR/CDR/TRR can be reconstructed from these events later without losing the engineering substance.

# 15. Adapting to small series and regulatory requirements

A commercial release requires a separate **compliance applicability assessment**: product category, voltages, internal/external PSU, radio module, markets, type of consumer, packaging and manufacturer liability. You cannot automatically assume that "12 V DC" means there are no obligations.

## 15.1. UK / EU: areas to check

| Area | Why it matters | What to decide |
|---|---|---|
| **EMC** | Electronics must not create unacceptable interference and must have the required immunity | The applicable act, harmonized/designated standards, assessment methods |
| **Electrical / product safety** | Equipment safety, energy sources, overheating | The applicable regulation and safety standard for the actual category |
| **RoHS** | Restrictions on hazardous substances in EEE | Composition, supplier documentation, declaration |
| **WEEE / producer responsibility** | Handling of electrical waste and registration | Whether the company is a producer, market requirements |
| **CE / UKCA marking and DoC** | Correct procedure for declaring conformity | Which regimes apply, what goes into the technical file |
| **Packaging / labels / instructions** | Information, identification and user safety | Product IDs, warnings, traceability and the language of the instructions |
| **Radio regulations, if applicable** | Bluetooth/Wi‑Fi/other transmitter | An additional category of requirements and tests |

In 2026 in Great Britain, CE marking is accepted for GB for a number of categories; **this is not a universal rule for all products**, and a declaration does not substitute for meeting the requirements. For electronics, the applicability of EMC/RoHS and other obligations should be checked against official guidance for the specific product and market. Useful links are given in section 17.

## 15.2. Do not turn pre-compliance into a promise of certification

A preliminary lab check (e.g. ESD and the spectrum of self-generated noise) reduces risk but is not equivalent to a full conformity assessment. Before placing a product on the market, establish the requirements and the set of evidence required; some regulations allow self-declaration, but responsibility stays with the manufacturer.

## 15.3. Series-specific tasks

- **Golden sample** and its link to the reference revision.
- **First Article Inspection** for incoming parts and the first build, where appropriate.
- **Incoming QC**: critical characteristics of purchased components and panels.
- **End-of-line functional test** with pass/fail and measurements stored per serial number.
- **Yield / rework / defect taxonomy**: distinguish a design problem from a batch problem.
- **ECO cut-in**: from which serial number a new change applies.
- **Field feedback / RMA**: real failures as input for DFR/DFT/DFS.
- **Spare parts / warranty documentation** and tracking of replacements.

# 16. Templates ready for immediate use

## 16.1. Gate Decision form

```markdown
# Gate: G1 - Release to Fabrication
Decision ID: GATE-2026-001
Product / Revision: ______
Design baseline: schematic ___ / PCB ___ / CAD ___ / BOM ___ / FW ___

Entry criteria:
- [ ] Requirements/ports/controls trace complete
- [ ] Critical interface contracts approved
- [ ] Schematic and layout reviewed (findings attached)
- [ ] Physical assembly and disassembly demonstrated
- [ ] DFM/DFA/DFT/Service review passed or risks accepted
- [ ] Bring-up plan and test points ready
- [ ] Fabrication package consistent and supplier limitations checked

Blockers: [IDs and why]
Major open risks: [IDs, mitigation, next gate]
Evidence links: [files/measurements]
Decision: GO / CONDITIONAL GO / NO-GO
Conditions / restrictions: ______
Authorised by (human): ______   Date: ______
```

## 16.2. Review Finding form

```markdown
ID: FIND-024
Review: REV-CDR-003
Revision(s): ______
Severity: BLOCKER / MAJOR / MINOR / OBSERVATION
Observed fact: ______
Expected requirement / interface: ______
Failure mechanism / consequence: ______
Evidence: ______
Owner: ______
Corrective action: ______
Affected artifacts / regression scope: ______
Closure evidence: ______
Status: OPEN / FIXED-PENDING-REVIEW / CLOSED / ACCEPTED-RISK
```

## 16.3. Engineering Change form

```markdown
Change ID: ECO-012
Trigger: defect / improvement / supply / compliance / other
Baseline before: ______
Requested change: ______
Reason and alternatives: ______
Impact checked:
  [ ] Requirements & UX   [ ] Schematic   [ ] PCB
  [ ] Mechanical & service [ ] Harness     [ ] Firmware
  [ ] BOM & supplier      [ ] Tests       [ ] Safety / EMC
  [ ] Manuals / markings   [ ] Existing units
Verification to repeat: ______
Approval: ______
Applies from revision / serial: ______
```

## 16.4. Requirement form

```text
REQ-ID | Source/Need | Requirement | Priority | Type | Component/Interface |
Verification method | Pass criteria | Planned phase | Test ID | Evidence | Status
```

## 16.5. Physical Interface form

```text
IF-ID | Port/control | Function | From/To | Net/Protocol | Voltage/Level |
MPN / mating MPN | PCB footprint | Panel location | Harness | Service access |
Requirement IDs | Verification test IDs | Owner | Revision
```

# 17. Standards and sources for further reading

Below are primary materials and official sources. Some standards are paid; listing them **does not mean that all documents necessarily apply** to a particular instrument.

1. **NASA Systems Engineering Handbook**, 2016 revision: system life cycle, engineering reviews, risk/decision/configuration management.  
   https://www.nasa.gov/reference/1-0-introduction/  
   https://www.nasa.gov/reference/system-engineering-handbook-appendix/
2. **INCOSE Requirements Working Group**: work on needs, requirements, traceability, V&V.  
   https://www.incose.org/group/requirements-working-group/
3. **INCOSE Guide to Verification and Validation**: guidance on the difference between design/system verification and validation.  
   https://portal.incose.org/ItemDetail?Category=EBOOKS&WebsiteKey=d4c31fa4-467a-4959-b48b-cae3ea93e516&iProductCode=GUIDEVERIF
4. **IPC Design for Manufacturing**: approaches to checking PCB manufacturability; the IPC-2221, IPC-2222, IPC-2152, IPC-7351, IPC-A-610, J-STD-001, IPC-6012 families. Use the current editions appropriate to the type of production.  
   https://www.ipc.org/design-manufacturing-confirmed-ipc-standards
5. **NASA Production Readiness Review**: examples of entrance/exit criteria for release.  
   https://swehb.nasa.gov/pages/viewpage.action?pageId=19661899
6. **IEC 62368-1:2023**: safety of audio/video, information and communication technology equipment, if the standard fits the scope.  
   https://webstore.iec.ch/en/publication/69308
7. **IEC 61000-6-3:2026**: generic EMC emissions for residential environments, only in the absence of a more specific product/product-family standard.  
   https://webstore.iec.ch/en/publication/71262
8. **UK government: Placing UKCA or CE marked products on the market in Great Britain**: the GB regime and documentation.  
   https://www.gov.uk/guidance/ukca-marking-conformity-assessment-and-documentation
9. **UK government: EMC Regulations 2016 (GB)**: official guidance.  
   https://www.gov.uk/government/publications/electromagnetic-compatibility-regulations-2016/electromagnetic-compatibility-regulations-2016-great-britain
10. **UK government: RoHS**: requirements for electrical equipment and technical documentation.  
    https://www.gov.uk/guidance/rohs-compliance-and-guidance
11. **UK government: WEEE producer responsibilities**: responsibilities when placing EEE on the UK market.  
    https://www.gov.uk/guidance/electrical-and-electronic-equipment-eee-producer-responsibility
12. **NASA Technical Risk Management**: a model for handling technical risks and actions.  
    https://www.nasa.gov/reference/6-4-technical-risk-management/
13. **NASA Systems Engineering: trade studies and decision analysis**: working with alternatives/uncertainty.  
    https://www.nasa.gov/reference/2-5-cost-effectiveness-considerations/

## 17.1. What is a standard and what is a proposed method

- **Official and industry concepts:** DFM, DFA, DFT, FMEA, verification/validation, traceability, SRR/PDR/CDR/TRR/PRR, IPC/IEC guidelines.
- **Widely used but not uniformly defined across organizations:** EVT/DVT/PVT, lists of detailed reviews, specific DfX terms, severity criteria.
- **Process tools proposed here:** levels L0/L1/L2, G0/G1, the set of 64 audit IDs, interface/control traceability tables, the minimal two-AI-agent protocol.

# 18. Final decision-making scheme

For a new feature, a change to the schematic or mechanics, or a production idea, apply one sequence:

**1. Identify:** which needs/functions change?  
**2. Allocate:** which interfaces, subsystems and physical parts are affected?  
**3. Design:** which subject disciplines does it need to be designed in?  
**4. Cross-check DfX:** how does the change affect DFM, DFA, DFT, Serviceability, Reliability, Safety and Supply?  
**5. Review:** which independent check and evidence do we require?  
**6. Gate:** can the next expensive/irreversible step be taken?  
**7. Verify:** confirm the requirement by measurement, inspection, calculation or demonstration.  
**8. Validate:** confirm fitness for purpose in a real scenario.  
**9. Record:** store as-built/as-tested/release and lessons learned.

**Key thesis:** good hardware development is continuous consistency between function, electrical implementation, geometry, assembly, testing and subsequent servicing. The rigor of the process is determined by risk, and its success by the fact that unpleasant discoveries happen before the boards are ordered and the enclosures are made, not after.
