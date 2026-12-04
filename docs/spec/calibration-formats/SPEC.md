# MOD13: форматы карт CTP и генерация A2L

## Статус и границы

Статус пакета: `PARTIAL`. Спецификация уже ограничивает чтение и безопасный
round-trip двух наблюдавшихся CTM-профилей, описывает известные записи,
оси, конверсии и BIN/A2L binding. Универсальная запись пока запрещена для
изменённых ordinary-CTP записей с неустановленной checksum и для записей с
неизвестными opaque полями. Полная поддержка `.j5`, `.b54` и других форматов
CTP пока не заявляется.

Подробный reader/writer draft: [`docs/j7-generator-spec.md`](../../j7-generator-spec.md).
A2L generator contract: [`docs/a2l-generation.md`](../../a2l-generation.md).
Эти описания — форматная/инструментальная спецификация, не источник поведения
ЭБУ. `.j7` — sidecar-описание карт, не прошивка и не payload значений ячеек.

## Runtime-координаты и неподдержанные флаги

Для записи 120 «Множитель коррекции по ТОЖ» runtime-ось Y — цикловое
наполнение `GBC_RT`, как у записи 60; единица значений поверхности остаётся
«Коэффициент коррекции». Манифест хранит ось Y отдельно от единиц значений,
а генератор `.j7` записывает единицы и дескриптор оси из манифеста в CTM.

В текущей C-реализации не обрабатываются биты `2..6` байта `CODE[0x5F01]`,
бит `4` `CODE[0x5F00]` и бит `2` `CODE[0x6051]`. Это не утверждение, что
исходный J7ESA не использует эти флаги. Генератор A2L экспортирует только
карты и скалярные параметры, поэтому группы флагов комплектации и эти биты
в A2L не появляются; `.j7` сохраняет конфигурационные записи исходного
профиля.

## Контракты

### `SPEC-format-001`: bounded CTM container reader

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The reader accepts the documented 22-byte CTM headers for ordinary CTP 3.1 and OpenOLT-map 1.0, walks bounded records through exact EOF, and rejects malformed lengths or unsupported major-7 extension input before publishing a partial tree.<!-- SEMANTIC:contract:END -->

Подтверждены заголовки `CTM` длиной 22 байта: ordinary CTP `3.1`
(`03 01`) и OpenOLT map `1.0` (`01 00`). Reference reader при major `7`
пропускает ещё 35 байт, но его объектная модель и writer не сохраняют это
расширение; пригодной fixture нет. Поэтому OpenJ7 принимает только профили
`3.1` и `1.0`, а `major=7` отклоняет до разбора записей. Это явная граница
поддержки, не догадка о назначении extension.

После заголовка идут записи без общего счётчика: `name_byte_count` (1),
фиксированный name area (64), `level` (1), `type` (1), `payload_length`
(`uint16 LE`), затем ровно `payload_length` байтов. Для известной записи
минимальная рамка — 69 байт плюс payload. Парсер заканчивает только точно на
EOF; неполная рамка, выход длины за файл, превышение fixed-string capacity,
переполнение сложения адресов/длин или malformed supported payload отклоняют
весь файл до публикации частичного дерева.

Строка содержит байтовый размер, а не гарантированное число Unicode
символов. Поддерживаемая legacy-кодировка подписей — Windows-1251; при
импорте редактор преобразует её во внутренний Unicode, при сохранении
сохраняет raw bytes известных/неизвестных полей там, где их не редактировали.
Генератор обязан проверять длину уже закодированного byte-array, а не длину
строки до кодирования. Непредставимый текст не должен молча заменяться.

Известные type codes: `0` folder, `1` 1D curve, `2` 2D surface,
`3` scalar, `4` flags, `5` identification. Неизвестные type codes хранятся
как полный исходный record. Неизменённый record разрешено передать byte-exact;
редактирование, синтез и экспорт такого record запрещены, если исходные байты
не сохранены целиком.

### `SPEC-format-002`: typed records and field preservation

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Known record types use profile-specific payload layouts. Multi-byte fields are decoded by their documented endianness, opaque fields are preserved, and unknown types remain byte-preserving records rather than being synthesized or edited.<!-- SEMANTIC:contract:END -->

Типы `1..5` имеют profile-specific payload layout. Multi-byte integers и
контрольные поля хранятся little-endian; числа преобразования — IEEE-754
binary64 в наблюдавшемся little-endian Windows-профиле. Фиксированные поля,
резервные байты, версия профиля и record length сохраняются отдельно от
отображаемых значений. Known decoder сохраняет байты opaque-полей, смысл
которых не описывается выбранным профилем; он не преобразует их в выдуманное
значение.

Scalar содержит comparison ID, address descriptor, opaque prefix, unit,
физические limits, storage code, precision, conversion block и в ordinary
профиле двухбайтовый tail. Curve/surface дополнительно содержат point counts,
axis source descriptors, start/end и profile-specific opaque mode bytes.
Flags и identification включают по восемь address/item slots; ordinary
профиль имеет ещё 16-byte reserved area и двухбайтовый tail.

Для ordinary профиля address transform — XOR с `0x28A6FBB8`: scalar/curve/
surface address и только первый address slot flags/identification. Для
OpenOLT profile transform не применяется. Encode/decode — pure transform:
сохранение не должно менять editor model, и повторное сохранение не должно
инвертировать address повторно.

48-byte conversion block: пять binary64 полей плюс 8-byte extension.
Неподтверждённые поля, unknown IDs и tails сохраняются. Comparison IDs
`0` и `0xFFFFFFFF` source UI считает незаданными. В проверенном исходном
снимке `CtpMap.CheckCompareId` вручную заполняет такие поля псевдослучайным
`uint32`, seeded от `DateTime.Now.Ticks`; существующие значения он сохраняет.
Отдельный synchronization handler ищет первую запись с тем же ненулевым ID,
но его дальнейшее тело не реализует применение данных. Это не стабильный
форматный генератор и не доказательство уникальности/межверсийной совместимости.
OpenJ7 обязан сохранять исходное поле без изменения и хранить собственный
стабильный ID отдельно; дубликаты должны обнаруживаться до синхронизации.

### `SPEC-format-003`: checksum and write boundary

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The ordinary record checksum is an opaque 16-bit field with unknown algorithm and coverage. Unchanged records may be preserved byte-for-byte. The compiler-bound export may change only the address field while copying the original tail as an explicitly unverified CTP test artifact; general record edits and new ordinary records remain unsupported.<!-- SEMANTIC:contract:END -->

В ordinary CTP record есть 16-bit checksum tail; исследованный сериализатор
считывает его и пишет то же значение обратно, но не вычисляет и не проверяет
алгоритм или покрытие. Поэтому checksum считается opaque preservation field,
а не доказанной checksum.

Неизменённая запись проходит byte-preserving export вместе с исходными record
bytes и `Cs`. Для тестового экспорта OpenJ7 разрешено изменить только
4-байтовое адресное поле калибровки по фактическому SDCC `.map/.sym`; исходный
двухбайтовый `Cs` копируется без пересчёта и остаётся непроверенным. Такой
выход является экспериментальным артефактом: он не объявляется валидным для
CTP, пока файл не будет открыт и сохранён в CTP 3.21 и затем повторно
проверен. Любое другое изменение metadata, создание новой ordinary записи,
либо пересчёт `Cs` остаются запрещёнными до подтверждения checksum-coverage и
алгоритма. BIN-cell edit сам по себе не меняет `.j7` metadata. CTM 1.0 omission
checksum tail не доказывает, что ordinary checksum была проверена.

Запись в новый файл атомарна; входной sidecar не перезаписывается по
умолчанию. При любой неизвестной обязательной семантике генератор завершает
операцию диагностикой и не выдаёт файл, выглядящий валидным.

### `SPEC-format-004`: axes, cell layout and conversion

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Axis descriptors, supported cell types and profile-specific conversion formulas are parsed separately from BIN cells. Unsupported cell formats and axis handles not recognized by the selected profile stay raw; integer and floating-point conversions are used only in the specific profiles described here.<!-- SEMANTIC:contract:END -->

Axis descriptor — отдельная строка/ссылка, не inline breakpoint array,
если выбранный профиль не доказывает иное. Пустой descriptor в исследованном
OpenOLT клиенте означает uniform axis от start до end с `count` точками и
двумя десятичными знаками. Известные handle strings разрешаются только в
соответствующем ECU/client profile; handle, который этот профиль не распознаёт,
сохраняется и отображается исходной строкой без вычисления breakpoint-ов или
подмены линейной осью.

Для byte storage наблюдавшийся OpenOLT conversion использует parameters
`d,o2,i,s,o1`:

- если `i == 0`: `physical = (raw - o1) × s / d - o2`;
- иначе: `physical = i / (raw × d)`.

Обратный путь: при `i == 0` `raw = (physical + o2) × d / s + o1`, иначе
`raw = i / (physical × d)`. Display rounding — два знака, half away from
zero; обратная конверсия ограничивает raw допустимым byte range перед
округлением. Это profile-specific candidate, не universal CTP guarantee.
Invalid/nonfinite conversion, нулевые делители, неизвестный cell code, неверные
axis counts и range несовместимость отклоняются.

Source metadata enum в `CtpMaps/DataTypes/EntryBase.cs` задаёт: `0` unsigned
byte, `1` signed byte, `2` unsigned little-endian word, `3` signed
little-endian word, `4` unsigned big-endian word, `5` signed big-endian word,
`6` unsigned separated word (Tarrirovka DMRV). Это определение поля из
reference-кода, не универсальное правило сериализации CTP. Образ прошивки
J7ESA подтверждает runtime-размещение именно этой карты: запись `.j7`
«Тарировка ДМРВ» содержит sentinel-адрес `0xFFFFFF96`, а код читает две
256-байтовые CODE-плоскости `0xA358` и `0xA458` и собирает
`value[x] = 256 * CODE[0xA458 + x] + CODE[0xA358 + x]`. Экспорт нормализует
результат в `uint16_t`-массив и сохраняет обе исходные области; это не
доказывает сериализацию CTP type `6` в другом формате.

Загруженный пользователем чистый образ (`j7esa_v0.4.9_ram.bin`, SHA-256
`B0CEA0265AED7471374BAE38C04D4A3067C2592463F823006CAB22FD94E85390`)
даёт строго возрастающую последовательность raw-значений от `616` до `8997`.
Предыдущий reference image даёт диапазон `655`–`8380`; различаются 377 из
512 байтов двух плоскостей. Обе кривые монотонны, поэтому одно сравнение не
доказывает ошибочность тарировки. Код далее вычитает `1000` с насыщением и
накапливает значения; подписи `.j7` недостаточно, чтобы утверждать физическую
шкалу кг/ч. Raw value, engineering value, физические limits и calibration
cell bytes остаются различными сущностями.

Корпус содержит примеры `0/1/2/3/6`, но не `4/5`; OpenJ7 разрешает числовое
чтение/редактирование только для проверенных CTP code `0/1`. Коды `2..6`
остаются opaque для generic CTP-сериализации. Обработка ДМРВ выше ограничена
восстановлением runtime-таблицы прошивки из двух проверенных CODE-плоскостей.

#### Определение BIN-адреса карты ДМРВ в CTPro 3.21

Адрес `0xFFFFFF96` в записи `.j7` — специальный selector `ResolveAddress`,
а не адрес данных. CTPro ищет в загруженном BIN сигнатуру
`93 C3 C2 AF 25 ?? C5 F0 05` по candidate offsets `0x0200..0x6000`
включительно. Байт со смещением `+5` не сравнивается (шестая позиция при
нумерации с нуля).
DLL получает базу из двух байтов непосредственно перед сигнатурой:
`base = 256 * BIN[candidate - 2] + BIN[candidate - 1]`. В проверенных
образах непосредственно перед этими байтами стоит `90` — opcode команды
`MOV DPTR,#base`, но сама DLL наличие `90` не проверяет.

База указывает на младший байт каждого отсчёта; старший байт находится
через `base + 0x0100`. Для 256 точек:
`value[x] = 256 * BIN[base + 0x0100 + x] + BIN[base + x]`,
где `0 <= x < 256`. При проверенной базе `0xA358` это области
`0xA358..0xA457` (low) и `0xA458..0xA557` (high). Нельзя заменять эти
плоскости одним непрерывным массивом 512 слов: расположение и порядок байтов
восстанавливаются по сигнатуре и operand в коде.

В тестовом OpenJ7 BIN команда `MOV DPTR,#0xA358` находится по `0x571B`,
а сигнатура начинается по `0x571E`. В J7ESA та же команда находится по
`0x0895`, сигнатура начинается по `0x0898`. CTPro scan window охватывает
саму команду и маркер, но не область `0xA358`; данные читаются по найденной
базе отдельно.

Сборщик OpenJ7 должен сохранять или создавать этот кодовый маркер в пределах
scan window и резервировать оба 256-байтовых data range. До экспорта он
должен проверить ровно одно совпадение, ожидаемый opcode `90`, соответствие
извлечённой базы конфигурации карты, границы образа и отсутствие перекрытий
с кодом или другими данными. Ноль или несколько совпадений, выход за BIN либо
нарушение формулы должны давать ошибку сборки/валидации, а не карту с
предположительным адресом. Эти проверки намеренно строже поведения CTPro.

### `SPEC-format-005`: ordinary CTP and OpenOLT map profiles

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->Ordinary CTP 3.1 and OpenOLT CTM 1.0 use distinct prefix, tail and reserved-field layouts. The observed paired fixtures establish byte-length differences for the listed record classes, not universal client or version compatibility.<!-- SEMANTIC:contract:END -->

Обычный CTP `3.1` и OpenOLT CTM `1.0` — разные профили, не один файл с
переключаемым UI. В известных scalar/curve/surface payload обычный профиль
имеет 8-byte opaque prefix и checksum tail, OpenOLT — 4-byte prefix без
обычного tail; сериализованный payload поэтому на 6 байт короче. Flags и
identification дополнительно имеют ordinary-only 16-byte reserved area,
поэтому их OpenOLT payload на 22 байта короче. Outer payload length
пересчитывается по выбранному профилю, не копируется без проверки.

Пара `j7esa_v0.4.1.j7` (3.1) и `j7esa_v0.4.1i.j7` (1.0) содержит одинаковые
501 записи с одинаковыми именами, уровнями и type codes. На этой паре
проверены profile-size deltas для 268 scalar, 111 curve, 44 surface,
6 flags и 2 identification records: соответственно `6`, `6`, `6`, `22`,
`22` байта. Это fixture-level cross-check длины, не доказательство
совместимости с любой версией CTPro или OpenOLT.

### `SPEC-format-006`: binding `.j7` to BIN and neutral descriptors

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The `.j7` sidecar supplies calibration metadata while cell payloads come from a separately bound BIN. Binding requires exact profile/image identity and validated map descriptors; metadata export and firmware-image editing are independent outputs.<!-- SEMANTIC:contract:END -->

`.j7` описывает имя/геометрию/оси/преобразование и address-like metadata;
сам payload ячеек находится в связанном BIN. Ни `Comp_id`, ни преобразованный
address field, ни OpenOLT axis handle сами по себе не доказывают base address
ячеек в произвольном BIN. Binding требует отдельного ECU/map profile,
проверенной длины/хэша BIN и crosswalk descriptor-to-image. Неоднозначное
сопоставление разрешается пользователю или помечается unsupported; ближайший
адрес/похожее имя не является достаточным правилом.

Импорт сначала строит neutral descriptor model, проверяет profile, IDs,
geometry, axes и address bounds, затем загружает raw cells из выбранного BIN.
Export `.j7` и A2L читают один и тот же валидированный manifest, но каждое
создаёт собственный sidecar. Metadata export не изменяет BIN; BIN edit
создаётся отдельной атомарной операцией с отдельным output path и
проверкой размера/хэша входа.

### `SPEC-format-007`: independent A2L output switch

- Tier: A
- Status: reviewed

<!-- SEMANTIC:contract:BEGIN -->The `-j7` and `-a2l` outputs are independent. The Stage 3 A2L binds calibration storage to SDCC linker addresses and preserves CTM conversion metadata; unresolved runtime-axis handles are annotations/approximations, and the file does not define online transport or ECU write behavior.<!-- SEMANTIC:contract:END -->

`-j7` и `-a2l` — независимые условные output options. Включён только `-j7` —
строится только поддерживаемый CTP/OpenOLT sidecar; только `-a2l` — только
A2L; оба — два отдельных sidecar из общего neutral manifest; ни один — ни
один sidecar. Отсутствие одного флага не меняет BIN, не выключает второй
генератор и не включает его автоматически. Каждый output сообщает профиль,
неподдерживаемые записи и ошибки binding.

A2L генерируется по ASAM MCD-2 MC из проверенного manifest с явными
`AddressBase`, BIN size/SHA-256, dimensions, cell storage, axis data,
conversion и units, только если они подтверждены. Synthetic address base
годится лишь для тестового A2L, не для соединения с ECU. Обычный A2L не
задаёт online transport, RAM-bank pointer, XCP/CCP/IF_DATA или безопасную
запись. Обновление A2L sidecar не пересчитывает firmware BIN и не создаёт
firmware target.

Текущий `tools/gen_a2l.py` — отдельный compiler-bound test profile: адреса
берутся непосредственно из SDCC `.map/.sym`, а занятые диапазоны сверяются с
`.ihx`. Для 111 непустых axis handles сами runtime breakpoint-векторы в
образе отсутствуют; генератор сохраняет handles как аннотации и не выдаёт
приближённые оси за точные `AXIS_PTS`. Полная axis/profile binding остаётся
открытой проверкой CTP/ASAP2.

## Поддержка на этой фазе

| Возможность | Спецификационный результат | Ограничение |
|---|---|---|
| CTM 3.1 / CTM 1.0 reading | Header and typed-record structures cross-checked against source and fixtures | Other versions, including major 7, are explicitly rejected |
| Types 0..5 | Known layout and record-size profile differences cataloged | Unknown payload fields remain opaque; strict parser/error cases not yet run |
| Cell conversion | Source enum 0..6 documented; byte codes 0/1 and OpenOLT formulas bounded | Codes 2..6 stay raw/unsupported for numeric cell editing |
| BIN binding | SDCC `.map/.sym` binds 424 OpenJ7 calibration symbols to the linked C509 image | CTP runtime-axis handles and external-device profile remain unverified |
| Ordinary `.j7` writing | Byte-exact identity copy plus experimental compiler-bound address-only rebind | Original `Cs` is copied, not recalculated; CTP acceptance is not proven |
| A2L writing | Compiler-bound address export with 424 characteristics and 265 scalar measurements | A2L scopes/object counts checked; named runtime axis vectors and online transport remain unverified |
| Sample `.j5` / `.b54` | Supplied corpus records both extensions as CTM 3.1 containers | No support claim for files outside the inspected corpus/profile |

## Статическая производительность форсунок: записи 324 и 325

В OpenJ7 калибровка отображается одним полем **«Статическая
производительность форсунок»**. Это 16-битная запись 324 по адресу
`0x5F24–0x5F25`; расчёт впрыска читает оба байта этого поля. В J7ESA макрос
`CALC_INJ_STAT` обращается к обоим байтам, а исходное значение в образе —
`01 B9`.

Запись 325 по адресу `0x6057` не имеет отдельного читателя в J7ESA ASM. Ранее
OpenJ7 использовал её байт как старшую часть собственного значения, из-за чего
одна настройка была разделена между двумя элементами CTP. Эта привязка удалена:
325 исключена из `.j7`, манифеста калибровок и runtime-массивов. Её назначение
объединено с 324; отдельно редактируемого коэффициента по `0x6057` больше нет.

Запись 428 по адресу `0x5FE6` также исключена: поиск обращений ASM не выявил
читателя, а в фиксированном образе OpenJ7 этот адрес занят кодовым `RET`-
трамплином. Поэтому байт не экспортируется как калибровка.

Сохранение исходного значения пары 324 и физическая шкала форсунки на реальном
двигателе требуют отдельной стендовой проверки.

Сценарии firmware из `CLONE_SPEC.md` этим модулем не меняются. File-format
fixtures и A2L host tests ведутся отдельными реестрами.
