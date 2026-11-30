# Реестр покрытия исходников контрактами OpenJ7

## Область и подтверждённые индексы

Это исследовательский реестр фазы 1, а не нормативная инструкция для
реализации. Первичный индекс — полный снимок `cmgt/j7esa` v0.4.9, commit
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`. Путь и граница доступа описаны в
начале `CLONE_SPEC.md`. Восстановленный listing остаётся вспомогательным
индексом; эмулятор используется для вопросов, где важна фактическая
наблюдаемость.

Подтверждённые структурные индексы:

| Индекс | Текущее состояние | Что подтверждает / не подтверждает |
|---|---|---|
| 22 assembly-файла в снимке | Проверено по include closure корневого `j7es.asm` | Все модули учтены; внешний `C509.MCU` отсутствует в pinned snapshot. Две локальные копии device include найдены в инструментах и совпадают по SHA-256 `D3C260F346934C5C86D5042435C421A2ECCB2C684D42EDBF07688B23DD19ED81`; одна из них позволила выполнить воспроизводимую ASEM-сборку кандидата. Их происхождение от исходной сборки BIN не доказано. Это не доказывает семантическое покрытие кода. |
| Build provenance | В pinned snapshot есть только `source/` с 22 `.asm` и README; `j7es.asm` включает внешний `C509.MCU`. ASEM-51 V1.3 с локальным include успешно собрал кандидат; listing crosswalk сопоставил 13 718 строк инструкций (25 889 байт), из них одна строка / три байта у вектора `0x0013` отличаются от reference BIN. Все 480 прямых вызовов в этом listing имеют разрешённый CODE target. Кандидат отличается от образа на 5 740 байт; 5 736 различий находятся на/выше `0x5F00`, а `0x5EF9` классифицирован как отличие конфигурационных данных (`00` в candidate / `01` в reference): первый слот дополнительных выходов включён только в reference. | Появилась широкая карта адресов машинных инструкций и адресов прямых вызовов для одной конфигурации, что ускоряет проверку процедур и переходов. Это не доказывает исходный toolchain, runtime-достижимость, все условные конфигурации или совпадение данных. Не классифицированы vector discrepancy и 5 736 различий верхней области; версии параметров сборки и происхождение опубликованного BIN остаются неизвестными. |
| 39 assembler macros | Повторно найдено 39 определений; 22 имеют 56 прямых вызовов вне тел макросов, ещё 2 встречаются только во вложенных вызовах; 15 нигде не вызваны | Проверены границы `MACRO…ENDM`, прямые и вложенные ссылки; это не preprocessor expansion dump и не доказывает outcome условных сборок или runtime reachability. Полная таблица ниже. |
| Повторный include census пакета 14 | 22 `.asm` в pinned snapshot; 22 root include directives: 21 локальный `.asm` и внешний `C509.MCU` | Сопоставление имён подтвердило, что все 21 локальный модуль включён напрямую и все 22 файла имеют запись в этом реестре. `C509.MCU` в снимке отсутствует. Это structural closure, не семантическое покрытие. |
| 197 function/vector entries | Все адреса присутствуют в behavior register; это подтверждено структурным аудитом | Имена/адреса покрыты как навигация; 971 direct call edges и root reachability не доказывают семантику, runtime reachability или определённость внешних единиц. |
| 1,733 conditional-site addresses | Все адреса упомянуты, есть outcome row на сайт | Это проверка наличия строки, а не правильности условия, обеих ветвей или естественного достижения. |
| Сценарный индекс | Исходные 112 строк обновлены до 122 уникальных scenario rows | Текущие 122 — рабочие сценарии проверки; PASS-prefix означает лишь узкий результат конкретной проверки, не покрытие всей функции. Пересчёт и статусы ведутся в `CLONE_SPEC.md`. |
| `RAM_CAPTURE_SUPPORT` | Зафиксированное значение сборки равно 1 | Следует проверить как исходный ROM-read путь, так и RAM-substitution path; четыре macro families имеют условные реализации, capture service включён условием. |

Поэтому исходные «197/112» сохранены как стартовые индексы, но актуальные
числа для контроля — 197/122. Семантический процент из этих чисел не выводится.

### Пакет 2: общий таймер возраста Launch-режима

Source census закрыл владельцев `IDATA[0x4A]`: startup/reinitialization
сбрасывают байт, foreground Launch-limit ветвь сбрасывает/запускает его и
читает таблицу по `floor(count/8)`, Timer 1 увеличивает только ненулевой счётчик
на каждом двадцатом serviced interrupt и насыщает его на `0xFF`. Это связывает
`SPEC-reset-005` с source-кандидатом `SPEC-lc-001` и объясняет счётчик в
`TIMER1-05`; временная метка `20 ms` из RAM-map остаётся неквалифицированной по
реальной частоте платы. Не закрывает общий `MOD02` state graph, natural route,
worst-case pass time или поведение независимой OpenJ7 LC-машины.

Второй межконтекстный alias, `IDATA[0x78]`, прослежен от CT1 overflow ISR
через Timer-1 timeout/reset paths к UART/HSP reset sites и foreground
`SEND_RPL`. Зафиксированы разные пороги `0x28`, `0x14`, `8`, `0x33`, два
независимых чтения в `SEND_RPL`, приоритет Timer-1/CT1 на одном уровне и
одноинструкционные границы сброса. Это закрывает source-level ownership данного
байта. Reset-started Keil-векторы теперь подтверждают естественный вход в CT1
vector `0x00DB` после UART-байта и рост `IDATA[0x78]`; это не квалифицирует
физическую cadence, достижение порога/повторное вооружение, совпадения событий
или общий граф MOD02/MOD07.

`TIMER1-09` добавляет reset-started наблюдение самого reference BIN: при
default no-crank входах выбраны и достигнуты anchors
`0x213E→0x219E→0x21D6→0x42E3→0x4663`; latch очищен до `0x213E`, а anchors
`0x43C6/0x45AF` в этом проходе пропущены. Это даёт динамическую проверку части
порядка foreground-stages, но не всех внутренних операций/guards и не
worst-case цикла.

`TIMER1-CADENCE-01` сводит полный программный reload-контракт: `TMOD=0x15`,
`PRSC=0xD5`, начальная загрузка `0xFACB`; при `TH1=0` ISR сохраняет остаток
`TL1` в 16-битном сложении с `0x00CB`, а при `TH1!=0` формирует базу `0xFBCA`.
Reference BIN показывает естественную low-byte ветвь и двадцать serviced
entries до latch; debugger-forced `TH1:TL1=0x0120` в `TIMER1-10` подтверждает high-byte
ветвь (`0xFBCC` на `0x0647`, после двух timer increments). Counts не равны
wall-time без квалифицированного `fOSC`, к тому же таймер остановлен на части
ISR; период, coalescing под нагрузкой и watchdog/deadline budget остаются
неизвестными. Сценарий остаётся `PARTIAL REFERENCE PASS`.

## Сопоставление первичных модулей

Модульная группировка ниже следует include closure; полный перечень файлов и
назначения для line-level прохода дополнительно записаны в source census в
`CLONE_SPEC.md`. Для каждого семейства статус `REVIEW` означает, что
существующие описания есть, но не пройден/не закрыт полный контрактный аудит.

| Исходное семейство | Контракты / разделы | Недостающие сведения | Как закрывать |
|---|---|---|---|
| Reset/vector и общий `j7es.asm` | Пакеты 2–11; behavior register; startup, main-loop, parser/dispatch и protocol crosswalk в `CLONE_SPEC.md`/`diagnostic-protocol-spec.md` | Полная причинность reset, все источники общего состояния, runtime-порядок foreground/ISR, естественная связь команд и выходов; wire timing и public profile identity | Источник задаёт root header/length/checksum gates и parser layout; одна RAM-mode пара OpenOLT побайтно совпала с внутренним маршрутом и response builder при указанных условиях. `DIAG-RX-01` остаётся не классифицированным. Новый `DIAG-FLOW-02` наблюдает reset-started `0x81` → ответ/checksum → активный `0x11` → WDTS reset-cause route без debugger-seed RAM/SFR в выбранном BIN/Keil-профиле. Не доказаны session close/reconnect, response completion до reset, физический K-Line и внешний protocol identity. Продолжить semantic range audit и natural negative/timing probes. `PARTIAL`. |
| `j7es_const.asm`, `j7es_calibr.asm` | Пакеты 5–10 и 13; калибровочные crosswalks и `.j7` профиль | Единицы, точные оси/границы, выбор профиля, связь каждой обязательной константы с runtime потребителем, формат/контроль записей | Для каждого входного descriptor дать storage/axes/scale/consumer; сверить профиль с BIN fixtures; значения без consumer/единиц оставить явно открытыми. `REVIEW`. |
| `j7es_macros.asm`, `j7es_funcs.asm` | Пакеты 2–10; таблица 39 macro expansions | Влияние вызова на регистры/флаги, bank/page, stack, условная компиляция и варианты вызова | Создать callsite census с preconditions/postconditions; отдельно проверить все expansions, branch outcomes и shared-state aliases. `REVIEW`. |
| `j7es_ram.asm`, `j7es_data_area.asm`, `ram_map.txt` | Пакеты 2 и 12; RAM lifecycle/capacity | Alias/overlay, владельцы и срок жизни state, ISR stack margin, linker-usable RAM и целевой pool budget | Сверить разметку с C509 memory map и final linker map; построить writers/readers/clearers; проверить worst-case stack/RAM в target сборке. `REVIEW`. |
| `j7es_ram_capture_m.asm`, `j7es_ram_capture_f.asm` | Пакеты 11–13; `ram-calibration-spec.md`, `j7-generator-spec.md` | Полная естественная протокольная достижимость, транзакции и одновременные карты, BIN/descriptor binding, default rollback | Проверить оба значения conditional selector; трассировать команду до фактического lookup; отдельно доказать несовпадающие профили `.j7`/OpenOLT/OpenJ7 и двубанковый RAM budget. `REVIEW`. |
| `j7es_hip9011_m.asm`, `j7es_hip9011_f.asm`; `tools/j7es-reference/j7es.asm` | Пакет 9; J7ESA knock path plus selected OpenJ7 misfire extension | J7ESA knock gates/input scale and correction-to-spark; J7ES event lookup scale/cadence, natural cadence and fitted lane→cylinder identity, DTC linkage, C509 cycle/RAM cost | J7ES source join now defines seven stability predicates, strict `FA75 > CODE[0x5FDB]` inhibit release, six sampling predicates, `CODE[0x9BC7]`, four lane selectors, `FA81 AND (FA0B OR FA1F)`, `FA78` wrap, saturating batch sum, `FA82/FAA1` packing, and the compare-event mask consumer. Expected values remain static/unexecuted. Keep provenance separate from J7ESA; resolve J7ESA ambiguities and measure target timing/RAM separately. `REVIEW`. |
| `j7es_hsp_m.asm`, `j7es_hsp_f.asm` | Пакет 11; `diagnostic-protocol-spec.md` | Принятый wire-frame, session, checksum, error response, timing, reset/reconnect | Отправляющий макрос вызывается, но длина 9 байт сама не доказывает формат; передача заменяет startup `A5 05` в первых двух байтах и не обновляет байты буфера 3–4. Receive-макрос разворачивается в UART ISR только за режимным gate. Пять BIN-векторов подтвердили mode-off control, закрытый gate, non-`EE` prefix и две ветви после debugger-seed; естественное включение режима, wire-назначение и полный протокол не подтверждены. Корневой обработчик задаёт формулу длины приёма, но не полный валидный кадр. Получить естественную пару запроса/ответа и matched negative controls; UART VTREG не считать физическим K-Line. `REVIEW`. |
| `j7es_out_pin.asm` | Пакеты 6 и 10; ignition/injection/output-driver contracts; three-slot auxiliary-option dispatcher | Полное событие compare→канал→driver→пин, polarity, timing, safe shutdown и fitted board profile; reference BIN enables first auxiliary-option byte `0x5EF9.0` while the assembled source default is zero | Зафиксированы три descriptor slots, порядок выбора route bits, два threshold/hysteresis маршрута и два map-bit маршрута, state hold/explicit clear distinction, `F999→F9A7/F9A8` composition, configuration overrides and serial call ordering. Equality at the first RPM threshold can inherit carry; boundary vectors remain required. Physical output and pump attribution are still not established. `PARTIAL`. |
| `j7es_lambda_nb.asm`, `j7es_lambda_wb.asm` | Пакет 8; lambda scenarios | Внешняя шкала/единицы, call cadence, полное включение/выключение, связь результата с топливным запросом | Сверить producers, guards, correction owner и fuel consumer; определить симуляторные stimuli для raw input, теплового состояния и adaptation reset. `REVIEW`. |
| `j7es_idling.asm`, `j7es_etm.asm` | Пакет 7; idle/start contract | Полные state transitions start→run→idle→stall, точка нагрузки, регулятор/anti-windup, физический смысл ETM bypass path | Разделить задающие режимы и исполнительные выходы; пройти source writers/consumers и call order; сверить измеряемые transitions в эмуляторе. `REVIEW`. |
| `j7es_map_f.asm`, `j7es_table_gbc.asm`, `j7es_dad.asm` | Пакеты 3 и 5; sensor and fuel/load chains | Физические единицы/ось, последовательность поправок, clamp/rounding, fail-safe значение и конечный потребитель | Объединить raw acquisition→conversion→filter→validity/fallback→axis coordinate→map→fuel request; дать числовые граничные векторы на каждом join. `REVIEW`. |
| `j7es_boost_control.asm` | Пакеты 5, 9 и 10; pressure/load/limit/actuator contracts | Реальный датчик/масштаб, enable conditions, управление выходом и ошибочная реакция | Проследить producer/control/limit/output отдельно; не считать board candidate подтверждённым без аппаратной ревизии и точечного reference trace. `REVIEW`. |
| Внешний `C509.MCU` и toolchain symbols | Пакеты 1–4, 6, 11, 12 | Версия исходного J7ESA toolchain не установлена. ASEM-51 V1.3 даёт сильную частичную source/BIN-карту, но не provenance; установленный Keil A51 `8.2.7.0` не принимает неизменённый `IFDEF` в pinned source. Keil C51 `9.60.7.0` — наиболее подтверждённый кандидат для новой OpenJ7-сборки, а не доказательство исходного компилятора; SDCC — отдельная альтернатива, не drop-in. В snapshot нет исходного `C509.MCU`, проекта и build-команд. | Искать исходные build metadata/device file в истории репозитория или сопоставимых release artifacts. Для OpenJ7 отдельно зафиксировать и квалифицировать compiler version, memory model, startup, register definitions, linker layout и flash programming path; не переносить их на J7ESA без доказательств. `BLOCKED BY BUILD-PROVENANCE`. |

### Результат прямого census макросов

В таблице перечислены все definitions, сгруппированные по файлу. Прямые
вызовы находятся вне тел макросов; вложенные ссылки отмечены отдельно.
Условные участки учитываются даже если неизвестно, выберет ли их конкретная
сборка. Это навигация для аудита expanded bytes, не листинг ассемблирования.

| Include-файл | Макросы и прямые call sites | Связанные контракты |
|---|---|---|
| `j7es_calibr.asm` | `INJ_SEQ` (1); `FCHARGE_TWAT_CONVERT_CALIBR` (1); `MULT_GBC_DTV` (1); `ADD_ALF_TIME` (1); `ADD_GBC_BY_RXX` (1); `UOZ_BASE_CALIBR` (1); `KUOZ_TWAT` (1); `DIN_CORR_UOZ_BY_ADD_FUEL_CALIBR` (1). Без прямого вызова: `RPM_CALIBR`, `FCHARGE_CALIBR`, `DAD_KGBC_CALIBR`, `DAD_CALIBR`, `CE_FUNC_CALIBR`, `CYL_VOLUME_CALIBR`, `DAD_GBC_KFILTER_CALIBR`, `DAD_EMUL_CALIBR`, `FCHARGE_FCORR_CALIBR`, `SPARK_TIME_CALIBR`, `UOZ_PRESSURE_CALIBR`, `ALF_PRESSURE_CALIBR`, `ALF_BASE_CALIBR`, `LAUNCH_CUTOFF_RPM_CALIBR`. | 5–9, 13; эти фактически вызываемые data macros нужны для BIN/address crosswalk. Неиспользуемое определение само по себе не является runtime-контрактом. |
| `j7es_hip9011_m.asm` | Прямые: `READ_CURRENT_KNOCK_ADC` (1), `HIP9011_INIT` (1), `HIP9011_SPI_PROG` (4). Вложенные: `HIP9011_SPI_PROG` (3), `HIP9011_SPI_PROG_AND_SLEEP` (4); последний не вызывается вне macro body. | 9; init/configuration и signal-processing call paths. |
| `j7es_hsp_m.asm` | `HSP_SEND_MSG` (1); `HSP_RI0_TI0` (1). | 11; serial service and transport boundary. |
| `j7es_macros.asm` | Прямые: `FIRMWARE_VERSION` (1), `INIT_DB_ZERO` (11), `FILL_NOP` (1), `GET_UOZ_XX` (2), `CALC_INJ_STAT` (3). Вложенный: `INIT_DB_ZERO` (1). Нет прямых/вложенных ссылок: `ALIGN_NOP`. | 2–10; initialization, padding, ignition selection and injection-state subpaths. |
| `j7es_ram_capture_m.asm` | Четыре lookup-семейства: индексированное чтение (9 прямых, 1 вложенный вызов), интерполяция по двум координатам (1), упакованный lookup (2), табличная интерполяция (10). Есть ещё 4 вложенных проверки selector; все 22 прямых и одна вложенная ссылка сведены в таблицу пакета 12. Активны 21 значение selector; `0x10` не имеет активного call site. | 11–13; legacy ROM/RAM substitution and capture-mode path. Таблица mode→CODE address/reader и обход 32×16/32×32 capture-пути — в `docs/ram-calibration-spec.md`. |

In total, 22 definitions are called directly at 56 source locations; two more
definitions (`HIP9011_SPI_PROG_AND_SLEEP`, `TEST_RAM_MODE`) are referenced only
from enclosing macro bodies. There are 13 nested call references. The other 15
definitions have no direct or nested invocation in any included source file;
do not attribute their emitted bytes or data tables to this configuration
without evidence of an external macro alias/generation step. Package 1 remains
`PARTIAL`: each direct and nested site still needs expansion/configuration
outcome and effect mapping, while the four RAM-selecting macro families need
both ROM and RAM variants reconciled to actual image bytes.

## Реестр контрактов и способы получения пробелов

Текущая сводка по пакетам исполнения находится в
`docs/specification-completion-plan.md`. Для этой фазы статус семантического
покрытия и статус emulator evidence ведутся раздельно.

В сводной строке ниже номера `group` для прерываний приведены как нулевые
индексы `x` пары `IP1.x/IP0.x`; в руководстве C509-L interrupt groups
нумеруются от 1 до 6, то есть номер группы равен `x+1`.

Для пакета 2 владелец подтвердил номинал кварца `16 MHz` на всех Январь 7.2.
Указания ниже на неизвестную «частоту кварца» относятся к фактическому `fOSC`
конкретного экземпляра, допуску, физическому периоду и сопоставлению платы с
эталонным BIN, а не к номиналу семейства.

| Пакет | Группа обязательных контрактов | Типичные незакрытые данные | Метод получения |
|---|---|---|---|
| 2 | Reset, память, ISR/фоновые задачи, watchdog | Максимальное время прохода foreground относительно watchdog; фактическое отклонение fOSC и привязка платы к BIN; marker RAM после отключения питания; полный граф общего состояния и stack budget | Family nominal `fOSC=16 MHz` is confirmed by the owner for all Январь 7.2; schematic exports omit the value, while instance tolerance and board/BIN pairing remain open. Reset-started vectors cover natural Timer 1 cadence and selected checksum/status paths; natural OWD/reset recovery, remaining startup and foreground deadlines, and watchdog margin are not qualified. The C509-L `ADCON1=0` profile implies `fADC=4 MHz`, above the documented 2-MHz ADC-clock limit. Full pinned-source and reference-BIN direct-CFG stack audits both produce 51 B against a 60-B raw window (9 B candidate headroom), with matching 197 common-function peaks and 20 root peaks; this is not runtime high-water or a target safety certificate. Shared marker bit `0x16`, reset sources, call/ISR interaction, and IDATA ownership/lifetimes remain only partly resolved. See `docs/spec/reset-and-startup/{SPEC.md,SOURCE-CENSUS.md}` and `docs/spec/OPEN-QUESTIONS.md` for the detailed evidence and blockers. |
| 3 | Sensors, signal trust, fallback | `ADC-BATCH-01`: selectors `00/01/04/08`; channel 3/5 gate at `0x5F00.4`; raw `F80C/F80B/F80D`; ADC4 direct and accumulated paths; `ADC4-CLASS-QUAL-01`; `DAD-ACQ-01`; AN0/KL15; gated P1/P4/P8/P5/P6 snapshot→`F8B3..F8B7` (P5→`F8B6`, SFR `0xF8`; P7 is SFR `0xDB`); wideband ADC request/table→`FF40`; reset-started AIN4/3/0/8→`F80B/C/D/E`. | `PARTIAL`. C509-L AIN→raw routes are simulator mappings, not proof of image/board pairing or sensor identity; virtual AIN0 bypasses the R11/124 KL15 divider (nominal ratio `6.81/(24.9+6.81)≈0.2148` to `P7.0`). ADC4 lifecycle is source-resolved: reset uses `CODE[0x6104]` to seed `TWAT/F99B/F9C7`, while later DAD processing updates `F99B` as charge-temperature model state. Literal `F9C8` census finds startup initialization and accumulated selector-4 publication writes, with no literal-address read; indirect/generic consumers remain open. Direct bit `0x44` has one visible EX0 producer and nine clear/MDU/read/test consumers. Forced `TCON.1` retry, a no-forced single pass, and a seeded sample-reuse route were observed in separate C509-L runs; these prove local control flow, not a physical edge or natural cadence. Remaining: filter initialization/reset contract; natural producer and cadence for bit `0x58`; exact board/image and connector mapping; wideband scale/input; P5 diagnostic consumer; complete invalid-signal/fallback/output chain. See `SENSOR-01`, `COOLANT-LINEAGE-01`, `ADC-BATCH-01`, and `DAD-ACQ-01`. | Correlate a known board revision to the exact image, then trace calibrated physical input→raw sample→filtered/state→diagnostic/fallback/output. Separately qualify natural gate cadence, wideband scale, P5 dispatch, and any indirect/generic `F9C8` consumer; do not infer signal identity from selectors or schematic candidates. |
| 4 | Crank/cam synchronization and angle scheduler | Runtime stop/re-enable state handling; supported wheel profile and natural baseline-refresh paths; phase-to-angle/TDC; board timer-wrap cadence; output-time conversion and channel mapping | Normalized in `docs/spec/crank-sync/{SPEC.md,resources.md,vectors.json}`: five draft Tier-A contracts, MOD04 resource IDs, and 18 hash-linked reference-BIN vector records. Cold-reset IDATA clear zeroes bank-3 `0x18..0x1F`; first accepted edge with initial state seeds capture and interval. Source-mapped `CC3−R2:R3→R0:R1` modulo-16 delta, phase-2/3 window `ceil(P/2) <= abs(D−2P) <= 2P` (only when doubled interval fits), phase-4 window `ceil(P/2) <= D <= min(0xFFFF,P+floor(P/2))`, and reject/overflow state branches. C509-L manual derives Timer 2 tick as `96/fOSC`; vectors separate configured edge, seeded classifier, natural synthetic-profile, slot and compare evidence. Source stop path clears EX6/gate, normal-bank `CMEN`, and `RAM_7C`, and writes `0xFF` to P4; re-arm does not restore CMEN or reseed the baseline. No dynamic reset-started stop/restart proof; physical profile, output mapping, and angle scale remain unqualified. |
| 5 | Fill/fuel request and map paths | Natural `F82E` writer, pressure-base lookup vectors, physical axes/scales, BIN edge vectors for every reader, state gates and same-cycle precedence | `docs/spec/load-fuel/{SPEC.md,resources.md,vectors.json}` now has five draft Tier-A contracts, 31 variable IDs, ten table IDs and 23 hash-verified BIN traces. Source analysis specifies row-major 16×16/32×16/32×32 addressing, Q4 bilinear weights and `/256` truncation, exact throttle RAM-overlay gate (`XDATA[0xF832] == 3`), Q8 multiplier/quantizer formula, and fill/RPM nibble order. The record set has eight seeded throttle observations, nine coefficient/division continuations, four temperature-route probes and two quantizer points (zero-output and saturated); pressure-base, reader-boundary, borrow, nonzero unsaturated, cap-boundary and natural-route vectors remain absent. For the reference BIN, bytes `AF 00 C3` mean runtime minimum `0x00AF` and step `0xC3`, distinct from the source word literal notation. Base surfaces are `0x75EF`/`0x99A7`; correction surfaces are `0x7CF7`/`0x9294`. Natural `F82E` writer, physical axes, natural gates and same-cycle fuel consumer remain open; `F808→FF48` is separate idle airflow. No scenario status changed. |
| 6 | Injection/spark calculations and compare scheduling | Duration/timer scale, channel mapping, active bank, natural event and stop/re-arm behavior | Source now joins the candidate duration correction order through `F841..F842`, the 16× compare offset and `0xA558` channel selection, with per-channel direct gates and normal-map CM/P4 writes. `ENG_STOP→code_B334` still maps to EX6/gate disable, `CMEN=0` in the normal map, `P4` latch `0xFF`, and `RAM_7C=0`; re-arm does not restore compare values/enables. `INJ-01`/`FUELPIPELINE-01` still require reset-started natural gates, RMAP/CMSEL capture, timer-unit conversion, pin/driver qualification and the first natural event. |
| 7 | Start/run/idle/transition state machines | Entry/exit guards, target curves, controller history/load response, idle-airflow input and actuator handoff | Source model is consolidated as MOD08 in `docs/spec/start-idle/`: two start-fuel routes, independent exit guards, caller bounds/state clear, adaptation reset predicates, 128-sample sum, `/128` truncation, equality-only `F851==0x80` and the 256-call repeat boundary. `XDATA[0xFF48]` remains a raw sample with unknown physical scale. `IDLE-ADAPT-01` lists byte checkpoints but has no reference-BIN vector. Restart/start-to-idle activation, natural call cadence, physical scale, and P6 output remain to be qualified. |
| 8 | Lambda correction/adaptation | Raw `0xFF40` physical source/scale, natural cadence and writer precedence | Normalized under `docs/spec/mixture-adaptation/` (MOD09): six source contracts, 30 state IDs, 22 table IDs, exact Q4 `/256` reader and signed result clamp, neutral page clear, two distinct indexed writers, and the static fuel-duration join. Nine arithmetic/source-oracle examples are explicitly unrun. Next: qualify natural callers, page-write precedence, coordinates and consumer timing, raw sensor lineage, and physical scale; source facts remain separate from emulator outcomes. |
| 9 | Knock, cut, launch, misfire | Natural LC exit, knock-to-spark effect, cut release, J7ES eligibility/cadence, lane-to-cylinder map, detector time/RAM | Normalized as MOD10 in `docs/spec/protections/`: six draft contracts, 36 state/interface IDs, 22 calibration/resource IDs, eight Tier-A questions, ten source/integer oracle examples and 16 unrun dynamic acceptance tasks. J7ES source maps seven stability predicates and six sampling predicates through lookup, four lanes, gate, batch aggregation, threshold/status and compare-event suppression. No reference-BIN vector was run or scenario promoted; physical scale, natural cadence, board/channel mapping, C509 cost, knock-to-spark path and J7ESA compatibility remain open. |
| 10 | Heater, pump, auxiliary outputs | Board revision, active polarity, command timing, loaded output, DTC policy | Normalized as MOD11 in `docs/spec/output-drivers/`: six draft contracts, 24 state/interface IDs, 11 reference/calibration IDs, eight Tier-A questions, ten unrun source oracles and 16 unrun dynamic acceptance tasks. The user-confirmed upstream heater model is separated from J7ESA ADC/publication chains; the three-slot evaluator, merged two-group publisher and gated four-byte diagnostic read are specified at source-write level. No exact board/image link, output latch, pump state, heater cadence or fault-bit mapping has been established. |
| 11 | Standard/J7ESA/SMS_v3/OpenOLT protocols | Standard January 7.2 wire contract, natural J7ESA session and UART timing, SMS_v3 field-scale match, OpenOLT read/write boundaries and recovery | `docs/spec/diagnostics/SOURCE-CENSUS.md` now pins the UART init, receive/transmit ISR, validator, dispatcher, record builders and included sentinel route to the LGPL snapshot; `docs/diagnostic-protocol-spec.md` keeps four external/internal profiles separate. MOD07 holds nine draft contracts and 20 selected-field BIN vectors, none a complete natural session. One OpenOLT RAM-mode pair matches the source builder only with the internal gate already active. Standard January 7.2 remains OPEN; J7ESA, OpenOLT/SMS_v3 and native RAM remain PARTIAL. |
| 12 | RAM maps/A2L/live edits | Minimum map set, full target RAM budget, atomic publication/time | Added MOD12 contracts for descriptors, two-bank sizing, cold-load/publication, consistent readers, staged transactions, legacy one-page compatibility and A2L binding. The C509-L manual confirms 3 KiB XRAM at `0xF400..0xFFFF`, overlapping external XDATA; current C509 scaffold reserves one 1-KiB pool plus fixed XRAM objects and does not prove the full map. J7ESA exposes one selected 256-byte page and bypasses it for 32×16/32×32 readers. Pressure base-fill `0x99A7` is structurally 16×16 RPM × pressure with truncating bilinear interpolation; idle crosswalk includes temperature mixture and separate actuator/spark curves. Seven OQ-RAM items remain: descriptor completeness, exact linker/high-water, snapshot/commit cost, source defaults/fallback, wire integration and extra-RAM profile. No scenario status changed. |
| 13 | `.j7`/A2L sidecars | Checksum algorithms, version-7 extension, opaque record defaults, storage codes 2..6, axes, compare-ID interoperability, address binding, wider CTP family | MOD13 draft in `docs/spec/calibration-formats/`: seven contracts, 12 resource IDs, seven source oracles, seven target acceptance cases, two completed corpus framing/profile checks. Ecusystems source review narrows `compare ID` to a manually generated tick-seeded pseudo-random key plus a first-match lookup, but neither uniqueness nor complete sync behavior is proven. Checksum and independent CTPro save/reopen remain open; `.j5`/`.b54` are not claimed supported. See `OQ-FMT-001..009`. |
| 14–15 | Cross-contract closure, independent audit and CHM | Conflicting facts, unresolved owner decisions, normative/evidence drift | Crosswalk lint; source closure check; emulator vectors only for material ambiguities; independent CleanRoom and CHM build/review after freeze. |

Timer-1/foreground handoff scenario addendum: a reset-started forced C509-L
vector now confirms interrupt entry after the wait test at `0x212D` and before
the clear at `0x2130`; the pending bit remained set through the handler and was
then cleared by the already-starting pass. Static source xrefs also close the
direct owner set: startup seeds divider `RAM_46` and clears pending bit `0x48`,
Timer 1 is the only runtime setter, foreground clears it at admission, and the
ordinary tail mirrors it into `XDATA[0xF9C2].0` without clearing the latch. A
late set can make that mirror one pass stale but does not drop the pending event.
See `TIMER1-CADENCE-01` and `TIMER1-10` in `vectors.json` and
`SOURCE-CENSUS.md`. Natural coincidence rate, sustained-load repeated releases,
elapsed period, and watchdog margin remain open; package 2 is still `PARTIAL`.

The separate direct bit `0x3F` (`IDATA[0x27].7`) is traced in
`SPEC-reset-005`, `TIMER1-07`, and `TIMER1-08`: the listing places its Timer-1
set at `0x07B6` and foreground sample/clear at `0xB29B/0xB2A1`. TIMER1-07
establishes vector order but cannot distinguish a new set from the seeded bit.
TIMER1-08 clears the bit at the vector as a debugger-only discriminator, then
observes the ISR set it and the resumed foreground clear it. The controlled
replay demonstrates a local lost-update sequence; it does not establish the
flag's natural event frequency, branch/call context, or downstream purpose and
does not close package 2 or promote `TIMER1-CADENCE-01`.

ADC4 lifecycle correction for package 3: the reset path uses the
coolant-temperature calibration at `0x6104..0x6124` and seeds `TWAT`,
`XDATA[0xF99B]`, and `XDATA[0xF9C7]`. The constants name `F99B` as the charge-
temperature state; a later DAD update reads that byte as prior state, applies
the load-selected target and `CODE[0x5F07]` filter, then publishes the updated
state to `F99B/F99A`. The paths therefore describe initialization and runtime
model state, not competing direct sensor labels. This resolves the source-level
lifecycle ambiguity but not ADC4's physical connector identity or the
board/image pairing. A literal-address census finds two XDATA writes to
`F9C8`: startup initialization and the accumulated selector-4 publication;
there is no literal-address read in the pinned assembly text. Computed or
indirect access and generic diagnostic/capture consumers remain unqualified.
See `CLONE_SPEC.md` and `docs/phase1-cross-contract-matrix.md` for the detailed
cross-contract record.

Reset-started reference-simulator qualification now confirms the five direct
lookup vectors `00/07/08/F8/FF` through raw `F80B`, internal `IDATA[0x49]`,
and both current XDATA stores `F99B/F9C7`. A capture at `PC=0xFF001F05` is
pre-publication; five instruction steps to `0xFF001F10` expose the current
stores. This closes only the direct conversion subtest, not physical input
identity, accumulated-path cadence, or downstream consumer behavior. Exact
probe hashes and reproduction files are listed in `CLONE_SPEC.md`.

The reset-started ADC4 trace also confirms one natural 32-pass window at
AIN4=`0.8 V`: raw `0x28` accumulates from zero through `31 × 0x28`, the boundary
enters the conversion path with `F812=0` and sum `0x0500`, and the next
acquisition entry starts with counter/sum zero. A matched run confirms the
subsequent `F9C8=0x72` publication. This qualifies only that ADC4 count-window
profile; elapsed-time cadence, combined selectors, other consumers, and
physical signal assignment remain open. Exact hashes are in `CLONE_SPEC.md`.

### Пакет 2: уточнённая композиция стека

Root/CFG проход по одной ASEM-конфигурации уточнил прежнюю 108-байтовую
огибающую до 67 байт: foreground ≤20; уровень EX0 ≤20; serial/COMSET ≤6;
Timer 1/CT1F ≤9; EX6/EX1 ≤4 локальных байта; плюс четыре двухбайтовых
аппаратных кадра. Локальные вклады и interrupt frames учитываются раздельно.
Serial-path CFG даёт максимум 6 явно сохранённых байт: четыре в receive
ветви и ещё два временно для DPH/DPL; в HSP-маршруте сохранённые регистры
восстанавливаются до перехода в transmit-маршрут. Timer 1 локально достигает
9 байт на единственном прямом пути: шесть сохранений при входе, два байта
адреса возврата и одно временное сохранение в вызываемой `INIT_RSV_BUF`;
вместе с двухбайтовым аппаратным кадром это 11 байт на этом пути. При
`SP=0xC3` источник доходит до `SP=0xCE`. Это по-прежнему агрегированная
консервативная композиция, превышающая сырое 60-байтовое окно на 7 байт.
Если на пути при `EAL=1` входит разрешённый источником EX6 уровня 3, его
аппаратный кадр и четыре сохранения дают 17 байт в сумме (`SP=0xD4`); EX6 не
открывает дальнейшее вложение. Это условный source-path минимум, не естественный
BIN-вектор. Агрегат не измеряет high-water, а совпадение всех локальных
максимумов под вложением ещё не установлено. Нужны полная проверка
vector/chunk reachability, `EAL`-окон, профилей макросов и косвенных IDATA
lifetime.

The reset-started `STARTUP-EAL-STACK-01` probe adds one measured stack
checkpoint on the early EX0 route: `SP=0xC7` at reference-BIN `PC=0x08F1`, then
`SP=0xCD` at `0x0900` after six saves, while the startup `LCALL` and interrupt
return frames remain live. The 10-byte occupancy from `SP=0xC3` is a path
observation, not a maximum or a safety certificate; the CFG/nesting/lifetime
join remains open.

Машинные строки hash-pinned ASEM listing дают 28 явных `SETB EAL` для этой
expansion: 3 в Timer 1, 10 в EX0, одно позднее общее startup-разрешение
`0x212B` и 14 других адресов (`0x2218`, `0x22E3`, `0x2330`, `0x30EE`, `0x3DED`, `0x3F15`,
`0x4A69`, `0xAB86`, `0xAD21`, `0xAD6F`, `0xADB7`, `0xB29D`, `0xB58A`, `0xB67E`).
Ещё два set-sites записывают тот же бит как `IEN0.7` (`0xE12B`, `0xE460`); есть
34 прямых clear-sites и data-dependent restore `MOV EAL,C` в `0xDDA3` после
snapshot в `PSW.1` по `0xDD7E`. Прямой записи целого байта `IEN0/IE` в listing
нет. Writer census закрыт только для этой expansion; stack budget всё ещё
требует соединить достижимость, caller-depth, priority nesting и indirect-IDATA
lifetimes.

Textual audit of the five active include units reconciles that result: 32
`CLR EAL` plus two `CLR IEN0.7`, and 28 `SETB EAL` plus two `SETB IEN0.7`;
the one-wire `MOV EAL,C` restore is a separate saved-state path. No active-source
whole-byte `MOV IEN0/IE` store was found. This closes the syntax-level writer
inventory for this pinned snapshot, not path-sensitive reachability, effective
interrupt-off durations, or total nesting/high-water.

EAL-window проход уточнил только места маскирования: Timer 1 содержит пары
`0x062C..0x0645`, `0x0860..0x0873`, `0x089A..0x08B0`; каждое окно наступает
после шести сохранений Timer 1 и не содержит дополнительного `PUSH`/`LCALL`.
Восемь байт здесь — аппаратный кадр плюс шесть entry-save; это не включает
позднейшее расширение вызовного пути в `0x06B6`. Адрес `0x0CBF..0x0CC6` относится к
EX0 (`IE0_0`, vector `0x0003`), а не к serial. В EX0 listing показывает десять
EAL-маскированных интервалов: `0x0CBF`, `0x1615`, `0x1638`, `0x165B`, `0x167E`,
`0x16F8`, `0x1800`, `0x1824`, `0x1848`, `0x186C`; на каждом шесть entry-save
и двухбайтовый аппаратный кадр дают 8 байт локального вклада. Это не максимум
всего обработчика. Serial vector `0x0023` переходит к `RI0_TI0_0` в `0xCB05`.
Интервал `0x4A5C..0x4A69` принадлежит
`CALC_ETM_PWM_PARAM`: его локальные сохранения уже сняты, внутренние вызовы
завершены, остаётся двухбайтовый возврат от вызова в `0x3C07`; COMSET vector
начинается в `0x4A6C`. Это исправляет прежнюю ошибочную атрибуцию и уточняет
локальную глубину отдельных маскированных путей. Однако соединение всех
максимумов с разрешёнными точками вложения ещё не завершено: 67-байтовая
композиция остаётся over-approximation, а контракт безопасности стека открыт;
детали — в `CLONE_SPEC.md`.

The foreground `SETB EAL 0x3DED` path to `CLR EAL 0x3F09` has four call sites
in its 155-row post-enable segment. All four targets are leaf routines with no
`PUSH`, so its local synchronous callee contribution is one two-byte return
frame at a time; ISR overlap is still excluded.

Path-sensitive spot check at foreground `SETB EAL 0x3F15` separates its
repeated scan loop from its completion route. For `R0 != 0x90`, the branch at
`0x3F1D` returns to `0x3E88`; the loop reaches `CLR EAL` at `0x3F09`, writes
four bytes, and re-enables EAL. `R0` starts at `0x80` and advances by four for
each of four groups. The 77 emitted instruction rows have forward-only paths
of 59–73 executed instructions through the clear, with no direct call or
`PUSH`; each of the three nonterminal re-entry intervals is 62–76 instructions
from EAL enable to clear. For `R0 == 0x90`, control continues at `0x3F20` with
EAL still enabled. These are instruction counts, not state cycles. A follow-up
hash-pinned listing CFG pass finds possible first-clear sites at `0x2212` and
`0x45F1`, 33 direct call sites, five caller-side `PUSH` sites, and five `POP`
sites on the continuation. Its intraprocedural path state sees at most two
explicit save bytes or one two-byte return frame at a time, but deliberately excludes callee
bodies; the reachable `DIAG_SSM` call at `0x43D1` itself briefly masks and
reenables EAL. This narrows the unresolved route without establishing a complete
stack or deadline bound. It is not a scenario result or package exit: package 2
remains `PARTIAL`. Exact listing identity, parser coverage, limits, and
unresolved composition are in `docs/spec/reset-and-startup/SOURCE-CENSUS.md`.

Startup nesting is partially observed. Both startup branches set `SP=0xC3`
before their first `LCALL`, and conditional gate `0x20A6` calls `SET_START_PSM`
when `XDATA[0xF8C2] != 0x55` and (`RAM_22.6` or `XDATA[0xF9C2].1`) is set.
The reset-started reference-BIN trace `STARTUP-EAL-01` confirms the
invalid-sentinel route in the default-input C509-L profile (`F8C2=0`, `F9C2=2`,
`IDATA[0xAB]=0`). At `0xADB9`, EAL is set with `SP=0xC5`; the first observed
vector is EX0 at `0x0003` with `SP=0xC7`. Stack bytes reconstruct caller return
`0x20A9` and interrupted PC `0xADBB`, placing EX0 within the helper's WDT/SWDT
poll loop. The trace confirms startup/ISR overlap for that simulator run, not
the preceding physical P3.2 event or other reset/build profiles.

The helper polls `USSM`/`PSM` equality twice, loads a temperature-indexed target
between waits, and services both watchdog controls. It does not clear EAL;
mainline to `0x212B` also has no EAL clear, so interrupts remain enabled across
the remaining startup path except during ISR critical sections. After `RET`,
the `LCALL` frame is removed and SP returns to `0xC3`. The 20-byte static
direct-call ceiling does not bound a combined startup-plus-ISR maximum; neither
the 67-byte root-specific composition nor the 108-byte unconstrained arithmetic
is a path-sensitive high-water. Full nesting and lifetime proof remains open.

Порядок source-side interrupt enable уточнён по listing: сначала очищаются
`S0CON/TCON/IEN3`, затем задаются `IP1/IP0`, `INIT_S0` устанавливает `ES0` при
выключенном `EAL`, после чего запускается Timer 1 и выставляются `EX0/ET1/EX1`.
На условной ветви `CODE[0x5F00].0` устанавливается COMSET `IEN2.4`; далее обе
ветви включают `EX6` и последним общий `EAL`. Reference-BIN `IEN0=0x9D`
подтверждает только конечный IEN0-набор, не пошаговую идентичность listing и
BIN. `STARTUP-EAL-01` records the first observed vector before the common
enable; compare/capture pending state and vector behavior after that common
enable remain unqualified.

Приоритеты из заданных `IP1=0x2C`/`IP0=0x34` теперь сведены по битовым парам
C509-L: EX0 — уровень 0, UART0 и условный COMSET — 1, Timer 1/ECT1 — 2, EX1 и
EX6 — 3. При `EAL=1` это ограничивает вложение цепочкой не длиннее одного
активного обработчика на каждом уровне; одноуровневые источники не вкладываются
друг в друга. Значит, четыре аппаратных входа занимают 8 байт PC-кадров, либо
10 байт вместе с живым startup `LCALL` раннего EAL-маршрута. Это уточняет
приоритетно совместимую форму вложения. `STARTUP-EAL-NEST-01` теперь
подтверждает forced-вложение четырёх уровней в Keil C509-L reference-image
модели (`SP=C7/CA/CC/CE`); после возврата EX1 Timer 1 продолжает пролог до
`SP=D2` (15 байт от `C3`) на `PC=0x062C`, где трасса заканчивается. Это не
естественная достижимость/совпадение событий и не полный stack high-water.
На UART0-векторе `IDATA[0xC8]=0xC0` и
`0xC9..0xCA=0x08F3` совместно со single-step trace атрибутируют дополнительный
байт к первому `PUSH PSW` в EX0 по `0x08F1`; более поздняя точка `SP=D2`
складывается из живых startup/interrupt frames и шести Timer-1 saves, тогда как
EX1 frame к этому моменту уже возвращён. Программный stack high-water остаётся
открытым.

Синтаксическое пересечение прямых RAM/битовых ссылок обработчика вектора
Timer 1 (`0x001B`) с остальной reset-owned областью дало 15 кандидатов на
общий state (битовые адреса
`0x3F`, `0x43`, `0x45`, `0x48`, `0x56`, `0x79`, `0x7A`, `0x7B`, `0x7D`,
`0x7E`; байты `0x4A`, `0x78`, `0x79`, `0x7B`, `0x7C`). `0x00` исключён до
PSW-qualified проверки регистровых банков. В спецификации зафиксированы
направления чтения/записи, где они очевидны из инструкций; это ещё не полный
writer-reader graph: достижимость, порядок переходов и atomicity остаются
открытыми. См. `CLONE_SPEC.md`, “Candidate shared-state set across interrupt
and foreground contexts”. Расширение прохода на все 22 `.asm`-файла
подтвердило дополнительные межмодульные ссылки: ADC selector-6 path sets bit
`0x43`; speed-threshold path sets bit `0x45` and idle-control clears it; HSP
send/receive paths clear bit `0x7B` and reset byte `0x78`. Объявления RAM-
адресов в отдельной таблице не считались runtime-доступами.
Отдельный root-source проход по семи interrupt-векторам добавил обращения из
`0x0003` (читает bits `0x45`/`0x56` и byte `0x7C`), `0x0023` (изменяет bits
`0x79`/`0x7A`/`0x7B` и byte `0x78`) и однокомандного `0x00DB` (увеличивает
byte `0x78`). Vector `0x0013` здесь остаётся source candidate, поскольку
reference BIN содержит `RETI`; результаты сведены в таблицу спецификации.
Для bit `0x3F` найден точный Timer 1 producer `0x07B6` и foreground
snapshot/clear `0xB299..0xB2A1`: чтение защищено `EAL`, но очистка выполняется
после его включения. `TIMER1-07/08` в контролируемых прогонах подтверждают
локальный vector/publish/clear interleaving и потерю новой установки; TIMER1-08
различает её debugger-only очисткой у вектора. Естественная достижимость,
частота события и downstream purpose остаются открытыми.

Для bit `0x45` scan 22 modules и interrupt roots дал полный видимый writer set:
threshold compare stores the carry for `CODE[0x60E0] < current-RPM byte`, and
the idle-control route clears it. Timer 1, vector `0x0003`, and foreground
paths read it. Candidate listing anchors are `0x4163` and `0xAD0F`; operand
scale and natural branch reachability remain open.

For bit `0x56`, the all-module scan and interrupt-root sweep found four
foreground writer instructions: clear at candidate listing `0x2F2F`, sets at
`0x318E`, `0x38BF`, and `0x3AEB`. Source-local guards and their referenced
calibration/XDATA operands are described in `CLONE_SPEC.md`. Timer 1, vector
`0x0003`, and foreground paths read the bit; no other writer was found.
Single-bit instructions are indivisible, while natural reachability, shared
meaning, and cross-context ordering remain open.

The remaining Timer-1-intersecting bit field (`0x79`, `0x7A`, `0x7B`, `0x7D`,
`0x7E`) and direct-byte set (`0x4A`, `0x78`, `0x79`, `0x7B`, `0x7C`) now have
source-visible writer/reader roles cross-referenced across the 22 modules and
interrupt roots. Same-numbered bit and byte addresses are kept separate; in
particular direct byte `0x7E` is not the backing byte of bit `0x7E`. See the
shared-state subsection in `CLONE_SPEC.md`. Units, full execution ordering,
and natural overlap remain open, so package 2 stays `PARTIAL`.

Direct-byte follow-up: `0x4A` is a Timer 1 saturating update plus guarded
foreground reset/first-step update; `0x78` is incremented by the compare-timer
overflow and Timer 1 paths, reset by serial service, and read by response
selection. Their byte-level thresholds and reset conditions are in the spec;
semantic identity and natural interleaving remain unqualified.

### Пакет 2: уточнение порядка фоновой работы по первоисточнику

Подробная source-order таблица из `CLONE_SPEC.md` теперь вынесена в основной
контракт `docs/spec/reset-and-startup/SPEC.md` как одиннадцать упорядоченных
стадий с guards, ключевыми публикациями и границей terminal reset. Она
перечисляет условный порядок: launch/load и сенсорная выборка;
обновление состояния и расчёт фаз/углов; временные и вспомогательные
запросы; расход топлива и состояние движения; диагностика скорости и
обучение смеси; диагностика устройств/ошибок и CE; обработка сообщений;
снимок P1/P4/P8/P5/P6; обновление состояния выходов и возврат к ожиданию.
Командованный reset выделен как отдельный терминальный путь до обычного
снимка портов. Это сужает неизвестность исходного порядка, но не доказывает
сопоставление меток с адресами эталонного BIN, фактическую частоту/длительность
вызовов, достижение каждой ветви либо полный граф владельцев и читателей
общего состояния. Поэтому пакет 2 остаётся `PARTIAL`.

Позднейшая байтовая сверка уточнила границу: 23-байтовая последовательность
на BIN-адресе `0x212D` точно совпадает с исходниковым wait/release-префиксом
(проверка записана в `CLONE_SPEC.md`). Следовательно, адрес входа этого
локального фрагмента больше не считается несопоставленным. Это не заменяет
отсутствующую глобальную карту сборки и не квалифицирует тайминг, слияние
событий или остальные блоки цикла.

Уточнено владение двумя состояниями, публикуемыми этим префиксом: бит
`0x59` → snapshot `0x61` связывает режимные переходы/выбор idle-коррекции
с отдельным idle-control модулем; бит `0x5D` → snapshot `0x63` связывает
RPM-зависимую зону детонации с ветвями коррекции и обучения. Для пары не
доказана атомарная публикация при возможном прерывании между копиями.
Полный lexical census literal bit operands по 22 `.asm`: у источников `0x59`
и `0x5D` соответственно 27/8 ссылок с 7/3 явными writers; у snapshots `0x61`
и `0x63` — 4/3 ссылок, включая по одному scheduler writer и 3/2 consumers.
Целевой поиск raw numeric bit operands `59h/5Dh/61h/63h` не нашёл отдельных
алиасных инструкций. Это замыкает только явные текстовые ссылки этой пары, не
computed bit-address updates, ветвевую достижимость либо граф остальных состояний.
Это сужает граф владельцев, но не закрывает его полностью: прочие общие
состояния, порядок всех writers/readers и linker/stack budget остаются
открытыми; пакет 2 остаётся `PARTIAL`.

Сверен контракт причин сброса по первоисточнику и руководству C509-L:
аппаратные `WDTS` (`IP0.6`) и `OWDS` (`IP0.7`) различаются, но прошивка
ветвится только по `WDTS`. При `WDTS=1` поздняя проверка сравнивает
`XDATA[0xF9B0]` с `0x55` и при несовпадении устанавливает бит `0x22.5`;
общий хвост затем записывает `IP0=0x34`, очищая оба флага. Поэтому OWD не
имеет отдельной программной ветви, а при одновременно сохранённом `WDTS`
выбирается WDTS-путь. Управляемый WDT-вектор уже наблюдал `IP0=0x40` на
входе reset handler; естественный OWD reset не был получен в µVision.
Формулировка добавлена в контракт и сценарий `RESET-BOOT-01`; это уточнение
oracle, а не новое прохождение сценария. Источник аппаратной семантики —
руководство Infineon C509-L, а программной — закреплённый листинг J7ESA.

Отдельно прослежен исходниковый lifecycle маркеров старта/остановки:
ранний сброс `0xF9C2`, проверка `0xF8C2` и внутреннего байта `0xAB`, условный
`0xF9C2.1`, обход либо выполнение контрольной суммы, установка `0xF8C2=0x55`
до 20-мс ожидания, а на пути останова — очистка `0xF8C2`, запись `0xA5` в
`0xAB` и watchdog-service loop. Это устраняет пробел в статическом описании
источника. Три reset-started C509-L vectors на reference BIN квалифицировали
ветвь `0x1951..0x1968`: начальные значения в точке решения были
`F8C2=00/F9C2=00/IDATA[AB]=00`; сочетание `00/00` выставило `F9C2.1`, тогда
как `00/A5` и `55/00` его не выставили. На нормальном checkpoint `0x2E2F`
первые два случая сохранили соответственно `F9C2=02` и `F9C2=00`, а третий
оставил `F9C2=00`; во всех трёх `F8C2=55`. Это объясняет естественный
`F9C2=02` для проверенного simulator reset state, но не физическую retention
после снятия питания. Артефакты и SHA-256 внесены в `CLONE_SPEC.md`.

Сверка литеральных XDATA writers дополнительно показала:
эталонный BIN содержит `CODE[0x5FAD]=0xFE`, применяемый как маска, которая
сбрасывает бит 0, сохраняя бит 1; остальные найденные фиксированные обновления
меняют биты 0/2/3/4 и также не стирают бит 1. Поэтому значение согласуется
с ранней sentinel-ветвью; это уже подтверждено на описанных ветвевых векторах,
а не только выведено из конечного снимка.

Дополнительная reset-started проверка уточнила именно прерывающую конфигурацию:
в reference-BIN C509-L snapshots sampled IE=`0x9D`; на natural Timer 1
checkpoint TCON=`0x45`. Это подтверждает установленный global enable, EX1 и
edge-trigger mode без ожидающего запроса. Векторное поведение при реальном
внешнем фронте всё ещё не проверено; package 2 остаётся `PARTIAL`.

Дополнен статический контракт раннего выбора памяти и серийного номера. После
двух readback-проб XDATA `0x0006=55` и `0x0007=AA` alternate memory route
возможна только при `IP0.6=0`; она задаёт состояния P6/P3, копирует 0xF400 байт
CODE→XDATA и повторяет цикл, если P6.0 к концу прохода прочитан единицей.
Reset-started C509-L simulator run подтвердил достижение этой ветви,
совпадение контрольных байтов в начале и конце одного прохода, границу
`DPTR=0xF400` и выход по `P6.0=0`; полный диапазон побайтно не сравнивался.
В том же прогоне one-wire route завершился zero-on-error в
`XDATA[0xF6F8..0xF6FF]` и достиг dispatcher. Этим уточнена динамическая
достижимость конкретного simulator subvector, но не физическая память,
внешний источник P6.0, OpenOLT, успешный one-wire обмен или повторный проход.
На обычном пути `CODE[0x5F03].6` выбирает между копированием восьми байт из
CODE `0xF3F8` и чтением one-wire устройством; подбит 5 выбирает команду
`0x0F`/`0x33`. `RESET-BOOT-01` и пакет 2 остаются `PARTIAL`; артефакты,
контрольные точки и хеши перечислены в `CLONE_SPEC.md`.

В том же цикле установлен точный край передачи периодического события:
основной цикл проверяет бит `0x48` и очищает его отдельной следующей
инструкцией. Timer 1 может вклиниться между ними, повторно установить уже
единичный флаг, который затем очистит основной цикл; такой тик объединяется
с запускаемым проходом и не планирует следующий отдельно. Forced reference-BIN
vector TIMER1-03 воспроизводит окно между wait-test и clear; TIMER1-04
показывает один новый выпуск во время прохода, остающийся pending к следующему
wait gate. TIMER1-05 наблюдает ещё 101 инкремент debugger-seeded общего байта
`0x4A` по Timer-1 пути при установленном latch, пока отладчик удерживает PC в
watchdog-service loop; после
возврата один проход очищает latch. Это искусственный PC-forced stall, а не
естественная foreground-нагрузка, и он не измеряет период или длительность
прохода. Поэтому естественное coalescing, deadline и watchdog margin остаются
открытыми.

Для stack-budget gate зафиксирована только верхняя геометрическая граница:
при reset `SP=0xC3`, а C509 увеличивает SP до записи, поэтому `0xC4..0xFF`
дают 60 адресов до wrap в `0x00`. Это не свободная или безопасная RAM-ёмкость:
косвенно адресуемая область может иметь иных владельцев. Измерено лишь
двухбайтовое увеличение на одном Timer 1 entry (`0xC3→0xC5→0xC3`); максимум
вложенных вызовов/прерываний и полный IDATA ownership map остаются открытыми.
Общий startup очищает `0x2E..0xFF` косвенным циклом после установки SP; это
не runtime-доказательство свободы диапазона. Таблица первичных прямых адресов
заканчивается на `0x7F`, а computed upper-IDATA references ещё не объединены
с lifetime/stack графом.
Изолированная ASEM-51 V1.3 сборка pinned source без ошибок дала для одной
macro expansion direct-call graph из 569 `LCALL`, 181 целей и 316 уникальных
связей без рекурсии. Максимальный прямой путь — шесть вложенных вызовов;
сумма всех `PUSH`-сайтов по пути (включая взаимоисключающие ветви) плюс два
байта на каждый return address ограничивает только этот синхронный путь 20
байтами. Это консервативная статическая оценка одной сборки, не watermark:
она не включает аппаратные interrupt frames/nesting и alias/lifetime верхней
IDATA. Stack-safety claim и пакет 2 остаются открытыми. Hashes и границы
артефактов перечислены в `CLONE_SPEC.md`.
Локальный source-pass связал 87 из 122 косвенных operand sites с literal
origins ниже `0xC3`. Последующий source CFG/loop trace классифицировал остальные
34 sites; один helper site bounded в pinned reference BIN через шесть
null-terminated CODE tables, чьи nonzero IDATA targets лежат в `0x20..0xAF`.
Адресные классы всех 122 source sites сведены в `SOURCE-CENSUS.md`: кроме двух
startup-clear loops (`0x01..0x2C`, `0x2E..0xFF` при `EAL=0` без call/push),
traced targets ниже `0xC3`. Это закрывает адресную классификацию source sites
для одного snapshot/profile, но не макрорасширения всех конфигураций, bank/ISR
aliases, lifetimes, одновременную глубину или high-water; пакет 2 остаётся
`PARTIAL`.
Соседний instruction-level crosswalk теперь связывает все 30 `SETB EAL` /
`SETB IEN0.7` и restore `MOV EAL,C` с первой машинной инструкцией после записи.
Ни одна из 31 первых инструкций не является `PUSH`/`LCALL`; это исключает
только дополнительный кадр в обязательном C509-L acceptance-delay instruction,
но не живой caller frame или дальнейший путь при `EAL=1`. Полная матрица в
`docs/spec/reset-and-startup/SOURCE-CENSUS.md`; high-water и сценарный статус не
изменены.
По диапазонам `EAL=1` отдельно подсчитаны корневые call sites: EX0 имеет одно
длинное окно с 83 машинными `LCALL`-сайтами (81 отображены как `lcall`, два как
`call`, все кодируются opcode `0x12`), остальные — 0/1/2/6; Timer 1 имеет один
site `0x06B6` и два окна без вызовов. В этих span нет прямых `PUSH`.
Аудит прямых callees ограничивает добавочный локальный синхронный прирост
четырьмя байтами от EX0 call site и тремя байтами поверх Timer-1 entry frame
для вызова через `INIT_RSV_BUF`; вложенные обработчики более высокого
приоритета не включены.
Это локализует CFG/callee audit, но не означает исполнение всех адресов или
закрытие общей вложенной глубины.
Listing/BIN cross-check pinned two fixed `@R0` groups: three increments through
`0xC0..0xC2` at `0x08D4..0x08DA` and three branch-selected `XCH A,@R0` sites
using `0xC0/0xC1/0xC2` at `0x429B..0x42B5`; all 12 encodings match the reference
BIN byte-for-byte. This refines only these literal pointer sites; computed
pointer values and lifetime/interrupt overlap remain open.

### Пакет 2: точный byte/bit crosswalk для shared-state addresses

Pinned 22-file source snapshot assembled successfully with ASEM-51 V1.3 and the
local C509 device include, without command-line macro overrides; the source
defines `RAM_CAPTURE_SUPPORT=1`. Its candidate listing enumerates 19 direct
instructions for byte `0x79` (5 reads, 14 writes/modifies), 9 for `0x7B`
(4/5), and 38 for `0x7C` (17/21). It also enumerates bit-address accesses for
`0x79` (3 reads/3 writes), `0x7A` (1/3), `0x7B` (3/4), `0x7D` (16/3), and
`0x7E` (1/12), separately from same-numbered direct bytes. Exact instruction
addresses and operation types are in `CLONE_SPEC.md`; these counts close the
literal emitted access inventory for these eight locations in this one
expansion. They do not establish reference-BIN equivalence, caller order,
reset lifetime, indirect aliases, or runtime interleaving, so the whole
shared-state graph remains open. Listing SHA-256:
`E1AD095F70E85828AF2D3EEFF20DB8BF6779169C3B2E0D6E91743F86D857DB81`.
All 115 instruction encodings in these eight access inventories were compared
at their candidate addresses with the pinned 65,536-byte BIN, SHA-256
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; all
matched exactly. This validates these site mappings, not omitted reference
accesses or runtime ownership/order.

The root include census now distinguishes the pinned repository from that
assembly aid: `j7es.asm` names 22 includes, 21 local source files are present,
and `C509.MCU` is absent from the pinned snapshot. The prior assembly used a
separate local device-include substitute, not a file recovered from the source
repository. Five active conditional sites all select the capture-enabled
`RAM_CAPTURE_SUPPORT=1` branches in this snapshot. Exact order, per-file hashes,
and this provenance boundary are recorded in
`docs/spec/reset-and-startup/SOURCE-CENSUS.md`; none of this identifies the
reference BIN's source/build configuration.

### Пакет 2: контракт однопроводной идентификации

Первоисточник описывает полный software-side ROM-read contract: источник
выбирается битом 6 `CODE[0x5F03]`; fallback копирует `CODE[0xF3F8..0xF3FF]` в
`XDATA[0xF6F8..0xF6FF]`; однопроводный путь управляет/считывает `P9.3`, выбирает
`0x0F` либо `0x33` битом 5, передаёт младшим битом вперёд, принимает все восемь
байт, обновляет CRC-8 с отражённым полиномом `0x8C` и принимает только нулевой
остаток. Проверки family-code отдельно нет; carry-set ветвь очищает весь
буфер, затем watchdog обслуживается. Data sheet DS2401 подтверждает формат ROM,
порядок передачи и то, что legacy-команда `0x0F` не поддержана DS2401A. Это
закрывает исходниковую software-алгоритмическую часть, но не устанавливает
реальную деталь, разводку P9.3, подтяжку, временной запас на плате или успешный
target handshake. Добавлен `SPEC-reset-008`; `OQ-RESET-001` остаётся открытым по
аппаратной совместимости, сценарии не повышены.

Экспорт R11/124 проверен по принадлежности узлов: таблица выводов C509 называет
`DD1.77` как `P9.3`, но ни одна сеть не содержит `(node "DD1" "77")`, а сети
`P93` в выгрузке нет. Следовательно, на этом чертеже маршрут не показан.
Остальные шесть схем не имеют экспортированных netlist; обобщать результат на
все варианты Январь 7.2 нельзя. `OQ-RESET-001` остаётся открытым; даже успешная
симуляционная ROM-транзакция не доказала бы разводку платы.

Официальная страница Keil для C509-L утверждает наличие `PORT9` VTREG, однако
локальный Keil 5.38.0 target в hidden CLI показывает `PORT0..PORT8`; `PORT9` и
`P9` не разрешаются через `DIR/EVAL`. Позже удалось использовать другой,
ограниченный путь: `rwatch(D:0xF9)` и signal function меняют SFR перед
конкретным чтением reference BIN. Парные `RESET-ROMID-VALID-SYNTHETIC-01` и
`RESET-ROMID-CRC-REJECT-01` подают последовательности, различающиеся только
последним байтом `E9`/`E8`: первая получает `PSW.C=0` и сохраняет буфер до
dispatcher, вторая получает `PSW.C=1` и очищает все восемь байт. Чередующийся
fixture отдельно проверяет отказной путь. Это instruction/read-event-level
SFR stimuli, не PORT9 VTREG, временная модель линии или осциллограмма DS2401.
`OQ-RESET-001` remains open по физической привязке, команде/устройству и
электрической совместимости; software-ветви принятия и CRC-отказа подтверждены
в эмуляторе.

## Решения владельца на выходе фазы 1

Сейчас не добавлять вопрос владельцу только из-за отсутствия black-box
подтверждения. Передавать вопрос можно после того, как source/function pass
доказал отсутствие конкретного алгоритма в J7ESA и он остался обязательным в
согласованном объёме. Уже выбранный J7ES detector остаётся OpenJ7 extension,
M86A вариант — экспериментальным; отсечка и user exclusions остаются
зафиксированными в `CLONE_SPEC.md`. На выходе пакет 14 повторно проверяет этот
список и приостанавливает цель только если такие решения действительно
остались.

## Статус пакета 1

`PARTIAL`. Структурная полнота include closure, function/vector address index,
conditional-site index и текущего сценарного реестра проверена. Семантический
line-by-line/expanded-macro pass ещё открыт: каждому исполняемому пути нужна
ссылка на законченный контракт либо обоснованное исключение. В первую очередь
следует повторно проверить макросы/условную сборку и сопоставить package 2–7
contracts; уже закрытые статические вопросы не пересматривать без новой
противоречивой улики.

Последний reset-started C509-L trace для `ADC-BATCH-01` одновременно задавал
AIN0/1/4/8 и подтвердил один естественный проход: четыре selector→raw-store
маршрута и первые приращения трёх сумм. Он не закрывает extrema, граничные
потребители, elapsed-time cadence или физическую идентичность входов. Следующий
trace зафиксировал суммы на count 31/32/33 и выбранные состояния после границы;
отдельная последовательность AIN1=`14→28→0A→3D` подтвердила накопление и
изменение extrema `14/14→14/28→0A/28→0A/3D`. Reset-started trace подтверждает
естественный вызов `0x2999 → 0xB987` и полную очистку `F813..F822` к возврату
`0x299C` для одного профиля. Индивидуальная причинность boundary-consumers,
threshold/overflow variants, cadence и физическая идентичность остаются
открытыми. Полный oracle и SHA-256 сохранены в сценарной строке
`ADC-BATCH-01` в `CLONE_SPEC.md`.

Отдельный reset-started AIN4 delta profile естественно достиг `0x2790` с
candidate `0x8B`, prior `F9C7=0x72` и guard `F9C9=0`; на `0x27E4` наблюдались
`F9C8/IDATA[0x49]=0x8B` и `F9C9=1`. Это закрывает естественную достижимость
одной latch-ветви `ADC4-CLASS-QUAL-01`, но не её полный набор естественных
пороговых случаев, cadence или физический смысл.

Controlled AIN8 change (`1.2→0.4 V`) altered the count-32 selector-8 sum
`0x07A0→0x0280` and the same-checkpoint outputs `F93B/F8AA=0x89/0x48→0xA7/0x37`;
other sampled selector outputs remained unchanged. This confirms one
downstream response, not the complete map/threshold contract or physical input
identity; `ADC-BATCH-01` remains `PARTIAL`.

An AIN1-only reset-started differential (`0.4→0.2 V`) changed the count-32
sum `0x0280→0x0140`, extrema to `0x0A/0x0A`, and same-checkpoint
`F827/F8B2=0x15/0x15→0x0B/0x0B`; measured ADC4 and selector-8 outputs stayed
unchanged. Together with the ADC4 and selector-8 probes this confirms one
natural sensitivity vector for each of the three accumulated outputs, while
full branch/threshold and cadence coverage remain open.

ADC7 contract evidence update: the exact reference HEX has
`CODE[0x5F00]=0x16`; its reset-started 10,000,000-step run did not enter the
feature-gated conversion path and ended at `0xFF002E2F` with
`IDATA[0x28]=0x02`, `IDATA[0x4D]=0`. A separate simulator-only image changed
only the configuration byte `0x16→0x96`, which enabled the gate without
runtime-state seeding. The natural reset path then produced raw/stored pairs
`00→00`, `06→06`, `07→07`, `08→07`, `FF→07`. This partially verifies the
ADC7 local contract; a shipped enabled calibration, cadence, physical input,
and following consumer remain unverified.

Follow-up on the actual supplied test profile: the untouched
`j7esa_v0.4.9_test.bin` (SHA-256
`51C935796ED2D3242037DA8AF99B57CE95881B393DE782128E8BBC1DB67ADDC3`) has
`CODE[0x5F00]=0xA9`; its reset-started simulator path reached the conversion
entry with the feature state set and reproduced raw/stored results
`00→00`, `06→06`, `07→07`, `08→07`, `FF→07`. Compared with the pinned default
image, 13 bytes differ, but the ADC7 code interval `0x1C10..0x1C28` is
byte-identical. The Intel HEX input was round-tripped across the full 64 KiB
and all record checksums validated. This is stronger than the synthetic
one-byte variant but only qualifies the supplied test profile: production
profile applicability and conversion cadence stay open;
`ADC7-CLAMP-01` remains `PARTIAL`. The pinned source/RAM-map crosswalk resolves
the static consumer: RAM byte `0x4D` is the baseline knock-noise sample, and
the separate event-time selector-6 ADC7 acquisition subtracts that baseline
with unsigned lower saturation before publishing the low knock-result byte
and clearing its high byte. This has not been joined dynamically to baseline
initialization and the knock-event handler. The corresponding 27-byte block at
BIN offsets `0x0453..0x046D` is byte-identical in default and test-profile images;
this independently supports the static source crosswalk, not runtime reachability.
The C509 manual maps AN7 to P7.5; the
exported R11/124 netlist connects P7.5 only to a 22-kΩ pull-down and no XP1
node. The ECU's actual board revision and pin voltage are not established.

The expanded R11/124 ADC crosswalk also records AN0/P7.0 on the KL15 divider
(nominal ratio `6.81/(24.9+6.81)≈0.2148`), AN1/P7.1 at XP1.16, AN8/P8.0 at
XP1.40, and 22-kΩ ground paths for AN9/P8.1 and AN12/P8.4. AN10/11/13/14 have
no external nodes in this export; adjacent P7.6 is routed to XP1.75 but is not
an ADC input. These are schematic connectivity facts only: they supply no
sensor labels and do not prove that this revision matches the target ECU.

### DAD pressure-path dynamic follow-up

Two reset-started Keil C509-L runs exercised the reference BIN's channel-5 and
channel-3 pressure profiles after changing the feature/configuration bytes in
simulator code memory only. Both runs confirmed the configured input route and
raw-byte→pressure-pair conversion; the channel-3 run also reached filtered-pair
and pressure-coordinate checkpoints. A third reset-started run forced
`TCON.1` during the multiply, reached vector `0xFF000003`, observed the
invalidation byte change `0x00→0x10` at the EX0 exit, and reached caller
`0xFF0021C9` twice with the same raw `0xFF` sample and pair `0x3068`; the ADC
call breakpoint did not fire during retry. This qualifies one forced
request-flag/recompute path, not a physical pin edge or a corrupted first
result. A separate no-forced-EX0 run reached the pressure caller once after
its pre-entry latch clear and advanced to the range monitor. A sample-reuse
branch probe then cleared bit `0x58` at `0xFF0021AC`, preserved a debugger-seeded
`F80C=03`, bypassed ADC call `0xFF0021BD`, entered `0xFF00E57B`, decremented
`F99E` `02→01`, and returned at `0xFF0021CF`. Both are local branch tests:
the first does not prove no earlier EX0, and the second does not dynamically
join the documented bit-`0x58` writers to this caller or establish cadence.
The reference BIN on disk was unchanged. `DAD-ACQ-01` remains `PARTIAL`; that
source-writer-to-caller linkage, full filter initialization beyond the
first-caller sample,
cadence, sensor identity/scale, and reset-started fault/recovery remain open.
Exact run hashes and values are in the scenario ledger and
`docs/scenario-status-audit-2026-10-28.md`.

A sixth reset-started no-crank profile used simulator-only
`CODE[0x5F00]=0x06`, `CODE[0x5F02]=0x01`, `AIN3=5 V`, and `AIN5=0 V`. At
caller `0xFF0021AC`, the backing byte was `D:0x2B=0x01` (bit `0x58` set), raw
`F80C=FF` at the initial checkpoint, `F873=00`, and `F99E=00`. Across 15
subsequent caller returns the backing byte, `I:0x5A`, `F873`, and `F99E`
remained unchanged; `F80C` was not re-read at those later stops. A whole-byte
write watchpoint stopped twice each
at `0xFF00AEB6`, `0xFF00AEB8`, and `0xFF00AEBA`; the sampled gate bit remained
set. This qualifies only the observed gate state under this no-crank test
profile; it does not identify its producer/cadence. A seventh reset-started
run changed virtual `AIN3` from 5 V to 0 V while the no-crank profile was at
caller `0xFF0021AC`, with bit `0x58` set. It stopped at ADC-call entry
`0xFF0021BD` with old `F80C=FF`, then returned to the caller with `F80C=00`;
the next ADC-call/caller pair retained `F80C=00`. This confirms the set-gate
route reaches the ADC helper and publishes the changed simulator sample in
this profile. That run alone does not establish real-time cadence, runtime
gate transitions, or physical sensor scale; the reset writer is verified
below. Full hashes are recorded in `CLONE_SPEC.md`. Keil CLI exited 0;
no explicit watchdog/trap/error message appears, which is not a watchdog
qualification. Status remains `PARTIAL`.

An eighth reset-started no-crank run counted Timer 1 vector `0xFF00001B`
entries with a debugger-only counter while recording ADC-helper entry
`0xFF0021BD` and caller `0xFF0021AC`. After an initial partial interval of
11 entries, two complete consecutive helper-to-helper intervals each had 20
Timer 1 entries; caller-to-next-helper segments had zero. The result narrows
the sample cadence to an event count for this simulator profile, but does not
establish elapsed time, oscillator frequency, natural gate writer, or physical
sensor meaning. `DAD-ACQ-01` remains `PARTIAL`; exact run artifacts and hashes
are recorded in `CLONE_SPEC.md`.

A reset-started breakpoint trace then confirmed the startup write: at code
offset `0x1E70`, `D:0x2B` was `00`; after executing the two-byte bit-set
instruction, PC `0x1E72` observed `D:0x2B=01`, which remained set at the first
DAD caller `0x21AC`. The reference BIN has matching `D2 58` bytes at `0x1E70`
and `0x2277`, and `C2 58` at `0x22D8`. The reset writer is dynamically
confirmed; the separate runtime set/clear paths are only source/byte-derived
and have not been dynamically reached. `I:0x5A` observations in earlier runs
are not observations of the distinct direct byte `D:0x5A`. `DAD-ACQ-01` stays
`PARTIAL`; hashes and detailed guards are in `CLONE_SPEC.md`.

A ninth reset-started Keil C509-L run then traversed the pressure range monitor
with virtual channel 3 held at `AIN3=0 V`: raw `F80C=00`, zero countdown, and
clear flag bytes at monitor entry `0xFF00E57B`; after return `D:0x23=40`,
which sets direct bit `0x1E`, while direct bit `0x26` remains clear. In the same
run the virtual input changed to `AIN3=2.5 V`; the next monitor pass observed
raw `F80C=7F` and returned with `F99E=04` and both flags clear. The pinned BIN
threshold bytes are `CODE[0x5EF0]=04` and `CODE[0x5EF1]=FD`. This dynamically
joins one low-threshold sample to local flag assertion and one in-range sample
to flag clear/count reload. It does not establish that the monitor denotes a
physical sensor fault, DTC, connector, pressure scale, elapsed-time debounce,
physical meaning of the high-side flag, or output fallback. The DAD scenario remains `PARTIAL`;
full run details and artifact hashes are in `CLONE_SPEC.md`.

The same reset-started run continued from that in-range state: virtual
`AIN3=5 V` produced raw `F80C=FF`; five consecutive high-range monitor entries
read countdowns `04, 03, 02, 01, 00`. The first four returns left both flags
clear while decrementing the counter; the fifth set direct bit `0x26` with
direct bit `0x1E` clear. This supplies one natural upper-range local transition
for raw `FF>FD`, but not its elapsed-time duration, physical signal meaning,
or any downstream diagnostic/output effect. `DAD-ACQ-01` remains `PARTIAL`.
At the first caller before calculation, `F876:F877` and `F896:F897` were both
`0000`; the first raw-zero monitor entry observed `003C` and `0029`,
respectively. This narrows initial-state uncertainty for this profile but does
not prove every reset writer or caller.

### Package 3 addendum: port-snapshot identity and wideband input producer

The earlier statement that the gated image path copies P7 to `F8B6` was
incorrect. In the reference BIN (SHA-256
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`),
the path at `0x45BF/0x45CE` reaches the snapshot block at `0x4630`.
At `0x4642`, the exact bytes are `E5 F8`: read SFR address `0xF8`,
then store the byte at XDATA `0xF8B6`. The ASEM C509 symbol map assigns
`0xF8` to P5 and `0xDB` to P7. The five consecutive captures are P1/P4/P8/P5/P6
to `F8B3..F8B7`; the R11/124 P7.6→XP1.75 board route is not linked to this
P5 snapshot. `VEHSPEED-LINEAGE-01` remains `OPEN` pending natural-gate and
consumer tracing; no speed behavior is inferred.

The pinned source also exposes the wideband raw-input producer: when
`CODE[0x5F00].3` is set, `CODE[0x5F03].0` selects ADC request `0x56` or
`0x52`; the returned raw byte indexes the table at `CODE[0x62AC]` and the
converted byte is published to `XDATA[0xFF40]`. The default and supplied
test-profile BINs contain `(5F00,5F03)=(16,00)` and `(A9,67)`,
respectively. Source-level producer selection is now specified; units,
physical pin, production applicability, cadence, and dynamic table vectors
remain open. This documentation finding does not change scenario status.

The pinned source's literal-reference census finds the `F8B6` snapshot address
load at `code_5A2B` and one additional word in the diagnostic source-address
list read by the `0xC0C2` record helper. No other literal `F8B6` address
reference is present in the source text. This does not rule out
computed-pointer access or prove that the diagnostic selector naturally
reaches the list entry; the
runtime path remains open under `VEHSPEED-LINEAGE-01`.

Phase 1 package 6 addendum: the route-local producer immediately before event
record generation is now bounded more narrowly. On the contiguous
`0x3BFC..0x3DF7` path, address `0x3D56` is the last explicit direct-byte
`0x62` write, sourced from the bounded `XDATA[0xF8C1]` value; the reset-started
profile observed `0x02` before and after it on 330 visits. This does not
establish natural route selection, globally active writer precedence, or
absence of an indirect alias. `INT6-PARAM-PUBLISH-01` remains partial; no
scenario status changes.

Phase 1 package 7 addendum: the pinned source's start/idle caller at
`0x4B24..0x4B77` now joins target initialization to the regulator and its
conditional adaptation call. The source specifies the current-speed/minimum/
conditional-reference branch, saturated post-start offset, four-byte state
cleanup, regulator initialization gate, and configuration-bit gate on
adaptation. This narrows call order and reset effects only; natural entry,
cadence, calibrated units, and actuator response remain unqualified. Related
scenarios remain `OPEN`; no status changes.

Phase 1 package 11 addendum: a source crosswalk of the diagnostic dispatch,
`CHK_MSG`, `PROC_MSG_ERR`, and the timer-side recovery branch now defines the
internal gate lifecycle. Top-level selector `0x81` opens it only from the
closed state; `0x82` clears it and resets four shared state bytes when open;
the periodic branch clears it after its `RAM_92` counter threshold. The
validator returns the first one of `0x01/02/04/08`; only `0x04/08` construct a
negative seven-byte record, with exact modulo-256 source-oracle checksums.
Receiver completion waits for the declared length, so the validator's
short-count result cannot be elicited by simply sending a short frame through
that normal path. These facts refine the source contract but do not prove
external command semantics, natural UART reachability, or transmission timing.
`DIAG-FLOW-01` remains `OPEN`; scenario totals stay 122 / 13 PASS / 43
PARTIAL / 51 OPEN / 15 other.

2026-10-29 package-3 documentation consolidation: source/BIN findings are
normalized as `MOD03` in `docs/spec/sensors/`. The module covers the generic
conversion helper, ordered 32-pass sample batch, ADC4 paths, pressure monitor,
wideband table, ADC7 path, port snapshot, selector-`0x59` lookup, throttle
lineage, supply-voltage filter/monitor, and gated selector-`0x03` diagnostic.
`SOURCE-CENSUS.md` lists all 20 helper call sites found in the pinned assembly;
direct ADC-register paths are explicitly outside that count. Both 256-byte
lookup extents are cross-checked against the pinned image; selector-`0x59`'s
table is constant `0x80`. The 12 vector records reference verified simulator
transcripts; five are isolated seeded ADC4 comparator cases. CHM topic presence
does not establish J7ESA equivalence. All 12 contracts remain draft and the
package remains partial; no scenario status was promoted.

Phase 1 package 6 addendum: MOD06 now has seven draft Tier-A contracts, a
targeted source census, 34 variable IDs and 17 table IDs. The three static-
multiplier call sites are kept distinct: running candidate to `F841..F842`,
selective pair to `F993..F994`, and collective-start compare staging. Main
compare conversion is `floor(16P/12) mod 65536`; it is not a direct `16P`
offset. Only the `A558` table route writes the full `direct[0x7C]` mask to
CCL1 before adding the retained quotient; the other routes have different
preload rules. These source facts do not identify physical
units or outputs. The start-phase byte has an unconditional reset seed and a
separate later refresh guarded by direct bit `0x7A.1`; dwell-map selection,
fixed-point conversion, and raw event-record staging are also separated from
MOD04 scheduler publication. No dedicated MOD06 BIN vectors ran and no
scenario status changed; the ledger remains 122 / 13 PASS / 43 PARTIAL / 51
OPEN / 15 other.

Phase 1 package 7 addendum: the start/run/idle material is now normalized as
`MOD08` in `docs/spec/start-idle/`, with six draft Tier-A contracts, 37 variable
IDs, and 24 table/resource IDs. The contract set separates two
start-fuel routes, the coolant and fixed exit thresholds, target selection and
caller cleanup, the adaptation sample-window state machine, and stepper
phase-output gates. Six source-derived arithmetic/branch examples are listed
as unrun; there are no MOD08 reference-BIN vectors. Physical scales, natural
state entry/cadence, target-to-actuator response, and fitted P6 driver remain
open. No scenario status changed; ledger is still 122 / 13 PASS / 43 PARTIAL /
51 OPEN / 15 other.

Phase 1 package 2 addendum: a new reference-BIN vector seeds the commanded-reset
terminal tail after a reset-started run. At `0x462E` it records marker `0x55`,
checksum bytes `01 80`, and `WDTREL=0x7F`; continuing the terminal loop observes a
C509-L simulator watchdog reset. The debugger forces entry at `0x45F1`, so this
does not establish command ingress, gate reachability, stepper/engine-stop
behavior, retained XDATA, or fitted-board timing. `SPEC-reset-004` and its source
census now distinguish this bounded emulator observation from natural command
reset. No scenario status changed; package 2 remains `PARTIAL` and the ledger is
still 122 / 13 PASS / 43 PARTIAL / 51 OPEN / 15 other.

The second source-identified checksum writer was independently run as a seeded
reference-BIN path: forced entry at `0x2DB8` reached `0x2E04` with checksum
`0x8001` and `WDTREL=0x80`. This adds one Tier-A vector to `SPEC-reset-003` and
verifies the coverage count; it does not prove the power/engine-off gates,
retention, natural cadence, or physical shutdown. Scenario statuses remain
unchanged and package 2 remains `PARTIAL`.

The command-reset dispatch now also has a seeded branch trace: with internal RAM
state selecting the request gate and clear stepper-wait bit, execution from
`0x45BF` reached the command-tail join at `0x45F1` and terminal loop at
`0x462E`. `WDT-05` records the exact seed and trace hashes. This proves one
software branch under debugger-supplied state, not protocol ingress or natural
reachability; no scenario status changed, and package 2 stays `PARTIAL`.

`RESET-COPY-01` adds a reset-started default-input execution of the early
CODE→XDATA copy path. It reaches `DPTR=0xF400`, then the P6.0-clear continuation;
eight sampled address pairs from `0x0000` to `0xF3FF` match. `RESET-COPY-02`
debugger-seeds `P6.0=1` at the first endpoint, observes the bit clear and jump to
the copy-loop start, then reaches a second `DPTR=0xF400` endpoint and exits on
the clear branch; three CODE/XDATA samples match on that pass. `RESET-COPY-03`
uses Keil `SAVE` to export CODE and XDATA over the whole range after a
reset-started default-input pass. `RESET-COPY-04` repeats the full export after
the debugger-seeded repeat branch. Validated HEX386 records cover 62,464 unique
addresses in each space; after normalizing their distinct mapped bases, both
passes compare equal with zero mismatches. On the second pass, XDATA also equals
first-pass XDATA byte-for-byte. The normalized data SHA-256 is unchanged.
Scripts, logs, dumps and data hashes are recorded in MOD02 vectors. This
confirms both copy control-flow choices and the complete contents in both
simulator passes. `RESET-MEMTEST-01` additionally forces each of the two
signature readback comparisons to fail after the corresponding firmware
write; both take the no-copy branch at `0xDF75`. `RESET-WDTS-GATE-01` then
reaches the separate WDTS check after a forced watchdog reset: both signatures
have passed at `0xDF40`, `IP0=0x40`, and the next branch checkpoint is `0xDF75`
rather than the copy-loop breakpoints. Its PC-forced terminal-loop setup does
not establish natural startup entry or hardware timing. This does not establish
natural pin state, a physical memory fault, or external-SRAM behavior.
`RESET-OWDS-IGNORE-01` starts at reset, seeds only `IP0.7=1` at the cause gate,
and reaches the copy endpoint `0xDF6A` with `DPTR=0xF400`; together with the
WDTS vector this shows the reference BIN distinguishes the software gate from
OWDS. It is not a natural oscillator-watchdog event or hardware validation.
Coverage counts are now seven for `SPEC-reset-002` and nine for
`SPEC-reset-004`; no scenario status changed, and package 2 remains `PARTIAL`.

### Пакет 2: внутреннее XRAM C509-L и границы внешней памяти

Руководство C509-L определяет 3 КиБ внутренней XRAM по XDATA
`0xF400..0xFFFF`; `XMAP0=0` включает её, а startup J7ESA записывает
`SYSCON=0`. Reset-started `RESET-COPY-01` наблюдает это значение. Содержимое
XRAM сохраняется при reset только пока питание остаётся поданным; после
power-up оно неопределено. Экспорт R11/124 перечисляет C509-LM, latch,
AM29F200 и 24LC04, но не отдельную SRAM; другие ревизии этим не описаны.
Следовательно, состояния `0xF4xx..0xFFxx` являются volatile on-chip XRAM,
а тест copy `0x0000..0xF3FF` подтверждает только external-bus модель
симулятора. Это уточняет memory map, но не закрывает естественный lifecycle
checksum writers, полный stack bound или профиль каждой платы. Сценарии не
повышены; пакет 2 остаётся `PARTIAL`.

### Дополнение к пакету 2: точный reset memory-test/copy-loop — 2026-10-29

По pinned ASEM listing (hash и границы зафиксированы в
`docs/spec/reset-and-startup/SOURCE-CENSUS.md`) уточнён порядок `RESET_0`:
подписи проверяются парами `0x55@XDATA[0x0006]` и
`0xAA@XDATA[0x0007]`, после чего `IP0.6/WDTS` отдельно запрещает copy-route.
Разрешённый проход копирует ровно 62 464 байта `CODE[0x0000..0xF3FF]` в
XDATA по тем же адресам; `WDT/SWDT` обслуживаются после записи первого байта
каждой 256-байтовой страницы, всего 244 пары. После прохода sampled `P6.0=1`
очищается и возвращает к началу, поэтому source logic задаёт повторяемый цикл,
а не строго один повтор. `RESET-COPY-01..04` подтверждают только один default
и один debugger-seeded repeat pass в Keil profile; источник электрического
состояния `P6.0`, fitted external RAM и board behavior остаются неизвестны.
SPEC, census и Coverage синхронизированы; сценарные статусы не менялись и
пакет 2 остаётся `PARTIAL`.

### Дополнение к пакету 2: нормализация области checksum — 2026-10-29

Pinned-source call-site review distinguishes the two checksum writers. The
power/engine-off writer calls a 64-byte pass over `0xF4D2..0xF511` that
preserves bytes with bit 7 set and stores zero to all others, then sums the
post-pass bytes. Startup recovery calls the same pass before clearing
`0xF4D8`/`0xF518` and reading bit 7 at `0xF4D6`. The commanded-reset writer
does not call it at the joined sum site. The reset spec now records this as
source-derived state mutation. Reset-started `RESET-CHECKSUM-NORM-01` confirms
the byte transformation at eight controlled positions on the first-writer
branch, but does not map the source helper address, cover the full 64-byte
range, or prove the startup call site. Scenario status is unchanged and
package 2 remains `PARTIAL`.

### MOD02 addendum: Timer-1 call and forced EX6 stack path (2026-10-29)

`STARTUP-EAL-CALL-01` continues the forced four-level cascade through the
Timer-1 `0x06B6` call: the LCALL and temporary `DPSEL` save produce an observed
`SP=0xD5` (18 bytes above reset `SP=0xC3`). At this point the reset-started
image has `IEN1=0x40`, so EX6 is disabled. `STARTUP-EAL-EX6-01` explicitly
seeds `IEN1=0x60` and `IRCON0=0x25` at `PC=0xBFFF`; the simulator accepts EX6
and reaches `SP=0xDB` after four prologue saves (24 bytes above reset SP).
These hash-linked traces confirm one debugger-forced combined path, not natural
request/configuration reachability, the rest of the handler, or a global stack
bound. `STARTUP-EAL-EX6-02` then observes the reset-started image at
`PC=0x212B` with `IEN1=0x60` and leaves that enable unchanged; it forces Timer-1
branch gates and `IEX6`, reaching `SP=0xD4` after the EX6 saves (17 bytes above
reset). This closes the narrower fact of startup enable at that checkpoint,
not natural request coincidence or a full stack bound. Package 2 remains
`PARTIAL`; scenario statuses are unchanged.

The complete pinned `IEX6_0` chunk/body (`j7es.asm:402..1318`) contains four
`PUSH` instructions and four matching `POP` instructions, with no
`LCALL/ACALL` or `SETB EAL`. The handler's source-bounded contribution is
exactly six bytes per accepted interrupt (two hardware-frame bytes plus four
software saves); other active frames remain outside that local bound.

### MOD02 addendum: startup mutation of checksum inputs (2026-10-29)

The post-comparison startup path is now source-mapped separately from the
checksum writer's bit-7 normalization. Under the combined `RAM_22.5`,
`XDATA[0xF9C2].1`, `RAM_22.6` gate, the adaptive-area routine writes `0x80` to
exactly `XDATA[0xFD00..0xFDFF]`, then its caller writes `0x80` to
`XDATA[0xF97F]`. A subsequent gate zero-fills `XDATA[0xF4D2..0xF511]` when any
of those flags is set or `CODE[0x60DE].0` is clear. Both mutations occur after
the retained-state branch and change later state, not any checksum comparison
already completed in that boot. Exact source extents are recorded in the reset SPEC and
SOURCE-CENSUS; reference-BIN equivalence, natural data lifecycle and physical
power-loss retention remain unresolved. No scenario status changed; package 2
remains `PARTIAL`.

The same all-assembly direct-literal scan finds eight initializations of
`DPTR=#0F4D2h`, all in `j7es.asm`: three checksum readers and five write-capable
sites spanning startup clearing, two error-processing loops, bit-7 cleanup and
conditional zero-fill. This separates the MOD02 checksum reader from mutable
MOD09/MOD07 data paths; indirect or computed aliases remain to be reviewed.

### Package 2 watchdog timing addendum

The specific low-voltage branch from the first `SWDT` at `0x41E9` to the next
refresh after `0x4287` is now source-bounded at `62,163+2N` machine cycles,
where `N≤6` under the C509-L timing table for `ADCON1=0`; the resulting maximum
is 62,175 cycles, less than 2.97% of the nominal `WDTREL=0x80` reload window.
This narrows the prior open interval for this branch only. The family nominal
crystal is confirmed as `16 MHz`; this bound does not establish the individual
board's oscillator tolerance, ADC validity on the actual ECU, source-to-reference-BIN
correspondence, PE/SWD startup behavior, other feed intervals, or system margin.
No vector or scenario status changed; package 2 remains `PARTIAL`.

### Package 2 addendum: external-copy watchdog cadence

The source reset-entry copy loop refreshes after each 256-byte page while
copying `CODE[0x0000..0xF3FF]` into lower XDATA. Under documented C509/C500
instruction timings, ordinary page intervals are 3,330 machine cycles and the
terminal-page repeat transition is at most 3,339 cycles. This is less than
2.55% of the reset-default watchdog window (`WDTREL=0x00`, `PRSC=0xD5`,
131,056 cycles). It is a source-conditional timing bound only: natural route
selection, external-device presence, BIN mapping and other watchdog intervals
remain unresolved. No vector or scenario status changed; package 2 remains
`PARTIAL`.

The same source timing pass bounds the repeat-only bodies of four additional
watchdog loops: `code_59C2` at 6 cycles, `code_ACBE` and `code_ACCF` at 5 cycles
each, and `code_42DA` at 4 cycles between `SWDT` writes. These figures exclude
loop exits and calls/ADC work; they are not a bound for the complete reset or
foreground path. No vector or scenario status changed.

### Package 2 addendum: commanded-reset checksum tail

The fixed body from source/listing join `0x45F1` to the final `SETB SWDT` at
`0x462C` is 7,450 C509 machine cycles, including both checksum loops and the
marker/reload writes. The terminal `WDTREL=0x7F` no-refresh interval is 1,008
machine cycles (378 µs at illustrative 16 MHz). `WDT-04` confirms the reference
BIN's terminal checksum/reload values after a seeded PC entry. Command ingress,
stepper/`ENG_STOP` latency, preceding watchdog age, physical clock and reset
timing remain open; no vector or scenario status changed and package 2 remains
`PARTIAL`.

### Package 2 addendum: stepper-wait to command-reset refresh span

On the source branch that waits for `PSM==USSM`, each repeated watchdog feed is
six machine cycles apart. After the last pair, the equal-position exit,
position publication and `ENG_STOP` add 64 cycles, and the checksum/reset tail
adds 7,450, for a total of 7,514 uninterrupted cycles to the next feed. This is
0.3583% of the nominal `WDTREL=0x80` window. An accepted ISR before `CLR EAL`
and the alternate no-stepper route are excluded. This narrows one source path,
not global watchdog margin; no vector or scenario status changed.

### Package 2 addendum: reference-BIN stepper-wait branch

`WDT-06` adds a reset-started, debugger-seeded reference-BIN route through the
active stepper wait: `USSM=0x9A`, mismatch at `PSM=0x99`, then exit after the
debugger sets PSM to `0x9A`; execution reaches the common reset tail after
`ENG_STOP`. This is branch evidence, not natural motion or timing qualification.
The source labels `CODE[0x6082]` as maximum idle-air position in steps; source
default `0x7F` (127) versus reference-image value `0x9A` (154) is a calibration
difference, not a control-code mismatch. Physical actuator travel and
calibration identity in other builds remain open. `SPEC-reset-004` now has 10
vectors. No scenario status changed; package 2 remains `PARTIAL`.

### Phase 1 tooling addendum: observed-PC CFG index and EX1 link — 2026-10-29

`SPEC-reset-001` now has a bounded Tier-A locked contract linked to
`MOD00_FN0013`: the reference BIN's one-instruction CFG slice at `0x0013`
decodes as `RETI`, with no top-level branch edges. Two reset-started traces on
the supplied images and one debugger-seeded nested-interrupt trace explicitly
observe the EX1 slot; the contract does not claim board qualification or
behavior of other builds. The static vector catalog is explicitly not runtime
coverage of every ISR. The
candidate index now also reads actual `observed`/`observations` PC fields and
keeps them distinct from mentioned code addresses; breakpoint plans alone do
not count as execution. It finds 17 functions by SPEC text and 11 with observed
PCs. `MOD00_FNCC84` has natural dispatch checkpoints in the reset-started
diagnostic-flow vector, but is not auto-linked because its semantic ownership
must be resolved against the diagnostics/session and watchdog contracts.
Audit: 272 coverage rows and 272 Tier A; 19/272 meet the three-reference-vector
threshold, 1/272 is locked, 0 count mismatches/duplicate IDs/invalid JSON or
UTF-8, and 203/203 trace artifacts verify. The completeness checker links 2/187
CFG functions with 3,075 remaining errors. No scenario status changed; package 2
remains `PARTIAL`.

### Phase 1 package 2 addendum: bounded early reset route — 2026-10-29

`SPEC-reset-002` is now Tier-A `locked` for the exact digital early-route
behavior of the pinned reference BIN in the documented Keil C509-L profile.
Seven reference-BIN vectors cover both signature-readback failures, the WDTS
skip, the WDTS-versus-OWDS distinction, both sampled P6.0 loop outcomes, and
bytewise equality of the 62,464-byte first and repeated copy windows. The SPEC
now contains an explicit condition-to-vector branch matrix. This does not claim
fitted external SRAM, board-level P6.0 polarity, natural reset-cause generation,
or behavior of other images; those remain separate hardware/provenance limits.
`coverage_gen.py` rebuilt both coverage tables. Audit: 272 coverage rows / 272
Tier A, 2/272 locked, 19/272 with at least three reference-BIN vectors, zero
count mismatches/duplicate IDs/invalid JSON-UTF-8, 203/203 trace hashes valid.
The semantic CFG gate still links 2/187 functions and reports 3,075 errors;
package 2 remains `PARTIAL` and no scenario status was promoted.

### Phase 1 package 2 addendum: scoped reset branch audit — 2026-10-30

The completeness checker now accepts explicit `CFG branch scope` declarations:
half-open address ranges or exact branch-source addresses. For reset-root
`MOD00_FNDF24`, the bounded early-copy scope `0xDF24..0xDF75` and two
trace-anchored branches (`0x1959`, `0x1AB9`) account for eight branch edges;
all eight have reference-BIN vector evidence. The remaining 729 of the root's
737 branch edges are still unassigned to a SPEC scope and remain a blocker.
The checker reports this unscoped remainder separately and exposes per-function
scope totals; the reduction from 3,064 to 2,335 error records is aggregation,
not closure of those edges. `SPEC-reset-003` is linked to the CFG root and kept
Tier-A `draft`; its two selected branches are covered, while its broader
startup/retained-state contract is not locked. Coverage tables were regenerated;
the integrity audit still finds 272 rows, 2 locked contracts, 19 contracts with
at least three reference-BIN vectors, and 203/203 valid trace hashes. No scenario
status changed; package 2 remains `PARTIAL`.

### Phase 1 package 2 addendum: reset-started Timer-1 branch — 2026-10-30

Added `TIMER1-BRANCH-07B2-TO-07C1` and a reusable headless Keil scenario. The
hash-pinned reference BIN reaches `0x07C1` from reset with no debugger state
writes. The CFG identifies the sole direct incoming edge as
`BB_07B2->0x07C1`; the listing's `0x07BC` instruction is
`CJNE A,0xF0,0x07C1`. At the target, the snapshot has `ACC=0x80` and direct
`0xF0=0x01`, consistent with the taken inequality branch. The Keil `STATES`
counter is 878,109, not ECU wall time. `SPEC-reset-005` scopes only this block
and remains Tier-A `draft`: one of 67 branch edges is covered, 66 remain outside
declared scopes. Across this and the reset root, 9/804 edges are scoped and
covered; the other 795 remain unassigned. Integrity audit: 272 coverage rows,
2 locked contracts, 19 meeting the three-vector minimum, no count/JSON/UTF-8
errors, and 205/205 trace references verified. No scenario status changed;
package 2 remains `PARTIAL`.

### Phase 1 package 2 follow-up: Timer-1 equality fall-through — 2026-10-30

Added `TIMER1-BRANCH-07B2-TO-07BF-EQUAL-SEEDED` through `vecgen.py --execute`.
The test resets the reference BIN, explicitly seeds `PC=0xFF0007BC`,
`ACC=0x01`, direct `0xF0=0x01`, and `PSW=0`, then stops at `0xFF0007BF`.
Keil C509-L reports `PC=0xFF0007BF`, `ACC=1`, `D:0xF0=1`, `PSW=1` after two
simulator states; `PSW.CY=0`, consistent with the equal-operand CJNE
fall-through. The input is deliberately instruction-level and debugger-seeded;
it does not establish that a natural Timer-1 execution reaches equality. The
existing reset-started vector remains the natural unequal-operand observation.
Both outcomes of this local instruction now have trace-backed vectors, while
the Tier-A handler remains `draft`; the whole-function CFG still has 66
explicit taken-branch edges outside its declared scope. The new trace's INI/log
hashes pass the same integrity audit; no scenario status was promoted.

### Phase 1 package 2 addendum: reset conditional fall-through audit — 2026-10-30

The existing `RESET-CHECKSUM-EAL-01-valid-sentinel-mismatch-route` log reaches
`0x1ABD` after the nonzero checksum accumulator skips the conditional jump at
`0x1AB9`. Its vector now explicitly covers `BB_1AB9->0x1ABD`; no emulator rerun
was needed. The diagnostic conditional-successor audit reports all 16 scoped
successors in `MOD00_FNDF24` and both scoped successors in `MOD00_FN061D` as
covered. The remaining 1,349 reset and 131 Timer-1 successors are unscoped.
This diagnostic does not change the legacy explicit-branch metric (9/804),
the completeness gate, or any scenario status.

### Package 2 addendum: reset one-wire watchdog bound — 2026-10-30

Pinned source and ASEM listing bound the reset-entry sequence. The Dallas-ID
route is at most 18,776 cycles from `SWDT` at `0xDF77` through the next pair at
`0xDFAA`; CRC cleanup adds at most 72 cycles to the following reset-dispatch
feed. The alternate CODE-ID copy/reset-dispatch path is at most 164 cycles.
From the early `WDTREL=0x80` pair at `0x18F4/0x18F6` through the common
`WDTREL=0xE2` pair at `0x1976/0x1978`, a conservative bound is 54,102 cycles
(2.59% of the nominal reload window). The source holds `EAL=0` through this
route, so there is no ISR extension in the bound. Full derivations are in reset
`SOURCE-CENSUS.md` and `SPEC.md`. They do not establish fitted-device behavior,
target clock, or source/reference-BIN identity; no scenario status changed and
package 2 remains `PARTIAL`.

### Phase 1 package 2 addendum: `IDATA[0x29]` bit ownership — 2026-10-30

The generated cross-reference was checked against all 22 pinned ASM file
hashes; none differ. Its 65 named references to `RAM_29.n` reconcile to eight
bit addresses, 21 writes, and 44 reads. The source-local roles are now recorded
for the 50/60-pass gates, throttle-diagnostic state, delayed shutdown/ignition
state, heater-control state, and dew-point gate, alongside the scheduler bit
already covered by `MOD02_VAR07`. Exact writer/reader sites are listed in reset
`SOURCE-CENSUS.md`. This does not close whole-byte or computed-pointer aliases,
macro/CFG call reachability, runtime lifetimes, or interrupt overlap. No scenario
status changed; package 2 remains `PARTIAL`.

### Phase 1 package 2 addendum: UART protocol bit ownership — 2026-10-30

The same hash-verified named-operand index resolves 107 `RAM_2F.n` references
(52 writes, 55 reads) across the UART RX/TX path, Timer-1 protocol timeout,
reply builders, and command dispatch. Reset `SOURCE-CENSUS.md` now lists all
bit-level source sites and distinguishes four HSP macro-template operands
from dynamically observed accesses. Local behavior is captured for TX-idle,
RX phase/completion, pending reply, header format selection and command-mode
gates; no whole-byte or computed-pointer closure is claimed. Reset SPEC,
resource map and `OQ-RESET-008` record the same boundary. No scenario status
changed; package 2 remains `PARTIAL`.

### Phase 1 package 2 addendum: paired IDATA sensor-status owners — 2026-10-30

The generated bit xref indexes all named bit and whole-byte operands in the
bit-addressable IDATA bank. The semantic crosswalk now classifies the paired
`IDATA[0x23]`/`IDATA[0x24]` state for battery voltage, intake/coolant
temperature, first oxygen sensor, throttle, shared airflow/pressure input, and
low/high knock-signal noise. It records distinct threshold boundaries,
qualification counters, fallback/read consumers and byte-mask publication, and
keeps the unused direct bit 1 unassigned. This is a source ownership aid, not a
promotion of sensor contracts or reference-BIN scenario status; package 2
remains `PARTIAL`.

### Phase 1 package 2 addendum: shared `IDATA[0x26]` event-state ownership — 2026-10-30

The generated bit index contains 36 named direct references across the EX6,
foreground, UART/HSP, and narrowband/wideband lambda sources. The reset
source-census now gives per-bit source predicates and consumers for the input
level memory, EX6/capture lifecycle, capture sample baseline and handoff,
foreground activity/recovery handshake, shared lambda event gate, and
high-speed-protocol gate. It deliberately does not collapse mode-specific
writers or infer natural scheduling, atomicity, or reference-BIN provenance.
SPEC and `OQ-RESET-008` record the same limits. No scenario status changed;
package 2 remains `PARTIAL`.

### Phase 1 package 2 addendum: cross-context `IDATA[0x27]` state — 2026-10-30

The generated index's 38 direct operands are now reconciled in the reset
source-census. Per-bit roles join the film-model arithmetic, EX6 capture
sequence, Timer-1 sampled-input latch, `READ_DIAG_DA10` carry predicate,
Launch Control angle-offset gate and `DIAG_SSM` event consumer. No claim is
made that these paths are all active in one profile or reachable on the
reference BIN; scenario states are unchanged and package 2 remains `PARTIAL`.

### Phase 1 package 2 addendum: shared `IDATA[0x28]` ownership — 2026-10-30

The reset source-census now joins all 59 direct bit operands of `RAM_28` to
their source contexts: EX6/IE0 event selectors, shared ADC invalidation/retry,
interrupt-to-caller retry, fan hysteresis, RPM threshold state and HIP9011
configuration. The byte is explicitly treated as cross-context state, not one
status field. Atomicity, natural reachability, hardware qualification and
reference-image provenance remain open. Scenario statuses did not change;
package 2 remains `PARTIAL`.

### Phase 1 package 2 addendum: `IDATA[0x2A]` start/operating state — 2026-10-30

The 66 direct named-bit operands are now classified separately for startup
threshold/full-exit state, fuel quantity/mode selection, capture scheduling and
the broad operating-mode gate shared by Timer-1, diagnostics and reply paths.
The crosswalk avoids treating these flags as one lifecycle and leaves natural
transition order, profile reachability, aliases and reference-image provenance
open. No scenario was promoted; package 2 remains `PARTIAL`.

### Phase 1 package 2 addendum: `IDATA[0x2B]` operating and adaptation state — 2026-10-30

The 87 direct named-bit operands are now joined to source writers and
consumers for stop/recovery, throttle-mode selection, ignition correction,
fuel-cut hysteresis, NB/WB adaptation, knock zone, adsorber purge and learning
eligibility. The census keeps these features separate and leaves indirect
aliases, natural transitions, profile selection, atomicity and image provenance
open. No scenario status changed; package 2 remains `PARTIAL`.

### Package 2 direct state-byte crosswalk: `IDATA[0x2C]`

The pinned-source census now joins all 43 direct named-bit references in
`RAM_2C` to writers and immediate consumers. The byte contains separate
EX0/film decision, idle-mode snapshot, start/operating-transition, knock-zone
snapshot, knock-indication and NB/WB lambda-control roles; bit 4 has no direct
named-bit operand in the generated index. This is source ownership evidence,
not a closed runtime state graph: computed aliases, feature coactivity, caller
order, races, reference-BIN identity and physical sensor scales remain open.
The package-2 status remains `PARTIAL`; no scenario was promoted.

### Package 2 mixed diagnostic byte crosswalk: `IDATA[0x25]`

The pinned census classifies 35 direct named-bit references plus four whole-byte
operands. Roles include knock-noise degradation, crank event-spacing/startup
state, oxygen-sensor-heater diagnostic, lambda-control timeouts, DSA diagnosis
and a writer-only idle/stationary qualification bit. Whole-byte writes clear
the state, while
`CODE[0x60DD]` masks the live byte and its diagnostic publication to
`XDATA[0xF4CD]`. Bits 1 and 7 have no direct named-bit readers. This is not yet
a complete status/fault contract; physical
sensor wiring, mask meaning, aliases, natural reachability and BIN provenance
remain open. Package 2 remains `PARTIAL` and no scenario changed.

### Package 2 retained-motion/A/C byte crosswalk: `IDATA[0x2D]`

The direct census classifies 21 named-bit references plus one whole-byte
read/modify/write mask. `RAM_2D.5` is the vehicle-speed hysteresis used by DSA,
idle-to-load and idle-speed branches; `.6` gates A/C idle/transient compensation;
`.7` is the A/C thermal state mirrored to `XDATA[0xF9A8].7`. Startup `AND #0x1F`
clears `.5..7` but deliberately retains `.0..4`, for which the source index has
no direct bit-level owners. Their aliases, physical actuation and speed/fan
scales remain open; package 2 remains `PARTIAL`.

### Package 2 mixed output/diagnostic byte crosswalk: `IDATA[0x2E]`

The direct index contains 29 named-bit references and one whole-byte reference.
Bit 0 is shared by CE-lamp publication and its output-test path; bits 1–3 feed
fan, A/C-control and fuel-pump override branches under `RAM_79` gates. Bits 4–7
are toggled by the four P4 diagnostic-test selectors, and the whole-byte
consumer rejects another setup while any upper-nibble flag is set. The source
does not prove physical pin wiring, output polarity, protocol reachability or
that the flags represent successful electrical tests. Package 2 remains
`PARTIAL`; scenario status is unchanged.

### Package 2 Timer-1 accumulator and EX6 snapshot ownership: `IDATA[0x30..0x32]`

Timer 1 is the only sample accumulator producer of `RAM_30/31/32`; EX6 also
writes the group when it clears the snapshot window. Under `Options.0=1`, Timer
1 extends the sum through `RAM_56`, while `Options.0=0` adds the two CODE-table
bytes and skips both sum/count commits on 16-bit carry. EX6 snapshots the sum
and count into `RAM_34/35/7F` plus `RAM_33` only at its event gate, then clears
the live group. The `EAL` critical section and configured priority ordering
make that transfer coherent relative to Timer 1 in this source profile, but
natural cadence, overflow/coalescing and image identity remain open. No scenario
was promoted; package 2 remains `PARTIAL`.

### Package 2: direct runtime override byte IDATA[0x7A]

The pinned source index reports 46 direct-byte operands: 27 reads, 16
read-modify-writes and three whole-byte clears. The crosswalk maps all eight
bits from their service handlers to normal consumers. It distinguishes the
direct byte at IDATA[0x7A] from the unrelated UART-parser bit at bit address
0x7A (RAM_2F.2). The effects span a lambda-correction value, phase and ignition
angle, injection correction, idle-air and idle-speed targets, and a
sensor-window conversion.

This is source-structure coverage, not proof that those handlers are naturally
reachable or that the supplied bytes have known physical scales. Shared-value
lifetime, non-guarded writers, physical I/O consequences and reference-image
identity remain open. Package 2 remains PARTIAL; no scenario changed.

### Package 2: cross-module correction accumulator IDATA[0x6E]

The direct xref has 18 reads/writes across the main, narrowband and wideband
files. First-entry paths in both feedback modules clear the shared accumulator
under the initialized-state gate; the narrowband signed temperature step has a
local ±0x50 clamp. A separate selected-cell update adds old-minus-new surface
delta modulo 256 without that clamp, while the fuel-coefficient consumer
saturates the output at 0x0F/0xF0. The global stored-byte range and update
ordering between feedback paths are not established. No scenario changed;
package 2 remains PARTIAL.

### Package 2: compare-mode selection and first scheduler admission

`SPEC-reset-018` covers the `CODE[0x5F00].0` compare-mode branch and the
`IDATA[0x29].0` pending-latch admission gate. Four local Keil branch probes
match both successor PCs at both sites. Two reset-started vectors without
debugger state writes establish the default-profile route through `0x20FC` to
`0x2130`; the linked `TIMER1-09` vector then observes latch clear at `0x213E`
and selected first-pass anchors through `0x4663`. The measured compare readback,
Keil STATES counter and default ADC values remain simulator-profile evidence,
not electrical output, physical time or board qualification. Five semantic
scopes cover 63/737 distinct reset-root branch sites; 674 remain outside
dedicated semantic contracts. `SPEC-reset-019` adds 34 measured local branch
vectors for the early reset prologue plus seven reset-started records over two
checkpoints; four asserted snapshots match their expected PC, memory, SFR or
watchdog state (41 vectors for the SPEC scope overall). The
default Keil profile naturally reaches
`0xFF001C3D` after the optional HIP9011 branch and matches 17 selected
IDATA/XDATA expectations plus 15 PC/SFR assertions and the watchdog byte pair;
it does not establish alternate marker paths,
physical pin behavior, or fitted-board timing. Package 2 remains `PARTIAL`; no
scenario status changed.

### Package 2: foreground WDT/SWDT refresh boundary

The reset-started default BIN trace captures nine consecutive instruction
boundaries from scheduler admission through the first task initializer, with
the scheduler latch and WDT-related SFRs. An asserted twin matches the full
snapshot sequence. The trace observes the WDT flag set across `SETB WDT` and
`SETB SWDT`, then clear by the next sampled instruction boundary without an
explicit BIN write to that flag. This is limited to the Keil C509-L profile;
it does not prove silicon flag timing, physical refresh cadence, or watchdog
margin. No scenario status changed; package 2 remains `PARTIAL`.

### Package 2: natural watchdog setup sequence

Two reset-started vectors exercise the ordinary startup path without debugger
RAM/SFR/port writes. Nine ordered checkpoints from `0x18F1` through `0x1C3D`
record the early `WDTREL=0x80` and common `WDTREL=0xE2` reloads, `IEN0` WDT
refresh observations, and `IEN1` SWDT state. A second run asserts every PC,
Keil cycle-counter sample, and selected SFR value. This is repeatability within
one pinned simulator image/project; the WDTS alternate route, physical
watchdog operation and ECU timing remain open. No scenario changed; package 2
remains `PARTIAL`.

### Package 2: natural Timer-1 stack window

The reset-started `TIMER1-11` trace now records 20 natural entries at
`0x061D` and release at `0x064F`, with a full `IDATA[0xC3..0xCD]` window. The
asserted repeat matches all 21 PCs, each entry `SP=0xC7`, and the release-point
stack bytes, `SP=0xCD`, `PSW=0`, and `IEN0=0x9D`. The captured frame composition
is startup `LCALL` (2 bytes), interrupt return PC (2 bytes), and six Timer-1
prologue saves (6 bytes), for 10 observed bytes above reset `SP=0xC3`. This is
one Keil C509-L path, not the global high-water or hardware stack qualification.
No scenario changed; package 2 remains `PARTIAL`.

Coverage audit after the stack-window addition, before the next contract batch:
293 rows (2 locked, 29
with at least three reference vectors), all 779/779 trace files verify, and
the audit finds no structural count, duplicate-ID, JSON, or UTF-8 errors. The
Tier-A evidence gate remains failed; completeness still reports 2,428 findings
and 195/198 CFG functions without semantic linkage. All 47 extractor tests
pass. Scenario statuses are unchanged.

### Package 2: Timer-1 service-region contracts `SPEC-reset-010..015`

Six subcontracts now assign every Timer-1 conditional CFG block to a bounded
behavioral region. The source split is corrected at block start `0x0718`:
upper outputs contain 12 blocks and lower outputs 9, preserving 67 blocks in
the full handler. Completeness reports `MOD00_FN061D` 67/67 blocks scoped and
covered by the isolated branch vectors. Contracts remain draft because these
probes do not prove whole-path state transitions, natural service cadence,
hardware outputs or board behavior. Scenario statuses are unchanged.

After these six contracts entered the checker, completeness reports 2,433
findings (up from 2,428) while 195/198 CFG functions still lack module-semantic
linkage; the increase reflects the six new Tier-A contracts remaining draft.
Coverage integrity remains 293 rows, 2 locked, 29 with >=3 vectors, 779/779
traces verified and no structural errors. The evidence gate remains failed;
all 47 extractor tests pass.

### Package 2: ordered reset-root foreground map

`SPEC-reset-005` now crosswalks its broad scheduler-stage table to the generated
source-flow partition: every one of the 737 conditional sites in
`MOD00_FNDF24` is assigned exactly once, and all 737 instruction byte sequences
match the pinned reference BIN. The human-readable table distinguishes startup
and admission, the ordered main-cycle regions, eight interleaved RAM-capture
regions (ten branch sites), and the separate reset/device route. This resolves
the source-order/address classification, not the conditions and effects at all
sites: only 63/737 reset-root branch sites are in dedicated semantic scopes,
with 674 outside. The six Timer-1 service subcontracts cover their separate
67-block CFG function and are not counted against the reset-root total.
Scenario statuses are unchanged; package 2 remains `PARTIAL`.

### Пакет 2: неатомарная конкуренция HSP и UART0 — 2026-10-30

Сопоставлены `HSP_SEND_MSG` в `IEX6_0` и `RI0_TI0_TR`: успешная HSP-ветвь
публикует `RAM_51=9`, указатель bank 7=`0xF8D0`, очередь и `TI0` без проверки
предыдущей очереди; оба ISR-пути оставляют `EAL` открытым, а EX6 выше UART0.
Следовательно, источник разрешает EX6 прервать активную UART-передачу и
заменить общий count/pointer. Это static non-exclusion/race, не доказательство
естественного совпадения в reference BIN. Обновлены reset SPEC, source census,
resources, OQ-RESET-008 и completion plan; сценарные статусы и векторные
счётчики не менялись. Пакет 2 остаётся `PARTIAL`.

### Пакет 2: точная семантика foreground release latch — 2026-10-30

В `SPEC-reset-005` добавлена таблица четырёх временных положений Timer-1 release
относительно теста/очистки `RAM_29.0`: повторный `SETB` до очистки сливается с
admission уже ожидавшегося прохода, release после очистки сохраняет pending для
следующего, а несколько событий до очередного clear не кодируют число
пропущенных периодов. `TIMER1-03/04/05` отделены как принудительные доказательства
этих переходов; естественный процент coalescing и foreground worst-case
неизвестны. Сценарные статусы не изменены; package 2 остаётся `PARTIAL`.
