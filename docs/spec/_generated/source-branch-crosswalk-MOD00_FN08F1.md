# Исходные строки для условных ветвей `MOD00_FN08F1`

> Адреса взяты из ASEM listing и соединены с reference-BIN CFG по PC и байтам. Это индекс для исследования, не готовая семантическая спецификация.

Условных точек: 163; дуг перехода: 163; строки ASEM найдены для 163; побайтно совпали 163; несовпадений 0; не сопоставлено 0. Точные физические строки ASM найдены для 157 точек, неоднозначны для 4, не имеют буквального совпадения для 2.
ASEM source-line index — номер строки в листинге после раскрытия include/macro, не физический номер строки в ASM-файле. Метка рядом с адресом нужна только для навигации и сама по себе не задаёт подсистему или режим.
Десять строк с `jnz ??NNNN` используют локальные метки, созданные ASEM при раскрытии RAM-capture macro. Предшествующая команда `xrl A,#CAPTURE_*_MODE` сохраняется в таблице для привязки ветви к режиму.

## Область `0x0000..0x0FFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0x0903` / `BB_08F1` | `JB bit 0x42,0x0909` | `0x0900` `mov	PSW, #8` [75 D0 08] | branch `0x0909`; next `0x0906` | 3745 | 3231 | `j7es.asm:1844` via `IE0_0` | `20 42 03` / match |
| `0x090B` / `BB_0909` | `JNB bit 0x47,0x0923` | `0x0909` `clr	RAM_28.2` [C2 42] | branch `0x0923`; next `0x090E` | 3753 | 3239 | `j7es.asm:1852` via `code_8FB` | `30 47 15` / match |
| `0x097F` / `BB_097F` | `JC 0x098C` | `0x097C` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x098C`; next `0x0981` | 3864 | 3333 | `j7es.asm:1940` via `code_910` | `40 0B` / match |
| `0x09DF` / `BB_09D5` | `JNB bit 0xE4,0x09F8` | `0x09DE` `movx	A, @DPTR` [E0] | branch `0x09F8`; next `0x09E2` | 3950 | 3411 | `j7es.asm:2018` via `code_96F` | `30 E4 16` / match |
| `0x09E7` / `BB_09E2` | `CJNE A,0x49,0x09EA` | `0x09E6` `movc	A, @A+DPTR` [93] | branch `0x09EA`; next `0x09EA` | 3956 | 3416 | `j7es.asm:2023` via `code_96F` | `B5 49 00` / match |
| `0x09EA` / `BB_09EA` | `JNC 0x09F5` | `0x09E7` `cjne	A, TWAT, code_9C0` [B5 49 00] | branch `0x09F5`; next `0x09EC` | 3959 | 3419 | `j7es.asm:2026` via `code_9C0` | `50 09` / match |
| `0x09F0` / `BB_09EC` | `CJNE A,#0xFF,0x09F3` | `0x09EF` `movx	A, @DPTR` [E0] | branch `0x09F3`; next `0x09F3` | 3962 | 3422 | `j7es.asm:2029` via `code_9C0` | `B4 FF 00` / match |
| `0x09F3` / `BB_09F3` | `JC 0x09FB` | `0x09F0` `cjne	A, #0FFh, code_9C9` [B4 FF 00] | branch `0x09FB`; next `0x09F5` | 3965 | 3425 | `j7es.asm:2032` via `code_9C9` | `40 06` / match |
| `0x0A36` / `BB_0A2D` | `JNB bit 0x47,0x0A3C` | `0x0A35` `movx	@DPTR, A` [F0] | branch `0x0A3C`; next `0x0A39` | 4029 | 3481 | `j7es.asm:2088` via `code_9D1` | `30 47 03` / match |
| `0x0A51` / `BB_0A50` | `JZ 0x0A59` | `0x0A50` `mov	A, R1` [E9] | branch `0x0A59`; next `0x0A53` | 4061 | 3505 | `j7es.asm:2112` via `code_A12` | `60 06` / match |
| `0x0A92` / `BB_0A92` | `JC 0x0AB2` | `0x0A8F` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x0AB2`; next `0x0A94` | 4118 | 3554 | `ambiguous` via `code_A34` | `40 1E` / match |
| `0x0AA0` / `BB_0AA0` | `JNC 0x0ABB` | `0x0A9D` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x0ABB`; next `0x0AA2` | 4128 | 3564 | `j7es.asm:2171` via `code_A34` | `50 19` / match |
| `0x0AAE` / `BB_0AAE` | `JC 0x0AB2` | `0x0AAB` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x0AB2`; next `0x0AB0` | 4138 | 3574 | `ambiguous` via `code_A34` | `40 02` / match |
| `0x0AE8` / `BB_0AE8` | `JBC bit 0x40,0x0AEE` | `0x0AE5` `lcall	HIP9011_SPI_SEND_CMD_2` [12 47 CE] | branch `0x0AEE`; next `0x0AEB` | 4207 | 3635 | `j7es.asm:2224` via `code_1651` | `10 40 03` / match |
| `0x0AEE` / `BB_0AEE` | `JNB bit 0x08,0x0B17` | `0x0AEB` `ljmp	code_2471` [02 18 D2] | branch `0x0B17`; next `0x0AF1` | 4212 | 3640 | `j7es.asm:2229` via `code_1657` | `30 08 26` / match |
| `0x0AF5` / `BB_0AF1` | `JC 0x0AFA` | `0x0AF3` `orl	C, RAM_24.5` [72 25] | branch `0x0AFA`; next `0x0AF7` | 4217 | 3645 | `j7es.asm:2234` via `code_1657` | `40 03` / match |
| `0x0AFF` / `BB_0AFA` | `JNB bit 0xE1,0x0B0E` | `0x0AFE` `movc	A, @A+DPTR` [93] | branch `0x0B0E`; next `0x0B02` | 4233 | 3653 | `j7es.asm:2242` via `code_1666` | `30 E1 0C` / match |
| `0x0B02` / `BB_0B02` | `JNB bit 0xE2,0x0B08` | `0x0AFF` `jnb	ACC.1, dad_gbc` [30 E1 0C] | branch `0x0B08`; next `0x0B05` | 4234 | 3654 | `j7es.asm:2243` via `code_1666` | `30 E2 03` / match |
| `0x0B19` / `BB_0B17` | `JNZ 0x0B1E` | `0x0B17` `mov	A, RAM_33` [E5 33] | branch `0x0B1E`; next `0x0B1B` | 4249 | 3669 | `j7es.asm:2258` via `code_1737` | `70 03` / match |
| `0x0B2F` / `BB_0B1E` | `JNC 0x0B37` | `0x0B2D` `mov	RAM_35,	A` [F5 35] | branch `0x0B37`; next `0x0B31` | 4263 | 3683 | `j7es.asm:2272` via `code_173E` | `50 06` / match |
| `0x0B4F` / `BB_0B37` | `JB bit 0x4C,0x0B7F` | `0x0B4D` `mov	A, MD5` [E5 EE] | branch `0x0B7F`; next `0x0B52` | 4280 | 3700 | `j7es.asm:2289` via `code_1757` | `20 4C 2D` / match |
| `0x0B5A` / `BB_0B52` | `JNC 0x0B5E` | `0x0B58` `subb	A, #3` [94 03] | branch `0x0B5E`; next `0x0B5C` | 4287 | 3707 | `j7es.asm:2296` via `code_1757` | `50 02` / match |
| `0x0B60` / `BB_0B5E` | `JNZ 0x0B8F` | `0x0B5F` `mov	A, R1` [E9] | branch `0x0B8F`; next `0x0B62` | 4302 | 3714 | `j7es.asm:2303` via `code_177E` | `70 2D` / match |
| `0x0B62` / `BB_0B62` | `JB bit 0x53,0x0B8F` | `0x0B60` `jnz	code_17AF` [70 2D] | branch `0x0B8F`; next `0x0B65` | 4303 | 3715 | `j7es.asm:2304` via `code_177E` | `20 53 2A` / match |
| `0x0B72` / `BB_0B65` | `JNC 0x0B8F` | `0x0B70` `subb	A, B` [95 F0] | branch `0x0B8F`; next `0x0B74` | 4312 | 3724 | `j7es.asm:2313` via `code_177E` | `50 1B` / match |
| `0x0B9A` / `BB_0B9A` | `JNB bit 0x45,0x0BB2` | `0x0B99` `movx	@DPTR, A` [F0] | branch `0x0BB2`; next `0x0B9D` | 4342 | 3754 | `j7es.asm:2343` via `code_17BA` | `30 45 15` / match |
| `0x0BB6` / `BB_0BB2` | `JC 0x0B9D` | `0x0BB4` `orl	C, RAM_24.5` [72 25] | branch `0x0B9D`; next `0x0BB8` | 4369 | 3773 | `j7es.asm:2362` via `code_17D2` | `40 E5` / match |
| `0x0BBB` / `BB_0BBB` | `JB bit 0x2E,0x0BE9` | `0x0BB8` `lcall	code_E8CF` [12 DD F4] | branch `0x0BE9`; next `0x0BBE` | 4371 | 3775 | `j7es.asm:2364` via `code_17D2` | `20 2E 2B` / match |
| `0x0BBE` / `BB_0BBE` | `JNB bit 0x6D,0x0BE9` | `0x0BBB` `jb	RAM_25.6, code_1809` [20 2E 2B] | branch `0x0BE9`; next `0x0BC1` | 4372 | 3776 | `j7es.asm:2365` via `code_17D2` | `30 6D 28` / match |
| `0x0BC5` / `BB_0BC1` | `JNB bit 0xE0,0x0BE9` | `0x0BC4` `movx	A, @DPTR` [E0] | branch `0x0BE9`; next `0x0BC8` | 4375 | 3779 | `j7es.asm:2368` via `code_17D2` | `30 E0 21` / match |
| `0x0BCD` / `BB_0BC8` | `CJNE A,#0x07,0x0BD0` | `0x0BCC` `inc	A` [04] | branch `0x0BD0`; next `0x0BD0` | 4379 | 3783 | `j7es.asm:2372` via `code_17D2` | `B4 07 00` / match |
| `0x0BD0` / `BB_0BD0` | `JC 0x0BD4` | `0x0BCD` `cjne	A, #7, code_17F0` [B4 07 00] | branch `0x0BD4`; next `0x0BD2` | 4382 | 3786 | `j7es.asm:2375` via `code_17F0` | `40 02` / match |
| `0x0BF7` / `BB_0BF7` | `CJNE A,#0x02,0x0BFA` | `0x0BF4` `lcall	ABS_ACC` [12 AF CD] | branch `0x0BFA`; next `0x0BFA` | 4409 | 3812 | `j7es.asm:2401` via `code_1809` | `B4 02 00` / match |
| `0x0BFA` / `BB_0BFA` | `JC 0x0C07` | `0x0BF7` `cjne	A, #2, code_181A` [B4 02 00] | branch `0x0C07`; next `0x0BFC` | 4412 | 3815 | `j7es.asm:2404` via `code_181A` | `40 0B` / match |
| `0x0C13` / `BB_0C07` | `CJNE A,0xF0,0x0C16` | `0x0C12` `inc	A` [04] | branch `0x0C16`; next `0x0C16` | 4437 | 3832 | `j7es.asm:2421` via `code_1827` | `B5 F0 00` / match |
| `0x0C16` / `BB_0C16` | `JC 0x0C23` | `0x0C13` `cjne	A, B, code_1836` [B5 F0 00] | branch `0x0C23`; next `0x0C18` | 4440 | 3835 | `j7es.asm:2424` via `code_1836` | `40 0B` / match |
| `0x0C38` / `BB_0C27` | `JZ 0x0C42` | `0x0C37` `mov	A, R1` [E9] | branch `0x0C42`; next `0x0C3A` | 4465 | 3860 | `j7es.asm:2449` via `code_1847` | `60 08` / match |
| `0x0C48` / `BB_0C44` | `JNC 0x0CA5` | `0x0C46` `orl	C, RAM_24.6` [72 26] | branch `0x0CA5`; next `0x0C4A` | 4479 | 3874 | `j7es.asm:2463` via `code_1864` | `50 5B` / match |
| `0x0C4E` / `BB_0C4A` | `JC 0x0C85` | `0x0C4C` `orl	C, RAM_24.5` [72 25] | branch `0x0C85`; next `0x0C50` | 4490 | 3877 | `j7es.asm:2466` via `code_1864` | `40 35` / match |
| `0x0C6B` / `BB_0C5F` | `JNB bit 0x59,0x0C7F` | `0x0C69` `mov	R1, B` [A9 F0] | branch `0x0C7F`; next `0x0C6E` | 4508 | 3892 | `j7es.asm:2481` via `code_1864` | `30 59 11` / match |
| `0x0CA8` / `BB_0CA5` | `JZ 0x0CAE` | `0x0CA6` `anl	A, #0FEh` [54 FE] | branch `0x0CAE`; next `0x0CAA` | 4556 | 3930 | `j7es.asm:2519` via `code_18C5` | `60 04` / match |
| `0x0D21` / `BB_0D18` | `JB bit 0x4B,0x0D27` | `0x0D20` `movx	@DPTR, A` [F0] | branch `0x0D27`; next `0x0D24` | 4639 | 4005 | `j7es.asm:2594` via `code_18D2` | `20 4B 03` / match |
| `0x0D3E` / `BB_0D33` | `CJNE A,0xF0,0x0D41` | `0x0D3D` `movx	A, @DPTR` [E0] | branch `0x0D41`; next `0x0D41` | 4657 | 4023 | `j7es.asm:2612` via `code_1959` | `B5 F0 00` / match |
| `0x0D41` / `BB_0D41` | `JNC 0x0D4A` | `0x0D3E` `cjne	A, B, code_1973` [B5 F0 00] | branch `0x0D4A`; next `0x0D43` | 4660 | 4026 | `j7es.asm:2615` via `code_1973` | `50 07` / match |
| `0x0D4A` / `BB_0D4A` | `JB bit 0x59,0x0D53` | `0x0D48` `sjmp	code_198A` [80 0E] | branch `0x0D53`; next `0x0D4D` | 4668 | 4034 | `j7es.asm:2623` via `code_197C` | `20 59 06` / match |
| `0x0D92` / `BB_0D91` | `JC 0x0DAC` | `0x0D91` `clr	A` [E4] | branch `0x0DAC`; next `0x0D94` | 4730 | 4088 | `j7es.asm:2677` via `code_19BF` | `40 18` / match |
| `0x0DA2` / `BB_0DA1` | `JNZ 0x0DAA` | `0x0DA1` `mov	A, R1` [E9] | branch `0x0DAA`; next `0x0DA4` | 4746 | 4096 | `j7es.asm:2685` via `code_19BF` | `70 06` / match |
| `0x0DA5` / `BB_0DA4` | `CJNE A,#0xF0,0x0DA8` | `0x0DA4` `mov	A, R0` [E8] | branch `0x0DA8`; next `0x0DA8` | 4748 | 4098 | `j7es.asm:2687` via `code_19BF` | `B4 F0 00` / match |
| `0x0DA8` / `BB_0DA8` | `JC 0x0DAC` | `0x0DA5` `cjne	A, #0F0h, code_19EE` [B4 F0 00] | branch `0x0DAC`; next `0x0DAA` | 4751 | 4101 | `j7es.asm:2690` via `code_19EE` | `40 02` / match |
| `0x0DD8` / `BB_0DB6` | `JZ 0x0DF9` | `0x0DD7` `movx	A, @DPTR` [E0] | branch `0x0DF9`; next `0x0DDA` | 4786 | 4135 | `j7es.asm:2724` via `code_19F2` | `60 1F` / match |
| `0x0E15` / `BB_0DF9` | `JZ 0x0E18` | `0x0E14` `inc	A` [04] | branch `0x0E18`; next `0x0E17` | 4837 | 4176 | `j7es.asm:2765` via `code_1A3F` | `60 01` / match |
| `0x0E23` / `BB_0E18` | `CJNE A,0xF0,0x0E26` | `0x0E22` `movc	A, @A+DPTR` [93] | branch `0x0E26`; next `0x0E26` | 4847 | 4186 | `j7es.asm:2775` via `code_1A5E` | `B5 F0 00` / match |
| `0x0E26` / `BB_0E26` | `JC 0x0E33` | `0x0E23` `cjne	A, B, code_1A6C` [B5 F0 00] | branch `0x0E33`; next `0x0E28` | 4850 | 4189 | `j7es.asm:2778` via `code_1A6C` | `40 0B` / match |
| `0x0E2E` / `BB_0E28` | `JNC 0x0E51` | `0x0E2C` `mov	C, RAM_2C.0` [A2 60] | branch `0x0E51`; next `0x0E30` | 4854 | 4193 | `j7es.asm:2782` via `code_1A6C` | `50 21` / match |
| `0x0E41` / `BB_0E3F` | `JNZ 0x0E4A` | `0x0E40` `orl	A, R1` [49] | branch `0x0E4A`; next `0x0E43` | 4876 | 4207 | `j7es.asm:2796` via `code_1A79` | `70 07` / match |
| `0x0E45` / `BB_0E43` | `JNC 0x0E51` | `0x0E43` `mov	C, RAM_2C.0` [A2 60] | branch `0x0E51`; next `0x0E47` | 4878 | 4209 | `j7es.asm:2798` via `code_1A79` | `50 0A` / match |
| `0x0E4C` / `BB_0E4A` | `JNC 0x0E51` | `0x0E4A` `mov	RAM_2C.0, C` [92 60] | branch `0x0E51`; next `0x0E4E` | 4884 | 4215 | `j7es.asm:2804` via `code_1A90` | `50 03` / match |
| `0x0E6C` / `BB_0E51` | `JNB bit 0x38,0x0E73` | `0x0E6B` `movx	@DPTR, A` [F0] | branch `0x0E73`; next `0x0E6F` | 4907 | 4238 | `j7es.asm:2827` via `code_1A97` | `30 38 04` / match |
| `0x0E85` / `BB_0E75` | `JNB bit 0x38,0x0EA9` | `0x0E84` `mov	R1, A` [F9] | branch `0x0EA9`; next `0x0E88` | 4926 | 4257 | `j7es.asm:2846` via `code_1ABB` | `30 38 21` / match |
| `0x0E9A` / `BB_0E9A` | `JNC 0x0E9E` | `0x0E97` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x0E9E`; next `0x0E9C` | 4944 | 4267 | `j7es.asm:2856` via `code_1ABB` | `50 02` / match |
| `0x0EA3` / `BB_0EA1` | `JNZ 0x0EA7` | `0x0EA2` `orl	A, R1` [49] | branch `0x0EA7`; next `0x0EA5` | 4951 | 4274 | `j7es.asm:2863` via `code_1AE4` | `70 02` / match |
| `0x0EB8` / `BB_0EB8` | `JNC 0x0EBE` | `0x0EB5` `lcall	ADD_R0R1_R2R3` [12 AF 9D] | branch `0x0EBE`; next `0x0EBA` | 4967 | 4290 | `j7es.asm:2879` via `code_1AEF` | `50 04` / match |
| `0x0EC7` / `BB_0EBE` | `JNB bit 0x38,0x0ECF` | `0x0EC6` `movx	@DPTR, A` [F0] | branch `0x0ECF`; next `0x0ECA` | 4979 | 4302 | `j7es.asm:2891` via `code_1B04` | `30 38 05` / match |
| `0x0EF2` / `BB_0ED7` | `JNB bit 0x38,0x0EF9` | `0x0EF1` `movx	@DPTR, A` [F0] | branch `0x0EF9`; next `0x0EF5` | 5017 | 4332 | `j7es.asm:2921` via `code_1B1A` | `30 38 04` / match |
| `0x0F0B` / `BB_0EFB` | `JNB bit 0x38,0x0F2B` | `0x0F0A` `mov	R1, A` [F9] | branch `0x0F2B`; next `0x0F0E` | 5036 | 4351 | `j7es.asm:2940` via `code_1B41` | `30 38 1D` / match |
| `0x0F20` / `BB_0F20` | `JNC 0x0F26` | `0x0F1D` `lcall	ADD_R0R1_R2R3` [12 AF 9D] | branch `0x0F26`; next `0x0F22` | 5046 | 4361 | `j7es.asm:2950` via `code_1B41` | `50 04` / match |
| `0x0F3A` / `BB_0F3A` | `JNC 0x0F3E` | `0x0F37` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x0F3E`; next `0x0F3C` | 5072 | 4379 | `j7es.asm:2968` via `code_1B71` | `50 02` / match |
| `0x0F47` / `BB_0F3E` | `JNB bit 0x38,0x0F4E` | `0x0F46` `movx	@DPTR, A` [F0] | branch `0x0F4E`; next `0x0F4A` | 5082 | 4389 | `j7es.asm:2978` via `code_1B84` | `30 38 04` / match |
| `0x0F50` / `BB_0F50` | `JNB bit 0x38,0x0F64` | `0x0F4E` `mov	B, R4` [8C F0] | branch `0x0F64`; next `0x0F53` | 5091 | 4398 | `j7es.asm:2987` via `code_1B96` | `30 38 11` / match |
| `0x0F7B` / `BB_0F70` | `JZ 0x0F87` | `0x0F7A` `orl	A, R1` [49] | branch `0x0F87`; next `0x0F7D` | 5129 | 4428 | `j7es.asm:3017` via `code_1BB6` | `60 0A` / match |
| `0x0F90` / `BB_0F90` | `JB bit 0x45,0x0F96` | `0x0F8F` `movx	@DPTR, A` [F0] | branch `0x0F96`; next `0x0F93` | 5148 | 4447 | `j7es.asm:3036` via `code_1BD6` | `20 45 03` / match |
| `0x0F93` / `BB_0F93` | `JNB bit 0x53,0x0F99` | `0x0F90` `jb	RAM_28.5, code_1BDC` [20 45 03] | branch `0x0F99`; next `0x0F96` | 5149 | 4448 | `j7es.asm:3037` via `code_1BD6` | `30 53 03` / match |
| `0x0F9E` / `BB_0F99` | `JB bit 0xE5,0x0FC6` | `0x0F9D` `movc	A, @A+DPTR` [93] | branch `0x0FC6`; next `0x0FA1` | 5159 | 4458 | `j7es.asm:3047` via `code_1BDF` | `20 E5 25` / match |
| `0x0FB4` / `BB_0FA1` | `JNZ 0x0FBE` | `0x0FB2` `xrl	A, #CAPTURE_GBC_MODE` [64 03] | branch `0x0FBE`; next `0x0FB6` | 5178 | 4475+2 | `—` via `code_1BDF` | `70 08` / match |
| `0x0FE1` / `BB_0FD3` | `JC 0x0FE6` | `0x0FDF` `subb	A, B` [95 F0] | branch `0x0FE6`; next `0x0FE3` | 5217 | 4506 | `j7es.asm:3081` via `code_1C04` | `40 03` / match |
| `0x0FE6` / `BB_0FE6` | `JB bit 0x45,0x1022` | `0x0FE3` `ljmp	code_1CB9` [02 10 9A] | branch `0x1022`; next `0x0FE9` | 5222 | 4511 | `j7es.asm:3086` via `code_1C05` | `20 45 39` / match |
| `0x0FF3` / `BB_0FE9` | `CJNE A,0xF0,0x0FF6` | `0x0FF2` `movc	A, @A+DPTR` [93] | branch `0x0FF6`; next `0x0FF6` | 5229 | 4518 | `j7es.asm:3093` via `code_1C05` | `B5 F0 00` / match |
| `0x0FF6` / `BB_0FF6` | `JNC 0x101D` | `0x0FF3` `cjne	A, B, code_1C15` [B5 F0 00] | branch `0x101D`; next `0x0FF8` | 5232 | 4521 | `j7es.asm:3096` via `code_1C15` | `50 25` / match |
## Область `0x1000..0x1FFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0x1009` / `BB_0FF8` | `JZ 0x1022` | `0x1007` `subb	A, B` [95 F0] | branch `0x1022`; next `0x100B` | 5242 | 4531 | `j7es.asm:3106` via `code_1C15` | `60 17` / match |
| `0x100B` / `BB_100B` | `JC 0x1022` | `0x1009` `jz	code_1C41` [60 17] | branch `0x1022`; next `0x100D` | 5243 | 4532 | `j7es.asm:3107` via `code_1C15` | `40 15` / match |
| `0x104A` / `BB_104A` | `JC 0x1057` | `0x1047` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x1057`; next `0x104C` | 5296 | 4577 | `j7es.asm:3152` via `code_1C54` | `40 0B` / match |
| `0x109A` / `BB_109A` | `JB bit 0x45,0x10E7` | `0x1097` `ljmp	code_1D96` [02 11 65] | branch `0x10E7`; next `0x109D` | 5360 | 4633 | `j7es.asm:3208` via `code_1CB9` | `20 45 4A` / match |
| `0x10A4` / `BB_109D` | `CJNE A,0xF0,0x10A7` | `0x10A3` `movc	A, @A+DPTR` [93] | branch `0x10A7`; next `0x10A7` | 5365 | 4638 | `j7es.asm:3213` via `code_1CB9` | `B5 F0 00` / match |
| `0x10A7` / `BB_10A7` | `JNC 0x10E2` | `0x10A4` `cjne	A, B, code_1CC6` [B5 F0 00] | branch `0x10E2`; next `0x10A9` | 5368 | 4641 | `j7es.asm:3216` via `code_1CC6` | `50 39` / match |
| `0x10B8` / `BB_10A9` | `JZ 0x10E7` | `0x10B6` `subb	A, B` [95 F0] | branch `0x10E7`; next `0x10BA` | 5385 | 4650 | `j7es.asm:3225` via `code_1CC6` | `60 2D` / match |
| `0x10BA` / `BB_10BA` | `JC 0x10E7` | `0x10B8` `jz	code_1CF5` [60 2D] | branch `0x10E7`; next `0x10BC` | 5386 | 4651 | `j7es.asm:3226` via `code_1CC6` | `40 2B` / match |
| `0x10C8` / `BB_10BC` | `JNZ 0x10D3` | `0x10C6` `xrl	A, #CAPTURE_EXTR_GBC_MODE` [64 06] | branch `0x10D3`; next `0x10CA` | 5399 | 4663+2 | `—` via `code_1CC6` | `70 09` / match |
| `0x10EB` / `BB_10E7` | `JB bit 0xE0,0x1140` | `0x10EA` `movx	A, @DPTR` [E0] | branch `0x1140`; next `0x10EE` | 5427 | 4691 | `j7es.asm:3250` via `code_1CF5` | `20 E0 52` / match |
| `0x1117` / `BB_1117` | `JC 0x1124` | `0x1114` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x1124`; next `0x1119` | 5463 | 4719 | `j7es.asm:3278` via `code_1D10` | `40 0B` / match |
| `0x1165` / `BB_1165` | `JNB bit 0x08,0x1197` | `0x1164` `movx	@DPTR, A` [F0] | branch `0x1197`; next `0x1168` | 5530 | 4778 | `j7es.asm:3337` via `code_1D96` | `30 08 2F` / match |
| `0x11D6` / `BB_11D5` | `JC 0x11F0` | `0x11D5` `clr	A` [E4] | branch `0x11F0`; next `0x11D8` | 5625 | 4865 | `j7es.asm:3424` via `END_CALC_ADD_FIELD` | `40 18` / match |
| `0x11E6` / `BB_11E5` | `JNZ 0x11EE` | `0x11E5` `mov	A, R1` [E9] | branch `0x11EE`; next `0x11E8` | 5641 | 4873 | `j7es.asm:3432` via `END_CALC_ADD_FIELD` | `70 06` / match |
| `0x11E9` / `BB_11E8` | `CJNE A,#0xF0,0x11EC` | `0x11E8` `mov	A, R0` [E8] | branch `0x11EC`; next `0x11EC` | 5643 | 4875 | `j7es.asm:3434` via `END_CALC_ADD_FIELD` | `B4 F0 00` / match |
| `0x11EC` / `BB_11EC` | `JC 0x11F0` | `0x11E9` `cjne	A, #0F0h, code_1DCD` [B4 F0 00] | branch `0x11F0`; next `0x11EE` | 5646 | 4878 | `j7es.asm:3437` via `code_1DCD` | `40 02` / match |
| `0x1218` / `BB_11F0` | `JB bit 0x56,0x121E` | `0x1217` `mov	R1, A` [F9] | branch `0x121E`; next `0x121B` | 5676 | 4908 | `j7es.asm:3467` via `code_1DD1` | `20 56 03` / match |
| `0x121E` / `BB_121E` | `JB bit 0x55,0x1224` | `0x121B` `ljmp	code_2423` [02 18 84] | branch `0x1224`; next `0x1221` | 5681 | 4913 | `j7es.asm:3472` via `code_1DFF` | `20 55 03` / match |
| `0x1229` / `BB_1224` | `JZ 0x122C` | `0x1228` `inc	A` [04] | branch `0x122C`; next `0x122B` | 5689 | 4921 | `j7es.asm:3480` via `code_1E05` | `60 01` / match |
| `0x12B6` / `BB_12B2` | `CJNE A,#0x3F,0x12B9` | `0x12B5` `movx	A, @DPTR` [E0] | branch `0x12B9`; next `0x12B9` | 5790 | 4996 | `j7es.asm:3555` via `code_1E0D` | `B4 3F 00` / match |
| `0x12B9` / `BB_12B9` | `JC 0x12BD` | `0x12B6` `cjne	A, #3Fh, code_1EAD` [B4 3F 00] | branch `0x12BD`; next `0x12BB` | 5793 | 4999 | `j7es.asm:3558` via `code_1EAD` | `40 02` / match |
| `0x12C6` / `BB_12C6` | `JNB bit 0x51,0x132C` | `0x12C3` `lcall	MUL_R0R1_B` [12 AF 08] | branch `0x132C`; next `0x12C9` | 5804 | 5009 | `j7es.asm:3568` via `code_1EB1` | `30 51 63` / match |
| `0x12D7` / `BB_12C9` | `JC 0x12DE` | `0x12D5` `subb	A, B` [95 F0] | branch `0x12DE`; next `0x12D9` | 5813 | 5018 | `j7es.asm:3577` via `code_1EB1` | `40 05` / match |
| `0x12EF` / `BB_12DE` | `JNC 0x132C` | `0x12ED` `subb	A, B` [95 F0] | branch `0x132C`; next `0x12F1` | 5838 | 5035 | `j7es.asm:3594` via `code_1EE1` | `50 3B` / match |
| `0x131C` / `BB_1318` | `CJNE A,#0x3F,0x131F` | `0x131B` `movx	A, @DPTR` [E0] | branch `0x131F`; next `0x131F` | 5864 | 5058 | `j7es.asm:3617` via `code_1EE1` | `B4 3F 00` / match |
| `0x131F` / `BB_131F` | `JC 0x1323` | `0x131C` `cjne	A, #3Fh, code_1F22` [B4 3F 00] | branch `0x1323`; next `0x1321` | 5867 | 5061 | `j7es.asm:3620` via `code_1F22` | `40 02` / match |
| `0x1340` / `BB_132C` | `JC 0x1344` | `0x133E` `anl	C, Hardware.5` [82 05] | branch `0x1344`; next `0x1342` | 5900 | 5085 | `j7es.asm:3644` via `code_1F3B` | `40 02` / match |
| `0x134E` / `BB_1347` | `JC 0x1381` | `0x134C` `subb	A, RPM` [95 55] | branch `0x1381`; next `0x1350` | 5915 | 5100 | `ambiguous` via `code_1F56` | `40 31` / match |
| `0x1350` / `BB_1350` | `JNB bit 0x08,0x1363` | `0x134E` `jc	code_1F7D` [40 31] | branch `0x1363`; next `0x1353` | 5918 | 5103 | `j7es.asm:3662` via `code_1F56` | `30 08 10` / match |
| `0x1361` / `BB_1353` | `JC 0x1381` | `0x135F` `subb	A, B` [95 F0] | branch `0x1381`; next `0x1363` | 5930 | 5115 | `ambiguous` via `code_1F56` | `40 1E` / match |
| `0x136A` / `BB_1363` | `JC 0x13A1` | `0x1368` `subb	A, RPM` [95 55] | branch `0x13A1`; next `0x136C` | 5937 | 5122 | `j7es.asm:3681` via `no_dad_fuel_cutoff` | `40 35` / match |
| `0x136E` / `BB_136C` | `CJNE A,#0x07,0x1371` | `0x136C` `mov	RAM_69,	A` [F5 69] | branch `0x1371`; next `0x1371` | 5939 | 5124 | `j7es.asm:3683` via `no_dad_fuel_cutoff` | `B4 07 00` / match |
| `0x1371` / `BB_1371` | `JNC 0x137B` | `0x136E` `cjne	A, #7, code_1F6D` [B4 07 00] | branch `0x137B`; next `0x1373` | 5942 | 5127 | `j7es.asm:3686` via `code_1F6D` | `50 08` / match |
| `0x137E` / `BB_137E` | `JNB bit 0x5B,0x13AF` | `0x137B` `mov	LAUNCH_UOZ_OFFSET, #0` [75 59 00] | branch `0x13AF`; next `0x1381` | 5952 | 5137 | `j7es.asm:3696` via `code_1F7A` | `30 5B 2E` / match |
| `0x13FA` / `BB_13FA` | `JNC 0x1405` | `0x13F7` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x1405`; next `0x13FC` | 6048 | 5217 | `j7es.asm:3776` via `code_1FA4` | `50 09` / match |
| `0x1411` / `BB_1405` | `JB bit 0x38,0x1417` | `0x140E` `mov	DPTR, #0FAA3h` [90 FA A3] | branch `0x1417`; next `0x1414` | 6065 | 5234 | `j7es.asm:3793` via `code_1FFA` | `20 38 03` / match |
| `0x1427` / `BB_1417` | `JNB bit 0x38,0x145E` | `0x1426` `mov	R1, A` [F9] | branch `0x145E`; next `0x142A` | 6079 | 5248 | `j7es.asm:3807` via `code_2003` | `30 38 34` / match |
| `0x1457` / `BB_1457` | `JNC 0x145C` | `0x1454` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x145C`; next `0x1459` | 6111 | 5272 | `j7es.asm:3831` via `code_2003` | `50 03` / match |
| `0x14A9` / `BB_14A9` | `JNC 0x14B0` | `0x14A6` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x14B0`; next `0x14AB` | 6177 | 5330 | `j7es.asm:3889` via `code_2071` | `50 05` / match |
| `0x14B0` / `BB_14B0` | `JB bit 0x5B,0x14CF` | `0x14AE` `sjmp	code_20AF` [80 1F] | branch `0x14CF`; next `0x14B3` | 6185 | 5338 | `j7es.asm:3897` via `code_2090` | `20 5B 1C` / match |
| `0x14B7` / `BB_14B3` | `JZ 0x14CF` | `0x14B6` `movx	A, @DPTR` [E0] | branch `0x14CF`; next `0x14B9` | 6188 | 5341 | `j7es.asm:3900` via `code_2090` | `60 16` / match |
| `0x14D1` / `BB_14CF` | `JNZ 0x14D6` | `0x14D0` `orl	A, R1` [49] | branch `0x14D6`; next `0x14D3` | 6205 | 5357 | `j7es.asm:3916` via `code_20AF` | `70 03` / match |
| `0x14D8` / `BB_14D6` | `JB bit 0x0F,0x14DD` | `0x14D6` `mov		C, Hardware.5` [A2 05] | branch `0x14DD`; next `0x14DB` | 6218 | 5362 | `j7es.asm:3921` via `code_20B0` | `20 0F 02` / match |
| `0x14DD` / `BB_14DD` | `JC 0x14E3` | `0x14DB` `anl		C, RAM_2A.7` [82 57] | branch `0x14E3`; next `0x14DF` | 6221 | 5365 | `j7es.asm:3924` via `code_20B1` | `40 04` / match |
| `0x14EB` / `BB_14EB` | `JNB bit 0x50,0x14F1` | `0x14E9` `mov	RAM_2A.0, C` [92 50] | branch `0x14F1`; next `0x14EE` | 6235 | 5379 | `j7es.asm:3938` via `code_20C5` | `30 50 03` / match |
| `0x1501` / `BB_14FF` | `JNB bit 0xE7,0x150D` | `0x14FF` `mov	A, RAM_6F` [E5 6F] | branch `0x150D`; next `0x1504` | 6245 | 5389 | `j7es.asm:3948` via `code_20CB` | `30 E7 09` / match |
| `0x1507` / `BB_1507` | `JNC 0x150D` | `0x1504` `lcall	ADD_R0R1_R2R3` [12 AF 9D] | branch `0x150D`; next `0x1509` | 6247 | 5391 | `j7es.asm:3950` via `code_20CB` | `50 04` / match |
| `0x151D` / `BB_151B` | `JNB bit 0xE7,0x1529` | `0x151B` `mov	A, RAM_4F` [E5 4F] | branch `0x1529`; next `0x1520` | 6258 | 5402 | `j7es.asm:3961` via `code_20E7` | `30 E7 09` / match |
| `0x1523` / `BB_1523` | `JNC 0x1529` | `0x1520` `lcall	ADD_R0R1_R2R3` [12 AF 9D] | branch `0x1529`; next `0x1525` | 6260 | 5404 | `j7es.asm:3963` via `code_20E7` | `50 04` / match |
| `0x1590` / `BB_1585` | `JZ 0x15BA` | `0x158F` `orl	A, R1` [49] | branch `0x15BA`; next `0x1592` | 6331 | 5465 | `j7es.asm:4006` via `code_2103` | `60 28` / match |
| `0x1599` / `BB_1599` | `JNB bit 0x50,0x15A7` | `0x1596` `lcall	ADD_R0R1_R2R3` [12 AF 9D] | branch `0x15A7`; next `0x159C` | 6335 | 5469 | `j7es.asm:4010` via `code_2103` | `30 50 0B` / match |
| `0x15B4` / `BB_15A7` | `JC 0x15BA` | `0x15B3` `subb	A, R1` [99] | branch `0x15BA`; next `0x15B6` | 6363 | 5489 | `j7es.asm:4030` via `code_216C` | `40 04` / match |
| `0x15BF` / `BB_15BA` | `JNB bit 0xE2,0x15C6` | `0x15BE` `movc	A, @A+DPTR` [93] | branch `0x15C6`; next `0x15C2` | 6373 | 5499 | `j7es.asm:4040` via `code_217F` | `30 E2 04` / match |
| `0x15F9` / `BB_15D5` | `JNZ 0x15FE` | `0x15F8` `orl	A, R1` [49] | branch `0x15FE`; next `0x15FB` | 6417 | 5535 | `j7es.asm:4076` via `code_2185` | `70 03` / match |
| `0x160A` / `BB_15FE` | `JNB bit 0xF0,0x162D` | `0x1608` `mov	B, A` [F5 F0] | branch `0x162D`; next `0x160D` | 6428 | 5546 | `j7es.asm:4087` via `code_21B7` | `30 F0 20` / match |
| `0x160F` / `BB_160D` | `JB bit 0xE2,0x162D` | `0x160D` `mov	A, RAM_7C` [E5 7C] | branch `0x162D`; next `0x1612` | 6430 | 5548 | `j7es.asm:4089` via `code_21B7` | `20 E2 1B` / match |
| `0x162D` / `BB_162D` | `JNB bit 0xF1,0x1650` | `0x162B` `setb	P4.0` [D2 E8] | branch `0x1650`; next `0x1630` | 6447 | 5565 | `j7es.asm:4106` via `code_21E6` | `30 F1 20` / match |
| `0x1632` / `BB_1630` | `JB bit 0xE1,0x1650` | `0x1630` `mov	A, RAM_7C` [E5 7C] | branch `0x1650`; next `0x1635` | 6449 | 5567 | `j7es.asm:4108` via `code_21E6` | `20 E1 1B` / match |
| `0x1650` / `BB_1650` | `JNB bit 0xF2,0x1673` | `0x164E` `setb	P4.1` [D2 E9] | branch `0x1673`; next `0x1653` | 6475 | 5585 | `j7es.asm:4126` via `code_2209` | `30 F2 20` / match |
| `0x1655` / `BB_1653` | `JB bit 0xE0,0x1673` | `0x1653` `mov	A, RAM_7C` [E5 7C] | branch `0x1673`; next `0x1658` | 6477 | 5587 | `j7es.asm:4128` via `code_2209` | `20 E0 1B` / match |
| `0x1673` / `BB_1673` | `JNB bit 0xF3,0x1696` | `0x1671` `setb	P4.2` [D2 EA] | branch `0x1696`; next `0x1676` | 6495 | 5605 | `j7es.asm:4146` via `code_222C` | `30 F3 20` / match |
| `0x1678` / `BB_1676` | `JB bit 0xE3,0x1696` | `0x1676` `mov	A, RAM_7C` [E5 7C] | branch `0x1696`; next `0x167B` | 6497 | 5607 | `j7es.asm:4148` via `code_222C` | `20 E3 1B` / match |
| `0x169B` / `BB_1696` | `JB bit 0xE0,0x1710` | `0x169A` `movc	A, @A+DPTR` [93] | branch `0x1710`; next `0x169E` | 6521 | 5631 | `j7es.asm:4172` via `code_224F` | `20 E0 72` / match |
| `0x16B7` / `BB_169E` | `JNC 0x16BD` | `0x16B6` `mov	R3, A` [FB] | branch `0x16BD`; next `0x16B9` | 6551 | 5651 | `j7es.asm:4192` via `code_224F` | `50 04` / match |
| `0x16D2` / `BB_16C9` | `JNB bit 0x50,0x16DB` | `0x16D1` `movx	@DPTR, A` [F0] | branch `0x16DB`; next `0x16D5` | 6572 | 5672 | `j7es.asm:4213` via `code_226E` | `30 50 06` / match |
| `0x16EA` / `BB_16EA` | `JC 0x1710` | `0x16E7` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x1710`; next `0x16EC` | 6592 | 5691 | `j7es.asm:4232` via `code_22A1` | `40 24` / match |
| `0x1710` / `BB_1710` | `JB bit 0x53,0x172F` | `0x170D` `orl	CLRMSK,	#2` [43 A6 02] | branch `0x172F`; next `0x1713` | 6630 | 5721 | `j7es.asm:4262` via `code_22D0` | `20 53 1C` / match |
| `0x172C` / `BB_1713` | `JC 0x172F` | `0x172A` `addc	A, #0` [34 00] | branch `0x172F`; next `0x172E` | 6648 | 5739 | `j7es.asm:4280` via `code_22D0` | `40 01` / match |
| `0x172F` / `BB_172F` | `JNB bit 0x0E,0x173E` | `0x172E` `movx	@DPTR, A` [F0] | branch `0x173E`; next `0x1732` | 6653 | 5744 | `j7es.asm:4285` via `code_22EF` | `30 0E 0C` / match |
| `0x1732` / `BB_1732` | `JNB bit 0x45,0x1741` | `0x172F` `jnb	Options.6, code_22FE` [30 0E 0C] | branch `0x1741`; next `0x1735` | 6654 | 5745 | `j7es.asm:4286` via `code_22EF` | `30 45 0C` / match |
| `0x1758` / `BB_1756` | `JNZ 0x176D` | `0x1757` `orl	A, R1` [49] | branch `0x176D`; next `0x175A` | 6691 | 5774 | `j7es.asm:4315` via `code_2301` | `70 13` / match |
| `0x1774` / `BB_176D` | `JNB bit 0x50,0x177A` | `0x1773` `movx	@DPTR, A` [F0] | branch `0x177A`; next `0x1777` | 6709 | 5792 | `j7es.asm:4333` via `code_2321` | `30 50 03` / match |
| `0x178A` / `BB_1788` | `JNB bit 0xE7,0x1796` | `0x1788` `mov	A, RAM_6F` [E5 6F] | branch `0x1796`; next `0x178D` | 6719 | 5802 | `j7es.asm:4343` via `code_232E` | `30 E7 09` / match |
| `0x1790` / `BB_1790` | `JNC 0x1796` | `0x178D` `lcall	ADD_R0R1_R2R3` [12 AF 9D] | branch `0x1796`; next `0x1792` | 6729 | 5804 | `j7es.asm:4345` via `code_232E` | `50 04` / match |
| `0x17EF` / `BB_17CB` | `JNZ 0x17F4` | `0x17EE` `orl	A, R1` [49] | branch `0x17F4`; next `0x17F1` | 6794 | 5861 | `j7es.asm:4384` via `code_238C` | `70 03` / match |
| `0x17F8` / `BB_17F4` | `JNZ 0x1818` | `0x17F6` `anl	A, #1` [54 01] | branch `0x1818`; next `0x17FA` | 6801 | 5868 | `j7es.asm:4391` via `code_2393` | `70 1E` / match |
| `0x17FA` / `BB_17FA` | `JNB bit 0xEA,0x1818` | `0x17F8` `jnz	code_23B7` [70 1E] | branch `0x1818`; next `0x17FD` | 6802 | 5869 | `j7es.asm:4392` via `code_2393` | `30 EA 1B` / match |
| `0x181C` / `BB_1818` | `JNZ 0x183C` | `0x181A` `anl	A, #2` [54 02] | branch `0x183C`; next `0x181E` | 6821 | 5888 | `j7es.asm:4411` via `code_23B7` | `70 1E` / match |
| `0x181E` / `BB_181E` | `JNB bit 0xE9,0x183C` | `0x181C` `jnz	code_23DB` [70 1E] | branch `0x183C`; next `0x1821` | 6822 | 5889 | `j7es.asm:4412` via `code_23B7` | `30 E9 1B` / match |
| `0x1840` / `BB_183C` | `JNZ 0x1860` | `0x183E` `anl	A, #4` [54 04] | branch `0x1860`; next `0x1842` | 6841 | 5908 | `j7es.asm:4431` via `code_23DB` | `70 1E` / match |
| `0x1842` / `BB_1842` | `JNB bit 0xE8,0x1860` | `0x1840` `jnz	code_23FF` [70 1E] | branch `0x1860`; next `0x1845` | 6842 | 5909 | `j7es.asm:4432` via `code_23DB` | `30 E8 1B` / match |
| `0x1864` / `BB_1860` | `JNZ 0x1884` | `0x1862` `anl	A, #8` [54 08] | branch `0x1884`; next `0x1866` | 6869 | 5928 | `j7es.asm:4451` via `code_23FF` | `70 1E` / match |
| `0x1866` / `BB_1866` | `JNB bit 0xEB,0x1884` | `0x1864` `jnz	code_2423` [70 1E] | branch `0x1884`; next `0x1869` | 6870 | 5929 | `j7es.asm:4452` via `code_23FF` | `30 EB 1B` / match |
| `0x188B` / `BB_1884` | `JNZ 0x18CC` | `0x1889` `mov	A, RAM_43` [E5 43] | branch `0x18CC`; next `0x188D` | 6892 | 5951 | `j7es.asm:4474` via `code_2423` | `70 3F` / match |
| `0x18A6` / `BB_188D` | `JNC 0x18AC` | `0x18A5` `mov	R1, A` [F9] | branch `0x18AC`; next `0x18A8` | 6909 | 5968 | `j7es.asm:4491` via `code_2423` | `50 04` / match |
