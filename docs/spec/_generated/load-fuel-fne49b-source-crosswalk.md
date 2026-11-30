# Исходные строки для условных ветвей `MOD00_FNE49B`

> Адреса взяты из ASEM listing и соединены с reference-BIN CFG по PC и байтам. Это индекс для исследования, не готовая семантическая спецификация.

Условных точек: 5; дуг перехода: 5; строки ASEM найдены для 5; побайтно совпали 5; несовпадений 0; не сопоставлено 0. Точные физические строки ASM найдены для 5 точек, неоднозначны для 0, не имеют буквального совпадения для 0.
Карта всех инструкций CFG-функции: 142; уникальное source-line соответствие: 64; неоднозначное: 78; буквальное соответствие не найдено: 0.
ASEM source-line index — номер строки в листинге после раскрытия include/macro, не физический номер строки в ASM-файле. Метка рядом с адресом нужна только для навигации и сама по себе не задаёт подсистему или режим.
Десять строк с `jnz ??NNNN` используют локальные метки, созданные ASEM при раскрытии RAM-capture macro. Предшествующая команда `xrl A,#CAPTURE_*_MODE` сохраняется в таблице для привязки ветви к режиму.

## Область `0xE000..0xEFFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0xE4AD` / `BB_E49B` | `JNC 0xE4FA` | `0xE4AC` `mov	R3, A` [FB] | branch `0xE4FA`; next `0xE4AF` | 47784 | 38647 | `j7es_dad.asm:575` via `CALC_DAD_ADD_FIELD` | `50 4B` / match |
| `0xE4D2` / `BB_E4AF` | `JNC 0xE4F1` | `0xE4D1` `subb	A, R1` [99] | branch `0xE4F1`; next `0xE4D4` | 47818 | 38673 | `j7es_dad.asm:601` via `CALC_DAD_ADD_FIELD` | `50 1D` / match |
| `0xE514` / `BB_E4FA` | `JC 0xE555` | `0xE513` `subb	A, R1` [99] | branch `0xE555`; next `0xE516` | 47867 | 38722 | `j7es_dad.asm:650` via `code_EDDF` | `40 3F` / match |
| `0xE551` / `BB_E543` | `JC 0xE55E` | `0xE550` `subb	A, R3` [9B] | branch `0xE55E`; next `0xE553` | 47914 | 38758 | `j7es_dad.asm:686` via `code_EDDF` | `40 0B` / match |
| `0xE557` / `BB_E555` | `JNZ 0xE57A` | `0xE555` `mov	A, RAM_41` [E5 41] | branch `0xE57A`; next `0xE559` | 47920 | 38764 | `j7es_dad.asm:692` via `code_EE39` | `70 21` / match |
