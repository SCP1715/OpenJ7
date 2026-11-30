# Исходные строки для условных ветвей `MOD00_FN0105`

> Адреса взяты из ASEM listing и соединены с reference-BIN CFG по PC и байтам. Это индекс для исследования, не готовая семантическая спецификация.

Условных точек: 97; дуг перехода: 97; строки ASEM найдены для 97; побайтно совпали 97; несовпадений 0; не сопоставлено 0. Точные физические строки ASM найдены для 90 точек, неоднозначны для 0, не имеют буквального совпадения для 7.
Карта всех инструкций CFG-функции: 708; уникальное source-line соответствие: 583; неоднозначное: 77; буквальное соответствие не найдено: 48.
ASEM source-line index — номер строки в листинге после раскрытия include/macro, не физический номер строки в ASM-файле. Метка рядом с адресом нужна только для навигации и сама по себе не задаёт подсистему или режим.
Десять строк с `jnz ??NNNN` используют локальные метки, созданные ASEM при раскрытии RAM-capture macro. Предшествующая команда `xrl A,#CAPTURE_*_MODE` сохраняется в таблице для привязки ветви к режиму.

## Область `0x0000..0x0FFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0x00E4` / `BB_00E0` | `CJNE R6,#0x39,0x00F7` | `0x00E2` `mov	R3, CCH3` [AB C7] | branch `0x00F7`; next `0x00E7` | 1958 | 1669 | `j7es.asm:407` via `code_E0` | `BE 39 10` / match |
| `0x0113` / `BB_0105` | `JB bit 0x3B,0x00E0` | `0x0110` `mov	DPSEL, #5` [75 92 05] | branch `0x00E0`; next `0x0116` | 2002 | 1705 | `j7es.asm:443` via `IEX6_0` | `20 3B CA` / match |
| `0x011F` / `BB_0116` | `JB bit 0x31,0x0127` | `0x011E` `mov	R1, A` [F9] | branch `0x0127`; next `0x0122` | 2010 | 1713 | `j7es.asm:451` via `IEX6_0` | `20 31 05` / match |
| `0x0129` / `BB_0127` | `CJNE A,#0x04,0x012F` | `0x0127` `mov	A, RAM_5` [E5 05] | branch `0x012F`; next `0x012C` | 2016 | 1719 | `j7es.asm:457` via `code_10E` | `B4 04 03` / match |
| `0x0132` / `BB_012F` | `JNC 0x013C` | `0x0130` `subb	A, #2` [94 02] | branch `0x013C`; next `0x0134` | 2023 | 1726 | `j7es.asm:464` via `code_139` | `50 08` / match |
| `0x0143` / `BB_013C` | `JC 0x0139` | `0x0142` `rlc	A` [33] | branch `0x0139`; next `0x0145` | 2039 | 1742 | `j7es.asm:480` via `code_146` | `40 F4` / match |
| `0x0154` / `BB_0145` | `JNC 0x0166` | `0x0152` `setb	PSW.5` [D2 D5] | branch `0x0166`; next `0x0156` | 2057 | 1752 | `j7es.asm:490` via `code_146` | `50 10` / match |
| `0x0171` / `BB_0166` | `JNC 0x0194` | `0x016F` `mov	RAM_7, A` [F5 07] | branch `0x0194`; next `0x0173` | 2076 | 1771 | `j7es.asm:509` via `code_170` | `50 21` / match |
| `0x0174` / `BB_0173` | `JZ 0x0187` | `0x0173` `mov	A, R5` [ED] | branch `0x0187`; next `0x0176` | 2078 | 1773 | `j7es.asm:511` via `code_170` | `60 11` / match |
| `0x0183` / `BB_0176` | `JNC 0x01CD` | `0x0181` `addc	A, RAM_7` [35 07] | branch `0x01CD`; next `0x0185` | 2087 | 1782 | `j7es.asm:520` via `code_170` | `50 48` / match |
| `0x0190` / `BB_0187` | `JNC 0x01CD` | `0x018E` `addc	A, RAM_7` [35 07] | branch `0x01CD`; next `0x0192` | 2098 | 1793 | `j7es.asm:531` via `code_191` | `50 3B` / match |
| `0x0195` / `BB_0194` | `JZ 0x01A5` | `0x0194` `mov	A, R5` [ED] | branch `0x01A5`; next `0x0197` | 2104 | 1799 | `j7es.asm:537` via `code_19E` | `60 0E` / match |
| `0x01A1` / `BB_0197` | `JC 0x01CD` | `0x019F` `subb	A, RAM_7` [95 07] | branch `0x01CD`; next `0x01A3` | 2111 | 1806 | `j7es.asm:544` via `code_19E` | `40 2A` / match |
| `0x01AF` / `BB_01A5` | `JC 0x01CD` | `0x01AD` `subb	A, RAM_7` [95 07] | branch `0x01CD`; next `0x01B1` | 2131 | 1818 | `j7es.asm:556` via `code_1AF` | `40 1C` / match |
| `0x01B1` / `BB_01B1` | `JB bit 0xD5,0x01B9` | `0x01AF` `jc	code_1D7` [40 1C] | branch `0x01B9`; next `0x01B4` | 2134 | 1821 | `j7es.asm:559` via `code_1BB` | `20 D5 05` / match |
| `0x01BB` / `BB_01B9` | `CJNE A,#0x03,0x01CD` | `0x01B9` `mov	A, RAM_5` [E5 05] | branch `0x01CD`; next `0x01BE` | 2141 | 1828 | `j7es.asm:566` via `code_1C3` | `B4 03 0F` / match |
| `0x01DD` / `BB_01DD` | `JB bit 0x3A,0x0231` | `0x01DA` `ljmp	code_5A2` [02 06 14] | branch `0x0231`; next `0x01E0` | 2165 | 1852 | `j7es.asm:590` via `code_1E7` | `20 3A 51` / match |
| `0x01E0` / `BB_01E0` | `JB bit 0x39,0x0231` | `0x01DD` `jb	RAM_27.2, code_23B` [20 3A 51] | branch `0x0231`; next `0x01E3` | 2166 | 1853 | `j7es.asm:591` via `code_1E7` | `20 39 4E` / match |
| `0x01F1` / `BB_01E8` | `JNC 0x0214` | `0x01EF` `mov	RAM_7, A` [F5 07] | branch `0x0214`; next `0x01F3` | 2187 | 1866 | `j7es.asm:604` via `code_1F2` | `50 21` / match |
| `0x01F4` / `BB_01F3` | `JZ 0x0207` | `0x01F3` `mov	A, R5` [ED] | branch `0x0207`; next `0x01F6` | 2189 | 1868 | `j7es.asm:606` via `code_1F2` | `60 11` / match |
| `0x0203` / `BB_01F6` | `JC 0x0246` | `0x0201` `addc	A, RAM_7` [35 07] | branch `0x0246`; next `0x0205` | 2198 | 1877 | `j7es.asm:615` via `code_1F2` | `40 41` / match |
| `0x0210` / `BB_0207` | `JC 0x0246` | `0x020E` `addc	A, RAM_7` [35 07] | branch `0x0246`; next `0x0212` | 2209 | 1888 | `j7es.asm:626` via `code_211` | `40 34` / match |
| `0x0215` / `BB_0214` | `JZ 0x0225` | `0x0214` `mov	A, R5` [ED] | branch `0x0225`; next `0x0217` | 2215 | 1894 | `j7es.asm:632` via `code_21E` | `60 0E` / match |
| `0x0221` / `BB_0217` | `JNC 0x0246` | `0x021F` `subb	A, RAM_7` [95 07] | branch `0x0246`; next `0x0223` | 2222 | 1901 | `j7es.asm:639` via `code_21E` | `50 23` / match |
| `0x022F` / `BB_0225` | `JNC 0x0246` | `0x022D` `subb	A, RAM_7` [95 07] | branch `0x0246`; next `0x0231` | 2234 | 1913 | `j7es.asm:651` via `code_22F` | `50 15` / match |
| `0x0250` / `BB_0246` | `CJNE R6,#0x38,0x0271` | `0x024E` `clr	RAM_27.2` [C2 3A] | branch `0x0271`; next `0x0253` | 2264 | 1935 | `j7es.asm:673` via `code_250` | `BE 38 1E` / match |
| `0x0271` / `BB_0271` | `JNC 0x028C` | `0x026E` `ljmp	code_2C3` [02 02 B9] | branch `0x028C`; next `0x0273` | 2284 | 1955 | `j7es.asm:693` via `code_27B` | `50 19` / match |
| `0x0278` / `BB_0273` | `CJNE R6,#0x1E,0x0284` | `0x0277` `inc	R6` [0E] | branch `0x0284`; next `0x027B` | 2288 | 1959 | `j7es.asm:697` via `code_27B` | `BE 1E 09` / match |
| `0x0285` / `BB_0284` | `JC 0x0289` | `0x0284` `mov	A, R6` [EE] | branch `0x0289`; next `0x0287` | 2297 | 1968 | `j7es.asm:706` via `code_28E` | `40 02` / match |
| `0x028C` / `BB_028C` | `CJNE R6,#0x3B,0x0231` | `0x028A` `sjmp	code_2C3` [80 2D] | branch `0x0231`; next `0x028F` | 2314 | 1977 | `j7es.asm:715` via `code_296` | `BE 3B A2` / match |
| `0x0293` / `BB_028F` | `JNB bit 0x05,0x02A6` | `0x0291` `mov	R7, #0` [7F 00] | branch `0x02A6`; next `0x0296` | 2330 | 1993 | `j7es.asm:731` via `code_299` | `30 05 10` / match |
| `0x029A` / `BB_0296` | `JC 0x02A1` | `0x0298` `mov	C, ACC.2` [A2 E2] | branch `0x02A1`; next `0x029C` | 2333 | 1996 | `j7es.asm:734` via `code_299` | `40 05` / match |
| `0x029C` / `BB_029C` | `JNB bit 0x30,0x02A4` | `0x029A` `jc	code_2AB` [40 05] | branch `0x02A4`; next `0x029F` | 2334 | 1997 | `j7es.asm:735` via `code_299` | `30 30 05` / match |
| `0x02A1` / `BB_02A1` | `JNB bit 0x30,0x02AB` | `0x029F` `sjmp	code_2B5` [80 0A] | branch `0x02AB`; next `0x02A4` | 2339 | 2002 | `j7es.asm:740` via `code_2AB` | `30 30 07` / match |
| `0x02B5` / `BB_02B1` | `JNZ 0x02B9` | `0x02B3` `mov	RAM_40,	A` [F5 40] | branch `0x02B9`; next `0x02B7` | 2360 | 2023 | `j7es.asm:761` via `code_2BB` | `70 02` / match |
| `0x02BE` / `BB_02B9` | `JZ 0x02C4` | `0x02BC` `anl	A, #0F8h` [54 F8] | branch `0x02C4`; next `0x02C0` | 2367 | 2030 | `j7es.asm:768` via `code_2C3` | `60 04` / match |
| `0x02CB` / `BB_02C4` | `JNZ 0x0346` | `0x02C9` `xch	A, B` [C5 F0] | branch `0x0346`; next `0x02CD` | 2389 | 2044+1 | `—` via `code_2CE` | `70 79` / match |
| `0x02E7` / `BB_02CD` | `JNB bit 0x37,0x0346` | `0x02E6` `mov	@R0, A` [F6] | branch `0x0346`; next `0x02EA` | 2423 | 2077+1 | `—` via `code_2CE` | `30 37 5C` / match |
| `0x02ED` / `BB_02EA` | `CJNE A,0xF0,0x02F0` | `0x02EB` `mov	B, @R0` [86 F0] | branch `0x02F0`; next `0x02F0` | 2427 | 2081+1 | `—` via `code_2CE` | `B5 F0 00` / match |
| `0x02F0` / `BB_02F0` | `JC 0x0346` | `0x02ED` `cjne	A, B, HSP_SM_1` [B5 F0 00] | branch `0x0346`; next `0x02F2` | 2430 | 2084+1 | `j7es_hsp_m.asm:46` via `HSP_SM_1` | `40 54` / match |
| `0x0300` / `BB_02FA` | `DJNZ 0xF0,0x02FA` | `0x02FE` `inc	DPL` [05 82] | branch `0x02FA`; next `0x0303` | 2452 | 2098+1 | `j7es_hsp_m.asm:60` via `HSP_SM_2` | `D5 F0 F7` / match |
| `0x0347` / `BB_0346` | `JBC bit 0x34,0x037D` | `0x0346` `mov	A, R7` [EF] | branch `0x037D`; next `0x034A` | 2509 | 2147 | `—` via `HSP_SM_EXIT` | `10 34 33` / match |
| `0x034A` / `BB_034A` | `CJNE A,0x3C,0x037D` | `0x0347` `jbc	RAM_26.4, code_305` [10 34 33] | branch `0x037D`; next `0x034D` | 2510 | 2148 | `—` via `HSP_SM_EXIT` | `B5 3C 30` / match |
| `0x034D` / `BB_034D` | `JNB bit 0x33,0x0365` | `0x034A` `cjne	A, RAM_3C, code_305` [B5 3C 30] | branch `0x0365`; next `0x0350` | 2511 | 2149 | `—` via `HSP_SM_EXIT` | `30 33 15` / match |
| `0x037D` / `BB_037D` | `JZ 0x0382` | `0x037B` `setb	RAM_26.3` [D2 33] | branch `0x0382`; next `0x037F` | 2543 | 2181 | `j7es.asm:818` via `code_305` | `60 03` / match |
| `0x0382` / `BB_0382` | `JNB bit 0x32,0x0391` | `0x037F` `jmp	code_37B` [02 03 B5] | branch `0x0391`; next `0x0385` | 2546 | 2184 | `j7es.asm:821` via `code_310` | `30 32 0C` / match |
| `0x039E` / `BB_0391` | `JC 0x03AA` | `0x039C` `subb	A, RAM_69` [95 69] | branch `0x03AA`; next `0x03A0` | 2578 | 2208 | `j7es.asm:845` via `code_35E` | `40 0A` / match |
| `0x03AF` / `BB_03AA` | `JC 0x03B4` | `0x03AD` `subb	A, #3` [94 03] | branch `0x03B4`; next `0x03B1` | 2593 | 2223 | `j7es.asm:860` via `code_370` | `40 03` / match |
| `0x03B5` / `BB_03B5` | `CJNE A,0x42,0x03BC` | `0x03B4` `mov	A, R7` [EF] | branch `0x03BC`; next `0x03B8` | 2605 | 2235 | `j7es.asm:872` via `code_37B` | `B5 42 04` / match |
| `0x03BC` / `BB_03BC` | `CJNE A,#0x08,0x042B` | `0x03BA` `mov	@R0, RAM_40` [A6 40] | branch `0x042B`; next `0x03BF` | 2615 | 2245 | `j7es.asm:882` via `code_382` | `B4 08 6C` / match |
| `0x03DC` / `BB_03BF` | `JNB bit 0xE0,0x0406` | `0x03DA` `mov	A, RAM_43` [E5 43] | branch `0x0406`; next `0x03DF` | 2642 | 2264 | `j7es.asm:901` via `code_382` | `30 E0 27` / match |
| `0x03E0` / `BB_03DF` | `JNB bit 0x3E,0x03EC` | `0x03DF` `mov	A, @R0` [E6] | branch `0x03EC`; next `0x03E3` | 2644 | 2266 | `j7es.asm:903` via `code_382` | `30 3E 09` / match |
| `0x03E5` / `BB_03E3` | `CJNE A,#0x3C,0x03E8` | `0x03E3` `add	A, LAUNCH_UOZ_OFFSET` [25 59] | branch `0x03E8`; next `0x03E8` | 2646 | 2268 | `j7es.asm:905` via `code_382` | `B4 3C 00` / match |
| `0x03E8` / `BB_03E8` | `JC 0x03EC` | `0x03E5` `cjne	A, #3Ch, code_3A7` [B4 3C 00] | branch `0x03EC`; next `0x03EA` | 2649 | 2271 | `j7es.asm:908` via `code_3A7` | `40 02` / match |
| `0x03F3` / `BB_03EC` | `JNB bit 0x3E,0x03FF` | `0x03F2` `mov	A, @R0` [E6] | branch `0x03FF`; next `0x03F6` | 2659 | 2281 | `j7es.asm:918` via `code_3AB` | `30 3E 09` / match |
| `0x03F8` / `BB_03F6` | `CJNE A,#0x3C,0x03FB` | `0x03F6` `add	A, LAUNCH_UOZ_OFFSET` [25 59] | branch `0x03FB`; next `0x03FB` | 2661 | 2283 | `j7es.asm:920` via `code_3AB` | `B4 3C 00` / match |
| `0x03FB` / `BB_03FB` | `JC 0x03FF` | `0x03F8` `cjne	A, #3Ch, code_3BA` [B4 3C 00] | branch `0x03FF`; next `0x03FD` | 2664 | 2286 | `j7es.asm:923` via `code_3BA` | `40 02` / match |
| `0x0407` / `BB_0406` | `JNB bit 0x3E,0x0413` | `0x0406` `mov	A, @R0` [E6] | branch `0x0413`; next `0x040A` | 2677 | 2299 | `j7es.asm:936` via `code_3C5` | `30 3E 09` / match |
| `0x040C` / `BB_040A` | `CJNE A,#0x3C,0x040F` | `0x040A` `add	A, LAUNCH_UOZ_OFFSET` [25 59] | branch `0x040F`; next `0x040F` | 2679 | 2301 | `j7es.asm:938` via `code_3C5` | `B4 3C 00` / match |
| `0x040F` / `BB_040F` | `JC 0x0413` | `0x040C` `cjne	A, #3Ch, code_3CE` [B4 3C 00] | branch `0x0413`; next `0x0411` | 2682 | 2304 | `j7es.asm:941` via `code_3CE` | `40 02` / match |
| `0x041A` / `BB_0413` | `JNB bit 0x3E,0x0426` | `0x0419` `mov	A, @R0` [E6] | branch `0x0426`; next `0x041D` | 2700 | 2314 | `j7es.asm:951` via `code_3D2` | `30 3E 09` / match |
| `0x041F` / `BB_041D` | `CJNE A,#0x3C,0x0422` | `0x041D` `add	A, LAUNCH_UOZ_OFFSET` [25 59] | branch `0x0422`; next `0x0422` | 2702 | 2316 | `j7es.asm:953` via `code_3D2` | `B4 3C 00` / match |
| `0x0422` / `BB_0422` | `JC 0x0426` | `0x041F` `cjne	A, #3Ch, code_3E1` [B4 3C 00] | branch `0x0426`; next `0x0424` | 2705 | 2319 | `j7es.asm:956` via `code_3E1` | `40 02` / match |
| `0x042C` / `BB_042B` | `JB bit 0x47,0x0449` | `0x042B` `mov	A, R7` [EF] | branch `0x0449`; next `0x042F` | 2722 | 2336 | `j7es.asm:973` via `code_3EA` | `20 47 1A` / match |
| `0x042F` / `BB_042F` | `CJNE A,0x4C,0x043C` | `0x042C` `jb	RAM_28.7, code_400` [20 47 1A] | branch `0x043C`; next `0x0432` | 2724 | 2338 | `j7es.asm:975` via `code_3EA` | `B5 4C 0A` / match |
| `0x043C` / `BB_043C` | `CJNE A,0x72,0x046E` | `0x043B` `mov	A, R7` [EF] | branch `0x046E`; next `0x043F` | 2735 | 2349 | `j7es.asm:986` via `code_3FA` | `B5 72 2F` / match |
| `0x0449` / `BB_0449` | `CJNE A,0x4C,0x044E` | `0x0447` `sjmp	code_409` [80 25] | branch `0x044E`; next `0x044C` | 2747 | 2361 | `j7es.asm:998` via `code_400` | `B5 4C 02` / match |
| `0x044E` / `BB_044E` | `CJNE A,0x72,0x0453` | `0x044C` `setb	P1.5` [D2 95] | branch `0x0453`; next `0x0451` | 2752 | 2366 | `j7es.asm:1003` via `code_402` | `B5 72 02` / match |
| `0x0453` / `BB_0453` | `CJNE A,#0x06,0x046E` | `0x0451` `clr	P1.5` [C2 95] | branch `0x046E`; next `0x0456` | 2767 | 2373+1 | `—` via `code_407` | `B4 06 18` / match |
| `0x045E` / `BB_045E` | `JB bit 0xDC,0x045E` | `0x045B` `mov	ADDATL, #0` [75 DA 00] | branch `0x045E`; next `0x0461` | 2774 | 2380+1 | `j7es_hip9011_m.asm:11` via `loop_rck` | `20 DC FD` / match |
| `0x0465` / `BB_0461` | `JNC 0x0468` | `0x0463` `subb	A, BASE_KNOCK` [95 4D] | branch `0x0468`; next `0x0467` | 2778 | 2384+1 | `j7es_hip9011_m.asm:15` via `loop_rck` | `50 01` / match |
| `0x046E` / `BB_046E` | `CJNE A,#0x0B,0x0473` | `0x046D` `mov	A, R7` [EF] | branch `0x0473`; next `0x0471` | 2796 | 2402 | `j7es.asm:1015` via `code_409` | `B4 0B 02` / match |
| `0x0473` / `BB_0473` | `CJNE A,#0x01,0x0478` | `0x0471` `clr	P5.0` [C2 F8] | branch `0x0478`; next `0x0476` | 2800 | 2406 | `j7es.asm:1019` via `code_40D` | `B4 01 02` / match |
| `0x0479` / `BB_0478` | `CJNE A,0x10,0x0499` | `0x0478` `mov	A, R6` [EE] | branch `0x0499`; next `0x047C` | 2815 | 2421 | `j7es.asm:1034` via `code_412` | `B5 10 1D` / match |
| `0x0485` / `BB_047C` | `JZ 0x049B` | `0x0484` `rlc	A` [33] | branch `0x049B`; next `0x0487` | 2831 | 2429 | `j7es.asm:1042` via `code_412` | `60 14` / match |
| `0x04A6` / `BB_04A1` | `JB bit 0x0D,0x04D5` | `0x04A5` `addc	A, R1` [39] | branch `0x04D5`; next `0x04A9` | 2861 | 2459 | `j7es.asm:1072` via `code_439` | `20 0D 2C` / match |
| `0x04AB` / `BB_04A9` | `CJNE @R1,#0x03,0x04C0` | `0x04A9` `mov	R1, #90h` [79 90] | branch `0x04C0`; next `0x04AE` | 2863 | 2461 | `j7es.asm:1074` via `code_439` | `B7 03 12` / match |
| `0x04BA` / `BB_04AE` | `JZ 0x04F7` | `0x04B8` `mov	A, RAM_68` [E5 68] | branch `0x04F7`; next `0x04BC` | 2869 | 2467 | `j7es.asm:1080` via `code_439` | `60 3B` / match |
| `0x04C0` / `BB_04C0` | `CJNE @R1,#0x01,0x04F7` | `0x04BE` `sjmp	code_48B` [80 37] | branch `0x04F7`; next `0x04C3` | 2875 | 2473 | `j7es.asm:1086` via `code_45C` | `B7 01 34` / match |
| `0x04CF` / `BB_04C3` | `JZ 0x04F7` | `0x04CD` `mov	A, RAM_68` [E5 68] | branch `0x04F7`; next `0x04D1` | 2889 | 2479 | `j7es.asm:1092` via `code_45C` | `60 26` / match |
| `0x04E4` / `BB_04D5` | `JZ 0x04E8` | `0x04E1` `orl		CMEN, #10h` [43 F6 10] | branch `0x04E8`; next `0x04E6` | 2902 | 2492 | `j7es.asm:1105` via `code_473` | `60 02` / match |
| `0x04F3` / `BB_04E8` | `JZ 0x04F7` | `0x04F0` `orl		CMEN, #80h` [43 F6 80] | branch `0x04F7`; next `0x04F5` | 2910 | 2500 | `j7es.asm:1113` via `code_474` | `60 02` / match |
| `0x0500` / `BB_0500` | `CJNE A,0x12,0x0547` | `0x04FF` `mov	A, R6` [EE] | branch `0x0547`; next `0x0503` | 2924 | 2514 | `j7es.asm:1127` via `code_494` | `B5 12 44` / match |
| `0x0503` / `BB_0503` | `JB bit 0x52,0x0547` | `0x0500` `cjne	A, RAM_12, code_4DB` [B5 12 44] | branch `0x0547`; next `0x0506` | 2925 | 2515 | `j7es.asm:1128` via `code_494` | `20 52 41` / match |
| `0x050F` / `BB_0506` | `JZ 0x0523` | `0x050E` `rlc	A` [33] | branch `0x0523`; next `0x0511` | 2933 | 2523 | `j7es.asm:1136` via `code_494` | `60 12` / match |
| `0x0547` / `BB_0547` | `CJNE A,0x14,0x0567` | `0x0546` `mov	A, R6` [EE] | branch `0x0567`; next `0x054A` | 2982 | 2564 | `j7es.asm:1177` via `code_4DB` | `B5 14 1D` / match |
| `0x0553` / `BB_054A` | `JZ 0x0569` | `0x0552` `rlc	A` [33] | branch `0x0569`; next `0x0555` | 2990 | 2572 | `j7es.asm:1185` via `code_4DB` | `60 14` / match |
| `0x0574` / `BB_056F` | `JB bit 0x0D,0x05A3` | `0x0573` `addc	A, R1` [39] | branch `0x05A3`; next `0x0577` | 3028 | 2602 | `j7es.asm:1215` via `code_501` | `20 0D 2C` / match |
| `0x0579` / `BB_0577` | `CJNE @R1,#0x00,0x058E` | `0x0577` `mov	R1, #90h` [79 90] | branch `0x058E`; next `0x057C` | 3030 | 2604 | `j7es.asm:1217` via `code_501` | `B7 00 12` / match |
| `0x0588` / `BB_057C` | `JZ 0x05C5` | `0x0586` `mov	A, RAM_68` [E5 68] | branch `0x05C5`; next `0x058A` | 3036 | 2610 | `j7es.asm:1223` via `code_501` | `60 3B` / match |
| `0x058E` / `BB_058E` | `CJNE @R1,#0x02,0x05C5` | `0x058C` `sjmp	code_553` [80 37] | branch `0x05C5`; next `0x0591` | 3042 | 2616 | `j7es.asm:1229` via `code_524` | `B7 02 34` / match |
| `0x059D` / `BB_0591` | `JZ 0x05C5` | `0x059B` `mov	A, RAM_68` [E5 68] | branch `0x05C5`; next `0x059F` | 3048 | 2622 | `j7es.asm:1235` via `code_524` | `60 26` / match |
| `0x05B2` / `BB_05A3` | `JZ 0x05B6` | `0x05AF` `orl     CMEN, #40h` [43 F6 40] | branch `0x05B6`; next `0x05B4` | 3060 | 2634 | `j7es.asm:1247` via `code_53B` | `60 02` / match |
| `0x05C1` / `BB_05B6` | `JZ 0x05C5` | `0x05BE` `orl     CMEN, #20h` [43 F6 20] | branch `0x05C5`; next `0x05C3` | 3068 | 2642 | `j7es.asm:1255` via `code_53C` | `60 02` / match |
| `0x05CE` / `BB_05CE` | `CJNE A,0x16,0x0614` | `0x05CD` `mov	A, R6` [EE] | branch `0x0614`; next `0x05D1` | 3087 | 2653 | `j7es.asm:1266` via `code_55C` | `B5 16 43` / match |
| `0x05D1` / `BB_05D1` | `JB bit 0x52,0x0614` | `0x05CE` `cjne	A, RAM_16, code_5A2` [B5 16 43] | branch `0x0614`; next `0x05D4` | 3088 | 2654 | `j7es.asm:1267` via `code_55C` | `20 52 40` / match |
| `0x05DD` / `BB_05D4` | `JZ 0x05F1` | `0x05DC` `rlc	A` [33] | branch `0x05F1`; next `0x05DF` | 3096 | 2662 | `j7es.asm:1275` via `code_55C` | `60 12` / match |
