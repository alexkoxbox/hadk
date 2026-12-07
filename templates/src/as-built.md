<!-- t:asb.title -->
# As-built / as-tested — <device> SN-xxx

<!-- t:asb.intro -->
HADK process map template (`docs/process-map.md` in the core). The single source of truth for the actual results of a unit. Simplified for personal
devices. A unit ≠ a project revision: SN-001 on PCB rA with a jumper ≠ PCB rB. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

<!-- t:asb.fields -->
**Design baseline:** PCB rev · snapshot + hash · enclosure CAD; firmware — the FW baseline table below.
**Assembly:** per the assembly configuration register; differences — below. NOS lots: refdes → part → lot (year, factory).
**Calibration:** trimming element → value set → conditions.

<!-- t:asb.h-fw -->
## FW baseline

<!-- t:asb.fw-intro -->
What is flashed into this unit (`fw.release-trace`). No firmware — one row `N/A: reason` in the "Component" column.

{{table:asbuilt.fw}}

<!-- t:asb.h-deviations -->
## Deviations and manual changes

{{table:asbuilt.deviations}}

<!-- t:asb.h-results -->
## Results

{{table:asbuilt.results}}
