# Вспомогательные выходы и исполнительные драйверы — MOD11

CFG-пакет output-drivers: `reviewed`, 19/19 функций покрыты, включая
`SPEC-output-013` с ограниченным профилем BIN-only. Интеграционные и
электрические контракты модуля остаются `draft`: естественная cadence,
назначения каналов, полярность и поведение нагрузки не выводятся из одной
цифровой трассы.

## Источники и границы

Полный source-контракт J7ESA вынесен в
[docs/spec/j7esa/heater.md](../j7esa/heater.md), где используются исходные
имена и подписи калибровок из .j7. Ни M86A-модель сопротивления, ни режимы
из CHM не считаются поведением J7ESA без подтверждения исходником.

Сверка выходных битов OpenJ7 с J7ESA и таблицей назначений контактов описана в
[перекрёстной таблице OpenJ7](OPENJ7-PIN-CROSSWALK.md); она не заменяет
проверку физического выхода на конкретной плате.

## Контракты

| ID | Контракт | Ресурсы | Статус |
|---|---|---|---|
| `SPEC-output-001` | Управление нагревателем первого ДК и диагностика канала J7ESA | `RESET_0`, `READ_DIAG_DA10`, `DIAG_DEVICE`, `GET_2D_INTERPOLATION`, `SET_OUT_PIN_STATE`; `XDATA[0xF80D,0xF895,0xF978,0xF963,0xF8F3,0xF8F4,0xF9A8,0xF9CB,0xF9C0,0xF810]`; `RAM_22.3`, `RAM_25.3`, `RAM_29.6`, `RAM_29.7`; `CODE[0x5F87,0x5F89,0x5F8A,0x5F93,0x5F99,0x7F8E]` | reviewed; board route qualified for R11/124 only |
| `SPEC-output-002` | Выборка и преобразование аналогового канала; связь с нагревателем не заявляется | `MOD11_FN02`, `MOD11_VAR05..10`, `MOD11_TBL09..10` | reviewed; роль физического сигнала отдельно не подтверждена |
| `SPEC-output-003` | Три слота оценивания дополнительных выходов | `MOD11_FN03`, `MOD11_VAR11..16`, `MOD11_TBL02..08` | reviewed |
| `SPEC-output-004` | Объединение состояния и двухгрупповая serial-публикация | `MOD11_FN04`, `MOD11_VAR15..21`, `MOD11_TBL08` | reviewed |
| `SPEC-output-005` | Чтение и декодирование serial-диагностики драйвера | `MOD11_FN05`, `MOD11_VAR17..22`, `MOD11_VAR31`, `MOD11_VAR33`, `MOD11_TBL14` | reviewed |
| `SPEC-output-006` | Насос/реле и физические назначения выходов | `MOD11_FN06`, `MOD11_VAR20..24` | reviewed |
| `SPEC-output-007` | CFG-привязка и branch-контракт оценивателя трёх выходных дескрипторов | `MOD00_FN4666`, `MOD11_FN03`, `MOD11_VAR11..16`, `MOD11_TBL02..08` | locked |
| `SPEC-output-008` | Выходной latch clear и два коротких перехода P9.7 | `MOD00_FNB238`, P5.4, P9.7 | locked |
| `SPEC-output-009` | Сериализация одного байта через P5.3/P5.4 | `MOD00_FNDFBD`, P5.3/P5.4 | locked |
| `SPEC-output-010` | Сведение двух output-state bytes и serial-публикация | `MOD00_FN4735`, XDATA `0xF999/0xF9A7/0xF9A8`, P9.7 | locked |
| `SPEC-output-011` | Публикация стартового выбора варианта | `MOD00_FNE80F`, P6.4, XDATA `0xF843`, P6.0 | locked |
| `SPEC-output-012` | Смена выбора варианта и условная коррекция состояния | `MOD00_FNE815`, P6.4, IDATA `0x2B.0`, CODE `0x5F03`, XDATA `0xF843/0xF9A7` | locked |
| `SPEC-output-013` | Линейный перенос байта через P1.0 со strobes P1.1 | `MOD00_FN47CE`, BIN-only | locked |

### `SPEC-output-001` — нагреватель первого ДК

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Исходный контракт описывает reset-инициализацию управляющего состояния, выбор режима нагревателя, чтение/интерполяцию source-калибровок, диагностические gates и вызов output-state helper. Электрическая трасса подтверждена только для профиля платы R11/124 и не расширяется на другие платы.<!-- SEMANTIC:contract:END -->

Полный нормативный source-контракт, таблица входов/состояний, нумерованный
алгоритм, диагностика DA10 и точные подписи `.j7` находятся в
[спецификации J7ESA: нагреватель первого ДК](../j7esa/heater.md). Здесь
оставлена только навигационная запись; MOD11 IDs не являются исходными
именами J7ESA.

### `SPEC-output-002` — ADC4 и преобразованные состояния

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->ADC4 путь выполняет выборку, публикует raw/result state и обновляет преобразованные состояния по отдельным таблицам и условиям. Связь этого сигнала с нагревателем или конкретным физическим входом в контракт не включена без доказанного source mapping.<!-- SEMANTIC:contract:END -->

В исходнике существуют как минимум две разные цепочки с запросом selector 4.
Reset-цепочка публикует сырое значение в `MOD11_VAR05`, проходит кодовую
таблицу и создаёт seed для нескольких состояний. Отдельная gated/накопительная
цепочка также вызывает преобразование и пишет `MOD11_VAR09`. Наблюдавшийся
общий преобразованный байт и таблица не устанавливают физическую роль ADC4;
разные caller-ы нельзя склеивать в один датчик или в один периодический
процесс. Публикации в `MOD11_VAR07..10` не связаны доказанной линией с
режимом/командой нагревателя, диагностикой `0135` или выходом драйвера.

Для дальнейшей реализации обязательны отдельные поля: источник сигнала на
конкретной ревизии платы; caller и cadence каждой выборки; таблица/scale;
последующие читатели состояния; условия установки/сброса ошибок; физическая
команда на подтверждённый канал. Пока эти поля не соединены, нельзя называть
любое из преобразованных состояний «температурой ДК» или «командой
нагревателя».

### `SPEC-output-003` — оценивание трёх выходных дескрипторов

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Оцениватель проходит три конфигурационных слота, проверяет разрешение и сравнивает значения с порогами, формируя output-state bytes в установленном порядке. Векторы закрывают локальные ветви; полный естественный проход и назначение каждой ножки остаются отдельной интеграционной границей.<!-- SEMANTIC:contract:END -->

Рассматриваются ровно три однобайтовых дескриптора. Нулевой дескриптор
пропускается и не завершает сканирование. Для ненулевого дескриптора
проверяются биты 0..3 по приоритету: температурно-/условно-пороговый путь,
RPM-пороговый путь, одномерная lookup-таблица и packed RPM/pressure lookup.
Если ни один из битов не установлен, слот пропускается. Оценивается только
первый установленный тип; одновременные типы не объединяются.

Для пути bit 0 управляющий selector выбирает одну из двух пар gate/coordinate.
Активный gate включает слот. Иначе координата сравнивается с верхним порогом
для включения и нижним для выключения. Если пороги инвертированы, между ними
состояние удерживается; при перекрытии первым выигрывает путь включения.
Для RPM-пути индекс ограничен 0..5. Значение не ниже первой границы включает,
значение не выше второй выключает; строго между границами состояние удерживается.
Если диапазоны пересекаются, проверка первой границы выполняется раньше и
ветвь включения имеет приоритет.
Равенство первой границе включает слот, равенство второй — выключает его.
Оба равенства подтверждены на уровне инструкции: `CJNE` в `0x46D2` и
`0x46E0` очищает CY при равных операндах независимо от входного CY. После
первого сравнения `CPL C` инвертирует результат до ветви включения; второе
сравнение сразу проверяет очищенный CY ветвью выключения.

Одномерный путь выбирает bit 3 элемента таблицы по координате RPM/throttle.
Двумерный путь строит индекс из округлённых вверх до старшей полутетрады RPM
и давления: `(((pressure+8)&0xF0) + (((RPM+8)&0xF0)>>4)) mod 256`; из таблицы
берётся bit 4. Для этих двух путей опубликованный ноль тоже обновляет слот,
в отличие от threshold hold.

Результаты записываются в три раздельных бита состояния. Публикация второго
слота выставляет общий validity marker. Счётчик обновлений увеличивается
только при фактической публикации, включая явный ноль. Существующие биты
не очищаются при входе; пустые слоты и threshold hold сохраняют старое
состояние. Физическая идентичность каждого слота неизвестна.

### `SPEC-output-004` — объединение состояния и serial-публикация

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Publisher сводит внутренние output-state bytes по source-defined masks и порядку, затем передаёт подготовленные группы serial-драйверу. Контракт цифровой публикации не приписывает без схемы конкретный силовой выход или его полярность.<!-- SEMANTIC:contract:END -->

Публикация сначала объединяет три результата со state bytes, сохраняя
неуказанные биты. При validity marker бит второго результата заменяет один
целевой бит первого байта; первый и третий результаты заменяют два целевых
бита второго байта. Два configuration gates затем могут переопределить
целевой бит второго байта значением из третьего бита первого либо очистить
отдельный бит первого байта.

На уровне записей SFR формируются два кадра по 16 тактов: команды `0xF0` и
`0xFF`, каждая с последующим соответствующим state byte; каждый байт
передаётся старшим битом вперёд на data-выводе с импульсом clock. Chip-select
сбрасывается для первого кадра, между группами переводится high/low и после
второй группы остаётся high. Это контракт цифровой последовательности в
исходнике, а не доказательство принятия команды драйвером или состояния
нагрузки. До привязки платы и совместимого драйверного профиля нельзя
назначать отдельные биты вентилятору, лампе, насосу или нагревателю.

Статическая композиция main path: исходное состояние может публиковаться до
оценивания слотов; после оценивания вторая передача вызывается только при
наличии хотя бы одного обновления. Это различие обязательно для будущего
логгера: снятие только первой передачи не показывает свежий результат.
Частота вызова и гарантированная задержка остаются неизвестны.

### `SPEC-output-005` — диагностическое чтение драйвера

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Диагностический путь выбирает и считывает доступные состояния драйвера, переводит их в внутренние status fields и следует определённым error/return ветвям. Источник не доказывает аналоговое измерение сопротивления нагрузки или универсальный физический диагноз.<!-- SEMANTIC:contract:END -->

#### Source-defined поток диагностики

1. `RESET_0` обнуляет диагностический счётчик `XDATA[0xF804]` и каждый
   проход увеличивает его. При достижении `0x32` счётчик обнуляется и
   устанавливается `RAM_29.1`; следовательно, это импульс планирования, а не
   конфигурационная галочка и не измерение времени.
2. До блока диагностики caller проверяет `RAM_29.4` и `RAM_29.5`: если хотя
   бы один установлен, блок пропускается. В противном случае он вызывается,
   но чтение выполняется только при установленном `RAM_29.1`.
3. `READ_DIAG_DA10` считывает четыре последовательных байта через `P5.5`,
   формирует тактирование `P5.4`, выдаёт биты через `P5.3` и переключает
   `P9.7` между двумя группами. Результаты записываются по порядку в
   `XDATA[0xF9CB]`, `[0xF9CA]`, `[0xF9CC]`, `[0xF9CD]`. Это точное описание
   firmware-последовательности; оно само по себе не удостоверяет фронт
   выборки или электрическую полярность конкретной микросхемы.
4. После чтения проверяется точная `.j7`-опция `CODE[0x5F00].0` —
   «Моментный РХХ (пины 10 и 46) - требуется доработка ЭБУ». При нуле
   вызывается `DIAG_SSM`; при единице этот вызов пропускается. В обоих случаях
   затем вызывается `DIAG_DEVICE`.
5. `DIAG_DEVICE` обнуляет два текущих байта статусов `XDATA[0xF9C4]` и
   `[0xF9C5]`, оставляет старшую тетраду `[0xF9C6]` и формирует новые признаки
   из считанных пар. Значение пары кодируется двумя битами: `00`, `01`, `10`
   или `11`.

| Источник и пара | `00` | `01` | `10` | `11` |
|---|---|---|---|---|
| `F9CA[5:4]` | `F9C4.4` | `F9C4.0` | `F9C5.0` | нет признака |
| `F9CA[3:2]` | `F9C4.5` | `F9C4.1` | `F9C5.1` | нет признака |
| `F9CA[1:0]` | `F9C4.6` | `F9C4.2` | `F9C5.2` | нет признака |
| `F9CA[7:6]` | `F9C4.7` | `F9C4.3` | `F9C5.3` | нет признака |

Если весь `F9CA` равен `0xFF`, разбор этих четырёх пар пропускается. Для
`F9CD[5:4]` значение `11` также пропускается; значения `00`, `01` и `10`
устанавливают общий признак `F9C5.4` и соответственно `F9C5.6`, `F9C5.5`
или `F9C5.7`. Эти внутренние биты не имеют доказанных в firmware имён
внешних каналов; не следует переименовывать их в «насос», «вентилятор» или
другую нагрузку без отдельного соответствия.

6. Диагностика реле насоса выбирает пару по `.j7`-опции
   `CODE[0x5F00].2` — «ЭБУ Калина (реле вентилятора и БН)»: при единице это
   `F9CB[3:2]`, иначе `F9CD[7:6]`. Для пары `11` очищается счётчик
   `F9CF`; для `00`, `01` и `10` он увеличивается. При достижении порога
   «Период диагностики реле бензонасоса» (`CODE[0x5FB8]`) устанавливается
   соответственно `F9C6.2` для `00` либо `F9C6.1` для `01/10`.
7. В исходнике есть отдельная ветвь, которая могла бы установить `F9C6.3`,
   но фактически проверяет недостижимое для выбранной пары значение `0x20`:
   допустимы только `0x00/0x04/0x08/0x0C` при опции «ЭБУ Калина» и
   `0x00/0x40/0x80/0xC0` без неё. Кроме того, проверка для опции «ЭБУ Калина»
   перезаписывается следующей инструкцией сравнения. Поэтому в этом пути
   `F9C6.3` не устанавливается; спецификация фиксирует фактический код, а не
   предполагаемое назначение ветви.
8. Диагностика реле вентилятора рассматривает `F9CC[7:6]`: при `11`
   очищается счётчик `F9D0`, иначе он увеличивается; при достижении
   «Период диагн. реле вентилятора охлаждения» (`CODE[0x5FB9]`)
   устанавливается `F9C6.0`. Диагностика нагревателя рассматривает
   `F9CB[1:0]`: `11` очищает счётчик `F9C0` и сбрасывает `RAM_22.3`, иные
   значения увеличивают счётчик, а при достижении «Период диагностики
   нагревателя ДК» (`CODE[0x5F99]`) устанавливают `RAM_22.3`.
9. Затем статусные байты маскируются и объединяются с накопленными байтами:
   `F9C4 AND CODE[0x5FB0]` OR `F4CF`, `F9C5 AND CODE[0x5FB1]` OR `F4D0`,
   `F9C6 AND CODE[0x5FB2]` OR `F4D1`. Таким образом, source-defined consumer
   есть: результат попадает в три программных байта ошибок через маски `.j7`.
   В этом фрагменте нет прямого выключения выходного канала по принятому
   serial-значению. Числовое соответствие каждого внутреннего бита конкретному
   внешнему выводу или отдельному DTC из исходника не устанавливается.

Доказательства: `source/j7es.asm:7849-7866` (планирующий импульс),
`11835-11943` (caller-gates и объединение статусов), `13407-13445`
(serial-сдвиг/сохранение четырёх байтов), `13508-13861` (декодирование и
счётчики); `source/j7es_data_area.asm:191,223-224` (инициализаторы
периодов). Точные имена опций и периодов сверены с `.j7` crosswalk.

Этот контракт описывает программные serial-пары и внутренние биты до границы
платы. Имена внешних каналов, электрические характеристики и соответствие
битов разъёмам относятся к board map. В просмотренном исходном дереве нет
чтения `P1.4`, поэтому `P1.4` не является входом данного firmware-контракта.

### `SPEC-output-006` — топливный насос и граница аппаратного выхода

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Контракт разделяет логическое состояние насоса/реле, программную публикацию запроса и физическое назначение выходного канала. Source-defined команды и gates описаны; полярность, ток и поведение подключённой нагрузки не следуют из одного кода.<!-- SEMANTIC:contract:END -->

Для одной схемной ревизии существует кандидатный путь `P9.1/CC11` → вход
параллельного управления `OUT4` драйвера → XP1.70. Эта цепь не подтверждена
как соответствие установленной платы референсному BIN. Источниковая проверка
32 прямых записей latch оставила P9.1 latch bit низким после reset; это не
определяет напряжение альтернативного CC11 вывода. Отдельный startup serial
кадр только условно декодируется в запрос `OUT4`; CS framing, фиксация кадра,
parallel IN4, активная полярность реле и физическое напряжение не измерены.

Поэтому источник не устанавливает состояние насоса, длительность prime,
использование CHM 100/1000-ms групп или диагностическую реакцию. Не выводить
управление насосом из injector cutoff, serial-трафика без подтверждённого
кадра или latch snapshot без alternate-function pin trace.

## Сквозные проверки и блокеры

`HEATER-01`, `FUELPUMP-01`, `DRIVERDIAG-01` и `SAFE-01` остаются на исходных
статусах. Source-oracle примеры и динамические acceptance-требования
разделены в `vectors.json`. Не повышать сценарий за совпадение с CHM,
source-only call site, схемный netlist или модельный кадр.

Открытые вопросы `OQ-OUT-001..008` требуют: идентифицировать входы/выходы
на точной ревизии; измерить heater cadence и переходы; подтвердить ADC4
caller/consumer; прогнать equality/carry края evaluator; доказать natural
entry и повторяемость; проверить точные serial edges/CS; установить
diagnostic bit mapping и безопасную реакцию; и проследить насос через
альтернативный CC11 выход и нагрузку.

<!-- BEGIN GENERATED FUNCTION SKELETONS -->

> Автоматические каркасы из reset/vector CFG. Крупные функции при наличии конфигурации разделяются на адресные sub-spec-item; список branch-блоков и аппаратных ресурсов вычисляется по машинным индексам.

---
id: SPEC-output-007
module: output-drivers
tier: A-core
status: locked
address_bin: 0x4666
address_listing: 0x4666
source_file: ../../../../j7esa-v0.4.9-git/source/j7es_out_pin.asm
reference_name: OUT_PIN_PROCESS
openj7_name: MOD00_FN4666
parent: null
depends_on: [SPEC-output-003]
sfrs: [ACC, B, F1, PSW, P5, P9]
vars: [XDATA_F999, IDATA_20, IDATA_49, IDATA_55, IDATA_57, IDATA_5E]
tables: [CODE_5EF9, CODE_6090, CODE_5F0A, CODE_5F10, CODE_63D3]
---
### `SPEC-output-007` — CFG-контракт оценивания трёх выходных дескрипторов

- Function ID: `MOD00_FN4666`
- CFG Functions: `MOD00_FN4666`
- Entry: `0x4666`
- Tier: A
- Status: locked
- Complexity: complex
- Source evidence: pinned `source/j7es_out_pin.asm`, entry `0x4666`, SHA-256 `2CBD6F49E5B5592A81AA829B5AC22855B2EF1143241F1F5845392DA99ACD72AB`.
- Listing evidence: `docs/spec/_generated/asem-candidate.lst`, symbol row 14136, entry PC `0x4666`; first instruction `MOV R0,#0`.
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, entry PC `0x4666`, bytes `78 00`.
- Vectors ref: `CFG-MOD00_FN4666-BB_466A-TAKEN`, `CFG-MOD00_FN4666-BB_466A-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_466D-TAKEN`, `CFG-MOD00_FN4666-BB_466D-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_4674-TAKEN`, `CFG-MOD00_FN4666-BB_4674-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_467C-TAKEN`, `CFG-MOD00_FN4666-BB_467C-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_467F-TAKEN`, `CFG-MOD00_FN4666-BB_467F-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_4687-TAKEN`, `CFG-MOD00_FN4666-BB_4687-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_4692-TAKEN`, `CFG-MOD00_FN4666-BB_4692-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_469E-TAKEN`, `CFG-MOD00_FN4666-BB_469E-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46A8-TAKEN`, `CFG-MOD00_FN4666-BB_46A8-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46AB-TAKEN`, `CFG-MOD00_FN4666-BB_46AB-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46B5-TAKEN`, `CFG-MOD00_FN4666-BB_46B5-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46B9-TAKEN`, `CFG-MOD00_FN4666-BB_46B9-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46BC-TAKEN`, `CFG-MOD00_FN4666-BB_46BC-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46C3-TAKEN`, `CFG-MOD00_FN4666-BB_46C3-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46C7-TAKEN`, `CFG-MOD00_FN4666-BB_46C7-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46D5-TAKEN`, `CFG-MOD00_FN4666-BB_46D5-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46DA-TAKEN`, `CFG-MOD00_FN4666-BB_46DA-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46E3-TAKEN`, `CFG-MOD00_FN4666-BB_46E3-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46E7-TAKEN`, `CFG-MOD00_FN4666-BB_46E7-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_46F4-TAKEN`, `CFG-MOD00_FN4666-BB_46F4-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_4710-TAKEN`, `CFG-MOD00_FN4666-BB_4710-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_471F-TAKEN`, `CFG-MOD00_FN4666-BB_471F-FALLTHROUGH`, `CFG-MOD00_FN4666-BB_472A-TAKEN`, `CFG-MOD00_FN4666-BB_472A-FALLTHROUGH`, `OUTPIN-CJNE-EQUAL-CY0`, `OUTPIN-CJNE-EQUAL-CY1`, `OUTPIN-LOWER-CJNE-EQUAL-CY0`, `OUTPIN-LOWER-CJNE-EQUAL-CY1`.
#### user_summary
Обрабатывает три выходных слота и обновляет только их биты в общей маске; внешняя реакция драйвера этим локальным контрактом не подтверждена.
- CFG branch scope: 0x4666..0x4735
- SFR/биты: ACC@0xE0, B@0xF0, F1@0xD1, PSW@0xD0, bit0@0xE0, bit1@0xE1, bit2@0xE2, bit3@0xE3, bit4@0xE4, bit7@0xE7
- Переменные: MOD00_VAR20@IDATA:0x20, MOD00_VAR49@IDATA:0x49, MOD00_VAR55@IDATA:0x55, MOD00_VAR57@IDATA:0x57, MOD00_VAR5E@IDATA:0x5E
- Таблицы: AUTO_CODE_5EF9@0x5EF9 size?=17, AUTO_CODE_5F0A@0x5F0A size?=6, AUTO_CODE_5F10@0x5F10 size?=6, AUTO_CODE_63D3@0x63D3 size?=256
- Вызовы: 0x4670→0x4735
- Ветви CFG области: BB_466A -> 0x4674; BB_466D -> 0x4673; BB_4674 -> 0x466A; BB_467C -> 0x46B9; BB_467F -> 0x4692; BB_4687 -> 0x46F2; BB_4692 -> 0x4710; BB_469E -> 0x46A8; BB_46A8 -> 0x4710; BB_46AB -> 0x46B5; BB_46B5 -> 0x4710; BB_46B9 -> 0x46E7; BB_46BC -> 0x46C3; BB_46C3 -> 0x46C7; BB_46C7 -> 0x46D5; BB_46D5 -> 0x4710; BB_46DA -> 0x46E3; BB_46E3 -> 0x4710; BB_46E7 -> 0x46F4; BB_46F4 -> 0x4733; BB_4710 -> 0x471F; BB_471F -> 0x472A; BB_472A -> 0x4733

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->`MOD00_FN4666` — машинная реализация трёхслотового оценивателя из
[`SPEC-output-003`](#spec-output-003--оценивание-трёх-выходных-дескрипторов).
На входе — три дескриптора `CODE[0x5EF9..0x5EFB]`, текущая маска состояния
`XDATA[0xF999]` и только выбранные дескриптором координаты/гейты: `TWAT`,
`XDATA[0xF93B]`, `XDATA[0xF952]`, `RPM`, `ENGINE_SPEED_RUNTIME`, `ENGINE_SPEED_THROTTLE_COORDINATE`,
`XDATA[0xF89A]`, `IDATA[0x5E]`, флаги `IDATA[0x1A/0x1B/0x22/0x23]` и
таблицы `CODE[0x6090..0x6092]`, `CODE[0x5F0A..0x5F15]`,
`CODE[0x63D3..0x64D2]`. Результат каждого слота изменяет только его бит в
`XDATA[0xF999]`; слот 2 также устанавливает validity bit 7. Счётчик `R1`
отличает фактические публикации от пропусков/удержаний. При `R1!=0` вызывается
`MOD00_FN4735` (`0x4735`), иначе helper не вызывается. Инженерные единицы
координат и физическая принадлежность слотов не выводятся из этого интерфейса.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Просмотреть ровно три дескриптора CODE[0x5EF9..0x5EFB], начиная с индекса 0. `BR-001`: условие дескриптор равен нулю; taken → шаг 6 и пропустить слот; fallthrough → шаг 2. Побочные эффекты: читаются CODE-дескрипторы; счётчик публикаций начинается с нуля.
2. Для ненулевого дескриптора выбрать первый включённый типовой бит в порядке 0, 1, 2, 3. `BR-002`: условие тип задан; taken → шаг 3; fallthrough → шаг 6 и перейти к следующему слоту. Побочные эффекты: состояние XDATA пока не меняется.
3. Тип 0 обрабатывает gate, координату и верхний/нижний пороги; тип 1 ограничивает индекс RPM-строки диапазоном 0..5 и сравнивает RPM с шестью парами порогов; типы 2 и 3 получают новое значение индексированным lookup. Точные калибровочные границы определены в SPEC-output-003. Побочные эффекты: таблицы и координаты только читаются.
4. Для порогового маршрута `BR-003`: условие значение находится в deadband; taken → шаг 6 и сохранить прежнее состояние; fallthrough → вычислить кандидата и перейти к шагу 5. Для lookup публиковать выбранный бит, включая ноль. Если новое состояние не определено для текущего слота, оставить его прежним. Побочные эффекты: вычисляется кандидат одного слота.
5. `BR-004`: условие новое состояние определено; taken → заменить соответствующий бит актуального XDATA[0xF999] и перейти к шагу 6; fallthrough → шаг 6 без записи. Для второго слота дополнительно установить бит достоверности 7. Побочные эффекты: меняется только выбранный бит состояния и предусмотренный флаг достоверности.
6. Перейти к следующему из трёх слотов. После завершения `BR-005`: условие обновился хотя бы один слот; taken → шаг 6 для общей публикации через MOD00_FN4735; fallthrough → возврат без общей публикации. Побочные эффекты: счётчик изменений определяет необходимость общей публикации.
<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Функция вызывается обычным foreground-путём
из `MOD00_FNDF24` по адресу `0x465D` после публикации портовых снимков и вызова
`MOD00_FN4735`, перед `MOD00_FNE815` и возвратом к планировщику. Обязательность
вызова зависит от обычной ветви без reset-request; это не доказывает, что
каждый дескриптор ненулевой или что каждый пороговый маршрут активен. Естественная
cadence и точная конфигурация трёх BIN-дескрипторов остаются в `OQ-OUT-005`.
Численные границы и полный reset-started проход ещё не измерены.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->`MOD00_FN4666` и его диапазон CFG привязаны к
`MOD00_FN4666` в pinned source; `MOD00_FNDF24` вызывает entry `0x4666`, а
внутренний вызов `0x4670→0x4735` соответствует публикации объединённого
состояния. Это source/BIN linkage, не утверждение о внешнем драйвере или
сигнале на ножке. Source-derived контракт `SPEC-output-003` reviewed;
isolated equality probes проверяют два `CJNE` при равных операндах и обоих
входных CY, но не полный естественный проход evaluator или реальные пороги
активной конфигурации.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->46 measured Keil C509-L reference-BIN
instruction-level probes cover taken and fall-through successors for all 23
conditional branch sites in the declared CFG scope. Four additional isolated
probes test equal operands at both RPM `CJNE` instructions with incoming CY=0
and CY=1; all four finish with CY=0. The vectors establish local instruction
behavior, not natural foreground reachability, full descriptor evaluation,
real active calibration limits, output-driver acceptance, or physical cadence.
Clock configuration is 16 MHz to match the confirmed Январь 7.2 family
nominal; these probes are not timing measurements.<!-- SEMANTIC:vectors:END -->

---
id: SPEC-output-008
module: output-drivers
tier: A-core
status: locked
address_bin: 0xB238
address_listing: 0xB238
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_B090
openj7_name: MOD00_FNB238
parent: null
depends_on: []
sfrs: [P5, P9]
vars: []
tables: []
---
### `SPEC-output-008` — очистка выходного latch и два P9.7 strobes

- Function ID: `MOD00_FNB238`
- Tier: A-core
- Status: locked
- Complexity: trivial
- CFG Functions: `MOD00_FNB238`
- CFG scope: branchless leaf `0xB238..0xB246` (end-exclusive)
- Source evidence: pinned `source/j7es.asm`, address window `0xB090`, lines 13394–13401, source SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`.
- Listing evidence: `docs/spec/_generated/asem-candidate.lst`, symbol row 28123, entry PC `0xB238`; body row 28124 begins `C2 FC`.
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, PC `0xB238`, bytes `C2 FC`.
- Vectors ref: `OUTPUT-PORT-LATCH-CLEAR-KEIL-20261103`.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
Шесть инструкций очищают `P5.4`, выполняют два одинаковых `P9.7` перехода
low→high и возвращаются. Вектор C509-L показывает конечные latch values
`P5=0xEF`, `P9=0xFF` при входе обоих регистров `0xFF`. Это лишь состояние SFR
в симуляторе; роль нагрузки, электрический фронт и связь с физическим выводом
этим не доказаны.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Очистить `P5.4`. Побочные эффекты: `P5[4]=0`; другие порты не меняются.
2. Дважды очистить защёлку `P9.7`, затем установить её. Побочные эффекты:
   после каждого прохода `P9.7=1`; остальные биты `P9` не меняются.
3. Вернуть управление вызывающему коду. Побочные эффекты: новых записей нет;
   адрес возврата снимается со стека.
<!-- SEMANTIC:algorithm:END -->

#### Условия вызова и пределы
<!-- SEMANTIC:conditions:BEGIN -->
Функция вызывается из reset-copy пути; измеренная entry-seeded Keil-проба
подтвердила итоговые latch bytes. Промежуточные переходы и их временной интервал
не снимались, а electrical/pin-level действие остаётся вне контракта.
<!-- SEMANTIC:conditions:END -->

#### user_summary
Локальная функция сбрасывает P5.4 и выдаёт два программных коротких перехода на latch P9.7.

---
id: SPEC-output-009
module: output-drivers
tier: A-core
status: locked
address_bin: 0xDFBD
address_listing: 0xDFBD
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_EA81
openj7_name: MOD00_FNDFBD
parent: null
depends_on: []
sfrs: [ACC, P5, PSW]
vars: [R3]
tables: []
---
### `SPEC-output-009` — передача байта через P5.3 с P5.4 strobe

- Function ID: `MOD00_FNDFBD`
- Tier: A-core
- Status: locked
- Complexity: medium
- CFG Functions: `MOD00_FNDFBD`
- CFG branch scope: `0xDFBD..0xDFC9`
- Source evidence: pinned `source/j7es.asm`, address window `0xEA81`, lines 20024–20036, source SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`.
- Listing evidence: `docs/spec/_generated/asem-candidate.lst`, symbol row 37758, entry PC `0xDFBD`; body row 37760 begins `7B 08`.
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, PC `0xDFBD`, bytes `7B 08`.
- Vectors ref: `OUTPUT-SERIAL-SHIFT-KEIL-20261103-00`, `OUTPUT-SERIAL-SHIFT-KEIL-20261103-A5`, `OUTPUT-SERIAL-SHIFT-KEIL-20261103-FF`.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
Вход `A` передаётся старшим битом вперёд в восемь итераций: `RLC A` помещает
текущий bit 7 в `CY`, затем значение `CY` записывается в `P5.3`; после этого
`P5.4` устанавливается и очищается. `R3` задаёт ровно восемь слотов. На выходе
обновлены `A`, `R3`, `CY`, `P5.3/P5.4`; памяти данных функция не касается.
Внешний приём данных и электрический смысл strobe не подтверждены.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Установить `R3=8`. Побочные эффекты: рабочий счётчик цикла получает восемь.
2. Передать очередной старший бит `A` через перенос в `P5.3`, а `P5.4`
   кратковременно установить и очистить. Побочные эффекты: сдвигается рабочий
   байт `A`, обновляются `CY` и защёлки `P5.3/P5.4`.
3. Повторить шаг 2 до исчерпания счётчика. Побочные эффекты: на каждой
   итерации уменьшается `R3`, всего выполняется восемь выходных слотов.
   BR-001 `@0xDFC6`: условие `R3!=0`; taken → `шаг 2`, fallthrough → `шаг 4`.
4. Вернуть управление вызывающему коду. Побочные эффекты: адрес возврата
   снимается со стека; дополнительной записи RAM/XDATA нет.
<!-- SEMANTIC:algorithm:END -->

#### Условия вызова и пределы
<!-- SEMANTIC:conditions:BEGIN -->
Три measured entry-seeded пробы используют разные байты `A`; отдельные branch
vectors проверяют обе стороны `DJNZ R3`. Они подтверждают локальную передачу
битов в SFR, но не естественную частоту кадров, handshake драйвера или сигнал
на физической ножке.
<!-- SEMANTIC:conditions:END -->

#### user_summary
Функция последовательно выводит восемь битов A на P5.3 и обрамляет каждый бит программным импульсом P5.4.

---
id: SPEC-output-010
module: output-drivers
tier: A-core
status: locked
address_bin: 0x4735
address_listing: 0x4735
source_file: ../../../../j7esa-v0.4.9-git/source/j7es_out_pin.asm
reference_name: SET_OUT_PIN_STATE
openj7_name: MOD00_FN4735
parent: null
depends_on: [SPEC-output-007, SPEC-output-009]
sfrs: [ACC, B, DPTR, P9, PSW]
vars: [XDATA_F999, XDATA_F9A7, XDATA_F9A8]
tables: [ROMTAB_5F00, ROMTAB_5F03]
---
### `SPEC-output-010` — сведение output-state bytes и serial-публикация

- Function ID: `MOD00_FN4735`
- Tier: A-core
- Status: locked
- Complexity: complex
- CFG Functions: `MOD00_FN4735`
- CFG branch scope: `0x4735..0x479D`
- Source evidence: pinned `source/j7es_out_pin.asm`, entry `0x4735`, lines 171–232, source SHA-256 `2CBD6F49E5B5592A81AA829B5AC22855B2EF1143241F1F5845392DA99ACD72AB`.
- Listing evidence: `docs/spec/_generated/asem-candidate.lst`, symbol row 14305, entry PC `0x4735`; body row 14307 begins `90 F9 99`.
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, PC `0x4735`, bytes `90 F9 99`.
- Vectors ref: `OUTPUT-STATE-PUBLISH-KEIL-20261103-ZERO`, `OUTPUT-STATE-PUBLISH-KEIL-20261103-VALID`, `OUTPUT-STATE-PUBLISH-KEIL-20261103-ALL-BITS`, `CFG-MOD00_FN4735-BB_4735-TAKEN`, `CFG-MOD00_FN4735-BB_4735-FALLTHROUGH`, `CFG-MOD00_FN4735-BB_4747-TAKEN`, `CFG-MOD00_FN4735-BB_4747-FALLTHROUGH`, `CFG-MOD00_FN4735-BB_4769-TAKEN`, `CFG-MOD00_FN4735-BB_4769-FALLTHROUGH`.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
Функция читает `XDATA[0xF999]` как агрегированную маску. При `bit7=1` она
переносит бит 1 маски в bit 5 `0xF9A7`; всегда переносит bit 0 в bit 7 и bit 2
в bit 5 `0xF9A8`. `CODE[0x5F00].2` условно копирует bit 3 `0xF9A7` в bit 5
`0xF9A8`; `CODE[0x5F03].1` условно очищает bit 3 `0xF9A7`. Далее четыре
значения сериализуются через `MOD00_FNDFBD` с управлением `P9.7`. Меняются
только названные байты `0xF9A7/0xF9A8`, рабочие регистры и `P9`; электрическая
приёмка внешнего драйвера здесь не доказывается.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Считать `XDATA[0xF999]` в рабочий регистр `B`; если bit 7 установлен,
   заменить bit 5 в `XDATA[0xF9A7]` значением bit 1 маски.
   Побочные эффекты: читается маска и условно записывается только `0xF9A7`.
   BR-001 `@0x473B`: условие `ACC.7==0`; taken → `0x4747`, fallthrough → `0x473E`.
2. Перенести `B.0` в bit 7 и `B.2` в bit 5 `XDATA[0xF9A8]`.
   Побочные эффекты: меняются только указанные биты `0xF9A8`.
3. Прочитать `CODE[0x5F00]`; при bit 2=1 скопировать bit 3 `0xF9A7` в bit 5
   `0xF9A8`, иначе пропустить копирование.
   Побочные эффекты: условно выполняется одна read-modify-write `0xF9A8`.
   BR-002 `@0x4759`: условие `ACC.2==0`; taken → `0x4769`, fallthrough → `0x475C`.
4. Прочитать `CODE[0x5F03]`; при bit 1=1 очистить bit 3 `0xF9A7`, иначе
   сохранить его, затем подготовить serial-публикацию.
   Побочные эффекты: условно меняется только `0xF9A7.3`; загружается команда
   публикации.
   BR-003 `@0x476E`: условие `ACC.1==0`; taken → `0x4778`, fallthrough → `0x4771`.
5. Выдать стартовый шаблон и байт `0xF9A7` через `MOD00_FNDFBD`, установить
   `P9.7`, повторить для второго шаблона и байта `0xF9A8`, затем вернуться.
   Побочные эффекты: helper временно меняет `P5.3/P5.4`; текущая функция
   управляет `P9.7`; состояние `0xF9A7/0xF9A8` только читается на этом шаге.
<!-- SEMANTIC:algorithm:END -->

#### Условия вызова и пределы
<!-- SEMANTIC:conditions:BEGIN -->
Три state vectors проверяют zero/valid/all-bits маски; шесть measured branch
vectors покрывают taken/fallthrough трёх условных сайтов. Это direct-entry
state/branch evidence. Естественная cadence, фактическая конфигурация флагов и
пороговые маршруты evaluator остаются отдельными OQ; serial bytes не являются
доказательством внешней защёлки или физического состояния выхода.
<!-- SEMANTIC:conditions:END -->

#### user_summary
Функция объединяет маску в два выходных байта с учётом feature bits и отправляет их по внутреннему serial-пути.

---
id: SPEC-output-011
module: output-drivers
tier: A-core
status: locked
address_bin: 0xE80F
address_listing: 0xE80F
source_file: ../../../../j7esa-v0.4.9-git/source/j7es_funcs.asm
reference_name: SET_START_FW_VARIANT
openj7_name: MOD00_FNE80F
parent: null
depends_on: []
sfrs: [ACC, PSW, P6, DPTR]
vars: [XDATA_F843]
tables: []
---
### `SPEC-output-011` — публикация стартового выбора варианта

- Function ID: `MOD00_FNE80F`
- Tier: A-core
- Status: locked
- Complexity: medium
- CFG Functions: `MOD00_FNE80F`
- CFG branch scope: `0xE80F..0xE853` (end-exclusive)
- Source evidence: pinned `source/j7es_funcs.asm`, entry `0xE80F`, lines 104–108, SHA-256 `8EFDD5182141AC460FE086ADEE3D034825A1FB7BE61EE7A53D6679F8927F4DFA`.
- Listing evidence: `docs/spec/_generated/asem-candidate.lst`, symbol row 39293, entry PC `0xE80F`; first instruction row 39294 is `E5 FA`.
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, PC `0xE80F`, bytes `E5 FA A2 F0 80 24`.
- Vectors ref: `OUTPUT-START-VARIANT-KEIL-20261103-OFF`, `OUTPUT-START-VARIANT-KEIL-20261103-ON`, `OUTPUT-START-VARIANT-KEIL-20261103-BLOCKED`, `CFG-MOD00_FNE80F-BB_E839-TAKEN`, `CFG-MOD00_FNE80F-BB_E839-FALLTHROUGH`.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
Вход — latch `P6.4`. Процедура переносит его значение через carry в bit 0
`XDATA[0xF843]`, затем отражает тот же выбор в `P6.0`; прочие биты `P6`
сохраняются. Этот входной путь не сравнивает старый байт `0xF843` и не читает
`CODE[0x5F03]` или `IDATA[0x2B].0`, которые проверяются другой точкой входа.
Векторы подтверждают только локальный переход в Keil и не доказывают
естественную cadence или назначение внешнего выхода.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать P6.4 и сохранить его логическое значение как стартовый признак выбора. Побочные эффекты: изменяются только рабочие флаги; порт и XDATA пока не меняются.
2. Перейти к общему месту публикации, обходя сравнение старого выбора. Записать нормализованное значение 0 или 1 в XDATA[0xF843].0. Побочные эффекты: обновляется байт выбора в XDATA.
3. Проверить сохранённый выбор. **BR-001:** условие — P6.4 равен 1; taken → шаг 4 (установить P6.0), fallthrough → шаг 5 (очистить P6.0). Побочные эффекты: читается сохранённый признак; XDATA уже содержит его нормализованное значение.
4. Установить P6.0, сохранив остальные биты P6, и перейти к шагу 6. Побочные эффекты: меняется только P6.0.
5. Очистить P6.0, сохранив остальные биты P6, и перейти к шагу 6. Побочные эффекты: меняется только P6.0.
6. Выдержать четыре машинных такта задержки и завершить вызов. Побочные эффекты: новых записей в память и порты нет.
<!-- SEMANTIC:algorithm:END -->

#### Условия вызова и пределы
<!-- SEMANTIC:conditions:BEGIN -->
Три state-пробы варьируют `P6.4` и старый `0xF843`; две branch-пробы
подтверждают исходы `JC`. В профиле `P6.4=0` даёт `F843=0` и очищает
`P6.0`; `P6.4=1` даёт `F843=1` и устанавливает `P6.0`. Не измерялись
естественный reset caller, внешняя нагрузка, физический pin-level или
временной интервал. Продолжение по адресу `0xE839` частично совместно с
`MOD00_FNE815`, но этот контракт ограничен стартовым входом.
<!-- SEMANTIC:conditions:END -->

#### user_summary
Стартовый путь копирует P6.4 в состояние XDATA F843 и latch P6.0.

---
id: SPEC-output-012
module: output-drivers
tier: A-core
status: locked
address_bin: 0xE815
address_listing: 0xE815
source_file: ../../../../j7esa-v0.4.9-git/source/j7es_funcs.asm
reference_name: SET_FW_VARIANT
openj7_name: MOD00_FNE815
parent: null
depends_on: [SPEC-output-011]
sfrs: [ACC, PSW, B, DPTR, P6]
vars: [IDATA_2B, XDATA_F843, XDATA_F9A7]
tables: [ROMTAB_5F03]
---
### `SPEC-output-012` — смена выбора варианта и коррекция состояния

- Function ID: `MOD00_FNE815`
- Tier: A-core
- Status: locked
- Complexity: medium
- CFG Functions: `MOD00_FNE815`
- CFG branch scope: `0xE815..0xE853` (end-exclusive)
- Source evidence: pinned `source/j7es_funcs.asm`, entry `0xE815`, lines 110–150, SHA-256 `8EFDD5182141AC460FE086ADEE3D034825A1FB7BE61EE7A53D6679F8927F4DFA`.
- Listing evidence: `docs/spec/_generated/asem-candidate.lst`, symbol row 39299, entry PC `0xE815`; first instruction row 39300 is `90 F8 43`.
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, PC `0xE815`, bytes `90 F8 43`.
- Vectors ref: `OUTPUT-SET-VARIANT-KEIL-20261103-UNCHANGED`, `OUTPUT-SET-VARIANT-KEIL-20261103-CLEAR`, `OUTPUT-SET-VARIANT-KEIL-20261103-SET`, `OUTPUT-SET-VARIANT-KEIL-20261103-HIGH-BYTE`, `CFG-MOD00_FNE815-BB_E815-TAKEN`, `CFG-MOD00_FNE815-BB_E815-FALLTHROUGH`, `CFG-MOD00_FNE815-BB_E824-TAKEN`, `CFG-MOD00_FNE815-BB_E824-FALLTHROUGH`, `CFG-MOD00_FNE815-BB_E836-TAKEN`, `CFG-MOD00_FNE815-BB_E836-FALLTHROUGH`.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
Входной выбор — `(P6 >> 4) & 1`, но XOR-сравнение выполняется со всем
прочитанным байтом `XDATA[0xF843]`, а не только с bit 0. При нулевом XOR
дальнейшие обновления пропускаются. При изменении читается
`CODE[0x5F03]`; кодовый bit 1 совместно с инверсией `IDATA[0x2B].0` может
установить bit 3 `XDATA[0xF9A7]`. Затем в `0xF843.0` и `P6.0` публикуется
инверсия старого `0xF843.0`, а не непосредственно новый запрос `P6.4`.
В закреплённом BIN `CODE[0x5F03]=0`, поэтому set-bit ветвь gated и не
достигается при обычном входе этой функции; её ветвление проверено отдельными
instruction-edge probes. Естественный caller/output contract не заявляется.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать старый байт XDATA[0xF843], извлечь P6.4 и сравнить его с сохранённым выбором. `BR-001`: условие значения совпадают; taken → возврат без записи; fallthrough → шаг 2. Побочные эффекты: изменяются только рабочие значения сравнения.
2. При различии значений проверить CODE[0x5F03].1 и инверсию IDATA[0x2B].0. `BR-002`: условие оба разрешающих условия выполнены; taken → шаг 3 с установкой XDATA[0xF9A7].3; fallthrough → шаг 3 без этой записи. Побочные эффекты: условно меняется один бит XDATA[0xF9A7].
3. Записать новое нормализованное значение P6.4 в XDATA[0xF843].0. `BR-003`: условие новое значение равно 1; taken → шаг 4 после установки P6.0; fallthrough → шаг 4 после очистки P6.0, сохранив остальные биты порта. Побочные эффекты: обновляются XDATA[0xF843] и, по ветви, P6.0.
4. Выдержать четыре машинных такта задержки и вернуть управление. Побочные эффекты: дополнительных записей RAM, XDATA и портов нет.
<!-- SEMANTIC:algorithm:END -->

#### Условия вызова и пределы
<!-- SEMANTIC:conditions:BEGIN -->
Четыре direct-entry state-вектора проверяют equal, old=1→new=0,
old=0→new=1 и старый байт `XDATA[0xF843]=0x80` при запросе 0. В последнем
случае XOR со всем старым байтом ненулевой: измерено обновление до
`XDATA[0xF843]=1`, `P6=1`, при сохранённом рабочем `B=0x80`; сравнение
только bit 0 дало бы ранний выход и не совпало бы с BIN. Шесть
instruction-edge vectors покрывают обе стороны всех трёх условных сайтов.
Крайний fallthrough `BR-002` искусственно засеян непосредственно перед
инструкцией: его нельзя трактовать как естественно достижимый при байте
`CODE[0x5F03]=0`. Не измерены естественный вызов, семантика профиля,
внешняя нагрузка и физическое состояние вывода.
<!-- SEMANTIC:conditions:END -->

#### user_summary
При изменении выбора процедура обновляет сохранённый вариант и latch P6.0; при совпадении ничего не меняет.

<!-- END GENERATED FUNCTION SKELETONS -->

---
id: SPEC-output-013
module: output-drivers
tier: A-core
status: locked
address_bin: 0x47CE
address_listing: null
source_file: null
reference_name: null
openj7_name: MOD00_FN47CE
parent: null
depends_on: []
sfrs: [ACC, PSW, B, P1]
vars: []
tables: []
---
### `SPEC-output-013` — линейный перенос байта через P1.0

- Function ID: `MOD00_FN47CE`
- Tier: A-core
- Status: locked
- Complexity: medium
- CFG Functions: `MOD00_FN47CE`
- CFG branch scope: `0x47CE..0x4825` (end-exclusive; 53 instructions, 1 block, no conditional edges)
- Evidence profile: BIN-only
- Source evidence: not available; no function body is present in the pinned source snapshot.
- Listing evidence: not used; this contract is derived from the pinned reference BIN only.
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; range `0x47CE..0x4824`, 87 bytes, SHA-256 `D421310DA8520748AE15A875C1D2B18B17003DCE83CCE46E0A0A1AF3540329BA`.
- Vectors ref: `OUTPUT-PORT-SERIALIZE-MEASURED-00`, `OUTPUT-PORT-SERIALIZE-MEASURED-A5`, `OUTPUT-PORT-SERIALIZE-MEASURED-FF`, `OUTPUT-PORT-SERIALIZE-KEIL-20261103-00`, `OUTPUT-PORT-SERIALIZE-KEIL-20261103-A5`, `OUTPUT-PORT-SERIALIZE-KEIL-20261103-FF`.

#### Contract
<!-- SEMANTIC:contract:BEGIN -->
Входные данные — байт `B` и текущее значение `P1`. Процедура выдаёт биты
`B.7..B.0` по порядку через `P1.0`, перед каждым битом устанавливая и затем
сбрасывая `P1.1`; прочие биты `P1` сохраняются. `P1.7` очищается в начале и
устанавливается перед возвратом. Итог: `P1 = (P1_in & 0x7C) | 0x80 | (B & 1)`;
`B` сохраняется, `PSW.CY=B.0`, остальные флаги PSW не меняются. Это точный
цифровой контракт BIN, а не назначение внешнего протокола, драйвера или нагрузки.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Сохранить исходные биты `P1[6:2]` и очистить `P1.7`, не меняя входной байт `B`. Побочные эффекты: изменяется только `P1.7`; биты `P1[6:2]` и `B` сохраняются.
2. Передать `B.7`: поднять `P1.1`, выставить `B.7` на `P1.0`, затем опустить `P1.1`. Побочные эффекты: на `P1.0` появляется старший бит; после шага `P1.1=0`.
3. Передать `B.6` тем же порядком: поднять `P1.1`, выставить `B.6` на `P1.0`, затем опустить `P1.1`. Побочные эффекты: на `P1.0` появляется бит 6; после шага `P1.1=0`.
4. Передать `B.5` тем же порядком. Побочные эффекты: на `P1.0` появляется бит 5; после шага `P1.1=0`.
5. Передать `B.4` тем же порядком. Побочные эффекты: на `P1.0` появляется бит 4; после шага `P1.1=0`.
6. Передать `B.3` тем же порядком. Побочные эффекты: на `P1.0` появляется бит 3; после шага `P1.1=0`.
7. Передать `B.2` тем же порядком. Побочные эффекты: на `P1.0` появляется бит 2; после шага `P1.1=0`.
8. Передать `B.1` тем же порядком. Побочные эффекты: на `P1.0` появляется бит 1; после шага `P1.1=0`.
9. Передать `B.0` тем же порядком. Побочные эффекты: `P1.0=B.0`; после шага `P1.1=0`.
10. Установить `P1.7` и вернуть управление. Побочные эффекты: итоговый порт равен `(P1_in & 0x7C) | 0x80 | (B & 1)`; прочие SFR и память не меняются.
<!-- SEMANTIC:algorithm:END -->

#### Условия измерения и ограничения
<!-- SEMANTIC:conditions:BEGIN -->
Три уникальных entry-seeded пробы задавали `(B,P1)=(00,55),(A5,AA),(FF,00)`;
наблюдались соответственно `P1= D4,A9,81`, неизменный `B`, CY `0,1,1`,
PC `0xFF004824` и 60 Keil states. Повторные пробы с теми же входами дали
идентичные значения. Здесь измерен полный линейный путь до RET; естественный
caller, физический вывод, внешний serial protocol и реакция подключённого
драйвера не квалифицированы. Keil states не являются временем ЭБУ.
<!-- SEMANTIC:conditions:END -->

#### user_summary
BIN-only контракт: байт проходит MSB-first через `P1.0` с импульсами `P1.1`; перед возвратом устанавливается `P1.7`.

<!-- END BIN-ONLY SPEC ITEMS -->

---
id: SPEC-ff-49DC
module: output-drivers
tier: A-core
status: locked
address_bin: 0x49DC
address_listing: 0x49DC
source_file: j7es_etm.asm
reference_name: CALC_ETM_PWM_PARAM
openj7_name: MOD00_FN49DC
parent: null
depends_on: []
sfrs: ["ACC", "B"]
vars: ["direct-data-0x00", "direct-data-0x01", "direct-data-0x66", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-ff-49DC` — Выходной обработчик 0x49DC

- Function ID: `MOD00_FN49DC`
- Entry: `0x49DC`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0x49DC..0x4A6C`
- Входы/выходы машинного профиля: чтение: ACC(0xE0), B(0xF0), SFR-bit-0xE7, direct-data-0x00, direct-data-0x01, direct-data-0x66; запись: ACC(0xE0), B(0xF0), EAL; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAECA, 0xAF08, 0xAFA4, 0xB06C.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0x49DC` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: ACC(0xE0), B(0xF0), SFR-bit-0xE7, direct-data-0x00, direct-data-0x01, direct-data-0x66; запись: ACC(0xE0), B(0xF0), EAL; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAECA, 0xAF08, 0xAFA4, 0xB06C. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать текущую целевую длительность из `XDATA[0xF891]` и нижнюю границу `RAM_66`. По ограничению максимальной скорости закрытия из `CODE[0x6076]` получить новую цель. `BR-001`: условие кандидат ниже `RAM_66`; taken → шаг 1 с нижней границей; fallthrough → шаг 2 с рассчитанной целью. Сохранить выбранную цель в `XDATA[0xF891]`. Побочные эффекты: обновляется `XDATA[0xF891]`; пороговая таблица CODE только читается.
2. Прочитать точку напряжения `XDATA[0xF978]`; получить аддитивную поправку из карты `CODE[0xA2F8]` и мультипликативную из карты `CODE[0xA308]` через `GET_2D_MAP_VALUE_I44`. Побочные эффекты: читаются входная координата и две карты; рабочие значения поправок не публикуются в общую память.
3. Перемножить масштабированные поправки и сложить с учётом знака/переноса. `BR-002`: условие итог ниже 0; taken → шаг 4 с нижним насыщением; fallthrough → шаг 4 с проверкой верхней границы. `BR-003`: условие итог выше 255; taken → шаг 4 с верхним насыщением; fallthrough → шаг 4 без изменения кандидата. Побочные эффекты: промежуточный коэффициент не публикуется как отдельное поле.
4. Преобразовать ограниченный коэффициент в два взаимодополняющих интервала импульса относительно общей длительности `0x41×3`; проверка диапазона выполняется helper-ом `CHK_A_in_R0_R1`, а арифметика — 16-битная. Побочные эффекты: вычисляются два временных интервала; до шага 5 выходные поля не меняются.
5. На время публикации запретить прерывания, записать длительность открытия в `XDATA[0xF8A2..0xF8A3]`, длительность закрытия — в `[0xF8A4..0xF8A5]`, затем восстановить разрешение прерываний. Результат функции — четыре байта длительностей; числового возврата нет. Побочные эффекты: обновляются только четыре выходных байта и кратковременно меняется состояние разрешения прерываний с восстановлением исходного режима.
<!-- SEMANTIC:algorithm:END -->
#### Справочная поблочная трасса (не нормативный алгоритм)
<!-- SEMANTIC:trace:BEGIN -->
1. Блок `BB_49DC` (0x49DC..0x49E6): 0x49DC: MOV DPTR,#0xF891; 0x49DF: MOVX A,@DPTR; 0x49E0: MOV R1,A; 0x49E1: CLR C; 0x49E2: SUBB A,0x66; 0x49E4: JC 0x49FC. `BR-001`: условие `CY=1`; если истинно, taken → `0x49FC`; иначе, fallthrough → `0x49E6`. Побочные эффекты: чтение direct-data-0x66; чтение XDATA через вычисляемый DPTR.
2. Блок `BB_49E6` (0x49E6..0x49F3): 0x49E6: MOV DPTR,#0x6076; 0x49E9: CLR A; 0x49EA: MOVC A,@A+DPTR; 0x49EB: MOV 0xF0,A; 0x49ED: MOV A,R1; 0x49EE: CLR C; 0x49EF: SUBB A,0xF0; 0x49F1: JC 0x49FC. `BR-002`: условие `CY=1`; если истинно, taken → `0x49FC`; иначе, fallthrough → `0x49F3`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC.
3. Блок `BB_49F3` (0x49F3..0x49F8): 0x49F3: CLR C; 0x49F4: SUBB A,0x66; 0x49F6: JC 0x49FC. `BR-003`: условие `CY=1`; если истинно, taken → `0x49FC`; иначе, fallthrough → `0x49F8`. Побочные эффекты: чтение direct-data-0x66.
4. Блок `BB_49F8` (0x49F8..0x49FC): 0x49F8: ADD A,0x66; 0x49FA: SJMP 0x49FE. Переходы CFG: jump → 0x49FE. Побочные эффекты: чтение direct-data-0x66.
5. Блок `BB_49FC` (0x49FC..0x49FE): 0x49FC: MOV A,0x66. Переходы CFG: fallthrough → 0x49FE. Побочные эффекты: чтение direct-data-0x66.
6. Блок `BB_49FE` (0x49FE..0x4A10): 0x49FE: PUSH 0xE0; 0x4A00: MOV DPTR,#0xF891; 0x4A03: MOVX @DPTR,A; 0x4A04: MOV DPTR,#0xF978; 0x4A07: MOVX A,@DPTR; 0x4A08: PUSH 0xE0; 0x4A0A: MOV DPTR,#0xA2F8; 0x4A0D: LCALL 0xB06C. Переходы CFG: fallthrough → 0x4A10, call → 0xB06C. Побочные эффекты: чтение ACC(0xE0); запись XDATA через вычисляемый DPTR; чтение XDATA через вычисляемый DPTR; вызов(ы) 0xB06C.
7. Блок `BB_4A10` (0x4A10..0x4A19): 0x4A10: MOV R0,A; 0x4A11: POP 0xE0; 0x4A13: MOV DPTR,#0xA308; 0x4A16: LCALL 0xB06C. Переходы CFG: fallthrough → 0x4A19, call → 0xB06C. Побочные эффекты: запись ACC(0xE0); вызов(ы) 0xB06C.
8. Блок `BB_4A19` (0x4A19..0x4A25): 0x4A19: POP 0xF0; 0x4A1B: MUL AB; 0x4A1C: RLC A; 0x4A1D: MOV A,0xF0; 0x4A1F: RLC A; 0x4A20: MOV 0xF0,A; 0x4A22: MOV A,R0; 0x4A23: JC 0x4A35. `BR-004`: условие `CY=1`; если истинно, taken → `0x4A35`; иначе, fallthrough → `0x4A25`. Побочные эффекты: чтение B(0xF0); запись B(0xF0).
9. Блок `BB_4A25` (0x4A25..0x4A28): 0x4A25: JB bit 0xE7,0x4A2E. `BR-005`: условие `bit 0xE7=1`; если истинно, taken → `0x4A2E`; иначе, fallthrough → `0x4A28`. Побочные эффекты: чтение SFR-bit-0xE7.
10. Блок `BB_4A28` (0x4A28..0x4A2C): 0x4A28: ADD A,0xF0; 0x4A2A: JNC 0x4A3E. `BR-006`: условие `CY=0`; если истинно, taken → `0x4A3E`; иначе, fallthrough → `0x4A2C`. Побочные эффекты: чтение B(0xF0).
11. Блок `BB_4A2C` (0x4A2C..0x4A2E): 0x4A2C: SJMP 0x4A3C. Переходы CFG: jump → 0x4A3C. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
12. Блок `BB_4A2E` (0x4A2E..0x4A32): 0x4A2E: ADD A,0xF0; 0x4A30: JC 0x4A3E. `BR-007`: условие `CY=1`; если истинно, taken → `0x4A3E`; иначе, fallthrough → `0x4A32`. Побочные эффекты: чтение B(0xF0).
13. Блок `BB_4A32` (0x4A32..0x4A35): 0x4A32: CLR A; 0x4A33: SJMP 0x4A3E. Переходы CFG: jump → 0x4A3E. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
14. Блок `BB_4A35` (0x4A35..0x4A38): 0x4A35: JNB bit 0xE7,0x4A3C. `BR-008`: условие `bit 0xE7=0`; если истинно, taken → `0x4A3C`; иначе, fallthrough → `0x4A38`. Побочные эффекты: чтение SFR-bit-0xE7.
15. Блок `BB_4A38` (0x4A38..0x4A3C): 0x4A38: ADD A,0xF0; 0x4A3A: JNC 0x4A3E. `BR-009`: условие `CY=0`; если истинно, taken → `0x4A3E`; иначе, fallthrough → `0x4A3C`. Побочные эффекты: чтение B(0xF0).
16. Блок `BB_4A3C` (0x4A3C..0x4A3E): 0x4A3C: MOV A,#0xFF. Переходы CFG: fallthrough → 0x4A3E. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
17. Блок `BB_4A3E` (0x4A3E..0x4A45): 0x4A3E: MOV R0,#0x0A; 0x4A40: MOV R1,#0xF5; 0x4A42: LCALL 0xAECA. Переходы CFG: fallthrough → 0x4A45, call → 0xAECA. Побочные эффекты: вызов(ы) 0xAECA.
18. Блок `BB_4A45` (0x4A45..0x4A4E): 0x4A45: MOV 0xF0,A; 0x4A47: MOV R0,#0x41; 0x4A49: MOV R1,#0x03; 0x4A4B: LCALL 0xAF08. Переходы CFG: fallthrough → 0x4A4E, call → 0xAF08. Побочные эффекты: запись B(0xF0); вызов(ы) 0xAF08.
19. Блок `BB_4A4E` (0x4A4E..0x4A59): 0x4A4E: MOV R2,0x00; 0x4A50: MOV R3,0x01; 0x4A52: MOV R0,#0x41; 0x4A54: MOV R1,#0x03; 0x4A56: LCALL 0xAFA4. Переходы CFG: fallthrough → 0x4A59, call → 0xAFA4. Побочные эффекты: чтение direct-data-0x00, direct-data-0x01; вызов(ы) 0xAFA4.
20. Блок `BB_4A59` (0x4A59..0x4A6C): 0x4A59: MOV DPTR,#0xF8A2; 0x4A5C: CLR bit 0xAF; 0x4A5E: MOV A,R2; 0x4A5F: MOVX @DPTR,A; 0x4A60: INC DPTR; 0x4A61: MOV A,R3; 0x4A62: MOVX @DPTR,A; 0x4A63: INC DPTR; 0x4A64: MOV A,R0; 0x4A65: MOVX @DPTR,A; 0x4A66: INC DPTR; 0x4A67: MOV A,R1; 0x4A68: MOVX @DPTR,A; 0x4A69: SETB bit 0xAF; 0x4A6B: RET . Побочные эффекты: запись EAL; запись XDATA через вычисляемый DPTR.
<!-- SEMANTIC:trace:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 79/79 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
18 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FN49DC-BB_49DC-TAKEN`, `CFG-MOD00_FN49DC-BB_49DC-FALLTHROUGH`, `CFG-MOD00_FN49DC-BB_49E6-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Выходной обработчик 0x49dc по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FN49DC-BB_49DC-TAKEN`, `CFG-MOD00_FN49DC-BB_49DC-FALLTHROUGH`, `CFG-MOD00_FN49DC-BB_49E6-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:15-129`.
- Listing evidence: pinned ASEM listing, lines `17207-17337`, PC `0x49DC`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `79/79` instruction-byte matches.
