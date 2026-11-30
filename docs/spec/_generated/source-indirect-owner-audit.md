# CFG-владельцы косвенных обращений к IDATA

> Статический source/ASEM/BIN crosswalk; не доказывает естественное исполнение или lifetime.

Operand sites: 122; owner statuses: `{'ambiguous-cfg-owner': 1, 'byte-verified-without-cfg-owner': 1, 'unique-cfg-owner': 120}`.
Reference BIN SHA-256: `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`.

| Файл:строка | Label / инструкция | Доступ / адресация | Target | CFG-функции | Root-контексты | Роль | Статус |
|---|---|---|---|---|---|---|---|
| `j7es.asm:874` | `code_37B` / `mov @R0,RAM_40` | `write` / `IDATA` | 0x90 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:902` | `code_382` / `mov A,@R0` | `read` / `IDATA` | 0x80..0x8F | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:915` | `code_3AB` / `mov RAM_11,@R0` | `read` / `IDATA` | 0x80..0x8F | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:917` | `code_3AB` / `mov A,@R0` | `read` / `IDATA` | 0x80..0x8F | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:930` | `code_3BE` / `mov RAM_13,@R0` | `read` / `IDATA` | 0x80..0x8F | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:935` | `code_3C5` / `mov A,@R0` | `read` / `IDATA` | 0x80..0x8F | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:948` | `code_3D2` / `mov RAM_15,@R0` | `read` / `IDATA` | 0x80..0x8F | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:950` | `code_3D2` / `mov A,@R0` | `read` / `IDATA` | 0x80..0x8F | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:963` | `code_3E5` / `mov RAM_17,@R0` | `read` / `IDATA` | 0x80..0x8F | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1074` | `code_439` / `cjne @R1,#3,code_45C` | `read` / `IDATA` | 0x90 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1086` | `code_45C` / `cjne @R1,#1,code_48B` | `read` / `IDATA` | 0x90 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1217` | `code_501` / `cjne @R1,#0,code_524` | `read` / `IDATA` | 0x90 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1229` | `code_524` / `cjne @R1,#2,code_553` | `read` / `IDATA` | 0x90 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1390` | `code_64C` / `inc @R0` | `read-write` / `IDATA` | 0x92 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1391` | `code_64C` / `mov A,@R0` | `read` / `IDATA` | 0x92 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1395` | `code_64C` / `mov S0RELL,@R0` | `read` / `IDATA` | 0xA8 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1397` | `code_64C` / `mov @R0,#0` | `write` / `IDATA` | 0x91 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1403` | `code_66A` / `mov A,@R0` | `read` / `IDATA` | 0x92 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1417` | `code_66A` / `mov @R0,A` | `write` / `IDATA` | 0x91 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1806` | `code_8C3` / `inc @R0` | `read-write` / `IDATA` | 0xC0 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1808` | `code_8C3` / `inc @R0` | `read-write` / `IDATA` | 0xC1 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1810` | `code_8C3` / `inc @R0` | `read-write` / `IDATA` | 0xC2 | MOD00_FN061D | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1904` | `code_910` / `mov @R0,RAM_A` | `write` / `IDATA` | 0xA0..0xA7 | MOD00_FN08F1 | vector:0x0003 | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:1906` | `code_910` / `mov @R0,RAM_B` | `write` / `IDATA` | 0xA0..0xA7 | MOD00_FN08F1 | vector:0x0003 | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:4614` | `code_2508` / `mov A,@R0` | `read` / `IDATA` | 0xAB | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:4630` | `code_2548` / `mov @R0,A` | `write` / `IDATA` | 0xAB | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:4658` | `code_25F2` / `mov @R0,#0` | `write` / `IDATA` | 0x01..0x2C | MOD00_FNDF24 | reset | `startup-clear` | `unique-cfg-owner` |
| `j7es.asm:4665` | `code_25F8` / `mov @R0,#0` | `write` / `IDATA` | 0x2E..0xFF | MOD00_FNDF24 | reset | `startup-clear` | `unique-cfg-owner` |
| `j7es.asm:5900` | `code_2D53` / `mov A,@R0` | `read` / `IDATA` | 0x93 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8152` | `code_42BF` / `mov @R0,#0A5h` | `write` / `IDATA` | 0xAB | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8369` | `code_4418` / `mov RAM_14,@R0` | `read` / `IDATA` | 0x80 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8371` | `code_4418` / `mov RAM_15,@R0` | `read` / `IDATA` | 0x81 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8373` | `code_4418` / `mov RAM_16,@R0` | `read` / `IDATA` | 0x82 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8375` | `code_4418` / `mov RAM_17,@R0` | `read` / `IDATA` | 0x83 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8377` | `code_4418` / `mov RAM_10,@R0` | `read` / `IDATA` | 0x84 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8379` | `code_4418` / `mov RAM_11,@R0` | `read` / `IDATA` | 0x85 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8381` | `code_4418` / `mov RAM_12,@R0` | `read` / `IDATA` | 0x86 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:8383` | `code_4418` / `mov RAM_13,@R0` | `read` / `IDATA` | 0x87 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10060` | `code_4E64` / `mov A,@R0` | `read` / `IDATA` | 0xAC | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10063` | `code_4E64` / `mov A,@R0` | `read` / `IDATA` | 0xAD | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10072` | `code_4E72` / `mov A,@R0` | `read` / `IDATA` | 0xAC..0xAF | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10081` | `code_4E7B` / `mov A,@R0` | `read` / `IDATA` | 0xAC..0xAF | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10866` | `code_523F` / `mov A,@R1` | `read` / `IDATA` | 0xAC..0xAF | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10955` | `code_52B8` / `mov @R0,A` | `write` / `IDATA` | 0x80..0x8F | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10957` | `code_52B8` / `mov @R0,B` | `write` / `IDATA` | 0x80..0x8F | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10959` | `code_52B8` / `mov @R0,RAM_3` | `write` / `IDATA` | 0x80..0x8F | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:10961` | `code_52B8` / `mov @R0,RAM_1` | `write` / `IDATA` | 0x80..0x8F | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:11615` | `code_55B0` / `xch A,@R0` | `read` / `IDATA` | 0xC0 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:11623` | `code_55D8` / `xch A,@R0` | `read` / `IDATA` | 0xC1 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:11634` | `code_55E1` / `xch A,@R0` | `read` / `IDATA` | 0xC2 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:12205` | `code_59A5` / `mov ACC,@R0` | `read` / `IDATA` | 0x91 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:12214` | `code_59A5` / `mov @R0,A` | `write` / `IDATA` | 0x91 | MOD00_FNDF24 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:13983` | `code_B419` / `mov @R0,#0` | `write` / `IDATA` | 0xAC..0xAF | MOD00_FNB516 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:14012` | `code_B43F` / `mov @R0,A` | `write` / `IDATA` | 0xAC..0xAF | MOD00_FNB516, MOD00_FNB63A | reset | `runtime-data-access` | `ambiguous-cfg-owner` |
| `j7es.asm:14039` | `code_B44E` / `mov A,@R0` | `read` / `IDATA` | 0xAC..0xAF | MOD00_FNB516 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:14189` | `code_B508` / `mov @R0,A` | `write` / `IDATA` | 0xAC..0xAF | MOD00_FNB516 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:14220` | `code_B53D` / `mov @R0,#0` | `write` / `IDATA` | 0xAC..0xAF | MOD00_FNB63A | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:14240` | `code_B552` / `mov A,@R0` | `read` / `IDATA` | 0xAC..0xAF | MOD00_FNB63A | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:14342` | `code_B5D2` / `mov @R0,A` | `write` / `IDATA` | 0xAC..0xAF | MOD00_FNB63A | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:15145` | `INIT_S0` / `mov @R0,#0D0h` | `write` / `IDATA` | 0xA8 | MOD00_FNBFD6 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:15152` | `INIT_S0` / `mov @R0,#0` | `write` / `IDATA` | 0x93 | MOD00_FNBFD6 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:15185` | `INIT_TRT_BUF` / `mov @R0,A` | `write` / `IDATA` | 0x92 | MOD00_FNC008 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:15338` | `code_C2AD` / `mov A,@R0` | `read` / `IDATA` | 0x20..0xAF | MOD00_FNC07E | reset | `response-serialization` | `unique-cfg-owner` |
| `j7es.asm:15488` | `GET_ERROR_CODE` / `mov @R0,A` | `write` / `IDATA` | 0x93 | MOD00_FNC100 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:15534` | `code_C541` / `inc @R0` | `read-write` / `IDATA` | 0x93 | MOD00_FNC100 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:15963` | `code_D536` / `subb A,@R0` | `read` / `IDATA` | 0x73 | MOD00_FNCBBC | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:15972` | `code_D543` / `mov A,@R0` | `read` / `IDATA` | 0x73 | MOD00_FNCBBC | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:15992` | `code_D558` / `mov @R0,A` | `write` / `IDATA` | 0x91 | MOD00_FNCBBC | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16004` | `PROC_MSG` / `mov @R0,A` | `write` / `IDATA` | 0xA9 | MOD00_FNCBFE | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16009` | `PROC_MSG` / `mov @R0,A` | `write` / `IDATA` | 0xAA | MOD00_FNCBFE | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16017` | `code_D56F` / `mov @R0,A` | `write` / `IDATA` | 0xAA | MOD00_FNCBFE | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16021` | `code_D576` / `mov A,@R0` | `read` / `IDATA` | 0x91 | MOD00_FNCBFE | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16040` | `PROC_MSG_ERR` / `mov ACC,@R0` | `read` / `IDATA` | 0x91 | MOD00_FNCC26 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16067` | `code_D59B` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FNCC26 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16083` | `code_D59B` / `mov A,@R0` | `read` / `IDATA` | 0xAA | MOD00_FNCC26 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16117` | `CLR_MSG` / `mov @R0,#0` | `write` / `IDATA` | 0x91 | MOD00_FNCC75 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16131` | `FMT_RPL` / `mov A,@R0` | `read` / `IDATA` | 0xAA | MOD00_FNCC84 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16330` | `code_D6F2` / `mov @R0,#0F3h` | `write` / `IDATA` | 0xA8 | MOD00_FNCD4B | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16339` | `code_D70A` / `mov @R0,#0F7h` | `write` / `IDATA` | 0xA8 | MOD00_FNCD4B | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16378` | `code_D728` / `mov @R0,#0D0h` | `write` / `IDATA` | 0xA8 | MOD00_FNCDA1 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16403` | `code_D750` / `mov A,@R0` | `read` / `IDATA` | 0x91 | MOD00_FNCDC9 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16405` | `code_D750` / `mov @R0,A` | `write` / `IDATA` | 0x91 | MOD00_FNCDC9 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16893` | `code_D9E8` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND01D | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16909` | `code_D9E8` / `mov A,@R0` | `read` / `IDATA` | 0xAA | MOD00_FND01D | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:16935` | `code_DA23` / `mov @R0,A` | `write` / `IDATA` | 0x93 | MOD00_FND04E | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17241` | `code_DBE3` / `mov A,@R0` | `read` / `IDATA` | 0x93 | MOD00_FND20C | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17253` | `code_DBE3` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND20C | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17294` | `code_DC28` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND251 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17310` | `code_DC28` / `mov A,@R0` | `read` / `IDATA` | 0xAA | MOD00_FND251 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17342` | `FMT_RPL_RLI_ASS` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND28B | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17390` | `FMT_RPL_RLI_EOL` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND2D6 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17438` | `code_DCF8` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND321 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17483` | `code_DD3C` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND365 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17524` | `FMT_RPL_RLI_BSN` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND3A2 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17556` | `FMT_RPL_RLI_ESN` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND3CD | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17588` | `FMT_RPL_RLI_MD` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND3F8 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17620` | `FMT_RPL_REI_VIN` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND423 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17652` | `FMT_RPL_REI_RSC` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND44E | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:17685` | `code_DEBF` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | — | — | `runtime-data-access` | `byte-verified-without-cfg-owner` |
| `j7es.asm:18381` | `code_E2A8` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND77E | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:18532` | `code_E349` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND82D | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:18647` | `code_E3DC` / `mov @R0,#0D0h` | `write` / `IDATA` | 0xA8 | MOD00_FND8C9 | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:18648` | `code_E3DC` / `mov S0RELL,@R0` | `read` / `IDATA` | 0xA8 | MOD00_FND8C9 | vector:0x001B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:18709` | `code_E415` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND8E0 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:18834` | `code_E49F` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FND967 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:18932` | `code_E535` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FNDA2D | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es.asm:19493` | `code_E79B` / `mov A,@R0` | `read` / `IDATA` | 0xA9 | MOD00_FNDCAC | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_funcs.asm:55` | `FLAGS_INIT` / `mov @R0,A` | `write` / `IDATA` | 0xB5 | MOD00_FNE7C5 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_f.asm:10` | `PROC_MSG_IOLI_HSP` / `mov A,@R0` | `read` / `IDATA` | 0x91 | MOD00_FNE853 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_f.asm:12` | `PROC_MSG_IOLI_HSP` / `mov @R0,A` | `write` / `IDATA` | 0x91 | MOD00_FNE853 | reset | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:12` | `HSP_SEND_MSG` / `subb A,@R0` | `read` / `IDATA` | 0xB0 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:16` | `HSP_SEND_MSG` / `mov @R0,A` | `write` / `IDATA` | 0xB0 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:20` | `HSP_SEND_MSG` / `subb A,@R0` | `read` / `IDATA` | 0xB1 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:24` | `HSP_SEND_MSG` / `mov @R0,A` | `write` / `IDATA` | 0xB1 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:27` | `HSP_SEND_MSG` / `inc @R0` | `read-write` / `IDATA` | 0xB2 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:31` | `HSP_SEND_MSG` / `add A,@R0` | `read` / `IDATA` | 0xB3 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:32` | `HSP_SEND_MSG` / `mov @R0,A` | `write` / `IDATA` | 0xB3 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:36` | `HSP_SEND_MSG` / `addc A,@R0` | `read` / `IDATA` | 0xB4 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:37` | `HSP_SEND_MSG` / `mov @R0,A` | `write` / `IDATA` | 0xB4 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:42` | `HSP_SEND_MSG` / `mov B,@R0` | `read` / `IDATA` | 0xB0..0xB5 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:54` | `HSP_SM_2` / `xch A,@R0` | `read` / `IDATA` | 0xB2..0xB4 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |
| `j7es_hsp_m.asm:86` | `HSP_SM_2` / `mov @R0,#2` | `write` / `IDATA` | 0x92 | MOD00_FN0105 | vector:0x006B | `runtime-data-access` | `unique-cfg-owner` |

## Роли обращений

| Роль | Число sites |
|---|---:|
| `response-serialization` | 1 |
| `runtime-data-access` | 119 |
| `startup-clear` | 2 |

## Косвенные адреса с межконтекстными read/write-кандидатами

Runtime-кандидатов адреса: 23. Очистка при старте и чтение сериализатором ответа здесь исключены; направления — пересечение root-наборов, не временная или причинная связь.

| IDATA | Пишущие roots | Читающие roots | Возможные направления | Write sites | Read sites |
|---|---|---|---|---|---|
| `0x80` | reset | reset, vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:8369, j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x81` | reset | reset, vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:8371, j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x82` | reset | reset, vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:8373, j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x83` | reset | reset, vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:8375, j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x84` | reset | reset, vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:8377, j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x85` | reset | reset, vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:8379, j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x86` | reset | reset, vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:8381, j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x87` | reset | reset, vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:8383, j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x88` | reset | vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x89` | reset | vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x8A` | reset | vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x8B` | reset | vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x8C` | reset | vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x8D` | reset | vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x8E` | reset | vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x8F` | reset | vector:0x006B | reset→vector:0x006B | j7es.asm:10955, j7es.asm:10957, j7es.asm:10959, j7es.asm:10961 | j7es.asm:902, j7es.asm:915, j7es.asm:917, j7es.asm:930, j7es.asm:935, j7es.asm:948, j7es.asm:950, j7es.asm:963 |
| `0x91` | reset, vector:0x001B | reset | vector:0x001B→reset | j7es.asm:12214, j7es.asm:1397, j7es.asm:1417, j7es.asm:15992, j7es.asm:16117, j7es.asm:16405, j7es_hsp_f.asm:12 | j7es.asm:12205, j7es.asm:16021, j7es.asm:16040, j7es.asm:16403, j7es_hsp_f.asm:10 |
| `0x92` | reset, vector:0x001B, vector:0x006B | vector:0x001B | reset→vector:0x001B, vector:0x006B→vector:0x001B | j7es.asm:1390, j7es.asm:15185, j7es_hsp_m.asm:86 | j7es.asm:1390, j7es.asm:1391, j7es.asm:1403 |
| `0xA8` | reset, vector:0x001B | vector:0x001B | reset→vector:0x001B | j7es.asm:15145, j7es.asm:16330, j7es.asm:16339, j7es.asm:16378, j7es.asm:18647 | j7es.asm:1395, j7es.asm:18648 |
| `0xB5` | reset | vector:0x006B | reset→vector:0x006B | j7es_funcs.asm:55 | j7es_hsp_m.asm:42 |
| `0xC0` | vector:0x001B | reset, vector:0x001B | vector:0x001B→reset | j7es.asm:1806 | j7es.asm:11615, j7es.asm:1806 |
| `0xC1` | vector:0x001B | reset, vector:0x001B | vector:0x001B→reset | j7es.asm:1808 | j7es.asm:11623, j7es.asm:1808 |
| `0xC2` | vector:0x001B | reset, vector:0x001B | vector:0x001B→reset | j7es.asm:1810 | j7es.asm:11634, j7es.asm:1810 |

## Ограничения

- A CFG owner is assigned only when source label context, normalized instruction statement, ASEM candidate bytes, and raw reference-BIN bytes all match.
- The mapping is a static address candidate. A CFG root context does not establish natural reachability, temporal overlap, or a live value lifetime.
- Macro sites are mapped only when their complete ordered instruction body occurs in the active ASEM listing; this identifies an expansion, not proof that its call is naturally reached.
- A source statement may resolve to multiple CFG functions; all candidates are retained rather than selecting one.
- A byte-matching address without a CFG owner is not treated as a byte mismatch or as proof of runtime execution.
