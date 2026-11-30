# MOD11: ресурсы выходов и драйверов

MOD11 — временная номенклатура спецификации. Адресная provenance-сверка
хранится в `SOURCE-CENSUS.md`; неизвестные физические масштабы не заполняются
подписями калибровок или CHM.

## Состояния и интерфейсы

| ID | Представление | Доступ | Контракт | Ограничение |
|---|---|---|---|---|
| MOD11_VAR01 | `Hardware.0`, `RAM_2B.0` | R | output-001 | source feature-enable and inhibit; no synthetic heater-mode variable |
| MOD11_VAR02 | `XDATA[0xF80D]`, `CODE[0x5F89]` | R | output-001 | internal voltage code compared against cutoff code; engineering scale not inferred here |
| MOD11_VAR03 | `TWAT`, `CODE[0x5F8A]`, `XDATA[0xF895]`, `CODE[0x5F87]` | R | output-001 | coolant/exhaust-temperature gates using source-named state and calibrations |
| MOD11_VAR04 | `XDATA[0xF9A8].4`, `RAM_29.6`, `XDATA[0xF810].1` | R/W | output-001 | hardware-request bit and two software state/status bits; no requested-RMS-voltage output |
| MOD11_VAR05 | `XDATA[0xF80B]` | R/W | output-002 | selector-4 sample candidate; physical source unverified |
| MOD11_VAR06 | `IDATA[0x49]` | R/W | output-002 | converted byte; not assigned sensor role |
| MOD11_VAR07 | `XDATA[0xF99B]`, `XDATA[0xF9C7]` | R/W | output-002 | reset-seeded state pair; source lifecycle only |
| MOD11_VAR08 | `XDATA[0xF99A]` | R/W | output-002 | later model-state writer; units unresolved |
| MOD11_VAR09 | `XDATA[0xF9C8]` | W | output-002 | reset-cleared then written with the converted coolant-temperature sample; no source read found in the pinned assembly, so do not assign a consumer |
| MOD11_VAR10 | `XDATA[0xF9C9]`, bits `0x1B/0x23` | R/W | output-002 | shared threshold/expiry state; not heater-owned by evidence |
| MOD11_VAR11 | `CODE[0x5EF9..0x5EFB]` | R | output-003 | three descriptors; source image may differ from default source initializer |
| MOD11_VAR12 | `XDATA[0xF999]` | R/W | output-003, 004 | three slot bits, validity bit, retained state |
| MOD11_VAR13 | `XDATA[0xF93B]`, `TWAT` | R | output-003 | threshold coordinates; physical scale/profile open |
| MOD11_VAR14 | `XDATA[0xF952]`, `RPM`, `RPM_THR_3D_RT`, `RPM_RT`, `XDATA[0xF89A]` | R | output-003 | lookup coordinates/selectors; units and natural writers open |
| MOD11_VAR15 | `XDATA[0xF9A7]`, `XDATA[0xF9A8]` | R/W | output-004 | merged bytes before serial transfer |
| MOD11_VAR16 | per-scan publication count | R/W | output-003, 004 | controls conditional second publication |
| MOD11_VAR17 | `RAM_29.1` | R/W | output-005 | periodic diagnostic-scan pulse; cleared on the mainline pass and set when the `XDATA[0xF804]` counter reaches 0x32 |
| MOD11_VAR18 | `XDATA[0xF9CA..0xF9CD]` | R/W | output-005 | four serially sampled bytes decoded into internal diagnostic status fields; exact external device/channel labels are not source-defined |
| MOD11_VAR19 | `P5.3`, `P5.4`, `P5.5` | R/W | output-004, 005 | source serial data/clock/input pins; board match open |
| MOD11_VAR20 | `P9.7` | R/W | output-004, 005 | chip-select candidate; exact physical edge unobserved |
| MOD11_VAR21 | `P1.4` | — | output-005 | no reference found in the pinned source; exclude it from the firmware diagnostic-input contract |
| MOD11_VAR22 | `CODE[0x5F00].0` «Моментный РХХ (пины 10 и 46) - требуется доработка ЭБУ»; `CODE[0x5F00].2` «ЭБУ Калина (реле вентилятора и БН)»; `CODE[0x5F03]` bits | R | output-004, 005 | bit 0 skips `DIAG_SSM`; bit 2 selects which sampled pair feeds the pump-relay diagnostic counter; `CODE[0x5F03]` gates output merge behavior in output-004 |
| MOD11_VAR23 | `P9.1/CC11` and mapped compare registers | R/W | output-006 | alternate peripheral output; latch is not pin state |
| MOD11_VAR24 | candidate driver `IN4/OUT4`, relay and XP1.70 | R/W | output-006 | board/netlist hypothesis only, not confirmed runtime identity |
| MOD11_VAR25 | `P6.4` request and `P6.0` published latch | R/W | output-011/012 | local SFR behavior measured; external pin level remains unqualified |
| MOD11_VAR26 | `XDATA[0xF843]` | R/W | output-011/012 | one-bit selector publication; natural mode lifetime is open |
| MOD11_VAR27 | `IDATA[0x2B].0` | R | output-012 | gate on conditional `0xF9A7.3` update; natural profile not established |
| MOD11_VAR28 | `XDATA[0xF9A7].3` | R/W | output-012 | pinned `CODE[0x5F03].1=0` gates set path in ordinary entry execution |
| MOD11_VAR29 | `XDATA[0xF978]`, `RAM_4B`, `CODE[0x60BA..0x60BD]` | R/W | output-001 | shared battery-voltage interpolation coordinate; two source paths write it; output units are not a resistance measurement |
| MOD11_VAR30 | `XDATA[0xF963]`, `XDATA[0xF8F3]`, `XDATA[0xF8F4]` | R/W | output-001 | pause target, heater-on counter, heater-off counter; tick-to-time depends on caller cadence |
| MOD11_VAR31 | `XDATA[0xF9CB]`, `XDATA[0xF9CA]`, `XDATA[0xF9CC]`, `XDATA[0xF9CD]`, `XDATA[0xF9C0]`, `RAM_22.3` | R/W | output-001, 005 | four raw sampled bytes plus the heater-diagnostic counter/latch; decoded fields and exact external channel labels are documented separately |
| MOD11_VAR33 | `XDATA[0xF9C4..0xF9C6]`, `XDATA[0xF9CF]`, `XDATA[0xF9D0]`, `XDATA[0xF4CF..0xF4D1]` | R/W | output-005 | decoded status bytes, pump/fan diagnostic counters, and masked/OR-merged error-status bytes; individual external fault names are not source-labeled |
| MOD11_VAR32 | `P5.3`, `P5.4`, `P5.5`, `P9.7` | R/W | output-001 | source SI/clock/SO/CS pins for `READ_DIAG_DA10`; fitted-board identity remains a separate fact |

## Калибровки и справочные таблицы

| ID | Адрес/происхождение | Роль по источнику | Граница |
|---|---|---|---|
| MOD11_TBL01 | retired | CHM-only interface model removed from J7ESA contract | not part of either J7ESA or OpenJ7 source-calibration map |
| MOD11_TBL02 | `CODE[0x5EF9..0x5EFB]` | three auxiliary-output descriptors | active profile differs in at least one source/image byte |
| MOD11_TBL03 | `CODE[0x6090..0x6092]` | selector and threshold-route controls | physical labels not authoritative |
| MOD11_TBL04 | `CODE[0x5F0A..0x5F15]` | two six-byte RPM threshold vectors | axis/mode and natural writer open |
| MOD11_TBL05 | `CODE[0x63D3..0x64D2]` | one-dimensional and packed 2D selector lookups | exact active profile and physical slot mapping open |
| MOD11_TBL06 | `CODE[0x5F00]` | output merge and feature gates | source/BIN profile reconciliation required |
| MOD11_TBL07 | `CODE[0x5F03]` | conditional merged-output bit clear | effect at external driver unqualified |
| MOD11_TBL08 | `XDATA[0xF952]` | selected RPM threshold row, bounded to six entries | natural writer/cadence open |
| MOD11_TBL09 | `CODE[0x6104..0x6124]` | byte interpolation used by two ADC4 conversions | physical signal/engineering scale unresolved |
| MOD11_TBL10 | `CODE[0x5FB5..0x5FB6]` | strict threshold checks in one conversion path | not proven heater/error calibration |
| MOD11_TBL11 | retired | no source-backed heater delay vector identified at this address | no imported external calibration is used |
| MOD11_TBL12 | `CODE[0x7F8E..0x7F9D]` | 16-byte pause-duration table indexed by the packed shared battery-voltage coordinate `XDATA[0xF978]` | source comment: pause time in seconds vs board voltage; exact wall-time cadence depends on caller |
| MOD11_TBL13 | `CODE[0x5F87]`, `0x5F89`, `0x5F8A`, `0x5F93` | exhaust-temperature gate, regulator-fault voltage cutoff, coolant-temperature gate, on-phase counter limit | names and source initializer bytes are listed in `SPEC-output-001`; no calibration name is fabricated |
| MOD11_TBL14 | `CODE[0x5F99]`, `0x5FB8`, `0x5FB9` | «Период диагностики нагревателя ДК», «Период диагностики реле бензонасоса», «Период диагн. реле вентилятора охлаждения» | thresholds are counted in diagnostic scan cycles; no millisecond conversion is claimed |

### Привязка CFG-кандидатов таблиц

| CFG-кандидат | Чтение в `MOD00_FN4666` | Семантический ресурс | Граница привязки |
|---|---|---|---|
| `AUTO_CODE_5EF9` | `0x4679`, три обращения по `0x5EF9 + i`, `i=0..2` | `MOD11_TBL02` / `SPEC-output-003` | Функция использует три байта-дескриптора; больший автоматически оценённый extent не приписывается целиком этому контракту. |
| `AUTO_CODE_5F0A` | `0x46CF`, индекс `0..5` | `MOD11_TBL04` / `SPEC-output-003` | Шесть RPM-порогов верхней границы; физические единицы не установлены. |
| `AUTO_CODE_5F10` | `0x46DF`, индекс `0..5` | `MOD11_TBL04` / `SPEC-output-003` | Шесть RPM-порогов нижней границы; равенство границе локально проверено, физические единицы не установлены. |
| `AUTO_CODE_63D3` | `0x46EF` и `0x470D` | `MOD11_TBL05` / `SPEC-output-003` | Динамические индексы одномерного и packed 2D маршрутов ограничены byte-диапазоном `0..255`; их шкалы и физические функции не выводятся. |

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| SFR bit | `F1 0xD1` | RW | MOD00_FN4666, MOD00_FNDD7B | `SPEC-output-007` | byte 0xD0, bit 1; CFG owner verified at 6 access sites |
| table candidate | `AUTO_CODE_5EF9 0x5EF9` | code-lookup | MOD00_FN4666 | `SPEC-output-007` | size=17; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_5F0A 0x5F0A` | code-lookup | MOD00_FN4666 | `SPEC-output-007` | size=6; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_5F10 0x5F10` | code-lookup | MOD00_FN4666 | `SPEC-output-007` | size=6; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_63D3 0x63D3` | code-lookup | MOD00_FN4666, MOD00_FNDF24 | `SPEC-output-007` | size=256; shape=unknown; candidate extent only; CFG owner verified at 4 access sites |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
