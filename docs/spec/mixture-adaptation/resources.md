# MOD09: адресные ресурсы смеси и адаптации

Идентификаторы внутренние и временные. Исходные aliases оставлены только в
исследовательском `SOURCE-CENSUS.md`; адресная таблица не назначает
физические единицы без измерения.

## Runtime-состояние

| ID | Адрес/представление | Доступ | Контракт | Роль / неизвестное |
|---|---|---|---|---|
| MOD09_VAR01 | `CODE[0x5F00].3` | R | mixture-001, 003 | Включает wideband acquisition branch |
| MOD09_VAR02 | `CODE[0x5F03].0` | R | mixture-001 | Выбирает ADC request `0x56`/`0x52` |
| MOD09_VAR03 | `CODE[0x5F01].3/.4/.5` | R | mixture-002, 003; adaptation-001, 002 | Ветвление и inhibit/update predicates; значение полного профиля не следует из одного бита |
| MOD09_VAR04 | `XDATA[0xF807]` | R | mixture-002 | Caller threshold input, engineering units unknown |
| MOD09_VAR05 | `XDATA[0xF810].0/.7` | R | mixture-002 | Разрешение caller и дополнительный overflow route |
| MOD09_VAR06 | `XDATA[0xF9C2].7` | R | mixture-002, 003 | Общий state/fault blocker; producer/meaning not closed |
| MOD09_VAR07 | `IDATA[0x23..0x25]` selected bits | R | mixture-002, 003 | Контракт перечисляет только проверяемые blockers; диагностическое имя не присвоено |
| MOD09_VAR08 | `IDATA[0x29].7` | R | mixture-002 | Caller gate; source-visible meaning only |
| MOD09_VAR09 | `IDATA[0x2B].1/.2/.4/.7` | R/W | mixture-002, 003 | Режимные, initialized и inhibit states; сохранять раздельные роли битов |
| MOD09_VAR10 | `IDATA[0x2C].6/.7` | R/W | mixture-002, 003 | Внутренние направления и подрежимы; physical sign meaning not measured |
| MOD09_VAR11 | `XDATA[0xF85B]` | R/W | mixture-002, 003 | Cycle delay |
| MOD09_VAR12 | `XDATA[0xF85C..0xF85D]` | R/W | mixture-002, 003 | Сохранённые координаты режима |
| MOD09_VAR13 | `XDATA[0xF85E]` | R/W | mixture-002, 003 | Saturating stability counter |
| MOD09_VAR14 | `XDATA[0xF85F]` | R/W | mixture-002, 003 | Signed wideband correction/work accumulator |
| MOD09_VAR15 | `XDATA[0xF860]` | R/W | mixture-002, 003 | Post-cut delay |
| MOD09_VAR16 | `XDATA[0xF883]` | R/W | mixture-003 | Wideband query-delay counter |
| MOD09_VAR17 | `XDATA[0xF885]` | R/W | mixture-002, 003 | Extra-fuel delay |
| MOD09_VAR18 | `XDATA[0xFF40]` | W/R | mixture-001, 003 | Code-table output and correction input; physical scale unknown |
| MOD09_VAR19 | `XDATA[0xFD00..0xFDFF]` | R/W | adaptation-001..003 | 256-byte learned surface, not the capture page |
| MOD09_VAR20 | `XDATA[0xF889]`, `[0xF88C]`, `[0xF88E]` | R/W | mixture-002, 003; adaptation-002 | Secondary writer index, value and published index; update precedence open |
| MOD09_VAR21 | `IDATA[0x6E]` | R/W | mixture-002, 003; adaptation-001, 002 | NB/WB state-machine branches are mutually exclusive by `CODE[0x5F01].3`; in NB mode the temperature step clamps locally to ±0x50, then a separately gated indexed writer may add a modulo-256 cell delta without that clamp, so the NB lifetime range remains open |
| MOD09_VAR22 | `IDATA[0x6F]` | W/R | adaptation-001 | Published byte correction consumed by fuel-duration paths |
| MOD09_VAR23 | `IDATA[0x6A]` | R | mixture-002; adaptation-002 | Current packed-cell index |
| MOD09_VAR24 | `IDATA[0x57]`, `IDATA[0x52]` | R | adaptation-001 | First coordinate and throttle-lookup index; physical calibration remains open |
| MOD09_VAR25 | `IDATA[0x70]` | R/W | mixture-002 | State/cycle phase byte; both source conditions and runtime progression need BIN qualification |
| MOD09_VAR26 | `IDATA[0x26].6` | R/W | mixture-003 | Wideband update request; natural producer/cadence open |
| MOD09_VAR27 | `XDATA[0xF97B..0xF97C]`, `0xF98D..0xF98E`, `0xF981..0xF982` | R | mixture-003 | Fuel-correction pairs gating independent delays |
| MOD09_VAR28 | `XDATA[0xFA9B].0` | R | mixture-003 | Selects reload or countdown branch |
| MOD09_VAR29 | `XDATA[0xF89A]` | R | adaptation-001 | Alternate first coordinate when selected by configuration |
| MOD09_VAR30 | MOD03 converted coolant-temperature result | R | mixture-001..003 | Cross-path input; exact runtime mapping/profile remains a MOD03 evidence question |

## Calibration tables and surfaces

| ID | Address | Representation | Contract | Open boundary |
|---|---|---|---|---|
| MOD09_TBL01 | `CODE[0x63D3 + runtime_index]` | runtime-zone bits / threshold | mixture-002 | Index producers and BIN contents |
| MOD09_TBL02 | `CODE[0x60A6]` | stability delta threshold | mixture-002 | Physical operating-point scale |
| MOD09_TBL03 | `CODE[0x60A7]` | secondary-writer gradient | adaptation-002 | Product scaling and natural update cadence |
| MOD09_TBL04 | `CODE[0x60A8]` | first-centering delay | mixture-002 | Timebase and branch activation |
| MOD09_TBL05 | `CODE[0x5FEF]`, `CODE[0x5FF0]` | centering-delay variants | mixture-002 | Mode selection and units |
| MOD09_TBL06 | `CODE[0x87BD + temperature_index]` | signed step by temperature | mixture-002 | Temperature scale/profile |
| MOD09_TBL07 | `CODE[0x8696 + runtime_index]` | transition step | mixture-002 | Caller and physical units |
| MOD09_TBL08 | `CODE[0x890B]`, `CODE[0x880B]` | directional delay arrays | mixture-002 | State meanings / time scale |
| MOD09_TBL09 | `CODE[0x5F96]` | lower enable-temperature bound | mixture-002, 003 | Calibrated temperature representation |
| MOD09_TBL10 | `CODE[0x5FA5]` | upper wideband bound | mixture-003 | Calibrated temperature representation |
| MOD09_TBL11 | `CODE[0x5F6A]` | stable-count threshold | mixture-002, 003 | Natural counter cadence |
| MOD09_TBL12 | `CODE[0x5F97]`, `CODE[0x5F98]` | independent delay reloads | mixture-003 | Wall-clock period |
| MOD09_TBL13 | `CODE[0x5F9A]` | no-sensitivity threshold | mixture-003 | Meaning of correction magnitude |
| MOD09_TBL14 | `CODE[0x5F9B]` | query-window reload | mixture-003 | Effective period |
| MOD09_TBL15 | `CODE[0x60A9]`, `CODE[0x60AB]` | delayed-update selections | mixture-003 | Branch/unit qualification |
| MOD09_TBL16 | `CODE[0x62AC..0x63AB]` | 256-byte ADC-result lookup | mixture-001 | Physical input and engineering units |
| MOD09_TBL17 | `CODE[0x7208..]` | ADC-code to throttle-coordinate map | adaptation-001 | Runtime endpoint/physical axis |
| MOD09_TBL18 | `CODE[0x607D]` | warm-engine temperature threshold | mixture-001 | Active calibration profile |
| MOD09_TBL19 | `CODE[0x6A53]` | base mixture target vs temperature | mixture-001 | Scale/units and full caller coverage |
| MOD09_TBL20 | `CODE[0x6A7A]` | target correction surface | mixture-001 | Exact profile and interpolation units |
| MOD09_TBL21 | `CODE[0x782F]` | temperature-dependent target limit | mixture-001 | Equality and active branch qualification |
| MOD09_TBL22 | `CODE[0x60D2]` | target lower-bound table | mixture-001 | Caller, range and units |

## Аппаратные и внешние интерфейсы

| Интерфейс | Адрес/сигнал | Что установлено | Что не установлено |
|---|---|---|---|
| Wideband request | `READ_ADC` request `0x56`/`0x52` | Selector выбирается битом конфигурации, ответ индексирует `MOD09_TBL16` | Connector pin, fitted sensor, voltage transfer, AFR units |
| Narrowband state | bytes `IDATA[0x60..0x61]` | Source-visible byte-domain target / retained compare | Physical switching point, exhaust delay, sensor wiring |
| Learned surface | `XDATA[0xFD00..0xFDFF]` | Read/write page, reset-to-`0x80` helper | Persistence technology, arbitration and lifetime |
| Capture overlay | `XDATA[0xFE00..]` and selector in MOD07 | Separate RAM-calibration mechanism | It is not the MOD09 learned surface |

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
