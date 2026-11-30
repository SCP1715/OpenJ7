# Аудит статусов сценарного реестра — 2026-10-28

### Исправление идентичности снимка порта

Ранее gated-read по адресу SFR `0xF8` был ошибочно назван P7. В точном
reference BIN байты `0x4642` равны `E5 F8`; C509 ASEM symbol map называет
SFR `0xF8` портом P5, а P7 имеет адрес SFR `0xDB`. Gated-блок записывает
P1/P4/P8/P5/P6 в `F8B3..F8B7`, поэтому `F8B6` — снимок P5. Плата R11/124
имеет отдельную линию P7.6→XP1.75, но связь этой линии с указанным блоком
не подтверждена. Исправлены `CLONE_SPEC.md`, source-contract registry и
cross-contract matrix; `VEHSPEED-LINEAGE-01` остаётся `OPEN`. Сводные числа
статусов приведены по актуальному полному пересчёту ниже.

Проверены все 122 строки с уникальными идентификаторами сценариев в
`CLONE_SPEC.md`, включая дополнительные таблицы после основного реестра.
Дубликатов ID нет.

| Результат полного acceptance | Число |
|---|---:|
| Полный `PASS` | 13 |
| Незавершённые: `PARTIAL` | 43 |
| `OPEN` | 51 |
| Составные, инвентаризационные и пользовательские строки | 15 |
| Всего | 122 |

Исправление пакета 11: прежняя сводка ошибочно назвала `EE/88` невызванным
helper-макросом. Повторная сверка include closure и BIN установила, что ветвь
разворачивается в UART ISR, но gated внутренним режимным битом. Reset-started
control оставляет режим выключенным; четыре вектора с debugger-seed режима/gate
покрыли закрытый gate, non-`EE` prefix, запись `EE→55` и выход `EE→88`.
Естественное
включение режима и публичное wire-назначение не установлены, поэтому
`DIAG-TELEM-01` остаётся `OPEN`; общий ledger не меняется: 122 / 13 полных
PASS / 43 незавершённых / 51 OPEN / 15 прочих.

В пакете 9 добавлены только ручные ожидаемые значения для арифметики выбранного
J7ES-расширения (`MISFIRE-01`); они не являются выполненным тестом и не
меняют его `OPEN`-статус. Текущий перечень статусов и количество ID прежние.

Для итогового счёта `REFERENCE PASS` не равен полному `PASS`: он фиксирует
узкое наблюдение на эталонной прошивке, но не закрывает весь acceptance
сценария. Поэтому строки `RESET-MAIN-01` и `DIAG-LEN-07` имеют общий статус
`PARTIAL`; их reference evidence сохранено как выполненные под-проверки. В
составном `CHM-XWALK-01` отдельно остаётся частичным сопоставление напряжения
бортовой сети; всего получается 44 строки с частичным аспектом, включая этот
вложенный компонент.
Для остальных незавершённых строк сохранены конкретные пробелы по естественным
условиям вызова, полному контракту, физическим сигналам/выходам, единицам или
проверке клона.

Пакет 10 уточнил только ожидаемое source-level поведение общего выходного
маршрутизатора: три ячейки конфигурации, приоритет четырёх вариантов,
пороговые set/clear/hold ветви, direct map-bit ветви, сохранение прежнего
состояния при пропуске, merge masks и порядок публикации до/после расчёта.
`FUELPUMP-01` дополнен boundary и state capture точками. Эмуляторные векторы
равенства/carry, естественный повторный вызов и аппаратная атрибуция не
выполнены; насос не сопоставлен ни одному слоту или линии. Сценарий остаётся
`PARTIAL`; реестр по-прежнему 122 / 13 PASS / 43 PARTIAL / 51 OPEN / 15 other.

Пакет 11 свёл конкретную документированную OpenOLT RAM-mode пару с первичным
исходником: восьмибайтовая проверка запроса, вложенный маршрут `30→0F/06`,
результат `F706=01` и суммирующий ответный построитель дают ровно
`84 F1 10 70 0F 06 01 0B`. Внутреннее условие `RAM_2F.5=1` и обычный layout
полей `.7=0` зафиксированы как prerequisites, а не подтверждённая session
семантика. Равенство source/document не запускалось как естественный
эмуляторный кадр и не проверяет K-Line; `DIAG-FLOW-01` остаётся `OPEN` и общий
счёт статусов не меняется.

### Дополнение 2026-10-29: validator и внутренний gate диагностики

Повторная source-сверка определила происхождение `RAM_2F.5`: верхний selector
`0x81` устанавливает gate, `0x82` очищает его и четыре рабочих поля, а
отдельная timer recovery-ветвь очищает gate при `RAM_92 >= 0xFA`. `CHK_MSG`
возвращает первую ошибку из `0x01/0x02/0x04/0x08`; две первые ветви очищают
сообщение без отрицательной записи, а две последние при открытом gate строят
запись с checksum. При этом нормальный приём завершает кадр только после
достижения объявленной длины, поэтому укороченный кадр не является естественным
стимулом для validator result `0x04`. Внесены точные expected-record bytes,
исправлено acceptance `DIAG-FLOW-01`; новых запусков нет, статус остаётся
`OPEN`, ledger остаётся 122 / 13 PASS / 43 PARTIAL / 51 OPEN / 15 other.

Проверенные строки со статусом `PARTIAL`:

`CHARGE-TEMP-01`, `FILL-PIPELINE-01`, `SHARED-STATE-RESET-01`,
`FUELCUT-THRESHOLD-01`, `FUELCUT-THRESHOLD-PRODUCER-01`, `LOAD-01`,
`FUELMASS-01`, `INJ-IDLE-CORR-01`, `AFRTGT-01`, `IGN-01`, `IDLE-01`,
`INJ-01`, `FUELPUMP-01`, `FUELCOR-01`, `SHIFT-RIGHT-01`, `PAIR-ADD-SUB-01`,
`SIGN-ARITH-01`, `INTERP-BYTE-01`, `DIRECT62-HANDOFF-01`, `PERIOD-RATE-01`,
`SAFE-01`, `SENSOR-01`, `DRIVERDIAG-01`, `DIAG-01`, `MEM-01`,
`TIMER1-CADENCE-01`, `INT6-01`, `DIAG-LEN-01`,
`DIAG-LEN-02`, `DIAG-LEN-03`, `DIAG-LEN-04`, `DIAG-LEN-05`,
`KNOCK-COEFF-01`, `INT6-PARAM-PUBLISH-01`, `EMU-01`, `ADC4-CLASS-QUAL-01`,
`COOLANT-LINEAGE-01`, `ADC-BATCH-01`, `ADC7-CLAMP-01`, `RESET-BOOT-01`,
`DAD-ACQ-01`, `RESET-MAIN-01`, `DIAG-LEN-07`.

Повторная сверка текущего реестра подтвердила 122 уникальные строки без
дубликатов. `DAD-ACQ-01` присутствовал в реестре со статусом `PARTIAL`, но был
пропущен в предыдущем перечне частичных ID. Строка `MISFIRE-01` отнесена к
`OPEN`: её основной статус начинается с `OPENJ7`, хотя не совпадает с буквальным
префиксом `OPEN`. Поэтому актуальный итог полного acceptance — 13 PASS, 43
незавершённых (включая два reference-only результата), 51 OPEN и 15 составных/
инвентаризационных/пользовательских строк; всего 122.

`RESET-BOOT-01` was reconciled during this audit: the unseeded reset probe now
records the final marker values at the stable-loop checkpoint, but does not
identify the branch path and writers that produced them. Its partial status
therefore remains correct. `RESET-MAIN-01` and `DIAG-LEN-07` retain their
narrow reference evidence, but their overall ledger statuses are normalized
to `PARTIAL`: the reset-to-main checkpoint and configured-clock UART register
interpretation are subchecks, not completion of the full scenario contracts.
This keeps the current ledger at 13 full `PASS`, 43 `PARTIAL`, 51 `OPEN`, and
15 composite/inventory/user rows. Neither row claims engine-running, scheduled
outputs, physical UART pin timing, or application-protocol behavior.

This is a status/evidence consistency audit, not a claim that all scenarios
have been executed. Package 2 remains `PARTIAL`: the fitted clock/board profile,
source-to-image map, maximum task deadline/coalescing and stack budget still
need evidence or explicit configuration bounds. The status audit must be
repeated if later package work changes scenario scope or evidence.

### Пакеты 5 и 7: связь `FF48` с адаптацией ХХ

Source tracing joined the pressure publisher `F808..F809`/`FF48` to the idle
minimum-airflow gate and `ADAPT_SSM`. The latter's source-level eligibility,
128-call sum, delay, average and lookup paths are documented. A late inhibit
at the exact sample-count boundary preserves `F851=0x80` and the completed
sum; absent a reset, equality-only counting makes the next processing point
256 resumed calls later. This source edge has no emulator vector yet. Added
`IDLE-ADAPT-01` as a distinct acceptance obligation; it is `OPEN`, not a pass.
`IDLE-REG-01` remains `OPEN` with an explicit
`FF48`/threshold and signed-result truth table. At the earlier raw-prefix
count, 15 rows began with `PASS`/`REFERENCE PASS` and 41 with `PARTIAL`; for the
full-acceptance ledger, the two reference-only subchecks are counted as
`PARTIAL`, giving 13 full `PASS` and 43 `PARTIAL`. The new `IDLE-ADAPT-01` row
is included. Full-row comparison shows the pre-addition baseline was 121
unique rows; the older 122-row baseline and temporary 123-row tally both
overcounted by one.

### Пакет 6: отмена compare-событий при остановке

The source-labeled `ENG_STOP→code_B334` transition disables EX6 and its gate,
clears normal-bank `CMEN`, writes `P4=FF`, and clears `RAM_7C` without writing
the compare values. The separate `code_B304` path re-enables EX6/gate but does
not restore CMEN or the compare values. This closes a source-level state
transition only: RMAP, physical output polarity, natural callers, dynamic
execution, and the first scheduled event after re-arm remain open. `INJ-01`
remains `PARTIAL`; no status or scenario total changed.

### Пакет 4: producer интервала INT6, seed и шкала таймера

Исходник разрешает локальную цепочку producer/consumer: bank-3 `R2:R3`
хранит предыдущий захват CC3, вычитание формирует текущую циклическую дельту
в `R0:R1`, а фазовый классификатор сравнивает её с предыдущим интервалом в
`R4:R5`. Ветви `code_1DA`, `code_250` и `code_27B` обновляют baseline текущей
дельтой. Начальные значения `PRSC=0xD5`, `T2CON=0x85`, `CTCON=0xC3` в
сочетании с руководством C509-L задают условную шкалу Timer 2 `96/fOSC`
секунд на отсчёт; частота кварца установленной платы неизвестна.

Cold-reset code selects bank 0, clears IDATA `0x01..0x2C` and `0x2E..0xFF`
(including bank-3 `0x18..0x1F` and `RAM_5`), clears CC3 capture SFRs, and
initializes `IEN3=0`. With the capture gate armed and `RAM_5=0`, the first
accepted ISR increments the phase counter and uses `code_1DA` to seed `R4:R5`
from the current delta and `R2:R3` from CC3. This is the cold-reset starting
contract, not a tooth-period measurement before the first accepted edge.
Runtime helpers differ: `code_B334` disables EX6 and clears the gate but does
not clear bank-3 state or `RAM_5`; `code_B304` reenables the gate/EX6 without
reseeding them. Natural stop/re-enable behavior remains unqualified. The
supported profile, execution of each refresh branch, physical phase/angle,
and output mapping also remain open. `INT6-01` remains `PARTIAL`; scenario
totals stay 122 / 13 PASS / 43 PARTIAL / 51 OPEN / 15 other. No scenario
status was promoted by this documentation-only update.

### DAD low-range-to-in-range reference trace

A ninth reset-started C509-L run traversed the pressure range monitor using
simulator-only configuration bytes `CODE[0x5F00]=06`, `CODE[0x5F02]=01` and
virtual `AIN3=0 V`. At monitor entry the raw byte was `F80C=00`, countdown
`F99E=00`, and both direct-flag backing bytes were zero; after return
`D:0x23=40` asserted direct bit `0x1E`. Changing only virtual `AIN3` to 2.5 V
produced `F80C=7F` on the next observed pass; the monitor returned with bit
`0x1E` clear, bit `0x26` clear, and countdown `F99E=04`. The exact reference
threshold bytes are `04/FD`. At the first caller before calculation,
`F876:F877` and `F896:F897` were both `0000`; at the first low-sample monitor
entry they were `003C` and `0029`, respectively. This captures one
reset-started profile, not every reset writer or caller.
This confirms a local low-range assertion and
in-range re-entry. The same run then held `AIN3=5 V`: five raw-`FF` monitor
entries consumed countdowns `04/03/02/01/00`, and the fifth return set direct
bit `0x26` while `0x1E` remained clear. This confirms the local upper-range
route too, but not physical fault/DTC meaning, sensor identity/scale, fallback
output, or elapsed-time behavior. `DAD-ACQ-01` remains `PARTIAL`; aggregate
counts remain 122 total,
13 PASS/REFERENCE PASS, 43 PARTIAL, 51 OPEN (including the `OPENJ7` row), and
15 other.

`ADC-BATCH-01` remains `PARTIAL`, but its evidence was extended after this
count audit: reset-started simultaneous-input traces now cover the first pass,
count 31, the 32-pass boundary and following pass, including sum pairs,
constant-input extrema, and selected post-boundary snapshots. A separate
four-value AIN1 sequence confirms min/max updates. Scenario totals did not
change. A reset-started trace now confirms the natural `0x2999 → 0xB987`
call and complete sum-span clear by return `0x299C` for one profile.
Boundary-consumer causality, cadence, threshold/overflow coverage, and
physical mapping remain open.

ADC4 classification gained one reset-started natural-path pass: AIN4 delta
input produced candidate `0x8B` against prior `0x72`, and `F9C9` changed
`0→1` at the common continuation. This strengthens `ADC4-CLASS-QUAL-01` but
does not close its natural threshold sweep, cadence, signal identity, or
heater/DTC relationship. The scenario remains `PARTIAL`; ledger counts are
unchanged.

An isolated AIN8 change from `1.2 V` to `0.4 V` shifted the count-32 sum
`0x07A0→0x0280` and same-checkpoint `F93B/F8AA` from `0x89/0x48` to
`0xA7/0x37`, while the measured ADC4/AN1 outputs were unchanged. This adds one
controlled selector-8 boundary-consumer response; `ADC-BATCH-01` remains
`PARTIAL` and ledger counts do not change.

A separate AIN1-only differential (`0.4→0.2 V`) changed the count-32 sum
`0x0280→0x0140`, extrema to `0x0A/0x0A`, and same-checkpoint `F827/F8B2`
`0x15/0x15→0x0B/0x0B`, with the measured ADC4 and selector-8 outputs stable.
Together with the ADC4 and selector-8 probes, this documents one natural
consumer-response profile for each accumulated selector. Full guards,
threshold/overflow behavior and cadence remain open; `ADC-BATCH-01` stays
`PARTIAL`, with unchanged ledger counts.

`ADC7-CLAMP-01` gained a controlled reset-started profile-variant sweep. The
unchanged reference configuration (`CODE[0x5F00]=0x16`) did not enter the path
in 10,000,000 steps and ended at `0xFF002E2F`; `IDATA[0x28]=0x02` and
`IDATA[0x4D]=0`. In a simulator-only HEX with only that byte changed to
`0x96`, AIN7 stimuli produced raw/stored values `00→00`, `06→06`, `07→07`,
`08→07`, and `FF→07`. This validates the local ceiling only for the enabled
profile variant. `ADC7-CLAMP-01` is now `PARTIAL`; cadence, an unmodified
enabled calibration, physical identity, and consumer remain open. Ledger
totals are 122 scenarios: 13 PASS/REFERENCE PASS, 43 PARTIAL, 51 OPEN, and 15
composite/inventory/user-status rows.

### ADC7 enabled test-profile follow-up

The five-vector local clamp result was repeated against the untouched supplied
`j7esa_v0.4.9_test.bin` instead of relying only on the synthetic one-byte
configuration mutation. Its `CODE[0x5F00]=0xA9` naturally enters the path after
reset; raw/stored values remain `00→00`, `06→06`, `07→07`, `08→07`, `FF→07`.
The supplied image differs from the pinned default at 13 offsets, while the
ADC7 implementation block is identical. The Intel HEX load image passed a
complete 64-KiB byte-for-byte round trip and per-record checksum validation.
This improves evidence for the test profile but does not close the scenario:
timing/cadence and production-profile applicability are still open. A pinned
source/RAM-map crosswalk identifies `IDATA[0x4D]` as the baseline knock-noise
sample; the distinct selector-6 ADC7 path subtracts that baseline with
unsigned lower saturation and publishes the residual into the knock-result
pair. This resolves the static consumer, but no simulator trace yet joins
baseline initialization, event-time conversion, and the knock-event handler.
The 27-byte event-time block at offsets `0x0453..0x046D` matches byte-for-byte
between the default and supplied test-profile BINs, confirming static image
consistency only; it does not qualify dynamic execution.
The C509 manual maps AN7 to P7.5; the exported R11/124 netlist pulls that pin
to GND through 22 kΩ and has no XP1 route. Fitted-board identity and actual
pin voltage remain unverified. Status remains `PARTIAL`; totals remain 122 scenarios:
13 PASS/REFERENCE PASS, 43 PARTIAL, 51 OPEN, 15 other.

### DAD reset-started profile follow-up

`DAD-ACQ-01` moved from `OPEN` to `PARTIAL` after two reset-started C509-L
simulator runs exercised the channel-5 and channel-3 pressure profiles. A
third reset-started run forced `TCON.1` during the pressure multiply at
`0xFF00E1D9`; it entered vector `0xFF000003`, observed the invalidation byte
change `0x00→0x10` at the EX0 exit, then reached caller `0xFF0021C9` twice with
raw `0xFF` and pair `0x3068`. A breakpoint on the ADC call did not fire during
the retry. This confirms one forced request-flag/recompute route, not a
physical P3.2 edge, a naturally timed collision, or corruption of the first
result. A fourth run did not force `TCON.1` during the measured pressure
multiply: after the caller cleared a pre-entry latch, it reached the calculation
checkpoint once and advanced to the range monitor. This is one single-pass
profile, not proof that no EX0 occurred earlier in the reset-started run.
A fifth run forced bit `0x58` clear at `0xFF0021AC`, seeded `F80C=03` and
`F99E=02`, bypassed ADC call `0xFF0021BD`, entered monitor `0xFF00E57B`,
decremented the counter to `01`, and returned at `0xFF0021CF`. This confirms
the sample-reuse branch under debugger-controlled state, but does not
dynamically join the documented bit-`0x58` writers to this caller or establish
cadence. Profile/configuration writes were simulator-only; the
reference BIN was not modified. The first reset-started caller had zero
pressure/filter pairs and its first low-input monitor entry had `003C/0029`;
broader filter initialization, production cadence, physical fault/recovery
meaning, and physical input identity remain open. Seeded threshold/countdown
outcomes are covered separately. The source startup writer selects the runtime gate from
`CODE[0x5F02].0`, while the local RAM-map labels `0x5F01.0`; that discrepancy
remains explicit in `CLONE_SPEC.md`. Status totals remain 122: 13
PASS/REFERENCE PASS, 43 PARTIAL, 51 OPEN, and 15 other.

A sixth reset-started Keil C509-L no-crank profile used simulator-only
`CODE[0x5F00]=0x06`, `CODE[0x5F02]=0x01`, `AIN3=5 V`, and `AIN5=0 V`. After
10,000,000 steps, caller `0xFF0021AC` had `D:0x2B=0x01` (bit `0x58` set),
`I:0x5A=0xFF`, initial `F80C=FF`, `F873=00`, and `F99E=00`. At 15 later
caller returns the gate byte, `I:0x5A`, `F873`, and `F99E` remained unchanged;
`F80C` was not re-read at those later stops. A whole-byte access watchpoint stopped
twice each at `0xFF00AEB6`, `0xFF00AEB8`, and `0xFF00AEBA`; the inspected bit
`0x58` remained set. This establishes one naturally reached no-crank state,
not the gate producer, sampling cadence, ADC-call count, or watchdog behavior.
The log has no explicit trap/error/watchdog message; absence is not proof of no
watchdog reset. Keil CLI exited 0, GUI was not opened, and the reference BIN
hash remained `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`.
Full artifact hashes and the limitations are recorded in `CLONE_SPEC.md`.

A seventh reset-started profile tested raw-sample refresh in the same no-crank
configuration. Starting with `AIN3=5 V`, the natural caller had bit `0x58`
set and `F80C=FF`. After changing virtual `AIN3` to 0 V, the trace stopped at
ADC-call entry `0xFF0021BD` while `F80C` was still `FF`, then returned to
caller `0xFF0021AC` with `F80C=00`; the next ADC-call/caller pair retained
`00`. This confirms the set-gate route reaches the helper and publishes the
changed simulator sample by the next caller checkpoint. It does not measure
elapsed-time cadence, identify the natural gate writer, or establish physical
sensor scale/fault recovery. The transcript and script hashes are in
`CLONE_SPEC.md`; reference BIN remains unchanged. `DAD-ACQ-01` stays `PARTIAL`;
aggregate counts are unchanged.

An eighth reset-started no-crank profile counted Timer 1 vector entries with
a debugger-defined counter while stopping at ADC-helper entry and caller.
The first partial interval contained 11 entries; the next two complete
helper-to-helper intervals each contained exactly 20, with zero entries in
the caller-to-next-helper segments. This establishes event-count cadence only
for the tested simulator profile. It does not establish elapsed milliseconds,
the target oscillator, the natural gate writer, physical sensor scale, or
fault recovery. Exact script/log/project/options hashes are in `CLONE_SPEC.md`;
reference BIN is unchanged. `DAD-ACQ-01` remains `PARTIAL`, and totals remain
122: 13 PASS/REFERENCE PASS, 43 PARTIAL, 51 OPEN, and 15 other.

A reset-started breakpoint trace isolated the startup gate write. Before the
instruction at `0x1E70`, `D:0x2B=00`; at the next instruction `0x1E72`, after
the write, it was `01`, and it remained set at the first DAD caller
`0x21AC`. This confirms the reset-initialization producer in the tested
profile. The source/BIN-matched runtime set/clear instructions at `0x2277` and
`0x22D8` remain unobserved dynamically; prior `I:0x5A` reads do not cover the
direct-byte counter `D:0x5A`. The scenario remains `PARTIAL`; totals are
unchanged. Full artifacts are in `CLONE_SPEC.md`.

The package-3 follow-up also bounded the pinned-source `F8B6` references to the
P5 snapshot address load and a single generic diagnostic source-list entry
consumed by `0xC0C2`; no other literal address reference appears in source
text. This static finding does not prove natural dispatcher selection, computed-pointer
consumers, or vehicle-speed behavior. `VEHSPEED-LINEAGE-01` remains `OPEN`,
package 3 remains partial, and the 122-row ledger totals remain unchanged.

### Package 3 correction: ADC4 lifecycle is not a same-path label conflict

Pinned-source cross-reading shows that the `0x6104` coolant-temperature table
is used in the reset initializer to seed `TWAT`, `F99B`, and `F9C7`. A later
DAD update consumes `F99B` as prior charge-temperature model state and
publishes its filtered update to `F99B/F99A`. This resolves the source-level
lifecycle ambiguity; it does not establish ADC4's physical signal identity or
board/image pairing. `COOLANT-LINEAGE-01` and `ADC4-CLASS-QUAL-01` remain
`PARTIAL`; no scenario status or execution count changed.

### Final ledger reconciliation for the current snapshot

A fresh parse of the scenario table found 123 unique IDs because `BOOT-01`
duplicated the emulator image-load/reset preflight already covered by
`EMU-01` and `RESET-MAIN-01`. The standalone row was moved out of the behavior
scenario ledger; its acceptance remains represented by those two rows. The
current table has exactly 122 unique IDs: 13 full `PASS`, 43 `PARTIAL`, 51
`OPEN`, and 15 composite/inventory/user-directed rows. The 43 partial rows
include two with completed narrow reference subchecks; those observations
remain recorded in their scenario evidence. The user's 122/122 full `PASS`
criterion remains unmet.

### Phase 1 package 5: source join into the fuel-duration consumer

Pinned LGPLv3 source tracing extended the documented route from the selected
throttle/pressure base surface and transient state through load quantization,
the `0xA071→0xA051` duration coefficient path, `F841..F842`, and the
`0xA558` channel compare setup. This is a source-derived contract expansion,
not a new emulator acceptance result: `FUELPIPELINE-01` and `INJ-01` remain
incomplete pending the natural writer/gate selection, active register bank,
timer conversion, and physical event/output evidence. No scenario status
changed; the ledger remains 122 total / 13 PASS / 43 PARTIAL / 51 OPEN / 15
composite, inventory, or user-directed rows.

### 2026-10-29 phase-1 package-2 contract packaging

The package-2 source/BIN evidence has now been normalized into
`docs/spec/reset-and-startup/` with seven draft contracts, six hash-linked
reference-BIN vectors, and an explicit SFR/RAM resource list. This does not add
new emulator acceptance evidence: the scenario ledger remains 122 total / 13
full PASS / 43 PARTIAL / 51 OPEN / 15 composite, inventory, or user-directed.
The previously audited 43 PARTIAL IDs remain the complete recheck set; none is
promoted by documentation-only source reconciliation.

The package-2 vector mismatch was also narrowed without changing a runtime
scenario: ASEM-51 V1.3 assembly of the pinned source emits `02 BA 42` at
`0x0013`, while the reference BIN emits `RETI` (`0x32`). The source has no
conditional directive around that vector. Root cause/profile remains open;
no scenario status changed.

### Phase 1 package 6: route-local event-coordinate writer

The source crosswalk and retained reset-started profile evidence identify
`0x3D56` as the last explicit direct-byte `0x62` write before record
generation on the contiguous `0x3BFC..0x3DF7` route. The observed value was
`0x02` at both sides of the store on 330 sampled visits. This narrows one
producer/consumer subpath, but not natural route selection, other reachable
writers, pointer aliases, or physical event meaning. `INT6-PARAM-PUBLISH-01`
remains `PARTIAL`; the full ledger remains 122 / 13 PASS / 43 PARTIAL / 51
OPEN / 15 composite, inventory, or user-directed rows.

### Phase 1 package 7: source caller order for idle control

The source specifies the local sequence from the candidate idle target through
state cleanup and the regulator, followed by the configuration-gated
adaptation routine. This fills a call-order/source expectation gap but does
not verify reset-started entry, numerical target-scale behavior on the
reference image, or physical actuator response. `IDLE-REG-01` and
`IDLE-ADAPT-01` remain `OPEN`; the ledger remains 122 / 13 PASS / 43 PARTIAL /
51 OPEN / 15 composite, inventory, or user-directed rows.

### Phase 1 package 8: learned-mixture page and fuel consumer

Pinned-source tracing identifies `XDATA[0xFD00..0xFDFF]` as a learned
correction surface, distinct from the `0xFE00` RAM-capture window. The
fuel-side reader uses packed Q4 coordinates and exact four-corner interpolation
with `/256` truncation; its bounded result reaches fuel-duration arithmetic
through `IDATA[0x6F]`. A second indexed writer through `0xF889` is also
documented, but its relation and precedence against narrowband/delayed-
wideband learning are unresolved. `LAMBDA-EN-01`, `LAMBDA-NB-01`, and
`LAMBDA-WB-01` remain `OPEN`: no reset-started vector or dynamic
page→duration trace was run, and `0xFF40` physical scale, natural cadence,
and writer order remain unknown. Ledger unchanged at 122 / 13 PASS / 43
PARTIAL / 51 OPEN / 15 composite, inventory, or user-directed rows.

### Phase 1 package 9: J7ES detector producer-to-scheduler contract

The selected J7ES extension is now traced locally through its seven strict/
inclusive stability predicates, saturating debounce and strict counter-based
inhibit release; the later six sampling predicates; RPM/filling lookup; four
selector lanes; per-lane bit gate; modulo-16-bit accumulators; `0xFA78` batch
boundary; saturating aggregate; threshold and persistence fields; status
packing; and the low mask's compare-event suppression consumer. The scenario
now exercises those predicate boundaries, each selector and gate, window
wrap/bypass, output-mask bits, and reset guard. This narrows the source
contract but does not establish map scale, natural cadence/eligibility,
physical channel-to-cylinder identity, C509 timing/RAM cost, or correspondence
to J7ESA. `MISFIRE-01` remains `OPEN`; no dynamic vectors were run and no
status changed. Ledger remains 122 / 13 PASS / 43 PARTIAL / 51 OPEN / 15
composite, inventory, or user-directed rows.

### Дополнение 2026-10-29: software-контракт DS2401

Пакет 2 дополнен исходниковым контрактом чтения восьмибайтового ROM ID:
fallback из code-space, P9.3, команды `0x0F`/`0x33`, LSB-first передача,
отражённый CRC-8 и очистка буфера при ошибке. Официальная документация DS2401
использована только для подтверждения формата ROM/CRC и совместимости команд;
физическое устройство и его подключение не установлены. Векторы успешного
обмена на контрольном BIN отсутствуют, поэтому `RESET-BOOT-01` остаётся
`PARTIAL`, ни один сценарий не повышен. Счётчик по 122 уникальным ID не
меняется: 13 PASS / 43 PARTIAL / 51 OPEN / 15 прочих.

### Промежуточный пересчёт реестра во время пакета 2 — 2026-10-29

Пока пакет 2 остаётся незакрытым, повторно сверена сводка всех 122 строк
acceptance реестра. Результат: 13 полных PASS, 43 PARTIAL, 51 OPEN и 15
составных, инвентаризационных или пользовательских строк. Это пересчёт
счётчиков, а не запрошенный пользователем итоговый аудит каждого `PARTIAL`
после закрытия пакета. Новые reset/startup подпроверки закрывают только
указанные локальные пункты; ни одна из них не доказывает весь acceptance
соответствующего сценария. У оставшихся `PARTIAL` по-прежнему указаны
непроверенные ветви, естественные условия вызова, межмодульные связи,
физические шкалы или аппаратные эффекты.

В ходе сверки найдено и исправлено одно смысловое расхождение в `LOAD-01`:
`0x9294` — коэффициентная коррекция наполнения по давлению, а не базовая
карта ПЦН; базовая pressure-карта — `0x99A7`. Статус сценария остаётся
`PARTIAL`, поскольку базовая pressure lookup, естественная маршрутизация и
связь с конечным топливным событием пока не подтверждены на BIN.

После этой сверки добавлен TIMER1-05: при debugger-forced удержании PC в
watchdog-service loop наблюдались 101 Timer-1-path инкремент seeded `0x4A`,
пока single-bit latch оставался установленным; возобновлённый проход очистил
его. Сценарий `TIMER1-CADENCE-01` повторно сопоставлен с полным критерием:
эксперимент не держал естественную foreground-задачу и не измерял время или
deadline, поэтому остаётся `PARTIAL`. Остальные 42 `PARTIAL` не затронуты;
ledger по-прежнему 122 / 13 PASS / 43 PARTIAL / 51 OPEN / 15 прочих.

После этой промежуточной сверки пакет 2 получил reset-started vector
`STARTUP-EAL-01`: в default-input C509-L профиле EX0 принимается внутри
`SET_START_PSM` при живом startup call frame. `RESET-MAIN-01` остаётся
`PARTIAL`, поскольку сценарий ещё не прогнан на OpenJ7. Общие числа статусов не
изменились. Полный аудит всех `PARTIAL`, о котором просил пользователь,
выполнить после фактического закрытия пакета 2.

### Категоризация 15 строк «прочие» — 2026-11-01

Перепроверены полные ID сценарной таблицы в `CLONE_SPEC.md`. Эти строки имеют
составной, инвентаризационный или пользовательский итог вместо одного
нормализованного статуса; их нельзя автоматически считать PASS/PARTIAL/OPEN.

| Категория | Полные ID | Основание |
|---|---|---|
| Пользовательский scope OpenJ7 | `CUT-SCOPE-01`, `RAMCAP-01` | Явные требования пользователя, не переносимые как J7ESA reference behavior. |
| Source-derived / hypothesis | `LAUNCHCUT-01`, `MAP-FAULT-01`, `LCGATE-01`, `LCADAPT-01`, `INTERP-PACKED-01`, `CAL-01` | Контракт или инвентарь описан, но строка агрегирует несколько нерешённых acceptance-аспектов. |
| Составные evidence-итоги | `KNOCK-01`, `FUELCUT-01`, `HEATER-01`, `VECT-01`, `DA8-01`, `CHM-XWALK-01`, `EMU-01` | Имеются локальные reference/source результаты и отдельные незакрытые части; итог зависит от полного набора критериев. |

Реестр остаётся 122 уникальных строк: 13 PASS / 43 PARTIAL / 51 OPEN / 15
прочих. `MISFIRE-01` специально не включён в «прочие»: его `OPENJ7...`
префикс нормализован как OPEN в исходном аудите.

### Повторная проверка всех PARTIAL после выхода reset — 2026-11-02

После закрытия P1/P2 и локального выхода `reset-and-startup` повторно
сопоставлены с полным acceptance все 43 сценария `PARTIAL` из перечня выше.
Статусы не повышены: изменения этого пакета закрывают source-flow контракты и
локальные measured branch probes, но не добавляют новых natural/emulator-run,
сквозных топливно-угловых результатов или аппаратных измерений. В частности,
контракты `MOD00_FNDF24`, `MOD00_FN0105`, `MOD00_FN08F1` и `MOD00_FNCB05` не
подменяют непроверенные условия сценариев `RESET-BOOT-01`, `RESET-MAIN-01`,
`SHARED-STATE-RESET-01`, `DIAG-01` и `DIAG-LEN-*`.

Проверенный полный набор: `CHARGE-TEMP-01`, `FILL-PIPELINE-01`,
`SHARED-STATE-RESET-01`, `FUELCUT-THRESHOLD-01`,
`FUELCUT-THRESHOLD-PRODUCER-01`, `LOAD-01`, `FUELMASS-01`,
`INJ-IDLE-CORR-01`, `AFRTGT-01`, `IGN-01`, `IDLE-01`, `INJ-01`,
`FUELPUMP-01`, `FUELCOR-01`, `SHIFT-RIGHT-01`, `PAIR-ADD-SUB-01`,
`SIGN-ARITH-01`, `INTERP-BYTE-01`, `DIRECT62-HANDOFF-01`, `PERIOD-RATE-01`,
`SAFE-01`, `SENSOR-01`, `DRIVERDIAG-01`, `DIAG-01`, `MEM-01`,
`TIMER1-CADENCE-01`, `INT6-01`, `DIAG-LEN-01`, `DIAG-LEN-02`,
`DIAG-LEN-03`, `DIAG-LEN-04`, `DIAG-LEN-05`, `KNOCK-COEFF-01`,
`INT6-PARAM-PUBLISH-01`, `EMU-01`, `ADC4-CLASS-QUAL-01`,
`COOLANT-LINEAGE-01`, `ADC-BATCH-01`, `ADC7-CLAMP-01`, `RESET-BOOT-01`,
`DAD-ACQ-01`, `RESET-MAIN-01`, `DIAG-LEN-07`.

Итог после проверки: 122 строки — 13 PASS / 43 PARTIAL / 51 OPEN / 15 прочих;
это аудит актуальности статусов и acceptance, а не повторный запуск 43
эмуляторных/стендовых сценариев.
