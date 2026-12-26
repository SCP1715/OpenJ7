# MOD06 source census (исследовательский материал)

Этот файл является адресным исследовательским индексом, не нормативным
именованием функций. Нормативная спецификация ссылается на `MOD06_*` IDs.
Проверена закреплённая LGPLv3 исходная копия J7ESA v0.4.9. SHA-256:

| Файл | SHA-256 |
|---|---|
| `source/j7es.asm` | `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` |
| `source/j7es_macros.asm` | `3413F14C36630CDDE268668FA4A235F1076B1D24A619714A3ED2B1076F09B0A6` |

## Три call-site одного статического множителя

Макрос `CALC_INJ_STAT` встречается в трёх видимых местах основного листинга.
Он помещает пару `R0:R1` в `MD0:MD1`, константу `CODE[0x5F24..0x5F25]` в
`MD4:MD5`, ждёт завершения и забирает `MD2:MD3`. При 16×16 multiply это
средние 16 бит произведения; соответствующий программный контракт:
`floor(input * coefficient / 65536)` для unsigned пары и коэффициента.

| Адрес источника | Следующая публикация | Отличие маршрута |
|---|---|---|
| `source/j7es.asm:3968..4044` | raw pair `FF51..FF52`, correction lookups, final `F841..F842`, then selector route | Основной fuel-duration candidate; полный raw-результат `A071` записывается в `R2` и задаёт координату 32-точечного `A051`; далее addend/mode addition, lower bound и injector-disable gate |
| `source/j7es.asm:4350..4390` | pair `F993..F994`, затем отдельный compare continuation | Guarded selective pair path; own branch, zero clear, state gate и channel visitation order |
| `source/j7es.asm:8482..8535` | common target into `CM0..CM3` | Startup/common rearm branch; one target copied to all four normal-bank compare pairs |

Эти три маршрута нельзя объединять в один оператор длительности. Присутствие
общего множителя само по себе не доказывает одинаковый источник, режим,
единицу, channel assignment или естественную достижимость.

## Main candidate and correction path

- `source/j7es.asm:3732..3974`: seed-dependent candidate, conditional
  selection of `FAA3/FAA4`, two mutually exclusive output-pair destinations,
  ordered transient additions/subtraction, borrow-to-zero, and the
  `IDATA[0x2A].0` mode/half-scale decision.
- `source/j7es.asm:3967..4018`: static 16×16 multiplier, lookup at `A071`
  using `RPM_RT` and `GBC_RT`, raw result saved to `FAB1`, reduced diagnostic
  coordinate saved to `FAB2`, then raw result copied into bank-1 `R2` for the
  `A051` lookup. `A051` uses `index = A071 >> 3` and the low three bits as a
  Q8 interpolation fraction. Pair publication is at `F987..F988`, followed by
  ordered addends.
- `source/j7es.asm:4020..4044`: lower-bound selection, final disable override
  from `CODE[0x5F03].2`, and publication at `F841..F842`.
- `source/j7es_macros.asm:38..53`: MDU operand order and result extraction
  used by the static multiplier.

## Source-first closure of the MOD06 consumer path

Вектор `IE0` передаёт управление `IE0_0` (`source/j7es.asm:29..30,
1835..`); это тот же reference-image entry `0x08F1`, который указан в
function linkage. Поиск точного операнда `0F837h` по всем исходным `.asm`
нашёл только обращения в `j7es.asm`: reset очищает пару на строке 8332;
`IE0_0` публикует промежуточные значения на строках 3632, 3762 и 3777, затем
читает пару на строках 3785, 3824 и 3855. В основном маршруте строка 3762
публикует результат масштабирования, строка 3777 заменяет его нижней границей
при borrow, а строка 3785 читает уже ограниченную пару. Два других чтения
относятся к взаимоисключающим ветвям выбранного корректора.

В том же `IE0_0` выбранная пара проходит ветвление `FAA3/FAA4`, обновление
двух альтернативных промежуточных пар и их объединение, затем упорядоченные
сложение `F97B` и `F981`, вычитание `F98D` с переходом в ноль при borrow,
условное деление пополам, два коэффициентных преобразования, масштабирование
через `CODE[0x5F25:0x5F24]` и публикацию `FF51:FF52` (source lines
3732..3974). Далее выполняются `A071 → A051`, добавление `IDATA[0x50]`,
условное добавление `CODE[0x60D9]`, минимум `CODE[0x5FA8:0x5FA9]`, запрет
через `CODE[0x5F03].2` и публикация `F841:F842` (3975..4050). Следующий
участок вычисляет `floor(16*P/12) mod 65536`, использует `A558..A55F` route
mask и обновляет только разрешённые compare channels (4053..4162).

`F97B`, `F981` и `F98D` также имеют writers в других исходных модулях.
Контракт поэтому задаёт входом пары, видимые при их последовательном чтении
в `IE0_0`; он не обещает атомарный многобайтовый snapshot между writers.
Это определяет программное поведение для каждого состояния памяти и не
требует стендового подтверждения физического масштаба. OQ-INJ-001 закрывает
именно этот source-defined consumer flow; cadence и электрическое действие
compare outputs остаются отдельными границами Stage 4.

## Source-first closure of compare-route callers

Выборочная compare-публикация `F993:F994` находится в том же `IE0_0`, что и
основная fuel ветвь. При `Options.6=0` этот участок пропускается. При
`Options.6=1` и `RAM_28.5=1` пара очищается. Иначе складываются текущие
`F97B:F97C` и `F981:F982`: нулевая сумма очищает `F993:F994` и
`F87F.0`; ненулевая выставляет `F87F.0`, проходит собственный корректор и
публикует `F993:F994` (source lines 4285..4359). Результат этого вызова
масштабируется `floor(16*P/12) mod 65536`; ветви от `RAM_7C` и `P4` затем
обновляют разрешённые `CM0..CM3` через отдельные compare writes
(4388..4465). Это caller path и route selection из исходника, не
предположение о цилиндрах.

Стартовый/общий compare path расположен в `RESET_0` (source lines
8405..8534). Он обновляет состояние `F9A7.3`, прекращает маршрут при
`CODE[0x5F03].2`, ненулевом `F872` либо `RAM_23.0`, а иначе формирует
асинхронный кандидат из `F887:F888`, `CODE[0x7152]`, условной коррекции
`CODE[0x8C4E]`, `CODE[0x7208]` и `CODE[0x7A77]`. Ненулевой результат
ограничивается fixed-point корректором, складывается с `RAM_50`, проходит
`×16/÷12`, после чего общая цель записывается в `CM0..CM3` и все четыре
enable-бита устанавливаются. Это отдельный RESET_0 caller/ветвь, а не
продолжение selective `F993` route.

Переход остановки имеет два source-visible caller-а: `RESET_0` вызывает
`ENG_STOP` после достижения счётчиком `F87C` порога `CODE[0x60AA]`
(`j7es.asm:7956..7968`), а отдельная PSM-reset ветвь — в
`j7es.asm:12230..12239`. Полные эффекты `ENG_STOP`/`code_B334` и re-arm
`code_B304` перечислены в `SPEC-inj-004`; прямой caller `code_B304` находится
в `j7es_idling.asm:1006..1016` и проходит при `READ_ADC >= CODE[0x60CA]`.
Комментарий IDA к `code_B304` содержит дополнительный xref `code_D098+0x2A`,
но текущий source и candidate/reference listing по `0xD098..0xD0CF` показывают
записи XDATA, а не вызов `code_B304`; этот xref не засчитывается как caller
текущего образа.

Source-defined stop/re-arm effects теперь специфицированы. Первый естественный
capture/compare после re-arm остаётся незапущенным reset-started сценарием:
re-arm не назначает последующий producer и не восстанавливает compare state.
Физическая роль канала и полярность на плате в этот логический контракт не
входят.

## Compare-scale correction

The precise conversion at `source/j7es.asm:4045..4068` is not merely a ×16
offset. The code stages `16*P` as a 24-bit unsigned dividend, divides by
`12`, and retains only the low 16 quotient bits. Thus
`Q=floor(16*P/12) mod 65536`. The eight route bytes at `0xA558..0xA55F` are
read in the continuation at `source/j7es.asm:4081..4165`; bit 2 of the row
index is replaced by `IDATA[0x2A].0`. The per-channel inhibit gates and
explicit preload of `CCL1` from `IDATA[0x7C]` are visible in the same block.
No bank selection for `RMAP` occurs in the local path.

## Ignition and event records

- The source/descriptor crosswalk for maps `0x6AC8`, `0x6DC8`, `0x7877`,
  `0x8B00`, and `0x9194` and their candidate selectors is detailed in
  `CLONE_SPEC.md` under the source-derived ignition crosswalk. This census
  keeps it separate from the M86A CHM comparison.
- The raw dwell producer writes `F84D`, derives a scaled interval and builds
  four index/fraction records in `IDATA[0x80..0x8F]`; the later publication
  into scheduler slots `IDATA[0x10..0x17]` and the compare scheduler belong to
  MOD04 and are not evidence of physical dwell or spark timing.
- Stop/re-arm helpers are in `source/j7es.asm:13868..13942`; they alter EX6,
  internal gate state, `CMEN`, P4 latch and `IDATA[0x7C]`, but do not restore
  saved compare targets on re-arm.

## Start-phase byte lineage

`CODE[0x6061]` is copied unconditionally to `XDATA[0xFF47]` during reset
initialization (`source/j7es.asm:5080..5084`). A later path
(`source/j7es.asm:8295..8302`) tests bit 1 of the direct byte at `0x7A`:
when clear, it repeats the copy; when set, it skips the write and continues.
The two paths establish seed/update behavior only. The reference symbol
`DEV_FLAGS` aliases direct byte `0x7A`; this alias is intentionally absent from
the normative contract. The value's physical scale and scheduler use remain
unverified.

## Dwell-to-event record producer

The producer selects one of the descriptor-backed maps at `CODE[0x9194]` and
`CODE[0x8B00]` using bit 1 of `CODE[0x5F00]`, with speed at `IDATA[0x57]`
and voltage candidate at `XDATA[0xF978]`. It writes the raw lookup result to
`XDATA[0xF84D]`. The later stages multiply that byte by 21, shift the full
product right once, and publish the resulting 16-bit value to
`IDATA[0x44..0x45]` and `XDATA[0xFF58..0xFF59]`.

The event-correction stage forms
`(((direct[0x54] * CODE[0x605D]) >> 8) + direct[0x62]) mod 256`. Bit 3 of
direct byte `0x2A` chooses the correction pair at `XDATA[0xF94A..0xF94B]` or
`XDATA[0xFF49..0xFF4A]`. It then computes a high-byte product, caps the
intermediate at `0xFF`, scales it by `0x7B/256`, and uses `CODE[0x5ED0]` in a
threshold/division/lookup sequence to build four raw four-byte records at
`IDATA[0x80..0x8F]`. Source lines `10756..10970` describe this producer; the
later scheduler-slot publication is a MOD04 consumer. The byte records do not
establish physical dwell time, spark angle, or cylinder assignment.

Source code at `j7es.asm:10756..10970` fixes the local sequence: the 16×8-bit
pair multiply returns the high 16 bits of the unsigned product; the scaler is
clamped; division by six publishes quotient/remainder-derived state at
`F800/F801`; and a pointer loop writes records at `0x80, 0x84, 0x88, 0x8C`.
Each four-byte record is written while `EAL` is clear, after which `EAL` is
set. The 16-byte group is not one atomic publication, and this local block
does not save the previous interrupt-enable state. Each record's table reads
use the fixed base `0x5ED0` with data-dependent indices; the first read is
copied into the record, while the second is stored as the fourth record byte
through direct byte `0x01`. In this `RESET_0` foreground path, bank 0 is
selected by reset initialization (`j7es.asm:4559, 4647`); interrupt handlers
save and restore `PSW`, so this direct byte aliases active `R1`. The first
index is `(r-F801) mod 12`; the second is `r`, where `r` is the remainder
of division by 12 and `F801` is twice the remainder of division by 6. Thus both
indices are in `0..11`, and the lookup is confined to `CODE[0x5ED0..0x5EDB]`;
the trailing four zero bytes at `0x5EDC..0x5EDF` are not indexed by this path.
No explicit runtime bounds check is needed for these proven index domains. An
isolated, not-run source-oracle case is recorded as
`MOD06-ORACLE-EVENT-RECORD-01`; it is not a reference-BIN result.

## Exact-symbol writer census for direct byte `0x62`

`j7es_ram.asm` defines the source symbol at direct address `0x62`; MOD06
tracks this shared state as `MOD06_VAR27`. Search of the pinned source tree for
the exact symbol finds stores at `j7es.asm:8365, 8599, 8958, 9602, 9612,
9621, 9709, 9738, 10409, 10433, 10486, 10630, 19273, 19895, 19922` and
`j7es_idling.asm:205`. The stores at `10409, 10433, 10486` are separate stages
of one running-control continuation, not three independent functions. This is
a literal-symbol census; it does not rule out computed-pointer aliases or
writers introduced by unexpanded includes/macros.

| Source site(s) | Source-visible operation | Local control context | Remaining uncertainty |
|---|---|---|---|
| `j7es.asm:8365, 8599` | `XDATA[0xF8AF]` indexes `CODE[0x71A0]`; store lookup byte | Two separate foreground branches; store is skipped when direct byte `0x7A` bit 2 is set | Natural reachability/order relative to other writers |
| `j7es.asm:8958` | Add `UOZXX_2` to `CALC_DUOZ_REGXX` result; store | Guarded branch in running calculation | Caller cadence and same-cycle correction order |
| `j7es.asm:9602, 9612, 9621` | Copy target byte or move current byte one unsigned step toward it | `F844`/target comparison after `CLR_VARS_IDLE_to_OPER`, with direct byte `0x7A` bit 2 clear | Natural transitions and numeric unit of the step |
| `j7es.asm:9709` | Copy `UOZXX_2` | Fuel-cut continuation; skipped when direct byte `0x7A` bit 2 is set | Relation to stop/restart and other cycle writers |
| `j7es.asm:9738` | `RPM_RT_32` indexes `CODE[0x6FC4]`; store result | Separate guarded fallback branch; direct byte `0x7A` bit 2 clear | Natural frequency and precedence |
| `j7es.asm:10409, 10433, 10486` | Add `XDATA[0xF88F]`; clamp using `XDATA[0xF938]` and offset `0x0A`; conditionally slew toward `XDATA[0xF844]` | Running-control continuation. Additive stage requires direct byte `0x7A` bit 2 clear and bit 3 set; later stores are branch-dependent | Which stages execute in a natural call and the time/angle scale |
| `j7es.asm:10630` | Bound/update `XDATA[0xF8C1]` through helper `code_AD14`; store to both locations | Separate bounded-update route | Caller cadence and relation to event-builder instant |
| `j7es.asm:19273` | Read selected `XDATA[0xF706]`/`[0xF707]`; store and set direct byte `0x7A` bit 2 | Helper route selected by `R3==7`; source byte selected by bit `0x2F.7` | Natural request source and override lifetime |
| `j7es.asm:19895` | Store helper result | Return path of `code_E954`, which selects map/correction branches | Caller ordering and final same-cycle consumer |
| `j7es.asm:19922` | Subtract `XDATA[0xF802]` from emergency-map result; store | `code_E984`; skipped if bit `0x59` or direct byte `0x7A` bit 2 is set | Natural emergency route versus normal-map update |
| `j7es_idling.asm:205` | Sum local lookup/target, helper result and `XDATA[0xFF60]`; store | Idle-routine path | Call cadence and whether later foreground writers overwrite it |

Within the contiguous source route `0x3BFC..0x3DF7`, the bounded update at
`j7es.asm:10630` / listing address `0x3D56` is the final explicit direct-byte
`0x62` write before the record-builder entry: it reads `XDATA[0xF8C1]`, applies
the bounded helper using `CODE[0x607E]` and `XDATA[0xFAAB]`, then stores the
result to both `0x62` and `F8C1`. A scoped scan of that route found no later
direct `0x62` write or `@R0/@R1` access before the record builder. This is a
route-local source-order fact only; it does not identify the natural caller,
prove that this branch executes in the reference profile, or supersede the
other writers listed above.

The census establishes multiple source-level producers and conditional
overwrite paths, not a unique final writer. MOD04's event-record calculation
consumes this same byte as an addend; source order alone cannot identify the
winning producer or the instant when records are generated. Do not interpret
the byte as degrees or infer a physical angle scale from its source name.

## Неполнота source census

This is a targeted MOD06 path census, not proof that every computed or
indirect writer has been found. The complete source/include/macro-to-contract
closure remains a Phase 1 exit criterion. Dynamic acquisition order, exact
timebase, SFR bank, physical board revision and cylinder mapping need separate
evidence; they are intentionally not inferred from source labels or comments.
