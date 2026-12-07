# As-built / as-tested — <device> SN-xxx

HADK process map template (`docs/process-map.md` in the core). The single source of truth for the actual results of a unit. Simplified for personal
devices. A unit ≠ a project revision: SN-001 on PCB rA with a jumper ≠ PCB rB. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

**Design baseline:** PCB rev · snapshot + hash · enclosure CAD; firmware — the FW baseline table below.
**Assembly:** per the assembly configuration register; differences — below. NOS lots: refdes → part → lot (year, factory).
**Calibration:** trimming element → value set → conditions.

## FW baseline

What is flashed into this unit (`fw.release-trace`). No firmware — one row `N/A: reason` in the "Component" column.

<!-- hadk:table=asbuilt.fw -->
| Component <!-- hadk:col=fw.component --> | Source revision <!-- hadk:col=fw.source --> | Binary/bitstream SHA-256 <!-- hadk:col=fw.hash --> | Toolchain <!-- hadk:col=fw.toolchain --> | Hardware revision <!-- hadk:col=fw.hw --> | Fuse / lock <!-- hadk:col=fw.lock --> |
|---|---|---|---|---|---|

## Deviations and manual changes

<!-- hadk:table=asbuilt.deviations -->
| # <!-- hadk:col=dev.n --> | What (jumper, replacement, rework) <!-- hadk:col=dev.what --> | Reason <!-- hadk:col=dev.reason --> | ECO / finding <!-- hadk:col=dev.eco --> | Photo <!-- hadk:col=dev.photo --> | Date <!-- hadk:col=dev.date --> |
|---|---|---|---|---|---|

## Results

<!-- hadk:table=asbuilt.results -->
| Test ID / bring-up step <!-- hadk:col=res.test --> | Procedure revision <!-- hadk:col=res.rev --> | Instrument and settings <!-- hadk:col=res.setup --> | Result <!-- hadk:col=res.result --> | Evidence <!-- hadk:col=res.evidence --> | Date <!-- hadk:col=res.date --> |
|---|---|---|---|---|---|
