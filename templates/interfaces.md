# ICD — <device>

HADK process map template (`docs/process-map.md` in the core). The single source of truth for the device's physical interfaces. IDs are stable.
Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).
Core columns are mandatory in every table: an empty cell or a placeholder (`—`, `?`, `TBD`) is a gap.
Not applicable — "N/A: reason of three or more words". An empty table — a row `N/A: reason` in the ID column.
Escape `|` inside a cell as `\|`. Extensions — as needed.
**Direction** (PORT) — one of: `in` · `out` · `power` · `send` · `return`; send and return — one row each
(vision "Interfaces by number" counts send/return in pairs).

## PORT — inputs, outputs, power

<!-- hadk:table=icd.port -->
| ID <!-- hadk:col=port.id --> | Function <!-- hadk:col=port.function --> | Direction <!-- hadk:col=port.direction --> | Level / limits <!-- hadk:col=port.level --> | Connector MPN <!-- hadk:col=port.connector --> | Net <!-- hadk:col=port.net --> | REQ <!-- hadk:col=port.req --> | TEST <!-- hadk:col=port.test --> |
|---|---|---|---|---|---|---|---|

Extension: mating part · panel position (mm) · pair (IN↔OUT, send↔return) · revision.

## CTRL — controls

<!-- hadk:table=icd.ctrl -->
| ID <!-- hadk:col=ctrl.id --> | User function <!-- hadk:col=ctrl.function --> | Type and MPN <!-- hadk:col=ctrl.type --> | Circuit node / FW binding <!-- hadk:col=ctrl.node --> | REQ <!-- hadk:col=ctrl.req --> | TEST <!-- hadk:col=ctrl.test --> |
|---|---|---|---|---|---|

Extension: shaft ↔ knob, fixing, torque · panel position (mm) · safe value · service route.

## IND — indicators

<!-- hadk:table=icd.ind -->
| ID <!-- hadk:col=ind.id --> | Shows (rail / mode / error) <!-- hadk:col=ind.shows --> | Where (panel / board) <!-- hadk:col=ind.where --> | Net <!-- hadk:col=ind.net --> | REQ <!-- hadk:col=ind.req --> | TEST <!-- hadk:col=ind.test --> |
|---|---|---|---|---|---|

## SVC — service interfaces

<!-- hadk:table=icd.svc -->
| ID <!-- hadk:col=svc.id --> | Purpose (programming / test / insert / calibration) <!-- hadk:col=svc.purpose --> | Connector / pads <!-- hadk:col=svc.connector --> | Access in the assembled device <!-- hadk:col=svc.access --> | TEST <!-- hadk:col=svc.test --> |
|---|---|---|---|---|

## IF — board-to-board links

<!-- hadk:table=icd.if -->
| ID <!-- hadk:col=if.id --> | From → to <!-- hadk:col=if.route --> | Pinout (signals / nets) <!-- hadk:col=if.pinout --> | Connector + mate MPN <!-- hadk:col=if.connector --> | Pair status (candidate / verified) <!-- hadk:col=if.pair-status --> | TEST <!-- hadk:col=if.test --> |
|---|---|---|---|---|---|

Extension: V/A limits · key/gender/pitch · harness AWG and length · route/fixing · REQ.
