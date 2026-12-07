# REV-<тип> — <прибор> — YYYY-MM-DD

Шаблон карты процесса HADK (`docs/process-map.md` в ядре). Пишется в `log/YYYY-MM-DD_REV-<тип>.md` только перед
gate или при Blocker/Major. Типы: SRR · ARCH · INTERFACE · PLATFORM · SCH · PCB · PHYS · FW · GATE-A..E · POSTMORTEM.

**Baseline (замороженные входы):** путь к снапшоту + хеш, ревизии ICD/требований.
**Scope:** что проверяется · что прямо не входит.
**Ревьюеры:** два независимых агента/модели (например Codex и `hw:reviewer`), по исходникам.

## Чек-лист

Пункты — из `templates/checklists.md` для этого типа: статус (PASS / FAIL / MISSING / N/A) + доказательство.

## Findings

<!-- hadk:table=review.findings -->
| ID <!-- hadk:col=find.id --> | Severity <!-- hadk:col=find.severity --> | Действие <!-- hadk:col=find.action --> | Блокирует шаг <!-- hadk:col=find.step --> | Факт и последствие <!-- hadk:col=find.fact --> | Доказательство <!-- hadk:col=find.evidence --> | Исправление и что перепроверить <!-- hadk:col=find.fix --> | Закрыто (кем, чем) <!-- hadk:col=find.closed --> |
|---|---|---|---|---|---|---|---|

Severity: Blocker · Major · Minor · Observation. Действие: чинить · если удобно · проверить на собранном экземпляре.
Блокирует шаг: самый ранний шаг, который нельзя начинать до закрытия, — подэтап (5a лист NN, 5b размещение, разводка)
или gate (B/pcb, C); «—» — только для Minor/Observation: Blocker/Major без названного шага блокирует ближайший gate.
Открытые решения владельца — в бэклог, непроверенные утверждения — в реестр, не сюда — кроме тех, что к своему gate ещё
открыты.
Закрывает ревьюер по доказательству исполнителя.

## Решение (только gate)

GO / CONDITIONAL GO / NO-GO · условия · принятые остаточные риски (ID) · **решил: владелец**, дата.

## Postmortem (только POSTMORTEM)

<!-- hadk:table=review.postmortem -->
| Дефект <!-- hadk:col=pm.defect --> | Почему возник <!-- hadk:col=pm.why --> | Какая проверка должна была поймать <!-- hadk:col=pm.check --> | Правка шаблона/чек-листа <!-- hadk:col=pm.fix --> |
|---|---|---|---|
