# Автоматические каркасы функций — ожидает распределения по модулям

<!-- BEGIN GENERATED FUNCTION SKELETONS -->

> Автоматические каркасы из reset/vector CFG. Крупные функции при наличии конфигурации разделяются на адресные sub-spec-item; список branch-блоков и аппаратных ресурсов вычисляется по машинным индексам.

### `SPEC-reset-005` — Перезагрузка Timer 1 и публикация scheduler-запроса

- Function ID: `MOD00_FN061D`
- Entry: `0x061D`
- Tier: A
- Status: draft
- CFG branch scope: 0x061D..0x0658
- SFR/биты: ACC@0xE0, B@0xF0, DPH@0x83, DPL@0x82, EAL@0xAF, IEN0@0xA8, PSW@0xD0, TCON@0x88, TH1@0x8D, TL1@0x8B, TR1@0x8E
- Переменные: MOD00_VAR00@IDATA:0x00, MOD00_VAR25@IDATA:0x25, MOD00_VAR46@IDATA:0x46, MOD00_VAR4A@IDATA:0x4A
- Таблицы: —
- Вызовы: —
- Ветви CFG области: BB_061D -> 0x0637; BB_0637 -> 0x0658; BB_064A -> 0x0658; BB_0653 -> 0x0658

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

### `SPEC-reset-010` — Таймаут приёма UART и повторное разрешение приёма

- Function ID: `MOD00_FN061D`
- Entry: `0x061D`
- Tier: A
- Status: draft
- CFG branch scope: 0x0658..0x06BB
- SFR/биты: IEN3@0xBE, REN0@0x9C, S0CON@0x98, S0RELL@0xAA
- Переменные: MOD00_VAR2B@IDATA:0x2B, MOD00_VAR78@IDATA:0x78, MOD00_VAR79@IDATA:0x79, MOD00_VAR7A@IDATA:0x7A, MOD00_VAR7B@IDATA:0x7B, MOD00_VAR7C@IDATA:0x7C
- Таблицы: —
- Вызовы: 0x06B6→0xD8C9
- Ветви CFG области: BB_0658 -> 0x067E; BB_065B -> 0x0676; BB_065E -> 0x0676; BB_0661 -> 0x067B; BB_0676 -> 0x067B; BB_067B -> 0x06BB; BB_067E -> 0x06BB; BB_0686 -> 0x069C; BB_069C -> 0x06BB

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

### `SPEC-reset-011` — Таймированное обслуживание верхней группы P4.4–P4.7

- Function ID: `MOD00_FN061D`
- Entry: `0x061D`
- Tier: A
- Status: draft
- CFG branch scope: 0x06BB..0x071B
- SFR/биты: DIR4/P4@0xE8, bit4@0xEC, bit5@0xED, bit6@0xEE, bit7@0xEF
- Переменные: MOD00_VAR26@IDATA:0x26, MOD00_VAR7C@IDATA:0x7C
- Таблицы: —
- Вызовы: —
- Ветви CFG области: BB_06BB -> 0x070F; BB_06BE -> 0x06CA; BB_06C4 -> 0x070F; BB_06CA -> 0x06F4; BB_06D0 -> 0x070F; BB_06D8 -> 0x070F; BB_06DC -> 0x06E8; BB_06E8 -> 0x070F; BB_06F4 -> 0x070F; BB_0700 -> 0x0709; BB_070F -> 0x0772; BB_0712 -> 0x0772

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

### `SPEC-reset-012` — Обслуживание compare-выходов P4.0–P4.3

- Function ID: `MOD00_FN061D`
- Entry: `0x061D`
- Tier: A
- Status: draft
- CFG branch scope: 0x071B..0x0772
- SFR/биты: ACC@0xE0, CC1EN/CMEN@0xF6, DIR4/P4@0xE8, bit0@0xE0, bit0@0xE8, bit1@0xE1, bit1@0xE9, bit2@0xE2, bit2@0xEA, bit3@0xE3, bit3@0xEB
- Переменные: MOD00_VAR7C@IDATA:0x7C
- Таблицы: —
- Вызовы: —
- Ветви CFG области: BB_0718 -> 0x0754; BB_071E -> 0x0772; BB_0726 -> 0x0772; BB_072A -> 0x0736; BB_0736 -> 0x0740; BB_0740 -> 0x074A; BB_074A -> 0x0772; BB_0754 -> 0x0772; BB_075D -> 0x0766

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

### `SPEC-reset-013` — Управление шаговым РХХ в регуляторе холостого хода

- Function ID: `MOD00_FN061D`
- Entry: `0x061D`
- Tier: A
- Status: draft
- CFG branch scope: 0x0772..0x0837
- SFR/биты: ACC@0xE0, B@0xF0, DIR6/P6@0xFA, bit0@0xE0, bit1@0xE1, bit2@0xE2, bit7@0xE7
- Переменные: MOD00_VAR23@IDATA:0x23, MOD00_VAR24@IDATA:0x24, MOD00_VAR64@IDATA:0x64, MOD00_VAR65@IDATA:0x65, MOD00_VAR66@IDATA:0x66, MOD00_VAR67@IDATA:0x67
- Таблицы: AUTO_CODE_6137@0x6137 size?=5
- Вызовы: —
- Ветви CFG области: BB_0772 -> 0x0795; BB_0775 -> 0x0792; BB_077D -> 0x0784; BB_0781 -> 0x0795; BB_0784 -> 0x0798; BB_078B -> 0x079D; BB_0798 -> 0x079D; BB_079D -> 0x07B2; BB_079F -> 0x0795; BB_07A3 -> 0x07A8; BB_07A8 -> 0x07B1; BB_07B2 -> 0x07C1; BB_07C1 -> 0x07DB; BB_07C3 -> 0x07D1; BB_07D1 -> 0x07F3; BB_07DB -> 0x07EB; BB_07EB -> 0x07F3; BB_07F3 -> 0x0807; BB_0814 -> 0x0834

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

### `SPEC-reset-014` — Выборка АЦП и ветвь накопления суммы

- Function ID: `MOD00_FN061D`
- Entry: `0x061D`
- Tier: A
- Status: draft
- CFG branch scope: 0x0837..0x08AB
- SFR/биты: ACC@0xE0, ADCON0@0xD8, ADCON1@0xDC, ADDATH@0xD9, ADDATL@0xDA, B@0xF0, BSY@0xDC, DPH@0x83, EAL@0xAF, IEN0@0xA8, bit4@0xE4
- Переменные: MOD00_VAR24@IDATA:0x24, MOD00_VAR30@IDATA:0x30, MOD00_VAR31@IDATA:0x31, MOD00_VAR32@IDATA:0x32, MOD00_VAR56@IDATA:0x56
- Таблицы: AUTO_CODE_A358@0xA358 size?=512
- Вызовы: —
- Ветви CFG области: BB_0837 -> 0x08B2; BB_083C -> 0x087D; BB_083F -> 0x084B; BB_0852 -> 0x0852; BB_0855 -> 0x084D; BB_0885 -> 0x0885; BB_0888 -> 0x087F; BB_088D -> 0x08A9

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

### `SPEC-reset-015` — ШИМ, счётчики переходов и завершение прерывания

- Function ID: `MOD00_FN061D`
- Entry: `0x061D`
- Tier: A
- Status: draft
- CFG branch scope: 0x08AB..0x08F1
- SFR/биты: ACC@0xE0, B@0xF0, DIR3/P3@0xB0, DIR5/P5@0xF8, DPH@0x83, DPL@0x82, EAL@0xAF, IEN0@0xA8, PSW@0xD0, T1@0xB5, TCON@0x88, TF1@0x8F, bit2@0xFA
- Переменные: MOD00_VAR00@IDATA:0x00, MOD00_VAR23@IDATA:0x23, MOD00_VAR31@IDATA:0x31, MOD00_VAR32@IDATA:0x32, MOD00_VAR76@IDATA:0x76
- Таблицы: —
- Вызовы: —
- Ветви CFG области: BB_08B2 -> 0x08BA; BB_08B5 -> 0x08BA; BB_08BA -> 0x08C9; BB_08CC -> 0x08DD; BB_08CF -> 0x08D4; BB_08DF -> 0x08F0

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
