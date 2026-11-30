# MOD10: ресурсы ограничений и защит

MOD10 IDs — временные имена OpenJ7. Источниковые aliases оставлены в
`SOURCE-CENSUS.md`; физические единицы назначаются только при наличии
калибровки и измеренного входа/выхода.

## Runtime-состояние и интерфейсы

| ID | Адрес/представление | Доступ | Контракт | Роль / граница |
|---|---|---|---|---|
| MOD10_VAR01 | `CODE[0x5F00].7` | R | protect-001 | Выбор ветви HIP9011/ADC или внешнего счётчика |
| MOD10_VAR02 | `P1.7`, `P1.1`, `P1.0`, `P3.4/T0`, ADC7 | R/W | protect-001 | Источниковые интерфейсы двух acquisition-путей; установленный board profile неизвестен |
| MOD10_VAR03 | per-channel noise words `XDATA[0xF966..0xF96D]` | R/W | protect-001 | Четыре two-byte filtered values; физический масштаб неизвестен |
| MOD10_VAR04 | `XDATA[0xF980]`, `[0xF985]` | R/W | protect-001 | Aggregate low-noise monitor и persistence counter |
| MOD10_VAR05 | `XDATA[0xF93C]`, `XDATA[0xF9F9..0xF9FC]` | R/W | protect-001 | Сигнальный/event staging; корректный физический индекс требует доказательства |
| MOD10_VAR06 | `XDATA[0xF8C6..0xF8CD]` | R/W | protect-001, misfire-001 | Per-channel/lane accumulator pairs; lane≠cylinder без измеренной mapping |
| MOD10_VAR07 | `XDATA[0xF8CE]`, `XDATA[0xF8CF]` | R/W | misfire-001 | Normalized increment and lane gate mask |
| MOD10_VAR08 | `XDATA[0xFAA1]`, `XDATA[0xFA82]` | R/W | protect-001, misfire-001 | Internal noise/detector state bits; physical DTC meaning not assigned |
| MOD10_VAR09 | `XDATA[0xF9A6]` | R/W | cut-001, lc-001 | Primary global threshold byte |
| MOD10_VAR10 | `XDATA[0xF9B7]` | R/W | cut-001, lc-001 | Secondary threshold candidate, source-capped by primary |
| MOD10_VAR11 | `direct[0x55]` | R | cut-001, lc-001 | Compared byte; physical RPM/speed identity and scale open |
| MOD10_VAR12 | `XDATA[0xF8AE]` | R/W | lc-001 | Index/threshold gate input, physical meaning not qualified |
| MOD10_VAR13 | `XDATA[0xF832]` | R | lc-001 | Selects CODE vs XDATA candidate-table path in J7ESA source |
| MOD10_VAR14 | `XDATA[0xF897]`, `XDATA[0xFA9B].0` | R/W | cut-001 | Optional guard input and common internal cut-state bit |
| MOD10_VAR15 | `XDATA[0xF987..0xF988]`, `XDATA[0xFF51..0xFF52]` | W | cut-001 | Duration pairs zeroed on the source-visible shared cut route; physical outputs unverified |
| MOD10_VAR16 | OpenJ7 over-rev scope setting | R | cut-scope-001 | Independent global/per-cylinder choice; default global |
| MOD10_VAR17 | OpenJ7 Launch Control scope setting | R | cut-scope-001 | Independent global/per-cylinder choice; default global |
| MOD10_VAR18 | phase-valid and channel→output map validity | R | cut-scope-001 | Per-cylinder execution is prohibited when false/stale |
| MOD10_VAR19 | independent over-rev and LC active requests | R/W | lc-001, cut-scope-001 | Separate owners; output arbitration is their union |
| MOD10_VAR20 | `XDATA[0xF93D]` | R/W | misfire-001 | Seven stability bits and detector inhibit bit 7 |
| MOD10_VAR21 | `XDATA[0xFA75]` | R/W | misfire-001 | Saturating stable-eligibility counter |
| MOD10_VAR22 | `XDATA[0xFAA0]` | R/W | misfire-001 | Six sampling bits and aggregate-all-valid marker |
| MOD10_VAR23 | `XDATA[0xFA81]`, `[0xFA0B]`, `[0xFA1F]` | R | misfire-001 | Three-way source gate for lane-event accumulation |
| MOD10_VAR24 | `IDATA[0x43]` | R | misfire-001 | Four-value lane selector; not physical cylinder identity |
| MOD10_VAR25 | `XDATA[0xFA78]` | R/W | misfire-001 | Batch counter with wrap-triggered aggregation |
| MOD10_VAR26 | `XDATA[0xFA83..0xFA84]` | R/W | misfire-001 | Saturating global raw aggregate |
| MOD10_VAR27 | `XDATA[0xFA85..0xFA86]` | R/W | misfire-001 | Separately truncated quarter aggregate |
| MOD10_VAR28 | `XDATA[0xFA87..0xFA8A]` | R/W | misfire-001 | Four saturating persistence counters |
| MOD10_VAR29 | `IDATA[0x7C]` | R/W | misfire-001, 002 | Packed status result consumed by event suppression/publication path |
| MOD10_VAR30 | `XDATA[0xF54E..0xF551]`, `[0xF58E..0xF591]` | R/W | misfire-002 | Candidate generic J7ESA status/timer slots; natural producer and pairing open |
| MOD10_VAR31 | `XDATA[0xF9C9]` | R/W | misfire-002 | Generic expiry-sweep guard; not a detector-enable proof |
| MOD10_VAR32 | `XDATA[0xF8AE]`, `IDATA[0x2B].3`, `IDATA[0x4A]` | R/W | cut-001, lc-001 | Shared/candidate state in legacy threshold producer; not an LC-owned state record |
| MOD10_VAR33 | `XDATA[0xFE00..0xFEFF]` | R/W | lc-001 | Candidate lookup page selected by the legacy page selector; distinct from OpenJ7 scope setting |
| MOD10_VAR34 | `XDATA[0xF878]`, `IDATA[0x49]`, bit address `0x70` | R/W | cut-001 | Internal cutoff helper state; output/pin meaning not established |
| MOD10_VAR35 | selector-to-lane result and compare-event mask | R/W | misfire-001 | Software event interface; lane or slot cannot be named cylinder absent map evidence |
| MOD10_VAR36 | reset/startup safety state | R/W | protect-001, cut-scope-001, misfire-001 | Must not retain active suppress request across reset without explicit validation |

## Calibration tables and constants

| ID | Address | Representation | Contract | Open boundary |
|---|---|---|---|---|
| MOD10_TBL01 | `CODE[0x5F00]` | feature and acquisition selectors | protect-001 | Active profile / installed front end |
| MOD10_TBL02 | `CODE[0x5F9C]`, `CODE[0x5F9D]`, `CODE[0x5F9E]`, `CODE[0x5F9F]` | HIP9011 setup bytes: filter start index, attenuator switching point, integrator time constant, and test/channel-select control | protect-001 | `0x5F9C` has the exact `.j7` label «Начальный номер точки настройки фильтра». J7ESA data-area comments name the other bytes «Начальная точка переключения аттенюатора», «Начальная постоянная времени интегратора», and `Test/Channel Select Control`; these are source-derived descriptions, not `.j7` calibration names. The contract specifies byte selection and transfer, not hardware transfer curves. |
| MOD10_TBL03 | `CODE[0x77EF + direct[0x58]]` | low-noise threshold | protect-001 | Units / direct-byte producer |
| MOD10_TBL04 | `CODE[0x60B4]` | fixed correction ceiling candidate | protect-001 | Active profile and angle scale |
| MOD10_TBL05 | `CODE[0x71E8 + RPM_index]` | RPM-indexed correction ceiling | protect-001 | RPM scale and output effect |
| MOD10_TBL06 | `CODE[0x5F70]` and noise calibration set | caller/zone thresholds | protect-001 | Natural call cadence and sensor/noise units |
| MOD10_TBL07 | `CODE[0x605C]` | initial global cut threshold | cut-001, lc-001 | Active calibration and physical axis |
| MOD10_TBL08 | `CODE[0x5F8C]` | optional secondary guard | cut-001 | Selector/units and natural activation |
| MOD10_TBL09 | `CODE[0x6075]` | candidate-index lower gate | lc-001 | Physical input scale |
| MOD10_TBL10 | `CODE[0x7AA7..0x7AAC]` / page `0xFE00` | bounded secondary candidates | lc-001 | Map identity and natural profile |
| MOD10_TBL11 | `CODE[0x5FD2]`, `[0x5FD3]` | detector RPM window | misfire-001 | Engine profile and equality vectors |
| MOD10_TBL12 | `CODE[0x5FD5]`, `[0x5FD6]` | RPM/load stability limits | misfire-001 | Input scales and equality vectors |
| MOD10_TBL13 | `CODE[0x9BA7 + RPM_index]` | normalizing divisor/threshold input | misfire-001 | Complete fixed-point scale |
| MOD10_TBL14 | `CODE[0x5FD7]`, `[0x5FDB]` | startup/stability counters | misfire-001 | Counter cadence and strict boundary |
| MOD10_TBL15 | `CODE[0x5F94]`, `[0x5F95]` | coolant sample predicates | misfire-001 | Physical coolant scale |
| MOD10_TBL16 | `CODE[0x5FFC]` | load sample predicate | misfire-001 | Physical filling scale |
| MOD10_TBL17 | `CODE[0x9BC7]` | RPM/filling irregularity increment surface | misfire-001 | Numeric calibration map and units |
| MOD10_TBL18 | `CODE[0x5FDC..0x5FDD]` | global irregularity threshold | misfire-001 | Strict/inclusive comparison vectors |
| MOD10_TBL19 | `CODE[0x5FDE..0x5FDF]` | channel irregularity threshold | misfire-001 | Strict/inclusive comparison vectors |
| MOD10_TBL20 | `CODE[0x5F16]` | bounded source-path fuel correction lookup | cut-001 | Physical meaning and whether active |
| MOD10_TBL21 | `CODE[0x5FB2]` | periodic event-mask contribution | misfire-002 | Natural producer/relevance to candidate slots |
| MOD10_TBL22 | `CODE[0xCA87 + slot]` | generic indexed event status transform | misfire-002 | Slot semantics and detector ownership |
| MOD10_TBL23 | `CODE[0x5EE0..0x5EE7]` | eight one-bit event-mask values `01,02,04,08,10,20,40,80` | protect-001 | Valid selector range and physical lane mapping remain unqualified |

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| table candidate | `AUTO_CODE_5EE0 0x5EE0` | code-lookup | MOD00_FN08F1, MOD00_FNB516, MOD00_FNB63A | `SPEC-protect-001` | size=25; shape=unknown; candidate extent only; CFG owner verified at 3 access sites |
| table candidate | `AUTO_CODE_5F16 0x5F16` | code-lookup | MOD00_FN08F1 | `SPEC-cut-001` | size=545; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
