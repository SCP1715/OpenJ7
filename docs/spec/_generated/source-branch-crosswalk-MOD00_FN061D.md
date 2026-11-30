# Исходные строки для условных ветвей `MOD00_FN061D`

> Адреса взяты из ASEM listing и соединены с reference-BIN CFG по PC и байтам. Это индекс для исследования, не готовая семантическая спецификация.

Условных точек: 67; дуг перехода: 67; строки ASEM найдены для 67; побайтно совпали 67; несовпадений 0; не сопоставлено 0. Точные физические строки ASM найдены для 63 точек, неоднозначны для 4, не имеют буквального совпадения для 0.
Карта всех инструкций CFG-функции: 352; уникальное source-line соответствие: 313; неоднозначное: 39; буквальное соответствие не найдено: 0.
ASEM source-line index — номер строки в листинге после раскрытия include/macro, не физический номер строки в ASM-файле. Метка рядом с адресом нужна только для навигации и сама по себе не задаёт подсистему или режим.
Десять строк с `jnz ??NNNN` используют локальные метки, созданные ASEM при раскрытии RAM-capture macro. Предшествующая команда `xrl A,#CAPTURE_*_MODE` сохраняется в таблице для привязки ветви к режиму.

## Область `0x0000..0x0FFF`

| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |
|---|---|---|---|---:|---:|---|---|
| `0x0632` / `BB_061D` | `JZ 0x0637` | `0x0630` `mov	A, TH1` [E5 8D] | branch `0x0637`; next `0x0634` | 3166 | 2724 | `j7es.asm:1337` via `TF1_0` | `60 03` / match |
| `0x0647` / `BB_0637` | `DJNZ 0x46,0x0658` | `0x0645` `setb	EAL` [D2 AF] | branch `0x0658`; next `0x064A` | 3179 | 2737 | `j7es.asm:1350` via `code_5C3` | `D5 46 0E` / match |
| `0x0651` / `BB_064A` | `JZ 0x0658` | `0x064F` `mov	A, RAM_4A` [E5 4A] | branch `0x0658`; next `0x0653` | 3184 | 2742 | `ambiguous` via `code_5C3` | `60 05` / match |
| `0x0654` / `BB_0653` | `JZ 0x0658` | `0x0653` `inc	A` [04] | branch `0x0658`; next `0x0656` | 3186 | 2744 | `ambiguous` via `code_5C3` | `60 02` / match |
| `0x0658` / `BB_0658` | `JB bit 0x79,0x067E` | `0x0656` `mov	RAM_4A,	A` [F5 4A] | branch `0x067E`; next `0x065B` | 3190 | 2748 | `j7es.asm:1361` via `code_5E4` | `20 79 23` / match |
| `0x065B` / `BB_065B` | `JNB bit 0x9C,0x0676` | `0x0658` `jb	RAM_2F.1, code_64C` [20 79 23] | branch `0x0676`; next `0x065E` | 3191 | 2749 | `j7es.asm:1362` via `code_5E4` | `30 9C 18` / match |
| `0x065E` / `BB_065E` | `JB bit 0x7B,0x0676` | `0x065B` `jnb	REN0, code_644` [30 9C 18] | branch `0x0676`; next `0x0661` | 3192 | 2750 | `j7es.asm:1363` via `code_5E4` | `20 7B 15` / match |
| `0x0666` / `BB_0661` | `JC 0x067B` | `0x0664` `subb	A, #28h` [94 28] | branch `0x067B`; next `0x0668` | 3196 | 2754 | `j7es.asm:1367` via `code_5E4` | `40 13` / match |
| `0x0676` / `BB_0676` | `JNB bit 0x7B,0x067B` | `0x0674` `sjmp	code_649` [80 05] | branch `0x067B`; next `0x0679` | 3214 | 2764 | `j7es.asm:1377` via `code_644` | `30 7B 02` / match |
| `0x067B` / `BB_067B` | `JNB bit 0x79,0x06BB` | `0x0679` `inc	RAM_78` [05 78] | branch `0x06BB`; next `0x067E` | 3218 | 2768 | `j7es.asm:1381` via `code_649` | `30 79 3D` / match |
| `0x0684` / `BB_067E` | `JNZ 0x06BB` | `0x0682` `xrl	A, #14h` [64 14] | branch `0x06BB`; next `0x0686` | 3224 | 2774 | `j7es.asm:1387` via `code_64C` | `70 35` / match |
| `0x068E` / `BB_0686` | `JNZ 0x069C` | `0x068C` `xrl	A, #1` [64 01] | branch `0x069C`; next `0x0690` | 3230 | 2780 | `j7es.asm:1393` via `code_64C` | `70 0C` / match |
| `0x06A0` / `BB_069C` | `JC 0x06BB` | `0x069E` `subb	A, #0FAh` [94 FA] | branch `0x06BB`; next `0x06A2` | 3243 | 2793 | `j7es.asm:1406` via `code_66A` | `40 19` / match |
| `0x06BB` / `BB_06BB` | `JB bit 0x56,0x070F` | `0x06B9` `setb	REN0` [D2 9C] | branch `0x070F`; next `0x06BE` | 3262 | 2812 | `j7es.asm:1425` via `code_689` | `20 56 51` / match |
| `0x06C2` / `BB_06BE` | `JNZ 0x06CA` | `0x06C0` `anl	A, #10h` [54 10] | branch `0x06CA`; next `0x06C4` | 3273 | 2815 | `j7es.asm:1428` via `code_689` | `70 06` / match |
| `0x06C8` / `BB_06C4` | `JZ 0x070F` | `0x06C6` `anl	A, #20h` [54 20] | branch `0x070F`; next `0x06CA` | 3276 | 2818 | `j7es.asm:1431` via `code_689` | `60 45` / match |
| `0x06CE` / `BB_06CA` | `JZ 0x06F4` | `0x06CD` `movx	A, @DPTR` [E0] | branch `0x06F4`; next `0x06D0` | 3281 | 2823 | `j7es.asm:1436` via `code_6D6` | `60 24` / match |
| `0x06D6` / `BB_06D0` | `JZ 0x070F` | `0x06D5` `movx	A, @DPTR` [E0] | branch `0x070F`; next `0x06D8` | 3286 | 2828 | `j7es.asm:1441` via `code_6D6` | `60 37` / match |
| `0x06DA` / `BB_06D8` | `JNZ 0x070F` | `0x06D9` `movx	@DPTR, A` [F0] | branch `0x070F`; next `0x06DC` | 3289 | 2831 | `j7es.asm:1444` via `code_6D6` | `70 33` / match |
| `0x06E0` / `BB_06DC` | `JZ 0x06E8` | `0x06DE` `anl	A, #10h` [54 10] | branch `0x06E8`; next `0x06E2` | 3292 | 2834 | `j7es.asm:1447` via `code_6D6` | `60 06` / match |
| `0x06EC` / `BB_06E8` | `JZ 0x070F` | `0x06EA` `anl	A, #20h` [54 20] | branch `0x070F`; next `0x06EE` | 3301 | 2843 | `j7es.asm:1456` via `code_6F4` | `60 21` / match |
| `0x06FE` / `BB_06F4` | `JZ 0x070F` | `0x06FD` `movx	A, @DPTR` [E0] | branch `0x070F`; next `0x0700` | 3313 | 2855 | `j7es.asm:1468` via `code_700` | `60 0F` / match |
| `0x0702` / `BB_0700` | `JNZ 0x0709` | `0x0701` `movx	@DPTR, A` [F0] | branch `0x0709`; next `0x0704` | 3316 | 2858 | `j7es.asm:1471` via `code_700` | `70 05` / match |
| `0x070F` / `BB_070F` | `JB bit 0x56,0x0772` | `0x070E` `movx	@DPTR, A` [F0] | branch `0x0772`; next `0x0712` | 3328 | 2870 | `j7es.asm:1483` via `code_71B` | `20 56 60` / match |
| `0x0716` / `BB_0712` | `JZ 0x0772` | `0x0714` `anl	A, #0Fh` [54 0F] | branch `0x0772`; next `0x0718` | 3339 | 2873 | `ambiguous` via `code_71B` | `60 5A` / match |
| `0x071C` / `BB_0718` | `JZ 0x0754` | `0x071B` `movx	A, @DPTR` [E0] | branch `0x0754`; next `0x071E` | 3342 | 2876 | `j7es.asm:1489` via `code_71B` | `60 36` / match |
| `0x0724` / `BB_071E` | `JZ 0x0772` | `0x0723` `movx	A, @DPTR` [E0] | branch `0x0772`; next `0x0726` | 3347 | 2881 | `ambiguous` via `code_71B` | `60 4C` / match |
| `0x0728` / `BB_0726` | `JNZ 0x0772` | `0x0727` `movx	@DPTR, A` [F0] | branch `0x0772`; next `0x072A` | 3350 | 2884 | `j7es.asm:1497` via `code_71B` | `70 48` / match |
| `0x072C` / `BB_072A` | `JNB bit 0xE0,0x0736` | `0x072A` `mov	A, RAM_7C` [E5 7C] | branch `0x0736`; next `0x072F` | 3352 | 2886 | `j7es.asm:1499` via `code_71B` | `30 E0 07` / match |
| `0x0736` / `BB_0736` | `JNB bit 0xE1,0x0740` | `0x0734` `sjmp	code_77E` [80 3C] | branch `0x0740`; next `0x0739` | 3359 | 2893 | `j7es.asm:1506` via `code_742` | `30 E1 07` / match |
| `0x0740` / `BB_0740` | `JNB bit 0xE2,0x074A` | `0x073E` `sjmp	code_77E` [80 32] | branch `0x074A`; next `0x0743` | 3366 | 2900 | `j7es.asm:1513` via `code_74C` | `30 E2 07` / match |
| `0x074A` / `BB_074A` | `JNB bit 0xE3,0x0772` | `0x0748` `sjmp	code_77E` [80 28] | branch `0x0772`; next `0x074D` | 3373 | 2907 | `j7es.asm:1520` via `code_756` | `30 E3 25` / match |
| `0x075B` / `BB_0754` | `JZ 0x0772` | `0x075A` `movx	A, @DPTR` [E0] | branch `0x0772`; next `0x075D` | 3383 | 2917 | `j7es.asm:1530` via `code_760` | `60 15` / match |
| `0x075F` / `BB_075D` | `JNZ 0x0766` | `0x075E` `movx	@DPTR, A` [F0] | branch `0x0766`; next `0x0761` | 3386 | 2920 | `j7es.asm:1533` via `code_760` | `70 05` / match |
| `0x0772` / `BB_0772` | `JB bit 0x45,0x0795` | `0x0771` `movx	@DPTR, A` [F0] | branch `0x0795`; next `0x0775` | 3414 | 2940 | `j7es.asm:1553` via `code_77E` | `20 45 20` / match |
| `0x077A` / `BB_0775` | `JB bit 0xE0,0x0792` | `0x0779` `movc	A, @A+DPTR` [93] | branch `0x0792`; next `0x077D` | 3419 | 2945 | `j7es.asm:1558` via `code_77E` | `20 E0 15` / match |
| `0x077F` / `BB_077D` | `JZ 0x0784` | `0x077D` `mov	A, RAM_67` [E5 67] | branch `0x0784`; next `0x0781` | 3425 | 2951 | `j7es.asm:1564` via `code_784` | `60 03` / match |
| `0x0781` / `BB_0781` | `DJNZ 0x67,0x0795` | `0x077F` `jz	code_78B` [60 03] | branch `0x0795`; next `0x0784` | 3426 | 2952 | `j7es.asm:1565` via `code_784` | `D5 67 11` / match |
| `0x0789` / `BB_0784` | `JC 0x0798` | `0x0787` `subb	A, PSM` [95 65] | branch `0x0798`; next `0x078B` | 3432 | 2958 | `j7es.asm:1571` via `code_78B` | `40 0D` / match |
| `0x078B` / `BB_078B` | `JNB bit 0xE7,0x079D` | `0x0789` `jc	code_79C` [40 0D] | branch `0x079D`; next `0x078E` | 3433 | 2959 | `j7es.asm:1572` via `code_78B` | `30 E7 0F` / match |
| `0x0798` / `BB_0798` | `JB bit 0xE7,0x079D` | `0x0795` `ljmp	code_83B` [02 08 37] | branch `0x079D`; next `0x079B` | 3444 | 2970 | `j7es.asm:1583` via `code_79C` | `20 E7 02` / match |
| `0x079D` / `BB_079D` | `JNZ 0x07B2` | `0x079B` `mov	A, #80h` [74 80] | branch `0x07B2`; next `0x079F` | 3448 | 2974 | `j7es.asm:1587` via `code_7A1` | `70 13` / match |
| `0x07A1` / `BB_079F` | `JZ 0x0795` | `0x079F` `mov	A, RAM_66` [E5 66] | branch `0x0795`; next `0x07A3` | 3450 | 2976 | `j7es.asm:1589` via `code_7A1` | `60 F2` / match |
| `0x07A3` / `BB_07A3` | `CJNE A,#0xFF,0x07A8` | `0x07A1` `jz	code_799` [60 F2] | branch `0x07A8`; next `0x07A6` | 3451 | 2977 | `j7es.asm:1590` via `code_7A1` | `B4 FF 02` / match |
| `0x07A8` / `BB_07A8` | `CJNE A,#0x01,0x07B1` | `0x07A6` `sjmp	code_7AF` [80 03] | branch `0x07B1`; next `0x07AB` | 3456 | 2982 | `j7es.asm:1595` via `code_7AC` | `B4 01 06` / match |
| `0x07BC` / `BB_07B2` | `CJNE A,0xF0,0x07C1` | `0x07BA` `add	A, #80h` [24 80] | branch `0x07C1`; next `0x07BF` | 3480 | 2998 | `j7es.asm:1611` via `code_7B6` | `B5 F0 02` / match |
| `0x07C1` / `BB_07C1` | `JNC 0x07DB` | `0x07BF` `sjmp	code_7F7` [80 32] | branch `0x07DB`; next `0x07C3` | 3485 | 3003 | `j7es.asm:1616` via `code_7C5` | `50 18` / match |
| `0x07CC` / `BB_07C3` | `CJNE A,0xF0,0x07D1` | `0x07CA` `mov	A, RAM_66` [E5 66] | branch `0x07D1`; next `0x07CF` | 3491 | 3009 | `j7es.asm:1622` via `code_7C5` | `B5 F0 02` / match |
| `0x07D4` / `BB_07D1` | `JNZ 0x07F3` | `0x07D2` `mov	RAM_66,	A` [F5 66] | branch `0x07F3`; next `0x07D6` | 3498 | 3016 | `j7es.asm:1629` via `code_7D5` | `70 1D` / match |
| `0x07E6` / `BB_07DB` | `CJNE A,0xF0,0x07EB` | `0x07E4` `mov	A, RAM_66` [E5 66] | branch `0x07EB`; next `0x07E9` | 3511 | 3029 | `j7es.asm:1642` via `code_7DF` | `B5 F0 02` / match |
| `0x07EE` / `BB_07EB` | `JNZ 0x07F3` | `0x07EC` `mov	RAM_66,	A` [F5 66] | branch `0x07F3`; next `0x07F0` | 3518 | 3036 | `j7es.asm:1649` via `code_7EF` | `70 03` / match |
| `0x07F5` / `BB_07F3` | `JB bit 0xE7,0x0807` | `0x07F3` `mov	A, RAM_66` [E5 66] | branch `0x0807`; next `0x07F8` | 3531 | 3041 | `j7es.asm:1654` via `code_7F7` | `20 E7 0F` / match |
| `0x082B` / `BB_0814` | `JB bit 0xE1,0x0834` | `0x0829` `add	A, B` [25 F0] | branch `0x0834`; next `0x082E` | 3563 | 3073 | `j7es.asm:1686` via `code_818` | `20 E1 06` / match |
| `0x083A` / `BB_0837` | `JZ 0x08B2` | `0x0839` `inc	A` [04] | branch `0x08B2`; next `0x083C` | 3579 | 3089 | `j7es.asm:1702` via `code_83B` | `60 76` / match |
| `0x083C` / `BB_083C` | `JNB bit 0x08,0x087D` | `0x083A` `jz	code_8AB` [60 76] | branch `0x087D`; next `0x083F` | 3580 | 3090 | `j7es.asm:1703` via `code_83B` | `30 08 3E` / match |
| `0x0846` / `BB_083F` | `JNB bit 0xE4,0x084B` | `0x0844` `mov	R0, #53h` [78 53] | branch `0x084B`; next `0x0849` | 3594 | 3096 | `j7es.asm:1709` via `code_83B` | `30 E4 02` / match |
| `0x0852` / `BB_0852` | `JB bit 0xDC,0x0852` | `0x084F` `mov	ADDATL,	#0` [75 DA 00] | branch `0x0852`; next `0x0855` | 3605 | 3107 | `j7es.asm:1720` via `code_84B` | `20 DC FD` / match |
| `0x085A` / `BB_0855` | `JBC bit 0x43,0x084D` | `0x0857` `mov	B, ADDATH` [85 D9 F0] | branch `0x084D`; next `0x085D` | 3608 | 3110 | `j7es.asm:1723` via `code_84B` | `10 43 F0` / match |
| `0x0885` / `BB_0885` | `JB bit 0xDC,0x0885` | `0x0882` `mov	ADDATL,	#0` [75 DA 00] | branch `0x0885`; next `0x0888` | 3636 | 3138 | `j7es.asm:1751` via `code_87E` | `20 DC FD` / match |
| `0x088A` / `BB_0888` | `JBC bit 0x43,0x087F` | `0x0888` `mov	A, ADDATH` [E5 D9] | branch `0x087F`; next `0x088D` | 3638 | 3140 | `j7es.asm:1753` via `code_87E` | `10 43 F2` / match |
| `0x08A5` / `BB_088D` | `JNC 0x08A9` | `0x08A3` `addc	A, RAM_31` [35 31] | branch `0x08A9`; next `0x08A7` | 3660 | 3154 | `j7es.asm:1767` via `code_87E` | `50 02` / match |
| `0x08B2` / `BB_08B2` | `JB bit 0x01,0x08BA` | `0x08B0` `setb	EAL` [D2 AF] | branch `0x08BA`; next `0x08B5` | 3673 | 3167 | `j7es.asm:1780` via `code_8AB` | `20 01 05` / match |
| `0x08B5` / `BB_08B5` | `JB bit 0x02,0x08BA` | `0x08B2` `jb	Hardware.1, code_pwm` [20 01 05] | branch `0x08BA`; next `0x08B8` | 3674 | 3168 | `j7es.asm:1781` via `code_8AB` | `20 02 02` / match |
| `0x08C6` / `BB_08BA` | `CJNE A,0x00,0x08C9` | `0x08C4` `mov	A, RAM_76` [E5 76] | branch `0x08C9`; next `0x08C9` | 3685 | 3179 | `j7es.asm:1792` via `code_pwm` | `B5 00 00` / match |
| `0x08CC` / `BB_08CC` | `JNB bit 0xB5,0x08DD` | `0x08CA` `mov	P5.2, C` [92 FA] | branch `0x08DD`; next `0x08CF` | 3692 | 3186 | `j7es.asm:1799` via `code_8BB` | `30 B5 0E` / match |
| `0x08CF` / `BB_08CF` | `JBC bit 0x3C,0x08D4` | `0x08CC` `jnb	P3.5, code_8CC` [30 B5 0E] | branch `0x08D4`; next `0x08D2` | 3693 | 3187 | `j7es.asm:1800` via `code_8BB` | `10 3C 02` / match |
| `0x08EB` / `BB_08DF` | `JNB bit 0x8F,0x08F0` | `0x08E9` `pop	PSW` [D0 D0] | branch `0x08F0`; next `0x08EE` | 3725 | 3211 | `j7es.asm:1824` via `code_8CE` | `30 8F 02` / match |
