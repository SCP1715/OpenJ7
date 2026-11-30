# Ресурсы MOD05: наполнение и запрос топлива

Это реестр наблюдаемых адресов и аппаратных средств закреплённого J7ESA
снимка. Внутренние MOD05-идентификаторы — нейтральные ссылки; смысл из
исходных имён переменных в них не переносится. Типы R/W/RW относятся к
рассматриваемому контракту, а не к полному проекту.

## CODE / таблицы

| MOD05 resource | Диапазон | Доступ | Владельцы | Размер/форма и ограничение |
|---|---|---:|---|---|
| `MOD05_TBL01` | CODE `0x75EF..0x76EE`; RAM overlay XDATA `0xFE00..0xFEFF` | R | `SPEC-load-001/002` | «БЦН по дросселю»: 16×16, 1 byte/cell; source reader indexes RPM and the throttle coordinate produced by `MOD05_TBL06`; RAM overlay selected only when `XDATA[0xF832] == 3` |
| `MOD05_TBL02` | CODE `0x76EF..0x77EE` | R | `SPEC-load-002/003/017` | «Аддитивная коррекция ЦН по шагам РХХ (без ДМРВ)»: 16×16, 1 byte/cell; source readers use the additive-surface coordinate and quantized throttle coordinate |
| `MOD05_TBL03` | CODE `0x99A7..0x9AA6` | R | `SPEC-load-001/013` | 16×16, 1 byte/cell; RPM × pressure; выдаёт byte результата; reader дополнительно измерен на exact/x-only/y-only/mixed точках |
| `MOD05_TBL04` | CODE `0x7CF7..0x7EF6` | R | `SPEC-load-003/011/017` | 32×16 direct ROM reader; 512 bytes, row stride 32; caller supplies RPM × throttle-derived byte coordinates |
| `MOD05_TBL05` | CODE `0x9294..0x9693` | R | `SPEC-load-003/012/017` | 32×32 direct ROM reader; 1024 bytes; reference BIN extent is all `0x80`; caller supplies RPM × pressure byte coordinates |
| `MOD05_TBL06` | CODE `0x7208..0x7307` | R | `SPEC-load-001/002/005/016/017` | «Таблица квантования ДПДЗ»: 256-byte lookup; `THR_CODE` is capped by the configured maximum before lookup, and the returned byte supplies the table coordinate |
| `MOD05_TBL07` | CODE `0x6064..0x6066` | R | `SPEC-load-004` | Runtime reads a 16-bit address-order minimum and 8-bit Q8 multiplier; reference BIN bytes are `AF 00 C3`, so effective minimum is `0x00AF`, multiplier `0xC3`; source word literal is recorded separately |
| `MOD05_TBL08` | CODE from `0x63AC` | R | `SPEC-load-002/003` | Byte table used in interpolation stage; exact profile extent not independently audited here |
| `MOD05_TBL09` | CODE `0x6613..0x6712` | R | `SPEC-load-005/017` | 256-byte coefficient surface selected when `CODE[0x5F02].6=0`; coordinates are `D[0x57]` and quantized throttle |
| `MOD05_TBL10` | CODE `0x9AA7..0x9BA6` | R | `SPEC-load-005/017` | 256-byte coefficient surface selected when `CODE[0x5F02].6=1`; coordinates are `D[0x57]` and `X[0xF89A]` |
| `MOD05_CAL01` | CODE `0x5F1D..0x5F22` | R | `SPEC-load-015` | Six threshold/Q8 constants: decrease threshold `0x0501`, factor `0xE7`, increase threshold `0x028A`, factor `0xF4`; raw BIN byte order is normative |
| `MOD05_TBL11` | CODE `0x8508..0x8530` | R | `SPEC-load-015` | 39-byte factor table indexed by `TWAT_RT`; no range check in this consumer |
| `MOD05_TBL12` | CODE candidate span `0xA560..0xA57F` | R | `SPEC-load-015` | 32-byte candidate RPM factor span, index `RPM_RT_32`; extent is adjacent-layout evidence, not an independently resolved `.j7` descriptor |
| `MOD05_TBL13` | CODE `0xA580..0xA59F` | R | `SPEC-load-015` | 32 pressure factors; transformed `XDATA[0xF89A]` index is masked with `0x1F` |
| `MOD05_TBL14` | CODE `0xA1B1..0xA2B0` | R | `SPEC-load-016` | 16×16 fallback surface used when the route flag selects throttle-derived pressure; `.j7` record at the same address is a descriptor candidate, axes/units not independently resolved |
| `MOD05_TBL16` | CODE `0x866F..0x8695` | R | `SPEC-load-017` | «Коррекция ЦН по ТОЖ»: 39-byte curve interpolated with the index/fraction pair `XDATA[0xF887..0xF888]`; its result is applied as the Q8 factor `floor(value*K/256)` |
| `MOD05_TBL17` | CODE `0x8C27..0x8C4D` | Temperature/charge correction curve, sampled after `code_AED3` prepares index/fraction and falls through to `GET_2D_INTERPOLATION` | `SPEC-load-017` | Exact `.j7` name: «Коррекция ЦН по Тзаряда». The DAD fuel path reads adjacent curve cells from the pinned 39-byte record. |
| `MOD05_TBL18` | CODE `0x9074..0x9093` | R | `SPEC-load-002` | Exact `.j7` name: «Коэффициент уменьшения GTC 1 при выходе из ХХ»; 32 points indexed by fuel-cut state `XDATA[0xF97A]`. `.j7` reports cell units as mg/cycle, but `RESET_0` selects a cell as an 8-bit multiplier for a 16-bit state (`floor(value × cell / 256)`); do not interpret this use as an mg/cycle addition. There is no local index clamp: values 0..31 read this record; values 32..255 address subsequent CODE bytes directly. |
| `MOD05_CAL02` | CODE `0x5EF2..0x5EF4`, `0x6098..0x609B`, `0x60E1` | R | `SPEC-load-016` | Runtime minimum `0x04B0`, range factor `0x66`, MAP offset `0x0005`, Q8 multiplier `0x0C17`, filter coefficient `0xB3`; multi-byte byte order is recorded as consumed |
| `MOD05_CAL03` | CODE `0x5F07..0x5F09`, `0x60AD..0x60AE` | R | `SPEC-load-017` | Filter bytes `E5 E6 40`; factor bytes `64 AF` are consumed as runtime value `0xAF64`; physical dimensions of the factor are not independently verified |

Other source-visible fill-related tables `0x7CD7`, `0x710B`, `0x7179`,
`0x8393`, `0x8C27`, `0x8C75`, `0x900D`, `0x8E2A` and `0xA071` remain in the
crosswalk in `CLONE_SPEC.md`. Their start-mode, sensor, lambda or injector-time
ownership is not reassigned to MOD05 without a resolved call/consumer boundary.

## RAM / state

| MOD05 variable | Address | Access | Owners | Known local role / limitation |
|---|---|---:|---|---|
| `MOD05_VAR01` | CODE `0x5F02`, bits 2–6 | R | `SPEC-load-001/003/005/017` | Configuration gates for alternate fill routes/readers; exact image profile and natural selection remain open |
| `MOD05_VAR02` | XDATA `0xF98C` | R/W | `SPEC-load-001/002/005/017` | Source symbol `THR_CURRENT` (`j7es_const.asm`): current throttle-position byte; the selected route converts it through `THR_MAP_ADDR` before a surface lookup. Sensor input is `Input = Physical_Throttle_Position`; this row does not assign volts or an ADC transfer function. |
| `MOD05_VAR03` | XDATA `0xF89A` | R/W | `SPEC-load-001/003/005/015/016/017` | Source symbol `PRESSURE` and inline label `PRESS_RT`: byte coordinate produced from `Input = Physical_Manifold_Pressure`, then transformed and published by the pressure-model path. The source-derived byte arithmetic is specified in its owning contracts; this row does not claim a voltage or engineering-unit scale. |
| `MOD05_VAR04` | IDATA `0x57` | R | `SPEC-load-001/003/005/016/017` | Coordinate supplied to several 2D/3D readers; do not assume physical RPM units |
| `MOD05_VAR05` | IDATA `0x65` (`PSM`) | R | `SPEC-load-002/017` | Current stepper-position byte; `CALC_DAD_GBC` passes it as the second coordinate to the additive surface `CODE[0x76EF]`. The idle/output contract separately specifies who publishes the current-position state. |
| `MOD05_VAR06` | accumulator/result byte | W | `SPEC-load-001/002` | Base-map read result before later local arithmetic |
| `MOD05_VAR07` | accumulator/result byte | W | `SPEC-load-002` | Additive-map read result |
| `MOD05_VAR08` | working 16-bit pair | RW | `SPEC-load-002/003` | Weighted intermediate; source order includes carry |
| `MOD05_VAR09` | XDATA `0xF869..0xF86A` | W | `SPEC-load-002/003/017` | Locally published pair; indirect readers and physical unit unknown |
| `MOD05_VAR10` | XDATA `0xF82C..0xF82F` | RW | `SPEC-load-002/003/004/017` | Filtered fill pair at `0xF82C..2D`, mirrored to `0xF82E..2F`; shared producers remain to be audited |
| `MOD05_VAR11` | XDATA `0xF808..0xF809` | RW | `SPEC-load-002/003/017` | Separate derived pair; several unrelated local writers exist |
| `MOD05_VAR12` | XDATA `0xF945` | RW | `SPEC-load-003/017` | Selected throttle-correction byte, with more than one source writer |
| `MOD05_VAR13` | XDATA `0xF8B9` | RW | `SPEC-load-003/017` | Pressure-fill correction byte; other local writers/readers remain to be audited |
| `MOD05_VAR14` | XDATA `0xF99C..0xF99D` | RW | `SPEC-load-003/017` | Pair produced by pressure-volume and temperature-fraction multiplication |
| `MOD05_VAR15` | XDATA `0xF887..0xF888` | R | `SPEC-load-002/003/005/017` | Coordinates passed to interpolation curve `MOD05_TBL16`; physical axis scale is unresolved |
| `MOD05_VAR16` | XDATA `0xF8AA` | RW | `SPEC-load-002` | Interpolated air-temperature multiplier for GBC: produced from `TAIR_VALUE` through `.j7` `Мультипликативный коэфф. коррекции GBC по температуре воздуха` (`CODE[0x8508]`); consumed only with equipment flag `Датчик температуры воздуха` (`CODE[0x6051]`, bit 4), then biased by `+0x80` for the fixed-point multiply |
| `MOD05_VAR17` | XDATA `0xF8B8` | RW | `SPEC-load-002` | Prior throttle byte used by direction/history logic |
| `MOD05_VAR18` | XDATA `0xF8AB` | RW | `SPEC-load-002` | Retained fill-history byte in transient calculation |
| `MOD05_VAR19` | XDATA `0xF97B..0xF97E` | RW | `SPEC-load-002` | Source comments identify `0xF97B..0xF97C` as throttle enrichment state; `0xF97D..0xF97E` stages a candidate/working copy inside the event handler. Both pairs are cleared on the handler's reset branch; idle-to-operating helper clears only `0xF97B`. Final physical unit remains unknown |
| `MOD05_VAR20` | XDATA `0xF98D..0xF990` | RW | `SPEC-load-002` | Source comments identify `0xF98D..0xF98E` as throttle leaning state; `0xF98F..0xF990` stages a candidate/working copy. Both pairs are cleared on the handler's reset branch. Final physical unit remains unknown |
| `MOD05_VAR21` | XDATA `0xF981..0xF982` | RW | `SPEC-load-002/015` | Source comment identifies additional fuel by pressure; `CALC_DAD_ADD_FIELD` conditionally updates it, reset branches clear it, and the event handler consumes it with `0xF97B..0xF97C`. `SPEC-load-015` gives the exact local Q8 update; physical unit remains unknown |
| `MOD05_VAR22` | IDATA `0x5C` | W | `SPEC-load-004` | Quantized fill byte |
| `MOD05_VAR23` | IDATA `0x5D` | W | `SPEC-load-004` | Fill coordinate rounded to an 8-unit grid |
| `MOD05_VAR24` | IDATA `0x5F` | W | `SPEC-load-004` | Packed fill/RPM coordinate: rounded fill is high nibble, rounded `RPM_RT` low nibble; not a physical-angle value |
| `MOD05_VAR25` | XDATA `0xF87B` | RW | `SPEC-load-005/017` | Current temperature byte used by the signed directed correction |
| `MOD05_VAR26` | XDATA `0xF93B` | R | `SPEC-load-005/017` | Target byte input to the directed correction |
| `MOD05_VAR27` | XDATA `0xF99B` (`TCHARGE`) | RW | `SPEC-load-005/017` | Source symbol `TCHARGE` (`j7es_const.asm`): intermediate charge-temperature byte. `CALC_DAD_GBC` applies `CODE[0x5F07]` to it and writes the resulting final value to `TCHARGE_FIN` at `XDATA[0xF99A]`; these are distinct intermediate/final fields. |
| `MOD05_VAR28` | CODE `0x5F07` | R | `SPEC-load-005/017` | Q8 weight for the retained temperature correction |
| `MOD05_VAR29` | XDATA `0xF99A` | W | `SPEC-load-005/017` | Mirror publication of the filtered byte |
| `MOD05_VAR30` | IDATA `0x20.4` (direct bit `0x04`) | R | `SPEC-load-002` | Seeded gate for the optional throttle modifier stage; natural writer and activation remain unverified |
| `MOD05_VAR31` | XDATA `0xF832` | R | `SPEC-load-001` | Exact-mode selector for the legacy table overlay; value `3` selects the base-fill RAM page at `0xFE00..0xFEFF` |
| `MOD05_VAR32` | IDATA `0x47..0x48` | R | `SPEC-load-015` | Current pressure low/high bytes, combined as `0x48:0x47` |
| `MOD05_VAR33` | XDATA `0xF983..0xF984` | R | `SPEC-load-015` | Previous pressure pair, little-endian |
| `MOD05_VAR34` | IDATA `0x41` | R | `SPEC-load-015` | Small-positive-delta gate; nonzero returns without updating the retained correction pair |
| `MOD05_VAR35` | IDATA `0x4E` (`TWAT_RT`) | R | `SPEC-load-015` | Coolant lookup index. Both source producers clamp it to `0..0x24`: `min(0x24,floor((u8(TWAT+3))/5))` at `j7es.asm:5441-5452`, or `min(0x24,floor((u8(TWAT+2))/5))` at `6970-6980`. This fits all 39 bytes of `MOD05_TBL11` (`CODE[0x8508..0x8530]`). |
| `MOD05_VAR36` | IDATA `0x58` (`RPM_RT_32`) | R | `SPEC-load-015` | Five-bit RPM factor index. `j7es.asm:6372-6381` reads `RPM` through `CODE[0x613C]`, stores the quantized value in `RPM_RT`, then adds 4, swaps nibbles, rotates left, and masks with `0x1F`; therefore `0..31` indexes the 32-byte `MOD05_TBL12` candidate span `CODE[0xA560..0xA57F]`. `ENG_STOP` clears it. |
| `MOD05_VAR37` | IDATA `0x23.6` | R | `SPEC-load-016` | One of two OR-combined local route bits; physical producer/meaning is not inferred |
| `MOD05_VAR38` | IDATA `0x24.6` | R | `SPEC-load-016` | Second OR-combined local route bit; physical producer/meaning is not inferred |
| `MOD05_VAR39` | IDATA `0x33` | R | `SPEC-load-016` | Zero causes an early return; otherwise multiplied by 64 as the ADC-route divisor |
| `MOD05_VAR40` | IDATA `0x34`, `0x35`, `0x7F` | R | `SPEC-load-016` | Bytes combined as the high/middle/low portions of the unsigned 32-bit MDU dividend (`D7F:D35:D34`); producers/ranges remain open |
| `MOD05_VAR41` | IDATA `0x47..0x48`; XDATA `0xF876..0xF877` | R/W | `SPEC-load-016` | Published base-pressure pair, little-endian in each address range |
| `MOD05_VAR42` | XDATA `0xF896..0xF897` | R/W | `SPEC-load-016` | Retained signed-delta Q8 filter state; all other writers and reset lifetime remain unqualified |
| `MOD05_VAR43` | XDATA `0xF88D` | W | `SPEC-load-016` | Packed pressure-coordinate high nibble / rounded RPM-coordinate low nibble |
| `MOD05_VAR44` | IDATA `0x52` (`THR_CODE`) | R | `SPEC-load-016` | Throttle-code byte. Its writers are the reset acquisition/rate-limit/fallback paths (`j7es.asm:5506, 7814, 7839, 7844`). Every byte value `0..255` is in range for the 256-byte `MOD05_TBL06` page `CODE[0x7208..0x7307]`; no narrower producer range is required by this consumer. |
| `MOD05_VAR45` | IDATA `0x55` | R | `SPEC-load-017` | Zero skips the final divide/multiply stage; nonzero enables it |
| `MOD05_VAR46` | IDATA `0x38..0x39` (`RAM_38:RAM_39`) | RW | `SPEC-load-017` | Unsigned 16-bit crank-capture interval delta, little-endian. `IEX6_0` subtracts the previous `CCL3:CCH3` capture from the current capture when a previous-capture state is present; engine-stop clears both bytes. `SPEC-load-017` snapshots the pair atomically and uses it as the final multiplier; subtraction is modulo `2^16`, with no physical timer-frequency conversion asserted |
| `MOD05_VAR47` | XDATA `0xF82C..0xF82D` | RW | `SPEC-load-017` | Prior filtered fill pair used for signed smoothing; lifetime and other writers remain unqualified |
| `MOD05_VAR48` | XDATA `0xF979` | W | `SPEC-load-017` | Fraction byte `(filtered_temperature mod 5)*0x33 mod 256`; not a physical correction factor without calibration context |
| `MOD05_VAR49` | IDATA bit `0x59` (`D[0x2B].1`) | R | `SPEC-load-017` | Selects idle coefficient `CODE[0x5F09]` when set, otherwise `CODE[0x5F08]` |
| `MOD05_VAR50` | XDATA `0xF99F` | R/W | `SPEC-load-002` | RESET_0 selects `CODE[0x5F6B]` when `XDATA[0xFA94].0` is clear, otherwise `CODE[0x9074 + XDATA[0xF97A]]`; consumers use the selected byte in `floor(value16 × factor8 / 256)`. This documents the observed role, not an engineering-unit scale. |
| `MOD05_VAR51` | XDATA `0xF832` | R | `SPEC-load-017` | Capture-mode selector; modes `4` and `0x13` select captured surfaces in two wrappers |

## Аппаратные регистры

| Регистр/бит | Доступ | Владельцы | Контрактное назначение |
|---|---:|---|---|
| `MD0..MD5` | RW | `SPEC-load-002/003/004/016` | C509 multiply/divide operands and results; точный live range/прерываемость требует общего владельца MDU |
| `ARCON.MDOV` | R/W as observed | `SPEC-load-003/004` | Симуляторный статус переполнения/деления; значение при нулевом делителе ограничено конкретным вектором |
| `IEN0.7` | RW | `SPEC-load-002` | Краткое закрытие/открытие прерываний около MDU-operands; точное атомарное окно и совместное владение входят в MOD02 audit |

Для Tier A владельцы общих MDU-регистров должны быть сведены с каждым
прерыванием, способным их менять. Таблица выше фиксирует только локальные
доступы, не гарантирует безопасную атомарность или свободный exclusive use.

## Документирование арифметического блока

Для установления формата операций `MD0..MD5` использован официальный
[C509-L User's Manual, §6.4.2–6.4.3 (Infineon PDF)](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf).
Таблицы последовательностей записи/чтения определяют 32/16 division как
`MD0..MD3`, затем `MD4..MD5`; 16×16 multiplication — как `MD0, MD4, MD1,
MD5`. Это аппаратное описание сопоставлено с порядком операций в
`SPEC-load-016`; тактовые числа руководства не переносятся на плату без
проверки конкретной ревизии C509 и её частоты.

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
