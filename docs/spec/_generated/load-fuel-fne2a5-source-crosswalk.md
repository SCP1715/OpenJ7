# Исходные строки для условных ветвей `MOD00_FNE2A5`

> Адреса взяты из ASEM listing и соединены с reference-BIN CFG по PC и байтам. Это индекс для исследования, не готовая семантическая спецификация.

Условных точек: 10; дуг перехода: 10; строки ASEM найдены для 10; побайтно совпали 10; несовпадений 0; не сопоставлено 0. Точные физические строки ASM найдены для 8 точек, неоднозначны для 0, не имеют буквального совпадения для 2.
Карта всех инструкций CFG-функции: 272; уникальное source-line соответствие: 159; неоднозначное: 95; буквальное соответствие не найдено: 18.
ASEM source-line index — номер строки в листинге после раскрытия include/macro, не физический номер строки в ASM-файле. Метка рядом с адресом нужна только для навигации и сама по себе не задаёт подсистему или режим.
Десять строк с `jnz ??NNNN` используют локальные метки, созданные ASEM при раскрытии RAM-capture macro. Предшествующая команда `xrl A,#CAPTURE_*_MODE` сохраняется в таблице для привязки ветви к режиму.

## Область `0xE000..0xEFFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0xE2AA` / `BB_E2A5` | `JB bit 0xE6,0xE2BB` | `0xE2A9` `movc	A, @A+DPTR` [93] | branch `0xE2BB`; next `0xE2AD` | 47355 | 38277 | `j7es_dad.asm:233` via `CALC_DAD_GBC` | `20 E6 0E` / match |
| `0xE2D5` / `BB_E2C8` | `JNC 0xE2E2` | `0xE2D4` `subb	A, R0` [98] | branch `0xE2E2`; next `0xE2D7` | 47393 | 38305 | `j7es_dad.asm:261` via `code_EC64` | `50 0B` / match |
| `0xE2F5` / `BB_E2E5` | `JNC 0xE302` | `0xE2F4` `subb	A, R0` [98] | branch `0xE302`; next `0xE2F7` | 47424 | 38336 | `j7es_dad.asm:292` via `code_EC68` | `50 0B` / match |
| `0xE35D` / `BB_E342` | `JNB bit 0xE3,0xE368` | `0xE35C` `movc	A, @A+DPTR` [93] | branch `0xE368`; next `0xE360` | 47518 | 38413 | `j7es_dad.asm:369` via `code_EC84` | `30 E3 08` / match |
| `0xE36E` / `BB_E368` | `JNZ 0xE378` | `0xE36C` `xrl	A, #CAPTURE_KGBC_MODE` [64 04] | branch `0xE378`; next `0xE370` | 47532 | 38427+3 | `—` via `code_EC85` | `70 08` / match |
| `0xE38E` / `BB_E37E` | `JNB bit 0xE4,0xE399` | `0xE38D` `movc	A, @A+DPTR` [93] | branch `0xE399`; next `0xE391` | 47564 | 38451 | `j7es_dad.asm:393` via `code_EC86` | `30 E4 08` / match |
| `0xE39F` / `BB_E399` | `JNZ 0xE3A9` | `0xE39D` `xrl	A, #CAPTURE_KGBC_DAD_MODE` [64 13] | branch `0xE3A9`; next `0xE3A1` | 47578 | 38465+3 | `—` via `code_EC90` | `70 08` / match |
| `0xE40E` / `BB_E3F6` | `JB bit 0x59,0xE414` | `0xE40B` `mov	DPTR, #5F09h` [90 5F 09] | branch `0xE414`; next `0xE411` | 47655 | 38534 | `j7es_dad.asm:462` via `code_EC91` | `20 59 03` / match |
| `0xE43B` / `BB_E42A` | `JNZ 0xE443` | `0xE439` `mov	A, RPM` [E5 55] | branch `0xE443`; next `0xE43D` | 47695 | 38566 | `j7es_dad.asm:494` via `code_16AD` | `70 06` / match |
| `0xE48C` / `BB_E481` | `JZ 0xE492` | `0xE48A` `anl	A, #0FEh` [54 FE] | branch `0xE492`; next `0xE48E` | 47753 | 38616 | `j7es_dad.asm:544` via `code_171B` | `60 04` / match |
