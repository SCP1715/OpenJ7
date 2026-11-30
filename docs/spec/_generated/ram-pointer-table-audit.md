# RAM response pointer-table audit

Status: **PASS**; call sites: 7/7; tables: 6; source/BIN matches: True.
Initial `SP=0xC3`; stack-window start: `0xC4`; selected-list targets in that window: none; all targets below stack: True.

Source SHA-256: `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`  
Reference BIN SHA-256: `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`  
RAM-owner audit SHA-256: `6DF710CB1C4AE31FE28A9980E5D256B2DDA681AE9AAE47072AC6D35B22414FAB`

## Tables

| Table | Length incl. NUL | Source/BIN | Max IDATA target | Stack-window targets | Caller sites |
|---:|---:|---|---:|---|---|
| `0xBAD0` | 12 | match | `0x75` | none | `j7es.asm:19009` |
|  |  | source `4E 57 5E 2A 6D 6B 2D 59 5C 74 75 00`<br>BIN `4E 57 5E 2A 6D 6B 2D 59 5C 74 75 00` |  |  |  |
| `0xBB1E` | 27 | match | `0xAF` | none | `j7es.asm:18961`, `j7es.asm:18995` |
|  |  | source `2B 2C 93 5B 23 24 25 5F 49 61 4C 52 55 53 38 39 64 65 6F 4D 62 AC AD AE AF 74 00`<br>BIN `2B 2C 93 5B 23 24 25 5F 49 61 4C 52 55 53 38 39 64 65 6F 4D 62 AC AD AE AF 74 00` |  |  |  |
| `0xBB63` | 8 | match | `0x62` | none | `j7es.asm:18978` |
|  |  | source `2C 49 61 52 38 39 62 00`<br>BIN `2C 49 61 52 38 39 62 00` |  |  |  |
| `0xBB7B` | 17 | match | `0x6F` | none | `j7es.asm:17359` |
|  |  | source `20 21 2B 2C 5B 23 24 25 49 61 52 55 53 64 65 6F 00`<br>BIN `20 21 2B 2C 5B 23 24 25 49 61 52 55 53 64 65 6F 00` |  |  |  |
| `0xBBAA` | 12 | match | `0x6F` | none | `j7es.asm:17407` |
|  |  | source `20 21 2B 2C 49 61 52 55 53 65 6F 00`<br>BIN `20 21 2B 2C 49 61 52 55 53 65 6F 00` |  |  |  |
| `0xBBCE` | 2 | match | `0x74` | none | `j7es.asm:17455` |
|  |  | source `74 00`<br>BIN `74 00` |  |  |  |

## IDATA byte membership

| IDATA byte | Source aliases | Lists containing byte |
|---:|---|---|
| `0x20` | `Hardware` | `0xBB7B`, `0xBBAA` |
| `0x21` | `Options` | `0xBB7B`, `0xBBAA` |
| `0x23` | `RAM_23` | `0xBB1E`, `0xBB7B` |
| `0x24` | `RAM_24` | `0xBB1E`, `0xBB7B` |
| `0x25` | `RAM_25` | `0xBB1E`, `0xBB7B` |
| `0x2A` | `RAM_2A` | `0xBAD0` |
| `0x2B` | `RAM_2B` | `0xBB1E`, `0xBB7B`, `0xBBAA` |
| `0x2C` | `RAM_2C` | `0xBB1E`, `0xBB63`, `0xBB7B`, `0xBBAA` |
| `0x2D` | `RAM_2D` | `0xBAD0` |
| `0x38` | `RAM_38` | `0xBB1E`, `0xBB63` |
| `0x39` | `RAM_39` | `0xBB1E`, `0xBB63` |
| `0x49` | `TWAT` | `0xBB1E`, `0xBB63`, `0xBB7B`, `0xBBAA` |
| `0x4C` | `RAM_4C` | `0xBB1E` |
| `0x4D` | `BASE_KNOCK` | `0xBB1E` |
| `0x4E` | `TWAT_RT` | `0xBAD0` |
| `0x52` | `THR_CODE` | `0xBB1E`, `0xBB63`, `0xBB7B`, `0xBBAA` |
| `0x53` | `RPM_XX` | `0xBB1E`, `0xBB7B`, `0xBBAA` |
| `0x55` | `RPM` | `0xBB1E`, `0xBB7B`, `0xBBAA` |
| `0x57` | `RPM_RT` | `0xBAD0` |
| `0x59` | `LAUNCH_UOZ_OFFSET` | `0xBAD0` |
| `0x5B` | `RAM_5B` | `0xBB1E`, `0xBB7B` |
| `0x5C` | `GBC_RT` | `0xBAD0` |
| `0x5E` | `RPM_THR_3D_RT` | `0xBAD0` |
| `0x5F` | `RPM_GBC_3D_RT` | `0xBB1E` |
| `0x61` | `ALF_2` | `0xBB1E`, `0xBB63`, `0xBB7B`, `0xBBAA` |
| `0x62` | `UOZXX_1` | `0xBB1E`, `0xBB63` |
| `0x64` | `USSM` | `0xBB1E`, `0xBB7B` |
| `0x65` | `PSM` | `0xBB1E`, `0xBB7B`, `0xBBAA` |
| `0x6B` | `RAM_6B` | `0xBAD0` |
| `0x6D` | `DELTA_RPM_XX` | `0xBAD0` |
| `0x6F` | `RAM_6F` | `0xBB1E`, `0xBB7B`, `0xBBAA` |
| `0x74` | `KNOCK_LO` | `0xBAD0`, `0xBB1E`, `0xBBCE` |
| `0x75` | `KNOCK_HI` | `0xBAD0` |
| `0x93` | — | `0xBB1E` |
| `0xAC` | — | `0xBB1E` |
| `0xAD` | — | `0xBB1E` |
| `0xAE` | — | `0xBB1E` |
| `0xAF` | — | `0xBB1E` |

## Ограничения

- This audit resolves literal R3:R4 table pointers at source call sites and compares their NUL-terminated DB lists with the selected BIN.
- It proves source/listing consistency for the pinned inputs, not natural request reachability, external wire delivery, or the meaning of every returned RAM byte.
- Only the six statically selected OLT_DIAG_REQUEST RAM lists are inventoried; computed or dynamically generated pointer lists require separate evidence.
