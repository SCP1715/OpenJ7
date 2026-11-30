# Источники данных модуля MOD07

## Поведенческие оракулы

Все записи ниже получены на референсном HEX в Keil µVision Simulator 5.38.0,
модель C509-L. Содержимое использовано как измерительный материал; конкретный
вектор может напрямую задавать XDATA/RAM и тогда подтверждает только такую
seeded-ветвь, не естественную сессию.

Образ: `C:\OpenJ7RefSimProbe\j7esa_reference.hex`, SHA-256
`E4BB92E8B7D09486CEFEAA3F4BCE2DF4970BAE14DBFBFA687F5561997DC8E920`.
Условия модели/проекта и наблюдаемые поля описаны в самих INI/log парах.
Исходные пробы лежат в `C:\OpenJ7RefSimProbe\vector-scenarios\`; дополнительные
reset-started прогоны — в `C:\OpenJ7RefSimProbe\phase1diag20261029\`.

## Аппаратные ресурсы и владельцы

Тип доступа ниже относится к обращению прошивки; считывание через debugger
для измерения не считается использованием ЭБУ.

Карта регистров сверена с [C509-L User's Manual, edition 11.97 (PDF на сайте
Infineon)](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf),
разделы 6.3.2, 6.5.1 и 7.2.1. Это описание модели C509-L; оно не заменяет
сверку фактически установленного MCU и разводки конкретной платы.

| SFR | Доступ | Владелец | Назначение в контракте |
|---|---|---|---|
| `S0CON` | R/W | `SPEC-diagnostics-001`, `002`, `004`, `008` | `SM1` выбирает mode 1, `REN0` программно управляет приёмом, `RB80` в mode 1 хранит стоп-бит; `RI0` аппаратно устанавливается и программно очищается |
| `IEN3` | R/W | `SPEC-diagnostics-001`, `002`, `004`, `008` | C509-L manual (§6.3.6.2/§7.1) maps `ECT1` to bit 3 and `ECC1` to bit 2. Source writes zero, sets ECT1 with mask `0x08` on first RX byte and clears it through `0xF7` on completion/recovery |
| `CT1CON` | R/W | `SPEC-diagnostics-002`, `008` | `0x43` задаёт `CT1P=1` и делитель `fOSC/16`; overflow flag управляется периферией |
| `CT1RELL/CT1RELH` | R/W | `SPEC-diagnostics-002`, `008` | Reload `0xFE0C` (500 счётов до overflow); таймер запускается записью младшего байта и свободно работает |
| `TMOD`, `TCON`, `TH1/TL1`, `IEN0.3` | R/W | `SPEC-diagnostics-002`, `008` | Обычный Timer 1 выдаёт отдельный service tick; его ISR опрашивает межбайтовый счётчик и применяет порог `0x28` |
| `S0BUF` | R/W | `SPEC-diagnostics-001`, `006` | Чтение принятого байта и запись передаваемого байта |
| `S0RELL` | W | `SPEC-diagnostics-008` | Младший байт делителя UART0 |
| `S0RELH` | W | `SPEC-diagnostics-008` | Старший байт делителя UART0 |
| `PCON` | W | `SPEC-diagnostics-008` | Режим/делитель, связанный с запуском UART0 |
| `ADCON0` | W | `SPEC-diagnostics-008` | Совместно инициализируется на исследованном startup пути; принадлежность ADC-контракту также подлежит учёту в модуле ADC |
| `PRSC` | W | `SPEC-diagnostics-008` | Предделитель тактового домена |

Таблиц калибровок, принадлежащих диагностическому модулю, в текущем покрытии
нет. SFR access matrix основана на статическом просмотре разрешённого
reference source; наблюдаемые значения берутся только из BIN-векторов.

Исходник подтверждает программные операции: startup задаёт `S0CON=0x40` и
устанавливает `REN0`; RX ISR очищает аппаратный `RI0` и устанавливает
`ECT1=IEN3.3`; source-путь согласуется с таблицей и схемой прерываний C509-L
manual. Это подтверждает enable-bit mapping, но не реальную работу CT1 или
доставку CT1F в Keil/на плате.
Нормальное завершение/отдельный re-arm-путь снимают/возвращают `REN0`. ISR
переполнения CT1 содержит инкремент общего счётчика; seeded Keil trace не
наблюдал CT1F за 1 045 000 T-шагов, а счётчик CT1 не был прочитан. Значения
`S0CON=0x54→0x44` согласуются с установленным
и затем очищенным `REN0`, при сохранённом `RB80=1` (стоп-бит). Требование
естественного BIN-теста точного timeout boundary остаётся в `OQ-DIAG-007`, а
побайтный PC/cycle capture — в `OQ-DIAG-008`.

| Область RAM | Доступ | Владелец | Назначение в контракте |
|---|---|---|---|
| IDATA `0x26.7` | R/W | `SPEC-diagnostics-009` / `MOD07_VAR16` | Переключатель внутренней скоростной ветви; reset-started reference-вектор наблюдает 0, включение в seeded-случаях задано debugger-командой |
| IDATA `0x2F.0` | R/W | `SPEC-diagnostics-006`, `009` / `MOD07_VAR19` | Условие выбора UART-ветви; установлено в 1 на reset-started контрольной точке, также меняется TX-сервисом |
| IDATA `0x7E` | R/W | `SPEC-diagnostics-009` / `MOD07_VAR17` | Маркер ожидания байта после `0xEE` |
| IDATA `0x78` | R/W | `SPEC-diagnostics-001`, `002`, `008`, `009` / `MOD07_VAR21` | Межбайтовый/протокольный счётчик-состояние: reset-started Keil-векторы `DIAG-INTERBYTE-02..06` подтверждают вход CT1, инкременты и в одном запросном профиле реакцию на `0x28`; альтернативный профиль `DIAG-INTERBYTE-07` оставляет RX включённым при сравнимом счётчике `T`, а `DIAG-INTERBYTE-08` не принимает второй байт после timeout. Значение после timeout изменяется и имеет других source-writers; Keil-команды не являются шкалой физического времени, общий re-arm и cadence платы открыты |
| IDATA `0x7A.3` | W | `SPEC-diagnostics-009` / `MOD07_VAR18` | Статусная отметка при записи принятого значения |
| IDATA `0x91` | R/W | `SPEC-diagnostics-003..005`, `009` / `MOD07_VAR20` | Внутренний результат/статус обработки; selector `0x72` вызывает `MOD00_FNE853`, который при `R3=1` устанавливает bit 7; completed foreground path очищает запрос и переносит его в `IDATA 0x26.7` только при gate `IDATA 0x2F.1`. Reset-started selector-векторы подтверждают setter, но их checkpoint имеет gate=0; consumer probes seeded |
| IDATA `0xB5` | W startup/foreground / R EX6 | `SPEC-diagnostics-007` / `MOD07_VAR22` | `FLAGS_INIT` копирует сюда `CODE[0x5F30]`; EX6 telemetry path использует байт как порог по верхнему байту накопителя. Sample `.j7` маркирует источник как период в мс, но профильная привязка BIN, внутренний масштаб и физический интервал не подтверждены |
| XDATA `0xF88F` | R/W | `SPEC-diagnostics-007`, `009` | Однобайтовый приёмник; периодическая телеметрия читает значение, но его масштаб, разрешение и downstream-потребитель не установлены |

| Вектор | INI SHA-256 | Log SHA-256 | Что фактически наблюдается |
|---|---|---|---|
| `DIAG-LEN-01` базовая граница | `048CBA76EC70B753CA59229C80CC68348409B8DB916066F8A714075B6E098EEB` | `70F7503CE7D75FD807165CCF880DB54C873FD3B9FFB05B62B124A7737FF745E` | Нет seeded-селектора; три байта принимаются, четвертый остаётся ожидающим; `S0CON=0x54→0x44` |
| `DIAG-LEN-01` ненулевое поле длины | `EB26AE1698EB91E1F9DFD789F195647085107D9B3D0E9FE784CC03693C996EB3` | `EC010B142F43BC7F30018F9118360BD95C472640546D45BF8B302555378207A6` | Seeded `F701=2`; пять байтов приняты, следующий остаётся ожидающим |
| `DIAG-LEN-02` low-field варианты | `85319066370FB552793F5E53474758F809A6F18C356EB539CF3824D74065C76A` | `7D94CC377DB21548B073D1A2B43BCEAC9C85BFE0B0309E584DC0F5A97A55248D` | Seeded `F700=0x05`; приняты семь байтов |
| `DIAG-LEN-02` high-bit вариант | `21B17F729619A7AFFF901589B1297F0AC51990E95E42792C6F7A60D48393827D` | `2C99DD35E1991EDEE67ED704A87E4D267ABF907EB662DB17AA82B102462279AA` | Seeded `F700=0x85`; приняты девять байтов |
| `DIAG-LEN-02` нулевое поле/high-bit | `891E8FD21196F100D3699B57FBE063E78F762820210D433AF972ED1934DAF307` | `7E9FE2942551CBEF9CDF3C144207A0F18689299DF993544159FDC44FB174C4B0` | Seeded `F700=0x80`, `F703=3`; приняты восемь байтов |
| `DIAG-LEN-03` класс payload-байта | `A1D4956C9DCAB3BA56409169463D185B9772E257BDF50D8F412514B18A708ABD` | `B5B21ACB3EED484F9E01CBC10B0BE154E2641BB3C4F38924CA08C38A8736DBAF` | Первые байты `01/02/40/80/3F/FF`; каждый прогон завершает трёхбайтовую границу |
| `DIAG-LEN-04` межбайтовый idle | `67D7F1406FF3CB56C3BB80089FA0EB35591339D562E96DE296826D0F2BA4D833` | `EEFCDCB0A27FD1E8C9068765CF09585ABE835D123722B0CFC0B5D190CDAD913E` | После двух байтов `10,000,000` шагов не отключили RX; третий завершил блок |
| `DIAG-LEN-05` окно повторного приёма | `7D66383F4E5DCBBE949738292836065CA4142D555C873A07B3CCBBEB300F9E67` | `204B038D9295A9265E49FA27B133CC73B1760EBEF7D8A6AB0C72FE489D693A93` | `S0CON=0x44` сохраняется; следующий байт остаётся ожидающим; XDATA `0xF804` меняется `11→26→08` |
| `DIAG-LEN-06` reset recovery | `53083BFD9206CFFE2CA59D0252F5BDD5A41FDD786B69366F634EFED3211F21C3` | `FBB0F3B3E024E8780B3A9B695E36AB21A3D4B771D3952CC94BCA6094A8CB991C` | После reset `S0CON=0x54`; новый байт принят |
| `DIAG-LEN-07` регистры UART0 | `F8664C8D3436FC91F4AC71D433947B675A418C7E17DBF58D4DD1749FCFD375D2` | `6329E896A2D307168DADF59AC91EA05511B4659DE9A70C3485C9D52111F3E40F` | `S0CON`, reload, `ADCON0`, `PCON`, `PRSC` на старте/после блока |
| `DIAG-LEN-01` полный reset-started снимок | `8D65F6179FDC567FCAA25BCF1D0D8D055CE6805AC3911B3A42D81F7F6FAF2B9B` | `2525A7887D842DB005E91EBB6059D6DF0A99D72C1BE047B80CA3A7C9FB5EBE36` | До/после захвачены IDATA `00..7F`, XDATA `F700..F810`, указанные SFR/порты; после третьего байта RX выключен, четвёртый остаётся ожидающим. PC ISR и циклы не снимались |
| `UART0-TX-01` грубый трёхбайтовый TX | `25573835B2CE67DB4B3E9FA59C5DB1594340ED00145B2B19749AD64C85DC71C8` | `28025FF41E7A4648D92FB10FFA750AFCDB9DEE56D426E75B0BCAC46A4B0919FB` | Seeded очередь; получен TX, но временной шаг не позволяет подтвердить промежуточный байт |
| `UART0-TX-02` упорядоченный трёхбайтовый TX | `6A25C111CD5E6F4581B440CD07C89886BEBF39EC02F25988995E26FC2A28E91A` | `11C40856629A0887A747497E303388F954DD2AE046FC23C1973B04A2B56B49D0` | При шаге 200 симуляторных тактов `S0OUT` наблюдает `A5 5A C3` по порядку; seeded транспортный путь |
| `UART0-TX-03` пустая очередь | `55C4CC4516C8F6E33E909781F60919648383A08F8E3B8A7822DF675EAEE32D1F` | `A520AFC514E3C55C34F95CBEEE4C514C9B59A23469FFFF665CA6606606CD57EE` | При нулевом счётчике TX очереди `S0OUT=0000`, счётчик не меняется, байт не отправлен; XDATA seed сохранён |
| `HSP-MODE-00` режим выключен | `F87C5E6EB66A9B53BDCF821C33CDBD1A4944F52D477259B65C91835171B58836` | `215C9F81135ACC9B8B5FAEF1517577CA66ED72C6F305DAFC2E3C24D9D19F46B5` | Reset оставляет режимный флаг нулём; `EE 55` проходит обычную ветвь, целевой XDATA не меняется |
| `HSP-MODE-01` `EE→payload` | `24838ADC6B203CA50B48C88837C3D468BD0A63B9E54C8C81735F2AA69882D901` | `C821F2282204BC2AD967F9193348A58AEC33A0BC9BA8105C468311115869F2F6` | После debugger-seed режимного флага `EE 55` очищает маркер, пишет `0x55` в `F88F` и устанавливает статусный бит |
| `HSP-MODE-01` `EE→88` | `24838ADC6B203CA50B48C88837C3D468BD0A63B9E54C8C81735F2AA69882D901` | `C821F2282204BC2AD967F9193348A58AEC33A0BC9BA8105C468311115869F2F6` | Отдельный reset в том же INI; после seed `EE 88` очищает режим и маркер, не пишет в `F88F` |
| `HSP-MODE-02` gate закрыт | `4AB6B5A427A399E02A9CBFC96D4C1E9F2C1ACBFF5B5B705AB0E67228AD6ED92B` | `FA2F723459988632A8A411577D14DC93D7C4BB636106DD9C7E547B64A1A9F661` | С закрытым внутренним gate маркер и `F88F` не меняются |
| `HSP-MODE-03` первый байт не `EE` | `4AB6B5A427A399E02A9CBFC96D4C1E9F2C1ACBFF5B5B705AB0E67228AD6ED92B` | `FA2F723459988632A8A411577D14DC93D7C4BB636106DD9C7E547B64A1A9F661` | При режиме включённом, но маркере 0, первый `0x55` не запускает запись |
| `DIAG-CANDIDATE-FRAMES-01` | `5F8487B63EFFD896DD30B58D35C12321E01DC600C190F4A16C74A95EBC72B25C` | `E54FFBEBF2B9D499479A633E37CC5067F898D0C86DA6F7AC14A0703DD8170AAB` | С нулевыми полями selector принимаются первые три байта; ответа нет, candidate frames не квалифицированы |
| `DIAG-HSP-01` reset-started selector setter | `EDF65862C30E25ACED2E7B57DDE2CF7CBF477E57EEEAE63A199A28D0D7495664` | `342C1493DE782FD5C4349CA5F88C9CE7D7A5B671679E085784B51B25085F1704` | Без debugger seeds candidate selector `0x72` reaches `MOD00_FNDADE`/helper `MOD00_FNE853`; `R3=1` sets `IDATA[0x91].7`. At the checkpoint `IDATA[0x2F].1=0`; this is not proof of the later consumer handoff or public protocol identity |
| `DIAG-HSP-02` selector response and TX drain | `BC5F9284DB2BEBDE4EE0D918CC2871E1E329FFBABFB1505F2F349D852F1EDB24` | `16C0EC532CDF9F608A16844C200DEED4631E9F40BB8D0E818BF9CBD0CC5B2463` | Captures response `84 F1 10 70 72 01 00 68` and cleared `IDATA[0x91]` after TX in the same candidate reference-BIN path; no physical timing or external identity claim |
| `DIAG-HSP-03` post-TX state | `F103B84608D53DFD01533E07C7563DC9F77323CE170B6CBFCFADF09EA986969E` | `A1CEDCD7BDD0A9464F8DC7F790E100E430A97D21C94D1EEFDEC8E7E98E785955` | Adds `IDATA[0x92]=0xFA` and related state at TX completion/idle checkpoint; this remains one simulator-profile trace |

Имена source-функций, переменных и меток намеренно отсутствуют.

## Статические материалы

Контракты селекторов, приоритет ошибок, состояния сессии и candidate response
описаны в `../diagnostic-protocol-spec.md`. Это source-analysis, не oracle и не
элемент `vectors.json`. Сведения M86A не подменяют поведение Январь 7.2.

## Воспроизведение

Запускать каждый INI только на точной копии указанного reference HEX и модели
C509-L. Не прошивать исследовательский BIN/HEX в ЭБУ. Для пересчёта SHA-256
использовать штатный `Get-FileHash -Algorithm SHA256`; текущие значения в этой
таблице должны совпадать с исходными файлами перед использованием в качестве
регрессионных оракулов.

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
