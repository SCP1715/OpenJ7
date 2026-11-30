# Перекрёстные ссылки битовых RAM-символов

Автогенерируемый индекс по закреплённым ASM-файлам и карте RAM. Классы
доступа эвристические; строки macro-definition — шаблоны, не отдельные
исполнения. Отчёт не разрешает вычисляемые адреса и не доказывает
достижимость или соответствие BIN.

Источник: `local-diagnostics/j7esa-v0.4.9-git\source`; RAM map SHA-256: `64E9BFA97F99B0B578BC483F6C4B620B9601DD02FF5351B45582E5F663D358AD`.

## Совпадения числовых значений адресов

Совпадение цифр не означает один storage: прямой адрес байта и bit-address
относятся к разным адресным пространствам. Список строится только по
именованным whole-byte и bit-операндам из закреплённых ASM-файлов.

| Число | Прямой байт | Битовый операнд |
|---:|---|---|
| `0x00` | `RAM_0` | `Hardware.0` |
| `0x01` | `RAM_1` | `Hardware.1` |
| `0x03` | `RAM_3` | `Hardware.3` |
| `0x04` | `RAM_4` | `Hardware.4` |
| `0x05` | `RAM_5` | `Hardware.5` |
| `0x06` | `RAM_6` | `Hardware.6` |
| `0x08` | `RAM_8` | `Options.0` |
| `0x09` | `RAM_9` | `Options.1` |
| `0x0A` | `RAM_A` | `Options.2` |
| `0x0B` | `RAM_B` | `Options.3` |
| `0x0E` | `RAM_E` | `Options.6` |
| `0x0F` | `RAM_F` | `Options.7` |
| `0x10` | `RAM_10` | `RAM_22.0` |
| `0x11` | `RAM_11` | `RAM_22.1` |
| `0x13` | `RAM_13` | `RAM_22.3` |
| `0x14` | `RAM_14` | `RAM_22.4` |
| `0x15` | `RAM_15` | `RAM_22.5` |
| `0x16` | `RAM_16` | `RAM_22.6` |
| `0x18` | `RAM_18` | `RAM_23.0` |
| `0x1C` | `RAM_1C` | `RAM_23.4` |
| `0x1D` | `RAM_1D` | `RAM_23.5` |
| `0x20` | `Hardware` | `RAM_24.0` |
| `0x22` | `RAM_22` | `RAM_24.2` |
| `0x23` | `RAM_23` | `RAM_24.3` |
| `0x24` | `RAM_24` | `RAM_24.4` |
| `0x25` | `RAM_25` | `RAM_24.5` |
| `0x2D` | `RAM_2D` | `RAM_25.5` |
| `0x2E` | `RAM_2E` | `RAM_25.6` |
| `0x30` | `RAM_30` | `RAM_26.0` |
| `0x31` | `RAM_31` | `RAM_26.1` |
| `0x32` | `RAM_32` | `RAM_26.2` |
| `0x33` | `RAM_33` | `RAM_26.3` |
| `0x34` | `RAM_34` | `RAM_26.4` |
| `0x35` | `RAM_35` | `RAM_26.5` |
| `0x36` | `RAM_36` | `RAM_26.6` |
| `0x37` | `RAM_37` | `RAM_26.7` |
| `0x38` | `RAM_38` | `RAM_27.0` |
| `0x39` | `RAM_39` | `RAM_27.1` |
| `0x3A` | `RAM_3A` | `RAM_27.2` |
| `0x3B` | `RAM_3B` | `RAM_27.3` |
| `0x3C` | `RAM_3C` | `RAM_27.4` |
| `0x3D` | `RAM_3D` | `RAM_27.5` |
| `0x3E` | `RAM_3E` | `RAM_27.6` |
| `0x3F` | `RAM_3F` | `RAM_27.7` |
| `0x40` | `RAM_40` | `RAM_28.0` |
| `0x41` | `RAM_41` | `RAM_28.1` |
| `0x42` | `RAM_42` | `RAM_28.2` |
| `0x43` | `RAM_43` | `RAM_28.3` |
| `0x44` | `RAM_44` | `RAM_28.4` |
| `0x45` | `RAM_45` | `RAM_28.5` |
| `0x46` | `RAM_46` | `RAM_28.6` |
| `0x47` | `PRESS_LO` | `RAM_28.7` |
| `0x48` | `PRESS_HI` | `RAM_29.0` |
| `0x49` | `TWAT` | `RAM_29.1` |
| `0x4A` | `RAM_4A` | `RAM_29.2` |
| `0x4B` | `RAM_4B` | `RAM_29.3` |
| `0x4C` | `RAM_4C` | `RAM_29.4` |
| `0x4D` | `BASE_KNOCK` | `RAM_29.5` |
| `0x4E` | `TWAT_RT` | `RAM_29.6` |
| `0x4F` | `RAM_4F` | `RAM_29.7` |
| `0x50` | `RAM_50` | `RAM_2A.0` |
| `0x51` | `RAM_51` | `RAM_2A.1` |
| `0x52` | `THR_CODE` | `RAM_2A.2` |
| `0x53` | `RPM_XX` | `RAM_2A.3` |
| `0x54` | `RPM_1` | `RAM_2A.4` |
| `0x55` | `RPM` | `RAM_2A.5` |
| `0x56` | `RAM_56` | `RAM_2A.6` |
| `0x57` | `RPM_RT` | `RAM_2A.7` |
| `0x58` | `RPM_RT_32` | `RAM_2B.0` |
| `0x59` | `LAUNCH_UOZ_OFFSET` | `RAM_2B.1` |
| `0x5A` | `RAM_5A` | `RAM_2B.2` |
| `0x5B` | `RAM_5B` | `RAM_2B.3` |
| `0x5C` | `GBC_RT` | `RAM_2B.4` |
| `0x5D` | `GBC_RT_32` | `RAM_2B.5` |
| `0x5E` | `RPM_THR_3D_RT` | `RAM_2B.6` |
| `0x5F` | `RPM_GBC_3D_RT` | `RAM_2B.7` |
| `0x60` | `ALF_1` | `RAM_2C.0` |
| `0x61` | `ALF_2` | `RAM_2C.1` |
| `0x62` | `UOZXX_1` | `RAM_2C.2` |
| `0x63` | `UOZXX_2` | `RAM_2C.3` |
| `0x65` | `PSM` | `RAM_2C.5` |
| `0x66` | `RAM_66` | `RAM_2C.6` |
| `0x67` | `RAM_67` | `RAM_2C.7` |
| `0x6D` | `DELTA_RPM_XX` | `RAM_2D.5` |
| `0x6E` | `RAM_6E` | `RAM_2D.6` |
| `0x6F` | `RAM_6F` | `RAM_2D.7` |
| `0x70` | `RAM_70` | `RAM_2E.0` |
| `0x71` | `RAM_71` | `RAM_2E.1` |
| `0x72` | `RAM_72` | `RAM_2E.2` |
| `0x73` | `RAM_73` | `RAM_2E.3` |
| `0x74` | `KNOCK_LO` | `RAM_2E.4` |
| `0x75` | `KNOCK_HI` | `RAM_2E.5` |
| `0x76` | `RAM_76` | `RAM_2E.6` |
| `0x78` | `RAM_78` | `RAM_2F.0` |
| `0x79` | `RAM_79` | `RAM_2F.1` |
| `0x7A` | `DEV_FLAGS`, `RAM_7A` | `RAM_2F.2` |
| `0x7B` | `RAM_7B` | `RAM_2F.3` |
| `0x7C` | `RAM_7C` | `RAM_2F.4` |
| `0x7D` | `RAM_7D` | `RAM_2F.5` |
| `0x7E` | `RAM_7E` | `RAM_2F.6` |
| `0x7F` | `RAM_7F` | `RAM_2F.7` |

## `Hardware` — `IDATA[0x20]`

Ссылок всего: 22; операнд целого байта: 1.

### Bit 0 (`0x00`) — 5 ссылок (read 5)

- `j7es.asm:7471` `code_3C09`: `jb Hardware.0` — read
- `j7es.asm:9048` `code_4878`: `jnb Hardware.0` — read
- `j7es.asm:9860` `code_4D2A`: `jnb Hardware.0` — read
- `j7es.asm:9932` `code_4D95`: `jnb Hardware.0` — read
- `j7es.asm:10306` `code_4F40`: `jnb Hardware.0` — read

### Bit 1 (`0x01`) — 4 ссылок (read 4)

- `j7es.asm:1780` `code_8AB`: `jb Hardware.1` — read
- `j7es.asm:5631` `code_2C2D`: `jnb Hardware.1` — read
- `j7es.asm:9836` `code_4D09`: `jnb Hardware.1` — read
- `j7es_boost_control.asm:3` `BOOST_CONTROL`: `mov Hardware.1` — read

### Bit 2 (`0x02`) — 2 ссылок (read 2)

- `j7es.asm:1781` `code_8AB`: `jb Hardware.2` — read
- `j7es_boost_control.asm:4` `BOOST_CONTROL`: `orl /Hardware.2` — read

### Bit 3 (`0x03`) — 1 ссылок (read 1)

- `j7es.asm:10146` `code_4EC3`: `jnb Hardware.3` — read

### Bit 4 (`0x04`) — 4 ссылок (read 4)

- `j7es.asm:7045` `code_39D5`: `jb Hardware.4` — read
- `j7es.asm:8175` `code_42E0`: `jnb Hardware.4` — read
- `j7es.asm:8776` `code_464B`: `jnb Hardware.4` — read
- `j7es_table_gbc.asm:36` `CALC_TABLE_GBC`: `jnb Hardware.4` — read

### Bit 5 (`0x05`) — 4 ссылок (read 4)

- `j7es.asm:731` `code_299`: `jnb Hardware.5` — read
- `j7es.asm:3643` `code_1F3B`: `anl Hardware.5` — read
- `j7es.asm:3920` `code_20B0`: `mov Hardware.5` — read
- `j7es_funcs.asm:85` `FLAGS_INIT`: `jnb Hardware.5` — read

### Bit 6 (`0x06`) — 1 ссылок (read 1)

- `j7es.asm:9625` `code_4BBE`: `jb Hardware.6` — read

### Bit 7 (`0x07`) — 0 ссылок (нет именованных bit-операндов)

- —

### Операнды целого байта

- `j7es_funcs.asm:61` `FLAGS_INIT`: `mov Hardware` — write

### Ссылки в контексте вызовов макросов

- —

## `Options` — `IDATA[0x21]`

Ссылок всего: 22; операнд целого байта: 1.

### Bit 0 (`0x08`) — 7 ссылок (read 7)

- `j7es.asm:1703` `code_83B`: `jnb Options.0` — read
- `j7es.asm:2229` `code_1657`: `jnb Options.0` — read
- `j7es.asm:3337` `code_1D96`: `jnb Options.0` — read
- `j7es.asm:3662` `code_1F56`: `jnb Options.0` — read
- `j7es.asm:5597` `code_2BE9`: `jb Options.0` — read
- `j7es.asm:5863` `code_2D34`: `jnb Options.0` — read
- `j7es.asm:7281` `code_3B2A`: `jb Options.0` — read

### Bit 1 (`0x09`) — 1 ссылок (read 1)

- `j7es.asm:7184` `code_3AA8`: `jnb Options.1` — read

### Bit 2 (`0x0A`) — 1 ссылок (read 1)

- `j7es.asm:8537` `code_4527`: `jb Options.2` — read

### Bit 3 (`0x0B`) — 1 ссылок (read 1)

- `j7es.asm:12044` `code_581A`: `jb Options.3` — read

### Bit 4 (`0x0C`) — 5 ссылок (read 5)

- `j7es.asm:5801` `code_2CDE`: `jnb Options.4` — read
- `j7es.asm:9275` `code_49B5`: `jnb Options.4` — read
- `j7es.asm:9665` `code_4BF1`: `jnb Options.4` — read
- `j7es.asm:9742` `code_4C74`: `jnb Options.4` — read
- `j7es.asm:11668` `code_5617`: `jnb Options.4` — read

### Bit 5 (`0x0D`) — 3 ссылок (read 3)

- `j7es.asm:1072` `code_439`: `jb Options.5` — read
- `j7es.asm:1215` `code_501`: `jb Options.5` — read
- `j7es.asm:10826` `code_520E`: `jb Options.5` — read

### Bit 6 (`0x0E`) — 1 ссылок (read 1)

- `j7es.asm:4285` `code_22EF`: `jnb Options.6` — read

### Bit 7 (`0x0F`) — 2 ссылок (read 2)

- `j7es.asm:3642` `code_1F3B`: `anl Options.7` — read
- `j7es.asm:3921` `code_20B0`: `jb Options.7` — read

### Операнды целого байта

- `j7es_funcs.asm:99` `code_E9DD`: `mov Options` — write

### Ссылки в контексте вызовов макросов

- —

## `RAM_22` — `IDATA[0x22]`

Ссылок всего: 27; операнд целого байта: 4.

### Bit 0 (`0x10`) — 1 ссылок (write 1)

- `j7es.asm:11422` `code_54B1`: `setb RAM_22.0` — write

### Bit 1 (`0x11`) — 1 ссылок (write 1)

- `j7es.asm:1825` `code_8CE`: `setb RAM_22.1` — write

### Bit 2 (`0x12`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 3 (`0x13`) — 4 ссылок (read 2, write 2)

- `j7es.asm:9099` `code_48C1`: `jb RAM_22.3` — read
- `j7es.asm:9179` `code_4937`: `jb RAM_22.3` — read
- `j7es.asm:13849` `code_B2C6`: `setb RAM_22.3` — write
- `j7es.asm:13854` `code_B2CC`: `clr RAM_22.3` — write

### Bit 4 (`0x14`) — 4 ссылок (read 2, write 2)

- `j7es.asm:743` `code_2AE`: `setb RAM_22.4` — write
- `j7es.asm:753` `code_2B5`: `clr RAM_22.4` — write
- `j7es.asm:9816` `code_4CD7`: `mov RAM_22.4` — read
- `j7es_funcs.asm:86` `FLAGS_INIT`: `jb RAM_22.4` — read

### Bit 5 (`0x15`) — 5 ссылок (read 3, write 2)

- `j7es.asm:4758` `code_25F8`: `setb RAM_22.5` — write
- `j7es.asm:5315` `code_27EB`: `mov RAM_22.5` — read
- `j7es.asm:5332` `code_2A42`: `mov RAM_22.5` — read
- `j7es.asm:5344` `code_2A62`: `mov RAM_22.5` — read
- `j7es.asm:7919` `code_410B`: `clr RAM_22.5` — write

### Bit 6 (`0x16`) — 8 ссылок (read 5, write 3)

- `j7es.asm:4819` `code_2701`: `setb RAM_22.6` — write
- `j7es.asm:4824` `code_2720`: `clr RAM_22.6` — write
- `j7es.asm:5317` `code_27EB`: `orl /RAM_22.6` — read
- `j7es.asm:5334` `code_2A42`: `orl RAM_22.6` — read
- `j7es.asm:5346` `code_2A62`: `orl RAM_22.6` — read
- `j7es.asm:5671` `code_2C87`: `mov RAM_22.6` — read
- `j7es.asm:7284` `code_3B2A`: `jb RAM_22.6` — read
- `j7es_idling.asm:694` `code_ABEA`: `clr RAM_22.6` — write

### Bit 7 (`0x17`) — 0 ссылок (нет именованных bit-операндов)

- —

### Операнды целого байта

- `j7es.asm:4596` `code_2508`: `mov RAM_22` — write
- `j7es.asm:11432` `code_54BB`: `mov RAM_22` — read
- `j7es.asm:11473` `code_54D1`: `anl RAM_22` — read-write
- `j7es.asm:16936` `code_DA23`: `mov RAM_22` — write

### Ссылки в контексте вызовов макросов

- —

## `RAM_23` — `IDATA[0x23]`

Ссылок всего: 52; операнд целого байта: 4.

### Bit 0 (`0x18`) — 5 ссылок (read 2, write 3)

- `j7es.asm:6675` `code_37E3`: `clr RAM_23.0` — write
- `j7es.asm:6686` `code_37F2`: `jb RAM_23.0` — read
- `j7es.asm:6699` `code_3808`: `setb RAM_23.0` — write
- `j7es.asm:6721` `code_3828`: `clr RAM_23.0` — write
- `j7es.asm:8434` `code_445D`: `jb RAM_23.0` — read

### Bit 1 (`0x19`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 2 (`0x1A`) — 4 ссылок (read 1, write 3)

- `j7es.asm:7091` `code_3A25`: `clr RAM_23.2` — write
- `j7es.asm:7097` `code_3A36`: `setb RAM_23.2` — write
- `j7es.asm:7103` `code_3A3C`: `clr RAM_23.2` — write
- `j7es_out_pin.asm:41` `code_EB22`: `mov RAM_23.2` — read

### Bit 3 (`0x1B`) — 5 ссылок (read 2, write 3)

- `j7es.asm:6914` `code_3935`: `clr RAM_23.3` — write
- `j7es.asm:6947` `code_396E`: `setb RAM_23.3` — write
- `j7es.asm:6953` `code_3974`: `clr RAM_23.3` — write
- `j7es.asm:11067` `code_53B4`: `orl RAM_23.3` — read
- `j7es_out_pin.asm:33` `code_EB0B`: `mov RAM_23.3` — read

### Bit 4 (`0x1C`) — 5 ссылок (read 3, write 2)

- `j7es.asm:7483` `code_3C16`: `jb RAM_23.4` — read
- `j7es.asm:7523` `code_3C5E`: `setb RAM_23.4` — write
- `j7es.asm:7595` `code_3CBB`: `clr RAM_23.4` — write
- `j7es.asm:9986` `code_4DD7`: `mov RAM_23.4` — read
- `j7es.asm:10289` `code_4F38`: `jb RAM_23.4` — read

### Bit 5 (`0x1D`) — 12 ссылок (read 9, write 3)

- `j7es.asm:2232` `code_1657`: `mov RAM_23.5` — read
- `j7es.asm:2360` `code_17D2`: `mov RAM_23.5` — read
- `j7es.asm:2464` `code_1864`: `mov RAM_23.5` — read
- `j7es.asm:6478` `code_3026`: `mov RAM_23.5` — read
- `j7es.asm:7220` `code_3AC8`: `clr RAM_23.5` — write
- `j7es.asm:7247` `code_3B04`: `setb RAM_23.5` — write
- `j7es.asm:7269` `code_3B1F`: `clr RAM_23.5` — write
- `j7es.asm:7752` `code_3D9A`: `mov RAM_23.5` — read
- `j7es.asm:8879` `code_4712`: `orl RAM_23.5` — read
- `j7es.asm:8984` `code_4824`: `mov RAM_23.5` — read
- `j7es.asm:9913` `code_4D7D`: `orl RAM_23.5` — read
- `j7es.asm:10285` `code_4F38`: `jb RAM_23.5` — read

### Bit 6 (`0x1E`) — 13 ссылок (read 7, write 6)

- `j7es.asm:2311` `code_177E`: `mov RAM_23.6` — write
- `j7es.asm:2318` `code_177E`: `mov RAM_23.6` — write
- `j7es.asm:2334` `code_17AF`: `clr RAM_23.6` — write
- `j7es.asm:2461` `code_1864`: `mov RAM_23.6` — read
- `j7es.asm:8877` `code_4712`: `mov RAM_23.6` — read
- `j7es.asm:9911` `code_4D7D`: `mov RAM_23.6` — read
- `j7es.asm:10148` `code_4EC3`: `mov RAM_23.6` — read
- `j7es.asm:10287` `code_4F38`: `jb RAM_23.6` — read
- `j7es_dad.asm:14` `CALC_DAD_VALUE`: `mov RAM_23.6` — read
- `j7es_dad.asm:748` `code_EE79`: `setb RAM_23.6` — write
- `j7es_dad.asm:770` `code_EE90`: `clr RAM_23.6` — write
- `j7es_dad.asm:779` `code_EE95`: `clr RAM_23.6` — write
- `j7es_table_gbc.asm:97` `ctg_1`: `jb RAM_23.6` — read

### Bit 7 (`0x1F`) — 4 ссылок (read 3, write 1)

- `j7es.asm:13988` `code_B41F`: `mov RAM_23.7` — read
- `j7es.asm:14225` `code_B543`: `mov RAM_23.7` — read
- `j7es.asm:14422` `code_B610`: `jb RAM_23.7` — read
- `j7es.asm:14449` `code_B638`: `mov RAM_23.7` — write

### Операнды целого байта

- `j7es.asm:4597` `code_2508`: `mov RAM_23` — write
- `j7es.asm:11454` `code_54D1`: `anl RAM_23` — read-write
- `j7es.asm:11872` `code_5700`: `anl RAM_23` — read
- `j7es.asm:16937` `code_DA23`: `mov RAM_23` — write

### Ссылки в контексте вызовов макросов

- —

## `RAM_24` — `IDATA[0x24]`

Ссылок всего: 51; операнд целого байта: 4.

### Bit 0 (`0x20`) — 4 ссылок (read 1, write 3)

- `j7es.asm:6676` `code_37E3`: `clr RAM_24.0` — write
- `j7es.asm:6700` `code_3808`: `clr RAM_24.0` — write
- `j7es.asm:6708` `code_3815`: `jb RAM_24.0` — read
- `j7es.asm:6722` `code_3828`: `setb RAM_24.0` — write

### Bit 1 (`0x21`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 2 (`0x22`) — 4 ссылок (read 1, write 3)

- `j7es.asm:7092` `code_3A25`: `clr RAM_24.2` — write
- `j7es.asm:7098` `code_3A36`: `clr RAM_24.2` — write
- `j7es.asm:7104` `code_3A3C`: `setb RAM_24.2` — write
- `j7es_out_pin.asm:42` `code_EB22`: `orl RAM_24.2` — read

### Bit 3 (`0x23`) — 5 ссылок (read 2, write 3)

- `j7es.asm:6915` `code_3935`: `clr RAM_24.3` — write
- `j7es.asm:6948` `code_396E`: `clr RAM_24.3` — write
- `j7es.asm:6954` `code_3974`: `setb RAM_24.3` — write
- `j7es.asm:11068` `code_53B4`: `orl RAM_24.3` — read
- `j7es_out_pin.asm:34` `code_EB0B`: `orl RAM_24.3` — read

### Bit 4 (`0x24`) — 5 ссылок (read 3, write 2)

- `j7es.asm:7542` `code_3C6A`: `jb RAM_24.4` — read
- `j7es.asm:7582` `code_3CAF`: `setb RAM_24.4` — write
- `j7es.asm:7596` `code_3CBB`: `clr RAM_24.4` — write
- `j7es.asm:9987` `code_4DD7`: `orl RAM_24.4` — read
- `j7es.asm:10290` `code_4F38`: `jb RAM_24.4` — read

### Bit 5 (`0x25`) — 12 ссылок (read 9, write 3)

- `j7es.asm:2233` `code_1657`: `orl RAM_24.5` — read
- `j7es.asm:2361` `code_17D2`: `orl RAM_24.5` — read
- `j7es.asm:2465` `code_1864`: `orl RAM_24.5` — read
- `j7es.asm:6479` `code_3026`: `orl RAM_24.5` — read
- `j7es.asm:7221` `code_3AC8`: `clr RAM_24.5` — write
- `j7es.asm:7248` `code_3B04`: `clr RAM_24.5` — write
- `j7es.asm:7270` `code_3B1F`: `setb RAM_24.5` — write
- `j7es.asm:7753` `code_3D9A`: `orl RAM_24.5` — read
- `j7es.asm:8880` `code_4712`: `orl RAM_24.5` — read
- `j7es.asm:8985` `code_4824`: `orl RAM_24.5` — read
- `j7es.asm:9914` `code_4D7D`: `orl RAM_24.5` — read
- `j7es.asm:10286` `code_4F38`: `jb RAM_24.5` — read

### Bit 6 (`0x26`) — 13 ссылок (read 7, write 6)

- `j7es.asm:2319` `code_177E`: `clr RAM_24.6` — write
- `j7es.asm:2453` `code_1847`: `mov RAM_24.6` — write
- `j7es.asm:2458` `code_1862`: `clr RAM_24.6` — write
- `j7es.asm:2462` `code_1864`: `orl RAM_24.6` — read
- `j7es.asm:8878` `code_4712`: `orl RAM_24.6` — read
- `j7es.asm:9912` `code_4D7D`: `orl RAM_24.6` — read
- `j7es.asm:10149` `code_4EC3`: `orl RAM_24.6` — read
- `j7es.asm:10288` `code_4F38`: `jb RAM_24.6` — read
- `j7es_dad.asm:15` `CALC_DAD_VALUE`: `orl RAM_24.6` — read
- `j7es_dad.asm:749` `code_EE79`: `clr RAM_24.6` — write
- `j7es_dad.asm:771` `code_EE90`: `setb RAM_24.6` — write
- `j7es_dad.asm:780` `code_EE95`: `clr RAM_24.6` — write
- `j7es_table_gbc.asm:98` `ctg_1`: `jb RAM_24.6` — read

### Bit 7 (`0x27`) — 4 ссылок (read 3, write 1)

- `j7es.asm:13989` `code_B41F`: `orl RAM_24.7` — read
- `j7es.asm:14226` `code_B543`: `orl RAM_24.7` — read
- `j7es.asm:14378` `code_B5F2`: `jb RAM_24.7` — read
- `j7es.asm:14405` `code_B606`: `mov RAM_24.7` — write

### Операнды целого байта

- `j7es.asm:4598` `code_2508`: `mov RAM_24` — write
- `j7es.asm:11458` `code_54D1`: `anl RAM_24` — read-write
- `j7es.asm:11881` `code_5700`: `anl RAM_24` — read
- `j7es.asm:16938` `code_DA23`: `mov RAM_24` — write

### Ссылки в контексте вызовов макросов

- —

## `RAM_25` — `IDATA[0x25]`

Ссылок всего: 35; операнд целого байта: 4.

### Bit 0 (`0x28`) — 4 ссылок (read 2, write 2)

- `j7es.asm:13990` `code_B41F`: `orl RAM_25.0` — read
- `j7es.asm:14227` `code_B543`: `orl RAM_25.0` — read
- `j7es.asm:14515` `code_B697`: `setb RAM_25.0` — write
- `j7es.asm:14530` `code_B6A8`: `clr RAM_25.0` — write

### Bit 1 (`0x29`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 2 (`0x2A`) — 3 ссылок (read 1, write 2)

- `j7es.asm:570` `code_1C3`: `clr RAM_25.2` — write
- `j7es.asm:655` `code_23B`: `setb RAM_25.2` — write
- `j7es.asm:11414` `code_54A4`: `mov RAM_25.2` — read

### Bit 3 (`0x2B`) — 6 ссылок (read 3, write 3)

- `j7es.asm:7679` `code_3D38`: `clr RAM_25.3` — write
- `j7es.asm:7722` `code_3D78`: `setb RAM_25.3` — write
- `j7es.asm:7746` `code_3D8E`: `setb RAM_25.3` — write
- `j7es.asm:9118` `code_48D7`: `jb RAM_25.3` — read
- `j7es.asm:9990` `code_4DD7`: `orl RAM_25.3` — read
- `j7es.asm:10303` `code_4F40`: `jb RAM_25.3` — read

### Bit 4 (`0x2C`) — 3 ссылок (read 2, write 1)

- `j7es.asm:9988` `code_4DD7`: `orl RAM_25.4` — read
- `j7es.asm:10304` `code_4F40`: `jb RAM_25.4` — read
- `j7es_lambda_nb.asm:425` `code_A7E7`: `setb RAM_25.4` — write

### Bit 5 (`0x2D`) — 3 ссылок (read 2, write 1)

- `j7es.asm:9989` `code_4DD7`: `orl RAM_25.5` — read
- `j7es.asm:10305` `code_4F40`: `jb RAM_25.5` — read
- `j7es_lambda_nb.asm:443` `code_A801`: `setb RAM_25.5` — write

### Bit 6 (`0x2E`) — 9 ссылок (read 7, write 2)

- `j7es.asm:2364` `code_17D2`: `jb RAM_25.6` — read
- `j7es.asm:5802` `code_2CDE`: `jb RAM_25.6` — read
- `j7es.asm:9276` `code_49B5`: `jb RAM_25.6` — read
- `j7es.asm:9666` `code_4BF1`: `jb RAM_25.6` — read
- `j7es.asm:9743` `code_4C74`: `jb RAM_25.6` — read
- `j7es.asm:10580` `code_50BC`: `mov RAM_25.6` — read
- `j7es.asm:11677` `code_5617`: `clr RAM_25.6` — write
- `j7es.asm:11682` `code_5624`: `jb RAM_25.6` — read
- `j7es.asm:11724` `code_5646`: `setb RAM_25.6` — write

### Bit 7 (`0x2F`) — 3 ссылок (write 3)

- `j7es.asm:9411` `code_4A7B`: `clr RAM_25.7` — write
- `j7es_idling.asm:669` `code_ABDD`: `setb RAM_25.7` — write
- `j7es_idling.asm:674` `code_ABE3`: `clr RAM_25.7` — write

### Операнды целого байта

- `j7es.asm:4599` `code_2508`: `mov RAM_25` — write
- `j7es.asm:11462` `code_54D1`: `anl RAM_25` — read-write
- `j7es.asm:11890` `code_5700`: `anl RAM_25` — read
- `j7es.asm:16940` `code_DA23`: `mov RAM_25` — write

### Ссылки в контексте вызовов макросов

- —

## `RAM_26` — `IDATA[0x26]`

Ссылок всего: 36; операнд целого байта: 0.

### Bit 0 (`0x30`) — 3 ссылок (read 2, read-write 1)

- `j7es.asm:735` `code_299`: `jnb RAM_26.0` — read
- `j7es.asm:740` `code_2AB`: `jnb RAM_26.0` — read
- `j7es.asm:754` `code_2B5`: `cpl RAM_26.0` — read-write

### Bit 1 (`0x31`) — 6 ссылок (read 1, write 5)

- `j7es.asm:451` `IEX6_0`: `jb RAM_26.1` — read
- `j7es.asm:6019` `code_2DEC`: `clr RAM_26.1` — write
- `j7es.asm:6073` `code_2E49`: `setb RAM_26.1` — write
- `j7es.asm:8275` `code_4369`: `clr RAM_26.1` — write
- `j7es.asm:13925` `code_B304`: `setb RAM_26.1` — write
- `j7es.asm:13936` `code_B334`: `clr RAM_26.1` — write

### Bit 2 (`0x32`) — 4 ссылок (read 1, write 3)

- `j7es.asm:659` `code_23D`: `clr RAM_26.2` — write
- `j7es.asm:769` `code_2C3`: `clr RAM_26.2` — write
- `j7es.asm:821` `code_310`: `jnb RAM_26.2` — read
- `j7es.asm:835` `code_35E`: `setb RAM_26.2` — write

### Bit 3 (`0x33`) — 4 ссылок (read 1, write 3)

- `j7es.asm:660` `code_23D`: `clr RAM_26.3` — write
- `j7es.asm:770` `code_2C3`: `clr RAM_26.3` — write
- `j7es.asm:786` `code_2CE`: `jnb RAM_26.3` — read
- `j7es.asm:809` `code_2ED`: `setb RAM_26.3` — write

### Bit 4 (`0x34`) — 2 ссылок (write 1, read-write 1)

- `j7es.asm:784` `code_2CE`: `jbc RAM_26.4` — read-write
- `j7es.asm:808` `code_2ED`: `setb RAM_26.4` — write

### Bit 5 (`0x35`) — 4 ссылок (write 3, read-write 1)

- `j7es.asm:452` `IEX6_0`: `setb RAM_26.5` — write
- `j7es.asm:585` `code_1DA`: `setb RAM_26.5` — write
- `j7es.asm:765` `code_2C3`: `setb RAM_26.5` — write
- `j7es.asm:6003` `code_2DD2`: `jbc RAM_26.5` — read-write

### Bit 6 (`0x36`) — 7 ссылок (read 4, write 2, read-write 1)

- `j7es.asm:762` `code_2BB`: `setb RAM_26.6` — write
- `j7es.asm:7283` `code_3B2A`: `jb RAM_26.6` — read
- `j7es_lambda_nb.asm:33` `code_A5E2`: `jb RAM_26.6` — read
- `j7es_lambda_nb.asm:91` `code_A633`: `jb RAM_26.6` — read
- `j7es_lambda_nb.asm:104` `code_A640`: `jbc RAM_26.6` — read-write
- `j7es_lambda_wb.asm:67` `WBL_20`: `jb RAM_26.6` — read
- `j7es_lambda_wb.asm:73` `WBL_30`: `clr RAM_26.6` — write

### Bit 7 (`0x37`) — 6 ссылок (read 2, write 4)

- `j7es.asm:6020` `code_2DEC`: `clr RAM_26.7` — write
- `j7es.asm:12215` `code_59A5`: `setb RAM_26.7` — write
- `j7es.asm:13891` `ENG_STOP`: `clr RAM_26.7` — write
- `j7es.asm:15799` `code_D480`: `jb RAM_26.7` — read
- `j7es_hsp_m.asm:39` `HSP_SEND_MSG`: `jnb RAM_26.7` — read; macro-template
- `j7es_hsp_m.asm:133` `HSP_RT0_20`: `clr RAM_26.7` — write; macro-template

### Операнды целого байта

- —

### Ссылки в контексте вызовов макросов

- `j7es.asm:777` `HSP_SEND_MSG` → `jnb RAM_26.7` — read; тело `j7es_hsp_m.asm:39`
- `j7es.asm:15784` `HSP_RI0_TI0` → `clr RAM_26.7` — write; тело `j7es_hsp_m.asm:133`

## `RAM_27` — `IDATA[0x27]`

Ссылок всего: 38; операнд целого байта: 0.

### Bit 0 (`0x38`) — 15 ссылок (read 10, write 5)

- `j7es.asm:2743` `code_19FF`: `clr RAM_27.0` — write
- `j7es.asm:2827` `code_1A97`: `jnb RAM_27.0` — read
- `j7es.asm:2846` `code_1ABB`: `jnb RAM_27.0` — read
- `j7es.asm:2857` `code_1ABB`: `clr RAM_27.0` — write
- `j7es.asm:2864` `code_1AE4`: `clr RAM_27.0` — write
- `j7es.asm:2891` `code_1B04`: `jnb RAM_27.0` — read
- `j7es.asm:2921` `code_1B1A`: `jnb RAM_27.0` — read
- `j7es.asm:2940` `code_1B41`: `jnb RAM_27.0` — read
- `j7es.asm:2969` `code_1B71`: `setb RAM_27.0` — write
- `j7es.asm:2978` `code_1B84`: `jnb RAM_27.0` — read
- `j7es.asm:2987` `code_1B96`: `jnb RAM_27.0` — read
- `j7es.asm:3018` `code_1BB6`: `mov RAM_27.0` — read
- `j7es.asm:3793` `code_1FFA`: `jb RAM_27.0` — read
- `j7es.asm:3807` `code_2003`: `jnb RAM_27.0` — read
- `j7es.asm:12402` `code_ACD9`: `clr RAM_27.0` — write

### Bit 1 (`0x39`) — 3 ссылок (read 1, write 2)

- `j7es.asm:572` `code_1C3`: `clr RAM_27.1` — write
- `j7es.asm:591` `code_1E7`: `jb RAM_27.1` — read
- `j7es.asm:671` `code_250`: `mov RAM_27.1` — write

### Bit 2 (`0x3A`) — 5 ссылок (read 2, write 3)

- `j7es.asm:571` `code_1C3`: `clr RAM_27.2` — write
- `j7es.asm:590` `code_1E7`: `jb RAM_27.2` — read
- `j7es.asm:592` `code_1E7`: `setb RAM_27.2` — write
- `j7es.asm:670` `code_250`: `mov RAM_27.2` — read
- `j7es.asm:672` `code_250`: `clr RAM_27.2` — write

### Bit 3 (`0x3B`) — 3 ссылок (read 1, write 2)

- `j7es.asm:421` `code_100`: `clr RAM_27.3` — write
- `j7es.asm:443` `IEX6_0`: `jb RAM_27.3` — read
- `j7es.asm:676` `code_250`: `setb RAM_27.3` — write

### Bit 4 (`0x3C`) — 2 ссылок (write 1, read-write 1)

- `j7es.asm:1800` `code_8BB`: `jbc RAM_27.4` — read-write
- `j7es.asm:1815` `code_8CC`: `setb RAM_27.4` — write

### Bit 5 (`0x3D`) — 2 ссылок (read 1, write 1)

- `j7es.asm:884` `code_382`: `mov RAM_27.5` — read
- `j7es.asm:10831` `code_520F`: `mov RAM_27.5` — write

### Bit 6 (`0x3E`) — 5 ссылок (read 4, write 1)

- `j7es.asm:903` `code_382`: `jnb RAM_27.6` — read
- `j7es.asm:918` `code_3AB`: `jnb RAM_27.6` — read
- `j7es.asm:936` `code_3C5`: `jnb RAM_27.6` — read
- `j7es.asm:951` `code_3D2`: `jnb RAM_27.6` — read
- `j7es_funcs.asm:67` `FLAGS_INIT`: `mov RAM_27.6` — write

### Bit 7 (`0x3F`) — 3 ссылок (read 1, write 2)

- `j7es.asm:1608` `code_7B6`: `setb RAM_27.7` — write
- `j7es.asm:13467` `code_B0E7`: `mov RAM_27.7` — read
- `j7es.asm:13470` `code_B0E7`: `clr RAM_27.7` — write

### Операнды целого байта

- —

### Ссылки в контексте вызовов макросов

- —

## `RAM_28` — `IDATA[0x28]`

Ссылок всего: 59; операнд целого байта: 0.

### Bit 0 (`0x40`) — 2 ссылок (write 1, read-write 1)

- `j7es.asm:804` `code_2ED`: `setb RAM_28.0` — write
- `j7es.asm:2224` `code_1651`: `jbc RAM_28.0` — read-write

### Bit 1 (`0x41`) — 4 ссылок (read 3, write 1)

- `j7es.asm:11070` `code_53B4`: `jnb RAM_28.1` — read
- `j7es.asm:11093` `code_52FA`: `jb RAM_28.1` — read
- `j7es.asm:11135` `code_5333`: `mov RAM_28.1` — write
- `j7es.asm:18243` `code_E219`: `mov RAM_28.1` — read

### Bit 2 (`0x42`) — 3 ссылок (read 1, write 2)

- `j7es.asm:886` `code_382`: `setb RAM_28.2` — write
- `j7es.asm:1844` `IE0_0`: `jb RAM_28.2` — read
- `j7es.asm:1850` `code_8FB`: `clr RAM_28.2` — write

### Bit 3 (`0x43`) — 12 ссылок (write 8, read-write 4)

- `j7es.asm:1713` `code_843`: `clr RAM_28.3` — write
- `j7es.asm:1723` `code_84B`: `jbc RAM_28.3` — read-write
- `j7es.asm:1724` `code_84B`: `setb RAM_28.3` — write
- `j7es.asm:1744` `code_876`: `clr RAM_28.3` — write
- `j7es.asm:1753` `code_87E`: `jbc RAM_28.3` — read-write
- `j7es.asm:1754` `code_87E`: `setb RAM_28.3` — write
- `j7es.asm:12355` `READ_ADC`: `clr RAM_28.3` — write
- `j7es.asm:12365` `code_A5A8`: `jbc RAM_28.3` — read-write
- `j7es.asm:19522` `code_E7C6`: `clr RAM_28.3` — write
- `j7es.asm:19532` `code_E7CE`: `jbc RAM_28.3` — read-write
- `j7es.asm:19750` `code_E8CF`: `setb RAM_28.3` — write
- `j7es_hip9011_m.asm:5` `READ_CURRENT_KNOCK_ADC`: `setb RAM_28.3` — write; macro-template

### Bit 4 (`0x44`) — 19 ссылок (read 8, write 10, read-write 1)

- `j7es.asm:4523` `code_2471`: `setb RAM_28.4` — write
- `j7es.asm:5888` `code_2D48`: `clr RAM_28.4` — write
- `j7es.asm:5891` `code_2D48`: `jb RAM_28.4` — read
- `j7es.asm:6093` `code_2E61`: `clr RAM_28.4` — write
- `j7es.asm:6112` `code_2E61`: `jb RAM_28.4` — read
- `j7es.asm:6143` `code_2EAE`: `clr RAM_28.4` — write
- `j7es.asm:6162` `code_2EAE`: `jb RAM_28.4` — read
- `j7es.asm:6346` `code_2F81`: `clr RAM_28.4` — write
- `j7es.asm:6359` `code_2F81`: `jb RAM_28.4` — read
- `j7es.asm:8490` `code_44D1`: `clr RAM_28.4` — write
- `j7es.asm:8509` `code_44D1`: `jb RAM_28.4` — read
- `j7es.asm:11486` `code_5507`: `clr RAM_28.4` — write
- `j7es.asm:11518` `code_5507`: `jb RAM_28.4` — read
- `j7es.asm:11550` `code_5579`: `clr RAM_28.4` — write
- `j7es.asm:11575` `code_5579`: `jb RAM_28.4` — read
- `j7es.asm:14847` `CALC_SPEED_RPM_INDEX`: `clr RAM_28.4` — write
- `j7es.asm:14860` `CALC_SPEED_RPM_INDEX`: `jb RAM_28.4` — read
- `j7es_boost_control.asm:181` `code_B76B`: `clr RAM_28.4` — write
- `j7es_boost_control.asm:194` `code_B76B`: `jbc RAM_28.4` — read-write

### Bit 5 (`0x45`) — 9 ссылок (read 7, write 2)

- `j7es.asm:1553` `code_77E`: `jb RAM_28.5` — read
- `j7es.asm:2343` `code_17BA`: `jnb RAM_28.5` — read
- `j7es.asm:3036` `code_1BD6`: `jb RAM_28.5` — read
- `j7es.asm:3086` `code_1C05`: `jb RAM_28.5` — read
- `j7es.asm:3208` `code_1CB9`: `jb RAM_28.5` — read
- `j7es.asm:4286` `code_22EF`: `jnb RAM_28.5` — read
- `j7es.asm:11406` `code_549A`: `mov RAM_28.5` — write
- `j7es.asm:11734` `code_565E`: `jnb RAM_28.5` — read
- `j7es_idling.asm:919` `code_AC0E`: `clr RAM_28.5` — write

### Bit 6 (`0x46`) — 2 ссылок (write 1, read-write 1)

- `j7es.asm:830` `code_310`: `setb RAM_28.6` — write
- `j7es.asm:6126` `code_2E90`: `jbc RAM_28.6` — read-write

### Bit 7 (`0x47`) — 8 ссылок (read 7, write 1)

- `j7es.asm:973` `code_3EA`: `jb RAM_28.7` — read
- `j7es.asm:1852` `code_8FB`: `jnb RAM_28.7` — read
- `j7es.asm:2088` `code_9D1`: `jnb RAM_28.7` — read
- `j7es.asm:4980` `code_27E9`: `jb RAM_28.7` — read
- `j7es.asm:8683` `code_45F2`: `jb RAM_28.7` — read
- `j7es.asm:14359` `DIAG_DD_NOISE_ERROR`: `jnb RAM_28.7` — read
- `j7es.asm:14407` `code_B606`: `orl RAM_28.7` — read
- `j7es_funcs.asm:83` `FLAGS_INIT`: `mov RAM_28.7` — write

### Операнды целого байта

- —

### Ссылки в контексте вызовов макросов

- `j7es.asm:1008` `READ_CURRENT_KNOCK_ADC` → `setb RAM_28.3` — write; тело `j7es_hip9011_m.asm:5`

## `RAM_29` — `IDATA[0x29]`

Ссылок всего: 65; операнд целого байта: 0.

### Bit 0 (`0x48`) — 5 ссылок (read 2, write 3)

- `j7es.asm:1352` `code_5C3`: `setb RAM_29.0` — write
- `j7es.asm:5651` `code_2C5C`: `clr RAM_29.0` — write
- `j7es.asm:5785` `code_2CDE`: `jnb RAM_29.0` — read
- `j7es.asm:5786` `code_2CDE`: `clr RAM_29.0` — write
- `j7es.asm:12319` `code_5A2B`: `jnb RAM_29.0` — read

### Bit 1 (`0x49`) — 18 ссылок (read 16, write 2)

- `j7es.asm:6405` `code_2FD3`: `jnb RAM_29.1` — read
- `j7es.asm:7484` `code_3C16`: `jnb RAM_29.1` — read
- `j7es.asm:7543` `code_3C6A`: `jnb RAM_29.1` — read
- `j7es.asm:7604` `code_3CBB`: `jnb RAM_29.1` — read
- `j7es.asm:7706` `code_3D53`: `jnb RAM_29.1` — read
- `j7es.asm:7849` `code_3E22`: `clr RAM_29.1` — write
- `j7es.asm:7866` `code_40D0`: `setb RAM_29.1` — write
- `j7es.asm:7925` `code_411A`: `jnb RAM_29.1` — read
- `j7es.asm:7934` `code_4125`: `jnb RAM_29.1` — read
- `j7es.asm:8234` `code_4331`: `jnb RAM_29.1` — read
- `j7es.asm:8578` `code_4563`: `jnb RAM_29.1` — read
- `j7es.asm:10229` `code_4F05`: `jnb RAM_29.1` — read
- `j7es.asm:11291` `code_53FE`: `jnb RAM_29.1` — read
- `j7es.asm:11713` `code_5646`: `jnb RAM_29.1` — read
- `j7es.asm:11845` `code_56F7`: `jnb RAM_29.1` — read
- `j7es.asm:11950` `code_5700`: `jnb RAM_29.1` — read
- `j7es.asm:12045` `code_581A`: `jnb RAM_29.1` — read
- `j7es_idling.asm:507` `code_AB18`: `jnb RAM_29.1` — read

### Bit 2 (`0x4A`) — 5 ссылок (read 3, write 2)

- `j7es.asm:7850` `code_3E22`: `clr RAM_29.2` — write
- `j7es.asm:7918` `code_410B`: `setb RAM_29.2` — write
- `j7es.asm:9848` `code_4D09`: `jnb RAM_29.2` — read
- `j7es.asm:11471` `code_54D1`: `jnb RAM_29.2` — read
- `j7es.asm:12080` `code_5847`: `jnb RAM_29.2` — read

### Bit 3 (`0x4B`) — 4 ссылок (read 3, write 1)

- `j7es.asm:2594` `code_18D2`: `jb RAM_29.3` — read
- `j7es.asm:7275` `code_3B25`: `setb RAM_29.3` — write
- `j7es.asm:10435` `code_4FEA`: `jnb RAM_29.3` — read
- `j7es.asm:13282` `code_AFFC`: `jnb RAM_29.3` — read

### Bit 4 (`0x4C`) — 10 ссылок (read 8, write 2)

- `j7es.asm:2289` `code_1757`: `jb RAM_29.4` — read
- `j7es.asm:6588` `code_3761`: `jb RAM_29.4` — read
- `j7es.asm:6601` `code_3776`: `setb RAM_29.4` — write
- `j7es.asm:6609` `code_3781`: `jnb RAM_29.4` — read
- `j7es.asm:6621` `code_3794`: `clr RAM_29.4` — write
- `j7es.asm:6685` `code_37F2`: `jb RAM_29.4` — read
- `j7es.asm:7947` `code_4133`: `jb RAM_29.4` — read
- `j7es.asm:8002` `code_418F`: `jb RAM_29.4` — read
- `j7es.asm:8315` `code_43A4`: `jb RAM_29.4` — read
- `j7es.asm:11835` `code_56E8`: `mov RAM_29.4` — read

### Bit 5 (`0x4D`) — 7 ссылок (read 4, write 3)

- `j7es.asm:7946` `code_4133`: `jb RAM_29.5` — read
- `j7es.asm:7951` `code_4133`: `clr RAM_29.5` — write
- `j7es.asm:7973` `code_4143`: `setb RAM_29.5` — write
- `j7es.asm:8200` `code_42E2`: `jb RAM_29.5` — read
- `j7es.asm:11836` `code_56E8`: `orl RAM_29.5` — read
- `j7es.asm:12119` `code_587E`: `jb RAM_29.5` — read
- `j7es.asm:13902` `code_B304`: `clr RAM_29.5` — write

### Bit 6 (`0x4E`) — 7 ссылок (read 1, write 6)

- `j7es.asm:8214` `code_4315`: `clr RAM_29.6` — write
- `j7es.asm:9089` `code_48AE`: `clr RAM_29.6` — write
- `j7es.asm:9106` `code_48CB`: `setb RAM_29.6` — write
- `j7es.asm:9140` `code_48E3`: `jnb RAM_29.6` — read
- `j7es.asm:9158` `code_4916`: `clr RAM_29.6` — write
- `j7es.asm:9186` `code_4943`: `setb RAM_29.6` — write
- `j7es.asm:13901` `code_B304`: `clr RAM_29.6` — write

### Bit 7 (`0x4F`) — 9 ссылок (read 7, write 2)

- `j7es.asm:7437` `code_3BCF`: `jb RAM_29.7` — read
- `j7es.asm:7705` `code_3D53`: `jnb RAM_29.7` — read
- `j7es.asm:7862` `code_3E22`: `jnb RAM_29.7` — read
- `j7es.asm:8029` `code_41D5`: `mov RAM_29.7` — read
- `j7es.asm:8996` `code_4830`: `jb RAM_29.7` — read
- `j7es.asm:9007` `code_4844`: `setb RAM_29.7` — write
- `j7es.asm:9044` `code_4874`: `setb RAM_29.7` — write
- `j7es.asm:9067` `code_4896`: `jb RAM_29.7` — read
- `j7es.asm:9994` `code_4DD7`: `orl /RAM_29.7` — read

### Операнды целого байта

- —

### Ссылки в контексте вызовов макросов

- —

## `RAM_2A` — `IDATA[0x2A]`

Ссылок всего: 66; операнд целого байта: 0.

### Bit 0 (`0x50`) — 8 ссылок (read 5, write 3)

- `j7es.asm:3645` `code_1F3B`: `setb RAM_2A.0` — write
- `j7es.asm:3925` `code_20B1`: `setb RAM_2A.0` — write
- `j7es.asm:3932` `code_20BD`: `mov RAM_2A.0` — write
- `j7es.asm:3938` `code_20C5`: `jnb RAM_2A.0` — read
- `j7es.asm:4010` `code_2103`: `jnb RAM_2A.0` — read
- `j7es.asm:4082` `code_21B7`: `mov RAM_2A.0` — read
- `j7es.asm:4213` `code_226E`: `jnb RAM_2A.0` — read
- `j7es.asm:4333` `code_2321`: `jnb RAM_2A.0` — read

### Bit 1 (`0x51`) — 5 ссылок (read 1, write 4)

- `j7es.asm:3568` `code_1EB1`: `jnb RAM_2A.1` — read
- `j7es.asm:5325` `code_2A42`: `setb RAM_2A.1` — write
- `j7es.asm:8279` `code_4369`: `setb RAM_2A.1` — write
- `j7es.asm:8565` `code_4536`: `mov RAM_2A.1` — write
- `j7es.asm:8575` `code_455F`: `clr RAM_2A.1` — write

### Bit 2 (`0x52`) — 5 ссылок (read 4, write 1)

- `j7es.asm:885` `code_382`: `mov RAM_2A.2` — write
- `j7es.asm:1117` `code_48B`: `mov RAM_2A.2` — read
- `j7es.asm:1128` `code_494`: `jb RAM_2A.2` — read
- `j7es.asm:1259` `code_553`: `mov RAM_2A.2` — read
- `j7es.asm:1267` `code_55C`: `jb RAM_2A.2` — read

### Bit 3 (`0x53`) — 14 ссылок (read 11, write 3)

- `j7es.asm:2304` `code_177E`: `jb RAM_2A.3` — read
- `j7es.asm:3037` `code_1BD6`: `jnb RAM_2A.3` — read
- `j7es.asm:4262` `code_22D0`: `jb RAM_2A.3` — read
- `j7es.asm:5310` `code_27EB`: `setb RAM_2A.3` — write
- `j7es.asm:7282` `code_3B2A`: `jnb RAM_2A.3` — read
- `j7es.asm:7624` `code_3CEA`: `jnb RAM_2A.3` — read
- `j7es.asm:7935` `code_4125`: `jb RAM_2A.3` — read
- `j7es.asm:8277` `code_4369`: `setb RAM_2A.3` — write
- `j7es.asm:8549` `code_4536`: `jnb RAM_2A.3` — read
- `j7es.asm:8574` `code_455F`: `clr RAM_2A.3` — write
- `j7es.asm:8995` `code_4830`: `jb RAM_2A.3` — read
- `j7es.asm:10586` `code_50BC`: `mov RAM_2A.3` — read
- `j7es.asm:10805` `code_51C5`: `jnb RAM_2A.3` — read
- `j7es.asm:11443` `code_54CB`: `jnb RAM_2A.3` — read

### Bit 4 (`0x54`) — 6 ссылок (read 2, write 3, read-write 1)

- `j7es.asm:5311` `code_27EB`: `setb RAM_2A.4` — write
- `j7es.asm:7834` `code_3E0E`: `jb RAM_2A.4` — read
- `j7es.asm:8278` `code_4369`: `setb RAM_2A.4` — write
- `j7es.asm:8894` `code_4731`: `jnb RAM_2A.4` — read
- `j7es.asm:8903` `code_4731`: `clr RAM_2A.4` — write
- `j7es.asm:9511` `code_4B24`: `jbc RAM_2A.4` — read-write

### Bit 5 (`0x55`) — 4 ссылок (read 1, write 3)

- `j7es.asm:3472` `code_1DFF`: `jb RAM_2A.5` — read
- `j7es.asm:8624` `code_45AA`: `setb RAM_2A.5` — write
- `j7es.asm:9812` `code_4CD7`: `clr RAM_2A.5` — write
- `j7es.asm:10210` `code_4EEB`: `clr RAM_2A.5` — write

### Bit 6 (`0x56`) — 22 ссылок (read 18, write 4)

- `j7es.asm:1425` `code_689`: `jb RAM_2A.6` — read
- `j7es.asm:1483` `code_71B`: `jb RAM_2A.6` — read
- `j7es.asm:3467` `code_1DD1`: `jb RAM_2A.6` — read
- `j7es.asm:7508` `code_3C49`: `jnb RAM_2A.6` — read
- `j7es.asm:7567` `code_3C9A`: `jnb RAM_2A.6` — read
- `j7es.asm:8201` `code_42E2`: `jb RAM_2A.6` — read
- `j7es.asm:8274` `code_4369`: `clr RAM_2A.6` — write
- `j7es.asm:8625` `code_45AA`: `setb RAM_2A.6` — write
- `j7es.asm:9813` `code_4CD7`: `setb RAM_2A.6` — write
- `j7es.asm:10211` `code_4EEB`: `setb RAM_2A.6` — write
- `j7es.asm:12122` `code_587E`: `jnb RAM_2A.6` — read
- `j7es.asm:12223` `code_59B0`: `jnb RAM_2A.6` — read
- `j7es.asm:13461` `code_B0E7`: `jnb RAM_2A.6` — read
- `j7es.asm:16708` `code_D8CC`: `jnb RAM_2A.6` — read
- `j7es.asm:16722` `code_D8E0`: `jb RAM_2A.6` — read
- `j7es.asm:16732` `code_D8F0`: `jb RAM_2A.6` — read
- `j7es.asm:16817` `FMT_RPL_WDBLI`: `jb RAM_2A.6` — read
- `j7es.asm:17781` `code_E001`: `jb RAM_2A.6` — read
- `j7es.asm:17863` `code_E067`: `jb RAM_2A.6` — read
- `j7es.asm:17881` `code_E07E`: `jb RAM_2A.6` — read
- `j7es.asm:17899` `code_E095`: `jb RAM_2A.6` — read
- `j7es.asm:17917` `code_E0AC`: `jb RAM_2A.6` — read

### Bit 7 (`0x57`) — 2 ссылок (read 1, write 1)

- `j7es.asm:3922` `code_20B0`: `anl RAM_2A.7` — read
- `j7es.asm:10225` `code_4F04`: `setb RAM_2A.7` — write

### Операнды целого байта

- —

### Ссылки в контексте вызовов макросов

- —

## `RAM_2B` — `IDATA[0x2B]`

Ссылок всего: 87; операнд целого байта: 0.

### Bit 0 (`0x58`) — 13 ссылок (read 10, write 3)

- `j7es.asm:5309` `code_27EB`: `setb RAM_2B.0` — write
- `j7es.asm:5873` `code_2D34`: `jnb RAM_2B.0` — read
- `j7es.asm:6012` `code_2DE4`: `jb RAM_2B.0` — read
- `j7es.asm:6018` `code_2DEC`: `setb RAM_2B.0` — write
- `j7es.asm:6050` `code_2E29`: `jnb RAM_2B.0` — read
- `j7es.asm:6074` `code_2E49`: `clr RAM_2B.0` — write
- `j7es.asm:6398` `code_2FCD`: `jnb RAM_2B.0` — read
- `j7es.asm:7867` `code_40D0`: `jb RAM_2B.0` — read
- `j7es.asm:8202` `code_42E2`: `jnb RAM_2B.0` — read
- `j7es.asm:8268` `code_4363`: `jb RAM_2B.0` — read
- `j7es.asm:9049` `code_4878`: `jb RAM_2B.0` — read
- `j7es_boost_control.asm:5` `BOOST_CONTROL`: `orl RAM_2B.0` — read
- `j7es_funcs.asm:129` `SET_FW_VARIANT`: `anl /RAM_2B.0` — read

### Bit 1 (`0x59`) — 27 ссылок (read 20, write 7)

- `j7es.asm:2481` `code_1864`: `jnb RAM_2B.1` — read
- `j7es.asm:2623` `code_197C`: `jb RAM_2B.1` — read
- `j7es.asm:5791` `code_2CDE`: `mov RAM_2B.1` — read
- `j7es.asm:6228` `code_2F0B`: `jnb RAM_2B.1` — read
- `j7es.asm:8639` `code_45B1`: `jnb RAM_2B.1` — read
- `j7es.asm:8908` `code_4745`: `jnb RAM_2B.1` — read
- `j7es.asm:8923` `code_476F`: `setb RAM_2B.1` — write
- `j7es.asm:8981` `code_4822`: `clr RAM_2B.1` — write
- `j7es.asm:9301` `code_49DD`: `jnb RAM_2B.1` — read
- `j7es.asm:9409` `code_4A7B`: `clr RAM_2B.1` — write
- `j7es.asm:9510` `code_4B24`: `setb RAM_2B.1` — write
- `j7es.asm:9580` `code_4B85`: `clr RAM_2B.1` — write
- `j7es.asm:9696` `code_4C1B`: `clr RAM_2B.1` — write
- `j7es.asm:9996` `code_4DD7`: `jb RAM_2B.1` — read
- `j7es.asm:10008` `code_4E16`: `jb RAM_2B.1` — read
- `j7es.asm:10013` `code_4E1C`: `jnb RAM_2B.1` — read
- `j7es.asm:10365` `code_4F9A`: `jb RAM_2B.1` — read
- `j7es.asm:10436` `code_4FEA`: `jb RAM_2B.1` — read
- `j7es.asm:10583` `code_50BC`: `mov RAM_2B.1` — read
- `j7es.asm:11004` `code_5361`: `jnb RAM_2B.1` — read
- `j7es.asm:11092` `code_52FA`: `jnb RAM_2B.1` — read
- `j7es.asm:11328` `code_542E`: `jnb RAM_2B.1` — read
- `j7es.asm:11373` `code_5471`: `jb RAM_2B.1` — read
- `j7es.asm:12414` `code_ACED`: `clr RAM_2B.1` — write
- `j7es.asm:19908` `code_E984`: `jb RAM_2B.1` — read
- `j7es_dad.asm:462` `code_EC91`: `jb RAM_2B.1` — read
- `j7es_lambda_wb.asm:265` `WBL_190`: `jb RAM_2B.1` — read

### Bit 2 (`0x5A`) — 3 ссылок (read 2, write 1)

- `j7es.asm:9998` `code_4DD7`: `jb RAM_2B.2` — read
- `j7es.asm:19812` `code_E924`: `mov RAM_2B.2` — write
- `j7es.asm:19882` `code_E971`: `jb RAM_2B.2` — read

### Bit 3 (`0x5B`) — 11 ссылок (read 7, write 4)

- `j7es.asm:3696` `code_1F7A`: `jnb RAM_2B.3` — read
- `j7es.asm:3728` `code_1F96`: `setb RAM_2B.3` — write
- `j7es.asm:3897` `code_2090`: `jb RAM_2B.3` — read
- `j7es.asm:7476` `code_3C16`: `jb RAM_2B.3` — read
- `j7es.asm:8962` `code_4803`: `jb RAM_2B.3` — read
- `j7es.asm:8974` `code_4819`: `mov RAM_2B.3` — write
- `j7es.asm:8975` `code_4819`: `jnb RAM_2B.3` — read
- `j7es.asm:9811` `code_4CD7`: `setb RAM_2B.3` — write
- `j7es.asm:10209` `code_4EEB`: `clr RAM_2B.3` — write
- `j7es.asm:11532` `code_5557`: `jnb RAM_2B.3` — read
- `j7es.asm:14603` `code_B6E5`: `jnb RAM_2B.3` — read

### Bit 4 (`0x5C`) — 14 ссылок (read 6, write 8)

- `j7es.asm:7491` `code_3C32`: `jnb RAM_2B.4` — read
- `j7es.asm:7550` `code_3C83`: `jnb RAM_2B.4` — read
- `j7es.asm:7703` `code_3D53`: `jnb RAM_2B.4` — read
- `j7es.asm:9808` `code_4CD7`: `clr RAM_2B.4` — write
- `j7es.asm:9880` `code_4D47`: `clr RAM_2B.4` — write
- `j7es.asm:9906` `code_4D6E`: `clr RAM_2B.4` — write
- `j7es.asm:10139` `code_4EC1`: `clr RAM_2B.4` — write
- `j7es.asm:10328` `code_4F51`: `jnb RAM_2B.4` — read
- `j7es.asm:12412` `code_ACED`: `clr RAM_2B.4` — write
- `j7es_lambda_nb.asm:2` `NBL_LEARN`: `jb RAM_2B.4` — read
- `j7es_lambda_nb.asm:28` `code_A5CB`: `setb RAM_2B.4` — write
- `j7es_lambda_nb.asm:447` `code_A805`: `clr RAM_2B.4` — write
- `j7es_lambda_wb.asm:78` `WBL_30`: `jnb RAM_2B.4` — read
- `j7es_lambda_wb.asm:100` `WBL_40`: `setb RAM_2B.4` — write

### Bit 5 (`0x5D`) — 8 ссылок (read 5, write 3)

- `j7es.asm:5793` `code_2CDE`: `mov RAM_2B.5` — read
- `j7es.asm:8635` `code_45B1`: `mov RAM_2B.5` — read
- `j7es.asm:8638` `code_45B1`: `mov RAM_2B.5` — write
- `j7es.asm:10053` `code_4E35`: `jb RAM_2B.5` — read
- `j7es.asm:10147` `code_4EC3`: `jnb RAM_2B.5` — read
- `j7es.asm:10889` `code_525A`: `jnb RAM_2B.5` — read
- `j7es.asm:12413` `code_ACED`: `clr RAM_2B.5` — write
- `j7es.asm:14910` `CLR_VARS_IDLE_to_OPER`: `clr RAM_2B.5` — write

### Bit 6 (`0x5E`) — 4 ссылок (read 1, write 3)

- `j7es.asm:5632` `code_2C2D`: `setb RAM_2B.6` — write
- `j7es.asm:9864` `code_4D34`: `jnb RAM_2B.6` — read
- `j7es.asm:9879` `code_4D47`: `clr RAM_2B.6` — write
- `j7es.asm:9907` `code_4D6E`: `setb RAM_2B.6` — write

### Bit 7 (`0x5F`) — 7 ссылок (read 4, write 3)

- `j7es.asm:5326` `code_2A42`: `clr RAM_2B.7` — write
- `j7es.asm:9861` `code_4D2A`: `jb RAM_2B.7` — read
- `j7es.asm:11738` `code_5664`: `jb RAM_2B.7` — read
- `j7es.asm:11829` `code_56DE`: `clr RAM_2B.7` — write
- `j7es_lambda_nb.asm:332` `code_A773`: `jb RAM_2B.7` — read
- `j7es_lambda_nb.asm:401` `code_A7BC`: `setb RAM_2B.7` — write
- `j7es_lambda_wb.asm:247` `WBL_180`: `orl RAM_2B.7` — read

### Операнды целого байта

- —

### Ссылки в контексте вызовов макросов

- —

## `RAM_2C` — `IDATA[0x2C]`

Ссылок всего: 43; операнд целого байта: 0.

### Bit 0 (`0x60`) — 3 ссылок (read 2, write 1)

- `j7es.asm:2781` `code_1A6C`: `mov RAM_2C.0` — read
- `j7es.asm:2797` `code_1A79`: `mov RAM_2C.0` — read
- `j7es.asm:2803` `code_1A90`: `mov RAM_2C.0` — write

### Bit 1 (`0x61`) — 4 ссылок (read 3, write 1)

- `j7es.asm:5792` `code_2CDE`: `mov RAM_2C.1` — write
- `j7es_idling.asm:5` `REG_IDLE`: `jb RAM_2C.1` — read
- `j7es_idling.asm:158` `code_A8F2`: `jb RAM_2C.1` — read
- `j7es_idling.asm:486` `code_AAF6`: `jnb RAM_2C.1` — read

### Bit 2 (`0x62`) — 11 ссылок (read 6, write 5)

- `j7es.asm:4989` `code_27EB`: `setb RAM_2C.2` — write
- `j7es.asm:5319` `code_27EB`: `setb RAM_2C.2` — write
- `j7es.asm:6469` `code_3026`: `anl /RAM_2C.2` — read
- `j7es.asm:7704` `code_3D53`: `jb RAM_2C.2` — read
- `j7es.asm:7734` `code_3D83`: `jb RAM_2C.2` — read
- `j7es.asm:9317` `code_4A10`: `jb RAM_2C.2` — read
- `j7es.asm:9383` `code_4A68`: `jb RAM_2C.2` — read
- `j7es.asm:9501` `code_4B1A`: `clr RAM_2C.2` — write
- `j7es.asm:9529` `code_4B47`: `jnb RAM_2C.2` — read
- `j7es.asm:13903` `code_B304`: `setb RAM_2C.2` — write
- `j7es_idling.asm:693` `code_ABEA`: `clr RAM_2C.2` — write

### Bit 3 (`0x63`) — 3 ссылок (read 2, write 1)

- `j7es.asm:5794` `code_2CDE`: `mov RAM_2C.3` — write
- `j7es.asm:13969` `KNOCK_CORR_UOZ_AND_LEARN`: `jb RAM_2C.3` — read
- `j7es.asm:14205` `KNOCK_CORR_UOZ`: `jb RAM_2C.3` — read

### Bit 4 (`0x64`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 5 (`0x65`) — 8 ссылок (read 2, write 6)

- `j7es.asm:10144` `code_4EC3`: `clr RAM_2C.5` — write
- `j7es.asm:10177` `code_4EE8`: `jnb RAM_2C.5` — read
- `j7es.asm:10195` `code_4EEA1`: `orl RAM_2C.5` — read
- `j7es.asm:10196` `code_4EEA1`: `mov RAM_2C.5` — write
- `j7es.asm:14020` `code_B444`: `clr RAM_2C.5` — write
- `j7es.asm:14095` `code_B4A6`: `setb RAM_2C.5` — write
- `j7es.asm:14234` `code_B54E`: `clr RAM_2C.5` — write
- `j7es.asm:14293` `code_B596`: `setb RAM_2C.5` — write

### Bit 6 (`0x66`) — 4 ссылок (read 2, write 2)

- `j7es_lambda_nb.asm:114` `code_A64B`: `jnb RAM_2C.6` — read
- `j7es_lambda_nb.asm:221` `code_A6CE`: `jnb RAM_2C.6` — read
- `j7es_lambda_nb.asm:229` `code_A6DA`: `setb RAM_2C.6` — write
- `j7es_lambda_nb.asm:246` `code_A6F0`: `clr RAM_2C.6` — write

### Bit 7 (`0x67`) — 10 ссылок (read 8, write 2)

- `j7es.asm:7442` `code_3BCF`: `jb RAM_2C.7` — read
- `j7es.asm:7455` `code_3BF8`: `jb RAM_2C.7` — read
- `j7es.asm:7467` `code_3C09`: `mov RAM_2C.7` — write
- `j7es_lambda_nb.asm:9` `NBL_LEARN`: `jnb RAM_2C.7` — read
- `j7es_lambda_nb.asm:109` `code_A645`: `jnb RAM_2C.7` — read
- `j7es_lambda_nb.asm:184` `code_A69D`: `jb RAM_2C.7` — read
- `j7es_lambda_nb.asm:281` `code_A731`: `mov RAM_2C.7` — read
- `j7es_lambda_nb.asm:304` `code_A746`: `jb RAM_2C.7` — read
- `j7es_lambda_wb.asm:180` `WBL_90`: `mov RAM_2C.7` — write
- `j7es_lambda_wb.asm:194` `WBL_110`: `jb RAM_2C.7` — read

### Операнды целого байта

- —

### Ссылки в контексте вызовов макросов

- —

## `RAM_2D` — `IDATA[0x2D]`

Ссылок всего: 22; операнд целого байта: 1.

### Bit 0 (`0x68`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 1 (`0x69`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 2 (`0x6A`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 3 (`0x6B`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 4 (`0x6C`) — 0 ссылок (нет именованных bit-операндов)

- —

### Bit 5 (`0x6D`) — 8 ссылок (read 7, write 1)

- `j7es.asm:2365` `code_17D2`: `jnb RAM_2D.5` — read
- `j7es.asm:9277` `code_49B5`: `jnb RAM_2D.5` — read
- `j7es.asm:11657` `code_55FF`: `jb RAM_2D.5` — read
- `j7es.asm:11665` `code_5612`: `mov RAM_2D.5` — write
- `j7es.asm:11676` `code_5617`: `jnb RAM_2D.5` — read
- `j7es_idling.asm:181` `code_A90C`: `jnb RAM_2D.5` — read
- `j7es_idling.asm:402` `code_AAA1`: `jnb RAM_2D.5` — read
- `j7es_idling.asm:463` `code_AADA`: `jb RAM_2D.5` — read

### Bit 6 (`0x6E`) — 10 ссылок (read 8, write 2)

- `j7es.asm:7883` `code_40E5`: `jnb RAM_2D.6` — read
- `j7es.asm:9235` `code_4984`: `jb RAM_2D.6` — read
- `j7es.asm:10977` `code_52CF`: `mov RAM_2D.6` — read
- `j7es.asm:11164` `code_535E`: `jb RAM_2D.6` — read
- `j7es.asm:11209` `code_5380`: `mov RAM_2D.6` — read
- `j7es.asm:11228` `code_53A2`: `mov RAM_2D.6` — read
- `j7es.asm:11270` `code_53D6`: `orl RAM_2D.6` — read
- `j7es.asm:11306` `code_5415`: `clr RAM_2D.6` — write
- `j7es.asm:11393` `code_5484`: `setb RAM_2D.6` — write
- `j7es_idling.asm:393` `code_AA86`: `jnb RAM_2D.6` — read

### Bit 7 (`0x6F`) — 3 ссылок (read 2, write 1)

- `j7es.asm:10983` `code_52CF`: `jnb RAM_2D.7` — read
- `j7es.asm:11005` `code_5361`: `jb RAM_2D.7` — read
- `j7es.asm:11046` `code_539A`: `mov RAM_2D.7` — write

### Операнды целого байта

- `j7es.asm:4652` `code_25D2`: `anl RAM_2D` — read-write

### Ссылки в контексте вызовов макросов

- —

## `RAM_2E` — `IDATA[0x2E]`

Ссылок всего: 30; операнд целого байта: 1.

### Bit 0 (`0x70`) — 10 ссылок (read 1, write 9)

- `j7es.asm:5295` `code_27EB`: `setb RAM_2E.0` — write
- `j7es.asm:12135` `code_589F`: `clr RAM_2E.0` — write
- `j7es.asm:12153` `code_589F`: `mov RAM_2E.0` — write
- `j7es.asm:12161` `code_58A10`: `setb RAM_2E.0` — write
- `j7es.asm:12166` `code_58E5`: `clr RAM_2E.0` — write
- `j7es.asm:12174` `code_58EC`: `mov RAM_2E.0` — read
- `j7es.asm:16932` `code_DA23`: `setb RAM_2E.0` — write
- `j7es.asm:18142` `code_E1B6`: `clr RAM_2E.0` — write
- `j7es.asm:18148` `code_E1BE`: `setb RAM_2E.0` — write
- `j7es.asm:20125` `code_EAED`: `mov RAM_2E.0` — write

### Bit 1 (`0x71`) — 3 ссылок (read 1, write 2)

- `j7es.asm:11062` `code_539B`: `mov RAM_2E.1` — read
- `j7es.asm:18266` `code_E238`: `clr RAM_2E.1` — write
- `j7es.asm:18272` `code_E240`: `setb RAM_2E.1` — write

### Bit 2 (`0x72`) — 3 ссылок (read 1, write 2)

- `j7es.asm:11147` `code_5333`: `mov RAM_2E.2` — read
- `j7es.asm:18205` `code_E1F9`: `clr RAM_2E.2` — write
- `j7es.asm:18211` `code_E201`: `setb RAM_2E.2` — write

### Bit 3 (`0x73`) — 5 ссылок (read 2, write 3)

- `j7es.asm:8222` `code_4315`: `mov RAM_2E.3` — read
- `j7es.asm:8410` `code_443F`: `mov RAM_2E.3` — read
- `j7es.asm:17783` `code_E001`: `clr RAM_2E.3` — write
- `j7es.asm:18329` `code_E27B`: `clr RAM_2E.3` — write
- `j7es.asm:18335` `code_E283`: `setb RAM_2E.3` — write

### Bit 4 (`0x74`) — 2 ссылок (write 2)

- `j7es.asm:17858` `code_E059`: `setb RAM_2E.4` — write
- `j7es.asm:17864` `code_E067`: `clr RAM_2E.4` — write

### Bit 5 (`0x75`) — 2 ссылок (write 2)

- `j7es.asm:17876` `code_E070`: `setb RAM_2E.5` — write
- `j7es.asm:17882` `code_E07E`: `clr RAM_2E.5` — write

### Bit 6 (`0x76`) — 2 ссылок (write 2)

- `j7es.asm:17894` `code_E087`: `setb RAM_2E.6` — write
- `j7es.asm:17900` `code_E095`: `clr RAM_2E.6` — write

### Bit 7 (`0x77`) — 2 ссылок (write 2)

- `j7es.asm:17912` `code_E09E`: `setb RAM_2E.7` — write
- `j7es.asm:17919` `code_E0AC`: `clr RAM_2E.7` — write

### Операнды целого байта

- `j7es.asm:17773` `code_DFF1`: `mov RAM_2E` — read

### Ссылки в контексте вызовов макросов

- —

## `RAM_2F` — `IDATA[0x2F]`

Ссылок всего: 107; операнд целого байта: 0.

### Bit 0 (`0x78`) — 6 ссылок (read 2, write 4)

- `j7es.asm:15154` `INIT_S0`: `setb RAM_2F.0` — write
- `j7es.asm:15204` `START_RPL`: `clr RAM_2F.0` — write
- `j7es.asm:15900` `RI0_TI0_TR`: `jb RAM_2F.0` — read
- `j7es.asm:15918` `code_D50A`: `setb RAM_2F.0` — write
- `j7es_hsp_m.asm:91` `HSP_SM_2`: `clr RAM_2F.0` — write; macro-template
- `j7es_hsp_m.asm:110` `HSP_RI0_TI0_0`: `jnb RAM_2F.0` — read; macro-template

### Bit 1 (`0x79`) — 6 ссылок (read 3, write 3)

- `j7es.asm:1361` `code_5E4`: `jb RAM_2F.1` — read
- `j7es.asm:1381` `code_649`: `jnb RAM_2F.1` — read
- `j7es.asm:1408` `code_66A`: `clr RAM_2F.1` — write
- `j7es.asm:12202` `code_59A5`: `jnb RAM_2F.1` — read
- `j7es.asm:15811` `code_D480`: `clr RAM_2F.1` — write
- `j7es.asm:15920` `code_D50A`: `setb RAM_2F.1` — write

### Bit 2 (`0x7A`) — 4 ссылок (read 1, write 3)

- `j7es.asm:1370` `code_5E4`: `clr RAM_2F.2` — write
- `j7es.asm:15822` `code_D482`: `jb RAM_2F.2` — read
- `j7es.asm:15866` `code_D4CC`: `setb RAM_2F.2` — write
- `j7es.asm:15884` `code_D4DD`: `clr RAM_2F.2` — write

### Bit 3 (`0x7B`) — 8 ссылок (read 3, write 5)

- `j7es.asm:1363` `code_5E4`: `jb RAM_2F.3` — read
- `j7es.asm:1371` `code_5E4`: `setb RAM_2F.3` — write
- `j7es.asm:1377` `code_644`: `jnb RAM_2F.3` — read
- `j7es.asm:12187` `code_58F5`: `jnb RAM_2F.3` — read
- `j7es.asm:15203` `START_RPL`: `clr RAM_2F.3` — write
- `j7es.asm:15886` `code_D4DD`: `setb RAM_2F.3` — write
- `j7es.asm:16114` `CLR_MSG`: `clr RAM_2F.3` — write
- `j7es_hsp_m.asm:90` `HSP_SM_2`: `clr RAM_2F.3` — write; macro-template

### Bit 4 (`0x7C`) — 21 ссылок (read 1, write 20)

- `j7es.asm:12188` `code_58F5`: `jb RAM_2F.4` — read
- `j7es.asm:15205` `START_RPL`: `clr RAM_2F.4` — write
- `j7es.asm:16095` `code_D59B`: `setb RAM_2F.4` — write
- `j7es.asm:16255` `code_D697`: `setb RAM_2F.4` — write
- `j7es.asm:16291` `code_D6CF`: `setb RAM_2F.4` — write
- `j7es.asm:16357` `code_D725`: `setb RAM_2F.4` — write
- `j7es.asm:16388` `code_D74D`: `setb RAM_2F.4` — write
- `j7es.asm:16415` `code_D76C`: `setb RAM_2F.4` — write
- `j7es.asm:16476` `code_D7B7`: `setb RAM_2F.4` — write
- `j7es.asm:16531` `code_D7F9`: `setb RAM_2F.4` — write
- `j7es.asm:16553` `code_D810`: `setb RAM_2F.4` — write
- `j7es.asm:16647` `code_D88E`: `setb RAM_2F.4` — write
- `j7es.asm:16805` `code_D95A`: `setb RAM_2F.4` — write
- `j7es.asm:16842` `code_D9B7`: `setb RAM_2F.4` — write
- `j7es.asm:16869` `code_D9CC`: `setb RAM_2F.4` — write
- `j7es.asm:16878` `code_D9DB`: `setb RAM_2F.4` — write
- `j7es.asm:16921` `code_D9E8`: `setb RAM_2F.4` — write
- `j7es.asm:17322` `code_DC28`: `setb RAM_2F.4` — write
- `j7es.asm:18768` `code_E477`: `setb RAM_2F.4` — write
- `j7es.asm:18879` `code_E503`: `setb RAM_2F.4` — write
- `j7es_hsp_m.asm:92` `HSP_SM_2`: `clr RAM_2F.4` — write; macro-template

### Bit 5 (`0x7D`) — 19 ссылок (read 16, write 3)

- `j7es.asm:1409` `code_66A`: `clr RAM_2F.5` — write
- `j7es.asm:16060` `code_D59B`: `jnb RAM_2F.5` — read
- `j7es.asm:16249` `code_D697`: `jb RAM_2F.5` — read
- `j7es.asm:16250` `code_D697`: `setb RAM_2F.5` — write
- `j7es.asm:16272` `code_D6AE`: `jnb RAM_2F.5` — read
- `j7es.asm:16281` `code_D6AE`: `clr RAM_2F.5` — write
- `j7es.asm:16301` `code_D6D2`: `jnb RAM_2F.5` — read
- `j7es.asm:16367` `code_D728`: `jnb RAM_2F.5` — read
- `j7es.asm:16398` `code_D750`: `jnb RAM_2F.5` — read
- `j7es.asm:16425` `code_D76F`: `jnb RAM_2F.5` — read
- `j7es.asm:16486` `code_D7BA`: `jnb RAM_2F.5` — read
- `j7es.asm:16541` `FMT_RPL_REI`: `jnb RAM_2F.5` — read
- `j7es.asm:16563` `FMT_RPL_RDBLI`: `jnb RAM_2F.5` — read
- `j7es.asm:16658` `FMT_RPL_IOCBLI`: `jb RAM_2F.5` — read
- `j7es.asm:16815` `FMT_RPL_WDBLI`: `jnb RAM_2F.5` — read
- `j7es.asm:16851` `code_D9BA`: `jnb RAM_2F.5` — read
- `j7es.asm:17287` `code_DC28`: `jnb RAM_2F.5` — read
- `j7es.asm:18675` `code_E3F3`: `jb RAM_2F.5` — read
- `j7es.asm:18778` `FMT_RPL_WMBA`: `jb RAM_2F.5` — read

### Bit 6 (`0x7E`) — 13 ссылок (read 1, write 12)

- `j7es.asm:1410` `code_66A`: `clr RAM_2F.6` — write
- `j7es.asm:16302` `code_D6D2`: `jb RAM_2F.6` — read
- `j7es.asm:16322` `code_D6F2`: `setb RAM_2F.6` — write
- `j7es.asm:16368` `code_D728`: `clr RAM_2F.6` — write
- `j7es.asm:16426` `code_D76F`: `setb RAM_2F.6` — write
- `j7es.asm:16487` `code_D7BA`: `setb RAM_2F.6` — write
- `j7es.asm:16542` `FMT_RPL_REI`: `setb RAM_2F.6` — write
- `j7es.asm:16564` `FMT_RPL_RDBLI`: `setb RAM_2F.6` — write
- `j7es.asm:16664` `code_D89D`: `setb RAM_2F.6` — write
- `j7es.asm:16816` `FMT_RPL_WDBLI`: `setb RAM_2F.6` — write
- `j7es.asm:16852` `code_D9BA`: `setb RAM_2F.6` — write
- `j7es.asm:18680` `code_E3FC`: `setb RAM_2F.6` — write
- `j7es.asm:18783` `code_E483`: `setb RAM_2F.6` — write

### Bit 7 (`0x7F`) — 30 ссылок (read 28, write 2)

- `j7es.asm:15853` `code_D4BF`: `setb RAM_2F.7` — write
- `j7es.asm:15858` `code_D4C3`: `clr RAM_2F.7` — write
- `j7es.asm:16005` `PROC_MSG`: `jnb RAM_2F.7` — read
- `j7es.asm:16303` `code_D6D2`: `jnb RAM_2F.7` — read
- `j7es.asm:16427` `code_D76F`: `jnb RAM_2F.7` — read
- `j7es.asm:16488` `code_D7BA`: `jnb RAM_2F.7` — read
- `j7es.asm:16565` `FMT_RPL_RDBLI`: `jnb RAM_2F.7` — read
- `j7es.asm:16665` `code_D89D`: `jnb RAM_2F.7` — read
- `j7es.asm:16818` `FMT_RPL_WDBLI`: `jnb RAM_2F.7` — read
- `j7es.asm:16853` `code_D9BA`: `jnb RAM_2F.7` — read
- `j7es.asm:17059` `FMT_RPL_REI_`: `jnb RAM_2F.7` — read
- `j7es.asm:17821` `code_E03B`: `jnb RAM_2F.7` — read
- `j7es.asm:17984` `code_E0EE`: `jnb RAM_2F.7` — read
- `j7es.asm:18057` `code_E146`: `jnb RAM_2F.7` — read
- `j7es.asm:18130` `code_E1A1`: `jnb RAM_2F.7` — read
- `j7es.asm:18193` `code_E1E4`: `jnb RAM_2F.7` — read
- `j7es.asm:18254` `code_E223`: `jnb RAM_2F.7` — read
- `j7es.asm:18317` `code_E266`: `jnb RAM_2F.7` — read
- `j7es.asm:18434` `code_E2E8`: `jnb RAM_2F.7` — read
- `j7es.asm:18484` `code_E31B`: `jnb RAM_2F.7` — read
- `j7es.asm:18606` `code_E3AA`: `jnb RAM_2F.7` — read
- `j7es.asm:18682` `code_E3FC`: `jnb RAM_2F.7` — read
- `j7es.asm:18785` `code_E483`: `jnb RAM_2F.7` — read
- `j7es.asm:19168` `code_E66B`: `jnb RAM_2F.7` — read
- `j7es.asm:19220` `code_E69C`: `jnb RAM_2F.7` — read
- `j7es.asm:19267` `code_E6C9`: `jnb RAM_2F.7` — read
- `j7es.asm:19316` `code_E6F9`: `jnb RAM_2F.7` — read
- `j7es.asm:19366` `code_E728`: `jnb RAM_2F.7` — read
- `j7es.asm:19414` `code_E755`: `jnb RAM_2F.7` — read
- `j7es.asm:19461` `code_E782`: `jnb RAM_2F.7` — read

### Операнды целого байта

- —

### Ссылки в контексте вызовов макросов

- `j7es.asm:777` `HSP_SEND_MSG` → `clr RAM_2F.3` — write; тело `j7es_hsp_m.asm:90`
- `j7es.asm:777` `HSP_SEND_MSG` → `clr RAM_2F.0` — write; тело `j7es_hsp_m.asm:91`
- `j7es.asm:777` `HSP_SEND_MSG` → `clr RAM_2F.4` — write; тело `j7es_hsp_m.asm:92`
- `j7es.asm:15784` `HSP_RI0_TI0` → `jnb RAM_2F.0` — read; тело `j7es_hsp_m.asm:110`
