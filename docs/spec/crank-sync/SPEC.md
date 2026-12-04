# Синхронизация коленвала и планирование событий — MOD04

Статус модуля: черновик. SPEC-crank-006–010 — локальные function-level
контракты; 001–005 и сквозная достижимость/интеграция остаются открытыми.
`locked` здесь означает, что заявленные локальные переходы и snapshots
сопоставлены с эталонным BIN в Keil, но не означает проверку работающего ECU.
Документ отделяет наблюдения BIN от пока не подтверждённой физической роли.

Референсный образ: HEX SHA-256
E4BB92E8B7D09486CEFEAA3F4BCE2DF4970BAE14DBFBFA687F5561997DC8E920.
Эмулятор: Keil µVision 5.38.0, модель C509-L, настроенные 12 MHz.
Это частота тестовой модели, а не базового профиля ЭБУ: пользователь подтвердил
кварц номиналом `16 MHz` на всех Январь 7.2; этот семейный номинал принят как
`fOSC=16 MHz`. Допуск кварца и фактическая частота конкретной платы здесь не
измерялись.
Хэши исходников и границы контрактов сведены в
[`SOURCE-CENSUS.md`](SOURCE-CENSUS.md).

## Границы модуля

В модуль входят Timer 2/CC3, внешний запрос INT6, вычисление разности
захватов, внутреннее фазовое состояние, подготовка слотов событий, compare
регистры и локальная отмена/повторное разрешение событий. Физический профиль
датчика, абсолютный угол, цилиндровая принадлежность и электрическая роль
выходов не выводятся из соседства кода или портовых переходов.

## Phase Sync via Misfire — политика выбора синхронизации

До захвата 720-градусной фазы двигатель работает в попарном режиме. После
успешной синхронизации выбранный источник защёлкивается до перезапуска: потеря
ДФ во время работы выставляет/сохраняет P0340, но не сбрасывает фазу и не
запускает fallback на пропуске.

Конфигурация читается из флагов комплектации в CTP BIN. `gen_j7.py` связывает
исходный `CODE[0x6051]` с экспортным `CODE[0xFE00]` (бит 5 — наличие ДФ), а
`CODE[0x6052]` — с `CODE[0xFE01]` (бит 7 — «Пуск в фазированном режиме»).
Генератор проверяет это соответствие; отдельная калибровка наличия ДФ не
создаётся. Разрешение fallback хранится отдельно в
`Calibration_Sync_Phase_By_Misfire`.

| Наличие ДФ | Fallback пропуском | «Пуск в фазированном режиме» | Поведение до синхронизации |
|---|---|---|---|
| Да | Нет | Включён | Ожидать ДФ; по его сигналу синхронизироваться сразу. При ошибке ДФ оставаться в попарном режиме. |
| Да | Да | Включён | Сначала синхронизация по ДФ. Если при старте ДФ неисправен и активен P0340, разрешить синхронизацию пропуском только на ХХ; P0340 не снимать. |
| Да | Любое | Выключен | Валидный ДФ фиксирует синхронизацию только после выхода на ХХ. Если при этом fallback разрешён и P0340 активен, допускается синхронизация пропуском на ХХ. |
| Нет | Да | Не влияет | Синхронизация пропуском только на ХХ. |
| Нет | Нет | Не влияет | Оставаться в попарно-параллельном режиме. |

Нормировка фазы детонации проверена только для профиля `60_2`. Для
`60_plus_2`, `36_1` и `36_plus_1` её соответствие угловой шкале не проверено;
эти профили требуют отдельной проверки до использования детонационных карт.

Условие активного P0340 требуется только для fallback при установленном ДФ.
Если ДФ физически отсутствует, разрешение `Calibration_Sync_Phase_By_Misfire`
и признак ХХ достаточны. DTC формируется и стареет только модулем диагностики;
обработчик синхронизации его не очищает и не переводит в STORED.

Синхронизация по пропуску остаётся экспериментальной гипотезой Stage 4.
Предполагается, что контролируемое отключение топлива и последующая просадка
ускорения коленвала дают различимый признак фазы. Однако текущие контракты
MOD04 не устанавливают профиль репера, абсолютную ВМТ или физическое
соответствие event-канала цилиндру; `SPEC-misfire-001` использует lane-индексы,
не доказанные как номера цилиндров. Требуются стендовая проверка причинной
связи, окна по цилиндру и порога `Expected Misfire Drop`. Активировать
принудительный пропуск можно только при активном признаке ХХ; текущий producer
`Idle_Mode_Is_Active()` пока является заглушкой с безопасным значением 0.

Основные контракты:

| Пункт | Tier | Контракт |
|---|---|---|
| SPEC-crank-001 | A | Инициализация таймера, разрешение захвата и вход в INT6 |
| SPEC-crank-002 | A | Модульная разность CC3 и классификация интервалов |
| SPEC-crank-003 | A | Формирование и публикация пар параметров событий |
| SPEC-crank-004 | A | Сопоставление слота и запись compare-регистров |
| SPEC-crank-005 | A | Остановка и повторное разрешение захвата/выходов |
| SPEC-crank-006 | A-core | Переход в разрешённое состояние EX6 и подготовка XDATA |
| SPEC-crank-007 | A-core | Линейное отключение EX6 и очистка выходных разрешений |
| SPEC-crank-008 | A-core | R3/R4 dispatch и selector checks (часть A) |
| SPEC-crank-008-B | A-core | Shared-state gate и выбор канала (часть B) |
| SPEC-crank-008-C | A-core | XDATA command и результат выхода (часть C) |
| SPEC-crank-009 | A-core | Обработка канала P4.4/P4.7 по коду режима |
| SPEC-crank-010 | A-core | Обработка канала P4.6/P4.5 по коду режима |

## SPEC-crank-001 — инициализация и приём захвата

Входы: тактирование C509-L, Timer 2, CC3, разрешения IEN0/IEN1 и внешний
сигнал на периферийном входе P1.3/INT6/CC3. Цифровой контракт начинается на
периферийном входе; привязка P1.3 к разъёму или датчику относится к board map.

Подтверждённые исходником операции reset/configuration path: очистка счётчика
Timer 2; запись PRSC=0xD5, T2CON=0x85 и CTCON=0xC3; настройка CCEN; раздельное
разрешение INT6 и глобальных прерываний после подготовительных действий.
Параметры Timer 2 в сочетании с таблицей делителей C509-L дают частоту
fOSC/96, то есть 96/fOSC секунд на один счёт. В используемой 12 MHz модели
это 8 µs; при номинальном профиле Январь 7.2 `fOSC=16 MHz` расчётное значение
составляет 6 µs. Это перевод аппаратного делителя в номинальные секунды, а не
измерение периода на конкретной плате.

Данные источника и динамики не сводятся к одному моменту:

* В одном reset-started checkpoint при PC=0xFF002E2F симулятор наблюдал
  CCEN=0. Это фиксирует только этот checkpoint.
* Исходный конфигурационный путь содержит CCEN=0x4C. По C509-L manual
  CCEN[7:6]=01 включает захват CC3 по восходящему фронту. Достижимость этого
  пути из обычного reset-профиля и время его исполнения не следует из одного
  seeded теста.
* В отдельном тесте с явно заданными CCEN=0x40, EAL и IEN1.5 восходящий
  переход P1.3 вызвал захват CC3 и вход в INT6. Перед фронтом Timer 2 был
  0xA4EA, захваченное значение — 0xA4EB. Другой способ подать тот же фронт
  дал 0xA4EA; расхождение на один тик запрещает использовать эти тесты для
  абсолютной задержки края.
* В изолированной паре тестов нисходящий переход P1.3 не вызвал захвата или
  входа в INT6, а восходящий вызвал оба события. Это характеристика
  настроенной симуляторной модели, а не полярность физического датчика.

При входе в INT6 аппаратный захват доступен как CC3H:CC3L (адреса C7:C6).
Использование расширения до 32 бит, устранение переполнения и калибровка
длительности между входным фронтом и значением CC3 не подтверждены.

Инициализация bank-3 очищает IDATA 0x18..0x1F. В ветви первого принятого
захвата при нулевом начальном состоянии сохраняются текущая CC3 и первая
модульная разность. Это задаёт первую базовую пару только после первого
события; время до него нельзя считать периодом зуба. Точная идентичность
байта, называемого в исходнике признаком первого захвата, требует отдельной
проверки псевдонимов адреса.

## SPEC-crank-002 — разность захватов и фазовый классификатор

Состояния в представлении спецификации:

* MOD04_VAR01 — внутренний байт фазы IDATA[0x05]; это код состояния, не угол,
  зуб, цилиндр или RPM.
* MOD04_VAR02 — предыдущий захват в bank-3 IDATA[0x1A..0x1B].
* MOD04_VAR03 — scratch-значение текущей разности в bank-3
  IDATA[0x18..0x19].
* MOD04_VAR04 — предыдущий интервал в bank-3 IDATA[0x1C..0x1D].
* MOD04_VAR05 — bit-address 0x31.1, условие классификатора.
* MOD04_VAR06 — bit-address 0x3B, путь обхода начального классификатора.
* MOD04_VAR07 — bit-address 0x35, маркер синхронизации/ресинхронизации;
  физический смысл и владельцы вне локальной цепочки открыты.

При обычном входе вычисляется беззнаковая разность
D = (CC3 − previous_capture) modulo 65536. Она записывается как 16-битное
значение; перенос/заём между байтами является частью результата, а не
ошибкой. Классификатор сравнивает D с предшествующим интервалом P из
MOD04_VAR04; отдельный расчёт RPM в его входы не входит.
Преобразование выбранного интервала в downstream-байты `RPM_XX`, `RPM_1`,
`RPM_RT` и `RPM_RT_32` описано отдельно в интеграционном дополнении файла
[`sensors/SPEC.md`](../sensors/SPEC.md); оно не является частью локального
фазового классификатора.

Нормативная source-derived таблица ветвления:

| Входное состояние | Проверка | Результат |
|---|---|---|
| MOD04_VAR06 установлен | Начальный delta/phase prefix обходится | Продолжить общий путь слотов/событий; не считать это новым захватом baseline |
| MOD04_VAR05 сброшен | Ветвь классификатора закрыта | Установить marker 0x35, обнулить фазовый байт, сбросить биты 0x32/0x33; выполнить наблюдаемые записи маски compare и P4 |
| Фаза 0 или 1, gate установлен | Отношение D/P не проверяется | Увеличить фазу; сохранить D как P и текущую CC3 как предыдущий захват |
| Фаза 2 или 3 | U=2P переполняется 16 бит | Фаза становится 2; P обновляется до D и предыдущий захват — до CC3 |
| Фаза 2 или 3, U помещается | M=abs(D−U), требуется ceil(P/2) ≤ M ≤ 2P включительно | При D<U — фаза 3 и обновить обе базовые величины; при D≥U и входной фазе 3 — фаза 4, обновить захват, очистить три указанных состояния и оставить P; при входной фазе 2 — фаза 2 и обновить обе базовые величины; выход за окно также ведёт в reject-ветвь фазы 2 с обновлением базовых величин |
| Фаза 4 | D и P сравниваются беззнаково | Принимается ceil(P/2) ≤ D ≤ min(65535, P+floor(P/2)); принятие ведёт в фазовый event/slot путь. Иначе биты 0x27.2/0x27.1 выбирают tracking или resynchronization path |
| P=0 | Результат арифметики беззнаковых сравнений | Для фаз 2/3 и 4 принимается только D=0; это не доказывает достижимость P=0 в рабочем режиме |

Для фазы 2/3 окно проверяется через M=abs(D−2P), только если удвоение
помещается в 16 бит. Равенства на нижней и верхней границах включены.
Для фазы 4 верхнюю границу можно записать насыщенным выражением, но в
исходной операции отдельная проверка D≥P использует беззнаковую разность;
не заменять её знаковым вычитанием.

Динамические данные подтверждают отдельные граничные точки и группы
состояний, но не полную таблицу всех 65536×65536 входов, не физическую
периодичность коленвала и не достижимость всех ветвей на штатном профиле.
Контролируемые точки и натуральные pulse sequences перечислены в
vectors.json.

## SPEC-crank-003 — подготовка и публикация параметров событий

Исходниковый путь строит четыре 4-байтовые записи во внутреннем окне
IDATA[0x80..0x8F]. Известная публикация копирует первые восемь байт не
непрерывным адресным порядком: источники 0x80..0x83 попадают в слоты
0x14..0x17, затем 0x84..0x87 — в 0x10..0x13. Планировщик сравнивает
индексную часть пары с текущим внутренним event slot, а вторую часть
использует при формировании кандидата compare. Названия «индекс» и «доля»
описывают только локальные роли байтов, а не градусы или время.

Producer-side pointer loop инкрементирует адрес на 4 и явно записывает четыре
байта по `0x80`, `0x84`, `0x88` и `0x8C`, то есть формирует весь диапазон
`0x80..0x8F`. Перед каждым четырёхбайтовым commit он очищает `EAL`, после
записи устанавливает `EAL`; отдельный 16-байтовый атомарный commit и
сохранение прежнего состояния `EAL` в этом блоке отсутствуют. Найденный ранее
snapshot-копировщик `MOD00_FNDF24` читает только `0x80..0x87`, но это не
единственный consumer: EX6-handler `MOD00_FN0105` выбирает запись из всех
четырёх слотов по `IDATA[0x43]` и копирует её в `IDATA[0x10..0x17]`.
Отображение `0→0x88`, `1→0x8C`, `2→0x80`, `3→0x84` и выбор половины
приёмника подтверждены в `reset-and-startup/SPEC.md` (`SPEC-reset-007`,
`SPEC-reset-040`). Поэтому consumer для `0x88..0x8F` установлен; остаются
только условия естественного выбора слота и физическая интерпретация события.

До расчёта используется direct byte 0x62
(`MOD06_VAR27`): это общее состояние, которое читают и изменяют несколько
путей УОЗ/ХХ, а не отдельный producer MOD04. Source census MOD06 перечисляет
найденные прямые обращения по исходному символу, но естественный порядок
writers и их достижимость для каждой конфигурации не определены. На одном
непрерывном исходниковом маршруте `0x3BFC..0x3DF7` запись по адресу `0x3D56`
является последней явной записью в byte `0x62` перед генератором записей;
это не доказывает выбор маршрута штатным профилем. Единицы
координаты, естественные селекторы и задержка до потребления также открыты.

Один reset-started synthetic pulse test оставил записи/слоты неизменными,
другой достиг заполненных слотов и ненулевых compare-регистров. Эти
наблюдения не показывают, что импульсы вызвали создание каждой записи, и
не дают полного producer→consumer oracle.

## SPEC-crank-004 — слоты и compare-регистры

На установленном пути текущий event slot сопоставляется с четырьмя индексами
пар в IDATA[0x10..0x17]. Сравнения идут последовательно; совпадения не
объявляются взаимоисключающими. Один контролируемый match обновил
E5:E4 и CC1EN, а тест miss пропустил все четыре пары и сохранил нулевые
compare-регистры. Изолированные writer-тесты наблюдали записи в пары
E5:E4, F5:F4, F3:F2 и E7:E6 при разных slot/mode input.

Состояние R6=0x38 добавляет interval к CC3, сбрасывает/устанавливает
CCEN.7, меняет биты 0x93 и 0xC5, продвигает slot и выбирает dispatch 0x1B.
R6=0x39 использует общий путь с dispatch 0x1C; прочие slots — общий путь
с диспетчеризацией 0x1D. Slot 0x1E обнуляет dispatch и увеличивает
MOD04_VAR08 modulo 4. Slot 0x3B обнуляет slot/dispatch и проверяет
P1.2, bit 0x30 и счётчик. Человеческие названия фаз и выходов этим значениям
не присваиваются.

В pinned source одинаковая fixed-point операция повторена для четырёх
публикуемых пар: `R6==IDATA[0x10]` использует fraction `IDATA[0x11]`,
`R6==IDATA[0x12]` — `IDATA[0x13]`, `R6==IDATA[0x14]` — `IDATA[0x15]`,
`R6==IDATA[0x16]` — `IDATA[0x17]`. У пар `0x12/0x13` и `0x16/0x17` перед
расчётом дополнительно требуется сброшенный bit address `0x2A.2`. Для каждой
совпавшей пары вычисляется кандидат compare. Пусть `P` — беззнаковая пара
`R5:R4` (младший байт `R4`), `F` — второй байт выбранной пары, а `C=R3:R2` —
capture, ранее загруженный обработчиком из `CC3H:CC3L`. Точная целочисленная
операция:

```text
D = (2 * P) mod 65536
A = floor(D * F / 256)
compare = (C + A) mod 65536
```

Это не угол и не масштабированное время: `P` и `C` — сырые счётчики Timer 2,
а `F` — байт доли. В исходнике произведение собирается как старшие 16 бит
24-битного `D*F`; переполнение при удвоении `P` отбрасывается до умножения.
Таблица ниже фиксирует source-local ветвление после расчёта; `CMx` — сырое имя
compare-регистра, не назначение цилиндра или физического выхода.

| Пара | Дополнительный gate | Получатели результата |
|---|---|---|
| `0x10/0x11` | Нет gate `0x2A.2` в ветви match | При `Options.5=1` — `CM4` и `CM7`; иначе `IDATA[0x90]=3` выбирает `CM4`, `=1` выбирает `CM7`, остальные значения пропускают эту публикацию |
| `0x12/0x13` | `0x2A.2` должен быть сброшен | `CM4` и `CM7` |
| `0x14/0x15` | Нет gate `0x2A.2` в ветви match | При `Options.5=1` — `CM6` и `CM5`; иначе `IDATA[0x90]=0` выбирает `CM6`, `=2` выбирает `CM5`, остальные значения пропускают эту публикацию |
| `0x16/0x17` | `0x2A.2` должен быть сброшен | `CM6` и `CM5` |

Для каждого фактически записываемого регистра его бит `CMEN` локально
сбрасывается перед записью и устанавливается после. В ветвях пар `0x10/0x11`
и `0x14/0x15` выбранные биты `P4.4/.7` или `P4.6/.5` очищаются при ненулевом
`MOD00_VAR68`; при нуле `MOD00_VAR68` эти ветви не меняют соответствующие защёлки.
Ветви `0x12/0x13` и `0x16/0x17` устанавливают свои биты P4. Точное активное
SFR-окно всё ещё зависит от `SYSCON.RMAP`. Обновление выполняется по одному
каналу: его enable выключен на время записи пары байтов, затем возвращается.
В этом source block нет окружающей маски `EAL`, поэтому четыре compare-цели
не являются одной атомарной публикацией; фактические гонки/прерывания на
границах записи отдельно не проверялись. Источник: `j7es.asm:1015–1310`.

Известные reference-BIN seeded vectors с `P=0x0200`, `F=3`, `C=0x1234`
получили `0x1240` на всех четырёх выбранных compare routes: это совпадает с
формулой (`D=0x0400`, `A=0x000C`). Пять граничных наборов ниже выполнены
для каждой из четырёх пар в Keil C509-L через seeded direct-entry ветви.
Все 20 route-результатов совпали с вычисленными оракулами.

| `P` | `F` | `C` | Ожидаемый `D` | Ожидаемый `A` | Compare |
|---:|---:|---:|---:|---:|---:|
| `0x0001` | `0x7F` | `0x0000` | `0x0002` | `0x0000` | `0x0000` |
| `0x0001` | `0x80` | `0x0000` | `0x0002` | `0x0001` | `0x0001` |
| `0x7FFF` | `0xFF` | `0x1234` | `0xFFFE` | `0xFEFE` | `0x1132` |
| `0x8000` | `0xFF` | `0xFFFF` | `0x0000` | `0x0000` | `0xFFFF` |
| `0xFFFF` | `0x00` | `0xFFFF` | `0xFFFE` | `0x0000` | `0xFFFF` |

Трасса `CRANK-COMPARE-BOUNDARY-01` фиксирует все 20 наборов входов,
соответствующие stop-PC, compare-пары `E5:E4`, `F5:F4`, `F3:F2`, `E7:E6` и
маршрутные значения `CMEN=0x10/0x90/0x40/0x60`. Sweep подтверждает границу
`F=0x7F/0x80`, отбрасывание carry при `2*P`, старшую часть 24-битного
произведения и modulo-16 сложение результата. Отдельная трасса
`CRANK-COMPARE-DISPATCH-01` добавляет восемь seeded-векторов: обе ветви
`Options.5` для пар `0x10/0x11` и `0x14/0x15`, допустимые и отвергаемые
значения `IDATA[0x90]`, а также блокировку пар `0x12/0x13` и `0x16/0x17`
при установленном `0x2A.2`. Наблюдаемые compare-регистры и `CMEN` совпали с
ожидаемыми маршрутами во всех случаях.

Текущие vectors подтверждают локальные seeded writer/match/miss ветви и
один synthetic reset-started checkpoint с ненулевыми регистрами. Формула и
локальный selector/gate/output dispatch заданы для всех четырёх пар; полная
естественная очередь событий, интервал между обновлением и compare, выбранный
SFR bank, выходной pin и связь канала с цилиндром остаются незакрытыми.
Seeded арифметические и dispatch-трассы не повышают статус сквозного сценария.

## SPEC-crank-005 — отмена событий и повторное разрешение

Source-visible callers и локальные переходы установлены: `RESET_0` вызывает
`ENG_STOP` по таймерному порогу `F87C/CODE[0x60AA]` и из PSM-reset ветви;
`ENG_STOP` через `code_B334` выключает EX6/gate, очищает `CMEN` при `RMAP=0`,
пишет `0xFF` в latch `P4`, сбрасывает `IDATA[0x7C]` и связанные RPM/stop
состояния. Compare values локально не меняются. Re-arm `code_B304` вызывается
из `code_AC0E` после проверки `READ_ADC >= CODE[0x60CA]`, включает EX6/gate и
обновляет питание/состояние, но не восстанавливает `CMEN`, compare values,
`P4` или bank-3 baseline/phase. Это два разных действия; re-arm не равен
холодному reset. Подробная карта побочных эффектов дана в
`injection-ignition/SPEC.md`, `SPEC-inj-004`.

Логический firmware contract закрывает source-defined effects и callers.
Reset-started stop/restart и первый естественный capture/compare после re-arm
не проверены: это отдельная динамическая трасса, оставленная незапущенной в
`injection-ignition/vectors.json`. Также не установлены фактическая активная
карта `RMAP`, соседние compare banks, электрический уровень под нагрузкой и
безопасная принадлежность `P4` конкретному исполнительному устройству.

## Межмодульные связи и открытые границы

1. Синхронизация поставляет фазу/слоты контрактам впрыска и зажигания;
   контракт MOD04 не назначает им угол или цилиндр.
2. Для семейного номинала Январь 7.2 `fOSC=16 MHz` расчётный Timer 2 tick равен
   6 µs; разброс частоты реального кварца и точная привязка BIN к ревизии платы
   не измерены. Симуляторные векторы этого документа сняты при 12 MHz и сами по
   себе не подтверждают физический период.
3. Схемы разных ревизий не связывают доказательно установленный reference
   BIN с конкретным разъёмом/датчиком.
4. M86A missing-gap/camshaft algorithm остаётся сравнительной гипотезой;
   он не подменяет контракт J7ESA. При расхождении авторитетно поведение
   J7ESA, с утверждёнными пользователем исключениями.

## Проверяемые контракты

Пункты 001–005 остаются draft; новые function-level контракты и отдельные
статусы указаны ниже. Ни один reference-BIN вектор не является прохождением
будущей реализации OpenJ7.

---
id: SPEC-crank-006
module: crank-sync
tier: A-core
status: locked
address_bin: 0xB4C6
address_listing: 0xB4C6
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_B304
openj7_name: MOD00_FNB4C6
parent: null
depends_on: []
sfrs: [IEN1, ACC]
vars: [MOD00_VAR26, MOD00_VAR29, MOD00_VAR2C]
tables: []
---
### `SPEC-crank-006` — подготовка разрешённого состояния EX6

- Tier: A-core
- Status: locked
- Complexity: medium
- CFG Functions: `MOD00_FNB4C6`
- Function ID: `MOD00_FNB4C6`
- CFG scope: линейный блок `0xB4C6..0xB4F5`, без условных дуг
- Source evidence: `j7es.asm:13901–13927`, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst:36151–36185`; все 27 instruction rows совпали с BIN
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; 27/27 instruction bytes совпали с listing
- Linkage: `MOD00_FNB4C6` | source=j7es.asm:13901@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | listing=0xB4C6 | bin=0xB4C6 | bytes=C2 4E
- SFR/биты: `IEN1.5/EX6`, `ACC`
- Переменные: IDATA `0x26.1`, `0x29.5/.6`, `0x2C.2`; XDATA `0xF810`, `0xF9A7`, `0xF9A8`, `0xF95B..0xF95C`
- Таблицы: —
- Vectors ref: `CRANK-ENABLE-HELPER-01`, `CRANK-ENABLE-HELPER-02`, `CRANK-ENABLE-HELPER-03`

<!-- SEMANTIC:contract:BEGIN -->
Линейный helper без аргументов и условных переходов. Он сбрасывает IDATA
биты `0x29.6/.5`, устанавливает `0x2C.2`, маскирует XDATA `0xF810` операцией
`AND 0xFC`, очищает bit 4 XDATA `0xF9A8`, обнуляет `0xF95B/C`, устанавливает
bits 3 и 6 текущего значения `0xF9A7`, затем устанавливает `IDATA 0x26.1` и
разрешает `IEN1.5/EX6`. После этого вызывающая сторона получает управление
через `RET`. Физические роли отдельных XDATA-флагов не предполагаются.

Статическая source/listing/BIN-цепочка точна для всей функции. Все три
Keil direct-entry vectors совпали с ожидаемыми IDATA/SFR/XDATA/P4 значениями.
Первоначальные snapshot-mismatch были вызваны неверным stimulus: он записывал
`SYSCON=0x00`, меняя reset-конфигурацию памяти; при сохранении reset-default
`SYSCON=0xA1` XDATA seed и последующие read-modify-write совпали. Это не дефект
snapshot-парсера и не расхождение BIN.
<!-- SEMANTIC:contract:END -->

<!-- SEMANTIC:algorithm:BEGIN -->
1. Сбросить `IDATA 0x29.6/.5`, установить `IDATA 0x2C.2`; прочитать
   `XDATA[0xF810]` и записать `value AND 0xFC`; прочитать `XDATA[0xF9A8]`,
   очистить bit 4 и записать байт; записать ноль в `XDATA[0xF95B/C]`.
   Побочные эффекты: меняются перечисленные IDATA/XDATA; ACC и DPTR
   используются для чтения/записи и содержат промежуточные результаты.
2. Прочитать `XDATA[0xF9A7]`, установить bit 3 и записать, затем повторно
   прочитать байт, установить bit 6 и записать. Побочные эффекты: требуемое
   итоговое значение равно `old_value OR 0x48`; меняются XDATA, ACC и DPTR.
3. Установить `IDATA 0x26.1` и разрешить `IEN1.5/EX6`, затем вернуть
   управление вызывающей стороне.
   Побочные эффекты: обновлены RAM и interrupt-enable; стек обслуживает
   возврат; таблицы/P4 этим шагом не записываются.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:conditions:BEGIN -->
У функции нет собственных условных переходов или вызовов. Естественный
порядок вызова относительно Timer 2/CC3 отдельно не подтверждён. Все три
vectors используют debugger-seeded entry `0xB4C6` и stop PC `0xB4F5`; они
проверяют контракт helper-а, но не доказывают естественную достижимость.
<!-- SEMANTIC:conditions:END -->

#### user_summary
Статически связанный helper подготовки EX6; поведение XDATA подтверждено тремя entry-seeded vectors.

<!-- SEMANTIC:vectors:BEGIN -->
`CRANK-ENABLE-HELPER-01..03` — measured reference-BIN vectors в реестре модуля.
Исторический `_generated/crank-helper-vectors.generated.json` сохраняет
первоначальные невалидные попытки с `SYSCON=0x00`; они не входят в coverage.
<!-- SEMANTIC:vectors:END -->

---
id: SPEC-crank-008-B
module: crank-sync
tier: A-core
status: locked
address_bin: 0xD49E
address_listing: 0xD49E
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_DFAC
openj7_name: MOD00_FND49E
parent: SPEC-crank-008
depends_on: [SPEC-crank-008]
sfrs: [ACC, P4, CMEN]
vars: [MOD00_VAR2A, MOD00_VAR2B, MOD00_VAR2E, MOD00_VAR7C]
tables: []
---
### `SPEC-crank-008-B` — проверка состояния и выбор канала

- Tier: A-core
- Status: locked
- Complexity: complex
- CFG Functions: `MOD00_FND49E`
- Function ID: `MOD00_FND49E`
- CFG branch scope: 0xD4E7, 0xD4ED, 0xD4F3, 0xD4FE, 0xD50B, 0xD518, 0xD525, 0xD52D
- Source evidence: `j7es.asm:17707–17949`, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst:44042–44316`; 150/150 instruction rows byte-match
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; function bytes 150/150 match listing
- Linkage: `MOD00_FND49E` | source=j7es.asm:17707@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | listing=0xD49E | bin=0xD49E | bytes=EB
- SFR/биты: `ACC`, `CMEN`, `P4`; raw register effects only
- Переменные: IDATA `0x2A.6`, `0x2E`, `0x2F.7`, `0x7C`; XDATA `0xF706/0xF707`
- Таблицы: —
- Vectors ref: `CFG-MOD00_FND49E-BB_D4E3-TAKEN`, `CFG-MOD00_FND49E-BB_D4E3-FALLTHROUGH`, `CFG-MOD00_FND49E-BB_D4E9-TAKEN`

<!-- SEMANTIC:contract:BEGIN -->
Эта часть режима R3=6 проверяет готовность shared-state перед выбором команды.
Если младший nibble RAM7C ненулевой, либо старший nibble RAM2E ненулевой,
ветвь завершает запрос с raw status R2=0 и записывает XDATA F95E/F95F=0/1.
При нулевых масках проверяется RAM2A.6; его значение выбирает continuation
или abort-переход. Для selector R4=1..4 устанавливается соответствующий bit
RAM7C[3:0], очищается CMEN mask FB/FD/FE/F7, а RAM2F.7 выбирает F706/F707.
Общие эффекты описывают память и регистры, не физические цилиндры/каналы.
Дальнейшая интерпретация выбранного command byte определена в
`SPEC-crank-008-C`.
<!-- SEMANTIC:contract:END -->

<!-- SEMANTIC:algorithm:BEGIN -->
1. При входе в R3=6 проверить RAM7C[3:0]. Если она равна нулю, продолжить;
   иначе закончить с R2=0 и F95E/F95F=0/1. Побочные эффекты: чтение RAM;
   только terminal-ветвь записывает R2/XDATA.
   BR-009: условие RAM7C[3:0]==0, taken → 0xD4F3; fallthrough → 0xD4E9.
2. Проверить RAM2E[7:4]; ненулевой nibble завершает с R2=0 и F95E/F95F=0/1.
   При нулевом nibble проверить RAM2A.6 для выбора дальнейшего состояния.
   Побочные эффекты: чтение RAM; выходная запись только на terminal path.
   BR-010: условие RAM2E[7:4]!=0, taken → 0xD53D; fallthrough → 0xD4EF.
   BR-011: условие RAM2A.6==1, taken → 0xD4FB; fallthrough → 0xD4F6.
3. Выбрать R4=1..4, установить RAM7C bit 0..3 и очистить соответствующий
   CMEN bit; RAM2F.7 выбирает XDATA F707 при 1, иначе F706. Побочные эффекты:
   чтение selectors/state, запись RAM7C/CMEN; command data не меняется здесь.
   BR-012: условие R4!=1, taken → 0xD508; fallthrough → 0xD500.
   BR-013: условие R4!=2, taken → 0xD515; fallthrough → 0xD50D.
   BR-014: условие R4!=3, taken → 0xD522; fallthrough → 0xD51A.
   BR-015: условие R4!=4, taken → 0xD4DE; fallthrough → 0xD527.
   BR-016: условие RAM2F.7==0, taken → 0xD536; fallthrough → 0xD530.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:conditions:BEGIN -->
Восемь sites измерены для taken и fallthrough на reference BIN. Отдельно
16 reset-started seeded entry vectors прошли всю функцию при R4=1..4,
RAM2F.7=0/1 и selected XDATA=0/nonzero. Измерения подтверждают наблюдаемость
входов/состояния, но не естественную частоту вызова или временной бюджет.
<!-- SEMANTIC:conditions:END -->

#### user_summary
State-gate/channel-selection slice has 16/16 branch-edge probes plus 16 seeded function-path observations.

<!-- SEMANTIC:vectors:BEGIN -->
Восемь изолированных conditional sites покрыты обоими successor-ами (16
measured vectors). Дополнительно 16 reset-started seeded vectors проверили
R4=1..4 × две XDATA pages × zero/nonzero с SYSCON=0xA1. Это не natural IRQ.
<!-- SEMANTIC:vectors:END -->

---
id: SPEC-crank-008-C
module: crank-sync
tier: A-core
status: locked
address_bin: 0xD49E
address_listing: 0xD49E
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_DFAC
openj7_name: MOD00_FND49E
parent: SPEC-crank-008
depends_on: [SPEC-crank-008-B]
sfrs: [ACC, P4]
vars: [MOD00_VAR2A, MOD00_VAR2B, MOD00_VAR2E, MOD00_VAR2F, MOD00_VAR7C]
tables: []
---
### `SPEC-crank-008-C` — чтение команды и результат выходного канала

- Tier: A-core
- Status: locked
- Complexity: complex
- CFG Functions: `MOD00_FND49E`
- Function ID: `MOD00_FND49E`
- CFG branch scope: 0xD54E, 0xD551, 0xD559, 0xD565, 0xD568, 0xD570, 0xD57C, 0xD57F, 0xD587, 0xD593, 0xD596, 0xD59E
- Source evidence: `j7es.asm:17707–17949`, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst:44042–44316`; 150/150 instruction rows byte-match
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; function bytes 150/150 match listing
- Linkage: `MOD00_FND49E` | source=j7es.asm:17707@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | listing=0xD49E | bin=0xD49E | bytes=EB
- SFR/биты: `ACC`, `P4` raw latch bits
- Переменные: IDATA `0x2A.6`, `0x2E`, `0x2F.7`, `0x79`, `0x7C`; XDATA `0xF706/0xF707`, `0xF95D..0xF95F`
- Таблицы: —
- Vectors ref: `CFG-MOD00_FND49E-BB_D54B-TAKEN`, `CFG-MOD00_FND49E-BB_D54B-FALLTHROUGH`, `CFG-MOD00_FND49E-BB_D550-TAKEN`

<!-- SEMANTIC:contract:BEGIN -->
Для выбранного R4=1..4 читается байт из F706/F707 согласно RAM2F.7.
Нулевой command устанавливает соответствующие raw P4/RAM2E state bits,
возвращает R2=0 и записывает F95E/F95F=0/1. Ненулевой command при RAM2A.6=0
очищает соответствующий RAM2E bit, возвращает R2=1 и записывает
F95D/F95E/F95F=5/9/0x63. При RAM2A.6=1 выполняется abort: очищаются RAM79.3
и RAM7C[7:4], возвращается R2=0x31. Индексы R4 сохраняются как raw selector;
P4 не объявляется физическим выходом цилиндра или форсунки.
<!-- SEMANTIC:contract:END -->

<!-- SEMANTIC:algorithm:BEGIN -->
1. По R4 пройти selector checks 1..4, выбрать XDATA F706/F707 через RAM2F.7
   и прочитать command byte. Побочные эффекты: чтение XDATA/selectors; RAM,
   P4 и status меняются в последующих ветвях.
   BR-017: условие R4!=1, taken → 0xD562; fallthrough → 0xD550.
2. Для каждого selector проверить command byte. Ноль задаёт R2=0 и
   F95E/F95F=0/1; неноль переходит к RAM2A.6. Побочные эффекты: R2/XDATA
   status writes; выбранная P4/RAM2E команда зависит от индекса.
   BR-018: условие command!=0, taken → 0xD559; fallthrough → 0xD553.
   BR-020: условие R4!=2, taken → 0xD579; fallthrough → 0xD567.
   BR-021: условие command!=0, taken → 0xD570; fallthrough → 0xD56A.
   BR-023: условие R4!=3, taken → 0xD590; fallthrough → 0xD57E.
   BR-024: условие command!=0, taken → 0xD587; fallthrough → 0xD581.
   BR-026: условие R4!=4, taken → 0xD5B9; fallthrough → 0xD595.
   BR-027: условие command!=0, taken → 0xD59E; fallthrough → 0xD598.
3. For nonzero command, RAM2A.6 selects normal command result or abort.
   Normal result writes selected raw state and `F95D..F95F=5/9/0x63`; abort
   clears RAM79.3/RAM7C[7:4] and writes R2=0x31. Побочные эффекты:
   условные записи IDATA/P4/XDATA; compare-value pairs не изменяются.
   BR-019: условие RAM2A.6==1, taken → 0xD5BD; fallthrough → 0xD55C.
   BR-022: условие RAM2A.6==1, taken → 0xD5BD; fallthrough → 0xD573.
   BR-025: условие RAM2A.6==1, taken → 0xD5BD; fallthrough → 0xD58A.
   BR-028: условие RAM2A.6==1, taken → 0xD5BD; fallthrough → 0xD5A1.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:conditions:BEGIN -->
Все 12 sites измерены для taken/fallthrough; 16 reset-started seeded entry
vectors отдельно проверили выбранные XDATA pages и zero/nonzero cases для
R4=1..4. Измеренный результат относится только к J7ESA BIN на Keil C509-L;
естественный caller и электрическая полярность P4 не выводятся.
<!-- SEMANTIC:conditions:END -->

#### user_summary
Command-result slice has 24/24 branch-edge probes and 16 seeded XDATA path cases.

<!-- SEMANTIC:vectors:BEGIN -->
Двенадцать conditional sites покрыты обоими successor-ами (24 measured
vectors). Шестнадцать function-entry vectors при SYSCON=0xA1 проверили
R4=1..4 × две XDATA pages × zero/nonzero; physical output semantics остаются
неизвестными.
<!-- SEMANTIC:vectors:END -->

---
id: SPEC-crank-009
module: crank-sync
tier: A-core
status: locked
address_bin: 0xD5C6
address_listing: 0xD5C6
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_E0D4
openj7_name: MOD00_FND5C6
parent: null
depends_on: []
sfrs: [ACC, P4]
vars: [MOD00_VAR2B, MOD00_VAR7C]
tables: []
---
### `SPEC-crank-009` — ветви команды для P4.4/P4.7

- Tier: A-core
- Status: locked
- Complexity: complex
- CFG Functions: `MOD00_FND5C6`
- Function ID: `MOD00_FND5C6`
- CFG branch scope: 0xD5C6..0xD61E
- Source evidence: `j7es.asm:17957–18022`, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; source SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst:44324–44397`; 44/44 instruction rows byte-match
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; 44/44 instruction bytes match listing
- Linkage: `MOD00_FND5C6` | source=j7es.asm:17957@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | listing=0xD5C6 | bin=0xD5C6 | bytes=EB
- SFR/биты: ACC, carry, P4.4/P4.7
- Переменные: IDATA 0x7C, 0x2F.7; XDATA 0xF706/0xF707, 0xF960..0xF962
- Таблицы: —
- Vectors ref: `CFG-MOD00_FND5C6-BB_D5C6-TAKEN`, `CFG-MOD00_FND5C6-BB_D5C6-FALLTHROUGH`, `CRANK-SEEDED-MOD00_FND5C6-R4-1-PAGE-0-VALUE-0`

<!-- SEMANTIC:contract:BEGIN -->
Функция получает mode в R3 и возвращает raw status в R2. При R3=0 она
очищает RAM7C.4; при R3=1 сохраняет это состояние. Для обоих значений
считывается P4.4: низкий бит даёт R2=1, высокий — R2=0. При R3=6 очищается и
затем устанавливается RAM7C.4, а XDATA F706/F707 выбирается по RAM2F.7.
Функция устанавливает P4.4 и P4.7. Если выбранный XDATA byte нулевой, R2=0
и RAM7C.4 очищается; иначе R2=1 и в F960/F961/F962 записывается 9/8/0x14.
Иные R3 возвращают raw status R2=0x12. Выводы не присваивают P4 физическую
роль.
<!-- SEMANTIC:contract:END -->

<!-- SEMANTIC:algorithm:BEGIN -->
1. Проверить mode R3=0/1: нулевой mode очищает RAM7C.4, затем проверить
   P4.4; если этот bit установлен, вернуть R2=0, иначе R2=1.
   Побочные эффекты: условно очищается RAM7C.4; читается порт, записывается R2.
   BR-001: если R3!=0, taken → 0xD5D0; fallthrough → 0xD5CB.
   BR-002: если R3!=1, taken → 0xD5E0; fallthrough → 0xD5D5.
   BR-003: если carry от P4.4 равен 0, taken → 0xD61D; fallthrough → 0xD5DC.
2. Для R3=6 очистить, затем установить RAM7C.4; взять XDATA F707 при
   RAM2F.7=1, иначе F706; установить P4.4/P4.7. Нулевое значение возвращает
   R2=0 и очищает RAM7C.4; ненулевое возвращает R2=1 и пишет F960/F961/F962
   =9/8/0x14. Побочные эффекты: меняются RAM7C, P4, R2 и выбранные XDATA.
   BR-004: если R3!=6, taken → 0xD61B; fallthrough → 0xD5E5.
   BR-005: если RAM2F.7==0, taken → 0xD5F4; fallthrough → 0xD5EE.
   BR-006: если выбранный XDATA byte!=0, taken → 0xD605; fallthrough → 0xD5FE.
3. При любом другом R3 вернуть R2=0x12 и завершить вызов. Побочные эффекты:
   изменяется R2 и обслуживается стек возврата; RAM/P4/XDATA не меняются.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:conditions:BEGIN -->
Путь определяется R3, P4.4 и RAM2F.7; R4 не читается. Все шесть conditional
sites измерены с обоими successor-ами; прямые function-entry пробы отдельно
проверили страницы F706/F707 и нулевое/ненулевое значение. Естественные callers
и физическая роль P4 остаются вне этих seeded измерений.
<!-- SEMANTIC:conditions:END -->

#### user_summary
P4.4/P4.7 contract agrees with 12/12 measured branch edges and four XDATA path probes.

<!-- SEMANTIC:vectors:BEGIN -->
12 entry-seeded branch-edge vectors cover both successors at all six conditional
sites. Four reset-started seeded entry probes cover two XDATA pages × zero/nonzero.
SYSCON=0xA1 was present; no natural caller or ECU timing claim is made.
<!-- SEMANTIC:vectors:END -->

---
id: SPEC-crank-010
module: crank-sync
tier: A-core
status: locked
address_bin: 0xD61E
address_listing: 0xD61E
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_E12C
openj7_name: MOD00_FND61E
parent: null
depends_on: []
sfrs: [ACC, P4]
vars: [MOD00_VAR2B, MOD00_VAR7C]
tables: []
---
### `SPEC-crank-010` — ветви команды для P4.6/P4.5

- Tier: A-core
- Status: locked
- Complexity: complex
- CFG Functions: `MOD00_FND61E`
- Function ID: `MOD00_FND61E`
- CFG branch scope: 0xD61E..0xD676
- Source evidence: `j7es.asm:18030–18095`, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; source SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst:44405–44478`; 44/44 instruction rows byte-match
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; 44/44 instruction bytes match listing
- Linkage: `MOD00_FND61E` | source=j7es.asm:18030@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | listing=0xD61E | bin=0xD61E | bytes=EB
- SFR/биты: ACC, carry, P4.5/P4.6
- Переменные: IDATA 0x7C, 0x2F.7; XDATA 0xF706/0xF707, 0xF960..0xF962
- Таблицы: —
- Vectors ref: `CFG-MOD00_FND61E-BB_D61E-TAKEN`, `CFG-MOD00_FND61E-BB_D61E-FALLTHROUGH`, `CRANK-SEEDED-MOD00_FND61E-R4-1-PAGE-0-VALUE-0`

<!-- SEMANTIC:contract:BEGIN -->
Функция получает mode в R3 и возвращает raw status в R2. R3=0 очищает
RAM7C.5; R3=1 оставляет его. Для обоих значений P4.6=0 даёт R2=1,
P4.6=1 — R2=0. При R3=6 RAM7C.4 очищается, RAM7C.5 устанавливается,
XDATA F707/F706 выбирается RAM2F.7, затем устанавливаются P4.6/P4.5. При
нулевом выбранном XDATA байте R2=0 и RAM7C.5 очищается; при ненулевом
R2=1 и F960/F961/F962 получают 9/8/0x14. Другие R3 возвращают R2=0x12.
Функция описывает raw port/state transitions, не физическую роль P4.
<!-- SEMANTIC:contract:END -->

<!-- SEMANTIC:algorithm:BEGIN -->
1. Для R3=0 очистить RAM7C.5; R3=1 перейти к чтению P4.6; установленный
   P4.6 даёт R2=0, нулевой — R2=1. Побочные эффекты: условно меняется RAM7C.5,
   читается P4.6 и записывается R2.
   BR-001: если R3!=0, taken → 0xD628; fallthrough → 0xD623.
   BR-002: если R3!=1, taken → 0xD638; fallthrough → 0xD62D.
   BR-003: если carry от P4.6 равен 0, taken → 0xD675; fallthrough → 0xD634.
2. Для R3=6 очистить RAM7C.4 и установить RAM7C.5; выбрать F707/F706 по
   RAM2F.7, установить P4.6/P4.5; нулевой выбранный byte даёт R2=0 и
   очищает RAM7C.5, ненулевой даёт R2=1 и пишет F960/F961/F962=9/8/0x14.
   Побочные эффекты: меняются RAM7C, P4, R2 и выбранные XDATA.
   BR-004: если R3!=6, taken → 0xD673; fallthrough → 0xD63D.
   BR-005: если RAM2F.7==0, taken → 0xD64C; fallthrough → 0xD646.
   BR-006: если выбранный XDATA byte!=0, taken → 0xD65D; fallthrough → 0xD656.
3. Для других R3 записать raw status R2=0x12 и вернуть управление.
   Побочные эффекты: меняется R2 и обслуживается стек возврата; RAM/P4/XDATA
   не изменяются.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:conditions:BEGIN -->
Путь зависит от R3, P4.6 и RAM2F.7; R4 не читается. Все шесть conditional
sites измерены с обоими successor-ами; прямые function-entry пробы отдельно
проверили страницы F706/F707 и нулевое/ненулевое значение. Естественные callers
и физическая роль P4 остаются вне этих seeded измерений.
<!-- SEMANTIC:conditions:END -->

#### user_summary
P4.6/P4.5 contract agrees with 12/12 measured branch edges and four XDATA path probes.

<!-- SEMANTIC:vectors:BEGIN -->
12 entry-seeded branch-edge vectors cover both successors at all six conditional
sites. Four reset-started seeded entry probes cover two XDATA pages × zero/nonzero.
SYSCON=0xA1 was present; no natural caller or ECU timing claim is made.
<!-- SEMANTIC:vectors:END -->

---
id: SPEC-crank-008
module: crank-sync
tier: A-core
status: locked
address_bin: 0xD49E
address_listing: 0xD49E
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_DFAC
openj7_name: MOD00_FND49E
parent: null
depends_on: []
sfrs: [ACC, P4, CMEN]
vars: [MOD00_VAR26, MOD00_VAR2A, MOD00_VAR2B, MOD00_VAR2E, MOD00_VAR79, MOD00_VAR7C]
tables: []
---
### `SPEC-crank-008` — многоветвевой выбор команды выходного канала

- Tier: A-core
- Status: locked
- Complexity: complex
- CFG Functions: `MOD00_FND49E`
- Function ID: `MOD00_FND49E`
- CFG branch scope: 0xD4A1, 0xD4AE, 0xD4B6, 0xD4BF, 0xD4C8, 0xD4D1, 0xD4D5, 0xD4DE
- Source evidence: `j7es.asm:17707–17949`, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst:44042–44316`; 150/150 instruction rows byte-match
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; 150/150 instruction bytes match listing
- Linkage: `MOD00_FND49E` | source=j7es.asm:17707@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | listing=0xD49E | bin=0xD49E | bytes=EB
- SFR/биты: ACC, carry, P4.0..P4.3, CMEN
- Переменные: IDATA 0x2A.6, 0x2E, 0x2F.7, 0x79, 0x7C; XDATA 0xF706/0xF707, 0xF95D..0xF95F
- Таблицы: —
- Vectors ref: `CFG-MOD00_FND49E-BB_D49E-TAKEN`, `CFG-MOD00_FND49E-BB_D49E-FALLTHROUGH`, `CFG-MOD00_FND49E-BB_D4AB-TAKEN`

<!-- SEMANTIC:contract:BEGIN -->
Эта часть `MOD00_FND49E` задаёт первичную классификацию R3/R4 и режимов
R3=0/1. Аргументы остаются raw selectors: R3 — mode, R4 — subchannel; R2 —
raw status. При R3=0 выполняется очистка RAM79.3 и RAM7C[7:4]. При R3=1
проверяется выбранный P4.2/.1/.0/.3 для R4=1..4: низкий bit даёт R2=1,
высокий — R2=0; неподдержанный R4 даёт R2=0x12. Неизвестные R3 проходят к
R3=6 классификатору либо завершаются raw status согласно branch outcomes.
Обработка состояния R3=6 разделена между `SPEC-crank-008-B` и
`SPEC-crank-008-C`; P4 не отождествляется с физическим каналом.
<!-- SEMANTIC:contract:END -->

<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать R3 и выполнить последовательность условий mode 0/1. Только
   R3=0 очищает RAM79.3 и RAM7C[7:4]; при R3=1 перейти к P4-selector.
   Побочные эффекты: чтение R3; условная запись в IDATA 0x79/0x7C.
   BR-001: условие R3!=0, taken → 0xD4AB; fallthrough → 0xD4A3.
   BR-002: условие R3!=1, taken → 0xD4DB; fallthrough → 0xD4B0.
2. В mode 0/1 сравнить R4 с 1..4, затем проверить соответствующий P4 bit.
   Побочные эффекты: чтение R4/P4; запись raw status R2; остальные RAM/SFR
   не меняются в этих selector checks.
   BR-003: условие R4!=1, taken → 0xD4BC; fallthrough → 0xD4B8.
   BR-004: условие R4!=2, taken → 0xD4C5; fallthrough → 0xD4C1.
   BR-005: условие R4!=3, taken → 0xD4CE; fallthrough → 0xD4CA.
   BR-006: условие R4!=4, taken → 0xD4DE; fallthrough → 0xD4D3.
   BR-007: условие selected P4 bit==0, taken → 0xD549; fallthrough → 0xD4D7.
   BR-008: условие R3==6, taken → 0xD4E3; fallthrough → 0xD4E0.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:conditions:BEGIN -->
Каждая условная дуга в этой части измерена отдельно для taken и fallthrough
на reference BIN. Изолированные probes подтверждают только переходы branch-PC,
а не естественную достижимость mode/callers. Остальные ветви R3=6 описаны
отдельными связанными пунктами B/C.
<!-- SEMANTIC:conditions:END -->

#### user_summary
Mode/selector slice: 16/16 branch edges measured; R3/R4 remain raw selectors, not physical channel labels.

<!-- SEMANTIC:vectors:BEGIN -->
Восемь conditional sites имеют 16/16 entry-seeded edge probes. Повторные
function-entry seeded probes используют SYSCON=0xA1; естественные callers и
аппаратная достижимость не измерялись и не утверждаются.
<!-- SEMANTIC:vectors:END -->

---
id: SPEC-crank-007
module: crank-sync
tier: A-core
status: locked
address_bin: 0xB4F6
address_listing: 0xB4F6
source_file: ../../../../j7esa-v0.4.9-git/source/j7es.asm
reference_name: code_B334
openj7_name: MOD00_FNB4F6
parent: null
depends_on: []
sfrs: [IEN1, CMEN, P4]
vars: [MOD00_VAR26, MOD00_VAR7C]
tables: []
---
### `SPEC-crank-007` — линейное отключение EX6 и выходных разрешений

- Tier: A-core
- Status: locked
- Complexity: trivial
- CFG Functions: `MOD00_FNB4F6`
- Function ID: `MOD00_FNB4F6`
- CFG scope: блок `0xB4F6..0xB506`, 7 инструкций, без ветвей и вызовов
- Source evidence: `j7es.asm:13935–13941`, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; SHA-256 `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst:36193–36199`; 7 instruction rows exact
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; 7/7 bytes match listing
- Linkage: `MOD00_FNB4F6` | source=j7es.asm:13935@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | listing=0xB4F6 | bin=0xB4F6 | bytes=C2 BD
- SFR/биты: `IEN1.5/EX6`, `CMEN` в активном окне `RMAP=0`, `P4`
- Переменные: IDATA `0x26.1`, `0x7C`
- Таблицы: —
- Vectors ref: `CRANK-STOP-HELPER-01`

<!-- SEMANTIC:contract:BEGIN -->
Функция не читает аргументы и выполняет фиксированную последовательность:
сбрасывает `IEN1.5/EX6` и `IDATA 0x26.1`; очищает младший и затем старший
полубайты `CMEN` операциями `AND 0xF0` и `AND 0x0F`; устанавливает latch
`P4` через `OR 0xFF`; обнуляет `IDATA 0x7C` и возвращается. После двух масок
`CMEN=0` в отображаемом окне `RMAP=0`. Compare-value регистры не очищаются.
P4 latch не отождествляется с электрическим уровнем или исполнительным
каналом. Этот контракт заканчивается на программной защёлке P4; назначение
канала задаётся board map, а не выводится из функции остановки.

Один Keil C509-L reference-BIN entry-seeded vector проверяет вход `0xB4F6` и
snapshot на `0xB506`: `IEN1=0`, `CMEN=0`, `P4=0xFF`,
`IDATA[0x26]=0`, `IDATA[0x7C]=0`. Это локальная проверка helper-а, не
естественный путь из работающего ECU и не квалификация физического P4.
<!-- SEMANTIC:contract:END -->

<!-- SEMANTIC:algorithm:BEGIN -->
1. Запретить `EX6`, очистить `IDATA[0x26].1` и отключить все compare-каналы,
   последовательно сбросив обе группы битов `CMEN`. Побочные эффекты:
   EX6 и RAM-флаг сброшены; конечный `CMEN=0x00` при выбранном `RMAP=0`;
   compare-value пары не меняются.
2. Установить все защёлки `P4` и обнулить `IDATA[0x7C]`, затем вернуть
   управление вызывающему коду. Побочные эффекты: latch `P4=0xFF`, RAM byte
   обнулён, адрес возврата снимается со стека; другие RAM/XDATA/таблицы
   функция не меняет.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:conditions:BEGIN -->
Путь безусловный: входящие значения RAM, IEN1, CMEN и P4 не меняют
последовательность. Snapshot снят перед RET. Вывод о CMEN ограничен seeded
`SYSCON=0`; другие `RMAP` не измерялись.
<!-- SEMANTIC:conditions:END -->

#### user_summary
Seven-instruction disable helper matches one measured reference-BIN vector.

<!-- SEMANTIC:vectors:BEGIN -->
`CRANK-STOP-HELPER-01` — Keil µVision 5.38.0, C509-L, direct-entry seeded;
BIN SHA `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`,
INI SHA `8B1D3CC8738E04A74CE652D28140C2B71CBA04F56CB8AE32C6645FBC5EE15AA9`,
log SHA `CD2A5FA69DD19EEDC7A531ED05D836BCFB75CF1FBFCE772350FD79E27972EBCB`.
Все запрошенные поля совпали; `STATES=10` не переводится во время ЭБУ.
<!-- SEMANTIC:vectors:END -->

---
id: SPEC-ff-B940
module: crank-sync
tier: A-core
status: locked
address_bin: 0xB940
address_listing: 0xB940
source_file: j7es.asm
reference_name: CALC_SPEED_RPM_INDEX
openj7_name: MOD00_FNB940
parent: null
depends_on: []
sfrs: ["DPL", "MD0", "MD1", "MD4", "MD5"]
vars: ["запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: [SPEED_RPM_TABLE_0x9E3C]
---

### `SPEC-ff-B940` — Контракт синхронизации 0xB940

- Function ID: `MOD00_FNB940`
- Entry: `0xB940`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xB940..0xB987`
- Входы/выходы машинного профиля: чтение: DPL(0x82), IDATA-0x24.bit4, MD0(0xE9), MD1(0xEA), MD4(0xED), MD5(0xEE); запись: DPL(0x82), IDATA-0x24.bit4, MD0(0xE9), MD1(0xEA), MD4(0xED), MD5(0xEE); косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAF7A.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
Пусть `N = XDATA[0xF8AE]`, а `D = XDATA[0xF94B] × 256 + XDATA[0xF94A]`. При `D > 0` один проход вычисляет `Q = floor(N × 256 / D)`, затем `Q2 = floor(Q / 2)`. Программа проверяет старший байт `Q2`: если он ненулевой, в `XDATA[0xF952]` публикуется 0, а прежний индекс `XDATA[0xFA98]` сохраняется; иначе индекс равен `min(low_byte(Q2), 31)`, записывается в `XDATA[0xFA98]`, а байт `CODE[0x9E3C + index]` публикуется в `XDATA[0xF952]`. При `D = 0` аппаратное деление устанавливает `ARCON.MDOV`; функция не проверяет этот статус и выполняет ту же проверку/публикацию по оставшемуся результату MDU. Поэтому отношение SPEED/RPM определено контрактом только для `D > 0`.

Метка калибровки в `.j7` не сопоставлена; комментарий листинга задаёт семантическую роль таблицы как отношение SPEED/RPM (/1000), поэтому далее она называется «Таблица индекса скорости/оборотов» и не выдаётся за точное имя редактора.

Перед каждой попыткой вычисления функция очищает бит повтора `IDATA[0x28].4`, затем запускает деление. Обработчик захвата `IE0_0` устанавливает этот бит после обновления захватных данных. Если захват произошёл во время деления, функция повторно считывает `N` и `D` и пересчитывает результат; выход разрешается только после прохода без установленного бита. Таким образом, `IDATA[0x28].4` — межпрограммный признак «захват обновился во время MDU», а не неизвестный физический флаг. Для корректного табличного результата предусловие — `D != 0`: при нулевом делителе C509 устанавливает `ARCON.MDOV`, но данная функция ошибку не проверяет и выполняет последующие шаги.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать младший байт делителя из XDATA[0xF94A] и старший байт из XDATA[0xF94B]. Прочитать числитель из XDATA[0xF8AE] и умножить его на 256, чтобы сформировать делимое. Побочные эффекты: входные ячейки XDATA не изменяются.
2. Выполнить беззнаковое деление 16-битного делимого на 16-битный делитель с помощью аппаратного блока деления C509. Побочные эффекты: блок формирует частное и остаток; при делителе 0 устанавливается ARCON.MDOV.
3. Прочитать частное и остаток и проверить признак нового захвата во время деления `IDATA[0x28].4`. BR-001: если обработчик `IE0_0` установил признак, повторить цикл с шага 1; если признак сброшен, перейти к шагу 4. Побочные эффекты: установленный признак очищается в начале следующего прохода; входные ячейки перечитываются.
4. Сдвинуть 16-битное частное вправо на один разряд. Побочные эффекты: сформировано новое 16-битное значение; младший бит исходного частного отброшен.
5. Проверить, ненулевой ли старший байт сдвинутого частного. BR-002: если ненулевой, перейти к шагу 8; иначе перейти к шагу 6. Побочные эффекты: при ненулевом старшем байте ячейка XDATA[0xFA98] не обновляется.
6. BR-003: если младший байт сдвинутого частного меньше 31, сохранить его; иначе выбрать значение 31. Условие BR-003: `low_byte < 31`; taken → шаг 7 (сохранить младший байт), fallthrough → шаг 7 (сохранить 31). Побочные эффекты: сформирован индекс таблицы в диапазоне 0..31.
7. Записать индекс в XDATA[0xFA98] и прочитать по нему байт таблицы отношения SPEED/RPM в CODE[0x9E3C..0x9E5B]. Побочные эффекты: XDATA[0xFA98] обновлена; табличный байт выбран как результат.
8. Свести ветви: использовать 0 из шага 5 либо байт таблицы «Таблица индекса скорости/оборотов» (`CODE[0x9E3C..0x9E5B]`) из шага 7. Записать выбранный результат в XDATA[0xF952] и завершить вызов. Побочные эффекты: окончательный результат опубликован; остаток деления не возвращается. При `D=0` флаг ошибки MDU не проверяется; выходной байт не является допустимым отношением SPEED/RPM.
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 39/39 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
8 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNB940-BB_B940-TAKEN`, `CFG-MOD00_FNB940-BB_B940-FALLTHROUGH`, `CFG-MOD00_FNB940-BB_B96A-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Контракт синхронизации 0xb940 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNB940-BB_B940-TAKEN`, `CFG-MOD00_FNB940-BB_B940-FALLTHROUGH`, `CFG-MOD00_FNB940-BB_B96A-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:14839-14886`.
- Listing evidence: pinned ASEM listing, lines `37237-37293`, PC `0xB940`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `39/39` instruction-byte matches.
