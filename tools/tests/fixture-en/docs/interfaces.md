# ICD — fixture

## PORT — inputs, outputs, power

<!-- hadk:table=icd.port -->
| ID <!-- hadk:col=port.id --> | Function <!-- hadk:col=port.function --> | Direction <!-- hadk:col=port.direction --> | Level / limits <!-- hadk:col=port.level --> | Connector MPN <!-- hadk:col=port.connector --> | Net <!-- hadk:col=port.net --> | REQ <!-- hadk:col=port.req --> | TEST <!-- hadk:col=port.test --> |
|---|---|---|---|---|---|---|---|
| PORT-01 | Input L | in | +4 dBu | NMJ6 | IN_L | REQ-IO-010 | T-IO-01 |
| PORT-02 | Input R | in | +4 dBu | NMJ6 | IN_R | REQ-IO-010 | T-IO-01 |
| PORT-03 | Output L | out | +4 dBu |  | OUT_L | REQ-IO-010 | T-IO-01 |
| PORT-04 | Send | send | 0 dBu | NMJ6 | SEND | REQ-IO-099 | T-IO-01 |
| PORT-05 | Return | return | 0 dBu | NMJ6 | RET | REQ-IO-010 | N/A |
| PORT-06 | Power | power | 12 V | DC-005 | VIN | REQ-IO-010 | T-IO-01 |

## CTRL — controls

<!-- hadk:table=icd.ctrl -->
| ID <!-- hadk:col=ctrl.id --> | User function <!-- hadk:col=ctrl.function --> | Type and MPN <!-- hadk:col=ctrl.type --> | Circuit node / FW binding <!-- hadk:col=ctrl.node --> | REQ <!-- hadk:col=ctrl.req --> | TEST <!-- hadk:col=ctrl.test --> |
|---|---|---|---|---|---|
| CTRL-01 | Gain | pot 10k B | U1 | REQ-IO-010 | T-IO-01 |
| CTRL-02 | Mix | pot 10k B | U2 | REQ-IO-010 | T-IO-01 |

## IND — indicators

<!-- hadk:table=icd.ind -->
| ID <!-- hadk:col=ind.id --> | Shows <!-- hadk:col=ind.shows --> | Where <!-- hadk:col=ind.where --> | Net <!-- hadk:col=ind.net --> | REQ <!-- hadk:col=ind.req --> | TEST <!-- hadk:col=ind.test --> |
|---|---|---|---|---|---|
| IND-01 | +12V rail | board | +12V | REQ-IO-010 | T-IO-01 |
| IND-02 | Clip | panel | CLIP | REQ-IO-010 | |

## SVC — service

<!-- hadk:table=icd.svc -->
| ID <!-- hadk:col=svc.id --> | Purpose <!-- hadk:col=svc.purpose --> | Connector / pads <!-- hadk:col=svc.connector --> | Access <!-- hadk:col=svc.access --> | TEST <!-- hadk:col=svc.test --> |
|---|---|---|---|---|
| SVC-01 | Insert point | J9 | open lid | T-IO-01 |

## IF — board-to-board

<!-- hadk:table=icd.if -->
| ID <!-- hadk:col=if.id --> | From → to <!-- hadk:col=if.route --> | Pinout <!-- hadk:col=if.pinout --> | Connector + mate <!-- hadk:col=if.connector --> | Pair status <!-- hadk:col=if.pair-status --> | TEST <!-- hadk:col=if.test --> |
|---|---|---|---|---|---|
| N/A: a single board design | | | | | |
