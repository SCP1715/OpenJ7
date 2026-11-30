# MOD12: RAM-калибровки и метаданные A2L

## Статус и границы

Статус пакета: `PARTIAL`. Этот модуль нормализует требование OpenJ7 к
выбираемому набору карт в RAM и редактированию при работающем ЭБУ. Подробное
описание уже принятых правил остаётся в
[`docs/ram-calibration-spec.md`](../../ram-calibration-spec.md); здесь оно
сведено к проверяемым межмодульным контрактам. Статус `reviewed` означает
проверенную полноту этих требований и границ по исходникам; он не означает,
что целевая двухбанковая схема уже реализована. Текущее поведение прототипа
отдельно указано в разделе расхождений ниже.

Полный набор product acceptance scenarios `RAMCAP-01..10`, включая паузу
управляющего lookup на границе commit, закреплён в
[`ram-calibration-spec.md`](../../ram-calibration-spec.md) и остаётся нормативным для этой
функции; MOD12-векторы индексируют проверки, но не заменяют их и не меняют
статусы сценариев.

Приоритет поведения J7ESA сохраняется, кроме явно заданных владельцем
расширений OpenJ7. Legacy-окно и selector J7ESA не становятся ID, адресами или
форматом RAM OpenJ7. OpenOLT single-window и native multi-map режим — разные
транспортные профили. A2L описывает калибровки, но не является протоколом
захвата или записи. Пакет не утверждает наличие внешней RAM на типовой плате.

Обычный профиль адресован C509-L. Его 3 КиБ внутренней XRAM расположены по
`0xF400..0xFFFF` и перекрываются с внешним XDATA в том же диапазоне. Внутреннюю
и внешнюю память нельзя суммировать как одновременно доступные банки без
подтверждения выбранного режима и аппаратного декодирования.

## Контракты

### `SPEC-ram-001`: идентичность прошивки и descriptor карт

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The RAM-map manifest binds each writable map to an exact firmware image/profile, validated byte extent, storage type and axis/conversion descriptor. A calibration name or `.j7` address alone is not sufficient BIN identity. This is the OpenJ7 target contract; the current prototype implementation boundary is recorded below.<!-- SEMANTIC:contract:END -->

Каждая карта до захвата описывается неизменяемой записью: стабильный OpenJ7
`map_id`, версия descriptor, профиль/идентичность прошивки, CODE-адрес и
длина источника, число строк/столбцов, размер и представление ячейки, порядок
хранения, отдельные descriptors осей, raw-to-physical преобразования,
допустимые пределы и признаки чтения/записи. Адрес, selector или имя из
формата-источника не используется как runtime `map_id`.

Descriptor допускается к использованию только при совпадении выбранного ECU
профиля, размера BIN и контрольного SHA-256. Несовпадение, неизвестный формат,
переполнение вычислений, диапазон источника за BIN или несогласованные
размерности дают явную ошибку до чтения/записи. A2L-экспорт обязан ссылаться
на те же descriptors и profile binding; A2L не может молча переопределить
геометрию или физический масштаб.

### `SPEC-ram-002`: планирование набора и вместимость

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Preflight computes per-map cell bytes and total required pool with checked wide arithmetic, rejects duplicate/unknown maps and rejects a set exceeding the selected pool before publication. The target dual-bank requirement is a design constraint; the existing C509 adapter currently reserves one 1024-byte pool.<!-- SEMANTIC:contract:END -->

Для карты `i` число байтов полезных ячеек равно `rows_i × columns_i ×
bytes_per_cell_i`. При двух полных банках требуемый объём равен `2 × сумма
полезных ячеек`; к нему прибавляются descriptor/runtime metadata,
transaction scratch, выровненные оси, очередь приёма, диагностические буферы,
общий runtime, стеки и обязательный запас прерываний. Оси, неизменные в CODE,
не входят в payload, но остаются в общей памяти прошивки/сборки.

| Набор байтовых карт | Ячейки в одном банке | Только payload двух банков |
|---|---:|---:|
| Одна 32×32 | 1024 | 2048 байт |
| Четыре 16×16 | 1024 | 2048 байт |
| Одна 32×16 | 512 | 1024 байта |
| Одна 16×16 | 256 | 512 байт |
| Две 16×16 | 512 | 1024 байта |

Это нижние границы, не обещание фактической вместимости. Для 16-битных ячеек
вклад ячеек удваивается. Перед включением набора сборка строит полный бюджет по
linker map и отклоняет конфигурацию, если хотя бы один обязательный сегмент или
guard пересекается/выходит за профиль. Нельзя молча сократить набор, изменить
ширину ячейки или пересчитать оси как часть свободного pool.

Внутри 3-КиБ XRAM максимальный рассмотренный payload 2-КиБ двухбанкового
набора оставил бы только 1 КиБ валового остатка для всех остальных данных.
Это не доказывает вместимость: существующие адресные объекты и стек должны
учитываться в итоговой интегрированной карте. Одно-bank prototype на 1 КиБ не
удовлетворяет требованию атомарного whole-set publication.

### `SPEC-ram-003`: загрузка и публикация активного состояния

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The target startup contract validates profile, descriptors and aggregate capacity before exposing a complete selected set. A failed load must not publish a partial set; successful publication changes active-bank and generation as one safe point. The current source model does not implement whole-set dual-bank publication.<!-- SEMANTIC:contract:END -->

После reset проверяются profile binding, целостность manifest и полный размер
выбранного набора. Defaults всех выбранных карт загружаются в неактивный банк;
до завершения проверок управляющий код не видит частичный набор. При любой
ошибке набор не публикуется, загрузка выдаёт точный код причины, а ECU остаётся
на ROM/default-пути только если он отдельно доказан основным контрактом этой
подсистемы; иначе применяется уже определённая для неё fail-safe реакция.
Fallback нельзя изобретать внутри RAM-модуля. Для каждой обязательной карты
точная реакция при недоступном default остаётся Tier A, пока она не указана в
основном поведенческом контракте.

Публикация выполняется только после успешной проверки всех карт и descriptor.
Control readers фиксируют один `generation` на весь элементарный расчёт и не
смешивают значения из двух банков. Active-bank reference и generation меняются
как единая логическая операция только на control-loop safe point. Замена
descriptor selector должна быть atomic для target ABI. Старый bank остаётся
retired и не используется как новый candidate, пока все readers, начавшие
работу с его generation, не завершились. Механизм должен быть допустим для ABI
и приоритетов прерываний C509; число машинных операций, критическая секция и
максимальная задержка доказываются отдельно на target build.

### `SPEC-ram-004`: конкурентное чтение

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->A reader obtains all points needed for one calculation from one map generation within a bounded critical section. The contract distinguishes single-map consistency from cross-map snapshot consistency and prohibits claiming cross-map atomicity without a common generation protocol.<!-- SEMANTIC:contract:END -->

Читатель начинает операцию захватом опубликованных bank/generation, читает
ограниченный набор нужных точек и заканчивает с тем же поколением. Для
двумерной интерполяции все четыре угловые ячейки принадлежат одному bank и
одному поколению; для одномерной — обе соседние точки принадлежат одному
поколению. Переключение банка между отдельными чтениями не может дать
смешанный результат. Никакой ISR не ожидает завершения host-команды и не
выполняет копирование полного набора.

Длительность reader critical section ограничивается измеренным максимумом.
Копирование целой карты под глобальным запретом прерываний запрещено. При
невозможности получить согласованный snapshot читатель сохраняет предыдущий
результат/повторяет чтение согласно контракту подсистемы, но не использует
частично прочитанные значения.

### `SPEC-ram-005`: транзакция изменения

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The target write transaction stages and validates all non-overlapping segments, checks the defined CRC-16/CCITT-FALSE payload integrity and expected generation, then commits once or leaves active data unchanged. This transaction protocol is a requirement, not behavior implemented by the current in-place writev primitive.<!-- SEMANTIC:contract:END -->

Семантика транспорта задаётся MOD07; его байтовые кадры и таймауты не
дублируются здесь. Транзакция содержит `transaction_id`, идентичность map,
ожидаемое исходное поколение, диапазоны/длины и целостность всего изменения.
Все входные сегменты полностью принимаются и проверяются до изменения
неактивного банка. Integrity поле использует CRC-16/CCITT-FALSE над точным
raw payload: `poly=0x1021`, `init=0xFFFF`, `refin=false`, `refout=false`,
`xorout=0x0000`. Переполнение, неизвестный ID, неверная ширина/размерность,
выход за пределы карты, пересечение сегментов, неверный checksum/CRC,
устаревшее поколение, потеря связи или нехватка памяти оставляют active bank и
его generation без изменений.

Успешный `commit` применяет весь набор к неактивному банку, проверяет карту и
manifest, затем ровно один раз публикует новый bank и увеличивает generation.
Повтор команды с тем же `transaction_id` не применяет изменения повторно.
`abort` до публикации отбрасывает staging; потеря связи эквивалентна abort,
если commit не был уже подтверждён. Запись volatile: reset возвращает defaults.
Сохранение edits в NVM в базовую версию не входит.

### `SPEC-ram-006`: OpenOLT single-window совместимость

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The compatibility path is limited to a selected map that fits the legacy 256-byte window and whose J7ESA lookup actually routes through the `0xF832` selector / `0xFE00` page. Extended 32×16 and 32×32 ROM readers bypass that legacy RAM path.<!-- SEMANTIC:contract:END -->

Совместимый профиль OpenOLT может экспортировать или выбирать одну таблицу в
legacy-окне `0xFE00..0xFEFF` с адресным selector, если выбранная карта не больше
256 байт и соответствующий lookup действительно использует это окно. Эта
операция не даёт native-набора из нескольких карт, не поддерживает без
дополнительного reader карты 32×16/32×32 и не является доказательством
внешнего протокола/естественной диагностической сессии.

Native OpenJ7 multi-map API адресует map по собственному ID и не переназначает
`0xFE00`. Native transport и OpenOLT compatibility нельзя включить одновременно
на один и тот же lookup, если профиль явно не задаёт arbitration и атомарный
маршрут. Ошибка или неподдерживаемая карта должна быть видна пользователю,
а не сводиться к записи в старое 256-байтовое окно.

### `SPEC-ram-007`: A2L и RAM descriptors

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->A2L output is generated from the same validated map descriptors as RAM access and preserves raw bytes when type, scale, axes or address binding are not proven. A2L describes calibration metadata; it does not implement RAM transport, write protocol or atomic publication.<!-- SEMANTIC:contract:END -->

A2L-generation строится из проверенной таблицы descriptors, привязанных к BIN
по точной идентичности и address space. Для каждого объекта указываются
геометрия, тип/знаковость/endianness, raw limits, conversion method, оси,
единицы только при наличии доказательства, и read/write access. Неизвестный
scale явно обозначается как raw; численная конверсия из исходника не выводится.
Это физическая граница масштаба и вынесено в
[Stage 5 Physical Input](../PHYSICAL-INPUT-STAGE5.md#calibration-scale).
из одного человекочитаемого названия.

A2L не задаёт способ скачивания в RAM и не превращает CODE-адрес в XDATA
адрес. Import/export calibration values обязан сохранить исходные raw bytes,
проверить BIN binding и не писать назад в прошивку до валидации всех диапазонов.
Создание A2L и создание `.j7` — независимые compile-time/output options,
определённые отдельной спецификацией форматов.

---
id: SPEC-ram-008
module: ram-calibration
tier: A-helper
status: reviewed
address_bin: 0xC05C
address_listing: 0xC05C
source_file: j7es.asm
reference_name: COPY_XRAM
openj7_name: MOD00_FNC05C
parent: null
depends_on: []
sfrs: [DPSEL, DPH, DPL, ACC, SP, PC]
vars: [R2, DPTR-bank-3, DPTR-bank-4]
tables: []
---

### `SPEC-ram-008` — копирование байтов между XDATA DPTR-банками

- Function ID: `MOD00_FNC05C`
- Entry: `0xC05C`
- Tier: A-helper
- Complexity: medium
- Status: reviewed
- Linkage: `MOD00_FNC05C` | source=j7es.asm:15279-15288@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | listing=0xC05C | bin=0xC05C | bytes=75 92 03 E0 A3 75 92 04 F0 A3 DA F4 22
- Входы: `R2` — число байтов; DPTR bank 3 — источник; DPTR bank 4 — назначение; корректный stack frame для `RET`.
- Выходы: копируются `R2` байтов; оба DPTR продвинуты на число байтов; `R2=0`; `DPSEL=4`; `ACC` содержит последний скопированный байт.
- Ветви CFG: `BR-001` — `DJNZ R2,0xC05C`.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->При входе с `R2=N`, где `1≤N≤255`, функция копирует N байтов из XDATA, адресуемой DPTR bank 3, в XDATA, адресуемую DPTR bank 4. Каждый цикл читает байт по текущему DPTR bank 3, увеличивает его, выбирает DPSEL=4, записывает байт по текущему DPTR bank 4 и увеличивает его. После каждого байта `DJNZ` уменьшает R2; при ненулевом результате цикл повторяется. Нормальный выход оставляет `R2=0`, оба указателя увеличенными на N, `DPSEL=4`, а ACC равным последнему прочитанному байту. При входном `R2=0` инструкция DJNZ оборачивает счётчик в 0xFF и выполняет 256 копирований; ноль не означает пустой диапазон. Функция не сохраняет исходный DPSEL, не блокирует прерывания и завершается через RET. Поэтому вызывающая сторона отвечает за корректные указатели/стек и за отсутствие конкурирующего обработчика, который использует DPSEL/те же DPTR-банки во время копирования.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Подготовить указатель источника на DPTR bank 3 и указатель назначения на DPTR bank 4. Число копируемых байтов задаётся входным счётчиком; при нулевом входе байтовый счётчик проходит полный цикл из 256 итераций. Побочные эффекты: меняется выбранная страница указателя.
2. Считать текущий байт XDATA-источника, продвинуть указатель источника, выбрать страницу назначения, записать байт и продвинуть указатель назначения. Побочные эффекты: копируется один байт; оба указателя продвигаются на единицу.
3. Уменьшить остаток на один. **BR-001:** условие — остаток после уменьшения не равен нулю; taken → шаг 2 (скопировать следующий байт), fallthrough → шаг 4 (завершить копирование). Побочные эффекты: нормальный выход оставляет счётчик равным нулю и DPSEL=4; исходный DPSEL не восстанавливается.
4. Вернуть управление с обоими указателями, продвинутыми на число скопированных байтов. Побочные эффекты: ACC содержит последний скопированный байт.
<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Измерены три прямых старта на reference BIN для длины 1, 2 и 3; во всех случаях DPTR bank 3 начинался с `0xF100`, bank 4 — с `0xF200`, а остановка произошла на `0xC069`. Эти seeded пробы проверяют функцию и taken/fallthrough `DJNZ`, но не устанавливают естественный порядок вызова, вызывающий код или поведение конкурентного ISR.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Функция вызывается из нескольких мест (`0xD248`, `0xD93E`, `0xD9B3`) по address/call-site индексам, но это не доказывает, что все callers передают один и тот же профиль памяти или диапазоны. Для `R2=0` фактический 256-байтовый wrap следует машинной инструкции, отдельно не измерялся. Счётчик CYCLE — состояния Keil, не wall-time ECU.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->[`RAM-COPY-XRAM-ONE-BYTE`, `RAM-COPY-XRAM-TWO-BYTES`, `RAM-COPY-XRAM-THREE-BYTES`](vectors.json): три измеренных seeded BIN-вектора; все snapshots совпали с ожидаемыми, loop edge taken наблюдался на длинах 2 и 3, fallthrough — на длине 1 и в конце каждой серии.<!-- SEMANTIC:vectors:END -->

#### user_summary
Копирует заданное число байтов из XDATA через DPTR bank 3 в DPTR bank 4; оставляет DPSEL=4 и продвигает оба указателя.

- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:15279-15288`, function address `0xC05C`.
- Listing evidence: pinned ASEM listing `asem-candidate.lst:38131-38138`, PC `0xC05C-0xC068`.
- BIN evidence: reference image SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; bytes `75 92 03 E0 A3 75 92 04 F0 A3 DA F4 22`.
- Vectors ref: `RAM-COPY-XRAM-ONE-BYTE`, `RAM-COPY-XRAM-TWO-BYTES`, `RAM-COPY-XRAM-THREE-BYTES` (vectors.json).

## Известные геометрии, требуемые владельцем

| Калибровка/группа | Структурное состояние | Payload при текущей геометрии | Ограничение |
|---|---|---:|---|
| Базовое наполнение по дросселю | 16×16, 1 байт | 256 байт | Физическая шкала координат/ячеек не закрыта |
| Базовое наполнение по давлению | 16×16, 1 байт | 256 байт | Нет legacy selector; природный caller/масштабы открыты |
| Коррекция наполнения по дросселю | 16×16; option 32×16 | 256/512 байт | 32×16 ROM reader обходит legacy 256-байтовый RAM path |
| Коррекция наполнения по давлению | 16×16; option 32×32 | 256/1024 байта | 32×32 ROM reader обходит legacy 256-байтовый RAM path |
| УОЗ по дросселю/давлению | две 16×16-кандидатуры | 512 байт суммарно | Оси и формат подтверждаются по отдельности |
| Целевая смесь по дросселю/давлению | две 16×16-кандидатуры | 512 байт суммарно | Не путать target с feedback/adaptation surfaces |
| Смесь ХХ по температуре | 39×1, 1 байт | 39 байт | Без активного legacy selector |
| Базовые угол/задание РХХ | 16×16-кандидатуры | по 256 байт | Дополнительные ХХ curves не объединять с target maps |
| Дополнительный угол ХХ при движении | 32×1, 1 байт | 32 байта | Отдельная характеристика, без активного selector |
| Остальные selector-карты и ХХ-привязки | См. реестр MOD12 | Вычисляется descriptor | Захватывать только при доказанных consumers/descriptor |

Таблица — планируемый roster, а не доказательство, что все карты доступны в
каждом BIN или одновременно помещаются. В полный набор могут добавляться другие
карты без изменения протокольной семантики, если descriptor и budget preflight
проходят те же правила.

## Известные расхождения текущего прототипа с целевым контрактом

Текущий C509 adapter резервирует один contiguous pool `0xF400..0xF7FF`
(1024 байта). Текущий host/C509 core управляет одним bank, публикует захват
каждой карты через флаг `captured`, а `writev` меняет активные bytes in-place
под критической секцией; generation относится к карте. `capture_many` проверяет
aggregate capacity и откатывает newly captured metadata после ошибки, но
вызывает map source reads последовательно. Это полезная модель bounds и
ошибок, но она не удовлетворяет `SPEC-ram-003..005`: whole-set bank publication,
staging write/commit/abort и consistent generation через несколько карт ещё
не реализованы и не проверены на target.

Текущий C509 scaffold также фиксирует отдельные объекты в диапазоне внутренней
XRAM, в частности `0xF9DD..0xF9EB`, `0xF9F0..0xF9F3`, контекст с началом
`0xFB00` и mirror `0xFF00..0xFF32`. Это адресные reservations конкретных
adapter/test configurations, а не готовый полный memory map. Размещение двух
банков нельзя получить механическим увеличением массива: требуется единый
linker/overlay map и проверка отсутствия пересечений со всеми live objects,
стеками и аппаратными окнами.

## Условия закрытия пакета

Пакет закрывается только после выполнения всех пунктов:

1. Для каждого выбранного target BIN есть законченный descriptor manifest и
   трассируемая привязка calibration IDs к consumers.
2. Сборка реального C509 target выдаёт исчерпывающую таблицу сегментов;
   полный заявленный обязательный набор двух банков, runtime, стек, ISR margin
   и диагностические buffers укладываются без overlap.
3. На target или квалифицированной модели доказаны атомарная публикация,
   reader consistency, rollback и измерены предельные critical-section/cycle
   costs для контрольного набора размеров.
4. RAM-запись/сброс/отказ/потеря связи имеют wire-level тесты отдельного
   протокольного профиля и связаны с MOD07.
5. Каждая карта, подлежащая A2L export, имеет проверенные type, axes, raw scale,
   access policy и BIN binding; неизвестные values остаются явными.

Векторы `MOD12-SRC-*` и `MOD12-DYN-*` в [`vectors.json`](vectors.json) —
план проверок, а не выполненные прогоны. Scenario ledger не меняется от
наличия source-oracle примеров.

---
id: SPEC-ff-DB5F
module: ram-calibration
tier: A-core
status: locked
address_bin: 0xDB5F
address_listing: 0xDB5F
source_file: j7es.asm
reference_name: SwithToRAM
openj7_name: MOD00_FNDB5F
parent: null
depends_on: []
sfrs: []
vars: ["чтение XDATA через вычисляемый DPTR"]
tables: []
---

### `SPEC-ff-DB5F` — Контракт RAM-калибровки 0xDB5F

- Function ID: `MOD00_FNDB5F`
- Entry: `0xDB5F`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xDB5F..0xDB94`
- Входы/выходы машинного профиля: чтение: IDATA-0x2B.bit7, INT0, SFR-bit-0xE0; запись: INT0, SFR-bit-0xE0; косвенный доступ: чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xDB5F` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: IDATA-0x2B.bit7, INT0, SFR-bit-0xE0; запись: INT0, SFR-bit-0xE0; косвенный доступ: чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. BR-001: условие: если селектор R3 равен 0, taken → шаг 2; иначе fallthrough → шаг 3. Побочные эффекты: читается selector.
2. Установить latch INT0 и перейти к общей синхронизации на шаге 9. Побочные эффекты: устанавливается latch INT0.
3. BR-002: условие: если R3 равен 1, taken → шаг 4; иначе fallthrough → шаг 5. Побочные эффекты: проверяется selector.
4. Для селектора 1 установить результат R2=0 и перейти к общей синхронизации на шаге 9. Побочные эффекты: обновляется R2.
5. BR-003: условие: если R3 равен 6, taken → шаг 6; иначе fallthrough → шаг 10. Побочные эффекты: проверяется selector.
6. Выбрать XDATA[0xF706] или XDATA[0xF707] по IDATA[0x2B].7. BR-004: условие: если выбранный байт равен нулю, taken → шаг 7; иначе fallthrough → шаг 8. Побочные эффекты: читается выбранная XDATA-ячейка.
7. Установить результат R2=0 и перейти к общей синхронизации на шаге 9. Побочные эффекты: обновляется R2.
8. Установить результат R2=1 и перейти к общей синхронизации на шаге 9. Побочные эффекты: обновляется R2.
9. Согласовать INT0 с инверсией SFR-bit 0xE0, снять carry и завершить обработчик. Побочные эффекты: читается SFR-bit 0xE0, обновляются INT0/SFR-bit 0xE0.
10. Для неподдерживаемого селектора установить carry и завершить обработчик. Побочные эффекты: возвращается признак ошибки; INT0 и SFR-bit 0xE0 не изменяются.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

1. Блок `BB_DB5F` (0xDB5F..0xDB62): 0xDB5F: MOV A,R3; 0xDB60: JNZ 0xDB67. `BR-001`: условие `ACC≠0`; если истинно, taken → `0xDB67`; иначе, fallthrough → `0xDB62`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
2. Блок `BB_DB62` (0xDB62..0xDB67): 0xDB62: SETB bit 0xB2; 0xDB64: LJMP 0xDB6C. Переходы CFG: jump → 0xDB6C. Побочные эффекты: запись INT0.
3. Блок `BB_DB67` (0xDB67..0xDB6C): 0xDB67: MOV A,R3; 0xDB68: XRL A,#0x01; 0xDB6A: JNZ 0xDB77. `BR-002`: условие `ACC≠0`; если истинно, taken → `0xDB77`; иначе, fallthrough → `0xDB6C`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
4. Блок `BB_DB6C` (0xDB6C..0xDB77): 0xDB6C: CLR A; 0xDB6D: MOV C,bit 0xB2; 0xDB6F: CPL C; 0xDB70: MOV bit 0xE0,C; 0xDB72: MOV R2,A; 0xDB73: CLR C; 0xDB74: LJMP 0xDB93. Переходы CFG: jump → 0xDB93. Побочные эффекты: чтение INT0; запись SFR-bit-0xE0.
5. Блок `BB_DB77` (0xDB77..0xDB7C): 0xDB77: MOV A,R3; 0xDB78: XRL A,#0x06; 0xDB7A: JNZ 0xDB92. `BR-003`: условие `ACC≠0`; если истинно, taken → `0xDB92`; иначе, fallthrough → `0xDB7C`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
6. Блок `BB_DB7C` (0xDB7C..0xDB82): 0xDB7C: MOV DPTR,#0xF706; 0xDB7F: JNB bit 0x7F,0xDB83. `BR-004`: условие `bit 0x7F=0`; если истинно, taken → `0xDB83`; иначе, fallthrough → `0xDB82`. Побочные эффекты: чтение IDATA-0x2B.bit7.
7. Блок `BB_DB82` (0xDB82..0xDB83): 0xDB82: INC DPTR. Переходы CFG: fallthrough → 0xDB83. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
8. Блок `BB_DB83` (0xDB83..0xDB86): 0xDB83: MOVX A,@DPTR; 0xDB84: JZ 0xDB88. `BR-005`: условие `ACC=0`; если истинно, taken → `0xDB88`; иначе, fallthrough → `0xDB86`. Побочные эффекты: чтение XDATA через вычисляемый DPTR.
9. Блок `BB_DB86` (0xDB86..0xDB88): 0xDB86: MOV A,#0x01. Переходы CFG: fallthrough → 0xDB88. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
10. Блок `BB_DB88` (0xDB88..0xDB92): 0xDB88: MOV C,bit 0xE0; 0xDB8A: CPL C; 0xDB8B: MOV bit 0xB2,C; 0xDB8D: MOV R2,A; 0xDB8E: CLR C; 0xDB8F: LJMP 0xDB93. Переходы CFG: jump → 0xDB93. Побочные эффекты: чтение SFR-bit-0xE0; запись INT0.
11. Блок `BB_DB92` (0xDB92..0xDB93): 0xDB92: SETB C. Переходы CFG: fallthrough → 0xDB93. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
12. Блок `BB_DB93` (0xDB93..0xDB94): 0xDB93: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.

<!-- SEMANTIC:trace:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 31/31 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
10 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNDB5F-BB_DB5F-TAKEN`, `CFG-MOD00_FNDB5F-BB_DB5F-FALLTHROUGH`, `CFG-MOD00_FNDB5F-BB_DB67-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Контракт ram-калибровки 0xdb5f по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNDB5F-BB_DB5F-TAKEN`, `CFG-MOD00_FNDB5F-BB_DB5F-FALLTHROUGH`, `CFG-MOD00_FNDB5F-BB_DB67-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:19142-19190`.
- Listing evidence: pinned ASEM listing, lines `45677-45733`, PC `0xDB5F`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `31/31` instruction-byte matches.

---
id: SPEC-ff-E72E
module: ram-calibration
tier: A-helper
status: reviewed
address_bin: 0xE72E
address_listing: 0xE72E
source_file: j7es_ram_capture_f.asm
reference_name: GET_2D_RAM_INTERPOLATION
openj7_name: MOD00_FNE72E
parent: null
depends_on: []
sfrs: ["B", "DPL"]
vars: ["чтение XDATA через вычисляемый DPTR"]
tables: []
---

### `SPEC-ff-E72E` — Контракт RAM-калибровки 0xE72E

- Function ID: `MOD00_FNE72E`
- Entry: `0xE72E`
- Tier: A-helper
- Complexity: complex
- Status: reviewed
- CFG branch scope: `0xE72E..0xE74A`
- Входы/выходы машинного профиля: чтение: B(0xF0), DPL(0x82); запись: B(0xF0), DPL(0x82); косвенный доступ: чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xE72E` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), DPL(0x82); запись: B(0xF0), DPL(0x82); косвенный доступ: чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать соседние байты XDATA по адресам, образованным входной позицией; входная доля задаётся отдельно. **BR-001:** условие — второе значение меньше первого; taken → шаг 3 (обработать убывающий участок), fallthrough → шаг 2 (обработать возрастающий участок). Побочные эффекты: указатель чтения продвигается на соседнюю ячейку; оба значения сохранены для расчёта.
2. Если второй байт не меньше первого, вычислить положительную разность, умножить её на долю, прибавить половину шага округления и сложить старший байт результата с первым значением. Побочные эффекты: используется 8×8-битное произведение; XDATA не меняется.
3. Если второй байт меньше первого, взять модуль разности, умножить на долю и вычесть старший байт произведения из первого значения без добавки округления. Побочные эффекты: XDATA не меняется.
4. Вернуть вычисленный байт вызывающей стороне. Побочные эффекты: сохранены рабочее значение в регистре B и продвинутая младшая часть указателя.
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 21/21 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
2 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNE72E-BB_E72E-TAKEN`, `CFG-MOD00_FNE72E-BB_E72E-FALLTHROUGH`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Контракт ram-калибровки 0xe72e по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNE72E-BB_E72E-TAKEN`, `CFG-MOD00_FNE72E-BB_E72E-FALLTHROUGH`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:12-34`.
- Listing evidence: pinned ASEM listing, lines `48337-48359`, PC `0xE72E`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `21/21` instruction-byte matches.

---
id: SPEC-ff-E74A
module: ram-calibration
tier: A-helper
status: reviewed
address_bin: 0xE74A
address_listing: 0xE74A
source_file: j7es_ram_capture_f.asm
reference_name: GET_2D_RAM_VALUE
openj7_name: MOD00_FNE74A
parent: null
depends_on: []
sfrs: ["B", "DPL"]
vars: ["чтение XDATA через вычисляемый DPTR"]
tables: []
---

### `SPEC-ff-E74A` — Контракт RAM-калибровки 0xE74A

- Function ID: `MOD00_FNE74A`
- Entry: `0xE74A`
- Tier: A-helper
- Complexity: complex
- Status: reviewed
- CFG branch scope: `0xE74A..0xE778`
- Входы/выходы машинного профиля: чтение: B(0xF0); запись: B(0xF0), DPL(0x82); косвенный доступ: чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xE74A` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0); запись: B(0xF0), DPL(0x82); косвенный доступ: чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Разложить координату R2 на целый индекс (R2>>3) и дробную часть из младших трёх битов; дробь преобразовать в шаг 32/256. BR-001: условие: если дробная часть равна нулю, taken → шаг 2; иначе fallthrough → шаг 3. Побочные эффекты: вычисляются индекс и доля без записи XDATA.
2. Прочитать единственный элемент XDATA по адресу DPTR+индекс и вернуть его. Побочные эффекты: читается одна ячейка таблицы XDATA.
3. Прочитать соседние значения таблицы XDATA по индексам i и i+1. Вычислить floor((v[i]×(256−f)+v[i+1]×f)/256) и вернуть результат. Побочные эффекты: читаются две соседние ячейки; внешняя RAM не изменяется.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

1. Блок `BB_E74A` (0xE74A..0xE758): 0xE74A: MOV A,R2; 0xE74B: SWAP A; 0xE74C: RL A; 0xE74D: ANL A,#0x1F; 0xE74F: MOV R3,A; 0xE750: MOV A,R2; 0xE751: SWAP A; 0xE752: RL A; 0xE753: ANL A,#0xE0; 0xE755: MOV R2,A; 0xE756: JNZ 0xE75D. `BR-001`: условие `ACC≠0`; если истинно, taken → `0xE75D`; иначе, fallthrough → `0xE758`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
2. Блок `BB_E758` (0xE758..0xE75D): 0xE758: MOV A,R3; 0xE759: MOV 0x82,A; 0xE75B: MOVX A,@DPTR; 0xE75C: RET . Побочные эффекты: запись DPL(0x82); чтение XDATA через вычисляемый DPTR.
3. Блок `BB_E75D` (0xE75D..0xE778): 0xE75D: MOV 0xF0,R2; 0xE75F: MOV A,R3; 0xE760: INC A; 0xE761: MOV 0x82,A; 0xE763: MOVX A,@DPTR; 0xE764: MUL AB; 0xE765: MOV R0,A; 0xE766: MOV R1,0xF0; 0xE768: MOV A,R2; 0xE769: CPL A; 0xE76A: INC A; 0xE76B: MOV 0xF0,A; 0xE76D: MOV A,R3; 0xE76E: MOV 0x82,A; 0xE770: MOVX A,@DPTR; 0xE771: MUL AB; 0xE772: ADD A,R0; 0xE773: MOV R0,A; 0xE774: MOV A,R1; 0xE775: ADDC A,0xF0; 0xE777: RET . Побочные эффекты: чтение B(0xF0); запись B(0xF0), DPL(0x82); чтение XDATA через вычисляемый DPTR.

<!-- SEMANTIC:trace:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 36/36 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
2 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNE74A-BB_E74A-TAKEN`, `CFG-MOD00_FNE74A-BB_E74A-FALLTHROUGH`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Контракт ram-калибровки 0xe74a по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNE74A-BB_E74A-TAKEN`, `CFG-MOD00_FNE74A-BB_E74A-FALLTHROUGH`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:38-76`.
- Listing evidence: pinned ASEM listing, lines `48363-48409`, PC `0xE74A`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `36/36` instruction-byte matches.

---
id: SPEC-final-D9FE
module: ram-calibration
tier: A-helper
status: reviewed
address_bin: 0xD9FE
address_listing: 0xD9FE
source_file: j7es.asm
reference_name: COPY_DALLAS_HASH_RAM
openj7_name: MOD00_FND9FE
parent: null
depends_on: []
sfrs: ["B", "DPL", "DPSEL"]
vars: ["запись XDATA через вычисляемый DPTR", "чтение XDATA через вычисляемый DPTR"]
tables: []
---

### `SPEC-final-D9FE` — Контракт функции по адресу 0xD9FE

- Function ID: `MOD00_FND9FE`
- Entry: `0xD9FE`
- Tier: A-helper
- Complexity: complex
- Status: reviewed
- CFG branch scope: `0xD9FE..0xDA2D`
- Входы/выходы машинного профиля: чтение: B(0xF0), DPL(0x82); запись: B(0xF0), DPSEL(0x92); косвенный доступ: запись XDATA через вычисляемый DPTR, чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xD9FE` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), DPL(0x82); запись: B(0xF0), DPSEL(0x92); косвенный доступ: запись XDATA через вычисляемый DPTR, чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Инициализировать адресную обработку с базы XDATA[0xF6F8], выбрать страницу 0 и использовать R2 как число элементов. Побочные эффекты: устанавливаются DPSEL и рабочий указатель.
2. Для очередного элемента вычислить смещение по формуле 0xA5+3×n, прочитать байт входной страницы и сформировать текущий ключ. Побочные эффекты: читается XDATA и обновляется временный ключ direct-data 0xF0.
3. Прочитать следующий байт на странице 3, объединить его с ключом через XOR и записать преобразованный байт на страницу 4. Побочные эффекты: читается XDATA страницы 3, записывается XDATA страницы 4.
4. BR-001: условие: если число необработанных элементов R2 после уменьшения ненулевое, taken → шаг 2; иначе fallthrough → шаг 5. Побочные эффекты: уменьшается счётчик R2 и при необходимости повторяется обработка.
5. Завершить после обработки заданного числа элементов. Побочные эффекты: завершается без дополнительной записи.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

1. Блок `BB_D9FE` (0xD9FE..0xDA07): 0xD9FE: MOV 0xF0,#0x00; 0xDA01: MOV 0x92,#0x00; 0xDA04: MOV DPTR,#0xF6F8. Переходы CFG: fallthrough → 0xDA07. Побочные эффекты: запись B(0xF0), DPSEL(0x92).
2. Блок `BB_DA07` (0xDA07..0xDA1B): 0xDA07: MOV A,#0x03; 0xDA09: MUL AB; 0xDA0A: ADD A,#0xA5; 0xDA0C: MOV 0xF0,A; 0xDA0E: MOV 0x92,#0x00; 0xDA11: MOVX A,@DPTR; 0xDA12: ADD A,0xF0; 0xDA14: MOV 0xF0,A; 0xDA16: INC DPTR; 0xDA17: MOV A,0x82; 0xDA19: JNZ 0xDA1E. `BR-001`: условие `ACC≠0`; если истинно, taken → `0xDA1E`; иначе, fallthrough → `0xDA1B`. Побочные эффекты: чтение B(0xF0), DPL(0x82); запись B(0xF0), DPSEL(0x92); чтение XDATA через вычисляемый DPTR.
3. Блок `BB_DA1B` (0xDA1B..0xDA1E): 0xDA1B: MOV DPTR,#0xF6F8. Переходы CFG: fallthrough → 0xDA1E. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
4. Блок `BB_DA1E` (0xDA1E..0xDA2C): 0xDA1E: MOV 0x92,#0x03; 0xDA21: MOVX A,@DPTR; 0xDA22: INC DPTR; 0xDA23: XRL A,0xF0; 0xDA25: MOV 0x92,#0x04; 0xDA28: MOVX @DPTR,A; 0xDA29: INC DPTR; 0xDA2A: DJNZ R2,0xDA07. `BR-002`: условие `после декремента R2 ≠ 0`; если истинно, taken → `0xDA07`; иначе, fallthrough → `0xDA2C`. Побочные эффекты: чтение B(0xF0); запись DPSEL(0x92); запись XDATA через вычисляемый DPTR; чтение XDATA через вычисляемый DPTR.
5. Блок `BB_DA2C` (0xDA2C..0xDA2D): 0xDA2C: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.

<!-- SEMANTIC:trace:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 24/24 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
4 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FND9FE-BB_DA07-TAKEN`, `CFG-MOD00_FND9FE-BB_DA07-FALLTHROUGH`, `CFG-MOD00_FND9FE-BB_DA1E-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Контракт функции по адресу 0xd9fe по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FND9FE-BB_DA07-TAKEN`, `CFG-MOD00_FND9FE-BB_DA07-FALLTHROUGH`, `CFG-MOD00_FND9FE-BB_DA1E-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:18889-18916`.
- Listing evidence: pinned ASEM listing, lines `45392-45419`, PC `0xD9FE`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `24/24` instruction-byte matches.
