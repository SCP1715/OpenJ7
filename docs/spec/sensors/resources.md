# Ресурсы датчиков — MOD03

Доступ отражает операции, видимые в контракте; debugger-read для фиксации
вектора не считается доступом прошивки. Владение остаётся предварительным,
пока полный CFG/call-граф и alias audit не завершены.

## Аппаратные регистры

| Ресурс | Доступ | Владелец | Назначение / ограничение |
|---|---|---|---|
| `ADCON0.4` / `BSY` | R | `SPEC-sensors-001`, `005..007`, `013`, `MOD10` knock path | Один аппаратный флаг занятости на разных source-маршрутах: руководство C509-L подтверждает `BSY=ADCON0.4` и аппаратный сброс при завершении conversion phase. Source loops не имеют программного timeout; реальная длительность зависит от `fOSC`, `ADCON1` prescalers и прерываний |
| `ADCON0` | R/W | startup, `SPEC-sensors-001`, `005..007`, `MOD10` | Общая конфигурация/состояние converter; startup пишет `0` и позднее `0xC0` в `INIT_S0` |
| `ADCON1` | W | `SPEC-sensors-001`, `003`, `005..007`, `009`, `013`, `MOD10` knock path | `MX3..MX0` в битах 3..0 выбирают AN-канал; верхние четыре бита задают clock prescalers. Наблюдаемые байты — параметры преобразования, не sensor-ID; AN2/AN4 и AN3/AN5 разделяют выводы C509-L |
| `ADDATL` | W/R | startup, `SPEC-sensors-001`, `003`, `005..007`, `009`, `013`, `MOD10` | Нулевая запись запускает преобразование; в части прямых путей читаются младшие биты результата |
| `ADDATH` | R | `SPEC-sensors-001`, `003`, `005..007`, `009`, `013`, `MOD10` | Старший байт результата; отдельные ветви дополнительно читают младшие `ADDATL.7/.6` |
| `EAL` | R/W | `SPEC-sensors-002`, `005` | Короткая защита многобайтного накопления в исследованных путях; полное владение/вложенность ещё не закрыты |
| `P1` | R | `SPEC-sensors-008` | Целый порт в условном снимке; не подтверждён как sensor input |
| `P4` | R | `SPEC-sensors-008` | Целый порт в условном снимке; другие владельцы описываются другими модулями |
| `P5` | R | `SPEC-sensors-008` | Значение сохраняется в `XDATA[0xF8B6]`; это не P7 и не доказательство скорости |
| `P6` | R | `SPEC-sensors-008` | Целый порт в условном снимке |
| `P8` | R | `SPEC-sensors-008` | Целый порт в условном снимке |
| `CCEN`, `CC4EN`, `SYSCON` | R/W | `SPEC-sensors-011` | В raw wait-route меняются до квалификации конкретных выходов; эффект на плате/в исполнении не подтверждён |
| `P6.5`, `P9.0` | R/W | `SPEC-sensors-011` | Источник очищает `P6.5` в одном переходе и устанавливает `P9.0` в другом; connector/net и активная полярность не установлены |

## Общие переменные состояния

| Область | Доступ | Владелец | Описание |
|---|---|---|---|
| bit-address `0x43` (`RAM_28.3`) | R/W | `SPEC-sensors-001`, `010`, `013`, knock path | Общий latch нескольких ADC-контекстов, не локальная очередь повторов. Полный source/BIN crosswalk и ограничения по межконтекстному порядку — в `../reset-and-startup/SOURCE-CENSUS.md` |
| `XDATA[0xF80B]` | R/W | `SPEC-sensors-002..004` | Сырой байт selector 4 на исследованных путях |
| `XDATA[0xF80C]` | R/W | `SPEC-sensors-005` | Сырой байт выбранного пути давления; `Input = Physical_Sensor_Value`, канал определяется активным профилем, а не выводится из selector-номера |
| `RAM_30/31/56` | R/W | `SPEC-sensors-005` | Многобайтовая сумма прямого Timer-1 acquisition route; масштаб/потребитель отдельно не квалифицированы |
| `CODE[0xA358+index]`, `CODE[0xA458+index]` | R | `SPEC-sensors-005` | Две индексируемые таблицы прямого Timer-1 пути; extent и физическая размерность не установлены |
| `XDATA[0xF5FF]`, `XDATA[0xFAA8]`, `XDATA[0xF811]` | W / R-W | `SPEC-sensors-013` | Раздельные packed/raw результаты selector `0x02` и half-step сглаженное состояние для порогового сравнения; физический вход неизвестен |
| `XDATA[0xF964]` | W | `SPEC-sensors-013` | `4*F811 mod 256`; найден в динамических record descriptor-ах, но конкретный table consumer и инженерная шкала не установлены |
| `XDATA[0xF80D]` | R/W | `SPEC-sensors-002` | Сырой байт selector 0 и вход отдельного state path |
| `XDATA[0xF80E]` | R/W | `SPEC-sensors-002` | Сырой байт selector 8 |
| `XDATA[0xF8A9]` | R/W | `SPEC-sensors-002` | Сырой байт selector 1 для суммы/экстремумов |
| `XDATA[0xF8B8]` | R/W | `SPEC-sensors-010` | Стартовое значение равно `F98C`; далее используется как предыдущее положение для сравнения throttle-change и обновляется из `F98C`; физическая шкала неизвестна |
| `XDATA[0xF813..0xF814]` | R/W | `SPEC-sensors-002` | 16-битная сумма сырых selector-4 выборок, с переносом и modulo 65536; входное runtime-состояние до первой оконной очистки, затем ноль перед каждым следующим окном |
| `XDATA[0xF819..0xF81A]` | R/W | `SPEC-sensors-002` | 16-битная сумма сырых selector-8 выборок, с переносом и modulo 65536; входное runtime-состояние до первой оконной очистки, затем ноль перед каждым следующим окном |
| `XDATA[0xF81D..0xF81E]` | R/W | `SPEC-sensors-002` | 16-битная сумма сырых selector-1 выборок, с переносом и modulo 65536; входное runtime-состояние до первой оконной очистки, затем ноль перед каждым следующим окном |
| `XDATA[0xF812]` | R/W | `SPEC-sensors-002` | Счётчик циклов: приращение modulo 256, оконная граница при новом значении `0x20`, затем запись нуля; начальный байт — входное runtime-состояние |
| `XDATA[0xF825]` | R/W | `SPEC-sensors-002` | Минимум selector 1; если до инкремента `F812=0`, инициализируется текущей выборкой, иначе сравнивается с существующим состоянием |
| `XDATA[0xF826]` | R/W | `SPEC-sensors-002` | Максимум selector 1; если до инкремента `F812=0`, инициализируется текущей выборкой, иначе сравнивается с существующим состоянием |
| `IDATA[0x49]` (`TWAT`) | R/W | `SPEC-sensors-003..004` | Reset seed и позднее значение из среднего selector 4; исходный комментарий таблицы называет ДТОЖ, физический вход не привязан |
| `XDATA[0xF99B]` | R/W | `SPEC-sensors-003` | Reset-seeded state; позже используется как предыдущее состояние charge-model path |
| `XDATA[0xF99A]` | W | `SPEC-sensors-003` | Соседняя публикация позднего model update |
| `XDATA[0xF9C7]` | R/W | `SPEC-sensors-003..004` | Reset-seeded температура; baseline для modulo-256 delta текущей температуры в qualifier |
| `XDATA[0xF9C8]` | W | `SPEC-sensors-004` | Копия преобразованного среднего selector 4, публикуемая вместе с `TWAT`; в контракте датчика это выходной snapshot, а не обратная связь алгоритма |
| `XDATA[0xF99E]` | R/W | `SPEC-sensors-005` | Счётчик порогового monitor, reload constant 4 в исследованном пути |
| direct bits `0x1E`, `0x26` | R/W | `SPEC-sensors-005` | Защёлки выхода за нижний и верхний пороги соответственно: при нулевом счётчике нижняя ветвь устанавливает `0x1E` и очищает `0x26`, верхняя — наоборот; средний диапазон очищает обе |
| `XDATA[0xFF40]` | R/W | `SPEC-sensors-006` | Таблично преобразованный байт широкополосной ветви |
| `XDATA[0xFF3F]` | W | `SPEC-sensors-009` | Публикация результата `MOD03_TBL05[ADC(selector 0x59)]`; в закреплённом BIN все 256 ячеек равны `0x80` |
| `XDATA[0xF827]` | R/W | `SPEC-sensors-010` | Базовая линия входа selector `0x01`; при reset загружается из `CODE[0x6067]` |
| `XDATA[0xF8B2]` | R/W | `SPEC-sensors-010` | Mirror baseline: адаптивная ветвь меняет вместе с `F827`, recovery-ветвь `Options.1` может шагать только его |
| `XDATA[0xF824]` | R/W | `SPEC-sensors-010` | Последний throttle candidate; обновляется даже когда порог не разрешает запись в `THR_CODE` |
| `XDATA[0xF98C]` | R/W | `SPEC-sensors-010` | Нормализованное значение из event-time selector-1 пути; существуют и другие писатели |
| `XDATA[0xF995]`, `XDATA[0xF996]` | R/W | `SPEC-sensors-010` | Насыщающиеся low/high invalid-average counters; каждый считает свои окна с последнего допустимого среднего, смена направления не очищает счётчик противоположной стороны |
| direct bits `0x1D`, `0x25` | R/W | `SPEC-sensors-010` | Внутренние защёлки низкого/высокого диапазона selector 1; при строгом `counter > 0x14` текущая устанавливается, противоположная очищается; до порога прежние состояния сохраняются; таблица описывает RAM-переходы |
| direct byte `0x52` | R/W | `SPEC-sensors-010` | Рабочий throttle-код, используемый downstream-путём; диапазон ограничивается до 100 |
| `XDATA[0xF950..0xF951]` | R/W | `SPEC-sensors-011` | 8.8 fixed-point фильтр raw selector `0x00`: reset seed `256*raw`, далее `Q_next=floor(Q*240/256)+16*raw`; старший байт — сглаженный код |
| `XDATA[0xF9C3]` | R/W | `SPEC-sensors-011` | Общий 8-битный low/high debounce-счётчик без насыщения; valid sample или достижение `>=20` сбрасывает его, direction change сам по себе — нет |
| direct bits `0x18`, `0x20` | R/W | `SPEC-sensors-011` | Low/high filtered-voltage state latches; latch одного направления очищает противоположный bit |
| `XDATA[0xF978]` | R/W | `SPEC-sensors-011` | Нормализованный код после offset, Q7 scaling и насыщения; участвует в injector, heater-pause и dwell maps |
| `XDATA[0xFA8D]` | R/W | `SPEC-sensors-011` | Counter отдельного raw selector-0 power caller-а; при `raw<=0x1A` доходит до 6, при большем raw сбрасывается |
| `XDATA[0xF87C]` | R/W | `SPEC-sensors-011` | Счётчик последовательных этапов; в `code_4133` растёт на один тик `RAM_29.0` (Timer-1, 20 мс) при сравнении с `0x60AA`/`0x60C9`. Отдельная wait-ветвь очищает его и увеличивает раз в 50 raw-сравнений. |
| `RAM_29.4` | R/W | `SPEC-sensors-011` | Raw selector-0 state latch: при `raw<=0x1A` набирается шесть вызовов; сбрасывается на recovery `raw>0x1A` |
| `XDATA[0xF9A7].6` | R/W | `SPEC-sensors-011` | Устанавливается при raw-voltage recovery после активного `RAM_29.4`; внешний эффект не установлен |
| `XDATA[0xF95B..0xF95C]` | R/W | `SPEC-sensors-011` | Внутренняя пара состояния power-transition, очищаемая при восстановлении raw selector `0x00` после активной защёлки; контракт не назначает ей отдельный выход |
| `XDATA[0xF9C1]` | R/W | `SPEC-sensors-011` | Обменивается значением с `PSM` в stop/idle-helper пути; не часть фильтра/масштабирования `F978`, полный жизненный цикл открыт |
| `XDATA[0xF804]` | R/W | `SPEC-sensors-011` | Общий байт переиспользуется в foreground count и raw wait-route; очищается на входе во wait-route, в нём 50 low comparisons составляют одну группу |
| `RAM_29.5` | R/W | `SPEC-sensors-011` | Вторая защёлка последовательного перехода: задаётся после первого порога `F87C`; влияет на выбор `0x60C9` и дальнейший путь |
| `XDATA[0xF9A7].4` | R/W | `SPEC-sensors-011` | Очищается при прохождении первого `F87C` порога и вызове `ENG_STOP`; более широкая семантика бита не назначена |
| `XDATA[0xF9A8].6` | R/W | `SPEC-sensors-011` | Очищается в достигнутом температурно-индексированном raw wait-route; внешняя семантика не установлена |
| `XDATA[0xF8C2]` | R/W | `SPEC-sensors-011` | Очищается на той же ветви, где выполняются `SET_OUT_PIN_STATE` и запись `P9.0`; функция поля неизвестна |
| `IDATA[0xAB]` | W | `SPEC-sensors-011` | Перед terminal watchdog-serviced loop записывается `0xA5`; роль значения не установлена |
| `XDATA[0xF9B1]` | R/W | `SPEC-sensors-012` | Reset raw seed, затем предыдущее квантованное значение с выхода helper-а |
| `XDATA[0xF9B2]` | R/W | `SPEC-sensors-012` | Reset threshold `(raw+0x0A) mod 256`; строгий порог кандидата |
| `XDATA[0xF9B3..0xF9B4]` | R/W | `SPEC-sensors-012` | 16-битное состояние delta-аккумулятора; обновление modulo `2^16`, без насыщения |
| `XDATA[0xF9B5]` | R/W | `SPEC-sensors-012` | Байтовый счётчик последовательного `candidate>F9B2`; сброс при неуспехе/gate skip, latch на 51-м проходе от нуля |
| `XDATA[0xF9C2]` | R/W | `SPEC-sensors-012` | Общий status byte: диагностический путь устанавливает bit 2/3 по `P1.3`, не очищая противоположный; есть другие владельцы |
| `IDATA[0x4D]` | R/W | `SPEC-sensors-007` | Ограниченная базовая выборка канала 7 для отдельного событийного пути |
| `XDATA[0xF8B3..0xF8B7]` | W | `SPEC-sensors-008` | Условный снимок P1/P4/P8/P5/P6 соответственно |
| `XDATA[0xF9C9]` | R/W | `SPEC-sensors-004` | Однократная защёлка температурного квалификатора: устанавливается после двух строгих порогов; отдельно читается как gate очистки счётчиков в `CLR_ERROR_STATUS`, не является выходом драйвера |
| `XDATA[0xF873]` | R/W | `SPEC-sensors-004`, `RESET_0` | Счётчик этапа синхронизации после запуска: reset-path изменяет/сбрасывает его по своим gates; selector-4 consumer сравнивает его с `CODE[0x60B5]` перед диагностикой диапазона. Это runtime-count, не физическая температурная величина |
| direct bits `0x1B`, `0x23` | R/W | `SPEC-sensors-004` | Взаимоисключающие внутренние флаги низкого/высокого результата selector-4 относительно калиброванного ADC-диапазона; этот producer задаёт их RAM-состояние, не DTC или pin output |
| `IDATA[0x7A].7` | R | `SPEC-sensors-004` | Bypass gate исследованного аккумуляторного пути |

## Внутренние идентификаторы

| ID | Адрес/объект |
|---|---|
| `MOD03_VAR01` | bit-address `0x43` |
| `MOD03_VAR02` | `XDATA[0xF80B]` |
| `MOD03_VAR03` | `XDATA[0xF80C]` |
| `MOD03_VAR04` | `XDATA[0xF80D]` |
| `MOD03_VAR05` | `XDATA[0xF80E]` |
| `MOD03_VAR06` | `XDATA[0xF8A9]` |
| `MOD03_VAR07` | `XDATA[0xF813..0xF814]` |
| `MOD03_VAR08` | `XDATA[0xF819..0xF81A]` |
| `MOD03_VAR09` | `XDATA[0xF81D..0xF81E]` |
| `MOD03_VAR10` | `XDATA[0xF812]` |
| `MOD03_VAR11` | `XDATA[0xF825]` |
| `MOD03_VAR12` | `XDATA[0xF826]` |
| `MOD03_VAR13` | `IDATA[0x49]` |
| `MOD03_VAR14` | `XDATA[0xF99B]` |
| `MOD03_VAR15` | `XDATA[0xF99A]` |
| `MOD03_VAR16` | `XDATA[0xF9C7]` |
| `MOD03_VAR17` | `XDATA[0xF9C8]` |
| `MOD03_VAR18` | `XDATA[0xF99E]` |
| `MOD03_VAR19` | direct bits `0x1E` and `0x26` |
| `MOD03_VAR20` | `XDATA[0xF876..0xF877]` and `XDATA[0xF896..0xF897]` (raw pressure pair published for diagnostics; filtered-pressure state pair; source labels at listing `0xE1EF` and `0xE1FF`) |
| `MOD03_VAR21` | `XDATA[0xFF40]` |
| `MOD03_VAR22` | `IDATA[0x4D]` |
| `MOD03_VAR23` | `IDATA[0x74]` (`KNOCK_LO`) and `IDATA[0x75]` (`KNOCK_HI`); event-time ADC7 residual pair: `KNOCK_LO = max(ADDATH - MOD03_VAR22, 0)`, `KNOCK_HI = 0`; input is a separate ADC7 sample |
| `MOD03_VAR24` | `XDATA[0xF8B3..0xF8B7]` |
| `MOD03_VAR25` | `XDATA[0xF9C9]` |
| `MOD03_VAR26` | `XDATA[0xF873]` |
| `MOD03_VAR27` | direct bit `0x1B` |
| `MOD03_VAR28` | direct bit `0x23` |
| `MOD03_VAR29` | `IDATA[0x7A].7` |
| `MOD03_VAR30` | `XDATA[0xFF3F]` |
| `MOD03_VAR31` | `XDATA[0xF827]` |
| `MOD03_VAR32` | `XDATA[0xF8B2]` |
| `MOD03_VAR33` | `XDATA[0xF824]` |
| `MOD03_VAR34` | `XDATA[0xF98C]` |
| `MOD03_VAR35` | direct bit `0x1D` |
| `MOD03_VAR36` | direct bit `0x25` |
| `MOD03_VAR37` | `XDATA[0xF995]` |
| `MOD03_VAR38` | `XDATA[0xF996]` |
| `MOD03_VAR39` | direct byte `0x52` |
| `MOD03_VAR40` | `XDATA[0xF950..0xF951]` |
| `MOD03_VAR41` | `XDATA[0xF9C3]` |
| `MOD03_VAR42` | direct bits `0x18` and `0x20` |
| `MOD03_VAR43` | `XDATA[0xF978]` |
| `MOD03_VAR44` | `XDATA[0xFA8D]` |
| `MOD03_VAR45` | `XDATA[0xF9B1]` |
| `MOD03_VAR46` | `XDATA[0xF9B2]` |
| `MOD03_VAR47` | `XDATA[0xF9B3..0xF9B4]` |
| `MOD03_VAR48` | `XDATA[0xF9B5]` |
| `MOD03_VAR49` | `XDATA[0xF9C2]` |
| `MOD03_VAR50` | `XDATA[0xF5FF]` (packed ADC request-2 result) |
| `MOD03_VAR51` | `XDATA[0xFAA8]` (returned `ADDATH` snapshot) |
| `MOD03_VAR52` | `XDATA[0xF811]` (downstream smoothed state) |
| `MOD03_VAR53` | `XDATA[0xF8B8]` (previous throttle position state) |
| `MOD03_VAR54` | `XDATA[0xF87C]` (отдельный счётчик последовательного перехода) |
| `MOD03_VAR55` | `RAM_29.4` (защёлка raw-selector-квалификации) |
| `MOD03_VAR56` | `XDATA[0xF9A7].6` (бит, устанавливаемый при raw recovery) |
| `MOD03_VAR57` | `XDATA[0xF95B..0xF95C]`, внутренняя пара состояния power-transition, очищаемая при raw selector `0x00` recovery |
| `MOD03_VAR58` | `XDATA[0xF964]` (scaled selector-2 publication) |
| `MOD03_VAR59` | `XDATA[0xF9C1]` (значение, передаваемое между RAM-state и `PSM`) |
| `MOD03_VAR60` | `RAM_29.5` (последовательная защёлка main stop/wait route) |
| `MOD03_VAR61` | `XDATA[0xF804]` (переиспользуемый цикл-счётчик) |
| `MOD03_VAR62` | `XDATA[0xF9A7].4` (бит, очищаемый после первого stop-порога) |
| `MOD03_VAR63` | `XDATA[0xF9A8].6` (бит, очищаемый на финальном wait-пороге) |
| `MOD03_VAR64` | `XDATA[0xF8C2]` (байт, очищаемый перед watchdog-serviced loop) |
| `MOD03_VAR65` | direct byte `0x4E` (индекс температурной таблицы; два известные writers ограничивают его диапазон `0..0x24`) |
| `MOD03_VAR66` | `IDATA[0xAB]` (байт, устанавливаемый в `0xA5` перед terminal loop) |

## Кодовые таблицы и калибровочные байты

| Адреса | Доступ | Владелец | Формат и граница доказанного |
|---|---|---|---|
| `CODE[0x6104..0x6124]` | R | `SPEC-sensors-003..004` | 33-байтовая таблица, используемая исследованным преобразованием; физическая единица и соответствие каналу неизвестны |
| `CODE[0x5EF0]`, `CODE[0x5EF1]` | R | `SPEC-sensors-005` | Два порога сырых байтов; в pinned BIN `0x04` и `0xFD`, без инженерной шкалы |
| `CODE[0x5F00]` | R | `SPEC-sensors-003`, `005..007`, `009` | Конфигурационный байт; биты управляют разными путями, не единый датчиковый selector |
| `CODE[0x5F03]` | R | `SPEC-sensors-006` | Бит 0 выбирает ADC request `0x56/0x52` в широкополосной ветви |
| `CODE[0x5FB5..0x5FB6]` | R | `SPEC-sensors-004` | Строгие пороги unsigned delta и текущего преобразованного значения для `F9C9`; инженерная роль/калибровочные единицы не назначены |
| `CODE[0x62AC..0x63AB]` | R | `SPEC-sensors-006` | 256 байтовых элементов; индекс — сырой `ADDATH` 0..255. SHA-256 среза reference BIN: `229995B5AF85942589829C8A39E56CDD6F53112C732B637B4EC057E90C9D9364`; инженерная шкала не установлена |
| `CODE[0x98A7..0x99A6]` | R | `SPEC-sensors-009` | 256 байтовых элементов, каждый `0x80` в reference BIN; SHA-256 среза: `5A5F307AA9CE504D9235634F15CF382E8914C49FBD8DD4D4C47136C917886F7B`. Физический смысл и потребитель публикации не подтверждены |
| `CODE[0x6067..0x606D]` | R | `SPEC-sensors-010` | Семь throttle-калибровок: `27 87 02 64 0A FA 50` в reference BIN; baseline, slope, window width, maximum, input bounds и jump threshold |
| `CODE[0x7208..]` | R | `SPEC-sensors-010` | Lookup normalized throttle-code → axis value; нормальный путь даёт индекс 0..100, достижимый fallback-диапазон и полный extent ещё не установлены |
| `CODE[0x9D3C..]` | R | `SPEC-sensors-010` | 3D fallback lookup по оборотам и наполнению; точные extent/оси/масштаб требуют отдельного resource audit |
| `CODE[0x60BA..0x60C0]`, `CODE[0x60CA]` | R | `SPEC-sensors-011` | Voltage range/quantizer/raw-comparison calibration: `3D AE 39 EA 0D 68 B0`, `1A`; физическая шкала не установлена |
| `CODE[0x5F6E]`, `CODE[0x5FAF]`, `CODE[0x5FF1]`, `CODE[0x5FF2]` | R | `SPEC-sensors-010..011` | Значения `10 14 06 14`: coefficient/cycle counts, не миллисекунды без измеренной cadence |
| `CODE[0x60AA]`, `CODE[0x60C9]`, `CODE[0xA2B1+direct[0x4E]]` | R | `SPEC-sensors-011` | Байты `0A`, `78`; `0x60AA/0x60C9` сравниваются с `F87C` раз в 20 мс (значения 10/120 тиков). Таблица temperature-indexed имеет 37 используемых байтов для индексов `0..36`; её временная единица и шкала остаются неустановленными |
| `CODE[0x5FA6]`, `CODE[0x5FA7]` | R | `SPEC-sensors-012` | Selector-3 seed offset `0A` и strict counter threshold `32`; счёт вызовов нельзя переводить во время без cadence |
| `CODE[0x5FE7..0x5FE8]`, `CODE[0x609E..0x609F]` | R | `SPEC-sensors-013` | Две пары порогов selector-2 Lean/Rich comparison: `17 18` и `17 1F`; выбор зависит от `RAM_29.7` и предыдущего `RAM_2C.7`; вольтовая шкала не подтверждена |

`MOD03_TBL01` — `CODE[0x6104..0x6124]` (33 байта); `MOD03_TBL02` — два порога
`CODE[0x5FB5..0x5FB6]`; `MOD03_TBL03` — два порога `CODE[0x5EF0..0x5EF1]`;
`MOD03_TBL04` — таблица `CODE[0x62AC..0x63AB]` (256 байтовых элементов);
`MOD03_TBL05` — таблица `CODE[0x98A7..0x99A6]` (256 байтовых элементов,
значение каждого байта в reference BIN — `0x80`). Границы сверены с pinned
source и срезами закреплённого reference BIN; физические шкалы таблиц не
считаются установленными. `MOD03_TBL06` — семь throttle-калибровок
`CODE[0x6067..0x606D]`; `TBL07` и `TBL08` — два throttle lookup-а с пока
неполным extent; `TBL09` — voltage calibration set; `TBL10` — voltage/
throttle cycle constants; `TBL11` — selector-3 diagnostic constants. Все
значения сверены с закреплённым BIN, но не заменяют физических измерений.
`MOD03_TBL12` — четыре selector-2 Lean/Rich thresholds; их шкала и
электрическое соответствие не подтверждены. `MOD03_TBL13` — scalar
`CODE[0x60AA]=0x0A`, `TBL14` — scalar `CODE[0x60C9]=0x78`, `TBL15` — 37-byte
read `CODE[0xA2B1..0xA2D5]`, indexed by direct byte `0x4E` in the range
`0..0x24` at both known writers. For TBL15 the reference-BIN slice SHA-256 is
`CCC66F68A49C56E9300D4CE320E05D76D733452C7379A3943254A0E71592BE2C`; bytes:
`30 30 30 30 30 30 30 30 30 28 20 18 14 10 0F 0E 0D 0C 0B 0A 09 08 08 08 08 08 08 08 08 30 50 64 64 64 64 64 64`.
The table read extent and source-bounded index range are now fixed for these
callers; the comments' engineering axis/time unit and natural runtime selection
remain unverified.

## Внешние модельные входы

AIN0/1/2/3/4/5/7/8 — стимулы Keil C509-L, а не номера выводов, гарантированные
для реального ЭБУ. Схемные кандидаты R11/124 привязаны только к этой ревизии;
ни один из них не считается matching hardware для reference BIN до отдельного
подтверждения. Векторы не моделируют сопротивление датчика, жгут, обрыв,
короткое замыкание, загрузку входа или реальные аналоговые защиты.

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
