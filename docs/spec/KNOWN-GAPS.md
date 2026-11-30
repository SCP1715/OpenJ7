# Известные пробелы этапа 1

Дата актуализации: 2026-11-03, Europe/Samara.

## Принятые переносы на этап 2

- `OQ-RESET-018` — natural IRQ coverage: у 18 функций нет требуемых трёх
  natural-векторов; seeded измерения не переименовываются в natural.
- `OQ-RESET-019` — lifecycle/precedence 69 shared-state cells; перенос принят,
  гонки и переходы этим не проверены.
- `OQ-RESET-020` — исторический gap 41 vector-ID без восстановимого membership
  manifest; duplicate-ID equivalence не утверждается.

## Открытые ограничения, не блокирующие закрытие этапа 1

- `OQ-FMT-001` / `J7-07`: accepted-C, Tier B, target Stage 3 per user NN3
  (2026-11-03). Формула и диапазон `Cs` неизвестны, это не доказательство
  отсутствия checksum. Phase 1 может читать/сохранять исходные байты; экспорт
  changed/new ordinary CTP records fail-closed. См. `j7-generator-spec.md`.

## Phase 1 current disposition — 2026-11-03

- Active Tier-A OQs: `54/54 (100%) было → 0/54 (0%) стало`; A14 resolved
  (13 source/BIN, one explicitly approved CHM/user exception), B39 dispositioned:
  `5 achieved + 27 stimulus-required + 7 MISSING/INCOMPLETE Tier-C profile
  gaps`; C0.
- G4: PASSED. Stage 1: CLOSED per NN1–NN3. Полный перечень и границы
  доказательств — `oq-source-first-closures-2026-11-03.md`.
- J7-07 — единственное принятое здесь Tier-B исключение: checksum writer
  переносится на Stage 3, при fail-closed запрете неподтверждённой записи.
- Полная проверка 2026-11-03: guard `2→0`, `F=178/178`, linkage `198/198`,
  extractor tests `293/293 PASS`; CHM-prep `162 structural + 49 linear =
  211/211`, диаграммы сгенерированы `211/211`.

## B-OQ provenance split — 2026-11-03

Из 34 B-OQ, не достигнутых в одном reset/default профиле, `27` относятся к
source-defined путям с отсутствующим внешним входом и закрыты по контракту
стимула. Ещё `7` имеют явную Tier-C provenance disposition: соответствующий
полный профиль/функция отсутствует в J7ESA reference BIN либо не может быть
доказана им. Это не заявление о dead code. Плоские ID, границы и ссылки:
[`oq-source-first-closures-2026-11-03.md`](oq-source-first-closures-2026-11-03.md).

Пункты категории MISSING/INCOMPLETE не считаются неопределённым поведением
внутри существующей J7ESA-логики: это отсутствующие host/OpenJ7 функции либо
недоказанный публичный wire-profile. Они остаются явными Tier-C ограничениями,
а не выдаются за измеренное достижение или доказанный dead code.

| Tier-C known gap | Что отсутствует в reference-BIN/profile |
|---|---|
| `OQ-DIAG-005` | Доказательство, что внутренние UART selectors являются полными публичными профилями Январь 7.2 и SMS_v3. |
| `OQ-DIAG-006` | Полная OpenJ7 RAM/OpenOLT транзакция; legacy `0x71` capture/helper path не эквивалентен read/write/commit/abort и atomic two-bank semantics. `SPEC-diagnostics-079` фиксирует внешний клиентский XOR и checksum только для одной source/document-confirmed RAM-mode пары; универсальный checksum для профилей/команд памяти, wire-поддержка ECU и атомарная транзакция остаются открытыми. |
| `OQ-FMT-008` | Host-side production A2L address/transport profile; в ECU BIN A2L generator отсутствует по границе продукта. |
| `OQ-RAM-003` | Интегрированный linker/high-water бюджет двух банков. |
| `OQ-RAM-004` | Atomic active-bank/generation transaction для OpenJ7. |
| `OQ-RAM-005` | WCET/реалтайм измерения интегрированного OpenJ7 target build. |
| `OQ-RAM-006` | Native OpenJ7 RAM read/write/commit/abort wire protocol. |

## Граница по исходникам: энергонезависимая история DTC

`SPEC-reset-033` задаёт точный формат только внутреннего списка: активный
статус определяется условием `(status AND 0xF0) != 0`; на запись идут два
байта кода из `CODE[0xCA07 + 2*i]` и `CODE[0xCA08 + 2*i]`, затем маска
статуса, а список завершается нулевым байтом. Максимум — 64 записи, 193 байта
в `XDATA[0xF400..0xF4C0]`; количество хранится в `IDATA[0x93]`. Это volatile
представление, не формат энергонезависимого журнала.

Pinned `j7es.asm`, `j7es_data_area.asm` and the DTC call paths contain no
writer that copies this list to EEPROM/flash and no startup reader that
restores it from such storage. The firmware contract is therefore limited to
volatile XDATA state and the documented software-reset retention/clear rules;
there is no firmware-level nonvolatile DTC-history algorithm to specify.
Whether a particular board retains external XDATA while powered down is a
board-memory property, not a persistence guarantee made by this firmware.
Neither the internal RAM list nor the separate client RAM-write protocol is
evidence of EEPROM/flash persistence. A C implementation must not promise
power-cycle DTC retention unless a separate product requirement adds such a
storage mechanism.

## Stage-3 acceptance ledger for the 34 non-observed B-OQs — 2026-11-10

Common disposition: **Status: Accepted for Stage 3. Verification: Stage 4
(Software Bench: OLT + Keil Emulator).** This is a verification plan, not a
test result; no Software Bench PASS is claimed. For the seven
MISSING/INCOMPLETE reference-profile items, Stage 4 verifies the supported
product/profile boundary. An absent J7ESA path cannot be turned into a PASS by
acceptance. Physical wiring, signal levels and actuator response belong to
Stage 5.

### 27 source-defined, stimulus-required contracts

| OQ | Required stimulus / evidence boundary | Status | Verification |
|---|---|---|---|
| `OQ-CRANK-002` | Crank edge and synchronized start/stop sequence | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-CRANK-006` | Crank stop/re-arm event | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-START-001` | Source-defined start-state transition | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-START-002` | Source-defined start-state follow-up transition | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-DIAG-003` | Short serial frame and inter-byte timeout | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-IDLE-001` | Stable RPM with load/temperature input | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-IDLE-002` | Changing load input during idle control | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-IDLE-003` | Changing temperature input during idle control | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-LAMBDA-001` | Valid narrowband feedback input | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-LAMBDA-004` | Valid wideband feedback input | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-LAMBDA-007` | Lambda delay-gate input/event | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-LAMBDA-008` | Explicit lambda-adaptation clear condition | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-LOAD-001` | Engine-synchronous RPM/load coordinates | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-LOAD-004` | Changing calibrated load coordinate | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-LOAD-006` | Changing sensor coordinate for map selection | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-LOAD-007` | Changing sensor coordinate for correction path | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-OUT-003` | ADC4 caller and resulting output request | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-OUT-005` | Active output slot / scheduled output event | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-OUT-007` | Firmware serial decode and status-byte merge | Closed by pinned-source analysis; external channel/DTC labels remain unnamed | Stage 4 software protocol traces; physical serial-pair / driver identification in Stage 5 |
| `OQ-PROT-002` | Knock sample/event input | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-PROT-003` | Crank-derived phase/RPM input | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-PROT-005` | Misfire event sequence | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-PROT-008` | Source-defined protection event/input | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-SENS-003` | ADC busy/conversion phase | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-SENS-004` | Accumulated sensor samples | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-SENS-007` | Knock/port-state sensor input | Accepted for Stage 3 | Stage 4 Software Bench |
| `OQ-SENS-008` | Sensor-port state and event input | Accepted for Stage 3 | Stage 4 Software Bench |

### 7 reference-profile gaps, not dead-code findings

| OQ | Missing contract / provenance boundary | Status | Verification |
|---|---|---|---|
| `OQ-DIAG-005` | Public Jan 7.2 and SMS_v3 wire-profile identity is not established by the reference image | Accepted for Stage 3 | Stage 4 software profile boundary; physical channel identity in Stage 5 |
| `OQ-DIAG-006` | Full OpenJ7 RAM/OpenOLT transaction is not a J7ESA reference path | Accepted for Stage 3 | Stage 4 Software Bench, only if target feature is implemented |
| `OQ-FMT-008` | Production A2L address/transport profile is host-side, not ECU firmware | Accepted for Stage 3 | Stage 4 software product boundary, not ECU behavior |
| `OQ-RAM-003` | Integrated OpenJ7 linker/high-water budget is absent from reference BIN | Accepted for Stage 3 | Stage 4 integrated target build |
| `OQ-RAM-004` | Atomic OpenJ7 active-bank/generation transaction has no J7ESA path | Accepted for Stage 3 | Stage 4 Software Bench, only if target feature is implemented |
| `OQ-RAM-005` | Integrated OpenJ7 target WCET is not measurable from reference BIN | Accepted for Stage 3 | Stage 4 target/emulator build |
| `OQ-RAM-006` | Native OpenJ7 RAM wire protocol is not a J7ESA command contract | Accepted for Stage 3 | Stage 4 Software Bench, only if target feature is implemented |

Count check: 27 stimulus-required IDs + 7 reference-profile gaps = 34 unique
IDs. Acceptance moves verification out of the Stage-2 specification gate; it
does not change the underlying contracts, assert execution in the default
profile, or record a Stage-4 result. Detailed source-first limits remain in
[`oq-source-first-closures-2026-11-03.md`](oq-source-first-closures-2026-11-03.md).

## Профили аппаратных вариантов Январь 7.2

- Board silk-screen/revision не является runtime-идентификатором и не нужен
  для выбора алгоритма. Требования пользователя зафиксированы в
  `board-profile-requirements.md`: 11183/«ЭБУ Калина» выбирает
  `CODE[0x5F00].2`; 21074 — без канала детонации и датчика фаз;
  21114/8 клапанов — два ключа зажигания.
- Это закрывает только неопределённость выбора варианта. Физические уровни,
  тайминги и нагрузочная проверка не объявляются доказанными.
- Для 11183 цифровое поведение флага подтверждено картой `.j7` и исходниками:
  reset-маска выходов, публикация состояния вентилятора/реле и выбор входов
  диагностики реле бензонасоса описаны в соответствующих контрактах. Открытого
  пробела спецификации по этому профилю нет; физическая проверка выходов
  относится к Stage 5.

## FF final batch и semantic linkage, 2026-11-03

- Из 33 исходно открытых eligible функций закрыты все 33: первая партия
  `17/17`, финальная `16/16`; остаток `0`, draft `0`, pending `0`.
- Итог `F=178/178`; `remaining-functions-roster.json` содержит IDs, модули,
  tiers и статусы каждой функции. Двадцать G2 exclusions остаются отдельным
  принятым объёмом и не входят в F.
- Normative semantic SPEC linkage вырос `182/198→198/198`; `OQ-LINK-001`
  закрыт по своему контракту. Guard `1→0`, completeness errors `0`.
- Source/listing/BIN address chain — `198/198`, byte-exact — `197/198`;
  `MOD00_FN0013` / `0x0013` (`LJMP` в source/listing, `RETI` в BIN) — известное
  profile/build расхождение, не часть linkage. Поведение reference BIN измерено;
  нормативный OpenJ7 выбор следует принятому пользователем приоритету J7ESA-source.
- Финальная партия: `433/433` seeded probes совпали; вместе с предыдущей
  партией `539/539`. Natural caller, wire и electrical-поведение не доказаны.
- CHM cohort вырос `145/195→156/211`: из 16 новых items 11 CHM-ready,
  5 branchless items не проходят критерий named branch; F и CHM denominators
  остаются независимыми.

## MOD06 — injection/ignition reviewed exit, 2026-11-03

- Roster CFG scope: `MOD00_FNDE9E` (A-core, locked), `MOD00_FNE778`
  (A-helper, reviewed), `MOD00_FNAEDB` (shared A-helper, reviewed); это
  `2 new + 1 shared`, pending CFG functions `0`.
- Решением пользователя от 2026-11-03 семь записей `SPEC-inj-001..004`,
  `SPEC-ign-001..002`, `SPEC-act-001` приняты как Tier B на этап 2. Это
  flow-level prose, а не семь CFG-функций; `F` от этого не меняется.
- Все три CFG-функции модуля имеют reviewed/locked контракты. Поэтому MOD06
  завершён как `REVIEWED`, не `LOCKED`; roster зафиксирован в
  `injection-ignition-roster.json`.
- Пять end-to-end acceptance rows в `injection-ignition/vectors.json` остаются
  unrun. Естественный порядок writers, compare-маршруты и связь расчётов с
  выходами не подтверждены. Целевой этап — 2; это не доказательство
  недостижимости и не hardware/safety/release approval.
- Смежные `OQ-CRANK-002/004/005` остаются самостоятельными пунктами и не
  закрываются этим узким решением по семи MOD06 flow headings.
- Сверка guard: ранее опубликованные 62 reset findings не совпали со свежим
  machine-readable snapshot. Перед этой итерацией guard содержал 42 reset
  completeness findings: 28 по четырём ROM-reader функциям и по 7 у
  `MOD00_FNAEB4`/`MOD00_FNB116`; все 42 были закрыты function-specific
  контрактами `SPEC-reset-050/051/065..068`. Natural-IRQ gap `OQ-RESET-018`
  дал 0 таких findings и остаётся отдельно принятым Tier B.
- Текущий reset остаток по completeness guard: 0. `OQ-RESET-018/019/020`
  остаются принятыми ограничениями документации, а не незакрытыми CFG
  completeness findings.

## Output/IO — старт roster и CFG batch, 2026-11-03

- `output-roster.json`: 19 A-core функций, split не нужен; 13 ранее полных,
  6 новых contracts закрыты (`SPEC-output-008..013`), pending CFG functions 0.
- `MOD00_FN47CE` закрыт ограниченным BIN-only контрактом `SPEC-output-013`:
  тело всё ещё отсутствует в source, listing не использован, provenance и
  назначение внешнего протокола остаются неизвестными; это больше не
  блокирует поведенческий CFG item (`OQ-OUT-010` resolved for Stage 1).
  `MOD00_FNE80F/FNE815` закрыты соответственно 4/4 state probes и branch-edge
  probes `2/2` и `6/6`; дополнительный `FNE815` vector проверяет старший бит
  старого `XDATA[0xF843]`. Шесть векторов `FN47CE` — 3 уникальных входа и
  3 повторных измерения; они не доказывают natural caller или pin level.
- CFG-подпакет output выходит как `reviewed` 19/19. Интеграционный модуль
  остаётся `draft`: function-items не закрывают
  heater/ADC4, pump, driver transaction и физические OQs `OQ-OUT-001..009`.

## Подтверждённые диапазоны CODE tables

- `tables.py`: 106 AUTO candidates; 15 extent/shape records подтверждены
  явными reader bounds/strides (15 total, 8 пересекаются по адресу с AUTO).
- Отдельный аудит классифицировал оставшиеся 98/98 как DB-backed CODE lookup
  bases (`MOVC` readers; каждый адрес есть в pinned ASEM `DB` definition); у
  0 подтверждены оси, 0 доказаны как код/ложный lookup. Полная форма и extent
  всё ещё не подтверждены; это не делает их калибровочными картами.
- Подробное обоснование: `table-confirmations.json`; список отражён в
  `_generated/tables.json`; классификация — в `table-heuristic-audit.md`.
  Физические единицы/назначения не выводятся из размера или соседства адресов.

## K-line diagnostics — CFG roster closed

- `can-kline-roster.json`: 33 новых A-core CFG-кандидата, все перечислены
  плоско; scope разбит на подпакеты 10/14/7/1/1. Эвиденс call-graph относит
  их к K-line diagnostic subtree / response consumers / command parser.
- CAN-specific CFG scope не найден в текущем pinned source/module assignment;
  EEPROM имеет только карту/заметку, без отдельного CFG subtree. Это не
  доказывает отсутствие функций на иных аппаратных профилях.
- K-line roster завершён: `33/33`, `0 pending`, `0 draft` (`SPEC-diagnostics-046..078`).
  Суммарно `224/224` изолированных измерений совпали: branch-edge и entry-seeded;
  natural caller reachability и внешний wire acceptance не заявлены.
- `MOD00_FNAD09` ссылается на `j7es_idling.asm`; его source→listing→BIN
  byte-chain полон. CAN и EEPROM остаются без отдельного CFG scope в текущем
  pinned profile audit; отсутствие отдельного subtree не доказывает отсутствия
  реализации на иных профилях.
- После K-line закрыт evidence-backed `shared-runtime` roster (`14/14`).
  Post-exit assignment reconciliation обнаружил два CFG-пропуска в output
  assignment: `MOD00_FN49D1/FN49DC`; follow-up roster теперь `2/2 closed`.
  `MOD00_FN49DC` описан как `SPEC-ff-49DC`; pinned CFG/ASEM выявили 9 условных
  branch-инструкций, измерено `18/18` taken/fallthrough исходов. Прежние 25
  были ambiguous physical source matches из crosswalk, а не CFG branch sites.

## G2 scope и расчёт F

- `g2-scope.json` содержит 20 IDs: 18 по `OQ-RESET-018`, `MOD00_FN061D` по
  `OQ-RESET-019`, `MOD00_FNDF24` по `OQ-RESET-019` и `OQ-RESET-020`. Причины
  по каждому ID находятся в `exclusion_basis_by_id`; полнота и включение в F
  выдаются по каждому ID в `completeness-active.json → g2_exclusion_audit`.
- Все 20 исключённых функций имеют полные spec-items по guard (`20/20`), но
  как принятые Tier-B исключения не входят ни в числитель, ни в знаменатель F.
  Поэтому `F = full A-core/A-helper outside G2 / 178`; `g2_excluded_full_*`
  остаётся отдельным аудиторским перечнем, а не вкладом в прогресс.
- Ранее публиковавшийся F включал эти 20 исключений. Для снимка перед текущим
  batch корректная база — `110/178`, не `130/178`; старое значение завышено на
  20. После закрытия K-line 20 функций корректный F стал `130/178`.
- F-цепочка: raw `33/198` (14:48) после смены только знаменателя стал
  `33/178`; точного снимка на 15:59 нет (ближайший 15:55 — `34/178`), как
  нет снимка на 19:10. Закрытия: `33→34` `MOD00_FNB4F6`, `34→35`
  `MOD00_FNB4C6`, `35→40` five items (`SPEC-auto-AF5B`, `SPEC-auto-AF8C`,
  `SPEC-auto-AFB6`, `SPEC-reset-054`, `SPEC-reset-055`), `40→47` seven reset
  (`SPEC-reset-046`, `SPEC-reset-047`, `SPEC-reset-048`, `SPEC-reset-049`,
  `SPEC-reset-062`, `SPEC-reset-063`, `SPEC-reset-064`), `47→50`
  `MOD00_FND49E`, `MOD00_FND5C6`, `MOD00_FND61E`, `50→54` `MOD00_FNE02F`,
  `MOD00_FNAF08`, `MOD00_FNAF1A`, `MOD00_FNB08E`, `54→59` `MOD00_FNB07B`,
  `MOD00_FNADD4`, `MOD00_FNAE05`, `MOD00_FNB00A`, `MOD00_FNB0AA`, затем
  `MOD00_FNE49B`, `MOD00_FNE164`, `MOD00_FNE2A5`; затем `62→70` закрыты
  `MOD00_FNE727`, `MOD00_FNC019`, `MOD00_FNB247`, `MOD00_FNC0EF`,
  `MOD00_FNC05C`, `MOD00_FNC069`, `MOD00_FNCC75`, `MOD00_FNC07E`;
  `70→78` закрыты `SPEC-diagnostics-017..024` (7 A-core, 1 A-helper), затем
  `78→86` закрыты `SPEC-diagnostics-025..032` (5 A-core, 3 A-helper), затем
  `86→99` закрыты `SPEC-diagnostics-033..045` (9 A-core, 4 A-helper);
  этот исторический ряд сохранён как журнал, а не как текущий F snapshot.
- Исторический операционный target был `169/178`; последняя задача пользователя
  задала `F=170+`. Точный порог 95% — `170/178`; фактический итог `178/178`.

Исторические guard baseline `130/156/212/170/71` не являются текущими.
После финальной очереди `spec_completeness_check.py` показывает `0` errors и
`198/198` module-linked функций; `OQ-LINK-001` закрыт. Текущий guard baseline
`0`; следующую дельту считать от нуля и отдельно фиксировать ожидаемое и
фактическое изменение при смене roster/F-правила.

F correction 2026-11-03: reported `130/178` перед пересчётом включал 20 полных
Tier-B G2 exclusions. Корректная база была `110/178`, затем `130` после
K-line, `144` после shared-runtime, `145` после `MOD00_FN49D1`, `162` после
17 закрытий и `178/178` после финальных 16. Semantic linkage `165→182→198/198`;
guard `1→0`; исходный хвост `33→16→0`, draft/pending `0`.

## FF batch, 2026-11-03

- Закрыты 17/17 выбранных функций как module SPEC items; 106/106 branch probes
  совпали. Полный roster из 33 baseline-open IDs хранится в
  `remaining-functions-roster.json`; после batch осталось 16 pending.
- CHM predicate не менялся. Поскольку baseline считает SPEC-ID, добавление
  17 новых items даёт `128/178→145/195`, а не `145/178`; cohort расширен,
  ready count вырос на те же 17. Не подменять этот per-item знаменатель
  знаменателем F.

## FF final batch, 2026-11-03

- Закрыты последние 16 eligible функций: 7 A-core и 9 A-helper. Изолированные
  branch/entry probes совпали `433/433`; все измерения seeded.
- `F=162→178/178`; module SPEC linkage `182→198/198`; completeness errors
  `0`, guard `1→0`. Полный roster теперь `33/33 closed`.
- CHM cohort `145/195→156/211`; 11 новых items готовы, 5 branchless items
  требуют доработки текста перед выпуском CHM.
- `MOD00_FNDDF4` закрыт locked item `SPEC-ff-DDF4`: `8/8` function-specific
  branch outcomes, `49/49` byte-exact instructions. Прежняя заметка `1/3`
  устарела; natural EX0 caller/consumer reachability не заявляется.

## Batch и crank-sync

- Batch означает CLOSED, не created. Crank items `MOD00_FND49E`,
  `MOD00_FND5C6`, `MOD00_FND61E` закрыты как sub-items `SPEC-crank-008`,
  `SPEC-crank-009`, `SPEC-crank-010`; 104 seeded probes (56+16, 12+4, 12+4),
  draft=0.
  `MOD00_FNB4F6` и `MOD00_FNB4C6` также закрыты.
- Три прежних XDATA mismatch относились только к `MOD00_FNB4C6`. Причиной
  оказался ошибочный stimulus `SYSCON=0x00`: он менял reset-конфигурацию памяти.
  При reset-default `SYSCON=0xA1` все три вектора совпали; `emu.py` и snapshot
  multi-page дорабатывать не требуется. Trace SHA и значения — в `vectors.json`.
- Crank candidate audit: 15 unclassified → 6 new-A-core
  (`MOD00_FN47CE`, `MOD00_FN49DC`, `MOD00_FNADAB`, `MOD00_FNB284`,
  `MOD00_FNE02F`, `MOD00_FNE2A5`), 0 A-helper и 9 reset overlap
  (`MOD00_FN061D`, `MOD00_FN08F1`, `MOD00_FNAAC9`, `MOD00_FNAD09`,
  `MOD00_FNB516`, `MOD00_FNB63A`, `MOD00_FNB9A7`, `MOD00_FNBFD6`,
  `MOD00_FNDD7B`). Timer subset=2, sensors subset=3. Direct roster: 10 confirmed,
  12 excluded; crank-specific total остаётся открытым из-за indirect/cross-module
  overlap, хотя глобальных UNASSIGNED functions теперь нет.
- Load-fuel package exit принят как `reviewed` для ядра из 16/16 известных
  CFG-функций. Неустановленный полный набор косвенных producers/consumers и
  точный module total перенесены в Tier B `OQ-LOAD-FUEL-001`; это не блокирует
  exit ядра. Обзорные `SPEC-load-001..005` остаются draft и этим решением не
  закрываются.
- Module assignment: предыдущие `150/198`, `48 UNASSIGNED`, `34 shared`;
  текущие `198/198`, `0 UNASSIGNED`, `49 shared`. Из разрешённых 48 IDs:
  32 diagnostics, 1 reset-and-startup, 15 shared. Воспроизводимое назначение
  call-graph зафиксировано в [`module-assignment-audit-2026-11-03.json`]
  (_generated/module-assignment-audit-2026-11-03.json) и применяется
  `module_assignment_gen.py`; прежние memberships сохраняются как baseline,
  чтобы общие текстовые упоминания не создавали новые ложные shared labels.

## Naming-pass и CHM-prep — 2026-11-03

- Naming audit v2: `97` предыдущих J7ESA exact alerts устранены: `0` lexical
  alerts, `0` M86A exact matches, `0` address aliases, `0` three-token overlaps.
  Нейтральными ID/описаниями заменены 76 уникальных source labels (302
  вхождения в 8 SPEC-файлах); полный crosswalk —
  [`naming-aliases-2026-11-03.json`](_generated/naming-aliases-2026-11-03.json).
  Исторические 812 alert rows получены несопоставимыми правилами.
- Актуальный naming audit:
  [`naming-audit-current.json`](_generated/naming-audit-current.json).
  239 повторно используемых MOD-ID между SPEC — общие CFG-ссылки, не
  совпадения с reference symbols и не повторные определения.
- CHM-ready baseline пересчитан по полному ID cohort: прежние сохранённые
  `100/143` были недосчитаны на один ready item (`101/143` при повторном
  применении predicate). Добавлены 20 K-line, 14 shared-runtime и один
  output-followup item: итог `128/178`; 27 новых проходят критерий, 8
  branchless items остаются только в знаменателе.

## Diagnostics — выход CFG-пакета, 2026-11-03

Базовый diagnostics roster остаётся `38/38` reviewed; с K-line subtree общий
roster `71/71`, из них `0 pending`.
`SPEC-diagnostics-033..045` закрыли 9 A-core и 4 A-helper; `SPEC-diagnostics-046..058`
закрыли ещё 13 A-core items. В тех двух batches связано `328` measured
entry-seeded reference-BIN records: `325` branch probes покрывают все `322`
taken/fallthrough outcomes; `3` probes дополняют branch stimuli, ещё `3`
function-checkpoint probes относятся к branchless `MOD00_FNB255`. В новом
K-line batch `106/106` probes совпали; все 20 новых имеют точную source→listing→BIN
цепочку. Natural caller reachability, внешний wire-протокол,
электрические уровни и полное acceptance диагностики этим не заявляются;
они остаются границей следующих этапов, а не незакрытым CFG Tier-A контрактом.

## Injection-ignition — CFG batch, 2026-11-03

Roster: `3/3` CFG-функции имеют отдельный рассмотренный контракт: две новые
для модуля (`SPEC-ign-003/004`) и одна общая (`SPEC-ign-005`); split не нужен.
Для общей `MOD00_FNAEDB` существует ровно один canonical SPEC item, переиспользуемый
в reset, timer, sensors, crank-sync, output-drivers и injection-ignition.
Первый batch закрыл `MOD00_FNDE9E` (A-core) и `MOD00_FNE778` (A-helper), второй —
общую `MOD00_FNAEDB` (A-helper). Шесть её branch-edge probes совпали `6/6`,
общий итог injection-ignition — `20/20` локальных branch outcomes совпали.
Проверки seeded и подтверждают next-PC, не значения полного результата.
Естественные caller paths, физическая шкала и связный цикл управления остаются
открыты; поэтому модуль остаётся `in_progress`, несмотря на закрытый CFG roster.

## Другие известные пробелы

- `OQ-SENSORS-001`: function-level Tier-A contract закрыт как
  `SPEC-ff-DDF4` (`8/8` branch outcomes, `49/49` byte-exact). По прямому
  указанию пользователя пакет sensors отмечен `reviewed`; natural EX0 caller
  path и end-to-end consumer остаются интеграционным риском Stage 2.
- `OQ-LINK-001` закрыт по semantic SPEC links `198/198`; byte-exact `197/198`
  и причина source/BIN profile difference `0x0013` остаются в Tier-C provenance.
