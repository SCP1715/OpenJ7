# Межмодульные контракты фазы 1

Статус документа: рабочий реестр пакета 14. Это карта связей и блокеров,
а не утверждение, что перечисленные сквозные сценарии уже пройдены.
Источник каждого факта должен оставаться помеченным как исходник,
эмуляторное наблюдение, схема/ревизия платы либо решение владельца.

Тактирование семейства: владелец подтвердил номинал кварца `16 MHz` на всех
ЭБУ Январь 7.2. Поэтому старые пометки «частота неизвестна» в матрице следует
читать как отсутствие измерения фактического `fOSC`, допуска экземпляра,
физического периода либо привязки конкретной платы к эталонному BIN; номинал
семейства больше не является открытым вопросом.

| Сквозная цепочка | Связанные контракты | Уже установлено | Не закрыто / доказательство для закрытия |
|---|---|---|---|
| Сброс → инициализация → цикл задач | 2; `RESET-BOOT-01`, `TIMER1-CADENCE-01`, watchdog | Reset-started эмулятор подтвердил 20 естественных входов Timer 1 и event bit на двадцатом; отдельные пары проверяют checksum/status, page-fill, helper-selection и ветви runtime consumers. Код проверяет `WDTS`, но не `OWDS`; естественный OWD-маршрут и полный reset-набор остаются открытыми. Источник задаёт 7 676 watchdog ticks при `PRSC=0xD5/WDTREL=0xE2`; низковольтная задержка — 53 970 machine cycles. Пользователь подтвердил номинальный кварц 16 MHz на всех Январь 7.2. Это базовый профиль расчётов, не измерение допуска/частоты конкретной платы или привязки BIN. При `ADCON1=0` выходит `fADC=4 MHz`, что выше предела C509-L 2 MHz; ADC и watchdog qualification требуют разрешения этого аппаратного расхождения. | У ASEM-кандидата и reference BIN совпали 51-B прямой CFG stack candidate, 197 общих function peaks и 20 root peaks; отличие EX1-входа `0xBA42` против `0x0013` не меняет глубину. Остались source/BIN/build-provenance различия, checksum-transform и natural marker state, reset recovery, естественные interrupt/deadline traces, actual oscillator tolerance, foreground/watchdog margin и IDATA lifetime/ownership. Стековый кандидат оставляет 9 B из 60 B в модели, но не является runtime/target safety certificate. |
| Датчик → достоверность → потребитель | 3, 5, 8, 9, 10; `SENSOR-01`, `ADC-BATCH-01`, `COOLANT-LINEAGE-01`, `DAD-ACQ-01`, `ADC4-CLASS-QUAL-01` | Source/manual crosswalk separates ADC selectors `00/01/04/08` from physical pin identity. The ordered source batch samples four selectors; pressure acquisition selects channel 3 or 5 by configuration bit `0x5F00.4`, publishes raw `F80C`, then joins conversion and range-monitor logic. The shared invalidation latch at direct bit `0x44` has one visible EX0-ISR writer and nine clear→MDU→read→test/recompute consumers. A reset-started DAD test forced `TCON.1` during the multiply at `0xFF00E1D9`, reached vector `0xFF000003`, observed the latch set at `0xFF0018D2`, and hit caller `0xFF0021C9` twice with unchanged raw `F80C=FF`; the ADC-call breakpoint did not fire during retry. This confirms one forced request-flag/recompute path, not a physical edge or corruption of the first result. A separate run did not force `TCON.1` during the measured multiply: after the caller cleared a pre-entry latch at `0xFF0021C4`, it reached `0xFF0021C9` once with latch clear and advanced to range monitor `0xFF0021CC`; this confirms one single-pass profile, not absence of earlier EX0 activity or a natural collision bound. ADC4 reset uses the `0x6104` coolant-temperature table to seed `TWAT/F99B/F9C7`; the later DAD update consumes `F99B` as prior charge-temperature model state and updates it with `CODE[0x5F07]`. A separate accumulated conversion publishes to `F9C8`. Reset-started Keil probes observed AIN4→`F80B`, AIN3→`F80C`, AIN0→`F80D`, AIN8→`F80E`; 3.25 V on AIN4 yielded `0xA6`. The AIN0-high checkpoint differs from the common loop; these are simulator readbacks, not connector identity. AN0 has a partial `F80D`/KL15 route. The wideband acquisition source also selects ADC request `0x56/0x52` using `CODE[0x5F03].0`, transforms the returned byte through `CODE[0x62AC]`, and publishes `0xFF40`; engineering scale and physical input remain unknown. The exact-image gated snapshot stores P1/P4/P8/P5/P6 in `F8B3..F8B7`; `F8B6` receives P5 (`SFR 0xF8`), while P7 is `SFR 0xDB`. Seeded ADC4 thresholds cover only local classification. | End-to-end sensor trust remains incomplete: caller cadence, accumulator reset/value, physical units, raw validity/fault detection, fallback consumers, and the DAD sample-reuse and threshold/countdown routes are not fully joined. The ADC4→XP1.18/AN4 schematic candidate is not linked to the measured image; board revision and connector-to-consumer identity remain unknown. The board's P7.6→XP1.75 route is not linked to this P5 snapshot; no vehicle-speed edge/count chain is established. Require matching-image/board evidence; do not infer coolant, oxygen, or speed identity from selector or symbol proximity. |

Pressure arithmetic addendum: `CLONE_SPEC.md` gives the exact unsigned 16×16
fixed-point conversion and signed filter recurrence, plus seven numeric
vectors derived from the pinned reference BIN's own calibration bytes. Two
reset-started Keil C509-L test-profile runs then exercised channel 5 and channel
3 separately, with configuration writes confined to simulator code memory.
They confirm raw-byte→pressure-pair values; the channel-3 run also confirms
filtered and pressure-coordinate checkpoints. A third reset-started run forced
`TCON.1` during the pressure multiply, entered EX0, set the invalidation latch,
and caused a second caller hit using the unchanged raw byte without another
ADC call. A separate run without a forced `TCON.1` request during the measured
multiply reached the caller once after its latch clear and proceeded to the
range monitor, confirming one single-pass profile but not absence of earlier
EX0 activity. A sample-reuse branch probe cleared bit `0x58` at caller
`0xFF0021AC`, preserved seeded raw `F80C=03`, bypassed ADC call
`0xFF0021BD`, entered monitor `0xFF00E57B`, decremented `F99E` `02→01`, and
returned at `0xFF0021CF`. This does not dynamically join the documented
bit-`0x58` writers to this caller or establish cadence. `DAD-ACQ-01` remains
`PARTIAL`: first caller pressure/filter pairs were `0000` and the first
low-sample monitor entry was `003C/0029`; broader filter initialization remains
unqualified. The local low/middle/high monitor path is now sampled, but
physical fault/recovery meaning, physical sensor identity, downstream consumer,
and cadence remain unqualified; seeded threshold/countdown outcomes are
recorded. The forced request flag is not a physical pin-edge test. The default BIN has the pressure-profile gate
clear; the local RAM-map label for its runtime bit conflicts with the source
writer and remains a documented discrepancy.

A sixth reset-started profile with no synthetic crank (`CODE[0x5F00]=06`,
`CODE[0x5F02]=01`, `AIN3=5 V`, `AIN5=0 V`) reached caller `0xFF0021AC` with
bit `0x58` set, initial `F80C=FF`, `F873=00`, and `F99E=00`. At 15 subsequent
caller returns the gate byte, `I:0x5A`, `F873`, and `F99E` remained unchanged;
`F80C` was not re-read at those later stops. A whole-byte write watchpoint
stopped at three code locations but did not show bit `0x58` clearing. That
observation alone does not identify the producer or cadence. A
seventh reset-started profile changed virtual `AIN3` from 5 V to 0 V while the
gate was set: it stopped at ADC-call entry `0xFF0021BD` with old `F80C=FF`,
then returned to caller `0xFF0021AC` with `F80C=00`; the next ADC-call/caller
pair retained `00`. This confirms the active-gate ADC/sample-refresh route for
the tested profile, but not elapsed-time cadence, runtime gate transitions,
or physical sensor scale; the startup writer is verified separately below.
`DAD-ACQ-01` remains `PARTIAL`; the transcript has no explicit
trap/error/watchdog message, but does not qualify watchdog behavior.

An eighth reset-started no-crank trace counted Timer 1 vector entries using a
debugger-side counter. After an initial 11-entry interval, two consecutive
ADC-helper-to-next-helper intervals each contained 20 Timer 1 entries; the
caller-to-next-helper segments contained zero. This qualifies event-count
cadence for the tested simulator profile, not a millisecond period or the
fitted board clock. Runtime gate-transition branch reachability, physical
signal, and fault/recovery chain remain open, so the scenario status is
unchanged.

A reset-started breakpoint trace identified the startup producer dynamically:
before executing code offset `0x1E70`, direct byte `D:0x2B` was `00`; at the
next instruction `0x1E72` it was `01`, and remained `01` at caller
`0x21AC`. Source/BIN cross-checking also found a distinct runtime set and
conditional clear at `0x2277`/`0x22D8`, but those branches have not been
dynamically reached. Thus the startup write is known; runtime branch
reachability and elapsed-time cadence remain open.

### Пакет 2: ранний выбор внешней памяти и источника серийного номера

Статический проход исходника замкнул ветвление, которое ранее было отмечено
только общим пунктом `OLT/serial-ID`: startup проверяет `0x55` по XDATA `0x0006`
и `0xAA` по `0x0007`, затем проверяет reset-cause `IP0.6/WDTS`. При двух
успешных readback и `WDTS=0` он копирует ровно `0xF400` байт CODE→XDATA по тем
же адресам; после записи первого байта каждой 256-байтовой страницы исполняет
`WDT/SWDT` refresh (244 пары за проход). После прохода считанный `P6.0=1`
очищается и возвращает к началу; `P6.0=0` завершает этот цикл. Источник не
задаёт лимит числа повторов или электрическую причину уровня. Reset-started
C509-L simulator run достиг copy-ветви; `RESET-COPY-03` сравнил весь диапазон
одного прохода, а `RESET-COPY-04` после debugger-seeded P6.0=1 сравнил весь
второй проход с CODE и XDATA первого прохода — 62 464 байта, без расхождений.
Тот же reset-started маршрут дошёл по configured one-wire route до
zero-on-error очистки восьми байт и dispatcher. На обычном startup
конфигурационный бит выбирает источник serial ID, а второй бит — одну из двух
команд one-wire. Эти наблюдения подтверждают только симуляторные subvector'ы:
не протокол OpenOLT, физическую модель памяти/линии, естественную причину P6.0
repeat или успешный serial read. Поэтому `RESET-BOOT-01` и пакет 2 остаются
`PARTIAL`.

Для связи Timer 1 → foreground уточнено исходное поведение latch-флага
`0x48`: startup инициализирует divider `RAM_46=0x14` и очищает pending bit,
Timer 1 является единственным runtime-setter, а основной цикл проверяет флаг и
очищает его следующей инструкцией. Обычный tail лишь копирует его состояние в
`XDATA[0xF9C2].0` и не очищает latch. Forced reset-started C509-L vector set
this pending bit, set `TCON.TF1`, stepped the test at `0x212D`, and observed
entry to vector `0x001B` before the clear at `0x2130`; the bit stayed set through
handler entry and return, then the clear advanced to `0x2132` and removed it.
Это подтверждает межинструкционное слияние именно для seeded события, но не его
естественную частоту и не поведение при длительной задержке foreground. В
`TIMER1-CADENCE-01` остаются открыты естественный период, длительность цикла,
повторное накопление событий под нагрузкой и watchdog/deadline margin.

Watchdog source addendum: the pinned-source census finds five direct `WDTREL`
stores, one `PRSC=0xD5` store after the initial common WDT enable, and all 16 direct
`SETB WDT`/`SETB SWDT` pairs. The scheduler's source comment labels its cadence
20 ms; this is not a measured target period. `SPEC-reset-004` derives the
reload windows from the C509-L manual while keeping board frequency, path-wise
maximum feed gap, full-image data/config provenance, and target margin open. The C509-L
manual gives reset values `PRSC=0xD5` and `WDTREL=0x00`; whether hardware starts
the watchdog through PE/SWD on the target is not established, so the natural
reset-to-first-feed interval still needs a board-profile measurement.

Для одной ASEM-51 V1.3 macro expansion построен статический direct-call graph:
569 `LCALL`, 181 целей, 316 уникальных связей, циклов не найдено. Максимум —
шесть вложенных вызовов; консервативная сумма return addresses и всех
`PUSH`-сайтов на прямом пути — 20 байт. Эта цифра не учитывает interrupt
entry/nesting или IDATA aliasing, поэтому не является оценкой общего пика и не
закрывает stack budget. Сборка не доказывает исходный toolchain или все macro
варианты; хеш листинга и условия зафиксированы в `CLONE_SPEC.md`.

После общего startup `IP1=0x2C`, `IP0=0x34`. В C509-L группы прерываний
нумеруются от 1 до 6; индекс пары `IP1.x/IP0.x` равен номеру группы минус 1.
Сводка разрешённых маршрутов: EX0 — группа 1 (`x=0`)/уровень 0; ES0 и
условный COMSET — группа 5 (`x=4`)/уровень 1; условные ECT1 и Timer 1 — группа
4 (`x=3`)/уровень 2; EX1 и compare/capture — группа 3 (`x=2`)/уровень 3;
условный EX6 и COMCLR — группа 6 (`x=5`)/уровень 3. При `EAL=1` самая длинная
совместимая цепочка имеет по одному активному обработчику каждого
уровня; одноуровневые источники не добавляют вложенный кадр. Четыре входа дают
8 байт аппаратных адресов возврата, или 10 байт вместе с ранним startup
`LCALL`. Это сужает приоритетную форму, но не является пиковым расходом стека:
остаются достижимость запросов и EAL-окон, пути call/push обработчиков,
учёт живых кадров foreground/startup и IDATA aliases. Основание —
[руководство C509-L, раздел Interrupt System](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf)
и полный census регистровых записей в первичном источнике; эмуляторный
high-water trace не выполнен.

Проверенная граница измерений для AN0: виртуальный `AIN0` в Keil подаётся
непосредственно на вход АЦП и потому не моделирует платный делитель KL15.
Для схемы R11/124 только из номиналов `R2=24.9 kΩ`, `R3=6.81 kΩ` следует
идеальное отношение узла `P7.0/AN0` к `XP1.13` около `0.2148`; `R1=22 kΩ` —
последовательный резистор к выводу, `C82=33 nF` — шунтирующий конденсатор.
Следовательно, тесты `AIN0=0…5 V` нельзя читать как тест диапазона KL15 на
разъёме, а схема не подтверждает, что эта ревизия соответствует исследуемому
BIN. Это уточняет только электрическую модель; не задаёт преобразование
кода `F80D` в напряжение бортсети, частоту обновления, фильтр, диагностику
или потребителя.
| ДПКВ/ДФ → синхронизация → угловое событие | 2, 4, 6; `INT6-01`, `INT6-PHASE-01..14`, `INT6-SLOT-01`, `INT6-COMP-01` | Нормативный свод находится в `docs/spec/crank-sync/`. Источник задаёт `CC3−R2:R3→R0:R1` как modulo-16 delta; классификатор сравнивает текущий интервал с предыдущим в bank-3 `R4:R5`, а выбранные ветви обновляют baseline. Cold reset очищает bank-3 window; первый принятый edge обновляет capture/interval. Source-derived oracle задаёт фазовые окна 2/3 и 4, включая overflow и reject actions. Keil vectors отдельно фиксируют rising-edge capture, seeded boundaries, reset-started synthetic transitions, slot match/miss, compare-writer routes, 20 arithmetic-boundary cases and eight selector/gate cases across all four compare-pairs. Timer 2 tick условно равен `96/fOSC`. MOD04 event-record path consumes shared ignition/idle byte `0x62` (`MOD06_VAR27`); MOD06 census now lists its exact-symbol writers, but natural precedence and event-builder timing remain open. Source repeats one compare formula across all four event pairs: matching raw index `R6==IDATA[0x10/12/14/16]` selects its adjacent fraction byte; pairs `0x12/13` and `0x16/17` also require bit `0x2A.2` clear. With `P=R5:R4`, `F` the selected fraction and `C=R3:R2` loaded from CC3, result is `(C + floor(((2*P mod 65536)*F)/256)) mod 65536`; pair/mode select raw compare targets 4/7 or 6/5. | Не установлены runtime stop/re-enable и первый новый baseline, поддерживаемый физический wheel profile, естественная достижимость всех refresh branches, фазовая шкала→angle/TDC, natural queue order, wall-clock timer-wrap cadence, активная compare bank и назначение каналов. Синтетические P1.3 traces и seeded writer-векторы не закрывают board waveform/coil/injector outputs. `INT6-01` остаётся PARTIAL; статусы ledger ведутся отдельно. |
| Наполнение → карта → топливный запрос | 3, 5, 6; `FILL-PIPELINE-01`, `FUELPIPELINE-01` | Нормализованный MOD05 контракт отделяет базовые поверхности `0x75EF` (дроссель) и `0x99A7` (давление) от коэффициентных коррекций `0x7CF7`/`0x9294`; `0x9294` не является базовой ПЦН. Восемь reference-BIN vectors исследуют seeded throttle ветви, в том числе парное переключение modifier gate, девять — seeded correction/division continuations, четыре — seeded temperature-route outputs и два — квантование (низкий и насыщенный выходы). Source crosswalk задаёт row-major bilinear reader 16×16, RAM overlay predicate, Q8 quantization и порядок nibble packed coordinates; pressure-base lookup, borrow/nonzero/cap-boundary и естественные producer-входы пока не имеют BIN vectors. Сохраняются directional throttle-state paths, transient pairs и pressure-add option. Fuel consumer и candidate duration→correction→`F841`→`0xA558` compare staging описаны раздельно; `F808→FF48` остаётся отдельной idle-airflow ветвью. M86A MAP/dynamic-injector формула не подменяет J7ESA. | Seeded ветви не закрывают natural selector/caller; также не установлены физические координаты/шкалы, boundary vectors для всех reader branches, transient/temperature gates, естественный `F82E` writer и same-cycle ordering с fuel consumer, timer scale, active compare bank и pin/cylinder mapping. Требуются reset-started однопараметрические возмущения по цепочке producer→fuel consumer→event/output; байт базовой карты не считать непосредственно топливной дозой. |
| Смесь/адаптация → топливо | 3, 5, 8; MOD09; `LAMBDA-EN-01`, `LAMBDA-NB-01`, `LAMBDA-WB-01` | Нормализованный контракт в `docs/spec/mixture-adaptation/` отделяет открытое задание, acquisition, NB/WB автоматы и learned-page lifecycle. Source join связывает два writer-маршрута с `FD00..FDFF`, Q4-пакетной 16×16 интерполяцией `/256` и статическим consumer `IDATA[0x6F]` в fuel-duration arithmetic. `FE00` capture window не смешивается с learned surface. | Не установлены физическая шкала/происхождение `0xFF40`, естественные gates и cadence, порядок writers, границы координат/векторов BIN, адаптационная физическая семантика и динамический producer→updater→fuel/output trace. Девять source-oracle примеров не исполнялись и не дают emulator `PASS`. |
| Пуск/переходы/ХХ → исполнительный механизм | 3, 4, 5, 6, 7; `START-FUEL-01`, `START-EXIT-01`, `IDLE-REG-01`, `IDLE-ADAPT-01`, `IDLE-ANGLE-01`, `IDLE-DECEL-01`, `IDLE-STEPPER-01` | Нормализованный модуль `docs/spec/start-idle/` (MOD08) разводит две ветви start-fuel, отдельные coolant/fixed exit thresholds и gates обновления двух таблиц; target caller фиксирует нижнюю/условную верхнюю границы, частичную очистку state до регулятора и gate адаптера после него. `XDATA[0xFF48]` сохраняется как raw sample byte с неподтверждённым физическим смыслом. Адаптация использует окно из 128 входов, `floor(sum/128)`, lookup `0xA2D8` и equality-проверку `XDATA[0xF851]==0x80`; post-count inhibit может отложить следующий equality-hit ещё на 256 вызовов. Карточный crosswalk различает целевую поверхность РХХ `0x9E5C`, температурную/стартовую добавки `0x75A2`/`0x6AA1`, lookup привода `0xA2D8`, idle mixture `0x87E4` и отдельный moving-idle angle `0x780F`; ограниченный P6 output описан отдельно. | Нет доказанной reset-started цепочки crank→running→idle, численных регуляторных/адаптационных BIN-трасс, естественной cadence и precedence writers `0xFF48`, подтверждённой физической шкалы или назначения P6. Нужны воспроизводимые state/input traces и exact board revision/driver mapping; `0x6F9D` не считать активной поправкой без consumer evidence. |
| Впрыск/зажигание → планировщик → выходы | 4–6; `INJ-01`, `IGN-01`, `INT6-COMP-01` | Локальные map/correction paths, event records, route masks и compare writers различены. `ENG_STOP→code_B334` source-clears EX6/gate and normal-bank CMEN, writes P4 latch `0xFF` and `RAM_7C=0`; re-arm sets EX6/gate but leaves CMEN and compare values untouched. | Не доказаны естественная активация stop/rearm, унаследованный `RMAP` и другие банки, электрический результат P4 latch, естественный первый compare после rearm, engineering units, длительность/угол до compare и канал→цилиндр/выход. Нужны helper capture under both mapped-bank states, reset-started coupled traces и квалификация pin/driver. |
| Ограничения → отсечка/восстановление | 4, 6, 9; `FUELCUT-01`, `LAUNCHCUT-01`, `CUT-SCOPE-01` | Обычная отсечка и Launch Control независимы; J7ESA global all-cylinder behavior — compatibility default. Запрошенные владельцем scope options разделены. | Естественные LC entry/exit, конфликтующие guards, момент отключения/возврата каждого выхода и восстановление после sync loss не закрыты. Нужны отдельные boundary traces для каждого режима; не переносить Euro-5 catalyst protection. |
| Пропуски → диагностическая реакция | 3, 4, 9, 11; `MISFIRE-01` | J7ES detector выбран как OpenJ7 extension; M86A метод экспериментальный. Source contract фиксирует семь stability predicates с saturating `FA75`/строгим inhibit release, шесть sampling predicates, затем `CODE[0x9BC7]` lookup → `FA81 AND (FA0B OR FA1F)` gate → selector lanes / `FA78` batch → saturating sum, T1/T2, persistence → `IDATA[0x7C]` compare-event suppression mask. Отсечка по цилиндрам не считается алгоритмом misfire. | Ожидаемые source/oracle результаты ещё не исполнены. Не установлены физическая шкала карты `0x9BC7`, естественные gate/cadence и устойчивость, lane→cylinder mapping, J7ESA detector correspondence, DTC/event and physical reaction, C509 CPU/RAM cost. Это не утверждение о наличии выбранного detector в J7ESA. |
| Нагреватель/насос → драйвер → диагностика | 3, 10, 11; `HEATER-01`, `FUELPUMP-01`, `DRIVERDIAG-01`, `SAFE-01` | Пользователь подтвердил совпадение upstream heater logic с CHM; J7ESA ADC/publication/output subpaths оставлены раздельными. Source exact path показывает три descriptor slots, selector priority, two-threshold state retention for fan/RPM routes, map-bit routes, `F999` merge, and unconditional pre-evaluation plus conditional post-evaluation serial publication. Reference BIN `CODE[0x5EF9]=01` enables the first auxiliary slot; its bit-0 route is fan-like, not a proven physical output. | Не установлены точное carry-dependent equality behavior на RPM comparison, логический выход → физический драйвер, polarity, cadence, DTC и ревизия платы. Source default `00` и reference option `01` показывают различие конфигурации, но не доказывают, какой выход установлен. Нужны forced boundary vectors, revision-matched schematic/harness и наблюдаемая команда драйвера. Второй ДК исключён. |
| UART/J7ESA → OpenOLT и RAM-калибровка | 11–13; `DIAG-FLOW-01/02`, `DIAG-TELEM-01` и native RAM scenarios | OpenOLT отделён от стандартного Январь 7.2 и source-visible J7ESA. Для одного документационного RAM-mode кадра source-derived валидация, internal route `30→0F/06`, состояние `F706=01` и additive response builder дают точное совпадение запроса/ответа из `OltProtocol.doc`. J7ESA source задаёт внутренний gate `0x81/0x82`, timeout-cleanup, first-error validator priority и error-record templates/checksums. Новый reset-started `DIAG-FLOW-02` без debugger-seed RAM/SFR наблюдает `0x81` → первый ответ/checksum → активный `0x11` → reset-dispatch WDTS cause в конкретном reference-BIN/Keil path. Отдельно зафиксированы root parser length/checksum, девятибайтовая телеметрия, перезапись `A5 05`, байты 3–4 и условная UART-ветвь `EE→payload/88`; часть этих ветвей проверена только при seeded-режиме. | Не закрыты session close/reconnect, TX-complete timing, natural negative controls, wire timing/baud, остальные SMS_v3 fields, полный RAM budget и target atomicity/latency. Нельзя считать наблюдённый internal command path доказательством K-Line или внешнего protocol identity, полной поддержки OpenOLT либо безопасной live-write транзакции. |
| RAM-редактирование → расчёт при работающем ЭБУ | 6, 12; RAM capture scenarios | Заданы staged edit, rollback, retired-bank lifetime, поколение данных и цена двух cell banks (2048 bytes для 1×32×32 либо 4×16×16 байтовых карт). Source-derived J7ESA inventory содержит 21 активный selector, но её общий `0xFE00` reader — один 256-byte page; 32×16/32×32 ветви `0x7CF7`/`0x9294` идут мимо RAM capture. | Это legacy ограничение не уменьшает требование OpenJ7 на несколько одновременных карт. XDATA ownership/linker budget, descriptor→consumer roster, target atomic selector/quiescence, commit latency и внешняя RAM-плата требуют отдельных target evidence. |
| BIN → `.j7`/A2L sidecars | 13; `.j7` fixtures | `-j7` и `-a2l` независимы; BIN должен оставаться неизменным; неизвестный checksum/layout должен завершать запись отказом. | Не покрыты все профили/opaque fields/storage codes/checksum и BIN binding; нужны fixture corpus и SHA/size comparison для всех четырёх сочетаний флагов. |

Уточнение по межмодульному результату коррекции: `MOD00_FNDF24` записывает
байт в `XDATA[0xFF60]`, а отдельный reader `MOD00_FNA817` по PC `0xA954`
использует его как слагаемое idle-routine результата. Связь подтверждена
source crosswalk и описана в `SPEC-reset-025` и
`docs/spec/injection-ignition/SOURCE-CENSUS.md`; в reference BIN обе 11-байтовые
таблицы producer lookup нулевые. Это устанавливает существование static
producer→consumer dataflow, но не совместную естественную достижимость,
cadence, перезапись до чтения, физическую шкалу или путь до выхода. Сценарий
не повышается.

Уточнение по циклу задач: проверка байтов эталонного BIN в `0x212D` теперь
подтверждает локальное соответствие 23-байтового исходникового wait/release-префикса:
`30 48 FD C2 48 D2 AE D2 BE A2 59 92 61 A2 5D 92 63 12 E7 C5 30 0C 18`.
Это снимает только блокер сопоставления самого входа ожидания и ближайших
операций. Полная карта исходник→BIN, точный тайминг, дедлайн и владение
состоянием по всему циклу остаются открытыми.

Уточнение владения состояниями: в начале прохода копируются `0x59 → 0x61`
(режимный gate, используемый idle-control путём) и `0x5D → 0x63`
(RPM/knock-zone gate для коррекции и обучения). В исходнике эти два бита
копируются последовательно, поэтому атомарность пары при interrupt overlap
не доказана. Это две подтверждённые межмодульные связи, а не полный граф
общего состояния.

Статусный bit `0x16` также не является исключительно результатом checksum:
первоисточник устанавливает/сбрасывает его в startup-проверке сохранённых
данных и дополнительно очищает в runtime idle-route, когда рассчитанный
байт целевых оборотов ХХ меньше `XDATA[0xF847]`, одновременно устанавливая `XDATA[0xFF57].0`,
сбрасывая bit `0x62` и обнуляя `XDATA[0xF851..0xF855]`. Seeded
reset-started vectors уже проверили ветвления consumers; значения
не-нулевого guarded pair результата эмулятором не снимались.

Source-level access census уточнил bit `0x16` как `RAM_22.6`:
checksum-сравнение устанавливает/сбрасывает его, `ADAPT_SSM` сбрасывает его
на отдельной RPM-ветви, а полная запись нуля в `RAM_22` очищает вместе с
другими флагами. Он проверяется в нескольких startup/runtime gates; whole-byte
копия `RAM_22→RAM_5B` переносит его в последующую mask chain. Точные source
sites и ограничения этого symbol-level учёта добавлены в
`docs/spec/reset-and-startup/SOURCE-CENSUS.md`; indirect aliases, естественная
достижимость и lifetime graph остаются открытыми.

По стеку подтверждён только локальный контракт: reference BIN стартует с
`SP=0xC3`; принудительный вход в Timer 1 наблюдался при `SP=0xC5` и возврат
на `0xC3`. По правилу C509 SP, который увеличивается до записи, от `0xC3`
остаётся 60 адресуемых байт `0xC4..0xFF` до циклического перехода в `0x00`.
Это теоретическое адресное окно, не доказанная ёмкость стека: косвенно
адресуемая внутренняя RAM может иметь другие владельцы. Один Timer 1 entry
потребил два байта адреса возврата, но максимум вложенных вызовов/прерываний,
перекрытие и watermark не измерены; требуются ownership map и худший runtime
профиль.
Reset setup sets `SP=0xC3` and clears internal bytes `0x2E..0xFF` through an
indirect-pointer loop; this is a startup clear, not proof that the range is
unused later. The primary RAM symbol include names direct-byte aliases only
through `0x7F`; upper-IDATA computed accesses and lifetimes still require an
alias audit before assigning any of those bytes to another runtime owner.

## Межмодульные решения владельца, уже зафиксированные

- Базовая цель — обычная 64-КиБ прошивка Январь 7.2; при расхождении поведение
  J7ESA приоритетно, кроме прямо заданных исключений.
- Отсечка J7ESA отключает все цилиндры; поцилиндровая стратегия — отдельно
  выбираемое расширение OpenJ7. Обычная отсечка и Launch Control независимы;
  у каждой свой выбор global/per-cylinder, если ресурс и синхронизация позволяют.
- J7ES — основной выбранный detector пропусков OpenJ7; вариант M86A
  экспериментальный. Это не доказательство наличия detector в J7ESA.
- Второй ДК и catalyst-protection режим исключены; электронный дроссель
  остаётся будущей функцией.
- Дополнительная RAM разрешена только отдельным условным аппаратным профилем.

### Уточнение пакета 2: верхняя IDATA и стек

Комментарий-очищенный census содержит 122 `@R0/@R1` sites. Straight-line pass
связал 87 с локальным literal origin; затем source CFG/loop trace и один
проверенный reference-BIN table profile классифицировали остальные 35. Все
traced runtime targets находятся ниже `0xC3`; исключение — startup clear
`0x2E..0xFF`, выполняемый при `EAL=0` без calls/pushes. Шесть обращений к
`0xC0..0xC2` — только stack-adjacent subset. Это закрывает адресную
классификацию source sites для этого профиля, но не post-expansion варианты,
register-bank aliases, lifetimes, вложенность или high-water; бюджет стека не
закрыт. Отдельный direct-data operand scan 22 pinned `.asm` файлов проверил
13 040 instruction rows и не нашёл адресов `0xC4..0xFF`; единственный `EQU`
`RAM_CAPTURE_HI_ADDR=0xFE` используется как immediate для `DPH` при адресации
XDATA. Вместе с косвенным census это закрывает только source-side data alias в
активную стековую область; общий live-depth остаётся открыт. ASEM-51 V1.3
crosswalk теперь подтверждает адресную связь исходного кода с достижимыми
инструкциями pinned BIN; неизвестны классификация full-image data/config
различий и исходный build profile. В startup crosswalk EAL очищен в `0x18E4`, SP установлен в `0x18FB`
до первого вызова ранней ветви или в `0x197C` на ветви её пропуска. Однако
после разрешения EX0/ET1/EX1 gate `0x2094..0x20A4` может вызвать
`SET_START_PSM` в `0x20A6`, если `XDATA[0xF8C2] != 0x55` и
(`RAM_22.6` или `XDATA[0xF9C2].1`) установлено; подпрограмма включает EAL в
`0xADB7`. `LCALL` уже оставляет return address в `0xC4..0xC5` (`SP=0xC5`);
принятый interrupt добавит hardware frame до `SP=0xC7` перед software saves.
`SET_START_PSM` держит EAL включённым через два `USSM == PSM` poll loops и
температурный update между ними; reset mainline до позднего `0x212B` его не
очищает, хотя обслуживающий ISR может временно маскировать EAL.
Следовательно, startup и ISR кадры могут сосуществовать до
позднего общего включения `0x212B`. Естественное срабатывание и выбранный
вектор не подтверждены. Общий консервативный static direct-call ceiling
этого ASEM expansion — 20 байт; он не задаёт составной startup-plus-ISR
максимум; применимость прежней 67-байтовой композиции к этой комбинации не
доказана. Точный синхронный и совместный high-water остаются открыты.

Порядок включения прерываний по source listing: после очистки `S0CON/TCON` и
`IEN3` задаются `IP1/IP0`, затем `INIT_S0` включает `ES0` при `EAL=0`; далее
очищается scheduler latch, запускается Timer 1 и выставляются `EX0/ET1/EX1`.
На одной ветви `CODE[0x5F00].0` дополнительно включает COMSET (`IEN2.4`),
после чего обе ветви сходятся к `EX6` и общему `EAL`. Естественный
reference-BIN `IEN0=0x9D` согласуется с финальным набором IEN0-битов, но не
заменяет сверку последовательности с точным образом. Compare/capture pending
состояния и фактическая доставка при masked-startup остаются не проверены;
это не измерение порядка ISR.

### Уточнение пакета 2: census scheduler snapshots

По всем 22 исходным `.asm` файлам сосчитаны literal bit-операнды в двух
связках `0x59→0x61` и `0x5D→0x63`: соответственно 27/8 ссылок на источники
(7/3 явных записей) и 4/3 ссылки на snapshots (одна запись scheduler плюс
3/2 читателей). Это закрывает текстовый writer/reader crosswalk именно этих
битов, но не runtime-достижимость, computed bit-address writes, атомарность
между двумя копиями или полное владение прочими общими состояниями.

### Уточнение пакета 2: сохранённые маркеры запуска и останова

Исходниковая цепочка `0xF8C2`/`0xF9C2`/`IDATA[0xAB]` теперь отделена от
hardware reset flags `IP0.6/IP0.7`: штатная инициализация записывает
`0xF8C2=0x55` перед ожиданием 20-мс события; путь выключения очищает маркер,
записывает `0xA5` в `IDATA[0xAB]` и остаётся в watchdog-service loop. При
следующем запуске эти значения участвуют в выборе инициализации и XDATA
checksum-path. Это закрывает статическую последовательность первоисточника,
но не физическое сохранение RAM, естественный reset-вектор и все писатели
`0xF9C2`; `RESET-BOOT-01` остаётся `PARTIAL`.

Дифференциальные reset-started C509-L векторы на reference BIN подтвердили
ранний маркерный переход: при breakpoint `0x1951` естественно наблюдались
`F8C2=00/F9C2=00/IDATA[AB]=00`; на `0x1968` только случай `F8C2=00` и
`IDATA[AB]=00` дал `F9C2=02`. Сочетания `00/A5` и `55/00` оставили его нулевым;
нормальная инициализация затем установила `F8C2=55` до `0x2E2F`. Это
подтверждает происхождение естественного simulator snapshot `F9C2=02` для
этой reset-конфигурации, но не доказывает retention после снятия питания.
Остальные ветви `RESET-BOOT-01` остаются незакрытыми.

### Пакет 2: external-interrupt-1 reference probe

На reset-started reference BIN `0xE4BB92E8…DC8E920`, точка `0x221A` имела
`IEN0=9D`, `TCON=45`, `SP=C3`. Сгенерированный falling edge на `PORT3.3`
остановил C509-L на векторе `0x0013` при `SP=C8`; один шаг `RETI` вернул
исполнение на `0x08E9` и уменьшил `SP` до `C6`. `P4`, `CCEN`, `CC4EN` и
`CMEN` совпали на исходном, векторном и возвратном контрольных пунктах.
Это закрывает только доставку и возврат INT1 в проверенной конфигурации;
остальные reset-пути, физический выход и более широкий state/call graph
остаются открыты. Транскрипт: `C:\OpenJ7RefSimProbe\external-int1-port3-package5\external-int1-port3.log`
(`F9C43E83AA8F18A4B796DD9CF27E6DF6EDF999898295A957B3D8A270424C6975`).

### Пакет 2: объединённая консервативная огибающая стека

Первоначальная общая композиция была `20 + 4×(20+2) = 108` байт: 20 байт
foreground и до 20 байт синхронного пути в каждом из четырёх interrupt-
контекстов, плюс четыре двухбайтовых аппаратных кадра. Это заведомо грубая
арифметическая композиция без ограничений по достижимости, не измеренный
watermark и не доказательство переполнения. Она не является сертификатом
безопасности.

В `CLONE_SPEC.md` добавлен root-level census той же ASEM-конфигурации:
непосредственно в телах векторов зарегистрировано 6/6/10/4 явных `PUSH`
сайтов для маршрутов `0x0003/0x001B/0x0023/0x006B`, ещё 4 сайта в условном
COMSET-маршруте `0x00A3`, а `0x00DB` сначала увеличивает прямой байт `0x78`,
затем выполняет `RETI` на `0x00DD` без явного сохранения регистров. Это
счётчик мест инструкций, не максимальная живая глубина; поэтому он сужает
объём CFG-прохода, но не закрывает стек. Расхождение вектора `0x0013`
(`RETI` в reference BIN против перехода в source candidate) сохранено.

Дополнительный проход control-flow уточнил локальные вклады двух обработчиков:
Timer 1 — 9 байт (6 entry-save + 2 байта вызова + один временный save в
callee), serial — 6 байт (receive base 4 плюс временные DPH/DPL 2; HSP и TX
маршруты ниже). С учётом остальных корней и четырёх аппаратных кадров кандидат
на root-specific композицию — 67 байт: `20 + 20 + 6 + 9 + 4 + 8`. Это не
доказанная верхняя граница и не замена 108-байтовой общей композиции: охват
каждого path-specific максимума и их совместимость пока не проверены. Оба
числа больше сырого 60-байтового окна, но не доказывают фактическое
переполнение. `EAL`, полная достижимость ветвей и IDATA-алиасы ещё не сведены.
Новый startup-путь `0x20A6 → SET_START_PSM → SETB EAL (0xADB7)` теперь
подтверждён reset-started vector `STARTUP-EAL-01` на reference BIN: helper
включает EAL при `SP=0xC5`, затем первым наблюдается EX0 vector `0x0003` при
`SP=0xC7`. Сохранённые stack bytes показывают caller return `0x20A9` и
interrupted PC `0xADBB` внутри helper между WDT/SWDT service instructions.
Это снимает неопределённость по достижимости этой конкретной ветви и
startup/ISR overlap на профиле Keil C509-L; причина предшествующего P3.2
события и физическая плата не квалифицированы. Сумма 67 байт может уже
накрывать это сочетание, но требуется path-sensitive join без двойного счёта;
формула 108 байт такого анализа не заменяет. Требование по стеку остаётся
открытым.

Дополнительный reset-started `STARTUP-EAL-STACK-01` прошёл от EX0 vector к
`PC=0x08F1` и остановился в `0x0900` после шести EX0 prologue pushes:
`SP=0xC7→0xCD`, то есть наблюдаемые 10 байт от reset `SP=0xC3` (2-byte
startup call + 2-byte hardware frame + 6 software saves). Это доказывает одну
конкретную глубину, но не общий стековый максимум. Новый debugger-forced
`STARTUP-EAL-NEST-01` достигает EX0→UART0→Timer 1→EX1 на reference BIN при
явной подстановке RI0/TF1/IE1; векторы фиксируют `SP=C7/CA/CC/CE`. После возврата
EX1 Timer 1 продолжает пролог и достигает `SP=D2` (15 байт от reset `C3`) после
шести программных сохранений; трасса заканчивается на `PC=0x062C`. Это доказывает
вложенную последовательность и такую промежуточную глубину в модели, но не
естественную совместимость событий или полный high-water обработчика. UART-
векторный снимок и два шаговых состояния фиксируют `PUSH PSW` обработчика EX0
в `0x08F1`, объясняя первый дополнительный байт на ветви к UART0. EX1 frame,
видимый при `SP=CE`, уже снят при последующих сохранениях Timer 1. Это один
доказанный частичный путь, но не глобальный high-water.
Все EAL windows Timer 1/EX0
сведены с прямыми callee targets: локальная цепочка
EX0 добавляет не более 4 байт от call site, а Timer-1 путь `0x06B6` — 3 байта
поверх entry frame. Остаются единый CFG join для live-depth каждого handler,
совместимые точки вложения, startup/foreground overlap и co-reachable sources.

Три hash-linked продолжения расширили именно этот conditional path.
`STARTUP-EAL-CALL-01` задаёт Timer-1 gate bytes отладчиком и наблюдает `SP=D2`
до `LCALL`, `SP=D4` после него и `SP=D5` после временного `PUSH DPSEL` (18
байт от reset `C3`). В этой точке `IEN1=0x40`, EX6 выключен.
`STARTUP-EAL-EX6-01` затем принудительно включает/запрашивает EX6 на `0xBFFF`;
его vector frame доводит `SP` до `D7`, четыре saves — до `DB` (24 байта от
reset `C3`). `STARTUP-EAL-EX6-02` отдельно наблюдает reset-started `IEN1=0x60`
на `PC=0x212B`, не меняет enable EX6, но принудительно задаёт Timer-1 gates и
`IEX6`; вложение до четырёх EX6 saves доходит до `SP=D4` (17 байт от reset).
Это отличает естественно достигнутое разрешение EX6 от искусственно заданного
запроса, но не доказывает совпадение событий. `EX6-01` остаётся самым глубоким
измеренным принудительным путём; все трассы завершаются в прологе и не доказывают
полный stack high-water или запас на плате.

Source audit самого `IEX6_0` (`j7es.asm:402..1318`) находит ровно четыре
`PUSH`/четыре парных `POP`, ни одного `LCALL/ACALL` и ни одной установки
`EAL`: локальный вклад принятого EX6 равен hardware frame 2 B + software
saves 4 B. Это закрывает глубину одного обработчика, но не глобальное
сочетание его с предыдущими ISR/callee/foreground frames.

Дополнительный listing-проход локализовал Timer 1 EAL-окна в
`0x062C..0x0645`, `0x0860..0x0873`, `0x089A..0x08B0`; каждый интервал
приходится на шесть сохранённых регистров Timer 1 и не добавляет `PUSH` или
`LCALL`, то есть его локальный вклад — 8 байт вместе с аппаратным кадром.
Девятибайтовый путь к `0x06B6` начинается после повторного разрешения
прерываний. В EX0 (`IE0_0`, vector `0x0003`) перечислены десять EAL-маскированных
участков: `0x0CBF`, `0x1615`, `0x1638`, `0x165B`, `0x167E`, `0x16F8`,
`0x1800`, `0x1824`, `0x1848`, `0x186C` (каждый длится до соответствующего
`SETB EAL`). На каждом локальный вклад — шесть entry-save и аппаратный кадр,
8 байт; это не максимум глубины всего обработчика. Serial vector `0x0023`
переходит к `RI0_TI0_0` по адресу `0xCB05`. Окно `0x4A5C..0x4A69` находится
в `CALC_ETM_PWM_PARAM` и содержит только активный двухбайтовый возврат от
вызова в `0x3C07`; COMSET vector
начинается в `0x4A6C`. Это исправляет атрибуцию и уточняет локальные глубины,
но не соединяет все максимумы с разрешёнными точками вложения. 67 байт остаются
over-approximation, не фактом переполнения или безопасности.

### Пакет 2: routine-body EAL loop `0x3F15`

Предшествующее `SETB EAL` в `0x3DED` держит EAL до `CLR EAL` в `0x3F09`.
В post-enable segment из 155 машинных строк есть четыре прямых вызова
(`0x3E0C`, `0x3E1A`, `0x3E4D`, `0x3E6B`); все их callee — leaf без `PUSH`,
поэтому локальный синхронный вклад ограничен одним двухбайтовым адресом
возврата в каждый момент. ISR overlap не включён.

В `SETB EAL` по адресу `0x3F15` отделён повторный scan loop от ветви
завершения. При `R0 != 0x90` управление через `0x3F1D` возвращается в
`0x3E88`, проходит только branch labels внутри диапазона и доходит до
`CLR EAL` в `0x3F09`; диапазон содержит 77 машинных строк без прямых вызовов
или `PUSH`; acyclic paths execute 59–73 instructions through the clear. `R0`
starts at `0x80`, advances by four for each four-byte group, and terminates at
`0x90` after four groups. Each of three nonterminal re-entry intervals uses
62–76 instructions from EAL-enable to clear; это счётчик инструкций, не
state-cycles или wall-time. Далее при маскированных прерываниях записываются
четыре байта, после чего `EAL` включается для следующей итерации. При `R0 == 0x90` поток
переходит в `0x3F20` с включённым EAL; caller-only CFG продолжения находит два
возможных первых сброса EAL (`0x2212`, `0x45F1`), 33 call sites, пять `PUSH` и
пять `POP` sites. В этом моделировании одновременно живы не более двух явных
save-байтов либо одного двухбайтового return frame; тела callee и ISR не
раскрыты. В частности, достижимый вызов `DIAG_SSM` в `0x43D1` содержит краткие
`CLR EAL`/`SETB EAL` вокруг чтения pending flag. Поэтому этот CFG сужает
продолжение, но не закрывает `OQ-RESET-005`, full-stack high-water или дедлайн.
Метод, hash listing и ограничения перечислены в
`docs/spec/reset-and-startup/SOURCE-CENSUS.md`.

Пересечение прямых битовых/байтовых обращений обработчика Timer 1 вектора
`0x001B` с reset-owned кодом выделило 15 адресов-кандидатов общего состояния.
В частности, подтверждены
разные адресные пространства для bit `0x7B` и direct byte `0x7B`; banked
direct `0x00` пока исключён до учёта PSW. Это сокращает область дальнейшего
writer/reader прохода, но не подтверждает runtime reachability или atomicity.
Проверка всех 22 `.asm`-файлов добавила владельцев для bit `0x43` (ADC path),
bit `0x45` (threshold writer и idle clear), а также bit `0x7B`/byte `0x78`
(guarded HSP message/receive reset). Это уточняет модульных владельцев, но не
закрывает переходы и гонки целиком.
Root-source sweep семи векторов нашёл дополнительные обращения в `0x0003`,
`0x0023` и `0x00DB` (он увеличивает byte `0x78`); вектор `0x0013` учтён
отдельно как source candidate из-за расхождения с `RETI` в reference BIN.
Для bit `0x3F` статически соединены set в `0x07B6` и foreground
snapshot/clear `0xB299..0xB2A1`; interrupt mask защищает чтение, но не clear.
`TIMER1-07/08` подтверждают forced vector/publish/clear interleaving; TIMER1-08
использует debugger-only clear для различения новой публикации. Естественная
достижимость и частота такой потери остаются открытыми.
Для bit `0x45` установлен source-visible writer set: threshold predicate
`CODE[0x60E0] < current-RPM byte` записывает флаг, idle-control route очищает;
Timer 1 и vector `0x0003` его читают. Физическая шкала операнда не определена.
Для bit `0x56` найден полный source-visible writer set: foreground clear at
candidate listing `0x2F2F` and set routes at `0x318E`, `0x38BF`, `0x3AEB`.
Timer 1/vector `0x0003`/foreground paths read it. The individual bit updates
are atomic instructions; branch reachability and the bit's common semantic
meaning remain open.
The remaining Timer-1-intersecting bit and byte addresses now have a
source-visible writer/reader crosswalk across the 22 modules and interrupt
roots. Same-numbered bit/direct-byte locations are distinguished, including
bit `0x7E` versus direct byte `0x7E`. Units and whole-system update ordering
remain open; package 2 stays `PARTIAL`.
Direct byte `0x4A` is the shared Launch-age counter: foreground arms/resets it,
reads `floor(count/8)` for the launch-limit table, and Timer 1 increments a
nonzero value once per 20 serviced interrupts until saturation at `0xFF`. The
RAM-map's 20-ms label is not a measured wall interval on the target. Byte `0x78`
is shared by compare-timer ISR, Timer 1, UART/HSP and foreground reply handling:
the source has separate `0x28` receive-gap, `0x14` command/reset, and `8`/`0x33`
reply-age gates. CT1 progression, cross-ISR overlap and target-time meaning
remain unresolved.

ADC4 lifecycle correction: the pinned reset initializer uses the coolant-
temperature calibration at `CODE[0x6104]` to seed `TWAT`, `XDATA[0xF99B]`,
and `XDATA[0xF9C7]`. The later DAD update consumes `F99B` as prior
charge-temperature model state and updates it with the load-selected target
and `CODE[0x5F07]`; these are separate lifecycle stages, not competing direct
sensor labels. A literal-address census finds two XDATA writes to `F9C8`: a
startup initialization write and the accumulated selector-4 publication. No
literal-address read of `F9C8` appears in the pinned assembly text. This does
not rule out computed/indirect access or a generic diagnostic/capture consumer,
so the endpoint and physical signal remain unresolved. The R11/124 XP1.18
upstream-O2 candidate and unknown firmware/board pairing do not establish the
physical input. No coolant, charge-air, or oxygen identity is assigned by this
matrix.

The later consumer of the selector-4 window is now source-resolved through its
state transition. `code_AD94` shifts the 16-bit sum left by three and saturates
on overflow; the following `+0x80` carry implements
`floor((sum+16)/32)` for the reachable 32-byte window. With elapsed gate
`F873 >= CODE[0x60B5]`, the raw mean is accepted only in
`[CODE[0x60B1], CODE[0x60B2])`; invalid values set mutually exclusive low/high
state bits and use the `CODE[0x7EF7]` fallback indexed by `F8AC`. A valid mean
uses `index=mean>>3`, `fraction=(mean&7)<<5` through the 33-byte table at
`0x6104`, subtracts `0x14` with a zero floor, and publishes `TWAT/F9C8`.
The one-shot `F9C9` predicate is strictly
`TWAT>CODE[0x5FB6] && uint8(TWAT-F9C7)>CODE[0x5FB5]`; one reset-started profile
observed `0x8B` against `0x72` and `F9C9:0→1`. Five direct-entry vectors begin
at listing address `0x2790`, after averaging/table lookup, so they cover only
the publication/latch suffix. The source comment identifies the table as
coolant-temperature calibration; the board/image pair and physical input stay
unproven, and no literal `F9C8` read is present in the source.

The C509-L manual now resolves the silicon-side selector mapping: the channel
field is `ADCON1.3..0`; AN2/AN4 share P7.2 and AN3/AN5 share P7.3. In the
R11/124 netlist those pins run through R6 to XP1.18 and R9 to XP1.37,
respectively. Two matched-checkpoint reset-started vectors co-drive the
simulator's AIN2/AIN4 channels and confirm stimulus-to-output correlation.
They do not establish reference-image/board pairing, the XP1 sensor function,
or natural execution of the source-mapped ADC path for the physical input; the
physical input remains open.

The reset-started ADC4 accumulation path is now partially simulator-qualified:
with raw `F80B=0x28`, successive `0x258C` entries showed count/sum
`00/0000`, `01/0028`, `1E/04B0`, and `1F/04D8`; the next boundary stop at
`0x277F` showed `F812=00`, sum `0x0500`, then the following acquisition round
started at count/sum `00/0000`. A matched post-store observation saw
`F9C8=0x72`. This confirms the 32-sample count boundary and next-round clear
for that one profile, not time cadence, other selector consumers, or physical
signal identity. See the hashed traces in `CLONE_SPEC.md`.

A reset-started simultaneous-input run confirms the four ordered raw routes
and first sums; a follow-up retained the same values through count 31, the
32-pass boundary, clear, and the next pass. It observed sums
`04D8/0763/026C` at count 31; `0500/07A0/0280` at `0x277F` with count zero;
`F9C8=72` after conversion; all three sums zero at the next `0x258C`; and
`0028/003D/0014` with count 1 after the following pass. `F825/F826` stayed
`14/14` for this constant selector-1 input, and post-boundary snapshots
included `F93B=89`, `F8AA=48`, and `F827/F8B2=15/15`. A separate reset-started
trace varied only AIN1 across `14→28→0A→3D`; the sum advanced
`0014→003C→0046→0083`, and extrema changed `14/14→14/28→0A/28→0A/3D`.
This confirms min/max updates over that four-sample sequence, not overflow or
all threshold cases. A separate reset-started trace now confirms the natural
selector-1 consumer response: sum `0x0140` produces mean `0x0A`, then the
zero-width baseline adaptation publishes `F827/F8B2=0x0B/0x0B` at the next
consumer window (`SENS-THROTTLE-RESET-LOW-BASELINE-01`). This is one low-end
profile, not qualification of the other throttle branches. A separate
reset-started trace now confirms the natural
`0x2999 → 0xB987` clear call and zeroed `0xF813..0xF822` span at return
`0x299C` for one profile. Exact individual consumer causality, remaining
threshold variants, wall-clock cadence, sensor identity, and fitted board
routing remain unresolved. All hashed traces are recorded in `CLONE_SPEC.md`.

The direct lookup's five simulator-only vectors are now confirmed on the
reset-started reference image. At `PC=0xFF001F05`, raw `F80B` and internal
`IDATA[0x49]` are current while `F99B/F9C7` are still the prior publication;
after five instructions, `PC=0xFF001F10` exposes the current pair. The
post-publication vectors are `00→D7`, `07→B0`, `08→AA`, `F8→03`, and
`FF→00`. This does not identify the physical signal or close the accumulated
32-pass path, its reset/cadence, or consumers.

## Итог пакета 14

`PARTIAL`. Межмодульные связи и основные места, где нельзя безопасно
экстраполировать локальные подалгоритмы, сведены в матрицу. Фаза 1 не может
быть заморожена: остаются обязательные контракты с физическими масштабами,
выходами, wire-level протоколами и target memory budget, где сейчас пришлось
бы угадывать. Независимый аудит и сборка CHM относятся к пакету 15 и пока не
начаты.

ADC4 classification также имеет один reset-started natural-path результат:
сумма `0x0280` дошла до pre-classifier entry с candidate `0x8B` при prior
`F9C7=0x72`; continuation естественно установил `F9C9` из нуля в единицу.
Это подтверждает только одну candidate/latch ветвь; физическая идентичность,
cadence, естественные граничные варианты и связь с heater/DTC не разрешены.

Для selector `0x08` контролируемое изменение только AIN8 с `1.2 V` до
`0.4 V` изменило count-32 sum `0x07A0→0x0280`, а на одинаковой точке после
потребителей `F93B/F8AA` изменились `0x89/0x48→0xA7/0x37`; sampled ADC4/AN1
результаты остались `F9C8=0x72`, `F827/F8B2=0x15/0x15`. Это подтверждает
реакцию selector-8 пути для двух профилей, но не полную формулу, пороги или
физическую идентичность.

Selector `0x01` получил аналогичный AIN1-only differential `0.4→0.2 V`:
count-32 sum изменился `0x0280→0x0140`, extrema стали `0x0A/0x0A`, а на той
же post-consumer точке `F827/F8B2` изменились `0x15/0x15→0x0B/0x0B`.
`F9C8` и `F93B/F8AA` остались на базовых значениях. Вместе с отдельными
ADC4 и selector-8 differential captures это подтверждает один natural
response profile для каждого из трёх accumulated consumers; полные threshold,
gate, overflow и cadence контракты всё ещё открыты.

ADC7 получил отдельную проверку конфигурационного gate и локального потолка.
На неизменённом reference HEX `CODE[0x5F00]=0x16`, поэтому профиль не входит
в reset-started ADC7 path: при 10 000 000 шагах PC достиг `0xFF002E2F`,
`IDATA[0x28]=0x02`, `IDATA[0x4D]=0`. В simulator-only варианте изменён только
этот конфигурационный байт (`0x16→0x96`): естественный reset-started путь дал
сырые/сохранённые пары `00→00`, `06→06`, `07→07`, `08→07`, `FF→07` на AIN7
`0/0.125/0.145/0.166/5 V`. Это переводит `ADC7-CLAMP-01` из `OPEN` в
`PARTIAL`, но не подтверждает профиль штатного BIN, cadence или физический
вход.

Follow-up заменил искусственно изменённый образ дополнительной проверкой
реального предоставленного `j7esa_v0.4.9_test.bin` без правки файла:
`CODE[0x5F00]=0xA9`, естественный reset-started маршрут достиг `0x1C10` с
`IDATA[0x28]=0x80`, а пять AIN7 профилей повторили пары
`00→00`, `06→06`, `07→07`, `08→07`, `FF→07`. BIN отличается от default на 13
байтовых позициях, но `0x1C10..0x1C28` совпадает побайтно; Intel HEX загрузки
проверен обратным восстановлением всех 65 536 байт и контрольных сумм записей.
Это подтверждает локальный clamp для предоставленного test-профиля, но не
меняет `ADC7-CLAMP-01` из `PARTIAL`: cadence и максимальный интервал не
установлены, а полный runtime-join ещё не проверен. Сверка закреплённого
исходника разрешила прежнее неизвестное имя потребителя: `RAM[0x4D]` является
базовым уровнем шума канала детонации; отдельная выборка ADC7 при селекторе 6
вычитает его с насыщением снизу в ноль и публикует байтовую пару результата
детонации. Это статический контракт; соединение baseline-init → event sample →
knock-event effect пока не проверялось эмулятором. 27-байтовый блок по BIN-
смещению `0x0453..0x046D` совпадает в default и test-profile images и статически
подтверждает gate, AN7, вычитание, saturating-underflow и публикацию пары.
Руководство C509 связывает
AN7 с P7.5; в R11/124 P7.5
соединён только с 22 кΩ на землю и не выведен на XP1. Совпадение этой ревизии
с ЭБУ и фактическое напряжение вывода остаются непроверенными.

Расширен R11/124 route crosswalk по экспортированному netlist: AN0/P7.0 идёт
на делитель KL15 (номинальный коэффициент `6.81/(24.9+6.81)≈0.2148`), AN1/P7.1
на XP1.16, AN8/P8.0 на XP1.40; AN9/P8.1 и AN12/P8.4 имеют 22-кΩ связи на GND.
Для AN10/11/13/14 внешний узел в этом netlist не показан; P7.6 отдельно
соединён с XP1.75, но по таблице C509 не является ADC-входом. Это только
электрическая карта ревизии R11/124, без sensor labels и без доказанного
соответствия установленному ЭБУ; ledger и статусы сценариев не изменились.

Дополнительная reset-started трасса `DAD-ACQ-01` естественно прошла локальный
диапазонный переход на виртуальном ADC3: `AIN3=0 V` дал `F80C=00` и установку
direct bit `0x1E` при нулевом `F99E`; после изменения только `AIN3` на 2.5 V
следующий сырой sample был `0x7F`, а монитор очистил флаг и загрузил `F99E=04`.
Пороговые байты reference BIN равны `04/FD`. Это сужает пробел в эмуляторном
локальном ветвлении, но не квалифицирует физическую неисправность, единицы,
период или связь high-side флага с физическим датчиком; fallback-consumer и
соответствие платы образу также не установлены;
`DAD-ACQ-01` остаётся `PARTIAL`, общий реестр не изменён.

В той же трассе последующие пять raw-`FF` проходов естественно провели
`F99E` через entry values `04/03/02/01/00`; первые четыре возврата оставляли
оба флага сброшенными, пятый установил direct bit `0x26`, сохранив `0x1E`
сброшенным. Значит локальная верхняя ветвь для `FF>FD` теперь проверена вместе
с нижней ветвью и возвратом в середину. Не проверены физическая интерпретация,
время между проходами и воздействие на диагностический/выходной потребитель.

На первом наблюдённом caller после reset до расчёта `F876:F877` и
`F896:F897` были `0000`; у первого low-sample входа в monitor они стали
`003C` и `0029`. Это фиксирует начальную пару и первый результат только для
данного reset-started профиля; полный набор reset writers и других callers
остаётся неустановленным.

### Пакет 3: уточнение статических ссылок `F8B6`

В pinned source буквальный поиск находит загрузку адреса снимка P5 в
`code_5A2B` и ровно одно дополнительное вхождение адреса `F8B6` в списке
входов общего diagnostic record helper `0xC0C2`; других буквальных ссылок на
этот адрес в тексте исходников нет.
Это сужает статический поиск потребителей, но не доказывает естественный
выбор записи диспетчером и не исключает вычисляемые указатели. Следовательно,
связь с vehicle speed остаётся недоказанной, `VEHSPEED-LINEAGE-01` остаётся
`OPEN`, а пакет 3 — `PARTIAL`.

### Пакет 3: условный табличный канал `0x59`

В pinned source отдельная ветвь срабатывает при `CODE[0x5F00].5`, вызывает
ADC с запросом `0x59`, индексирует результатом 256-байтовую таблицу
`CODE[0x98A7..0x99A6]` и пишет выбранный байт в `XDATA[0xFF3F]`. Для
закреплённого reference BIN вся таблица равна `0x80` (SHA-256 таблицы
зафиксирован в `docs/spec/sensors/resources.md`); gate в стандартном образе
закрыт. Это только статический контракт: естественный gate, физический вход,
читатели `0xFF3F` и downstream-реакция не установлены. Спецификация
`SPEC-sensors-009` остаётся `draft`, без эмуляторного вектора; сценарии и
итоговый статус пакета не изменены.

### Пакет 3: жизненный цикл ADC4 и `F99B`

Сверка pinned source закрывает прежнюю неоднозначность меток на уровне
жизненного цикла. Reset-путь преобразует выборку ADC4 по таблице ДТОЖ `0x6104`,
публикует результат в `TWAT` и использует его как начальный seed
`XDATA[0xF99B]`/`XDATA[0xF9C7]`. Более поздний DAD-путь читает `F99B` как
предыдущее состояние модели температуры заряда, применяет выбранный по режиму
целевой табличный результат и фильтр `CODE[0x5F07]`, после чего обновляет
`F99B/F99A`. Следовательно, эти source labels относятся к разным этапам
состояния и не доказывают прямое измерение температуры заряда каналом ADC4.
Это не разрешает физический вход: connector/image pairing остаётся
неизвестным, а отдельный накопительный путь по той же lookup-таблице
публикует `F9C8`. `COOLANT-LINEAGE-01` и `ADC4-CLASS-QUAL-01` остаются
частичными; статусы сценариев не изменены.

### Пакет 6: связь топлива, compare-целей и выходных каналов

Новый MOD06 draft сводит running candidate correction, отдельные selective-pair
и collective-start routes, normal/emergency ignition maps, dwell-map selection
и stop/re-arm. Исправлена существенная арифметическая граница: для
`P=XDATA[0xF842]:XDATA[0xF841]` source MDU computes
`Q=floor(16*P/12) mod 65536`, so `P=0xC000` wraps to `Q=0`; это не raw `16P`
compare offset. Для основной таблицы маршрутизации bit 2 индекса заменяется
из `direct[0x2A].0`; в `A558`-табличном маршруте каждый допущенный канал
предварительно получает весь byte `direct[0x7C]` в `CCL1`. Поскольку нет новых reset-started
MOD06 BIN traces, `INJ-01`, `IGN-01` и связанные проверки остаются без
изменения; hardware/bank/timer interpretation не повышена.

### Package 9: protection requests, event masks, and physical actions

`docs/spec/protections/` now contains MOD10 contracts for J7ESA knock handling
and global over-rev state, plus separately labeled OpenJ7 requirements for an
independent Launch Control machine, selectable global/per-cylinder cutoff
scope, and the user-selected J7ES misfire algorithm. The misfire lane selector
and event-mask consumer are not physical cylinder IDs. Generic J7ESA DTC
serialization is kept separate from an unproven natural detector producer or
fuel/ignition reaction. Eight Tier-A questions name the missing evidence:
matched input hardware, knock-to-spark trace, over-rev producer/release/output,
LC guards, channel mapping and fallback, reset-started detector vectors,
lane-to-output identity, and DTC producer/consumer lineage. No reference-BIN
vectors were run and no related scenario was promoted.

### Package 10: heater semantics, auxiliary slots, and output drivers

`docs/spec/output-drivers/` normalizes six MOD11 contracts. The user's
confirmed upstream-heater match authorizes CHM's documented stage semantics,
but not its hidden equations, 100-ms runtime cadence, 7000-ms calibration, or
output mapping. J7ESA's two selector-4 conversions remain different state
chains. The three-slot evaluator and output-state merge/serial frames are
source-defined, while driver acceptance and natural scheduling are not. The
four-byte diagnostic transaction is present behind a runtime gate, but bit
meaning, DTC consumer, and shutdown response remain unknown. XP1.70/OUT4/P9.1
and XP1.48/OUT13 remain board hypotheses until revision/image matching and
loaded pin tests. Eight specific blockers are in `OQ-OUT-001..008`; no
reference-BIN vector or scenario promotion was added.

### Package 11: diagnostic profile boundaries

The profile boundary is now indexed in
`docs/spec/diagnostics/SOURCE-CENSUS.md`: `INIT_S0`, RX/TX handling,
`CHK_MSG`, dispatch/error processing, response selection and TX service are
cross-linked to MOD07. The included `EE` sentinel route is kept separate from
the ordinary parser; the optional telemetry path remains source-only. The
source/document RAM-mode pair is a conditional match, not a natural session
or public-protocol validation. Standard January 7.2, internal J7ESA UART,
OpenOLT/SMS_v3 and OpenJ7 native RAM remain four separate profiles. Twenty
existing emulator vectors are selected-field observations, not complete
sessions; no scenario status changed.

### Package 12: RAM calibration, A2L binding, and live edits

`docs/spec/ram-calibration/` adds seven MOD12 contracts and links them to the
extended engineering contract in `docs/ram-calibration-spec.md`. The roster
separates stable OpenJ7 map IDs from J7ESA selectors and captures the user's
required large-map examples in byte-exact budget math. C509-L on-chip XRAM is
3 KiB at `0xF400..0xFFFF` but overlaps external XDATA; existing scaffold
reservations mean gross arithmetic is not a linker proof. The current RAM core
is one-bank/in-place and does not implement the specified whole-bank
transaction. A2L binds descriptors to an exact BIN; transport frames remain
MOD07 responsibility. Seven `OQ-RAM` questions, seven unrun source oracles and
ten unrun target acceptance cases mapped to `RAMCAP-01..10` are recorded. No emulator/BIN vector or
scenario promotion was added; ledger unchanged at 122 / 13 PASS / 43 PARTIAL /
51 OPEN / 15 other.

### Package 13: calibration-map containers and metadata sidecars

`docs/spec/calibration-formats/` captures seven MOD13 draft contracts for the
observed `.j7` container, record families, CTP 3.1 vs CTM 1.0 profile split,
descriptor-to-BIN binding and independent A2L/`.j7` outputs. The 15-file local
corpus passed a bounded framing scan; the paired 501-record files establish
profile length deltas only. They do not establish checksum, generated-writer
compatibility or CTPro save/reopen behavior. Unknown bytes and records remain
preserved; unsupported storage codes and address mappings stay opaque/read-only.
Nine `OQ-FMT` blockers are recorded. `.j5`/`.b54` support is not inferred from
the converter's file filter, and firmware scenario statuses remain unchanged.

Package-14 source closure was rechecked against the pinned repository: all 22
local `.asm` files are represented, all 21 non-root modules appear in the root
include list, and the only unresolved include is the external `C509.MCU`
device file. The matrix has 13 cross-system chains; these joins remain a
review index, not a claim that each end-to-end behavior is closed.

### Package 3 addendum: supply-voltage fan-out

The selector-0 path separates raw sample `F80D`, filtered Q8.8 state
`F950..F951`, threshold/fallback selection, and normalized output `F978`. The
same normalized byte is consumed by multiple independent control paths:

| Consumer | Source-selected data | Boundary of the current contract |
|---|---|---|
| Injector dynamic addition | `F978` → `CODE[0x71D8]` → `RAM_50/F850` | Table axes, physical volts, and final pulse-time effect remain separate obligations. |
| Upstream-sensor heater pause | `F978` → `CODE[0x7F8E]` → pause state | Heater mode and actual output actuation remain in MOD11. |
| Ignition dwell | `RPM_RT × F978` → `CODE[0x8B00]` or `CODE[0x9194]`, selected by `CODE[0x5F00].1` → `F84D` | Dwell units, natural slot publication, scheduler timing, and physical coil output remain in MOD06/MOD04. |

Raw selector-0 use is now split into four local contracts: filtered state and
`F978`; six-call qualification through `FA8D`/`RAM_29.4`; the main
`RAM_29.4`/`RAM_29.5` sequence using `F87C`, `60AA`, `60C9`, then the
`F804`/`A2B1+TWAT_RT` wait route; and the post-`ENG_STOP` `PSM`/`F9C1` helper.
Only their source transitions are closed. ADC polarity/voltage scale, cadence,
the indexed table's engineering axis/time unit, natural reset-started joins and
board-level effects remain open. Its pinned-BIN 37-byte read extent and known
`0..36` writer range are fixed. In particular, the raw caller is not a
consumer of filtered `F978`, and these paths must not be collapsed into one
fault policy or assigned the M86A physical scale.

### Пакет 3 addendum: selector-3 diagnostic state and status-byte sharing

The conditional selector-3 path has a source-complete local arithmetic chain,
but not a validated hardware or diagnostic interpretation:

| Stage | Source contract | Remaining join |
|---|---|---|
| Reset seed | `Options.0=0` and raw `[0x28,0x3C)` seed `F9B1` and threshold `F9B2`; accumulator starts at `0x032E` | Natural option value and physical input range |
| Periodic monitor | Eight state gates; `Q'=(Q+raw-F9B1) mod 65536`, output `floor((Q'+8)/16) mod 256`; output becomes next feedback | Natural cadence and reference-BIN gate/candidate boundary vectors |
| Qualification | Strict candidate `>F9B2`, clear count on any failed candidate/gate, set on 51st consecutive qualifying pass | Natural qualifying sequence and interruption recovery |
| State publication | At latch, `P1.3` selects `F9C2.2` or `.3`; setter preserves the other bit | Meaning, clearing lifetime, other status-byte writers/readers, electrical pin/net |

The shared `F9C2` byte also participates in startup status, adaptive-control
gates, and other diagnostics; bit 2/3 must not be named as a unique crank DTC
until its complete reader/writer lineage is traced. `SPEC-sensors-012` remains
draft with zero reference-BIN vectors, and no scenario status changes.

### Пакет 3 addendum: selector-2 dual representation and retry coordination

| Stage | Source contract | Remaining join |
|---|---|---|
| Configuration branch | `CODE[0x5F00].3=0` selects selector 2; otherwise selector 0x56/0x52 is table-converted to `FF40` | Natural configuration and exact reference-BIN path correlation |
| Conversion result | One conversion yields raw `ADDATH` and packed `F5FF=4*ADDATH+ADDATL.7:6` | Conversion-complete timing and physical channel/net |
| Filter and comparator | Raw → `FAA8`; `F811` moves by signed `ceil(abs(delta)/2)`; `F964=4*F811`; prior-state-selected threshold updates `RAM_2C.7` | Threshold engineering units and downstream table/actuator effect |
| Retry coordination | Generic and direct conversion paths consume `RAM_28.3`; selector-1 event-time path and cyclic acquisition paths set it | Whether a natural interrupt collides with foreground conversion; retry trace and completion bound |

Existing reset-started AIN2 sweeps remain reference-image stimulus evidence,
not proof that this exact source caller ran. `SPEC-sensors-013` stays draft,
vector count remains two, and no OpenJ7 scenario status is promoted.

### Пакет 3 addendum: source boundary for the ADC sample window

Pinned-source tracing fixes the counter operation more narrowly than the
reference trace alone: `F812` increments after selector 1, and consumers run
only when the incremented byte equals `0x20`; the firmware then clears the
counter before processing selectors 4, optional 8, and 1. The shared helper
clears `F813..F822` only after those consumers. It does not clear `F812` or
`F825/F826`.

Reset code does not explicitly initialize this external-memory window. The
optional OLT boot copy ends below `F400`; the shared startup loops clear IDATA.
Therefore the existing zero-seeded 32-pass BIN trace qualifies steady-state
behavior for that initial state, but not arbitrary power-on XDATA or elapsed
cadence. `OQ-SENS-004` remains open for those target joins; no scenario status
changes.
#### MOD02 — no-crank foreground cycle baseline (2026-10-29)

`TIMER1-06` records two reset-started no-crank passes in the reference BIN.
From the pending-bit/clear site at `PC=0x2130` to the ordinary-tail back-edge
at `PC=0x4663`, Keil `STATES` advanced by 4,877 and 4,766 approximate target
cycles. This narrows only the default low-load pass body; loaded branches,
memory wait cycles, physical clock, worst-case deadline, and watchdog margin
remain unresolved. See `docs/spec/reset-and-startup/vectors.json` and
`SPEC-reset-005`.

The same reset/startup area contains a distinct Timer-1 bit `0x3F`
(`IDATA[0x27].7`), separate from scheduler latch `0x48`. `TIMER1-07` shows the
pending Timer-1 vector arriving after `JNC` at `0xB29F` but before foreground
clear at `0xB2A1`; its pre-set flag cannot prove a new ISR publication.
`TIMER1-08` uses a debugger-only clear at the vector to isolate that publication:
the ISR sets the bit at `0x07B6`, returns to `0xB2A1`, and the foreground clears
it. This establishes a local lost-update interleaving under seeded conditions,
not natural reachability or timing. `SPEC-reset-005` and
`TIMER1-CADENCE-01` remain partial.

#### MOD02 — reset-started ROM-ID failure route (2026-10-29)

`RESET-ROMID-FAILURE-01` reuses the pinned reference-image reset run in which
the normal initialization path reaches the carry-set one-wire cleanup
continuation. The log samples XDATA destination bytes `0xF6F8` and `0xF6FF` as
zero at cleanup and the stable dispatcher. This is a limited dynamic check of
the default simulator's failure route; it is not a slave-device transaction,
does not sample all eight bytes, and does not validate presence, bit timing,
command compatibility, CRC success or board wiring. `SPEC-reset-008` remains
open for the physical interface qualification; software acceptance and
rejection are now covered by separate synthetic SFR samples below.

#### MOD02 — paired synthetic ROM-ID CRC decision (2026-10-29)

`RESET-ROMID-VALID-SYNTHETIC-01` and `RESET-ROMID-CRC-REJECT-01` are
reset-started runs against the same reference HEX and differ only in the final
fixture byte (`E9` versus `E8`). At the one-wire cleanup continuation, the
accepted fixture has `PSW.C=0` and its eight bytes survive to the dispatcher;
the one-byte mutation has `PSW.C=1`, and caller cleanup zeros all eight bytes.
This isolates the software CRC branch and its caller effect from the unrelated
alternating-`AA` failure stream. Both inputs are injected at SFR read events;
neither establishes a physical P9.3 waveform, DS2401 compatibility, or board
wiring, so `OQ-RESET-001` remains open.

#### MOD02 — C509-L XRAM and external data-space boundary (2026-10-29)

The pinned source writes `SYSCON=0` during startup; C509-L manual semantics map
`0xF400..0xFFFF` to its 3-KiB internal XRAM when `XMAP0=0`. The reset-started
copy vector observes this setting. The C509 manual says XRAM survives reset
while power remains present but is undefined after power-up. The R11/124 export
lists a flash and serial EEPROM but no discrete SRAM. Consequently, upper-XDATA
retained-state claims are now tied to on-chip volatile XRAM, while the
`0x0000..0xF3FF` copy test remains simulator-only external-bus behavior. This
clarifies MOD02 and narrows `OQ-RESET-003`/`OQ-RAM-002`; it does not close the
checksum lifecycle, stack budget, or other-board profile.

#### MOD02 — global interrupt-mask source census (2026-10-29)

The direct source audit reconciles 32 `CLR EAL` plus two `CLR IEN0.7`,
28 `SETB EAL` plus two `SETB IEN0.7`, and one saved-state `MOV EAL,C` restore
with the pinned ASEM listing. It catalogs the reset/checksum, Timer-1, ADC/MDU,
compare-output and shared-state windows. This narrows static source ambiguity,
but does not establish reference-BIN reachability, maximum interrupt-off time,
or runtime stack high-water.

For retained state, the source path is not a read-only checksum snapshot in all
cases: startup recovery and the power/engine-off writer first normalize the
64-byte `0xF4D2..0xF511` window by zeroing entries whose bit 7 is clear; only the
first writer then sums that modified window. `RESET-CHECKSUM-NORM-01` confirms
the transformation for eight debugger-seeded bytes on the reset-started first
writer branch. The separate commanded-reset sum path does not call the same
helper at its join. The pinned source also shows later startup writes, after
the retained-state checksum branch:
under the retained/adaptation flags it fills `0xFD00..0xFDFF` with `0x80` and
stores `0x80` at `0xF97F`; a separate gate can zero all 64 bytes at
`0xF4D2..0xF511`. These affect state used by later checksum snapshots and link
MOD02 reset recovery to the MOD09 learned surface. Source ranges and gates are
now explicit; reference-BIN equivalence, natural data lifecycle and the physical
power-off boundary remain open.

The eight direct `DPTR=#0F4D2h` sites in the pinned assembly distinguish three
sum readers from the startup clear, two error-processing update loops, the
bit-7 normalizer and a conditional 64-byte cleanup in `code_DA23`. The direct
literal inventory confirms that this checksum input is mutable state, not a
static calibration block; computed aliases and source/BIN identity are not
closed by this census.

`DIAG-RX-01` now uses a source-predicate-conforming fixed-length `0x81` candidate
and breakpoints at the foreground message gate, `CHK_MSG` and `FMT_RPL`. The
reset-started simulator receives all eight bytes but remains at
`PC=0xFF002E2F`; none of the breakpoints is reached and no response is emitted.
This narrows the missing evidence to execution/admission before parser entry;
it is not evidence that the candidate was rejected by the parser and does not
establish natural ECU session/reset behavior.

Watchdog timing addendum for the reset/startup row: the source path
`0x41E9→0x4287` now has a full conditional refresh-gap bound of
`62,163+2N` machine cycles (`N≤6`, hence ≤62,175) when the C509-L ADC timing
profile for `ADCON1=0` is valid. The cycle ratio is below 2.97% of the nominal
`WDTREL=0x80` reload window (`2,096,896` machine cycles), but it is not a
measured or target-qualified margin. The ADC profile requires `fOSC≤8 MHz`,
whereas the owner-confirmed nominal 16-MHz January 7.2 profile yields
`fADC=4 MHz`, above the C509-L limit; therefore the `N≤6` ADC timing premise
does not qualify this path for the normal ECU clock. Actual oscillator
tolerance, PE/SWD startup mode, source-to-reference-BIN mapping, conversion
behavior at the out-of-limit ADC clock, and bounds for all other refresh
intervals remain open. Package 2 remains `PARTIAL`.

The reset-entry external-copy path `code_EA02..code_EA20` has a separate
source-only page-feed bound: 3,330 cycles between ordinary page pairs and at
most 3,339 cycles across the terminal-page/repeat transition, versus a
131,056-cycle reset-default window. This applies only if the source copy route
is selected and the pinned code path matches the image; external-device
selection and reference-BIN correspondence remain open. No scenario status
changed.

The source census also bounds four unconditional repeat bodies: 6 cycles in
`code_59C2`, 5 in each of `code_ACBE`/`code_ACCF`, and 4 in `code_42DA`, measured
from one completed `SWDT` to the next. These local cadence results do not cover
the ADC-bearing loops, exit paths, or `ENG_STOP` transition; no scenario was
promoted and the package remains `PARTIAL`.

### Reset cause → external-memory gate

`RESET-WDTS-GATE-01` adds a reference-BIN C509-L trace for the branch that
previously had only source-side evidence: after a forced watchdog reset the
dispatcher reaches `0xDF40` with `IP0=0x40`, `DPTR=0x0007`; its next breakpoint
is `0xDF75`, not `0xDF54`/`0xDF6A`. A later startup checkpoint samples `IP0=0x34`.
The PC was forced to the terminal loop before timeout, so this verifies only the
WDTS gate in that simulator route. Natural terminal-loop entry, OWD generation,
and fitted-board timing remain unverified; no scenario status is promoted.

The paired `RESET-OWDS-IGNORE-01` starts at reset and debugger-seeds only
`IP0.7=OWDS` at the cause gate (`IP0=0` beforehand); execution continues to the
copy endpoint `0xDF6A`, `DPTR=0xF400`. This tests the image's bit selection, not
natural OWD cause generation or physical reset behavior.

#### MOD02/MOD07 — shared protocol timing byte `IDATA[0x78]`

The pinned-source ownership map now joins the CT1 overflow increment, Timer-1
receive timeout / command branch, UART and HSP boundary resets, and foreground
`SEND_RPL` thresholds. C509-L places Timer 1 and CT1 overflow in group 4 at the
same priority, with Timer 1 first in same-level polling; `SEND_RPL`'s two
threshold reads are separate instructions. This defines source-level event
arbitration, not actual CT1 operation in the supplied image: the existing
`DIAG-INTERBYTE-01-seeded-eal-no-ct1-transition` accepts a byte and enables ECT1
but sees no `CT1F` or `IDATA[0x78]` transition over the recorded simulator gap.
Counter readback and a cycle-accurate 39/40/41-overflow trace remain open
(`OQ-DIAG-007`). No scenario status is promoted; MOD02 remains `PARTIAL`.

#### MOD02 — reset-started foreground checkpoint order

`TIMER1-09` observes the default reference-BIN no-crank path at selected anchors:
`0x213E → 0x219E → 0x21D6 → 0x42E3 → 0x4663`. The scheduler latch is set at
the initial `0x2130` wait/release checkpoint and clear by admission at `0x213E`.
The armed `0x43C6` diagnostic and `0x45AF` message checkpoints are skipped on
that pass; a second pass is only partially sampled. This validates selected
checkpoint order in the tested image/profile, not all stage guards, every
source-graph stage, worst-case timing, or watchdog margin. No scenario status is
promoted; MOD02 remains `PARTIAL`.

#### MOD02 — commanded-reset terminal checksum tail

The pinned source/listing gives a fixed 7,450-machine-cycle body from the
`0x45F1` join through final `SETB SWDT` at `0x462C`. It then selects
`WDTREL=0x7F` and enters a no-refresh wait (1,008 machine cycles, 378 µs at
illustrative 16 MHz). `WDT-04` confirms terminal checksum/reload state and
simulator reset after PC-forced entry. This does not bound prior command,
stepper/`ENG_STOP`, or watchdog age, nor physical time; no scenario status is
promoted and MOD02 remains `PARTIAL`.

For the active-stepper command-reset branch, the six-cycle refresh loop feeds
through the wait. From its last `SWDT` at `0x45E0` to the terminal feed at
`0x462C`, the source path is 7,514 uninterrupted machine cycles (including the
64-cycle equality/position/`ENG_STOP` continuation and 7,450-cycle checksum
tail). This is 0.3583% of the conditional `WDTREL=0x80` window, but excludes a
possible ISR before `CLR EAL` and does not bound the alternative no-stepper
branch or the overall pass. `WDT-06` confirms the selected reference-BIN
wait/exit/tail path with debugger-seeded PSM and gate state, but is not a
runtime measurement of the source cycle count or physical stepper movement.
The source labels `CODE[0x6082]` as maximum idle-air position in steps with a
default of `0x7F` (127); the calibrated reference image uses `0x9A` (154).
`WDT-06` observes the latter loaded as `USSM`, classifying the difference as
calibration data rather than control-code mismatch. Calibration identity in
other images and physical actuator travel remain open. No scenario status is
promoted.

#### MOD02/MOD06 — shared output and diagnostic byte `IDATA[0x2E]`

| State | Source-level dataflow | Remaining cross-contract join |
|---|---|---|
| `.0` | CE-lamp routine produces the bit; foreground publishes it to `F9A7.4`; diagnostic selector 12 can also alter it. | CE-lamp driver polarity, command reachability and whether test state is distinguishable from normal indication. |
| `.1..3` | `RAM_79` gates select RAM_2E override state for fan, A/C and fuel-pump branches; fan state propagates to `RAM_28.1`, `F8BF` and `F9A7.7`, pump state to `F9A7.3`. | Configuration/profile coactivity, exact A/C output branch and fitted electrical drivers. |
| `.4..7` | Output-test selectors 1–4 toggle state bits alongside P4.2/P4.1/P4.0/P4.3 writes. Whole-byte `&0xF0` prevents another low-nibble test setup when any is set. | Readback polarity, timeout/recovery lifecycle, physical connector mapping and natural protocol entry. |

This direct xref reconciles RAM ownership but does not make output diagnostics
or actuator control a closed runtime contract; package 2 remains `PARTIAL` and
no scenario state is promoted.

#### MOD02/MOD03/MOD05 — Timer-1 sample accumulator and EX6 snapshot

| Stage | Source-level dataflow | Remaining join |
|---|---|---|
| Timer-1 accumulation | `Options.0=1`: raw ADC low/high bytes add to `RAM_30/31`, carry to `RAM_56`, count `RAM_32++`; `Options.0=0`: CODE tables `A358/A458` produce a 16-bit addend, with pair/count commit skipped on carry. | Natural cadence, count/high-byte overflow consequences and exact configured image. |
| EX6 handoff | At the matching `R7==RAM_3C` / `RAM_26.3` gate, copies the live sum/count to `RAM_34/35/7F` and `RAM_33`, then clears live state. Timer 1's update is EAL-masked; EX6 has higher configured priority. | Frequency and minimum/maximum samples per group; pending Timer-1 coalescing during EX6. |
| Downstream | IE0 consumes the 16-bit sum/count path; DAD helper consumes the snapshot including `RAM_7F`. | Full mode-dependent conversion/output contract and reference-BIN/source correspondence. |

The adjacent `HSP_SEND_MSG` call does not directly read the accumulator bytes;
transport timing and sample-group ownership remain distinct contracts. No
scenario status is promoted and package 2 stays `PARTIAL`.

#### MOD02/MOD03/MOD04/MOD05/MOD06 — direct override byte IDATA[0x7A]

| Bit | Override/data path | Consumer join still needed |
|---|---|---|
| 0 | Service value replaces the ordinary ALF_2 refresh from ALF_1. | Payload scale and complete ALF_2 writers/readers. |
| 1 | Service value occupies XDATA[0xFF47]; fixed seed and one phase-mode table refresh are gated. | Phase encoding, consumer timing and profile reachability. |
| 2–3 | Supplied UOZXX_1 skips listed angle recomputations; when both bits are set, XDATA[0xF88F] is added. | Byte scales, ordering against later angle corrections and image identity. |
| 4 | Supplied IDATA[0x6F] blocks the calculated injection correction coefficient from replacing it. | Full correction-factor arithmetic and unguarded writers. |
| 5 | Supplied USSM skips several mapped/idle-regulator replacement sites. | Meaning, units, remaining writers and regulator interaction. |
| 6 | Supplied XDATA[0xF849] is reused as base desired idle speed; one in-motion temperature offset is gated. | Table-coordinate units, subsequent target adjustments and natural reachability. |
| 7 | Supplied TWAT is preserved through the selector-4 window-conversion branch. | Physical sensor identity, value scale and other writers. |

All eight service setters share the distinct request-side format selector
RAM_2F.7 to choose the payload byte at XDATA[0xF706] or XDATA[0xF707]. That
selector is not part of the override byte. Its naming/bit-address coincidence
with the direct byte address 0x7A is also not ownership: RAM_2F.2 is a separate
UART receive-parser state. Source ownership is now enumerated, but payload,
lifetime, physical and image joins remain incomplete. No scenario status is
promoted; package 2 remains PARTIAL.

#### MOD02/MOD05 — shared learning correction accumulator IDATA[0x6E]

| Stage | Source behavior | Remaining join |
|---|---|---|
| Initialization | Reset-entry, narrowband first-entry and wideband first-entry routes can clear the same byte; both feedback paths use a shared initialized-state bit. | Whether the two learning routes are mutually exclusive in each configured build and their natural callers' ordering. |
| Narrowband temperature step | Adds/subtracts a temperature-indexed signed step and locally applies the ±0x50 threshold route. | Actual caller cadence, calibrated temperature step and status-counter timing. |
| Indexed surface update | When gated and on the current cell, adds old-minus-new cell delta modulo 256; this writer has no local ±0x50 clamp. | Reachability relative to the narrowband clamp and wideband update; the full stored-byte lifetime range. |
| Fuel coefficient | Adds the signed accumulator to the calculated correction coefficient when learning state is active; published result is bounded to 0x0F/0xF0. | Reference-image execution and complete path to injection scheduling. |

The ±0x50 limit is local to one update path and must not be applied as a global
invariant for the shared byte. No scenario status is promoted; package 2 remains
PARTIAL.
