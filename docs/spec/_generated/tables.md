# Автоматические кандидаты таблиц

Размеры здесь эвристические, а не подтверждённые границы; гипотеза формы намеренно остаётся `unknown`, если машинный код не даёт однозначного доказательства.

## Подтверждённые границы таблиц

Границы сверены с отдельными CFG-читателями и явными лимитами цикла.
`shape` описывает только форму хранения; инженерные оси/единицы не
утверждаются, если это отдельно не указано в evidence.

| ID | Адрес | Байт | Форма | Владелец/потребитель | Доказательство | AUTO-кандидат |
|---|---:|---:|---|---|---|---|
| `MOD11_TBL02` | `0x5EF9` | 3 | 3x1 descriptor bytes | MOD00_FN4666 / SPEC-output-007 | output-drivers/resources.md: reader indexes exactly three descriptor bytes; CFG loop is bounded to slots 0..2 | AUTO_CODE_5EF9 |
| `MOD11_TBL04_UPPER` | `0x5F0A` | 6 | 6-byte vector | MOD00_FN4666 / SPEC-output-007 | output-drivers/resources.md: upper RPM threshold vector, six indexed entries | AUTO_CODE_5F0A |
| `MOD11_TBL04_LOWER` | `0x5F10` | 6 | 6-byte vector | MOD00_FN4666 / SPEC-output-007 | output-drivers/resources.md: lower RPM threshold vector, six indexed entries | AUTO_CODE_5F10 |
| `MOD11_TBL05` | `0x63D3` | 256 | 256-byte lookup region | MOD00_FN4666 / MOD00_FNDF24 | output-drivers/resources.md: indexed reader and 8-bit index range; exact physical meaning remains open | AUTO_CODE_63D3 |
| `MOD05_TBL01` | `0x75EF` | 256 | 16x16 bytes | SPEC-load-001/002 | load-fuel/resources.md: address range 0x75EF..0x76EE and 16x16 reader stride | нет совпадения |
| `MOD05_TBL02` | `0x76EF` | 256 | 16x16 bytes | SPEC-load-002/003/017 | load-fuel/resources.md: address range 0x76EF..0x77EE and 16x16 reader stride | нет совпадения |
| `MOD05_TBL03` | `0x99A7` | 256 | 16x16 bytes | SPEC-load-001/013 | load-fuel/resources.md: address range 0x99A7..0x9AA6 and reader row/column accesses | нет совпадения |
| `MOD05_TBL04` | `0x7CF7` | 512 | 32x16 bytes | SPEC-load-003/011/017 | load-fuel/resources.md: address range 0x7CF7..0x7EF6, 32-byte row stride | нет совпадения |
| `MOD05_TBL05` | `0x9294` | 1024 | 32x32 bytes | SPEC-load-003/012/017 | load-fuel/resources.md: address range 0x9294..0x9693, 32x32 cell reader | нет совпадения |
| `MOD05_TBL06` | `0x7208` | 256 | 256-byte raw-throttle lookup | SPEC-load-001/002/005/016/017 | load-fuel/resources.md: full-byte index reader, address range 0x7208..0x7307 | AUTO_CODE_7208 |
| `MOD05_TBL09` | `0x6613` | 256 | 16x16 bytes | SPEC-load-005/017 | load-fuel/resources.md: address range 0x6613..0x6712, two-coordinate indexed reader | нет совпадения |
| `MOD05_TBL10` | `0x9AA7` | 256 | 16x16 bytes | SPEC-load-005/017 | load-fuel/resources.md: address range 0x9AA7..0x9BA6, two-coordinate indexed reader | нет совпадения |
| `MOD05_TBL11` | `0x8508` | 39 | 39-byte factor vector | SPEC-load-015 | load-fuel/resources.md: reader bound and address range 0x8508..0x8530 | AUTO_CODE_8508 |
| `MOD05_TBL13` | `0xA580` | 32 | 32-byte factor vector | SPEC-load-015 | load-fuel/resources.md: masked 5-bit index and address range 0xA580..0xA59F | AUTO_CODE_A580 |
| `MOD09_TBL16` | `0x62AC` | 256 | 256-byte ADC-result lookup | SPEC-mixture-001 | mixture-adaptation/resources.md: address range 0x62AC..0x63AB and byte-indexed reader | AUTO_CODE_62AC |

## Эвристические AUTO-кандидаты

Подтверждённые кандидаты помечены `size_confidence=confirmed`; остальные
размеры остаются только гипотезами.

| ID | Пространство | Адрес | Размер-кандидат | Тип доступа | Форма | База CFG → чтение | Ссылки |
|---|---|---:|---:|---|---|---|---|
| `AUTO_CODE_5ED0` | CODE | `0x5ED0` | 16 | code-lookup | unknown | — | 0x3EEF, 0x3EF3 |
| `AUTO_CODE_5EE0` | CODE | `0x5EE0` | 25 | code-lookup | unknown | — | 0x0AB8, 0xB57C, 0xB670 |
| `AUTO_CODE_5EF9` | CODE | `0x5EF9` | 3 | code-lookup | 3x1 descriptor bytes | — | 0x4679 |
| `AUTO_CODE_5F0A` | CODE | `0x5F0A` | 6 | code-lookup | 6-byte vector | — | 0x46CF |
| `AUTO_CODE_5F10` | CODE | `0x5F10` | 6 | code-lookup | 6-byte vector | — | 0x46DF |
| `AUTO_CODE_5F16` | CODE | `0x5F16` | 545 | code-lookup | unknown | — | 0x1376 |
| `AUTO_CODE_6137` | CODE | `0x6137` | 5 | code-lookup | unknown | — | 0x07FD, 0x080C |
| `AUTO_CODE_613C` | CODE | `0x613C` | 288 | code-lookup | unknown | — | 0x246A |
| `AUTO_CODE_625C` | CODE | `0x625C` | 9 | code-lookup | unknown | — | 0xE64E |
| `AUTO_CODE_6265` | CODE | `0x6265` | 71 | code-lookup | unknown | — | 0xE65B |
| `AUTO_CODE_62AC` | CODE | `0x62AC` | 256 | code-lookup | 256-byte ADC-result lookup | — | 0x2A45 |
| `AUTO_CODE_63AC` | CODE | `0x63AC` | 39 | code-lookup | unknown | — | 0x0C66, 0x0C91 |
| `AUTO_CODE_63D3` | CODE | `0x63D3` | 256 | code-lookup | 256-byte lookup region | — | 0x3198, 0x39BD, 0x46EF, 0x470D |
| `AUTO_CODE_64D3` | CODE | `0x64D3` | 256 | code-lookup | unknown | — | 0x31E0 |
| `AUTO_CODE_65D3` | CODE | `0x65D3` | 32 | code-lookup | unknown | — | 0x21DB |
| `AUTO_CODE_65F3` | CODE | `0x65F3` | 800 | code-lookup | unknown | — | 0x21E5 |
| `AUTO_CODE_6913` | CODE | `0x6913` | 32 | code-lookup | unknown | — | 0xA858 |
| `AUTO_CODE_6933` | CODE | `0x6933` | 288 | code-lookup | unknown | — | 0xA868 |
| `AUTO_CODE_6A53` | CODE | `0x6A53` | 39 | code-lookup | unknown | — | 0x39FB, 0xB200, 0xB219 |
| `AUTO_CODE_6A7A` | CODE | `0x6A7A` | 39 | code-lookup | unknown | — | 0xB212 |
| `AUTO_CODE_6AA1` | CODE | `0x6AA1` | 295 | code-lookup | unknown | — | 0x20B6, 0x2F84, 0x3172, 0xAD66, 0xADC7 |
| `AUTO_CODE_6BC8` | CODE | `0x6BC8` | 768 | code-lookup | unknown | — | 0x0DCD, 0x0DD2 |
| `AUTO_CODE_6EC8` | CODE | `0x6EC8` | 39 | code-lookup | unknown | — | 0x2E9E |
| `AUTO_CODE_6EEF` | CODE | `0x6EEF` | 32 | code-lookup | unknown | — | 0xDE4E |
| `AUTO_CODE_6F0F` | CODE | `0x6F0F` | 39 | code-lookup | unknown | — | 0x3336 |
| `AUTO_CODE_6F36` | CODE | `0x6F36` | 32 | code-lookup | unknown | — | 0x3779 |
| `AUTO_CODE_6F56` | CODE | `0x6F56` | 39 | code-lookup | unknown | — | 0x33A7 |
| `AUTO_CODE_6F7D` | CODE | `0x6F7D` | 32 | code-lookup | unknown | — | 0x338B, 0x35D4 |
| `AUTO_CODE_6F9D` | CODE | `0x6F9D` | 39 | code-lookup | unknown | — | 0x3372, 0x35BB |
| `AUTO_CODE_6FC4` | CODE | `0x6FC4` | 32 | code-lookup | unknown | — | 0x3853 |
| `AUTO_CODE_6FE4` | CODE | `0x6FE4` | 39 | code-lookup | unknown | — | 0xAC8D |
| `AUTO_CODE_700B` | CODE | `0x700B` | 295 | code-lookup | unknown | — | 0xAA01 |
| `AUTO_CODE_7132` | CODE | `0x7132` | 110 | code-lookup | unknown | — | 0x1250, 0x1298 |
| `AUTO_CODE_71A0` | CODE | `0x71A0` | 72 | code-lookup | unknown | — | 0x2FD7, 0x3164 |
| `AUTO_CODE_71E8` | CODE | `0x71E8` | 32 | code-lookup | unknown | — | 0xB547, 0xB609, 0xB6DB |
| `AUTO_CODE_7208` | CODE | `0x7208` | 256 | code-lookup | 256-byte raw-throttle lookup | — | 0x0C55, 0x0FAA, 0x125B, 0x12A3, 0x1309, 0x2483, 0x2511, 0x305C, 0x31EC, 0x328A, 0x3B86, 0xAC16, 0xDE83, 0xDECA, 0xE036, 0xE049, 0xE16F, 0xE2B4, 0xE352 |
| `AUTO_CODE_756D` | CODE | `0x756D` | 39 | code-lookup | unknown | — | 0x35A5 |
| `AUTO_CODE_7594` | CODE | `0x7594` | 14 | code-lookup | unknown | — | 0xB919 |
| `AUTO_CODE_75A2` | CODE | `0x75A2` | 55 | code-lookup | unknown | — | 0xAC37 |
| `AUTO_CODE_75D9` | CODE | `0x75D9` | 534 | code-lookup | unknown | — | 0xACA2 |
| `AUTO_CODE_77EF` | CODE | `0x77EF` | 32 | code-lookup | unknown | — | 0xB7AA |
| `AUTO_CODE_780F` | CODE | `0x780F` | 32 | code-lookup | unknown | — | 0xA948 |
| `AUTO_CODE_782F` | CODE | `0x782F` | 39 | code-lookup | unknown | — | 0x3AF2 |
| `AUTO_CODE_7856` | CODE | `0x7856` | 289 | code-lookup | unknown | — | 0x0BDC |
| `AUTO_CODE_7977` | CODE | `0x7977` | 256 | code-lookup | unknown | — | 0xE5CA |
| `AUTO_CODE_7A77` | CODE | `0x7A77` | 16 | code-lookup | unknown | — | 0x1264, 0x12AC, 0x1312, 0x3065 |
| `AUTO_CODE_7A87` | CODE | `0x7A87` | 32 | code-lookup | unknown | — | 0xE60D |
| `AUTO_CODE_7AA7` | CODE | `0x7AA7` | 32 | code-lookup | unknown | — | 0x218C |
| `AUTO_CODE_7AC7` | CODE | `0x7AC7` | 256 | code-lookup | unknown | — | 0x24EA |
| `AUTO_CODE_7BC7` | CODE | `0x7BC7` | 272 | code-lookup | unknown | — | 0x3201, 0x3206 |
| `AUTO_CODE_7CD7` | CODE | `0x7CD7` | 544 | code-lookup | unknown | — | 0x14C0 |
| `AUTO_CODE_7EF7` | CODE | `0x7EF7` | 16 | code-lookup | unknown | — | 0x27E1 |
| `AUTO_CODE_7F07` | CODE | `0x7F07` | 32 | code-lookup | unknown | — | 0x3265 |
| `AUTO_CODE_7F27` | CODE | `0x7F27` | 32 | code-lookup | unknown | — | 0x326F |
| `AUTO_CODE_7F47` | CODE | `0x7F47` | 87 | code-lookup | unknown | — | 0x3279 |
| `AUTO_CODE_7F9E` | CODE | `0x7F9E` | 32 | code-lookup | unknown | — | 0xE615 |
| `AUTO_CODE_7FBE` | CODE | `0x7FBE` | 32 | code-lookup | unknown | — | 0xE61C |
| `AUTO_CODE_7FDE` | CODE | `0x7FDE` | 949 | code-lookup | unknown | — | 0xE70C |
| `AUTO_CODE_8393` | CODE | `0x8393` | 295 | code-lookup | unknown | — | 0x10D8 |
| `AUTO_CODE_84BA` | CODE | `0x84BA` | 78 | code-lookup | unknown | — | 0x2EC0 |
| `AUTO_CODE_8508` | CODE | `0x8508` | 39 | code-lookup | 39-byte factor vector | — | 0xE51F |
| `AUTO_CODE_862F` | CODE | `0x862F` | 32 | code-lookup | unknown | — | 0xB828 |
| `AUTO_CODE_864F` | CODE | `0x864F` | 71 | code-lookup | unknown | — | 0xB82F |
| `AUTO_CODE_8696` | CODE | `0x8696` | 256 | code-lookup | unknown | — | 0xA724, 0xA75A |
| `AUTO_CODE_8796` | CODE | `0x8796` | 39 | code-lookup | unknown | — | 0x3694 |
| `AUTO_CODE_87BD` | CODE | `0x87BD` | 39 | code-lookup | unknown | — | 0xA6AE |
| `AUTO_CODE_87E4` | CODE | `0x87E4` | 39 | code-lookup | unknown | — | 0x205A, 0xAEC2, 0xB1D4 |
| `AUTO_CODE_880B` | CODE | `0x880B` | не установлен | code-lookup | unknown | — | 0xA70B |
| `AUTO_CODE_890B` | CODE | `0x890B` | не установлен | code-lookup | unknown | 0xA6F0→0xA70B | 0xA70B |
| `AUTO_CODE_8A0C` | CODE | `0x8A0C` | 6 | code-lookup | unknown | — | 0xAC51 |
| `AUTO_CODE_8A12` | CODE | `0x8A12` | 16 | code-lookup | unknown | — | 0xA90C |
| `AUTO_CODE_8A22` | CODE | `0x8A22` | 16 | code-lookup | unknown | — | 0xA8E5 |
| `AUTO_CODE_8A32` | CODE | `0x8A32` | 39 | code-lookup | unknown | — | 0x3B29 |
| `AUTO_CODE_8A59` | CODE | `0x8A59` | 64 | code-lookup | unknown | — | 0x12C0, 0x1326 |
| `AUTO_CODE_8A99` | CODE | `0x8A99` | 39 | code-lookup | unknown | — | 0x1244, 0x3124, 0x3341 |
| `AUTO_CODE_8AC0` | CODE | `0x8AC0` | не установлен | code-lookup | unknown | 0x334D→0x3358 | 0x3640, 0x3358 |
| `AUTO_CODE_8AE0` | CODE | `0x8AE0` | не установлен | code-lookup | unknown | — | 0x3358, 0x35E2, 0x3614 |
| `AUTO_CODE_8C00` | CODE | `0x8C00` | 78 | code-lookup | unknown | — | 0x126F |
| `AUTO_CODE_8C4E` | CODE | `0x8C4E` | 295 | code-lookup | unknown | — | 0x3055 |
| `AUTO_CODE_8D75` | CODE | `0x8D75` | 437 | code-lookup | unknown | — | 0xE703 |
| `AUTO_CODE_8F2A` | CODE | `0x8F2A` | 32 | code-lookup | unknown | — | 0x3229 |
| `AUTO_CODE_8F4A` | CODE | `0x8F4A` | 39 | code-lookup | unknown | — | 0x0DFE |
| `AUTO_CODE_8F71` | CODE | `0x8F71` | 39 | code-lookup | unknown | — | 0x2050 |
| `AUTO_CODE_8F98` | CODE | `0x8F98` | 39 | code-lookup | unknown | — | 0x0C73 |
| `AUTO_CODE_8FBF` | CODE | `0x8FBF` | 39 | code-lookup | unknown | — | 0x2FFB |
| `AUTO_CODE_8FE6` | CODE | `0x8FE6` | 78 | code-lookup | unknown | — | 0x0E05 |
| `AUTO_CODE_9034` | CODE | `0x9034` | 32 | code-lookup | unknown | — | 0x2241 |
| `AUTO_CODE_9054` | CODE | `0x9054` | 32 | code-lookup | unknown | — | 0x368C |
| `AUTO_CODE_9074` | CODE | `0x9074` | 32 | code-lookup | unknown | — | 0x36C3 |
| `AUTO_CODE_9094` | CODE | `0x9094` | 1536 | code-lookup | unknown | — | 0x354C |
| `AUTO_CODE_9694` | CODE | `0x9694` | 103 | code-lookup | unknown | — | 0x284C |
| `AUTO_CODE_96FB` | CODE | `0x96FB` | 428 | code-lookup | unknown | — | 0x0913 |
| `AUTO_CODE_98A7` | CODE | `0x98A7` | 1056 | code-lookup | unknown | — | 0x2A24 |
| `AUTO_CODE_9CC7` | CODE | `0x9CC7` | 39 | code-lookup | unknown | — | 0x24A4 |
| `AUTO_CODE_9CEE` | CODE | `0x9CEE` | 39 | code-lookup | unknown | — | 0x24BC |
| `AUTO_CODE_9D15` | CODE | `0x9D15` | 295 | code-lookup | unknown | — | 0x24D8 |
| `AUTO_CODE_9E3C` | CODE | `0x9E3C` | 494 | code-lookup | unknown | — | 0xB981 |
| `AUTO_CODE_A02A` | CODE | `0xA02A` | 647 | code-lookup | unknown | — | 0xAAE6 |
| `AUTO_CODE_A2B1` | CODE | `0xA2B1` | 103 | code-lookup | unknown | — | 0x2E5C |
| `AUTO_CODE_A318` | CODE | `0xA318` | 64 | code-lookup | unknown | — | 0x3A65 |
| `AUTO_CODE_A358` | CODE | `0xA358` | 512 | code-lookup | unknown | — | 0x0898 |
| `AUTO_CODE_A558` | CODE | `0xA558` | 8 | code-lookup | unknown | — | 0x1607 |
| `AUTO_CODE_A560` | CODE | `0xA560` | 32 | code-lookup | unknown | — | 0xE52A |
| `AUTO_CODE_A580` | CODE | `0xA580` | 32 | code-lookup | 32-byte factor vector | — | 0xE53D |
| `AUTO_CODE_A5A0` | CODE | `0xA5A0` | не установлен | code-lookup | unknown | — | 0x23D4 |
| `AUTO_CODE_A5AB` | CODE | `0xA5AB` | не установлен | code-lookup | unknown | 0x23C2→0x23D4 | 0x23D4 |

## Точечные чтения CODE, не считающиеся таблицами

Точный индекс, заданный через `CLR A` или `MOV A,#constant` и
сохранённый только через классифицированные команды внутри того же
basic block, доказывает чтение одного байта. Это CODE-ресурс, а не
предположение о размере таблицы.

| ID | Адрес | Размер | Читающие инструкции | Функции |
|---|---:|---:|---|---|
| `AUTO_SCALAR_CODE_0000` | `0x0000` | 1 | 0xDF58 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5EF0` | `0x5EF0` | 1 | 0xE584 | MOD00_FNE57B |
| `AUTO_SCALAR_CODE_5EF1` | `0x5EF1` | 1 | 0xE59B | MOD00_FNE57B |
| `AUTO_SCALAR_CODE_5EF2` | `0x5EF2` | 1 | 0xE254 | MOD00_FNE156, MOD00_FNE164 |
| `AUTO_SCALAR_CODE_5EF3` | `0x5EF3` | 1 | 0xE258 | MOD00_FNE156, MOD00_FNE164 |
| `AUTO_SCALAR_CODE_5EF4` | `0x5EF4` | 1 | 0xE264 | MOD00_FNE156, MOD00_FNE164 |
| `AUTO_SCALAR_CODE_5EF5` | `0x5EF5` | 1 | 0x4586 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5EF6` | `0x5EF6` | 1 | 0xDFD3 | MOD00_FNDFC9 |
| `AUTO_SCALAR_CODE_5EF7` | `0x5EF7` | 1 | 0xDFDC | MOD00_FNDFC9 |
| `AUTO_SCALAR_CODE_5EF8` | `0x5EF8` | 1 | 0xDFFD | MOD00_FNDFC9 |
| `AUTO_SCALAR_CODE_5EF9` | `0x5EF9` | 1 | 0x3F26 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F00` | `0x5F00` | 1 | 0x0779, 0x0843, 0x169A, 0x1917, 0x20D4, 0x21B3, 0x2A17, 0x2A2D, 0x3762, 0x3C00, 0x3E02, 0x403F, 0x43CD, 0x4758, 0xB3C3, 0xB3FC, 0xE7F1 | MOD00_FN061D, MOD00_FN08F1, MOD00_FN4735, MOD00_FNB2CB, MOD00_FNDF24, MOD00_FNE7C5 |
| `AUTO_SCALAR_CODE_5F01` | `0x5F01` | 1 | 0x257C, 0x3965, 0x3A96, 0x3B6C, 0x3B8E, 0x43A0, 0xA7D5, 0xAB7A, 0xDE5C, 0xDEA2, 0xE7D8 | MOD00_FN4882, MOD00_FNA5B6, MOD00_FNAAC9, MOD00_FNDE58, MOD00_FNDE9E, MOD00_FNDF24, MOD00_FNE7C5 |
| `AUTO_SCALAR_CODE_5F02` | `0x5F02` | 1 | 0x0AFE, 0x0F9D, 0x21A5, 0x2519, 0xE0C4, 0xE2A9, 0xE35C, 0xE38D, 0xE7E8 | MOD00_FN08F1, MOD00_FNDF24, MOD00_FNE02F, MOD00_FNE2A5, MOD00_FNE7C5 |
| `AUTO_SCALAR_CODE_5F03` | `0x5F03` | 1 | 0x15BE, 0x2A38, 0x302A, 0x4036, 0x476D, 0xDDD3, 0xDF7D, 0xE828 | MOD00_FN08F1, MOD00_FN4735, MOD00_FNDDC2, MOD00_FNDF24, MOD00_FNE815 |
| `AUTO_SCALAR_CODE_5F07` | `0x5F07` | 1 | 0xE2EB | MOD00_FNE2A5 |
| `AUTO_SCALAR_CODE_5F08` | `0x5F08` | 1 | 0xE415 | MOD00_FNE2A5 |
| `AUTO_SCALAR_CODE_5F09` | `0x5F09` | 1 | 0xE415 | MOD00_FNE2A5 |
| `AUTO_SCALAR_CODE_5F16` | `0x5F16` | 1 | 0x13A8 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F1D` | `0x5F1D` | 1 | 0xE4C7 | MOD00_FNE49B |
| `AUTO_SCALAR_CODE_5F1E` | `0x5F1E` | 1 | 0xE4CB | MOD00_FNE49B |
| `AUTO_SCALAR_CODE_5F1F` | `0x5F1F` | 1 | 0xE4E1, 0xE562 | MOD00_FNE49B |
| `AUTO_SCALAR_CODE_5F20` | `0x5F20` | 1 | 0xE509 | MOD00_FNE49B |
| `AUTO_SCALAR_CODE_5F21` | `0x5F21` | 1 | 0xE50D | MOD00_FNE49B |
| `AUTO_SCALAR_CODE_5F22` | `0x5F22` | 1 | 0xE562 | MOD00_FNE49B |
| `AUTO_SCALAR_CODE_5F24` | `0x5F24` | 1 | 0x152D, 0x179A, 0x308F | MOD00_FN08F1, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F25` | `0x5F25` | 1 | 0x1532, 0x179F, 0x3094 | MOD00_FN08F1, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F30` | `0x5F30` | 1 | 0xE7C9 | MOD00_FNE7C5 |
| `AUTO_SCALAR_CODE_5F50` | `0x5F50` | 1 | 0x1B0C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F51` | `0x5F51` | 1 | 0x1B39 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F52` | `0x5F52` | 1 | 0x0A14 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F53` | `0x5F53` | 1 | 0x1B15 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F54` | `0x5F54` | 1 | 0x1B1E | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F55` | `0x5F55` | 1 | 0x4848 | MOD00_FN4825 |
| `AUTO_SCALAR_CODE_5F56` | `0x5F56` | 1 | 0x483E | MOD00_FN4825 |
| `AUTO_SCALAR_CODE_5F57` | `0x5F57` | 1 | 0x356B | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F58` | `0x5F58` | 1 | 0x2D1A | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F59` | `0x5F59` | 1 | 0x4127 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F5A` | `0x5F5A` | 1 | 0x411E | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F5B` | `0x5F5B` | 1 | 0x4114 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F5C` | `0x5F5C` | 1 | 0x410B | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F5D` | `0x5F5D` | 1 | 0x4075 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F5E` | `0x5F5E` | 1 | 0x407E | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F5F` | `0x5F5F` | 1 | 0x40FE | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F60` | `0x5F60` | 1 | 0x4061 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F61` | `0x5F61` | 1 | 0x408C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F62` | `0x5F62` | 1 | 0xAD15 | MOD00_FNAD09 |
| `AUTO_SCALAR_CODE_5F63` | `0x5F63` | 1 | 0x4286 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F64` | `0x5F64` | 1 | 0xB746 | MOD00_FNB6F4 |
| `AUTO_SCALAR_CODE_5F65` | `0x5F65` | 1 | 0xB74C | MOD00_FNB6F4 |
| `AUTO_SCALAR_CODE_5F66` | `0x5F66` | 1 | 0xB754 | MOD00_FNB6F4 |
| `AUTO_SCALAR_CODE_5F67` | `0x5F67` | 1 | 0xB75A | MOD00_FNB6F4 |
| `AUTO_SCALAR_CODE_5F68` | `0x5F68` | 1 | 0x0D47 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F69` | `0x5F69` | 1 | 0xA8A9 | MOD00_FNA817 |
| `AUTO_SCALAR_CODE_5F6A` | `0x5F6A` | 1 | 0x4940, 0xA790 | MOD00_FN4882, MOD00_FNA5B6 |
| `AUTO_SCALAR_CODE_5F6B` | `0x5F6B` | 1 | 0x36B7 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F6C` | `0x5F6C` | 1 | 0x1131 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F6E` | `0x5F6E` | 1 | 0x25FA, 0x260F | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F6F` | `0x5F6F` | 1 | 0x09E6 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F70` | `0x5F70` | 1 | 0x3AAE | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F71` | `0x5F71` | 1 | 0x0BA1, 0x0C00, 0x1D0A | MOD00_FN08F1, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F72` | `0x5F72` | 1 | 0x0C0B | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F73` | `0x5F73` | 1 | 0x1013 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F74` | `0x5F74` | 1 | 0x0FF2 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F75` | `0x5F75` | 1 | 0x102F | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F76` | `0x5F76` | 1 | 0x1064, 0x114D | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F77` | `0x5F77` | 1 | 0x37C4 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F78` | `0x5F78` | 1 | 0xB714 | MOD00_FNB6F4 |
| `AUTO_SCALAR_CODE_5F79` | `0x5F79` | 1 | 0xB71A, 0xB728 | MOD00_FNB6F4 |
| `AUTO_SCALAR_CODE_5F7A` | `0x5F7A` | 1 | 0xB722 | MOD00_FNB6F4 |
| `AUTO_SCALAR_CODE_5F7C` | `0x5F7C` | 1 | 0x09AC | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F7D` | `0x5F7D` | 1 | 0x3413 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F7E` | `0x5F7E` | 1 | 0x3405 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F7F` | `0x5F7F` | 1 | 0x3424 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F80` | `0x5F80` | 1 | 0x342B | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F81` | `0x5F81` | 1 | 0x2BAB | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F82` | `0x5F82` | 1 | 0x2BB4 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F83` | `0x5F83` | 1 | 0x2BD8 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F84` | `0x5F84` | 1 | 0xB7FA | MOD00_FNB7ED |
| `AUTO_SCALAR_CODE_5F85` | `0x5F85` | 1 | 0xB822 | MOD00_FNB7ED |
| `AUTO_SCALAR_CODE_5F86` | `0x5F86` | 1 | 0x1D1C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F87` | `0x5F87` | 1 | 0x3467 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F88` | `0x5F88` | 1 | 0x2D07 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F89` | `0x5F89` | 1 | 0x3447, 0x400C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F8A` | `0x5F8A` | 1 | 0x3457 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F8B` | `0x5F8B` | 1 | 0x3CD1 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F8C` | `0x5F8C` | 1 | 0x135D | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5F8D` | `0x5F8D` | 1 | 0xA93D | MOD00_FNA817 |
| `AUTO_SCALAR_CODE_5F8E` | `0x5F8E` | 1 | 0x3A75 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F8F` | `0x5F8F` | 1 | 0x3A85 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F90` | `0x5F90` | 1 | 0x2AEF, 0x2B40 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F91` | `0x5F91` | 1 | 0x2C18 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F92` | `0x5F92` | 1 | 0x2B83 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F93` | `0x5F93` | 1 | 0x34D5 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F96` | `0x5F96` | 1 | 0x2C38, 0x4920, 0xA786 | MOD00_FN4882, MOD00_FNA5B6, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F97` | `0x5F97` | 1 | 0x48B1 | MOD00_FN4882 |
| `AUTO_SCALAR_CODE_5F98` | `0x5F98` | 1 | 0x48CF | MOD00_FN4882 |
| `AUTO_SCALAR_CODE_5F99` | `0x5F99` | 1 | 0xB47D | MOD00_FNB2CB |
| `AUTO_SCALAR_CODE_5F9A` | `0x5F9A` | 1 | 0x499C | MOD00_FN4882 |
| `AUTO_SCALAR_CODE_5F9B` | `0x5F9B` | 1 | 0x4916, 0x49AF | MOD00_FN4882 |
| `AUTO_SCALAR_CODE_5F9C` | `0x5F9C` | 1 | 0x1BA8, 0x1BC7 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F9D` | `0x5F9D` | 1 | 0x1BEF | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F9E` | `0x5F9E` | 1 | 0x1C03, 0x1C2D | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5F9F` | `0x5F9F` | 1 | 0x1BDB | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FA0` | `0x5FA0` | 1 | 0x418B | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FA1` | `0x5FA1` | 1 | 0x2B06 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FA2` | `0x5FA2` | 1 | 0x2B57 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FA3` | `0x5FA3` | 1 | 0xAA9E | MOD00_FNA817 |
| `AUTO_SCALAR_CODE_5FA4` | `0x5FA4` | 1 | 0x3C4F | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FA5` | `0x5FA5` | 1 | 0x397E, 0x492A | MOD00_FN4882, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FA6` | `0x5FA6` | 1 | 0x2045 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FA7` | `0x5FA7` | 1 | 0x29FA | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FA8` | `0x5FA8` | 1 | 0x15AC | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5FA9` | `0x5FA9` | 1 | 0x15B1 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5FAA` | `0x5FAA` | 1 | 0x0E22 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5FAB` | `0x5FAB` | 1 | 0x2250 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FAD` | `0x5FAD` | 1 | 0x41BA, 0x441B | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FAF` | `0x5FAF` | 1 | 0x2657, 0x2677 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FB0` | `0x5FB0` | 1 | 0x4431 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FB1` | `0x5FB1` | 1 | 0x4447 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FB2` | `0x5FB2` | 1 | 0x445D | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FB3` | `0x5FB3` | 1 | 0x44FF | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FB4` | `0x5FB4` | 1 | 0x44F9 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FB5` | `0x5FB5` | 1 | 0x27BB | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FB6` | `0x5FB6` | 1 | 0x27A6 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FB7` | `0x5FB7` | 1 | 0xB2A7 | MOD00_FNB284 |
| `AUTO_SCALAR_CODE_5FB8` | `0x5FB8` | 1 | 0xB3E1, 0xB40C, 0xB427 | MOD00_FNB2CB |
| `AUTO_SCALAR_CODE_5FB9` | `0x5FB9` | 1 | 0xB453 | MOD00_FNB2CB |
| `AUTO_SCALAR_CODE_5FBA` | `0x5FBA` | 1 | 0x401F | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FBB` | `0x5FBB` | 1 | 0x4028 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FD8` | `0x5FD8` | 1 | 0x18B9 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5FD9` | `0x5FD9` | 1 | 0x18BF | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_5FE1` | `0x5FE1` | 1 | 0x456A | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FE2` | `0x5FE2` | 1 | 0xAA89 | MOD00_FNA817 |
| `AUTO_SCALAR_CODE_5FE3` | `0x5FE3` | 1 | 0x4141 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FE4` | `0x5FE4` | 1 | 0x40D0 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FE5` | `0x5FE5` | 1 | 0x40BD | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FE7` | `0x5FE7` | 1 | 0x2A97 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FE8` | `0x5FE8` | 1 | 0x2AA1 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FEE` | `0x5FEE` | 1 | 0xB288 | MOD00_FNB284 |
| `AUTO_SCALAR_CODE_5FEF` | `0x5FEF` | 1 | 0xA69E | MOD00_FNA5B6 |
| `AUTO_SCALAR_CODE_5FF0` | `0x5FF0` | 1 | 0xA697 | MOD00_FNA5B6 |
| `AUTO_SCALAR_CODE_5FF1` | `0x5FF1` | 1 | 0x25C5 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FF2` | `0x5FF2` | 1 | 0x2974, 0x298F | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FF3` | `0x5FF3` | 1 | 0xB89E, 0xB8FF | MOD00_FNB862 |
| `AUTO_SCALAR_CODE_5FF4` | `0x5FF4` | 1 | 0xB92D | MOD00_FNB862 |
| `AUTO_SCALAR_CODE_5FF6` | `0x5FF6` | 1 | 0x36E4 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FF8` | `0x5FF8` | 1 | 0x1CF8 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FF9` | `0x5FF9` | 1 | 0x1D01 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_5FFD` | `0x5FFD` | 1 | 0xB8E3 | MOD00_FNB862 |
| `AUTO_SCALAR_CODE_5FFE` | `0x5FFE` | 1 | 0xB891 | MOD00_FNB862 |
| `AUTO_SCALAR_CODE_5FFF` | `0x5FFF` | 1 | 0xDF00 | MOD00_FNDEFC |
| `AUTO_SCALAR_CODE_6050` | `0x6050` | 1 | 0x37D4 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6051` | `0x6051` | 1 | 0xE7D1 | MOD00_FNE7C5 |
| `AUTO_SCALAR_CODE_6052` | `0x6052` | 1 | 0xE7E1 | MOD00_FNE7C5 |
| `AUTO_SCALAR_CODE_6054` | `0x6054` | 1 | 0x10A3 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6058` | `0x6058` | 1 | 0x12E2 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6059` | `0x6059` | 1 | 0x12CD | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_605A` | `0x605A` | 1 | 0x3132, 0x4169 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_605C` | `0x605C` | 1 | 0x210C, 0x2F40 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_605D` | `0x605D` | 1 | 0x3E31 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_605E` | `0x605E` | 1 | 0x3D85 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_605F` | `0x605F` | 1 | 0x3D76 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6060` | `0x6060` | 1 | 0x3D7C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6061` | `0x6061` | 1 | 0x1CEF, 0x2F65 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6062` | `0x6062` | 1 | 0x0B69 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6063` | `0x6063` | 1 | 0x0C34 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6064` | `0x6064` | 1 | 0x0D86, 0x11CA | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6065` | `0x6065` | 1 | 0x0D8C, 0x11D0 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6066` | `0x6066` | 1 | 0x0D98, 0x11DC | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6067` | `0x6067` | 1 | 0x1E4A, 0x2929, 0x2CB3 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6068` | `0x6068` | 1 | 0x1F89, 0x2C7C, 0xDE30 | MOD00_FNDDF4, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6069` | `0x6069` | 1 | 0x28ED | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_606A` | `0x606A` | 1 | 0x1F91, 0x2C84, 0xDE3C | MOD00_FNDDF4, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_606B` | `0x606B` | 1 | 0x2940, 0x2C57, 0xDE06 | MOD00_FNDDF4, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_606C` | `0x606C` | 1 | 0x294D, 0x2C64, 0xDE13 | MOD00_FNDDF4, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_606D` | `0x606D` | 1 | 0x2C95 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_606E` | `0x606E` | 1 | 0x2EFE | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_606F` | `0x606F` | 1 | 0x22CA | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6070` | `0x6070` | 1 | 0x2F6E | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6071` | `0x6071` | 1 | 0x2F77 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6072` | `0x6072` | 1 | 0x0D13 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6073` | `0x6073` | 1 | 0x0D0D | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6074` | `0x6074` | 1 | 0x0C1C | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_6075` | `0x6075` | 1 | 0x2151 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6076` | `0x6076` | 1 | 0x49EA | MOD00_FN49DC |
| `AUTO_SCALAR_CODE_6077` | `0x6077` | 1 | 0xB17B | MOD00_FNB16A |
| `AUTO_SCALAR_CODE_6078` | `0x6078` | 1 | 0xB189 | MOD00_FNB16A |
| `AUTO_SCALAR_CODE_6079` | `0x6079` | 1 | 0xB222 | MOD00_FNB1CF |
| `AUTO_SCALAR_CODE_607A` | `0x607A` | 1 | 0xB1B8, 0xB1EA | MOD00_FNB1A4, MOD00_FNB1CF |
| `AUTO_SCALAR_CODE_607B` | `0x607B` | 1 | 0x37FA, 0x386A, 0x3890 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_607D` | `0x607D` | 1 | 0x39F7, 0xB1FC | MOD00_FNB1CF, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_607E` | `0x607E` | 1 | 0x3CC5, 0x3D4D | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_607F` | `0x607F` | 1 | 0x3D37 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6080` | `0x6080` | 1 | 0x3C70 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6082` | `0x6082` | 1 | 0x45D8, 0xAA5F, 0xAC40, 0xAC99, 0xAD01 | MOD00_FNA817, MOD00_FNAC11, MOD00_FNAC7E, MOD00_FNACCE, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6084` | `0x6084` | 1 | 0xAA36, 0xACD2 | MOD00_FNA817, MOD00_FNACCE |
| `AUTO_SCALAR_CODE_6085` | `0x6085` | 1 | 0xACD8 | MOD00_FNACCE |
| `AUTO_SCALAR_CODE_6086` | `0x6086` | 1 | 0x3564 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6087` | `0x6087` | 1 | 0x357E | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6088` | `0x6088` | 1 | 0x221E | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_608A` | `0x608A` | 1 | 0x37B6, 0xABBB | MOD00_FNAAC9, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_608D` | `0x608D` | 1 | 0x1D13 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_608E` | `0x608E` | 1 | 0x383A | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_608F` | `0x608F` | 1 | 0x3747 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_6090` | `0x6090` | 1 | 0x4683 | MOD00_FN4666 |
| `AUTO_SCALAR_CODE_6091` | `0x6091` | 1 | 0x46A2 | MOD00_FN4666 |
| `AUTO_SCALAR_CODE_6092` | `0x6092` | 1 | 0x46B1 | MOD00_FN4666 |
| `AUTO_SCALAR_CODE_6093` | `0x6093` | 1 | 0xE7A4 | MOD00_FNE778 |
| `AUTO_SCALAR_CODE_6094` | `0x6094` | 1 | 0xE7A4 | MOD00_FNE778 |
| `AUTO_SCALAR_CODE_6095` | `0x6095` | 1 | 0xE77C | MOD00_FNE778 |
| `AUTO_SCALAR_CODE_6096` | `0x6096` | 1 | 0xE7B3 | MOD00_FNE778 |
| `AUTO_SCALAR_CODE_6097` | `0x6097` | 1 | 0xE7B9 | MOD00_FNE778 |
| `AUTO_SCALAR_CODE_6098` | `0x6098` | 1 | 0xE1CB | MOD00_FNE156, MOD00_FNE164 |
| `AUTO_SCALAR_CODE_6099` | `0x6099` | 1 | 0xE1CF | MOD00_FNE156, MOD00_FNE164 |
| `AUTO_SCALAR_CODE_609A` | `0x609A` | 1 | 0xE1BB | MOD00_FNE156, MOD00_FNE164 |
| `AUTO_SCALAR_CODE_609B` | `0x609B` | 1 | 0xE1BF | MOD00_FNE156, MOD00_FNE164 |
| `AUTO_SCALAR_CODE_609C` | `0x609C` | 1 | 0x1F11, 0x27F9 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_609D` | `0x609D` | 1 | 0x1B03 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_609E` | `0x609E` | 1 | 0x2AAA | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_609F` | `0x609F` | 1 | 0x2AB4 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60A0` | `0x60A0` | 1 | 0x398C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60A1` | `0x60A1` | 1 | 0x399C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60A2` | `0x60A2` | 1 | 0x39A5 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60A3` | `0x60A3` | 1 | 0x3970 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60A4` | `0x60A4` | 1 | 0x1E5A | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60A5` | `0x60A5` | 1 | 0x23B1 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60A6` | `0x60A6` | 1 | 0xA5F0 | MOD00_FNA5B6 |
| `AUTO_SCALAR_CODE_60A7` | `0x60A7` | 1 | 0x4367 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60A8` | `0x60A8` | 1 | 0xA670 | MOD00_FNA5B6 |
| `AUTO_SCALAR_CODE_60A9` | `0x60A9` | 1 | 0x49C8 | MOD00_FN4882 |
| `AUTO_SCALAR_CODE_60AA` | `0x60AA` | 1 | 0x2D62 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60AB` | `0x60AB` | 1 | 0x49C8 | MOD00_FN4882 |
| `AUTO_SCALAR_CODE_60AC` | `0x60AC` | 1 | 0xB8CC | MOD00_FNB862 |
| `AUTO_SCALAR_CODE_60AD` | `0x60AD` | 1 | 0xE311 | MOD00_FNE2A5 |
| `AUTO_SCALAR_CODE_60AE` | `0x60AE` | 1 | 0xE316 | MOD00_FNE2A5 |
| `AUTO_SCALAR_CODE_60B1` | `0x60B1` | 1 | 0x2760 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60B2` | `0x60B2` | 1 | 0x276D | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60B3` | `0x60B3` | 1 | 0xAA95 | MOD00_FNA817 |
| `AUTO_SCALAR_CODE_60B4` | `0x60B4` | 1 | 0xB53F | MOD00_FNB516, MOD00_FNB63A |
| `AUTO_SCALAR_CODE_60B5` | `0x60B5` | 1 | 0x2750 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60B6` | `0x60B6` | 1 | 0x2877 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60B7` | `0x60B7` | 1 | 0x2884 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60B8` | `0x60B8` | 1 | 0x2867 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60B9` | `0x60B9` | 1 | 0x28AC | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60BA` | `0x60BA` | 1 | 0x1FC1, 0x262A | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60BB` | `0x60BB` | 1 | 0x1FCE, 0x2637 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60BC` | `0x60BC` | 1 | 0x1FE6, 0x26B0 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60BD` | `0x60BD` | 1 | 0x1FF7, 0x26C1 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60BE` | `0x60BE` | 1 | 0x2692 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60BF` | `0x60BF` | 1 | 0x1FDF, 0x26A0 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60C0` | `0x60C0` | 1 | 0x26A9 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60C4` | `0x60C4` | 1 | 0xB8B8 | MOD00_FNB862 |
| `AUTO_SCALAR_CODE_60C7` | `0x60C7` | 1 | 0x3FA3 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60C8` | `0x60C8` | 1 | 0x3FAC | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60C9` | `0x60C9` | 1 | 0x2DAA | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60CA` | `0x60CA` | 1 | 0x25B8, 0x2D8E, 0x2E08, 0x2E3B, 0xAD49, 0xAD7C, 0xAD99 | MOD00_FNAD09, MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60CC` | `0x60CC` | 1 | 0x07C7, 0x07DF | MOD00_FN061D |
| `AUTO_SCALAR_CODE_60CD` | `0x60CD` | 1 | 0x0818 | MOD00_FN061D |
| `AUTO_SCALAR_CODE_60CE` | `0x60CE` | 1 | 0x2075 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60CF` | `0x60CF` | 1 | 0x2075, 0x3943 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60D0` | `0x60D0` | 1 | 0x391C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60D1` | `0x60D1` | 1 | 0x2068, 0x38E6 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60D2` | `0x60D2` | 1 | 0x3B10 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60D3` | `0x60D3` | 1 | 0x0D37 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_60D4` | `0x60D4` | 1 | 0x16AB | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_60D5` | `0x60D5` | 1 | 0x2ACB | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60D6` | `0x60D6` | 1 | 0x2B1C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60D7` | `0x60D7` | 1 | 0x3CE7 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60D8` | `0x60D8` | 1 | 0x36F5 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60D9` | `0x60D9` | 1 | 0x15A0 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_60DA` | `0x60DA` | 1 | 0x419E, 0x43DB | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60DB` | `0x60DB` | 1 | 0x41A5, 0x43EB | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60DC` | `0x60DC` | 1 | 0x41AC, 0x43FB | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60DD` | `0x60DD` | 1 | 0x41B3, 0x440B | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60DE` | `0x60DE` | 1 | 0x1EB3 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60DF` | `0x60DF` | 1 | 0x0C89 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_60E0` | `0x60E0` | 1 | 0x415F | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60E1` | `0x60E1` | 1 | 0xE1FC | MOD00_FNE156, MOD00_FNE164 |
| `AUTO_SCALAR_CODE_60E4` | `0x60E4` | 1 | 0x0D57 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_60E6` | `0x60E6` | 1 | 0x1AFA | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60E7` | `0x60E7` | 1 | 0x1B74 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60E8` | `0x60E8` | 1 | 0x3CF3 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60E9` | `0x60E9` | 1 | 0x33D6, 0x387A | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60EA` | `0x60EA` | 1 | 0x33D6, 0x37E6, 0x38A0 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60EB` | `0x60EB` | 1 | 0xA9CF | MOD00_FNA817 |
| `AUTO_SCALAR_CODE_60ED` | `0x60ED` | 1 | 0x3FCE | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60EE` | `0x60EE` | 1 | 0x3FC1 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60EF` | `0x60EF` | 1 | 0xAB43 | MOD00_FNAAC9 |
| `AUTO_SCALAR_CODE_60F0` | `0x60F0` | 1 | 0x42D2 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60F1` | `0x60F1` | 1 | 0x42DA | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60F2` | `0x60F2` | 1 | 0x42F4 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60F3` | `0x60F3` | 1 | 0x4301 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60F4` | `0x60F4` | 1 | 0x4316 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60F5` | `0x60F5` | 1 | 0xAB54 | MOD00_FNAAC9 |
| `AUTO_SCALAR_CODE_60F6` | `0x60F6` | 1 | 0xAA70 | MOD00_FNA817 |
| `AUTO_SCALAR_CODE_60F7` | `0x60F7` | 1 | 0xA9A7, 0xAA66, 0xAB4A | MOD00_FNA817, MOD00_FNAAC9 |
| `AUTO_SCALAR_CODE_60F8` | `0x60F8` | 1 | 0x3D06 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60F9` | `0x60F9` | 1 | 0x3D30 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_60FE` | `0x60FE` | 1 | 0x16DF | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_60FF` | `0x60FF` | 1 | 0x16E5 | MOD00_FN08F1 |
| `AUTO_SCALAR_CODE_628C` | `0x628C` | 1 | 0xE681 | MOD00_FNE5B9 |
| `AUTO_SCALAR_CODE_628D` | `0x628D` | 1 | 0xE6B1 | MOD00_FNE5B9 |
| `AUTO_SCALAR_CODE_628E` | `0x628E` | 1 | 0xE6BC | MOD00_FNE5B9 |
| `AUTO_SCALAR_CODE_628F` | `0x628F` | 1 | 0xE689 | MOD00_FNE5B9 |
| `AUTO_SCALAR_CODE_6290` | `0x6290` | 1 | 0xE694 | MOD00_FNE5B9 |
| `AUTO_SCALAR_CODE_71C4` | `0x71C4` | 1 | 0x3F33 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_71C5` | `0x71C5` | 1 | 0x3F3C | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_71C6` | `0x71C6` | 1 | 0x3F51 | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_71C7` | `0x71C7` | 1 | 0x3F5E | MOD00_FNDF24 |
| `AUTO_SCALAR_CODE_CA07` | `0xCA07` | 1 | 0xC135 | MOD00_FNC100 |
| `AUTO_SCALAR_CODE_CA08` | `0xCA08` | 1 | 0xC139 | MOD00_FNC100 |
| `AUTO_SCALAR_CODE_F3F8` | `0xF3F8` | 1 | 0xDF91 | MOD00_FNDF24 |

## Ограничения

- The linear DPTR scan is supplemented by a bounded CFG-predecessor search for alternate immediate bases at MOVC joins; this pass stops at calls, DPSEL changes, and computed DPL/DPH writes, and path ambiguity remains explicit. DPSEL and pointer origins are not fully path-sensitive.
- MOVC with PC uses the instruction fallthrough address. A scalar index is recognized only from a constant established and preserved within the same basic block; control-flow joins and unclassified accumulator effects reset the value to unknown.
- MOVX accesses are listed separately and are not promoted to tables without shape evidence.
- Computed control-flow and axis shape are not inferred as facts.
