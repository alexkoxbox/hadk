# As-built / as-tested — <прибор> SN-xxx

Шаблон карты процесса HADK (`docs/process-map.md` в ядре). Единственный дом фактических результатов экземпляра.
Для личных приборов — упрощённо. Экземпляр ≠ ревизия проекта: SN-001 на PCB rA с перемычкой ≠ PCB rB. Комментарии `<!-- hadk:… -->` не удалять: по ним инструменты читают таблицы (заголовки и названия колонок можно менять).

**Design baseline:** PCB rev · снапшот + хеш · CAD корпуса; прошивка — таблица FW baseline ниже.
**Установка:** по монтажному реестру; отличия — ниже. NOS-лоты: refdes → деталь → лот (год, завод).
**Калибровка:** настроечный элемент → установленное значение → условия.

## FW baseline

Что прошито в этот экземпляр (`fw.release-trace`). Нет прошивки — строка `N/A: причина` в колонке «Компонент».

<!-- hadk:table=asbuilt.fw -->
| Компонент <!-- hadk:col=fw.component --> | Ревизия исходников <!-- hadk:col=fw.source --> | SHA-256 бинарника/битстрима <!-- hadk:col=fw.hash --> | Toolchain <!-- hadk:col=fw.toolchain --> | Ревизия железа <!-- hadk:col=fw.hw --> | Fuse / lock <!-- hadk:col=fw.lock --> |
|---|---|---|---|---|---|

## Отклонения и ручные правки

<!-- hadk:table=asbuilt.deviations -->
| # <!-- hadk:col=dev.n --> | Что (перемычка, замена, доработка) <!-- hadk:col=dev.what --> | Причина <!-- hadk:col=dev.reason --> | ECO / finding <!-- hadk:col=dev.eco --> | Фото <!-- hadk:col=dev.photo --> | Дата <!-- hadk:col=dev.date --> |
|---|---|---|---|---|---|

## Результаты

<!-- hadk:table=asbuilt.results -->
| Test ID / шаг bring-up <!-- hadk:col=res.test --> | Ревизия процедуры <!-- hadk:col=res.rev --> | Прибор и настройки <!-- hadk:col=res.setup --> | Результат <!-- hadk:col=res.result --> | Доказательство <!-- hadk:col=res.evidence --> | Дата <!-- hadk:col=res.date --> |
|---|---|---|---|---|---|
