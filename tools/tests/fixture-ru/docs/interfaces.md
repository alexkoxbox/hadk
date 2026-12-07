# ICD — фикстура

## PORT — входы, выходы, питание

<!-- hadk:table=icd.port -->
| ID <!-- hadk:col=port.id --> | Функция <!-- hadk:col=port.function --> | Направление <!-- hadk:col=port.direction --> | Уровень/пределы <!-- hadk:col=port.level --> | Разъём MPN <!-- hadk:col=port.connector --> | Цепь <!-- hadk:col=port.net --> | REQ <!-- hadk:col=port.req --> | TEST <!-- hadk:col=port.test --> |
|---|---|---|---|---|---|---|---|
| PORT-01 | Вход L | вход | +4 dBu | NMJ6 | IN_L | REQ-IO-010 | T-IO-01 |
| PORT-02 | Вход R | вход | +4 dBu | NMJ6 | IN_R | REQ-IO-010 | T-IO-01 |
| PORT-03 | Выход L | выход | +4 dBu |  | OUT_L | REQ-IO-010 | T-IO-01 |
| PORT-04 | Send | send | 0 dBu | NMJ6 | SEND | REQ-IO-099 | T-IO-01 |
| PORT-05 | Return | return | 0 dBu | NMJ6 | RET | REQ-IO-010 | N/A |
| PORT-06 | Питание | питание | 12 V | DC-005 | VIN | REQ-IO-010 | T-IO-01 |

## CTRL — органы управления

<!-- hadk:table=icd.ctrl -->
| ID <!-- hadk:col=ctrl.id --> | Функция для пользователя <!-- hadk:col=ctrl.function --> | Тип и MPN <!-- hadk:col=ctrl.type --> | Узел схемы / привязка FW <!-- hadk:col=ctrl.node --> | REQ <!-- hadk:col=ctrl.req --> | TEST <!-- hadk:col=ctrl.test --> |
|---|---|---|---|---|---|
| CTRL-01 | Усиление | пот 10k B | U1 | REQ-IO-010 | T-IO-01 |
| CTRL-02 | Микс | пот 10k B | U2 | REQ-IO-010 | T-IO-01 |

## IND — индикация

<!-- hadk:table=icd.ind -->
| ID <!-- hadk:col=ind.id --> | Что показывает <!-- hadk:col=ind.shows --> | Где <!-- hadk:col=ind.where --> | Цепь <!-- hadk:col=ind.net --> | REQ <!-- hadk:col=ind.req --> | TEST <!-- hadk:col=ind.test --> |
|---|---|---|---|---|---|
| IND-01 | Шина +12V | плата | +12V | REQ-IO-010 | T-IO-01 |
| IND-02 | Перегруз | панель | CLIP | REQ-IO-010 | |

## SVC — сервисные

<!-- hadk:table=icd.svc -->
| ID <!-- hadk:col=svc.id --> | Назначение <!-- hadk:col=svc.purpose --> | Разъём/пады <!-- hadk:col=svc.connector --> | Доступ <!-- hadk:col=svc.access --> | TEST <!-- hadk:col=svc.test --> |
|---|---|---|---|---|
| SVC-01 | Insert-точка | J9 | открыть крышку | T-IO-01 |

## IF — межплатные

<!-- hadk:table=icd.if -->
| ID <!-- hadk:col=if.id --> | Откуда → куда <!-- hadk:col=if.route --> | Распиновка <!-- hadk:col=if.pinout --> | Разъём + ответная <!-- hadk:col=if.connector --> | Статус пары <!-- hadk:col=if.pair-status --> | TEST <!-- hadk:col=if.test --> |
|---|---|---|---|---|---|
| N/A: прибор на одной плате | | | | | |
