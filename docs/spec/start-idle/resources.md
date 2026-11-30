# MOD08: адресные ресурсы пуска и ХХ

Идентификаторы временные; финальные имена назначаются после Phase 1 naming
pass. Они намеренно не повторяют символы исходника.

## Изменяемые состояния и координаты

| ID | Адрес/представление | Доступ | Контракт | Роль и граница |
|---|---|---|---|---|
| `MOD08_VAR01` | `IDATA[0x2A].6` | R/W | `SPEC-start-001` | Программный gate первой стартовой ветви; setter/clearer находятся в `RESET_0` |
| `MOD08_VAR02` | `IDATA[0x2A].5` | R/W | `SPEC-start-001` | Второй программный gate; устанавливается вместе с `.6`, сбрасывается на двух переходах `RESET_0` |
| `MOD08_VAR03` | `IDATA[0x2A].1` | R/W | `SPEC-start-001` | Разрешение/состояние дополнительного участка второй ветви |
| `MOD08_VAR04` | `XDATA[0xF887..0xF888]` | R/W | `SPEC-start-001` | Две температуры lookup-координаты, публикуются из `TWAT` |
| `MOD08_VAR05` | `TWAT_RT` (`direct[0x4E]`) | R/W | `SPEC-start-001`, `002` | Квантованный температурный индекс для одномерных таблиц |
| `MOD08_VAR06` | `RPM_RT` (`direct[0x57]`) | R/W | `SPEC-idle-001` | Преобразованная координата оборотов; это не вход скорости автомобиля |
| `MOD08_VAR07` | `XDATA[0xF89E]` | RW | `SPEC-start-001` | Насыщаемый cycle counter |
| `MOD08_VAR08` | `XDATA[0xF829]` | RW | `SPEC-start-001` | Period counter before/after ordered threshold tests |
| `MOD08_VAR09` | `XDATA[0xF89B..0xF89C]` | W | `SPEC-start-001` | Первая рассчитанная пара |
| `MOD08_VAR10` | `XDATA[0xF837..0xF838]` | W | `SPEC-start-001` | Вторая выбранная пара |
| `MOD08_VAR11` | `IDATA[0x2A].3` | R/W | `SPEC-start-002` | Gate и state, снимаемый при coolant threshold |
| `MOD08_VAR12` | `XDATA[0xF872]` | RW | `SPEC-start-002` | Byte, обнуляемый на fixed threshold |
| `MOD08_VAR13` | `IDATA[0x2A].4` | R | `SPEC-idle-001` | Выбор candidate-ветви target caller |
| `MOD08_VAR14` | `XDATA[0xF84A]` | RW | `SPEC-idle-001..003` | Целевой byte положения ХХ |
| `MOD08_VAR15` | `XDATA[0xF849]` | R | `SPEC-idle-001` | Нижняя reference bound target |
| `MOD08_VAR16` | `XDATA[0xF847]` | R | `SPEC-idle-001` | Условная верхняя bound/reference speed |
| `MOD08_VAR17` | `IDATA[0x2C].2` | R | `SPEC-idle-001` | Gate условного верхнего ограничения |
| `MOD08_VAR18` | bit address `0x5D` (`IDATA[0x2B].5`) | R/W | `SPEC-idle-001` | Сбрасывается перед вызовом регулятора |
| `MOD08_VAR19` | `XDATA[0xF97B]`, `[0xF97A]`, `[0xFA94]`, `[0xFA96]` | RW | `SPEC-idle-001` | Четыре состояния, очищаемые caller-путём |
| `MOD08_VAR20` | `CODE[0x5F00].0` | R | `SPEC-idle-001`, `003`, `004` | Пропуск адаптера/выбор альтернативного actuator route |
| `MOD08_VAR21` | `direct[0x7A].5` | R | `SPEC-idle-002..003` | Ранний/пост-count gate; alias-имя исходника не нормативно |
| `MOD08_VAR22` | `XDATA[0xF851..0xF855]` | RW | `SPEC-idle-003` | Byte counter and 16-bit accumulated sample window |
| `MOD08_VAR23` | `XDATA[0xFF48]` | R | `SPEC-idle-003` | Входной sample byte; физическая величина не доказана |
| `MOD08_VAR24` | `XDATA[0xF8BE]` | RW | `SPEC-idle-003` | Saturating delay counter |
| `MOD08_VAR25` | bit address `0x49` | R | `SPEC-idle-003` | State bit participating in adaptation gates |
| `MOD08_VAR26` | `direct[0x64]` | RW | `SPEC-idle-001`, `004` | Target/output byte in the local stepper interface |
| `MOD08_VAR27` | `direct[0x65]` | RW | `SPEC-idle-004` | Current-position byte |
| `MOD08_VAR28` | `direct[0x67]` | RW | `SPEC-idle-004` | Countdown which defers step work |
| `MOD08_VAR29` | `direct[0x66]` | RW | `SPEC-idle-004` | Movement tracker |
| `MOD08_VAR30` | `P6.1`, `P6.2` | R/W | `SPEC-idle-004` | Candidate two-phase output bits; board load unqualified |
| `MOD08_VAR31` | `IDATA[0x2C].1` | R | `SPEC-idle-002..003` | Regulator initialization/adaptation state gate |
| `MOD08_VAR32` | `CODE[0x5F01].6` | R | `SPEC-idle-003` | Suppresses learned-position publication when set |
| `MOD08_VAR33` | direct bit `0x28.5` | R | `SPEC-idle-004` | Bypasses the stepper subroutine |
| `MOD08_VAR34` | `IDATA[0x2D].5` | R | `SPEC-idle-003` | One of the adaptation reset predicates |
| `MOD08_VAR35` | `XDATA[0xFF57].0` | R | `SPEC-idle-003` | Enables comparison of error against coolant-indexed threshold |
| `MOD08_VAR36` | аппаратный bit address `0xF5` | R | `SPEC-idle-001` | Suppresses target publication when set |
| `MOD08_VAR37` | `XDATA[0xF84B]` | RW | `SPEC-idle-003` | Reference target compared with the current target |
| `MOD08_VAR38` | `TWAT` (`direct[0x49]`) | R/W | `SPEC-start-001` | Расчётный байт температуры после ADC/table conversion или fallback |
| `MOD08_VAR39` | `RPM_XX` (`direct[0x53]`) | R/W | `SPEC-start-002` | Внутренний байт оценки оборотов для двух порогов выхода из пуска |
| `MOD08_VAR40` | `RPM` (`direct[0x55]`) | R/W | `SPEC-start-001` | Текущая внутренняя координата оборотов перед ограничением speed-index |
| `MOD08_VAR41` | `XDATA[0xF8AF]` | R/W | `SPEC-start-001` | Индекс оборотов с верхним пределом `0x1F` |

## Калибровки и таблицы

| ID | Адрес | Представление | Контракт | Открытая граница |
|---|---|---|---|---|
| `MOD08_TBL01` | `CODE[0x710B]` — *Малая цикловая подача* | 1D, 39 points; X: температура −40…150 °C; cell: цикловая подача топлива, мг/цикл | `SPEC-start-001` | Source helper consumes `F887:F888`; helper rounding is specified separately |
| `MOD08_TBL02` | `CODE[0x7132]` — *Коррекция по RPM* | 1D, 32 points; X: обороты 0…1240 об/мин; cell: коэффициент коррекции | `SPEC-start-001` | Exact fixed-point helper scaling/rounding |
| `MOD08_TBL03` | `CODE[0x7208]` — *Таблица квантования ДПДЗ* | 1D, 101 points; X: положение дросселя 0…100%; cell: нормализованный код АЦП | `SPEC-start-001`, `idle-001` | Source caller range and physical throttle conversion |
| `MOD08_TBL04` | `CODE[0x7A77]` — *Коррекция по дросселю* | 1D, 16 points; X: положение дросселя 0…100%; cell: коэффициент коррекции | `SPEC-start-001` | Exact fixed-point helper scaling/rounding |
| `MOD08_TBL05` | `CODE[0x8C00]` — *Коррекция по температуре ОЖ* | 1D, 39 points; X: температура −40…150 °C; cell: коэффициент коррекции | `SPEC-start-001` | Exact fixed-point helper scaling/rounding |
| `MOD08_TBL06` | `CODE[0x8A99 + TWAT_RT]` — *Обороты полного выхода из режима пуска* | 1D, 39 points; X: температура −40…150 °C; cell: обороты, об/мин | `SPEC-start-001`, `002` | `TWAT_RT` quantization versus physical temperature axis |
| `MOD08_TBL07` | `CODE[0x8A59]` — *Коррекция по времени прокрутки* | 1D, 64 points; X: номер цикла 0…63; cell: коэффициент коррекции | `SPEC-start-001` | Exact fixed-point helper scaling/rounding |
| `MOD08_TBL08` | `CODE[0x7179]` — *Большая цикловая подача* | 1D, 39 points; X: температура −40…150 °C; cell: цикловая подача топлива, мг/цикл | `SPEC-start-001` | Source helper consumes start coordinates; helper rounding is specified separately |
| `MOD08_TBL09` | `CODE[0x6059]` — *Пусковой период* | Scalar; единица `.j7`: такты | `SPEC-start-001` | Counter reset/increment ordering in source |
| `MOD08_TBL10` | `CODE[0x6058]` — *Число тактов с большей подачей* | Scalar; единица `.j7`: такты | `SPEC-start-001` | Equality and comparison order in source |
| `MOD08_TBL11` | `CODE[0x605A]` — *Обороты начала выхода из режима пуска* | Scalar; единица `.j7`: об/мин | `SPEC-start-002` | Source stores/compares a byte; numeric profile value is calibration data |
| `MOD08_TBL12` | `CODE[0x71A0]` — *УОЗ на пуске* | 1D, 32 points; X: обороты 0…1240 об/мин; cell: УОЗ, градусы ПКВ | `SPEC-start-002` | Runtime override `UOZXX_1`; consumer/output mapping |
| `MOD08_TBL13` | `CODE[0x6AA1]` — *Положение РХХ при пуске* | 1D, 39 points; X: температура −40…150 °C; cell: шаги РХХ | `SPEC-start-002` | Runtime override `USSM`; actuator output mapping |
| `MOD08_TBL14` | `CODE[0x9E5C]` — *Желаемое положение РХХ* | 16×16; X-axis ref: *Квантование оборотов* (`0x613C`); Z-axis ref: *Таблица квантования ДПДЗ* (`0x7208`); cell: шаги РХХ | `SPEC-idle-001` | Selected 16-point breakpoints/interpolation and natural selection |
| `MOD08_TBL15` | `CODE[0x75A2]` — *Коррекция по температуре ОЖ* | 1D, 39 points; X: температура −40…150 °C; cell: поправка, шаги | `SPEC-idle-001` | Exact fixed-point helper scaling/rounding |
| `MOD08_TBL16` | `CODE[0x608F]` — *Смещение оборотов ХХ после пуска* | Scalar; единица `.j7`: об/мин | `SPEC-idle-001` | Source saturating-add behavior |
| `MOD08_TBL17` | `CODE[0x6082]` — *Максимальное положение РХХ* | Scalar; единица `.j7`: шаги | `SPEC-idle-001`, `003` | Output scale is the calibrated step value |
| `MOD08_TBL18` | `CODE[0x6084]` — *Минимальный расход воздуха* / `CODE[0x6085]` — *Максимальный расход воздуха* | Two scalars; unit `.j7`: кг/час | `SPEC-idle-002`, `003` | Boundary comparison and calibration values |
| `MOD08_TBL19` | `CODE[0x60F7]` — *Температура холодного пуска для регулирования* | Scalar; единица `.j7`: °C | `SPEC-idle-003` | Delay selector, threshold comparison and call cadence |
| `MOD08_TBL20` | `CODE[0xA2D8]` — *Прямая характеристика РХХ* | 1D, 32 points; X: желаемый расход воздуха 0…51,2; cell: положение РХХ, шаги | `SPEC-idle-003` | Physical actuator calibration |
| `MOD08_TBL21` | `CODE[0x6137]` — *Динамика разгона РХХ* | 1D, 5 points; X: индекс скорости 0…255; cell: время шага, мс | `SPEC-idle-004` | Source index selection and timer behavior |
| `MOD08_TBL22` | `CODE[0x60CC]` — *Количество шагов разгона/остановки* | Scalar; единица `.j7`: шаги | `SPEC-idle-004` | Ramp increment/decrement behavior |
| `MOD08_TBL23` | `CODE[0x60CD]` — *Направление движения РХХ* | Scalar; `.j7` не задаёт единицу | `SPEC-idle-004` | Fitted direction convention |
| `MOD08_TBL24` | `CODE[0x0A2A + direct[0x4E]]` | coolant-indexed byte threshold | `SPEC-idle-003` | Error scale and equality behavior |

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
