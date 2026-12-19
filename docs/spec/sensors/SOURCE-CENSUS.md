# Source census вызовов общего ADC-helper — MOD03

Это индекс для проверки полноты документации по закреплённой версии исходников.
Он не является поведением OpenJ7, не доказывает достижимость вызывающего пути
в reference BIN и не заменяет эмуляторные векторы. Номера строк относятся к
прикреплённой версии `j7esa-v0.4.9-git` и нужны только для повторной сверки.

Лексический поиск `LCALL READ_ADC` во всех `source/*.asm` нашёл 20 инструкций
в двух файлах. Здесь перечислены все совпадения и очевидный call-local маршрут;
текущая конфигурация и полный CFG могут исключать часть маршрутов.
Отдельно проверены прямые обращения к SFR АЦП и макрос захвата детонации;
они не входят в эти 20 вызовов.

| Source location | Selector passed in `B` | Caller / effect visible around call | Contract |
|---|---:|---|---|
| `j7es.asm:5380` | `0x04` | Reset sample → `F80B` → table conversion → coolant-state seed | `SPEC-sensors-003` |
| `j7es.asm:5475` | `0x01` | Reset sample compared with throttle baseline; scaled/capped throttle state | `SPEC-sensors-010` |
| `j7es.asm:5512` | `0x00` | Reset sample → raw supply byte and filtered/normalized voltage path | `SPEC-sensors-011` |
| `j7es.asm:5600` | `0x03` | Optional reset seed; only raw codes `0x28..0x3B` initialize the diagnostic state | `SPEC-sensors-012` |
| `j7es.asm:5883` | `0x03` or `0x05` | Configuration-selected pressure candidate → `F80C` and range monitor | `SPEC-sensors-005` |
| `j7es.asm:6565` | `0x04` | Cyclic acquisition → `F80B` and selector-4 sum | `SPEC-sensors-002` |
| `j7es.asm:6571` | `0x08` | Cyclic acquisition → `F80E` and selector-8 sum | `SPEC-sensors-002` |
| `j7es.asm:6577` | `0x00` | Cyclic acquisition → `F80D`; power-state comparison and voltage filter | `SPEC-sensors-002`, `011` |
| `j7es.asm:6788` | `0x01` | Cyclic acquisition → `F8A9`, sum and window extrema | `SPEC-sensors-002`, `010` |
| `j7es.asm:7304` | `0x03` | Gated diagnostic monitor updates `F9B1`, `F9B3..F9B5`, and selected `F9C2` bits | `SPEC-sensors-012` |
| `j7es.asm:7357–7367` | `CODE[0x5F00].5`, selector `0x59` | If gate set: `ADC8` indexes `CODE[0x98A7 + ADC8]`; publish to `XDATA[0xFF3F]`. Reference BIN lookup is `0x80` for all 256 indexes; `FF3F` is in the OLT diagnostic-address list (`j7es.asm:15048–15061`). | `SPEC-sensors-009` |
| `j7es.asm:7385` | `0x56` or `0x52` | Configuration-selected lookup through `CODE[0x62AC..]` → `FF40` | `SPEC-sensors-006` |
| `j7es.asm:7989` | `0x00` | Power-state loop compares raw ADC with `CODE[0x60CA]` | `SPEC-sensors-011` |
| `j7es.asm:8078` | `0x00` | Repeated low-voltage/shutdown check | `SPEC-sensors-011` |
| `j7es.asm:8113` | `0x00` | Further supply-threshold check before leaving the loop | `SPEC-sensors-011` |
| `j7es.asm:11197` | `0x06` | Event-time sample contributes to a threshold/state decision | `SPEC-sensors-007` |
| `j7es.asm:19748` | `0x01` | Event-time throttle input plausibility and scaled-value update | `SPEC-sensors-010` |
| `j7es_idling.asm:964` | `0x00` | Raw selector-0 compared with `CODE[0x60CA]` inside helper that exchanges state with `F9C1`/`PSM` | `SPEC-sensors-011` |
| `j7es_idling.asm:994` | `0x00` | Repeated raw/threshold check after `F9C1`/`PSM` update | `SPEC-sensors-011` |
| `j7es_idling.asm:1011` | `0x00` | Final raw/threshold check before the helper return/restart branch | `SPEC-sensors-011` |

### Shared ADC retry-latch

`READ_ADC` uses `RAM_28.3`, which is shared with the Timer-1 acquisition,
selector-2, and event-side ADC paths. The complete source/BIN access matrix and
the limits on cross-context inference are maintained once in
[`reset-and-startup/SOURCE-CENSUS.md`](../reset-and-startup/SOURCE-CENSUS.md),
under “ADC sample-invalidation handshake for `IDATA[0x28].3`”. This caller
census therefore does not treat the latch as private to the generic helper or
repeat the shared-state access inventory.

The source/listing/BIN crosswalk resolves all 20 call instructions to exact
reference-image PCs. This records only the literal `B` immediately supplied by
the caller; the upper `ADCON1` bits remain clock-divider settings, and the low
nibble is the C509-L channel field. It does not identify a fitted sensor or
connector.

| Reference-BIN `LCALL` PC | `B` at call | Source-derived channel field | Gate / note |
|---:|---:|---|---|
| `0x1EE2` | `0x04` | AN4 | reset sample |
| `0x1F73` | `0x01` | AN1 | reset sample |
| `0x1FAC` | `0x00` | AN0 | reset sample |
| `0x202D` | `0x03` | AN3 | optional reset branch; call is reached with literal `0x03` |
| `0x21BD` | `0x03` or `0x05` | AN3 or AN5 | starts at `0x03`; `ACC.4` selects `0x05` immediately before call |
| `0x258C` | `0x04` | AN4 | cyclic acquisition |
| `0x259C` | `0x08` | AN8 | cyclic acquisition |
| `0x25AC` | `0x00` | AN0 | cyclic acquisition |
| `0x26E1` | `0x01` | AN1 | cyclic acquisition |
| `0x29CE` | `0x03` | AN3 | gated monitor |
| `0x2A1E` | `0x59` | AN9 | conditional table path; upper ADC clock fields are nonzero |
| `0x2A3F` | `0x56` or `0x52` | AN6 or AN2 | selected by `CODE[0x5F03].0` |
| `0x2D94` | `0x00` | AN0 | power-state raw check |
| `0x2E0E` | `0x00` | AN0 | shutdown check |
| `0x2E41` | `0x00` | AN0 | shutdown check |
| `0x4046` | `0x06` | AN6 | event-time sample |
| `0xAD4F` | `0x00` | AN0 | idle helper |
| `0xAD82` | `0x00` | AN0 | idle helper |
| `0xAD9F` | `0x00` | AN0 | idle helper |
| `0xDDFC` | `0x01` | AN1 | event-time throttle helper |

The two source-controlled alternatives are mutually exclusive for a given call
execution; the table records both branches rather than one assumed build
configuration. On C509-L, AN2/AN4 share P7.2 and AN3/AN5 share P7.3. The table
therefore expands the request-byte crosswalk only; it does not assert 20
independent analog pins, natural admission of each call, or common sample
timing.

## Прямой доступ к SFR АЦП и отдельные измерительные пути

Лексический поиск по закреплённым `source/*.asm` дополнен точечной проверкой
каждого активного обращения к `ADCON0`, `ADCON1`, `ADDATL`, `ADDATH` и alias
`BSY`. Для воспроизводимости: `j7es.asm` SHA-256
`C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`,
`j7es_hip9011_m.asm` SHA-256
`C03865AF80FCBA66F62F797E21AA690F7B4C857E410980FEB88267A21BA1B430`.

| Source location | Условие и операции | Публикация / связь | Граница вывода |
|---|---|---|---|
| `j7es.asm:12356..12366`, 20 call sites above | `READ_ADC` передаёт `B` в `ADCON1`, запускает записью `ADDATL=0`, ждёт `ADCON0.4=0`, читает `ADDATH`; при выставленном `RAM_28.3` очищает его и повторяет. | Возвращает `ADDATH` в `A`; caller сам решает куда сохранить/как масштабировать. | Software timeout отсутствует. Все программные доступы к общему retry-latch перечислены ниже; динамический межконтекстный порядок и число повторов не ограничены контрактом. |
| `j7es.asm:5875..5885`, `code_2D35` | При проходе MAP и `RAM_2B.0=1` читает `CODE[0x5F00]`; bit 4 выбирает `B=3` либо `B=5`, затем `READ_ADC` записывает это значение в `ADCON1` и читает `ADDATH`. | Старший байт выборки публикуется в `XDATA[0xF80C]`. OpenJ7 `Sensor_Read_MAP()` выбирает те же raw selector-ы по bit 4 и передаёт `0x80|selector` в HAL, где bit 7 означает возврат `ADDATH`, а `ADCON1` получает точно 3 или 5. | Связь выбора с ASM подтверждена; физическая связь selector 5 с P7.5 не разрешена статическим противоречием таблицы ADC и pinout C509-L. |
| `j7es.asm:1716..1731`, `1747..1767` | Timer-1 routine `code_83B`; при `Options.0=1` bit 4 `CODE[0x5F00]` выбирает `ADCON1=0x53/0x55`, затем код запускает АЦП, ждёт `ADCON0.4`, читает оба байта и суммирует их в `RAM_30/31/56` под временно закрытым `EAL`; при `Options.0=0` записывает `ADCON1=3`, читает `ADDATH` и индексирует пару `CODE[0xA358]`/`CODE[0xA458]` для многобайтовой суммы. | Оба пути записывают старший байт результата в `XDATA[0xF80C]`; этот же адрес заполняет отдельный `READ_ADC` caller из строки 5883. | Общий адрес публикации не доказывает тождественность селектора, формата, каденции или физического входа. Эти прямые ветви не имеют отдельного естественного BIN-вектора. |
| `j7es.asm:19521..19546`, caller `7397` | `code_E7C6` задаёт `ADCON1=2`, запускает преобразование, ждёт alias `BSY`, читает `ADDATH` и `ADDATL`, затем вводит биты `ADDATL.7/.6` в два `RLC`. | Упакованный byte пишется в `XDATA[0xF5FF]`; исходный `ADDATH` восстанавливается и возвращается, caller сохраняет его в `XDATA[0xFAA8]` и обновляет сглаженное состояние относительно `XDATA[0xF811]`. | Reset-started sweep reference-BIN связывает симуляторный AIN2 с `F5FF/FAA8/F811` (вектор `SENS-ADC2-INPUT-CORRELATION-01`). ASEM-resolved PC `0xDCD7` и helper instructions статически сопоставлены reference BIN, но sweep не доказывает, что именно этот динамический путь вызывался; физический вход и busy/retry transaction также остаются открытыми. |
| `j7es_hip9011_m.asm:2..17`, expansion `j7es.asm:1008` | При `A=6` macro запускает ADC request `7`, ждёт `ADCON0.4`, вычитает `BASE_KNOCK` с насыщением снизу нулём. | Публикует остаток в `KNOCK_LO`, очищает `KNOCK_HI`; вызывающий код находится на knock/compare пути. | Отдельный knock-путь, не общий sensor-helper и не pressure selector. Схема установки HIP9011 показывает `INTOUT→P7.7 (P77)`; OpenJ7 именует selector 7 как HIP. Таблица выбора ADC в руководстве противоречит pinout по AN7/P7.7, поэтому физическую выборку нужно подтвердить на ЭБУ. |
| `j7es_hip9011_m.asm:78..91`, expansion `j7es.asm:4984` | `HIP9011_INIT` после записи настроек интерфейсу делает ADC request `7`, ждёт готовность, ограничивает прочитанное значение сверху `7`. | Результат сохраняется в `BASE_KNOCK` как baseline для macro выше. | OpenJ7 применяет общий именованный selector HIP 7 и к baseline. Целевой вывод по схеме установки — P7.7; соответствие селектора физическому выводу требует стендового подтверждения из-за противоречия в руководстве C509-L. |
| `j7es.asm:4688..4691`, `15143` | Common initialization очищает `ADCON0/1` и оба data SFR; `INIT_S0` позднее задаёт `ADCON0=0xC0`. | Инициализация/конфигурация преобразователя; не выборка измерительного входа. | Привязка `INIT_S0` к serial setup не трактуется как семантика ADC-канала. |

## Декодирование selector и аппаратный crosswalk C509-L

Руководство C509-L определяет поле `MX3..MX0` как четырёхбитный selector:
`MX3` находится в `ADCON1.3`, а `MX2..MX0` — в `ADCON1.2..0`; при записи
`ADCON1` соответствующие младшие биты `ADCON0` обновляются аппаратно.
`ADCL1/0=ADCON1.7/6` задают conversion-clock prescaler, а
`ADST1/0=ADCON1.5/4` — sample-clock prescaler. Поэтому байты `0x53` и `0x55` не
являются selector-ами 83 и 85: они выбирают AN3 и AN5. Аналогично `0x56`,
`0x52`, `0x59` и `0x08` выбирают AN6, AN2, AN9 и AN8. Таблица 6.6-2
руководства показывает, что AN2/AN4 физически разделяют P7.2, а AN3/AN5 —
P7.3. Источник: [C509-L User's Manual, раздел 6.6, стр. 6-106–6-109](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf).
То же руководство устанавливает `BSY=ADCON0.4`: флаг начинается в sample
phase, сбрасывается в конце conversion phase, а результат записывается в
следующем machine cycle. Alias-поллинг в helper-е и `code_E7C6` поэтому
ожидает один hardware flag; его точная software latency и ISR-взаимодействие
не следуют из этого peripheral contract.

Для схемы `J72_ES_R11_124.sch` (экспортированный netlist
`J72_ES_R11_124.net`) найдено следующее соединение задействованных выводов.
Это соответствие одной схемной ревизии; оно не связывает схему с reference
image и не устанавливает функцию внешнего датчика.

| Selector | C509-L analog input | MCU pin | Связь в netlist R11/124 | Ограничение |
|---:|---|---|---|---|
| `0x00` | AN0 | P7.0 | R1 уходит в `NET00000`; XP1 не прослежен | Внешняя цепь не установлена |
| `0x01` | AN1 | P7.1 | Через R4 к XP1.16 | Функция XP1.16 неизвестна |
| `0x02` / `0x04` | AN2 / AN4 | P7.2 | R11/124: через R6 к XP1.18; C84 от узла к GND | Таблица ADC повторяет P7.2 для обоих selector-ов |
| `0x03` | AN3 | P7.3 | R11/124 и `J72_SE_R11.pdf`: через R9 к XP1.37 | Функция XP1.37 зависит от комплектации |
| `0x05` | AN5 | Таблица ADC: P7.3; распиновка: P7.5 | `J72_SE_R11.pdf`: P7.5 через R19 к XP1.55 | ADC-таблица расходится с распиновкой и платой; физический выбор selector 5 требует проверки |
| `0x06` | AN6 | P7.4 | Через R11 к XP1.39 | Функция XP1.39 неизвестна |
| `0x07` | AN7 | Таблица selector-ов: P7.5; pinout: P7.7/AIN7 | R11/124: C90 к GND, прямой XP1-путь не найден. `J72_SE_R11.pdf`: HIP9011 INTOUT→P7.7 (`P77`) | Источники и ревизии расходятся; OpenJ7 задаёт selector 7 для HIP по схеме установки, требуется проверка на установленном ECU |
| `0x08` | AN8 | P8.0 | Через R13 к XP1.40 | J7ESA gated path связывает selector с ДТВ; конкретный внешний датчик на XP1.40 схемой не подписан |
| `0x09` | AN9 | P8.1 | R4/C88 к GND; прямой XP1-путь не найден | Внешняя функция неизвестна |
| `0x0A..0x0E` | AN10..AN14 | P8.2..P8.6 | Прямой XP1-путь в экспорте не найден | Нужна сверка полной схемы/профиля |

Хеши использованных артефактов: `J72_ES_R11_124.sch` —
`D0A982D7C35CE924AD3A85B7396BB7CDE7A18EE03499425D2B4DAA7A85A3BB89`;
экспорт `J72_ES_R11_124.net` —
`4FFF19842191201AFB0ADE80E9474DF4EAB9119B7EE46C946BCADABCB6D6DAF5`.
Netlist прочитан как Windows-1251.

Сверка netlist ограничена связями, явно присутствующими в экспортированном
файле. Совпадение номера selector-а, вывода микроконтроллера и цепи XP1 не
доказывает роль входа в прошивке; не найденный в netlist путь также не
доказывает отсутствие связи в иной ревизии платы.

## Границы полноты

- Запросы `0x04`, `0x08`, `0x00`, `0x01` входят в общий циклический маршрут;
  остальные selectors вызываются из отдельных или конфигурационно gated
  участков и не должны трактоваться как единая очередь датчиков.
- Selector `0x03` имеет как минимум два разных caller-а: ограниченную
  reset-инициализацию диагностического состояния и gated периодический
  монитор. Их нельзя объединять с selector-3/5 pressure candidate без
  доказанного общего потребителя.
- Три последующих selector-0 caller-а в основном модуле и три из файла idle
  выполняют отдельные проверки питания. Единица задержки зависит от cadence,
  которая пока не измерена.
- Этот census считает только вызовы общего helper-а. Прямые записи/чтения
  `ADCON0`, `ADCON1`, `ADDATL` или `ADDATH`, включая отдельный путь в модуле
  управления детонацией, проверяются отдельно и не входят в число 20.
- Сканирование call sites не устанавливает аппаратное назначение AIN, исправные
  уровни, фильтрацию входного каскада, fault-коды или безопасную реакцию.

Таблица считается исходным census для P3, но пакет остаётся `PARTIAL`, пока
не завершён call/dataflow audit по прямым ADC-доступам, alias-ам и потребителям.

## ДТВ: selector 8 и карта `0x6126`

В pinned `j7es.asm` циклический сборщик (`6564..6579`) делает `READ_ADC` с
`B=0x08`, публикует raw byte в `XDATA[F80E]` и добавляет его в 16-битную сумму
`F819/F81A`. После общего окна сборки ветка `Hardware.4` (`code_39D6`)
использует фильтрованную пару, вычисляет среднее/диапазон, а при попадании в
разрешённый диапазон вызывает lookup по `CODE[0x6126]` через `code_AF7B`;
результат публикуется в `XDATA[F93B]` (`code_3A25..3A40`). Поэтому selector
ДТВ source-confirmed: AN8, а не предположение по номеру XP1.

В `J72_ES_R11_124.net` AN8/P8.0 соединён через R13 с XP1.40; пользовательский
датчик на этом контакте схема семантически не подписывает. В OpenJ7
`cfg/sensors_config.h` задаёт selector 8, а production reader разрешает
выборку только при equipment bit `CODE[0x6051].4`; `Sensor_Get_Air_Temperature_Code()`
использует карту `0x6126`, вызывается из production `main`. Это даёт рабочую
цепочку ADC→map, но пока не воспроизводит J7ESA окно из 32 циклов: C читает и
квантует одиночную текущую выборку. Соответствие фильтрации и cadence остаётся
проверяемым по Software Bench; отсутствие ADC-маршрута более не является
блокером.

## 32-сэмпловый selector-4 потребитель и температурная квалификация

`j7es.asm:6565` добавляет каждый raw byte selector `0x04` к
`XDATA[0xF813..0xF814]`; после selector `0x01` общий счётчик `F812` достигает
32 и обнуляется. При закрытом `DEV_FLAGS.7` поток `j7es.asm:6850..6989`
передаёт сумму в `MUL_R0R1_8` (`code_AD94`): пара сдвигается влево на три
разряда, а переполнение насыщает её до `FFFF`. Затем `+0x80` к младшему байту
с переносом к старшему формирует `floor((sum+16)/32)` для достижимого окна
из 32 байтовых выборок. Сумма `0x0500` поэтому даёт средний raw byte `0x28`.

При `F873 < CODE[0x60B5]` проверка ADC-диапазона пропускается; равенство и
большее значение входят в неё. Допустимый диапазон —
`CODE[0x60B1] <= mean < CODE[0x60B2]`. Нижний/верхний отказ обновляет
`RAM_23.3`/`RAM_24.3` взаимоисключающе и выбирает аварийное `TWAT` из
`CODE[0x7EF7]` по старшему полубайту `F8AC`; допустимое значение проходит
32-точечную координату (`index=mean>>3`, `fraction=(mean&7)<<5`) через
33-байтовую таблицу `CODE[0x6104..0x6124]`, подписанную в исходнике как
тарировка ДТОЖ. После вычитания `0x14` с насыщением снизу результат
публикуется в alias `TWAT=IDATA[0x49]` и `XDATA[0xF9C8]`.

При нулевом `F9C9` latch устанавливается только если одновременно
`TWAT > CODE[0x5FB6]` и
`uint8(TWAT - XDATA[0xF9C7]) > CODE[0x5FB5]`. Разность unsigned/modulo-256.
Успешное выполнение проходит через `code_3989` в текущий `TWAT_RT`/выходной
подготовительный путь. Ветка диапазонной ошибки использует fallback `TWAT` и
не исполняет публикацию `F9C8`. `F9C9` независимо читается
`CLR_ERROR_STATUS` (`j7es.asm:15548..15576`) как gate очистки счётчиков ошибок;
конкретная DTC или физическая функция этим не устанавливается.

Адресная сверка candidate listing связывает естественный вход
`code_38DE` после 32-го отсчёта с адресами reference image `0x277F..0x27E4`;
`code_3935` (`0x2790`) — точка после table conversion, где начинается запись
`TWAT/F9C8` и сравнения, а не начало накопления. Поэтому пять seeded-векторов
`ADC4-CLASS-*` проверяют только publication/latch suffix. Reset-started
`ADC4-CLASS-QUAL-01` отдельно показывает один естественный пример
`TWAT=0x8B`, prior `F9C7=0x72`, `F9C9:0→1`. Источник называет таблицу ДТОЖ,
но эти факты не связывают виртуальный AIN4 с установленным датчиком или
конкретной ревизией платы. Буквальных чтений `F9C8` в pinned ASM нет;
computed/generic consumer остаётся открытым.

Индекс прямых операндов `TWAT` в hash-pinned `source-xref.json` содержит 39
ссылок: 35 чтений и 4 записи. По файлам это `j7es.asm` (25 чтений, 4 записи),
`j7es_idling.asm` (6 чтений), `j7es_lambda_nb.asm` (1),
`j7es_lambda_wb.asm` (2) и `j7es_out_pin.asm` (1). Это лексический census
операндов, а не 39 разных потребителей; он не устанавливает для каждого
call-site естественную достижимость, cadence или конечный физический эффект.
Преобразованные/косвенные доступы к `F9C8` этим счётом не покрываются.

## Selector-1 throttle baseline, range state and publication

Source `j7es.asm:5286..5288` seeds `F8B2/F827` from `CODE[0x6067]`; reset
sampling at `j7es.asm:5475..5509` reads selector `1`, computes
`min(floor(max(raw-F827,0)*CODE[0x6068]/256),CODE[0x606A])`, then writes the
result to `THR_CODE`, `F98C`, and `F8B8`. This path has no raw-range check.
`F8B8` is later read as the previous throttle coordinate and updated from
`F98C` in the filling path (`j7es.asm:3074`, `3401`); no physical unit follows
from these uses. The recurring acquisition adds selector `1`
into `F81D/F81E`; after the 32-pass boundary `j7es.asm:7140..7275` computes
`average=floor((sum+16)/32)`, the minimum/maximum width, and the adaptive
baseline. Adaptation is allowed for `max-min <= CODE[0x6069]` and
`average < F8B2`; it writes `average+1` into both baseline fields before the
average-range test. The alternate `Options.1 && F805==0` route increments a
below-initial `F8B2` one count per window and leaves `F827` unchanged.

The average-range test is `[CODE[0x606B],CODE[0x606C])`. Low/high counters
`F995/F996` saturate at `FF`; only an in-range average clears both. An
out-of-range average increments only its own counter, so low/high counters are
not reset when direction changes and count invalid windows since the last
in-range sample, not necessarily consecutive windows of one direction. A
side's flag is set only for strict `counter > CODE[0x5FF2]` (reference value
`0x14`), so equality at 20 does not qualify and the first latch from zero
occurs on count 21. Until a counter crosses the threshold, that branch does
not alter either flag; an already-set opposite-side flag therefore remains
set. Once qualified, the current-side flag is set and the opposite-side flag
cleared. The low/high flags are `RAM_23.5`/`RAM_24.5`, direct bits `0x1D/0x25`.

At `j7es.asm:7752..7845`, an active flag resets `F827/F8B2` to the initial
value and selects the `CODE[0x9D3C]` RPM/filling fallback or zero when direct
bit `0x54` is set. With no active flag, the current mean is independently
range-tested before the normal `THR_CODE` update, so a range failure uses the
fallback even before debounce qualification. A normal candidate is
`min(floor(max(F8A9-F827,0)*CODE[0x6068]/256), CODE[0x606A])`; the previous
candidate in `F824` is always replaced, while `THR_CODE=IDATA[0x52]` changes
only when the absolute candidate delta is strictly below `CODE[0x606D]`.

The separate event-time routine `code_E8CF` (`j7es.asm:19743..19798`) samples
selector `1`, accepts raw values only in `[0x0A,0xFA)`, applies the baseline
delta/scale and upper cap 100, and writes `F98C` only on the valid route; an
invalid sample leaves the prior `F98C` untouched. It sets shared retry bit
`0x43` after `READ_ADC` returns. `THR_CODE` is an alias for direct byte `0x52`
(`j7es_ram.asm:82`). These source contracts do not identify the fitted sensor,
voltage scale, DTC mapping, cadence, or any physical throttle actuator.

## Selector-0 supply filter, range state and power callers

At reset `j7es.asm:5512..5524` reads selector `0`, stores the raw byte in
`F80D`, stores it in the high byte `F951`, and clears `F950`; this seeds the
16-bit state `Q=256*F951+F950` to `256*raw`. The reset initializer clears
`F9C3` and `FA8D`. In the recurring path (`j7es.asm:6581..6780`) each raw
selector-0 sample is published to `F80D`. `MUL_R0R1_B` (`j7es.asm:12533`)
returns the high 16 bits of a 16×8-bit product; with coefficient
`256-CODE[0x5F6E]=240`, the state update is exactly
`Q'=floor(Q*240/256)+16*sample`. The high byte of `Q'` is the filtered code.

The filtered range is `[CODE[0x60BA],CODE[0x60BB])=[0x3D,0xAE)`. A valid sample
clears both status bits (`RAM_23.0`/`RAM_24.0`, direct bits `0x18/0x20`) and
`F9C3`, and uses the filtered byte as the selected code. Either invalid side
shares the same 8-bit `F9C3`: it increments per call unless that side's fault
bit is already set; the low-side branch is additionally suppressed while
`RAM_29.4` power-state is set. The comparison latches at
`F9C3 >= CODE[0x5FAF]=0x14`, then
sets the current side, clears the opposite side and resets `F9C3`. Before a
valid sample or latch, a change from low to high (or vice versa) does not clear
the shared counter. Increment is byte-wide and not saturating; from reset's
zero state the latch threshold is reached before wrap, but a seeded `0xFF`
would wrap modulo 256. This is distinct from selector-1's independent low/high
counters. Regardless of debounce state, every out-of-range filtered sample
uses fallback `CODE[0x60BF]=0x68` when `RPM<CODE[0x60BE]=0x0D`, else
`CODE[0x60C0]=0xB0`.

The selected code is offset by `CODE[0x60BC]=0x39` with a zero floor, scaled by
`CODE[0x60BD]=0xEA`, shifted right seven bits, and saturated at `0xFF` when the
product reaches bit 15. The result is `F978`. Source callers use `F978` for
the voltage-dependent injector-addition map `0x71D8`, heater-pause map `0x7F8E`,
and dwell map `0x8B00` or `0x9194` selected by `CODE[0x5F00].1`; the last two
consumers are separately specified and do not establish voltage units.

The `code_3761` power-state path independently reads raw selector `0` and
compares it with `CODE[0x60CA]=0x1A`. `raw<=0x1A` increments `FA8D` while
`RAM_29.4` is clear; at `FA8D>=CODE[0x5FF1]=6` it sets that bit and clears
`F87C`. A raw code `>0x1A` clears `FA8D`; if the bit had been set, the path
also sets `F9A7.6`, clears `F95B/F95C`, and clears `RAM_29.4`. The increment
unit is a caller activation, not a confirmed time interval.

The main control path around `j7es.asm:7839..8155` keeps a separate sequence.
At `code_4133`, clear `RAM_29.4` clears `F87C` and `RAM_29.5`; with
`RAM_29.4` set and `RAM_29.5` clear, each visit increments `F87C` against
`CODE[0x60AA]`. Reaching the threshold invokes `ENG_STOP`, sets `RAM_29.5`,
clears `F9A7.4`, calls `SET_OUT_PIN_STATE` and `code_AC0E`, then clears
`P6.5`. When `RAM_29.5` is already set, `CODE[0x60C9]` supplies the next
`F87C` comparison. `code_4133` runs after foreground consumes `RAM_29.0`,
which Timer-1 raises once every 20 ms; therefore `0x60AA` and `0x60C9` are
compared in 20-ms ticks despite their source comments saying seconds. The
`0x60C9` count starts after `code_AC0E` returns from the idle-stepper path, not
while it is moving. The following raw read branches on `<0x1A` versus
`>=0x1A`; the former enters a wait path that disables `CCEN`/`CC4EN`, writes
`SYSCON=0`, and clears `F804/F87C`. It then performs a software-delay loop and
selector-0 reads. Every 50 `<0x1A` comparisons reset `F804` and increment
`F87C`; `CODE[0xA2B1+TWAT_RT]` is the threshold. On reach, it clears
`F9A8.6`, calls `SET_OUT_PIN_STATE`, clears `F8C2`, writes `0xA5` through `R0`
to internal byte `IDATA[0xAB]`, sets `P9.0`, and enters a watchdog-serviced
loop. `>=0x1A` returns to the startup/recovery entry at
`code_2483`. The A2B1 comment labels a time/temperature table, but its physical
time scale, raw ADC voltage conversion, and output wiring remain unmeasured.

The helper at `j7es_idling.asm:915..1019` is entered after the `ENG_STOP`
branch. It copies `PSM` through `F9C1`, sets `PSM`/`USSM`, reads selector 0
three times against `0x60CA`, and can return through `code_B304`; the middle
loop re-reads `F9C1` and obtains another target from `CODE[0x6AA1]` indexed by
`TWAT_RT`. This is not the filtered `F978` path: `F9C1` is state exchanged
with `PSM`, while `F80D` is raw ADC and `F950/F951` are the filter state.
The byte's board-level meaning and the helper's complete natural lifecycle
remain unqualified. The same `F804` storage is reused by a foreground counter
and then reinitialized as a 50-comparison counter in the wait state; these
units must not be merged.

The source crosswalk therefore has four distinct raw-selector uses: filtered
diagnostics/normalization, six-call qualification, the main stop/recovery
sequence, and the PSM/F9C1 helper. A separate R11/124 board audit identifies
an AN0/KL15 route candidate, but does not prove that the board matches the
reference image or establish the analog transfer function. There is still no
natural reference-BIN boundary vector, measured cadence, or revision-qualified
output effect. Do not label the raw inequalities as electrical low/high
voltage until the analog transfer function is measured.

The table selector used by the final wait threshold is direct byte `0x4E`
(`TWAT_RT` in the pinned source). Its two direct writers are
`j7es.asm:5452` and `j7es.asm:6980`: respectively they perform byte addition
by 3 or 2, unsigned division by 5, then clamp the quotient to `0x24`. Both
known writer paths therefore supply an index in `0..36`. The reference BIN at
SHA-256
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`
contains the 37 consumed bytes at `CODE[0xA2B1..0xA2D5]`; slice SHA-256 is
`CCC66F68A49C56E9300D4CE320E05D76D733452C7379A3943254A0E71592BE2C`.
This fixes the memory extent required by the observed readers, not the table's
engineering axis, time unit, or natural index sequence.

## Selector-3 gated diagnostic state

The reset path (`j7es.asm:5584..5617`) first clears `F9B1`, `F9B2`, and
`F9B5`, and seeds the 16-bit state `F9B3:F9B4=0x032E`. Only when
`Options.0=0` does it read ADC selector `0x03`. Raw values in `[0x28,0x3C)`
seed `F9B1=raw` and `F9B2=(raw+CODE[0x5FA6]) mod 256`; the pinned table byte is
`0x0A`. An out-of-range startup read leaves `F9B1/F9B2` zero, which later
prevents entry through the nonzero-`F9B1` gate.

The periodic path (`j7es.asm:7280..7353`) reads selector `0x03` only if all
these gates pass: `Options.0=0`, `RAM_2A.3=1`, `RAM_26.6=0`, `RAM_22.6=0`,
`F9C2.1=0`, `F4E0=0`, `F4E8=0`, and `F9B1!=0`. Let `Q=256*F9B3+F9B4`,
`raw` be the new ADC byte, and `previous=F9B1`. `previous` is the reset raw
seed on the first accepted pass, then the previous helper output. The helper
at `j7es.asm:14541..14563` computes
`Q'=(Q+raw-previous) mod 65536`, then returns
`candidate=floor((Q'+8)/16) mod 256`; the caller stores the candidate back
to `F9B1` and `Q'` to `F9B3:F9B4`. Thus the feedback is the prior quantized
output, not the prior raw sample. Neither the accumulator nor the output is
saturated.

The caller qualifies only strict `candidate>F9B2`. A qualifying pass increments
byte `F9B5`; comparison with `CODE[0x5FA7]=0x32` is also strict, so from zero
the latch occurs on pass 51. A nonqualifying candidate or any failed gate
clears `F9B5`. At latch time the caller samples `P1.3`: high sets `F9C2.2`, low
sets `F9C2.3`; this write does not clear the opposite bit. Reset and other
source paths also clear, mask, read, or update `F9C2`, so the selected bits do
not by themselves establish a unique error-code or actuator meaning.

The call is located after a source section labelled as running once per 32
cycles, but no elapsed-time cadence or natural reachability is established.
Comments associate the path with crank diagnostics and an analog offset; they
do not identify the physical input or `P1.3`. No reset-started reference-BIN
vector currently exercises a qualifying selector-3 sequence. Do not treat
this source arithmetic crosswalk as an emulator result.

### Other source references to `F9C2`

The full fixed-address search in the pinned `source/` tree finds active
references only in `j7es.asm`; the one commented-out block at `0x4904` is not
an executable access. The surrounding operations establish that `F9C2` is a
shared status byte rather than a dedicated selector-3 diagnostic byte:

| Location | Source-visible operation | Limit of inference for selector-3 bits |
|---|---|---|
| `j7es.asm:4606`, `4619`, `4775` | Whole-byte clear; separate set of bit 1; bit 1 gates startup/checksum paths | Does not define bits 2/3 |
| `j7es.asm:5313`, `5330`, `5342` | Reads bit 1 with RAM state to qualify initialization/adaptation branches | These reads test bit 1 only |
| `j7es.asm:5669` | Reads bit 1 before start-state action | No bit-2/3 consumer shown |
| `j7es.asm:7285`, `7335` | Bit 1 blocks the selector-3 monitor; `7335` reads the byte before setting bit 2 or 3 | The monitor writer is the only direct 2/3 operation found |
| `j7es.asm:9991`, `10291` | Reads bit 7 in mixture/learning gates | Establishes another shared status use, not selector-3 meaning |
| `j7es.asm:11467`, `11900` | ANDs status with `CODE[0x5FAD]`; one route also merges it into `F4CE` | Masked/copy propagation may carry bits; complete downstream interpretation remains open |
| `j7es.asm:12316` | Rewrites bit 0 from `RAM_29.0` | Explicitly owns a different status bit |
| `j7es.asm:13483`, `13494` | `DIAG_SSM` sets/clears bit 4 around a counter threshold | Diagnostic routine label does not identify selector-3 bits |
| `j7es.asm:16952`, `17001` | Reads bit 7 and later clears the whole byte in its reset/cleanup path | Whole-byte lifetime can clear bits 2/3; exact natural caller remains separate |

Line references above refer to the pinned assembly layout; use the nearby
instruction context when comparing with another build. A search found no
individual test of `F9C2.2` or `.3` outside the selector-3 setter, but masked
or whole-byte propagation is not equivalent to proving that the bits have no
consumer. Their diagnostic identity and clearing lifetime remain open.

## Selector-2 packed/raw publication and shared retry latch

At `j7es.asm:7357..7397`, source bit `CODE[0x5F00].3=0` selects the
selector-2 route. If that bit is set, the separate wideband route chooses
selector `0x56` for `CODE[0x5F03].0=0` and `0x52` for bit value 1, converts
through `CODE[0x62AC..]`, publishes `FF40`, and jumps around the selector-2
caller. The selected route is a compile/configuration fact only until natural
reference-BIN state is captured.

The selector-2 function at `j7es.asm:19521..19541` sets `ADCON1=0x02`,
launches with `ADDATL=0`, waits on `BSY`, and reads both result bytes. On a
clear retry latch it publishes
`F5FF=(4*ADDATH + 2*ADDATL.7 + ADDATL.6) mod 256`, while returning raw
`ADDATH`; if the latch is set after conversion, it clears it and repeats.
`j7es.asm:12353..12367` implements the shared generic helper with the same
clear/wait/check/retry structure. Two cyclic acquisition branches at
`j7es.asm:1713..1754` also clear/check the latch, then set it on accepted
completion.

The selector-2 caller at `j7es.asm:7394..7436` stores raw return in `FAA8`,
updates previous byte `F811` by a signed half of the raw delta with magnitude
rounded upward, then writes `F964=(4*F811) mod 256`. The immediate comparator
selects thresholds from `5FE7/5FE8` or `609E/609F` according to `RAM_29.7`
and the previous `RAM_2C.7`, then sets the new state to unsigned `F811>=limit`.
The exact electrical scale and later table/output consumer are not established
by these local instructions.

The only source setter outside the two cyclic acquisition paths is at
`j7es.asm:19743..19750`: the selector-1 event-time routine calls the generic
ADC helper, then sets `RAM_28.3` before continuing. This is consistent with
an interrupt-side retry request to a foreground conversion if contexts
overlap, but it does not prove natural overlap or that either existing BIN
sweep executed this exact selector-2 function. The assembly search finds no
other direct setter; dynamic record descriptors mention `F964` but do not
identify its active consumer.

## Cyclic sample-window barrier and reset-state boundary

The following source findings refer to pinned `j7es.asm` SHA-256
`C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`.
This is a source crosswalk, not a claim that each path is naturally reached by
the reference BIN.

| Source location | Source-visible operation | Contract and boundary |
|---|---|---|
| `j7es.asm:6564..6579` | Sequential selectors `0x04`, `0x08`, `0x00`; raw publication to `F80B/F80E/F80D`; `F813/F814` and `F819/F81A` additions | Begins the cyclic acquisition round; selector 0 does not enter these sums |
| `j7es.asm:6787..6846` | Selector `0x01` publishes `F8A9`, adds to `F81D/F81E`, conditionally seeds/updates `F825/F826`; increments `F812`; equality with `0x20` alone clears counter and falls through to window consumers | The barrier is after selector 1. For entry count `n`, the first boundary occurs after `(0x20-n) mod 256` passes, with zero interpreted as 256; subsequent windows contain 32 passes. The increment is byte arithmetic |
| `j7es.asm:6842..7045` | `DEV_FLAGS.7` set branches around selector-4 sum conversion to the shared `TWAT` path; clear processes the selector-4 mean. `Hardware.4` controls entry to selector-8 consumer | These are distinct gates; a set `DEV_FLAGS.7` does not bypass the counter reset or later selector-1 consumer |
| `j7es.asm:7140..7275` | Selector-1 extrema/range, average and adaptation path; common tail calls the accumulator clear helper after its consumer | Consumer order is selector 4, optional selector 8, selector 1, then sum clear |
| `j7es.asm:13134..13144` | `code_AF6E` adds `A` to low byte at `DPTR`, propagates carry to high byte, and stores both | Unsigned 16-bit modulo-65536 addition; no saturation. Zero-seeded 32-byte window has maximum sum 8160 |
| `j7es.asm:14892..14901` | `code_B967` writes zero to 16 consecutive XDATA bytes from `F813` through `F822` | Clears accumulator region after consumers; does not clear `F812` or selector-1 extrema at `F825/F826` |
| `j7es.asm:19930..20017`, `4544..4669` | OLT startup branch optionally copies code to XDATA below `F400`; ordinary `NO_OLT` bypasses that copy. Shared `code_2483` clears IDATA ranges `0x01..0x2C` and `0x2E..0xFF` via `R0` loops | Neither path explicitly initializes the fixed `F812` / `F813..F822` window in the inspected startup block |

The reset path contains no startup writes to this XDATA window. Its entry bytes
are therefore explicit runtime inputs: `F812` is consumed before the first
threshold clear, and the sum pairs are consumed by their additions before the
first shared clear helper. The algorithm is defined for those input bytes; it
does not assume a zero seed. At every boundary it resets `F812` and clears
`F813..F822`, so subsequent windows begin with zero count and sums. The
reference-BIN reset-start trace covers the zero-seed case and one 32-pass
window. Elapsed time per pass is supplied by the caller cadence, not calculated
by this accumulator. `F825/F826` are seeded from the selector-1 sample only
when the pre-increment `F812` value is zero; otherwise that first extrema update
compares against the input bytes already in `F825/F826`.
