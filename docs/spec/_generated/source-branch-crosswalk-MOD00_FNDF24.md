# Исходные строки для условных ветвей `MOD00_FNDF24`

> Адреса взяты из ASEM listing и соединены с reference-BIN CFG по PC и байтам. Это индекс для исследования, не готовая семантическая спецификация.

Условных точек: 737; дуг перехода: 737; строки ASEM найдены для 737; побайтно совпали 737; несовпадений 0; не сопоставлено 0. Точные физические строки ASM найдены для 709 точек, неоднозначны для 18, не имеют буквального совпадения для 10.
Карта всех инструкций CFG-функции: 6055; уникальное source-line соответствие: 4579; неоднозначное: 1298; буквальное соответствие не найдено: 178.
ASEM source-line index — номер строки в листинге после раскрытия include/macro, не физический номер строки в ASM-файле. Метка рядом с адресом нужна только для навигации и сама по себе не задаёт подсистему или режим.
Десять строк с `jnz ??NNNN` используют локальные метки, созданные ASEM при раскрытии RAM-capture macro. Предшествующая команда `xrl A,#CAPTURE_*_MODE` сохраняется в таблице для привязки ветви к режиму.

## Область `0x1000..0x1FFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0x18E8` / `BB_18E4` | `JNB bit 0xE6,0x18EE` | `0x18E6` `mov	A, IP0` [E5 A9] | branch `0x18EE`; next `0x18EB` | 6974 | 6025 | `j7es.asm:4548` via `code_2483` | `30 E6 03` / match |
| `0x1918` / `BB_18EE` | `JNB bit 0xE2,0x1929` | `0x1917` `movc	A, @A+DPTR` [93] | branch `0x1929`; next `0x191B` | 7004 | 6047 | `j7es.asm:4570` via `code_2496` | `30 E2 0E` / match |
| `0x1957` / `BB_193D` | `JZ 0x1968` | `0x1955` `xrl	A, #55h` [64 55] | branch `0x1968`; next `0x1959` | 7054 | 6089 | `j7es.asm:4612` via `code_2508` | `60 0F` / match |
| `0x195C` / `BB_1959` | `CJNE A,#0xA5,0x1961` | `0x195B` `mov	A, @R0` [E6] | branch `0x1961`; next `0x195F` | 7057 | 6092 | `j7es.asm:4615` via `code_2508` | `B4 A5 02` / match |
| `0x1995` / `BB_1993` | `DJNZ R0,0x1993` | `0x1993` `mov	@R0, #0` [76 00] | branch `0x1993`; next `0x1997` | 7101 | 6136 | `j7es.asm:4659` via `code_25F2` | `D8 FC` / match |
| `0x199D` / `BB_1999` | `JNZ 0x1999` | `0x199C` `mov	A, R0` [E8] | branch `0x1999`; next `0x199F` | 7118 | 6145 | `j7es.asm:4668` via `code_25F8` | `70 FA` / match |
| `0x1A62` / `BB_199F` | `JZ 0x1A6E` | `0x1A60` `anl	A, #40h` [54 40] | branch `0x1A6E`; next `0x1A64` | 7211 | 6230 | `ambiguous` via `code_25F8` | `60 0A` / match |
| `0x1A6A` / `BB_1A64` | `JZ 0x1A6E` | `0x1A68` `xrl	A, #55h` [64 55] | branch `0x1A6E`; next `0x1A6C` | 7215 | 6234 | `ambiguous` via `code_25F8` | `60 02` / match |
| `0x1A7B` / `BB_1A77` | `CJNE A,#0x55,0x1A81` | `0x1A7A` `movx	A, @DPTR` [E0] | branch `0x1A81`; next `0x1A7E` | 7229 | 6247 | `j7es.asm:4770` via `code_26CD` | `B4 55 03` / match |
| `0x1A85` / `BB_1A81` | `JB bit 0xE1,0x1AC1` | `0x1A84` `movx	A, @DPTR` [E0] | branch `0x1AC1`; next `0x1A88` | 7244 | 6254 | `j7es.asm:4777` via `code_26E0` | `20 E1 39` / match |
| `0x1A9A` / `BB_1A8F` | `CJNE A,#0xFF,0x1A8F` | `0x1A98` `mov	A, DPH` [E5 83] | branch `0x1A8F`; next `0x1A9D` | 7260 | 6270 | `j7es.asm:4793` via `code_26EE` | `B4 FF F2` / match |
| `0x1AAB` / `BB_1AA2` | `DJNZ R2,0x1AA2` | `0x1AAA` `inc	DPTR` [A3] | branch `0x1AA2`; next `0x1AAD` | 7274 | 6284 | `j7es.asm:4807` via `code_2701` | `DA F5` / match |
| `0x1ABB` / `BB_1AB9` | `JZ 0x1AC1` | `0x1ABA` `orl	A, R1` [49] | branch `0x1AC1`; next `0x1ABD` | 7285 | 6295 | `j7es.asm:4818` via `code_2701` | `60 04` / match |
| `0x1ACC` / `BB_1ACA` | `DJNZ 0xF0,0x1ACA` | `0x1ACB` `inc	DPTR` [A3] | branch `0x1ACA`; next `0x1ACF` | 7309 | 6311 | `j7es.asm:4834` via `code_2729` | `D5 F0 FB` / match |
| `0x1AD7` / `BB_1AD2` | `JNZ 0x1AD2` | `0x1AD5` `mov	A, DPL` [E5 82] | branch `0x1AD2`; next `0x1AD9` | 7317 | 6319 | `j7es.asm:4842` via `code_2731` | `70 F9` / match |
| `0x1B7B` / `BB_1B7A` | `JZ 0x1B83` | `0x1B7A` `mov	A, R1` [E9] | branch `0x1B83`; next `0x1B7D` | 7444 | 6430 | `j7es.asm:4953` via `code_2741` | `60 06` / match |
| `0x1B9F` / `BB_1B8D` | `JB bit 0x47,0x1BA4` | `0x1B9E` `movx	@DPTR, A` [F0] | branch `0x1BA4`; next `0x1BA2` | 7471 | 6457 | `j7es.asm:4980` via `code_27E9` | `20 47 02` / match |
| `0x1C16` / `BB_1C16` | `JB bit 0xDC,0x1C16` | `0x1C13` `mov	ADDATL,	#0` [75 DA 00] | branch `0x1C16`; next `0x1C19` | 7597 | 6567+1 | `j7es_hip9011_m.asm:82` via `HIP_I_1` | `20 DC FD` / match |
| `0x1C1B` / `BB_1C19` | `CJNE A,#0x07,0x1C1E` | `0x1C19` `mov	A, ADDATH` [E5 D9] | branch `0x1C1E`; next `0x1C1E` | 7600 | 6570+1 | `j7es_hip9011_m.asm:85` via `HIP_I_1` | `B4 07 00` / match |
| `0x1C1E` / `BB_1C1E` | `JC 0x1C22` | `0x1C1B` `cjne	A, #7, HIP_I_2` [B4 07 00] | branch `0x1C22`; next `0x1C20` | 7602 | 6572+1 | `j7es_hip9011_m.asm:87` via `HIP_I_2` | `40 02` / match |
| `0x1E80` / `BB_1C3D` | `JC 0x1E89` | `0x1E7E` `orl	C, /RAM_22.6` [A0 16] | branch `0x1E89`; next `0x1E82` | 8015 | 6929 | `j7es.asm:5318` via `code_27EB` | `40 07` / match |
| `0x1E9A` / `BB_1E90` | `JNC 0x1EA3` | `0x1E98` `orl	C, RAM_22.6` [72 16] | branch `0x1EA3`; next `0x1E9C` | 8032 | 6946 | `j7es.asm:5335` via `code_2A42` | `50 07` / match |
| `0x1EAD` / `BB_1EA3` | `JC 0x1EB7` | `0x1EAB` `orl	C, RAM_22.6` [72 16] | branch `0x1EB7`; next `0x1EAF` | 8044 | 6958 | `j7es.asm:5347` via `code_2A62` | `40 08` / match |
| `0x1EB4` / `BB_1EAF` | `JB bit 0xE0,0x1EC6` | `0x1EB3` `movc	A, @A+DPTR` [93] | branch `0x1EC6`; next `0x1EB7` | 8048 | 6962 | `j7es.asm:5351` via `code_2A62` | `20 E0 0F` / match |
| `0x1EC0` / `BB_1EBE` | `DJNZ 0xF0,0x1EBE` | `0x1EBF` `inc	DPTR` [A3] | branch `0x1EBE`; next `0x1EC3` | 8058 | 6972 | `j7es.asm:5361` via `code_2A94` | `D5 F0 FB` / match |
| `0x1EFF` / `BB_1EFC` | `JNC 0x1F03` | `0x1EFD` `subb	A, #14h` [94 14] | branch `0x1F03`; next `0x1F01` | 8103 | 7009 | `j7es.asm:5398` via `code_2A9C` | `50 02` / match |
| `0x1F19` / `BB_1F03` | `JNC 0x1F1D` | `0x1F17` `add	A, #40h` [24 40] | branch `0x1F1D`; next `0x1F1B` | 8119 | 7025 | `j7es.asm:5414` via `code_2AE8` | `50 02` / match |
| `0x1F1D` / `BB_1F1D` | `JNB bit 0xF7,0x1F24` | `0x1F1B` `inc	B` [05 F0] | branch `0x1F24`; next `0x1F20` | 8123 | 7029 | `j7es.asm:5418` via `code_2B02` | `30 F7 04` / match |
| `0x1F29` / `BB_1F24` | `CJNE A,#0xF0,0x1F2C` | `0x1F28` `rlc	A` [33] | branch `0x1F2C`; next `0x1F2C` | 8140 | 7038 | `j7es.asm:5427` via `code_2B09` | `B4 F0 00` / match |
| `0x1F2C` / `BB_1F2C` | `JC 0x1F30` | `0x1F29` `cjne	A, #0F0h, code_2B11` [B4 F0 00] | branch `0x1F30`; next `0x1F2E` | 8143 | 7041 | `j7es.asm:5430` via `code_2B11` | `40 02` / match |
| `0x1F43` / `BB_1F30` | `CJNE A,#0x24,0x1F46` | `0x1F42` `div	AB` [84] | branch `0x1F46`; next `0x1F46` | 8158 | 7056 | `j7es.asm:5445` via `code_2B15` | `B4 24 00` / match |
| `0x1F46` / `BB_1F46` | `JC 0x1F4A` | `0x1F43` `cjne	A, #24h, code_2B2B` [B4 24 00] | branch `0x1F4A`; next `0x1F48` | 8161 | 7059 | `j7es.asm:5448` via `code_2B2B` | `40 02` / match |
| `0x1F52` / `BB_1F4A` | `CJNE A,#0x24,0x1F55` | `0x1F51` `div	AB` [84] | branch `0x1F55`; next `0x1F55` | 8169 | 7067 | `j7es.asm:5456` via `code_2B2F` | `B4 24 00` / match |
| `0x1F55` / `BB_1F55` | `JC 0x1F59` | `0x1F52` `cjne	A, #24h, code_2B3A` [B4 24 00] | branch `0x1F59`; next `0x1F57` | 8172 | 7070 | `j7es.asm:5459` via `code_2B3A` | `40 02` / match |
| `0x1F81` / `BB_1F76` | `JC 0x1F9C` | `0x1F7F` `subb	A, B` [95 F0] | branch `0x1F9C`; next `0x1F83` | 8203 | 7093 | `j7es.asm:5482` via `code_2B3E` | `40 19` / match |
| `0x1F95` / `BB_1F83` | `JNC 0x1F9E` | `0x1F93` `subb	A, B` [95 F0] | branch `0x1F9E`; next `0x1F97` | 8215 | 7105 | `j7es.asm:5494` via `code_2B3E` | `50 07` / match |
| `0x1FC5` / `BB_1FAF` | `CJNE A,0xF0,0x1FC8` | `0x1FC4` `mov	A, R1` [E9] | branch `0x1FC8`; next `0x1FC8` | 8247 | 7137 | `j7es.asm:5526` via `code_2B83` | `B5 F0 00` / match |
| `0x1FC8` / `BB_1FC8` | `JC 0x1FDB` | `0x1FC5` `cjne	A, B, code_2BAD` [B5 F0 00] | branch `0x1FDB`; next `0x1FCA` | 8250 | 7140 | `j7es.asm:5529` via `code_2BAD` | `40 11` / match |
| `0x1FD2` / `BB_1FCA` | `CJNE A,0xF0,0x1FD5` | `0x1FD1` `mov	A, R1` [E9] | branch `0x1FD5`; next `0x1FD5` | 8256 | 7146 | `j7es.asm:5535` via `code_2BAD` | `B5 F0 00` / match |
| `0x1FD5` / `BB_1FD5` | `JNC 0x1FDB` | `0x1FD2` `cjne	A, B, code_2BBA` [B5 F0 00] | branch `0x1FDB`; next `0x1FD7` | 8267 | 7149 | `j7es.asm:5538` via `code_2BBA` | `50 04` / match |
| `0x1FEE` / `BB_1FE2` | `JNC 0x1FF1` | `0x1FEC` `subb	A, B` [95 F0] | branch `0x1FF1`; next `0x1FF0` | 8287 | 7169 | `j7es.asm:5558` via `code_2BC7` | `50 01` / match |
| `0x1FF9` / `BB_1FF1` | `JNB bit 0xF7,0x2000` | `0x1FF8` `mul	AB` [A4] | branch `0x2000`; next `0x1FFC` | 8296 | 7178 | `j7es.asm:5567` via `code_2BD6` | `30 F7 04` / match |
## Область `0x2000..0x2FFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0x2027` / `BB_200E` | `JB bit 0x08,0x204B` | `0x2026` `movx	@DPTR, A` [F0] | branch `0x204B`; next `0x202A` | 8335 | 7208 | `j7es.asm:5597` via `code_2BE9` | `20 08 21` / match |
| `0x2034` / `BB_2030` | `JC 0x204B` | `0x2032` `subb	A, #28h` [94 28] | branch `0x204B`; next `0x2036` | 8342 | 7215 | `j7es.asm:5604` via `code_2BE9` | `40 15` / match |
| `0x203A` / `BB_2036` | `JNC 0x204B` | `0x2038` `subb	A, #3Ch` [94 3C] | branch `0x204B`; next `0x203C` | 8346 | 7219 | `j7es.asm:5608` via `code_2BE9` | `50 0F` / match |
| `0x205F` / `BB_204B` | `JNB bit 0x01,0x207A` | `0x205D` `mov	ALF_2, A` [F5 61] | branch `0x207A`; next `0x2062` | 8371 | 7242 | `j7es.asm:5631` via `code_2C2D` | `30 01 18` / match |
| `0x206F` / `BB_2062` | `JNC 0x2074` | `0x206C` `mov	DPTR, #60CEh` [90 60 CE] | branch `0x2074`; next `0x2071` | 8379 | 7250 | `j7es.asm:5639` via `code_2C2D` | `50 03` / match |
| `0x209A` / `BB_207A` | `JZ 0x20AB` | `0x2098` `xrl	A, #55h` [64 55] | branch `0x20AB`; next `0x209C` | 8414 | 7277 | `j7es.asm:5666` via `code_2C5C` | `60 0F` / match |
| `0x20A4` / `BB_209C` | `JNC 0x20AB` | `0x20A2` `orl	C, ACC.1` [72 E1] | branch `0x20AB`; next `0x20A6` | 8421 | 7284 | `j7es.asm:5673` via `code_2C87` | `50 05` / match |
| `0x20D5` / `BB_20C7` | `JNB bit 0xE0,0x20FC` | `0x20D4` `movc	A, @A+DPTR` [93] | branch `0x20FC`; next `0x20D8` | 8467 | 7322 | `j7es.asm:5711` via `code_2CAA` | `30 E0 24` / match |
| `0x212D` / `BB_212D` | `JNB bit 0x48,0x212D` | `0x212B` `setb	EAL` [D2 AF] | branch `0x212D`; next `0x2130` | 8551 | 7396 | `j7es.asm:5785` via `code_2CDE` | `30 48 FD` / match |
| `0x2141` / `BB_2141` | `JNB bit 0x0C,0x215C` | `0x213E` `lcall	FLAGS_INIT` [12 E7 C5] | branch `0x215C`; next `0x2144` | 8567 | 7412 | `j7es.asm:5801` via `code_2CDE` | `30 0C 18` / match |
| `0x2144` / `BB_2144` | `JB bit 0x2E,0x215C` | `0x2141` `jnb	Options.4, code_2D0E` [30 0C 18] | branch `0x215C`; next `0x2147` | 8568 | 7413 | `j7es.asm:5802` via `code_2CDE` | `20 2E 15` / match |
| `0x2152` / `BB_2147` | `CJNE A,0xF0,0x2155` | `0x2151` `movc	A, @A+DPTR` [93] | branch `0x2155`; next `0x2155` | 8575 | 7420 | `j7es.asm:5809` via `code_2CDE` | `B5 F0 00` / match |
| `0x2155` / `BB_2155` | `JC 0x2165` | `0x2152` `cjne	A, B, code_2D06` [B5 F0 00] | branch `0x2165`; next `0x2157` | 8586 | 7423 | `j7es.asm:5812` via `code_2D06` | `40 0E` / match |
| `0x2168` / `BB_2165` | `JZ 0x215F` | `0x2167` `inc	A` [04] | branch `0x215F`; next `0x216A` | 8604 | 7441 | `j7es.asm:5830` via `code_2D18` | `60 F5` / match |
| `0x216B` / `BB_216A` | `JNZ 0x216F` | `0x216A` `dec	A` [14] | branch `0x216F`; next `0x216D` | 8606 | 7443 | `j7es.asm:5832` via `code_2D18` | `70 02` / match |
| `0x217C` / `BB_2174` | `JNZ 0x2187` | `0x217A` `xrl	A, #CAPTURE_LAUNCH_CUTOFF_MODE` [64 09] | branch `0x2187`; next `0x217E` | 8625 | 7462+2 | `—` via `code_2D23` | `70 09` / match |
| `0x2193` / `BB_218D` | `CJNE A,0xF0,0x2196` | `0x2192` `movx	A, @DPTR` [E0] | branch `0x2196`; next `0x2196` | 8640 | 7477 | `j7es.asm:5850` via `code_2D23` | `B5 F0 00` / match |
| `0x2196` / `BB_2196` | `JC 0x219A` | `0x2193` `cjne	A, B, code_2D30` [B5 F0 00] | branch `0x219A`; next `0x2198` | 8651 | 7480 | `j7es.asm:5853` via `code_2D30` | `40 02` / match |
| `0x219E` / `BB_219A` | `JNB bit 0x08,0x21CF` | `0x219D` `movx	@DPTR, A` [F0] | branch `0x21CF`; next `0x21A1` | 8661 | 7490 | `j7es.asm:5863` via `code_2D34` | `30 08 2E` / match |
| `0x21AA` / `BB_21A1` | `JC 0x21CF` | `0x21A8` `anl	C, /ACC.2` [B0 E2] | branch `0x21CF`; next `0x21AC` | 8669 | 7498 | `j7es.asm:5871` via `code_2D34` | `40 23` / match |
| `0x21AC` / `BB_21AC` | `JNB bit 0x58,0x21CC` | `0x21AA` `jc	code_2D53` [40 23] | branch `0x21CC`; next `0x21AF` | 8671 | 7500 | `j7es.asm:5873` via `code_2D34` | `30 58 1D` / match |
| `0x21B7` / `BB_21AF` | `JNB bit 0xE4,0x21BD` | `0x21B4` `mov	B, #3h` [75 F0 03] | branch `0x21BD`; next `0x21BA` | 8678 | 7507 | `j7es.asm:5880` via `code_2D34` | `30 E4 03` / match |
| `0x21C9` / `BB_21C9` | `JB bit 0x44,0x21C4` | `0x21C6` `lcall	CALC_DAD_ENGINE_STOP` [12 E1 56] | branch `0x21C4`; next `0x21CC` | 8689 | 7518 | `j7es.asm:5891` via `code_2D48` | `20 44 F8` / match |
| `0x21EE` / `BB_21CF` | `CJNE A,#0x1E,0x21F1` | `0x21ED` `movx	A, @DPTR` [E0] | branch `0x21F1`; next `0x21F1` | 8723 | 7542 | `j7es.asm:5915` via `code_2D53` | `B4 1E 00` / match |
| `0x21F1` / `BB_21F1` | `JC 0x21F5` | `0x21EE` `cjne	A, #1Eh, code_2D75` [B4 1E 00] | branch `0x21F5`; next `0x21F3` | 8726 | 7545 | `j7es.asm:5918` via `code_2D75` | `40 02` / match |
| `0x21F9` / `BB_21F5` | `JNC 0x21FD` | `0x21F7` `subb	A, #0Bh` [94 0B] | branch `0x21FD`; next `0x21FB` | 8733 | 7552 | `j7es.asm:5925` via `code_2D79` | `50 02` / match |
| `0x2202` / `BB_21FD` | `CJNE A,#0x1E,0x2205` | `0x2201` `movx	A, @DPTR` [E0] | branch `0x2205`; next `0x2205` | 8740 | 7559 | `j7es.asm:5932` via `code_2D81` | `B4 1E 00` / match |
| `0x2205` / `BB_2205` | `JC 0x2209` | `0x2202` `cjne	A, #1Eh, code_2D89` [B4 1E 00] | branch `0x2209`; next `0x2207` | 8743 | 7562 | `j7es.asm:5935` via `code_2D89` | `40 02` / match |
| `0x220D` / `BB_2209` | `JNC 0x2211` | `0x220B` `subb	A, #0Bh` [94 0B] | branch `0x2211`; next `0x220F` | 8750 | 7569 | `j7es.asm:5942` via `code_2D8D` | `50 02` / match |
| `0x221F` / `BB_2211` | `CJNE A,0x49,0x2222` | `0x221E` `movc	A, @A+DPTR` [93] | branch `0x2222`; next `0x2222` | 8762 | 7581 | `j7es.asm:5954` via `code_2D95` | `B5 49 00` / match |
| `0x2222` / `BB_2222` | `JC 0x2227` | `0x221F` `cjne	A, TWAT, code_2DA6` [B5 49 00] | branch `0x2227`; next `0x2224` | 8765 | 7584 | `j7es.asm:5957` via `code_2DA6` | `40 03` / match |
| `0x2248` / `BB_2247` | `JZ 0x224C` | `0x2247` `mov	A, R1` [E9] | branch `0x224C`; next `0x224A` | 8800 | 7611 | `j7es.asm:5984` via `code_2DAB` | `60 02` / match |
| `0x2254` / `BB_224C` | `CJNE A,0xF0,0x2257` | `0x2253` `mov	A, R0` [E8] | branch `0x2257`; next `0x2257` | 8809 | 7620 | `j7es.asm:5993` via `code_2DC3` | `B5 F0 00` / match |
| `0x2257` / `BB_2257` | `JC 0x225B` | `0x2254` `cjne	A, B, code_2DCE` [B5 F0 00] | branch `0x225B`; next `0x2259` | 8812 | 7623 | `j7es.asm:5996` via `code_2DCE` | `40 02` / match |
| `0x225F` / `BB_225B` | `JBC bit 0x35,0x22B4` | `0x225E` `movx	@DPTR, A` [F0] | branch `0x22B4`; next `0x2262` | 8819 | 7630 | `j7es.asm:6003` via `code_2DD2` | `10 35 52` / match |
| `0x2265` / `BB_2262` | `JZ 0x226D` | `0x2264` `inc	A` [04] | branch `0x226D`; next `0x2267` | 8822 | 7633 | `j7es.asm:6006` via `code_2DD2` | `60 06` / match |
| `0x226D` / `BB_226D` | `JB bit 0x58,0x22DD` | `0x226C` `movx	@DPTR, A` [F0] | branch `0x22DD`; next `0x2270` | 8828 | 7639 | `j7es.asm:6012` via `code_2DE4` | `20 58 6D` / match |
| `0x2272` / `BB_2270` | `CJNE A,#0x16,0x2275` | `0x2270` `mov	A, RAM_5A` [E5 5A] | branch `0x2275`; next `0x2275` | 8830 | 7641 | `j7es.asm:6014` via `code_2DE4` | `B4 16 00` / match |
| `0x2275` / `BB_2275` | `JC 0x22DD` | `0x2272` `cjne	A, #16h, code_2DEC` [B4 16 00] | branch `0x22DD`; next `0x2277` | 8841 | 7644 | `j7es.asm:6017` via `code_2DEC` | `40 66` / match |
| `0x22B4` / `BB_22B4` | `JNB bit 0x58,0x22DA` | `0x22B1` `ljmp	code_2FCD` [02 24 8C] | branch `0x22DA`; next `0x22B7` | 8874 | 7677 | `j7es.asm:6050` via `code_2E29` | `30 58 23` / match |
| `0x22B9` / `BB_22B7` | `CJNE A,#0x0B,0x22BC` | `0x22B7` `mov	A, RAM_5A` [E5 5A] | branch `0x22BC`; next `0x22BC` | 8876 | 7679 | `j7es.asm:6052` via `code_2E29` | `B4 0B 00` / match |
| `0x22BC` / `BB_22BC` | `JNC 0x22DA` | `0x22B9` `cjne	A, #0Bh, code_2E31` [B4 0B 00] | branch `0x22DA`; next `0x22BE` | 8879 | 7682 | `j7es.asm:6055` via `code_2E31` | `50 1C` / match |
| `0x22C3` / `BB_22BE` | `JZ 0x22C6` | `0x22C2` `inc	A` [04] | branch `0x22C6`; next `0x22C5` | 8883 | 7686 | `j7es.asm:6059` via `code_2E31` | `60 01` / match |
| `0x22D1` / `BB_22C6` | `CJNE A,0xF0,0x22D4` | `0x22D0` `movx	A, @DPTR` [E0] | branch `0x22D4`; next `0x22D4` | 8893 | 7696 | `j7es.asm:6069` via `code_2E3B` | `B5 F0 00` / match |
| `0x22D4` / `BB_22D4` | `JC 0x22DA` | `0x22D1` `cjne	A, B, code_2E49` [B5 F0 00] | branch `0x22DA`; next `0x22D6` | 8896 | 7699 | `j7es.asm:6072` via `code_2E49` | `40 04` / match |
| `0x22E7` / `BB_22DD` | `JNZ 0x22EC` | `0x22E6` `orl	A, R3` [4B] | branch `0x22EC`; next `0x22E9` | 8920 | 7715 | `j7es.asm:6088` via `code_2E52` | `70 03` / match |
| `0x2310` / `BB_22EC` | `JB bit 0x44,0x22DD` | `0x230E` `mov	A, MD5` [E5 EE] | branch `0x22DD`; next `0x2313` | 8944 | 7739 | `j7es.asm:6112` via `code_2E61` | `20 44 CA` / match |
| `0x2315` / `BB_2313` | `JZ 0x231B` | `0x2314` `orl	A, R3` [4B] | branch `0x231B`; next `0x2317` | 8947 | 7742 | `j7es.asm:6115` via `code_2E61` | `60 04` / match |
| `0x2324` / `BB_231B` | `JBC bit 0x46,0x232A` | `0x2323` `movx	@DPTR, A` [F0] | branch `0x232A`; next `0x2327` | 8958 | 7753 | `j7es.asm:6126` via `code_2E90` | `10 46 03` / match |
| `0x2334` / `BB_232A` | `JNZ 0x2339` | `0x2333` `orl	A, R3` [4B] | branch `0x2339`; next `0x2336` | 8978 | 7765 | `j7es.asm:6138` via `code_2E9F` | `70 03` / match |
| `0x235D` / `BB_2339` | `JB bit 0x44,0x232A` | `0x235B` `mov	A, MD5` [E5 EE] | branch `0x232A`; next `0x2360` | 9002 | 7789 | `j7es.asm:6162` via `code_2EAE` | `20 44 CA` / match |
| `0x2362` / `BB_2360` | `JZ 0x2368` | `0x2361` `orl	A, R3` [4B] | branch `0x2368`; next `0x2364` | 9005 | 7792 | `j7es.asm:6165` via `code_2EAE` | `60 04` / match |
| `0x237D` / `BB_237D` | `JC 0x238D` | `0x237A` `lcall	SUB_R0R1_R2R3` [12 AF A4] | branch `0x238D`; next `0x237F` | 9023 | 7810 | `j7es.asm:6183` via `code_2EDD` | `40 0E` / match |
| `0x2380` / `BB_237F` | `JZ 0x2385` | `0x237F` `mov	A, R1` [E9] | branch `0x2385`; next `0x2382` | 9033 | 7812 | `j7es.asm:6185` via `code_2EDD` | `60 03` / match |
| `0x2386` / `BB_2385` | `JNB bit 0xE7,0x2396` | `0x2385` `mov	A, R0` [E8] | branch `0x2396`; next `0x2389` | 9042 | 7821 | `j7es.asm:6194` via `code_2EFA` | `30 E7 0D` / match |
| `0x238D` / `BB_238D` | `CJNE R1,#0xFF,0x2382` | `0x238B` `sjmp	code_2F0B` [80 09] | branch `0x2382`; next `0x2390` | 9048 | 7827 | `j7es.asm:6200` via `code_2F02` | `B9 FF F2` / match |
| `0x2391` / `BB_2390` | `JB bit 0xE7,0x2396` | `0x2390` `mov	A, R0` [E8] | branch `0x2396`; next `0x2394` | 9050 | 7829 | `j7es.asm:6202` via `code_2F02` | `20 E7 02` / match |
| `0x23AA` / `BB_2396` | `JNB bit 0x59,0x23C1` | `0x23A9` `mov		R0, A` [F8] | branch `0x23C1`; next `0x23AD` | 9076 | 7855 | `j7es.asm:6228` via `code_2F0B` | `30 59 14` / match |
| `0x23BC` / `BB_23B9` | `JNC 0x23C1` | `0x23BA` `subb	A, B` [95 F0] | branch `0x23C1`; next `0x23BE` | 9086 | 7864 | `j7es.asm:6237` via `code_2F0B` | `50 03` / match |
| `0x23C5` / `BB_23C1` | `JNB bit 0xE7,0x23CD` | `0x23C2` `mov		DPTR, #0A5ABh` [90 A5 AB] | branch `0x23CD`; next `0x23C8` | 9102 | 7871 | `j7es.asm:6244` via `CALC_DI_UOZ` | `30 E7 05` / match |
| `0x23CD` / `BB_23CD` | `CJNE A,#0x0A,0x23D0` | `0x23CA` `mov		DPTR, #0A5A0h` [90 A5 A0] | branch `0x23D0`; next `0x23D0` | 9109 | 7877 | `j7es.asm:6250` via `CALC_DI_UOZ_1` | `B4 0A 00` / match |
| `0x23D0` / `BB_23D0` | `JC 0x23D4` | `0x23CD` `cjne	A, #0Ah, CALC_DI_UOZ_2` [B4 0A 00] | branch `0x23D4`; next `0x23D2` | 9112 | 7880 | `j7es.asm:6253` via `CALC_DI_UOZ_2` | `40 02` / match |
| `0x23EA` / `BB_23D5` | `JC 0x23EF` | `0x23E8` `addc	A, #0` [34 00] | branch `0x23EF`; next `0x23EC` | 9133 | 7901 | `j7es.asm:6274` via `SAVE_DI_UOZ` | `40 03` / match |
| `0x23ED` / `BB_23EC` | `JZ 0x23F4` | `0x23EC` `rrc	A` [13] | branch `0x23F4`; next `0x23EF` | 9135 | 7903 | `j7es.asm:6276` via `SAVE_DI_UOZ` | `60 05` / match |
| `0x2401` / `BB_23F9` | `JC 0x2414` | `0x23FF` `addc	A, #0` [34 00] | branch `0x2414`; next `0x2403` | 9161 | 7921 | `j7es.asm:6294` via `code_2F3A` | `40 11` / match |
| `0x2412` / `BB_2403` | `JZ 0x2418` | `0x2411` `rrc	A` [13] | branch `0x2418`; next `0x2414` | 9173 | 7933 | `j7es.asm:6306` via `code_2F3A` | `60 04` / match |
| `0x241F` / `BB_241B` | `JNC 0x2422` | `0x241D` `subb	A, RPM` [95 55] | branch `0x2422`; next `0x2421` | 9187 | 7947 | `j7es.asm:6320` via `code_2F5C` | `50 01` / match |
| `0x242B` / `BB_2422` | `CJNE A,#0x1F,0x242E` | `0x2429` `mov	A, RPM` [E5 55] | branch `0x242E`; next `0x242E` | 9195 | 7955 | `j7es.asm:6328` via `code_2F63` | `B4 1F 00` / match |
| `0x242E` / `BB_242E` | `JC 0x2432` | `0x242B` `cjne	A, #1Fh, code_2F6F` [B4 1F 00] | branch `0x2432`; next `0x2430` | 9198 | 7958 | `j7es.asm:6331` via `code_2F6F` | `40 02` / match |
| `0x243E` / `BB_2432` | `JC 0x245E` | `0x243D` `mov	R1, A` [F9] | branch `0x245E`; next `0x2440` | 9210 | 7970 | `j7es.asm:6343` via `code_2F73` | `40 1E` / match |
| `0x2458` / `BB_2440` | `JB bit 0x44,0x2440` | `0x2456` `mov	A, MD5` [E5 EE] | branch `0x2440`; next `0x245B` | 9234 | 7986 | `j7es.asm:6359` via `code_2F81` | `20 44 E5` / match |
| `0x245C` / `BB_245B` | `JZ 0x2463` | `0x245B` `mov	A, R3` [EB] | branch `0x2463`; next `0x245E` | 9236 | 7988 | `j7es.asm:6361` via `code_2F81` | `60 05` / match |
| `0x248C` / `BB_248C` | `JNB bit 0x58,0x2492` | `0x248A` `mov	RPM_THR_3D_RT, A` [F5 5E] | branch `0x2492`; next `0x248F` | 9275 | 8025 | `j7es.asm:6398` via `code_2FCD` | `30 58 03` / match |
| `0x2496` / `BB_2492` | `JNB bit 0x49,0x249D` | `0x2495` `movx	A, @DPTR` [E0] | branch `0x249D`; next `0x2499` | 9290 | 8032 | `j7es.asm:6405` via `code_2FD3` | `30 49 04` / match |
| `0x249A` / `BB_2499` | `JZ 0x249D` | `0x2499` `inc	A` [04] | branch `0x249D`; next `0x249C` | 9292 | 8034 | `j7es.asm:6407` via `code_2FD3` | `60 01` / match |
| `0x24A5` / `BB_249D` | `CJNE A,0xF0,0x24A8` | `0x24A4` `movc	A, @A+DPTR` [93] | branch `0x24A8`; next `0x24A8` | 9302 | 8043 | `j7es.asm:6416` via `code_2FDE` | `B5 F0 00` / match |
| `0x24A8` / `BB_24A8` | `JNC 0x24B4` | `0x24A5` `cjne	A, B, code_2FE9` [B5 F0 00] | branch `0x24B4`; next `0x24AA` | 9305 | 8046 | `j7es.asm:6419` via `code_2FE9` | `50 0A` / match |
| `0x24BD` / `BB_24B4` | `CJNE A,0xF0,0x24C0` | `0x24BC` `movc	A, @A+DPTR` [93] | branch `0x24C0`; next `0x24C0` | 9319 | 8059 | `j7es.asm:6432` via `code_2FF5` | `B5 F0 00` / match |
| `0x24C0` / `BB_24C0` | `JC 0x24C9` | `0x24BD` `cjne	A, B, code_3001` [B5 F0 00] | branch `0x24C9`; next `0x24C2` | 9322 | 8062 | `j7es.asm:6435` via `code_3001` | `40 07` / match |
| `0x24CE` / `BB_24C9` | `JZ 0x24D1` | `0x24CD` `inc	A` [04] | branch `0x24D1`; next `0x24D0` | 9333 | 8073 | `j7es.asm:6446` via `code_300A` | `60 01` / match |
| `0x24D9` / `BB_24D1` | `CJNE A,0xF0,0x24DC` | `0x24D8` `movc	A, @A+DPTR` [93] | branch `0x24DC`; next `0x24DC` | 9342 | 8081 | `j7es.asm:6454` via `code_3012` | `B5 F0 00` / match |
| `0x24DC` / `BB_24DC` | `JNC 0x24E5` | `0x24D9` `cjne	A, B, code_301D` [B5 F0 00] | branch `0x24E5`; next `0x24DE` | 9353 | 8084 | `j7es.asm:6457` via `code_301D` | `50 07` / match |
| `0x24FE` / `BB_24E5` | `JNC 0x250C` | `0x24FC` `orl	C, RAM_24.5` [72 25] | branch `0x250C`; next `0x2500` | 9377 | 8107 | `j7es.asm:6480` via `code_3026` | `50 0C` / match |
| `0x251A` / `BB_250C` | `JNB bit 0xE3,0x2525` | `0x2519` `movc	A, @A+DPTR` [93] | branch `0x2525`; next `0x251D` | 9397 | 8125 | `j7es.asm:6498` via `code_304E` | `30 E3 08` / match |
| `0x252B` / `BB_2525` | `JNZ 0x2535` | `0x2529` `xrl	A, #CAPTURE_KGBC_MODE` [64 04] | branch `0x2535`; next `0x252D` | 9421 | 8140+2 | `—` via `code_3050` | `70 08` / match |
| `0x2551` / `BB_253B` | `JB bit 0xF0,0x2557` | `0x254E` `mov	DPTR, #852Fh` [90 85 2F] | branch `0x2557`; next `0x2554` | 9446 | 8164 | `j7es.asm:6523` via `code_305D` | `20 F0 03` / match |
| `0x2570` / `BB_2568` | `JB bit 0xE0,0x2576` | `0x256D` `mov	DPTR, #0FAA3h` [90 FA A3] | branch `0x2576`; next `0x2573` | 9462 | 8179 | `j7es.asm:6538` via `code_307B` | `20 E0 03` / match |
| `0x2580` / `BB_2576` | `JNB bit 0xE5,0x2589` | `0x257D` `mov	RAM_6A, RPM_THR_3D_RT` [85 5E 6A] | branch `0x2589`; next `0x2583` | 9484 | 8193 | `j7es.asm:6552` via `code_309B` | `30 E5 06` / match |
| `0x25B9` / `BB_25AF` | `CJNE A,0x00,0x25BC` | `0x25B8` `movc	A, @A+DPTR` [93] | branch `0x25BC`; next `0x25BC` | 9517 | 8225 | `j7es.asm:6584` via `code_309C` | `B5 00 00` / match |
| `0x25BC` / `BB_25BC` | `JC 0x25DC` | `0x25B9` `cjne	A, RAM_0, code_3761` [B5 00 00] | branch `0x25DC`; next `0x25BE` | 9520 | 8228 | `j7es.asm:6587` via `code_3761` | `40 1E` / match |
| `0x25BE` / `BB_25BE` | `JB bit 0x4C,0x25F6` | `0x25BC` `jc	code_3781` [40 1E] | branch `0x25F6`; next `0x25C1` | 9521 | 8229 | `j7es.asm:6588` via `code_3761` | `20 4C 35` / match |
| `0x25CE` / `BB_25C1` | `CJNE A,0xF0,0x25D1` | `0x25CD` `movx	@DPTR, A` [F0] | branch `0x25D1`; next `0x25D1` | 9530 | 8238 | `j7es.asm:6597` via `code_3761` | `B5 F0 00` / match |
| `0x25D1` / `BB_25D1` | `JC 0x25F6` | `0x25CE` `cjne	A, B, code_3776` [B5 F0 00] | branch `0x25F6`; next `0x25D3` | 9533 | 8241 | `j7es.asm:6600` via `code_3776` | `40 23` / match |
| `0x25DC` / `BB_25DC` | `JNB bit 0x4C,0x25EF` | `0x25DA` `sjmp	code_379B` [80 1A] | branch `0x25EF`; next `0x25DF` | 9550 | 8250 | `j7es.asm:6609` via `code_3781` | `30 4C 10` / match |
| `0x262E` / `BB_261D` | `CJNE A,0xF0,0x2631` | `0x262D` `mov	A, R1` [E9] | branch `0x2631`; next `0x2631` | 9611 | 8303 | `j7es.asm:6662` via `code_379B` | `B5 F0 00` / match |
| `0x2631` / `BB_2631` | `JC 0x264D` | `0x262E` `cjne	A, B, code_37D6` [B5 F0 00] | branch `0x264D`; next `0x2633` | 9614 | 8306 | `j7es.asm:6665` via `code_37D6` | `40 1A` / match |
| `0x263B` / `BB_2633` | `CJNE A,0xF0,0x263E` | `0x263A` `mov	A, R1` [E9] | branch `0x263E`; next `0x263E` | 9620 | 8312 | `j7es.asm:6671` via `code_37D6` | `B5 F0 00` / match |
| `0x263E` / `BB_263E` | `JNC 0x2670` | `0x263B` `cjne	A, B, code_37E3` [B5 F0 00] | branch `0x2670`; next `0x2640` | 9623 | 8315 | `j7es.asm:6674` via `code_37E3` | `50 30` / match |
| `0x264D` / `BB_264D` | `JB bit 0x4C,0x268E` | `0x264B` `sjmp	code_3851` [80 5F] | branch `0x268E`; next `0x2650` | 9634 | 8326 | `j7es.asm:6685` via `code_37F2` | `20 4C 3E` / match |
| `0x2650` / `BB_2650` | `JB bit 0x18,0x268E` | `0x264D` `jb	RAM_29.4, code_3833` [20 4C 3E] | branch `0x268E`; next `0x2653` | 9635 | 8327 | `j7es.asm:6686` via `code_37F2` | `20 18 3B` / match |
| `0x2660` / `BB_2653` | `CJNE A,0xF0,0x2663` | `0x265F` `movx	@DPTR, A` [F0] | branch `0x2663`; next `0x2663` | 9644 | 8336 | `j7es.asm:6695` via `code_37F2` | `B5 F0 00` / match |
| `0x2663` / `BB_2663` | `JC 0x268E` | `0x2660` `cjne	A, B, code_3808` [B5 F0 00] | branch `0x268E`; next `0x2665` | 9647 | 8339 | `j7es.asm:6698` via `code_3808` | `40 29` / match |
| `0x2670` / `BB_2670` | `JB bit 0x20,0x268E` | `0x266E` `sjmp	code_3833` [80 1E] | branch `0x268E`; next `0x2673` | 9657 | 8349 | `j7es.asm:6708` via `code_3815` | `20 20 1B` / match |
| `0x2680` / `BB_2673` | `CJNE A,0xF0,0x2683` | `0x267F` `movx	@DPTR, A` [F0] | branch `0x2683`; next `0x2683` | 9674 | 8358 | `j7es.asm:6717` via `code_3815` | `B5 F0 00` / match |
| `0x2683` / `BB_2683` | `JC 0x268E` | `0x2680` `cjne	A, B, code_3828` [B5 F0 00] | branch `0x268E`; next `0x2685` | 9677 | 8361 | `j7es.asm:6720` via `code_3828` | `40 09` / match |
| `0x2697` / `BB_268E` | `CJNE A,0xF0,0x269A` | `0x2695` `mov	A, RPM` [E5 55] | branch `0x269A`; next `0x269A` | 9691 | 8375 | `j7es.asm:6734` via `code_3833` | `B5 F0 00` / match |
| `0x269A` / `BB_269A` | `JNC 0x26A5` | `0x2697` `cjne	A, B, code_383F` [B5 F0 00] | branch `0x26A5`; next `0x269C` | 9694 | 8378 | `j7es.asm:6737` via `code_383F` | `50 09` / match |
| `0x26B8` / `BB_26AC` | `JNC 0x26BB` | `0x26B6` `subb	A, B` [95 F0] | branch `0x26BB`; next `0x26BA` | 9717 | 8401 | `j7es.asm:6760` via `code_3851` | `50 01` / match |
| `0x26C3` / `BB_26BB` | `JNB bit 0xF7,0x26CA` | `0x26C2` `mul	AB` [A4] | branch `0x26CA`; next `0x26C6` | 9726 | 8410 | `j7es.asm:6769` via `code_3860` | `30 F7 04` / match |
| `0x26F2` / `BB_26EE` | `JNZ 0x2700` | `0x26F1` `movx	A, @DPTR` [E0] | branch `0x2700`; next `0x26F4` | 9761 | 8436 | `j7es.asm:6795` via `code_3873` | `70 0C` / match |
| `0x2707` / `BB_2700` | `JC 0x2711` | `0x2705` `subb	A, B` [95 F0] | branch `0x2711`; next `0x2709` | 9775 | 8450 | `j7es.asm:6809` via `code_38A5` | `40 08` / match |
| `0x2718` / `BB_2711` | `JNC 0x2720` | `0x2716` `subb	A, B` [95 F0] | branch `0x2720`; next `0x271A` | 9787 | 8462 | `j7es.asm:6821` via `code_38B6` | `50 06` / match |
| `0x2726` / `BB_2720` | `CJNE A,#0x20,0x272D` | `0x2725` `movx	@DPTR, A` [F0] | branch `0x272D`; next `0x2729` | 9806 | 8473 | `j7es.asm:6832` via `code_38C5` | `B4 20 04` / match |
| `0x2734` / `BB_2730` | `JZ 0x2739` | `0x2732` `anl	A, #80h` [54 80] | branch `0x2739`; next `0x2736` | 9819 | 8486 | `j7es.asm:6845` via `code_38D5` | `60 03` / match |
| `0x2757` / `BB_2745` | `CJNE A,0xF0,0x275A` | `0x2756` `movx	A, @DPTR` [E0] | branch `0x275A`; next `0x275A` | 9842 | 8509 | `j7es.asm:6868` via `code_38DE` | `B5 F0 00` / match |
| `0x275A` / `BB_275A` | `JC 0x2776` | `0x2757` `cjne	A, B, code_38FF` [B5 F0 00] | branch `0x2776`; next `0x275C` | 9845 | 8512 | `j7es.asm:6871` via `code_38FF` | `40 1A` / match |
| `0x2764` / `BB_275C` | `CJNE A,0xF0,0x2767` | `0x2763` `mov	A, R1` [E9] | branch `0x2767`; next `0x2767` | 9851 | 8518 | `j7es.asm:6877` via `code_38FF` | `B5 F0 00` / match |
| `0x2767` / `BB_2767` | `JC 0x27C9` | `0x2764` `cjne	A, B, code_390C` [B5 F0 00] | branch `0x27C9`; next `0x2769` | 9854 | 8521 | `j7es.asm:6880` via `code_390C` | `40 60` / match |
| `0x2771` / `BB_2769` | `CJNE A,0xF0,0x2774` | `0x2770` `mov	A, R1` [E9] | branch `0x2774`; next `0x2774` | 9868 | 8527 | `j7es.asm:6886` via `code_390C` | `B5 F0 00` / match |
| `0x2774` / `BB_2774` | `JNC 0x27CF` | `0x2771` `cjne	A, B, code_3919` [B5 F0 00] | branch `0x27CF`; next `0x2776` | 9871 | 8530 | `j7es.asm:6889` via `code_3919` | `50 59` / match |
| `0x278C` / `BB_2789` | `JNC 0x2790` | `0x278A` `subb	A, #14h` [94 14] | branch `0x2790`; next `0x278E` | 9889 | 8548 | `j7es.asm:6907` via `code_391B` | `50 02` / match |
| `0x27A0` / `BB_2790` | `JNZ 0x27E4` | `0x279F` `movx	A, @DPTR` [E0] | branch `0x27E4`; next `0x27A2` | 9901 | 8560 | `j7es.asm:6919` via `code_3935` | `70 42` / match |
| `0x27A7` / `BB_27A2` | `CJNE A,0xF0,0x27AA` | `0x27A6` `movc	A, @A+DPTR` [93] | branch `0x27AA`; next `0x27AA` | 9905 | 8564 | `j7es.asm:6923` via `code_3935` | `B5 F0 00` / match |
| `0x27AA` / `BB_27AA` | `JNC 0x27E4` | `0x27A7` `cjne	A, B, code_394F` [B5 F0 00] | branch `0x27E4`; next `0x27AC` | 9908 | 8567 | `j7es.asm:6926` via `code_394F` | `50 38` / match |
| `0x27BC` / `BB_27AC` | `CJNE A,0xF0,0x27BF` | `0x27BB` `movc	A, @A+DPTR` [93] | branch `0x27BF`; next `0x27BF` | 9918 | 8577 | `j7es.asm:6936` via `code_394F` | `B5 F0 00` / match |
| `0x27BF` / `BB_27BF` | `JNC 0x27E4` | `0x27BC` `cjne	A, B, code_3964` [B5 F0 00] | branch `0x27E4`; next `0x27C1` | 9929 | 8580 | `j7es.asm:6939` via `code_3964` | `50 23` / match |
| `0x27EC` / `BB_27E4` | `CJNE A,#0x24,0x27EF` | `0x27EB` `div	AB` [84] | branch `0x27EF`; next `0x27EF` | 9964 | 8614 | `j7es.asm:6973` via `code_3989` | `B4 24 00` / match |
| `0x27EF` / `BB_27EF` | `JC 0x27F3` | `0x27EC` `cjne	A, #24h, code_3994` [B4 24 00] | branch `0x27F3`; next `0x27F1` | 9967 | 8617 | `j7es.asm:6976` via `code_3994` | `40 02` / match |
| `0x2801` / `BB_27F3` | `JNC 0x2805` | `0x27FF` `add	A, #40h` [24 40] | branch `0x2805`; next `0x2803` | 9979 | 8629 | `j7es.asm:6988` via `code_3998` | `50 02` / match |
| `0x2805` / `BB_2805` | `JNB bit 0xF7,0x280C` | `0x2803` `inc	B` [05 F0] | branch `0x280C`; next `0x2808` | 9983 | 8633 | `j7es.asm:6992` via `code_39AA` | `30 F7 04` / match |
| `0x2811` / `BB_280C` | `CJNE A,#0xF0,0x2814` | `0x2810` `rlc	A` [33] | branch `0x2814`; next `0x2814` | 10000 | 8642 | `j7es.asm:7001` via `code_39B1` | `B4 F0 00` / match |
| `0x2814` / `BB_2814` | `JC 0x2818` | `0x2811` `cjne	A, #0F0h, code_39B9` [B4 F0 00] | branch `0x2818`; next `0x2816` | 10003 | 8645 | `j7es.asm:7004` via `code_39B9` | `40 02` / match |
| `0x2829` / `BB_2818` | `CJNE A,#0x24,0x282C` | `0x2828` `div	AB` [84] | branch `0x282C`; next `0x282C` | 10017 | 8659 | `j7es.asm:7018` via `code_39BD` | `B4 24 00` / match |
| `0x282C` / `BB_282C` | `JC 0x2830` | `0x2829` `cjne	A, #24h, code_39D1` [B4 24 00] | branch `0x2830`; next `0x282E` | 10020 | 8662 | `j7es.asm:7021` via `code_39D1` | `40 02` / match |
| `0x2851` / `BB_2841` | `JB bit 0x04,0x2857` | `0x2850` `movx    @DPTR, A` [F0] | branch `0x2857`; next `0x2854` | 10044 | 8686 | `j7es.asm:7045` via `code_39D5` | `20 04 03` / match |
| `0x286E` / `BB_2863` | `CJNE A,0xF0,0x2871` | `0x286D` `movx	A, @DPTR` [E0] | branch `0x2871`; next `0x2871` | 10069 | 8703 | `j7es.asm:7062` via `code_39D6` | `B5 F0 00` / match |
| `0x2871` / `BB_2871` | `JC 0x288D` | `0x286E` `cjne	A, B, code_3A09` [B5 F0 00] | branch `0x288D`; next `0x2873` | 10072 | 8706 | `j7es.asm:7065` via `code_3A09` | `40 1A` / match |
| `0x287B` / `BB_2873` | `CJNE A,0xF0,0x287E` | `0x287A` `mov	A, R1` [E9] | branch `0x287E`; next `0x287E` | 10078 | 8712 | `j7es.asm:7071` via `code_3A09` | `B5 F0 00` / match |
| `0x287E` / `BB_287E` | `JC 0x289E` | `0x287B` `cjne	A, B, code_3A16` [B5 F0 00] | branch `0x289E`; next `0x2880` | 10081 | 8715 | `j7es.asm:7074` via `code_3A16` | `40 1E` / match |
| `0x2888` / `BB_2880` | `CJNE A,0xF0,0x288B` | `0x2887` `mov	A, R1` [E9] | branch `0x288B`; next `0x288B` | 10087 | 8721 | `j7es.asm:7080` via `code_3A16` | `B5 F0 00` / match |
| `0x288B` / `BB_288B` | `JNC 0x28A4` | `0x2888` `cjne	A, B, code_3A23` [B5 F0 00] | branch `0x28A4`; next `0x288D` | 10090 | 8724 | `j7es.asm:7083` via `code_3A23` | `50 17` / match |
| `0x28B9` / `BB_28B1` | `CJNE A,#0x24,0x28BC` | `0x28B8` `div	AB` [84] | branch `0x28BC`; next `0x28BC` | 10133 | 8759 | `j7es.asm:7118` via `code_3A49` | `B4 24 00` / match |
| `0x28BC` / `BB_28BC` | `JC 0x28C0` | `0x28B9` `cjne	A, #24h, code_3A54` [B4 24 00] | branch `0x28C0`; next `0x28BE` | 10136 | 8762 | `j7es.asm:7121` via `code_3A54` | `40 02` / match |
| `0x28F1` / `BB_28DA` | `JC 0x291C` | `0x28EF` `subb	A, B` [95 F0] | branch `0x291C`; next `0x28F3` | 10169 | 8795 | `ambiguous` via `code_3A66` | `40 29` / match |
| `0x290C` / `BB_28FF` | `JC 0x291C` | `0x290B` `subb	A, R1` [99] | branch `0x291C`; next `0x290E` | 10194 | 8812 | `ambiguous` via `code_3A66` | `40 0E` / match |
| `0x290E` / `BB_290E` | `JZ 0x291C` | `0x290C` `jc	code_3AA8` [40 0E] | branch `0x291C`; next `0x2910` | 10195 | 8813 | `j7es.asm:7172` via `code_3A66` | `60 0C` / match |
| `0x291C` / `BB_291C` | `JNB bit 0x09,0x293C` | `0x291A` `sjmp	code_3AC8` [80 20] | branch `0x293C`; next `0x291F` | 10207 | 8825 | `j7es.asm:7184` via `code_3AA8` | `30 09 1D` / match |
| `0x2923` / `BB_291F` | `JNZ 0x293C` | `0x2922` `movx	A, @DPTR` [E0] | branch `0x293C`; next `0x2925` | 10210 | 8828 | `j7es.asm:7187` via `code_3AA8` | `70 17` / match |
| `0x2933` / `BB_2925` | `JNC 0x293C` | `0x2931` `subb	A, B` [95 F0] | branch `0x293C`; next `0x2935` | 10219 | 8837 | `j7es.asm:7196` via `code_3AA8` | `50 07` / match |
| `0x2947` / `BB_293C` | `JC 0x2965` | `0x2945` `subb	A, B` [95 F0] | branch `0x2965`; next `0x2949` | 10234 | 8852 | `j7es.asm:7211` via `code_3AC8` | `40 1C` / match |
| `0x2954` / `BB_2949` | `JNC 0x2980` | `0x2952` `subb	A, B` [95 F0] | branch `0x2980`; next `0x2956` | 10250 | 8860 | `j7es.asm:7219` via `code_3AC8` | `50 2A` / match |
| `0x296A` / `BB_2965` | `JZ 0x296D` | `0x2969` `inc	A` [04] | branch `0x296D`; next `0x296C` | 10265 | 8875 | `j7es.asm:7234` via `code_3AF1` | `60 01` / match |
| `0x2975` / `BB_296D` | `CJNE A,0xF0,0x2978` | `0x2974` `movc	A, @A+DPTR` [93] | branch `0x2978`; next `0x2978` | 10274 | 8884 | `j7es.asm:7243` via `code_3AF9` | `B5 F0 00` / match |
| `0x2978` / `BB_2978` | `JNC 0x2999` | `0x2975` `cjne	A, B, code_3B04` [B5 F0 00] | branch `0x2999`; next `0x297A` | 10277 | 8887 | `j7es.asm:7246` via `code_3B04` | `50 1F` / match |
| `0x2985` / `BB_2980` | `JZ 0x2988` | `0x2984` `inc	A` [04] | branch `0x2988`; next `0x2987` | 10287 | 8897 | `j7es.asm:7256` via `code_3B0C` | `60 01` / match |
| `0x2990` / `BB_2988` | `CJNE A,0xF0,0x2993` | `0x298F` `movc	A, @A+DPTR` [93] | branch `0x2993`; next `0x2993` | 10296 | 8906 | `j7es.asm:7265` via `code_3B14` | `B5 F0 00` / match |
| `0x2993` / `BB_2993` | `JNC 0x2999` | `0x2990` `cjne	A, B, code_3B1F` [B5 F0 00] | branch `0x2999`; next `0x2995` | 10299 | 8909 | `j7es.asm:7268` via `code_3B1F` | `50 04` / match |
| `0x299E` / `BB_299E` | `JB bit 0x08,0x2A0E` | `0x299C` `setb	RAM_29.3` [D2 4B] | branch `0x2A0E`; next `0x29A1` | 10320 | 8922 | `j7es.asm:7281` via `code_3B2A` | `20 08 6D` / match |
| `0x29A1` / `BB_29A1` | `JNB bit 0x53,0x2A0E` | `0x299E` `jb	Options.0, code_3B9A` [20 08 6D] | branch `0x2A0E`; next `0x29A4` | 10321 | 8923 | `j7es.asm:7282` via `code_3B2A` | `30 53 6A` / match |
| `0x29A4` / `BB_29A4` | `JB bit 0x36,0x2A0E` | `0x29A1` `jnb	RAM_2A.3, code_3B9A` [30 53 6A] | branch `0x2A0E`; next `0x29A7` | 10322 | 8924 | `j7es.asm:7283` via `code_3B2A` | `20 36 67` / match |
| `0x29A7` / `BB_29A7` | `JB bit 0x16,0x2A0E` | `0x29A4` `jb	RAM_26.6, code_3B9A` [20 36 67] | branch `0x2A0E`; next `0x29AA` | 10323 | 8925 | `j7es.asm:7284` via `code_3B2A` | `20 16 64` / match |
| `0x29AE` / `BB_29AA` | `JB bit 0xE1,0x2A0E` | `0x29AD` `movx	A, @DPTR` [E0] | branch `0x2A0E`; next `0x29B1` | 10326 | 8928 | `j7es.asm:7287` via `code_3B2A` | `20 E1 5D` / match |
| `0x29B5` / `BB_29B1` | `JNZ 0x2A0E` | `0x29B4` `movx	A, @DPTR` [E0] | branch `0x2A0E`; next `0x29B7` | 10329 | 8931 | `ambiguous` via `code_3B2A` | `70 57` / match |
| `0x29BB` / `BB_29B7` | `JNZ 0x2A0E` | `0x29BA` `movx	A, @DPTR` [E0] | branch `0x2A0E`; next `0x29BD` | 10332 | 8934 | `ambiguous` via `code_3B2A` | `70 51` / match |
| `0x29C1` / `BB_29BD` | `JZ 0x2A0E` | `0x29C0` `movx	A, @DPTR` [E0] | branch `0x2A0E`; next `0x29C3` | 10335 | 8937 | `j7es.asm:7296` via `code_3B2A` | `60 4B` / match |
| `0x29ED` / `BB_29DA` | `JNC 0x2A0E` | `0x29EC` `subb	A, R3` [9B] | branch `0x2A0E`; next `0x29EF` | 10362 | 8964 | `j7es.asm:7323` via `code_3B2A` | `50 1F` / match |
| `0x29FD` / `BB_29EF` | `JNC 0x2A13` | `0x29FC` `subb	A, R3` [9B] | branch `0x2A13`; next `0x29FF` | 10381 | 8975 | `j7es.asm:7334` via `code_3B2A` | `50 14` / match |
| `0x2A05` / `BB_29FF` | `JC 0x2A0B` | `0x2A03` `mov	C, P1.3` [A2 93] | branch `0x2A0B`; next `0x2A07` | 10385 | 8979 | `j7es.asm:7338` via `code_3B2A` | `40 04` / match |
| `0x2A18` / `BB_2A13` | `JNB bit 0xE5,0x2A29` | `0x2A17` `movc    A, @A+DPTR` [93] | branch `0x2A29`; next `0x2A1B` | 10407 | 9001 | `j7es.asm:7360` via `code_3B9F` | `30 E5 0E` / match |
| `0x2A2E` / `BB_2A29` | `JNB bit 0xE3,0x2A4D` | `0x2A2D` `movc    A, @A+DPTR` [93] | branch `0x2A4D`; next `0x2A31` | 10422 | 9016 | `j7es.asm:7375` via `code_3B9F5` | `30 E3 1C` / match |
| `0x2A39` / `BB_2A31` | `JNB bit 0xE0,0x2A3F` | `0x2A38` `movc    A, @A+DPTR` [93] | branch `0x2A3F`; next `0x2A3C` | 10428 | 9022 | `j7es.asm:7381` via `code_3B9F5` | `30 E0 03` / match |
| `0x2A63` / `BB_2A53` | `JC 0x2A72` | `0x2A60` `mov	B, #80h` [75 F0 80] | branch `0x2A72`; next `0x2A65` | 10461 | 9047 | `j7es.asm:7406` via `code_3BAA` | `40 0D` / match |
| `0x2A90` / `BB_2A7D` | `JB bit 0x4F,0x2AA6` | `0x2A8F` `movx	@DPTR, A` [F0] | branch `0x2AA6`; next `0x2A93` | 10492 | 9078 | `j7es.asm:7437` via `code_3BCF` | `20 4F 13` / match |
| `0x2A9A` / `BB_2A93` | `JB bit 0x67,0x2AB7` | `0x2A98` `mov	B, A` [F5 F0] | branch `0x2AB7`; next `0x2A9D` | 10505 | 9083 | `j7es.asm:7442` via `code_3BCF` | `20 67 1A` / match |
| `0x2AAD` / `BB_2AA6` | `JB bit 0x67,0x2AB7` | `0x2AAB` `mov	B, A` [F5 F0] | branch `0x2AB7`; next `0x2AB0` | 10518 | 9096 | `j7es.asm:7455` via `code_3BF8` | `20 67 07` / match |
| `0x2ABE` / `BB_2AB7` | `JB bit 0x00,0x2AC4` | `0x2ABC` `mov	RAM_2C.7, C` [92 67] | branch `0x2AC4`; next `0x2AC1` | 10534 | 9112 | `j7es.asm:7471` via `code_3C09` | `20 00 03` / match |
| `0x2AC4` / `BB_2AC4` | `JB bit 0x5B,0x2B18` | `0x2AC1` `ljmp	code_3D83` [02 2C 31] | branch `0x2B18`; next `0x2AC7` | 10539 | 9117 | `j7es.asm:7476` via `code_3C16` | `20 5B 51` / match |
| `0x2ACE` / `BB_2AC7` | `JC 0x2B18` | `0x2ACD` `subb	A, R0` [98] | branch `0x2B18`; next `0x2AD0` | 10545 | 9123 | `j7es.asm:7482` via `code_3C16` | `40 48` / match |
| `0x2AD0` / `BB_2AD0` | `JB bit 0x1C,0x2B15` | `0x2ACE` `jc	code_3C6A` [40 48] | branch `0x2B15`; next `0x2AD3` | 10546 | 9124 | `j7es.asm:7483` via `code_3C16` | `20 1C 42` / match |
| `0x2AD3` / `BB_2AD3` | `JNB bit 0x49,0x2B15` | `0x2AD0` `jb	RAM_23.4, code_3C67` [20 1C 42] | branch `0x2B15`; next `0x2AD6` | 10547 | 9125 | `j7es.asm:7484` via `code_3C16` | `30 49 3F` / match |
| `0x2ADA` / `BB_2AD6` | `JB bit 0xE2,0x2AE0` | `0x2AD9` `movx	A, @DPTR` [E0] | branch `0x2AE0`; next `0x2ADD` | 10550 | 9128 | `j7es.asm:7487` via `code_3C16` | `20 E2 03` / match |
| `0x2ADD` / `BB_2ADD` | `JNB bit 0xE1,0x2AF7` | `0x2ADA` `jb	ACC.2, code_3C32` [20 E2 03] | branch `0x2AF7`; next `0x2AE0` | 10551 | 9129 | `j7es.asm:7488` via `code_3C16` | `30 E1 17` / match |
| `0x2AE0` / `BB_2AE0` | `JNB bit 0x5C,0x2B18` | `0x2ADD` `jnb	ACC.1, code_3C49` [30 E1 17] | branch `0x2B18`; next `0x2AE3` | 10554 | 9132 | `j7es.asm:7491` via `code_3C32` | `30 5C 35` / match |
| `0x2AF0` / `BB_2AE3` | `CJNE A,0xF0,0x2AF3` | `0x2AEF` `movc	A, @A+DPTR` [93] | branch `0x2AF3`; next `0x2AF3` | 10571 | 9141 | `j7es.asm:7500` via `code_3C32` | `B5 F0 00` / match |
| `0x2AF3` / `BB_2AF3` | `JNC 0x2B15` | `0x2AF0` `cjne	A, B, code_3C45` [B5 F0 00] | branch `0x2B15`; next `0x2AF5` | 10574 | 9144 | `j7es.asm:7503` via `code_3C45` | `50 20` / match |
| `0x2AF7` / `BB_2AF7` | `JNB bit 0x56,0x2B15` | `0x2AF5` `sjmp	code_3C5E` [80 15] | branch `0x2B15`; next `0x2AFA` | 10579 | 9149 | `j7es.asm:7508` via `code_3C49` | `30 56 1B` / match |
| `0x2B07` / `BB_2AFA` | `CJNE A,0xF0,0x2B0A` | `0x2B06` `movc	A, @A+DPTR` [93] | branch `0x2B0A`; next `0x2B0A` | 10588 | 9158 | `j7es.asm:7517` via `code_3C49` | `B5 F0 00` / match |
| `0x2B0A` / `BB_2B0A` | `JNC 0x2B15` | `0x2B07` `cjne	A, B, code_3C5C` [B5 F0 00] | branch `0x2B15`; next `0x2B0C` | 10591 | 9161 | `j7es.asm:7520` via `code_3C5C` | `50 09` / match |
| `0x2B1F` / `BB_2B18` | `JNC 0x2B69` | `0x2B1E` `subb	A, R0` [98] | branch `0x2B69`; next `0x2B21` | 10612 | 9182 | `j7es.asm:7541` via `code_3C6A` | `50 48` / match |
| `0x2B21` / `BB_2B21` | `JB bit 0x24,0x2B66` | `0x2B1F` `jnc	code_3CBB` [50 48] | branch `0x2B66`; next `0x2B24` | 10613 | 9183 | `j7es.asm:7542` via `code_3C6A` | `20 24 42` / match |
| `0x2B24` / `BB_2B24` | `JNB bit 0x49,0x2B66` | `0x2B21` `jb	RAM_24.4, code_3CB8` [20 24 42] | branch `0x2B66`; next `0x2B27` | 10614 | 9184 | `j7es.asm:7543` via `code_3C6A` | `30 49 3F` / match |
| `0x2B2B` / `BB_2B27` | `JB bit 0xE2,0x2B31` | `0x2B2A` `movx	A, @DPTR` [E0] | branch `0x2B31`; next `0x2B2E` | 10617 | 9187 | `j7es.asm:7546` via `code_3C6A` | `20 E2 03` / match |
| `0x2B2E` / `BB_2B2E` | `JNB bit 0xE1,0x2B48` | `0x2B2B` `jb	ACC.2, code_3C83` [20 E2 03] | branch `0x2B48`; next `0x2B31` | 10618 | 9188 | `j7es.asm:7547` via `code_3C6A` | `30 E1 17` / match |
| `0x2B31` / `BB_2B31` | `JNB bit 0x5C,0x2B69` | `0x2B2E` `jnb	ACC.1, code_3C9A` [30 E1 17] | branch `0x2B69`; next `0x2B34` | 10621 | 9191 | `j7es.asm:7550` via `code_3C83` | `30 5C 35` / match |
| `0x2B41` / `BB_2B34` | `CJNE A,0xF0,0x2B44` | `0x2B40` `movc	A, @A+DPTR` [93] | branch `0x2B44`; next `0x2B44` | 10638 | 9200 | `j7es.asm:7559` via `code_3C83` | `B5 F0 00` / match |
| `0x2B44` / `BB_2B44` | `JNC 0x2B66` | `0x2B41` `cjne	A, B, code_3C96` [B5 F0 00] | branch `0x2B66`; next `0x2B46` | 10641 | 9203 | `j7es.asm:7562` via `code_3C96` | `50 20` / match |
| `0x2B48` / `BB_2B48` | `JNB bit 0x56,0x2B66` | `0x2B46` `sjmp	code_3CAF` [80 15] | branch `0x2B66`; next `0x2B4B` | 10646 | 9208 | `j7es.asm:7567` via `code_3C9A` | `30 56 1B` / match |
| `0x2B58` / `BB_2B4B` | `CJNE A,0xF0,0x2B5B` | `0x2B57` `movc	A, @A+DPTR` [93] | branch `0x2B5B`; next `0x2B5B` | 10655 | 9217 | `j7es.asm:7576` via `code_3C9A` | `B5 F0 00` / match |
| `0x2B5B` / `BB_2B5B` | `JNC 0x2B66` | `0x2B58` `cjne	A, B, code_3CAD` [B5 F0 00] | branch `0x2B66`; next `0x2B5D` | 10658 | 9220 | `j7es.asm:7579` via `code_3CAD` | `50 09` / match |
| `0x2B76` / `BB_2B69` | `JB bit 0xE2,0x2B98` | `0x2B75` `movx	A, @DPTR` [E0] | branch `0x2B98`; next `0x2B79` | 10681 | 9243 | `j7es.asm:7602` via `code_3CBB` | `20 E2 1F` / match |
| `0x2B79` / `BB_2B79` | `JNB bit 0xE1,0x2B98` | `0x2B76` `jb	ACC.2, code_3CEA` [20 E2 1F] | branch `0x2B98`; next `0x2B7C` | 10682 | 9244 | `j7es.asm:7603` via `code_3CBB` | `30 E1 1C` / match |
| `0x2B7C` / `BB_2B7C` | `JNB bit 0x49,0x2B98` | `0x2B79` `jnb	ACC.1, code_3CEA` [30 E1 1C] | branch `0x2B98`; next `0x2B7F` | 10683 | 9245 | `j7es.asm:7604` via `code_3CBB` | `30 49 19` / match |
| `0x2B8C` / `BB_2B7F` | `CJNE A,0xF0,0x2B8F` | `0x2B8B` `movx	@DPTR, A` [F0] | branch `0x2B8F`; next `0x2B8F` | 10701 | 9254 | `j7es.asm:7613` via `code_3CBB` | `B5 F0 00` / match |
| `0x2B8F` / `BB_2B8F` | `JC 0x2B98` | `0x2B8C` `cjne	A, B, code_3CE1` [B5 F0 00] | branch `0x2B98`; next `0x2B91` | 10704 | 9257 | `j7es.asm:7616` via `code_3CE1` | `40 07` / match |
| `0x2B98` / `BB_2B98` | `JNB bit 0x53,0x2BA7` | `0x2B97` `movx	@DPTR, A` [F0] | branch `0x2BA7`; next `0x2B9B` | 10712 | 9265 | `j7es.asm:7624` via `code_3CEA` | `30 53 0C` / match |
| `0x2BBA` / `BB_2BA7` | `JNC 0x2BC8` | `0x2BB9` `cpl	C` [B3] | branch `0x2BC8`; next `0x2BBC` | 10735 | 9288 | `j7es.asm:7647` via `code_3CF9` | `50 0C` / match |
| `0x2BC3` / `BB_2BBC` | `JB bit 0xE0,0x2C01` | `0x2BC2` `movx	@DPTR, A` [F0] | branch `0x2C01`; next `0x2BC6` | 10740 | 9293 | `j7es.asm:7652` via `code_3CF9` | `20 E0 3B` / match |
| `0x2BE0` / `BB_2BC8` | `JZ 0x2BE3` | `0x2BDF` `inc	A` [04] | branch `0x2BE3`; next `0x2BE2` | 10767 | 9312 | `j7es.asm:7671` via `code_3D1A` | `60 01` / match |
| `0x2BE3` / `BB_2BE3` | `CJNE A,0xF0,0x2BE6` | `0x2BE2` `movx	@DPTR, A` [F0] | branch `0x2BE6`; next `0x2BE6` | 10771 | 9316 | `j7es.asm:7675` via `code_3D35` | `B5 F0 00` / match |
| `0x2BE6` / `BB_2BE6` | `JC 0x2C31` | `0x2BE3` `cjne	A, B, code_3D38` [B5 F0 00] | branch `0x2C31`; next `0x2BE8` | 10774 | 9319 | `j7es.asm:7678` via `code_3D38` | `40 49` / match |
| `0x2C05` / `BB_2C01` | `JNB bit 0xE2,0x2C2C` | `0x2C04` `movx	A, @DPTR` [E0] | branch `0x2C2C`; next `0x2C08` | 10798 | 9343 | `j7es.asm:7702` via `code_3D53` | `30 E2 24` / match |
| `0x2C08` / `BB_2C08` | `JNB bit 0x5C,0x2C2C` | `0x2C05` `jnb	ACC.2, code_3D7E` [30 E2 24] | branch `0x2C2C`; next `0x2C0B` | 10799 | 9344 | `j7es.asm:7703` via `code_3D53` | `30 5C 21` / match |
| `0x2C0B` / `BB_2C0B` | `JB bit 0x62,0x2C2C` | `0x2C08` `jnb	RAM_2B.4, code_3D7E` [30 5C 21] | branch `0x2C2C`; next `0x2C0E` | 10800 | 9345 | `j7es.asm:7704` via `code_3D53` | `20 62 1E` / match |
| `0x2C0E` / `BB_2C0E` | `JNB bit 0x4F,0x2C2C` | `0x2C0B` `jb	RAM_2C.2, code_3D7E` [20 62 1E] | branch `0x2C2C`; next `0x2C11` | 10801 | 9346 | `j7es.asm:7705` via `code_3D53` | `30 4F 1B` / match |
| `0x2C11` / `BB_2C11` | `JNB bit 0x49,0x2C31` | `0x2C0E` `jnb	RAM_29.7, code_3D7E` [30 4F 1B] | branch `0x2C31`; next `0x2C14` | 10802 | 9347 | `j7es.asm:7706` via `code_3D53` | `30 49 1D` / match |
| `0x2C20` / `BB_2C14` | `JZ 0x2C23` | `0x2C1F` `inc	A` [04] | branch `0x2C23`; next `0x2C22` | 10810 | 9355 | `j7es.asm:7714` via `code_3D53` | `60 01` / match |
| `0x2C23` / `BB_2C23` | `CJNE A,0xF0,0x2C26` | `0x2C22` `movx	@DPTR, A` [F0] | branch `0x2C26`; next `0x2C26` | 10814 | 9359 | `j7es.asm:7718` via `code_3D75` | `B5 F0 00` / match |
| `0x2C26` / `BB_2C26` | `JC 0x2C31` | `0x2C23` `cjne	A, B, code_3D78` [B5 F0 00] | branch `0x2C31`; next `0x2C28` | 10825 | 9362 | `j7es.asm:7721` via `code_3D78` | `40 09` / match |
| `0x2C31` / `BB_2C31` | `JB bit 0x62,0x2C48` | `0x2C30` `movx	@DPTR, A` [F0] | branch `0x2C48`; next `0x2C34` | 10838 | 9375 | `j7es.asm:7734` via `code_3D83` | `20 62 14` / match |
| `0x2C39` / `BB_2C34` | `CJNE A,0x49,0x2C3C` | `0x2C38` `movc	A, @A+DPTR` [93] | branch `0x2C3C`; next `0x2C3C` | 10842 | 9379 | `j7es.asm:7738` via `code_3D83` | `B5 49 00` / match |
| `0x2C44` / `BB_2C3C` | `JNC 0x2C48` | `0x2C42` `anl	C, /ACC.0` [B0 E0] | branch `0x2C48`; next `0x2C46` | 10849 | 9386 | `j7es.asm:7745` via `code_3D8E` | `50 02` / match |
| `0x2C4C` / `BB_2C48` | `JC 0x2CAF` | `0x2C4A` `orl	C, RAM_24.5` [72 25] | branch `0x2CAF`; next `0x2C4E` | 10858 | 9395 | `j7es.asm:7754` via `code_3D9A` | `40 61` / match |
| `0x2C5E` / `BB_2C4E` | `JC 0x2CBC` | `0x2C5C` `subb	A, B` [95 F0] | branch `0x2CBC`; next `0x2C60` | 10869 | 9406 | `j7es.asm:7765` via `code_3D9A` | `40 5C` / match |
| `0x2C6B` / `BB_2C60` | `JNC 0x2CBC` | `0x2C69` `subb	A, B` [95 F0] | branch `0x2CBC`; next `0x2C6D` | 10877 | 9414 | `j7es.asm:7773` via `code_3D9A` | `50 4F` / match |
| `0x2C74` / `BB_2C6D` | `JC 0x2C8F` | `0x2C73` `subb	A, R1` [99] | branch `0x2C8F`; next `0x2C76` | 10891 | 9420 | `j7es.asm:7779` via `code_3D9A` | `40 19` / match |
| `0x2C88` / `BB_2C76` | `JNC 0x2C91` | `0x2C86` `subb	A, B` [95 F0] | branch `0x2C91`; next `0x2C8A` | 10903 | 9432 | `j7es.asm:7791` via `code_3D9A` | `50 07` / match |
| `0x2CA4` / `BB_2CA1` | `JNC 0x2CA8` | `0x2CA2` `subb	A, B` [95 F0] | branch `0x2CA8`; next `0x2CA6` | 10925 | 9454 | `j7es.asm:7813` via `code_3DE3` | `50 02` / match |
| `0x2CBC` / `BB_2CBC` | `JB bit 0x54,0x2CCD` | `0x2CBB` `movx	@DPTR, A` [F0] | branch `0x2CCD`; next `0x2CBF` | 10954 | 9475 | `j7es.asm:7834` via `code_3E0E` | `20 54 0E` / match |
| `0x2CE0` / `BB_2CD0` | `CJNE A,#0x32,0x2D35` | `0x2CDF` `movx	@DPTR, A` [F0] | branch `0x2D35`; next `0x2CE3` | 10980 | 9500 | `j7es.asm:7859` via `code_3E22` | `B4 32 52` / match |
| `0x2CE5` / `BB_2CE3` | `JNB bit 0x4F,0x2CEB` | `0x2CE4` `movx	@DPTR, A` [F0] | branch `0x2CEB`; next `0x2CE8` | 10983 | 9503 | `j7es.asm:7862` via `code_3E22` | `30 4F 03` / match |
| `0x2CED` / `BB_2CEB` | `JB bit 0x58,0x2CF8` | `0x2CEB` `setb	RAM_29.1` [D2 49] | branch `0x2CF8`; next `0x2CF0` | 10988 | 9508 | `j7es.asm:7867` via `code_40D0` | `20 58 08` / match |
| `0x2CF5` / `BB_2CF0` | `JZ 0x2CF8` | `0x2CF4` `inc	A` [04] | branch `0x2CF8`; next `0x2CF7` | 10992 | 9512 | `j7es.asm:7871` via `code_40D0` | `60 01` / match |
| `0x2CFD` / `BB_2CF8` | `JZ 0x2D00` | `0x2CFC` `inc	A` [04] | branch `0x2D00`; next `0x2CFF` | 11000 | 9520 | `j7es.asm:7879` via `code_40DD` | `60 01` / match |
| `0x2D00` / `BB_2D00` | `JNB bit 0x6E,0x2D26` | `0x2CFF` `movx	@DPTR, A` [F0] | branch `0x2D26`; next `0x2D03` | 11004 | 9524 | `j7es.asm:7883` via `code_40E5` | `30 6E 23` / match |
| `0x2D11` / `BB_2D03` | `JNC 0x2D14` | `0x2D0F` `subb	A, B` [95 F0] | branch `0x2D14`; next `0x2D13` | 11022 | 9533 | `j7es.asm:7892` via `code_40E5` | `50 01` / match |
| `0x2D1B` / `BB_2D14` | `CJNE A,0xF0,0x2D1E` | `0x2D1A` `movc	A, @A+DPTR` [93] | branch `0x2D1E`; next `0x2D1E` | 11031 | 9541 | `j7es.asm:7900` via `code_40F9` | `B5 F0 00` / match |
| `0x2D1E` / `BB_2D1E` | `JNC 0x2D22` | `0x2D1B` `cjne	A, B, code_4103` [B5 F0 00] | branch `0x2D22`; next `0x2D20` | 11034 | 9544 | `j7es.asm:7903` via `code_4103` | `50 02` / match |
| `0x2D2C` / `BB_2D26` | `CJNE A,#0x3C,0x2D35` | `0x2D2B` `movx	@DPTR, A` [F0] | branch `0x2D35`; next `0x2D2F` | 11046 | 9556 | `j7es.asm:7915` via `code_410B` | `B4 3C 06` / match |
| `0x2D35` / `BB_2D35` | `JNB bit 0x49,0x2D40` | `0x2D33` `clr	RAM_22.5` [C2 15] | branch `0x2D40`; next `0x2D38` | 11056 | 9566 | `j7es.asm:7925` via `code_411A` | `30 49 08` / match |
| `0x2D3D` / `BB_2D38` | `JZ 0x2D40` | `0x2D3C` `inc	A` [04] | branch `0x2D40`; next `0x2D3F` | 11060 | 9570 | `j7es.asm:7929` via `code_411A` | `60 01` / match |
| `0x2D40` / `BB_2D40` | `JNB bit 0x49,0x2D4E` | `0x2D3F` `movx	@DPTR, A` [F0] | branch `0x2D4E`; next `0x2D43` | 11065 | 9575 | `j7es.asm:7934` via `code_4125` | `30 49 0B` / match |
| `0x2D43` / `BB_2D43` | `JB bit 0x53,0x2D4E` | `0x2D40` `jnb	RAM_29.1, code_4133` [30 49 0B] | branch `0x2D4E`; next `0x2D46` | 11066 | 9576 | `j7es.asm:7935` via `code_4125` | `20 53 08` / match |
| `0x2D4B` / `BB_2D46` | `JZ 0x2D4E` | `0x2D4A` `inc	A` [04] | branch `0x2D4E`; next `0x2D4D` | 11070 | 9580 | `j7es.asm:7939` via `code_4125` | `60 01` / match |
| `0x2D4E` / `BB_2D4E` | `JB bit 0x4D,0x2DA1` | `0x2D4D` `movx	@DPTR, A` [F0] | branch `0x2DA1`; next `0x2D51` | 11085 | 9587 | `j7es.asm:7946` via `code_4133` | `20 4D 50` / match |
| `0x2D51` / `BB_2D51` | `JB bit 0x4C,0x2D5E` | `0x2D4E` `jb	RAM_29.5, code_418F` [20 4D 50] | branch `0x2D5E`; next `0x2D54` | 11086 | 9588 | `j7es.asm:7947` via `code_4133` | `20 4C 0A` / match |
| `0x2D6E` / `BB_2D5E` | `JC 0x2D8A` | `0x2D6C` `subb	A, B` [95 F0] | branch `0x2D8A`; next `0x2D70` | 11105 | 9607 | `j7es.asm:7966` via `code_4143` | `40 1A` / match |
| `0x2D97` / `BB_2D97` | `CJNE A,0x00,0x2D9A` | `0x2D94` `lcall	READ_ADC` [12 AE 83] | branch `0x2D9A`; next `0x2D9A` | 11129 | 9631 | `j7es.asm:7990` via `code_4178` | `B5 00 00` / match |
| `0x2D9A` / `BB_2D9A` | `JC 0x2D9E` | `0x2D97` `cjne	A, RAM_0, code_4188` [B5 00 00] | branch `0x2D9E`; next `0x2D9C` | 11132 | 9634 | `j7es.asm:7993` via `code_4188` | `40 02` / match |
| `0x2DA1` / `BB_2DA1` | `JB bit 0x4C,0x2DA6` | `0x2D9E` `ljmp	code_42E0` [02 2E 88] | branch `0x2DA6`; next `0x2DA4` | 11149 | 9643 | `j7es.asm:8002` via `code_418F` | `20 4C 02` / match |
| `0x2DB6` / `BB_2DA6` | `JC 0x2D8A` | `0x2DB4` `subb	A, B` [95 F0] | branch `0x2D8A`; next `0x2DB8` | 11164 | 9658 | `j7es.asm:8017` via `code_4194` | `40 D2` / match |
| `0x2DBE` / `BB_2DB8` | `JZ 0x2DCC` | `0x2DBD` `movx	A, @DPTR` [E0] | branch `0x2DCC`; next `0x2DC0` | 11173 | 9667 | `j7es.asm:8026` via `code_41D5` | `60 0C` / match |
| `0x2DE8` / `BB_2DDD` | `CJNE A,#0xFF,0x2DDD` | `0x2DE6` `mov	A, DPH` [E5 83] | branch `0x2DDD`; next `0x2DEB` | 11200 | 9694 | `j7es.asm:8053` via `code_41FA` | `B4 FF F2` / match |
| `0x2DF9` / `BB_2DF0` | `DJNZ R2,0x2DF0` | `0x2DF8` `inc	DPTR` [A3] | branch `0x2DF0`; next `0x2DFB` | 11221 | 9707 | `j7es.asm:8066` via `code_420D` | `DA F5` / match |
| `0x2E11` / `BB_2E11` | `CJNE A,0x00,0x2E14` | `0x2E0E` `lcall	READ_ADC` [12 AE 83] | branch `0x2E14`; next `0x2E14` | 11234 | 9720 | `j7es.asm:8079` via `code_420D` | `B5 00 00` / match |
| `0x2E14` / `BB_2E14` | `JC 0x2E19` | `0x2E11` `cjne	A, RAM_0, code_4231` [B5 00 00] | branch `0x2E19`; next `0x2E16` | 11237 | 9723 | `j7es.asm:8082` via `code_4231` | `40 03` / match |
| `0x2E2F` / `BB_2E2F` | `DJNZ R4,0x2E2F` | `0x2E2D` `mov	R4, #0` [7C 00] | branch `0x2E2F`; next `0x2E31` | 11259 | 9745 | `j7es.asm:8104` via `code_4287` | `DC FE` / match |
| `0x2E31` / `BB_2E31` | `DJNZ R3,0x2E2F` | `0x2E2F` `djnz	R4, code_4287` [DC FE] | branch `0x2E2F`; next `0x2E33` | 11260 | 9746 | `j7es.asm:8105` via `code_4287` | `DB FC` / match |
| `0x2E44` / `BB_2E44` | `CJNE A,0x00,0x2E47` | `0x2E41` `lcall	READ_ADC` [12 AE 83] | branch `0x2E47`; next `0x2E47` | 11277 | 9755 | `j7es.asm:8114` via `code_4287` | `B5 00 00` / match |
| `0x2E47` / `BB_2E47` | `JC 0x2E4C` | `0x2E44` `cjne	A, RAM_0, code_429F` [B5 00 00] | branch `0x2E4C`; next `0x2E49` | 11280 | 9758 | `j7es.asm:8117` via `code_429F` | `40 03` / match |
| `0x2E52` / `BB_2E4C` | `CJNE A,#0x32,0x2E2B` | `0x2E51` `movx	@DPTR, A` [F0] | branch `0x2E2B`; next `0x2E55` | 11289 | 9767 | `j7es.asm:8126` via `code_42A4` | `B4 32 D6` / match |
| `0x2E64` / `BB_2E55` | `JZ 0x2E67` | `0x2E63` `inc	A` [04] | branch `0x2E67`; next `0x2E66` | 11300 | 9777 | `j7es.asm:8136` via `code_42A4` | `60 01` / match |
| `0x2E6A` / `BB_2E67` | `JC 0x2E2B` | `0x2E68` `subb	A, B` [95 F0] | branch `0x2E2B`; next `0x2E6C` | 11306 | 9783 | `j7es.asm:8142` via `code_42BF` | `40 BF` / match |
| `0x2E8E` / `BB_2E88` | `JNZ 0x2E99` | `0x2E8C` `xrl	A, #CAPTURE_KTWATUOZ_MODE` [64 0D] | branch `0x2E99`; next `0x2E90` | 11352 | 9820+2 | `—` via `code_42E0` | `70 09` / match |
| `0x2E9F` / `BB_2E9F` | `JNB bit 0x04,0x2EC5` | `0x2E9E` `movc	A, @A+DPTR` [93] | branch `0x2EC5`; next `0x2EA2` | 11364 | 9832 | `j7es.asm:8175` via `code_42E0` | `30 04 23` / match |
| `0x2EB0` / `BB_2EA2` | `JNZ 0x2EBB` | `0x2EAE` `xrl	A, #CAPTURE_KTAIRUOZ_MODE` [64 0E] | branch `0x2EBB`; next `0x2EB2` | 11388 | 9855+2 | `—` via `code_42E0` | `70 09` / match |
| `0x2EC9` / `BB_2EC5` | `JB bit 0x4D,0x2F2F` | `0x2EC8` `movx	@DPTR, A` [F0] | branch `0x2F2F`; next `0x2ECC` | 11414 | 9873 | `j7es.asm:8200` via `code_42E2` | `20 4D 63` / match |
| `0x2ECC` / `BB_2ECC` | `JB bit 0x56,0x2F29` | `0x2EC9` `jb	RAM_29.5, code_4369` [20 4D 63] | branch `0x2F29`; next `0x2ECF` | 11415 | 9874 | `j7es.asm:8201` via `code_42E2` | `20 56 5A` / match |
| `0x2ECF` / `BB_2ECF` | `JNB bit 0x58,0x2F26` | `0x2ECC` `jb	RAM_2A.6, code_4363` [20 56 5A] | branch `0x2F26`; next `0x2ED2` | 11416 | 9875 | `j7es.asm:8202` via `code_42E2` | `30 58 54` / match |
| `0x2ED9` / `BB_2ED2` | `JNZ 0x2EDE` | `0x2ED6` `anl	CMEN, #0F0h` [53 F6 F0] | branch `0x2EDE`; next `0x2EDB` | 11420 | 9879 | `j7es.asm:8206` via `code_42E2` | `70 03` / match |
| `0x2EF2` / `BB_2EDE` | `JZ 0x2EFA` | `0x2EF0` `anl	A, #8` [54 08] | branch `0x2EFA`; next `0x2EF4` | 11435 | 9894 | `j7es.asm:8221` via `code_4315` | `60 06` / match |
| `0x2EF6` / `BB_2EF4` | `JNC 0x2F12` | `0x2EF4` `mov	C, RAM_2E.3` [A2 73] | branch `0x2F12`; next `0x2EF8` | 11437 | 9896 | `j7es.asm:8223` via `code_4315` | `50 1A` / match |
| `0x2F05` / `BB_2EFA` | `JNB bit 0x49,0x2F0C` | `0x2F04` `movx	A, @DPTR` [E0] | branch `0x2F0C`; next `0x2F08` | 11448 | 9907 | `j7es.asm:8234` via `code_4331` | `30 49 04` / match |
| `0x2F09` / `BB_2F08` | `JNZ 0x2F0C` | `0x2F08` `inc	A` [04] | branch `0x2F0C`; next `0x2F0B` | 11450 | 9909 | `j7es.asm:8236` via `code_4331` | `70 01` / match |
| `0x2F10` / `BB_2F0C` | `JC 0x2F1C` | `0x2F0E` `subb	A, B` [95 F0] | branch `0x2F1C`; next `0x2F12` | 11466 | 9917 | `j7es.asm:8244` via `code_4343` | `40 0A` / match |
| `0x2F29` / `BB_2F29` | `JB bit 0x58,0x2F2F` | `0x2F26` `ljmp	code_443F` [02 30 0B] | branch `0x2F2F`; next `0x2F2C` | 11490 | 9941 | `j7es.asm:8268` via `code_4363` | `20 58 03` / match |
| `0x2F5F` / `BB_2F2F` | `JNZ 0x2F6A` | `0x2F5D` `anl	A, #2` [54 02] | branch `0x2F6A`; next `0x2F61` | 11519 | 9970 | `j7es.asm:8297` via `code_4369` | `70 09` / match |
| `0x2F7C` / `BB_2F6A` | `JB bit 0x4C,0x2F87` | `0x2F7B` `movx	@DPTR, A` [F0] | branch `0x2F87`; next `0x2F7F` | 11545 | 9988 | `j7es.asm:8315` via `code_43A4` | `20 4C 08` / match |
| `0x2FCE` / `BB_2FC4` | `JNZ 0x2FDA` | `0x2FCC` `anl	A, #4` [54 04] | branch `0x2FDA`; next `0x2FD0` | 11598 | 10033 | `j7es.asm:8360` via `code_43FE` | `70 0A` / match |
## Область `0x3000..0x3FFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0x3010` / `BB_300B` | `JZ 0x301F` | `0x300F` `setb	C` [D3] | branch `0x301F`; next `0x3012` | 11647 | 10082 | `j7es.asm:8409` via `code_443F` | `60 0D` / match |
| `0x3014` / `BB_3012` | `JC 0x301F` | `0x3012` `mov	C, RAM_2E.3` [A2 73] | branch `0x301F`; next `0x3016` | 11657 | 10084 | `j7es.asm:8411` via `code_443F` | `40 09` / match |
| `0x302B` / `BB_3026` | `JB bit 0xE2,0x3008` | `0x302A` `movc	A, @A+DPTR` [93] | branch `0x3008`; next `0x302E` | 11675 | 10102 | `j7es.asm:8429` via `code_445D` | `20 E2 DA` / match |
| `0x3032` / `BB_302E` | `JNZ 0x3008` | `0x3031` `movx	A, @DPTR` [E0] | branch `0x3008`; next `0x3034` | 11679 | 10106 | `j7es.asm:8433` via `code_445D` | `70 D4` / match |
| `0x3034` / `BB_3034` | `JB bit 0x18,0x3003` | `0x3032` `jnz	code_443C` [70 D4] | branch `0x3003`; next `0x3037` | 11680 | 10107 | `j7es.asm:8434` via `code_445D` | `20 18 CC` / match |
| `0x304D` / `BB_3047` | `JNB bit 0xE0,0x3057` | `0x304C` `movx	A, @DPTR` [E0] | branch `0x3057`; next `0x3050` | 11693 | 10119 | `j7es.asm:8446` via `code_445D` | `30 E0 07` / match |
| `0x306D` / `BB_3057` | `JZ 0x3003` | `0x306C` `movx	@DPTR, A` [F0] | branch `0x3003`; next `0x306F` | 11723 | 10138 | `j7es.asm:8465` via `code_4486` | `60 94` / match |
| `0x307F` / `BB_307D` | `JNB bit 0xE7,0x308B` | `0x307D` `mov	A, RAM_6F` [E5 6F] | branch `0x308B`; next `0x3082` | 11732 | 10147 | `j7es.asm:8474` via `code_4486` | `30 E7 09` / match |
| `0x3085` / `BB_3085` | `JNC 0x308B` | `0x3082` `lcall	ADD_R0R1_R2R3` [12 AF 9D] | branch `0x308B`; next `0x3087` | 11734 | 10149 | `j7es.asm:8476` via `code_4486` | `50 04` / match |
| `0x30DB` / `BB_30B7` | `JB bit 0x44,0x30B7` | `0x30D9` `mov	A, MD5` [E5 EE] | branch `0x30B7`; next `0x30DE` | 11793 | 10200 | `j7es.asm:8509` via `code_44D1` | `20 44 D9` / match |
| `0x30E7` / `BB_30DE` | `JNZ 0x30EC` | `0x30E5` `anl	A, #0Fh` [54 0F] | branch `0x30EC`; next `0x30E9` | 11798 | 10205 | `j7es.asm:8514` via `code_44D1` | `70 03` / match |
| `0x310D` / `BB_310D` | `JB bit 0x0A,0x3117` | `0x310A` `orl	P4, #0Fh` [43 E8 0F] | branch `0x3117`; next `0x3110` | 11821 | 10228 | `j7es.asm:8537` via `code_4527` | `20 0A 07` / match |
| `0x311C` / `BB_311C` | `JNB bit 0x53,0x3149` | `0x311B` `movx	@DPTR, A` [F0] | branch `0x3149`; next `0x311F` | 11833 | 10240 | `j7es.asm:8549` via `code_4536` | `30 53 2A` / match |
| `0x312C` / `BB_311F` | `JNC 0x3145` | `0x312A` `subb	A, B` [95 F0] | branch `0x3145`; next `0x312E` | 11850 | 10248 | `j7es.asm:8557` via `code_4536` | `50 17` / match |
| `0x313C` / `BB_312E` | `JC 0x3157` | `0x313A` `mov	RAM_2A.1, C` [92 51] | branch `0x3157`; next `0x313E` | 11859 | 10257 | `j7es.asm:8566` via `code_4536` | `40 19` / match |
| `0x3149` / `BB_3149` | `JNB bit 0x49,0x3154` | `0x3147` `clr	RAM_2A.1` [C2 51] | branch `0x3154`; next `0x314C` | 11871 | 10269 | `j7es.asm:8578` via `code_4563` | `30 49 08` / match |
| `0x3150` / `BB_314C` | `JZ 0x3154` | `0x314F` `movx	A, @DPTR` [E0] | branch `0x3154`; next `0x3152` | 11874 | 10272 | `j7es.asm:8581` via `code_4563` | `60 02` / match |
| `0x315B` / `BB_3157` | `JNZ 0x3167` | `0x3159` `anl	A, #4` [54 04] | branch `0x3167`; next `0x315D` | 11887 | 10285 | `j7es.asm:8594` via `code_4571` | `70 0A` / match |
| `0x316B` / `BB_3167` | `JNZ 0x3175` | `0x3169` `anl	A, #20h` [54 20] | branch `0x3175`; next `0x316D` | 11897 | 10295 | `j7es.asm:8604` via `code_4585` | `70 08` / match |
| `0x317F` / `BB_317B` | `JZ 0x318C` | `0x317E` `movx	A, @DPTR` [E0] | branch `0x318C`; next `0x3181` | 11916 | 10306 | `j7es.asm:8615` via `code_4593` | `60 0B` / match |
| `0x3186` / `BB_3181` | `JNZ 0x3190` | `0x3184` `anl	A, #0Fh` [54 0F] | branch `0x3190`; next `0x3188` | 11920 | 10310 | `j7es.asm:8619` via `code_4593` | `70 08` / match |
| `0x31A1` / `BB_3193` | `JNB bit 0x59,0x31B6` | `0x319F` `mov	RAM_2B.5, C` [92 5D] | branch `0x31B6`; next `0x31A4` | 11940 | 10330 | `j7es.asm:8639` via `code_45B1` | `30 59 12` / match |
| `0x31BF` / `BB_31B9` | `JNZ 0x31C4` | `0x31BD` `anl	A, #4` [54 04] | branch `0x31C4`; next `0x31C1` | 11960 | 10349 | `j7es.asm:8658` via `code_45D7` | `70 03` / match |
| `0x31C8` / `BB_31C4` | `JNZ 0x31E5` | `0x31C6` `anl	A, #2` [54 02] | branch `0x31E5`; next `0x31CA` | 11966 | 10355 | `j7es.asm:8664` via `code_45E2` | `70 1B` / match |
| `0x31D0` / `BB_31CA` | `JNZ 0x31DB` | `0x31CE` `xrl	A, #CAPTURE_FAZA_MODE` [64 07] | branch `0x31DB`; next `0x31D2` | 11984 | 10364+2 | `—` via `code_45E2` | `70 09` / match |
| `0x31F5` / `BB_31F4` | `JB bit 0x47,0x321B` | `0x31F4` `mov	R2, A` [FA] | branch `0x321B`; next `0x31F8` | 12012 | 10390 | `j7es.asm:8683` via `code_45F2` | `20 47 23` / match |
| `0x3230` / `BB_322F` | `JZ 0x3238` | `0x322F` `mov	A, R1` [E9] | branch `0x3238`; next `0x3232` | 12064 | 10433 | `j7es.asm:8726` via `code_4600` | `60 06` / match |
| `0x3280` / `BB_3257` | `JNB bit 0x04,0x32BD` | `0x327E` `mov	A, #80h` [74 80] | branch `0x32BD`; next `0x3283` | 12124 | 10483 | `j7es.asm:8776` via `code_464B` | `30 04 3A` / match |
| `0x32A6` / `BB_32A3` | `JNC 0x32B4` | `0x32A4` `subb	A, #80h` [94 80] | branch `0x32B4`; next `0x32A8` | 12146 | 10502 | `j7es.asm:8795` via `code_464B` | `50 0C` / match |
| `0x32E7` / `BB_32DF` | `JNC 0x32F5` | `0x32E5` `subb	A, #80h` [94 80] | branch `0x32F5`; next `0x32E9` | 12197 | 10543 | `j7es.asm:8836` via `code_46B8` | `50 0C` / match |
| `0x3307` / `BB_32FE` | `JNC 0x330B` | `0x3305` `add	A, #40h` [24 40] | branch `0x330B`; next `0x3309` | 12221 | 10567 | `j7es.asm:8860` via `code_46F9` | `50 02` / match |
| `0x330B` / `BB_330B` | `JNB bit 0xF7,0x3312` | `0x3309` `inc	B` [05 F0] | branch `0x3312`; next `0x330E` | 12233 | 10571 | `j7es.asm:8864` via `code_4706` | `30 F7 04` / match |
| `0x3323` / `BB_3317` | `JC 0x3328` | `0x3321` `orl	C, RAM_24.5` [72 25] | branch `0x3328`; next `0x3325` | 12250 | 10588 | `j7es.asm:8881` via `code_4712` | `40 03` / match |
| `0x332F` / `BB_332B` | `JNZ 0x3339` | `0x332D` `anl	A, #20h` [54 20] | branch `0x3339`; next `0x3331` | 12256 | 10594 | `j7es.asm:8887` via `code_4720` | `70 08` / match |
| `0x3339` / `BB_3339` | `JNB bit 0x54,0x334D` | `0x3337` `mov	USSM, A` [F5 64] | branch `0x334D`; next `0x333C` | 12264 | 10601 | `j7es.asm:8894` via `code_4731` | `30 54 11` / match |
| `0x3349` / `BB_333C` | `JC 0x334D` | `0x3347` `subb	A, B` [95 F0] | branch `0x334D`; next `0x334B` | 12273 | 10609 | `j7es.asm:8902` via `code_4731` | `40 02` / match |
| `0x3350` / `BB_334D` | `JNB bit 0x59,0x3356` | `0x334D` `mov	DPTR, #8AC0h` [90 8A C0] | branch `0x3356`; next `0x3353` | 12280 | 10615 | `j7es.asm:8908` via `code_4745` | `30 59 03` / match |
| `0x3360` / `BB_3356` | `JC 0x3365` | `0x335E` `subb	A, B` [95 F0] | branch `0x3365`; next `0x3362` | 12298 | 10624 | `j7es.asm:8917` via `code_475D` | `40 03` / match |
| `0x336B` / `BB_3365` | `JNZ 0x3391` | `0x3369` `anl	A, #4` [54 04] | branch `0x3391`; next `0x336D` | 12307 | 10633 | `j7es.asm:8926` via `code_476F` | `70 24` / match |
| `0x337B` / `BB_336D` | `JNZ 0x3386` | `0x3379` `xrl	A, #CAPTURE_UOZ_XX_MODE` [64 01] | branch `0x3386`; next `0x337D` | 12320 | 10646+3 | `—` via `code_476F` | `70 09` / match |
| `0x3397` / `BB_3391` | `JNZ 0x33A2` | `0x3395` `xrl	A, #CAPTURE_RPM_XX_MODE` [64 02] | branch `0x33A2`; next `0x3399` | 12343 | 10669+2 | `—` via `code_478A` | `70 09` / match |
| `0x33AF` / `BB_33A8` | `JC 0x33B8` | `0x33AD` `subb	A, RPM_XX` [95 53] | branch `0x33B8`; next `0x33B1` | 12367 | 10685 | `j7es.asm:8938` via `code_478A` | `40 07` / match |
| `0x33B1` / `BB_33B1` | `JNB bit 0xE7,0x33BD` | `0x33AF` `jc	code_47A0` [40 07] | branch `0x33BD`; next `0x33B4` | 12368 | 10686 | `j7es.asm:8939` via `code_478A` | `30 E7 09` / match |
| `0x33B8` / `BB_33B8` | `JB bit 0xE7,0x33BD` | `0x33B6` `sjmp	code_47A5` [80 05] | branch `0x33BD`; next `0x33BB` | 12374 | 10692 | `j7es.asm:8945` via `code_47A0` | `20 E7 02` / match |
| `0x33C3` / `BB_33BD` | `JNZ 0x33CC` | `0x33C1` `anl	A, #4` [54 04] | branch `0x33CC`; next `0x33C5` | 12382 | 10700 | `j7es.asm:8953` via `code_47A5` | `70 07` / match |
| `0x33CF` / `BB_33CC` | `JB bit 0x5B,0x33D5` | `0x33CC` `mov	DPTR, #60E9h` [90 60 E9] | branch `0x33D5`; next `0x33D2` | 12391 | 10709 | `j7es.asm:8962` via `code_4803` | `20 5B 03` / match |
| `0x33DB` / `BB_33D5` | `CJNE A,0xF0,0x33DE` | `0x33D9` `mov	A, RPM_1` [E5 54] | branch `0x33DE`; next `0x33DE` | 12399 | 10717 | `j7es.asm:8970` via `code_4814` | `B5 F0 00` / match |
| `0x33E1` / `BB_33DE` | `JNB bit 0x5B,0x33E9` | `0x33DF` `mov	RAM_2B.3, C` [92 5B] | branch `0x33E9`; next `0x33E4` | 12404 | 10722 | `j7es.asm:8975` via `code_4819` | `30 5B 05` / match |
| `0x33ED` / `BB_33E9` | `JNC 0x33F2` | `0x33EB` `orl	C, RAM_24.5` [72 25] | branch `0x33F2`; next `0x33EF` | 12415 | 10733 | `j7es.asm:8986` via `code_4824` | `50 03` / match |
| `0x33F5` / `BB_33F5` | `JB bit 0x53,0x343D` | `0x33F2` `ljmp	code_4EC3` [02 3A 9C] | branch `0x343D`; next `0x33F8` | 12432 | 10742 | `j7es.asm:8995` via `code_4830` | `20 53 45` / match |
| `0x33F8` / `BB_33F8` | `JB bit 0x4F,0x343D` | `0x33F5` `jb	RAM_2A.3, code_4878` [20 53 45] | branch `0x343D`; next `0x33FB` | 12433 | 10743 | `j7es.asm:8996` via `code_4830` | `20 4F 42` / match |
| `0x3406` / `BB_33FB` | `CJNE A,0xF0,0x3409` | `0x3405` `movc	A, @A+DPTR` [93] | branch `0x3409`; next `0x3409` | 12440 | 10750 | `j7es.asm:9003` via `code_4830` | `B5 F0 00` / match |
| `0x3409` / `BB_3409` | `JNC 0x340F` | `0x3406` `cjne	A, B, code_4844` [B5 F0 00] | branch `0x340F`; next `0x340B` | 12443 | 10753 | `j7es.asm:9006` via `code_4844` | `50 04` / match |
| `0x3414` / `BB_340F` | `CJNE A,0xF0,0x3417` | `0x3413` `movc	A, @A+DPTR` [93] | branch `0x3417`; next `0x3417` | 12452 | 10762 | `j7es.asm:9015` via `code_484A` | `B5 F0 00` / match |
| `0x3417` / `BB_3417` | `JNC 0x3427` | `0x3414` `cjne	A, B, code_4852` [B5 F0 00] | branch `0x3427`; next `0x3419` | 12455 | 10765 | `j7es.asm:9018` via `code_4852` | `50 0E` / match |
| `0x341D` / `BB_3419` | `JNB bit 0xE0,0x3427` | `0x341C` `movx	A, @DPTR` [E0] | branch `0x3427`; next `0x3420` | 12458 | 10768 | `j7es.asm:9021` via `code_4852` | `30 E0 07` / match |
| `0x3436` / `BB_342C` | `CJNE A,0xF0,0x3439` | `0x3435` `movx	A, @DPTR` [E0] | branch `0x3439`; next `0x3439` | 12477 | 10787 | `j7es.asm:9040` via `code_4867` | `B5 F0 00` / match |
| `0x3439` / `BB_3439` | `JC 0x343D` | `0x3436` `cjne	A, B, code_4874` [B5 F0 00] | branch `0x343D`; next `0x343B` | 12480 | 10790 | `j7es.asm:9043` via `code_4874` | `40 02` / match |
| `0x343D` / `BB_343D` | `JNB bit 0x00,0x3473` | `0x343B` `setb	RAM_29.7` [D2 4F] | branch `0x3473`; next `0x3440` | 12493 | 10795 | `j7es.asm:9048` via `code_4878` | `30 00 33` / match |
| `0x3440` / `BB_3440` | `JB bit 0x58,0x3473` | `0x343D` `jnb	Hardware.0, code_48AE` [30 00 33] | branch `0x3473`; next `0x3443` | 12494 | 10796 | `j7es.asm:9049` via `code_4878` | `20 58 30` / match |
| `0x344E` / `BB_3443` | `CJNE A,0xF0,0x3451` | `0x344D` `movx	A, @DPTR` [E0] | branch `0x3451`; next `0x3451` | 12501 | 10803 | `j7es.asm:9056` via `code_4878` | `B5 F0 00` / match |
| `0x3451` / `BB_3451` | `JNC 0x3473` | `0x344E` `cjne	A, B, code_488C` [B5 F0 00] | branch `0x3473`; next `0x3453` | 12504 | 10806 | `j7es.asm:9059` via `code_488C` | `50 20` / match |
| `0x3458` / `BB_3453` | `CJNE A,0x49,0x345B` | `0x3457` `movc	A, @A+DPTR` [93] | branch `0x345B`; next `0x345B` | 12509 | 10810 | `j7es.asm:9063` via `code_488C` | `B5 49 00` / match |
| `0x345B` / `BB_345B` | `JNC 0x3473` | `0x3458` `cjne	A, TWAT, code_4896` [B5 49 00] | branch `0x3473`; next `0x345D` | 12512 | 10813 | `j7es.asm:9066` via `code_4896` | `50 16` / match |
| `0x345D` / `BB_345D` | `JB bit 0x4F,0x3463` | `0x345B` `jnc	code_48AE` [50 16] | branch `0x3463`; next `0x3460` | 12513 | 10814 | `j7es.asm:9067` via `code_4896` | `20 4F 03` / match |
| `0x346E` / `BB_3463` | `CJNE A,0xF0,0x3471` | `0x346D` `movx	A, @DPTR` [E0] | branch `0x3471`; next `0x3471` | 12524 | 10825 | `j7es.asm:9078` via `code_489E` | `B5 F0 00` / match |
| `0x3471` / `BB_3471` | `JC 0x3486` | `0x346E` `cjne	A, B, code_48AC` [B5 F0 00] | branch `0x3486`; next `0x3473` | 12527 | 10828 | `j7es.asm:9081` via `code_48AC` | `40 13` / match |
| `0x3486` / `BB_3486` | `JB bit 0x13,0x3490` | `0x3483` `ljmp	code_494A` [02 35 0F] | branch `0x3490`; next `0x3489` | 12553 | 10846 | `j7es.asm:9099` via `code_48C1` | `20 13 07` / match |
| `0x34A0` / `BB_349C` | `JB bit 0xE0,0x34A8` | `0x349F` `movx	A, @DPTR` [E0] | branch `0x34A8`; next `0x34A3` | 12571 | 10864 | `j7es.asm:9117` via `code_48D7` | `20 E0 05` / match |
| `0x34A3` / `BB_34A3` | `JB bit 0x2B,0x34A8` | `0x34A0` `jb	ACC.0, code_48E3` [20 E0 05] | branch `0x34A8`; next `0x34A6` | 12572 | 10865 | `j7es.asm:9118` via `code_48D7` | `20 2B 02` / match |
| `0x34C4` / `BB_34BE` | `JZ 0x3486` | `0x34C3` `movx	@DPTR, A` [F0] | branch `0x3486`; next `0x34C6` | 12593 | 10886 | `j7es.asm:9139` via `code_48E3` | `60 C0` / match |
| `0x34C6` / `BB_34C6` | `JNB bit 0x4E,0x34ED` | `0x34C4` `jz	code_48C1` [60 C0] | branch `0x34ED`; next `0x34C9` | 12594 | 10887 | `j7es.asm:9140` via `code_48E3` | `30 4E 24` / match |
| `0x34D8` / `BB_34C9` | `CJNE A,0xF0,0x34DB` | `0x34D6` `xch	A, B` [C5 F0] | branch `0x34DB`; next `0x34DB` | 12604 | 10897 | `j7es.asm:9150` via `code_48E3` | `B5 F0 00` / match |
| `0x34DB` / `BB_34DB` | `JC 0x350F` | `0x34D8` `cjne	A, B, code_4916` [B5 F0 00] | branch `0x350F`; next `0x34DD` | 12607 | 10900 | `j7es.asm:9153` via `code_4916` | `40 32` / match |
| `0x34F2` / `BB_34ED` | `JZ 0x34F5` | `0x34F1` `inc	A` [04] | branch `0x34F5`; next `0x34F4` | 12631 | 10916 | `j7es.asm:9169` via `code_4928` | `60 01` / match |
| `0x34F9` / `BB_34F5` | `CJNE A,0xF0,0x34FC` | `0x34F8` `movx	A, @DPTR` [E0] | branch `0x34FC`; next `0x34FC` | 12637 | 10922 | `j7es.asm:9175` via `code_4930` | `B5 F0 00` / match |
| `0x34FC` / `BB_34FC` | `JC 0x350F` | `0x34F9` `cjne	A, B, code_4937` [B5 F0 00] | branch `0x350F`; next `0x34FE` | 12640 | 10925 | `j7es.asm:9178` via `code_4937` | `40 11` / match |
| `0x34FE` / `BB_34FE` | `JB bit 0x13,0x3508` | `0x34FC` `jc	code_494A` [40 11] | branch `0x3508`; next `0x3501` | 12641 | 10926 | `j7es.asm:9179` via `code_4937` | `20 13 07` / match |
| `0x3513` / `BB_350F` | `JNZ 0x3555` | `0x3511` `anl	A, #40h` [54 40] | branch `0x3555`; next `0x3515` | 12657 | 10942 | `j7es.asm:9195` via `code_494A` | `70 40` / match |
| `0x3525` / `BB_3515` | `JNZ 0x352F` | `0x3523` `xrl	A, #CAPTURE_RPM_XX_MODE` [64 02] | branch `0x352F`; next `0x3527` | 12672 | 10957+2 | `—` via `code_494A` | `70 08` / match |
| `0x353D` / `BB_3535` | `JNC 0x3543` | `0x353B` `add	A, B` [25 F0] | branch `0x3543`; next `0x353F` | 12694 | 10971 | `j7es.asm:9210` via `code_494A` | `50 04` / match |
| `0x354F` / `BB_3543` | `JNC 0x3559` | `0x354D` `add	A, B` [25 F0] | branch `0x3559`; next `0x3551` | 12707 | 10983 | `j7es.asm:9222` via `code_496E` | `50 08` / match |
| `0x355D` / `BB_3559` | `JB bit 0x6E,0x3567` | `0x355B` `mov	R0, B` [A8 F0] | branch `0x3567`; next `0x3560` | 12720 | 10996 | `j7es.asm:9235` via `code_4984` | `20 6E 07` / match |
| `0x3570` / `BB_356C` | `JNC 0x3574` | `0x356E` `add	A, B` [25 F0] | branch `0x3574`; next `0x3572` | 12736 | 11012 | `j7es.asm:9251` via `code_4997` | `50 02` / match |
| `0x3586` / `BB_3574` | `JNC 0x358A` | `0x3584` `add	A, B` [25 F0] | branch `0x358A`; next `0x3588` | 12758 | 11026 | `j7es.asm:9265` via `code_499F` | `50 02` / match |
| `0x3595` / `BB_358A` | `JNZ 0x35A8` | `0x3593` `anl	A, #40h` [54 40] | branch `0x35A8`; next `0x3597` | 12767 | 11035 | `j7es.asm:9274` via `code_49B5` | `70 11` / match |
| `0x3597` / `BB_3597` | `JNB bit 0x0C,0x35A0` | `0x3595` `jnz	code_49D3` [70 11] | branch `0x35A0`; next `0x359A` | 12768 | 11036 | `j7es.asm:9275` via `code_49B5` | `30 0C 06` / match |
| `0x359A` / `BB_359A` | `JB bit 0x2E,0x35A0` | `0x3597` `jnb	Options.4, code_49CB` [30 0C 06] | branch `0x35A0`; next `0x359D` | 12769 | 11037 | `j7es.asm:9276` via `code_49B5` | `20 2E 03` / match |
| `0x359D` / `BB_359D` | `JNB bit 0x6D,0x35A8` | `0x359A` `jb	RAM_25.6, code_49CB` [20 2E 03] | branch `0x35A8`; next `0x35A0` | 12770 | 11038 | `j7es.asm:9277` via `code_49B5` | `30 6D 08` / match |
| `0x35AB` / `BB_35A8` | `JNC 0x35B2` | `0x35A9` `add	A, B` [25 F0] | branch `0x35B2`; next `0x35AD` | 12784 | 11051 | `j7es.asm:9290` via `code_49D3` | `50 05` / match |
| `0x35AD` / `BB_35AD` | `JB bit 0xF7,0x35B2` | `0x35AB` `jnc	code_49DD` [50 05] | branch `0x35B2`; next `0x35B0` | 12785 | 11052 | `j7es.asm:9291` via `code_49D3` | `20 F7 02` / match |
| `0x35C4` / `BB_35B2` | `JNZ 0x35CF` | `0x35C2` `xrl	A, #CAPTURE_UOZ_XX_MODE` [64 01] | branch `0x35CF`; next `0x35C6` | 12812 | 11071+3 | `—` via `code_49DD` | `70 09` / match |
| `0x35DA` / `BB_35D5` | `JNB bit 0x59,0x360B` | `0x35D8` `mov	UOZXX_2, A` [F5 63] | branch `0x360B`; next `0x35DD` | 12827 | 11086 | `j7es.asm:9301` via `code_49DD` | `30 59 2E` / match |
| `0x35EA` / `BB_35DD` | `JC 0x35F5` | `0x35E8` `subb	A, B` [95 F0] | branch `0x35F5`; next `0x35EC` | 12836 | 11094 | `j7es.asm:9309` via `code_49DD` | `40 09` / match |
| `0x35F5` / `BB_35F5` | `JB bit 0x62,0x3605` | `0x35F2` `ljmp	code_4A7B` [02 36 60] | branch `0x3605`; next `0x35F8` | 12844 | 11102 | `j7es.asm:9317` via `code_4A10` | `20 62 0D` / match |
| `0x3603` / `BB_35F8` | `JNC 0x3608` | `0x3601` `subb	A, B` [95 F0] | branch `0x3608`; next `0x3605` | 12851 | 11109 | `j7es.asm:9324` via `code_4A10` | `50 03` / match |
| `0x360D` / `BB_360B` | `JZ 0x363B` | `0x360B` `mov	A, RAM_6B` [E5 6B] | branch `0x363B`; next `0x360F` | 12863 | 11121 | `j7es.asm:9336` via `code_4A26` | `60 2C` / match |
| `0x361C` / `BB_360F` | `JNC 0x3660` | `0x361A` `subb	A, B` [95 F0] | branch `0x3660`; next `0x361E` | 12880 | 11129 | `j7es.asm:9344` via `code_4A26` | `50 42` / match |
| `0x3629` / `BB_361E` | `JNC 0x362E` | `0x3627` `subb	A, B` [95 F0] | branch `0x362E`; next `0x362B` | 12887 | 11136 | `j7es.asm:9351` via `code_4A26` | `50 03` / match |
| `0x3633` / `BB_362E` | `JNC 0x3638` | `0x3631` `subb	A, #2` [94 02] | branch `0x3638`; next `0x3635` | 12898 | 11147 | `j7es.asm:9362` via `code_4A49` | `50 03` / match |
| `0x3648` / `BB_363B` | `JC 0x364D` | `0x3646` `subb	A, B` [95 F0] | branch `0x364D`; next `0x364A` | 12915 | 11163 | `j7es.asm:9378` via `code_4A56` | `40 03` / match |
| `0x364D` / `BB_364D` | `JB bit 0x62,0x362B` | `0x364A` `ljmp	code_4AC7` [02 36 AC] | branch `0x362B`; next `0x3650` | 12920 | 11168 | `j7es.asm:9383` via `code_4A68` | `20 62 DB` / match |
| `0x365B` / `BB_3650` | `JC 0x362B` | `0x3659` `subb	A, B` [95 F0] | branch `0x362B`; next `0x365D` | 12927 | 11175 | `j7es.asm:9390` via `code_4A68` | `40 CE` / match |
| `0x36B0` / `BB_36AC` | `JB bit 0xE0,0x36BA` | `0x36AF` `movx	A, @DPTR` [E0] | branch `0x36BA`; next `0x36B3` | 12989 | 11227 | `j7es.asm:9442` via `code_4AC7` | `20 E0 07` / match |
| `0x36CC` / `BB_36C4` | `JB bit 0xE0,0x36D6` | `0x36CB` `movx	A, @DPTR` [E0] | branch `0x36D6`; next `0x36CF` | 13017 | 11246 | `j7es.asm:9461` via `code_4ADF` | `20 E0 07` / match |
| `0x36DB` / `BB_36D6` | `JZ 0x36DE` | `0x36DA` `inc	A` [04] | branch `0x36DE`; next `0x36DD` | 13028 | 11257 | `j7es.asm:9472` via `code_4AF1` | `60 01` / match |
| `0x36E5` / `BB_36DE` | `CJNE A,0xF0,0x36E8` | `0x36E4` `movc	A, @A+DPTR` [93] | branch `0x36E8`; next `0x36E8` | 13036 | 11265 | `j7es.asm:9480` via `code_4AF9` | `B5 F0 00` / match |
| `0x36E8` / `BB_36E8` | `JNC 0x36F1` | `0x36E5` `cjne	A, B, code_4B03` [B5 F0 00] | branch `0x36F1`; next `0x36EA` | 13039 | 11268 | `j7es.asm:9483` via `code_4B03` | `50 07` / match |
| `0x36FC` / `BB_36F1` | `CJNE A,0xF0,0x36FF` | `0x36FB` `movx	A, @DPTR` [E0] | branch `0x36FF`; next `0x36FF` | 13053 | 11282 | `j7es.asm:9497` via `code_4B0C` | `B5 F0 00` / match |
| `0x36FF` / `BB_36FF` | `JC 0x3703` | `0x36FC` `cjne	A, B, code_4B1A` [B5 F0 00] | branch `0x3703`; next `0x3701` | 13056 | 11285 | `j7es.asm:9500` via `code_4B1A` | `40 02` / match |
| `0x370B` / `BB_3706` | `JBC bit 0x54,0x3743` | `0x3709` `setb	RAM_2B.1` [D2 59] | branch `0x3743`; next `0x370E` | 13075 | 11296 | `j7es.asm:9511` via `code_4B24` | `10 54 35` / match |
| `0x371D` / `BB_370E` | `JNC 0x3729` | `0x371B` `subb	A, B` [95 F0] | branch `0x3729`; next `0x371F` | 13084 | 11305 | `j7es.asm:9520` via `code_4B24` | `50 0A` / match |
| `0x3729` / `BB_3729` | `JNB bit 0x62,0x3758` | `0x3727` `sjmp	code_4B76` [80 2F] | branch `0x3758`; next `0x372C` | 13093 | 11314 | `j7es.asm:9529` via `code_4B47` | `30 62 2C` / match |
| `0x3734` / `BB_372C` | `CJNE A,0xF0,0x3737` | `0x3732` `mov	A, RPM_XX` [E5 53] | branch `0x3737`; next `0x3737` | 13098 | 11319 | `j7es.asm:9534` via `code_4B47` | `B5 F0 00` / match |
| `0x3737` / `BB_3737` | `JC 0x3758` | `0x3734` `cjne	A, B, code_4B55` [B5 F0 00] | branch `0x3758`; next `0x3739` | 13101 | 11322 | `j7es.asm:9537` via `code_4B55` | `40 1F` / match |
| `0x3750` / `BB_3743` | `JNC 0x3754` | `0x374E` `add	A, B` [25 F0] | branch `0x3754`; next `0x3752` | 13117 | 11338 | `j7es.asm:9553` via `code_4B61` | `50 02` / match |
| `0x3763` / `BB_375E` | `JB bit 0xE0,0x3769` | `0x3762` `movc	A, @A+DPTR` [93] | branch `0x3769`; next `0x3766` | 13141 | 11354 | `j7es.asm:9569` via `code_4B76` | `20 E0 03` / match |
| `0x3785` / `BB_3781` | `JNZ 0x37AF` | `0x3783` `anl	A, #4` [54 04] | branch `0x37AF`; next `0x3787` | 13166 | 11379 | `j7es.asm:9594` via `code_4B8D` | `70 28` / match |
| `0x3793` / `BB_3787` | `CJNE A,0xF0,0x379B` | `0x3791` `add	A, #80h` [24 80] | branch `0x379B`; next `0x3796` | 13173 | 11386 | `j7es.asm:9601` via `code_4B8D` | `B5 F0 05` / match |
| `0x379B` / `BB_379B` | `JNC 0x37A7` | `0x3799` `sjmp	code_4BBE` [80 14] | branch `0x37A7`; next `0x379D` | 13179 | 11392 | `j7es.asm:9607` via `code_4BAA` | `50 0A` / match |
| `0x37AF` / `BB_37AF` | `JB bit 0x06,0x3806` | `0x37AD` `mov	UOZXX_1, A` [F5 62] | branch `0x3806`; next `0x37B2` | 13205 | 11410 | `j7es.asm:9625` via `code_4BBE` | `20 06 54` / match |
| `0x37BE` / `BB_37B2` | `JC 0x3806` | `0x37BC` `subb	A, B` [95 F0] | branch `0x3806`; next `0x37C0` | 13213 | 11418 | `j7es.asm:9633` via `code_4BBE` | `40 46` / match |
| `0x37CE` / `BB_37C0` | `JC 0x37E2` | `0x37CC` `subb	A, B` [95 F0] | branch `0x37E2`; next `0x37D0` | 13222 | 11427 | `ambiguous` via `code_4BBE` | `40 12` / match |
| `0x37DE` / `BB_37D0` | `JC 0x37E2` | `0x37DC` `subb	A, B` [95 F0] | branch `0x37E2`; next `0x37E0` | 13231 | 11436 | `ambiguous` via `code_4BBE` | `40 02` / match |
| `0x37EE` / `BB_37E2` | `JNC 0x3809` | `0x37EC` `subb	A, B` [95 F0] | branch `0x3809`; next `0x37F0` | 13244 | 11449 | `ambiguous` via `code_4BF1` | `50 19` / match |
| `0x37F0` / `BB_37F0` | `JNB bit 0x0C,0x3809` | `0x37EE` `jnc	code_4C1B` [50 19] | branch `0x3809`; next `0x37F3` | 13245 | 11450 | `j7es.asm:9665` via `code_4BF1` | `30 0C 16` / match |
| `0x37F3` / `BB_37F3` | `JB bit 0x2E,0x3809` | `0x37F0` `jnb	Options.4, code_4C1B` [30 0C 16] | branch `0x3809`; next `0x37F6` | 13246 | 11451 | `j7es.asm:9666` via `code_4BF1` | `20 2E 13` / match |
| `0x3804` / `BB_37F6` | `JNC 0x3809` | `0x3802` `subb	A, B` [95 F0] | branch `0x3809`; next `0x3806` | 13263 | 11460 | `ambiguous` via `code_4BF1` | `50 03` / match |
| `0x3816` / `BB_3809` | `JC 0x3806` | `0x3814` `subb	A, B` [95 F0] | branch `0x3806`; next `0x3818` | 13281 | 11478 | `j7es.asm:9693` via `code_4C1B` | `40 EE` / match |
| `0x3827` / `BB_3823` | `JNZ 0x382C` | `0x3825` `anl	A, #4` [54 04] | branch `0x382C`; next `0x3829` | 13296 | 11493 | `j7es.asm:9708` via `code_4C41` | `70 03` / match |
| `0x382E` / `BB_382C` | `CJNE A,#0x02,0x3833` | `0x382C` `mov	A, RAM_6B` [E5 6B] | branch `0x3833`; next `0x3831` | 13301 | 11498 | `j7es.asm:9713` via `code_4C4A` | `B4 02 02` / match |
| `0x3833` / `BB_3833` | `CJNE A,#0x04,0x3848` | `0x3831` `sjmp	code_4C54` [80 03] | branch `0x3848`; next `0x3836` | 13305 | 11502 | `j7es.asm:9717` via `code_4C51` | `B4 04 12` / match |
| `0x3844` / `BB_3836` | `JC 0x3856` | `0x3842` `subb	A, B` [95 F0] | branch `0x3856`; next `0x3846` | 13324 | 11513 | `j7es.asm:9728` via `code_4C54` | `40 10` / match |
| `0x384C` / `BB_3848` | `JNZ 0x3856` | `0x384A` `anl	A, #4` [54 04] | branch `0x3856`; next `0x384E` | 13330 | 11519 | `j7es.asm:9734` via `code_4C66` | `70 08` / match |
| `0x3856` / `BB_3856` | `JNB bit 0x0C,0x38B3` | `0x3854` `mov	UOZXX_1, A` [F5 62] | branch `0x38B3`; next `0x3859` | 13339 | 11527 | `j7es.asm:9742` via `code_4C74` | `30 0C 5A` / match |
| `0x3859` / `BB_3859` | `JB bit 0x2E,0x38B3` | `0x3856` `jnb	Options.4, code_4CD7` [30 0C 5A] | branch `0x38B3`; next `0x385C` | 13340 | 11528 | `j7es.asm:9743` via `code_4C74` | `20 2E 57` / match |
| `0x385E` / `BB_385C` | `CJNE A,#0x02,0x3863` | `0x385C` `mov	A, RAM_6B` [E5 6B] | branch `0x3863`; next `0x3861` | 13342 | 11530 | `j7es.asm:9745` via `code_4C74` | `B4 02 02` / match |
| `0x3863` / `BB_3863` | `CJNE A,#0x03,0x388C` | `0x3861` `sjmp	code_4C84` [80 03] | branch `0x388C`; next `0x3866` | 13347 | 11535 | `j7es.asm:9750` via `code_4C81` | `B4 03 26` / match |
| `0x3874` / `BB_3866` | `JNC 0x38B3` | `0x3872` `subb	A, B` [95 F0] | branch `0x38B3`; next `0x3876` | 13358 | 11546 | `ambiguous` via `code_4C84` | `50 3D` / match |
| `0x3882` / `BB_3876` | `JNC 0x38B3` | `0x3880` `subb	A, B` [95 F0] | branch `0x38B3`; next `0x3884` | 13366 | 11554 | `ambiguous` via `code_4C84` | `50 2F` / match |
| `0x389A` / `BB_388C` | `JNC 0x38AC` | `0x3898` `subb	A, B` [95 F0] | branch `0x38AC`; next `0x389C` | 13391 | 11571 | `ambiguous` via `code_4CAD` | `50 10` / match |
| `0x38A8` / `BB_389C` | `JNC 0x38AC` | `0x38A6` `subb	A, B` [95 F0] | branch `0x38AC`; next `0x38AA` | 13399 | 11579 | `ambiguous` via `code_4CAD` | `50 02` / match |
| `0x38D9` / `BB_38D9` | `JNB bit 0x01,0x394C` | `0x38D6` `lcall	CALC_USSM` [12 AC 11] | branch `0x394C`; next `0x38DC` | 13449 | 11621 | `j7es.asm:9836` via `code_4D09` | `30 01 70` / match |
| `0x38E0` / `BB_38DC` | `JNZ 0x394C` | `0x38DE` `anl	A, #4` [54 04] | branch `0x394C`; next `0x38E2` | 13452 | 11624 | `j7es.asm:9839` via `code_4D09` | `70 6A` / match |
| `0x38EE` / `BB_38E2` | `JC 0x394C` | `0x38EC` `subb	A, B` [95 F0] | branch `0x394C`; next `0x38F0` | 13460 | 11632 | `j7es.asm:9847` via `code_4D09` | `40 5C` / match |
| `0x38F0` / `BB_38F0` | `JNB bit 0x4A,0x38FE` | `0x38EE` `jc	code_4D7D` [40 5C] | branch `0x38FE`; next `0x38F3` | 13461 | 11633 | `j7es.asm:9848` via `code_4D09` | `30 4A 0B` / match |
| `0x38F7` / `BB_38F3` | `JZ 0x38FE` | `0x38F6` `movx	A, @DPTR` [E0] | branch `0x38FE`; next `0x38F9` | 13464 | 11636 | `j7es.asm:9851` via `code_4D09` | `60 05` / match |
| `0x3902` / `BB_38FE` | `JNB bit 0x00,0x3908` | `0x3901` `movx	A, @DPTR` [E0] | branch `0x3908`; next `0x3905` | 13473 | 11645 | `j7es.asm:9860` via `code_4D2A` | `30 00 03` / match |
| `0x3905` / `BB_3905` | `JB bit 0x5F,0x394C` | `0x3902` `jnb	Hardware.0, code_4D34` [30 00 03] | branch `0x394C`; next `0x3908` | 13474 | 11646 | `j7es.asm:9861` via `code_4D2A` | `20 5F 44` / match |
| `0x3908` / `BB_3908` | `JNB bit 0x5E,0x393D` | `0x3905` `jb	RAM_2B.7, code_4D7D` [20 5F 44] | branch `0x393D`; next `0x390B` | 13477 | 11649 | `j7es.asm:9864` via `code_4D34` | `30 5E 32` / match |
| `0x390B` / `BB_390B` | `JNZ 0x3927` | `0x3908` `jnb	RAM_2B.6, code_4D6E` [30 5E 32] | branch `0x3927`; next `0x390D` | 13478 | 11650 | `j7es.asm:9865` via `code_4D34` | `70 1A` / match |
| `0x3911` / `BB_390D` | `JNZ 0x3918` | `0x390F` `anl	A, #4` [54 04] | branch `0x3918`; next `0x3913` | 13481 | 11653 | `j7es.asm:9868` via `code_4D34` | `70 05` / match |
| `0x392B` / `BB_3927` | `JNZ 0x393B` | `0x3929` `anl	A, #4` [54 04] | branch `0x393B`; next `0x392D` | 13500 | 11672 | `j7es.asm:9887` via `code_4D56` | `70 0E` / match |
| `0x393D` / `BB_393D` | `JNZ 0x394C` | `0x393B` `sjmp	code_4D7D` [80 0F] | branch `0x394C`; next `0x393F` | 13522 | 11685 | `j7es.asm:9900` via `code_4D6E` | `70 0D` / match |
| `0x3954` / `BB_394C` | `JNC 0x3961` | `0x3952` `orl	C, RAM_24.5` [72 25] | branch `0x3961`; next `0x3956` | 13537 | 11700 | `j7es.asm:9915` via `code_4D7D` | `50 0B` / match |
| `0x395A` / `BB_3956` | `JNZ 0x3961` | `0x3958` `anl	A, #4` [54 04] | branch `0x3961`; next `0x395C` | 13540 | 11703 | `j7es.asm:9918` via `code_4D7D` | `70 05` / match |
| `0x3966` / `BB_3961` | `JB bit 0xE3,0x39E7` | `0x3965` `movc	A, @A+DPTR` [93] | branch `0x39E7`; next `0x3969` | 13552 | 11715 | `j7es.asm:9930` via `code_4D95` | `20 E3 7E` / match |
| `0x3969` / `BB_3969` | `JNB bit 0x00,0x39E7` | `0x3966` `jb	ACC.3, code_4E16` [20 E3 7E] | branch `0x39E7`; next `0x396C` | 13554 | 11717 | `j7es.asm:9932` via `code_4D95` | `30 00 7B` / match |
| `0x3978` / `BB_396C` | `JC 0x39E7` | `0x3976` `subb	A, B` [95 F0] | branch `0x39E7`; next `0x397A` | 13564 | 11727 | `j7es.asm:9942` via `code_4D9B` | `40 6D` / match |
| `0x3986` / `BB_397A` | `JNC 0x39E7` | `0x3984` `subb	A, B` [95 F0] | branch `0x39E7`; next `0x3988` | 13580 | 11735 | `j7es.asm:9950` via `code_4D9B` | `50 5F` / match |
| `0x3996` / `BB_3988` | `JNC 0x39A1` | `0x3994` `subb	A, B` [95 F0] | branch `0x39A1`; next `0x3998` | 13589 | 11744 | `j7es.asm:9959` via `code_4D9B` | `50 09` / match |
| `0x39AF` / `BB_39A8` | `JC 0x39E7` | `0x39AD` `subb	A, B` [95 F0] | branch `0x39E7`; next `0x39B1` | 13608 | 11763 | `ambiguous` via `code_4DD7` | `40 36` / match |
| `0x39B5` / `BB_39B1` | `JNB bit 0xE0,0x39E7` | `0x39B4` `movx	A, @DPTR` [E0] | branch `0x39E7`; next `0x39B8` | 13611 | 11766 | `j7es.asm:9981` via `code_4DD7` | `30 E0 2F` / match |
| `0x39BE` / `BB_39B8` | `JNB bit 0xE2,0x39E7` | `0x39BD` `movc	A, @A+DPTR` [93] | branch `0x39E7`; next `0x39C1` | 13616 | 11770 | `j7es.asm:9985` via `code_4DD7` | `30 E2 26` / match |
| `0x39D3` / `BB_39C1` | `JC 0x39E7` | `0x39D1` `orl	C, /RAM_29.7` [A0 4F] | branch `0x39E7`; next `0x39D5` | 13626 | 11780 | `ambiguous` via `code_4DD7` | `40 12` / match |
| `0x39D5` / `BB_39D5` | `JB bit 0x59,0x39DE` | `0x39D3` `jc	code_4E16` [40 12] | branch `0x39DE`; next `0x39D8` | 13627 | 11781 | `j7es.asm:9996` via `code_4DD7` | `20 59 06` / match |
| `0x39DB` / `BB_39DB` | `JB bit 0x5A,0x39F3` | `0x39D8` `lcall	code_E924` [12 DE 49] | branch `0x39F3`; next `0x39DE` | 13629 | 11783 | `j7es.asm:9998` via `code_4DD7` | `20 5A 15` / match |
| `0x39E7` / `BB_39E7` | `JB bit 0x59,0x39ED` | `0x39E4` `ljmp	code_4EC3` [02 3A 9C] | branch `0x39ED`; next `0x39EA` | 13647 | 11793 | `j7es.asm:10008` via `code_4E16` | `20 59 03` / match |
| `0x39ED` / `BB_39ED` | `JNB bit 0x59,0x39F3` | `0x39EA` `lcall	code_E924` [12 DE 49] | branch `0x39F3`; next `0x39F0` | 13652 | 11798 | `j7es.asm:10013` via `code_4E1C` | `30 59 03` / match |
| `0x3A03` / `BB_39F3` | `JNC 0x3A06` | `0x3A01` `subb	A, B` [95 F0] | branch `0x3A06`; next `0x3A05` | 13667 | 11812 | `j7es.asm:10027` via `code_4E22` | `50 01` / match |
| `0x3A2F` / `BB_3A2C` | `JB bit 0x5D,0x3A35` | `0x3A2D` `mov	ALF_1, A` [F5 60] | branch `0x3A35`; next `0x3A32` | 13695 | 11838 | `j7es.asm:10053` via `code_4E35` | `20 5D 03` / match |
| `0x3A3C` / `BB_3A35` | `CJNE A,0xF0,0x3A3F` | `0x3A3B` `mov	A, @R0` [E6] | branch `0x3A3F`; next `0x3A3F` | 13714 | 11849 | `j7es.asm:10064` via `code_4E64` | `B5 F0 00` / match |
| `0x3A3F` / `BB_3A3F` | `JC 0x3A43` | `0x3A3C` `cjne	A, B, code_4E6E` [B5 F0 00] | branch `0x3A43`; next `0x3A41` | 13717 | 11852 | `j7es.asm:10067` via `code_4E6E` | `40 02` / match |
| `0x3A45` / `BB_3A43` | `CJNE A,0xF0,0x3A48` | `0x3A44` `mov	A, @R0` [E6] | branch `0x3A48`; next `0x3A48` | 13723 | 11858 | `j7es.asm:10073` via `code_4E72` | `B5 F0 00` / match |
| `0x3A48` / `BB_3A48` | `JC 0x3A4C` | `0x3A45` `cjne	A, B, code_4E77` [B5 F0 00] | branch `0x3A4C`; next `0x3A4A` | 13726 | 11861 | `j7es.asm:10076` via `code_4E77` | `40 02` / match |
| `0x3A4E` / `BB_3A4C` | `CJNE A,0xF0,0x3A51` | `0x3A4D` `mov	A, @R0` [E6] | branch `0x3A51`; next `0x3A51` | 13732 | 11867 | `j7es.asm:10082` via `code_4E7B` | `B5 F0 00` / match |
| `0x3A51` / `BB_3A51` | `JC 0x3A55` | `0x3A4E` `cjne	A, B, code_4E80` [B5 F0 00] | branch `0x3A55`; next `0x3A53` | 13735 | 11870 | `j7es.asm:10085` via `code_4E80` | `40 02` / match |
| `0x3A57` / `BB_3A55` | `CJNE A,#0x1F,0x3A5A` | `0x3A55` `mov	A, B` [E5 F0] | branch `0x3A5A`; next `0x3A5A` | 13740 | 11875 | `j7es.asm:10090` via `code_4E84` | `B4 1F 00` / match |
| `0x3A5A` / `BB_3A5A` | `JC 0x3A5E` | `0x3A57` `cjne	A, #1Fh, code_4E89` [B4 1F 00] | branch `0x3A5E`; next `0x3A5C` | 13743 | 11878 | `j7es.asm:10093` via `code_4E89` | `40 02` / match |
| `0x3A6D` / `BB_3A5E` | `JC 0x3A8F` | `0x3A6B` `subb	A, B` [95 F0] | branch `0x3A8F`; next `0x3A6F` | 13757 | 11891 | `j7es.asm:10106` via `code_4E8D` | `40 20` / match |
| `0x3A7C` / `BB_3A6F` | `CJNE A,0xF0,0x3A7F` | `0x3A7B` `movx	A, @DPTR` [E0] | branch `0x3A7F`; next `0x3A7F` | 13773 | 11899 | `j7es.asm:10114` via `code_4E8D` | `B5 F0 00` / match |
| `0x3A7F` / `BB_3A7F` | `JC 0x3A92` | `0x3A7C` `cjne	A, B, code_4EAE` [B5 F0 00] | branch `0x3A92`; next `0x3A81` | 13776 | 11902 | `j7es.asm:10117` via `code_4EAE` | `40 11` / match |
| `0x3A8D` / `BB_3A81` | `JNC 0x3A90` | `0x3A8B` `subb	A, B` [95 F0] | branch `0x3A90`; next `0x3A8F` | 13784 | 11910 | `j7es.asm:10125` via `code_4EAE` | `50 01` / match |
| `0x3A97` / `BB_3A92` | `JB bit 0xE3,0x3A9C` | `0x3A96` `movc	A, @A+DPTR` [93] | branch `0x3A9C`; next `0x3A9A` | 13796 | 11922 | `j7es.asm:10137` via `code_4EC1` | `20 E3 02` / match |
| `0x3A9E` / `BB_3A9C` | `JNB bit 0x03,0x3AE4` | `0x3A9C` `clr	RAM_2C.5` [C2 65] | branch `0x3AE4`; next `0x3AA1` | 13805 | 11931 | `j7es.asm:10146` via `code_4EC3` | `30 03 43` / match |
| `0x3AA1` / `BB_3AA1` | `JNB bit 0x5D,0x3AE4` | `0x3A9E` `jnb	Hardware.3, code_4EEB` [30 03 43] | branch `0x3AE4`; next `0x3AA4` | 13806 | 11932 | `j7es.asm:10147` via `code_4EC3` | `30 5D 40` / match |
| `0x3AA8` / `BB_3AA4` | `JC 0x3AE4` | `0x3AA6` `orl	C, RAM_24.6` [72 26] | branch `0x3AE4`; next `0x3AAA` | 13809 | 11935 | `j7es.asm:10150` via `code_4EC3` | `40 3A` / match |
| `0x3AAF` / `BB_3AAA` | `CJNE A,0x49,0x3AB2` | `0x3AAE` `movc	A, @A+DPTR` [93] | branch `0x3AB2`; next `0x3AB2` | 13814 | 11940 | `j7es.asm:10155` via `code_4EC3` | `B5 49 00` / match |
| `0x3AB2` / `BB_3AB2` | `JNC 0x3AE4` | `0x3AAF` `cjne	A, TWAT, code_4ED7` [B5 49 00] | branch `0x3AE4`; next `0x3AB4` | 13816 | 11942 | `j7es.asm:10157` via `code_4ED7` | `50 30` / match |
| `0x3AB8` / `BB_3AB4` | `JNB bit 0xE5,0x3AC0` | `0x3AB7` `movx	A, @DPTR` [E0] | branch `0x3AC0`; next `0x3ABB` | 13820 | 11946 | `j7es.asm:10161` via `code_4ED7` | `30 E5 05` / match |
| `0x3AC7` / `BB_3AC3` | `JNB bit 0x65,0x3ACF` | `0x3AC6` `movx	A, @DPTR` [E0] | branch `0x3ACF`; next `0x3ACA` | 13844 | 11962 | `j7es.asm:10177` via `code_4EE8` | `30 65 05` / match |
| `0x3AD2` / `BB_3ACF` | `JNZ 0x3AD7` | `0x3ACF` `mov	DPTR, #0F9B6h` [90 F9 B6] | branch `0x3AD7`; next `0x3AD4` | 13854 | 11972 | `j7es.asm:10187` via `code_4EEA` | `70 03` / match |
| `0x3AF8` / `BB_3AE7` | `JNC 0x3AFD` | `0x3AF6` `subb	A, ALF_1` [95 60] | branch `0x3AFD`; next `0x3AFA` | 13886 | 12003 | `j7es.asm:10218` via `code_4EEB` | `50 03` / match |
| `0x3B01` / `BB_3AFD` | `JNZ 0x3B07` | `0x3B00` `movx	A, @DPTR` [E0] | branch `0x3B07`; next `0x3B03` | 13900 | 12009 | `j7es.asm:10224` via `code_4F04` | `70 04` / match |
| `0x3B07` / `BB_3B07` | `JNB bit 0x49,0x3B0C` | `0x3B05` `sjmp	code_4FA7` [80 14] | branch `0x3B0C`; next `0x3B0A` | 13905 | 12014 | `j7es.asm:10229` via `code_4F05` | `30 49 02` / match |
| `0x3B16` / `BB_3B0C` | `JNC 0x3B19` | `0x3B14` `subb	A, ALF_1` [95 60] | branch `0x3B19`; next `0x3B18` | 13916 | 12025 | `j7es.asm:10240` via `code_4F06` | `50 01` / match |
| `0x3B35` / `BB_3B1B` | `JNC 0x3B3A` | `0x3B34` `mov	R1, A` [F9] | branch `0x3B3A`; next `0x3B37` | 13940 | 12048 | `j7es.asm:10263` via `code_4FA7` | `50 03` / match |
| `0x3B47` / `BB_3B43` | `JNZ 0x3B4F` | `0x3B45` `anl	A, #1` [54 01] | branch `0x3B4F`; next `0x3B49` | 13964 | 12064 | `j7es.asm:10279` via `code_4F2C` | `70 06` / match |
| `0x3B4F` / `BB_3B4F` | `JB bit 0x1D,0x3BB7` | `0x3B4C` `mov	ALF_2, ALF_1` [85 60 61] | branch `0x3BB7`; next `0x3B52` | 13970 | 12070 | `j7es.asm:10285` via `code_4F38` | `20 1D 65` / match |
| `0x3B52` / `BB_3B52` | `JB bit 0x25,0x3BB7` | `0x3B4F` `jb	RAM_23.5, code_4F86` [20 1D 65] | branch `0x3BB7`; next `0x3B55` | 13971 | 12071 | `j7es.asm:10286` via `code_4F38` | `20 25 62` / match |
| `0x3B55` / `BB_3B55` | `JB bit 0x1E,0x3BB7` | `0x3B52` `jb	RAM_24.5, code_4F86` [20 25 62] | branch `0x3BB7`; next `0x3B58` | 13972 | 12072 | `j7es.asm:10287` via `code_4F38` | `20 1E 5F` / match |
| `0x3B58` / `BB_3B58` | `JB bit 0x26,0x3BB7` | `0x3B55` `jb	RAM_23.6, code_4F86` [20 1E 5F] | branch `0x3BB7`; next `0x3B5B` | 13973 | 12073 | `j7es.asm:10288` via `code_4F38` | `20 26 5C` / match |
| `0x3B5B` / `BB_3B5B` | `JB bit 0x1C,0x3BB7` | `0x3B58` `jb	RAM_24.6, code_4F86` [20 26 5C] | branch `0x3BB7`; next `0x3B5E` | 13974 | 12074 | `j7es.asm:10289` via `code_4F38` | `20 1C 59` / match |
| `0x3B5E` / `BB_3B5E` | `JB bit 0x24,0x3BB7` | `0x3B5B` `jb	RAM_23.4, code_4F86` [20 1C 59] | branch `0x3BB7`; next `0x3B61` | 13975 | 12075 | `j7es.asm:10290` via `code_4F38` | `20 24 56` / match |
| `0x3B65` / `BB_3B61` | `JB bit 0xE7,0x3BB7` | `0x3B64` `movx	A, @DPTR` [E0] | branch `0x3BB7`; next `0x3B68` | 13978 | 12078 | `j7es.asm:10293` via `code_4F38` | `20 E7 4F` / match |
| `0x3B6D` / `BB_3B68` | `JNB bit 0xE3,0x3B75` | `0x3B6C` `movc	A, @A+DPTR` [93] | branch `0x3B75`; next `0x3B70` | 13983 | 12083 | `j7es.asm:10298` via `code_4F38` | `30 E3 05` / match |
| `0x3B75` / `BB_3B75` | `JB bit 0x2B,0x3BB7` | `0x3B73` `sjmp	code_4F50` [80 0C] | branch `0x3BB7`; next `0x3B78` | 13988 | 12088 | `j7es.asm:10303` via `code_4F40` | `20 2B 3F` / match |
| `0x3B78` / `BB_3B78` | `JB bit 0x2C,0x3BB7` | `0x3B75` `jb	RAM_25.3, code_4F86` [20 2B 3F] | branch `0x3BB7`; next `0x3B7B` | 13989 | 12089 | `j7es.asm:10304` via `code_4F40` | `20 2C 3C` / match |
| `0x3B7B` / `BB_3B7B` | `JB bit 0x2D,0x3BB7` | `0x3B78` `jb	RAM_25.4, code_4F86` [20 2C 3C] | branch `0x3BB7`; next `0x3B7E` | 13990 | 12090 | `j7es.asm:10305` via `code_4F40` | `20 2D 39` / match |
| `0x3B7E` / `BB_3B7E` | `JNB bit 0x00,0x3BB7` | `0x3B7B` `jb	RAM_25.5, code_4F86` [20 2D 39] | branch `0x3BB7`; next `0x3B81` | 13991 | 12091 | `j7es.asm:10306` via `code_4F40` | `30 00 36` / match |
| `0x3B8F` / `BB_3B81` | `JNB bit 0xE5,0x3B97` | `0x3B8E` `movc	A, @A+DPTR` [93] | branch `0x3B97`; next `0x3B92` | 14004 | 12103 | `j7es.asm:10318` via `code_4F50` | `30 E5 05` / match |
| `0x3B9D` / `BB_3B9D` | `JNB bit 0x5C,0x3BB9` | `0x3B9A` `lcall	GET_3D_RAM_VALUE` [12 B0 AA] | branch `0x3BB9`; next `0x3BA0` | 14014 | 12113 | `j7es.asm:10328` via `code_4F51` | `30 5C 19` / match |
| `0x3BA4` / `BB_3BA0` | `JB bit 0xE7,0x3BAF` | `0x3BA2` `mov	A, RAM_6E` [E5 6E] | branch `0x3BAF`; next `0x3BA7` | 14025 | 12116 | `j7es.asm:10331` via `code_4F51` | `20 E7 08` / match |
| `0x3BA9` / `BB_3BA7` | `JNC 0x3BB9` | `0x3BA7` `add	A, B` [25 F0] | branch `0x3BB9`; next `0x3BAB` | 14027 | 12118 | `j7es.asm:10333` via `code_4F51` | `50 0E` / match |
| `0x3BB1` / `BB_3BAF` | `JC 0x3BB9` | `0x3BAF` `add	A, B` [25 F0] | branch `0x3BB9`; next `0x3BB3` | 14034 | 12125 | `j7es.asm:10340` via `code_4F7E` | `40 06` / match |
| `0x3BC6` / `BB_3BC0` | `JNZ 0x3BCB` | `0x3BC4` `anl	A, #10h` [54 10] | branch `0x3BCB`; next `0x3BC8` | 14054 | 12145 | `j7es.asm:10360` via `code_4F8F` | `70 03` / match |
| `0x3BCB` / `BB_3BCB` | `JB bit 0x59,0x3BD4` | `0x3BC8` `mov	RAM_6F,	B` [85 F0 6F] | branch `0x3BD4`; next `0x3BCE` | 14059 | 12150 | `j7es.asm:10365` via `code_4F9A` | `20 59 06` / match |
| `0x3BD0` / `BB_3BCE` | `JNZ 0x3BD4` | `0x3BCE` `mov	A, RAM_6B` [E5 6B] | branch `0x3BD4`; next `0x3BD2` | 14061 | 12152 | `j7es.asm:10367` via `code_4F9A` | `70 02` / match |
| `0x3BDE` / `BB_3BD4` | `JNZ 0x3BE8` | `0x3BDC` `xrl	A, #CAPTURE_TINJ_MODE` [64 0A] | branch `0x3BE8`; next `0x3BE0` | 14077 | 12167+2 | `—` via `code_4FA3` | `70 08` / match |
| `0x3C01` / `BB_3BFC` | `JNB bit 0xE0,0x3C0A` | `0x3C00` `movc	A, @A+DPTR` [93] | branch `0x3C0A`; next `0x3C04` | 14112 | 12194 | `j7es.asm:10395` via `code_4FBB` | `30 E0 06` / match |
| `0x3C0F` / `BB_3C0D` | `JB bit 0xE2,0x3C1D` | `0x3C0D` `mov	A, DEV_FLAGS` [E5 7A] | branch `0x3C1D`; next `0x3C12` | 14121 | 12203 | `j7es.asm:10404` via `code_4FC0` | `20 E2 0B` / match |
| `0x3C12` / `BB_3C12` | `JNB bit 0xE3,0x3C1D` | `0x3C0F` `jb	ACC.2, code_4FCF` [20 E2 0B] | branch `0x3C1D`; next `0x3C15` | 14122 | 12204 | `j7es.asm:10405` via `code_4FC0` | `30 E3 08` / match |
| `0x3C1F` / `BB_3C1D` | `JNB bit 0xE7,0x3C23` | `0x3C1D` `mov	A, UOZXX_1` [E5 62] | branch `0x3C23`; next `0x3C22` | 14131 | 12213 | `j7es.asm:10414` via `code_4FCF` | `30 E7 01` / match |
| `0x3C34` / `BB_3C23` | `JNC 0x3C38` | `0x3C32` `subb	A, B` [95 F0] | branch `0x3C38`; next `0x3C36` | 14144 | 12226 | `j7es.asm:10427` via `code_4FD5` | `50 02` / match |
| `0x3C3F` / `BB_3C3F` | `JNB bit 0x4B,0x3C8F` | `0x3C3C` `lcall	code_B73C` [12 B8 62] | branch `0x3C8F`; next `0x3C42` | 14160 | 12234 | `j7es.asm:10435` via `code_4FEA` | `30 4B 4D` / match |
| `0x3C42` / `BB_3C42` | `JB bit 0x59,0x3C8F` | `0x3C3F` `jnb	RAM_29.3, code_5041` [30 4B 4D] | branch `0x3C8F`; next `0x3C45` | 14161 | 12235 | `j7es.asm:10436` via `code_4FEA` | `20 59 4A` / match |
| `0x3C49` / `BB_3C45` | `JNZ 0x3C8F` | `0x3C47` `anl	A, #4` [54 04] | branch `0x3C8F`; next `0x3C4B` | 14164 | 12238 | `j7es.asm:10439` via `code_4FEA` | `70 44` / match |
| `0x3C57` / `BB_3C4B` | `JZ 0x3C5D` | `0x3C56` `inc	A` [04] | branch `0x3C5D`; next `0x3C59` | 14172 | 12246 | `j7es.asm:10447` via `code_4FEA` | `60 04` / match |
| `0x3C5D` / `BB_3C5D` | `CJNE A,0xF0,0x3C60` | `0x3C5C` `movx	@DPTR, A` [F0] | branch `0x3C60`; next `0x3C60` | 14177 | 12251 | `j7es.asm:10452` via `code_500F` | `B5 F0 00` / match |
| `0x3C60` / `BB_3C60` | `JNC 0x3C67` | `0x3C5D` `cjne	A, B, code_5012` [B5 F0 00] | branch `0x3C67`; next `0x3C62` | 14180 | 12254 | `j7es.asm:10455` via `code_5012` | `50 05` / match |
| `0x3C80` / `BB_3C73` | `JNC 0x3C8F` | `0x3C7F` `subb	A, R0` [98] | branch `0x3C8F`; next `0x3C82` | 14203 | 12277 | `ambiguous` via `code_5025` | `50 0D` / match |
| `0x3C89` / `BB_3C82` | `JNC 0x3C8F` | `0x3C88` `subb	A, R0` [98] | branch `0x3C8F`; next `0x3C8B` | 14217 | 12283 | `ambiguous` via `code_5025` | `50 04` / match |
| `0x3C97` / `BB_3C8F` | `JB bit 0xE7,0x3CAE` | `0x3C95` `mov	B, A` [F5 F0] | branch `0x3CAE`; next `0x3C9A` | 14227 | 12293 | `j7es.asm:10494` via `code_5041` | `20 E7 14` / match |
| `0x3C9E` / `BB_3C9A` | `JB bit 0xE7,0x3CAA` | `0x3C9D` `movx	A, @DPTR` [E0] | branch `0x3CAA`; next `0x3CA1` | 14230 | 12296 | `j7es.asm:10497` via `code_5041` | `20 E7 09` / match |
| `0x3CA3` / `BB_3CA1` | `JNB bit 0xE7,0x3CA8` | `0x3CA1` `add	A, B` [25 F0] | branch `0x3CA8`; next `0x3CA6` | 14232 | 12298 | `j7es.asm:10499` via `code_5041` | `30 E7 02` / match |
| `0x3CB2` / `BB_3CAE` | `JNB bit 0xE7,0x3CBE` | `0x3CB1` `movx	A, @DPTR` [E0] | branch `0x3CBE`; next `0x3CB5` | 14247 | 12313 | `j7es.asm:10514` via `code_5060` | `30 E7 09` / match |
| `0x3CB7` / `BB_3CB5` | `JB bit 0xE7,0x3CBC` | `0x3CB5` `add	A, B` [25 F0] | branch `0x3CBC`; next `0x3CBA` | 14249 | 12315 | `j7es.asm:10516` via `code_5060` | `20 E7 02` / match |
| `0x3CE8` / `BB_3CD9` | `CJNE A,0x49,0x3CEB` | `0x3CE7` `movc	A, @A+DPTR` [93] | branch `0x3CEB`; next `0x3CEB` | 14293 | 12351 | `j7es.asm:10552` via `code_5072` | `B5 49 00` / match |
| `0x3CF4` / `BB_3CEB` | `CJNE A,0x53,0x3CF7` | `0x3CF3` `movc	A, @A+DPTR` [93] | branch `0x3CF7`; next `0x3CF7` | 14302 | 12360 | `j7es.asm:10561` via `code_509D` | `B5 53 00` / match |
| `0x3D07` / `BB_3CF7` | `CJNE A,0xF0,0x3D0A` | `0x3D06` `movc	A, @A+DPTR` [93] | branch `0x3D0A`; next `0x3D0A` | 14315 | 12373 | `j7es.asm:10574` via `code_50A9` | `B5 F0 00` / match |
| `0x3D20` / `BB_3D0A` | `CJNE A,#0x3F,0x3D23` | `0x3D1E` `anl	A, #3Fh` [54 3F] | branch `0x3D23`; next `0x3D23` | 14332 | 12390 | `j7es.asm:10591` via `code_50BC` | `B4 3F 00` / match |
| `0x3D2A` / `BB_3D23` | `JNC 0x3D33` | `0x3D29` `movx	@DPTR, A` [F0] | branch `0x3D33`; next `0x3D2C` | 14347 | 12397 | `j7es.asm:10598` via `code_50D8` | `50 07` / match |
| `0x3D3E` / `BB_3D33` | `CJNE A,0xF0,0x3D41` | `0x3D3D` `movx	A, @DPTR` [E0] | branch `0x3D41`; next `0x3D41` | 14361 | 12411 | `j7es.asm:10612` via `code_50E8` | `B5 F0 00` / match |
| `0x3D41` / `BB_3D41` | `JNC 0x3D44` | `0x3D3E` `cjne	A, B, code_50F6` [B5 F0 00] | branch `0x3D44`; next `0x3D43` | 14364 | 12414 | `j7es.asm:10615` via `code_50F6` | `50 01` / match |
| `0x3D5E` / `BB_3D56` | `CJNE A,#0x04,0x3D61` | `0x3D5C` `mov	A, RAM_3D` [E5 3D] | branch `0x3D61`; next `0x3D61` | 14389 | 12439 | `j7es.asm:10640` via `code_50F9` | `B4 04 00` / match |
| `0x3D61` / `BB_3D61` | `JNC 0x3D6A` | `0x3D5E` `cjne	A, #4, code_511A` [B4 04 00] | branch `0x3D6A`; next `0x3D63` | 14392 | 12442 | `j7es.asm:10643` via `code_511A` | `50 07` / match |
| `0x3D65` / `BB_3D63` | `CJNE A,#0x1E,0x3D68` | `0x3D63` `mov	A, RAM_3C` [E5 3C] | branch `0x3D68`; next `0x3D68` | 14394 | 12444 | `j7es.asm:10645` via `code_511A` | `B4 1E 00` / match |
| `0x3D68` / `BB_3D68` | `JC 0x3D6D` | `0x3D65` `cjne	A, #1Eh, code_5121` [B4 1E 00] | branch `0x3D6D`; next `0x3D6A` | 14397 | 12447 | `j7es.asm:10648` via `code_5121` | `40 03` / match |
| `0x3D6F` / `BB_3D6D` | `CJNE A,0x3E,0x3DEF` | `0x3D6D` `mov	A, RAM_3C` [E5 3C] | branch `0x3DEF`; next `0x3D72` | 14413 | 12455 | `j7es.asm:10656` via `code_5126` | `B5 3E 7D` / match |
| `0x3D90` / `BB_3D72` | `JNC 0x3D94` | `0x3D8E` `subb	A, B` [95 F0] | branch `0x3D94`; next `0x3D92` | 14432 | 12474 | `j7es.asm:10675` via `code_5126` | `50 02` / match |
| `0x3D97` / `BB_3D94` | `JNC 0x3D9B` | `0x3D95` `subb	A, #0Bh` [94 0B] | branch `0x3D9B`; next `0x3D99` | 14438 | 12480 | `j7es.asm:10681` via `code_514D` | `50 02` / match |
| `0x3DB5` / `BB_3D9E` | `JZ 0x3DEF` | `0x3DB3` `subb	A, RAM_0` [95 00] | branch `0x3DEF`; next `0x3DB7` | 14456 | 12498 | `j7es.asm:10699` via `code_5154` | `60 38` / match |
| `0x3DB7` / `BB_3DB7` | `JC 0x3DCD` | `0x3DB5` `jz	code_51A8` [60 38] | branch `0x3DCD`; next `0x3DB9` | 14457 | 12499 | `j7es.asm:10700` via `code_5154` | `40 14` / match |
| `0x3DB9` / `BB_3DB9` | `CJNE A,#0x3C,0x3DBC` | `0x3DB7` `jc	code_5186` [40 14] | branch `0x3DBC`; next `0x3DBC` | 14458 | 12500 | `j7es.asm:10701` via `code_5154` | `B4 3C 00` / match |
| `0x3DBC` / `BB_3DBC` | `JC 0x3DC9` | `0x3DB9` `cjne	A, #3Ch, code_5175` [B4 3C 00] | branch `0x3DC9`; next `0x3DBE` | 14461 | 12503 | `j7es.asm:10704` via `code_5175` | `40 0B` / match |
| `0x3DC0` / `BB_3DBE` | `CJNE A,#0x78,0x3DC3` | `0x3DBF` `inc	A` [04] | branch `0x3DC3`; next `0x3DC3` | 14464 | 12506 | `j7es.asm:10707` via `code_5175` | `B4 78 00` / match |
| `0x3DC3` / `BB_3DC3` | `JC 0x3DC7` | `0x3DC0` `cjne	A, #78h, code_517C` [B4 78 00] | branch `0x3DC7`; next `0x3DC5` | 14475 | 12509 | `j7es.asm:10710` via `code_517C` | `40 02` / match |
| `0x3DCF` / `BB_3DCD` | `CJNE A,#0x3C,0x3DD2` | `0x3DCE` `inc	A` [04] | branch `0x3DD2`; next `0x3DD2` | 14491 | 12525 | `j7es.asm:10726` via `code_5186` | `B4 3C 00` / match |
| `0x3DD2` / `BB_3DD2` | `JC 0x3DDE` | `0x3DCF` `cjne	A, #3Ch, code_518B` [B4 3C 00] | branch `0x3DDE`; next `0x3DD4` | 14494 | 12528 | `j7es.asm:10729` via `code_518B` | `40 0A` / match |
| `0x3DD8` / `BB_3DD4` | `JNC 0x3DDC` | `0x3DD6` `subb	A, #1` [94 01] | branch `0x3DDC`; next `0x3DDA` | 14498 | 12532 | `j7es.asm:10733` via `code_518B` | `50 02` / match |
| `0x3E06` / `BB_3DEF` | `JB bit 0xE1,0x3E0C` | `0x3E03` `mov	DPTR, #9194h` [90 91 94] | branch `0x3E0C`; next `0x3E09` | 14547 | 12572 | `j7es.asm:10773` via `code_51A8` | `20 E1 03` / match |
| `0x3E41` / `BB_3E1D` | `JNB bit 0x53,0x3E47` | `0x3E3E` `mov	DPTR, #0F94Ah` [90 F9 4A] | branch `0x3E47`; next `0x3E44` | 14580 | 12604 | `j7es.asm:10805` via `code_51C5` | `30 53 03` / match |
| `0x3E51` / `BB_3E50` | `JZ 0x3E55` | `0x3E50` `mov	A, R1` [E9] | branch `0x3E55`; next `0x3E53` | 14591 | 12615 | `j7es.asm:10816` via `code_5200` | `60 02` / match |
| `0x3E5F` / `BB_3E55` | `JB bit 0x0D,0x3E67` | `0x3E5D` `mov	R0, #0Eh` [78 0E] | branch `0x3E67`; next `0x3E62` | 14609 | 12625 | `j7es.asm:10826` via `code_520E` | `20 0D 05` / match |
| `0x3E64` / `BB_3E62` | `CJNE A,#0x0E,0x3E67` | `0x3E62` `mov	R0, #6` [78 06] | branch `0x3E67`; next `0x3E67` | 14611 | 12627 | `j7es.asm:10828` via `code_520E` | `B4 0E 00` / match |
| `0x3E76` / `BB_3E6E` | `CJNE A,#0x07,0x3E79` | `0x3E75` `movx	@DPTR, A` [F0] | branch `0x3E79`; next `0x3E79` | 14622 | 12638 | `j7es.asm:10839` via `code_520F` | `B4 07 00` / match |
| `0x3E79` / `BB_3E79` | `JC 0x3E7D` | `0x3E76` `cjne	A, #7, code_5272` [B4 07 00] | branch `0x3E7D`; next `0x3E7B` | 14624 | 12640 | `j7es.asm:10841` via `code_5272` | `40 02` / match |
| `0x3E8E` / `BB_3E88` | `JNB bit 0xE2,0x3E93` | `0x3E8C` `subb	A, #80h` [94 80] | branch `0x3E93`; next `0x3E91` | 14640 | 12656 | `j7es.asm:10857` via `code_5234` | `30 E2 02` / match |
| `0x3EA3` / `BB_3E93` | `JC 0x3EAA` | `0x3EA1` `subb	A, B` [95 F0] | branch `0x3EAA`; next `0x3EA5` | 14655 | 12671 | `j7es.asm:10872` via `code_523F` | `40 05` / match |
| `0x3EB8` / `BB_3EAE` | `JNB bit 0x5D,0x3EBD` | `0x3EB7` `subb	A, R2` [9A] | branch `0x3EBD`; next `0x3EBB` | 14680 | 12688 | `j7es.asm:10889` via `code_525A` | `30 5D 02` / match |
| `0x3EC0` / `BB_3EBD` | `JNC 0x3ECD` | `0x3EBE` `subb	A, #84h` [94 84] | branch `0x3ECD`; next `0x3EC2` | 14686 | 12694 | `j7es.asm:10895` via `code_5269` | `50 0B` / match |
| `0x3ED2` / `BB_3ECD` | `CJNE A,#0x3C,0x3ED5` | `0x3ED1` `add	A, R3` [2B] | branch `0x3ED5`; next `0x3ED5` | 14699 | 12707 | `j7es.asm:10908` via `code_5279` | `B4 3C 00` / match |
| `0x3ED5` / `BB_3ED5` | `JC 0x3ED9` | `0x3ED2` `cjne	A, #3Ch, code_5281` [B4 3C 00] | branch `0x3ED9`; next `0x3ED7` | 14702 | 12710 | `j7es.asm:10911` via `code_5281` | `40 02` / match |
| `0x3EE7` / `BB_3ED9` | `JNC 0x3EEC` | `0x3EE5` `subb	A, B` [95 F0] | branch `0x3EEC`; next `0x3EE9` | 14715 | 12723 | `j7es.asm:10924` via `code_5285` | `50 03` / match |
| `0x3EFC` / `BB_3EEC` | `JNC 0x3F02` | `0x3EFB` `subb	A, R4` [9C] | branch `0x3F02`; next `0x3EFE` | 14739 | 12739 | `j7es.asm:10940` via `code_5298` | `50 04` / match |
| `0x3F02` / `BB_3F02` | `CJNE A,#0x3C,0x3F05` | `0x3F00` `sjmp	code_52B8` [80 07] | branch `0x3F05`; next `0x3F05` | 14745 | 12745 | `j7es.asm:10946` via `code_52B1` | `B4 3C 00` / match |
| `0x3F05` / `BB_3F05` | `JC 0x3F09` | `0x3F02` `cjne	A, #3Ch, code_52B4` [B4 3C 00] | branch `0x3F09`; next `0x3F07` | 14748 | 12748 | `j7es.asm:10949` via `code_52B4` | `40 02` / match |
| `0x3F18` / `BB_3F09` | `CJNE R0,#0x90,0x3F1D` | `0x3F17` `inc	R0` [08] | branch `0x3F1D`; next `0x3F1B` | 14763 | 12763 | `j7es.asm:10964` via `code_52B8` | `B8 90 02` / match |
| `0x3F27` / `BB_3F20` | `JNB bit 0xE4,0x3F8C` | `0x3F26` `movc	A, @A+DPTR` [93] | branch `0x3F8C`; next `0x3F2A` | 14780 | 12780 | `j7es.asm:10981` via `code_52CF` | `30 E4 62` / match |
| `0x3F2A` / `BB_3F2A` | `JC 0x3F45` | `0x3F27` `jnb	ACC.4, code_539B` [30 E4 62] | branch `0x3F45`; next `0x3F2C` | 14781 | 12781 | `j7es.asm:10982` via `code_52CF` | `40 19` / match |
| `0x3F2C` / `BB_3F2C` | `JNB bit 0x6F,0x3F38` | `0x3F2A` `jc	code_5361` [40 19] | branch `0x3F38`; next `0x3F2F` | 14782 | 12782 | `j7es.asm:10983` via `code_52CF` | `30 6F 09` / match |
| `0x3F41` / `BB_3F3F` | `CJNE A,0xF0,0x3F44` | `0x3F3F` `mov	A, TWAT` [E5 49] | branch `0x3F44`; next `0x3F44` | 14805 | 12797 | `j7es.asm:10998` via `code_535B` | `B5 F0 00` / match |
| `0x3F45` / `BB_3F45` | `JNB bit 0x59,0x3F7D` | `0x3F44` `cpl	C` [B3] | branch `0x3F7D`; next `0x3F48` | 14811 | 12803 | `j7es.asm:11004` via `code_5361` | `30 59 35` / match |
| `0x3F48` / `BB_3F48` | `JB bit 0x6F,0x3F7D` | `0x3F45` `jnb	RAM_2B.1, code_5399` [30 59 35] | branch `0x3F7D`; next `0x3F4B` | 14812 | 12804 | `j7es.asm:11005` via `code_5361` | `20 6F 32` / match |
| `0x3F4B` / `BB_3F4B` | `JNC 0x3F7D` | `0x3F48` `jb	RAM_2D.7, code_5399` [20 6F 32] | branch `0x3F7D`; next `0x3F4D` | 14813 | 12805 | `j7es.asm:11006` via `code_5361` | `50 30` / match |
| `0x3F58` / `BB_3F4D` | `JNZ 0x3F76` | `0x3F57` `movx	A, @DPTR` [E0] | branch `0x3F76`; next `0x3F5A` | 14820 | 12812 | `j7es.asm:11013` via `code_5361` | `70 1C` / match |
| `0x3F77` / `BB_3F76` | `CJNE A,0xF0,0x3F7A` | `0x3F76` `inc	A` [04] | branch `0x3F7A`; next `0x3F7A` | 14840 | 12832 | `j7es.asm:11033` via `code_5391` | `B5 F0 00` / match |
| `0x3F7B` / `BB_3F7A` | `JNC 0x3F7E` | `0x3F7A` `cpl	C` [B3] | branch `0x3F7E`; next `0x3F7D` | 14844 | 12836 | `j7es.asm:11037` via `code_5396` | `50 01` / match |
| `0x3F90` / `BB_3F8C` | `JZ 0x3F96` | `0x3F8E` `anl	A, #2` [54 02] | branch `0x3F96`; next `0x3F92` | 14876 | 12860 | `j7es.asm:11061` via `code_539B` | `60 04` / match |
| `0x3F9A` / `BB_3F96` | `JC 0x3FB5` | `0x3F98` `orl	C, RAM_24.3` [72 23] | branch `0x3FB5`; next `0x3F9C` | 14884 | 12868 | `j7es.asm:11069` via `code_53B4` | `40 19` / match |
| `0x3F9C` / `BB_3F9C` | `JNB bit 0x41,0x3FA8` | `0x3F9A` `jc	code_52FA` [40 19] | branch `0x3FA8`; next `0x3F9F` | 14885 | 12869 | `j7es.asm:11070` via `code_53B4` | `30 41 09` / match |
| `0x3FB1` / `BB_3FAF` | `CJNE A,0xF0,0x3FB4` | `0x3FAF` `mov	A, TWAT` [E5 49] | branch `0x3FB4`; next `0x3FB4` | 14901 | 12885 | `j7es.asm:11086` via `code_52F4` | `B5 F0 00` / match |
| `0x3FB5` / `BB_3FB5` | `JNB bit 0x59,0x3FED` | `0x3FB4` `cpl	C` [B3] | branch `0x3FED`; next `0x3FB8` | 14907 | 12891 | `j7es.asm:11092` via `code_52FA` | `30 59 35` / match |
| `0x3FB8` / `BB_3FB8` | `JB bit 0x41,0x3FED` | `0x3FB5` `jnb	RAM_2B.1, code_5332` [30 59 35] | branch `0x3FED`; next `0x3FBB` | 14908 | 12892 | `j7es.asm:11093` via `code_52FA` | `20 41 32` / match |
| `0x3FBB` / `BB_3FBB` | `JNC 0x3FED` | `0x3FB8` `jb	RAM_28.1, code_5332` [20 41 32] | branch `0x3FED`; next `0x3FBD` | 14909 | 12893 | `j7es.asm:11094` via `code_52FA` | `50 30` / match |
| `0x3FC8` / `BB_3FBD` | `JNZ 0x3FE6` | `0x3FC7` `movx	A, @DPTR` [E0] | branch `0x3FE6`; next `0x3FCA` | 14924 | 12900 | `j7es.asm:11101` via `code_52FA` | `70 1C` / match |
| `0x3FE7` / `BB_3FE6` | `CJNE A,0xF0,0x3FEA` | `0x3FE6` `inc	A` [04] | branch `0x3FEA`; next `0x3FEA` | 14944 | 12920 | `j7es.asm:11121` via `code_532B` | `B5 F0 00` / match |
| `0x3FEB` / `BB_3FEA` | `JNC 0x3FEE` | `0x3FEA` `cpl	C` [B3] | branch `0x3FEE`; next `0x3FED` | 14948 | 12924 | `j7es.asm:11125` via `code_532F` | `50 01` / match |
| `0x3FFF` / `BB_3FEE` | `JZ 0x4008` | `0x3FFD` `anl	A, #4` [54 04] | branch `0x4008`; next `0x4001` | 14969 | 12945 | `j7es.asm:11146` via `code_5333` | `60 07` / match |
## Область `0x4000..0x4FFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0x4003` / `BB_4001` | `JNC 0x405B` | `0x4001` `mov	C, RAM_2E.2` [A2 72] | branch `0x405B`; next `0x4005` | 14971 | 12947 | `j7es.asm:11148` via `code_5333` | `50 56` / match |
| `0x4013` / `BB_4008` | `CJNE A,0xF0,0x4016` | `0x4012` `movx	A, @DPTR` [E0] | branch `0x4016`; next `0x4016` | 14990 | 12958 | `j7es.asm:11159` via `code_5350` | `B5 F0 00` / match |
| `0x4016` / `BB_4016` | `JNC 0x405B` | `0x4013` `cjne	A, B, code_535E` [B5 F0 00] | branch `0x405B`; next `0x4018` | 14993 | 12961 | `j7es.asm:11162` via `code_535E` | `50 43` / match |
| `0x4018` / `BB_4018` | `JB bit 0x6E,0x4024` | `0x4016` `jnc	code_5392` [50 43] | branch `0x4024`; next `0x401B` | 14995 | 12963 | `j7es.asm:11164` via `code_535E` | `20 6E 09` / match |
| `0x402D` / `BB_402B` | `CJNE A,0xF0,0x4030` | `0x402B` `mov	A, TWAT` [E5 49] | branch `0x4030`; next `0x4030` | 15012 | 12979 | `j7es.asm:11180` via `code_5373` | `B5 F0 00` / match |
| `0x4030` / `BB_4030` | `JNC 0x409F` | `0x402D` `cjne	A, B, code_5378` [B5 F0 00] | branch `0x409F`; next `0x4032` | 15015 | 12982 | `j7es.asm:11183` via `code_5378` | `50 6D` / match |
| `0x4037` / `BB_4032` | `JB bit 0xE0,0x4043` | `0x4036` `movc	A, @A+DPTR` [93] | branch `0x4043`; next `0x403A` | 15020 | 12987 | `j7es.asm:11188` via `code_5378` | `20 E0 09` / match |
| `0x4040` / `BB_403A` | `JB bit 0xE3,0x404C` | `0x403F` `movc	A, @A+DPTR` [93] | branch `0x404C`; next `0x4043` | 15026 | 12993 | `j7es.asm:11194` via `code_5378` | `20 E3 09` / match |
| `0x4052` / `BB_404C` | `JZ 0x405D` | `0x4051` `movx	@DPTR, A` [F0] | branch `0x405D`; next `0x4054` | 15038 | 13005 | `j7es.asm:11206` via `code_5380` | `60 09` / match |
| `0x4055` / `BB_4054` | `JZ 0x409F` | `0x4054` `cpl	A` [F4] | branch `0x409F`; next `0x4057` | 15040 | 13007 | `j7es.asm:11208` via `code_5380` | `60 48` / match |
| `0x4059` / `BB_4057` | `JC 0x405D` | `0x4057` `mov	C, RAM_2D.6` [A2 6E] | branch `0x405D`; next `0x405B` | 15050 | 13009 | `j7es.asm:11210` via `code_5380` | `40 02` / match |
| `0x4068` / `BB_405D` | `CJNE A,0xF0,0x406B` | `0x4067` `movx	A, @DPTR` [E0] | branch `0x406B`; next `0x406B` | 15064 | 13023 | `j7es.asm:11224` via `code_5394` | `B5 F0 00` / match |
| `0x406B` / `BB_406B` | `JC 0x409F` | `0x4068` `cjne	A, B, code_53A2` [B5 F0 00] | branch `0x409F`; next `0x406D` | 15067 | 13026 | `j7es.asm:11227` via `code_53A2` | `40 32` / match |
| `0x406F` / `BB_406D` | `JC 0x407A` | `0x406D` `mov	C, RAM_2D.6` [A2 6E] | branch `0x407A`; next `0x4071` | 15069 | 13028 | `j7es.asm:11229` via `code_53A2` | `40 09` / match |
| `0x4083` / `BB_4081` | `CJNE A,0xF0,0x4086` | `0x4081` `mov	A, THR_CODE` [E5 52] | branch `0x4086`; next `0x4086` | 15085 | 13044 | `j7es.asm:11245` via `code_53B8` | `B5 F0 00` / match |
| `0x4086` / `BB_4086` | `JC 0x40E7` | `0x4083` `cjne	A, B, code_53BD` [B5 F0 00] | branch `0x40E7`; next `0x4088` | 15088 | 13047 | `j7es.asm:11248` via `code_53BD` | `40 5F` / match |
| `0x4093` / `BB_4088` | `CJNE A,0xF0,0x4096` | `0x4092` `movx	A, @DPTR` [E0] | branch `0x4096`; next `0x4096` | 15095 | 13054 | `j7es.asm:11255` via `code_53BD` | `B5 F0 00` / match |
| `0x4096` / `BB_4096` | `JNC 0x409F` | `0x4093` `cjne	A, B, code_53CD` [B5 F0 00] | branch `0x409F`; next `0x4098` | 15098 | 13057 | `j7es.asm:11258` via `code_53CD` | `50 07` / match |
| `0x40A7` / `BB_409F` | `JNC 0x40E5` | `0x40A5` `orl	C, RAM_2D.6` [72 6E] | branch `0x40E5`; next `0x40A9` | 15119 | 13070 | `j7es.asm:11271` via `code_53D6` | `50 3C` / match |
| `0x40C4` / `BB_40A9` | `CJNE A,0xF0,0x40C7` | `0x40C3` `movx	A, @DPTR` [E0] | branch `0x40C7`; next `0x40C7` | 15135 | 13086 | `j7es.asm:11287` via `code_53D6` | `B5 F0 00` / match |
| `0x40C7` / `BB_40C7` | `JNC 0x40DE` | `0x40C4` `cjne	A, B, code_53FE` [B5 F0 00] | branch `0x40DE`; next `0x40C9` | 15138 | 13089 | `j7es.asm:11290` via `code_53FE` | `50 15` / match |
| `0x40C9` / `BB_40C9` | `JNB bit 0x49,0x40E5` | `0x40C7` `jnc	code_5415` [50 15] | branch `0x40E5`; next `0x40CC` | 15139 | 13090 | `j7es.asm:11291` via `code_53FE` | `30 49 19` / match |
| `0x40D9` / `BB_40CC` | `CJNE A,0xF0,0x40DC` | `0x40D8` `movx	@DPTR, A` [F0] | branch `0x40DC`; next `0x40DC` | 15148 | 13099 | `j7es.asm:11300` via `code_53FE` | `B5 F0 00` / match |
| `0x40DC` / `BB_40DC` | `JC 0x40E5` | `0x40D9` `cjne	A, B, code_5413` [B5 F0 00] | branch `0x40E5`; next `0x40DE` | 15151 | 13102 | `j7es.asm:11303` via `code_5413` | `40 07` / match |
| `0x40EB` / `BB_40E7` | `JB bit 0xE5,0x415B` | `0x40EA` `movx	A, @DPTR` [E0] | branch `0x415B`; next `0x40EE` | 15168 | 13119 | `j7es.asm:11320` via `code_541E` | `20 E5 6D` / match |
| `0x40F7` / `BB_40F7` | `JNB bit 0x59,0x413A` | `0x40F6` `movx	@DPTR, A` [F0] | branch `0x413A`; next `0x40FA` | 15184 | 13127 | `j7es.asm:11328` via `code_542E` | `30 59 40` / match |
| `0x4105` / `BB_40FA` | `JNZ 0x4130` | `0x4104` `movx	A, @DPTR` [E0] | branch `0x4130`; next `0x4107` | 15191 | 13134 | `j7es.asm:11335` via `code_542E` | `70 29` / match |
| `0x4115` / `BB_4107` | `CJNE A,0x49,0x4118` | `0x4114` `movc	A, @A+DPTR` [93] | branch `0x4118`; next `0x4118` | 15201 | 13143 | `j7es.asm:11344` via `code_542E` | `B5 49 00` / match |
| `0x4118` / `BB_4118` | `JNC 0x4123` | `0x4115` `cjne	A, TWAT, code_544F` [B5 49 00] | branch `0x4123`; next `0x411A` | 15204 | 13146 | `j7es.asm:11347` via `code_544F` | `50 09` / match |
| `0x4135` / `BB_4130` | `CJNE A,0xF0,0x4138` | `0x4134` `movx	@DPTR, A` [F0] | branch `0x4138`; next `0x4138` | 15225 | 13166 | `j7es.asm:11367` via `code_5467` | `B5 F0 00` / match |
| `0x4138` / `BB_4138` | `JC 0x415B` | `0x4135` `cjne	A, B, code_546F` [B5 F0 00] | branch `0x415B`; next `0x413A` | 15228 | 13169 | `j7es.asm:11370` via `code_546F` | `40 21` / match |
| `0x413A` / `BB_413A` | `JB bit 0x59,0x414D` | `0x4138` `jc	code_5492` [40 21] | branch `0x414D`; next `0x413D` | 15231 | 13172 | `j7es.asm:11373` via `code_5471` | `20 59 10` / match |
| `0x4148` / `BB_413D` | `CJNE A,0xF0,0x414B` | `0x4147` `movx	A, @DPTR` [E0] | branch `0x414B`; next `0x414B` | 15246 | 13179 | `j7es.asm:11380` via `code_5471` | `B5 F0 00` / match |
| `0x414B` / `BB_414B` | `JC 0x415B` | `0x4148` `cjne	A, B, code_5482` [B5 F0 00] | branch `0x415B`; next `0x414D` | 15249 | 13182 | `j7es.asm:11383` via `code_5482` | `40 0E` / match |
| `0x4160` / `BB_415B` | `CJNE A,0x54,0x4163` | `0x415F` `movc	A, @A+DPTR` [93] | branch `0x4163`; next `0x4163` | 15269 | 13202 | `j7es.asm:11403` via `code_5492` | `B5 54 00` / match |
| `0x416A` / `BB_4163` | `CJNE A,0x53,0x416D` | `0x4169` `movc	A, @A+DPTR` [93] | branch `0x416D`; next `0x416D` | 15276 | 13209 | `j7es.asm:11410` via `code_549A` | `B5 53 00` / match |
| `0x416D` / `BB_416D` | `JNC 0x4184` | `0x416A` `cjne	A, RPM_XX, code_54A4` [B5 53 00] | branch `0x4184`; next `0x416F` | 15279 | 13212 | `j7es.asm:11413` via `code_54A4` | `50 15` / match |
| `0x4177` / `BB_416F` | `CJNE A,#0x0A,0x417A` | `0x4175` `addc	A, #0` [34 00] | branch `0x417A`; next `0x417A` | 15284 | 13217 | `j7es.asm:11418` via `code_54A4` | `B4 0A 00` / match |
| `0x417A` / `BB_417A` | `JC 0x4180` | `0x4177` `cjne	A, #0Ah, code_54B1` [B4 0A 00] | branch `0x4180`; next `0x417C` | 15287 | 13220 | `j7es.asm:11421` via `code_54B1` | `40 04` / match |
| `0x418C` / `BB_4184` | `CJNE A,0x53,0x418F` | `0x418B` `movc	A, @A+DPTR` [93] | branch `0x418F`; next `0x418F` | 15310 | 13235 | `j7es.asm:11436` via `code_54BB` | `B5 53 00` / match |
| `0x418F` / `BB_418F` | `JC 0x4194` | `0x418C` `cjne	A, RPM_XX, code_54C6` [B5 53 00] | branch `0x4194`; next `0x4191` | 15313 | 13238 | `j7es.asm:11439` via `code_54C6` | `40 03` / match |
| `0x4194` / `BB_4194` | `JNB bit 0x53,0x419A` | `0x4191` `anl	RAM_5B,	#0EFh` [53 5B EF] | branch `0x419A`; next `0x4197` | 15317 | 13242 | `j7es.asm:11443` via `code_54CB` | `30 53 03` / match |
| `0x41C4` / `BB_419A` | `JNB bit 0x4A,0x41D0` | `0x41C3` `movx	@DPTR, A` [F0] | branch `0x41D0`; next `0x41C7` | 15345 | 13270 | `j7es.asm:11471` via `code_54D1` | `30 4A 09` / match |
| `0x4209` / `BB_41E1` | `JB bit 0x44,0x41D0` | `0x4207` `mov	A, MD5` [E5 EE] | branch `0x41D0`; next `0x420C` | 15400 | 13317 | `j7es.asm:11518` via `code_5507` | `20 44 C4` / match |
| `0x421A` / `BB_4218` | `JNB bit 0xE7,0x4220` | `0x4218` `mov	A, RAM_6F` [E5 6F] | branch `0x4220`; next `0x421D` | 15407 | 13324 | `j7es.asm:11525` via `code_5507` | `30 E7 03` / match |
| `0x4228` / `BB_4226` | `JNB bit 0x5B,0x4231` | `0x4226` `mov	R4, B` [AC F0] | branch `0x4231`; next `0x422B` | 15414 | 13331 | `j7es.asm:11532` via `code_5557` | `30 5B 06` / match |
| `0x4240` / `BB_4231` | `JZ 0x4275` | `0x423E` `mov	B, A` [F5 F0] | branch `0x4275`; next `0x4242` | 15437 | 13346 | `j7es.asm:11547` via `code_5568` | `60 33` / match |
| `0x426E` / `BB_4242` | `JB bit 0x44,0x4242` | `0x426C` `mov	A, MD5` [E5 EE] | branch `0x4242`; next `0x4271` | 15465 | 13374 | `j7es.asm:11575` via `code_5579` | `20 44 D1` / match |
| `0x4273` / `BB_4271` | `JZ 0x4279` | `0x4272` `orl	A, R3` [4B] | branch `0x4279`; next `0x4275` | 15468 | 13377 | `j7es.asm:11578` via `code_5579` | `60 04` / match |
| `0x4298` / `BB_4279` | `CJNE A,0xF0,0x42A1` | `0x4297` `movx	@DPTR, A` [F0] | branch `0x42A1`; next `0x429B` | 15510 | 13411 | `j7es.asm:11612` via `code_55B0` | `B5 F0 06` / match |
| `0x42A1` / `BB_42A1` | `CJNE A,0x00,0x42AA` | `0x429F` `sjmp	code_55ED` [80 15] | branch `0x42AA`; next `0x42A4` | 15518 | 13419 | `j7es.asm:11620` via `code_55D8` | `B5 00 06` / match |
| `0x42AA` / `BB_42AA` | `CJNE A,0x01,0x42E0` | `0x42A8` `sjmp	code_55ED` [80 0C] | branch `0x42E0`; next `0x42AD` | 15526 | 13427 | `j7es.asm:11628` via `code_55E1` | `B5 01 33` / match |
| `0x42C1` / `BB_42B6` | `CJNE A,#0x0F,0x42C4` | `0x42C0` `div	AB` [84] | branch `0x42C4`; next `0x42C4` | 15542 | 13443 | `j7es.asm:11644` via `code_55ED` | `B4 0F 00` / match |
| `0x42C4` / `BB_42C4` | `JC 0x42C8` | `0x42C1` `cjne	A, #0Fh, code_55FB` [B4 0F 00] | branch `0x42C8`; next `0x42C6` | 15545 | 13446 | `j7es.asm:11647` via `code_55FB` | `40 02` / match |
| `0x42D3` / `BB_42C8` | `JB bit 0x6D,0x42DB` | `0x42D2` `movc	A, @A+DPTR` [93] | branch `0x42DB`; next `0x42D6` | 15563 | 13456 | `j7es.asm:11657` via `code_55FF` | `20 6D 05` / match |
| `0x42E0` / `BB_42E0` | `JNB bit 0x0C,0x4327` | `0x42DE` `mov	RAM_2D.5, C` [92 6D] | branch `0x4327`; next `0x42E3` | 15574 | 13467 | `j7es.asm:11668` via `code_5617` | `30 0C 44` / match |
| `0x42E6` / `BB_42E6` | `JNB bit 0x6D,0x42ED` | `0x42E3` `lcall	CALC_SPEED_RPM_INDEX` [12 B9 40] | branch `0x42ED`; next `0x42E9` | 15582 | 13475 | `j7es.asm:11676` via `code_5617` | `30 6D 04` / match |
| `0x42ED` / `BB_42ED` | `JB bit 0x2E,0x4327` | `0x42EB` `sjmp	code_563F` [80 1B] | branch `0x4327`; next `0x42F0` | 15588 | 13481 | `j7es.asm:11682` via `code_5624` | `20 2E 37` / match |
| `0x42F6` / `BB_42F0` | `CJNE A,0x57,0x42F9` | `0x42F5` `swap	A` [C4] | branch `0x42F9`; next `0x42F9` | 15593 | 13486 | `j7es.asm:11687` via `code_5624` | `B5 57 00` / match |
| `0x42F9` / `BB_42F9` | `JC 0x42FD` | `0x42F6` `cjne	A, RPM_RT, code_5630` [B5 57 00] | branch `0x42FD`; next `0x42FB` | 15596 | 13489 | `j7es.asm:11690` via `code_5630` | `40 02` / match |
| `0x4303` / `BB_42FD` | `CJNE A,0x5C,0x4306` | `0x4302` `swap	A` [C4] | branch `0x4306`; next `0x4306` | 15605 | 13498 | `j7es.asm:11699` via `code_5634` | `B5 5C 00` / match |
| `0x4306` / `BB_4306` | `JC 0x430F` | `0x4303` `cjne	A, GBC_RT, code_563D` [B5 5C 00] | branch `0x430F`; next `0x4308` | 15608 | 13501 | `j7es.asm:11702` via `code_563D` | `40 07` / match |
| `0x430F` / `BB_430F` | `JNB bit 0x49,0x4327` | `0x430D` `sjmp	code_565E` [80 18] | branch `0x4327`; next `0x4312` | 15627 | 13512 | `j7es.asm:11713` via `code_5646` | `30 49 15` / match |
| `0x4322` / `BB_4312` | `CJNE A,0xF0,0x4327` | `0x4321` `movx	@DPTR, A` [F0] | branch `0x4327`; next `0x4325` | 15637 | 13522 | `j7es.asm:11723` via `code_5646` | `B5 F0 02` / match |
| `0x4327` / `BB_4327` | `JNB bit 0x45,0x432D` | `0x4325` `setb	RAM_25.6` [D2 2E] | branch `0x432D`; next `0x432A` | 15648 | 13533 | `j7es.asm:11734` via `code_565E` | `30 45 03` / match |
| `0x432D` / `BB_432D` | `JB bit 0x5F,0x4333` | `0x432A` `ljmp	code_56E8` [02 43 BA] | branch `0x4333`; next `0x4330` | 15652 | 13537 | `j7es.asm:11738` via `code_5664` | `20 5F 03` / match |
| `0x435C` / `BB_4359` | `JNC 0x435F` | `0x435A` `subb	A, B` [95 F0] | branch `0x435F`; next `0x435E` | 15690 | 13567 | `j7es.asm:11768` via `code_566A` | `50 01` / match |
| `0x4372` / `BB_435F` | `JNC 0x4376` | `0x4370` `subb	A, B` [95 F0] | branch `0x4376`; next `0x4374` | 15705 | 13582 | `j7es.asm:11783` via `code_5696` | `50 02` / match |
| `0x437D` / `BB_4376` | `JNC 0x4381` | `0x437B` `add	A, B` [25 F0] | branch `0x4381`; next `0x437F` | 15713 | 13590 | `j7es.asm:11791` via `code_56AD` | `50 02` / match |
| `0x43A1` / `BB_4397` | `JB bit 0xE3,0x43B0` | `0x43A0` `movc	A, @A+DPTR` [93] | branch `0x43B0`; next `0x43A4` | 15735 | 13612 | `j7es.asm:11813` via `code_56B8` | `20 E3 0C` / match |
| `0x43A5` / `BB_43A4` | `CJNE A,0x6A,0x43B0` | `0x43A4` `mov	A, R0` [E8] | branch `0x43B0`; next `0x43A8` | 15738 | 13615 | `j7es.asm:11816` via `code_56B8` | `B5 6A 08` / match |
| `0x43B6` / `BB_43B0` | `JNZ 0x43BA` | `0x43B5` `movx	@DPTR, A` [F0] | branch `0x43BA`; next `0x43B8` | 15758 | 13627 | `j7es.asm:11828` via `code_56DE` | `70 02` / match |
| `0x43BE` / `BB_43BA` | `JNC 0x43C3` | `0x43BC` `orl	C, RAM_29.5` [72 4D] | branch `0x43C3`; next `0x43C0` | 15767 | 13636 | `j7es.asm:11837` via `code_56E8` | `50 03` / match |
| `0x43C3` / `BB_43C3` | `JNB bit 0x49,0x43D7` | `0x43C0` `ljmp	code_58F5` [02 45 A9] | branch `0x43D7`; next `0x43C6` | 15775 | 13644 | `j7es.asm:11845` via `code_56F7` | `30 49 11` / match |
| `0x43CE` / `BB_43C9` | `JB bit 0xE0,0x43D4` | `0x43CD` `movc	A, @A+DPTR` [93] | branch `0x43D4`; next `0x43D1` | 15782 | 13651 | `j7es.asm:11852` via `code_56F7` | `20 E0 03` / match |
| `0x446F` / `BB_43D7` | `JNB bit 0x49,0x44EF` | `0x446E` `movx	@DPTR, A` [F0] | branch `0x44EF`; next `0x4472` | 15896 | 13749 | `j7es.asm:11950` via `code_5700` | `30 49 7D` / match |
| `0x448D` / `BB_448C` | `CJNE A,#0x40,0x4492` | `0x448C` `mov	A, R2` [EA] | branch `0x4492`; next `0x4490` | 15909 | 13762 | `j7es.asm:11963` via `code_57B7` | `B4 40 02` / match |
| `0x4494` / `BB_4492` | `JNZ 0x44A2` | `0x4492` `anl	A, #7` [54 07] | branch `0x44A2`; next `0x4496` | 15915 | 13768 | `j7es.asm:11969` via `code_57BD` | `70 0C` / match |
| `0x44A8` / `BB_44A2` | `JC 0x44B8` | `0x44A7` `movx	A, @DPTR` [E0] | branch `0x44B8`; next `0x44AA` | 15929 | 13782 | `j7es.asm:11983` via `code_57CD` | `40 0E` / match |
| `0x44AA` / `BB_44AA` | `JB bit 0xE7,0x44D2` | `0x44A8` `jc	code_57E3` [40 0E] | branch `0x44D2`; next `0x44AD` | 15930 | 13783 | `j7es.asm:11984` via `code_57CD` | `20 E7 25` / match |
| `0x44AD` / `BB_44AD` | `JZ 0x44E0` | `0x44AA` `jb	ACC.7, code_57FD` [20 E7 25] | branch `0x44E0`; next `0x44AF` | 15931 | 13784 | `j7es.asm:11985` via `code_57CD` | `60 31` / match |
| `0x44B0` / `BB_44AF` | `CJNE A,#0x14,0x44B3` | `0x44AF` `inc	A` [04] | branch `0x44B3`; next `0x44B3` | 15933 | 13786 | `j7es.asm:11987` via `code_57CD` | `B4 14 00` / match |
| `0x44B3` / `BB_44B3` | `JC 0x44C1` | `0x44B0` `cjne	A, #14h, code_57DE` [B4 14 00] | branch `0x44C1`; next `0x44B5` | 15936 | 13789 | `j7es.asm:11990` via `code_57DE` | `40 0C` / match |
| `0x44B8` / `BB_44B8` | `JZ 0x44BF` | `0x44B6` `sjmp	code_57EC` [80 09] | branch `0x44BF`; next `0x44BA` | 15950 | 13795 | `j7es.asm:11996` via `code_57E3` | `60 05` / match |
| `0x44EF` / `BB_44EF` | `JB bit 0x0B,0x4553` | `0x44ED` `sjmp	code_57B7` [80 9D] | branch `0x4553`; next `0x44F2` | 15998 | 13843 | `j7es.asm:12044` via `code_581A` | `20 0B 61` / match |
| `0x44F2` / `BB_44F2` | `JNB bit 0x49,0x4553` | `0x44EF` `jb	Options.3, code_587E` [20 0B 61] | branch `0x4553`; next `0x44F5` | 15999 | 13844 | `j7es.asm:12045` via `code_581A` | `30 49 5E` / match |
| `0x4517` / `BB_4516` | `CJNE A,#0x40,0x451C` | `0x4516` `mov	A, R2` [EA] | branch `0x451C`; next `0x451A` | 16028 | 13865 | `j7es.asm:12066` via `code_5841` | `B4 40 02` / match |
| `0x451D` / `BB_451C` | `JNB bit 0xE7,0x4542` | `0x451C` `movx	A, @DPTR` [E0] | branch `0x4542`; next `0x4520` | 16034 | 13871 | `j7es.asm:12072` via `code_5847` | `30 E7 22` / match |
| `0x452D` / `BB_4520` | `JNB bit 0x4A,0x4542` | `0x452B` `pop	ACC` [D0 E0] | branch `0x4542`; next `0x4530` | 16042 | 13879 | `j7es.asm:12080` via `code_5847` | `30 4A 12` / match |
| `0x4533` / `BB_4530` | `CJNE A,0xF0,0x4542` | `0x4531` `mov	B, R3` [8B F0] | branch `0x4542`; next `0x4536` | 16045 | 13882 | `j7es.asm:12083` via `code_5847` | `B5 F0 0C` / match |
| `0x455D` / `BB_4559` | `JNZ 0x45A0` | `0x455B` `anl	A, #1` [54 01] | branch `0x45A0`; next `0x455F` | 16087 | 13916 | `j7es.asm:12117` via `code_587E` | `70 41` / match |
| `0x455F` / `BB_455F` | `JB bit 0x4D,0x45A9` | `0x455D` `jnz	code_58EC` [70 41] | branch `0x45A9`; next `0x4562` | 16089 | 13918 | `j7es.asm:12119` via `code_587E` | `20 4D 47` / match |
| `0x4563` / `BB_4562` | `JNB bit 0x56,0x4599` | `0x4562` `setb	C` [D3] | branch `0x4599`; next `0x4566` | 16092 | 13921 | `j7es.asm:12122` via `code_587E` | `30 56 33` / match |
| `0x4571` / `BB_4566` | `CJNE A,0xF0,0x4574` | `0x4570` `movx	A, @DPTR` [E0] | branch `0x4574`; next `0x4574` | 16100 | 13929 | `j7es.asm:12130` via `code_587E` | `B5 F0 00` / match |
| `0x4574` / `BB_4574` | `JC 0x45A0` | `0x4571` `cjne	A, B, code_589F` [B5 F0 00] | branch `0x45A0`; next `0x4576` | 16103 | 13932 | `j7es.asm:12133` via `code_589F` | `40 2A` / match |
| `0x457C` / `BB_4576` | `JZ 0x4590` | `0x457B` `movx	A, @DPTR` [E0] | branch `0x4590`; next `0x457E` | 16111 | 13940 | `j7es.asm:12141` via `code_589F` | `60 12` / match |
| `0x4587` / `BB_457E` | `JNB bit 0xE0,0x4590` | `0x4586` `movc	A, @A+DPTR` [93] | branch `0x4590`; next `0x458A` | 16120 | 13949 | `j7es.asm:12150` via `code_589F` | `30 E0 06` / match |
| `0x4593` / `BB_4593` | `JNC 0x459D` | `0x4590` `lcall	FIND_ERROR` [12 C0 EF] | branch `0x459D`; next `0x4595` | 16137 | 13958 | `j7es.asm:12159` via `code_58A10` | `50 08` / match |
| `0x45A9` / `BB_45A9` | `JNB bit 0x7B,0x45BF` | `0x45A8` `movx	@DPTR, A` [F0] | branch `0x45BF`; next `0x45AC` | 16165 | 13986 | `j7es.asm:12187` via `code_58F5` | `30 7B 13` / match |
| `0x45AC` / `BB_45AC` | `JB bit 0x7C,0x45B7` | `0x45A9` `jnb	RAM_2F.3, code_59A5` [30 7B 13] | branch `0x45B7`; next `0x45AF` | 16166 | 13987 | `j7es.asm:12188` via `code_58F5` | `20 7C 08` / match |
| `0x45BF` / `BB_45BF` | `JNB bit 0x79,0x4630` | `0x45BE` `movx	@DPTR, A` [F0] | branch `0x4630`; next `0x45C2` | 16180 | 14001 | `j7es.asm:12202` via `code_59A5` | `30 79 6E` / match |
| `0x45C6` / `BB_45C2` | `JNB bit 0xE7,0x45CE` | `0x45C4` `mov	ACC, @R0` [86 E0] | branch `0x45CE`; next `0x45C9` | 16189 | 14010 | `j7es.asm:12211` via `code_59A5` | `30 E7 05` / match |
| `0x45CE` / `BB_45CE` | `JNB bit 0xE5,0x4630` | `0x45CC` `setb	RAM_26.7` [D2 37] | branch `0x4630`; next `0x45D1` | 16208 | 14021 | `j7es.asm:12222` via `code_59B0` | `30 E5 5F` / match |
| `0x45D1` / `BB_45D1` | `JNB bit 0x56,0x45F1` | `0x45CE` `jnb	ACC.5, code_5A2B` [30 E5 5F] | branch `0x45F1`; next `0x45D4` | 16209 | 14022 | `j7es.asm:12223` via `code_59B0` | `30 56 1D` / match |
| `0x45E6` / `BB_45DE` | `JNZ 0x45DE` | `0x45E4` `xrl	A, USSM` [65 64] | branch `0x45DE`; next `0x45E8` | 16221 | 14034 | `j7es.asm:12235` via `code_59C2` | `70 F6` / match |
| `0x460B` / `BB_4600` | `CJNE A,#0xFF,0x4600` | `0x4609` `mov	A, DPH` [E5 83] | branch `0x4600`; next `0x460E` | 16248 | 14061 | `j7es.asm:12262` via `code_59FB` | `B4 FF F2` / match |
| `0x461C` / `BB_4613` | `DJNZ R2,0x4613` | `0x461B` `inc	DPTR` [A3] | branch `0x4613`; next `0x461E` | 16269 | 14074 | `j7es.asm:12275` via `code_5A0E` | `DA F5` / match |
| `0x4657` / `BB_4651` | `JNB bit 0x48,0x465C` | `0x4655` `anl	A, #0FEh` [54 FE] | branch `0x465C`; next `0x465A` | 16313 | 14118 | `j7es.asm:12319` via `code_5A2B` | `30 48 02` / match |
## Область `0xD000..0xDFFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0xDF35` / `BB_DF24` | `CJNE A,#0x55,0xDF75` | `0xDF34` `movx	A, @DPTR` [E0] | branch `0xDF75`; next `0xDF38` | 46668 | 37673 | `j7es.asm:19939` via `RESET_0` | `B4 55 3D` / match |
| `0xDF3D` / `BB_DF38` | `CJNE A,#0xAA,0xDF75` | `0xDF3C` `movx	A, @DPTR` [E0] | branch `0xDF75`; next `0xDF40` | 46673 | 37678 | `j7es.asm:19944` via `RESET_0` | `B4 AA 35` / match |
| `0xDF42` / `BB_DF40` | `JB bit 0xE6,0xDF75` | `0xDF40` `mov	A, IP0` [E5 A9] | branch `0xDF75`; next `0xDF45` | 46676 | 37681 | `j7es.asm:19947` via `OLT` | `20 E6 30` / match |
| `0xDF5C` / `BB_DF57` | `JNZ 0xDF62` | `0xDF5A` `mov	A, DPL` [E5 82] | branch `0xDF62`; next `0xDF5E` | 46691 | 37696 | `j7es.asm:19962` via `code_EA05` | `70 04` / match |
| `0xDF65` / `BB_DF62` | `CJNE A,#0xF4,0xDF57` | `0xDF63` `mov	A, DPH` [E5 83] | branch `0xDF57`; next `0xDF68` | 46698 | 37703 | `j7es.asm:19969` via `code_EA10` | `B4 F4 EF` / match |
| `0xDF6A` / `BB_DF68` | `JNB bit 0xE0,0xDF72` | `0xDF68` `mov	A, P6` [E5 FA] | branch `0xDF72`; next `0xDF6D` | 46700 | 37705 | `j7es.asm:19971` via `code_EA10` | `30 E0 05` / match |
| `0xDF7E` / `BB_DF75` | `JNB bit 0xE6,0xDFA2` | `0xDF7D` `movc	A, @A+DPTR` [93] | branch `0xDFA2`; next `0xDF81` | 46712 | 37717 | `j7es.asm:19983` via `NO_OLT` | `30 E6 21` / match |
| `0xDF9D` / `BB_DF90` | `DJNZ 0xF0,0xDF90` | `0xDF9A` `mov	DPSEL, 0` [85 00 92] | branch `0xDF90`; next `0xDFA0` | 46735 | 37732 | `j7es.asm:19998` via `COPY_DALLAS_SN` | `D5 F0 F0` / match |
| `0xDFAC` / `BB_DFA8` | `JNC 0xDFBA` | `0xDFAA` `setb	SWDT` [D2 BE] | branch `0xDFBA`; next `0xDFAE` | 46743 | 37740 | `j7es.asm:20006` via `READ_DALLAS_SN` | `50 0C` / match |
| `0xDFB7` / `BB_DFB5` | `DJNZ 0xF0,0xDFB5` | `0xDFB6` `inc	DPTR` [A3] | branch `0xDFB5`; next `0xDFBA` | 46751 | 37748 | `j7es.asm:20014` via `code_EA3A` | `D5 F0 FB` / match |
