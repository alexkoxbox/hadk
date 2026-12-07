<!-- t:chk.title -->
# Checklists: DfX by sub-stage, gates, audits, ECO

<!-- t:chk.intro -->
HADK process map template (`docs/process-map.md` in the core). An item is closed only by evidence (file, table, screenshot, measurement,
log). Not applicable — "N/A because…". Layer 2 is marked `[2]`.

<!-- t:chk.h1 -->
## 1. DfX by Phase 5 sub-stage

<!-- t:chk.5c -->
### 5c sketch (before placement)
- [ ] Enclosure size, fixing, panel: coordinates of every PORT/CTRL/IND/SVC from the ICD.
- [ ] Connector zone gathered; board-to-board IF in their own zone, not scattered.
- [ ] Assembly order: what goes in first, how the board with soldered jacks/pots is inserted.
- [ ] Lid opening path; cable length and bend radius; cables do not prevent closing.
- [ ] Tolerances: panel holes ↔ shafts/jacks/LEDs at extreme tolerances; list of critical dimensions.
- [ ] Usability: knob pitch, grip, connecting cables in the working position (rack/desk).

<!-- t:chk.5a-h -->
### 5a schematic (per sheet)

<!-- t:chk.5a-ref -->
**"Reusing a proven circuit" mode** (a reference, e.g. a published design): the check is conformance to the
reference by netlist, every deviation recorded with a reason; the items below apply only to deviations and the
sheet's interfaces. The whole sheet is still checked for the reference's known errata, Safety and the map's invariants.
The reference is declared in `vision.md` §2.

<!-- t:chk.5a-done -->
**A sheet is done** when: three checks passed (netlist · ERC 0 with explained exceptions · visual check); the
items below closed or N/A with a reason; the sheet's status record updated.

<!-- t:chk.5a -->
- [ ] Testability: TPs on power rails and key nodes of the path; an LED on each rail; jumpers to split blocks.
- [ ] Active parts of the sheet — a table `node · worst-case V/I/P · datasheet limit · margin` (Safety/Reliability).
- [ ] Safety: reverse polarity, input protection, output short, inrush, residual charge — a measure or N/A with a reason.
- [ ] EMC: power filtering, ESD on user ports, state of an open input.
- [ ] Analog: gain staging, headroom, extreme pot positions, DC blocking, load.
- [ ] Supply: MPN; second source or a risk; EOL; NOS — lot and spares; supply constraints.
- [ ] Modularity: replaceable blocks on connectors; footprint-only and insert points for candidates.
- [ ] Calibration: trimming elements → accessible in the assembled device. `[2]` procedure.
- [ ] Pairs: the second side of each pair checked (invariant 1).
- [ ] Polarity of every polar part — by nets and function (invariant 4).

<!-- t:chk.5b -->
### 5b placement and routing
- [ ] Placement by the hard constraints of the 5c sketch: connectors, fixing, panel, height, service.
- [ ] Footprint = the real part (invariant 2) → `audit/footprints.csv`.
- [ ] TP: pad for the chosen probe, keepout from exposed conductors and parts, on TOP, labelled, access confirmed in 3D → `audit/testpoints.csv`.
- [ ] Assembly: unambiguous orientation, assembly order, soldering-iron access.
- [ ] Serviceability: soldering-iron access to often replaced parts (jacks, pots, buttons) without removing other blocks.
- [ ] Return currents: LED/power/digital do not cross sensitive returns without analysis.
- [ ] Heavy parts — mechanical fixing, not only leads.
- [ ] Board marking: size ≥ the manufacturer minimum; goal — readable without a loupe, confirmed by a 1:1 Gerber render (owner) or the first unit; one reading orientation (0°/90°); a label at each connector/header (function + pin 1); polarity at each polar part; board revision.
- [ ] DRC by the manufacturer's limits profile; exceptions recorded.
- [ ] 3D before routing: the board goes in and out, the lid closes with cables, the probe reaches the TPs (screenshots — owner).

<!-- t:chk.5d -->
### 5d firmware and computation (a parallel track from Gate A, if the scope has `mcu` / `fpga` / `algorithm`)
- [ ] **5d-1 pinmap / board-config:** `docs/pinmap.csv` — the canon of pin assignment; frozen together with the
  schematic (Gate B/pcb: checked against the board nets, `fw.pinmap`); every output has a safe state (`safe_state`).
- [ ] **5d-2 safe bring-up FW:** minimal firmware for the first power-on — outputs in the safe state, a blink/log
  "alive", no power or audio outputs; first power-on only with it (`practice.safe-state`).
- [ ] **5d-3 application firmware:** regression (unit, golden, oracle ↔ target equivalence) — `test-plan.md`;
  budgets of `architecture.md` §7 re-measured on the product.
- [ ] **5d-4 release build:** reproducible build (toolchain and versions recorded), binary/bitstream hash, source
  and hardware revisions — the `fw` target manifest, then the FW baseline in as-built (`fw.release-trace`).
- [ ] Recovery: a failed flash or an interrupted update does not brick the product; the way is tested.
- [ ] Persistent data: preset/calibration format versioned, migration described.
- [ ] `[2]` Security: keys, read-out protection, signed updates — a threat model in one table.
- [ ] `[2]` Firmware release test on every production unit.

<!-- t:chk.mech -->
### Mechanics and controls (5c full)
- [ ] Every panel control is fixed to the panel with a nut, not held by solder.
- [ ] Shaft ↔ knob (D / knurled / set screw), fixing method, screw/nut torque — in ICD CTRL; on the first unit —
  axial retention and the normal user scenario.
- [ ] Own mechanical parts (scope `mechanical`): tolerances and DFM by the manufacturer's limits (machining, sheet
  metal and bending, printing); a fit check on the first part.
- [ ] `[2]` Sheet metal in CAD; DFM by the manufacturer's limits; Packaging/Shipping.

<!-- t:chk.h2 -->
## 2. Gates — required evidence

<!-- t:chk.targets -->
Gates A and B need a target (`--target`, `baseline.target-2`).

<!-- t:chk.a-platform -->
### Gate A/platform — before committing to the platform (MCU / DSP / FPGA / SoC, toolchain, licenses; scope `mcu` / `fpga` / `algorithm` / `connectivity`)
- [ ] Platform ADR: alternatives, criteria, **data** (not opinions); cost of rollback now / after the next stage.
- [ ] Budgets of `architecture.md` §7 **measured** at worst case (dev board or reference model): CPU/DSP, RAM, flash,
  latency, pins, current — limit and margin.
- [ ] Blocking HYPs closed (verified / refuted) by a kill criterion written in advance.
- [ ] Lifecycle and supply: EOL, second source, dev-tool availability; toolchain and library licenses; NRE.
- [ ] Programming and debugging in the assembled product: SVC port in the ICD, access in the enclosure.
- [ ] HW/SW boundary (§7): safe state, update path, FW ↔ HW compatibility, persistent data.
- [ ] If `gate.value` is on: value confirmed by a prototype before the platform commitment — an `evaluation-log.md` record.
- [ ] Two independent reviews (`review.double`), type PLATFORM.

<!-- t:chk.a-schematic -->
### Gate A/schematic — before schematic capture
- [ ] Baseline: revisions of vision / requirements / ICD / architecture.
- [ ] The number of PORTs in the ICD = the number in vision "Interfaces by number"; SVC ports entered.
- [ ] Every scenario — a complete signal path to the source/sink; pairs IN↔OUT, send↔return — where the vision sets them.
- [ ] Every PORT/CTRL/IND has a scenario in `vision.md` and a REQ.
- [ ] Function ownership: shared / L / R / independent + reason; the convention for paired sides.
- [ ] Power tree: rail → source on the board → loads; power connector: voltage, polarity, MPN, protection — justified.
- [ ] Numeric enclosure dimensions; board zones; layout sketch.
- [ ] Critical RSK/HYP with a plan to close them by Gate B; FMEA of the critical (power, connectors, panel controls, heavy parts).
- [ ] Money-blocking hypotheses carry a kill criterion (`practice.kill-criteria`); no such hypotheses — N/A, not a finding.
- [ ] If `gate.value` is on: value confirmed by a prototype — an `evaluation-log.md` record with the owner's verdict
  and the version of the build evaluated.

<!-- t:chk.b -->
### Gate B — before ordering (PCB / panel / enclosure — separately)
- [ ] Baseline: the target's manifest — source snapshot + hashes of Gerber, drill, BOM, CAD.
- [ ] Candidates: include and footprint-only — footprint/header/insert point; reject — a basis.
- [ ] Trace of critical REQ → interface → net → test without gaps.
- [ ] `audit/footprints`, `polarity`, `testpoints`, `pairs` — no empty cells.
- [ ] Rail table: rail · source on the board · proven on a breadboard under real load (log: load, pause, cold/warm start, number of cycles by risk, criterion) · or RSK accepted.
- [ ] 3D screenshots: board in/out, lid closing with cables, probe access.
- [ ] Board-to-board header + mate pairs checked by hand (retention, key, orientation, crimp, continuity).
- [ ] No removable Dupont/1×1 links; TPs, Faston, chassis lugs, wire pads — per the allowlist.
- [ ] Gerber and drill — in an external viewer; all outputs of one revision.
- [ ] BOM and assembly document — from the assembly configuration register; "UNDEFINED" instead of library values.
- [ ] Marking — by a 1:1 Gerber render.
- [ ] `test-plan.md` §bring-up ready; TP map with expected values.
- [ ] With an MCU / FPGA: `pinmap.csv` checked against the board nets (`fw.pinmap`); programming/debug pins on SVC.

<!-- t:chk.b-lock -->
### Gate B/lock — before one-time chip operations (fuses, OTP, read-out protection, keys)
- [ ] What exactly is written and why it is irreversible; fuse/OTP values — a file (`lock-config`), checked against the datasheet.
- [ ] The firmware used for the operation — the `lock` target manifest (binary, lock-config, revisions, toolchain).
- [ ] Recovery and service after locking tested on a sample you can afford to lose (or the risk accepted by the owner).
- [ ] Keys and secrets: where they are kept, who has access, what happens if lost.

<!-- t:chk.b-fw -->
### Gate B/fw — before releasing firmware beyond the bench (to friends, users, production)
- [ ] Firmware regression green (`test-plan.md`: unit, golden, equivalence, stress).
- [ ] The `fw` target manifest: binary/bitstream hash, source revision, toolchain, hardware revision.
- [ ] The format of updates, presets and descriptors released to users is versioned; migration of old data tested.
- [ ] Update and recovery paths tested (including an interrupted update).

<!-- t:chk.c -->
### Gate C — before the first power-on
- [ ] Baseline: pre-power configuration + test-plan revision.
- [ ] Minimal safe configuration on the bench; disconnected headers — with a recorded safe state; connected ones — listed with a reason.
- [ ] Visual inspection, orientation of polar parts, short check on every rail.
- [ ] Lab supply, current limit; expected currents/voltages per step written **before** power-on.
- [ ] Polarity of the input power connector checked with a meter.
- [ ] Safe state recorded (`practice.safe-state`): what outputs, actuators, power and audio circuits do at reset,
  fault, power loss and return; with an MCU / FPGA — only safe bring-up FW flashed (5d-2).

<!-- t:chk.d -->
### Gate D — prototype done
- [ ] Important REQs verified on the as-built unit (`as-built/SN-xxx.md`).
- [ ] Validation in the enclosure: connect → set up → work → switch off; blind A/B if applicable.
- [ ] Every PORT checked with a signal, not an indicator.
- [ ] Deviations and defects — in `tech-debt.md`; post-build review in `log/`.
- [ ] With firmware: FW baseline in every as-built (`fw.release-trace`); firmware regression on this hardware revision.

<!-- t:chk.e -->
### Gate E — production `[2]`
- [ ] Released baseline (manifest); production BOM; assembly instructions; incoming inspection; first article inspection; golden sample.
- [ ] Final test of each unit recorded by serial number; calibration reproducible.
- [ ] Compliance applicability matrix; marking; packaging; costed BOM.
- [ ] Production firmware — through Gate B/fw; firmware release test on each unit; keys and fuses — through Gate B/lock.

<!-- t:chk.h3 -->
## 3. Audits and the assembly configuration register — CSV headers (`docs/audit/`)

<!-- t:chk.audit-intro -->
Generated by `tools/easyeda/audit.py facts`: columns before `|` — facts from the snapshot, after it — manual
evidence (kept when regenerating). The script computes the status: PASS only with all evidence (dates —
YYYY-MM-DD); the word "ok" closes nothing by itself. Without an EDA adapter — by hand in the same format;
pinmap facts — `pin-nets.csv`.

<!-- t:chk.csv -->
```text
footprints.csv  : fp_uuid,footprint_id,refdes_list,n_pads,pitch_eda,drills_eda,ring_min_eda | mpn_stock,pitch_real,lead_dia_real,fit_evidence(how the fit was confirmed),source(datasheet|caliper),who,date,note
polarity.csv    : refdes,footprint_pad,net,conflict | mpn,physical_terminal,expected_function,datasheet_source,assembly_mark,nc_confirmed,checked_by,date,result(match|…)
testpoints.csv  : tp,net,layer | expected_value,reference_gnd,probe_pad_ok,keepout_ok,access_3d,who,date
connectors.csv  : refdes,footprint_id,n_pads,reason,allowlist        (decisions — in connectors-allowlist.csv)
connectors-allowlist.csv : footprint_id,type,reason,decision_source(ADR-NNNN | owner YYYY-MM-DD),date
pairs-map.csv   : pair_id,side_a,side_b                               (kept by a person per architecture.md)
pairs.csv       : pair_id,side_a,side_b,present,footprint,layer,pin_nets | mech,tests,intended_asymmetry(with a reference to the decision),who,date
pin-nets.csv    : refdes,pad,net                                      (board facts for fw.pinmap without an EDA adapter)
assembly-register.csv : refdes,function,mpn_default,alternates,mount(solder|socket|DNP|off-board),paired_refdes,lot_instance,decision_source,status
```

<!-- t:chk.expected -->
The expected pin role (`expected_function`) is filled by the reviewer from the net's function with the chain
`part pin (datasheet) → symbol pin → pad → net → function`.

<!-- t:chk.h4 -->
## 4. ECO — "what is affected" (in the log or a review)

<!-- t:chk.eco -->
```text
ECO: <what changes> · reason · baseline before
Affected: [ ] requirements/UX [ ] schematic [ ] PCB [ ] mechanics/service [ ] harness/IF [ ] firmware
          [ ] pinmap [ ] data/update format at users [ ] BOM/assembly register [ ] tests
          [ ] safety/EMC [ ] units already built
Re-check: <list> · Applies from: <revision / SN>
```
