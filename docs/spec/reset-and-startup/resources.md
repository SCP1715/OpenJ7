# Ресурсы reset/startup — MOD02

Перечень ниже — текущая исходниковая и наблюдательная граница для
`reset-and-startup`. `R`, `W`, `RW` означают видимые обращения, а не
исчерпывающий runtime access proof. При конфликте source candidate с точным
BIN для совместимого поведения действует BIN; расхождение оставлено явным.

## Дескрипторы калибровок из pinned `.j7`

Это перекрёстный указатель именно для образца `j7esa_v0.4.9.j7`, не
универсальная карта адресов и не доказательство совпадения каждого BIN.
Источник: `docs/spec/_generated/j7_structure.json`, запись файла с размером
174 134 байта и SHA-256
`51B99AA1BAA609BD5BBD9EFA78E92366E9D6926A08D624DCFEEEBEBB2B4BFCD9`.
BIN byte cross-check: `j7esa_v0.4.9.bin`, SHA-256
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; matching
filenames/hashes do not themselves prove `.j7`-to-BIN profile binding.
`address_decoded`, имя, число X-точек и размер одного элемента — поля
дескриптора. В просмотренном потребителе `CtpMaps`/OpenOLT `xPoints` задаёт
число захватываемых значений; для записи с пустым `x_axis_table` оно также
задаёт число равномерно созданных координат. Именованные runtime-оси
разрешаются отдельными массивами. Это не доказывает, что дескриптор покрывает
весь диапазон runtime lookup конкретного BIN.

| Адрес CODE | Тип / размер данных профиля | Имя и оси из `.j7` | Владелец / граница |
|---|---|---|---|
| `0x6104` | `.j7`: 32 отображаемых/захватываемых значения; source runtime lookup: 33 × 1 байт (`0x6104..0x6124`) | «Тарировка ДТОЖ»; X: напряжение АЦП ДТОЖ, 0,00–4,98; Y: температура, °C | `SPEC-reset-017`; descriptor cardinality и runtime lookup extent различаются на один байт в проверенной паре материалов; BIN-to-`.j7` binding не доказан |
| `0x6AA1` | `.j7`: 39 значений; source: 39 × 1 байт | «Положение РХХ при пуске»; X: температура, −40–150 °C; Y: шаги РХХ | `SPEC-reset-017`; размер совпадает с `j7es_data_area.asm` |
| `0x71D8` | `.j7`: 16 значений; source: 16 × 1 байт | «Динамическая производительность форсунки»; X: бортовое напряжение, 5,6–17,6; Y: добавочное время впрыска | `SPEC-reset-017`; размер совпадает с `j7es_data_area.asm`; абстрактный `q=0xFF` затронул бы `0x71E8`, но scalar limits reference BIN ограничивают `q` значением `0xD4` |
| `0x71E8` | `.j7`: 32 значения; source: 32 × 1 байт | «Максимальное смещение УОЗ при детонации»; X: обороты коленвала; Y: УОЗ | Основной runtime-потребитель — `SPEC-protect-001`; размер совпадает с `j7es_data_area.asm`; отдельная карта, не продолжение `0x71D8`; за пределами доказанного startup lookup диапазона reference BIN |
| `0x84E1` | `.j7`: 39 значений; source map: 1 × 39 байт | «Пересчёт ТОЖ для модели Тзаряда»; X/Y: температура, −40–150 °C | `SPEC-reset-017`; `source/ram_map.txt` объявляет 39 байт |
| `0x87E4` | `.j7`: 39 значений; source: 39 × 1 байт | «Состав смеси на ХХ»; X: температура, −40–150 °C; Y: отношение воздух/топливо | `SPEC-reset-017`; размер совпадает с `j7es_data_area.asm`; последующее регулирование смеси раскрыто в отдельном контракте |
| `0x8F71` | `.j7`: 39 значений; source: 39 × 1 байт | «Блокировка расчётов плёнки после пуска»; X: температура, −40–150 °C; Y: время блокировки, с | `SPEC-reset-017`; размер совпадает с `j7es_data_area.asm` |

The inspected `CtpMaps.DataTypes.Entry2D` reads/writes `xPoints` as an unsigned
16-bit field. `RamTableManager.CaptureManager` initializes the captured 1D
buffer with exactly `entry2D.xPoints` values. For the empty-axis key in this
`0x6104` record, `OpenOLT.FirmwareManager.GetAxis` also generates exactly
`count` coordinates. Thus `x_points=32` means 32 displayed/captured samples
here, not 32 intervals plus an implicit endpoint; named axis keys resolve
through separate fixed arrays and require their own cardinality check.
Separately, `j7es_data_area.asm` declares the runtime lookup at `0x6104` through
`0x6124`; the reference BIN has `0x17` at `0x6123`, `0x0A` at `0x6124`, and the
source lookup uses byte 32 at raw ADC `0xFF`. Across the seven startup maps, the
descriptor count matches the inventoried source extent for the other six
records (`0x6AA1`, `0x71D8`, `0x71E8`, `0x84E1`, `0x87E4`, `0x8F71`); only
`0x6104` differs by one. Do not silently extend the CTP descriptor or truncate
the source lookup: exact profile binding and the reason for this one-byte
extent difference remain unresolved.

For `0x71D8`, the separate descriptor at `0x71E8` is a real adjacency, but not
a normal lookup boundary in the reference BIN: its CODE scalars admit raw
`0x3D..0xAD`, and the out-of-range fallback is `0x68`; the exact transform
limits `q` to `0xD4` for admitted raw and `0x55` for fallback. Thus the startup
reader reaches at most `0x71E5/0x71E6`. BIN-to-`.j7` pairing remains
unconfirmed, so this reachability result is scoped to the named reference BIN.

Профиль также классифицирует перечисленные ниже адреса как однобайтные
скаляры, а не карты. Названия — подписи профиля; числовой scale и единицы
хранения не подразумеваются.

| Адрес | Подпись scalar-записи `.j7` | Владелец контракта |
|---|---|---|
| `0x5FA6` | Смещение напр. ДМРВ для диагностики ДПКВ | `SPEC-reset-017` |
| `0x6067` | Начальное положение ДПДЗ | `SPEC-reset-017` |
| `0x6068` | Коэффициент тарировки ДПДЗ | `SPEC-reset-017` |
| `0x606A` | Максимальное положение дросселя | `SPEC-reset-017` |
| `0x609C` | Коэффициент квантования ДТОЖ | `SPEC-reset-017` |
| `0x60A4` | Начальное значение коррекции времени впрыска | `SPEC-reset-017` |
| `0x60BA` | Минимальное напряжение бортовой сети | `SPEC-reset-017` |
| `0x60BB` | Максимальное напряжение бортовой сети | `SPEC-reset-017` |
| `0x60BC` | Смещение при квантовании напряжения | `SPEC-reset-017` |
| `0x60BD` | Коэффициент квантования напряжения | `SPEC-reset-017` |
| `0x60BE` | Граничные обороты выбора напряжения при ошибке | `SPEC-reset-017`; подпись единиц парсера требует отдельной сверки |
| `0x60BF` | Напряжение 1 бортовой сети при ошибке | `SPEC-reset-017` |
| `0x60CE` | Время холодной продувки | `SPEC-reset-017` |
| `0x60CF` | Время горячей продувки | `SPEC-reset-017` |
| `0x60D0` | Время между продувками | `SPEC-reset-017` |
| `0x60D1` | Температура холодной продувки | `SPEC-reset-017` |
| `0x60D2` | Поправка ALF (обогащение при пуске) | `SPEC-reset-017` |
| `0x60D3` | Время действия послепускового К.Д.К. GBC | `SPEC-reset-017` |
| `0x60D4` | Цикловая добавка времени впрыска для иммитатора | `SPEC-reset-017` |
| `0x60D5` | Мин. напряжение АЦП ДК для диагностики | `SPEC-reset-017` |
| `0x60D6` | Макс. напряжение АЦП ДК для диагностики | `SPEC-reset-017` |
| `0x60D7` | Условие 2-го ограничения по температуре | `SPEC-reset-017` |
| `0x60D8` | Время блокирования режима ХХ | `SPEC-reset-017` |
| `0x60D9` | Добавка при работе в попарно-параллельном режиме | `SPEC-reset-017` |

`0x60DA..0x60DD` — адресные записи раздела «Маска ошибок», а `0x60DE` —
адресная запись раздела «Флаги комплектации»; это не скалярные записи и не
основы для объединения с соседними CODE-данными. Автоматическая инвентаризация
ниже остаётся source-derived и может называть такие адреса «table candidate»;
для sample `.j7` при классификации профиля использовать этот явный crosswalk,
не распространяя его на другие файлы.

## SFR и биты

| Ресурс | Доступ | Владелец spec-item | Подтверждение / граница |
|---|---|---|---|
| `IP0` | `RW` | `SPEC-reset-002`, `003`, `006` | Startup reads reset cause and later writes register |
| `IP0.6 / WDTS` | `RW` | `SPEC-reset-002`, `003`, `004` | Cause is read at the reset gate and cleared by full-register startup writes. `DIAG-FLOW-02` observes `IP0=0x40` at reset dispatch after reset-started active-session `0x11`, then `IP0=0x34` at startup. Keil/reference-image evidence only, not physical watchdog-cause qualification. |
| `IP0.7 / OWDS` | `W` | `SPEC-reset-002`, `003` | No independent firmware branch reads this bit; full-register startup writes clear it. Natural hardware generation/retention is unverified. |
| `IP1` | `RW` | `SPEC-reset-006` | Startup write `0x2C`; RMW sites change bit 7 |
| `IEN0` | `RW` | `SPEC-reset-006` | Global/source enable; startup and Timer 1 probes use it |
| `IEN0.0 / EX0` | `W` | `SPEC-reset-006` | Startup sets it at listing `0x208E`; natural final `IEN0=0x9D` contains the bit |
| `IEN0.2 / EX1` | `W` | `SPEC-reset-006` | Startup sets it at `0x2092`; reference vector `0x0013` is `RETI`, unlike source candidate |
| `IEN0.3 / ET1` | `W` | `SPEC-reset-005`, `006` | Startup sets it at `0x2090`; Timer 1 interrupt path is simulator-observed |
| `IEN0.4 / ES0` | `W` | `SPEC-reset-006` | `INIT_S0` enables UART receive/transmit interrupt source at `0xBFF7`, before global EAL |
| `IEN0.7 / EAL` | `RW` | `SPEC-reset-006`, `007` | Pinned-source census records 34 direct clear and 30 direct set bit-writes (`EAL` plus `IEN0.7`) across five included assembly units, plus saved-bit restore in the one-wire reader; no whole-byte `MOV IEN0/IE` store appears in active source. Reset/checksum, ISR, compare-output and shared-state windows are indexed in `SOURCE-CENSUS.md`; path-sensitive overlap and maximum masked duration remain open. |
| `IEN1` | `RW` | `SPEC-reset-004`, `006`, `017` | В pinned source используются только `IEN1.1` (EX2), `IEN1.5` (EX6) и `IEN1.6` (SWDT); полного байтового доступа нет. Остальные биты не имеют найденных обращений в замыкании исходников. |
| `IEN1.1 / EX2` | `W` | `SPEC-reset-006`, `017` | `j7es.asm` сбрасывает бит при ранней конфигурации периферии; записи установки или программного чтения не найдены. [C509-L User's Manual §7.1](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf) связывает `IEN1.1` с разрешением EX2 (`INT2`, вектор `0x004B`); это не доказывает наличие подключённого внешнего сигнала. |
| `IEN1.5 / EX6` | `W` | `SPEC-reset-006` | Источник устанавливает EX6 перед общим EAL в `0x2129`; отдельный runtime-путь также устанавливает и сбрасывает этот бит. Reset-started reference BIN имеет `IEN1=0x60` при `PC=0x212B` (`EX6|SWDT`). Это подтверждает software-настройку разрешения, но не естественную генерацию EX6-запроса. |
| `IEN1.6 / SWDT` | `W` | `SPEC-reset-004` | Все найденные инструкции `SWDT` в pinned source устанавливают бит; очистки `SWDT` и записи полного байта `IEN1` не найдены. Физический период и поведение конкретного watchdog остаются отдельными аппаратными условиями. |
| `IRCON0.5 / IEX6` | `R/W` | `SPEC-reset-006` | EX6 pending flag: handler clears the bit in source; EX6-02 forces it at `PC=0xBFFF` and observes acceptance. Natural flag-generation timing remains unmeasured. |
| `IEN2` | `RW` | `SPEC-reset-006`, `041` | В pinned source используются только `.2` и `.4`: `.2` меняется двумя read/modify/write в EX6, `.4` условно устанавливается при startup. Других обращений к байту или битам в замыкании не найдено; обе операции сохраняют прочие биты. |
| `IEN2.2 / ECMP` | `RW` | `SPEC-reset-041` | В двух путях `IEX6_0` бит 2 обновляется из `RAM_2A.2` через чтение `IEN2`, замену только бита 2 и запись байта обратно. [C509-L User's Manual §7.1](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf) связывает `IEN2.2` с разрешением compare-match `CM0–CM7`; естественная генерация совпадения отдельно не подтверждена. |
| `IEN2.4 / COMSET` | `W` | `SPEC-reset-006` | Устанавливается только на startup-ветви `CODE[0x5F00].0` после настройки compare. Привязка `.4` к COMSET подтверждается [C509-L User's Manual §6.3.4.5, рисунок 6-33](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf); естественная доставка запроса не измерена. |
| `IEN3` | `RW` | `SPEC-reset-006`, diagnostics | Startup writes zero; RX sets and later clears mask `0x08`. C509-L manual §6.3.6.2/§7.1 maps that bit to `ECT1`; source/manual bit mapping agrees |
| `IEN3.3 / ECT1` | `RW` | diagnostics | Manual-defined CT1 overflow interrupt enable; ordinary RX first-byte path sets it with `ORL #0x08`, completion/recovery clear it with `ANL #0xF7` |
| `IEN3.2 / ECC1` | `RW` | diagnostics | Manual-defined general CT1 capture/compare interrupt enable; no source write setting this bit was found in the pinned ASM closure |
| `SP` | `RW` | `SPEC-reset-003`, `006`, `007` | Startup `0xC3`; forced ISR return verified `0xC3→0xC5→0xC3` |
| `PSW` | `RW` | `SPEC-reset-003`, `006`, `007` | Pinned-source direct selector census: reset selects bank 0; `IE0_0` selects bank 1, `IEX6_0` bank 3 and `TF1_0` bank 0, each after saving PSW. Other handlers preserve it or do not access R0 per the source census. Reference-image agreement and complete path-sensitive stack composition remain open |
| `SYSCON` / `SYSCON.XMAP0` | `RW` | `SPEC-reset-002`, `003`, `007` | Startup writes `SYSCON=0`; C509-L manual defines `XMAP0=0` as enabling internal 3-KiB XRAM at `0xF400..0xFFFF`. Low XDATA still uses the external data bus. |
| `WDTREL` | `RW` | `SPEC-reset-002`, `004` | Hardware reset value `0x00`; source reloads `0x80`, `0xE2`, `0x7F`; timeout selection also uses `WDTREL.7/WPSEL` and `PRSC.7/WDTP`. Conditional source bounds: low-voltage route ≤62,175 cycles (<2.97% of `0x80` window); external-copy feed gap ≤3,339 cycles (<2.55% of reset-default window). Global maximum remains open. |
| `WDT` | `W` | `SPEC-reset-004` | Watchdog refresh/start sequence; low-voltage, external-copy, reset one-wire and early common-init routes have conditional whole-gap bounds; repeat bodies in `code_59C2`/`code_ACBE`/`code_ACCF`/`code_42DA` are 6/5/5/4 cycles. Other paths, BIN correspondence and target qualification remain open |
| `SWDT` | `W` | `SPEC-reset-004` | Documented watchdog sequence; family nominal clock is 16 MHz by owner confirmation, while actual unit frequency/tolerance and physical watchdog timing remain unmeasured |
| `PRSC` | `RW` | `SPEC-reset-003`, `004`, `005` | Pinned-source write is `0xD5`; `PRSC[5:4]=01` selects the Timer-1 1:2 prescaler, while `PRSC.7` participates in watchdog prescaling. Hardware reset value is `0xD5`; physical wall-time and target qualification remain open despite the family 16-MHz nominal. |
| `P1` | `RW` | `SPEC-reset-002`, `003` | Initial latch and serial-output route; physical peripheral unresolved |
| `P3` | `RW` | `SPEC-reset-002`, `003`, `006` | Startup latch / P3.2 early state; P3.3 stimulus for interrupt probe |
| `P4` | `RW` | `SPEC-reset-003`, `006` | Startup/stop latch; channel mapping not implied |
| `P5` | `RW` | `SPEC-reset-003` | Startup and runtime source writes; board role unresolved |
| `P6` | `RW` | `SPEC-reset-002`, `003` | Startup and runtime source writes; pin roles are board-profile dependent. See `docs/janvar72-board-evidence.md`. |
| `P6.0` | `R/W` | `SPEC-reset-002`, `003` | Startup copy route samples/clears the bit to control a repeat pass, then sets it on exit. The R11/124 export also connects P6.0 to AM29F200 address A15, a candidate flash-bank select. This does not prove fitted-board pairing, external SRAM presence, or runtime bank contents. |
| `P9` / `P9.3` | `RW` / `R` | `SPEC-reset-008` | One-wire reset/read slots are source-defined; reset-started SFR stimulus confirms synthetic CRC pass/fail, not an electrical signal/device; R11/124 export does not show `DD1.77` in a net, and the local Keil target lacks `PORT9` VTREG |
| `TCON` | `RW` | `SPEC-reset-003`, `005`, `006` | Timer run/request control; forced and natural Timer 1 paths observed |
| `TMOD` | `RW` | `SPEC-reset-003`, `005` | Timer startup configuration; selected reference profile only |
| `TL1`, `TH1` | `RW` | `SPEC-reset-003`, `005` | Timer 1 count/reload; wall-time conversion needs fOSC |
| `T2CON`, `TL2`, `TH2` | `RW` | `SPEC-reset-003` | Timer 2 setup/count; peripheral-output semantics outside this package |
| `CCEN`, `CC4EN`, `CMEN` | `RW` | `SPEC-reset-003`, `006` | Startup and stop/re-arm routes; output mapping unresolved |
| `ADCON0` | `RW` | `SPEC-reset-003` | Startup configuration; sensor-module access map remains separate |
| `S0CON`, `S0BUF`, `S0RELL`, `S0RELH` | `RW` | `SPEC-reset-003`, `006` | UART0 startup/ISR; protocol belongs to diagnostics module |

## RAM и address spaces

| Адрес/ресурс | Доступ | Владелец | Граница |
|---|---|---|---|
| Code `0x0000..0x00DB` vector slots | `R` by CPU fetch | `SPEC-reset-001`, `006` | Reference BIN vector table; source/BIN mismatch at `0x0013` |
| IDATA `0x01..0x2C` | `W` at startup | `SPEC-reset-003` | Cleared region; `0x00`/`0x2D` are outside this exact range |
| IDATA `0x2E..0xFF` | `W` at startup; runtime map incomplete | `SPEC-reset-003`, `007` | Startup clear does not prove free runtime storage |
| IDATA `0x91` | `R`/conditional `W` | `SPEC-reset-004` | Command dispatcher tests bits 7 and 5; seeded bit-5 path observed, protocol-switch branch open |
| IDATA `0x2F` / bit addresses `0x78..0x7F` | `RW` | `SPEC-reset-004`, diagnostics MOD07 | Shared UART/Timer-1/foreground protocol state: TX queue, RX phase/completion, reply publication and command-format gates; 107 direct named references, macro/alias/lifetime closure incomplete |
| Bit `0x79` (`IDATA[0x2F].1`) | `RW` | `SPEC-reset-004`, diagnostics MOD07 | Protocol-timing gate: Timer 1 reads/clears it, UART receive clears and TX completion sets it; reset-command route tests it. WDT command vectors seed the gate, not its natural protocol lifecycle |
| Bit `0x56` (`IDATA[0x2A].6`) | `R` | `SPEC-reset-004` | Selects stepper-position wait before shutdown; clear and wait paths are both exercised only with debugger-seeded entry/state (`WDT-05`/`WDT-06`) |
| IDATA `0xAB` (`MOD02_VAR03`) | `RW` | `SPEC-reset-003`, `SPEC-reset-019` | Sentinel is read only when marker differs from `0x55`; common startup clear later zeros it. A separate earlier `MOV @R0,0` has an unresolved target on the marker-match path; see `OQ-RESET-012` |
| IDATA `0x46` (`MOD02_VAR06`) | `RW` | `SPEC-reset-005` | Timer divider; Timer 1 ISR decrements/reloads |
| IDATA `0x50` | `R/W` | `SPEC-reset-017`, `026`, `SPEC-inj-002` | Initial and running voltage-map result; injection calculation adds it as a zero-extended byte after the main coefficient stage. Calibration/fallback units remain unqualified. |
| IDATA `0x29` / bit addresses `0x48..0x4F` | `RW` | `SPEC-reset-005`, cross-context census | Eight independent state bits; `.0` scheduler latch, `.1/.2` pass-count gates, `.3` throttle-diagnostic gate, `.4/.5` shutdown/ignition state, `.6` staged heater-control, `.7` dew-point gating; 65 direct named references, aliases/lifetimes still open |
| IDATA `0x4A` | `RW` | `SPEC-reset-005`, `SPEC-lc-001` | Shared Launch-age counter; foreground arms/resets and reads it, Timer 1 advances it on the 20-hit divider boundary; wall-time scale is not hardware-qualified |
| IDATA byte `0x51` (`RAM_51`, `MOD02_VAR09`) | `RW` | `SPEC-reset-006` | Shared TX byte-count: reply/HSP producers publish it; UART0 TX ISR advances the stream and decrements it. Zero is the TX-complete sentinel; all 18 direct pinned-source/reference-image checksum callers have bounded positive lengths (5..197). Macro expansion at `j7es.asm:777` (`code_2CE`) confirms the gated HSP sender writes fixed `9`, clears `RAM_2F.3/.0/.4`, zeroes `RAM_78`, then sets `REN0` and `TI0`; this is a source-template sequence, not proof of natural execution or source/BIN identity. Static priority/source audit finds no queue-idle check in HSP publication and permits EX6 to replace the count/pointer during UART0 ISR; natural collision, intended-profile exclusion, indirect aliases and reference-BIN stream remain open. Do not merge with bit-address `0x51` = `IDATA[0x2A].1`. |
| IDATA `0x78` | `RW` | `SPEC-reset-005`, diagnostics MOD07 | Shared protocol timing byte: compare-timer ISR increments; Timer 1 applies distinct receive-gap and response/reset gates; UART/HSP paths clear it; no single wall-time unit is established |
| Bit `0x48` (`MOD02_VAR07`) | `RW` | `SPEC-reset-005` | One-bit event; aliases `IDATA[0x29].0` |
| Bit `0x3F` (`IDATA[0x27].7`) | `RW` | `SPEC-reset-005` | Separate Timer-1 event flag; source set at `0x07B6`, foreground sample/clear at `0xB29B/0xB2A1`; natural call context is unqualified |
| XDATA `0xF8C2` (`MOD02_VAR01`) | `RW` | `SPEC-reset-003`, `004` | Startup marker: reset/engine-stop route clears it at `0x42D9`; startup publishes `0x55` at `0x2CAF`; startup, checksum and set-position gates read it. Reference-BIN vectors cover the `0x55` bypass and non-`0x55` branches. Internal XRAM; not power-loss-retained storage. |
| XDATA `0xF9B0` | `RW` in reset-cause and command-reset tails | `SPEC-reset-003`, `004` | Startup clears it; commanded-reset tail writes `0x55` before checksum publication; reset-cause path reads it. `RESET-CHECKSUM-CMD-NATURAL-01` observes the reset-started command route. Volatile internal XRAM; power-loss persistence is not established. |
| XDATA `0xF9C2` (`MOD02_VAR02`) | `RW` | `SPEC-reset-003`, `004`, runtime diagnostics | Startup clears the byte; invalid sentinel sets bit 1; reset/adaptation gates read bits 1/4 and the scheduler mirror uses bit 0. Other writers belong to separate runtime contracts; no whole-byte lifecycle is inferred from the checksum flag alone. |
| XDATA `0xF850` | `W` | `SPEC-reset-026` | Mirror of the current voltage-map result. No direct byte reader was found in the pinned ASM closure; do not treat it as the confirmed injector consumer. |
| XDATA `0xFD00..0xFEFF` | `R` for checksum; learned-surface write/clear paths also exist | `SPEC-reset-003`, MOD09, RAM module | Shared runtime state, not exclusively startup-owned |
| XDATA `0xF4D2..0xF511` | `RW` | `SPEC-reset-003`, `004`, MOD09 | Fixed 64-byte checksum input with startup clear, error-processing updates, cleanup clear and power/engine-off bit-7 normalization. `SOURCE-CENSUS.md` enumerates all eight direct base-pointer sites; BIN vectors confirm reset-started publication and normalization on eight controlled cells. Cell-level natural histories are outside the aggregate checksum contract. |
| XDATA `0xF8FE..0xF8FF` (`MOD02_VAR04`) | `RW` | `SPEC-reset-003`, `004` | Little-endian 16-bit checksum: reader compares the pair with a sum initialized to 1 over `0xFD00..0xFEFF` then `0xF4D2..0xF511`; both publication paths store low then high byte. Reset-started vectors observe `0x8001` and `0x82FE` under distinct simulator inputs. The raw image defines no data-schema/version tag. |
| XDATA `0xF400..0xFFFF` | `RW` via `MOVX` when `SYSCON.XMAP0=0` | `SPEC-reset-003`, `007`; C509-L memory profile | 3-KiB on-chip XRAM; contents survive reset only while supply remains applied, undefined after power-up. All listed MOD02 retained-state/checksum ranges are in this window. |
| XDATA `0xF6F8..0xF6FF` (`MOD02_VAR08`) | `RW` | `SPEC-reset-002`, `008` | Буфер ROM ID: загрузка из CODE либо приём по `P9.3`; при carry очищаются 8 байт |
| Direct bit `0x16` (`MOD02_VAR05`) | `RW` | `SPEC-reset-003`, `SPEC-reset-007`, runtime modules | Checksum mismatch sets and match clears it; whole-byte `IDATA[0x22]` initialization clears it; `ADAPT_SSM` has a gated runtime clear. Direct reset-rooted readers control startup recovery, startup set-position and one periodic routine; the byte snapshot can propagate it to `XDATA[0xF4CA]` under `CODE[0x60DA].6`. See the exhaustive direct-symbol and consumer crosswalk in `SOURCE-CENSUS.md`; natural reachability and application-level naming remain unclaimed. |
| XDATA `0x0000..0xF3FF` | `RW` on external data bus in conditional copy path | `SPEC-reset-002` | RESET-COPY-03/04 verified simulator contents for all 62,464 bytes; RESET-MEMTEST-01 forced readback mismatches and observed the no-copy branch. The R11/124 export has no separate SRAM; physical decode and other revisions remain unverified |
| IDATA stack above `SP=0xC3` | `RW` by CALL/PUSH/interrupt hardware | `SPEC-reset-006`, `007` | Raw non-wrapping window 60 bytes. The pinned-source direct/indirect census finds no ordinary runtime data alias into `0xC4..0xFF`; maximum live depth and safe capacity remain unproven |

## Известные ограничения

- Это не завершённый all-source SFR/bit ownership graph.
- Byte and bit-address aliases остаются разными ресурсами.
- Ни один XDATA диапазон не объявлен свободным для RAM-capture.
- Эмулятор не подтверждает ревизию платы, fitted oscillator, внешнюю память,
  connector mapping или электрическую полярность.

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| SFR | `DIR0/P0 0x80` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `SP 0x81` | W | MOD00_FNDF24 | `SPEC-reset-002`, `SPEC-reset-019` | direct-address census; CFG owner verified at 3 access sites |
| SFR | `WDTREL 0x86` | W | MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-026`, `SPEC-reset-032` | direct-address census; CFG owner verified at 5 access sites |
| SFR | `PCON 0x87` | W | MOD00_FNBFD6, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-055` | direct-address census; CFG owner verified at 2 access sites |
| SFR | `TCON 0x88` | RW | MOD00_FN0105, MOD00_FN061D, MOD00_FNDF24 | `SPEC-reset-005`, `SPEC-reset-015`, `SPEC-reset-017`, `SPEC-reset-019`, `SPEC-reset-039`, `SPEC-reset-040`, `SPEC-reset-041` | direct-address census; CFG owner verified at 12 access sites |
| SFR | `TMOD 0x89` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `TL0 0x8A` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-041` | direct-address census; CFG owner verified at 3 access sites |
| SFR | `TL1 0x8B` | RW | MOD00_FN061D, MOD00_FNDF24 | `SPEC-reset-005`, `SPEC-reset-017`, `SPEC-reset-019` | direct-address census; CFG owner verified at 5 access sites |
| SFR | `TH0 0x8C` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-041` | direct-address census; CFG owner verified at 3 access sites |
| SFR | `TH1 0x8D` | RW | MOD00_FN061D, MOD00_FNDF24 | `SPEC-reset-005`, `SPEC-reset-017`, `SPEC-reset-019` | direct-address census; CFG owner verified at 4 access sites |
| SFR | `S1BUF 0x9C` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `DIR2/P2 0xA0` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `IP0 0xA9` | RW | MOD00_FNDF24 | `SPEC-reset-002`, `SPEC-reset-019` | direct-address census; CFG owner verified at 5 access sites |
| SFR | `SYSCON 0xB1` | RW | MOD00_FNDF24 | `SPEC-reset-002`, `SPEC-reset-019`, `SPEC-reset-026` | direct-address census; CFG owner verified at 7 access sites |
| SFR | `PRSC 0xB4` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `IP1 0xB9` | RW | MOD00_FNDCF9, MOD00_FNDD48, MOD00_FNDD7B, MOD00_FNDF24 | `SPEC-reset-002`, `SPEC-reset-008`, `SPEC-reset-019` | direct-address census; CFG owner verified at 17 access sites |
| SFR | `S0RELH 0xBA` | W | MOD00_FNBFD6 | `SPEC-reset-055` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CT1CON 0xBC` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `IRCON 0xC0` | W | MOD00_FN0105 | `SPEC-reset-038`, `SPEC-reset-039` | direct-address census; CFG owner verified at 2 access sites |
| SFR | `CCEN 0xC1` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-026`, `SPEC-reset-038`, `SPEC-reset-039` | direct-address census; CFG owner verified at 7 access sites |
| SFR | `CCL2 0xC4` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CCH2 0xC5` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CCL3 0xC6` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-038`, `SPEC-reset-039` | direct-address census; CFG owner verified at 8 access sites |
| SFR | `CCH3 0xC7` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-038`, `SPEC-reset-039` | direct-address census; CFG owner verified at 8 access sites |
| SFR | `T2CON 0xC8` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CRCL 0xCA` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CRCH 0xCB` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `TL2 0xCC` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `TH2 0xCD` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CCL4 0xCE` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CCH4 0xCF` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `IRCON1 0xD1` | RW | MOD00_FNB9A7 | `SPEC-reset-037` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `P8 0xDD` | R | MOD00_FNDF24 | `SPEC-reset-032` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CT1RELL/CTRELL 0xDE` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 2 access sites |
| SFR | `CT1RELH/CTRELH 0xDF` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 2 access sites |
| SFR | `CTCON 0xE1` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CC1L4/CML4 0xE4` | RW | MOD00_FN0105, MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-037`, `SPEC-reset-042` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `CC1H4/CMH4 0xE5` | RW | MOD00_FN0105, MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-037`, `SPEC-reset-042` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `CC1L5/CML5 0xE6` | RW | MOD00_FN0105, MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-037`, `SPEC-reset-043` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `CC1H5/CMH5 0xE7` | RW | MOD00_FN0105, MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-037`, `SPEC-reset-043` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `ARCON 0xEF` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR | `CC1L6/CML6 0xF2` | RW | MOD00_FN0105, MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-037`, `SPEC-reset-043` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `CC1H6/CMH6 0xF3` | RW | MOD00_FN0105, MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-037`, `SPEC-reset-043` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `CC1L7/CML7 0xF4` | RW | MOD00_FN0105, MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-037`, `SPEC-reset-042` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `CC1H7/CMH7 0xF5` | RW | MOD00_FN0105, MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-019`, `SPEC-reset-037`, `SPEC-reset-042` | direct-address census; CFG owner verified at 6 access sites |
| SFR | `CAFR/CMSEL 0xF7` | W | MOD00_FNDF24 | `SPEC-reset-019` | direct-address census; CFG owner verified at 1 access sites |
| SFR bit | `IT0 0x88` | W | MOD00_FNDF24 | `SPEC-reset-019` | byte 0x88, bit 0; CFG owner verified at 1 access sites |
| SFR bit | `IE0 0x89` | W | MOD00_FN0105 | `SPEC-reset-039`, `SPEC-reset-040` | byte 0x88, bit 1; CFG owner verified at 2 access sites |
| SFR bit | `IT1 0x8A` | W | MOD00_FNDF24 | `SPEC-reset-019` | byte 0x88, bit 2; CFG owner verified at 1 access sites |
| SFR bit | `TR0 0x8C` | W | MOD00_FN0105 | `SPEC-reset-041` | byte 0x88, bit 4; CFG owner verified at 3 access sites |
| SFR bit | `TR1 0x8E` | W | MOD00_FN061D, MOD00_FNDF24 | `SPEC-reset-005`, `SPEC-reset-017` | byte 0x88, bit 6; CFG owner verified at 3 access sites |
| SFR bit | `TF1 0x8F` | R | MOD00_FN061D | `SPEC-reset-015` | byte 0x88, bit 7; CFG owner verified at 1 access sites |
| SFR bit | `bit3 0x93` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-039` | byte 0x90, bit 3; CFG owner verified at 2 access sites |
| SFR bit | `EX0 0xA8` | W | MOD00_FNDF24 | `SPEC-reset-017` | byte 0xA8, bit 0; CFG owner verified at 1 access sites |
| SFR bit | `EX1 0xAA` | W | MOD00_FNDF24 | `SPEC-reset-017`, `SPEC-reset-019` | byte 0xA8, bit 2; CFG owner verified at 2 access sites |
| SFR bit | `ET1 0xAB` | W | MOD00_FNDF24 | `SPEC-reset-017` | byte 0xA8, bit 3; CFG owner verified at 1 access sites |
| SFR bit | `ES0 0xAC` | W | MOD00_FNBFD6 | `SPEC-reset-055` | byte 0xA8, bit 4; CFG owner verified at 1 access sites |
| SFR bit | `T1 0xB5` | R | MOD00_FN061D | `SPEC-reset-015` | byte 0xB0, bit 5; CFG owner verified at 1 access sites |
| SFR bit | `EX2 0xB9` | W | MOD00_FNDF24 | `SPEC-reset-019` | byte 0xB8, bit 1; CFG owner verified at 1 access sites |
| SFR bit | `IEX6 0xC5` | W | MOD00_FN0105 | `SPEC-reset-038`, `SPEC-reset-039` | byte 0xC0, bit 5; CFG owner verified at 2 access sites |
| SFR bit | `F1 0xD1` | RW | MOD00_FN4666, MOD00_FNDD7B | `SPEC-reset-008` | byte 0xD0, bit 1; CFG owner verified at 6 access sites |
| SFR bit | `F0 0xD5` | RW | MOD00_FN0105 | `SPEC-reset-038` | byte 0xD0, bit 5; CFG owner verified at 3 access sites |
| SFR bit | `bit0 0xF8` | W | MOD00_FN0105 | `SPEC-reset-041` | byte 0xF8, bit 0; CFG owner verified at 2 access sites |
| direct RAM | `MOD00_VAR05 at 0x05` | RW | MOD00_FN0105 | `SPEC-reset-038` | register/direct operand only; CFG owner verified at 7 access sites |
| direct RAM | `MOD00_VAR06 at 0x06` | RW | MOD00_FN0105 | `SPEC-reset-038` | register/direct operand only; CFG owner verified at 16 access sites |
| direct RAM | `MOD00_VAR07 at 0x07` | RW | MOD00_FN0105 | `SPEC-reset-038` | register/direct operand only; CFG owner verified at 16 access sites |
| direct RAM | `MOD00_VAR10 at 0x10` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-041` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR11 at 0x11` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-041`, `SPEC-reset-042` | register/direct operand only; CFG owner verified at 4 access sites |
| direct RAM | `MOD00_VAR12 at 0x12` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-041`, `SPEC-reset-042` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR13 at 0x13` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-041`, `SPEC-reset-042` | register/direct operand only; CFG owner verified at 4 access sites |
| direct RAM | `MOD00_VAR14 at 0x14` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-041`, `SPEC-reset-042` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR15 at 0x15` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-041`, `SPEC-reset-042` | register/direct operand only; CFG owner verified at 4 access sites |
| direct RAM | `MOD00_VAR16 at 0x16` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-041`, `SPEC-reset-043` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR17 at 0x17` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-041`, `SPEC-reset-043` | register/direct operand only; CFG owner verified at 4 access sites |
| direct RAM | `MOD00_VAR18 at 0x18` | R | MOD00_FN0105 | `SPEC-reset-038`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR19 at 0x19` | R | MOD00_FN0105 | `SPEC-reset-038`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR1C at 0x1C` | R | MOD00_FNDF24 | `SPEC-reset-025` | register/direct operand only; CFG owner verified at 1 access sites |
| direct RAM | `MOD00_VAR1D at 0x1D` | R | MOD00_FNDF24 | `SPEC-reset-025` | register/direct operand only; CFG owner verified at 1 access sites |
| direct RAM | `MOD00_VAR2D at 0x2D` | RW | MOD00_FNDF24 | `SPEC-reset-019` | register/direct operand only; CFG owner verified at 1 access sites |
| direct RAM | `MOD00_VAR30 at 0x30` | RW | MOD00_FN0105, MOD00_FN061D | `SPEC-reset-014`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 6 access sites |
| direct RAM | `MOD00_VAR31 at 0x31` | RW | MOD00_FN0105, MOD00_FN061D | `SPEC-reset-014`, `SPEC-reset-015`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 6 access sites |
| direct RAM | `MOD00_VAR32 at 0x32` | RW | MOD00_FN0105, MOD00_FN061D | `SPEC-reset-014`, `SPEC-reset-015`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 5 access sites |
| direct RAM | `MOD00_VAR36 at 0x36` | RW | MOD00_FN0105 | `SPEC-reset-040` | register/direct operand only; CFG owner verified at 2 access sites |
| direct RAM | `MOD00_VAR37 at 0x37` | RW | MOD00_FN0105 | `SPEC-reset-040` | register/direct operand only; CFG owner verified at 2 access sites |
| direct RAM | `MOD00_VAR3C at 0x3C` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-017`, `SPEC-reset-029`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 6 access sites |
| direct RAM | `MOD00_VAR3D at 0x3D` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-017`, `SPEC-reset-029`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 5 access sites |
| direct RAM | `MOD00_VAR3E at 0x3E` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-017`, `SPEC-reset-029`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 4 access sites |
| direct RAM | `MOD00_VAR3F at 0x3F` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-017`, `SPEC-reset-029`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR40 at 0x40` | RW | MOD00_FN0105 | `SPEC-reset-039`, `SPEC-reset-040` | register/direct operand only; CFG owner verified at 7 access sites |
| direct RAM | `MOD00_VAR42 at 0x42` | RW | MOD00_FN0105 | `SPEC-reset-040` | register/direct operand only; CFG owner verified at 2 access sites |
| direct RAM | `MOD00_VAR44 at 0x44` | RW | MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-029`, `SPEC-reset-037` | register/direct operand only; CFG owner verified at 5 access sites |
| direct RAM | `MOD00_VAR45 at 0x45` | RW | MOD00_FNB9A7, MOD00_FNDF24 | `SPEC-reset-029`, `SPEC-reset-037` | register/direct operand only; CFG owner verified at 5 access sites |
| direct RAM | `MOD00_VAR46 at 0x46` | RW | MOD00_FN061D, MOD00_FNDF24 | `SPEC-reset-005`, `SPEC-reset-017` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR4C at 0x4C` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-025`, `SPEC-reset-041` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR56 at 0x56` | RW | MOD00_FN0105, MOD00_FN061D | `SPEC-reset-014`, `SPEC-reset-039` | register/direct operand only; CFG owner verified at 4 access sites |
| direct RAM | `MOD00_VAR5A at 0x5A` | RW | MOD00_FNDF24 | `SPEC-reset-017`, `SPEC-reset-025` | register/direct operand only; CFG owner verified at 6 access sites |
| direct RAM | `MOD00_VAR67 at 0x67` | RW | MOD00_FN061D, MOD00_FN4A6C, MOD00_FNDF24 | `SPEC-reset-013`, `SPEC-reset-017`, `SPEC-reset-036` | register/direct operand only; CFG owner verified at 8 access sites |
| direct RAM | `MOD00_VAR6C at 0x6C` | RW | MOD00_FNDF24 | `SPEC-reset-027`, `SPEC-reset-028` | register/direct operand only; CFG owner verified at 6 access sites |
| direct RAM | `MOD00_VAR72 at 0x72` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-025`, `SPEC-reset-041` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR76 at 0x76` | RW | MOD00_FN061D | `SPEC-reset-015` | register/direct operand only; CFG owner verified at 3 access sites |
| direct RAM | `MOD00_VAR7D at 0x7D` | RW | MOD00_FN0105, MOD00_FNDF24 | `SPEC-reset-029`, `SPEC-reset-040` | register/direct operand only; CFG owner verified at 2 access sites |
| table candidate | `AUTO_CODE_5ED0 0x5ED0` | code-lookup | MOD00_FNDF24 | `SPEC-reset-029` | size=16; shape=unknown; candidate extent only; CFG owner verified at 2 access sites |
| table candidate | `AUTO_CODE_6137 0x6137` | code-lookup | MOD00_FN061D | `SPEC-reset-013` | size=5; shape=unknown; candidate extent only; CFG owner verified at 2 access sites |
| table candidate | `AUTO_CODE_613C 0x613C` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=288; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_62AC 0x62AC` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=256; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_63D3 0x63D3` | code-lookup | MOD00_FN4666, MOD00_FNDF24 | `SPEC-reset-026`, `SPEC-reset-028` | size=256; shape=unknown; candidate extent only; CFG owner verified at 4 access sites |
| table candidate | `AUTO_CODE_64D3 0x64D3` | code-lookup | MOD00_FNDF24 | `SPEC-reset-024` | size=256; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_65D3 0x65D3` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_65F3 0x65F3` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=800; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_6A53 0x6A53` | code-lookup | MOD00_FNB1CF, MOD00_FNDF24 | `SPEC-reset-028`, `SPEC-reset-052` | size=39; shape=unknown; candidate extent only; CFG owner verified at 3 access sites |
| table candidate | `AUTO_CODE_6A7A 0x6A7A` | code-lookup | MOD00_FNB1CF | `SPEC-reset-052` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_6EC8 0x6EC8` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_6F0F 0x6F0F` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_6F36 0x6F36` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_6F56 0x6F56` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_6F7D 0x6F7D` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=32; shape=unknown; candidate extent only; CFG owner verified at 2 access sites |
| table candidate | `AUTO_CODE_6F9D 0x6F9D` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=39; shape=unknown; candidate extent only; CFG owner verified at 2 access sites |
| table candidate | `AUTO_CODE_6FC4 0x6FC4` | code-lookup | MOD00_FNDF24 | `SPEC-reset-028` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_71A0 0x71A0` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=72; shape=unknown; candidate extent only; CFG owner verified at 2 access sites |
| table candidate | `AUTO_CODE_756D 0x756D` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_782F 0x782F` | code-lookup | MOD00_FNDF24 | `SPEC-reset-028` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_7AA7 0x7AA7` | code-lookup | MOD00_FNDF24 | `SPEC-reset-016` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_7AC7 0x7AC7` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=256; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_7BC7 0x7BC7` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=272; shape=unknown; candidate extent only; CFG owner verified at 2 access sites |
| table candidate | `AUTO_CODE_7EF7 0x7EF7` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=16; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_7F07 0x7F07` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_7F27 0x7F27` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_7F47 0x7F47` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=87; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_84BA 0x84BA` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=78; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_8796 0x8796` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_87E4 0x87E4` | code-lookup | MOD00_FNAEB4, MOD00_FNB1CF, MOD00_FNDF24 | `SPEC-reset-017`, `SPEC-reset-050`, `SPEC-reset-052` | size=39; shape=unknown; candidate extent only; CFG owner verified at 3 access sites |
| table candidate | `AUTO_CODE_8A32 0x8A32` | code-lookup | MOD00_FNDF24 | `SPEC-reset-028` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_8AC0 0x8AC0` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=unknown; shape=unknown; candidate extent only; CFG owner verified at 2 access sites |
| table candidate | `AUTO_CODE_8AE0 0x8AE0` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=unknown; shape=unknown; candidate extent only; CFG owner verified at 3 access sites |
| table candidate | `AUTO_CODE_8C4E 0x8C4E` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=295; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_8F2A 0x8F2A` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_8F71 0x8F71` | code-lookup | MOD00_FNDF24 | `SPEC-reset-017` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_8FBF 0x8FBF` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_9034 0x9034` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_9054 0x9054` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_9074 0x9074` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=32; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_9094 0x9094` | code-lookup | MOD00_FNDF24 | `SPEC-reset-027` | size=1536; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_9694 0x9694` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=103; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_98A7 0x98A7` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=1056; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_9CC7 0x9CC7` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_9CEE 0x9CEE` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=39; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_9D15 0x9D15` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=295; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_A2B1 0xA2B1` | code-lookup | MOD00_FNDF24 | `SPEC-reset-026` | size=103; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_A318 0xA318` | code-lookup | MOD00_FNDF24 | `SPEC-reset-028` | size=64; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_A358 0xA358` | code-lookup | MOD00_FN061D | `SPEC-reset-014` | size=512; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_A5A0 0xA5A0` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=unknown; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |
| table candidate | `AUTO_CODE_A5AB 0xA5AB` | code-lookup | MOD00_FNDF24 | `SPEC-reset-025` | size=unknown; shape=unknown; candidate extent only; CFG owner verified at 1 access sites |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
