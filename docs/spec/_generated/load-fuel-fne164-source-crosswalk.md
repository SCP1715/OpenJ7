# Исходные строки для условных ветвей `MOD00_FNE164`

> Адреса взяты из ASEM listing и соединены с reference-BIN CFG по PC и байтам. Это индекс для исследования, не готовая семантическая спецификация.

Условных точек: 8; дуг перехода: 8; строки ASEM найдены для 8; побайтно совпали 8; несовпадений 0; не сопоставлено 0. Точные физические строки ASM найдены для 8 точек, неоднозначны для 0, не имеют буквального совпадения для 0.
Карта всех инструкций CFG-функции: 168; уникальное source-line соответствие: 93; неоднозначное: 75; буквальное соответствие не найдено: 0.
ASEM source-line index — номер строки в листинге после раскрытия include/macro, не физический номер строки в ASM-файле. Метка рядом с адресом нужна только для навигации и сама по себе не задаёт подсистему или режим.
Десять строк с `jnz ??NNNN` используют локальные метки, созданные ASEM при раскрытии RAM-capture macro. Предшествующая команда `xrl A,#CAPTURE_*_MODE` сохраняется в таблице для привязки ветви к режиму.

## Область `0xE000..0xEFFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0xE168` / `BB_E164` | `JNC 0xE182` | `0xE166` `orl	C, RAM_24.6` [72 26] | branch `0xE182`; next `0xE16A` | 47103 | 38060 | `j7es_dad.asm:16` via `CALC_DAD_VALUE` | `50 18` / match |
| `0xE184` / `BB_E182` | `JNZ 0xE187` | `0xE182` `mov	A, RAM_33` [E5 33] | branch `0xE187`; next `0xE186` | 47131 | 38078 | `j7es_dad.asm:34` via `code_EBC3` | `70 01` / match |
| `0xE1B1` / `BB_E187` | `JZ 0xE1B7` | `0xE1AE` `mov	B, MD5` [85 EE F0] | branch `0xE1B7`; next `0xE1B3` | 47156 | 38103 | `j7es_dad.asm:59` via `code_EBC8` | `60 04` / match |
| `0xE1E5` / `BB_E1B7` | `JZ 0xE1EB` | `0xE1E3` `mov	A, MD3` [E5 EC] | branch `0xE1EB`; next `0xE1E7` | 47201 | 38140 | `j7es_dad.asm:96` via `code_EBF8` | `60 04` / match |
| `0xE25E` / `BB_E25D` | `JC 0xE278` | `0xE25D` `clr	A` [E4] | branch `0xE278`; next `0xE260` | 47289 | 38220 | `j7es_dad.asm:176` via `code_EC2C` | `40 18` / match |
| `0xE26E` / `BB_E26D` | `JNZ 0xE276` | `0xE26D` `mov	A, R1` [E9] | branch `0xE276`; next `0xE270` | 47305 | 38228 | `j7es_dad.asm:184` via `code_EC2C` | `70 06` / match |
| `0xE271` / `BB_E270` | `CJNE A,#0xF0,0xE274` | `0xE270` `mov	A, R0` [E8] | branch `0xE274`; next `0xE274` | 47307 | 38230 | `j7es_dad.asm:186` via `code_EC2C` | `B4 F0 00` / match |
| `0xE274` / `BB_E274` | `JC 0xE278` | `0xE271` `cjne	A, #0F0h, code_ED64` [B4 F0 00] | branch `0xE278`; next `0xE276` | 47310 | 38233 | `j7es_dad.asm:189` via `code_ED64` | `40 02` / match |
