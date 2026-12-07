<!-- t:arch.title -->
# Architecture — <device>

<!-- t:arch.intro -->
HADK process map template (`docs/process-map.md` in the core), Phase 4. Home of small decisions that do not deserve an ADR. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

<!-- t:arch.block -->
## 1. Block diagram
Functional blocks and signal paths (link to a picture/file); channels and what they share.

<!-- t:arch.h-ownership -->
## 2. Function ownership

{{table:arch.ownership}}

<!-- t:arch.pairs -->
## 3. Convention for paired sides
How the sides are named (refdes ranges, net suffixes `_A/_B`, `_L/_R`); `audit/pairs-map.csv` follows it.

<!-- t:arch.power -->
## 4. Power
Tree: rail → source on the board (refdes) → loads; power connector (voltage, polarity, MPN, protection);
domains, ground, chassis bond; how each rail was proven before the board.

<!-- t:arch.physical -->
## 5. Physical architecture
Numeric enclosure dimensions; board zones (connectors, panel, power, test); boards and board-to-board links (IF in
the ICD); layout sketch (link); assembly and opening order.

<!-- t:arch.small -->
## 6. Small decisions
Date · decision · why · who decided.

<!-- t:arch.hwsw -->
## 7. HW/SW boundary and computation
If the product has `mcu`, `fpga`, `algorithm` or `connectivity` in its scope — in full, before Gate A/platform; then
keep it up to date. Otherwise only "Safe state" (for power circuits, actuators, outputs); the rest "N/A: reason".

<!-- t:arch.hwsw-list -->
- **Partitioning:** what hardware does, what firmware/logic does, what the host does; why (link to the platform ADR).
- **Platform:** MCU/DSP/FPGA/SoC, toolchain and versions, licenses, lifecycle (EOL, second source), NRE;
  how it is programmed and debugged in the assembled product (SVC port in the ICD).
- **Chip resources:** pinmux (canon — `pinmap.csv`), clocks, reset, interrupts, DMA, memory map, boot chain.
- **Safe state:** what outputs do at reset, fault, brownout, before firmware runs and on watchdog; how the
  product recovers after a failed flash or an interrupted update.
- **Update path:** what and how the user updates; what never changes (bootloader, keys, fuses).
- **FW ↔ HW compatibility:** which board revisions each firmware supports; how firmware learns the revision.
- **Persistent data:** presets, calibration, settings — format, format version, migration (a format released to
  users is an irreversible action).

<!-- t:arch.budgets-intro -->
Budgets are **measured**, not estimated (before Gate A/platform — on a dev board or the reference model, worst case).

<!-- t:arch.budgets -->
{{table:arch.budgets}}
| CPU / DSP, % | | | | |
| RAM | | | | |
| Flash | | | | |
| Latency | | | | |
| Pins (pin budget) | | | | |
| Supply current | | | | |
