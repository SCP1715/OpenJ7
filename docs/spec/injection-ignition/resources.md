# Ресурсы MOD06 — впрыск и зажигание

Это адресный инвентарь исходникового контракта. `R/W` означает доступ из
связанных вычислительных путей, но не единственного владельца. Нулевые и
другие writers перечисляются отдельно по мере закрытия полного census.

## Состояния

| ID | Ресурс | Доступ | Контракт | Нормализованная роль |
|---|---|---|---|---|
| `MOD06_VAR01` | `XDATA[0xF837..0xF838]` | RW | `SPEC-inj-001` | Пара-кандидат до таблицового коэффициента |
| `MOD06_VAR02` | `XDATA[0xF89B..0xF89C]` | R | `SPEC-inj-001` | Нижняя граница кандидата на раннем этапе |
| `MOD06_VAR03` | `XDATA[0xF97B..0xF97C]` | R | `SPEC-inj-001` | Первая добавляемая transient-пара |
| `MOD06_VAR04` | `XDATA[0xF981..0xF982]` | R | `SPEC-inj-001` | Вторая добавляемая transient-пара |
| `MOD06_VAR05` | `XDATA[0xF98D..0xF98E]` | R | `SPEC-inj-001` | Вычитаемая пара; underflow floors candidate to zero |
| `MOD06_VAR06` | `XDATA[0xFF51..0xFF52]` | RW | `SPEC-inj-001`, `002` | Raw pair after static multiplier; later consumed by correction |
| `MOD06_VAR07` | `XDATA[0xF987..0xF988]` | RW | `SPEC-inj-002` | Pair after the selected discharge-point coefficient |
| `MOD06_VAR08` | `XDATA[0xF841..0xF842]` | RW | `SPEC-inj-002`, `003` | Final two-byte candidate before compare conversion |
| `MOD06_VAR09` | `IDATA[0x2A].0` | R/W | `SPEC-inj-001`, `003`, `004` | Selector/mode bit reused by separate local branches |
| `MOD06_VAR10` | direct byte `0x41` | R | `SPEC-inj-003` | Route-table index with bit 2 replaced from mode state |
| `MOD06_VAR11` | `IDATA[0x7C]` | R | `SPEC-inj-003`, `004` | Channel inhibit bits; preload differs by route (full byte in `A558` route, masked bit/nibble in other paths) |
| `MOD06_VAR12` | `XDATA[0xF993..0xF994]` | RW | `SPEC-inj-004` | Separate selective-pair route state/output |
| `MOD06_VAR13` | `IDATA[0x4F]` | R | `SPEC-inj-001` | Raw initial-idle correction lookup result; units unknown |
| `MOD06_VAR14` | `IDATA[0x6F]` | R | `SPEC-inj-001` | First byte correction operand in running chain |
| `MOD06_VAR15` | `IDATA[0x50]` | R | `SPEC-reset-017`, `026`; `SPEC-inj-002`, `004` | Reset seed and mainline voltage-map candidate; zero-extended addend applied at distinct output stages; physical unit unproven |
| `MOD06_VAR16` | `XDATA[0xF84D]` | RW | `SPEC-ign-002` | Selected raw dwell-map result |
| `MOD06_VAR17` | `IDATA[0x10..0x17]` | RW | `SPEC-ign-002` | Four event index/fraction pairs consumed by MOD04 |
| `MOD06_VAR18` | `XDATA[0xFAB1..0xFAB3]` | RW | `SPEC-inj-002` | Intermediate lookup result/coordinate/coefficient |
| `MOD06_VAR19` | `XDATA[0xF83B..0xF83C]` | RW | `SPEC-inj-001` | Branch-specific intermediate pair |
| `MOD06_VAR20` | `XDATA[0xF839..0xF83A]` | RW | `SPEC-inj-001` | Alternate branch-specific intermediate pair |
| `MOD06_VAR21` | direct bit `0x27.0` | R | `SPEC-inj-001` | Selects `FAA3/FAA4` source and branch-local arithmetic path |
| `MOD06_VAR22` | `IDATA[0x80..0x8F]` | RW | `SPEC-ign-002` | Four raw event index/fraction records before MOD04 slot publication |
| `MOD06_VAR23` | `XDATA[0xF978]` | R | `SPEC-ign-002` | Voltage candidate used as the second dwell-map coordinate |
| `MOD06_VAR24` | `IDATA[0x44..0x45]` | W | `SPEC-ign-002` | Pair result of `floor(21*t/2)` |
| `MOD06_VAR25` | `XDATA[0xFF58..0xFF59]` | W | `SPEC-ign-002` | Mirror publication of the dwell-derived pair |
| `MOD06_VAR26` | `XDATA[0xF94A..0xF94B]` or `XDATA[0xFF49..0xFF4A]` | R | `SPEC-ign-002` | Correction pair selected by direct bit `0x2A.3` |
| `MOD06_VAR27` | direct byte `0x62` | R/W | `SPEC-ign-001`, `002` | Idle correction publication and event-correction addend |
| `MOD06_VAR28` | direct byte `0x54` | R | `SPEC-ign-002` | Input to high-byte multiply correction stage |
| `MOD06_VAR29` | direct bit `0x2A.3` | R | `SPEC-ign-002` | Selects one of two correction-state pairs |
| `MOD06_VAR30` | `CODE[0x5F01].1` | R | `SPEC-ign-001` | Selects normal pressure versus throttle map |
| `MOD06_VAR31` | `CODE[0x5F00].1` | R | `SPEC-ign-002` | Selects standard versus paired dwell map |
| `MOD06_VAR32` | direct bit `0x59` | R | `SPEC-ign-001` | Suppresses the emergency-map lookup when set |
| `MOD06_VAR33` | direct bit `0x7A.2` | R | `SPEC-ign-001` | Gates normal/emergency map paths and idle-correction callers |
| `MOD06_VAR34` | `XDATA[0xFF47]` | RW | `SPEC-inj-004` | Reset seed from `CODE[0x6061]` plus a later update gated by direct bit `0x7A.1` |

## Калибровочные таблицы и константы

| ID | Адрес / объект | Форма, если установлена | Назначение в локальном контракте |
|---|---|---|---|
| `MOD06_TBL01` | `CODE[0x5F24..0x5F25]` | 16-bit little-endian scalar | Static-production fixed-point multiplier |
| `MOD06_TBL02` | `CODE[0x5FA8..0x5FA9]` | 16-bit little-endian scalar | Minimum candidate pair |
| `MOD06_TBL03` | `CODE[0xA071..0xA170]` | RPM × load; 16×16 byte surface | `.j7` name: «Расчётное разряжение в ресивере»; result is stored at `FAB1`, reduced and stored at `FAB2`; neither stored value is reloaded by the following `A051` reader |
| `MOD06_TBL04` | `CODE[0xA051..0xA070]` | 32-byte 1D curve | The j7 dictionary names it «Коэффициент коррекции времени впрыска», 32 points over a pressure-point axis 0…255; source reader instead consumes low-nibble RPM residue left by `GET_3D_VALUE` and interpolates only entries 0–1. Intended vs implemented coordinate remains a source/calibration discrepancy. |
| `MOD06_TBL05` | `CODE[0x60D9]` | Byte scalar | Conditional pairwise-mode addend |
| `MOD06_TBL06` | `CODE[0xA558..0xA55F]` | 8 bytes | Four-channel route masks, mode bit substituted at index bit 2 |
| `MOD06_TBL07` | `CODE[0x7CD7]` | Byte array | Initial-four-cycle load-indexed additive lookup |
| `MOD06_TBL08` | `CODE[0x8E2A]` | 16×16 byte surface by descriptor | Initial-idle correction lookup; raw result only |
| `MOD06_TBL09` | `CODE[0x6AC8]` | 16×16 byte surface | Normal ignition map candidate, RPM × pressure |
| `MOD06_TBL10` | `CODE[0x6DC8]` | 16×16 byte surface | Normal ignition map candidate, RPM × throttle |
| `MOD06_TBL11` | `CODE[0x7877]` | 16×16 byte surface | Emergency ignition map candidate, RPM × fill |
| `MOD06_TBL12` | `CODE[0x8B00]` | Descriptor-backed surface | Standard dwell candidate, RPM × supply voltage |
| `MOD06_TBL13` | `CODE[0x9194]` | Descriptor-backed surface | Pairwise dwell candidate, RPM × supply voltage |
| `MOD06_TBL14` | `CODE[0x71A0]` | Byte array | Start-angle lookup candidate, not a full running spark contract |
| `MOD06_TBL15` | `CODE[0x6061]` | Byte scalar | Start injection-phase candidate |
| `MOD06_TBL16` | `CODE[0x605D]` | Byte scalar | Coefficient in event-correction intermediate |
| `MOD06_TBL17` | `CODE[0x5ED0..0x5EDB]` | 12-byte Timer-2 angle-to-tick coefficient table (source data-area comment); event lookup indices delta=(r-F801) mod 12 and r, both 0..11 | Both lookup results are stored in the raw event record; physical timebase and final cylinder/coil attribution remain separate from this digital table contract |

Dimensions and transforms marked pending must be resolved against the pinned
`.j7` metadata, BIN extents, and source call sites before any editor or A2L
profile assigns engineering units. None of these mappings identifies physical
injector/coil channels without independent board evidence.

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
