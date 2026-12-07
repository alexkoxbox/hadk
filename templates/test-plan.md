# Test plan — <device>

HADK process map template (`docs/process-map.md` in the core). Procedures only: what, how, limits, what evidence. **Actual results — in
`as-built/SN-xxx.md`.** A FAIL creates a `tech-debt.md` entry and a regression scope; testing never silently
continues past a FAIL. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

## Bring-up (hierarchy)

<!-- hadk:table=test.bringup -->
| Step <!-- hadk:col=bringup.step --> | What <!-- hadk:col=bringup.what --> | Setup (PSU, current limit, what is disconnected / connected) <!-- hadk:col=bringup.setup --> | Point / reference GND <!-- hadk:col=bringup.point --> | Expectation <!-- hadk:col=bringup.expect --> | Stop condition <!-- hadk:col=bringup.stop --> | Next allowed step <!-- hadk:col=bringup.next --> |
|---|---|---|---|---|---|---|
| 1 | Pre-power: inspection, orientation, shorts per rail | | | | | |
| 2 | Rails: one at a time where a jumper exists; otherwise all together with a current limit and a written expectation | | | | | |
| 3 | Power / clock / reset (MCU), safe bring-up FW | | | | | |
| 4 | Blocks one by one (each channel's path, controls, indicators) | | | | | |
| 5 | Integration (block interaction, pickup) | | | | | |
| 6 | Characterisation (levels, noise, frequency response, dynamics) | | | | | |
| 7 | Extreme modes (power cycles, extreme positions, load) | | | | | |
| 8 | Validation in the enclosure (scenario, A/B) | | | | | |

## Firmware regression (scope `mcu` / `fpga` / `algorithm`)

Run on every firmware build that goes beyond the bench (Gate B/fw); results — in as-built. Typical levels:
**unit** (modules without hardware, host) · **golden** (output on reference inputs = the recorded golden) ·
**equivalence** (reference model ↔ target implementation on an input corpus, tolerance as a number) · **stress**
(overrun and missed deadline on the worst preset; watchdog → safe state → recovery; brownout and power cycles;
interrupted update). No firmware — delete this section.

<!-- hadk:table=test.fw -->
| Test ID <!-- hadk:col=fwtest.id --> | Level <!-- hadk:col=fwtest.level --> | What <!-- hadk:col=fwtest.what --> | Input / data corpus <!-- hadk:col=fwtest.input --> | Tolerance <!-- hadk:col=fwtest.tolerance --> | Where (host / HIL / device) <!-- hadk:col=fwtest.where --> |
|---|---|---|---|---|---|

## Requirement tests

<!-- hadk:table=test.tests -->
| Test ID <!-- hadk:col=test.id --> | REQ <!-- hadk:col=test.req --> | Method <!-- hadk:col=test.method --> | Conditions (signal, load, bandwidth, instrument) <!-- hadk:col=test.conditions --> | Limit <!-- hadk:col=test.limit --> | Evidence <!-- hadk:col=test.evidence --> |
|---|---|---|---|---|---|
