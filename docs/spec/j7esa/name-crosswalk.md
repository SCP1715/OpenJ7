# J7ESA names: contract crosswalk

Reference: cmgt/j7esa v0.4.9, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; `.j7` SHA-256 `51B99AA1BAA609BD5BBD9EFA78E92366E9D6926A08D624DCFEEEBEBB2B4BFCD9`.
Function names come from source labels at exact CFG entry addresses. Ambiguous entry aliases are retained. Exact `.j7` labels, configuration-bit labels, exact source aliases, and documented resource-ledger roles are reported separately; a documented role is not presented as a `.j7` display name or source symbol.
CODE-address cohort includes all module `SPEC.md` files plus canonical `docs/spec/j7esa/heater.md` and `fuel-cut.md`; this avoids dropping addresses when a J7ESA contract is maintained outside a module `SPEC.md`.

Summary: functions 198/198; CODE references with `.j7` names 307/328; active tables with `.j7` names 122/149; active tables with documented roles 27; retired IDs 2; variables with exact source aliases 67/324; variables with documented roles 257; resource rows / unique variable IDs 324/323 (1 shared ID group).
Remaining unassigned names: CODE 0, active tables 0, variables 0. These counts now include backtick-quoted resource IDs. Of the source-named functions, 194 have one preferred label and 4 retain ambiguous entry aliases.

## Functions: CFG ID -> source name

| CFG ID | Entry | Preferred source name | All entry labels | Method |
|---|---:|---|---|---|
| `MOD00_FN000B` | `0x000B` | `TF0` | `TF0` | source-public-vector-name |
| `MOD00_FN0013` | `0x0013` | `IE1` | `IE1` | source-public-vector-name |
| `MOD00_FN002B` | `0x002B` | `TF2_EXF2` | `TF2_EXF2` | exact-entry-label |
| `MOD00_FN0043` | `0x0043` | `IADC` | `IADC` | source-public-vector-name |
| `MOD00_FN004B` | `0x004B` | `IEX2` | `IEX2` | source-public-vector-name |
| `MOD00_FN0053` | `0x0053` | `IEX3` | `IEX3` | source-public-vector-name |
| `MOD00_FN005B` | `0x005B` | `IEX4` | `IEX4` | source-public-vector-name |
| `MOD00_FN0063` | `0x0063` | `IEX5` | `IEX5` | source-public-vector-name |
| `MOD00_FN0083` | `0x0083` | `RI1_TI1` | `RI1_TI1` | exact-entry-label |
| `MOD00_FN009B` | `0x009B` | `CTF` | `CTF` | exact-entry-label |
| `MOD00_FN00AB` | `0x00AB` | `ICR` | `ICR` | exact-entry-label |
| `MOD00_FN00D3` | `0x00D3` | `ICC10_ICC17` | `ICC10_ICC17` | exact-entry-label |
| `MOD00_FN00DB` | `0x00DB` | `CT1F` | `CT1F` | exact-entry-label |
| `MOD00_FN0105` | `0x0105` | `IEX6_0` | `IEX6_0` | exact-entry-label |
| `MOD00_FN061D` | `0x061D` | `TF1_0` | `TF1_0` | exact-entry-label |
| `MOD00_FN08F1` | `0x08F1` | `IE0_0` | `IE0_0` | exact-entry-label |
| `MOD00_FN4666` | `0x4666` | `OUT_PIN_PROCESS` | `OUT_PIN_PROCESS` | exact-entry-label |
| `MOD00_FN4735` | `0x4735` | `SET_OUT_PIN_STATE` | `SET_OUT_PIN_STATE` | exact-entry-label |
| `MOD00_FN479D` | `0x479D` | `HIP9011_SPI_SLEEP` | `HIP9011_SPI_SLEEP` | exact-entry-label |
| `MOD00_FN47CE` | `0x47CE` | `HIP9011_SPI_SEND_CMD_2` | `HIP9011_SPI_SEND_CMD_2` | exact-entry-label |
| `MOD00_FN4825` | `0x4825` | `HIP9011_CALC_T_INT` | `HIP9011_CALC_T_INT` | exact-entry-label |
| `MOD00_FN4882` | `0x4882` | `WBL_LEARN` | `WBL_LEARN` | exact-entry-label |
| `MOD00_FN49D1` | `0x49D1` | `CALC_ETM_OPEN_RATIO` | `CALC_ETM_OPEN_RATIO` | exact-entry-label |
| `MOD00_FN49DC` | `0x49DC` | `CALC_ETM_PWM_PARAM` | `CALC_ETM_PWM_PARAM` | exact-entry-label |
| `MOD00_FN4A6C` | `0x4A6C` | `ICS_0` | `ICS_0` | exact-entry-label |
| `MOD00_FNA5B6` | `0xA5B6` | `NBL_LEARN` | `NBL_LEARN` | exact-entry-label |
| `MOD00_FNA817` | `0xA817` | `REG_IDLE` | `REG_IDLE` | exact-entry-label |
| `MOD00_FNAAC9` | `0xAAC9` | `ADAPT_SSM` | `ADAPT_SSM` | exact-entry-label |
| `MOD00_FNAC05` | `0xAC05` | `CLR_ADAPT_SSM` | `CLR_ADAPT_SSM` | exact-entry-label |
| `MOD00_FNAC11` | `0xAC11` | `CALC_USSM` | `CALC_USSM` | exact-entry-label |
| `MOD00_FNAC7E` | `0xAC7E` | `DEC_USSM` | `DEC_USSM` | exact-entry-label |
| `MOD00_FNACCE` | `0xACCE` | `UGB_to_USSM` | `UGB_to_USSM` | exact-entry-label |
| `MOD00_FNAD09` | `0xAD09` | `code_AC0E` | `code_AC0E` | exact-generic-entry-label |
| `MOD00_FNADAB` | `0xADAB` | `SET_START_PSM` | `SET_START_PSM` | exact-entry-label |
| `MOD00_FNADD4` | `0xADD4` | `GET_3D_VALUE_32x16` | `GET_3D_VALUE_32x16` | exact-entry-label |
| `MOD00_FNAE05` | `0xAE05` | `GET_3D_VALUE_32x32` | `GET_3D_VALUE_32x32` | exact-entry-label |
| `MOD00_FNAE83` | `0xAE83` | `READ_ADC` | `READ_ADC` | exact-entry-label |
| `MOD00_FNAE94` | `0xAE94` | `CLR_ADAPT_FUEL` | `CLR_ADAPT_FUEL` | exact-entry-label |
| `MOD00_FNAEA0` | `0xAEA0` | `code_ACD9` | `code_ACD9` | exact-generic-entry-label |
| `MOD00_FNAEB4` | `0xAEB4` | `code_ACED` | `code_ACED` | exact-generic-entry-label |
| `MOD00_FNAECA` | `0xAECA` | `CHK_A_in_R0_R1` | `CHK_A_in_R0_R1 / code_AD03` | semantic-entry-label-with-aliases |
| `MOD00_FNAEDB` | `0xAEDB` | `TestMinMaxNeg` | `TestMinMaxNeg / code_AD14` | semantic-entry-label-with-aliases |
| `MOD00_FNAEF0` | `0xAEF0` | `MIN_R1R0_R3R2` | `MIN_R1R0_R3R2` | exact-entry-label |
| `MOD00_FNAEFC` | `0xAEFC` | `MAX_R1R0_R3R2` | `MAX_R1R0_R3R2` | exact-entry-label |
| `MOD00_FNAF08` | `0xAF08` | `MUL_R0R1_B / MUL_R1R0_B` | `MUL_R0R1_B / MUL_R1R0_B` | ambiguous-entry-labels |
| `MOD00_FNAF1A` | `0xAF1A` | `MUL_ABSR0R1_B` | `MUL_ABSR0R1_B` | exact-entry-label |
| `MOD00_FNAF37` | `0xAF37` | `code_AD70` | `code_AD70` | exact-generic-entry-label |
| `MOD00_FNAF3F` | `0xAF3F` | `MUL_R0R1_2` | `MUL_R0R1_2` | exact-entry-label |
| `MOD00_FNAF4D` | `0xAF4D` | `MUL_R0R1_4` | `MUL_R0R1_4 / code_AD86` | semantic-entry-label-with-aliases |
| `MOD00_FNAF5B` | `0xAF5B` | `MUL_R0R1_8` | `MUL_R0R1_8 / code_AD94` | semantic-entry-label-with-aliases |
| `MOD00_FNAF69` | `0xAF69` | `MUL_R1R0_16 / MUL_R0R1_16` | `MUL_R1R0_16 / MUL_R0R1_16 / code_ADA2` | ambiguous-entry-labels |
| `MOD00_FNAF7A` | `0xAF7A` | `DIV_R0R1_2` | `DIV_R0R1_2` | exact-entry-label |
| `MOD00_FNAF82` | `0xAF82` | `DIV_R0R1_4` | `DIV_R0R1_4` | exact-entry-label |
| `MOD00_FNAF8C` | `0xAF8C` | `DIV_R0R1_32` | `DIV_R0R1_32` | exact-entry-label |
| `MOD00_FNAF91` | `0xAF91` | `DIV_R0R1_8` | `DIV_R0R1_8` | exact-entry-label |
| `MOD00_FNAF9D` | `0xAF9D` | `ADD_R0R1_R2R3 / ADD_R1R0_R3R2` | `ADD_R0R1_R2R3 / ADD_R1R0_R3R2` | ambiguous-entry-labels |
| `MOD00_FNAFA4` | `0xAFA4` | `SUB_R0R1_R2R3 / SUB_R1R0_R3R2` | `SUB_R0R1_R2R3 / SUB_R1R0_R3R2` | ambiguous-entry-labels |
| `MOD00_FNAFAC` | `0xAFAC` | `code_ADE2` | `code_ADE2` | exact-generic-entry-label |
| `MOD00_FNAFB6` | `0xAFB6` | `code_ADEC` | `code_ADEC` | exact-generic-entry-label |
| `MOD00_FNAFCD` | `0xAFCD` | `ABS_ACC` | `ABS_ACC` | exact-entry-label |
| `MOD00_FNAFE2` | `0xAFE2` | `GET_2D_VALUE` | `GET_2D_VALUE` | exact-entry-label |
| `MOD00_FNB00A` | `0xB00A` | `GET_3D_VALUE` | `GET_3D_VALUE` | exact-entry-label |
| `MOD00_FNB06C` | `0xB06C` | `GET_2D_MAP_VALUE_I44` | `GET_2D_MAP_VALUE_I44` | exact-entry-label |
| `MOD00_FNB07B` | `0xB07B` | `code_AED3` | `code_AED3` | exact-generic-entry-label |
| `MOD00_FNB08E` | `0xB08E` | `GET_2D_INTERPOLATION` | `GET_2D_INTERPOLATION` | exact-entry-label |
| `MOD00_FNB0AA` | `0xB0AA` | `GET_3D_RAM_VALUE` | `GET_3D_RAM_VALUE` | exact-entry-label |
| `MOD00_FNB116` | `0xB116` | `code_AF6E` | `code_AF6E` | exact-generic-entry-label |
| `MOD00_FNB123` | `0xB123` | `code_AF7B` | `code_AF7B` | exact-generic-entry-label |
| `MOD00_FNB148` | `0xB148` | `GET_DEC_2D_MAP_VALUE_I44` | `GET_DEC_2D_MAP_VALUE_I44` | exact-entry-label |
| `MOD00_FNB16A` | `0xB16A` | `code_AFC2` | `code_AFC2` | exact-generic-entry-label |
| `MOD00_FNB1A4` | `0xB1A4` | `code_AFFC` | `code_AFFC` | exact-generic-entry-label |
| `MOD00_FNB1CF` | `0xB1CF` | `code_B027` | `code_B027` | exact-generic-entry-label |
| `MOD00_FNB238` | `0xB238` | `code_B090` | `code_B090` | exact-generic-entry-label |
| `MOD00_FNB247` | `0xB247` | `code_B09F` | `code_B09F` | exact-generic-entry-label |
| `MOD00_FNB255` | `0xB255` | `READ_DIAG_DA10` | `READ_DIAG_DA10` | exact-entry-label |
| `MOD00_FNB284` | `0xB284` | `DIAG_SSM` | `DIAG_SSM` | exact-entry-label |
| `MOD00_FNB2CB` | `0xB2CB` | `DIAG_DEVICE` | `DIAG_DEVICE` | exact-entry-label |
| `MOD00_FNB497` | `0xB497` | `ENG_STOP` | `ENG_STOP` | exact-entry-label |
| `MOD00_FNB4C6` | `0xB4C6` | `code_B304` | `code_B304` | exact-generic-entry-label |
| `MOD00_FNB4F6` | `0xB4F6` | `code_B334` | `code_B334` | exact-generic-entry-label |
| `MOD00_FNB507` | `0xB507` | `code_B345` | `code_B345` | exact-generic-entry-label |
| `MOD00_FNB516` | `0xB516` | `KNOCK_CORR_UOZ_AND_LEARN` | `KNOCK_CORR_UOZ_AND_LEARN` | exact-entry-label |
| `MOD00_FNB63A` | `0xB63A` | `KNOCK_CORR_UOZ` | `KNOCK_CORR_UOZ` | exact-entry-label |
| `MOD00_FNB6F4` | `0xB6F4` | `DIAG_DD_NOISE_ERROR` | `DIAG_DD_NOISE_ERROR` | exact-entry-label |
| `MOD00_FNB765` | `0xB765` | `DIAG_DD` | `DIAG_DD` | exact-entry-label |
| `MOD00_FNB7D1` | `0xB7D1` | `code_B6AB` | `code_B6AB` | exact-generic-entry-label |
| `MOD00_FNB7ED` | `0xB7ED` | `code_B6C7` | `code_B6C7` | exact-generic-entry-label |
| `MOD00_FNB862` | `0xB862` | `code_B73C` | `code_B73C` | exact-generic-entry-label |
| `MOD00_FNB940` | `0xB940` | `CALC_SPEED_RPM_INDEX` | `CALC_SPEED_RPM_INDEX` | exact-entry-label |
| `MOD00_FNB987` | `0xB987` | `code_B967` | `code_B967` | exact-generic-entry-label |
| `MOD00_FNB993` | `0xB993` | `CLR_VARS_IDLE_to_OPER` | `CLR_VARS_IDLE_to_OPER` | exact-entry-label |
| `MOD00_FNB9A7` | `0xB9A7` | `ICMP0_ICMP7_0` | `ICMP0_ICMP7_0` | exact-entry-label |
| `MOD00_FNBFD6` | `0xBFD6` | `INIT_S0` | `INIT_S0` | exact-entry-label |
| `MOD00_FNBFFA` | `0xBFFA` | `INIT_RSV_BUF` | `INIT_RSV_BUF` | exact-entry-label |
| `MOD00_FNC008` | `0xC008` | `INIT_TRT_BUF` | `INIT_TRT_BUF` | exact-entry-label |
| `MOD00_FNC019` | `0xC019` | `START_RPL` | `START_RPL` | exact-entry-label |
| `MOD00_FNC045` | `0xC045` | `SET_RPL_ROM` | `SET_RPL_ROM` | exact-entry-label |
| `MOD00_FNC049` | `0xC049` | `SET_RPL_ROM_` | `SET_RPL_ROM_ / code_C274` | semantic-entry-label-with-aliases |
| `MOD00_FNC05C` | `0xC05C` | `COPY_XRAM` | `COPY_XRAM` | exact-entry-label |
| `MOD00_FNC069` | `0xC069` | `SET_RPL_ROM_R2` | `SET_RPL_ROM_R2` | exact-entry-label |
| `MOD00_FNC07E` | `0xC07E` | `SET_RPL_RAM_PTR` | `SET_RPL_RAM_PTR` | exact-entry-label |
| `MOD00_FNC097` | `0xC097` | `SET_RPL_XRAM_W_PTR` | `SET_RPL_XRAM_W_PTR` | exact-entry-label |
| `MOD00_FNC0C2` | `0xC0C2` | `SET_RPL_XRAM_PTR` | `SET_RPL_XRAM_PTR` | exact-entry-label |
| `MOD00_FNC0E6` | `0xC0E6` | `DELAY` | `DELAY / code_C50D` | semantic-entry-label-with-aliases |
| `MOD00_FNC0EF` | `0xC0EF` | `FIND_ERROR` | `FIND_ERROR` | exact-entry-label |
| `MOD00_FNC100` | `0xC100` | `GET_ERROR_CODE` | `GET_ERROR_CODE` | exact-entry-label |
| `MOD00_FNC156` | `0xC156` | `CLR_ERROR_STATUS` | `CLR_ERROR_STATUS` | exact-entry-label |
| `MOD00_FNCB05` | `0xCB05` | `RI0_TI0_0` | `RI0_TI0_0` | exact-entry-label |
| `MOD00_FNCBBC` | `0xCBBC` | `CHK_MSG` | `CHK_MSG` | exact-entry-label |
| `MOD00_FNCBFE` | `0xCBFE` | `PROC_MSG` | `PROC_MSG` | exact-entry-label |
| `MOD00_FNCC26` | `0xCC26` | `PROC_MSG_ERR` | `PROC_MSG_ERR` | exact-entry-label |
| `MOD00_FNCC75` | `0xCC75` | `CLR_MSG` | `CLR_MSG` | exact-entry-label |
| `MOD00_FNCC84` | `0xCC84` | `FMT_RPL` | `FMT_RPL` | exact-entry-label |
| `MOD00_FNCD10` | `0xCD10` | `code_D697` | `code_D697` | exact-generic-entry-label |
| `MOD00_FNCD27` | `0xCD27` | `code_D6AE` | `code_D6AE` | exact-generic-entry-label |
| `MOD00_FNCD4B` | `0xCD4B` | `code_D6D2` | `code_D6D2` | exact-generic-entry-label |
| `MOD00_FNCDA1` | `0xCDA1` | `code_D728` | `code_D728` | exact-generic-entry-label |
| `MOD00_FNCDC9` | `0xCDC9` | `code_D750` | `code_D750` | exact-generic-entry-label |
| `MOD00_FNCDE8` | `0xCDE8` | `code_D76F` | `code_D76F` | exact-generic-entry-label |
| `MOD00_FNCE33` | `0xCE33` | `code_D7BA` | `code_D7BA` | exact-generic-entry-label |
| `MOD00_FNCE75` | `0xCE75` | `FMT_RPL_REI` | `FMT_RPL_REI` | exact-entry-label |
| `MOD00_FNCE8C` | `0xCE8C` | `FMT_RPL_RDBLI` | `FMT_RPL_RDBLI` | exact-entry-label |
| `MOD00_FNCEFB` | `0xCEFB` | `FMT_RPL_IOCBLI` | `FMT_RPL_IOCBLI` | exact-entry-label |
| `MOD00_FNCFC4` | `0xCFC4` | `FMT_RPL_WDBLI` | `FMT_RPL_WDBLI` | exact-entry-label |
| `MOD00_FNCFEF` | `0xCFEF` | `code_D9BA` | `code_D9BA` | exact-generic-entry-label |
| `MOD00_FND01D` | `0xD01D` | `code_D9E8` | `code_D9E8` | exact-generic-entry-label |
| `MOD00_FND04E` | `0xD04E` | `code_DA23` | `code_DA23` | exact-generic-entry-label |
| `MOD00_FND0FF` | `0xD0FF` | `code_DAD4` | `code_DAD4` | exact-generic-entry-label |
| `MOD00_FND11A` | `0xD11A` | `FMT_RPL_REI_` | `FMT_RPL_REI_` | exact-entry-label |
| `MOD00_FND1E1` | `0xD1E1` | `SEND_RPL` | `SEND_RPL` | exact-entry-label |
| `MOD00_FND1FB` | `0xD1FB` | `CALC_TRT_BUF_CS` | `CALC_TRT_BUF_CS` | exact-entry-label |
| `MOD00_FND20C` | `0xD20C` | `code_DBE3` | `code_DBE3` | exact-generic-entry-label |
| `MOD00_FND251` | `0xD251` | `code_DC28` | `code_DC28` | exact-generic-entry-label |
| `MOD00_FND28B` | `0xD28B` | `FMT_RPL_RLI_ASS` | `FMT_RPL_RLI_ASS` | exact-entry-label |
| `MOD00_FND2D6` | `0xD2D6` | `FMT_RPL_RLI_EOL` | `FMT_RPL_RLI_EOL` | exact-entry-label |
| `MOD00_FND321` | `0xD321` | `code_DCF8` | `code_DCF8` | exact-generic-entry-label |
| `MOD00_FND365` | `0xD365` | `code_DD3C` | `code_DD3C` | exact-generic-entry-label |
| `MOD00_FND3A2` | `0xD3A2` | `FMT_RPL_RLI_BSN` | `FMT_RPL_RLI_BSN` | exact-entry-label |
| `MOD00_FND3CD` | `0xD3CD` | `FMT_RPL_RLI_ESN` | `FMT_RPL_RLI_ESN` | exact-entry-label |
| `MOD00_FND3F8` | `0xD3F8` | `FMT_RPL_RLI_MD` | `FMT_RPL_RLI_MD` | exact-entry-label |
| `MOD00_FND423` | `0xD423` | `FMT_RPL_REI_VIN` | `FMT_RPL_REI_VIN` | exact-entry-label |
| `MOD00_FND44E` | `0xD44E` | `FMT_RPL_REI_RSC` | `FMT_RPL_REI_RSC` | exact-entry-label |
| `MOD00_FND49E` | `0xD49E` | `code_DFAC` | `code_DFAC` | exact-generic-entry-label |
| `MOD00_FND5C6` | `0xD5C6` | `code_E0D4` | `code_E0D4` | exact-generic-entry-label |
| `MOD00_FND61E` | `0xD61E` | `code_E12C` | `code_E12C` | exact-generic-entry-label |
| `MOD00_FND676` | `0xD676` | `code_E184` | `code_E184` | exact-generic-entry-label |
| `MOD00_FND6B9` | `0xD6B9` | `code_E1C7` | `code_E1C7` | exact-generic-entry-label |
| `MOD00_FND6FC` | `0xD6FC` | `code_E20A` | `code_E20A` | exact-generic-entry-label |
| `MOD00_FND73B` | `0xD73B` | `code_E249` | `code_E249` | exact-generic-entry-label |
| `MOD00_FND77E` | `0xD77E` | `code_E28C` | `code_E28C` | exact-generic-entry-label |
| `MOD00_FND7C5` | `0xD7C5` | `code_E2D3` | `code_E2D3` | exact-generic-entry-label |
| `MOD00_FND7F8` | `0xD7F8` | `code_E306` | `code_E306` | exact-generic-entry-label |
| `MOD00_FND82D` | `0xD82D` | `code_E33B` | `code_E33B` | exact-generic-entry-label |
| `MOD00_FND881` | `0xD881` | `code_E38F` | `code_E38F` | exact-generic-entry-label |
| `MOD00_FND8C9` | `0xD8C9` | `code_E3DC` | `code_E3DC` | exact-generic-entry-label |
| `MOD00_FND8E0` | `0xD8E0` | `code_E3F3` | `code_E3F3` | exact-generic-entry-label |
| `MOD00_FND967` | `0xD967` | `FMT_RPL_WMBA` | `FMT_RPL_WMBA` | exact-entry-label |
| `MOD00_FND9FE` | `0xD9FE` | `COPY_DALLAS_HASH_RAM` | `COPY_DALLAS_HASH_RAM` | exact-entry-label |
| `MOD00_FNDA2D` | `0xDA2D` | `code_E535` | `code_E535` | exact-generic-entry-label |
| `MOD00_FNDA50` | `0xDA50` | `FMT_RPL_RDBLI_NEW_PARAM` | `FMT_RPL_RDBLI_NEW_PARAM` | exact-entry-label |
| `MOD00_FNDADE` | `0xDADE` | `PROC_MSG_IOLI_NEW_CODES` | `PROC_MSG_IOLI_NEW_CODES` | exact-entry-label |
| `MOD00_FNDB5F` | `0xDB5F` | `SwithToRAM` | `SwithToRAM` | exact-entry-label |
| `MOD00_FNDB94` | `0xDB94` | `code_E688` | `code_E688` | exact-generic-entry-label |
| `MOD00_FNDBC1` | `0xDBC1` | `code_E6B5` | `code_E6B5` | exact-generic-entry-label |
| `MOD00_FNDBEE` | `0xDBEE` | `code_E6E2` | `code_E6E2` | exact-generic-entry-label |
| `MOD00_FNDC20` | `0xDC20` | `code_E714` | `code_E714` | exact-generic-entry-label |
| `MOD00_FNDC52` | `0xDC52` | `code_E741` | `code_E741` | exact-generic-entry-label |
| `MOD00_FNDC7F` | `0xDC7F` | `code_E76E` | `code_E76E` | exact-generic-entry-label |
| `MOD00_FNDCAC` | `0xDCAC` | `code_E79B` | `code_E79B` | exact-generic-entry-label |
| `MOD00_FNDCD7` | `0xDCD7` | `code_E7C6` | `code_E7C6` | exact-generic-entry-label |
| `MOD00_FNDCF9` | `0xDCF9` | `TestDS2401` | `TestDS2401` | exact-entry-label |
| `MOD00_FNDD48` | `0xDD48` | `SendDS2401Cmd` | `SendDS2401Cmd` | exact-entry-label |
| `MOD00_FNDD7B` | `0xDD7B` | `ReadByteDS2401` | `ReadByteDS2401` | exact-entry-label |
| `MOD00_FNDDC2` | `0xDDC2` | `ReadDS2401` | `ReadDS2401` | exact-entry-label |
| `MOD00_FNDDF4` | `0xDDF4` | `code_E8CF` | `code_E8CF` | exact-generic-entry-label |
| `MOD00_FNDE49` | `0xDE49` | `code_E924` | `code_E924` | exact-generic-entry-label |
| `MOD00_FNDE58` | `0xDE58` | `CALC_ALF` | `CALC_ALF` | exact-entry-label |
| `MOD00_FNDE9E` | `0xDE9E` | `code_E954` | `code_E954` | exact-generic-entry-label |
| `MOD00_FNDEFC` | `0xDEFC` | `code_E984` | `code_E984` | exact-generic-entry-label |
| `MOD00_FNDF24` | `0xDF24` | `RESET_0` | `RESET_0` | exact-entry-label |
| `MOD00_FNDFBD` | `0xDFBD` | `code_EA81` | `code_EA81` | exact-generic-entry-label |
| `MOD00_FNDFC9` | `0xDFC9` | `CE_LAMP_FUNC` | `CE_LAMP_FUNC` | exact-entry-label |
| `MOD00_FNE02F` | `0xE02F` | `CALC_TABLE_GBC` | `CALC_TABLE_GBC` | exact-entry-label |
| `MOD00_FNE156` | `0xE156` | `CALC_DAD_ENGINE_STOP` | `CALC_DAD_ENGINE_STOP` | exact-entry-label |
| `MOD00_FNE164` | `0xE164` | `CALC_DAD_VALUE` | `CALC_DAD_VALUE` | exact-entry-label |
| `MOD00_FNE290` | `0xE290` | `code_ED6D` | `code_ED6D` | exact-generic-entry-label |
| `MOD00_FNE2A5` | `0xE2A5` | `CALC_DAD_GBC` | `CALC_DAD_GBC` | exact-entry-label |
| `MOD00_FNE49B` | `0xE49B` | `CALC_DAD_ADD_FIELD` | `CALC_DAD_ADD_FIELD` | exact-entry-label |
| `MOD00_FNE57B` | `0xE57B` | `DIAG_DAD` | `DIAG_DAD` | exact-entry-label |
| `MOD00_FNE5B9` | `0xE5B9` | `BOOST_CONTROL` | `BOOST_CONTROL` | exact-entry-label |
| `MOD00_FNE727` | `0xE727` | `PROC_MSG_IOLI_SRMCM` | `PROC_MSG_IOLI_SRMCM` | exact-entry-label |
| `MOD00_FNE72E` | `0xE72E` | `GET_2D_RAM_INTERPOLATION` | `GET_2D_RAM_INTERPOLATION` | exact-entry-label |
| `MOD00_FNE74A` | `0xE74A` | `GET_2D_RAM_VALUE` | `GET_2D_RAM_VALUE` | exact-entry-label |
| `MOD00_FNE778` | `0xE778` | `CALC_DUOZ_REGXX` | `CALC_DUOZ_REGXX` | exact-entry-label |
| `MOD00_FNE7C5` | `0xE7C5` | `FLAGS_INIT` | `FLAGS_INIT` | exact-entry-label |
| `MOD00_FNE80F` | `0xE80F` | `SET_START_FW_VARIANT` | `SET_START_FW_VARIANT` | exact-entry-label |
| `MOD00_FNE815` | `0xE815` | `SET_FW_VARIANT` | `SET_FW_VARIANT` | exact-entry-label |
| `MOD00_FNE853` | `0xE853` | `PROC_MSG_IOLI_HSP` | `PROC_MSG_IOLI_HSP` | exact-entry-label |

## Table resources: ID -> address -> exact `.j7` name

| Resource | Module | Address/description | Resolution / `.j7` label |
|---|---|---|---|
| `MOD13_TBL01` | calibration-formats | CTM file header | Documented role (not a `.j7` label): 22 байта; signature + major/minor + opaque reserved bytes |
| `MOD13_TBL02` | calibration-formats | Record framing | Documented role (not a `.j7` label): CP1251 fixed name, level, type, uint16 LE payload length; 69-byte frame prefix |
| `MOD13_TBL03` | calibration-formats | Scalar record | Documented role (not a `.j7` label): comparison ID, address descriptor, prefix, unit, limits, storage, precision, conversion, profile tail |
| `MOD13_TBL04` | calibration-formats | 1D curve record | Documented role (not a `.j7` label): scalar fields plus X-axis unit/source/count/start/end and opaque fields |
| `MOD13_TBL05` | calibration-formats | 2D surface record | Documented role (not a `.j7` label): two axis descriptors/counts/ranges and profile/mode bytes |
| `MOD13_TBL06` | calibration-formats | Flags record | Documented role (not a `.j7` label): eight address/name slots and 64 flag-bit labels |
| `MOD13_TBL07` | calibration-formats | Identification record | Documented role (not a `.j7` label): label, eight address/length/name slots |
| `MOD13_TBL08` | calibration-formats | Conversion block | Documented role (not a `.j7` label): 5×binary64 + 8-byte extension = 48 bytes |
| `MOD13_TBL09` | calibration-formats | Ordinary address transform | Documented role (not a `.j7` label): XOR `0x28A6FBB8`; all map addresses vs first flags/ident address only |
| `MOD13_TBL10` | calibration-formats | Comparison identity | Documented role (not a `.j7` label): uint32; zero/`0xFFFFFFFF` are unset in the inspected UI; source has manual tick-seeded pseudo-random fill, but no stable/unique format contract is established |
| `MOD13_TBL11` | calibration-formats | Byte storage values | Documented role (not a `.j7` label): code 0 unsigned byte, code 1 signed byte; other codes unresolved for cell layout |
| `MOD13_TBL12` | calibration-formats | A2L image binding | Documented role (not a `.j7` label): BIN size/SHA, address base, dimensions, data encoding, axes and conversions |
| `MOD04_TBL01` | crank-sync | CODE[0x605D] | Коррекция задержки УОЗ при 10240 об/мин (0x605D) |
| `MOD04_TBL02` | crank-sync | CODE[0x606F] | Время задержки синхронизации (0x606F) |
| `MOD06_TBL01` | injection-ignition | CODE[0x5F24..0x5F25] | Статическая производительность форсунки (расширенная) (0x5F24); Статическая производительность форсунки (расширенная) (0x5F25) |
| `MOD06_TBL02` | injection-ignition | CODE[0x5FA8..0x5FA9] | Минимальное время впрыска (0x5FA8); Минимальное время впрыска (0x5FA9) |
| `MOD06_TBL03` | injection-ignition | CODE[0xA071..0xA170] | Расчетное разряжение в ресивере (0xA071); Расчетное разряжение в ресивере (0xA170) |
| `MOD06_TBL04` | injection-ignition | CODE[0xA051..0xA070] | Коэффициент коррекции времени впрыска (0xA051); Коэффициент коррекции времени впрыска (0xA070) |
| `MOD06_TBL05` | injection-ignition | CODE[0x60D9] | Добавка при работе в попарно-паралельном режиме (0x60D9) |
| `MOD06_TBL06` | injection-ignition | CODE[0xA558..0xA55F] | Documented role (not a `.j7` label): 8 bytes; Four-channel route masks, mode bit substituted at index bit 2 |
| `MOD06_TBL07` | injection-ignition | CODE[0x7CD7] | Добавка топлива на первых 4 тактах (0x7CD7) |
| `MOD06_TBL08` | injection-ignition | CODE[0x8E2A] | Начальная коррекция времени впрыска ХХ (0x8E2A) |
| `MOD06_TBL09` | injection-ignition | CODE[0x6AC8] | УОЗ от давления (0x6AC8) |
| `MOD06_TBL10` | injection-ignition | CODE[0x6DC8] | УОЗ от дросселя (0x6DC8) |
| `MOD06_TBL11` | injection-ignition | CODE[0x7877] | УОЗ при аварии ДПДЗ или ДМРВ (0x7877) |
| `MOD06_TBL12` | injection-ignition | CODE[0x8B00] | Время накопления (0x8B00) |
| `MOD06_TBL13` | injection-ignition | CODE[0x9194] | Время накопления для попарно-параллельного режима (0x9194) |
| `MOD06_TBL14` | injection-ignition | CODE[0x71A0] | УОЗ на пуске (0x71A0) |
| `MOD06_TBL15` | injection-ignition | CODE[0x6061] | Фаза впрыска на пуске (0x6061) |
| `MOD06_TBL16` | injection-ignition | CODE[0x605D] | Коррекция задержки УОЗ при 10240 об/мин (0x605D) |
| `MOD06_TBL17` | injection-ignition | CODE[0x5ED0..0x5EDB] | Documented role (not a `.j7` label): 12-byte Timer-2 angle-to-tick coefficient table (source data-area comment); event lookup indices delta=(r-F801) mod 12 and r, both 0..11; Both lookup results are stored in the raw event record; physical timebase and final cylinder/coil attribution remain separate from this digital table contract |
| `MOD05_TBL01` | load-fuel | CODE 0x75EF..0x76EE; RAM overlay XDATA 0xFE00..0xFEFF | БЦН по дросселю (0x75EF); БЦН по дросселю (0x76EE) |
| `MOD05_TBL02` | load-fuel | CODE 0x76EF..0x77EE | Аддитивная коррекция ЦН по шагам РХХ (без ДМРВ) (0x76EF); Аддитивная коррекция ЦН по шагам РХХ (без ДМРВ) (0x77EE) |
| `MOD05_TBL03` | load-fuel | CODE 0x99A7..0x9AA6 | БЦН по давлению (0x99A7); БЦН по давлению (0x9AA6) |
| `MOD05_TBL04` | load-fuel | CODE 0x7CF7..0x7EF6 | Поправка ЦН по дросселю (0x7CF7); Поправка ЦН 32х16 по дросселю (0x7CF7); Поправка ЦН 32х16 по дросселю (0x7EF6) |
| `MOD05_TBL05` | load-fuel | CODE 0x9294..0x9693 | Поправка ЦН по давлению (0x9294); Поправка ЦН 32х32 по давлению (0x9294); Поправка ЦН 32х32 по давлению (0x9693) |
| `MOD05_TBL06` | load-fuel | CODE 0x7208..0x7307 | Таблица квантования ДПДЗ (0x7208); Цикловое наполнение при аварии ДМРВ (0x7307) |
| `MOD05_TBL07` | load-fuel | CODE 0x6064..0x6066 | Минимум для квантования GBC (0x6064); Шаг квантования GBC (0x6066) |
| `MOD05_TBL08` | load-fuel | CODE from 0x63AC | Мультипликативная коррекция БЦН по ТОЖ (0x63AC) |
| `MOD05_TBL09` | load-fuel | CODE 0x6613..0x6712 | Коэффициент выбора Тз по дросселю (0x6613); Коэффициент выбора Тз по дросселю (0x6712) |
| `MOD05_TBL10` | load-fuel | CODE 0x9AA7..0x9BA6 | Коэффициент выбора Тз по давлению (0x9AA7); Коэффициент выбора Тз по давлению (0x9BA6) |
| `MOD05_TBL11` | load-fuel | CODE 0x8508..0x8530 | Экстраполирующий коэффициент пересчета давления (0x8508); Мультипликативный коэфф. коррекции GBC по температуре воздуха (0x8508); Динамическая коррекция GTC по оборотам и ТОЖ 1 (0x8530) |
| `MOD05_TBL12` | load-fuel | CODE candidate span 0xA560..0xA57F | Коэффициент топлива по оборотам (0xA560); Коэффициент топлива по оборотам (0xA57F) |
| `MOD05_TBL13` | load-fuel | CODE 0xA580..0xA59F | Коэффициент топлива по давлению (0xA580); Коэффициент топлива по давлению (0xA59F) |
| `MOD05_TBL14` | load-fuel | CODE 0xA1B1..0xA2B0 | Имитатор давления при отказе ДАД (0xA1B1); Имитатор давления при отказе ДАД (0xA2B0) |
| `MOD05_TBL16` | load-fuel | CODE 0x866F..0x8695 | Коррекция ЦН по ТОЖ (0x866F); Коррекция ЦН по ТОЖ (0x8695) |
| `MOD05_TBL17` | load-fuel | CODE 0x8C27..0x8C4D | Коррекция ЦН по Тзаряда (0x8C27); Коррекция ЦН по Тзаряда (0x8C4D) |
| `MOD05_TBL18` | load-fuel | CODE 0x9074..0x9093 | Коэффициент уменьшения GTC 1 при выходе из ХХ (0x9074); Коэффициент уменьшения GTC 1 при выходе из ХХ (0x9093) |
| `MOD09_TBL01` | mixture-adaptation | CODE[0x63D3 + runtime_index] | Зона контроля детонации (0x63D3); Зона регулирования (0x63D3); Зона срабатывания по оборотам/дросселю (0x63D3); Зона срабатывания по оборотам/давлению (0x63D3) |
| `MOD09_TBL02` | mixture-adaptation | CODE[0x60A6] | Допуск на стационарность для обучения (0x60A6) |
| `MOD09_TBL03` | mixture-adaptation | CODE[0x60A7] | Градиент таблицы обучения (0x60A7) |
| `MOD09_TBL04` | mixture-adaptation | CODE[0x60A8] | Цикловая задержка при регулировании (0x60A8) |
| `MOD09_TBL05` | mixture-adaptation | CODE[0x5FEF], CODE[0x5FF0] | Задержка при первом центрировании (0x5FEF); Задержка при последующем центрировании (0x5FF0) |
| `MOD09_TBL06` | mixture-adaptation | CODE[0x87BD + temperature_index] | Шаг изменения КР при центрировании (0x87BD) |
| `MOD09_TBL07` | mixture-adaptation | CODE[0x8696 + runtime_index] | Шаг изменения КР при переходе (0x8696) |
| `MOD09_TBL08` | mixture-adaptation | CODE[0x890B], CODE[0x880B] | Задержка регулирования Rich-Lean (0x890B); Задержка регулирования Lean-Rich (0x880B) |
| `MOD09_TBL09` | mixture-adaptation | CODE[0x5F96] | Температура разрешения обучения (0x5F96) |
| `MOD09_TBL10` | mixture-adaptation | CODE[0x5FA5] | Порог температуры для отключения регулирования (0x5FA5) |
| `MOD09_TBL11` | mixture-adaptation | CODE[0x5F6A] | Число стабильных циклов для обучения (0x5F6A) |
| `MOD09_TBL12` | mixture-adaptation | CODE[0x5F97], CODE[0x5F98] | Задержка по дополнительному топливу (0x5F97); Задержка после отсечки (0x5F98) |
| `MOD09_TBL13` | mixture-adaptation | CODE[0x5F9A] | Порог нечувствительности (0x5F9A) |
| `MOD09_TBL14` | mixture-adaptation | CODE[0x5F9B] | Число опросов ШДК (0x5F9B) |
| `MOD09_TBL15` | mixture-adaptation | CODE[0x60A9], CODE[0x60AB] | Цикловая задержка (0x60A9); Цикловая задержка на ХХ (0x60AB) |
| `MOD09_TBL16` | mixture-adaptation | CODE[0x62AC..0x63AB] | Тарировка ШДК (0x62AC); Тарировка ШДК (0x63AB) |
| `MOD09_TBL17` | mixture-adaptation | CODE[0x7208..] | Таблица квантования ДПДЗ (0x7208) |
| `MOD09_TBL18` | mixture-adaptation | CODE[0x607D] | Начальная температура прогретого двигателя (0x607D) |
| `MOD09_TBL19` | mixture-adaptation | CODE[0x6A53] | Базовый состав смеси (0x6A53) |
| `MOD09_TBL20` | mixture-adaptation | CODE[0x6A7A] | Коррекция базового состава смеси (0x6A7A) |
| `MOD09_TBL21` | mixture-adaptation | CODE[0x782F] | Ограничение состава смеси по температуре (0x782F) |
| `MOD09_TBL22` | mixture-adaptation | CODE[0x60D2] | Поправка ALF (обогащение при пуске) (0x60D2) |
| `MOD11_TBL01` | output-drivers | retired | RETIRED — excluded from active calibration resources |
| `MOD11_TBL02` | output-drivers | CODE[0x5EF9..0x5EFB] | Функции доп. выводов (0x5EF9); Функции доп. выводов (0x5EFB) |
| `MOD11_TBL03` | output-drivers | CODE[0x6090..0x6092] | Режим управления (0x6090); Температура выключения (0x6092) |
| `MOD11_TBL04` | output-drivers | CODE[0x5F0A..0x5F15] | Порог включения лампы (0x5F0A); Порог выключения лампы (0x5F15) |
| `MOD11_TBL05` | output-drivers | CODE[0x63D3..0x64D2] | Зона контроля детонации (0x63D3); Зона регулирования (0x63D3); Зона срабатывания по оборотам/дросселю (0x63D3); Зона срабатывания по оборотам/давлению (0x63D3); Зона контроля детонации (0x64D2) |
| `MOD11_TBL06` | output-drivers | CODE[0x5F00] | Флаги комплектации (0x5F00) |
| `MOD11_TBL07` | output-drivers | CODE[0x5F03] | Флаги комплектации (0x5F03) |
| `MOD11_TBL08` | output-drivers | XDATA[0xF952] | Documented role (not a `.j7` label): selected RPM threshold row, bounded to six entries; natural writer/cadence open |
| `MOD11_TBL09` | output-drivers | CODE[0x6104..0x6124] | Тарировка ДТОЖ (0x6104) |
| `MOD11_TBL10` | output-drivers | CODE[0x5FB5..0x5FB6] | Documented role (not a `.j7` label): strict threshold checks in one conversion path; not proven heater/error calibration |
| `MOD11_TBL11` | output-drivers | retired | RETIRED — excluded from active calibration resources |
| `MOD11_TBL12` | output-drivers | CODE[0x7F8E..0x7F9D] | Время паузы нагревателя (0x7F8E); Время паузы нагревателя (0x7F9D) |
| `MOD11_TBL13` | output-drivers | CODE[0x5F87], 0x5F89, 0x5F8A, 0x5F93 | Температура ОГ для отключения нагревателя (0x5F87); Напряжение отключения нагрузок при отказе РР (0x5F89); Температура ОЖ для разрешения отключения нагревателя (0x5F8A); Время включения нагревателя (0x5F93) |
| `MOD11_TBL14` | output-drivers | CODE[0x5F99], 0x5FB8, 0x5FB9 | Период диагностики нагревателя ДК (0x5F99); Период диагностики реле бензонасоса (0x5FB8); Период диагн. реле вентилятора охлаждения (0x5FB9) |
| `MOD10_TBL01` | protections | CODE[0x5F00] | Флаги комплектации (0x5F00) |
| `MOD10_TBL02` | protections | CODE[0x5F9C], CODE[0x5F9D], CODE[0x5F9E], CODE[0x5F9F] | Начальный номер точки настройки фильтра (0x5F9C) |
| `MOD10_TBL03` | protections | CODE[0x77EF + direct[0x58]] | Минимальный общий уровень шума для диагн. (0x77EF) |
| `MOD10_TBL04` | protections | CODE[0x60B4] | Ограничение смещения УОЗ при ошибках уровня шума (0x60B4) |
| `MOD10_TBL05` | protections | CODE[0x71E8 + RPM_index] | Максимальное смещение УОЗ при детонации (0x71E8) |
| `MOD10_TBL06` | protections | CODE[0x5F70] and noise calibration set | Температура включения контроля детонации (0x5F70) |
| `MOD10_TBL07` | protections | CODE[0x605C] | Обороты блокировки впрыска (0x605C) |
| `MOD10_TBL08` | protections | CODE[0x5F8C] | Давление блокировки впрыска (0x5F8C) |
| `MOD10_TBL09` | protections | CODE[0x6075] | Скорость входа в режим Launch, км/ч (0x6075) |
| `MOD10_TBL10` | protections | CODE[0x7AA7..0x7AAC] / page 0xFE00 | Обороты блокировки впрыска в режим Launch (0x7AA7); Обороты блокировки впрыска в режим Launch (0x7AAC) |
| `MOD10_TBL11` | protections | CODE[0x5FD2], [0x5FD3] | Documented role (not a `.j7` label): detector RPM window; misfire-001; Engine profile and equality vectors |
| `MOD10_TBL12` | protections | CODE[0x5FD5], [0x5FD6] | Documented role (not a `.j7` label): RPM/load stability limits; misfire-001; Input scales and equality vectors |
| `MOD10_TBL13` | protections | CODE[0x9BA7 + RPM_index] | Documented role (not a `.j7` label): normalizing divisor/threshold input; misfire-001; Complete fixed-point scale |
| `MOD10_TBL14` | protections | CODE[0x5FD7], [0x5FDB] | Documented role (not a `.j7` label): misfire-001; Counter cadence and strict boundary |
| `MOD10_TBL15` | protections | CODE[0x5F94], [0x5F95] | Documented role (not a `.j7` label): coolant sample predicates; misfire-001; Physical coolant scale |
| `MOD10_TBL16` | protections | CODE[0x5FFC] | Documented role (not a `.j7` label): load sample predicate; misfire-001; Physical filling scale |
| `MOD10_TBL17` | protections | CODE[0x9BC7] | Коррекция порога детонации (0x9BC7); Коррекция коэффициента пересчета (0x9BC7) |
| `MOD10_TBL18` | protections | CODE[0x5FDC..0x5FDD] | Documented role (not a `.j7` label): global irregularity threshold; misfire-001; Strict/inclusive comparison vectors |
| `MOD10_TBL19` | protections | CODE[0x5FDE..0x5FDF] | Documented role (not a `.j7` label): channel irregularity threshold; misfire-001; Strict/inclusive comparison vectors |
| `MOD10_TBL20` | protections | CODE[0x5F16] | Отскок УОЗ в режиме Launch (0x5F16) |
| `MOD10_TBL21` | protections | CODE[0x5FB2] | Маска ошибок (0x5FB2) |
| `MOD10_TBL22` | protections | CODE[0xCA87 + slot] | Documented role (not a `.j7` label): generic indexed event status transform; misfire-002; Slot semantics and detector ownership |
| `MOD10_TBL23` | protections | CODE[0x5EE0..0x5EE7] | Documented role (not a `.j7` label): eight one-bit event-mask values `01,02,04,08,10,20,40,80; protect-001; Valid selector range and physical lane mapping remain unqualified |
| `MOD12_TBL01` | ram-calibration | CODE 0x75EF..0x76EE, 16×16×1 | БЦН по дросселю (0x75EF); БЦН по дросселю (0x76EE) |
| `MOD12_TBL02` | ram-calibration | CODE 0x99A7..0x9AA6, 16×16×1 | БЦН по давлению (0x99A7); БЦН по давлению (0x9AA6) |
| `MOD12_TBL03` | ram-calibration | CODE 0x7CF7, 16×16×1; расширенная геометрия 32×16 | Поправка ЦН по дросселю (0x7CF7); Поправка ЦН 32х16 по дросселю (0x7CF7) |
| `MOD12_TBL04` | ram-calibration | CODE 0x9294, 16×16×1; расширенная геометрия 32×32 | Поправка ЦН по давлению (0x9294); Поправка ЦН 32х32 по давлению (0x9294) |
| `MOD12_TBL05` | ram-calibration | CODE 0x6DC8, 16×16×1 candidate | УОЗ от дросселя (0x6DC8) |
| `MOD12_TBL06` | ram-calibration | CODE 0x6AC8, 16×16×1 candidate | УОЗ от давления (0x6AC8) |
| `MOD12_TBL07` | ram-calibration | CODE 0x6953, 16×16×1 candidate | Состав смеси от оборотов и дросселя (0x6953) |
| `MOD12_TBL08` | ram-calibration | CODE 0x83BA, 16×16×1 candidate | Состав смеси от оборотов и давления (0x83BA) |
| `MOD12_TBL09` | ram-calibration | CODE 0x6F7D, 16×16×1 candidate | УОЗ на ХХ (0x6F7D) |
| `MOD12_TBL10` | ram-calibration | CODE 0x9E5C, 16×16×1 candidate | Желаемое положение РХХ (0x9E5C) |
| `MOD12_TBL11` | ram-calibration | CODE 0x87E4..0x880A, 39×1×1 | Состав смеси на ХХ (0x87E4); Состав смеси на ХХ (0x880A) |
| `MOD12_TBL12` | ram-calibration | CODE 0x780F..0x782E, 32×1×1 | УОЗ на ХХ при движении (0x780F); УОЗ на ХХ при движении (0x782E) |
| `MOD12_TBL13` | ram-calibration | CODE 0xA2D8..0xA2F7, 32×1×1 | Прямая характеристика РХХ (0xA2D8); Прямая характеристика РХХ (0xA2F7) |
| `MOD12_TBL14` | ram-calibration | CODE 0x700B..0x710A, 16×16×1 | Жесткость регулятора частоты вращения (0x700B); Жесткость регулятора частоты вращения (0x710A) |
| `MOD12_TBL15` | ram-calibration | CODE 0x6AA1, 39×1 candidate | Положение РХХ при пуске (0x6AA1) |
| `MOD12_TBL16` | ram-calibration | CODE 0x75A2..0x75C8, 39×1×1 | Коррекция по температуре ОЖ (0x75A2); Коррекция по температуре ОЖ (0x75C8) |
| `MOD12_TBL17` | ram-calibration | CODE 0x6F9D..0x6FC3, 39×1×1 | Коррекция УОЗ на ХХ (0x6F9D); Коррекция УОЗ на ХХ (0x6FC3) |
| `MOD12_TBL18` | ram-calibration | CODE 0x6EC8..0x6EEE, 39×1×1 | Коррекция УОЗ по температуре ОЖ (0x6EC8); Коррекция УОЗ по температуре ОЖ (0x6EEE) |
| `MOD12_TBL19` | ram-calibration | CODE 0x84BA..0x84E0, 39×1×1 | Коррекция УОЗ по температуре воздуха (0x84BA); Коррекция УОЗ по температуре воздуха (0x84E0) |
| `MOD12_TBL20` | ram-calibration | CODE 0x8E2A..0x8F29, 16×16×1 | Начальная коррекция времени впрыска ХХ (0x8E2A); Начальная коррекция времени впрыска ХХ (0x8F29) |
| `MOD08_TBL01` | start-idle | CODE[0x710B] — *Малая цикловая подача* | Малая цикловая подача (0x710B) |
| `MOD08_TBL02` | start-idle | CODE[0x7132] — *Коррекция по RPM* | Коррекция по RPM (0x7132) |
| `MOD08_TBL03` | start-idle | CODE[0x7208] — *Таблица квантования ДПДЗ* | Таблица квантования ДПДЗ (0x7208) |
| `MOD08_TBL04` | start-idle | CODE[0x7A77] — *Коррекция по дросселю* | Коррекция по дросселю (0x7A77) |
| `MOD08_TBL05` | start-idle | CODE[0x8C00] — *Коррекция по температуре ОЖ* | Коррекция по температуре ОЖ (0x8C00) |
| `MOD08_TBL06` | start-idle | CODE[0x8A99 + TWAT_RT] — *Обороты полного выхода из режима пуска* | Обороты полного выхода из режима пуска (0x8A99) |
| `MOD08_TBL07` | start-idle | CODE[0x8A59] — *Коррекция по времени прокрутки* | Коррекция по времени прокрутки (0x8A59) |
| `MOD08_TBL08` | start-idle | CODE[0x7179] — *Большая цикловая подача* | Большая цикловая подача (0x7179) |
| `MOD08_TBL09` | start-idle | CODE[0x6059] — *Пусковой период* | Пусковой период (0x6059) |
| `MOD08_TBL10` | start-idle | CODE[0x6058] — *Число тактов с большей подачей* | Число тактов с большей подачей (0x6058) |
| `MOD08_TBL11` | start-idle | CODE[0x605A] — *Обороты начала выхода из режима пуска* | Обороты начала выхода из режима пуска (0x605A) |
| `MOD08_TBL12` | start-idle | CODE[0x71A0] — *УОЗ на пуске* | УОЗ на пуске (0x71A0) |
| `MOD08_TBL13` | start-idle | CODE[0x6AA1] — *Положение РХХ при пуске* | Положение РХХ при пуске (0x6AA1) |
| `MOD08_TBL14` | start-idle | CODE[0x9E5C] — *Желаемое положение РХХ* | Желаемое положение РХХ (0x9E5C) |
| `MOD08_TBL15` | start-idle | CODE[0x75A2] — *Коррекция по температуре ОЖ* | Коррекция по температуре ОЖ (0x75A2) |
| `MOD08_TBL16` | start-idle | CODE[0x608F] — *Смещение оборотов ХХ после пуска* | Смещение оборотов ХХ после пуска (0x608F) |
| `MOD08_TBL17` | start-idle | CODE[0x6082] — *Максимальное положение РХХ* | Максимальное положение РХХ (0x6082) |
| `MOD08_TBL18` | start-idle | CODE[0x6084] — *Минимальный расход воздуха* / CODE[0x6085] — *Максимальный расход воздуха* | Минимальный расход воздуха (0x6084); Максимальный расход воздуха (0x6085) |
| `MOD08_TBL19` | start-idle | CODE[0x60F7] — *Температура холодного пуска для регулирования* | Температура холодного пуска для регулирования (0x60F7) |
| `MOD08_TBL20` | start-idle | CODE[0xA2D8] — *Прямая характеристика РХХ* | Прямая характеристика РХХ (0xA2D8) |
| `MOD08_TBL21` | start-idle | CODE[0x6137] — *Динамика разгона РХХ* | Динамика разгона РХХ (0x6137) |
| `MOD08_TBL22` | start-idle | CODE[0x60CC] — *Количество шагов разгона/остановки* | Количество шагов разгона/остановки (0x60CC) |
| `MOD08_TBL23` | start-idle | CODE[0x60CD] — *Направление движения РХХ* | Направление движения РХХ (0x60CD) |
| `MOD08_TBL24` | start-idle | CODE[0x0A2A + direct[0x4E]] | Documented role (not a `.j7` label): coolant-indexed byte threshold; Error scale and equality behavior |

## SPEC CODE addresses and dispositions

| CODE address | `.j7` label | Source-derived role / disposition |
|---:|---|---|
| `0x0A2A` |  | Coolant-indexed idle-control threshold lookup (MOD08_TBL24) |
| `0x5ED0` |  | Injection-event record lookup base; two data-indexed byte reads |
| `0x5EE0` |  | Cylinder-index bit-mask table |
| `0x5EF0` | Мин. напряжение АЦП ДАД для диагностики | Мин. напряжение АЦП ДАД для диагностики |
| `0x5EF1` | Макс. напряжение АЦП ДАД для диагностики | Макс. напряжение АЦП ДАД для диагностики |
| `0x5EF4` | Диапазон квантования давления | Диапазон квантования давления |
| `0x5EF5` | Функции | CE-lamp function-flag byte |
| `0x5EF6` | Дельта индикации отсечки лампой CE | Дельта индикации отсечки лампой CE |
| `0x5EF7` | Дельта гашения лампы CE | Дельта гашения лампы CE |
| `0x5EF8` | Температура перегретого двигателя | Температура перегретого двигателя |
| `0x5EF9` | Функции доп. выводов | Additional-output function configuration bytes |
| `0x5F00` | Флаги комплектации; bit 0: Моментный РХХ (пины 10 и 46) - требуется доработка ЭБУ; bit 1: Попарно-параллельный режим для катушек (2111); bit 2: ЭБУ Калина (реле вентилятора и БН); bit 3: Контроллер ШДК (пин 75); bit 4: ДАД подключен на пин 55 (P7.5) - требуется доработка ЭБУ; bit 5: Датчик ТОГ (пин 42) - требуется доработка ЭБУ; bit 7: Детектор детонации на HIP9011 | Флаги комплектации; bit 0: Моментный РХХ (пины 10 и 46) - требуется доработка ЭБУ; bit 1: Попарно-параллельный режим для катушек (2111); bit 2: ЭБУ Калина (реле вентилятора и БН); bit 3: Контроллер ШДК (пин 75); bit 4: ДАД подключен на пин 55 (P7.5) - требуется доработка ЭБУ; bit 5: Датчик ТОГ (пин 42) - требуется доработка ЭБУ; bit 7: Детектор детонации на HIP9011 |
| `0x5F01` | Флаги комплектации; bit 1: УОЗ и ALF по давлению (turbo); bit 2: Отскок УОЗ в режим Launch (turbo); bit 3: Широкополосное лямбда-регулирование; bit 4: Hе экстраполировать результат работы лямбда-регулятора; bit 5: Таблица самообучения по давлению; bit 6: Запрет адаптации положения РХХ по GB | Флаги комплектации; bit 1: УОЗ и ALF по давлению (turbo); bit 2: Отскок УОЗ в режим Launch (turbo); bit 3: Широкополосное лямбда-регулирование; bit 4: Hе экстраполировать результат работы лямбда-регулятора; bit 5: Таблица самообучения по давлению; bit 6: Запрет адаптации положения РХХ по GB |
| `0x5F02` | Флаги комплектации; bit 0: Работать без ДМРВ (ДАД или по дросселю); bit 1: Рассчитывать наполнение по таблице БЦН (дроссельный режим); bit 2: Барометрическая коррекция дроссельного режима; bit 3: Таблица поправки ЦН 32х16 по дросселю; bit 4: Таблица поправки ЦН 32х32 по давлению; bit 5: Таблица БЦН по давлению; bit 6: Таблица коэффициента выбора Тз по давлению | Флаги комплектации; bit 0: Работать без ДМРВ (ДАД или по дросселю); bit 1: Рассчитывать наполнение по таблице БЦН (дроссельный режим); bit 2: Барометрическая коррекция дроссельного режима; bit 3: Таблица поправки ЦН 32х16 по дросселю; bit 4: Таблица поправки ЦН 32х32 по давлению; bit 5: Таблица БЦН по давлению; bit 6: Таблица коэффициента выбора Тз по давлению |
| `0x5F03` | Флаги комплектации; bit 0: Контроллер ШДК подключен на пин 18 - требуется доработка ЭБУ; bit 1: Отключить БН; bit 2: Отключить форсунки; bit 5: Читать Dallas SN командой 33h (для DS2401 и эмуляторов); bit 6: Не читать Dallas SN (использовать привязку из прошивки) | Флаги комплектации; bit 0: Контроллер ШДК подключен на пин 18 - требуется доработка ЭБУ; bit 1: Отключить БН; bit 2: Отключить форсунки; bit 5: Читать Dallas SN командой 33h (для DS2401 и эмуляторов); bit 6: Не читать Dallas SN (использовать привязку из прошивки) |
| `0x5F07` | Коэффициент фильтра | Коэффициент фильтра |
| `0x5F08` | Коэффициент фильтра | Коэффициент фильтра |
| `0x5F09` | Коэффициент фильтра для ХХ | Коэффициент фильтра для ХХ |
| `0x5F24` | Статическая производительность форсунки (расширенная) | Статическая производительность форсунки (расширенная) |
| `0x5F25` | Статическая производительность форсунки (расширенная) (record starts at 0x5F24) | Статическая производительность форсунки (расширенная) (byte offset +0x1) |
| `0x5F30` | Период отправки сообщений | Период отправки сообщений |
| `0x5F55` | Мин. порог шума для переключения аттенюатора на увеличение | Мин. порог шума для переключения аттенюатора на увеличение |
| `0x5F56` | Макс. порог шума для переключения аттенюатора на уменьшение | Макс. порог шума для переключения аттенюатора на уменьшение |
| `0x5F59` | Начальное смещение оборотов при включении кондиционера | Начальное смещение оборотов при включении кондиционера |
| `0x5F5A` | Дополнительное смещение РХХ | Дополнительное смещение РХХ |
| `0x5F5B` | Температура включения дополнительного смещения РХХ | Температура включения дополнительного смещения РХХ |
| `0x5F5C` | Смещение РХХ при включении кондиционера | Смещение РХХ при включении кондиционера |
| `0x5F5D` | Граница включения по дросселю | Граница включения по дросселю |
| `0x5F5E` | Граница отключения по дросселю | Граница отключения по дросселю |
| `0x5F5F` | Задержка адаптации ХХ при вкл кондиционера | Задержка адаптации ХХ при вкл кондиционера |
| `0x5F60` | Задержка включения после пуска двигателя | Задержка включения после пуска двигателя |
| `0x5F61` | Задержка отключения кондиционера | Задержка отключения кондиционера |
| `0x5F62` | Максимальное положение РХХ для синхронизации | Максимальное положение РХХ для синхронизации |
| `0x5F63` | Число импульсов у ДСА | Число импульсов у ДСА |
| `0x5F64` | Порог детектора ошибки низкого уровня шума двигателя | Порог детектора ошибки низкого уровня шума двигателя |
| `0x5F65` | Порог детектора ошибки низкого уровня шума двигателя (record starts at 0x5F64) | Порог детектора ошибки низкого уровня шума двигателя (byte offset +0x1) |
| `0x5F66` | Порог сброса ошибки низкого уровня шума | Порог сброса ошибки низкого уровня шума |
| `0x5F67` | Порог сброса ошибки низкого уровня шума (record starts at 0x5F66) | Порог сброса ошибки низкого уровня шума (byte offset +0x1) |
| `0x5F69` | Ошибка запрещающая регулирование | Ошибка запрещающая регулирование |
| `0x5F6A` | Число стабильных циклов для обучения | Число стабильных циклов для обучения |
| `0x5F6B` | Коэффициент уменьшения GTCDR 1 при обогащении | Коэффициент уменьшения GTCDR 1 при обогащении |
| `0x5F6C` | Коэффициент уменьшения GTCDR 2 при обогащении | Коэффициент уменьшения GTCDR 2 при обогащении |
| `0x5F6E` | Коэффициент динамической коррекции UACC | Коэффициент динамической коррекции UACC |
| `0x5F70` | Температура включения контроля детонации | Температура включения контроля детонации |
| `0x5F73` | Экстраполирующий коэффициент пересчета GBC для обеднения | Экстраполирующий коэффициент пересчета GBC для обеднения |
| `0x5F74` | Зона нечувствительности по дросселю | Зона нечувствительности по дросселю |
| `0x5F75` | Коэффициент уменьшения GTCDL 1 при обеднении | Коэффициент уменьшения GTCDL 1 при обеднении |
| `0x5F76` | Коэффициент уменьшения GTCDL 2 при обеднении | Коэффициент уменьшения GTCDL 2 при обеднении |
| `0x5F77` | Температура ОГ запрета отключения топлива | Температура ОГ запрета отключения топлива |
| `0x5F78` | Порог детектора ошибки высокого уровня шума двигателя | Порог детектора ошибки высокого уровня шума двигателя |
| `0x5F79` | Порог детектора ошибки высокого уровня шума двигателя (record starts at 0x5F78) | Порог детектора ошибки высокого уровня шума двигателя (byte offset +0x1) |
| `0x5F7A` | Порог сброса ошибки высокого уровня шума | Порог сброса ошибки высокого уровня шума |
| `0x5F7C` | Коэффициент поцилиндрового фильтра шума двигателя | Коэффициент поцилиндрового фильтра шума двигателя |
| `0x5F84` | Коэффициент квантования МРВ на 32 | Коэффициент квантования МРВ на 32 |
| `0x5F85` | Ожидаемая температура ОГ в режиме отсечки топлива | Ожидаемая температура ОГ в режиме отсечки топлива |
| `0x5F86` | Ожидаемая температура ОГ в точке росы | Ожидаемая температура ОГ в точке росы |
| `0x5F87` | Температура ОГ для отключения нагревателя | Температура ОГ для отключения нагревателя |
| `0x5F89` | Напряжение отключения нагрузок при отказе РР | Напряжение отключения нагрузок при отказе РР |
| `0x5F8A` | Температура ОЖ для разрешения отключения нагревателя | Температура ОЖ для разрешения отключения нагревателя |
| `0x5F8C` | Давление блокировки впрыска | Давление блокировки впрыска |
| `0x5F8E` | Температура ОГ для защиты нейтрализатора | Температура ОГ для защиты нейтрализатора |
| `0x5F8F` | Коррекция состава смеси для защиты нейтрализатора | Коррекция состава смеси для защиты нейтрализатора |
| `0x5F93` | Время включения нагревателя | Время включения нагревателя |
| `0x5F96` | Температура разрешения обучения | Температура разрешения обучения |
| `0x5F97` | Задержка по дополнительному топливу | Задержка по дополнительному топливу |
| `0x5F98` | Задержка после отсечки | Задержка после отсечки |
| `0x5F99` | Период диагностики нагревателя ДК | Период диагностики нагревателя ДК |
| `0x5F9A` | Порог нечувствительности | Порог нечувствительности |
| `0x5F9B` | Число опросов ШДК | Число опросов ШДК |
| `0x5F9C` | Начальный номер точки настройки фильтра | Начальный номер точки настройки фильтра |
| `0x5F9D` |  | Initial filter-attenuator switching point |
| `0x5F9E` |  | Initial filter-integrator time constant |
| `0x5F9F` |  | Test/channel-select control byte |
| `0x5FA3` | Минимальное положение РХХ | Минимальное положение РХХ |
| `0x5FA5` | Порог температуры для отключения регулирования | Порог температуры для отключения регулирования |
| `0x5FA6` | Смещение напр. ДМРВ для диагностики ДПКВ | Смещение напр. ДМРВ для диагностики ДПКВ |
| `0x5FA7` | Период для диагностики ДПКВ | Период для диагностики ДПКВ |
| `0x5FAD` | Маска ошибок | Маска ошибок |
| `0x5FAF` | Период диагностики уровня борт. напряжения | Период диагностики уровня борт. напряжения |
| `0x5FB0` | Маска ошибок | Маска ошибок |
| `0x5FB1` | Маска ошибок | Маска ошибок |
| `0x5FB2` | Маска ошибок | Маска ошибок |
| `0x5FB3` |  | Diagnostic event-count threshold byte 1 |
| `0x5FB4` |  | Diagnostic event-count threshold byte 2 |
| `0x5FB5` |  | Coolant plausibility diagnostic threshold byte 1 |
| `0x5FB6` |  | Coolant plausibility diagnostic threshold byte 2 |
| `0x5FB7` | Период диагностики РХХ | Период диагностики РХХ |
| `0x5FB8` | Период диагностики реле бензонасоса | Период диагностики реле бензонасоса |
| `0x5FB9` | Период диагн. реле вентилятора охлаждения | Период диагн. реле вентилятора охлаждения |
| `0x5FBA` | Температура запрета включения кондиционера | Температура запрета включения кондиционера |
| `0x5FBB` | Температура принудительного отключения кондиционера | Температура принудительного отключения кондиционера |
| `0x5FDB` |  | Misfire stable-count release threshold |
| `0x5FE1` | Время до гашения лампы CE при вкл зажигания | Время до гашения лампы CE при вкл зажигания |
| `0x5FE2` | Минимальное положение РХХ при кондиционировании | Минимальное положение РХХ при кондиционировании |
| `0x5FE3` | Скорость возобновления кондиционирования | Скорость возобновления кондиционирования |
| `0x5FE4` | Максимальное время непрерывной работы кондиционера | Максимальное время непрерывной работы кондиционера |
| `0x5FE5` | Скорость принудительного отключения кондиционера | Скорость принудительного отключения кондиционера |
| `0x5FE7` | Напряжение переключения Lean-Rich 2 | Напряжение переключения Lean-Rich 2 |
| `0x5FE8` | Напряжение переключения Rich-Lean 2 | Напряжение переключения Rich-Lean 2 |
| `0x5FEE` | Порог напр. для запрета диагн. РХХ | Порог напр. для запрета диагн. РХХ |
| `0x5FF1` | Задержка отключения питания | Задержка отключения питания |
| `0x5FF2` | Период для диагностики ДПДЗ | Период для диагностики ДПДЗ |
| `0x5FF3` | Стационарность по оборотам | Стационарность по оборотам |
| `0x5FF4` | Максимальное запаздывание по Д.К.УОЗ на разгоне. | Максимальное запаздывание по Д.К.УОЗ на разгоне. |
| `0x5FF8` |  | Initial injection-phase state byte 1 |
| `0x5FF9` |  | Initial injection-phase state byte 2 |
| `0x5FFD` | Число циклов Д.К. УОЗ на разгоне. | Число циклов Д.К. УОЗ на разгоне. |
| `0x5FFE` | Число циклов Д.К. УОЗ на торможении. | Число циклов Д.К. УОЗ на торможении. |
| `0x6050` | Скорость автомобиля для запрета отключения топлива | Скорость автомобиля для запрета отключения топлива |
| `0x6051` | Флаги комплектации; bit 0: Датчик концентрации кислорода; bit 1: Адсорбер; bit 2: Соленоид наддува; bit 3: Датчик детонации; bit 4: Датчик температуры воздуха; bit 5: Датчик фаз; bit 6: Признак постоянного включения топлива | Флаги комплектации; bit 0: Датчик концентрации кислорода; bit 1: Адсорбер; bit 2: Соленоид наддува; bit 3: Датчик детонации; bit 4: Датчик температуры воздуха; bit 5: Датчик фаз; bit 6: Признак постоянного включения топлива |
| `0x6052` | Флаги комплектации; bit 1: Адаптация нуля дросселя; bit 2: Асинхронная топливоподача при повторном пуске; bit 3: Постоянное хранение ошибок; bit 4: Датчик скорости автомобиля; bit 6: Асинхронное обогащение при ускорении; bit 7: Пуск в фазированном режиме | Флаги комплектации; bit 1: Адаптация нуля дросселя; bit 2: Асинхронная топливоподача при повторном пуске; bit 3: Постоянное хранение ошибок; bit 4: Датчик скорости автомобиля; bit 6: Асинхронное обогащение при ускорении; bit 7: Пуск в фазированном режиме |
| `0x6054` | Зона нечувствительности по дросселю | Зона нечувствительности по дросселю |
| `0x6058` | Число тактов с большей подачей | Число тактов с большей подачей |
| `0x6059` | Пусковой период | Пусковой период |
| `0x605A` | Обороты начала выхода из режима пуска | Обороты начала выхода из режима пуска |
| `0x605C` | Обороты блокировки впрыска; Обороты блокировки впрыска; Обороты блокировки впрыска | Обороты блокировки впрыска; Обороты блокировки впрыска; Обороты блокировки впрыска |
| `0x605D` | Коррекция задержки УОЗ при 10240 об/мин | Коррекция задержки УОЗ при 10240 об/мин |
| `0x605E` | Коррекция задержки фазы при 10240 об/мин | Коррекция задержки фазы при 10240 об/мин |
| `0x605F` | Минимальная фаза впрыска | Минимальная фаза впрыска |
| `0x6060` | Максимальная фаза впрыска | Максимальная фаза впрыска |
| `0x6061` | Фаза впрыска на пуске | Фаза впрыска на пуске |
| `0x6066` | Шаг квантования GBC | Шаг квантования GBC |
| `0x6067` | Начальное положение ДПДЗ | Начальное положение ДПДЗ |
| `0x6068` | Коэффициент тарировки ДПДЗ | Коэффициент тарировки ДПДЗ |
| `0x6069` | Ширина полосы адаптации ДПДЗ | Ширина полосы адаптации ДПДЗ |
| `0x606A` | Максимальное положение дросселя | Максимальное положение дросселя |
| `0x606B` | Минимальное напряжение ДПДЗ | Минимальное напряжение ДПДЗ |
| `0x606C` | Максимальное напряжение ДПДЗ | Максимальное напряжение ДПДЗ |
| `0x606D` | Скорость изменения положения дросселя | Скорость изменения положения дросселя |
| `0x606F` | Время задержки синхронизации | Время задержки синхронизации |
| `0x6075` | Скорость входа в режим Launch, км/ч | Скорость входа в режим Launch, км/ч |
| `0x6076` | Максимальная скорость закрытия | Максимальная скорость закрытия |
| `0x6077` | Макс. скорость обеднения смеси | Макс. скорость обеднения смеси |
| `0x6078` | Макс. скорость обогащения смеси | Макс. скорость обогащения смеси |
| `0x6079` | Коррекция состава смеси при возобновлении топливоподачи | Коррекция состава смеси при возобновлении топливоподачи |
| `0x607A` | Скорость изменения коррекции состава смеси | Скорость изменения коррекции состава смеси |
| `0x607B` | Скорость разрешения отключения топлива | Скорость разрешения отключения топлива |
| `0x607D` | Начальная температура прогретого двигателя | Начальная температура прогретого двигателя |
| `0x6082` | Максимальное положение РХХ | Максимальное положение РХХ |
| `0x6084` | Минимальный расход воздуха | Минимальный расход воздуха |
| `0x6085` | Максимальный расход воздуха | Максимальный расход воздуха |
| `0x608A` | Температура разрешения отключения топлива | Температура разрешения отключения топлива |
| `0x608D` | Hачальная задержка отключения топливоподачи | Hачальная задержка отключения топливоподачи |
| `0x608E` | Задержка коррекции УОЗ при отключении топливоподачи | Задержка коррекции УОЗ при отключении топливоподачи |
| `0x608F` | Смещение оборотов ХХ после пуска | Смещение оборотов ХХ после пуска |
| `0x6093` | Пропорциональный коэффициент 1 | Пропорциональный коэффициент 1 |
| `0x6094` | Пропорциональный коэффициент 2 | Пропорциональный коэффициент 2 |
| `0x6095` | Зона нечувствительности | Зона нечувствительности |
| `0x6096` | Минимальное смещение УОЗ | Минимальное смещение УОЗ |
| `0x6097` | Максимальное смещение УОЗ | Максимальное смещение УОЗ |
| `0x609C` | Коэффициент квантования ДТОЖ | Коэффициент квантования ДТОЖ |
| `0x609D` | Начальный период восстановления УОЗ | Начальный период восстановления УОЗ |
| `0x609E` | Напряжение переключения Rich-Lean | Напряжение переключения Rich-Lean |
| `0x609F` | Напряжение переключения Lean-Rich | Напряжение переключения Lean-Rich |
| `0x60A4` | Начальное значение коррекции времени впрыска | Начальное значение коррекции времени впрыска |
| `0x60A5` | Отклонение оборотов для блокировки интегратора | Отклонение оборотов для блокировки интегратора |
| `0x60A6` | Допуск на стационарность для обучения | Допуск на стационарность для обучения |
| `0x60A7` | Градиент таблицы обучения | Градиент таблицы обучения |
| `0x60A9` | Цикловая задержка | Цикловая задержка |
| `0x60AA` | Время анализа состояния ключа зажигания | Время анализа состояния ключа зажигания |
| `0x60AB` | Цикловая задержка на ХХ | Цикловая задержка на ХХ |
| `0x60AC` | Максимальное опережение по Д.К.УОЗ на торможении. | Максимальное опережение по Д.К.УОЗ на торможении. |
| `0x60AD` | Цилиндровый объем двигателя | Цилиндровый объем двигателя |
| `0x60AE` | Цилиндровый объем двигателя (record starts at 0x60AD) | Цилиндровый объем двигателя (byte offset +0x1) |
| `0x60B1` | Мин. напряжение АЦП ДТОЖ для диагностики | Мин. напряжение АЦП ДТОЖ для диагностики |
| `0x60B2` | Макс. напряжение АЦП ДТОЖ для диагностики | Макс. напряжение АЦП ДТОЖ для диагностики |
| `0x60B3` | Минимальное положение РХХ при движении | Минимальное положение РХХ при движении |
| `0x60B4` | Ограничение смещения УОЗ при ошибках уровня шума | Ограничение смещения УОЗ при ошибках уровня шума |
| `0x60B5` | Задержка контроля температуры двигателя после пуска | Задержка контроля температуры двигателя после пуска |
| `0x60B9` | Расчетная температура при аварии ДТВ | Расчетная температура при аварии ДТВ |
| `0x60BA` | Минимальное напряжение бортовой сети | Минимальное напряжение бортовой сети |
| `0x60BB` | Максимальное напряжение бортовой сети | Максимальное напряжение бортовой сети |
| `0x60BC` | Смещение при квантовании напряжения | Смещение при квантовании напряжения |
| `0x60BD` | Коэффициент квантования напряжения | Коэффициент квантования напряжения |
| `0x60BE` | Граничные обороты выбора напряжения при ошибке | Граничные обороты выбора напряжения при ошибке |
| `0x60BF` | Напряжение 1 бортовой сети при ошибке | Напряжение 1 бортовой сети при ошибке |
| `0x60C0` | Напряжение 2 бортовой сети при ошибке | Напряжение 2 бортовой сети при ошибке |
| `0x60C4` | Коэффициент динамической коррекции торможения. | Коэффициент динамической коррекции торможения. |
| `0x60C7` | Температура выключения вентилятора | Температура выключения вентилятора |
| `0x60C8` | Температура включения вентилятора | Температура включения вентилятора |
| `0x60C9` | Время задержки отключения питания | Время задержки отключения питания |
| `0x60CA` | Напряжение отключения питания | Напряжение отключения питания |
| `0x60CC` | Количество шагов разгона/остановки | Количество шагов разгона/остановки |
| `0x60CD` | Направление движения РХХ | Направление движения РХХ |
| `0x60CE` | Время холодной продувки | Время холодной продувки |
| `0x60CF` | Время горячей продувки | Время горячей продувки |
| `0x60D0` | Время между продувками | Время между продувками |
| `0x60D1` | Температура холодной продувки | Температура холодной продувки |
| `0x60D4` | Цикловая добавка времени впрыска для иммитатора | Цикловая добавка времени впрыска для иммитатора |
| `0x60D9` | Добавка при работе в попарно-паралельном режиме | Добавка при работе в попарно-паралельном режиме |
| `0x60DA` | Маска ошибок | Маска ошибок |
| `0x60DB` | Маска ошибок | Маска ошибок |
| `0x60DC` | Маска ошибок | Маска ошибок |
| `0x60DD` | Маска ошибок | Маска ошибок |
| `0x60DE` | Флаги комплектации; bit 0: Сохранение ошибок при перезапуске | Флаги комплектации; bit 0: Сохранение ошибок при перезапуске |
| `0x60E0` | Обороты отключения контроля детонации | Обороты отключения контроля детонации |
| `0x60E1` | Коэффициент фильтра давления | Коэффициент фильтра давления |
| `0x60E9` | Граница включения подачи топлива | Граница включения подачи топлива |
| `0x60EA` | Граница отключения подачи топлива | Граница отключения подачи топлива |
| `0x60EB` | Ограничение ошибки П регулятора | Ограничение ошибки П регулятора |
| `0x60ED` | Смещение РХХ при включения вентилятора | Смещение РХХ при включения вентилятора |
| `0x60EE` | Задержка включения вентилятора | Задержка включения вентилятора |
| `0x60EF` | Задержка адаптации РХХ горячего двигателя | Задержка адаптации РХХ горячего двигателя |
| `0x60F0` | Нижний порог скорости признака движения | Нижний порог скорости признака движения |
| `0x60F1` | Верхний порог скорости признака движения | Верхний порог скорости признака движения |
| `0x60F2` | Номер режимной точки по RPM для диагностики ДСA | Номер режимной точки по RPM для диагностики ДСA |
| `0x60F4` | Время для диагностики ДСA | Время для диагностики ДСA |
| `0x60F5` | Задержка адаптации РХХ холодного двигателя | Задержка адаптации РХХ холодного двигателя |
| `0x60F6` | Максимальное положение РХХ холодного двигателя | Максимальное положение РХХ холодного двигателя |
| `0x60F7` | Температура холодного пуска для регулирования | Температура холодного пуска для регулирования |
| `0x6104` | Тарировка ДТОЖ | Тарировка ДТОЖ |
| `0x6126` | Тарировка ДТВ | Тарировка ДТВ |
| `0x6137` | Динамика разгона РХХ | Динамика разгона РХХ |
| `0x623C` | Базовый duty (WGDC) | Базовый duty (WGDC) |
| `0x625C` | Коррекция WGDC по передаче | Коррекция WGDC по передаче |
| `0x6265` | Коррекция WGDC по Твоздуха | Коррекция WGDC по Твоздуха |
| `0x628C` | Флаги управления соленоидом | Флаги управления соленоидом |
| `0x628D` | Переходная зона по оборотам (начало) | Переходная зона по оборотам (начало) |
| `0x628E` | Переходная зона по оборотам (конец) | Переходная зона по оборотам (конец) |
| `0x628F` | Переходная зона по давлению (начало) | Переходная зона по давлению (начало) |
| `0x6290` | Переходная зона по давлению (конец) | Переходная зона по давлению (конец) |
| `0x62AC` | Тарировка ШДК | Тарировка ШДК |
| `0x63D3` | Зона контроля детонации; Зона регулирования; Зона срабатывания по оборотам/дросселю; Зона срабатывания по оборотам/давлению | Зона контроля детонации; Зона регулирования; Зона срабатывания по оборотам/дросселю; Зона срабатывания по оборотам/давлению |
| `0x64D3` | Фаза впрыска | Фаза впрыска |
| `0x65D3` | Фаза начала измерения детонации | Фаза начала измерения детонации |
| `0x65F3` | Фаза окончания измерения детонации | Фаза окончания измерения детонации |
| `0x6613` | Коэффициент выбора Тз по дросселю | Коэффициент выбора Тз по дросселю |
| `0x6913` | Шаг уменьшения уставки оборотов 1 | Шаг уменьшения уставки оборотов 1 |
| `0x6933` | Шаг уменьшения уставки оборотов 2 | Шаг уменьшения уставки оборотов 2 |
| `0x6A53` | Базовый состав смеси | Базовый состав смеси |
| `0x6A7A` | Коррекция базового состава смеси | Коррекция базового состава смеси |
| `0x6AA1` | Положение РХХ при пуске | Положение РХХ при пуске |
| `0x6AC8` | УОЗ от давления | УОЗ от давления |
| `0x6DC8` | УОЗ от дросселя | УОЗ от дросселя |
| `0x6F36` | Задержка отключения топливоподачи | Задержка отключения топливоподачи |
| `0x6F56` | Желаемые обороты ХХ | Желаемые обороты ХХ |
| `0x6FC4` | УОЗ при отключении подачи топлива | УОЗ при отключении подачи топлива |
| `0x6FE4` | Минимальное положение РХХ | Минимальное положение РХХ |
| `0x700B` | Жесткость регулятора частоты вращения | Жесткость регулятора частоты вращения |
| `0x710B` | Малая цикловая подача | Малая цикловая подача |
| `0x7132` | Коррекция по RPM | Коррекция по RPM |
| `0x7152` | Асинхронная цикловая подача | Асинхронная цикловая подача |
| `0x7179` | Большая цикловая подача | Большая цикловая подача |
| `0x71A0` | УОЗ на пуске | УОЗ на пуске |
| `0x71C4` | Температура выключения вентилятора | Температура выключения вентилятора |
| `0x71C5` | Температура включения вентилятора | Температура включения вентилятора |
| `0x71C6` | Задержка включения вентилятора | Задержка включения вентилятора |
| `0x71C7` | Смещение РХХ при включения вентилятора | Смещение РХХ при включения вентилятора |
| `0x71D8` | Динамическая производительность форсунки | Динамическая производительность форсунки |
| `0x71E8` | Максимальное смещение УОЗ при детонации | Максимальное смещение УОЗ при детонации |
| `0x7208` | Таблица квантования ДПДЗ | Таблица квантования ДПДЗ |
| `0x736D` | Динамическая коррекция GTC по оборотам и ТОЖ 2 | Динамическая коррекция GTC по оборотам и ТОЖ 2 |
| `0x746D` | Степень продувки | Степень продувки |
| `0x7594` | Коэффициент динамической коррекции разгона | Коэффициент динамической коррекции разгона |
| `0x75A2` | Коррекция по температуре ОЖ | Коррекция по температуре ОЖ |
| `0x75D9` | Период уменьшения уставки РХХ | Период уменьшения уставки РХХ |
| `0x75EF` | БЦН по дросселю | БЦН по дросселю |
| `0x76EF` | Аддитивная коррекция ЦН по шагам РХХ (без ДМРВ) | Аддитивная коррекция ЦН по шагам РХХ (без ДМРВ) |
| `0x77EF` | Минимальный общий уровень шума для диагн. | Минимальный общий уровень шума для диагн. |
| `0x780F` | УОЗ на ХХ при движении | УОЗ на ХХ при движении |
| `0x7877` | УОЗ при аварии ДПДЗ или ДМРВ | УОЗ при аварии ДПДЗ или ДМРВ |
| `0x7977` | Желаемое давление наддува | Желаемое давление наддува |
| `0x7A77` | Коррекция по дросселю | Коррекция по дросселю |
| `0x7A87` | Коррекция WGDC (по boost error) - Turbo dynamics (TD) | Коррекция WGDC (по boost error) - Turbo dynamics (TD) |
| `0x7AA7` | Обороты блокировки впрыска в режим Launch | Обороты блокировки впрыска в режим Launch |
| `0x7CD7` | Добавка топлива на первых 4 тактах | Добавка топлива на первых 4 тактах |
| `0x7CF7` | Поправка ЦН по дросселю; Поправка ЦН 32х16 по дросселю | Поправка ЦН по дросселю; Поправка ЦН 32х16 по дросселю |
| `0x7EF7` | Расчетная температура при аварии ДТОЖ | Расчетная температура при аварии ДТОЖ |
| `0x7F8E` | Время паузы нагревателя | Время паузы нагревателя |
| `0x7F9E` | Ограничение TD снизу (по RPM) | Ограничение TD снизу (по RPM) |
| `0x7FBE` | Ограничение TD сверху (по RPM) | Ограничение TD сверху (по RPM) |
| `0x7FDE` | Коррекция WGDC при детонации | Коррекция WGDC при детонации |
| `0x8393` | Экстраполирующий коэффициент пересчета GBC для обогащения | Экстраполирующий коэффициент пересчета GBC для обогащения |
| `0x83BA` | Состав смеси от оборотов и давления | Состав смеси от оборотов и давления |
| `0x84E1` | Пересчет ТОЖ для модели Тзаряда | Пересчет ТОЖ для модели Тзаряда |
| `0x8508` | Экстраполирующий коэффициент пересчета давления; Мультипликативный коэфф. коррекции GBC по температуре воздуха | Экстраполирующий коэффициент пересчета давления; Мультипликативный коэфф. коррекции GBC по температуре воздуха |
| `0x852F` | Динамическая коррекция GTC по оборотам и ТОЖ 1 | Динамическая коррекция GTC по оборотам и ТОЖ 1 |
| `0x862F` | Ожидаемая температура ОГ в рабочих режимах | Ожидаемая температура ОГ в рабочих режимах |
| `0x864F` | Постоянная времени выпускной трубы | Постоянная времени выпускной трубы |
| `0x866F` | Коррекция ЦН по ТОЖ | Коррекция ЦН по ТОЖ |
| `0x8696` | Шаг изменения КР при переходе | Шаг изменения КР при переходе |
| `0x87BD` | Шаг изменения КР при центрировании | Шаг изменения КР при центрировании |
| `0x87E4` | Состав смеси на ХХ | Состав смеси на ХХ |
| `0x880B` | Задержка регулирования Lean-Rich | Задержка регулирования Lean-Rich |
| `0x890B` | Задержка регулирования Rich-Lean | Задержка регулирования Rich-Lean |
| `0x8A0C` | Коэффициент фильтра | Коэффициент фильтра |
| `0x8A12` | Диференциальный коэффициент | Диференциальный коэффициент |
| `0x8A22` | Пропорциональный коэффициент | Пропорциональный коэффициент |
| `0x8A59` | Коррекция по времени прокрутки | Коррекция по времени прокрутки |
| `0x8A99` | Обороты полного выхода из режима пуска | Обороты полного выхода из режима пуска |
| `0x8AC0` | Положение закрытого дросселя, таблица | Положение закрытого дросселя, таблица |
| `0x8AE0` | Положение открытого дросселя, таблица | Положение открытого дросселя, таблица |
| `0x8B00` | Время накопления | Время накопления |
| `0x8C00` | Коррекция по температуре ОЖ | Коррекция по температуре ОЖ |
| `0x8C4E` | Коррекция GTCA по ТОЖ | Коррекция GTCA по ТОЖ |
| `0x8D75` | Коррекция WGDT по дросселю | Коррекция WGDT по дросселю |
| `0x8E0A` | Коррекция по оборотам | Коррекция по оборотам |
| `0x8F71` | Блокировка расчетов пленки после пуска | Блокировка расчетов пленки после пуска |
| `0x9074` | Коэффициент уменьшения GTC 1 при выходе из ХХ | Коэффициент уменьшения GTC 1 при выходе из ХХ |
| `0x9194` | Время накопления для попарно-параллельного режима | Время накопления для попарно-параллельного режима |
| `0x98A7` | Тарировка ДТОГ | Тарировка ДТОГ |
| `0x99A7` | БЦН по давлению | БЦН по давлению |
| `0x9AA7` | Коэффициент выбора Тз по давлению | Коэффициент выбора Тз по давлению |
| `0x9BC7` | Коррекция порога детонации; Коррекция коэффициента пересчета | Коррекция порога детонации; Коррекция коэффициента пересчета |
| `0x9D3C` | Иммитатор ДПДЗ при аварии | Иммитатор ДПДЗ при аварии |
| `0x9E3C` | Индекс по скорости/оборотам | Индекс по скорости/оборотам |
| `0x9E5C` | Желаемое положение РХХ | Желаемое положение РХХ |
| `0xA02A` | Ошибка оборотов сбрасывающая фильтр | Ошибка оборотов сбрасывающая фильтр |
| `0xA051` | Коэффициент коррекции времени впрыска | Коэффициент коррекции времени впрыска |
| `0xA071` | Расчетное разряжение в ресивере | Расчетное разряжение в ресивере |
| `0xA1B1` | Имитатор давления при отказе ДАД | Имитатор давления при отказе ДАД |
| `0xA2B1` | Время контроля напряжения | Время контроля напряжения |
| `0xA2D8` | Прямая характеристика РХХ | Прямая характеристика РХХ |
| `0xA2F8` | Аддитивная коррекция по напряжению | Аддитивная коррекция по напряжению |
| `0xA308` | Мультипликативная коррекция по напряжению | Мультипликативная коррекция по напряжению |
| `0xA338` | Характеристика управления | Характеристика управления |
| `0xA358` |  | ADC7 conversion-table low-byte base |
| `0xA458` |  | ADC7 conversion-table high-byte base |
| `0xA560` | Коэффициент топлива по оборотам | Коэффициент топлива по оборотам |
| `0xA580` | Коэффициент топлива по давлению | Коэффициент топлива по давлению |
| `0xA5A0` | Интегральное смещение УОЗ 1 | Интегральное смещение УОЗ 1 |
| `0xA5AB` | Интегральное смещение УОЗ 2 | Интегральное смещение УОЗ 2 |
| `0xBBAA` |  | Diagnostic response IDATA-address list |
| `0xBBB6` |  | Diagnostic response XDATA-byte-address list |
| `0xBBC0` |  | Diagnostic response XDATA-word-address list |
| `0xCA07` |  | Diagnostic code table: first byte of each code pair |
| `0xCA08` |  | Diagnostic code table: second byte of each code pair |
| `0xCA87` |  | Indexed diagnostic-slot event-status transform table |

## Variables: exact source aliases and documented semantic roles

| Resource | Module | Address/object | Resolution / source alias |
|---|---|---|---|
| `MOD13_VAR01` | calibration-formats | selected map-file profile | Documented role (not a source symbol): explicit input required |
| `MOD13_VAR02` | calibration-formats | source record bytes/raw opaque fields | Documented role (not a source symbol): retained for byte-preserving round-trip |
| `MOD13_VAR03` | calibration-formats | ordinary CTP checksum word | Documented role (not a source symbol): opaque; algorithm/coverage unknown |
| `MOD13_VAR04` | calibration-formats | stable neutral map identity | Documented role (not a source symbol): not derived from `.j7` compare ID alone |
| `MOD13_VAR05` | calibration-formats | BIN byte offset | Documented role (not a source symbol): requires verified firmware profile/binding |
| `MOD13_VAR06` | calibration-formats | target address-space base | Documented role (not a source symbol): explicit linker/map input, current production value unknown |
| `MOD13_VAR07` | calibration-formats | BIN byte length | Documented role (not a source symbol): mandatory for manifest validation |
| `MOD13_VAR08` | calibration-formats | BIN SHA-256 | Documented role (not a source symbol): mandatory for manifest validation |
| `MOD13_VAR09` | calibration-formats | raw cell bytes/storage code | Documented role (not a source symbol): code 0/1 only for established OpenOLT byte behavior |
| `MOD13_VAR10` | calibration-formats | A2L conversion/axis descriptor | Documented role (not a source symbol): values remain raw/unresolved unless proven |
| `MOD04_VAR01` | crank-sync | IDATA[0x05] | RAM_5 |
| `MOD04_VAR02` | crank-sync | bank-3 IDATA[0x1A..0x1B] | Documented role (not a source symbol): Previous CC3 capture |
| `MOD04_VAR03` | crank-sync | bank-3 IDATA[0x18..0x19] | Documented role (not a source symbol): Current unsigned modulo-16-bit capture delta |
| `MOD04_VAR04` | crank-sync | bank-3 IDATA[0x1C..0x1D] | Documented role (not a source symbol): Prior-event interval baseline |
| `MOD04_VAR05` | crank-sync | bit address 0x31.1 | Documented role (not a source symbol): Phase-classifier gate |
| `MOD04_VAR06` | crank-sync | bit address 0x3B | Documented role (not a source symbol): Entry path that bypasses the initial delta/classifier prefix |
| `MOD04_VAR07` | crank-sync | bit address 0x35 | Documented role (not a source symbol): Raw marker consumed/set on selected synchronization routes |
| `MOD04_VAR08` | crank-sync | bank-3 IDATA[0x1E] | Documented role (not a source symbol): Event slot / local counter input on examined path |
| `MOD04_VAR09` | crank-sync | bank-3 IDATA[0x1F] | Documented role (not a source symbol): Dispatch state on examined path |
| `MOD04_VAR10` | crank-sync | IDATA[0x10..0x17] | RAM_10 |
| `MOD04_VAR11` | crank-sync | IDATA[0x80..0x8F] | Documented role (not a source symbol): Producer writes four records across all 16 bytes; the known snapshot-copy path consumes only the first eight |
| `MOD04_VAR12` | crank-sync | IDATA[0x40] | RAM_40 |
| `MOD04_VAR13` | crank-sync | bit addresses 0x32, 0x33, 0x34, 0x37, 0x3A, 0x3D, 0x3E, 0x47 | Documented role (not a source symbol): Phase/event guard and tracking bits; individual physical meanings are not assigned |
| `MOD04_VAR14` | crank-sync | bit addresses 0x25.2, 0x27.1, 0x27.2, 0x2A.2, 0x30, 0x58, 0x93, 0xC5 | Documented role (not a source symbol): Branch and event flags observed in the classifier/scheduler |
| `MOD04_VAR15` | crank-sync | IDATA[0x59] and indirect source window | LAUNCH_UOZ_OFFSET |
| `MOD04_VAR16` | crank-sync | XDATA[0xF873] | Documented role (not a source symbol): Gate/count shared with a deferred event path; all writers and natural cadence are not closed |
| `MOD06_VAR27` | crank-sync | direct byte 0x62 | Documented role (not a source symbol): SPEC-ign-001, 002; Вход поправки при построении event records; writers УОЗ/ХХ перечислены в `../injection-ignition/SOURCE-CENSUS.md`; естественный порядок и физическая шкала неизвестны |
| `MOD06_VAR01` | injection-ignition | XDATA[0xF837..0xF838] | Documented role (not a source symbol): Пара-кандидат до таблицового коэффициента |
| `MOD06_VAR02` | injection-ignition | XDATA[0xF89B..0xF89C] | Documented role (not a source symbol): Нижняя граница кандидата на раннем этапе |
| `MOD06_VAR03` | injection-ignition | XDATA[0xF97B..0xF97C] | Documented role (not a source symbol): Первая добавляемая transient-пара |
| `MOD06_VAR04` | injection-ignition | XDATA[0xF981..0xF982] | Documented role (not a source symbol): Вторая добавляемая transient-пара |
| `MOD06_VAR05` | injection-ignition | XDATA[0xF98D..0xF98E] | Documented role (not a source symbol): Вычитаемая пара; underflow floors candidate to zero |
| `MOD06_VAR06` | injection-ignition | XDATA[0xFF51..0xFF52] | Documented role (not a source symbol): Raw pair after static multiplier; later consumed by correction |
| `MOD06_VAR07` | injection-ignition | XDATA[0xF987..0xF988] | Documented role (not a source symbol): Pair after the selected discharge-point coefficient |
| `MOD06_VAR08` | injection-ignition | XDATA[0xF841..0xF842] | Documented role (not a source symbol): Final two-byte candidate before compare conversion |
| `MOD06_VAR09` | injection-ignition | IDATA[0x2A].0 | RAM_2A |
| `MOD06_VAR10` | injection-ignition | direct byte 0x41 | Documented role (not a source symbol): Route-table index with bit 2 replaced from mode state |
| `MOD06_VAR11` | injection-ignition | IDATA[0x7C] | RAM_7C |
| `MOD06_VAR12` | injection-ignition | XDATA[0xF993..0xF994] | Documented role (not a source symbol): Separate selective-pair route state/output |
| `MOD06_VAR13` | injection-ignition | IDATA[0x4F] | RAM_4F |
| `MOD06_VAR14` | injection-ignition | IDATA[0x6F] | RAM_6F |
| `MOD06_VAR15` | injection-ignition | IDATA[0x50] | RAM_50 |
| `MOD06_VAR16` | injection-ignition | XDATA[0xF84D] | Documented role (not a source symbol): Selected raw dwell-map result |
| `MOD06_VAR17` | injection-ignition | IDATA[0x10..0x17] | RAM_10 |
| `MOD06_VAR18` | injection-ignition | XDATA[0xFAB1..0xFAB3] | Documented role (not a source symbol): Intermediate lookup result/coordinate/coefficient |
| `MOD06_VAR19` | injection-ignition | XDATA[0xF83B..0xF83C] | Documented role (not a source symbol): Branch-specific intermediate pair |
| `MOD06_VAR20` | injection-ignition | XDATA[0xF839..0xF83A] | Documented role (not a source symbol): Alternate branch-specific intermediate pair |
| `MOD06_VAR21` | injection-ignition | direct bit 0x27.0 | Documented role (not a source symbol): Selects `FAA3/FAA4` source and branch-local arithmetic path |
| `MOD06_VAR22` | injection-ignition | IDATA[0x80..0x8F] | Documented role (not a source symbol): SPEC-ign-002; Four raw event index/fraction records before MOD04 slot publication |
| `MOD06_VAR23` | injection-ignition | XDATA[0xF978] | Documented role (not a source symbol): Voltage candidate used as the second dwell-map coordinate |
| `MOD06_VAR24` | injection-ignition | IDATA[0x44..0x45] | RAM_44 |
| `MOD06_VAR25` | injection-ignition | XDATA[0xFF58..0xFF59] | Documented role (not a source symbol): Mirror publication of the dwell-derived pair |
| `MOD06_VAR26` | injection-ignition | XDATA[0xF94A..0xF94B] or XDATA[0xFF49..0xFF4A] | Documented role (not a source symbol): Correction pair selected by direct bit `0x2A.3 |
| `MOD06_VAR27` | injection-ignition | direct byte 0x62 | Documented role (not a source symbol): Idle correction publication and event-correction addend |
| `MOD06_VAR28` | injection-ignition | direct byte 0x54 | Documented role (not a source symbol): Input to high-byte multiply correction stage |
| `MOD06_VAR29` | injection-ignition | direct bit 0x2A.3 | Documented role (not a source symbol): Selects one of two correction-state pairs |
| `MOD06_VAR30` | injection-ignition | CODE[0x5F01].1 | Documented role (not a source symbol): Selects normal pressure versus throttle map |
| `MOD06_VAR31` | injection-ignition | CODE[0x5F00].1 | Documented role (not a source symbol): Selects standard versus paired dwell map |
| `MOD06_VAR32` | injection-ignition | direct bit 0x59 | Documented role (not a source symbol): Suppresses the emergency-map lookup when set |
| `MOD06_VAR33` | injection-ignition | direct bit 0x7A.2 | Documented role (not a source symbol): Gates normal/emergency map paths and idle-correction callers |
| `MOD06_VAR34` | injection-ignition | XDATA[0xFF47] | Documented role (not a source symbol): Reset seed from `CODE[0x6061]` plus a later update gated by direct bit `0x7A.1 |
| `MOD05_VAR01` | load-fuel | CODE 0x5F02, bits 2–6 | Documented role (not a source symbol): Configuration gates for alternate fill routes/readers; exact image profile and natural selection remain open |
| `MOD05_VAR02` | load-fuel | XDATA 0xF98C | Documented role (not a source symbol): Source symbol `THR_CURRENT` (`j7es_const.asm`): current throttle-position byte; the selected route converts it through `THR_MAP_ADDR` before a surface lookup. Sensor input is `Input = Physical_Throttle_Position`; this row does not assign volts or an ADC transfer function. |
| `MOD05_VAR03` | load-fuel | XDATA 0xF89A | Documented role (not a source symbol): Source symbol `PRESSURE` and inline label `PRESS_RT`: byte coordinate produced from `Input = Physical_Manifold_Pressure`, then transformed and published by the pressure-model path. The source-derived byte arithmetic is specified in its owning contracts; this row does not claim a voltage or engineering-unit scale. |
| `MOD05_VAR04` | load-fuel | IDATA 0x57 | Documented role (not a source symbol): Coordinate supplied to several 2D/3D readers; do not assume physical RPM units |
| `MOD05_VAR05` | load-fuel | IDATA 0x65 (PSM) | PSM |
| `MOD05_VAR06` | load-fuel | accumulator/result byte | Documented role (not a source symbol): Base-map read result before later local arithmetic |
| `MOD05_VAR07` | load-fuel | accumulator/result byte | Documented role (not a source symbol): Additive-map read result |
| `MOD05_VAR08` | load-fuel | working 16-bit pair | Documented role (not a source symbol): Weighted intermediate; source order includes carry |
| `MOD05_VAR09` | load-fuel | XDATA 0xF869..0xF86A | Documented role (not a source symbol): Locally published pair; indirect readers and physical unit unknown |
| `MOD05_VAR10` | load-fuel | XDATA 0xF82C..0xF82F | Documented role (not a source symbol): Filtered fill pair at `0xF82C..2D`, mirrored to `0xF82E..2F`; shared producers remain to be audited |
| `MOD05_VAR11` | load-fuel | XDATA 0xF808..0xF809 | Documented role (not a source symbol): Separate derived pair; several unrelated local writers exist |
| `MOD05_VAR12` | load-fuel | XDATA 0xF945 | Documented role (not a source symbol): Selected throttle-correction byte, with more than one source writer |
| `MOD05_VAR13` | load-fuel | XDATA 0xF8B9 | Documented role (not a source symbol): Pressure-fill correction byte; other local writers/readers remain to be audited |
| `MOD05_VAR14` | load-fuel | XDATA 0xF99C..0xF99D | Documented role (not a source symbol): Pair produced by pressure-volume and temperature-fraction multiplication |
| `MOD05_VAR15` | load-fuel | XDATA 0xF887..0xF888 | Documented role (not a source symbol): SPEC-load-002/003/005/017; Coordinates passed to interpolation curve `MOD05_TBL16`; physical axis scale is unresolved |
| `MOD05_VAR16` | load-fuel | XDATA 0xF8AA | Documented role (not a source symbol): Interpolated air-temperature multiplier for GBC: produced from `TAIR_VALUE` through `.j7` `Мультипликативный коэфф. коррекции GBC по температуре воздуха` (`CODE[0x8508]`); consumed only with equipment flag `Датчик температуры воздуха` (`CODE[0x6051]`, bit 4), then biased by `+0x80` for the fixed-point multiply |
| `MOD05_VAR17` | load-fuel | XDATA 0xF8B8 | Documented role (not a source symbol): Prior throttle byte used by direction/history logic |
| `MOD05_VAR18` | load-fuel | XDATA 0xF8AB | Documented role (not a source symbol): Retained fill-history byte in transient calculation |
| `MOD05_VAR19` | load-fuel | XDATA 0xF97B..0xF97E | Documented role (not a source symbol): Source comments identify `0xF97B..0xF97C` as throttle enrichment state; `0xF97D..0xF97E` stages a candidate/working copy inside the event handler. Both pairs are cleared on the handler's reset branch; idle-to-operating helper clears only `0xF97B`. Final physical unit remains unknown |
| `MOD05_VAR20` | load-fuel | XDATA 0xF98D..0xF990 | Documented role (not a source symbol): Source comments identify `0xF98D..0xF98E` as throttle leaning state; `0xF98F..0xF990` stages a candidate/working copy. Both pairs are cleared on the handler's reset branch. Final physical unit remains unknown |
| `MOD05_VAR21` | load-fuel | XDATA 0xF981..0xF982 | Documented role (not a source symbol): SPEC-load-002/015; Source comment identifies additional fuel by pressure; `CALC_DAD_ADD_FIELD` conditionally updates it, reset branches clear it, and the event handler consumes it with `0xF97B..0xF97C`. `SPEC-load-015` gives the exact local Q8 update; physical unit remains unknown |
| `MOD05_VAR22` | load-fuel | IDATA 0x5C | Documented role (not a source symbol): Quantized fill byte |
| `MOD05_VAR23` | load-fuel | IDATA 0x5D | Documented role (not a source symbol): Fill coordinate rounded to an 8-unit grid |
| `MOD05_VAR24` | load-fuel | IDATA 0x5F | Documented role (not a source symbol): Packed fill/RPM coordinate: rounded fill is high nibble, rounded `RPM_RT` low nibble; not a physical-angle value |
| `MOD05_VAR25` | load-fuel | XDATA 0xF87B | Documented role (not a source symbol): Current temperature byte used by the signed directed correction |
| `MOD05_VAR26` | load-fuel | XDATA 0xF93B | Documented role (not a source symbol): Target byte input to the directed correction |
| `MOD05_VAR27` | load-fuel | XDATA 0xF99B (TCHARGE) | Documented role (not a source symbol): Source symbol `TCHARGE` (`j7es_const.asm`): intermediate charge-temperature byte. `CALC_DAD_GBC` applies `CODE[0x5F07]` to it and writes the resulting final value to `TCHARGE_FIN` at `XDATA[0xF99A]`; these are distinct intermediate/final fields. |
| `MOD05_VAR28` | load-fuel | CODE 0x5F07 | Documented role (not a source symbol): Q8 weight for the retained temperature correction |
| `MOD05_VAR29` | load-fuel | XDATA 0xF99A | Documented role (not a source symbol): Mirror publication of the filtered byte |
| `MOD05_VAR30` | load-fuel | IDATA 0x20.4 (direct bit 0x04) | Documented role (not a source symbol): Seeded gate for the optional throttle modifier stage; natural writer and activation remain unverified |
| `MOD05_VAR31` | load-fuel | XDATA 0xF832 | Documented role (not a source symbol): Exact-mode selector for the legacy table overlay; value `3` selects the base-fill RAM page at `0xFE00..0xFEFF |
| `MOD05_VAR32` | load-fuel | IDATA 0x47..0x48 | Documented role (not a source symbol): Current pressure low/high bytes, combined as `0x48:0x47 |
| `MOD05_VAR33` | load-fuel | XDATA 0xF983..0xF984 | Documented role (not a source symbol): Previous pressure pair, little-endian |
| `MOD05_VAR34` | load-fuel | IDATA 0x41 | Documented role (not a source symbol): Small-positive-delta gate; nonzero returns without updating the retained correction pair |
| `MOD05_VAR35` | load-fuel | IDATA 0x4E (TWAT_RT) | TWAT_RT |
| `MOD05_VAR36` | load-fuel | IDATA 0x58 (RPM_RT_32) | RPM_RT_32 |
| `MOD05_VAR37` | load-fuel | IDATA 0x23.6 | Documented role (not a source symbol): One of two OR-combined local route bits; physical producer/meaning is not inferred |
| `MOD05_VAR38` | load-fuel | IDATA 0x24.6 | Documented role (not a source symbol): Second OR-combined local route bit; physical producer/meaning is not inferred |
| `MOD05_VAR39` | load-fuel | IDATA 0x33 | Documented role (not a source symbol): Zero causes an early return; otherwise multiplied by 64 as the ADC-route divisor |
| `MOD05_VAR40` | load-fuel | IDATA 0x34, 0x35, 0x7F | Documented role (not a source symbol): Bytes combined as the high/middle/low portions of the unsigned 32-bit MDU dividend (`D7F:D35:D34`); producers/ranges remain open |
| `MOD05_VAR41` | load-fuel | IDATA 0x47..0x48; XDATA 0xF876..0xF877 | Documented role (not a source symbol): Published base-pressure pair, little-endian in each address range |
| `MOD05_VAR42` | load-fuel | XDATA 0xF896..0xF897 | Documented role (not a source symbol): Retained signed-delta Q8 filter state; all other writers and reset lifetime remain unqualified |
| `MOD05_VAR43` | load-fuel | XDATA 0xF88D | Documented role (not a source symbol): Packed pressure-coordinate high nibble / rounded RPM-coordinate low nibble |
| `MOD05_VAR44` | load-fuel | IDATA 0x52 (THR_CODE) | THR_CODE |
| `MOD05_VAR45` | load-fuel | IDATA 0x55 | Documented role (not a source symbol): Zero skips the final divide/multiply stage; nonzero enables it |
| `MOD05_VAR46` | load-fuel | IDATA 0x38..0x39 (RAM_38:RAM_39) | RAM_38; RAM_39 |
| `MOD05_VAR47` | load-fuel | XDATA 0xF82C..0xF82D | Documented role (not a source symbol): Prior filtered fill pair used for signed smoothing; lifetime and other writers remain unqualified |
| `MOD05_VAR48` | load-fuel | XDATA 0xF979 | Documented role (not a source symbol): Fraction byte `(filtered_temperature mod 5)*0x33 mod 256`; not a physical correction factor without calibration context |
| `MOD05_VAR49` | load-fuel | IDATA bit 0x59 (D[0x2B].1) | Documented role (not a source symbol): Selects idle coefficient `CODE[0x5F09]` when set, otherwise `CODE[0x5F08] |
| `MOD05_VAR50` | load-fuel | XDATA 0xF99F | Documented role (not a source symbol): RESET_0 selects `CODE[0x5F6B]` when `XDATA[0xFA94].0` is clear, otherwise `CODE[0x9074 + XDATA[0xF97A]]`; consumers use the selected byte in `floor(value16 × factor8 / 256)`. This documents the observed role, not an engineering-unit scale. |
| `MOD05_VAR51` | load-fuel | XDATA 0xF832 | Documented role (not a source symbol): Capture-mode selector; modes `4` and `0x13` select captured surfaces in two wrappers |
| `MOD09_VAR01` | mixture-adaptation | CODE[0x5F00].3 | Documented role (not a source symbol): mixture-001, 003; Включает wideband acquisition branch |
| `MOD09_VAR02` | mixture-adaptation | CODE[0x5F03].0 | Documented role (not a source symbol): mixture-001; Выбирает ADC request `0x56`/`0x52 |
| `MOD09_VAR03` | mixture-adaptation | CODE[0x5F01].3/.4/.5 | Documented role (not a source symbol): mixture-002, 003; adaptation-001, 002; Ветвление и inhibit/update predicates; значение полного профиля не следует из одного бита |
| `MOD09_VAR04` | mixture-adaptation | XDATA[0xF807] | Documented role (not a source symbol): mixture-002; Caller threshold input, engineering units unknown |
| `MOD09_VAR05` | mixture-adaptation | XDATA[0xF810].0/.7 | Documented role (not a source symbol): mixture-002; Разрешение caller и дополнительный overflow route |
| `MOD09_VAR06` | mixture-adaptation | XDATA[0xF9C2].7 | Documented role (not a source symbol): mixture-002, 003; Общий state/fault blocker; producer/meaning not closed |
| `MOD09_VAR07` | mixture-adaptation | IDATA[0x23..0x25] selected bits | RAM_23 |
| `MOD09_VAR08` | mixture-adaptation | IDATA[0x29].7 | RAM_29 |
| `MOD09_VAR09` | mixture-adaptation | IDATA[0x2B].1/.2/.4/.7 | RAM_2B |
| `MOD09_VAR10` | mixture-adaptation | IDATA[0x2C].6/.7 | RAM_2C |
| `MOD09_VAR11` | mixture-adaptation | XDATA[0xF85B] | Documented role (not a source symbol): mixture-002, 003; Cycle delay |
| `MOD09_VAR12` | mixture-adaptation | XDATA[0xF85C..0xF85D] | Documented role (not a source symbol): mixture-002, 003; Сохранённые координаты режима |
| `MOD09_VAR13` | mixture-adaptation | XDATA[0xF85E] | Documented role (not a source symbol): mixture-002, 003; Saturating stability counter |
| `MOD09_VAR14` | mixture-adaptation | XDATA[0xF85F] | Documented role (not a source symbol): mixture-002, 003; Signed wideband correction/work accumulator |
| `MOD09_VAR15` | mixture-adaptation | XDATA[0xF860] | Documented role (not a source symbol): mixture-002, 003; Post-cut delay |
| `MOD09_VAR16` | mixture-adaptation | XDATA[0xF883] | Documented role (not a source symbol): mixture-003; Wideband query-delay counter |
| `MOD09_VAR17` | mixture-adaptation | XDATA[0xF885] | Documented role (not a source symbol): mixture-002, 003; Extra-fuel delay |
| `MOD09_VAR18` | mixture-adaptation | XDATA[0xFF40] | Documented role (not a source symbol): W/R; mixture-001, 003; Code-table output and correction input; physical scale unknown |
| `MOD09_VAR19` | mixture-adaptation | XDATA[0xFD00..0xFDFF] | Documented role (not a source symbol): adaptation-001..003; 256-byte learned surface, not the capture page |
| `MOD09_VAR20` | mixture-adaptation | XDATA[0xF889], [0xF88C], [0xF88E] | Documented role (not a source symbol): mixture-002, 003; adaptation-002; Secondary writer index, value and published index; update precedence open |
| `MOD09_VAR21` | mixture-adaptation | IDATA[0x6E] | RAM_6E |
| `MOD09_VAR22` | mixture-adaptation | IDATA[0x6F] | RAM_6F |
| `MOD09_VAR23` | mixture-adaptation | IDATA[0x6A] | RAM_6A |
| `MOD09_VAR24` | mixture-adaptation | IDATA[0x57], IDATA[0x52] | RPM_RT; THR_CODE |
| `MOD09_VAR25` | mixture-adaptation | IDATA[0x70] | RAM_70 |
| `MOD09_VAR26` | mixture-adaptation | IDATA[0x26].6 | RAM_26 |
| `MOD09_VAR27` | mixture-adaptation | XDATA[0xF97B..0xF97C], 0xF98D..0xF98E, 0xF981..0xF982 | Documented role (not a source symbol): mixture-003; Fuel-correction pairs gating independent delays |
| `MOD09_VAR28` | mixture-adaptation | XDATA[0xFA9B].0 | Documented role (not a source symbol): mixture-003; Selects reload or countdown branch |
| `MOD09_VAR29` | mixture-adaptation | XDATA[0xF89A] | Documented role (not a source symbol): adaptation-001; Alternate first coordinate when selected by configuration |
| `MOD09_VAR30` | mixture-adaptation | MOD03 converted coolant-temperature result | Documented role (not a source symbol): mixture-001..003 |
| `MOD11_VAR01` | output-drivers | Hardware.0, RAM_2B.0 | Hardware; RAM_2B |
| `MOD11_VAR02` | output-drivers | XDATA[0xF80D], CODE[0x5F89] | Documented role (not a source symbol): internal voltage code compared against cutoff code; engineering scale not inferred here |
| `MOD11_VAR03` | output-drivers | TWAT, CODE[0x5F8A], XDATA[0xF895], CODE[0x5F87] | TWAT |
| `MOD11_VAR04` | output-drivers | XDATA[0xF9A8].4, RAM_29.6, XDATA[0xF810].1 | RAM_29 |
| `MOD11_VAR05` | output-drivers | XDATA[0xF80B] | Documented role (not a source symbol): selector-4 sample candidate; physical source unverified |
| `MOD11_VAR06` | output-drivers | IDATA[0x49] | TWAT |
| `MOD11_VAR07` | output-drivers | XDATA[0xF99B], XDATA[0xF9C7] | Documented role (not a source symbol): output-002; reset-seeded state pair; source lifecycle only |
| `MOD11_VAR08` | output-drivers | XDATA[0xF99A] | Documented role (not a source symbol): later model-state writer; units unresolved |
| `MOD11_VAR09` | output-drivers | XDATA[0xF9C8] | Documented role (not a source symbol): output-002; reset-cleared then written with the converted coolant-temperature sample; no source read found in the pinned assembly, so do not assign a consumer |
| `MOD11_VAR10` | output-drivers | XDATA[0xF9C9], bits 0x1B/0x23 | Documented role (not a source symbol): shared threshold/expiry state; not heater-owned by evidence |
| `MOD11_VAR11` | output-drivers | CODE[0x5EF9..0x5EFB] | Documented role (not a source symbol): three descriptors; source image may differ from default source initializer |
| `MOD11_VAR12` | output-drivers | XDATA[0xF999] | Documented role (not a source symbol): three slot bits, validity bit, retained state |
| `MOD11_VAR13` | output-drivers | XDATA[0xF93B], TWAT | TWAT |
| `MOD11_VAR14` | output-drivers | XDATA[0xF952], RPM, RPM_THR_3D_RT, RPM_RT, XDATA[0xF89A] | RPM; RPM_RT; RPM_THR_3D_RT |
| `MOD11_VAR15` | output-drivers | XDATA[0xF9A7], XDATA[0xF9A8] | Documented role (not a source symbol): merged bytes before serial transfer |
| `MOD11_VAR16` | output-drivers | per-scan publication count | Documented role (not a source symbol): controls conditional second publication |
| `MOD11_VAR17` | output-drivers | RAM_29.1 | RAM_29 |
| `MOD11_VAR18` | output-drivers | XDATA[0xF9CA..0xF9CD] | Documented role (not a source symbol): four serially sampled bytes decoded into internal diagnostic status fields; exact external device/channel labels are not source-defined |
| `MOD11_VAR19` | output-drivers | P5.3, P5.4, P5.5 | Documented role (not a source symbol): source serial data/clock/input pins; board match open |
| `MOD11_VAR20` | output-drivers | P9.7 | Documented role (not a source symbol): chip-select candidate; exact physical edge unobserved |
| `MOD11_VAR21` | output-drivers | P1.4 | Documented role (not a source symbol): —; no reference found in the pinned source; exclude it from the firmware diagnostic-input contract |
| `MOD11_VAR22` | output-drivers | CODE[0x5F00].0 «Моментный РХХ (пины 10 и 46) - требуется доработка ЭБУ»; CODE[0x5F00].2 «ЭБУ Калина (реле вентилятора и БН)»; CODE[0x5F03] bits | Documented role (not a source symbol): output-004, 005; bit 0 skips `DIAG_SSM`; bit 2 selects which sampled pair feeds the pump-relay diagnostic counter; `CODE[0x5F03]` gates output merge behavior in output-004 |
| `MOD11_VAR23` | output-drivers | P9.1/CC11 and mapped compare registers | Documented role (not a source symbol): alternate peripheral output; latch is not pin state |
| `MOD11_VAR24` | output-drivers | candidate driver IN4/OUT4, relay and XP1.70 | Documented role (not a source symbol): board/netlist hypothesis only, not confirmed runtime identity |
| `MOD11_VAR25` | output-drivers | P6.4 request and P6.0 published latch | Documented role (not a source symbol): local SFR behavior measured; external pin level remains unqualified |
| `MOD11_VAR26` | output-drivers | XDATA[0xF843] | Documented role (not a source symbol): one-bit selector publication; natural mode lifetime is open |
| `MOD11_VAR27` | output-drivers | IDATA[0x2B].0 | RAM_2B |
| `MOD11_VAR28` | output-drivers | XDATA[0xF9A7].3 | Documented role (not a source symbol): pinned `CODE[0x5F03].1=0` gates set path in ordinary entry execution |
| `MOD11_VAR29` | output-drivers | XDATA[0xF978], RAM_4B, CODE[0x60BA..0x60BD] | RAM_4B |
| `MOD11_VAR30` | output-drivers | XDATA[0xF963], XDATA[0xF8F3], XDATA[0xF8F4] | Documented role (not a source symbol): pause target, heater-on counter, heater-off counter; tick-to-time depends on caller cadence |
| `MOD11_VAR31` | output-drivers | XDATA[0xF9CB], XDATA[0xF9CA], XDATA[0xF9CC], XDATA[0xF9CD], XDATA[0xF9C0], RAM_22.3 | RAM_22 |
| `MOD11_VAR33` | output-drivers | XDATA[0xF9C4..0xF9C6], XDATA[0xF9CF], XDATA[0xF9D0], XDATA[0xF4CF..0xF4D1] | Documented role (not a source symbol): decoded status bytes, pump/fan diagnostic counters, and masked/OR-merged error-status bytes; individual external fault names are not source-labeled |
| `MOD11_VAR32` | output-drivers | P5.3, P5.4, P5.5, P9.7 | Documented role (not a source symbol): source SI/clock/SO/CS pins for `READ_DIAG_DA10`; fitted-board identity remains a separate fact |
| `MOD10_VAR01` | protections | CODE[0x5F00].7 | Documented role (not a source symbol): protect-001; Выбор ветви HIP9011/ADC или внешнего счётчика |
| `MOD10_VAR02` | protections | P1.7, P1.1, P1.0, P3.4/T0, ADC7 | Documented role (not a source symbol): protect-001; Источниковые интерфейсы двух acquisition-путей; установленный board profile неизвестен |
| `MOD10_VAR03` | protections | per-channel noise words XDATA[0xF966..0xF96D] | Documented role (not a source symbol): protect-001; Четыре two-byte filtered values; физический масштаб неизвестен |
| `MOD10_VAR04` | protections | XDATA[0xF980], [0xF985] | Documented role (not a source symbol): protect-001; Aggregate low-noise monitor и persistence counter |
| `MOD10_VAR05` | protections | XDATA[0xF93C], XDATA[0xF9F9..0xF9FC] | Documented role (not a source symbol): protect-001; Сигнальный/event staging; корректный физический индекс требует доказательства |
| `MOD10_VAR06` | protections | XDATA[0xF8C6..0xF8CD] | Documented role (not a source symbol): protect-001, misfire-001; Per-channel/lane accumulator pairs; lane≠cylinder без измеренной mapping |
| `MOD10_VAR07` | protections | XDATA[0xF8CE], XDATA[0xF8CF] | Documented role (not a source symbol): misfire-001; Normalized increment and lane gate mask |
| `MOD10_VAR08` | protections | XDATA[0xFAA1], XDATA[0xFA82] | Documented role (not a source symbol): protect-001, misfire-001; Internal noise/detector state bits; physical DTC meaning not assigned |
| `MOD10_VAR09` | protections | XDATA[0xF9A6] | Documented role (not a source symbol): cut-001, lc-001; Primary global threshold byte |
| `MOD10_VAR10` | protections | XDATA[0xF9B7] | Documented role (not a source symbol): cut-001, lc-001; Secondary threshold candidate, source-capped by primary |
| `MOD10_VAR11` | protections | direct[0x55] | RPM |
| `MOD10_VAR12` | protections | XDATA[0xF8AE] | Documented role (not a source symbol): lc-001; Index/threshold gate input, physical meaning not qualified |
| `MOD10_VAR13` | protections | XDATA[0xF832] | Documented role (not a source symbol): lc-001; Selects CODE vs XDATA candidate-table path in J7ESA source |
| `MOD10_VAR14` | protections | XDATA[0xF897], XDATA[0xFA9B].0 | Documented role (not a source symbol): cut-001; Optional guard input and common internal cut-state bit |
| `MOD10_VAR15` | protections | XDATA[0xF987..0xF988], XDATA[0xFF51..0xFF52] | Documented role (not a source symbol): cut-001; Duration pairs zeroed on the source-visible shared cut route; physical outputs unverified |
| `MOD10_VAR16` | protections | OpenJ7 over-rev scope setting | Documented role (not a source symbol): cut-scope-001; Independent global/per-cylinder choice; default global |
| `MOD10_VAR17` | protections | OpenJ7 Launch Control scope setting | Documented role (not a source symbol): cut-scope-001; Independent global/per-cylinder choice; default global |
| `MOD10_VAR18` | protections | phase-valid and channel→output map validity | Documented role (not a source symbol): cut-scope-001; Per-cylinder execution is prohibited when false/stale |
| `MOD10_VAR19` | protections | independent over-rev and LC active requests | Documented role (not a source symbol): lc-001, cut-scope-001; Separate owners; output arbitration is their union |
| `MOD10_VAR20` | protections | XDATA[0xF93D] | Documented role (not a source symbol): misfire-001; Seven stability bits and detector inhibit bit 7 |
| `MOD10_VAR21` | protections | XDATA[0xFA75] | Documented role (not a source symbol): misfire-001; Saturating stable-eligibility counter |
| `MOD10_VAR22` | protections | XDATA[0xFAA0] | Documented role (not a source symbol): misfire-001; Six sampling bits and aggregate-all-valid marker |
| `MOD10_VAR23` | protections | XDATA[0xFA81], [0xFA0B], [0xFA1F] | Documented role (not a source symbol): misfire-001; Three-way source gate for lane-event accumulation |
| `MOD10_VAR24` | protections | IDATA[0x43] | RAM_43 |
| `MOD10_VAR25` | protections | XDATA[0xFA78] | Documented role (not a source symbol): misfire-001; Batch counter with wrap-triggered aggregation |
| `MOD10_VAR26` | protections | XDATA[0xFA83..0xFA84] | Documented role (not a source symbol): misfire-001; Saturating global raw aggregate |
| `MOD10_VAR27` | protections | XDATA[0xFA85..0xFA86] | Documented role (not a source symbol): misfire-001; Separately truncated quarter aggregate |
| `MOD10_VAR28` | protections | XDATA[0xFA87..0xFA8A] | Documented role (not a source symbol): misfire-001; Four saturating persistence counters |
| `MOD10_VAR29` | protections | IDATA[0x7C] | RAM_7C |
| `MOD10_VAR30` | protections | XDATA[0xF54E..0xF551], [0xF58E..0xF591] | Documented role (not a source symbol): misfire-002; Candidate generic J7ESA status/timer slots; natural producer and pairing open |
| `MOD10_VAR31` | protections | XDATA[0xF9C9] | Documented role (not a source symbol): misfire-002; Generic expiry-sweep guard; not a detector-enable proof |
| `MOD10_VAR32` | protections | XDATA[0xF8AE], IDATA[0x2B].3, IDATA[0x4A] | RAM_2B; RAM_4A |
| `MOD10_VAR33` | protections | XDATA[0xFE00..0xFEFF] | Documented role (not a source symbol): lc-001; Candidate lookup page selected by the legacy page selector; distinct from OpenJ7 scope setting |
| `MOD10_VAR34` | protections | XDATA[0xF878], IDATA[0x49], bit address 0x70 | TWAT |
| `MOD10_VAR35` | protections | selector-to-lane result and compare-event mask | Documented role (not a source symbol): misfire-001; Software event interface; lane or slot cannot be named cylinder absent map evidence |
| `MOD10_VAR36` | protections | reset/startup safety state | Documented role (not a source symbol): protect-001, cut-scope-001, misfire-001; Must not retain active suppress request across reset without explicit validation |
| `MOD12_VAR01` | ram-calibration | C509-L internal XRAM 0xF400..0xFFFF | Documented role (not a source symbol): Vendor memory map; Capacity 3072 bytes, overlaps external XDATA |
| `MOD12_VAR02` | ram-calibration | 0xF400..0xF7FF | Documented role (not a source symbol): C509 pool adapter; 1024-byte single-bank reservation |
| `MOD12_VAR03` | ram-calibration | 0xF9DD..0xF9EB | Documented role (not a source symbol): CC1 capture adapter; Fixed live object area in current scaffold |
| `MOD12_VAR04` | ram-calibration | 0xF9F0..0xF9F3 | Documented role (not a source symbol): vector adapter state; Fixed live object area in current scaffold |
| `MOD12_VAR05` | ram-calibration | starts 0xFB00 | Documented role (not a source symbol): C509 event runtime context; Extent must come from target layout |
| `MOD12_VAR06` | ram-calibration | 0xFF00..0xFF32 | Documented role (not a source symbol): IDATA mirror; Fixed live object area in current scaffold |
| `MOD03_VAR01` | sensors | bit-address 0x43 | Documented role (not a source symbol): Общий latch нескольких ADC-контекстов, не локальная очередь повторов. Полный source/BIN crosswalk и ограничения по межконтекстному порядку — в `../reset-and-startup/SOURCE-CENSUS.md |
| `MOD03_VAR02` | sensors | XDATA[0xF80B] | Documented role (not a source symbol): Сырой байт selector 4 на исследованных путях |
| `MOD03_VAR03` | sensors | XDATA[0xF80C] | Documented role (not a source symbol): Сырой байт выбранного пути давления; `Input = Physical_Sensor_Value`, канал определяется активным профилем, а не выводится из selector-номера |
| `MOD03_VAR04` | sensors | XDATA[0xF80D] | Documented role (not a source symbol): Сырой байт selector 0 и вход отдельного state path |
| `MOD03_VAR05` | sensors | XDATA[0xF80E] | Documented role (not a source symbol): Сырой байт selector 8 |
| `MOD03_VAR06` | sensors | XDATA[0xF8A9] | Documented role (not a source symbol): Сырой байт selector 1 для суммы/экстремумов |
| `MOD03_VAR07` | sensors | XDATA[0xF813..0xF814] | Documented role (not a source symbol): 16-битная сумма сырых selector-4 выборок, с переносом и modulo 65536; входное runtime-состояние до первой оконной очистки, затем ноль перед каждым следующим окном |
| `MOD03_VAR08` | sensors | XDATA[0xF819..0xF81A] | Documented role (not a source symbol): 16-битная сумма сырых selector-8 выборок, с переносом и modulo 65536; входное runtime-состояние до первой оконной очистки, затем ноль перед каждым следующим окном |
| `MOD03_VAR09` | sensors | XDATA[0xF81D..0xF81E] | Documented role (not a source symbol): 16-битная сумма сырых selector-1 выборок, с переносом и modulo 65536; входное runtime-состояние до первой оконной очистки, затем ноль перед каждым следующим окном |
| `MOD03_VAR10` | sensors | XDATA[0xF812] | Documented role (not a source symbol): Счётчик циклов: приращение modulo 256, оконная граница при новом значении `0x20`, затем запись нуля; начальный байт — входное runtime-состояние |
| `MOD03_VAR11` | sensors | XDATA[0xF825] | Documented role (not a source symbol): Минимум selector 1; если до инкремента `F812=0`, инициализируется текущей выборкой, иначе сравнивается с существующим состоянием |
| `MOD03_VAR12` | sensors | XDATA[0xF826] | Documented role (not a source symbol): Максимум selector 1; если до инкремента `F812=0`, инициализируется текущей выборкой, иначе сравнивается с существующим состоянием |
| `MOD03_VAR13` | sensors | IDATA[0x49] | TWAT |
| `MOD03_VAR14` | sensors | XDATA[0xF99B] | Documented role (not a source symbol): Reset-seeded state; позже используется как предыдущее состояние charge-model path |
| `MOD03_VAR15` | sensors | XDATA[0xF99A] | Documented role (not a source symbol): Соседняя публикация позднего model update |
| `MOD03_VAR16` | sensors | XDATA[0xF9C7] | Documented role (not a source symbol): Reset-seeded температура; baseline для modulo-256 delta текущей температуры в qualifier |
| `MOD03_VAR17` | sensors | XDATA[0xF9C8] | Documented role (not a source symbol): Копия преобразованного среднего selector 4, публикуемая вместе с `TWAT`; в контракте датчика это выходной snapshot, а не обратная связь алгоритма |
| `MOD03_VAR18` | sensors | XDATA[0xF99E] | Documented role (not a source symbol): Счётчик порогового monitor, reload constant 4 в исследованном пути |
| `MOD03_VAR19` | sensors | direct bits 0x1E and 0x26 | Documented role (not a source symbol): Защёлки выхода за нижний и верхний пороги соответственно: при нулевом счётчике нижняя ветвь устанавливает `0x1E` и очищает `0x26`, верхняя — наоборот; средний диапазон очищает обе |
| `MOD03_VAR20` | sensors | XDATA[0xF876..0xF877] and XDATA[0xF896..0xF897] (raw pressure pair published for diagnostics; filtered-pressure state pair; source labels at listing 0xE1EF and 0xE1FF) | Documented role (not a source symbol): raw pressure pair published for diagnostics; filtered-pressure state pair; source labels at listing `0xE1EF` and `0xE1FF` |
| `MOD03_VAR21` | sensors | XDATA[0xFF40] | Documented role (not a source symbol): Таблично преобразованный байт широкополосной ветви |
| `MOD03_VAR22` | sensors | IDATA[0x4D] | BASE_KNOCK |
| `MOD03_VAR23` | sensors | IDATA[0x74] (KNOCK_LO) and IDATA[0x75] (KNOCK_HI); event-time ADC7 residual pair: KNOCK_LO = max(ADDATH - MOD03_VAR22, 0), KNOCK_HI = 0; input is a separate ADC7 sample | KNOCK_LO; KNOCK_HI |
| `MOD03_VAR24` | sensors | XDATA[0xF8B3..0xF8B7] | Documented role (not a source symbol): Условный снимок P1/P4/P8/P5/P6 соответственно |
| `MOD03_VAR25` | sensors | XDATA[0xF9C9] | Documented role (not a source symbol): Однократная защёлка температурного квалификатора: устанавливается после двух строгих порогов; отдельно читается как gate очистки счётчиков в `CLR_ERROR_STATUS`, не является выходом драйвера |
| `MOD03_VAR26` | sensors | XDATA[0xF873] | Documented role (not a source symbol): Счётчик этапа синхронизации после запуска: reset-path изменяет/сбрасывает его по своим gates; selector-4 consumer сравнивает его с `CODE[0x60B5]` перед диагностикой диапазона. Это runtime-count, не физическая температурная величина |
| `MOD03_VAR27` | sensors | direct bit 0x1B | Documented role (not a source symbol): Взаимоисключающие внутренние флаги низкого/высокого результата selector-4 относительно калиброванного ADC-диапазона; этот producer задаёт их RAM-состояние, не DTC или pin output |
| `MOD03_VAR28` | sensors | direct bit 0x23 | Documented role (not a source symbol): Взаимоисключающие внутренние флаги низкого/высокого результата selector-4 относительно калиброванного ADC-диапазона; этот producer задаёт их RAM-состояние, не DTC или pin output |
| `MOD03_VAR29` | sensors | IDATA[0x7A].7 | DEV_FLAGS; RAM_7A |
| `MOD03_VAR30` | sensors | XDATA[0xFF3F] | Documented role (not a source symbol): Публикация результата `MOD03_TBL05[ADC(selector 0x59)]`; в закреплённом BIN все 256 ячеек равны `0x80 |
| `MOD03_VAR31` | sensors | XDATA[0xF827] | Documented role (not a source symbol): Базовая линия входа selector `0x01`; при reset загружается из `CODE[0x6067] |
| `MOD03_VAR32` | sensors | XDATA[0xF8B2] | Documented role (not a source symbol): Mirror baseline: адаптивная ветвь меняет вместе с `F827`, recovery-ветвь `Options.1` может шагать только его |
| `MOD03_VAR33` | sensors | XDATA[0xF824] | Documented role (not a source symbol): Последний throttle candidate; обновляется даже когда порог не разрешает запись в `THR_CODE |
| `MOD03_VAR34` | sensors | XDATA[0xF98C] | Documented role (not a source symbol): Нормализованное значение из event-time selector-1 пути; существуют и другие писатели |
| `MOD03_VAR35` | sensors | direct bit 0x1D | Documented role (not a source symbol): Внутренние защёлки низкого/высокого диапазона selector 1; при строгом `counter > 0x14` текущая устанавливается, противоположная очищается; до порога прежние состояния сохраняются; таблица описывает RAM-переходы |
| `MOD03_VAR36` | sensors | direct bit 0x25 | Documented role (not a source symbol): Внутренние защёлки низкого/высокого диапазона selector 1; при строгом `counter > 0x14` текущая устанавливается, противоположная очищается; до порога прежние состояния сохраняются; таблица описывает RAM-переходы |
| `MOD03_VAR37` | sensors | XDATA[0xF995] | Documented role (not a source symbol): Насыщающиеся low/high invalid-average counters; каждый считает свои окна с последнего допустимого среднего, смена направления не очищает счётчик противоположной стороны |
| `MOD03_VAR38` | sensors | XDATA[0xF996] | Documented role (not a source symbol): Насыщающиеся low/high invalid-average counters; каждый считает свои окна с последнего допустимого среднего, смена направления не очищает счётчик противоположной стороны |
| `MOD03_VAR39` | sensors | direct byte 0x52 | Documented role (not a source symbol): Рабочий throttle-код, используемый downstream-путём; диапазон ограничивается до 100 |
| `MOD03_VAR40` | sensors | XDATA[0xF950..0xF951] | Documented role (not a source symbol): 8.8 fixed-point фильтр raw selector `0x00`: reset seed `256*raw`, далее `Q_next=floor(Q*240/256)+16*raw`; старший байт — сглаженный код |
| `MOD03_VAR41` | sensors | XDATA[0xF9C3] | Documented role (not a source symbol): Общий 8-битный low/high debounce-счётчик без насыщения; valid sample или достижение `>=20` сбрасывает его, direction change сам по себе — нет |
| `MOD03_VAR42` | sensors | direct bits 0x18 and 0x20 | Documented role (not a source symbol): Low/high filtered-voltage state latches; latch одного направления очищает противоположный bit |
| `MOD03_VAR43` | sensors | XDATA[0xF978] | Documented role (not a source symbol): Нормализованный код после offset, Q7 scaling и насыщения; участвует в injector, heater-pause и dwell maps |
| `MOD03_VAR44` | sensors | XDATA[0xFA8D] | Documented role (not a source symbol): Counter отдельного raw selector-0 power caller-а; при `raw<=0x1A` доходит до 6, при большем raw сбрасывается |
| `MOD03_VAR45` | sensors | XDATA[0xF9B1] | Documented role (not a source symbol): Reset raw seed, затем предыдущее квантованное значение с выхода helper-а |
| `MOD03_VAR46` | sensors | XDATA[0xF9B2] | Documented role (not a source symbol): Reset threshold `(raw+0x0A) mod 256`; строгий порог кандидата |
| `MOD03_VAR47` | sensors | XDATA[0xF9B3..0xF9B4] | Documented role (not a source symbol): 16-битное состояние delta-аккумулятора; обновление modulo `2^16`, без насыщения |
| `MOD03_VAR48` | sensors | XDATA[0xF9B5] | Documented role (not a source symbol): Байтовый счётчик последовательного `candidate>F9B2`; сброс при неуспехе/gate skip, latch на 51-м проходе от нуля |
| `MOD03_VAR49` | sensors | XDATA[0xF9C2] | Documented role (not a source symbol): Общий status byte: диагностический путь устанавливает bit 2/3 по `P1.3`, не очищая противоположный; есть другие владельцы |
| `MOD03_VAR50` | sensors | XDATA[0xF5FF] (packed ADC request-2 result) | Documented role (not a source symbol): packed ADC request-2 result |
| `MOD03_VAR51` | sensors | XDATA[0xFAA8] (returned ADDATH snapshot) | Documented role (not a source symbol): returned `ADDATH` snapshot |
| `MOD03_VAR52` | sensors | XDATA[0xF811] (downstream smoothed state) | Documented role (not a source symbol): downstream smoothed state |
| `MOD03_VAR53` | sensors | XDATA[0xF8B8] (previous throttle position state) | Documented role (not a source symbol): previous throttle position state |
| `MOD03_VAR54` | sensors | XDATA[0xF87C] (отдельный счётчик последовательного перехода) | Documented role (not a source symbol): отдельный счётчик последовательного перехода |
| `MOD03_VAR55` | sensors | RAM_29.4 (защёлка raw-selector-квалификации) | RAM_29 |
| `MOD03_VAR56` | sensors | XDATA[0xF9A7].6 (бит, устанавливаемый при raw recovery) | Documented role (not a source symbol): бит, устанавливаемый при raw recovery |
| `MOD03_VAR57` | sensors | XDATA[0xF95B..0xF95C], внутренняя пара состояния power-transition, очищаемая при raw selector 0x00 recovery | Documented role (not a source symbol): Внутренняя пара состояния power-transition, очищаемая при восстановлении raw selector `0x00` после активной защёлки; контракт не назначает ей отдельный выход |
| `MOD03_VAR58` | sensors | XDATA[0xF964] (scaled selector-2 publication) | Documented role (not a source symbol): scaled selector-2 publication |
| `MOD03_VAR59` | sensors | XDATA[0xF9C1] (значение, передаваемое между RAM-state и PSM) | PSM |
| `MOD03_VAR60` | sensors | RAM_29.5 (последовательная защёлка main stop/wait route) | RAM_29 |
| `MOD03_VAR61` | sensors | XDATA[0xF804] (переиспользуемый цикл-счётчик) | Documented role (not a source symbol): переиспользуемый цикл-счётчик |
| `MOD03_VAR62` | sensors | XDATA[0xF9A7].4 (бит, очищаемый после первого stop-порога) | Documented role (not a source symbol): бит, очищаемый после первого stop-порога |
| `MOD03_VAR63` | sensors | XDATA[0xF9A8].6 (бит, очищаемый на финальном wait-пороге) | Documented role (not a source symbol): бит, очищаемый на финальном wait-пороге |
| `MOD03_VAR64` | sensors | XDATA[0xF8C2] (байт, очищаемый перед watchdog-serviced loop) | Documented role (not a source symbol): байт, очищаемый перед watchdog-serviced loop |
| `MOD03_VAR65` | sensors | direct byte 0x4E (индекс температурной таблицы; два известные writers ограничивают его диапазон 0..0x24) | Documented role (not a source symbol): индекс температурной таблицы; два известные writers ограничивают его диапазон `0..0x24` |
| `MOD03_VAR66` | sensors | IDATA[0xAB] (байт, устанавливаемый в 0xA5 перед terminal loop) | Documented role (not a source symbol): байт, устанавливаемый в `0xA5` перед terminal loop |
| `MOD08_VAR01` | start-idle | IDATA[0x2A].6 | RAM_2A |
| `MOD08_VAR02` | start-idle | IDATA[0x2A].5 | RAM_2A |
| `MOD08_VAR03` | start-idle | IDATA[0x2A].1 | RAM_2A |
| `MOD08_VAR04` | start-idle | XDATA[0xF887..0xF888] | Documented role (not a source symbol): Две температуры lookup-координаты, публикуются из `TWAT |
| `MOD08_VAR05` | start-idle | TWAT_RT (direct[0x4E]) | TWAT_RT |
| `MOD08_VAR06` | start-idle | RPM_RT (direct[0x57]) | RPM_RT |
| `MOD08_VAR07` | start-idle | XDATA[0xF89E] | Documented role (not a source symbol): Насыщаемый cycle counter |
| `MOD08_VAR08` | start-idle | XDATA[0xF829] | Documented role (not a source symbol): Period counter before/after ordered threshold tests |
| `MOD08_VAR09` | start-idle | XDATA[0xF89B..0xF89C] | Documented role (not a source symbol): Первая рассчитанная пара |
| `MOD08_VAR10` | start-idle | XDATA[0xF837..0xF838] | Documented role (not a source symbol): Вторая выбранная пара |
| `MOD08_VAR11` | start-idle | IDATA[0x2A].3 | RAM_2A |
| `MOD08_VAR12` | start-idle | XDATA[0xF872] | Documented role (not a source symbol): Byte, обнуляемый на fixed threshold |
| `MOD08_VAR13` | start-idle | IDATA[0x2A].4 | RAM_2A |
| `MOD08_VAR14` | start-idle | XDATA[0xF84A] | Documented role (not a source symbol): Целевой byte положения ХХ |
| `MOD08_VAR15` | start-idle | XDATA[0xF849] | Documented role (not a source symbol): Нижняя reference bound target |
| `MOD08_VAR16` | start-idle | XDATA[0xF847] | Documented role (not a source symbol): Условная верхняя bound/reference speed |
| `MOD08_VAR17` | start-idle | IDATA[0x2C].2 | RAM_2C |
| `MOD08_VAR18` | start-idle | bit address 0x5D (IDATA[0x2B].5) | RAM_2B |
| `MOD08_VAR19` | start-idle | XDATA[0xF97B], [0xF97A], [0xFA94], [0xFA96] | Documented role (not a source symbol): Четыре состояния, очищаемые caller-путём |
| `MOD08_VAR20` | start-idle | CODE[0x5F00].0 | Documented role (not a source symbol): Пропуск адаптера/выбор альтернативного actuator route |
| `MOD08_VAR21` | start-idle | direct[0x7A].5 | DEV_FLAGS; RAM_7A |
| `MOD08_VAR22` | start-idle | XDATA[0xF851..0xF855] | Documented role (not a source symbol): Byte counter and 16-bit accumulated sample window |
| `MOD08_VAR23` | start-idle | XDATA[0xFF48] | Documented role (not a source symbol): Входной sample byte; физическая величина не доказана |
| `MOD08_VAR24` | start-idle | XDATA[0xF8BE] | Documented role (not a source symbol): Saturating delay counter |
| `MOD08_VAR25` | start-idle | bit address 0x49 | Documented role (not a source symbol): State bit participating in adaptation gates |
| `MOD08_VAR26` | start-idle | direct[0x64] | USSM |
| `MOD08_VAR27` | start-idle | direct[0x65] | PSM |
| `MOD08_VAR28` | start-idle | direct[0x67] | RAM_67 |
| `MOD08_VAR29` | start-idle | direct[0x66] | RAM_66 |
| `MOD08_VAR30` | start-idle | P6.1, P6.2 | Documented role (not a source symbol): Candidate two-phase output bits; board load unqualified |
| `MOD08_VAR31` | start-idle | IDATA[0x2C].1 | RAM_2C |
| `MOD08_VAR32` | start-idle | CODE[0x5F01].6 | Documented role (not a source symbol): Suppresses learned-position publication when set |
| `MOD08_VAR33` | start-idle | direct bit 0x28.5 | Documented role (not a source symbol): Bypasses the stepper subroutine |
| `MOD08_VAR34` | start-idle | IDATA[0x2D].5 | RAM_2D |
| `MOD08_VAR35` | start-idle | XDATA[0xFF57].0 | Documented role (not a source symbol): Enables comparison of error against coolant-indexed threshold |
| `MOD08_VAR36` | start-idle | аппаратный bit address 0xF5 | Documented role (not a source symbol): Suppresses target publication when set |
| `MOD08_VAR37` | start-idle | XDATA[0xF84B] | Documented role (not a source symbol): Reference target compared with the current target |
| `MOD08_VAR38` | start-idle | TWAT (direct[0x49]) | TWAT |
| `MOD08_VAR39` | start-idle | RPM_XX (direct[0x53]) | RPM_XX |
| `MOD08_VAR40` | start-idle | RPM (direct[0x55]) | RPM |
| `MOD08_VAR41` | start-idle | XDATA[0xF8AF] | Documented role (not a source symbol): Индекс оборотов с верхним пределом `0x1F |
