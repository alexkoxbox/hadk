<!-- t:icd.title -->
# ICD — <device>

<!-- t:icd.intro -->
HADK process map template (`docs/process-map.md` in the core). The single source of truth for the device's physical interfaces. IDs are stable.
Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).
Core columns are mandatory in every table: an empty cell or a placeholder (`—`, `?`, `TBD`) is a gap.
Not applicable — "N/A: reason of three or more words". An empty table — a row `N/A: reason` in the ID column.
Escape `|` inside a cell as `\|`. Extensions — as needed.
**Direction** (PORT) — one of: `in` · `out` · `power` · `send` · `return`; send and return — one row each
(vision "Interfaces by number" counts send/return in pairs).

<!-- t:icd.h-port -->
## PORT — inputs, outputs, power

{{table:icd.port}}

<!-- t:icd.port-ext -->
Extension: mating part · panel position (mm) · pair (IN↔OUT, send↔return) · revision.

<!-- t:icd.h-ctrl -->
## CTRL — controls

{{table:icd.ctrl}}

<!-- t:icd.ctrl-ext -->
Extension: shaft ↔ knob, fixing, torque · panel position (mm) · safe value · service route.

<!-- t:icd.h-ind -->
## IND — indicators

{{table:icd.ind}}

<!-- t:icd.h-svc -->
## SVC — service interfaces

{{table:icd.svc}}

<!-- t:icd.h-if -->
## IF — board-to-board links

{{table:icd.if}}

<!-- t:icd.if-ext -->
Extension: V/A limits · key/gender/pitch · harness AWG and length · route/fixing · REQ.
