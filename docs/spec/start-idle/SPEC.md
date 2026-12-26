# Пуск, переходы и холостой ход — MOD08

Статус исходниковых контрактов перечисленных в реестре пунктов: `reviewed`;
отдельные reset-started/runtime acceptance-сценарии остаются непроверенными.
Этот файл нормализует исходниковые
контракты пуска, выбора целевого ХХ, регулятора, адаптации и шагового выхода.
Он не присваивает величинам физические единицы по одним именам калибровок.

## Источники и границы доказательств

Статические утверждения сверены с закреплённым исходным снимком J7ESA v0.4.9;
наблюдения reference BIN и эмулятора в этом модуле пока отсутствуют. Подробные
адресные разборы и указатели на первичные места оставлены в `SOURCE-CENSUS.md`.
Ссылки на поведение M86A/CHM и подписи CTP используются лишь как сравнение,
не как доказательство поведения Январь 7.2.

| ID | Контракт | Ресурсы | Статус | Tier |
|---|---|---|---|---|
| `SPEC-start-001` | Две ветви стартового топливного запроса | `MOD08_FN01`, `MOD08_VAR01..10`, `MOD08_VAR38..41`, `MOD08_TBL01..10` | reviewed | A |
| `SPEC-start-002` | Пороговые переходы из режима пуска | `MOD08_FN02`, `MOD08_VAR05`, `MOD08_VAR11..12`, `MOD08_VAR39`, `MOD08_TBL06`, `MOD08_TBL11..13` | reviewed | A |
| `SPEC-idle-001` | Целевое положение ХХ и вызов регулятора | `MOD08_FN03..04`, `MOD08_VAR13..20`, `MOD08_VAR36`, `MOD08_TBL14..17` | reviewed | A |
| `SPEC-idle-002` | Выбор и сохранение состояния регулятора | `MOD08_FN04`, `MOD08_VAR21`, `MOD08_VAR31` | reviewed | A |
| `SPEC-idle-003` | Окно накопления и адаптации воздуха ХХ | `MOD08_FN05`, `MOD08_VAR20..25`, `MOD08_VAR31..32`, `MOD08_VAR34..35`, `MOD08_VAR37`, `MOD08_TBL18..20`, `MOD08_TBL24` | reviewed | A |
| `SPEC-idle-004` | Шаговый выход положения ХХ | `MOD08_FN06`, `MOD08_VAR26..30`, `MOD08_VAR33`, `MOD08_TBL21..23` | reviewed | A |

## Контракты

### `SPEC-start-001` — стартовый топливный запрос

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The start-fuel path checks the staged crank/start flags, then selects one of two byte-pair routes. The first combines a two-coordinate base lookup with indexed RPM, throttle and coolant corrections; the second uses its own speed/period state and separate replacement lookup. Exact helper rounding and physical units are limited to the called-table contracts.<!-- SEMANTIC:contract:END -->

В обработчике `IE0_0` сначала проверяется bit 6, затем bit 5 `IDATA[0x2A]`:
при сброшенном bit 6 расчёт пропускается; при установленном bit 6 и сброшенном
bit 5 он также пропускается. Оба бита устанавливаются в общем пути
`RESET_0` после подготовки compare-расписания (`0x45AA`); bit 6 дополнительно
устанавливается в переходах `0x4CD7` и `0x4EEB`, а сбрасывается в ветви
повторной инициализации `0x4369`. Bit 5 сбрасывается в `0x4CD7` и `0x4EEB`.
Следовательно, эти gates имеют программные producers; их не следует описывать
как неизвестные внешние флаги.

Координаты и счётчики также имеют исходниковые producers. При начальном чтении
используется ADC-канал 4: для байта результата `adc` координаты lookup равны
`x = (adc >> 3) & 0x1F` и `y = (adc & 0x07) << 5`. В начальном и допустимом
периодическом путях результат калибровки *Тарировка ДТОЖ* (`CODE[0x6104]`)
уменьшается на `0x14` с нижним ограничением нулём; это даёт расчётный байт
температуры `TWAT`. В периодическом пути кандидат предварительно сравнивается
с калибровками *Мин. напряжение АЦП ДТОЖ для диагностики* (`CODE[0x60B1]`) и
*Макс. напряжение АЦП ДТОЖ для диагностики* (`CODE[0x60B2]`): при выходе за
диапазон вместо *Тарировка ДТОЖ* берётся fallback *Расчетная температура при
аварии ДТОЖ* (`CODE[0x7EF7]`) по старшему полубайту `XDATA[0xF8AC]`. Из `TWAT`
записывается
`XDATA[0xF887] = min(36, floor(TWAT / 5))` и
`XDATA[0xF888] = (TWAT mod 5) * 0x33` (остаток кодируется шагом 51).
Соседний индекс `TWAT_RT` не тождественен этой паре: в начальном пути он равен
`min(36, floor((TWAT + 3) / 5))`, а в периодическом —
`min(36, floor((TWAT + 2) / 5))`.

Speed-index `XDATA[0xF8AF]` формируется в `RESET_0` из текущего `RPM` с
ограничением сверху `0x1F`; при сбросе состояния он инициализируется нулём.
Счётчик `XDATA[0xF89E]` инициализируется нулём и увеличивается на каждом
проходе второй стартовой ветви с насыщением на `0xFF`; в расчётной таблице
используется индекс не выше `0x3F`. Его writer и порядок обновления определены
в `source/j7es.asm`, а физическая временная длительность одного события из
одного счётчика не выводится.

Первая пара сначала получается из калибровки *Малая цикловая подача*
(`CODE[0x710B]`) по `XDATA[0xF887..0xF888]`. Результат последовательно
корректируется таблицей *Коррекция по RPM* (`CODE[0x7132]`), чей индекс равен
четверти байта *Обороты полного выхода из режима пуска*
(`CODE[0x8A99 + TWAT_RT]`), таблицей *Коррекция по дросселю* (`CODE[0x7A77]`)
с индексом от *Таблица квантования ДПДЗ* (`CODE[0x7208]`) по входу дросселя и
таблицей *Коррекция по температуре ОЖ* (`CODE[0x8C00]`) с coolant-indexed
координатой `TWAT_RT`. В J7ESA этот путь исполняется, когда установлены оба
gate `IDATA[0x2A].6` и `.5` (`code_1E05`). ID 13 применяется после поправки
по дросселю как `floor(value * factor / 256)`. Вторая ветвь с таблицей
*Большая цикловая подача* (`CODE[0x7179]`, `code_1F56`) ID 13 не читает.
В OpenJ7 соответствующая температурная поправка выполняется для малого
пускового запроса, когда `use_large_fuel == 0`; значение не ограничивается
снимком диагностической переменной. Пара публикуется в
`XDATA[0xF89B..0xF89C]`. Точный порядок умножений/усечений каждого helper и
физические единицы координат остаются отдельными обязанностями `START-FUEL-01`.

Вторая ветвь формирует рабочую пару из калибровки *Малая цикловая подача*
(`CODE[0x710B]`) и коррекций *Коррекция по RPM* (`CODE[0x7132]`) /
*Коррекция по дросселю* (`CODE[0x7A77]`); её speed-index берётся из
`XDATA[0xF8AF]`. Счётчик `XDATA[0xF89E]` ограничивается `0x3F` для чтения
калибровки *Коррекция по времени прокрутки* (`CODE[0x8A59]`).
Bit 1 `IDATA[0x2A]` изначально устанавливается при подготовке стартового
состояния, а затем обновляется по сравнению текущих `RPM_XX` с фиксированным
порогом *Обороты начала выхода из режима пуска* (`CODE[0x605A]`), пока обороты
ниже coolant-indexed порога *Обороты полного выхода из режима пуска*
(`CODE[0x8A99 + TWAT_RT]`); при достижении coolant-indexed порога он
сбрасывается. Условие строгое: равенство порогу не проходит проверку «ниже».
При установленном bit 1
`XDATA[0xF829]` сначала сбрасывается, если оно не меньше калибровки *Пусковой
период* (`CODE[0x6059]`), затем инкрементируется; сравнение значения после
возможного сброса, но до инкремента, с *Число тактов с большей подачей*
(`CODE[0x6058]`) решает, заменить ли пару lookup *Большая цикловая подача*
(`CODE[0x7179]`) с последующими дроссельной и cranking-time коррекциями.
Результат этой ветви записывается в
`XDATA[0xF837..0xF838]`. Стартовая ветвь затем переходит в общий участок
`IE0_0` (`0x20C5`): применяются последующие fixed-point коррекции и ограничения,
формируются `XDATA[0xFF51..0xFF52]` и `XDATA[0xF841..0xF842]`, после чего
запрос передаётся в compare-расписание. Это связывает локальный стартовый
выбор с цифровым потребителем; физические единицы промежуточных пар без
подтверждённого масштаба не назначаются.

### `SPEC-start-002` — переход из пуска

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The exit path runs only while the start-state gate is active. The internal RPM estimate `RPM_XX` is compared first with a coolant-indexed threshold and then with a fixed threshold. Reaching the coolant threshold clears the start-state bits; below it, the fixed-threshold result updates a separate state bit, and two calibration tables are loaded unless their independent runtime override markers are set.<!-- SEMANTIC:contract:END -->

Переходный блок выполняется только при установленном bit 3 `IDATA[0x2A]`;
этот bit устанавливается в повторной инициализации `RESET_0` (`0x4369`). В
блоке используется внутреннее значение `RPM_XX` (`direct[0x53]`), а не
`RPM_RT` (`direct[0x57]`). Сначала `RPM_XX` сравнивается с калибровкой
*Обороты полного выхода из режима пуска* (`CODE[0x8A99 + TWAT_RT]`). При
равенстве или превышении сбрасываются bits 3 и 1 `IDATA[0x2A]`, и оба чтения
стартовых калибровок пропускаются. Если значение ниже этого порога, оно
сравнивается с *Обороты начала выхода из режима пуска* (`CODE[0x605A]`): bit 1
получает результат строгого сравнения `RPM_XX < CODE[0x605A]`; при равенстве
или превышении `XDATA[0xF872]` обнуляется.

Затем независимо проверяются две runtime override-защелки, а не флаги
комплектации из `.j7`. `DEV_FLAGS` (`direct[0x7A]`) bit 2 обозначает явное
значение `UOZXX_1` (`direct[0x62]`): его выставляет setter `code_E6B5`, а
сброс выполняется его reset-командой. Пока bit 2 очищен, код загружает
*УОЗ на пуске* (`CODE[0x71A0]`, RPM-indexed) в `UOZXX_1`. Bit 5 аналогично
обозначает явное значение `USSM` (`direct[0x64]`): его выставляет `code_E2D3`,
а очищает reset-команда того же обработчика. Пока bit 5 очищен, код загружает
*Положение РХХ при пуске* (`CODE[0x6AA1]`, индекс `TWAT_RT`) в `USSM`. Оба
табличных значения могут обновиться одновременно, по отдельности или ни одно;
один override не блокирует другой. Это runtime state, не пользовательские
checkboxes. Проверки порогов не содержат отдельного hysteresis; инженерные
шкалы и размерности берутся из `.j7`, не выводятся из имён переменных.

ASM-контракт обработчика зажигания установлен по `code_E5F9` и
`code_E6B5` (`0xDBC1..0xDBED`): внутренний selector `R4=0x4A` вызывает
обработчик, а `R3` задаёт операцию. `R3=0` очищает `DEV_FLAGS.2` и возвращает
текущий `UOZXX_1`; `R3=1` только возвращает текущий байт; `R3=7` читает один
байт из `XDATA[0xF706]` или `XDATA[0xF707]` по `RAM_2F.7`, ставит
`DEV_FLAGS.2`, сразу записывает этот байт в `UOZXX_1` и возвращает его. Другие
значения `R3` дают ошибку; родительский dispatcher формирует статус `0x25`.
Это raw-байт без доказанной шкалы градусов или тиков.

OpenJ7 принимает эту операцию в своём кадре расширенной команды `0x30` с
подкомандой `0x4A`: операции `0` и `1` не содержат payload, операция `7`
содержит один raw-байт. Значение payload используется как содержимое выбранной
ячейки `F706/F707`; выбор банковой ячейки из `RAM_2F.7` в OpenJ7 не
моделируется. Ответ повторяет текущий raw-байт в формате расширенного ответа,
а для неизвестной операции возвращает статус `0x25`.

### `SPEC-idle-001` — целевое положение и вызов регулятора

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The idle target is read from the speed/throttle surface, corrected by the coolant-indexed curve and clamped to its configured maximum. Caller state selects the speed candidate or a saturating post-start offset; only the documented publication gate updates the command.<!-- SEMANTIC:contract:END -->

Целевая характеристика в источнике использует поверхность `CODE[0x9E5C]` по
скорости и дроссельному проценту; координата дросселя преобразуется через
`CODE[0x7208]`. Далее применяется coolant-indexed поправка `CODE[0x75A2]` и
верхняя граница `CODE[0x6082]`. Расчётная high byte публикуется в `direct[0x64]`
только при сброшенном аппаратном bit address `0xF5`.
Эта карта/поправка/фильтрная цепь не заменяется M86A-логикой динамической
коррекции форсунок.

На активном caller-пути целевой байт `XDATA[0xF84A]` выбирается так:

| Условие | Исходный кандидат | Ограничение |
|---|---|---|
| bit 4 `IDATA[0x2A]` сброшен | `direct[0x57]` | не ниже `XDATA[0xF849]`; если bit 2 `IDATA[0x2C]` установлен и текущая скорость не ниже `XDATA[0xF847]`, цель ограничена сверху `XDATA[0xF847]` |
| bit 4 `IDATA[0x2A]` установлен | `XDATA[0xF849] + CODE[0x608F]` | unsigned saturating sum, максимум `0xFF`; отдельный верхний cap в этой ветви не применяется |

Перед вызовом регулятора caller сбрасывает bit 5 прямого байта `0x5D` и
обнуляет только `XDATA[0xF97B]`, `[0xF97A]`, `[0xFA94]`, `[0xFA96]`. Это
частичная очистка, не общий reset всех состояний ХХ. После регулятора адаптер
вызывается, только когда bit 0 `CODE[0x5F00]` сброшен.

### `SPEC-idle-002` — состояние регулятора

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The regulator retains its integral pair and period state according to mode bits, applies the source-defined early-return comparison and updates the command through the described integer path. Exact physical actuator response and reset-started acceptance remain outside this local source contract.<!-- SEMANTIC:contract:END -->

`IDATA[0x2C].1` выбирает локальную ветвь инициализации/удержания
интегральной пары и period counter. Отдельный ранний выход не меняет команду,
когда одновременно `XDATA[0xFF48] < CODE[0x6084]` и знак обновлённого
результата указывает отрицательное значение; при равенстве нижнему порогу это
условие не истинно. Остальная арифметика регулятора, история интеграла,
deadband, приоритет температурного/нагрузочного минимума и точный clamp
перечислены в acceptance-сценарии `IDLE-REG-01`, но не имеют числовой
reference-BIN трассы и не считаются измеренным контрактом.

### `SPEC-idle-003` — адаптация положения/воздуха

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The idle adaptation path resets its sample window on source-defined state/error/target changes, counts eligible calls, accumulates filtered airflow, and processes the average only at its exact byte-count equality. The indexed temperature correction and publication inhibit are separate branches.<!-- SEMANTIC:contract:END -->

Caller запускает адаптер только при сброшенном bit 0 `CODE[0x5F00]`; входной
ранний выход управляется bit 5 `direct[0x7A]`. До накопления проверяются
несколько reset-условий: состояние `IDATA[0x2D].5`, ошибка выше
`CODE[0x0A2A + direct[0x4E]]` при разрешённом `XDATA[0xFF57].0`, сброшенный
`IDATA[0x2C].1` либо несовпадение `XDATA[0xF84A]` и `[0xF84B]`. Reset-путь
обновляет reference byte, delay и окно `XDATA[0xF851..0xF855]`.

При установленном bit address `0x49` delay `XDATA[0xF8BE]` увеличивается с
насыщением на `0xFF`. Каждый активный проход окна добавляет unsigned byte
`XDATA[0xFF48]` к `XDATA[0xF854..0xF855]`, а
`XDATA[0xF851]` инкрементируется. Обработка среднего допускается только при
точном равенстве счётчика `0x80`, не при `>= 0x80`. Ранний выход по
`direct[0x7A].5` после достижения границы оставляет `0x80` и накопленную сумму;
при последующих обычных вызовах повторная точка равенства наступит после
байтового переполнения счётчика: требуется ещё 256 вызовов до следующего
`0x80`. Это принципиальная source-derived граница,
но она не проверена на reference BIN.

Обработанный путь вычисляет `floor(sum/128)`, ограничивает среднее байтами
`CODE[0x6084..0x6085]`, формирует индекс `average >> 3` и читает
`CODE[0xA2D8]`; результат дополнительно ограничивается диапазоном
`0..CODE[0x6082]`. При сброшенном bit 6 `CODE[0x5F01]` значение публикуется в
связанный набор внутренних переменных и пар положения; при установленном
бите эта публикация пропускается, но последующие проверки состояния
выполняются. Точные границы задержки, оконные reset-эффекты и downstream
публикации остаются в `IDLE-ADAPT-01` и требуют byte-level проверки.

### `SPEC-idle-004` — шаговый исполнительный выход

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The stepper path compares target and current position, honors bypass and countdown gates, limits each movement update and selects phase timing/direction from the source tables. It specifies logical P6 phase transitions, not motor movement under load.<!-- SEMANTIC:contract:END -->

Целевой и текущий байты положения находятся по direct-адресам `0x64` и
`0x65`. При установленном bit 5 direct-байта `0x28` эта подпрограмма обходится.
Bit 0 `CODE[0x5F00]`, если установлен, копирует цель в текущую позицию и не
меняет фазовые outputs в этом участке. Иначе ненулевой countdown `direct[0x67]`
уменьшается и откладывает остальную работу.

При разрешённой обработке byte-разность цель−текущее трактуется через знак и
ограничивается signed-byte диапазоном; одинаковые байты имеют отдельный путь
к очистке movement tracker `direct[0x66]`. Для ненулевого перемещения tracker
изменяется на один шаг, ограничивается таблицей `CODE[0x60CC]`, а
`CODE[0x6137]` задаёт выбранный интервал. Затем меняются позиция и двухфазное
состояние P6.1/P6.2 с использованием направления `CODE[0x60CD]`. Схемный
кандидат соединяет P6.1/P6.2 с PH1/PH2 драйвера TLE4729G, но это не доказывает
совпадение ревизии платы или поведение под физической нагрузкой.

## Требуемая квалификация

Тестовые стимулы и source-oracle границы перечислены в `vectors.json`;
reference-BIN результатов там пока нет. Сценарии `START-FUEL-01`,
`START-EXIT-01`, `IDLE-TARGET-01`, `IDLE-REG-01`, `IDLE-ADAPT-01`,
`IDLE-STEPPER-01` и связанные сценарии сохраняют текущие статусы. Для закрытия
нужны reset-started связные трассы, граничные числовые измерения, natural
writer/caller precedence, точная плата/драйвер и физическая шкала входов и
выходов. Источник задаёт приоритет J7ESA; поведение M86A не подставляется при
расхождении.

---
id: SPEC-ff-AC11
module: start-idle
tier: A-core
status: locked
address_bin: 0xAC11
address_listing: 0xAC11
source_file: j7es_idling.asm
reference_name: CALC_USSM
openj7_name: MOD00_FNAC11
parent: null
depends_on: []
sfrs: ["B", "DPH", "DPL"]
vars: ["direct-data-0x4E", "direct-data-0x52", "direct-data-0x57", "direct-data-0x64", "direct-data-0x7A", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-ff-AC11` — Контракт управления 0xAC11

- Function ID: `MOD00_FNAC11`
- Entry: `0xAC11`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xAC11..0xAC7E`
- Входы/выходы машинного профиля: чтение: B(0xF0), DPL(0x82), SFR-bit-0xE5, direct-data-0x4E, direct-data-0x52, direct-data-0x57, direct-data-0x7A; запись: B(0xF0), DPH(0x83), DPL(0x82), direct-data-0x64; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAF08, 0xAF9D, 0xB00A, 0xB0AA.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xAC11` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), DPL(0x82), SFR-bit-0xE5, direct-data-0x4E, direct-data-0x52, direct-data-0x57, direct-data-0x7A; запись: B(0xF0), DPH(0x83), DPL(0x82), direct-data-0x64; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAF08, 0xAF9D, 0xB00A, 0xB0AA. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Перевести `THR_CODE` в координату положения дросселя через `CODE[0x7208]`, затем получить целевое положение `UGBXX` из RAM-карты `0x9E5C` по `RPM_RT` и координате дросселя. Добавить температурную поправку `CODE[0x75A2][TWAT_RT]`. Побочные эффекты: вычисляется целевое положение регулятора.
2. Ограничить цель максимумом `CODE[0x6082]`. По индексу `XDATA[0xF952]` получить коэффициент фильтра `CODE[0x8A0C]` и смешать цель с текущим 16-битным фильтрованным значением `XDATA[0xFF43..0xFF44]`; записать новое фильтрованное значение. Побочные эффекты: обновляется состояние фильтра.
3. Проверить `DEV_FLAGS.5`. **BR-001:** Если бит сброшен — taken к шагу 4; иначе fallthrough к шагу 5. Побочные эффекты: читается флаг запрета записи.
4. Скопировать старший байт результата фильтра в `USSM`. Побочные эффекты: публикуется команда позиции.
5. Завершить без записи `USSM`. Побочные эффекты: фильтр остаётся обновлённым, но опубликованная команда сохраняется.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

Трасса оставлена для адресной сверки; Mermaid-схема строится только по семантическому алгоритму выше.

```text
1. Блок `BB_AC11` (0xAC11..0xAC22): 0xAC11: MOV DPTR,#0x7208; 0xAC14: MOV A,0x52; 0xAC16: MOVC A,@A+DPTR; 0xAC17: MOV R3,A; 0xAC18: MOV R2,0x57; 0xAC1A: MOV DPTR,#0xF832; 0xAC1D: MOVX A,@DPTR; 0xAC1E: XRL A,#0x0B; 0xAC20: JNZ 0xAC2A. `BR-001`: условие `ACC≠0`; если истинно, taken → `0xAC2A`; иначе, fallthrough → `0xAC22`. Побочные эффекты: чтение direct-data-0x52, direct-data-0x57; чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR.
2. Блок `BB_AC22` (0xAC22..0xAC28): 0xAC22: MOV 0x83,#0xFE; 0xAC25: LCALL 0xB0AA. Переходы CFG: fallthrough → 0xAC28, call → 0xB0AA. Побочные эффекты: запись DPH(0x83); вызов(ы) 0xB0AA.
3. Блок `BB_AC28` (0xAC28..0xAC2A): 0xAC28: SJMP 0xAC30. Переходы CFG: jump → 0xAC30. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
4. Блок `BB_AC2A` (0xAC2A..0xAC30): 0xAC2A: MOV DPTR,#0x9E5C; 0xAC2D: LCALL 0xB00A. Переходы CFG: fallthrough → 0xAC30, call → 0xB00A. Побочные эффекты: вызов(ы) 0xB00A.
5. Блок `BB_AC30` (0xAC30..0xAC44): 0xAC30: MOV 0xF0,A; 0xAC32: MOV DPTR,#0x75A2; 0xAC35: MOV A,0x4E; 0xAC37: MOVC A,@A+DPTR; 0xAC38: ADD A,0xF0; 0xAC3A: MOV 0xF0,A; 0xAC3C: MOV DPTR,#0x6082; 0xAC3F: CLR A; 0xAC40: MOVC A,@A+DPTR; 0xAC41: CJNE A,0xF0,0xAC44. `BR-002`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xAC44`; иначе, fallthrough → `0xAC44`. Побочные эффекты: чтение B(0xF0), direct-data-0x4E; запись B(0xF0); чтение CODE через MOVC.
6. Блок `BB_AC44` (0xAC44..0xAC46): 0xAC44: JNC 0xAC48. `BR-003`: условие `CY=0`; если истинно, taken → `0xAC48`; иначе, fallthrough → `0xAC46`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
7. Блок `BB_AC46` (0xAC46..0xAC48): 0xAC46: MOV 0xF0,A. Переходы CFG: fallthrough → 0xAC48. Побочные эффекты: запись B(0xF0).
8. Блок `BB_AC48` (0xAC48..0xAC63): 0xAC48: MOV R2,0xF0; 0xAC4A: MOV DPTR,#0xF952; 0xAC4D: MOVX A,@DPTR; 0xAC4E: MOV DPTR,#0x8A0C; 0xAC51: MOVC A,@A+DPTR; 0xAC52: MOV R4,A; 0xAC53: CPL A; 0xAC54: INC A; 0xAC55: MOV 0xF0,A; 0xAC57: MOV DPTR,#0xFF43; 0xAC5A: MOVX A,@DPTR; 0xAC5B: MOV R0,A; 0xAC5C: INC 0x82; 0xAC5E: MOVX A,@DPTR; 0xAC5F: MOV R1,A; 0xAC60: LCALL 0xAF08. Переходы CFG: fallthrough → 0xAC63, call → 0xAF08. Побочные эффекты: чтение B(0xF0), DPL(0x82); запись B(0xF0), DPL(0x82); чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR; вызов(ы) 0xAF08.
9. Блок `BB_AC63` (0xAC63..0xAC6D): 0xAC63: MOV 0xF0,R4; 0xAC65: MOV A,R2; 0xAC66: MUL AB; 0xAC67: MOV R2,A; 0xAC68: MOV R3,0xF0; 0xAC6A: LCALL 0xAF9D. Переходы CFG: fallthrough → 0xAC6D, call → 0xAF9D. Побочные эффекты: чтение B(0xF0); запись B(0xF0); вызов(ы) 0xAF9D.
10. Блок `BB_AC6D` (0xAC6D..0xAC7B): 0xAC6D: MOV DPTR,#0xFF43; 0xAC70: MOV A,R0; 0xAC71: MOVX @DPTR,A; 0xAC72: INC 0x82; 0xAC74: MOV A,R1; 0xAC75: MOVX @DPTR,A; 0xAC76: MOV A,0x7A; 0xAC78: JB bit 0xE5,0xAC7D. `BR-004`: условие `bit 0xE5=1`; если истинно, taken → `0xAC7D`; иначе, fallthrough → `0xAC7B`. Побочные эффекты: чтение DPL(0x82), SFR-bit-0xE5, direct-data-0x7A; запись DPL(0x82); запись XDATA через вычисляемый DPTR.
11. Блок `BB_AC7B` (0xAC7B..0xAC7D): 0xAC7B: MOV 0x64,R1. Переходы CFG: fallthrough → 0xAC7D. Побочные эффекты: запись direct-data-0x64.
12. Блок `BB_AC7D` (0xAC7D..0xAC7E): 0xAC7D: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
```
<!-- SEMANTIC:trace:END -->


#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 58/58 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
8 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNAC11-BB_AC11-TAKEN`, `CFG-MOD00_FNAC11-BB_AC11-FALLTHROUGH`, `CFG-MOD00_FNAC11-BB_AC30-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Контракт управления 0xac11 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNAC11-BB_AC11-TAKEN`, `CFG-MOD00_FNAC11-BB_AC11-FALLTHROUGH`, `CFG-MOD00_FNAC11-BB_AC30-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:714-778`.
- Listing evidence: pinned ASEM listing, lines `33765-33854`, PC `0xAC11`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `58/58` instruction-byte matches.

---
id: SPEC-ff-AC7E
module: start-idle
tier: A-core
status: locked
address_bin: 0xAC7E
address_listing: 0xAC7E
source_file: j7es_idling.asm
reference_name: DEC_USSM
openj7_name: MOD00_FNAC7E
parent: null
depends_on: []
sfrs: ["B"]
vars: ["direct-data-0x4E", "direct-data-0x57", "direct-data-0x64", "direct-data-0x7A", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-ff-AC7E` — Контракт управления 0xAC7E

- Function ID: `MOD00_FNAC7E`
- Entry: `0xAC7E`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xAC7E..0xACCE`
- Входы/выходы машинного профиля: чтение: B(0xF0), SFR-bit-0xF5, direct-data-0x4E, direct-data-0x57, direct-data-0x7A; запись: B(0xF0), direct-data-0x64; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAECA, 0xAFE2.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xAC7E` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), SFR-bit-0xF5, direct-data-0x4E, direct-data-0x57, direct-data-0x7A; запись: B(0xF0), direct-data-0x64; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAECA, 0xAFE2. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Получить уменьшение позиции из `CODE[0x8E0A][RPM_RT]`, вычесть его из температурного минимума `CODE[0x6FE4][TWAT_RT]` и ограничить нижнюю границу нулём. Прочитать максимум из `CODE[0x6082]`. Побочные эффекты: рассчитывается допустимый диапазон новой позиции.
2. По `XDATA[0xF952]` выбрать период коррекции из `CODE[0x75D9]` и увеличить счётчик `XDATA[0xF976]`. **BR-001:** Если период достигнут — taken к шагу 3; иначе fallthrough к шагу 4. Побочные эффекты: обновляется периодический счётчик.
3. Обнулить `XDATA[0xF976]`, уменьшить `XDATA[0xFF44]` на один шаг, ограничить значение диапазоном из шага 1 через `CHK_A_in_R0_R1` и сохранить обратно в `XDATA[0xFF44]`. Побочные эффекты: понижается отфильтрованная целевая позиция.
4. Проверить `DEV_FLAGS.5`. **BR-002:** Если бит сброшен — taken к шагу 5; иначе fallthrough к шагу 6. Побочные эффекты: читается запрет публикации.
5. Скопировать `XDATA[0xFF44]` в `USSM`. Побочные эффекты: публикуется уменьшенная позиция.
6. Завершить вызов. Побочные эффекты: текущая команда `USSM` не меняется.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

Трасса оставлена для адресной сверки; Mermaid-схема строится только по семантическому алгоритму выше.

```text
1. Блок `BB_AC7E` (0xAC7E..0xAC86): 0xAC7E: MOV DPTR,#0x8E0A; 0xAC81: MOV R2,0x57; 0xAC83: LCALL 0xAFE2. Переходы CFG: fallthrough → 0xAC86, call → 0xAFE2. Побочные эффекты: чтение direct-data-0x57; вызов(ы) 0xAFE2.
2. Блок `BB_AC86` (0xAC86..0xAC93): 0xAC86: MOV 0xF0,A; 0xAC88: MOV DPTR,#0x6FE4; 0xAC8B: MOV A,0x4E; 0xAC8D: MOVC A,@A+DPTR; 0xAC8E: CLR C; 0xAC8F: SUBB A,0xF0; 0xAC91: JNC 0xAC94. `BR-001`: условие `CY=0`; если истинно, taken → `0xAC94`; иначе, fallthrough → `0xAC93`. Побочные эффекты: чтение B(0xF0), direct-data-0x4E; запись B(0xF0); чтение CODE через MOVC.
3. Блок `BB_AC93` (0xAC93..0xAC94): 0xAC93: CLR A. Переходы CFG: fallthrough → 0xAC94. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
4. Блок `BB_AC94` (0xAC94..0xACAE): 0xAC94: MOV R0,A; 0xAC95: MOV DPTR,#0x6082; 0xAC98: CLR A; 0xAC99: MOVC A,@A+DPTR; 0xAC9A: MOV R1,A; 0xAC9B: MOV DPTR,#0xF952; 0xAC9E: MOVX A,@DPTR; 0xAC9F: MOV DPTR,#0x75D9; 0xACA2: MOVC A,@A+DPTR; 0xACA3: MOV 0xF0,A; 0xACA5: MOV DPTR,#0xF976; 0xACA8: MOVX A,@DPTR; 0xACA9: INC A; 0xACAA: MOVX @DPTR,A; 0xACAB: CJNE A,0xF0,0xACAE. `BR-002`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xACAE`; иначе, fallthrough → `0xACAE`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); запись XDATA через вычисляемый DPTR; чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR.
5. Блок `BB_ACAE` (0xACAE..0xACB0): 0xACAE: JC 0xACC1. `BR-003`: условие `CY=1`; если истинно, taken → `0xACC1`; иначе, fallthrough → `0xACB0`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
6. Блок `BB_ACB0` (0xACB0..0xACBD): 0xACB0: CLR A; 0xACB1: MOV DPTR,#0xF976; 0xACB4: MOVX @DPTR,A; 0xACB5: MOV DPTR,#0xFF44; 0xACB8: MOVX A,@DPTR; 0xACB9: DEC A; 0xACBA: LCALL 0xAECA. Переходы CFG: fallthrough → 0xACBD, call → 0xAECA. Побочные эффекты: запись XDATA через вычисляемый DPTR; чтение XDATA через вычисляемый DPTR; вызов(ы) 0xAECA.
7. Блок `BB_ACBD` (0xACBD..0xACC1): 0xACBD: MOV DPTR,#0xFF44; 0xACC0: MOVX @DPTR,A. Переходы CFG: fallthrough → 0xACC1. Побочные эффекты: запись XDATA через вычисляемый DPTR.
8. Блок `BB_ACC1` (0xACC1..0xACCB): 0xACC1: MOV DPTR,#0xFF44; 0xACC4: MOVX A,@DPTR; 0xACC5: MOV 0xF0,0x7A; 0xACC8: JB bit 0xF5,0xACCD. `BR-004`: условие `bit 0xF5=1`; если истинно, taken → `0xACCD`; иначе, fallthrough → `0xACCB`. Побочные эффекты: чтение SFR-bit-0xF5, direct-data-0x7A; запись B(0xF0); чтение XDATA через вычисляемый DPTR.
9. Блок `BB_ACCB` (0xACCB..0xACCD): 0xACCB: MOV 0x64,A. Переходы CFG: fallthrough → 0xACCD. Побочные эффекты: запись direct-data-0x64.
10. Блок `BB_ACCD` (0xACCD..0xACCE): 0xACCD: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
```
<!-- SEMANTIC:trace:END -->


#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 42/42 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
8 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNAC7E-BB_AC86-TAKEN`, `CFG-MOD00_FNAC7E-BB_AC86-FALLTHROUGH`, `CFG-MOD00_FNAC7E-BB_AC94-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Контракт управления 0xac7e по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNAC7E-BB_AC86-TAKEN`, `CFG-MOD00_FNAC7E-BB_AC86-FALLTHROUGH`, `CFG-MOD00_FNAC7E-BB_AC94-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:787-846`.
- Listing evidence: pinned ASEM listing, lines `33871-33939`, PC `0xAC7E`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `42/42` instruction-byte matches.

---
id: SPEC-final-B993
module: start-idle
tier: A-core
status: locked
address_bin: 0xB993
address_listing: 0xB993
source_file: j7es.asm
reference_name: CLR_VARS_IDLE_to_OPER
openj7_name: MOD00_FNB993
parent: null
depends_on: []
sfrs: []
vars: ["запись XDATA через вычисляемый DPTR"]
tables: []
---

### `SPEC-final-B993` — Контракт функции по адресу 0xB993

- Function ID: `MOD00_FNB993`
- Entry: `0xB993`
- Tier: A-core
- Complexity: medium
- Status: locked
- CFG branch scope: `0xB993..0xB9A7`
- Входы/выходы машинного профиля: запись: IDATA-0x27.bit5; косвенный доступ: запись XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB993` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: запись: IDATA-0x27.bit5; косвенный доступ: запись XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Очистить RAM[0x2B].5. Побочные эффекты: изменяется один флаг.
2. Записать ноль в XDATA[0xF97B], XDATA[0xF97A], XDATA[0xFA94] и XDATA[0xFA96]. Побочные эффекты: изменяются ровно четыре перечисленные ячейки; таблицы и остальные состояния не затрагиваются.
3. Вернуть управление. Побочные эффекты: дополнительных записей нет.
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 11/11 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
3 measured reference-BIN vector(s) связаны с этим item; примеры: `FINAL-MOD00_FNB993-ENTRY-01`, `FINAL-MOD00_FNB993-ENTRY-02`, `FINAL-MOD00_FNB993-ENTRY-03`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Контракт функции по адресу 0xb993 по зафиксированному address/control-flow профилю.

- Vectors ref: `FINAL-MOD00_FNB993-ENTRY-01`, `FINAL-MOD00_FNB993-ENTRY-02`, `FINAL-MOD00_FNB993-ENTRY-03`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:14910-14920`.
- Listing evidence: pinned ASEM listing, lines `37325-37335`, PC `0xB993`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `11/11` instruction-byte matches.

## Управление реле стартера в OpenJ7 (решение пользователя, Stage 3)

Стартерный запрос не защёлкивается и не требует отдельного входа ключа START.
Порог берётся из `Map_J7_447...` для текущего индекса температуры ОЖ. При
первом наблюдении низких RPM на новом цикле запуска стартер включается сразу;
при первом наблюдении RPM выше порога он остаётся выключенным. Это не считается
пересечением порога, поэтому начальный пуск не задерживается.

После установившегося состояния пересечение порога обрабатывается с временной
выдержкой `Map_J7_448...`: если RPM поднялись до/выше порога, выход выключается
после этой выдержки; если RPM упали ниже порога, выход включается после такой
же выдержки. При колебаниях вокруг порога выдержка начинается заново.

В исходном ASM `F95C` увеличивается в ветви ниже порога оборотов и
сравнивается с `CODE[0x9D15]` (`j7es.asm:6437–6450`). Его producer находится в
основном проходе `RESET_0`, а не в ISR. Проход ожидает `RAM_29.0` в цикле
`code_2CDE` (`j7es.asm:5783–5787`), который помечен как цикл 20 мс; после
обработки управление возвращается туда (`j7es.asm:12328`). Поэтому временная
база F95C — один номинальный 20-мс проход scheduler, а не одна секунда.
Значение `0x19` карты 448 соответствует примерно 0,5 с; максимальное значение
в таблице (`0x24`) — примерно 0,72 с. Реальный интервал зависит от точности
20-мс scheduler и требует Software Bench.

В C карта 448 переводится в Timer2 ticks как `raw * 3333`; это целочисленная
оценка `166667 / 50` без дробной части. Перед переводом сырой счётчик
ограничивается 100 периодами (2 с). Для текущих значений карты 448 (`0x0F`,
`0x19`, `0x24`) ограничитель не срабатывает. ASM не подтверждает риск
25-секундной прокрутки: такая трактовка противоречила бы найденному producer
F95C. Карта 446 использует отдельный `F95B`, увеличиваемый только при
`RAM_29.1`; этот флаг формируется после делителя `F804 == 0x32` на 50
срабатываний (`j7es.asm:6402–6410`, `7849–7866`), поэтому карта 446 остаётся
в секундах. `START_TICKS_PER_SECOND` — оценка частоты Timer2, которую также
нужно сверить на Software Bench.

Карта `Map_J7_446...` задаёт максимальную непрерывную длительность включения.
По истечении этого времени стартер принудительно выключается, запускается
пауза охлаждения такой же длительности, и повторное включение разрешается после
паузы, если условие низких RPM сохраняется. Это ограничение не является
защёлкой до следующего цикла зажигания и повторяется для каждой попытки.
Если выдержка 448 и ограничение 446 совпали, приоритет имеет защитное
ограничение 446.

Карта 446 и время пускового состояния считаются целочисленными секундами по
`START_TICKS_PER_SECOND`; карта 448 — по номинальным 20-мс периодам. Частота
Timer2 и точность scheduler требуют проверки на Software Bench. Байт порога
447 пока переводится в RPM умножением на 10; его шкала также требует проверки.
Таймеры обновляются из production-loop, поэтому вызовы должны происходить чаще
периода переполнения Timer2.

Физический запрос стартера использует исходный бит J7ESA
`XDATA[F9A7].6`. Бит номера `n` в байте данных TLE6240GP управляет каналом
`OUT(n+1)`: сериализация идёт старшим битом вперёд, но это не разворачивает
нумерацию каналов. Даташит подтверждает это примером `0x91`, который включает
каналы 1, 5 и 8. Поэтому бит 6 (`0x40`) управляет OUT7. OpenJ7 публикует его
через `HAL_DA10_Set_LowBank_Mask(0x40u, ...)` и команду `0xF0` для каналов 1–8.

Схема R11/124 соединяет DA10 pin 32 (OUT7) с XP1.50; таблица распиновки
Январь 7.2 обозначает XP1.50 как выход дополнительного реле стартера. Значит,
маршрут J7ESA/OpenJ7 `F9A7.6` → OUT7 → XP1.50 согласуется со схемой. Ранее
бит 6 ошибочно сопоставили с OUT2, приняв порядок передачи байта за порядок
каналов. `P5.1` подключён к входу DA10 IN2 и к выходу OUT7 не относится.
См. [даташит Infineon TLE6240GP](https://www.infineon.com/dgdl/Infineon-TLE6240GP-DS-v03_03-en.pdf?fileId=db3a304412b407950112b426974b39f1).
Наличие сигнала на конкретном установленном ЭБУ и состояние жгута требуют
отдельной электрической проверки.

Поведение переиспользует калибровки 446/447/448, но реализует утверждённый
пользователем контракт повторной прокрутки и охлаждения вместо штатного
счётчика ASM. В штатном ASM бит `F9A7.6` также очищается при достижении порога
оборотов (`0x24AE`, `0x24E2`) и при `ENG_STOP` (`0xB4A1..0xB4A7`).

## Stage 3 C-путь: PSM/ETM и добавка первых четырёх циклов

`Idle_Calculate()` имеет production caller в основном цикле. C хранит PSM в
`g_idle_psm`; `Map_J7_361` задаёт время шага по модулю разности целевого и
текущего положения. `Map_J7_356` переводит положение PSM в требуемое открытие
ETM, `Map_J7_357/358` корректируют команду по квантованному напряжению, а
scalar 359 ограничивает скорость изменения команды. Это подключение карт к
логическому ETM-командному байту; физический драйвер и соответствие масштаба
команд исходному `RAM_66/F978` требуют стендовой проверки.

`Map_J7_360` читается через `idle_direct_characteristic()` в idle-path.
Исходный `UGB_to_USSM` получает средний расход из `FF48` после накопления
128 циклов в `ADAPT_SSM` (`j7es_idling.asm:455–587`, `852–891`). C пока
оценивает вход из `g_fuel_derived_fill` и RPM; это production-потребитель,
но не точное воспроизведение ASM airflow producer и оси. Проверить эквивалент
`g_fuel_derived_fill`/F808-F809 и режимную gate-логику на Software Bench.

После входа в `OPENJ7_START_RUN` C ставит счётчик добавки в четыре события.
`Start_Get_Poststart_Fuel_Addition()` потребляется из `Fuel_Calculate()`,
уменьшает счётчик при переходе `g_phase_index` и выбирает `Map_J7_221` по
`(gbc_coordinate + 4) >> 3`. Добавка применяется как процент к топливному
байту. Соответствие одного изменения фазы одному шагу `F8B1` и точный
процентный масштаб остаются открытыми для Software Bench.
