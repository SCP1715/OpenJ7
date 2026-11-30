# Автоматические каркасы функций — ожидает распределения по модулям

<!-- BEGIN GENERATED FUNCTION SKELETONS -->

> Автоматические каркасы из reset/vector CFG. Крупные функции при наличии конфигурации разделяются на адресные sub-spec-item; список branch-блоков и аппаратных ресурсов вычисляется по машинным индексам.

### `SPEC-reset-016` — Вход в Launch и ограничение оборотов по времени движения

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0x2141..0x2198
- SFR/биты: B@0xF0, DPH@0x83, DPL@0x82
- Переменные: MOD00_VAR21@IDATA:0x21, MOD00_VAR4A@IDATA:0x4A
- Таблицы: AUTO_CODE_6075@0x6075 size?=1, AUTO_CODE_7AA7@0x7AA7 size?=32
- Вызовы: —
- Ветви CFG области: BB_2141 -> 0x215C; BB_2144 -> 0x215C; BB_2147 -> 0x2155; BB_2155 -> 0x2165; BB_2165 -> 0x215F; BB_216A -> 0x216F; BB_2174 -> 0x2187; BB_218D -> 0x2196; BB_2196 -> 0x219A

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

---

### `SPEC-reset-017` — Инициализация датчиков и стартовых рабочих состояний

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0x1C3D..0x20A5
- SFR/биты: ACC@0xE0, B@0xF0, DIR6/P6@0xFA, DPL@0x82, ET1@0xAB, EX0@0xA8, EX1@0xAA, IEN0@0xA8, IEN1@0xB8, SWDT@0xBE, TCON@0x88, TH1@0x8D, TL1@0x8B, TR1@0x8E, WDT@0xAE, bit0@0xE0, bit1@0xE1, bit6@0xE6, bit7@0xE7, bit7@0xF7
- Переменные: MOD00_VAR25@IDATA:0x25, MOD00_VAR26@IDATA:0x26, MOD00_VAR27@IDATA:0x27, MOD00_VAR28@IDATA:0x28, MOD00_VAR2A@IDATA:0x2A, MOD00_VAR3C@IDATA:0x3C, MOD00_VAR3D@IDATA:0x3D, MOD00_VAR3E@IDATA:0x3E, MOD00_VAR3F@IDATA:0x3F, MOD00_VAR46@IDATA:0x46, MOD00_VAR49@IDATA:0x49, MOD00_VAR4B@IDATA:0x4B, MOD00_VAR4E@IDATA:0x4E, MOD00_VAR50@IDATA:0x50, MOD00_VAR52@IDATA:0x52, MOD00_VAR5A@IDATA:0x5A, MOD00_VAR60@IDATA:0x60, MOD00_VAR61@IDATA:0x61, MOD00_VAR66@IDATA:0x66, MOD00_VAR67@IDATA:0x67, MOD00_VAR6E@IDATA:0x6E, MOD00_VAR6F@IDATA:0x6F
- Таблицы: AUTO_CODE_5F71@0x5F71 size?=1, AUTO_CODE_5F86@0x5F86 size?=1, AUTO_CODE_5FA6@0x5FA6 size?=1, AUTO_CODE_5FF8@0x5FF8 size?=1, AUTO_CODE_5FF9@0x5FF9 size?=4, AUTO_CODE_6061@0x6061 size?=1, AUTO_CODE_6067@0x6067 size?=1, AUTO_CODE_6068@0x6068 size?=1, AUTO_CODE_606A@0x606A size?=1, AUTO_CODE_608D@0x608D size?=1, AUTO_CODE_609C@0x609C size?=1, AUTO_CODE_60A4@0x60A4 size?=1, AUTO_CODE_60BA@0x60BA size?=1, AUTO_CODE_60BB@0x60BB size?=1, AUTO_CODE_60BC@0x60BC size?=1, AUTO_CODE_60BD@0x60BD size?=1, AUTO_CODE_60BF@0x60BF size?=1, AUTO_CODE_60CF@0x60CF size?=1, AUTO_CODE_60D1@0x60D1 size?=1, AUTO_CODE_60DE@0x60DE size?=1, AUTO_CODE_87E4@0x87E4 size?=39, AUTO_CODE_8F71@0x8F71 size?=39
- Вызовы: 0x1E8D→0xAEB4, 0x1E9C→0xAE94, 0x1EC3→0xD0FF, 0x1EC6→0xB507, 0x1EE2→0xAE83, 0x1EF9→0xB08E, 0x1F67→0xE290, 0x1F73→0xAE83, 0x1FAC→0xAE83, 0x200B→0xB148, 0x202D→0xAE83
- Ветви CFG области: BB_1C3D -> 0x1E89; BB_1E90 -> 0x1EA3; BB_1EA3 -> 0x1EB7; BB_1EAF -> 0x1EC6; BB_1EBE -> 0x1EBE; BB_1EFC -> 0x1F03; BB_1F03 -> 0x1F1D; BB_1F1D -> 0x1F24; BB_1F24 -> 0x1F2C; BB_1F2C -> 0x1F30; BB_1F30 -> 0x1F46; BB_1F46 -> 0x1F4A; BB_1F4A -> 0x1F55; BB_1F55 -> 0x1F59; BB_1F76 -> 0x1F9C; BB_1F83 -> 0x1F9E; BB_1FAF -> 0x1FC8; BB_1FC8 -> 0x1FDB; BB_1FCA -> 0x1FD5; BB_1FD5 -> 0x1FDB; BB_1FE2 -> 0x1FF1; BB_1FF1 -> 0x2000; BB_200E -> 0x204B; BB_2030 -> 0x204B; BB_2036 -> 0x204B; BB_204B -> 0x207A; BB_2062 -> 0x2074; BB_207A -> 0x20AB; BB_209C -> 0x20AB

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

---

### `SPEC-reset-018` — Выбор режима compare и admission первого foreground-прохода

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0x20C7..0x2141
- SFR/биты: ACC@0xE0, CC4EN@0xC9, COMSETH@0xA2, COMSETL@0xA1, DIR5/P5@0xF8, DPL@0x82, EAL@0xAF, EX6@0xBD, IEN0@0xA8, IEN1@0xB8, IEN2@0x9A, SWDT@0xBE, WDT@0xAE, bit0@0xE0, bit1@0xF9, bit2@0xFA
- Переменные: MOD00_VAR25@IDATA:0x25, MOD00_VAR27@IDATA:0x27, MOD00_VAR28@IDATA:0x28, MOD00_VAR4A@IDATA:0x4A, MOD00_VAR68@IDATA:0x68, MOD00_VAR69@IDATA:0x69
- Таблицы: AUTO_CODE_5F00@0x5F00 size?=1, AUTO_CODE_605C@0x605C size?=1
- Вызовы: 0x20D8→0x49D1, 0x2105→0xB238, 0x213E→0xE7C5
- Ветви CFG области: BB_20C7 -> 0x20FC; BB_212D -> 0x212D

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

---

### `SPEC-reset-019` — Ранний reset-пролог и очистка внутренней памяти

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0x18E4..0x1C16
- SFR/биты: ACC@0xE0, ADCON0@0xD8, ADCON1@0xDC, ADDATH@0xD9, ADDATL@0xDA, ARCON@0xEF, B@0xF0, CAFR/CMSEL@0xF7, CC1EN/CMEN@0xF6, CC1H0/CMH0@0xD3, CC1H1/CMH1@0xD5, CC1H2/CMH2@0xD7, CC1H3/CMH3@0xE3, CC1H4/CMH4@0xE5, CC1H5/CMH5@0xE7, CC1H6/CMH6@0xF3, CC1H7/CMH7@0xF5, CC1L0/CML0@0xD2, CC1L1/CML1@0xD4, CC1L2/CML2@0xD6, CC1L3/CML3@0xE2, CC1L4/CML4@0xE4, CC1L5/CML5@0xE6, CC1L6/CML6@0xF2, CC1L7/CML7@0xF4, CC4EN@0xC9, CCEN@0xC1, CCH1@0xC3, CCH2@0xC5, CCH3@0xC7, CCH4@0xCF, CCL1@0xC2, CCL2@0xC4, CCL3@0xC6, CCL4@0xCE, CRCH@0xCB, CRCL@0xCA, CT1CON@0xBC, CT1RELH/CTRELH@0xDF, CT1RELL/CTRELL@0xDE, CTCON@0xE1, DIR0/P0@0x80, DIR1/P1@0x90, DIR2/P2@0xA0, DIR3/P3@0xB0, DIR4/P4@0xE8, DIR5/P5@0xF8, DIR6/P6@0xFA, DIR9/P9@0xF9, DPH@0x83, DPL@0x82, EAL@0xAF, EX1@0xAA, EX2@0xB9, IEN0@0xA8, IEN1@0xB8, IEN3@0xBE, IP0@0xA9, IP1@0xB9, IT0@0x88, IT1@0x8A, PCON@0x87, PRSC@0xB4, PSW@0xD0, S0BUF@0x99, S0CON@0x98, S1BUF@0x9C, SP@0x81, SWDT@0xBE, SYSCON@0xB1, T2CON@0xC8, TCON@0x88, TH0@0x8C, TH1@0x8D, TH2@0xCD, TL0@0x8A, TL1@0x8B, TL2@0xCC, TMOD@0x89, WDT@0xAE, WDTREL@0x86, bit1@0xE1, bit1@0xF9, bit2@0xE2, bit5@0x95, bit6@0xE6
- Переменные: MOD00_VAR01@IDATA:0x01, MOD00_VAR22@IDATA:0x22, MOD00_VAR23@IDATA:0x23, MOD00_VAR24@IDATA:0x24, MOD00_VAR25@IDATA:0x25, MOD00_VAR2D@IDATA:0x2D
- Таблицы: AUTO_CODE_5F00@0x5F00 size?=1, AUTO_CODE_5F50@0x5F50 size?=1, AUTO_CODE_5F51@0x5F51 size?=1, AUTO_CODE_5F53@0x5F53 size?=1, AUTO_CODE_5F54@0x5F54 size?=1, AUTO_CODE_5F9C@0x5F9C size?=1, AUTO_CODE_5F9D@0x5F9D size?=1, AUTO_CODE_5F9E@0x5F9E size?=1, AUTO_CODE_5F9F@0x5F9F size?=1, AUTO_CODE_609D@0x609D size?=1, AUTO_CODE_60E6@0x60E6 size?=1, AUTO_CODE_60E7@0x60E7 size?=1
- Вызовы: 0x193A→0x4735, 0x1968→0xC0E6, 0x196B→0xC0E6, 0x1970→0xE80F, 0x1A74→0xBFD6, 0x1AB6→0xAFA4, 0x1AE2→0xE7C5, 0x1B77→0xAF08, 0x1B87→0xAF91, 0x1B8A→0xAF7A, 0x1BB6→0x47CE, 0x1BB9→0x479D, 0x1BBE→0x479D, 0x1BCA→0x47CE, 0x1BCD→0x479D, 0x1BD2→0x479D, 0x1BDE→0x47CE, 0x1BE1→0x479D, 0x1BE6→0x479D, 0x1BF2→0x47CE, 0x1BF5→0x479D, 0x1BFA→0x479D, 0x1C08→0x47CE, 0x1C0B→0x479D
- Ветви CFG области: BB_18E4 -> 0x18EE; BB_18EE -> 0x1929; BB_193D -> 0x1968; BB_1959 -> 0x1961; BB_1993 -> 0x1993; BB_1999 -> 0x1999; BB_199F -> 0x1A6E; BB_1A64 -> 0x1A6E; BB_1A77 -> 0x1A81; BB_1A81 -> 0x1AC1; BB_1A8F -> 0x1A8F; BB_1AA2 -> 0x1AA2; BB_1AB9 -> 0x1AC1; BB_1ACA -> 0x1ACA; BB_1AD2 -> 0x1AD2; BB_1B7A -> 0x1B83; BB_1B8D -> 0x1BA4

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

---

### `SPEC-reset-020` — Проверка OpenOLT, инициализация XDATA и выбор ROM-ID

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0xDF24..0xDFB8
- SFR/биты: ACC@0xE0, B@0xF0, DIR3/P3@0xB0, DIR6/P6@0xFA, DPH@0x83, DPL@0x82, DPSEL@0x92, EAL@0xAF, IEN0@0xA8, IEN1@0xB8, INT0@0xB2, IP0@0xA9, IP1@0xB9, SP@0x81, SWDT@0xBE, SYSCON@0xB1, WDT@0xAE, bit0@0xE0, bit6@0xE6
- Переменные: MOD00_VAR00@IDATA:0x00, MOD00_VAR01@IDATA:0x01
- Таблицы: AUTO_CODE_0000@0x0000 size?=24272, AUTO_CODE_5F03@0x5F03 size?=4, AUTO_CODE_F3F8@0xF3F8 size?=None
- Вызовы: 0xDFA5→0xDDC2
- Ветви CFG области: BB_DF24 -> 0xDF75; BB_DF38 -> 0xDF75; BB_DF40 -> 0xDF75; BB_DF57 -> 0xDF62; BB_DF62 -> 0xDF57; BB_DF68 -> 0xDF72; BB_DF75 -> 0xDFA2; BB_DF90 -> 0xDF90; BB_DFA8 -> 0xDFBA; BB_DFB5 -> 0xDFB5

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

---

### `SPEC-reset-021` — Опрос готовности ADC для HIP9011

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0x1C16..0x1C21
- SFR/биты: ADCON0@0xD8, ADDATH@0xD9, BSY@0xDC
- Переменные: —
- Таблицы: —
- Вызовы: —
- Ветви CFG области: BB_1C16 -> 0x1C16; BB_1C19 -> 0x1C1E; BB_1C1E -> 0x1C22

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

---

### `SPEC-reset-022` — Допуск чтения ДАД и диагностической реакции

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0x219E..0x21CA
- SFR/биты: ACC@0xE0, B@0xF0, bit1@0xE1, bit2@0xE2, bit4@0xE4
- Переменные: MOD00_VAR24@IDATA:0x24, MOD00_VAR27@IDATA:0x27
- Таблицы: AUTO_CODE_5F00@0x5F00 size?=1, AUTO_CODE_5F02@0x5F02 size?=1
- Вызовы: 0x21BD→0xAE83, 0x21C6→0xE156
- Ветви CFG области: BB_219A -> 0x21CF; BB_21A1 -> 0x21CF; BB_21AC -> 0x21CC; BB_21AF -> 0x21BD; BB_21C9 -> 0x21C4

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

---

### `SPEC-reset-023` — Выбор источника оборотов для ветви наполнения по дросселю

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0x2551..0x2581
- SFR/биты: ACC@0xE0, B@0xF0, bit0@0xE0, bit0@0xF0, bit5@0xE5
- Переменные: MOD00_VAR5E@IDATA:0x5E, MOD00_VAR6A@IDATA:0x6A
- Таблицы: AUTO_CODE_5F01@0x5F01 size?=1
- Вызовы: 0x2557→0xB00A, 0x2565→0xAECA
- Ветви CFG области: BB_253B -> 0x2557; BB_2568 -> 0x2576; BB_2576 -> 0x2589

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

---

### `SPEC-reset-024` — Выбор CODE/XDATA-источника в точках RAM-захвата

- Function ID: `MOD00_FNDF24`
- Entry: `0xDF24`
- Tier: A
- Status: draft
- CFG branch scope: 0x2174..0x217D; 0x2525..0x252C; 0x2E88..0x2E8F; 0x2EA2..0x2EB1; 0x31CA..0x31D1; 0x336D..0x337C; 0x3391..0x3398; 0x3515..0x3526; 0x35B2..0x35C5; 0x3BD4..0x3BDF
- SFR/биты: ACC@0xE0, B@0xF0
- Переменные: MOD00_VAR4E@IDATA:0x4E, MOD00_VAR57@IDATA:0x57, MOD00_VAR5C@IDATA:0x5C
- Таблицы: AUTO_CODE_6F9D@0x6F9D size?=39
- Вызовы: —
- Ветви CFG области: BB_2174 -> 0x2187; BB_2525 -> 0x2535; BB_2E88 -> 0x2E99; BB_2EA2 -> 0x2EBB; BB_31CA -> 0x31DB; BB_336D -> 0x3386; BB_3391 -> 0x33A2; BB_3515 -> 0x352F; BB_35B2 -> 0x35CF; BB_3BD4 -> 0x3BE8

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Требуется заполнить семантически в пакете соответствующего модуля.<!-- SEMANTIC:vectors:END -->

<!-- END GENERATED FUNCTION SKELETONS -->
