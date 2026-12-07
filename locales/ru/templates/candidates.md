# Кандидаты фич — <прибор>

Шаблон карты процесса HADK (`docs/process-map.md` в ядре). Перед Gate B у каждого кандидата — вердикт и основание
(для include / footprint-only — где место на плате: футпринт, header, insert-точка; для reject — почему). Что фича
даёт пользователю — в `features.md`. Комментарии `<!-- hadk:… -->` не удалять: по ним инструменты читают таблицы (заголовки и названия колонок можно менять).

<!-- hadk:table=cand.main -->
| ID <!-- hadk:col=cand.id --> | Кандидат <!-- hadk:col=cand.name --> | Вердикт <!-- hadk:col=cand.verdict --> | Основание / место <!-- hadk:col=cand.basis --> | Решил (владелец, дата) <!-- hadk:col=cand.decided --> |
|---|---|---|---|---|

Вердикт: `include` · `footprint-only` · `reject`. Решил: «<владелец> YYYY-MM-DD» или ADR-NNNN.
