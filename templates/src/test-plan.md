<!-- t:tp.title -->
# Test plan — <device>

<!-- t:tp.intro -->
HADK process map template (`docs/process-map.md` in the core). Procedures only: what, how, limits, what evidence. **Actual results — in
`as-built/SN-xxx.md`.** A FAIL creates a `tech-debt.md` entry and a regression scope; testing never silently
continues past a FAIL. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

<!-- t:tp.h-bringup -->
## Bring-up (hierarchy)

<!-- t:tp.bringup -->
{{table:test.bringup}}
| 1 | Pre-power: inspection, orientation, shorts per rail | | | | | |
| 2 | Rails: one at a time where a jumper exists; otherwise all together with a current limit and a written expectation | | | | | |
| 3 | Power / clock / reset (MCU), safe bring-up FW | | | | | |
| 4 | Blocks one by one (each channel's path, controls, indicators) | | | | | |
| 5 | Integration (block interaction, pickup) | | | | | |
| 6 | Characterisation (levels, noise, frequency response, dynamics) | | | | | |
| 7 | Extreme modes (power cycles, extreme positions, load) | | | | | |
| 8 | Validation in the enclosure (scenario, A/B) | | | | | |

<!-- t:tp.h-fw -->
## Firmware regression (scope `mcu` / `fpga` / `algorithm`)

<!-- t:tp.fw-intro -->
Run on every firmware build that goes beyond the bench (Gate B/fw); results — in as-built. Typical levels:
**unit** (modules without hardware, host) · **golden** (output on reference inputs = the recorded golden) ·
**equivalence** (reference model ↔ target implementation on an input corpus, tolerance as a number) · **stress**
(overrun and missed deadline on the worst preset; watchdog → safe state → recovery; brownout and power cycles;
interrupted update). No firmware — delete this section.

{{table:test.fw}}

<!-- t:tp.h-tests -->
## Requirement tests

{{table:test.tests}}
