# План завершения спецификации OpenJ7

## Текущий статус аудита — 2026-11-10

- **Спецификация:** текущий generated guard подтверждает `F=178/178`, без
  unlinked CFG functions, missing function items или guard errors. Это не
  снимает отдельные открытые протокольные и интеграционные ограничения.
- **Реестр:** `COVERAGE.md` обновляется из текущих SPEC-items. `F` считается
  по 178 eligible functions; 180 связанных SPEC-items имеют статусы
  `locked/reviewed`. Сохраняемые legacy rows помечены как миграционный хвост,
  а не как текущие F-функции.
- **Сверка счётчиков:** повторный запуск `spec_completeness_check.py` после
  исправления BIN-only metadata дал `198/198` module-linked functions,
  `F=178/178`, `0` ошибок и `280` function-level module items. Coverage
  generator отдельно индексирует `293` уникальных module SPEC-items:
  `178 locked`, `60 reviewed`, `55 draft`. Добавлен отдельный reviewed Tier-B
  item `SPEC-diagnostics-079` для документированного OpenOLT XOR-преобразования;
  он не является CFG-функцией и не меняет `F`. В частности, 13 сенсорных
  profile/system items имеют заголовки уровня `##` и остаются вне
  function-level guard; они не должны ошибочно включаться в знаменатель F.
- **CHM:** `NOT REQUIRED` для закрытия текстового этапа. По текущему указанию
  владельца не собирать CHM, HTML или PDF ни для OpenJ7, ни для J7ESA; старые
  артефакты являются историческими и не входят в критерии приёмки этого этапа.
- **Ограничения:** 34 непроверенных B-OQ занесены в отдельный Stage-3/Stage-4
  ledger в `KNOWN-GAPS.md` (27 stimulus-required + 7 reference-profile gaps).
  Обновлённый crosswalk включает динамические `CODE[base + index]` адреса:
  277/321 CODE locations имеют точное имя записи `.j7`; 44 адреса не имеют
  точной записи с началом по данному адресу. Именованы 41/58 активных table
  resources; 17 таблиц и 87/115 runtime variables без уникального имени
  остаются address-specific `UNRESOLVED`. Два output-driver IDs являются
  retired и не входят в набор активных калибровок. 39 непустых UI-подписей
  семи конфигурационных байтов сохранены отдельно в
  `docs/spec/_generated/j7esa-config-bit-labels.json` с адресами, номерами
  битов и provenance pinned flags-record; это не source-symbol aliases.
  Для `SPEC-diagnostics-026` теперь установлены четыре точные `.j7` подписи
  шумовых порогов (`0x5F64`, `0x5F66`, `0x5F78`, `0x5F7A`); единицы и двухбайтная
  размерность словарём не подтверждаются.
  Точное имя `CODE[0x5F9C]` добавлено для HIP9011; `0x5F9D..0x5F9F`
  остаются отдельными address-specific unresolved entries.
- **Ревью полноты 2026-11-10:** `docs/spec/ARCHIVE/reports/completeness-review-2026-11-10.md`
  фиксирует, почему `F=178/178` не равен полной готовности к C-коду, и
  перечисляет остаточные пробелы по ускорительному обогащению, защите
  нейтрализатора, OLT/K-line, persistent error storage, `.j7` crosswalk, EN
  и текущей CHM-сборке. В этом проходе точные локальные byte/Q8 формулы
  обогащения, порядок knock/catalyst clamp и XOR-преобразование OpenOLT из
  `OltProtocol.doc` внесены в профильные SPEC; цепочки signal provenance,
  общие профили и полная OpenOLT-транзакция остаются открытыми.
- **EN follow-up:** генератор сохраняет проверенные полностраничные EN-версии
  и проверяет item-level overrides из `docs/chm/translations/en/spec/items/`
  на точный SPEC-ID и отсутствие кириллицы. Переведены 9 полных страниц
  (19 items) и 54 отдельных пункта (73 SPEC-items суммарно); все 63 source
  Markdown-файла проверены, кириллицы нет. Последние добавленные overlays —
  `SPEC-diagnostics-032..033`, перед ними `SPEC-diagnostics-029..031`.
  EN `SPEC-diagnostics-065..071` содержат независимые статические диаграммы;
  ветвление очистки в `066` сохраняет неизвестное значение входного флага,
  `067` ограничивает сумму конкретным буферным helper, `068..070` содержат
  проверенные формулы полей, длины и checksum, а `071` фиксирует 8-байтовую
  успешную запись и две отдельные ветви кода результата. Также переведены
  `SPEC-load-002`, `SPEC-mixture-001`, `SPEC-diagnostics-079`,
  `SPEC-reset-033` и `SPEC-diagnostics-029..033`. В `SPEC-diagnostics-032`
  после сверки с источником уточнены установка состояния маршрута и отдельная
  ветвь выбора байта поля. Снимок `docs/chm/en/` не пересобирался: последний
  зафиксированный аудит — 25 Markdown pages, 10 с кириллицей, 632,815
  символов. Перевод всего 211-item cohort не завершён. CHM/HTML/PDF помечены
  `NOT REQUIRED` и не входят в пакет 15.

## Цель и границы

Результат этого этапа — текстовая база для последующей CleanRoom-реализации:
поведенческая спецификация, контракты карт и протоколов, сценарии с ожидаемыми
результатами, реестры provenance и заключение аудита полноты. CHM, HTML и PDF
не являются deliverables этого этапа.

Приоритетный источник фазы 1 — зафиксированный исходный снимок J7ESA v0.4.9.
Восстановленные материалы служат указателем и средством сверки. BIN запускается
в эмуляторе для разбора конкретных противоречий и неоднозначностей. Выводы по
исходникам, измерения эмулятора, схемы платы, CHM и решения владельца
маркируются раздельно; неизвестный факт не заменяется догадкой.

Полнота контрактов и прохождение сценариев учитываются отдельно. Счётчики
адресов, входов, строк кода и статусов сценариев не являются процентом
поведенческой полноты.

Границы рабочих пакетов фазы 1 задаёт `PLANS.md`: один перечисленный модуль —
один пакет. Нумерованная последовательность и группы результатов ниже
сохраняются как межмодульный аудитный чек-лист, а не как объединённые
рабочие пакеты.

## Фазы

1. **Исследование и спецификация.** Проверить первичный исходный снимок,
   завершить карту модулей, определить необходимые контракты, зависимости,
   формулы и пробелы. Результаты вносить в `CLONE_SPEC.md` и профильные
   спецификации. Код прошивки на этой фазе не писать.
2. **Текстовая спецификация и аудит.** Заморозить нормативный текст,
   проверить полноту контрактов, реестров, доказательств и текстовых ссылок;
   сверить нормативные Markdown/JSON с источниками. Сборка CHM/HTML/PDF не
   требуется и в критерии закрытия этого этапа не входит.
3. **Реализация.** Разрабатывать OpenJ7 только по замороженным контрактам и
   текстовым реестрам provenance. При отсутствии обязательного поведения приостановить зависимый
   пакет, оформить возврат к фазе 1, уточнить контракт и заново заморозить его.
4. **Итоговый аудит.** После заморозки реализации провести предусмотренный
   отдельный аудит сходства и выпуска; аудит не используется для получения
   новой логики.

## Пакеты фазы 1

Пакеты выполнять последовательно. При внешнем блокере зафиксировать недостающий
факт и продолжать независимые пакеты.

| № | Пакет | Результат закрытия |
|---|---|---|
| 1 | Реестр завершения | Проверенная карта исходных файлов, включений и макросных вариантов; каждый обязательный контракт связан с разделом спецификации, статусом, недостающим фактом и способом его получения. Входы и сценарии используются как индексы, но не как доказательство покрытия. |
| 2 | Запуск, память и задачи | Контракты reset/startup, причин сброса, инициализации памяти, watchdog, фонового цикла, прерываний и владения общими состояниями. |
| 3 | Датчики и достоверность | Цепочки канал → выборка → преобразование → фильтр → физическая величина → диагностика/подстановка; конфликт ADC4 разрешён или оставлен явным блокером. |
| 4 | Синхронизация и угловая шкала | ДПКВ/ДФ, обороты и фаза, потеря/восстановление синхронизации, переполнения таймеров, перевод углов в события и согласование с профилями конфигурации. |
| 5 | Наполнение и топливо | ПЦН/БЦН, координаты, интерполяция, температурные и динамические поправки, порядок операций, масштабы, округление и ограничения. |
| 6 | Впрыск и зажигание | Длительность впрыска, УОЗ и накопление, очередь событий, compare и выходы, отмена и восстановление после потери синхронизации. |
| 7 | Пуск и холостой ход | Автоматы пуска/работы/ХХ, целевые обороты, РХХ, регуляторы, поправки, реакция на нагрузку и остановка. |
| 8 | Смесь и адаптация | Условия и динамика NB/WB-регулирования, задержки, пределы, обучение, сброс и связь с топливным расчётом. |
| 9 | Ограничения и защиты | Детонация, отдельно обычная отсечка и Launch Control, общая/поцилиндровая стратегия, полный контракт выбранного J7ES-детектора пропусков. |
| 10 | Нагреватель и выходы | Подтверждённое управление первым ДК, насос и другие используемые выходы; режимы, таймеры, диагностика, привязки к схеме и ревизии. |
| 11 | Диагностический обмен | Отдельные профили стандартной диагностики Январь 7.2, J7ESA/SMS_v3 и OpenOLT; кадры, команды, поля, контроль, ошибки, таймауты и восстановление связи. |
| 12 | RAM-калибровки и A2L | Перечень карт, бюджет двух копий и runtime, атомарная публикация, откат/сброс, команды и отдельный профиль дополнительной RAM. |
| 13 | `.j7` и генерация метаданных | Профили и записи, оси, ячейки, преобразования, BIN-привязки, неизвестные поля/контрольные суммы, правила сохранения, независимые `-j7`/`-a2l`. |
| 14 | Сведение фазы 1 | Устранены противоречия и повторы, согласованы межмодульные связи; собраны только нерешённые решения владельца. При наличии таких решений цель приостанавливается, исследовательские данные сохраняются. |
| 15 | Текстовый аудит | После необходимых решений заморожен нормативный текст; проверены полнота и CleanRoom; сверены Markdown/JSON provenance, Known-Gaps, crosswalk и языковой статус. CHM/HTML/PDF не требуются. |

### Автоматическая сверка контракта и векторов

Для воспроизводимой проверки покрытия добавлен read-only скрипт
`tools/spec-extract/audit_phase1_coverage.ps1`. Он в строгой UTF-8 кодировке
читает строки `COVERAGE.md` и все модульные `vectors.json`, сопоставляет
заявленное и фактическое число векторов по `spec_item`, проверяет уникальность
ID и показывает для каждого Tier A число именно reference-BIN векторов и
статус контракта. Source-oracle, fixture и target-acceptance примеры не
засчитываются как наблюдения эталонной прошивки. Скрипт не меняет документы и
не запускает реализацию.

Первый аудит: 84 контракта всего, из них 82 Tier A; расхождений счётчиков,
дублирующихся ID и ошибок JSON/UTF-8 нет. Однако reviewed Tier A — `0/82`, а
минимум три reference-BIN вектора имеют только `10/82`; operational gate фазы 1
остаётся `FAIL`. Это контрольный срез полноты, а не процент готовности и не
основание менять статусы сценариев. Полный acceptance ledger остаётся
122 строки: 13 PASS, 43 PARTIAL, 51 OPEN, 15 составных/инвентаризационных/
пользовательских; ни одна строка этим аудитом не повышена.

Сверка источников трасс добавлена к скрипту: все 51 указанные INI/log-файла
разрешаются и совпадают по SHA-256 с векторами. Проверка обнаружила одну
пропущенную букву `C` в digest `DIAG-LEN-01-default-three-byte-boundary`; в
JSON исправлено только контрольное значение, содержимое трассы и сценарный
статус не менялись. После исправления trace gate — `51/51 PASS`.

### Сверка исполнения пакета 12

MOD12 теперь задаёт семь контрактов: идентичность descriptors и BIN/A2L
binding; полный расчёт двух банков; reset-load и публикацию; согласованное
чтение; staged edit/commit/abort; границу legacy `0xFE00`; и ограничения A2L.
Вынесены 20 candidate map/resource IDs, точная нижняя оценка payload и
сопоставление с C509-L memory map. Важное расхождение зафиксировано явно:
текущая модель имеет один 1024-байтовый pool и in-place writes, поэтому это
прототип, а не реализация нормативного двухбанкового контракта. Добавлены семь
`OQ-RAM-*`, семь source-oracle проверок и десять динамических acceptance задач;
все остаются непроверенными. Для закрытия пакета требуются интегрированный
linker/high-water map, target concurrency/cycle evidence, полные descriptors и
согласование wire-level команд с MOD07. Ни один сценарий не повышен.

### Сверка исполнения пакета 9

Зафиксировать MOD10 в `docs/spec/protections/`: шесть draft-контрактов,
36 state/interface IDs, 22 calibration/resource IDs и восемь вопросов
`OQ-PROT-001..008`. Проверить source-oracle примеры отдельно от BIN-векторов;
на текущем наборе нет новых reference-BIN векторов. Остаются открытыми
физическая идентификация knock-входа/выходов, естественные producer/release
отсечки, независимые LC guards, event-to-cylinder mapping, выбранный J7ES
detector на естественном reset-started пути и его бюджет C509. `KNOCK-01`,
`FUELCUT-01`, `LAUNCHCUT-01`, `CUT-SCOPE-01`, `MISFIRE-01` не повышаются по
статусу только из-за статического разбора. Пакет 9 остаётся `PARTIAL`.

### Сверка исполнения пакета 10

MOD11 в `docs/spec/output-drivers/` разделяет шесть контрактов: подтверждённую
семантику upstream-нагревателя; два несливаемых ADC4 пути; трёхслотовый
evaluator; state merge и serial publisher; gated-чтение четырёх diagnostic
байтов; и условный насосный маршрут. Есть 24 state/interface IDs, 11
reference/calibration IDs, десять source-oracle сценариев и 16 динамических
acceptance-задач, пока не исполнённых. В `OQ-OUT-001..008` записаны проверки
точной пары board/image, heater transitions/cadence, ADC ownership, carry на
границе RPM, естественной периодичности, framing/driver latch, смысла fault
bits и CC11 relay output. CHM задаёт разрешённую семантическую модель, но не
J7ESA expected values. Сценарии не повышались; пакет 10 — `PARTIAL`.

### Сверка исполнения пакета 11

MOD07 уже содержит девять source-derived contracts и 21 reference-BIN
вектор; добавленный `docs/spec/diagnostics/SOURCE-CENSUS.md` фиксирует
границы доказанного по включённым исходникам: UART init, RX/TX, validation,
dispatch, error/response builders, TX service и отдельную sentinel-ветвь.
Требования четырёх профилей сведены отдельно: стандарт Январь 7.2 остаётся
`OPEN`; внутренний J7ESA UART, OpenOLT/SMS_v3 и native OpenJ7 RAM — `PARTIAL`.
Единственная source/document команда RAM-mode совпадает при заранее открытом
внутреннем gate и не является natural BIN PASS. Остаток — естественная
reset-started сессия, отрицательные кадры/ответы, timeout/reconnect, UART
baud на реальной плате, SMS_v3 fixtures, RAM read/write границы и атомарность.
Seeded-EAL timeout probe фиксирует контрольную точку с `EAL=0`, приём байта
после seed, `ECT1=1` и отсутствие видимого counter-перехода на её конечном
снимке; mapped-SFR для живого CT1 counter нет, доступны только reload-регистры.
Reset-started пробы теперь наблюдают вход в CT1-вектор, инкремент и в отдельных
command streams переход от `0x28` к локальному timeout. Другой запросный
расклад при сопоставимых Keil `T`-шагах оставляет RX включённым; точная причина
расхождения не установлена. После timeout один повторный edge-сценарий оставляет
второй байт pending без продвижения RX-счётчика на окне 6 000 шагов. Поэтому
`OQ-DIAG-007` открыт по воспроизводимости симуляторного перехода, общему re-arm,
физической cadence и соответствию платы, а не из-за отсутствующего readback
через mapped SFR. Сценарии не менялись; пакет 11 остаётся `PARTIAL`.

### Дополнительная проверка пакета 4

Граничная арифметика compare теперь проверена в Keil C509-L на reference HEX:
пять входных наборов выполнены для каждой из четырёх пар `0x10/11`, `0x12/13`,
`0x14/15`, `0x16/17`; все 20 compare-результатов совпали с оракулами, включая
переполнение `2*P`, старшую часть произведения и modulo-16 сложение. Отдельно
восемь векторов проверили обе ветви `Options.5`, допустимые/отвергаемые
`IDATA[0x90]` и блокировку пар `0x12/13`, `0x16/17` по `0x2A.2`. Теперь
закрыты динамические arithmetic и local dispatch ветви seeded writer-блоков;
не закрыты естественное порождение slot-ов, active SFR bank и физический
выход. `INT6-SLOT-01` и пакет 4 остаются `PARTIAL`.

## Текущий контроль исполнения

Состояние ниже фиксирует документальное покрытие, а не процент реализации.
Статус `PARTIAL` означает, что нормативное описание ещё не даёт всех данных
для реализации или что обязательные проверки не выполнены.

| Пакет | Статус | Зафиксировано | Остаток / доказательство для закрытия |
|---|---|---|---|
| 1. Реестр завершения | PARTIAL | Сверены структурные индексы: 22 assembly-файла, 197 function/vector entries, 971 статически именованное call edge, 1,733 conditional-site addresses и ledger из 122 сценариев. Lexical census: 39 macro definitions, `RAM_CAPTURE_SUPPORT=1`, четыре conditional read macro families и capture service. `j7es.asm` включает внешний `C509.MCU`; в pinned snapshot нет проекта, build-команд или linker map. ASEM-51 V1.3 разрешает 1,585 активных `code_XXXX` меток в фактический PC; все 1,585 трёхбайтовых anchors совпадают с BIN. Из 17,099 достижимых BIN-инструкций 17,098 совпадают; единственное отличие — EX1 vector `0x0013`. Все 5,740 различающихся HEX-байтов структурно сопоставлены с source listing: 5,730 `DB`, 7 `DW`, 3 `LJMP` байта вектора; адресная карта сохранена в `source-image-audit.json`. Это классифицирует источник байтов, но не объясняет, почему значения 5,737 data-initializer bytes расходятся, и не устанавливает исторический toolchain/data profile. Keil A51 `8.2.7.0` не принимает неизменённый `IFDEF`-исходник; Keil C51 `9.60.7.0` остаётся кандидатом для новой OpenJ7-сборки, SDCC — альтернативой. | Нужен семантический проход каждого executable block, проверка активных macro expansions/условий и доказанное исключение неиспользуемых определений; установить происхождение расхождений `DB`/`DW` значений, уточнить `C509.MCU` и build/configuration options. Для OpenJ7 отдельно закрепить compiler, memory model, startup, регистры, linker layout и flash path. ASEM-кандидат подтверждает адресные соответствия и происхождение различий в исходных директивах, но не доказывает, что именно он породил BIN, и не закрывает поведенческую полноту. См. `docs/source-contract-registry.md`, `docs/spec/reset-and-startup/SOURCE-CENSUS.md` и compiler-provenance section в `CLONE_SPEC.md`. |
| 2. Запуск, память и выполнение задач | PARTIAL | Зафиксированы reset vector/cause, startup, retained-checksum routes, memory map, watchdog и scheduler с границами source-derived/reset-started evidence. Для C509-L описано внутреннее XRAM `0xF400..0xFFFF` (3 КиБ), `SYSCON.XMAP0=0` и reset при питании; схема R11/124 не показывает отдельную SRAM, нижняя XDATA `0x0000..0xF3FF` остаётся неподтверждённой внешней шиной. Учтены root includes/conditional gates и 122 source `@R0/@R1` sites. Timer-1 `SPEC-reset-010..015` покрывают 67 условных блоков и reset-started release на двадцатом входе; `MOD00_FNDF24` имеет 737/737 branch PCs и 1,365/1,365 локальных conditional outcomes, но не доказан сквозной runtime-путь. `SPEC-reset-016..032` закрывают только заявленные локальные slices. Новый fail-closed stack audit для hash-pinned BIN и ASEM source candidate находит 198/198 полных CFG-функций, 3 литеральные записи `SP=0xC3` и одинаковый консервативный кандидат 51/60 байт (9 байт арифметической разности); это не measured runtime high-water и не safety margin на плате. Для `RAM_51` естественная коллизия HSP/UART0 не измерена. `RESET-CHECKSUM-POWER-01` и `RESET-CHECKSUM-CMD-NATURAL-01` наблюдают две reset-started simulator-ветви (`0x8001`/`0x82FE`); командная ветвь доходит до WDTS reset dispatch, но физический trigger/timing и retained-data semantics не установлены. | Не измерены физический период, полный foreground worst-case/deadline, coalescing и watchdog margin. Открыты natural OWD/reset recovery, нижняя внешняя XDATA/P6.0, физическая one-wire transaction, power/engine-off trigger, полный writer-reader/lifetime graph, runtime-вложение ISR/stack high-water, общий linker budget и HSP/UART-конкуренция. Source listing атрибутирует все 5,740 source/BIN byte differences (5,730 `DB`, 7 `DW`, 3 EX1 `LJMP`); остаётся объяснить смысл/профиль 5,737 расходящихся data values. После закрытия пакета выполнить запрошенный отдельный аудит всех сценариев `PARTIAL`. См. `docs/spec/reset-and-startup/`, `docs/spec/_generated/`, `CLONE_SPEC.md` и `docs/source-contract-registry.md`. |
| 3. Датчики и достоверность сигналов | PARTIAL | Generic ADC helper и отдельные прямые/селекторные цепочки описаны раздельно; проверены сырые AIN→raw vectors, ADC4 direct/accumulated paths и seeded threshold transitions. Пять reset-started ADC4 векторов подтверждены до post-publication `F99B/F9C7`; отдельно подтверждён один естественный 32-сэмпловый ADC4 accumulation window: при сыром `0x28` сумма дошла до `0x0500`, счётчик обнулился на conversion boundary, а следующий round начал с нулевой суммы. `COOLANT-LINEAGE-01` и `ADC-BATCH-01` теперь частичные, а не полностью открытые. Source cross-read resolves `0x6104`/`F99B` as lifecycle stages: reset uses the coolant-temperature table to seed `TWAT/F99B/F9C7`; the later DAD path updates `F99B` as charge-temperature model state. Это не устанавливает физический ADC4 source. Literal-source census finds two `F9C8` writes (startup initialization and accumulated selector-4 publication), but no literal-address read; computed/indirect and generic diagnostic/capture consumers are still unknown. Board crosswalk отделяет прямой виртуальный `AIN0` от схемного KL15-делителя R11/124 (номинальное отношение ≈0.2148); схема остаётся кандидатом без доказанного соответствия BIN. Детальная граница записана в `docs/phase1-cross-contract-matrix.md`; сценарии `SENSOR-01`, `ADC-BATCH-01`, `COOLANT-LINEAGE-01`, `ADC4-CLASS-QUAL-01`, `DAD-ACQ-01` уже содержат стимулы/наблюдения либо требования к ним. | Пакет пока нельзя закрыть: не установлена точная board/image pairing; нет полного natural sensor→converted/filtered→fault/fallback consumer контракта; неизвестны потребитель снимка P5 и его привязка к плате, инженерный масштаб wideband-ветви и любой computed/generic consumer, если он существует, для `F9C8`. Открытые физические факты не заменяются схемным предположением. |
| 4. Синхронизация и угловая шкала | PARTIAL | Описаны reset-настройка Timer 2/CC3 и INT6, проверенная rising-edge ветвь, unsigned 16-bit `CC3−R2:R3 → R0:R1`, сравнение текущего интервала с предыдущим в bank-3 `R4:R5` и обновление baseline в `code_1DA`, `code_250`, `code_27B`. Cold reset очищает bank-3 `0x18..0x1F`; при `RAM_5=0` первый принятый фронт записывает начальные capture/delta в `R2:R3`/`R4:R5`. По C509-L manual и `PRSC/T2CON/CTCON` выведено условное `fOSC/96` без присвоения неизвестной частоты платы. Добавлен точный source-derived unsigned oracle фаз 2/3 и 4, включая включительность границ, удвоение с переполнением и guard-флаги ресинхронизации; физическая интерпретация не назначена. Source stop path disables EX6, clears normal-bank `CMEN` and `RAM_7C`, and writes the P4 latch to `0xFF`; re-arm reenables EX6/gate without restoring CMEN or reseeding the bank-3 baseline. Сохраняются raw phase transitions/resynchronization, generated slot records, compare/event handoff и 14 controlled phase-boundary vectors. Сценарии `INT6-01`, `INT6-PHASE-01..14`, `INT6-PARAM-PUBLISH-01`, `INT6-COMP-01`, `INT6-SLOT-01`. | Не установлены динамическое runtime stop/re-enable поведение и первый новый baseline, естественный trigger/wheel profile и исполнение baseline-refresh ветвей при нём, phase/slot→crank angle/TDC, natural loss/reacquisition, timer-wrap cadence на плате, cylinder/channel map и связь с ignition/injection outputs. Синтетические P1.3/60-2 traces не закрывают board waveform; согласовать конфигурации с roadmap profile matrix и подтвердить outputs в эмуляторе/на подходящем hardware model. `INT6-01` остаётся `PARTIAL`. |
| 5. Наполнение и топливный запрос | PARTIAL | В `docs/spec/load-fuel/` остаются пять draft Tier-A контрактов, 31 переменная, десять таблиц и 23 трассы BIN с SHA-256. Source-level crosswalk определяет row-major 16×16/32×16/32×32 readers, Q4 bilinear weights и усечение `/256`, throttle RAM overlay через `XDATA[0xF832] == 3`, Q8 quantizer `floor(floor((input-min)/8)*step/256)` и порядок packed nibble. Два seeded quantizer vector подтверждают low-output `q=0` и насыщенный `q=0xF0`; ненасыщенный ненулевой результат, borrow и точная граница cap не измерены. Зафиксировано для reference BIN: байты минимума/шага `AF 00 C3` дают runtime minimum `0x00AF`, отдельно от source word literal `0xAF00`. Pressure-base lookup и границы поверхностей не имеют BIN vectors. Base maps — `0x75EF`/`0x99A7`; correction surfaces — `0x7CF7`/`0x9294`; M86A MAP/dynamic-injector модель не подменяет J7ESA. | Открыты естественный writer `F82E` и его same-cycle precedence с fuel consumer, физические шкалы осей, natural gates, границы reader-ветвей в BIN, lifetime transient-history, fixed-point/timer scale, active compare bank и физический выход. Нужны reset-started traces с независимым изменением base cell, producer state и downstream gate; map byte нельзя приравнивать к дозе топлива. Пакет остаётся PARTIAL; сценарный реестр не меняется. |
| 6. Впрыск и зажигание | PARTIAL | В `docs/spec/injection-ignition/` заведены семь draft Tier-A контрактов, 34 variable ID и 17 table IDs. Модуль сводит три независимых injection schedule routes, normal/emergency ignition maps, dwell maps, idle-angle correction и stop/re-arm. Source-level duration chain фиксирует ветку `FAA3/FAA4` по bit `0x27.0`, transient additions/subtraction, `0xA071→0xA051`, final `F841..F842`, disable gate и `0xA558` routes. Compare conversion — 24-bit `×16`, затем unsigned `/12`, с low-16 quotient `floor(4P/3) mod 65536`; только A558-табличный маршрут предварительно записывает весь `direct[0x7C]` в CCL1. Добавлены точные ignition selectors, signed idle-angle bounds, dwell-map inputs, `floor(21t/2)` and correction-to-event-record stages. Начальный `0xFF47` seed отделён от последующего bit-gated refresh. Статусы `IGN-01`, `IGN-ORDER-01`, `INJ-01`, `INJ-IDLE-CORR-01`, `INT6-PARAM-PUBLISH-01`, `INT6-COMP-01` не меняются: имеющиеся scheduler-векторы не доказывают естественную длительность или физический выход. | Не закрыта reset-started связь producer→fuel/dwell/angle→event queue→compare→board output; неизвестны natural gate profiles, complete writer precedence, физические units/timebase, `RMAP` ownership/other banks, channel→cylinder/driver mapping и first event after stop/re-arm. MOD06 reference-BIN vectors are currently zero; source-oracle examples are explicitly unrun. |
| 7. Пуск и холостой ход | PARTIAL | Создан отдельный нормализованный модуль `docs/spec/start-idle/`: шесть draft Tier-A контрактов, 37 variable ID, 24 table IDs, source-only матрица переходов и адресные ресурсы. В нём сведены две ветви стартового топливного расчёта и порядок, независимые coolant/fixed exit thresholds, refresh двух start-таблиц, caller target→regulator→optional adaptation, target floors/caps, частичная очистка state перед регулятором, equality boundary окна адаптации и stepper gates. Стартовая фаза `0xFF47` отделена на reset seed и поздний gated refresh в MOD06. `FF48` описывается как raw sample byte, не как физически доказанный расход воздуха. Числовые примеры в `vectors.json` явно source-oracle и не запускались. | Не подтверждены numeric BIN-трассы регулятора/адаптации, естественный вход из reset в пуск/работу/ХХ, writer precedence и физический масштаб `FF48`, cadence вызова, физическая нагрузка P6 для соответствующей ревизии, порядок реакции на температуру/нагрузку/остановку и полный переход target→привод. CHM и подписи CTPro не закрывают эти связи; `START-FUEL-01`, `START-EXIT-01`, `IDLE-REG-01`, `IDLE-ADAPT-01`, `IDLE-ANGLE-01`, `IDLE-DECEL-01`, `IDLE-STEPPER-01` остаются без статуса PASS. |
| 8. Смесь и адаптация | PARTIAL | Нормализованный модуль `docs/spec/mixture-adaptation/` (MOD09): шесть draft-контрактов, 30 resource IDs, 22 calibration IDs и девять source-oracle примеров, явно не выполненных на BIN. Раздельные узкополосный и широкополосный пути; call-site gates, stability/counters, correction bounds, страница `0xFD00..0xFDFF`, общий clear-to-`0x80`, packed Q4 index, точная 16×16 интерполяция `/256`, отдельный динамический writer и статическая связь результата с fuel-duration арифметикой. Сохранено отличие `FD00` learned surface от `FE00` RAM-capture window. | Не установлены физические единицы/происхождение `0xFF40`, естественная cadence и достижимость каждого пути, соответствие коэффициента физической AFR, порядок/приоритет writers, границы координат на BIN и динамическое подтверждение lookup→duration/output. Эмуляторные сценарии не запускались; статический source join не является `PASS`. См. `OQ-LAMBDA-001..008`; сценарии `LAMBDA-EN-01`, `LAMBDA-NB-01`, `LAMBDA-WB-01` не повышены. |
| 9. Ограничения и защиты | PARTIAL | Детонация/коррекция описаны по J7ESA; обычная отсечка отделена от Launch Control; для J7ESA уточнены 20-мс путь расчёта вторичного порога и общий владелец состояния отсечки с двумя RPM-порогами перехода; заданы два независимых scope-флага OpenJ7 с global fallback. Для выбранного J7ES misfire дополнены точные семь stability predicates, счётчик `FA75` со строгим освобождением inhibit после `> CODE[0x5FDB]`, шесть sampling predicates, `CODE[0x9BC7]` RPM/filling increment, четыре selector-to-lane routes, gate `FA81 AND (FA0B OR FA1F)`, modulo-16 lane accumulators, `FA78` batch wrap, saturating aggregation, reset condition, status packing and compare-event mask consumer. M86A remains experimental; generic J7ESA DTC reporting remains distinct from natural detector behavior. | Не закрыты сквозная естественная цепочка knock → correction → искровое событие, natural J7ESA LC state/exit semantics и взаимодействие с shared hysteresis, cut outputs/recovery, реальная J7ES selector cadence/eligibility, scale of `CODE[0x9BC7]`, lane-to-cylinder identity, J7ESA detector correspondence, and C509 time/RAM budget. Static source state contracts are not emulator or implementation passes. |
| 10. Нагреватель и вспомогательные выходы | PARTIAL | Принято подтверждённое пользователем совпадение алгоритма upstream-нагревателя с CHM; mode/subflow и шкалы CHM отделены от J7ESA calibration/cadence. J7ESA ADC4 преобразования и две публикационные цепочки описаны независимо; R11/124 pinout даёт только кандидат `XP1.48 → DA10 OUT13`; generic serial-output publisher и three-slot auxiliary evaluator разделены. Source/BIN-diff audit установил `CODE[0x5EF9]=0x01` в reference против исходного `0x00`. Теперь точно описаны три descriptor slot, приоритет битов 0..3, пары threshold/hysteresis fan/RPM, 1D throttle и packed RPM/pressure lookup, входное сохранение slot state, merge bits и порядок двух публикаций. Остались тест равенства с зависимым carry для RPM route и физическая атрибуция. Сценарии `HEATER-01`, `FUELPUMP-01`, `DRIVERDIAG-01`, `SAFE-01`. | Не подтверждены аппаратная ревизия эталонной прошивки, физические входы/масштабы, естественная cadence управления нагревателем, связь heater mode с DA10 OUT13, DTC `0135`, насос/relay-команда, polarity/loaded output и безопасное восстановление. Нужны boundary-векторы evaluator, доступные в C509 проверочные трассы и соответствующий аппаратный профиль; CHM не заменяет их. |
| 11. Диагностический обмен | PARTIAL | Разделены стандартная диагностика Январь 7.2, source-visible обмен J7ESA, OpenOLT/SMS_v3 и отдельный OpenJ7 RAM-контракт. Зафиксирована точная пара RAM-mode OpenOLT из `OltProtocol.doc` и разногласия документа с клиентом по write chunk и границам преобразования. Первичный LGPL-3 source независимо сводит этот запрос с `30→0F/06` и строит совпадающий ответ `84 F1 10 70 0F 06 01 0B` при заданных условиях. Прослежены внутренний gate `0x81/0x82`, отдельный счётный recovery cleanup, порядок `CHK_MSG` ошибок и точные семибайтовые error-record oracle для `0x04/0x08`; `0x01/0x02` идут в очистку без отрицательной записи. Также зафиксированы формулы длины, девятибайтовая телеметрия, перезапись `A5 05`, байты 3–4 и условная UART-ветвь `EE→payload/88`: mode-off control и обе seeded-ветви подтверждены reference BIN, естественное включение режима открыто. Это не естественная диагностическая сессия. См. `docs/diagnostic-protocol-spec.md`. | Нет полного wire-level стандартного Январь 7.2 обмена. Не выполнены естественная reset-started передача команд открытия/закрытия и целевой команды, наблюдение ответов/тайминга, timeout/reconnect и калибровочное read/write. Нужны естественные reset-started трассы и отрицательные контроли; результаты отдельных ветвей помечать как естественные или принудительно seeded. Не подтверждены SMS_v3 поля на эталонном J7ESA, физический UART/K-Line baud, все record paths и безопасность RAM-write. До этого ни один профиль не закрывать. |
| 12. RAM-калибровки и A2L | PARTIAL | Описаны двухбанковая публикация/retired-bank lifetime, generation-consistent lookup, staged commit/rollback, volatile reset semantics, A2L binding и отдельный условный профиль дополнительной RAM. Зафиксированы 21 активный selector и 23 lookup-ссылки J7ESA v0.4.9; legacy `0xFE00` — одностраничная схема и не подтверждает 32×32 RAM lookup (расширенные 32×16/32×32 ветви обходят её). `.j7` descriptor + source reader закрывают структурный контракт БЦН по давлению `0x99A7`: 16×16 RPM × давление → цикловое наполнение, bilinear с усечением `/256`, но активного legacy capture selector нет. Idle crosswalk добавил смесь на ХХ `0x87E4` (39 температурных значений, без legacy selector), отдельный moving-idle угол `0x780F`, целевую/температурную/стартовую таблицы РХХ и границу между целевым положением и прямой характеристикой привода. OpenJ7 требует несколько одновременных карт и целевую геометрию 1×32×32 либо 4×16×16. См. `docs/ram-calibration-spec.md` и раздел RAM capture в `CLONE_SPEC.md`. | Не подтверждены полный linker/XDATA ownership budget, оставшиеся descriptor/consumer-связи и достижимость полного набора, target-atomic selector/quiescence и задержка публикации под реальной ISR/control нагрузкой. Не подтверждена плата для optional RAM. Нужны joins для оставшихся карт и осей, затем target map/high-water/cycle evidence и C509 concurrency проверки; legacy source не заменяет их. |
| 13. Формат `.j7` и генерация метаданных | PARTIAL | `docs/j7-generator-spec.md` уже описывает раздельные ordinary CTP 3.1/OpenOLT CTM 1.0 профили, контейнер и записи, оси, преобразования, opaque-поля, guards checksum и fixtures. Зафиксированы `-j7`/`-a2l` как независимые sidecar outputs и инвариантность BIN; неизвестные checksum/storage layout запрещают небезопасную генерацию. | Не подтверждены ordinary CTP checksum и покрытие, создание безопасных opaque values, все вариантные профили/дескрипторы осей, 16-bit/code-6 storage, BIN binding/интеграционные integrity fields и полный независимый corpus. Нужен fixture-backed аудит и доказательство бинарной идентичности при всех четырёх комбинациях флагов; до того writer остаётся ограниченным round-trip инструментом, не универсальным генератором. |
| 14. Сведение фазы 1 | PARTIAL | Создана `docs/phase1-cross-contract-matrix.md`: связи датчик→расчёт→выход, события синхронизации, старт/ХХ, protections, диагностика и RAM перечислены вместе с уже принятыми решениями владельца. | Матрица фиксирует места, где источники пока не дают обязательный физический или протокольный контракт; закрытые решения не переоткрывать без новой улики. Нужны дальнейший semantic source/macro closure, разрешение материальных противоречий и отсутствие обязательных UNKNOWN перед freeze. |
| 15. Текстовый аудит | IN PROGRESS | Нормативный baseline и независимое содержательное ревью ведутся в Markdown; CHM/HTML/PDF помечены `NOT REQUIRED` по решению владельца. | Закрыть после актуализации COVERAGE, проверки crosswalk и Known-Gaps, перевода EN-текста и разрешения либо точной фиксации всех Stage-2 пробелов в Markdown/JSON. Сборка справок не выполняется. |

### Package 2 normalized module record — 2026-10-29

The source-derived reset/startup work is now represented under
`docs/spec/reset-and-startup/` as eight draft Tier-A contracts, a provisional
SFR/RAM ownership inventory, and ten hash-linked reference-BIN vectors. The
software-side DS2401 ROM-read contract now specifies source selection, P9.3
reset/presence and bit transfer, command selection, CRC-8 acceptance, and
error-buffer cleanup. Two previously documented Timer 1 handoff probes are now
in the machine-readable vector set: a forced ISR between wait-test and clear,
one request published during a foreground pass, and a debugger-controlled
PC-held interval with 101 Timer-1-path increments of debugger-seeded byte
`0x4A` while the pending latch stays set. The last is not a natural foreground workload or a time
measurement. Package 2 still has explicit blockers: source/image
vector `0x0013`, OWD-vs-WDTS runtime behavior, retained-checksum ownership,
physical memory and serial-device compatibility, foreground deadline, and
stack/IDATA lifetime. No new reference vector was collected for DS2401 and this
does not satisfy the three-vector-per-item or safety gates.

Source cross-context follow-up closes the owner/lifetime transition for direct
byte `IDATA[0x4A]`: Timer 1 increments the nonzero launch-age value every 20
serviced interrupts, while the foreground Launch-limit branch arms/resets it and
uses `floor(count/8)` as the secondary table index. The source-map 20-ms comment
is not a board-time measurement. This resolves one shared-state edge, not the
full MOD02 ownership graph, deadline, or launch feature acceptance; no scenario
status changes.

A second shared byte, `IDATA[0x78]`, has a complete source xref across startup
bulk-clear, CT1F, Timer-1, UART/HSP and foreground `SEND_RPL`. Its `0x28` receive-gap, `0x14`
command/reset, and `8`/`0x33` reply-age gates are now documented separately.
Natural trigger/overlap and counter progression remain open and cross-linked to
MOD07 `OQ-DIAG-007`; no runtime timeout result is inferred from source alone.

Post-edit structural audit found 85 coverage rows / 83 Tier-A contracts, no
count mismatches, duplicate IDs, invalid JSON/UTF-8, or trace-hash failures
(177/177 verified). Eighteen Tier-A contracts meet the three-vector threshold,
none has completed review, and the evidence gate remains FAIL. Scenario status
and package-2 completion state are unchanged.

The stack audit now separates local and hardware-frame bytes. On the conditional
Timer-1 route at `0x06B6`, the six entry saves, `LCALL` return and temporary
`DPSEL` save in `INIT_RSV_BUF` occupy 11 bytes with the interrupt frame
(`SP=0xCE`). A pending level-3 EX6 may add its four saves and hardware frame,
reaching a 17-byte nested source path (`SP=0xD4`); EX6 does not reopen EAL.
This is not a natural reference-BIN event and does not close stack high-water:
foreground depth, other call branches and simultaneous state lifetimes remain
uncomposed. The 67-byte root-specific composition is a candidate, not a proven
upper bound; the separate 108-byte formula is a looser unconstrained
composition. Neither is a measured maximum or overflow proof.

The `TIMER1-07` step replay distinguishes direct bit `0x3F`
(`IDATA[0x27].7`) from scheduler latch `0x48` and fixes vector order: pending
Timer 1 vectors after the `JNC` at `0xB29F` and before the foreground clear at
`0xB2A1`. Because the prior bit was already set, TIMER1-07 alone does not prove
that the ISR republished it. `TIMER1-08` isolates that operation by clearing
only the flag through the debugger at the vector, then observing the reference
ISR set it at `0x07B6` and the resumed foreground clear it. `RAM_67=0` is seeded
to bypass the countdown gate. This controlled trace demonstrates a local
lost-update interleaving, but not natural reachability, downstream purpose,
live call/stack context, event frequency, or hardware interrupt latency; no
scenario is promoted and package 2 remains partial.

As required after package 2, the full scenario ledger was rechecked: 122 unique
IDs remain 13 full PASS, 43 PARTIAL, 51 OPEN, and 15 composite/inventory/user-
directed. The 43 partial IDs are explicitly enumerated in
`docs/scenario-status-audit-2026-10-28.md`. No scenario status is promoted by
static source documentation alone.

The `0x0013` source/image discrepancy was narrowed by assembling the pinned
source: one ASEM-51 V1.3 expansion emits `02 BA 42` and reaches a P4/CMEN handler,
while the reference BIN contains `RETI`; no conditional directive surrounds
the source vector. A reset-started reference-BIN EX1 probe now exercises the
P3.3 falling edge, vector entry, `RETI`, and return to `0x08E9`. The reference
image's behavior is therefore pinned, while the image's provenance and
applicability to other builds remain open; this evidence does not itself pass a
scenario.

### Package 2 path-sensitive EAL follow-up — 2026-10-29

The earlier enable at `0x3DED` remains active through a 155-row segment to
`CLR EAL` at `0x3F09`. Its four direct targets are leaf routines with no
`PUSH`, so the local synchronous call contribution is at most one two-byte
return frame at a time; nested ISR frames remain outside this result.

The routine-body enable at `0x3F15` is now split into its repeated scan and
completion branch. The repeated `R0 != 0x90` route loops from `0x3F1D` to
`0x3E88`, reaches `CLR EAL` at `0x3F09`, performs four IDATA writes, and enables
EAL again; its 77 emitted instruction rows contain no direct call or `PUSH`.
The `R0` seed is `0x80`, with four-byte advances through four write groups to
`0x90`. The loop's forward-only paths execute 59–73 instructions through the
clear; each of three re-entry intervals is 62–76 instructions from EAL enable
to clear. These counts do not estimate machine states or wall time. The
`R0 == 0x90` route continues at `0x3F20` with EAL enabled and remains unbounded
pending caller/callee and interrupt composition. This is a narrow static
closure, not a scenario result or a package exit; package 2 stays `PARTIAL`,
and the full stack/deadline gates remain open.

### Package 2 completion-route CFG follow-up — 2026-10-29

The completion branch from `0x3F20` was checked against the hash-pinned ASEM
listing with macro-expanded rows included. Caller-only may-reachability finds
1,049 instruction addresses and two possible first-clear sites (`0x2212`,
`0x45F1`), rather than treating address-contiguous code through `0x45F1` as a
single path. The graph has 33 direct calls, five explicit `PUSH` sites, and
five `POP` sites; its partial caller-side state is at most two save bytes or
one two-byte return frame, without overlap on modeled paths. Calls are return-abstracted,
so this is not a callee/ISR stack bound. The `DIAG_SSM` callee at `0x43D1`
contains a brief `CLR EAL`/`SETB EAL` pending-flag window. Package 2 remains
`PARTIAL`: callee paths, interrupt nesting, natural reachability, deadline,
and full memory/stack composition remain open. No scenario status was changed.

Уточнение после таблицы: исходниковый 23-байтовый префикс ожидания/релиза побайтно
сопоставлен с BIN `0x212D` (подробности и точная последовательность — в
`CLONE_SPEC.md`). Это снимает только локальную привязку данного префикса;
отсутствие полной source-to-BIN карты, измерений периода/дедлайна и графа
владения состоянием по всему циклу сохраняет статус пакета 2 `PARTIAL`.
Корректировка строки пакета 2: табличная формулировка о неподтверждённой
динамической достижимости и P6.0 устарела. Reset-started C509-L run уже
подтверждает один маршрут: signature probe пройден, контрольные CODE/XDATA
байты совпали в начале и на границе прохода `0x0000..0xF3FF`, достигнут
`DPTR=0xF400`, при decision point `P6.0=0` цикл завершился, а one-wire error
cleanup обнулил `XDATA[0xF6F8..0xF6FF]` перед dispatcher. Это не полный
побайтный аудит копии и не квалификация физической памяти, драйвера P6.0,
успешного one-wire/OpenOLT, альтернативных reset/configuration routes или всего
`RESET-BOOT-01`; пакет остаётся `PARTIAL`. После его закрытия отдельно сверить
все сценарии `PARTIAL`.
Дополнительный crosswalk общего состояния охватил bit `0x56` и оставшиеся
Timer-1-intersecting bit/direct-byte адреса из 22 assembly-модулей; совпадающие
числовые адреса двух пространств разведены. Это уточняет статических владельцев,
но не доказывает естественную достижимость, целостный порядок обновлений или
stack/deadline budget: пакет 2 остаётся `PARTIAL`, сценарии пока не переоценены.
Продолжение source-order таблицы основного цикла теперь разделяет остаток на
двигательную/топливно-угловую работу, timed/accessory, движение и обучение,
диагностику, очередь сообщений/сброс и обычный хвост выходов. Для поздних
стадий сохранены anchors `0x42E3`, `0x43C6`, `0x45AF` и `0x4663`; они относятся
к одной собранной конфигурации. Это уточняет последовательность, но не закрывает
runtime-граф вызовов, владельцев shared state, timing/stack budget или расхождения
с reference image; пакет 2 остаётся `PARTIAL`, сценарии не переоценены.
Для реализации без перехода к исследовательскому журналу эта последовательность
теперь также записана в `docs/spec/reset-and-startup/SPEC.md` как 11-строчная
таблица release→обычный/terminal хвост с видимыми guards и адресными
публикациями. Она нормализует порядок, но не повышает статус сценария и не
закрывает динамическую достижимость или полный межмодульный dataflow.
Отдельно сведены writers/readers прямых байтов `0x4A` и `0x78`: это сокращает
неизвестность по shared counter state, но не закрывает natural timing или
семантическое назначение.
В Timer 1/main-loop handoff уточнена source-derived семантика: проверка и
очистка pending-бита `0x48` разделены, поэтому прерывание между ними
объединяется с запускаемым foreground pass; отдельный следующий pass не
остаётся запрошен. Forced reset-started C509-L vector подтвердил именно эту
межинструкционную ветвь: запрос Timer 1 был принят после теста в `0x212D` и до
очистки в `0x2130`, latch оставался одним pending-битом до очистки. Естественная
частота гонки и повторное накопление событий при удержании foreground не
измерены; package 2 остаётся `PARTIAL`.
Изолированная ASEM-51 V1.3 сборка одной macro expansion также ограничила
синхронный direct-call path 20 байтами с консервативным подсчётом всех
`PUSH`-сайтов на пути. Interrupt frames/nesting, IDATA aliases, other macro
configurations, oscillator tolerance конкретной платы и runtime deadline остаются вне этой оценки;
она не закрывает stack gate или package 2.
По стеку известны `SP=0xC3` и одно прерывание с ростом до `0xC5`; по правилам
C509 необработанный адресный диапазон до wrap — 60 байт (`0xC4..0xFF`), но это
не безопасный бюджет из-за возможных IDATA-владельцев. Полная карта IDATA и
максимальная вложенность вызовов/прерываний всё ещё не доказаны. Reset-код
очищает `0x2E..0xFF` косвенным циклом; первичные RAM-символы статически задают
только прямые адреса до `0x7F`, поэтому верхнюю IDATA-зону нельзя объявлять
свободной без alias/lifetime аудита.

Уточнение по стеку: EAL-маскирование сопоставлено с локальной глубиной
обработчиков и основными call paths. Все три перечисленных masked windows
Timer 1 и десять таких окон EX0 имеют локальный вклад по 8 байт с аппаратным
кадром; девятибайтовый Timer 1 путь достигается после повторного разрешения
прерываний. Адрес `0x0CBF` —
EX0 (`IE0_0`), не serial; отдельное окно `0x4A5C..0x4A69` находится в
`CALC_ETM_PWM_PARAM`, перед COMSET vector. Startup-ветвь `0x20A6` теперь
подтверждена reset-started reference-BIN trace `STARTUP-EAL-01`:
`SET_START_PSM` включает EAL в `0xADB7` после разрешения EX0/ET1/EX1, а первым
наблюдаемым вектором стал EX0 (`0x0003`) с `SP=0xC7`. Сохранённый interrupt
return PC `0xADBB` доказывает, что вход произошёл внутри helper при живом caller
frame `0x20A9`. Причина P3.2 события и поведение платы остаются неизвестны.
Синхронный startup максимум и combined stack high-water не атрибутированы;
67 B — root-specific candidate composition, 108 B — loose unconstrained
formula, ни одна не доказана как path-sensitive bound. Полная достижимость
helper paths, сведение максимумов с разрешёнными точками nesting и lifetime
IDATA ещё не закрыты. Не утверждать ни переполнение, ни безопасность. Пакет 2
остаётся `PARTIAL`.

Generated `stack-audit.json` adds a reproducible image-CFG candidate: 13 bytes
from the reset root (`0xC04D`), 13 bytes for EX0 including its vector frame,
and 11 for Timer 1 including its frame. The 20-byte source-side ceiling sums
every PUSH site along a six-call chain, including mutually exclusive branches;
the CFG report models stack changes along direct BIN paths. They are not
identical measures and neither includes interrupt composition. Keep both as
non-safety results until the source/listing/BIN crosswalk is complete. All six
call edges on the reported reset-root candidate match the ASEM listing
byte-for-byte at the same addresses, as does the peak `PUSH` at `0xC04D`:
six live return frames plus one explicit save give the 13-byte candidate.
Function-body correspondence and branch feasibility remain open. The
disassembly audit also finds only three SP writes,
all the literal initialization to `0xC3` already catalogued in the source
census.

Исходниковое пересечение обработчика Timer 1 с reset/foreground-кодом сузило
неразобранный граф до 15 кандидатов общих битовых/байтовых адресов. Адресные
пространства бит `0x7B` и байт `0x7B` различены; banked direct `0x00` оставлен
для отдельной проверки через PSW. Список кандидатов добавлен в
`CLONE_SPEC.md`; он пока не доказывает достижимость или атомарность всех
переходов, поэтому пакет 2 остаётся `PARTIAL`. Пересмотр всех 22 исходных
`.asm`-модулей подтвердил дополнительные runtime-владельцы для битов `0x43`,
`0x45`, `0x7B` и байта `0x78`; они внесены в access table. Отдельный файл
объявлений RAM не засчитан как executable-доступ. Sweep семи interrupt-root
срезов добавил читателей из вектора `0x0003`, обновления из `0x0023` и
инкремент byte `0x78` в `0x00DB`; вектор `0x0013` остался source candidate, не
смешанный с `RETI` в reference BIN. Bit `0x3F` получил отдельную source-level
producer/consumer трассу и явный lost-update interleaving из-за clear после
повторного разрешения прерываний; естественная частота случая не проверена.
Для bit `0x45` найдены threshold writer и idle clear, а также predicate
`CODE[0x60E0] < current-RPM byte`; масштаб операнда и естественная достижимость
ветвей остаются неизвестными.

### Дополнение к пакету 2: жизненный цикл стартовых маркеров

Статический проход первоисточника теперь описывает последовательность
`0xF8C2`/`0xF9C2`/`IDATA[0xAB]`: ранний сброс флага, проверку маркера и
внутреннего sentinel-байта, обход или выполнение XDATA checksum, публикацию
`0xF8C2=0x55` перед 20-мс циклом, а также очистку маркера и запись
`IDATA[0xAB]=0xA5` при останове. Это снимает неизвестность исходниковой
логики. Три reset-started C509-L reference vectors подтвердили branch
результаты при `0x1951/0x1961/0x1968` и воспроизвели `F9C2=02` из естественных
начальных `F8C2=00` и `IDATA[0xAB]=00`; matched sentinel и valid-marker vectors
оставили этот бит нулевым. Не доказано физическое удержание RAM после потери
питания; `RESET-BOOT-01` остаётся `PARTIAL` из-за OLT/serial-ID, полного
memory/device поведения, external reset/OWD, interrupt delivery и recovery.

## Правило закрытия контракта

Для каждого контракта отмечается, определены ли:

- входы/выходы, типы, диапазоны, единицы и преобразования;
- условия вызова, порядок выполнения, состояния и переходы;
- арифметика, интерполяция, округление, переполнение и ограничения;
- инициализация, сброс, ошибки и восстановление;
- источники и потребители общего состояния, момент обновления и задержка;
- проверяемые примеры с ожидаемым результатом и происхождение утверждений.

Для протокола записываются точные байты запросов, ответов и ошибок. Для карты
указываются формат хранения, размерность, оси, масштаб и связь с алгоритмом.
Для межмодульных связей фиксируются представление величин и владение
состоянием.

`CLOSED` означает, что обязательные сведения для реализации определены и их
происхождение записано. `PARTIAL` означает, что часть подтверждена, но
обязательное решение требует доказательства или решения владельца. `OPEN`
означает отсутствие достаточного контракта. Исключение из объёма указывается
отдельно с основанием.

## Проверка выхода

- Каждый обязательный модуль первичного источника связан с законченными
  контрактами либо с доказанным исключением.
- Сквозные сценарии имеют стимулы и ожидаемые результаты: запуск → работа → ХХ
  → отсечка → восстановление → остановка; потеря синхронизации; неисправности
  датчиков; диагностика; изменение RAM-карт при работающем расчёте.
- В эмуляторе проверены неоднозначности, от которых зависит выбор алгоритма.
  Непроведённые сценарии остаются критериями будущей реализации, а не
  объявляются пройденными.
- Неизвестная контрольная сумма, обязательная формула или аппаратная привязка
  отмечается блокером, а не закрытым контрактом.
- OpenJ7.chm содержит оглавление, индекс, поиск, русские тексты, формулы,
  внутренние ссылки и доступен без сети; каждая глава сверена с нормативной
  спецификацией.
- Исследовательские сверки и история сохранены отдельно от нормативного
  handoff для CleanRoom-реализации.

## Контроль статусов сценариев

На текущем evidence checkpoint проверены все 122 уникальных scenario ID из
основных и дополнительных таблиц; сводка и идентификаторы перечислены в
`docs/scenario-status-audit-2026-10-28.md`. Для критерия завершения считаются
13 полных `PASS`, 43 незавершённых сценария (41 `PARTIAL` и два только с
`REFERENCE PASS` на узком подмножестве), 51 `OPEN` и 15 составных,
инвентаризационных или пользовательских строк. Поэтому эталонное наблюдение
не засчитывается как полное прохождение сценария; частичный компонент
`CHM-XWALK-01` остаётся внутри составной строки.
`BOOT-01` был дублирующим этапом проверки загрузки/сброса эмулятора, а не
отдельным поведенческим сценарием: его acceptance покрывается `EMU-01` и
`RESET-MAIN-01`; строка перенесена из scenario ledger, сохранив проверку.
Пользовательский сквозной критерий — довести все 122 строки до `PASS`, не
исключая текущие «прочие» и не повышая строки без прохождения их полного
acceptance. После закрытия пакета 2 нужно повторно проверить все 43
незавершённых сценария по буквальным критериям; затем продолжить сценарии,
которым требуются реализация OpenJ7 или физический профиль. Статус `PASS`
означает завершённый acceptance всей строки, а не только отдельный reference
subcheck.

Дополнение к пакету 3 от 2026-10-28: source-only scan всех 22 модулей
установил producer/consumer contract для direct bit `0x44`: единственный
видимый producer — EX0 ISR exit после использования arithmetic unit; найдены
девять clear→operation→read→test/recompute окон. Pressure caller повторно
считает по уже опубликованному raw ADC byte, не перечитывая вход. Сценарий
уточнён для принудительного прерывания внутри окна расчёта. Source-level
владелец флага и статические точки применения определены, но это не
эмуляторный результат: `DAD-ACQ-01` и общие сценарные статусы не изменены.

Дополнение к пакету 2 от 2026-10-28: в `CLONE_SPEC.md` зафиксирован
source-order prefix фонового прохода: release-bit wait/clear, watchdog и
снимок двух state bits, общий flag initializer, launch-limit, gated pressure
acquisition/diagnostic continuation и публикация нормализованных knock-window
bounds. Для pressure уточнено: повторный расчёт использует сохранённый сырой
ADC byte; обход только acquisition-state gate сохраняет диагностическое
продолжение, тогда как внешние option/mode gates обходят оба этапа. Это
статическое уточнение не закрывает весь порядок цикла, timing/stack budget,
`RESET-BOOT-01` или `TIMER1-CADENCE-01`; все scenario counts/statuses прежние.

Дополнение к пакету 3 от 2026-10-28: reset-started одновременный ввод
AIN0/1/4/8 (`0.2/0.4/0.8/1.2 V`) подтвердил один естественный ADC batch:
selector 4→`F80B=28` и sum `0028`, selector 8→`F80E=3D` и sum `003D`,
selector 0→`F80D=0A`, selector 1→`F8A9=14` и sum `0014`; следующий вход
в `0x258C` показал count 1. Следующий trace подтвердил на count 31 суммы
`04D8/0763/026C`, на 32-pass boundary — `0500/07A0/0280`, после неё — нулевые
суммы и выбранные публикации, а после pass 33 — снова `0028/003D/0014`.
Постоянный вход AN1 дал `F825/F826=14/14`. `ADC-BATCH-01` остаётся `PARTIAL`:
отдельная меняющаяся последовательность AN1=`14→28→0A→3D` подтвердила сумму
и extrema `14/14→14/28→0A/28→0A/3D`. Естественный вызов
`0x2999 → 0xB987` и очистка `F813..F822` к возврату `0x299C` подтверждены
для одного профиля. Нужны отдельная причинность consumers,
overflow/threshold variants, временная периодичность и физическая привязка
входов. Хеши и полная таблица точек записаны в `CLONE_SPEC.md`.

Для `ADC4-CLASS-QUAL-01` дополнительно подтверждена одна естественная
reset-started ветвь: при накопленной сумме `0x0280` вход `0x2790` имел
candidate/prior `0x8B/0x72`, а continuation `0x27E4` опубликовал `0x8B` и
установил `F9C9`. Сценарий остаётся `PARTIAL` до естественных пороговых
вариантов и установления физической идентичности/потребителя.

Селектор `0x08` также получил differential reset-started проверку: изменение
только AIN8 `1.2→0.4 V` изменило sum `0x07A0→0x0280` и post-consumer
`F93B/F8AA=0x89/0x48→0xA7/0x37`, при неизменных измеренных ADC4/AN1
результатах. Это частично подтверждает downstream response; сценарий
`ADC-BATCH-01` остаётся `PARTIAL` до остальных consumer/threshold/cadence и
физических связей.

Второй selector-1 differential менял только AIN1 `0.4→0.2 V`: sum
`0x0280→0x0140`, extrema `0x0A/0x0A`, выход `F827/F8B2=0x15/0x15→0x0B/0x0B`;
`F9C8` и `F93B/F8AA` не изменились. Теперь имеется по одному контролируемому
reset-started consumer-response профилю для сумм selectors `0x04`, `0x08` и
`0x01`. Это снимает общий пробел «нет consumer causality» только для этих
профилей, но не закрывает полный набор guards, порогов, переполнений, cadence
или физической привязки; `ADC-BATCH-01` остаётся `PARTIAL`. Трасса того же
selector-1 прогона теперь зарегистрирована как `SENS-THROTTLE-RESET-LOW-BASELINE-01`
для `SPEC-sensors-010`: она показывает окно sum `0x0140` (`average=0x0A`),
нулевую ширину и публикацию `F827/F8B2=0x0B/0x0B`. Это один natural reference-BIN
вектор, не подтверждение остальных throttle branches.

ADC7 direct conversion gained a reset-started controlled profile-variant
check. The exact reference configuration byte `CODE[0x5F00]=0x16` leaves its
feature gate clear; the 10,000,000-step default run reaches `0xFF002E2F`
without entering `0x1C10`. With only that configuration byte changed to
`0x96` in a simulator-only HEX, the natural enabled path produced
`ADDATH→IDATA[0x4D]` vectors `00→00`, `06→06`, `07→07`, `08→07`, `FF→07`.
`ADC7-CLAMP-01` is now `PARTIAL`, not `OPEN`; the exact default profile's
disabled path is confirmed. Production-profile applicability, cadence,
consumer, and physical signal meaning remain distinct unresolved items.

The unmodified supplied `j7esa_v0.4.9_test.bin` subsequently provided the
enabled-profile validation: its gate byte is `0xA9`, reset-started execution
reached the ADC7 path without runtime-state seeding, and five input vectors
again yielded `00→00`, `06→06`, `07→07`, `08→07`, `FF→07`. It differs from the
default BIN at 13 positions, while the conversion block is byte-identical;
the loaded Intel HEX was verified by complete 65,536-byte round trip and
record-checksum validation. This closes the synthetic-only evidence gap but
does not promote the scenario to PASS: production-profile applicability,
cadence and maximum conversion interval remain unverified. The pinned source
crosswalk now identifies `RAM[0x4D]` as the baseline knock-noise sample and
documents the separate selector-6 ADC7 path's unsigned saturating subtraction
and knock-result publication. This resolves the previous static-consumer gap,
but the baseline→event-sample→knock-handler join still lacks an emulator trace.
The 27-byte block at BIN offsets `0x0453..0x046D` is identical in the default
and supplied test-profile images, statically matching the gate, AN7 conversion,
baseline subtraction and result-pair writes; it is not a dynamic execution.
The R11/124 schematic maps AN7 to a P7.5 input pulled to GND by 22 kΩ, with no
XP1 route; fitted-board identity and actual pin voltage are still unverified.

The R11/124 hardware crosswalk now covers the C509 ADC channel pins against
the exported netlist: AN0's KL15 divider, AN1/AN8 connector candidates, the
AN7/AN9/AN12 ground paths, and unused/unrouted channel pins are distinguished.
This narrows board-specific stimulus options, but does not identify sensor
semantics or match the drawing to the reference BIN; the sensor package remains
`PARTIAL`.

The `DAD-ACQ-01` pressure-path follow-up reset-started the reference BIN under
two simulator-only configuration profiles. Channel 5 and channel 3 both
reached the expected raw-byte→pressure-pair outputs; channel 3 additionally
reached filtered-pair and pressure-coordinate checkpoints. The executable
feature gate comes from `CODE[0x5F02].0`, which is clear in the default BIN;
the local RAM-map's `0x5F01.0` label remains a documented discrepancy. The
scenario is now `PARTIAL`, not `OPEN` or `PASS`. A separate forced `TCON.1`
request during the multiply entered the EX0 vector, set the invalidation latch,
and caused a second caller hit with the same raw byte; the ADC-call breakpoint
did not fire during retry. This is a simulator request-flag test, not a
physical pin edge or natural collision rate. In a separate run without a
forced request during the measured multiply, the caller cleared a pre-entry
latch, reached the calculation checkpoint once, and advanced to the range
monitor. This confirms one single-pass profile, not absence of earlier EX0
activity or a natural collision bound. A fifth run cleared bit `0x58` at
caller `0xFF0021AC` and seeded `F80C=03`/`F99E=02`; it bypassed the ADC call,
entered monitor `0xFF00E57B`, decremented the counter to `01`, and returned at
`0xFF0021CF`. This verifies the local reuse branch, but does not dynamically
join the documented bit-`0x58` writers to this caller's normal gate state or
cadence. A sixth no-crank run observed bit `0x58` set at 15 later caller
returns. A seventh run then changed virtual `AIN3` from 5 V to 0 V: with the
gate set, the trace reached ADC-call entry `0xFF0021BD` and returned to caller
`0xFF0021AC` with raw `F80C` changed from `FF` to `00`; a second helper/caller
pair retained `00`. This qualifies the active-gate helper/sample-refresh route
for that test profile, but not runtime set/clear-branch reachability,
elapsed-time cadence, or
physical sensor scale. Seeded threshold/countdown transitions are covered
separately; physical fault-to-diagnostic/output behavior, filter initialization
beyond the measured first caller, real-time cadence, and physical sensor
identity remain unqualified. See the
hashed simulator evidence in `CLONE_SPEC.md` and the scenario audit.

A follow-up counter trace narrowed, but did not close, the cadence question:
the first partial helper interval had 11 Timer 1 vector entries, while each
of the next two complete consecutive ADC-helper intervals had 20. This is an
event-count result from the no-crank simulator profile, not an elapsed-time
measurement or board-clock calibration. Runtime gate-transition reachability,
physical signal identity/scale, and reset-started fault/recovery traversal
remain open.

The reset-started breakpoint follow-up confirmed the initialization writer:
`D:0x2B` changed `00→01` across instruction `0x1E70`, and was still `01` at
the first DAD caller. Static source/BIN reconciliation separately identifies
runtime set/clear sites `0x2277`/`0x22D8`, whose guards and reachability remain
to be checked dynamically. Therefore the startup writer is no longer an open
question; runtime transition reachability and elapsed-time cadence still are.

A ninth reset-started simulator trace now covers a naturally reached
low-range-to-in-range monitor transition on virtual ADC3. With `AIN3=0 V`,
`F80C=00` asserted direct bit `0x1E` at monitor return; after changing only
`AIN3` to 2.5 V, the next raw sample was `0x7F`, both range flags cleared, and
`F99E` reloaded to `04`. Reference threshold bytes are `04/FD`. The same run
then held virtual `AIN3=5 V` and observed five raw-`FF` high-range passes:
entry countdowns `04/03/02/01/00`, with direct bit `0x26` set only after the
fifth pass. The local lower/middle/upper branch sequence is now observed;
physical sensor/fault meaning, downstream fallback/output, real-time interval,
gate transitions, and filter initialization outside the first observed caller
remain unresolved. The first caller had zero pressure/filter pairs; the first
raw-zero monitor entry had converted/filter pairs `003C/0029`, which is only a
single simulator-profile observation. `DAD-ACQ-01`
stays `PARTIAL` and scenario totals are unchanged; artifacts and hashes are
recorded in `CLONE_SPEC.md`.

### Пакет 3: дополнение по `F8B6`

Буквальные ссылки на `F8B6` в pinned source ограничены загрузкой адреса
снимка P5 в `code_5A2B` и одной записью в списке источников generic diagnostic
record helper `0xC0C2`. Это сужает статический поиск потребителя, но не
подтверждает естественный выбор этого списка, чтение по вычисляемому адресу,
связь со скоростью или соответствие платы образу. `VEHSPEED-LINEAGE-01`
остаётся `OPEN`; пакет 3 остаётся `PARTIAL`.

Уточнение пакета 3: source-level lifecycle для ADC4/`F99B` теперь разделён на
reset seed и последующее состояние модели температуры заряда. В pinned
assembly также найдены ровно две literal-address записи в `F9C8` — startup
initialization и accumulated selector-4 publication; literal-address чтения
не найдено. Это ограничивает прямой source census, но не исключает computed,
indirect или generic diagnostic/capture readers. Незакрытыми остаются
физический вход и board/image pairing, возможный потребитель `F9C8`, а также
полный сигнал→fault/fallback контракт. Сценарии не повышены; пакет 3 остаётся
`PARTIAL`.

### Пакет 6: уточнение писателя перед построением событийных записей

На непрерывном маршруте `0x3BFC..0x3DF7` последняя явная запись в
direct byte `0x62` перед генератором записей выполняется в `0x3D56` из
ограниченного результата `XDATA[0xF8C1]`. Reset-started профиль наблюдал
одинаковое значение `0x02` до и после этой записи на 330 проходах. Это
закрывает только локальный источник для данного маршрута. Значение не
приравнивается к результату normal/emergency ignition lookup или idle-angle
correction: тот же адрес имеет другие явные писатели. Ещё требуется доказать,
что неинициализированный reference-BIN проход естественно выбирает этот
маршрут, и исключить intervening indirect writer. Поэтому
`INT6-PARAM-PUBLISH-01` остаётся `PARTIAL`, а пакет 6 — `PARTIAL`; сценарии и
суммарные числа не повышаются.

### Пакет 7: источник целевого ХХ и порядок регулятора/адаптации

Зафиксирован source-level caller от начального target-кандидата к общему
регулятору, затем к условному 128-вызовному адаптеру. Записаны обе ветви
формирования `F84A`, нижняя и условная верхняя границы, saturating offset,
очистка только четырёх связанных state/counter bytes перед регулятором и
точный порядок проверки `CODE[0x5F00].0`. Это не доказывает reset-started
достижимость или физические единицы. Сценарии `START-EXIT-01`, `IDLE-REG-01`
и `IDLE-ADAPT-01` остаются незавершёнными; пакет 7 остаётся `PARTIAL`, ledger
не меняется.

### Пакет 3: формализация датчикового модуля

Разрозненные source/BIN сведения сведены в `docs/spec/sensors/SPEC.md`,
`resources.md`, `vectors.json` и `SOURCE-CENSUS.md`. Модуль содержит 13 draft Tier-A контрактов и
16 записей с reference-BIN наблюдениями; seeded/direct-entry результаты
явно отделены от естественных путей. В `naming-map.yaml`, `COVERAGE.md` и
`OPEN-QUESTIONS.md` добавлены MOD03 IDs, ресурсы и 13 high-risk Tier-A
блокеров. В source census перечислены все 20 вызовов общего ADC-helper в
закреплённых ASM-файлах; прямые ADC-регистровые пути вынесены за его границы.
Помимо двух 256-байтовых lookup-таблиц, описаны статические цепочки throttle,
voltage и gated selector `0x03`; динамических векторов для новых цепочек нет.
В оглавлении CHM найдены темы аналоговых входов, температуры и
upstream oxygen, но эквивалентность алгоритмов J7ESA не принята. Пакет
остаётся `PARTIAL`: физические соответствия, полный fallback, wideband
end-to-end, voltage/throttle динамические ветви, selector-`0x03` helper и
consumer, selector-`0x59` consumer, ADC7 event path и P5 consumer требуют
доказательств. Сценарные статусы не повышались.

#### Аппаратный selector crosswalk и co-drive vectors — 2026-10-29

По официальному руководству C509-L закреплено, что `ADCON1.3..0` образуют
`MX3..MX0`, а старшие четыре бита задают делители clock. Поэтому байты
`0x53/0x55` выбирают AN3/AN5, `0x56/0x52` — AN6/AN2, `0x59` — AN9,
`0x08` — AN8. Документировано соответствие AN2/AN4 одному выводу P7.2 и
AN3/AN5 одному P7.3. Сетевой экспорт R11/124 дал pin-to-XP1 crosswalk для
части каналов; проверенные SHA-256 и оставшиеся ограничения записаны в
`docs/spec/sensors/SOURCE-CENSUS.md`.

Две дополнительные reset-started reference-BIN записи co-drive AIN2/AIN4
сопоставляют сырые и опубликованные состояния с 0/2.5/5 V при одинаковом
checkpoint. Это подтверждает только стимул→выход в симуляторе, не связь
конкретного исполняемого BIN-пути с source label, не соответствие reference
image схеме и не физическую функцию XP1.18. В глобальном аудите теперь 0
coverage/vector count mismatches и 65/65 проверенных trace hashes; Tier-A
review остаётся 0/83, а сценарии не продвинуты до PASS.

Руководство уточняет ещё один аппаратный контракт: `BSY` и `ADCON0.4` —
один флаг; он устанавливается в начале sample phase, сбрасывается в конце
conversion phase, а результат записывается в следующем machine cycle. Это
снимает alias ambiguity в `OQ-SENS-003`, но не закрывает software wait-loop
bound, clock-dependent latency, interrupt ownership или retry branch.

#### Дополнение: точная цепочка среднего selector 4 — 2026-10-29

По pinned source закрыта арифметика после границы окна: сумма 32 выборок
умножается на 8 с насыщением helper-а, затем округление `+0x80` даёт
`floor((sum+16)/32)`. Далее специфицированы временной gate `F873/60B5`,
полуоткрытый диапазон ADC `60B1..60B2`, взаимоисключающие fault-state bits,
fallback-таблица `7EF7`, координата и signed-direction округление
`GET_2D_INTERPOLATION`, нижняя коррекция `0x14` и строгий modulo-256 latch
`F9C9`. Естественный C509-L trace с AIN4 `0.4 V` довёл сумму `0x0280` через
`TWAT=0x8B`, `F9C8=0x8B` до `F9C9:0→1`; trace привязан SHA-256 в
`docs/spec/sensors/vectors.json`. Пять прежних direct-entry векторов теперь
однозначно ограничены publication/latch suffix после точки `0x2790`.

Сценарии не повышены: cadence `F873`, реальные пороги/восстановление,
косвенные `F9C8` consumers и привязка AIN4 к плате остаются открыты. Общий
реестр сохраняет 122 сценария, 13 PASS, 43 PARTIAL, 51 OPEN и 15 прочих;
пакет 3 и фаза 1 остаются `PARTIAL`.

#### Дополнение: source-контракт selector 1 — 2026-10-29

Повторно сверена цепочка дроссельного входа. Исправлена важная граница порядка:
baseline adaptation выполняется **до** проверки диапазона среднего и может
сработать на низком среднем; альтернативный recovery-шаг `F8B2` повышает
mirror по одному и не меняет `F827`. Зафиксированы строгое `count>20` после
насыщающих low/high счётчиков, диапазон `[0x0A,0xFA)`, безусловная замена
`F824` при условном обновлении `THR_CODE`, а также fallback при активном latch
и при текущем out-of-range среднем ещё до latch. Отдельный event-time путь
пишет `F98C` только для допустимого raw-кода. Открыты reference-BIN векторы
всех границ, естественная cadence, downstream/DTC-потребитель и physical input;
`OQ-SENS-010` уточнён, статус сценария не менялся.

Дополнительно уточнена память двух debounce-счётчиков: low/high-счётчики
сохраняются при смене стороны и сбрасываются только допустимым средним; до
строгого порога `>20` противоположный ранее установленный fault-bit остаётся
неизменным. Это ограничивает сценарии восстановления и предотвращает трактовку
счётчиков как обязательно непрерывных серий одного направления. В реестр
добавлен существовавший естественный trace `SENS-THROTTLE-RESET-LOW-BASELINE-01`:
сумма `0x0140` даёт среднее `0x0A`, затем нулевая ширина обновляет
`F827/F8B2=0x0B/0x0B`. Дополнительно описан отдельный стартовый селекторный
съём без raw-range gate и разведены потребители `THR_CODE`, `F98C`, `F8B8`.
Ни один сценарий OpenJ7 не промотирован.

#### Дополнение: selector 0 — source-контракт напряжения, 2026-10-29

Из исходников закрыты reset seed IIR `Q=256*raw`, точная 8.8-рекурсия
`floor(Q*240/256)+16*raw`, полуоткрытая filtered-range `[0x3D,0xAE)`, общий
debounce с `>=20` и сохранением счётчика при смене стороны, ограничение low
diagnostic через `RAM_29.4`, fallback `0x68/0xB0` по строгой границе RPM 13 и
Q7-нормализация `F978`. Отдельно описан один raw-power caller: `raw<=0x1A`,
защёлка на шестом вызове и side effects восстановления. Выявлены три
downstream-группы `F978` (fuel addition, heater pause, dwell), без переноса их
алгоритмов в датчиковый контракт. Остались natural BIN boundary vectors,
ADC transfer function/polarity, physical cadence, the indexed temperature
table's engineering axis/time unit, board-qualified outputs and a natural join between the
distinct main/start/idle raw-selector callers. The main `RAM_29.4/.5` →
`F87C` → `ENG_STOP`/wait path and the separate `PSM`/`F9C1` helper are now
source-mapped in `SPEC-sensors-011`; `F804` reuse as both a foreground counter
and grouped wait counter is explicit. The reference image's table read at
`0xA2B1..0xA2D5` and both known `0x4E` writer bounds `0..36` are recorded with
the slice hash; the engineering axis/time unit remains unresolved. Exact state
and register effects are not external validation: `OQ-SENS-011` remains open
and the scenario ledger was not promoted.

#### Дополнение: selector 3 — source-контракт условного диагностического пути

Для `F9B1..F9B5` восстановлена локальная арифметика и последовательность
ветвей: reset seed только при `Options.0=0` и raw `[0x28,0x3C)`, 16-битный
delta accumulator с обратной связью предыдущим квантованным выходом, строгий
`candidate>threshold`, сброс счётчика на любом пропуске и защёлка на 51-м
непрерывном проходе. На защёлке `P1.3` выбирает установку `F9C2.2/.3` без
очистки противоположного бита. Обновлены SPEC, source census, resources,
coverage, OQ и cross-contract matrix. Остались natural gate/cadence, BIN
boundary vectors, физический вход/pin, полный граф других `F9C2` readers и
назначение диагностических битов. Контракт остаётся draft; сценарии не
повышались.

#### Дополнение: selector 2 — source-контракт dual publication и retry

Разведены конфигурационная ветвь selector `0x02` и альтернативная таблица
широкополосного канала. Для `0x02` записаны packed `F5FF`, raw `FAA8`, точное
половинное обновление `F811`, публикация `F964` и ветвление по двум парам
порогов в `RAM_2C.7`. Прослежены потребители/установщики общего retry-бита
`RAM_28.3`, включая event-time путь selector 1; естественное пересечение
прерывания с foreground conversion пока не наблюдалось. Обновлены resource и
internal-ID реестры (`VAR58`, `TBL12`), source census, OQ и cross-contract
matrix. Два имеющихся reference-BIN sweep-а остаются не связанными с точным
source caller; новых векторов и промоций сценариев нет.

### Пакет 4: нормализация синхронизации и планировщика событий

Собран модуль `docs/spec/crank-sync/{SPEC.md,resources.md,vectors.json}`:
пять draft Tier-A контрактов, 18 hash-linked reference-BIN vector records,
MOD04 resource IDs и отдельные входы в coverage/OPEN-QUESTIONS. В normative
тексте закреплены modulo-16 захват, source-derived unsigned phase windows,
ограничения event-record publication, compare match/miss и расхождение
между stop и re-arm. Четыре класса доказательств не смешиваются: прямой
измеренный capture, seeded ISR boundaries, reset-started synthetic pulse
traces и исходниковые stop/re-arm действия. Промоций сценариев нет.

Пакет остаётся `PARTIAL`: stop/restart, реальный supported wheel profile,
фазо-угловая шкала, естественное достижение всех refresh branches, compare
bank/channel→output и плата/кварц не закрыты. `INT6-01` остаётся PARTIAL;
`INT6-PHASE4-NATURAL-BOUNDARY-01` и `INT6-SLOT-01` сохраняют свои ранее
зафиксированные PASS статусы. Общий реестр остаётся 122 / 13 PASS /
43 PARTIAL / 51 OPEN / 15 other.

### Сверка исполнения пакета 13

Для будущего редактора добавлен `docs/spec/calibration-formats/` с семью
нормативными draft-контрактами: ограниченное чтение контейнера/записей,
типизированные структуры, граница checksum, преобразования и оси,
разделение CTP 3.1 и CTM 1.0, точное связывание descriptor с BIN и
независимая генерация `.j7`/A2L sidecars. Реестр фиксирует 12 структурных
ресурсов, десять переменных манифеста, семь source-oracle cases и семь
непрогнанных acceptance cases.

В локальном наборе из 15 карт подтверждены только framing-to-EOF и наблюдаемые
профили; пара из 501 записи проверяет различия размеров записей, но не
checksum. Независимый CTPro open/save не выполнен. Поэтому изменённые или
новые обычные CTP записи остаются fail-closed; `.j5`/`.b54` пока не входят в
доказанную поддержку. Девять `OQ-FMT` вопросов отделяют эти блокеры. Два
структурных fixture-check не являются firmware BIN-векторами и не меняют ни
один из 122 сценарных статусов.

Дополнительная source-only сверка `CtpMap.CheckCompareId` и UI call path
сузила `OQ-FMT-006`: кодовый снимок вручную заполняет нулевой/`0xFFFFFFFF`
ID псевдослучайным значением и ищет первую совпавшую запись при синхронизации.
Это не доказывает стабильность, уникальность, межверсионную совместимость или
полный apply path; вопрос остаётся открытым до независимого CTPro round-trip.

### Сверка исполнения пакета 14

Межмодульная матрица содержит 13 сквозных цепочек: reset/tasks, sensors,
crank/events, filling/fuel, lambda, start/idle, injection/spark, cutoff,
misfire, auxiliary outputs, diagnostics, live RAM and metadata sidecars. Повторный
include census сверил 22 локальных `.asm`, 22 root include directives и
реестр: каждый локальный файл учтён; единственная внешняя зависимость —
отсутствующий в snapshot `C509.MCU`. Это не закрывает недостающие hardware,
natural-session, runtime-timing и target-budget joins.

Для MOD02, MOD04 и MOD05 добавлены недостающие поконтрактные `SOURCE-CENSUS.md`
с SHA-256 исходных файлов, разделением source facts/reference-BIN vectors и
остаточными ограничениями. Теперь все 12 каталогов модулей содержат
`SPEC.md`, `resources.md`, `vectors.json` и `SOURCE-CENSUS.md`.

Аудит статусов после пакетов 2 и 13 сохраняет 122 строки: 13
PASS/REFERENCE PASS, 43 PARTIAL, 51 OPEN и 15 составных/инвентарных/заданных
пользователем. Структурные проверки формата `.j7` не являются acceptance
исполнения firmware. Ни один статус не повышен автоматически.

### Пакет 15: аудит полноты документации и CHM — PREVIEW (2026-11-10)

Пакет остаётся `PREVIEW`, не `DONE`: нормативный baseline и независимая
проверка ещё не завершены. Текущий `COVERAGE.md` пересобран из SPEC и содержит
292 уникальных items: 178 `locked`, 59 `reviewed`, 55 `draft`. Отдельный
функциональный gate подтверждает `F=178/178`; он не закрывает оставшиеся
системные, профильные и межмодульные контракты. Сценарный реестр содержит
13 `PASS`, 43 `PARTIAL`, 51 `OPEN` и 15 составных/инвентарных строк.

CHM-preview существует по пути
`docs/chm/release-snake-20261107-rrr/chm/OpenJ7-Reference.chm` (21,127,084
байта, сборка 2026-11-07). Он не считается финальным: текущая EN-ветка имеет
25 страниц, 12 из них содержат 710,359 кириллических символов, а содержимое
CHM не сверено с актуальным SPEC после последних изменений. Поэтому пакет
15 остаётся `PREVIEW`, пока нормативный текст не заморожен, EN не очищен,
а актуальный CHM не пересобран и не проверен целиком.

#### Дополнение: граница счётчика цикла выборок MOD03 — 2026-10-29

По pinned ASM уточнено, что `F812` увеличивается только после selector 1 и
обрабатывается только при результате `0x20`; трактовка «32 выборки» требует
нулевого начального счётчика. `code_AF6E` выполняет modulo-65536 сложение,
а `code_B967` очищает `F813..F822` уже после потребителей и не затрагивает
`F812`/`F825`/`F826`. Проверены также две startup-ветви: OLT-копирование XDATA
не достигает области `F8xx`, обычная ветвь его обходит, а общие startup loops
очищают IDATA.

`SPEC-sensors-002`, resource inventory, source census, coverage и
`OQ-SENS-004` обновлены с этой границей. Начальное внешнее состояние памяти и
естественная cadence остаются открытыми; нулевая reference-BIN трасса не
подменяется доказательством аппаратного reset-state. Реестр сценариев не
менялся.
### Дополнение: базовая длительность no-crank прохода MOD02 — 2026-10-29

В `TIMER1-06` на двух reset-started no-crank проходах измерен рост Keil
`STATES` на 4 877 и 4 766 приблизительных simulator cycles между `PC=0x2130`
перед clear pending bit и `PC=0x4663` у хвоста. Это полезная baseline, но не
полный интервал scheduler event, worst-case foreground execution или watchdog
margin: состояние Keil approximate и не учитывает дополнительные циклы памяти.
`SPEC-reset-005` уточнён, `OQ-RESET-007` остаётся `OPEN`, scenario ledger не
изменён. Следующая проверка — загруженные ветви/профили; аппаратная частота и
deadline требуют квалифицированного target.
### Дополнение: ROM-ID failure route MOD02 — 2026-10-29

В существующей reset-started трассе reference BIN ветвь чтения ROM-ID достигла
carry-set cleanup; log измеряет нулевые крайние байты `XDATA[0xF6F8]` и
`XDATA[0xF6FF]` в cleanup и stable dispatcher. Вектор зарегистрирован как
`RESET-ROMID-FAILURE-01` для `SPEC-reset-008`. Он подтверждает только отказной
маршрут в default C509-L P9.3 model; успешный обмен, все восемь байт, CRC,
тайминги и физическая линия не проверены. Сценарии не повышены, пакет 2
остаётся `PARTIAL`.

### Дополнение: аппаратная граница P9.3 для MOD02 — 2026-10-29

В единственном экспортированном netlist из локального набора схем C509 pin
`DD1.77` определён как `P9.3`, но отсутствует среди членов всех сетей и сеть
`P93` отсутствует. Это означает только «внешняя связь не показана в R11/124
экспорте»; ещё шесть схем без netlist не классифицированы, а соответствие
реальной платы эталонному BIN неизвестно. Обновлены аппаратные доказательства,
MOD02 reset spec/resources, `OQ-RESET-001`, coverage и cross-reference registry.
Это сужает аппаратную совместимость как неизвестную, но не закрывает её; ни
один сценарий не повышен, пакет 2 остаётся `PARTIAL`.

Дополнительно локальный Keil 5.38.0 C509-L target проверен скрытым CLI:
`DIR VTREG` перечисляет `PORT0..PORT8`, а `PORT9`/`P9` не разрешаются как
идентификаторы, хотя опубликованная страница Keil описывает `PORT9` VTREG для
C509-L; значит, PORT9 VTREG pin-level waveform этой конфигурацией пока не
подтверждён. Однако Keil `rwatch` на прямом SFR `D:0xF9` сработал до выборки
BIN, и signal-функция смогла подать `0x08`; ручные подстановки `0x00/0x08`
показали передачу бита 3 в `PSW.C`. Векторы
`RESET-ROMID-P9-SFR-SAMPLE-01` и `RESET-ROMID-P9-BIT-SAMPLE-01` добавлены в
MOD02. Это SFR-level стимул на принудительно достигнутом участке, не физический
waveform, естественная reset-started транзакция или проверка платы; сценарный
статус не меняется. Следом `rwatch` применён уже на reset-started пути с
чередованием P9.3 на каждом чтении SFR и лимитом в 352 выборки. На cleanup все
восемь байт ROM-ID-буфера равны `0xAA`; после продолжения до стабильного
dispatcher все восемь очищены, когда signal-функция уже завершилась. Добавлен
`RESET-ROMID-P9-ALTERNATING-SAMPLES-01`; это проверяет отказной путь и полную
очистку буфера, но не успешный/валидный ROM-ответ и не временную модель линии.

### Дополнение: порядок включения прерываний при startup MOD02 — 2026-10-29

Pinned ASEM listing показывает очистку `S0CON/TCON/IEN3`, установку `IP1/IP0`,
вызов `INIT_S0` (где `ES0` включается при `EAL=0`), запуск Timer 1, разрешение
`EX0/ET1/EX1` и условный `IEN2.4` для COMSET; обе ветви сходятся к `EX6` и
общему EAL. Естественный reference-BIN `IEN0=0x9D` подтверждает итоговый
IEN0-набор, но не идентичность startup-кода листингу. Compare/capture pending
state и внешние события во время masked startup не квалифицированы. Фактическая
доставка первого ISR после `EAL`, точный startup-only максимум (хотя он покрыт
общим статическим ceiling в 20 байт для этой ASEM expansion) и сведение
concurrent stack максимумов остаются открытыми; пакет 2 остаётся `PARTIAL`,
сценарии не повышены.

### Дополнение: измеренная EX0 глубина на раннем startup-пути — 2026-10-29

Новый reset-started `STARTUP-EAL-STACK-01` дошёл без debugger data writes от
раннего `EAL` до EX0 entry `0x08F1` и точки `0x0900` после шести сохранений.
`SP` вырос с `0xC7` до `0xCD`, что даёт наблюдаемые 10 занятых байт от reset
`SP=0xC3` с учётом живого startup call frame и hardware interrupt frame.
Trace hashes и байты сохранённого пролога внесены в `vectors.json` и MOD02.
Это снижает неопределённость одной startup/ISR композиции, но не задаёт
high-water: поздние ветви ISR, вложение, другие вызовы и lifetime-совместимость
ещё не сведены. Пакет 2 и сценарные статусы остаются `PARTIAL`.

### Дополнение: первое исполнение после включения EAL — 2026-10-29

Для всех 28 `SETB EAL`, двух `SETB IEN0.7` и сохранённого восстановления
`MOV EAL,C` в том же hash-pinned ASEM listing найден адрес первой инструкции
после записи. Во всех 31 случаях она не добавляет `PUSH` или `LCALL`; это
разрешает только однокомандную задержку C509-L перед векторизацией, а не
дальнейшую EAL-разрешённую глубину. Матрица внесена в reset SOURCE-CENSUS,
сводка — в SPEC и OQ-RESET-005. Проверка подтвердила 31/31 адресов; фазовый
аудит остаётся структурно чистым (85 rows, 137/137 hashes), но gate остаётся
FAIL (0/83 Tier-A contracts reviewed; 13/83 have the minimum vector count).
Ни один сценарий не повышен; пакет 2 остаётся `PARTIAL`.

Дополнительная адресная сортировка тех же EAL-разрешённых окон показывает 83
машинных `LCALL`-site в одном EX0 span `0x0CC6..0x1615` (81 строка `lcall`, две
строки `call`, opcode у всех `0x12`), затем 2, 6 и 1
sites в трёх других окнах; остальные перечисленные EX0-окна содержат 0.
Timer 1 содержит только `0x06B6` в первом окне и 0 в двух следующих. Внутри этих
окон нет прямых `PUSH`. Прямой callee audit ограничивает добавочный локальный
синхронный прирост четырьмя байтами для EX0 и тремя поверх Timer-1 entry frame;
вложенные прерывания и общий high-water остаются не закрыты. Это локализует
оставшийся path-sensitive
CFG-аудит, но не говорит, что альтернативные вызовы пройдены за один проход.

### Addendum: seeded command-reset terminal tail — 2026-10-29

The hash-pinned reference BIN was run from reset for 10,000,000 simulator
steps, then the debugger forced `PC=0x45F1` and stopped at `0x462E`. The terminal
tail published `XDATA[0xF9B0]=0x55`, `XDATA[0xF8FE..0xF8FF]=01 80`, and
`WDTREL=0x7F`; continuing without another refresh produced a watchdog reset in
the C509-L simulator. `WDT-04` contains the transcript hashes. Because entry was
seeded, request ingress, preceding gates, stepper wait, `ENG_STOP`, XDATA
retention, and hardware timing remain unverified. Package 2 stays `PARTIAL`;
no scenario status changed.

### Дополнение: seeded checksum writer и command-dispatch gates — 2026-10-29

Отдельный reset-started прогон принудительно вошёл во второй checksum writer на
`0x2DB8` и остановился на `0x2E04`: наблюдались `WDTREL=0x80` и checksum `0x8001`.
Ещё один прогон задал внутренние RAM bytes, соответствующие request gate и
отсутствию stepper wait, начал на `0x45BF` и дошёл через `0x45F1` в `0x462E`.
Вектора `RESET-CHECKSUM-04` и `WDT-05` содержат transcript hashes. Оба пути
debugger-seeded: естественные guards/протокол, альтернативный stepper wait,
retention и аппаратный shutdown не проверены. Coverage counts/hash audit чисты,
но contract review остаётся 0/83; пакет 2 и scenario statuses не изменены.

### Дополнение: reset-started CODE→XDATA copy endpoint — 2026-10-29

`RESET-COPY-01` дошёл от reset-handler до `DPTR=0xF400`, зафиксировал восемь
совпавших CODE/XDATA пар на адресах от `0x0000` до `0xF3FF` и прошёл P6.0-clear
выход к обычному startup. Это закрывает endpoint и выбранные границы одного
default-input simulator path, но не все байты и не внешнее SRAM платы.
Трасса/скрипт hash-linked, coverage count для `SPEC-reset-002` равен 1;
сценарии не повышены, package 2 остаётся `PARTIAL`.

### Дополнение: debugger-seeded P6.0 copy repeat — 2026-10-29

`RESET-COPY-02` устанавливает `P6.0=1` после первого CODE→XDATA прохода.
Трасса показывает очистку `P6.0`, возврат к началу цикла, второй endpoint
`DPTR=0xF400`, затем обычный выход; три выбранные пары CODE/XDATA совпали.
Это закрывает неизвестность управления повтором в данном simulator profile,
но не естественную pin/device причину, весь диапазон байт или fitted RAM.
Тест и transcript hash-linked; coverage count для `SPEC-reset-002` стал 2.
Ни один сценарий не повышен, package 2 остаётся `PARTIAL`.

### Дополнение: полное сравнение окна CODE→XDATA — 2026-10-29

`RESET-COPY-03` выгрузил Keil `SAVE`-командами оба memory space на диапазоне
`0x0000..0xF3FF` после reset-started копирования. Проверены checksums HEX386,
уникальность адресов и полнота 62 464 байт в каждой выгрузке; после нормализации
mapped bases различий нет, SHA-256 нормализованных данных совпадает.
Скрипт, transcript и обе выгрузки добавлены в вектор. `SPEC-reset-002` теперь
имеет три reference-BIN вектора; evidence gate остаётся FAIL, сценарии не
повышены, package 2 остаётся `PARTIAL` из-за аппаратных и межконтрактных пробелов.
Повторный строгий аудит: `SPEC-reset-002` — единственный новый Tier-A контракт,
достигший порога трёх BIN-векторов; всего таких контрактов `14/83`, reviewed
контрактов `0/83`; `149/149` trace hashes verified, count mismatches/duplicate
IDs/invalid JSON-UTF-8 — ноль. Сценарная сводка не менялась: `13 PASS / 43
PARTIAL / 51 OPEN / 15 other`.

### Дополнение: ветви отказа теста внешней памяти — 2026-10-29

`RESET-MEMTEST-01` использует два reset-started прогона с принудительной
подменой readback после записи сигнатур: ошибка `0x55` на `XDATA[0x0006]` и
ошибка `0xAA` на `XDATA[0x0007]`. Оба compare переходят на `0xDF75`; второй
прогон достигает обычного startup checkpoint `0x2E2F`. Этот test подтверждает
программные no-copy решения при несовпадении, но не физический отказ RAM.
`SPEC-reset-002` теперь имеет четыре reference-BIN вектора. Последний строгий
аудит: `14/83` Tier-A контрактов имеют не менее трёх векторов, reviewed —
`0/83`; `151/151` trace hashes verified, count mismatch, duplicate ID и
invalid JSON/UTF-8 — ноль. Scenario statuses остаются `13 PASS / 43 PARTIAL /
51 OPEN / 15 other`; evidence gate не пройден, package 2 остаётся `PARTIAL`.

### Дополнение: полный экспорт повторного прохода копирования — 2026-10-29

`RESET-COPY-04` продолжает `RESET-COPY-02`: после debugger-seeded `P6.0=1`
второй проход экспортирован полностью. В каждой CODE/XDATA HEX386-выгрузке
проверены контрольные суммы и покрытие 62 464 уникальных адресов; XDATA второго
прохода побайтно совпадает с CODE и XDATA первого прохода, различий нет.
Нормализованный SHA-256 всех четырёх выгрузок —
`820FFA2A2C8BED484DB10FDC9CB9BCFD2D1EAEF5ED5B71603573F9CB4A016D88`.
`SPEC-reset-002` теперь имеет пять reference-BIN-векторов. Аудит: `14/83`
Tier-A контрактов имеют не менее трёх reference-BIN-векторов,
reviewed — `0/83`; `153/153` trace hashes проверены, ошибок счётчиков,
дубликатов ID и JSON/UTF-8 — ноль. Статусы сценариев не изменились:
`13 PASS / 43 PARTIAL / 51 OPEN / 15 other`; evidence gate не пройден,
package 2 остаётся `PARTIAL`. Естественная причина P6.0, fitted RAM и её
физическое поведение этим эмуляторным тестом не установлены.

### Дополнение: внутреннее XRAM C509-L и память платы R11/124 — 2026-10-29

Сопоставление `SYSCON=0` в pinned startup и reset-started BIN с таблицей
`XMAP0` C509-L подтверждает выбор внутренней XRAM `0xF400..0xFFFF` (3 КиБ).
Руководство задаёт её retention при reset с сохранённым питанием и
неопределённые данные после power-up. В R11/124 netlist найдены C509-LM,
AM29F200 flash, 74HC573 latch и 24LC04 EEPROM, но не дискретная SRAM.
Проба полного копирования `0x0000..0xF3FF` остаётся simulator-only и не
доказывает внешнюю память на плате. Уточнены `SPEC-reset-003/007`, `OQ-RESET-003`,
`OQ-RAM-002` и resource ownership; writer lifecycle, stack high-water и другие
board profiles остаются открыты. Статусы сценариев без изменений; пакет 2
остаётся `PARTIAL`.

### Дополнение: checksum mismatch при валидном sentinel — 2026-10-29

Reset-started Keil C509-L vector `RESET-CHECKSUM-EAL-01` остановился на
`PC=0x1951`, где единственной debugger-записью был `IDATA[0xAB]=0xA5`.
Sentinel flag остался сброшен (`F9C2=0`), но checksum сравнение на фоне
simulator-default XDATA установило `RAM_22.6`; ветвь независимо прошла gate
`0x20A6`, достигла `SETB EAL` и первого EX0 с live startup-call frame.
Стековые байты `A9 20 BB AD` вновь восстановили возврат `0x20A9` и interrupted
PC `0xADBB`. Vector отделяет checksum-consumer route от invalid-sentinel route,
но не подтверждает естественный writer lifecycle, реальные retained XDATA,
физическую причину EX0 или максимальную глубину стека. Coverage vectors для
`SPEC-reset-003/006/007` стали 5; строгий audit: `18/83` Tier-A имеют ≥3
reference-BIN vectors, reviewed — `0/83`, `165/165` trace hashes verified,
структурных ошибок нет. Scenario statuses без изменений; package 2 остаётся
`PARTIAL`.

### Дополнение: checksum match и bypass раннего EAL — 2026-10-29

В paired reset-started vector `RESET-CHECKSUM-MATCH-01` контрольный sentinel
установлен в `0xA5`, а checksum word — в `0x0001`; summed XDATA не записывалась
отладчиком и осталась в simulator-default профиле. На `0x1AC1` наблюдалось
`RAM_22.6=0`; gate прошёл на helper-bypass `0x20AB`, затем обычный startup
дошёл до `SETB EAL` на `0x212B` при `SP=0xC3`, `IEN0=0x1D`. После него первый
EX0 вошёл с `SP=0xC5`; `IDATA[0xC4..0xC5]=2D 21` соответствует return PC
`0x212D`, без раннего helper-call frame. Вместе с mismatch-вектором это
различает обе checksum consumer ветви, но не естественную публикацию/retention
суммы. Coverage counts `SPEC-reset-003/006/007` стали 6; audit: `18/83`
Tier-A с ≥3 векторами, reviewed `0/83`, `167/167` trace hashes verified,
структурных ошибок нет. Сценарии не повышены; package 2 остаётся `PARTIAL`.

### Дополнение: reset-started первый checksum writer — 2026-10-29

`RESET-CHECKSUM-POWER-01` дошёл от reset без debugger data/PC seeds до первого
power/engine-off checksum snapshot в default-input Keil C509-L profile.
На `0x2DB8` наблюдались `SP=0xC3`, `IDATA[0x29]=0x38`, счётчик
`XDATA[0xF87C]=0x78`, равный `CODE[0x60C9]`, и marker `F8C2=0x55`; после
публикации на `0x2E04` значение стало `0x8001`, `WDTREL=0x80`, `IEN0=0x1D`.
Следующая ветвь достигла `0x2E19` с `IDATA[0]=0x1A`, `ACC=0`. Это natural
reset-started достижение только в simulator-default профиле, не доказательство
физического engine-off/power-fail сценария, board timing или XRAM retention.
Второй commanded-reset writer остаётся проверенным только seeded-входом.
Coverage counts `SPEC-reset-003/004` стали 7/6; строгий audit: `18/83`
Tier-A с ≥3 векторами, reviewed `0/83`, `169/169` trace hashes verified,
структурных ошибок нет. Сценарии не повышены; package 2 остаётся `PARTIAL`.

### Дополнение: source и reference-BIN producer команды ECU reset — 2026-10-29

Source crosswalk связывает `FMT_RPL` command `0x81` с включением
`RAM_2F.5` и выбором ответа из CODE `0x8056`, а command `0x11` при активном
session-флаге — с установкой `IDATA[0x91].5` и выбором ответа из CODE `0x8077`;
без session выбирается ответ из CODE `0x80A5`, reset-bit не ставится. Mainline
затем ждёт UART-TX completion, проверяет bit 5 и
выполняет optional stepper/`ENG_STOP` preamble перед marker/checksum writer.
Reference-BIN vector `WDT-CMD-01` подтверждает session-open, active-session
reset request и inactive-session denial, но заходит в `FMT_RPL=0xCC84` после
debugger-seed: естественная UART frame/checksum, response completion, mainline
admission и последующий writer остаются незакрытыми. Coverage `SPEC-reset-004`
увеличен до 7. Audit: 85 coverage rows / 83 Tier A, 0/83 reviewed, 18/83 с
не менее чем тремя reference-BIN vectors, `171/171` trace hashes verified,
нулевые count mismatches/duplicate IDs/invalid JSON/UTF-8. Tier-A gate FAIL;
сценарии не повышены, пакет 2 остаётся `PARTIAL`.

### Дополнение: CRC-valid ROM-ID на reset-started reference BIN — 2026-10-29

`RESET-ROMID-VALID-SYNTHETIC-01` использует Keil `rwatch(D:0xF9)` и signal
function, чтобы перед чтением SFR подать ROM-байты `01 23 45 67 89 AB CD E9`
(CRC-8 residue `0x00`). Reset-started reference BIN принял поток: на cleanup
`PSW.C=0`, все восемь байт `XDATA[0xF6F8..0xF6FF]` сохранены; те же байты
наблюдались на стабильном dispatcher `0xFF002E2F`. Это вместе с alternating
fixture проверяет обе программные CRC-ветви и результат очистки/сохранения на
уровне событий чтения SFR. Это не электрическая или временная модель 1-Wire,
не подтверждение команды/совместимости реального ROM-устройства и не проверка
разводки платы. Обновлены MOD02 vectors, SPEC, coverage, source census,
`OQ-RESET-001` и реестр ссылок; сценарии не повышены. Audit: 85 coverage rows,
83 Tier A, 18/83 имеют минимум три reference-BIN vectors, 0/83 reviewed,
`173/173` trace hashes verified; count mismatches, duplicate IDs и ошибки
JSON/UTF-8 отсутствуют. Tier-A gate остаётся FAIL, пакет 2 — `PARTIAL`.

### Пакет 2: точный алгоритм ранней проверки и копирования — 2026-10-29

Сверка адресов `0xDF24..0xDF75` в hash-pinned ASEM expansion показала, что
startup сначала проверяет `0x55` по внешнему XDATA `0x0006`, затем `0xAA` по
`0x0007`; любой readback mismatch и установленный `IP0.6/WDTS` обходят копию.
Иначе выполняется ровно `0xF400` байт `CODE→XDATA` по одинаковым адресам.
WDT/SWDT обслуживаются на `DPL=0` после записи, то есть 244 раза за полный
проход, по одному разу на 256-байтовую страницу. После завершения высокий
считанный `P6.0` очищается и запускает ещё один полный проход; цикл не
ограничен одним повтором. Это закрывает точную программную механику, но не
естественное значение P6.0, fitted external RAM, serial-ID ingress, image
provenance, runtime stack/deadline и board startup. Обновлены MOD02 SPEC,
source census, Coverage и registry; сценарии не повышены, package 2 остаётся
`PARTIAL`.

### Пакет 2: сверка всех прямых EAL-записей — 2026-10-29

Построчный scan пяти include units сведен с адресным ASEM-аудитом: 32 `CLR
EAL` + 2 `CLR IEN0.7`, 28 `SETB EAL` + 2 `SETB IEN0.7`, и отдельный
one-wire `MOV EAL,C` restore. Это объясняет исходниковое/листинговое
различие формы записи и индексирует startup checksum, Timer-1, ADC/MDU,
compare-output и shared-state windows. Контракт теперь различает короткие
атомарные участки и длинную masked startup checksum ветвь; это не определяет
динамическую достижимость всех окон, wall-time, watchdog margin или общий
stack high-water. Обновлены MOD02 SPEC, source census/resources, OQ,
source registry и cross-contract matrix. Сценарии не повышены; пакет 2
остается `PARTIAL`.

### Пакет 2 addendum: предсуммовая обработка 64-byte retained-state окна

Пинованный source раскрывает side effect, отсутствовавший в checksum summary:
первый power/engine-off writer перед суммой обходит `0xF4D2..0xF511` и
обнуляет каждый байт без установленного bit 7, после чего суммирует уже
изменённое содержимое. Startup recovery вызывает ту же обработку перед
очисткой `0xF4D8`/`0xF518` и чтением `0xF4D6.7`; commanded-reset writer не
выполняет этот же вызов в точке присоединения перед суммой. Обновлены MOD02
SPEC, source census, resource ledger, COVERAGE и OQ-RESET-003. Это только
source-contract уточнение: точное BIN-сопоставление source helper и startup
call site, полный путь retained data, а также stack/deadline closure остаются
открыты; сценарии не повышены, пакет 2 остаётся `PARTIAL`.

Reset-started `RESET-CHECKSUM-NORM-01` затем подал восемь контролируемых байтов
в первый writer и подтвердил в reference BIN: значения без bit 7 обнуляются,
а остальные сохраняются до публикации checksum `0x8201`. Это доказывает
результат на этих позициях, но не идентифицирует source helper, полный 64-byte
проход или startup-recovery call site. Пакет и scenario status остаются
`PARTIAL`/без изменений.

Для этой source-ветви также зафиксирован механический предел tight-loop работы:
5 696 instruction executions в двух checksum-проходах, плюс не более 387 в
64-byte helper (вместе не более 6 083, без caller/setup/ADC/прочего masked
кода). Это instruction-row count, не cycles. Физический timing, суммарная
длительность EAL-off участка и watchdog margin этим не закрываются.

### Пакет 2: forced reference-BIN interrupt cascade

Hidden Keil CLI vector `STARTUP-EAL-NEST-01` starts from reset, observes EX0,
then explicitly seeds RI0, TF1 and IE1 to reach UART0, Timer 1 and EX1 in order.
The simulator records vector PCs `0x0003/0x0023/0x001B/0x0013` and vector-entry
SP values `C7/CA/CC/CE`. EX1 returns, after which Timer 1 reaches `SP=D2` (15
bytes above reset `SP=C3`) at `PC=0x062C`, following six software saves. The
trace stops there, so this is the deepest checkpoint in this forced trace, not
the complete handler path or total stack maximum. The simulator demonstrates
that the four configured levels can nest in the reference image when requests
are forced; it does not establish natural request coincidence or physical
timing. UART-vector stack bytes and single-step checkpoints attribute the
earlier extra byte at `SP=CE` to EX0's first `PUSH PSW` at `0x08F1`; at `SP=D2`
the EX1 frame is no longer live and the stack consists of the startup call,
EX0/UART0/Timer-1 frames, the EX0 save, and six Timer-1 saves. Added one
reference-BIN vector linked to MOD02 reset/vector, interrupt and stack
contracts; scenario PASS/PARTIAL/OPEN statuses are unchanged.

Post-edit structural audit: 85 coverage rows / 83 Tier-A contracts; zero
coverage-count mismatches, duplicate vector IDs, invalid JSON/UTF-8 files, or
trace-hash failures (181/181 trace files verified). Eighteen Tier-A contracts
meet the three-vector threshold, zero are reviewed, and the evidence gate stays
FAIL. Scenario status and package-2 completion are unchanged.

### Пакет 2: forced Timer-1 call и EX6 продолжение — 2026-10-29

Hidden Keil CLI vectors `STARTUP-EAL-CALL-01` and `STARTUP-EAL-EX6-01` extend
the forced cascade past Timer-1's six-save prologue. The seeded `0x06B6`
call reaches `SP=D5` after `LCALL` and temporary `PUSH DPSEL` (18 bytes above
reset `SP=C3`). At that reset-started checkpoint EX6 remains disabled
(`IEN1=0x40`); the second trace debugger-enables it and sets `IEX6` at
`PC=0xBFFF`, then records EX6 vector `SP=D7` and `SP=DB` after four saves
(24 bytes above reset). This is an intentionally forced configuration, not
natural enable/request reachability, a complete ISR, or global high-water.
Both vectors link their INI/log hashes. No scenario status changes and package
2 remains `PARTIAL`.

Structural audit after adding the vectors: 85 coverage rows / 83 Tier-A
contracts; zero coverage-count mismatches, duplicate vector IDs, invalid
JSON/UTF-8 files or trace-hash failures (185/185 verified). Eighteen Tier-A
contracts meet the three-vector threshold, none is reviewed, and the evidence
gate remains FAIL. Scenario statuses remain 13 PASS / 43 PARTIAL / 51 OPEN /
15 other; package 2 remains PARTIAL.

### Пакет 2: наблюдение startup-enable EX6 на reset-started пути — 2026-10-29

`STARTUP-EAL-EX6-02` observes reset-started `IEN1=0x60` at `PC=0x212B`
without changing the EX6 enable. The trace debugger-seeds Timer-1 admission
gates and forces `IEX6` at `PC=0xBFFF`, then records EX6 vector `SP=0xD0` and
`SP=0xD4` after four software saves (17 bytes above reset `SP=0xC3`). This
establishes that the reference image enables EX6 by this later startup
checkpoint, not natural coincidence of Timer-1 and EX6 requests or full stack
high-water. Coverage counts now reconcile: reset-001 has 8 vectors and
reset-006/reset-007 have 10 each. Audit: 85 coverage rows / 83 Tier A; zero
count mismatches, duplicate IDs, invalid JSON/UTF-8 or trace-hash failures
(187/187 verified); 18/83 meet the three-vector minimum; 0/83 reviewed; the
evidence gate remains FAIL. Scenario ledger remains 13 PASS / 43 PARTIAL /
51 OPEN / 15 other; package 2 remains PARTIAL.

### Пакет 2: локальная глубина обработчика EX6 — 2026-10-29

Source audit полного chunk/body `IEX6_0` в pinned `j7es.asm:402..1318`
нашёл четыре `PUSH` (`PSW/ACC/B/DPSEL`), четыре обратных `POP`, ноль
`LCALL/ACALL` и ноль установок `EAL`. Поэтому один принятый EX6 имеет
точный локальный вклад 6 байт: два аппаратных байта PC и четыре сохранения;
handler не добавляет call frame или вложение более высокого уровня. Сведения
добавлены в reset SPEC/source census, OQ и cross-contract matrix. Это закрывает
только локальный stack contract EX6, не общий high-water и не lifetime IDATA.
Структурный audit остаётся чистым (85 coverage rows / 83 Tier A, 0 count
mismatches, 187/187 trace hashes); 18/83 имеют минимум три вектора, 0/83
reviewed, evidence gate FAIL. Сценарии и статус пакета не изменены.

### Пакет 2: аппаратная роль P6.0 уточнена по R11/124 — 2026-10-29

В reset resource map разделены программная роль P6.0 в условии повтора
CODE→XDATA-копирования и электрическая связь из netlist R11/124 с AM29F200
`A15` (кандидат выбора flash-bank). Это не подтверждает установленную ревизию,
наличие SRAM или содержимое/назначение runtime bank; нижний XDATA остаётся
unqualified external bus. Ссылка добавлена на `janvar72-board-evidence.md`.
Пакет 2 и все сценарные статусы остаются без изменений.

### Пакет 2: уточнение startup-записей в checksum/learned state — 2026-10-29

Pinned-source census теперь разделяет три операции над checksum inputs:
bit-7-нормализацию 64-байтовой области перед двумя видами публикации суммы;
post-branch заполнение `0xFD00..0xFDFF` значением `0x80` с записью
`0xF97F=0x80`; и отдельное полное обнуление `0xF4D2..0xF511` по reset-gate.
Для двух startup-операций указаны точные диапазоны, длины циклов, логические
условия и порядок относительно compare. Это уточняет связь MOD02 с обучаемой
областью MOD09, но не подтверждает source/BIN identity, natural lifecycle либо
power-off retention. Дополнительно классифицированы все восемь прямых
инициализаций `DPTR=#0F4D2h`: три читателя суммы и пять write-capable путей,
включая error-processing и cleanup. Это подтверждает изменяемость checksum
surface, но не закрывает косвенные указатели и полный owner graph. Обновлены
reset SPEC, source census, OQ, registry и cross-contract matrix; сценарии и
статус пакета не изменены.

### Пакет 2: source-valid reset-session candidate без parser entry — 2026-10-29

`DIAG-RX-01` дополнен breakpoint-probe в Keil C509-L. После reset-started
checkpoint `PC=0xFF002E2F` debugger устанавливает только EAL, затем paced
VTREG bytes `84 10 F1 81 00 00 00 06` достигают `F700..F707`; `RAM_2F=09`,
счётчик равен 8, RX отключён (`S0CON=44`). Кандидат удовлетворяет source
fixed-length header/length/checksum predicates, однако после дополнительных
10,000,000 шагов breakpoints на foreground `0xFF0058F5`, `CHK_MSG=0xFF00D519`
и `FMT_RPL=0xFF00CC84` не достигаются; `PC` остаётся `0xFF002E2F`, передачи
нет. Это не доказывает ни принятие, ни отказ кадра: входа в parser не было.
Причина non-dispatch в данной simulator profile остаётся вопросом для
продолжения пакета 2. Трасса обновлена в `docs/spec/diagnostics/vectors.json`,
а reset SPEC/census, protocol crosswalk, coverage и registry согласованы.
Статус `DIAG-FLOW-01` и всего пакета не повышен; сценарные числа не изменились.
Post-update audit: 85 coverage rows / 83 Tier A; zero count mismatches,
duplicate IDs, invalid JSON/UTF-8 or trace-hash failures; 187/187 trace
references verified. Evidence gate remains FAIL: 18/83 have the minimum
reference-vector count and 0/83 are reviewed.

### Пакет 2: scheduler latch не приводит к foreground/parser — 2026-10-29

`DIAG-RX-02` повторяет reset-started запуск reference HEX до
`PC=0xFF002E2F`, подтверждает приём тех же восьми байтов в `F700..F707`, а
затем debugger меняет `IDATA[0x29]` с наблюдавшегося `0x38` на `0x39`, сохраняя
прочие биты. Байт-контекст reference HEX подтверждает, что `0x212D` — это
`JNB IDATA[0x29].0` self-loop (`30 48 FD`); Keil не зарегистрировал остановку
на нём за дополнительные 10 000 000 шагов. PC/latch не снимались непрерывно,
поэтому конечное `0x39` не исключает краткое потребление с повторной
публикацией. Source-derived foreground/parser addresses не сопоставлены с этим
BIN и по их no-hit выводы не делаются. Причина и классификация кадра остаются
неизвестными; `OQ-DIAG-001`, сценарные статусы и пакет не повышены. Обновлены
diagnostics/reset SPEC, protocol crosswalk, vector census, coverage и журнал.

Повторный `audit_phase1_coverage.ps1`: 85 строк coverage / 83 Tier A; 0
count mismatches, duplicate IDs, invalid JSON/UTF-8 или trace-hash failures;
189/189 файлов трасс проверены; 18/83 Tier A имеют минимум три reference-BIN
вектора, 0/83 reviewed. Evidence gate остаётся FAIL.

### Пакет 2: watchdog startup profile — 2026-10-29

Полный scan 22 pinned-source assembly files подтверждает пять прямых
`WDTREL` stores, одну запись `PRSC=0xD5` и 16 прямых пар `SETB WDT` /
`SETB SWDT`; прямых clear-инструкций watchdog не найдено. По C509-L manual
reset values — `PRSC=0xD5` и `WDTREL=0x00`; `WDTP=1` вместе с `WPSEL=0`
выбирает `fOSC/24`. С source `WDTREL=0x80`/`0xE2` выбирает `fOSC/384`, а
terminal `0x7F` — `fOSC/24`. Разделены аппаратный PE/SWD start с reset reload,
source early pair `0x80` (она запускает WDT, если он не был hardware-started,
и обслуживает уже активный WDT), и работающий watchdog на ветви `WDTS=1`,
доходящей до общей пары `0xE2`. Время при семейном номинале 16 MHz рассчитано по
manual, не измерено на ЭБУ. Неизвестны strap PE/SWD на фактической плате,
точное соответствие source sites reference BIN, максимальный естественный
интервал между обслуживаниями, отклонение фактической частоты экземпляра и watchdog margin. Обновлены
reset SPEC/resources/source census, OQ-RESET-004, межмодульная матрица и
PROGRESS. Сценарии не менялись; пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: bounded low-voltage watchdog-delay body — 2026-10-29

По pinned source для низковольтной ветви `0x41E9→0x4287` вычислена точная
стоимость участка двух `DJNZ`: `R3=105`, каждый цикл `R4` из нуля требует
256 декрементов, всего 26 985 инструкций × 2 машинных цикла = 53 970 машинных
циклов (20,23875 мс при семейном номинале 16 МГц). Это только тело задержки, а не весь
интервал между refresh: перед ним остаются нормализация, 512+64 суммирования и
одна конверсия ADC. `READ_ADC` получает `B=0`, поэтому пишет `ADCON1=0`
(`fOSC/4`); руководство C509-L ограничивает ADC тактом 2 МГц, что требует
`fOSC≤8 МГц`. Номинальный кварц 16 МГц подтверждён для всех Январь 7.2;
при этом номинале корректность этой ADC-конфигурации не подтверждена.
Обновлены reset SPEC/source census/resources,
OQ-RESET-004, source registry, межмодульная матрица и PROGRESS. Сценарии и
их статусы не менялись; package 2 остаётся `PARTIAL`.

### Пакет 2 addendum: полный условный интервал low-voltage watchdog — 2026-10-29

Для одной source-ветви `0x41E9→0x4287` теперь посчитан весь промежуток между
refresh, а не только тело `DJNZ`: `62,163+2N` машинных циклов C509, где `N≤6`
для допустимого `ADCON1=0` профиля конверсии, то есть не более 62,175 циклов.
Номинальное окно reload `WDTREL=0x80` при `PRSC=0xD5` равно 2,096,896
машинным циклам; эта конкретная ветвь занимает менее 2.97%. Граница условна:
ADC требует `fOSC≤8 МГц`, фактическая частота экземпляра и PE/SWD startup не установлены,
другие refresh-интервалы не ограничены, а BIN-соответствие исходной ветви и
стендовый запас не подтверждены. Это не измерение ECU и не закрывает watchdog
контракт целиком. Сценарии и статусы не менялись; пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: stack-window IDATA aliases — 2026-10-29

Complementary census over all 22 pinned assembly files checked 13,040
instruction rows and found no numeric direct-data operand in `0xC4..0xFF`.
The lone `EQU` constant in that interval (`RAM_CAPTURE_HI_ADDR=0xFE`) is loaded
into DPH to address XDATA, not IDATA. Combined with the existing 122-site
indirect-IDATA target classification, this closes the pinned-source question
of ordinary data aliases into the active stack window; the pre-runtime startup
clear remains the sole intentional traversal. It does not provide a reference-
BIN source map or a maximum stack-depth proof. Updated reset SPEC/resources,
source census, OQ-RESET-005 and PROGRESS. No emulator vector or scenario status
changed; package 2 remains `PARTIAL`.

### Пакет 2 addendum: watchdog cadence in reset-entry copy — 2026-10-29

Для reset-entry loop `code_EA02..code_EA20` определён интервал refresh при
копировании `CODE[0x0000..0xF3FF]` в нижнюю XDATA: 3,330 машинных циклов между
обычными страницами и максимум 3,339 циклов на переходе последней страницы к
повтору. По reset значениям `WDTREL=0x00`, `PRSC=0xD5` это менее 2.55% окна
131,056 циклов. Результат условен наличием этой ветви и соответствием source
image; он не доказывает присутствие внешнего устройства и не закрывает другие
интервалы. Обновлены reset SPEC/census/resources, OQ-RESET-004, cross-contract
matrix, source registry и PROGRESS. Векторы и сценарные статусы не менялись;
пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: короткие watchdog spin-циклы — 2026-10-29

Для повторных итераций четырёх feed-loop подтверждены интервалы от завершения
`SETB SWDT` до следующего: 6 циклов (`code_59C2`), 5 (`code_ACBE`), 5
(`code_ACCF`) и 4 (`code_42DA`). Это не оценивает ветвь выхода, ADC-содержащие
циклы или `ENG_STOP`. Обновлены reset SPEC/source census/resources,
OQ-RESET-004, cross-contract matrix, source registry и PROGRESS. Статусы и
число векторов не менялись; пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: watchdog reset → memory-copy gate — 2026-10-29

Добавлен `RESET-WDTS-GATE-01` на hash-pinned reference BIN в скрытом Keil
C509-L CLI. После debugger-forced `PC=0x4627` с `PE_SWD=1` произошёл
watchdog-reset; следующий reset-dispatch checkpoint — `PC=0xDF40`, `IP0=0x40`,
`DPTR=0x0007`, то есть обе signature-последовательности уже завершились.
Следующий breakpoint — `0xDF75`, а не `0xDF54/0xDF6A`; после дополнительных
10 000 шагов startup наблюдался с `IP0=0x34`. Добавлены hash-связанные INI,
Keil project/options и log; SPEC, source census, coverage, OQ и cross-contract
index отражают ограниченный результат. PC forcing не подтверждает естественный
вход в terminal loop, аппаратное время или OWD. Ни один сценарий не повышен;
coverage-векторы стали 6 для `SPEC-reset-002` и 8 для `SPEC-reset-004`;
пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: OWDS does not select the memory-copy gate — 2026-10-29

В `RESET-OWDS-IGNORE-01` Keil C509-L CLI reset-started run достиг `0xDF40` с
`IP0=0`, `DPTR=7`; после единственной debugger-записи `IP0=0x80` (только OWDS)
reference BIN дошёл до copy endpoint `0xDF6A`, `DPTR=0xF400`. В паре с
`RESET-WDTS-GATE-01` это подтверждает выбор `WDTS`, а не `OWDS`, только на
данном reference-BIN/simulator profile; реальный OWD не генерировался.
Добавлены hash-linked INI, log, проект/options и обновлены SPEC, source census,
coverage, OQ, registry и cross-contract index. Ни один сценарий не повышен;
coverage-векторы стали 7 для `SPEC-reset-002` и 9 для `SPEC-reset-004`;
пакет 2 остаётся `PARTIAL`.

### Пакет 2 vector: reset-started foreground checkpoint order — 2026-10-29

В скрытом Keil 5.38.0 CLI (`-j0 -d -tSimulator`, exit 0) без внешних сигналов
и без debugger-записей в состояние reference BIN естественно достиг первого
wait/release checkpoint `0x2130`; pending latch был установлен, а после
admission на `0x213E` уже очищен. На первом default no-crank проходе контрольные
точки пришли в порядке `0x213E → 0x219E → 0x21D6 → 0x42E3 → 0x4663`.
Диагностический `0x43C6` и message `0x45AF` anchors были вооружены, но в этом
проходе не сработали. Второй проход прослежен лишь до `0x21D6`. Новый
`TIMER1-09` содержит PC, Keil STATES, divider, hash-linked INI/log/project/options;
12 MHz — только project clock, STATES — приближённый счётчик. Это подтверждает
часть runtime stage order одного BIN/profile, но не все guards, все 11 source
stages, физическое время или worst-case/watchdog budget. Обновлены reset SPEC,
vectors, coverage, registry и cross-contract matrix. Статусы сценариев не
повышены; пакет 2 остаётся `PARTIAL`.

### Пакет 2 vector: paired synthetic ROM-ID CRC rejection — 2026-10-29

В Keil 5.38.0 C509-L simulator повторён reset-started read-watch маршрут с
fixture `01 23 45 67 89 AB CD E8`, отличающимся от принятого fixture только
последним байтом. Reference BIN достигает cleanup с `PSW.C=1` и сохраняет все
восемь принятых байт до решения caller; на стабильном dispatcher все восемь
байт очищены. Парный `RESET-ROMID-VALID-SYNTHETIC-01` даёт обратный результат
(`PSW.C=0`, байты сохранены). Это изолирует software CRC decision и caller
cleanup, но сигнал подан через SFR read-watch, не через физическую линию.
Обновлены ROM-ID SPEC, vectors, coverage, source census, OQ, registry и
cross-contract matrix. Tier-A статусы и сценарии не повышены; физический
DS2401/P9.3 контракт и пакет 2 остаются `PARTIAL`.

### Пакет 2 addendum: бюджет командного checksum-хвоста — 2026-10-29

Для pinned source/listing подсчитан фиксированный участок от `0x45F1` до
финального `SETB SWDT` в `0x462C`: 7 450 машинных циклов, включая обе суммы
`0xFD00..0xFEFF` и `0xF4D2..0xF511`, публикацию marker/checksum и reload `0x7F`.
После него no-refresh terminal loop имеет номинальные 1 008 циклов (378 мкс при
семейном номинале 16 МГц). `WDT-04` подтверждает конечное состояние только после
debugger-forced PC entry. Полный командный путь до join, предыдущий watchdog
возраст, физические часы и время reset остаются открыты. Обновлены MOD02 SPEC,
source census, OQ-RESET-004, registry и cross-contract matrix; векторы и статусы
не менялись, пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: watchdog-интервал после ожидания шагового механизма — 2026-10-29

Для source-ветви с активным шаговым механизмом дополнительно сведены
повторяемая шестициркловая петля `PSM==USSM`, выход из неё, публикация достигнутой
позиции и конечный `ENG_STOP`. После последнего refresh в `0x45E0` до
терминального refresh в `0x462C` получается 7 514 машинных циклов, 0,3583% окна
`WDTREL=0x80`; оценка не включает возможный ISR до `CLR EAL` и не покрывает
ветвь без ожидания шагового механизма. Обновлены MOD02 SPEC/source census,
OQ-RESET-004, registry и cross-contract matrix; векторы и сценарные статусы
не менялись, пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: reference-BIN ветвь ожидания шагового механизма — 2026-10-29

`WDT-06` на reset-started reference BIN при debugger seed `IDATA[0x2A]=0x40`,
`IDATA[0x2F]=0x02`, `IDATA[0x91]=0x20` и `PSM=0x99` достигает ожидания с
`USSM=0x9A`; после ручного выравнивания PSM до `0x9A` проходит общий хвост и
`ENG_STOP`. Coverage `SPEC-reset-004` увеличен с 9 до 10. Выявлено различие
значения `CODE[0x6082]`: `j7es_data_area.asm` из commit
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f` называет его максимальным
положением РХХ в шагах, default `0x7F` (127), тогда как reference HEX содержит
калибровочное `0x9A` (154). Физический ход и соответствие калибровки других
образов не определены. Строгая проверка JSON/UTF-8 и хешей после правок;
сценарии не повышены, пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: естественный session/reset-cause путь — 2026-10-29

`DIAG-FLOW-02` добавляет один reset-started reference-BIN/Keil вектор без
debugger-seed RAM/SFR: вход `0x81` доходит до наблюдаемого внутреннего пути и
даёт выход `83 F1 10 C1 6B 8F 3F` с аддитивной суммой `0x3F`; вход `0x11` в
активной сессии доходит до reset-dispatch с `IP0=0x40`, затем startup
возвращается к `0x212D` с `IP0=0x34`. Вторая последовательность SLOG сохранена,
но не интерпретирована. Обновлены MOD02 и MOD07 spec/census, cross-contract
matrix, coverage и open questions. `SPEC-reset-004` содержит 11 векторов,
диагностический набор — 25; счётчики ссылок добавлены для
`SPEC-diagnostics-001/004/005/006`. Сценарные статусы не изменялись: один
внутренний симуляторный маршрут не доказывает публичный протокол, timing на
проводе, close/reconnect, negative controls или физическое поведение watchdog.
Пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: сведение Timer-1 reload — 2026-10-29

В нормативный MOD02 контракт перенесён ранее отдельно зафиксированный
source/manual crosswalk: `TMOD=0x15`, `PRSC=0xD5`, startup load `0xFACB`
(1 333 timer counts), residual-preserving reload при `TH1=0` и forced
`0xFBCA` base при `TH1!=0` (1 078 counts). `TIMER1-CADENCE-01` содержит
reset-started подтверждение low-byte branch/20-hit latch и forced
`0x0120→0xFBCC` checkpoint, согласованный с базой после двух increments.
Обновлены `SPEC-reset-005`, `SOURCE-CENSUS.md`, OQ-RESET-007 и
`source-contract-registry.md`; сквозная матрица уже содержала те же результаты.
Статусы сценариев и контрактов не повышены: частота платы, полный wall-time,
coalescing под нагрузкой и deadline/watchdog margin остаются открытыми.

### Пакет 2 addendum: машинный RAM-symbol cross-reference — 2026-10-29

Добавлен `tools/spec-extract/source_xref.py` и внесён в README инструментов.
Он индексирует все 22 ASM-файла закреплённого дерева и карту RAM, сохраняет
SHA-256 входов и создаёт `_generated/source-xref.json`: 16 547 распознанных
строк с мнемониками, 565 строк macro-блоков и 121 RAM-символ со ссылками.
Индекс показывает межфайловую поверхность `RAM_22`, `RAM_29`, `RAM_2F` и
`RAM_78`; он явно маркирован как эвристический и не заменяет CFG, macro
expansion или доказательство достижимости. `SOURCE-CENSUS.md` и
`OQ-RESET-008` обновлены: владельцы ещё не сведены в полный graph, сценарные
статусы не менялись, пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: scoped reset и Timer-1 ветви — 2026-10-30

Добавлена проверяемая разметка `CFG branch scope`; проверка полноты теперь
отдельно показывает покрытые, scoped и ещё не назначенные ветви. В reset-root
`MOD00_FNDF24` подтверждены 8 из 737 ветвей; в Timer-1 `MOD00_FN061D` — ещё
1 из 67 по reset-started Keil-вектору `0x07BC -> 0x07C1` (`ACC=0x80`,
`D:0xF0=0x01`). Всего 9/804 ветвей назначены и покрыты, 795 остаются
неразмеченными. Снижение количества записей ошибок чекера вызвано агрегацией
этих оставшихся ветвей, а не их закрытием. `SPEC-reset-003` и `SPEC-reset-005`
сохраняют `draft`; пакет 2 остаётся `PARTIAL`. Сценарии не повышались; после
закрытия пакета отдельно сверить все `PARTIAL` по их буквальным критериям.

### Пакет 2 addendum: reset one-wire watchdog bound — 2026-10-30

Для reset-старта `RESET_0` сохраняет `EAL=0` через `NO_OLT`, ROM-ID и раннюю
общую инициализацию, поэтому в source-bounds нет ISR-вставок. На ветви
`CODE[0x5F03].6=0` конечные счётчики `TestDS2401`, sender и восемь byte reads
ограничивают Dallas-ID feed gap величиной 18 776 циклов; CRC cleanup добавляет
до 72 циклов до reset-dispatch refresh. Альтернативная CODE-ID ветвь ограничена
164 циклами. От WDTREL=80 refresh в `0x18F6` до общего E2 refresh в `0x1978`
консервативная граница — 54 102 цикла, включая обе фиксированные задержки
`DELAY`. Это сужает reset-entry timing, но не закрывает watchdog margin,
другие feed/exit paths, fitted DS2401, фактический clock или source-to-BIN
provenance. Обновлены reset SPEC/source census, OQ, resources и source
registry. Сценарии не менялись; пакет 2 остаётся `PARTIAL`; после его
завершения всё ещё требуется отдельный буквальный аудит каждого `PARTIAL`
сценария.

### Пакет 2 addendum: cross-context byte `IDATA[0x26]` — 2026-10-30

Прямой bit-xref и source-census сведены в per-bit матрицу для всех 36
именованных ссылок в `RAM_26`: EX6/capture, foreground recovery, NB/WB lambda
и UART/HSP. Это уменьшает незакрытый статический ownership слой, но не закрывает
профильные aliases, естественную достижимость, межконтекстную атомарность,
полный lifetime-граф или соответствие pinned source контрольному BIN.
Статусы сценариев не менялись; пакет 2 остаётся `PARTIAL`. После его закрытия
по-прежнему нужен отдельный буквальный аудит всех сценариев `PARTIAL`.

### Пакет 2 addendum: RAM_27 cross-context ownership — 2026-10-30

Source-census связывает 38 прямых bit-операндов `IDATA[0x27]` с их
производителями и потребителями в IEX6, Timer-1, foreground, launch-angle и
DIAG_SSM путях. Эти source-side роли уточнены, но не закрывают общие lifetimes,
естественную достижимость, совместимость профилей или контрольный BIN. Статусы
сценариев не изменялись; package 2 остаётся `PARTIAL`.

### Пакет 2 addendum: cross-context `IDATA[0x28]` — 2026-10-30

Статический source-census классифицирует 59 direct bit-операндов `RAM_28`:
event handoff EX6/IE0, shared ADC retry, IE0-to-caller retry, fan hysteresis,
RPM threshold и HIP9011 profile gate. Это уточняет source ownership, но не
закрывает race semantics, естественную достижимость, аппаратную привязку или
source-to-BIN происхождение. Сценарии не повышены; пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: `RAM_2A` start/operating flags — 2026-10-30

В reset source-census сведены 66 direct bit references к `IDATA[0x2A]`:
start threshold/full exit, startup-fuel selector, capture-event propagation,
fuel-mode selection и operating-state gate. Статические роли не доказывают
естественный порядок перехода старт→работа или общую активность всех путей.
Сценарии не изменились; пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: `RAM_2B` operating and adaptation bits — 2026-10-30

Сведены 87 прямых bit-операндов `IDATA[0x2B]`: stop/recovery, throttle-mode,
fuel-cut, ignition correction, NB/WB adaptation, knock, purge и learning gates.
Source-census разводит их по владельцам, сохраняя открытыми aliases, profile
selection, natural transition order, shared lifetimes и BIN provenance.
Статусы сценариев не менялись; пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: `IDATA[0x2C]` mode, knock and lambda state — 2026-10-30

Сведены 43 direct bit-операнда `RAM_2C`: stationary-GBC/film decision,
снимки `RAM_2B.1/.5`, start/operating-transition gate, knock indication,
narrowband transition phase и общий NB/WB comparison/polarity state. В
crosswalk отдельно оговорены профили, неатомарность snapshots и отсутствие
доказательства одновременной активности NB/WB. Direct ownership уточнён, но
aliases, natural caller order, feature selection, race semantics, физические
масштабы и BIN provenance остаются открыты; package 2 не закрыт, сценарии не
повышены.

### Пакет 2 addendum: смешанный `IDATA[0x25]` — 2026-10-30

Сведены 35 named-bit и четыре whole-byte доступа `RAM_25`: шумовая диагностика
детонационного канала с ограничением деградированного УОЗ, вклад нарушения
межсобытийного интервала ДПКВ в startup state, диагностика нагревателя ДК,
два lambda-control timeout/status, диагностика ДСА и writer-only qualification
state ХХ. Зафиксировано, что `CODE[0x60DD]` маскирует как live byte, так и публикацию
в `XDATA[0xF4CD]`. Значение маски, physical wiring, aliases, natural event
frequency и BIN provenance остаются открыты; статусы сценариев не менялись,
пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: `IDATA[0x2D]` motion and A/C state — 2026-10-30

Сведены 21 named-bit и один whole-byte operand `RAM_2D`: `.5` — гистерезис
движения по верхнему `CODE[0x60F1]` и нижнему `CODE[0x60F0]` порогам, `.6` —
A/C-компенсация ХХ/перехода, `.7` — тепловое состояние A/C-вентилятора с mirror
в `XDATA[0xF9A8].7`. Установлено, что startup `AND #0x1F` сбрасывает только
старшие три бита и сохраняет `.0..4`, для которых direct bit-owner не найден.
Физические входы/выходы, единицы и aliases остаются открыты; статусы сценариев
не менялись, пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: смешанное выходное состояние `IDATA[0x2E]` — 2026-10-30

Сведены 29 named-bit и один whole-byte operand `RAM_2E`: `.0` совмещает состояние
лампы CE и диагностическую пробу; `.1..3` выбирают ветви принудительного
управления вентилятора, A/C и бензонасоса под `RAM_79`; `.4..7` соответствуют
четырём P4 probe selectors. Whole-byte проверка `& 0xF0` не допускает следующий
тест при активном старшем флаге. Не установлены естественная достижимость
команд, семантика результата readback, физические цепи и полярности; сценарии
не повышались, пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: накопитель выборок Timer-1 / снимок EX6 — 2026-10-30

Сведены режимные записи `RAM_30/31/56`, счётчик `RAM_32`, перенос в
`RAM_34/35/7F` и `RAM_33` и последующие MDU-потребители IE0/DAD. Ветви
`Options.0` различаются: 24-битная сумма сырых ADC байтов против
таблично-преобразованной 16-битной суммы с пропуском commit при carry. `EAL` и
приоритеты дают согласованный source-side снимок относительно Timer 1, но
естественная частота handoff, переполнение счётчика, coalescing событий и
соответствие BIN не закрыты. Сценарии не повышались; пакет 2 остаётся `PARTIAL`.

### Пакет 2 addendum: маска runtime-переопределений IDATA[0x7A] — 2026-10-30

Сведены 46 прямых ссылок: 27 чтений, 16 read-modify-write и три записи всего
байта. Для восьми битов перечислены парные сервисные процедуры, передаваемая
ячейка и обычные точки-потребители. Разведены два разных объекта с числом
0x7A: прямой байт IDATA[0x7A] и бит RAM_2F.2 UART-парсера. Отдельные локальные
переопределения относятся к лямбда-коррекции, фазовому байту, углу, коррекции
впрыска, целевому положению РХХ, базовой цели ХХ и окну selector 4.

Это source crosswalk; масштабы payload, полный lifetime граф, естественная
достижимость сервисных ветвей, аппаратное значение и привязка к reference BIN
не закрыты. Сценарии не повышались, пакет 2 остаётся PARTIAL.

### Пакет 2 addendum: общий коррекционный накопитель IDATA[0x6E] — 2026-10-30

Сведены все 18 прямых чтений/записей в основном, NB- и WB-модулях. Уточнено,
что ограничение ±0x50 принадлежит только температурному шагу NB-автомата:
отдельный writer выбранной ячейки прибавляет old-minus-new разность по модулю
256 без локального clamp. Последующий расчёт коэффициента впрыска ограничивает
свой публикуемый результат до 0x0F/0xF0, но это не доказывает диапазон самого
накопителя. Открыты совместная достижимость/порядок NB и WB, cadence и
reference-BIN соответствие; сценарии не менялись, пакет 2 остаётся PARTIAL.

### Пакет 2 addendum: полное локальное покрытие ветвей Timer 1 — 2026-10-30

Сведены результаты семи адресных областей `MOD00_FN061D`: 134 measured
instruction-level сценария покрывают taken и fall-through для каждой из 67
условных инструкций. Два taken-вектора ADC busy-wait self-loop хранятся отдельно
от 14 остальных ADC-ветвей; оба получены после запуска конверсии и проверены
по PC/`ADCON0`, а не записью read-only флага busy. Перепроверка
`spec-completeness.json` показывает для этой функции 67/67 scoped и покрытых
branch edges, 133/133 conditional successors и ноль неразмеченных дуг.
Это закрывает структурное назначение и локальную проверку переходов данного
обработчика, но не полные stateful-алгоритмы, естественную достижимость,
тайминги платы или владельцев общего состояния; `SPEC-reset-005` и sibling
контракты остаются `draft`, пакет 2 — `PARTIAL`. Сценарии не повышались.

### Пакет 2 addendum: счётчики sampled-input `IDATA[0xC0..0xC2]` — 2026-10-30

По source census сведены initialization, Timer-1 writer и foreground
consumer/clearer трёх байтов. Каждый sample-event увеличивает все три отдельных
счётчика modulo 256 без переноса; foreground выбирает и обнуляет один byte
через `XCH`, передавая прежнее значение в `XDATA[0xF8AE]`. Путь выбора связан
с приростом `XDATA[0xF8AD]` и сравнениями с делённым `CODE[0x5F63]` и прямыми
байтами `IDATA[0]/[1]`. Не смешаны последние с текущими R0/R1 без доказательства
регистрового банка. Source owner graph закрыт только для этих ссылок; caller
cadence, ISR/foreground coactivity, физический вход и source/BIN provenance
остаются открыты. OQ-RESET-008 сужен, сценарии не повышались, пакет 2 остаётся
`PARTIAL`.

### Пакет 2 addendum: reset-started Timer-1 interval series — 2026-10-30

Добавлен и hash-linked вектор `TIMER1-11-natural-release-state-series`: одна
непрерывная Keil C509-L симуляция без debugger-seeded RAM/SFR фиксирует 20
естественных входов Timer 1 и checkpoint публикации release. Все 21 ожидаемых
PC совпали; делитель прошёл `0x14..0x01`, latch установлен на двадцатом
обслуживании. Между соседними входами получено 18 интервалов по 1343 и один
по 1342 приблизительных `STATES`; project clock задан как 16 MHz, но значение
не переводится в wall-time. Уточнены reset SPEC, source census и OQ-RESET-007.
Физический период/кварц, coalescing под нагрузкой, worst-case прохода и
watchdog/deadline margin остаются открытыми; сценарии не повышены, пакет 2
остаётся `PARTIAL`.

### Пакет 3 addendum: прямые потребители температурного состояния — 2026-10-30

Hash-pinned `source-xref.json` даёт 39 прямых ссылок на `TWAT=IDATA[0x49]`:
35 чтений и 4 записи в пяти ASM-файлах. Счёт по файлам добавлен в sensor
source census и границы результата отражены в нормативном `SPEC-sensors-004`.
Это не число уникальных consumer-функций: естественная достижимость, cadence,
downstream effect, computed/generic чтение `F9C8` и физический вход остаются
неразрешёнными. `OQ-SENS-005` и пакет 3 остаются `PARTIAL`; сценарии не повышены.

### Пакет 2 addendum: разметка source-flow для reset-root — 2026-10-30

Добавлен машинно проверяемый partition для всех 737 условных PC
`MOD00_FNDF24`: 714 сгруппированы по 16 source-line участкам основного
reset/main-cycle кода, 10 — по generated RAM-capture guards, 3 — по
HIP9011 ADC polling, 10 — по reset/OLT/Dallas-ID коду. JSON сохраняет точные
PC и CFG-дуги; report явно помечен как навигационная классификация, а не
семантика. Это делает следующий контрактный проход конечным по областям, но
729 branch points остаются без отдельного семантического sub-spec-item.
Статусы сценариев неизменны, пакет 2 остаётся `PARTIAL`; аудит всех
`PARTIAL` откладывается до фактического закрытия пакета.

### Пакет 2 addendum: compare setup и первый foreground admission — 2026-10-30

`SPEC-reset-018` добавляет source-derived контракт выбора compare-профиля
(`CODE[0x5F00].0`) и допуска первого foreground-прохода по
`IDATA[0x29].0`. Все четыре локальных successor двух branch sites измерены
Keil CLI. Две reset-started трассы без debugger state writes подтверждают
default ветвь через `0x20FC` и проход к `0x2130`; естественный default-профиль
уже имеет установленный pending latch, поэтому цикл ожидания с нулевым latch
не наблюдался. Связанный `TIMER1-09` фиксирует его очистку на `0x213E` и
порядок первого прохода до `0x4663`, но снимает только PC, Keil STATES, latch
и divider — не выходы стадий или физическое время. Четыре semantic scopes
охватывают 48/737 reset-root branch sites; 689 остаются без отдельного
контракта. Coverage: 292 строки, 2 locked, 28 с минимумом в три reference
vectors, 681/681 trace hashes valid; extraction tests: 44 PASS. `OQ-RESET-009`
и completeness gate остаются открыты (`2,427` findings, `195/198` функций без
module-semantic linkage); сценарные статусы не менялись, пакет 2 остаётся
`PARTIAL`.

### Пакет 2 tooling addendum: актуальность coverage notes — 2026-10-30

`coverage_gen.py` теперь отличает пустой автоматически сгенерированный каркас
от заполненного semantic contract. Если legacy note говорит, что контракт не
внесён, но в SPEC есть непустой блок contract, генератор заменяет только это
примечание; остальные legacy notes сохраняются. Добавлены два unit-теста для
пустого и заполненного блока. Пересборка показывает 263 SPEC items;
`SPEC-reset-017/018` больше не обозначены пустыми, хотя остаются `draft`.
Всего 46 extraction tests проходят, 292 coverage rows согласованы, все 681/681
trace hashes проверены. Evidence gate и package 2 остаются `PARTIAL`, сценарии
не повышались.

### Пакет 2 addendum: ранний reset-пролог — 2026-10-30

Добавлен Tier-A `SPEC-reset-019` для `0x18E4..0x1C15`: reset-status split,
первичная инициализация, точные диапазоны очистки IDATA, retained-marker и
checksum gate, очистка XDATA, начальная публикация knock-параметров и условная
инициализация HIP9011. Алгоритмы вызванных процедур и электрическая привязка
выводов оставлены отдельными открытыми контрактами. Генератор branch-проб
научился seed-ить `DJNZ Rn` для reset-bank; добавлены регрессионные проверки
для R0/R2. Keil CLI измерил 34/34 локальных successor PC без несовпадений.
Эти пробы не являются reset-started сценариями. Вместе пять scopes покрывают
63 из 737 уникальных reset-root sites (две точки 019 уже входят в 003), 674
остаются вне семантических scopes. После регенерации: 293 coverage rows,
29 Tier-A items с минимум тремя reference-векторами, 749/749 trace hashes
проверены; структурных ошибок нет. Все 47 extraction tests проходят.
Completeness gate остаётся FAIL: 2,428 findings, 195/198 функций без
module-semantic linkage. Общий сценарный реестр не изменён (122: 13 PASS,
43 PARTIAL, 51 OPEN, 15 other); пакет 2 всё ещё `PARTIAL`, поэтому проверка
всех PARTIAL-сценариев остаётся отложенной до его завершения.

### Пакет 2 addendum: natural reset-state checkpoint — 2026-10-30

Добавлены baseline и asserted Keil-векторы от RESET до общего continuation
`0xFF001C3D` после условной ветви HIP9011. Без debugger writes измерен профиль
по умолчанию; все 17 ожидаемых PC/IDATA/XDATA значений и отдельные 15
PC/SFR-assertions совпали, включая sentinel-поля сброса и stack/watchdog/
serial state. Дополнительная reset-started пара сверяет PC и `IEN0/IEN1/WDTREL`
(`0x10/0x40/0xE2`) в той же контрольной точке. Вместе с проверкой knock-пары
пакет 019 теперь содержит семь reset-started записей на двух контрольных
точках и 41 вектор всего
(34 локальных branch outcomes).
Аудит: 293 coverage rows, 2/293 locked, 29/293 с минимум тремя reference-
векторами, 763/763 trace hashes; структурных ошибок нет, evidence gate — FAIL.
Completeness остаётся 2,428 findings / 195 из 198 функций без semantic link.
47 extraction tests проходят. Оценка остаётся без изменений: пакет 2 PARTIAL,
scenario ledger не менялся, аудит 43 PARTIAL сценариев ждёт закрытия пакета.

### Пакет 2 addendum: согласование порядка foreground-регионов — 2026-10-30

В `SPEC-reset-005` coarse-таблица mainline раскрыта в упорядоченный список
branch-bearing регионов: расчёт наполнения, фаза/ХХ, отсечка и purge,
впрыск/зажигание, вспомогательные выходы, скорость/обучение, diagnostics и
terminal reset. Отдельно отмечены все восемь RAM-capture source-flow областей
(десять условных точек), startup HIP9011 poll и reset/device ветвь. Детальный
crosswalk согласован с generated partition: 737/737 reset-root branch PCs
назначены ровно одному региону и совпадают с pinned reference BIN по
инструкциям. Это закрывает структурный порядок адресных областей, но не
семантику всех стадий, естественную достижимость условий или выходные значения.
Reset-root semantic scope остаётся 63/737 (674 вне scope); все 67 Timer-1
branch blocks имеют локальные измеренные successor-векторы в отдельных
subcontracts. Сценарный реестр не менялся; package 2 остаётся `PARTIAL` и
аудит всех `PARTIAL` сценариев не запускается до закрытия пакета.

### Уточнение reset-and-startup: обе checksum-writer ветви — 2026-10-30

`RESET-CHECKSUM-POWER-01` уже измеряет публикацию `0x8001` в первом writer;
новый `RESET-CHECKSUM-CMD-NATURAL-01` добавляет независимый reset-started
маршрут ко второму writer и публикацию `0x82FE`. Поэтому оставшийся пункт
пакета означает неизвестные физический shutdown/power-fail trigger, тайминг и
смысл/сохранность retained data, а не отсутствие естественной simulator
достижимости этих двух внутренних ветвей. Это не меняет статус пакета
`PARTIAL` и не разрешает аудит сценариев до его закрытия.

### Пакет 2 addendum: автоматическое различение byte/bit адресов — 2026-10-30

`source_xref.py` теперь автоматически сводит в `_generated/source-bit-xref.md`
числовые совпадения между именованными прямыми byte-операндами и bit-address
операндами RAM. Перегенерация закреплённого набора (22 ASM-файла, 16 819
инструкций, 121 RAM-символ) выявила 101 совпавшее число; например, прямой
`IDATA[0x51]` (`RAM_51`) и bit-address `0x51` (`RAM_2A.1`) указывают на разные
storage. Добавлены два регрессионных unit-теста, полный extractor suite даёт
49 PASS. Это устраняет нотационную неоднозначность, но не закрывает computed
или indirect aliases. Сценарные статусы не менялись; package 2 остаётся
`PARTIAL`.

### Пакет 2 addendum: обычный UART request/response lockout — 2026-10-30

Source crosswalk связывает lifecycle обычного кадра с UART0 TX и re-arm:
приёмник отключается до foreground-разбора завершённого кадра; обычный
`START_RPL` очищает frame/queue gates и поднимает `TI0`, не включая `REN0`;
повторный обычный приём допускается после того, как TX выставит completion и
Timer 1 пройдёт delay `0x14`. Это source-level исключение второго обычного
request во время обычного TX при сохранении штатных mode/state gates. Оно не
распространяется на HSP-публикацию, cleanup и переходы режима, для которых
совместная достижимость ещё открыта. Ни один сценарий не повышен; package 2
остаётся `PARTIAL`.

### Пакет 2 addendum: CT1 timeout и RX после timeout — 2026-11-01

Сверены и выправлены reset-started CT1-векторы: из редкой трассы `04` убраны
`IEN3/S0CON`, которых её INI не запрашивал. Новые `DIAG-INTERBYTE-06..09`
фиксируют extended gap, alternate EVAL/checkpoint stream, edge-повтор после
timeout и coarse replay. Детальные command streams наблюдают локальный `0x28`
timeout и удержание второго byte в pending состоянии при `REN0=0`; вариант с
другой плотностью запросов при сравнимом Keil `T` оставляет RX включённым и
принимает второй byte. Replay старого coarse stream совпал в 72/72 EVAL-парах.
Следовательно, локальная реакция наблюдаема, но не переносится между
раскладами наблюдения; Keil `T` не калибрует физическое время. Обновлены
diagnostic/reset SPEC, source census, `OQ-DIAG-007` и ресурсная матрица. Unit
suite `spec-extract`: 196/196 PASS; 30 связанных trace-артефактов проверены по
SHA-256; coverage generator перечислил 307 SPEC items. Completeness gate
остаётся FAIL с 53 findings, общий реестр не менялся (122: 13 PASS, 43
PARTIAL, 51 OPEN, 15 other); пакет 2 остаётся `PARTIAL`, аудит всех PARTIAL
сценариев ожидает его выхода.

### Пакет 2 tooling addendum: ограниченная reset-started stack probe — 2026-11-01

Исправлен `emu.py`: заданный `run_cycles` теперь действительно ограничивает
Keil `G` через `twatch()` и `_break_`, вместо неограниченного запуска при
отсутствии breakpoint. `test_emu.py` — 16/16 PASS; полный extractor suite —
197/197 PASS. Reset-started пробы без debugger RAM/SFR/port/analog writes
зафиксировали endpoint на 10M states (`PC=0xFF00ADBD`, `SP=0xC5`,
`DPTR=0xF80A`) и на 50M (`PC=0xFF002E2F`, `SP=0xC3`, `DPTR=0xF804`). Второй
endpoint повторён с совпадением всех 20 captured fields; `0xC04D` не достигнут
до обоих caps. Это один default-input профиль, не runtime stack high-water и
не доказательство глобальной недостижимости. В `audit_phase1_coverage.ps1`
добавлены безопасная обработка отсутствующего поля `source` и проверка
repository-relative trace paths. Проверка нашла 4 627/4 629 совпадающих trace
хешей; две существующие ссылки `RESET-TRT-BUFFER-CLEAR-DPSEL7-01` не совпадают
с текущими внешними INI/log. Coverage: 307 SPEC items, ноль count mismatches;
completeness gate: 53 findings. Обновлены reset SPEC, source census,
`OQ-RESET-005`, vectors и coverage. `SPEC-reset-007` остаётся draft, статусы
сценариев не менялись, пакет 2 остаётся `PARTIAL`; аудит всех PARTIAL сценариев
по-прежнему ждёт его выхода.

### Пакет 2 addendum: reset power-qualification counters — 2026-11-01

The companion measured vector `RESET-POWER-QUAL-NATURAL-50M-CAP-01` samples the
same 50-million-state reset-started default-input run at `PC=0xFF002E2F`, with
`XDATA[0xF804]=0x24`, `XDATA[0xF87C]=0x04`, and `IDATA[0x64]=0x58`. The source/BIN
crosswalk maps this PC to the delay loop at `code_4287`; source inspection shows
the low-ADC branch increments F804 and advances F87C after each `0x32`-sample
batch. The captured counters are consistent with repeated power qualification
and explain why this simulator-default input does not exercise later
foreground/stack paths. They do not establish real battery voltage, board
threshold, wall-time, or hardware behavior. The vector is recorded in
`docs/spec/reset-and-startup/vectors.json`; no scenario status is promoted.

Regression verification for this update: the full extractor suite passes
197/197; `coverage_gen.py` emits 307 SPEC items; the completeness guard remains
at 53 findings. The independent coverage audit reports 330 rows, 53 Tier-A
contracts locked, zero vector-count mismatches and duplicate IDs, and 4,629 of
4,631 external trace files hash-verified. The two remaining hash mismatches are
the pre-existing DPSEL7-01 INI/log references; their historical hashes were not
rewritten. Scenario statuses remain 122 total (13 PASS, 43 PARTIAL, 51 OPEN,
15 other), and package 2 remains `PARTIAL`.

### Пакет 2 addendum: reset-started Timer-1 latch with analog VTREG — 2026-11-01

The coverage-vector generator now distinguishes reset-started profiles with
explicit simulator `AIN0..AIN7` input from the default-input case; a regression
test prevents an analog-stimulated run from being mislabeled. With Keil VTREG
`AIN0=5.0 V`, the reset-started reference BIN reaches `PC=0x2130` before the
normal `CLR bit 0x48` after 23,735,788 states. `IDATA[0x29]=0x01`,
`IDATA[0x46]=0x0B`, `SP=0xC3`; two runs matched all 19 fields and the full log
hash. Repeated 50M and 500M endpoints return to the `0x212D` latch wait with the
bit clear; the 500M profile does not reach the monitored `0xC04D` stack
candidate. These selected analog-simulator observations establish neither a
physical input mapping nor a complete runtime stack bound. No scenario status
was promoted.

Verification: full extractor suite 197/197 PASS; coverage generation 307 SPEC
items; independent audit 330 rows, 53 Tier-A locked, zero vector-count
mismatches and duplicate IDs; trace hashes 4,635/4,637 (two historical
DPSEL7-01 INI/log mismatches remain); completeness guard 53 findings. Scenario
ledger and phase/package estimates are unchanged.

### Пакет 2 addendum: forced CT1 crossing in the `SEND_RPL` read window — 2026-11-01

A reset-started Keil reference-BIN vector synchronizes a simulator `SIGNAL` to
`PC=0xD1E6`, after the first `IDATA[0x78]` comparison and before the second
read. With the candidate frame at count `0x32`, the forced pending CT1 enters
vector `0x00DB`, increments the count at `0x00DD` to `0x33`, and returns to the
foreground branch at `0xD1F7`; the no-pending `0x32` control reaches `0xD1EF`.
This confirms the instruction-order effect in one explicitly forced simulator
profile and complements the source-derived interleaving. It does not establish
natural CT1 phase/admission, collision frequency, UART wall-time, or hardware
behavior. The probe, measured checkpoints, reset SPEC, source census, and open
question record the evidence. Scenario statuses remain unchanged, package 2
remains `PARTIAL`, and the requested audit of all `PARTIAL` scenarios stays
deferred until package exit.

### Пакет 2 addendum: HSP producer configuration gate — 2026-11-01

The byte-matched ASEM/BIN branch crosswalk resolves the `Hardware.5` test at
`PC=0x0293`; both its taken and fall-through paths reach `0x02B1`, then the
`HSP_SEND_MSG` macro at `0x02C4`. The macro's separate modulo-3, request-bit,
and delta-threshold gates are at `0x02CB`, `0x02E7`, and `0x02EB..0x02F0`.
Thus the pinned image's `Hardware.5=0` does not by itself exclude the
`IDATA[0x51]` producer or queue replacement. This corrects a possible false
exclusion from the fixed configuration byte, but does not establish that the
complete producer gate is naturally reached in the pinned reference-BIN
profile or during UART0 transmission. The generated branch crosswalk is
[`iex6-source-branch-crosswalk.md`](spec/_generated/iex6-source-branch-crosswalk.md).
No scenario status changes; package 2 remains `PARTIAL`.

### Пакет 2 addendum: HSP interframe simulator-budget accounting — 2026-11-01

The three reset-started HSP harnesses request three `T 10000000` observation
runs after the session-open frame, with breakpoints at `0xFF00CC84`,
`0xFF00CD0F`, and `0xFF0045BF`, followed by a separate `T 100000` before the
selector-candidate frame. The sum of command arguments is a 30,100,000-step
simulator budget, not a measured `STATES` delta: any observation run may stop
early on a breakpoint. The diagnostics SPEC and vectors now distinguish the
requested budgets from elapsed simulator states and explicitly prohibit using
this harness pacing as protocol minimum timing, ECU wall-time, or baud evidence.
No scenario status changes; package 2 remains `PARTIAL`.

### Пакет 2 addendum: fail-closed static stack model — 2026-11-01

`stack_audit.py` теперь помечает CFG неполным при отсутствующем декодированном
адресе инструкции или неразрешённой цели хвостового перехода. Кандидат суммы по
уровням приоритетов становится полным только при полном наборе CFG-корней,
наличии литеральных записей `SP=0xC3` и хотя бы одной такой записи в reset-root.
Добавлены регрессионные тесты на missing instruction, unknown tail-call,
произвольную запись SP и SP-запись вне reset-root. Повторные аудиты обоих
закреплённых образов: 198/198 функций полны, unresolved instruction/tail-call
нет, три записи SP равны `0xC3`; обе CFG-модели по-прежнему дают 51 из 60 байт
(9 байт арифметического остатка). Сравнение подтверждает равные stack peaks у
197 общих функций и 20 корней; несовпадающая точка входа EX1 (`0xBA42` против
`0x0013`) явно сохранена. Это подтверждает только закрытость статической модели
для данных образов, не runtime high-water, естественное вложение ISR или
безопасность платы. Полный extractor suite: 212/212 PASS; coverage generator:
307 items; completeness guard остаётся на 53 findings. Пакет 2 `PARTIAL`,
сценарии не повышены, оценка этапа 1 не менялась.

### Пакет 2 addendum: closure Tier-A reset contracts — 2026-11-01

По pinned source/reference-BIN закрыт программный фасет `OQ-RESET-003`:
контракт описывает marker/sentinel, обе checksum публикации, startup recovery,
суммируемые диапазоны и полный прямой fan-out status bit `0x16`. Векторы
разделяют checksum match/mismatch и два reset-started writer routes; normalizer
проверен для восьми управляемых ячеек, поэтому более широкая естественная
поверхностная история не заявляется. Отрицательные/повторные команды вынесены
в `OQ-DIAG-001/002/004`, а power-loss, physical timing и board pairing — в
`OQ-RESET-017`. Tier-A software-фасет `OQ-RESET-004` также закрыт: SPEC и
source census crosswalk все пять `WDTREL` stores, 16 `WDT/SWDT` pairs, gates,
петли и terminal exits; оставшийся предел времени ADC/retry классифицирован
как non-blocking Tier B `OQ-RESET-015`, а clock/board риск — Tier C `017`.
Статусы сценариев не повышены. `OQ-RESET-005` закрыт только по статической
Tier-A границе стека и адресной изоляции RAM; lifecycle остальных shared-state
ячеек остаётся Tier A в `OQ-RESET-008`. В пакете 2 остаются три Tier-A
blockers: `OQ-RESET-007/008/009`; после их закрытия обязателен аудит всех
`PARTIAL`. `OQ-LINK-001` — основной H2 gate этапа 1: требуется 198/198 до
выхода, он не отложен на следующие этапы.
