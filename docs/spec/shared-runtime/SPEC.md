# Shared runtime — function contracts

---
id: SPEC-shared-runtime-001
module: shared-runtime
tier: A-helper
status: reviewed
address_bin: 0xAEF0
address_listing: 0xAEF0
source_file: j7es.asm
reference_name: MIN_R1R0_R3R2
openj7_name: MOD00_FNAEF0
parent: null
depends_on: []
sfrs: []
vars: []
tables: []
---

### `SPEC-shared-runtime-001` — общий вычислительный узел 0xAEF0

- Function ID: `MOD00_FNAEF0`
- Entry: `0xAEF0`
- Tier: A-helper
- Complexity: complex
- Status: reviewed
- CFG branch scope: `0xAEF0..0xAEFC`
- Входы/выходы машинного профиля: внешние прямые чтения/записи не выявлены.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xAEF0` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: внешние прямые чтения/записи не выявлены. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Сравнить без знака входные 16-битные пары `R3:R2` и `R1:R0`. `BR-001`: условие `R3:R2 ≥ R1:R0`; taken → `возврат`; fallthrough → `шаг 2`. Побочные эффекты: изменяются `A` и флаг переноса; входные пары пока сохраняются.
2. Если `R3:R2 < R1:R0`, скопировать `R2` в `R0`, а `R3` в `R1`. Побочные эффекты: выходная пара `R1:R0` заменяется меньшим значением; RAM, XDATA, порты и таблицы не меняются.
3. Вернуть управление вызывающему коду. Побочные эффекты: числовой результат остаётся в `R1:R0`; стековый адрес возврата снимается со стека.
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 11/11 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
2 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNAEF0-BB_AEF0-TAKEN`, `CFG-MOD00_FNAEF0-BB_AEF0-FALLTHROUGH`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xaef0 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNAEF0-BB_AEF0-TAKEN`, `CFG-MOD00_FNAEF0-BB_AEF0-FALLTHROUGH`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:12493-12505`.
- Listing evidence: pinned ASEM listing, lines `34539-34551`, PC `0xAEF0`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `11/11` instruction-byte matches.

---
id: SPEC-shared-runtime-002
module: shared-runtime
tier: A-helper
status: reviewed
address_bin: 0xAFE2
address_listing: 0xAFE2
source_file: j7es.asm
reference_name: GET_2D_VALUE
openj7_name: MOD00_FNAFE2
parent: null
depends_on: []
sfrs: ["B"]
vars: ["чтение CODE через MOVC"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-002` — общий вычислительный узел 0xAFE2

- Function ID: `MOD00_FNAFE2`
- Entry: `0xAFE2`
- Tier: A-helper
- Complexity: complex
- Status: reviewed
- CFG branch scope: `0xAFE2..0xB00A`
- Входы/выходы машинного профиля: чтение: B(0xF0); запись: B(0xF0); косвенный доступ: чтение CODE через MOVC.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xAFE2` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0); запись: B(0xF0); косвенный доступ: чтение CODE через MOVC. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Разложить координату R2 на индекс i=R2>>3 и долю f=(R2 AND 7)×32. BR-001: условие: если f=0, taken → шаг 2; иначе fallthrough → шаг 3. Побочные эффекты: индекс и доля вычисляются без записи таблицы.
2. Прочитать CODE[DPTR+i] и вернуть байт без интерполяции. Побочные эффекты: читается одна ячейка CODE.
3. Прочитать соседние CODE[DPTR+i] и CODE[DPTR+i+1], вычислить floor((v[i]×(256−f)+v[i+1]×f)/256) и вернуть результат. Побочные эффекты: читаются две ячейки CODE; RAM/XDATA не изменяются.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

1. Блок `BB_AFE2` (0xAFE2..0xAFF0): 0xAFE2: MOV A,R2; 0xAFE3: SWAP A; 0xAFE4: RL A; 0xAFE5: ANL A,#0x1F; 0xAFE7: MOV R3,A; 0xAFE8: MOV A,R2; 0xAFE9: SWAP A; 0xAFEA: RL A; 0xAFEB: ANL A,#0xE0; 0xAFED: MOV R2,A; 0xAFEE: JNZ 0xAFF3. `BR-001`: условие `ACC≠0`; если истинно, taken → `0xAFF3`; иначе, fallthrough → `0xAFF0`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
2. Блок `BB_AFF0` (0xAFF0..0xAFF3): 0xAFF0: MOV A,R3; 0xAFF1: MOVC A,@A+DPTR; 0xAFF2: RET . Побочные эффекты: чтение CODE через MOVC.
3. Блок `BB_AFF3` (0xAFF3..0xB00A): 0xAFF3: MOV 0xF0,R2; 0xAFF5: MOV A,R3; 0xAFF6: INC A; 0xAFF7: MOVC A,@A+DPTR; 0xAFF8: MUL AB; 0xAFF9: MOV R0,A; 0xAFFA: MOV R1,0xF0; 0xAFFC: MOV A,R2; 0xAFFD: CPL A; 0xAFFE: INC A; 0xAFFF: MOV 0xF0,A; 0xB001: MOV A,R3; 0xB002: MOVC A,@A+DPTR; 0xB003: MUL AB; 0xB004: ADD A,R0; 0xB005: MOV R0,A; 0xB006: MOV A,R1; 0xB007: ADDC A,0xF0; 0xB009: RET . Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC.

<!-- SEMANTIC:trace:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 33/33 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
2 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNAFE2-BB_AFE2-TAKEN`, `CFG-MOD00_FNAFE2-BB_AFE2-FALLTHROUGH`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xafe2 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNAFE2-BB_AFE2-TAKEN`, `CFG-MOD00_FNAFE2-BB_AFE2-FALLTHROUGH`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:12852-12887`.
- Listing evidence: pinned ASEM listing, lines `34954-34989`, PC `0xAFE2`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `33/33` instruction-byte matches.

---
id: SPEC-shared-runtime-003
module: shared-runtime
tier: A-helper
status: reviewed
address_bin: 0xB123
address_listing: 0xB123
source_file: j7es.asm
reference_name: code_AF7B
openj7_name: MOD00_FNB123
parent: null
depends_on: []
sfrs: ["B"]
vars: ["чтение CODE через MOVC"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-003` — общий вычислительный узел 0xB123

- Function ID: `MOD00_FNB123`
- Entry: `0xB123`
- Tier: A-helper
- Complexity: complex
- Status: reviewed
- CFG branch scope: `0xB123..0xB148`
- Входы/выходы машинного профиля: чтение: B(0xF0); запись: B(0xF0); косвенный доступ: чтение CODE через MOVC.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB123` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0); запись: B(0xF0); косвенный доступ: чтение CODE через MOVC. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Использовать старшую тетраду входного `A` как индекс двух соседних байтов таблицы CODE по базе `DPTR`; сохранить первый байт и вычислить разность `x0−x1`. Побочные эффекты: читаются две ячейки CODE, сохраняются промежуточные `R0/R1` и рабочий байт `B`; таблица не меняется.
2. Умножить младшую тетраду входного `A`, сдвинутую в старшую половину байта, на входной `B`; затем получить пороговый кандидат `x1−0x14`. Побочные эффекты: `B` получает старший байт произведения, `A` — кандидат после вычитания; рабочие флаги обновляются.
3. `BR-001`: условие `x1 ≥ 0x14`; taken → `шаг 5`; fallthrough → `шаг 4`. Побочные эффекты: проверяются результат и флаг переноса; таблицы и внешняя память не меняются.
4. Выдать насыщенный нижней границей результат `A=0`. Побочные эффекты: только выходной `A` заменяется нулём; `B` сохраняет старший байт произведения.
5. Вернуть управление вызывающему коду с результатами в `A` и `B`. Побочные эффекты: стековый адрес возврата снимается со стека; RAM/XDATA не изменяются.
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 26/26 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
2 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNB123-BB_B123-TAKEN`, `CFG-MOD00_FNB123-BB_B123-FALLTHROUGH`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xb123 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNB123-BB_B123-TAKEN`, `CFG-MOD00_FNB123-BB_B123-FALLTHROUGH`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:13152-13179`.
- Listing evidence: pinned ASEM listing, lines `35294-35321`, PC `0xB123`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `26/26` instruction-byte matches.

---
id: SPEC-shared-runtime-004
module: shared-runtime
tier: A-helper
status: reviewed
address_bin: 0xB7D1
address_listing: 0xB7D1
source_file: j7es.asm
reference_name: code_B6AB
openj7_name: MOD00_FNB7D1
parent: null
depends_on: []
sfrs: []
vars: []
tables: []
---

### `SPEC-shared-runtime-004` — общий вычислительный узел 0xB7D1

- Function ID: `MOD00_FNB7D1`
- Entry: `0xB7D1`
- Tier: A-helper
- Complexity: medium
- Status: reviewed
- CFG branch scope: `0xB7D1..0xB7ED`
- Входы/выходы машинного профиля: внешние прямые чтения/записи не выявлены.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB7D1` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: внешние прямые чтения/записи не выявлены. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Сложить младшие входные компоненты и перенести переполнение в старшую пару. Побочные эффекты: обновляются рабочие `A`, `R1`, `R2` и флаг переноса; внешняя память не меняется.
2. Вычесть из составленной пары входную поправку `R3`, распространив заём в старшую часть. Побочные эффекты: промежуточная разность сохраняется в `R1:R2`, обновляются арифметические флаги.
3. Добавить округление `0x08` к младшей части результата и перенести переполнение в старшую. Побочные эффекты: младшая компонента находится в `R3`, старшая — в `R2`.
4. Упаковать значащие старшие тетрады двух компонент в выходной байт `A` и вернуть управление. Побочные эффекты: возвращается упакованный результат в `A`; стековый адрес возврата снимается со стека.
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 22/22 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
3 measured reference-BIN vector(s) связаны с этим item; примеры: `SHARED-MOD00_FNB7D1-ENTRY-01`, `SHARED-MOD00_FNB7D1-ENTRY-02`, `SHARED-MOD00_FNB7D1-ENTRY-03`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xb7d1 по зафиксированному address/control-flow профилю.

- Vectors ref: `SHARED-MOD00_FNB7D1-ENTRY-01`, `SHARED-MOD00_FNB7D1-ENTRY-02`, `SHARED-MOD00_FNB7D1-ENTRY-03`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:14542-14563`.
- Listing evidence: pinned ASEM listing, lines `36895-36916`, PC `0xB7D1`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `22/22` instruction-byte matches.

---
id: SPEC-shared-runtime-005
module: shared-runtime
tier: A-helper
status: reviewed
address_bin: 0xB7ED
address_listing: 0xB7ED
source_file: j7es.asm
reference_name: code_B6C7
openj7_name: MOD00_FNB7ED
parent: null
depends_on: []
sfrs: ["B", "DPL"]
vars: ["запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-005` — общий вычислительный узел 0xB7ED

- Function ID: `MOD00_FNB7ED`
- Entry: `0xB7ED`
- Tier: A-helper
- Complexity: complex
- Status: reviewed
- CFG branch scope: `0xB7ED..0xB862`
- Входы/выходы машинного профиля: чтение: B(0xF0), DPL(0x82), IDATA-0x27.bit3; запись: B(0xF0), DPL(0x82); косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAF08, 0xAF1A, 0xAF9D, 0xAFA4.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB7ED` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), DPL(0x82), IDATA-0x27.bit3; запись: B(0xF0), DPL(0x82); косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAF08, 0xAF1A, 0xAF9D, 0xAFA4. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать входную 16-битную величину из XDATA[0xF808..0xF809] и передать её калибровочной функции с параметром CODE[0x5F84]. BR-001: условие: если старший байт ненулевой или младший байт не меньше 0xF0, taken → шаг 2; иначе fallthrough → шаг 3. Побочные эффекты: читаются два байта XDATA и CODE[0x5F84].
2. Ограничить публикуемую величину значением 0xF0, затем перейти к шагу 4. Побочные эффекты: дальнейший расчёт использует насыщенный байт; входная пара сохраняется.
3. Сохранить младший байт без насыщения и перейти к шагу 4. Побочные эффекты: дальнейший расчёт использует исходное значение, меньшую границу 0xF0.
4. Записать выбранную величину в XDATA[0xF879] и вычислить индексную координату для XDATA[0xF87A]. BR-002: условие: если IDATA[0x27].3 установлен, taken → шаг 6; иначе fallthrough → шаг 5. Побочные эффекты: обновляются XDATA[0xF879..0xF87A].
5. Выбрать байт через CODE[0x5F85], затем перейти к шагу 7. Побочные эффекты: читается таблица CODE; RAM не изменяется этой выборкой.
6. Для альтернативного режима выбрать значение из CODE[0x862F]. Побочные эффекты: читается альтернативная таблица CODE.
7. Выполнить дополнительное табличное преобразование по CODE[0x864F], сформировать пару результата в XDATA[0xF892..0xF893], передать её функциям AFA4, AF1A и AF9D, затем опубликовать итоговую пару в XDATA[0xF894..0xF895]. Побочные эффекты: записываются указанные пары XDATA; таблицы CODE только читаются.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

1. Блок `BB_B7ED` (0xB7ED..0xB800): 0xB7ED: MOV DPTR,#0xF808; 0xB7F0: MOVX A,@DPTR; 0xB7F1: MOV R0,A; 0xB7F2: INC 0x82; 0xB7F4: MOVX A,@DPTR; 0xB7F5: MOV R1,A; 0xB7F6: MOV DPTR,#0x5F84; 0xB7F9: CLR A; 0xB7FA: MOVC A,@A+DPTR; 0xB7FB: MOV 0xF0,A; 0xB7FD: LCALL 0xAF08. Переходы CFG: fallthrough → 0xB800, call → 0xAF08. Побочные эффекты: чтение DPL(0x82); запись B(0xF0), DPL(0x82); чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR; вызов(ы) 0xAF08.
2. Блок `BB_B800` (0xB800..0xB803): 0xB800: MOV A,R1; 0xB801: JNZ 0xB809. `BR-001`: условие `ACC≠0`; если истинно, taken → `0xB809`; иначе, fallthrough → `0xB803`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
3. Блок `BB_B803` (0xB803..0xB807): 0xB803: MOV A,R0; 0xB804: CJNE A,#0xF0,0xB807. `BR-002`: условие `A ≠ #0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB807`; иначе, fallthrough → `0xB807`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
4. Блок `BB_B807` (0xB807..0xB809): 0xB807: JC 0xB80B. `BR-003`: условие `CY=1`; если истинно, taken → `0xB80B`; иначе, fallthrough → `0xB809`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
5. Блок `BB_B809` (0xB809..0xB80B): 0xB809: MOV A,#0xF0. Переходы CFG: fallthrough → 0xB80B. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
6. Блок `BB_B80B` (0xB80B..0xB81E): 0xB80B: MOV DPTR,#0xF879; 0xB80E: MOVX @DPTR,A; 0xB80F: ADD A,#0x04; 0xB811: SWAP A; 0xB812: RL A; 0xB813: ANL A,#0x1F; 0xB815: MOV DPTR,#0xF87A; 0xB818: MOVX @DPTR,A; 0xB819: MOV 0xF0,A; 0xB81B: JNB bit 0x5B,0xB825. `BR-004`: условие `bit 0x5B=0`; если истинно, taken → `0xB825`; иначе, fallthrough → `0xB81E`. Побочные эффекты: чтение IDATA-0x27.bit3; запись B(0xF0); запись XDATA через вычисляемый DPTR.
7. Блок `BB_B81E` (0xB81E..0xB825): 0xB81E: MOV DPTR,#0x5F85; 0xB821: CLR A; 0xB822: MOVC A,@A+DPTR; 0xB823: SJMP 0xB829. Переходы CFG: jump → 0xB829. Побочные эффекты: чтение CODE через MOVC.
8. Блок `BB_B825` (0xB825..0xB829): 0xB825: MOV DPTR,#0x862F; 0xB828: MOVC A,@A+DPTR. Переходы CFG: fallthrough → 0xB829. Побочные эффекты: чтение CODE через MOVC.
9. Блок `BB_B829` (0xB829..0xB849): 0xB829: MOV R1,A; 0xB82A: MOV A,0xF0; 0xB82C: MOV DPTR,#0x864F; 0xB82F: MOVC A,@A+DPTR; 0xB830: MOV 0xF0,A; 0xB832: MOV R0,#0x00; 0xB834: MOV DPTR,#0xF892; 0xB837: MOV A,R0; 0xB838: MOVX @DPTR,A; 0xB839: INC 0x82; 0xB83B: MOV A,R1; 0xB83C: MOVX @DPTR,A; 0xB83D: MOV DPTR,#0xF894; 0xB840: MOVX A,@DPTR; 0xB841: MOV R2,A; 0xB842: INC 0x82; 0xB844: MOVX A,@DPTR; 0xB845: MOV R3,A; 0xB846: LCALL 0xAFA4. Переходы CFG: fallthrough → 0xB849, call → 0xAFA4. Побочные эффекты: чтение B(0xF0), DPL(0x82); запись B(0xF0), DPL(0x82); запись XDATA через вычисляемый DPTR; чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR; вызов(ы) 0xAFA4.
10. Блок `BB_B849` (0xB849..0xB84C): 0xB849: LCALL 0xAF1A. Переходы CFG: fallthrough → 0xB84C, call → 0xAF1A. Побочные эффекты: вызов(ы) 0xAF1A.
11. Блок `BB_B84C` (0xB84C..0xB858): 0xB84C: MOV DPTR,#0xF894; 0xB84F: MOVX A,@DPTR; 0xB850: MOV R2,A; 0xB851: INC 0x82; 0xB853: MOVX A,@DPTR; 0xB854: MOV R3,A; 0xB855: LCALL 0xAF9D. Переходы CFG: fallthrough → 0xB858, call → 0xAF9D. Побочные эффекты: чтение DPL(0x82); запись DPL(0x82); чтение XDATA через вычисляемый DPTR; вызов(ы) 0xAF9D.
12. Блок `BB_B858` (0xB858..0xB862): 0xB858: MOV DPTR,#0xF894; 0xB85B: MOV A,R0; 0xB85C: MOVX @DPTR,A; 0xB85D: INC 0x82; 0xB85F: MOV A,R1; 0xB860: MOVX @DPTR,A; 0xB861: RET . Побочные эффекты: чтение DPL(0x82); запись DPL(0x82); запись XDATA через вычисляемый DPTR.

<!-- SEMANTIC:trace:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 67/67 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
8 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNB7ED-BB_B800-TAKEN`, `CFG-MOD00_FNB7ED-BB_B800-FALLTHROUGH`, `CFG-MOD00_FNB7ED-BB_B803-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xb7ed по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNB7ED-BB_B800-TAKEN`, `CFG-MOD00_FNB7ED-BB_B800-FALLTHROUGH`, `CFG-MOD00_FNB7ED-BB_B803-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:14571-14648`.
- Listing evidence: pinned ASEM listing, lines `36924-37019`, PC `0xB7ED`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `67/67` instruction-byte matches.

---
id: SPEC-shared-runtime-006
module: shared-runtime
tier: A-core
status: locked
address_bin: 0xAD09
address_listing: 0xAD09
source_file: j7es_idling.asm
reference_name: code_AC0E
openj7_name: MOD00_FNAD09
parent: null
depends_on: []
sfrs: ["B"]
vars: ["direct-data-0x00", "direct-data-0x04", "direct-data-0x4E", "direct-data-0x64", "direct-data-0x65", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-006` — общий вычислительный узел 0xAD09

- Function ID: `MOD00_FNAD09`
- Entry: `0xAD09`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xAD09..0xADAB`
- Входы/выходы машинного профиля: чтение: direct-data-0x00, direct-data-0x04, direct-data-0x4E, direct-data-0x64, direct-data-0x65; запись: B(0xF0), EAL, IDATA-0x24.bit5, SWDT, WDT, direct-data-0x00, direct-data-0x04, direct-data-0x64, direct-data-0x65; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAE83, 0xB4C6.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xAD09` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: direct-data-0x00, direct-data-0x04, direct-data-0x4E, direct-data-0x64, direct-data-0x65; запись: B(0xF0), EAL, IDATA-0x24.bit5, SWDT, WDT, direct-data-0x00, direct-data-0x04, direct-data-0x64, direct-data-0x65; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAE83, 0xB4C6. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Сохранить `PSM` в `XDATA[0xF9C1]`, очистить `RAM_28.5`, вычислить верхнее положение `CODE[0x5F62] + 0x14` и сохранить его во временном `RAM_4`. Атомарно установить `PSM` в это положение и `USSM=0`. Побочные эффекты: инициализируются рабочие и опубликованные позиции.
2. Пока `PSM` не совпадает с `RAM_4`, обслуживать watchdog и корректировать ненулевую позицию `XDATA[0xF9C1]` к текущему шагу `PSM` с ограничением снизу нулём. Побочные эффекты: позиция привода постепенно меняется.
3. Считать напряжение через `READ_ADC(0)` и порог отключения из `CODE[0x60CA]`. **BR-001:** Если напряжение ниже порога и `USSM != PSM` — taken к шагу 2; иначе fallthrough к шагу 4. Побочные эффекты: только чтение АЦП и порога.
4. По температуре `TWAT_RT` выбрать стартовую позицию из `CODE[0x6AA1]`; атомарно записать её в `USSM`, восстановить `PSM` из `XDATA[0xF9C1]` и перейти к шагу 5. Побочные эффекты: задаётся температурная стартовая позиция.
5. В цикле обслуживания watchdog копировать `PSM` в `XDATA[0xF9C1]` и повторно измерять напряжение. **BR-002:** Если напряжение ниже порога и позиции расходятся — taken к шагу 5; иначе fallthrough к шагу 6. Побочные эффекты: значение PSM публикуется, вход АЦП опрашивается.
6. Выполнить заключительное измерение напряжения. **BR-003:** Если напряжение не ниже `CODE[0x60CA]` — taken к шагу 7; иначе fallthrough к шагу 8. Побочные эффекты: только чтение АЦП.
7. Вызвать `code_B304` для завершающей обработки режима и выйти. Побочные эффекты: выполняется постобработка достигнутого порога.
8. Завершить без вызова `code_B304`. Побочные эффекты: отсутствуют.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

Трасса оставлена для адресной сверки; Mermaid-схема строится только по семантическому алгоритму выше.

```text
1. Блок `BB_AD09` (0xAD09..0xAD26): 0xAD09: MOV A,0x65; 0xAD0B: MOV DPTR,#0xF9C1; 0xAD0E: MOVX @DPTR,A; 0xAD0F: CLR bit 0x45; 0xAD11: MOV DPTR,#0x5F62; 0xAD14: CLR A; 0xAD15: MOVC A,@A+DPTR; 0xAD16: ADD A,#0x14; 0xAD18: MOV 0x04,A; 0xAD1A: CLR bit 0xAF; 0xAD1C: MOV 0x65,A; 0xAD1E: MOV 0x64,#0x00; 0xAD21: SETB bit 0xAF; 0xAD23: MOV DPTR,#0xF9C1. Переходы CFG: fallthrough → 0xAD26. Побочные эффекты: чтение direct-data-0x65; запись EAL, IDATA-0x24.bit5, direct-data-0x04, direct-data-0x64, direct-data-0x65; запись XDATA через вычисляемый DPTR; чтение CODE через MOVC.
2. Блок `BB_AD26` (0xAD26..0xAD2F): 0xAD26: SETB bit 0xAE; 0xAD28: SETB bit 0xBE; 0xAD2A: MOV A,0x65; 0xAD2C: CJNE A,0x04,0xAD31. `BR-001`: условие `A ≠ 0x04; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xAD31`; иначе, fallthrough → `0xAD2F`. Побочные эффекты: чтение direct-data-0x04, direct-data-0x65; запись SWDT, WDT.
3. Блок `BB_AD2F` (0xAD2F..0xAD31): 0xAD2F: SJMP 0xAD45. Переходы CFG: jump → 0xAD45. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
4. Блок `BB_AD31` (0xAD31..0xAD3B): 0xAD31: XCH A,0x04; 0xAD33: CLR C; 0xAD34: SUBB A,0x04; 0xAD36: XCH A,0x04; 0xAD38: MOVX A,@DPTR; 0xAD39: JZ 0xAD45. `BR-002`: условие `ACC=0`; если истинно, taken → `0xAD45`; иначе, fallthrough → `0xAD3B`. Побочные эффекты: чтение direct-data-0x04; запись direct-data-0x04; чтение XDATA через вычисляемый DPTR.
5. Блок `BB_AD3B` (0xAD3B..0xAD40): 0xAD3B: CLR C; 0xAD3C: SUBB A,0x04; 0xAD3E: JNC 0xAD41. `BR-003`: условие `CY=0`; если истинно, taken → `0xAD41`; иначе, fallthrough → `0xAD40`. Побочные эффекты: чтение direct-data-0x04.
6. Блок `BB_AD40` (0xAD40..0xAD41): 0xAD40: CLR A. Переходы CFG: fallthrough → 0xAD41. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
7. Блок `BB_AD41` (0xAD41..0xAD45): 0xAD41: MOVX @DPTR,A; 0xAD42: MOV 0x04,0x65. Переходы CFG: fallthrough → 0xAD45. Побочные эффекты: чтение direct-data-0x65; запись direct-data-0x04; запись XDATA через вычисляемый DPTR.
8. Блок `BB_AD45` (0xAD45..0xAD52): 0xAD45: MOV DPTR,#0x60CA; 0xAD48: CLR A; 0xAD49: MOVC A,@A+DPTR; 0xAD4A: MOV 0x00,A; 0xAD4C: MOV 0xF0,#0x00; 0xAD4F: LCALL 0xAE83. Переходы CFG: fallthrough → 0xAD52, call → 0xAE83. Побочные эффекты: запись B(0xF0), direct-data-0x00; чтение CODE через MOVC; вызов(ы) 0xAE83.
9. Блок `BB_AD52` (0xAD52..0xAD58): 0xAD52: MOV DPTR,#0xF9C1; 0xAD55: CJNE A,0x00,0xAD58. `BR-004`: условие `A ≠ 0x00; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xAD58`; иначе, fallthrough → `0xAD58`. Побочные эффекты: чтение direct-data-0x00.
10. Блок `BB_AD58` (0xAD58..0xAD5A): 0xAD58: JNC 0xAD5F. `BR-005`: условие `CY=0`; если истинно, taken → `0xAD5F`; иначе, fallthrough → `0xAD5A`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
11. Блок `BB_AD5A` (0xAD5A..0xAD5F): 0xAD5A: MOV A,0x64; 0xAD5C: CJNE A,0x65,0xAD26. `BR-006`: условие `A ≠ 0x65; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xAD26`; иначе, fallthrough → `0xAD5F`. Побочные эффекты: чтение direct-data-0x64, direct-data-0x65.
12. Блок `BB_AD5F` (0xAD5F..0xAD71): 0xAD5F: CLR bit 0xAF; 0xAD61: MOV DPTR,#0x6AA1; 0xAD64: MOV A,0x4E; 0xAD66: MOVC A,@A+DPTR; 0xAD67: MOV 0x64,A; 0xAD69: MOV DPTR,#0xF9C1; 0xAD6C: MOVX A,@DPTR; 0xAD6D: MOV 0x65,A; 0xAD6F: SETB bit 0xAF. Переходы CFG: fallthrough → 0xAD71. Побочные эффекты: чтение direct-data-0x4E; запись EAL, direct-data-0x64, direct-data-0x65; чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR.
13. Блок `BB_AD71` (0xAD71..0xAD85): 0xAD71: SETB bit 0xAE; 0xAD73: SETB bit 0xBE; 0xAD75: MOV A,0x65; 0xAD77: MOVX @DPTR,A; 0xAD78: MOV DPTR,#0x60CA; 0xAD7B: CLR A; 0xAD7C: MOVC A,@A+DPTR; 0xAD7D: MOV 0x00,A; 0xAD7F: MOV 0xF0,#0x00; 0xAD82: LCALL 0xAE83. Переходы CFG: fallthrough → 0xAD85, call → 0xAE83. Побочные эффекты: чтение direct-data-0x65; запись B(0xF0), SWDT, WDT, direct-data-0x00; запись XDATA через вычисляемый DPTR; чтение CODE через MOVC; вызов(ы) 0xAE83.
14. Блок `BB_AD85` (0xAD85..0xAD8B): 0xAD85: MOV DPTR,#0xF9C1; 0xAD88: CJNE A,0x00,0xAD8B. `BR-007`: условие `A ≠ 0x00; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xAD8B`; иначе, fallthrough → `0xAD8B`. Побочные эффекты: чтение direct-data-0x00.
15. Блок `BB_AD8B` (0xAD8B..0xAD8D): 0xAD8B: JNC 0xAD95. `BR-008`: условие `CY=0`; если истинно, taken → `0xAD95`; иначе, fallthrough → `0xAD8D`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
16. Блок `BB_AD8D` (0xAD8D..0xAD92): 0xAD8D: MOV A,0x64; 0xAD8F: CJNE A,0x65,0xAD71. `BR-009`: условие `A ≠ 0x65; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xAD71`; иначе, fallthrough → `0xAD92`. Побочные эффекты: чтение direct-data-0x64, direct-data-0x65.
17. Блок `BB_AD92` (0xAD92..0xAD95): 0xAD92: MOV A,0x65; 0xAD94: MOVX @DPTR,A. Переходы CFG: fallthrough → 0xAD95. Побочные эффекты: чтение direct-data-0x65; запись XDATA через вычисляемый DPTR.
18. Блок `BB_AD95` (0xAD95..0xADA2): 0xAD95: MOV DPTR,#0x60CA; 0xAD98: CLR A; 0xAD99: MOVC A,@A+DPTR; 0xAD9A: MOV 0x00,A; 0xAD9C: MOV 0xF0,#0x00; 0xAD9F: LCALL 0xAE83. Переходы CFG: fallthrough → 0xADA2, call → 0xAE83. Побочные эффекты: запись B(0xF0), direct-data-0x00; чтение CODE через MOVC; вызов(ы) 0xAE83.
19. Блок `BB_ADA2` (0xADA2..0xADA5): 0xADA2: CJNE A,0x00,0xADA5. `BR-010`: условие `A ≠ 0x00; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xADA5`; иначе, fallthrough → `0xADA5`. Побочные эффекты: чтение direct-data-0x00.
20. Блок `BB_ADA5` (0xADA5..0xADA7): 0xADA5: JC 0xADAA. `BR-011`: условие `CY=1`; если истинно, taken → `0xADAA`; иначе, fallthrough → `0xADA7`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
21. Блок `BB_ADA7` (0xADA7..0xADAA): 0xADA7: LCALL 0xB4C6. Переходы CFG: fallthrough → 0xADAA, call → 0xB4C6. Побочные эффекты: вызов(ы) 0xB4C6.
22. Блок `BB_ADAA` (0xADAA..0xADAB): 0xADAA: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
```
<!-- SEMANTIC:trace:END -->


#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 78/78 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
22 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNAD09-BB_AD26-TAKEN`, `CFG-MOD00_FNAD09-BB_AD26-FALLTHROUGH`, `CFG-MOD00_FNAD09-BB_AD31-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xad09 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNAD09-BB_AD26-TAKEN`, `CFG-MOD00_FNAD09-BB_AD26-FALLTHROUGH`, `CFG-MOD00_FNAD09-BB_AD31-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:916-1019`.
- Listing evidence: pinned ASEM listing, lines `34033-34152`, PC `0xAD09`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `78/78` instruction-byte matches.

---
id: SPEC-shared-runtime-007
module: shared-runtime
tier: A-core
status: locked
address_bin: 0xB16A
address_listing: 0xB16A
source_file: j7es.asm
reference_name: code_AFC2
openj7_name: MOD00_FNB16A
parent: null
depends_on: []
sfrs: ["B"]
vars: ["direct-data-0x60", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-007` — общий вычислительный узел 0xB16A

- Function ID: `MOD00_FNB16A`
- Entry: `0xB16A`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xB16A..0xB1A4`
- Входы/выходы машинного профиля: чтение: B(0xF0), direct-data-0x60; запись: B(0xF0), direct-data-0x60; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB16A` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), direct-data-0x60; запись: B(0xF0), direct-data-0x60; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать текущее значение XDATA[0xF833] и целевое значение direct-data 0x60. BR-001: условие: если значения равны, taken → шаг 7; иначе fallthrough → шаг 2. Побочные эффекты: читаются текущее и целевое значения.
2. BR-002: условие: если текущее значение меньше цели, taken → шаг 3; иначе fallthrough → шаг 6. Побочные эффекты: выбирается направление ограничения скорости изменения.
3. При движении вверх прибавить CODE[0x6077] к текущему значению. BR-003: условие: если кандидат достиг или превысил цель, taken → шаг 4; иначе fallthrough → шаг 5. Побочные эффекты: вычисляется промежуточный кандидат.
4. Ограничить кандидат целевым значением и записать результат в XDATA[0xF833] и direct-data 0x60. Завершить обработчик. Побочные эффекты: обновляется текущее значение rate-limiter.
5. Записать ограниченный шаг без дополнительного изменения цели в XDATA[0xF833] и direct-data 0x60. Завершить обработчик. Побочные эффекты: обновляется текущее значение rate-limiter.
6. При движении вниз вычесть CODE[0x6078] из текущего значения. BR-004: условие: если кандидат достиг или пересёк цель снизу, taken → шаг 4; иначе fallthrough → шаг 5. Побочные эффекты: вычисляется промежуточный кандидат.
7. При равенстве оставить XDATA[0xF833] без изменения и завершить обработчик. Побочные эффекты: внешней записи нет.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

1. Блок `BB_B16A` (0xB16A..0xB175): 0xB16A: MOV DPTR,#0xF833; 0xB16D: MOVX A,@DPTR; 0xB16E: MOV 0xF0,A; 0xB170: CLR C; 0xB171: SUBB A,0x60; 0xB173: JZ 0xB19C. `BR-001`: условие `ACC=0`; если истинно, taken → `0xB19C`; иначе, fallthrough → `0xB175`. Побочные эффекты: чтение direct-data-0x60; запись B(0xF0); чтение XDATA через вычисляемый DPTR.
2. Блок `BB_B175` (0xB175..0xB177): 0xB175: JNC 0xB185. `BR-002`: условие `CY=0`; если истинно, taken → `0xB185`; иначе, fallthrough → `0xB177`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
3. Блок `BB_B177` (0xB177..0xB181): 0xB177: MOV DPTR,#0x6077; 0xB17A: CLR A; 0xB17B: MOVC A,@A+DPTR; 0xB17C: ADD A,0xF0; 0xB17E: CJNE A,0x60,0xB181. `BR-003`: условие `A ≠ 0x60; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB181`; иначе, fallthrough → `0xB181`. Побочные эффекты: чтение B(0xF0), direct-data-0x60; чтение CODE через MOVC.
4. Блок `BB_B181` (0xB181..0xB183): 0xB181: JNC 0xB19D. `BR-004`: условие `CY=0`; если истинно, taken → `0xB19D`; иначе, fallthrough → `0xB183`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
5. Блок `BB_B183` (0xB183..0xB185): 0xB183: SJMP 0xB196. Переходы CFG: jump → 0xB196. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
6. Блок `BB_B185` (0xB185..0xB190): 0xB185: MOV DPTR,#0x6078; 0xB188: CLR A; 0xB189: MOVC A,@A+DPTR; 0xB18A: XCH A,0xF0; 0xB18C: SUBB A,0xF0; 0xB18E: JNC 0xB191. `BR-005`: условие `CY=0`; если истинно, taken → `0xB191`; иначе, fallthrough → `0xB190`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC.
7. Блок `BB_B190` (0xB190..0xB191): 0xB190: CLR A. Переходы CFG: fallthrough → 0xB191. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
8. Блок `BB_B191` (0xB191..0xB194): 0xB191: CJNE A,0x60,0xB194. `BR-006`: условие `A ≠ 0x60; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB194`; иначе, fallthrough → `0xB194`. Побочные эффекты: чтение direct-data-0x60.
9. Блок `BB_B194` (0xB194..0xB196): 0xB194: JC 0xB19D. `BR-007`: условие `CY=1`; если истинно, taken → `0xB19D`; иначе, fallthrough → `0xB196`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
10. Блок `BB_B196` (0xB196..0xB19C): 0xB196: MOV DPTR,#0xF833; 0xB199: MOVX @DPTR,A; 0xB19A: MOV 0x60,A. Переходы CFG: fallthrough → 0xB19C. Побочные эффекты: запись direct-data-0x60; запись XDATA через вычисляемый DPTR.
11. Блок `BB_B19C` (0xB19C..0xB19D): 0xB19C: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
12. Блок `BB_B19D` (0xB19D..0xB1A4): 0xB19D: MOV DPTR,#0xF833; 0xB1A0: MOV A,0x60; 0xB1A2: MOVX @DPTR,A; 0xB1A3: RET . Побочные эффекты: чтение direct-data-0x60; запись XDATA через вычисляемый DPTR.

<!-- SEMANTIC:trace:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 31/31 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
14 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNB16A-BB_B16A-TAKEN`, `CFG-MOD00_FNB16A-BB_B16A-FALLTHROUGH`, `CFG-MOD00_FNB16A-BB_B175-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xb16a по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNB16A-BB_B16A-TAKEN`, `CFG-MOD00_FNB16A-BB_B16A-FALLTHROUGH`, `CFG-MOD00_FNB16A-BB_B175-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:13227-13274`.
- Listing evidence: pinned ASEM listing, lines `35377-35432`, PC `0xB16A`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `31/31` instruction-byte matches.

---
id: SPEC-shared-runtime-008
module: shared-runtime
tier: A-core
status: locked
address_bin: 0xB1A4
address_listing: 0xB1A4
source_file: j7es.asm
reference_name: code_AFFC
openj7_name: MOD00_FNB1A4
parent: null
depends_on: []
sfrs: ["B"]
vars: ["direct-data-0x60", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-008` — общий вычислительный узел 0xB1A4

- Function ID: `MOD00_FNB1A4`
- Entry: `0xB1A4`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xB1A4..0xB1CF`
- Входы/выходы машинного профиля: чтение: B(0xF0), IDATA-0x25.bit3, direct-data-0x60; запись: B(0xF0), direct-data-0x60; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB1A4` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), IDATA-0x25.bit3, direct-data-0x60; запись: B(0xF0), direct-data-0x60; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. BR-001: условие: если IDATA[0x25].3 сброшен, taken → шаг 3; иначе fallthrough → шаг 2. Побочные эффекты: проверяется разрешение обновления.
2. Если XDATA[0xF835] меньше direct-data 0x60, приблизить direct-data к значению XDATA[0xF835] без перехода за цель. Побочные эффекты: при необходимости обновляется direct-data 0x60.
3. Увеличить XDATA[0xF834]. BR-002: условие: если новое значение достигло CODE[0x607A], taken → шаг 4; иначе fallthrough → шаг 5. Побочные эффекты: обновляется младший счётчик XDATA[0xF834].
4. Обнулить XDATA[0xF834] и увеличить старший счётчик XDATA[0xF835]. Побочные эффекты: обновляются обе ячейки таймера.
5. При недостижении периода сохранить XDATA[0xF834] и завершить. Побочные эффекты: XDATA[0xF835] не меняется.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

1. Блок `BB_B1A4` (0xB1A4..0xB1A7): 0xB1A4: JNB bit 0x4B,0xB1B4. `BR-001`: условие `bit 0x4B=0`; если истинно, taken → `0xB1B4`; иначе, fallthrough → `0xB1A7`. Побочные эффекты: чтение IDATA-0x25.bit3.
2. Блок `BB_B1A7` (0xB1A7..0xB1B0): 0xB1A7: MOV DPTR,#0xF835; 0xB1AA: MOVX A,@DPTR; 0xB1AB: CLR C; 0xB1AC: SUBB A,0x60; 0xB1AE: JNC 0xB1B4. `BR-002`: условие `CY=0`; если истинно, taken → `0xB1B4`; иначе, fallthrough → `0xB1B0`. Побочные эффекты: чтение direct-data-0x60; чтение XDATA через вычисляемый DPTR.
3. Блок `BB_B1B0` (0xB1B0..0xB1B4): 0xB1B0: ADD A,0x60; 0xB1B2: MOV 0x60,A. Переходы CFG: fallthrough → 0xB1B4. Побочные эффекты: чтение direct-data-0x60; запись direct-data-0x60.
4. Блок `BB_B1B4` (0xB1B4..0xB1C4): 0xB1B4: MOV DPTR,#0x607A; 0xB1B7: CLR A; 0xB1B8: MOVC A,@A+DPTR; 0xB1B9: MOV 0xF0,A; 0xB1BB: MOV DPTR,#0xF834; 0xB1BE: MOVX A,@DPTR; 0xB1BF: INC A; 0xB1C0: MOVX @DPTR,A; 0xB1C1: CJNE A,0xF0,0xB1CE. `BR-003`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB1CE`; иначе, fallthrough → `0xB1C4`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); запись XDATA через вычисляемый DPTR; чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR.
5. Блок `BB_B1C4` (0xB1C4..0xB1CD): 0xB1C4: CLR A; 0xB1C5: MOVX @DPTR,A; 0xB1C6: MOV DPTR,#0xF835; 0xB1C9: MOVX A,@DPTR; 0xB1CA: INC A; 0xB1CB: JZ 0xB1CE. `BR-004`: условие `ACC=0`; если истинно, taken → `0xB1CE`; иначе, fallthrough → `0xB1CD`. Побочные эффекты: запись XDATA через вычисляемый DPTR; чтение XDATA через вычисляемый DPTR.
6. Блок `BB_B1CD` (0xB1CD..0xB1CE): 0xB1CD: MOVX @DPTR,A. Переходы CFG: fallthrough → 0xB1CE. Побочные эффекты: запись XDATA через вычисляемый DPTR.
7. Блок `BB_B1CE` (0xB1CE..0xB1CF): 0xB1CE: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.

<!-- SEMANTIC:trace:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 25/25 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
8 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNB1A4-BB_B1A4-TAKEN`, `CFG-MOD00_FNB1A4-BB_B1A4-FALLTHROUGH`, `CFG-MOD00_FNB1A4-BB_B1A7-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xb1a4 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNB1A4-BB_B1A4-TAKEN`, `CFG-MOD00_FNB1A4-BB_B1A4-FALLTHROUGH`, `CFG-MOD00_FNB1A4-BB_B1A7-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:13282-13311`.
- Listing evidence: pinned ASEM listing, lines `35440-35477`, PC `0xB1A4`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `25/25` instruction-byte matches.

---
id: SPEC-shared-runtime-009
module: shared-runtime
tier: A-core
status: locked
address_bin: 0xB516
address_listing: 0xB516
source_file: j7es.asm
reference_name: KNOCK_CORR_UOZ_AND_LEARN
openj7_name: MOD00_FNB516
parent: null
depends_on: []
sfrs: ["B", "DPL"]
vars: ["direct-data-0x03", "direct-data-0x3A", "direct-data-0x3B", "direct-data-0x58", "direct-data-0x71", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-009` — общий вычислительный узел 0xB516

- Function ID: `MOD00_FNB516`
- Entry: `0xB516`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xB516..0xB63A`
- Входы/выходы машинного профиля: чтение: B(0xF0), DPL(0x82), IDATA-0x1F.bit7, IDATA-0x20.bit7, IDATA-0x21.bit0, IDATA-0x28.bit3, direct-data-0x03, direct-data-0x3A, direct-data-0x3B, direct-data-0x58, direct-data-0x71; запись: B(0xF0), DPL(0x82), EAL, IDATA-0x28.bit5, direct-data-0x3A, direct-data-0x3B, direct-data-0x71; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB516` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), DPL(0x82), IDATA-0x1F.bit7, IDATA-0x20.bit7, IDATA-0x21.bit0, IDATA-0x28.bit3, direct-data-0x03, direct-data-0x3A, direct-data-0x3B, direct-data-0x58, direct-data-0x71; запись: B(0xF0), DPL(0x82), EAL, IDATA-0x28.bit5, direct-data-0x3A, direct-data-0x3B, direct-data-0x71; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Проверить `RAM_2C.3`. **BR-001:** Если бит установлен — taken к шагу 3; иначе fallthrough к шагу 2. Побочные эффекты: читается режим сброса каналов.
2. Очистить общий признак `RAM_3A`, четыре счётчика `XDATA[0xF86B..0xF86E]` и четыре рабочих значения `IDATA[0xAC..0xAF]`; затем перейти к проверке ошибок. Побочные эффекты: сбрасывается состояние четырёх каналов.
3. Проверить ошибки детонационной цепи `RAM_23.7`, `RAM_24.7`, `RAM_25.0`. **BR-002:** Если любой флаг установлен — taken к шагу 4; иначе fallthrough к шагу 5. Побочные эффекты: только чтение диагностических флагов.
4. Выбрать ограничение как минимум из `CODE[0x60B4]` и `CODE[0x71E8][RPM_RT_32]`, записать его во все рабочие значения `IDATA[0xAC..0xAF]` и завершить. Побочные эффекты: применяется одинаковый защитный предел ко всем каналам.
5. Очистить `RAM_2C.5`, сохранить смещение `XDATA[0xF932]` и установить индекс канала `i=0`. Побочные эффекты: подготавливается четырёхканальный проход.
6. Для канала `i` прочитать текущую коррекцию из `XDATA[0xF900 + 12*i + XDATA[0xF932]]`, предыдущее рабочее значение из `IDATA[0xAC+i]` и маску события из `CODE[0x5EE0][i]`. Атомарно потребить соответствующий бит `RAM_71`. **BR-003:** Если бит события был установлен — taken к шагу 8; иначе fallthrough к шагу 7. Побочные эффекты: очищается обработанный бит события.
7. При отсутствии нового события увеличить `XDATA[0xF86B+i]` до периода восстановления `XDATA[0xF954]`; по достижении периода обнулить счётчик, уменьшить рабочую и текущую коррекции на единицу, если они ненулевые, и очистить канал в `RAM_3A`. Перейти к шагу 9. Побочные эффекты: медленно восстанавливается коррекция.
8. При событии установить `RAM_2C.5`. Если канал уже отмечен в `RAM_3A` и его счётчик меньше `XDATA[0xF953]`, увеличить обе коррекции на четыре; затем обнулить счётчик и отметить канал в `RAM_3A`. Побочные эффекты: применяется ступенчатая реакция канала на событие.
9. Ограничить текущую и рабочую коррекции значением `CODE[0x71E8][RPM_RT_32]`, записать текущую в соответствующую ячейку XDATA, а рабочую — в `IDATA[0xAC+i]`. **BR-004:** Если `i<3` — taken к шагу 6; иначе fallthrough к шагу 10. Побочные эффекты: публикуются результаты канала.
10. Завершить после обработки всех четырёх каналов. Побочные эффекты: состояние каналов сохранено в XDATA и IDATA.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

Трасса оставлена для адресной сверки; Mermaid-схема строится только по семантическому алгоритму выше.

```text
1. Блок `BB_B516` (0xB516..0xB519): 0xB516: JB bit 0x63,0xB533. `BR-001`: условие `bit 0x63=1`; если истинно, taken → `0xB533`; иначе, fallthrough → `0xB519`. Побочные эффекты: чтение IDATA-0x28.bit3.
2. Блок `BB_B519` (0xB519..0xB523): 0xB519: MOV 0x3A,#0x00; 0xB51C: MOV 0xF0,#0x04; 0xB51F: MOV DPTR,#0xF86B; 0xB522: CLR A. Переходы CFG: fallthrough → 0xB523. Побочные эффекты: запись B(0xF0), direct-data-0x3A.
3. Блок `BB_B523` (0xB523..0xB528): 0xB523: MOVX @DPTR,A; 0xB524: INC DPTR; 0xB525: DJNZ 0xF0,0xB523. `BR-002`: условие `после декремента 0xF0 ≠ 0`; если истинно, taken → `0xB523`; иначе, fallthrough → `0xB528`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); запись XDATA через вычисляемый DPTR.
4. Блок `BB_B528` (0xB528..0xB52D): 0xB528: MOV 0xF0,#0x04; 0xB52B: MOV R0,#0xAC. Переходы CFG: fallthrough → 0xB52D. Побочные эффекты: запись B(0xF0).
5. Блок `BB_B52D` (0xB52D..0xB533): 0xB52D: MOV @R0,#0x00; 0xB52F: INC R0; 0xB530: DJNZ 0xF0,0xB52D. `BR-003`: условие `после декремента 0xF0 ≠ 0`; если истинно, taken → `0xB52D`; иначе, fallthrough → `0xB533`. Побочные эффекты: чтение B(0xF0); запись B(0xF0).
6. Блок `BB_B533` (0xB533..0xB53B): 0xB533: MOV C,bit 0x1F; 0xB535: ORL C,bit 0x27; 0xB537: ORL C,bit 0x28; 0xB539: JNC 0xB558. `BR-004`: условие `CY=0`; если истинно, taken → `0xB558`; иначе, fallthrough → `0xB53B`. Побочные эффекты: чтение IDATA-0x1F.bit7, IDATA-0x20.bit7, IDATA-0x21.bit0.
7. Блок `BB_B53B` (0xB53B..0xB54B): 0xB53B: MOV DPTR,#0x60B4; 0xB53E: CLR A; 0xB53F: MOVC A,@A+DPTR; 0xB540: MOV 0xF0,A; 0xB542: MOV DPTR,#0x71E8; 0xB545: MOV A,0x58; 0xB547: MOVC A,@A+DPTR; 0xB548: CJNE A,0xF0,0xB54B. `BR-005`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB54B`; иначе, fallthrough → `0xB54B`. Побочные эффекты: чтение B(0xF0), direct-data-0x58; запись B(0xF0); чтение CODE через MOVC.
8. Блок `BB_B54B` (0xB54B..0xB54D): 0xB54B: JC 0xB54F. `BR-006`: условие `CY=1`; если истинно, taken → `0xB54F`; иначе, fallthrough → `0xB54D`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
9. Блок `BB_B54D` (0xB54D..0xB54F): 0xB54D: MOV A,0xF0. Переходы CFG: fallthrough → 0xB54F. Побочные эффекты: чтение B(0xF0).
10. Блок `BB_B54F` (0xB54F..0xB553): 0xB54F: MOV R1,#0x04; 0xB551: MOV R0,#0xAC. Переходы CFG: fallthrough → 0xB553. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
11. Блок `BB_B553` (0xB553..0xB557): 0xB553: MOV @R0,A; 0xB554: INC R0; 0xB555: DJNZ R1,0xB553. `BR-007`: условие `после декремента R1 ≠ 0`; если истинно, taken → `0xB553`; иначе, fallthrough → `0xB557`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
12. Блок `BB_B557` (0xB557..0xB558): 0xB557: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
13. Блок `BB_B558` (0xB558..0xB562): 0xB558: MOV R1,#0x00; 0xB55A: CLR bit 0x65; 0xB55C: MOV DPTR,#0xF932; 0xB55F: MOVX A,@DPTR; 0xB560: MOV 0x3B,A. Переходы CFG: fallthrough → 0xB562. Побочные эффекты: запись IDATA-0x28.bit5, direct-data-0x3B; чтение XDATA через вычисляемый DPTR.
14. Блок `BB_B562` (0xB562..0xB590): 0xB562: MOV DPTR,#0xF900; 0xB565: MOV A,#0x0C; 0xB567: MOV 0xF0,R1; 0xB569: MUL AB; 0xB56A: ADD A,0x3B; 0xB56C: ADD A,0x82; 0xB56E: MOV 0x82,A; 0xB570: MOVX A,@DPTR; 0xB571: MOV R4,A; 0xB572: MOV A,#0xAC; 0xB574: ADD A,R1; 0xB575: MOV R0,A; 0xB576: MOV A,@R0; 0xB577: MOV R3,A; 0xB578: MOV DPTR,#0x5EE0; 0xB57B: MOV A,R1; 0xB57C: MOVC A,@A+DPTR; 0xB57D: MOV 0xF0,A; 0xB57F: MOV R2,A; 0xB580: CLR bit 0xAF; 0xB582: MOV A,0x71; 0xB584: ANL 0xF0,A; 0xB586: XRL A,0xF0; 0xB588: MOV 0x71,A; 0xB58A: SETB bit 0xAF; 0xB58C: MOV A,0xF0; 0xB58E: JNZ 0xB5BA. `BR-008`: условие `ACC≠0`; если истинно, taken → `0xB5BA`; иначе, fallthrough → `0xB590`. Побочные эффекты: чтение B(0xF0), DPL(0x82), direct-data-0x3B, direct-data-0x71; запись B(0xF0), DPL(0x82), EAL, direct-data-0x71; чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR.
15. Блок `BB_B590` (0xB590..0xB5A4): 0xB590: MOV DPTR,#0xF954; 0xB593: MOVX A,@DPTR; 0xB594: MOV 0xF0,A; 0xB596: MOV DPTR,#0xF86B; 0xB599: MOV A,0x82; 0xB59B: ADD A,R1; 0xB59C: MOV 0x82,A; 0xB59E: MOVX A,@DPTR; 0xB59F: CLR C; 0xB5A0: SUBB A,0xF0; 0xB5A2: JNC 0xB5AA. `BR-009`: условие `CY=0`; если истинно, taken → `0xB5AA`; иначе, fallthrough → `0xB5A4`. Побочные эффекты: чтение B(0xF0), DPL(0x82); запись B(0xF0), DPL(0x82); чтение XDATA через вычисляемый DPTR.
16. Блок `BB_B5A4` (0xB5A4..0xB5AA): 0xB5A4: ADD A,0xF0; 0xB5A6: INC A; 0xB5A7: MOVX @DPTR,A; 0xB5A8: SJMP 0xB5EA. Переходы CFG: jump → 0xB5EA. Побочные эффекты: чтение B(0xF0); запись XDATA через вычисляемый DPTR.
17. Блок `BB_B5AA` (0xB5AA..0xB5AF): 0xB5AA: CLR A; 0xB5AB: MOVX @DPTR,A; 0xB5AC: MOV A,R3; 0xB5AD: JZ 0xB5B0. `BR-010`: условие `ACC=0`; если истинно, taken → `0xB5B0`; иначе, fallthrough → `0xB5AF`. Побочные эффекты: запись XDATA через вычисляемый DPTR.
18. Блок `BB_B5AF` (0xB5AF..0xB5B0): 0xB5AF: DEC R3. Переходы CFG: fallthrough → 0xB5B0. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
19. Блок `BB_B5B0` (0xB5B0..0xB5B3): 0xB5B0: MOV A,R4; 0xB5B1: JZ 0xB5B4. `BR-011`: условие `ACC=0`; если истинно, taken → `0xB5B4`; иначе, fallthrough → `0xB5B3`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
20. Блок `BB_B5B3` (0xB5B3..0xB5B4): 0xB5B3: DEC R4. Переходы CFG: fallthrough → 0xB5B4. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
21. Блок `BB_B5B4` (0xB5B4..0xB5BA): 0xB5B4: MOV A,R2; 0xB5B5: CPL A; 0xB5B6: ANL 0x3A,A; 0xB5B8: SJMP 0xB5EA. Переходы CFG: jump → 0xB5EA. Побочные эффекты: чтение direct-data-0x3A; запись direct-data-0x3A.
22. Блок `BB_B5BA` (0xB5BA..0xB5C1): 0xB5BA: SETB bit 0x65; 0xB5BC: MOV A,0x3A; 0xB5BE: ANL A,R2; 0xB5BF: JZ 0xB5DD. `BR-012`: условие `ACC=0`; если истинно, taken → `0xB5DD`; иначе, fallthrough → `0xB5C1`. Побочные эффекты: чтение direct-data-0x3A; запись IDATA-0x28.bit5.
23. Блок `BB_B5C1` (0xB5C1..0xB5D5): 0xB5C1: MOV DPTR,#0xF953; 0xB5C4: MOVX A,@DPTR; 0xB5C5: MOV 0xF0,A; 0xB5C7: MOV DPTR,#0xF86B; 0xB5CA: MOV A,0x82; 0xB5CC: ADD A,R1; 0xB5CD: MOV 0x82,A; 0xB5CF: MOVX A,@DPTR; 0xB5D0: CLR C; 0xB5D1: SUBB A,0xF0; 0xB5D3: JNC 0xB5DD. `BR-013`: условие `CY=0`; если истинно, taken → `0xB5DD`; иначе, fallthrough → `0xB5D5`. Побочные эффекты: чтение B(0xF0), DPL(0x82); запись B(0xF0), DPL(0x82); чтение XDATA через вычисляемый DPTR.
24. Блок `BB_B5D5` (0xB5D5..0xB5DD): 0xB5D5: INC R3; 0xB5D6: INC R3; 0xB5D7: INC R3; 0xB5D8: INC R3; 0xB5D9: INC R4; 0xB5DA: INC R4; 0xB5DB: INC R4; 0xB5DC: INC R4. Переходы CFG: fallthrough → 0xB5DD. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
25. Блок `BB_B5DD` (0xB5DD..0xB5EA): 0xB5DD: MOV DPTR,#0xF86B; 0xB5E0: MOV A,0x82; 0xB5E2: ADD A,R1; 0xB5E3: MOV 0x82,A; 0xB5E5: CLR A; 0xB5E6: MOVX @DPTR,A; 0xB5E7: MOV A,R2; 0xB5E8: ORL 0x3A,A. Переходы CFG: fallthrough → 0xB5EA. Побочные эффекты: чтение DPL(0x82), direct-data-0x3A; запись DPL(0x82), direct-data-0x3A; запись XDATA через вычисляемый DPTR.
26. Блок `BB_B5EA` (0xB5EA..0xB5EE): 0xB5EA: MOV A,R4; 0xB5EB: CJNE A,0x03,0xB5EE. `BR-014`: условие `A ≠ 0x03; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB5EE`; иначе, fallthrough → `0xB5EE`. Побочные эффекты: чтение direct-data-0x03.
27. Блок `BB_B5EE` (0xB5EE..0xB5F0): 0xB5EE: JC 0xB5F3. `BR-015`: условие `CY=1`; если истинно, taken → `0xB5F3`; иначе, fallthrough → `0xB5F0`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
28. Блок `BB_B5F0` (0xB5F0..0xB5F3): 0xB5F0: MOV R3,A; 0xB5F1: SJMP 0xB604. Переходы CFG: jump → 0xB604. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
29. Блок `BB_B5F3` (0xB5F3..0xB600): 0xB5F3: MOV DPTR,#0xF955; 0xB5F6: MOV A,0x82; 0xB5F8: ADD A,R1; 0xB5F9: MOV 0x82,A; 0xB5FB: MOVX A,@DPTR; 0xB5FC: DEC A; 0xB5FD: MOVX @DPTR,A; 0xB5FE: JNZ 0xB604. `BR-016`: условие `ACC≠0`; если истинно, taken → `0xB604`; иначе, fallthrough → `0xB600`. Побочные эффекты: чтение DPL(0x82); запись DPL(0x82); запись XDATA через вычисляемый DPTR; чтение XDATA через вычисляемый DPTR.
30. Блок `BB_B600` (0xB600..0xB604): 0xB600: DEC R3; 0xB601: MOV A,#0x05; 0xB603: MOVX @DPTR,A. Переходы CFG: fallthrough → 0xB604. Побочные эффекты: запись XDATA через вычисляемый DPTR.
31. Блок `BB_B604` (0xB604..0xB610): 0xB604: MOV DPTR,#0x71E8; 0xB607: MOV A,0x58; 0xB609: MOVC A,@A+DPTR; 0xB60A: MOV 0xF0,A; 0xB60C: MOV A,R4; 0xB60D: CJNE A,0xF0,0xB610. `BR-017`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB610`; иначе, fallthrough → `0xB610`. Побочные эффекты: чтение B(0xF0), direct-data-0x58; запись B(0xF0); чтение CODE через MOVC.
32. Блок `BB_B610` (0xB610..0xB612): 0xB610: JC 0xB614. `BR-018`: условие `CY=1`; если истинно, taken → `0xB614`; иначе, fallthrough → `0xB612`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
33. Блок `BB_B612` (0xB612..0xB614): 0xB612: MOV R4,0xF0. Переходы CFG: fallthrough → 0xB614. Побочные эффекты: чтение B(0xF0).
34. Блок `BB_B614` (0xB614..0xB618): 0xB614: MOV A,R3; 0xB615: CJNE A,0xF0,0xB618. `BR-019`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB618`; иначе, fallthrough → `0xB618`. Побочные эффекты: чтение B(0xF0).
35. Блок `BB_B618` (0xB618..0xB61A): 0xB618: JC 0xB61C. `BR-020`: условие `CY=1`; если истинно, taken → `0xB61C`; иначе, fallthrough → `0xB61A`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
36. Блок `BB_B61A` (0xB61A..0xB61C): 0xB61A: MOV R3,0xF0. Переходы CFG: fallthrough → 0xB61C. Побочные эффекты: чтение B(0xF0).
37. Блок `BB_B61C` (0xB61C..0xB636): 0xB61C: MOV DPTR,#0xF900; 0xB61F: MOV A,#0x0C; 0xB621: MOV 0xF0,R1; 0xB623: MUL AB; 0xB624: ADD A,0x3B; 0xB626: ADD A,0x82; 0xB628: MOV 0x82,A; 0xB62A: MOV A,R4; 0xB62B: MOVX @DPTR,A; 0xB62C: MOV A,#0xAC; 0xB62E: ADD A,R1; 0xB62F: MOV R0,A; 0xB630: MOV A,R3; 0xB631: MOV @R0,A; 0xB632: INC R1; 0xB633: CJNE R1,#0x04,0xB637. `BR-021`: условие `R1 ≠ #0x04; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB637`; иначе, fallthrough → `0xB636`. Побочные эффекты: чтение DPL(0x82), direct-data-0x3B; запись B(0xF0), DPL(0x82); запись XDATA через вычисляемый DPTR.
38. Блок `BB_B636` (0xB636..0xB637): 0xB636: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
39. Блок `BB_B637` (0xB637..0xB63A): 0xB637: LJMP 0xB562. Переходы CFG: jump → 0xB562. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
```
<!-- SEMANTIC:trace:END -->


#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 169/169 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
42 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNB516-BB_B516-TAKEN`, `CFG-MOD00_FNB516-BB_B516-FALLTHROUGH`, `CFG-MOD00_FNB516-BB_B523-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xb516 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNB516-BB_B516-TAKEN`, `CFG-MOD00_FNB516-BB_B516-FALLTHROUGH`, `CFG-MOD00_FNB516-BB_B523-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:13969-14196`.
- Listing evidence: pinned ASEM listing, lines `36235-36496`, PC `0xB516`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `169/169` instruction-byte matches.

---
id: SPEC-shared-runtime-010
module: shared-runtime
tier: A-core
status: locked
address_bin: 0xB63A
address_listing: 0xB63A
source_file: j7es.asm
reference_name: KNOCK_CORR_UOZ
openj7_name: MOD00_FNB63A
parent: null
depends_on: []
sfrs: ["B", "DPL"]
vars: ["direct-data-0x3A", "direct-data-0x58", "direct-data-0x71", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-010` — общий вычислительный узел 0xB63A

- Function ID: `MOD00_FNB63A`
- Entry: `0xB63A`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xB53B..0xB6F4`
- Входы/выходы машинного профиля: чтение: B(0xF0), DPL(0x82), IDATA-0x1F.bit7, IDATA-0x20.bit7, IDATA-0x21.bit0, IDATA-0x28.bit3, direct-data-0x3A, direct-data-0x58, direct-data-0x71; запись: B(0xF0), DPL(0x82), EAL, IDATA-0x28.bit5, direct-data-0x3A, direct-data-0x71; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB63A` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), DPL(0x82), IDATA-0x1F.bit7, IDATA-0x20.bit7, IDATA-0x21.bit0, IDATA-0x28.bit3, direct-data-0x3A, direct-data-0x58, direct-data-0x71; запись: B(0xF0), DPL(0x82), EAL, IDATA-0x28.bit5, direct-data-0x3A, direct-data-0x71; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Проверить `RAM_2C.3`. **BR-001:** Если бит установлен — taken к шагу 3; иначе fallthrough к шагу 2. Побочные эффекты: читается режим сброса.
2. Очистить `RAM_3A`, счётчики каналов `XDATA[0xF86B..0xF86E]` и рабочие значения `IDATA[0xAC..0xAF]`; перейти к проверке ошибок. Побочные эффекты: сбрасывается состояние четырёх каналов.
3. Проверить `RAM_23.7`, `RAM_24.7`, `RAM_25.0`. **BR-002:** Если есть ошибка — taken к шагу 4; иначе fallthrough к шагу 5. Побочные эффекты: читаются флаги диагностики.
4. Для всех четырёх каналов записать в `IDATA[0xAC..0xAF]` минимум из `CODE[0x60B4]` и `CODE[0x71E8][RPM_RT_32]`; завершить. Побочные эффекты: устанавливается ограниченная защитная коррекция.
5. Очистить `RAM_2C.5`, установить индекс `i=0` и перейти к обработке каналов. Побочные эффекты: инициализируется проход.
6. Прочитать `IDATA[0xAC+i]`, маску канала `CODE[0x5EE0][i]` и атомарно потребить соответствующий бит `RAM_71`. **BR-003:** Если событие канала было отмечено — taken к шагу 8; иначе fallthrough к шагу 7. Побочные эффекты: сбрасывается обработанный бит события.
7. При отсутствии события увеличивать `XDATA[0xF86B+i]` до интервала `XDATA[0xF954]`. До истечения интервала сохранить значение; после истечения обнулить счётчик, уменьшить рабочую коррекцию на единицу при ненулевом значении и снять признак канала в `RAM_3A`. Перейти к шагу 9. Побочные эффекты: коррекция плавно уменьшается.
8. При событии установить `RAM_2C.5`; если канал уже отмечен и `XDATA[0xF86B+i] < XDATA[0xF953]`, увеличить его рабочую коррекцию на четыре. Затем обнулить счётчик и отметить канал в `RAM_3A`. Побочные эффекты: коррекция канала увеличивается ступенью.
9. Ограничить `IDATA[0xAC+i]` максимумом `CODE[0x71E8][RPM_RT_32]`. **BR-004:** Если `i<3` — taken к шагу 6; иначе fallthrough к шагу 10. Побочные эффекты: сохраняется ограниченная коррекция канала.
10. Завершить после четырёх каналов. Побочные эффекты: обновлены рабочие значения и счётчики.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

Трасса оставлена для адресной сверки; Mermaid-схема строится только по семантическому алгоритму выше.

```text
1. Блок `BB_B53B` (0xB53B..0xB54B): 0xB53B: MOV DPTR,#0x60B4; 0xB53E: CLR A; 0xB53F: MOVC A,@A+DPTR; 0xB540: MOV 0xF0,A; 0xB542: MOV DPTR,#0x71E8; 0xB545: MOV A,0x58; 0xB547: MOVC A,@A+DPTR; 0xB548: CJNE A,0xF0,0xB54B. `BR-001`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB54B`; иначе, fallthrough → `0xB54B`. Побочные эффекты: чтение B(0xF0), direct-data-0x58; запись B(0xF0); чтение CODE через MOVC.
2. Блок `BB_B54B` (0xB54B..0xB54D): 0xB54B: JC 0xB54F. `BR-002`: условие `CY=1`; если истинно, taken → `0xB54F`; иначе, fallthrough → `0xB54D`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
3. Блок `BB_B54D` (0xB54D..0xB54F): 0xB54D: MOV A,0xF0. Переходы CFG: fallthrough → 0xB54F. Побочные эффекты: чтение B(0xF0).
4. Блок `BB_B54F` (0xB54F..0xB553): 0xB54F: MOV R1,#0x04; 0xB551: MOV R0,#0xAC. Переходы CFG: fallthrough → 0xB553. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
5. Блок `BB_B553` (0xB553..0xB557): 0xB553: MOV @R0,A; 0xB554: INC R0; 0xB555: DJNZ R1,0xB553. `BR-003`: условие `после декремента R1 ≠ 0`; если истинно, taken → `0xB553`; иначе, fallthrough → `0xB557`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
6. Блок `BB_B557` (0xB557..0xB558): 0xB557: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
7. Блок `BB_B63A` (0xB63A..0xB63D): 0xB63A: JB bit 0x63,0xB657. `BR-004`: условие `bit 0x63=1`; если истинно, taken → `0xB657`; иначе, fallthrough → `0xB63D`. Побочные эффекты: чтение IDATA-0x28.bit3.
8. Блок `BB_B63D` (0xB63D..0xB647): 0xB63D: MOV 0x3A,#0x00; 0xB640: MOV 0xF0,#0x04; 0xB643: MOV DPTR,#0xF86B; 0xB646: CLR A. Переходы CFG: fallthrough → 0xB647. Побочные эффекты: запись B(0xF0), direct-data-0x3A.
9. Блок `BB_B647` (0xB647..0xB64C): 0xB647: MOVX @DPTR,A; 0xB648: INC DPTR; 0xB649: DJNZ 0xF0,0xB647. `BR-005`: условие `после декремента 0xF0 ≠ 0`; если истинно, taken → `0xB647`; иначе, fallthrough → `0xB64C`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); запись XDATA через вычисляемый DPTR.
10. Блок `BB_B64C` (0xB64C..0xB651): 0xB64C: MOV 0xF0,#0x04; 0xB64F: MOV R0,#0xAC. Переходы CFG: fallthrough → 0xB651. Побочные эффекты: запись B(0xF0).
11. Блок `BB_B651` (0xB651..0xB657): 0xB651: MOV @R0,#0x00; 0xB653: INC R0; 0xB654: DJNZ 0xF0,0xB651. `BR-006`: условие `после декремента 0xF0 ≠ 0`; если истинно, taken → `0xB651`; иначе, fallthrough → `0xB657`. Побочные эффекты: чтение B(0xF0); запись B(0xF0).
12. Блок `BB_B657` (0xB657..0xB65F): 0xB657: MOV C,bit 0x1F; 0xB659: ORL C,bit 0x27; 0xB65B: ORL C,bit 0x28; 0xB65D: JNC 0xB662. `BR-007`: условие `CY=0`; если истинно, taken → `0xB662`; иначе, fallthrough → `0xB65F`. Побочные эффекты: чтение IDATA-0x1F.bit7, IDATA-0x20.bit7, IDATA-0x21.bit0.
13. Блок `BB_B65F` (0xB65F..0xB662): 0xB65F: LJMP 0xB53B. Переходы CFG: jump → 0xB53B. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
14. Блок `BB_B662` (0xB662..0xB666): 0xB662: MOV R1,#0x00; 0xB664: CLR bit 0x65. Переходы CFG: fallthrough → 0xB666. Побочные эффекты: запись IDATA-0x28.bit5.
15. Блок `BB_B666` (0xB666..0xB684): 0xB666: MOV A,#0xAC; 0xB668: ADD A,R1; 0xB669: MOV R0,A; 0xB66A: MOV A,@R0; 0xB66B: MOV R3,A; 0xB66C: MOV DPTR,#0x5EE0; 0xB66F: MOV A,R1; 0xB670: MOVC A,@A+DPTR; 0xB671: MOV 0xF0,A; 0xB673: MOV R2,A; 0xB674: CLR bit 0xAF; 0xB676: MOV A,0x71; 0xB678: ANL 0xF0,A; 0xB67A: XRL A,0xF0; 0xB67C: MOV 0x71,A; 0xB67E: SETB bit 0xAF; 0xB680: MOV A,0xF0; 0xB682: JNZ 0xB6AA. `BR-008`: условие `ACC≠0`; если истинно, taken → `0xB6AA`; иначе, fallthrough → `0xB684`. Побочные эффекты: чтение B(0xF0), direct-data-0x71; запись B(0xF0), EAL, direct-data-0x71; чтение CODE через MOVC.
16. Блок `BB_B684` (0xB684..0xB698): 0xB684: MOV DPTR,#0xF954; 0xB687: MOVX A,@DPTR; 0xB688: MOV 0xF0,A; 0xB68A: MOV DPTR,#0xF86B; 0xB68D: MOV A,0x82; 0xB68F: ADD A,R1; 0xB690: MOV 0x82,A; 0xB692: MOVX A,@DPTR; 0xB693: CLR C; 0xB694: SUBB A,0xF0; 0xB696: JNC 0xB69E. `BR-009`: условие `CY=0`; если истинно, taken → `0xB69E`; иначе, fallthrough → `0xB698`. Побочные эффекты: чтение B(0xF0), DPL(0x82); запись B(0xF0), DPL(0x82); чтение XDATA через вычисляемый DPTR.
17. Блок `BB_B698` (0xB698..0xB69E): 0xB698: ADD A,0xF0; 0xB69A: INC A; 0xB69B: MOVX @DPTR,A; 0xB69C: SJMP 0xB6D6. Переходы CFG: jump → 0xB6D6. Побочные эффекты: чтение B(0xF0); запись XDATA через вычисляемый DPTR.
18. Блок `BB_B69E` (0xB69E..0xB6A3): 0xB69E: CLR A; 0xB69F: MOVX @DPTR,A; 0xB6A0: MOV A,R3; 0xB6A1: JZ 0xB6A4. `BR-010`: условие `ACC=0`; если истинно, taken → `0xB6A4`; иначе, fallthrough → `0xB6A3`. Побочные эффекты: запись XDATA через вычисляемый DPTR.
19. Блок `BB_B6A3` (0xB6A3..0xB6A4): 0xB6A3: DEC R3. Переходы CFG: fallthrough → 0xB6A4. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
20. Блок `BB_B6A4` (0xB6A4..0xB6AA): 0xB6A4: MOV A,R2; 0xB6A5: CPL A; 0xB6A6: ANL 0x3A,A; 0xB6A8: SJMP 0xB6D6. Переходы CFG: jump → 0xB6D6. Побочные эффекты: чтение direct-data-0x3A; запись direct-data-0x3A.
21. Блок `BB_B6AA` (0xB6AA..0xB6B1): 0xB6AA: SETB bit 0x65; 0xB6AC: MOV A,0x3A; 0xB6AE: ANL A,R2; 0xB6AF: JZ 0xB6C9. `BR-011`: условие `ACC=0`; если истинно, taken → `0xB6C9`; иначе, fallthrough → `0xB6B1`. Побочные эффекты: чтение direct-data-0x3A; запись IDATA-0x28.bit5.
22. Блок `BB_B6B1` (0xB6B1..0xB6C5): 0xB6B1: MOV DPTR,#0xF953; 0xB6B4: MOVX A,@DPTR; 0xB6B5: MOV 0xF0,A; 0xB6B7: MOV DPTR,#0xF86B; 0xB6BA: MOV A,0x82; 0xB6BC: ADD A,R1; 0xB6BD: MOV 0x82,A; 0xB6BF: MOVX A,@DPTR; 0xB6C0: CLR C; 0xB6C1: SUBB A,0xF0; 0xB6C3: JNC 0xB6C9. `BR-012`: условие `CY=0`; если истинно, taken → `0xB6C9`; иначе, fallthrough → `0xB6C5`. Побочные эффекты: чтение B(0xF0), DPL(0x82); запись B(0xF0), DPL(0x82); чтение XDATA через вычисляемый DPTR.
23. Блок `BB_B6C5` (0xB6C5..0xB6C9): 0xB6C5: INC R3; 0xB6C6: INC R3; 0xB6C7: INC R3; 0xB6C8: INC R3. Переходы CFG: fallthrough → 0xB6C9. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
24. Блок `BB_B6C9` (0xB6C9..0xB6D6): 0xB6C9: MOV DPTR,#0xF86B; 0xB6CC: MOV A,0x82; 0xB6CE: ADD A,R1; 0xB6CF: MOV 0x82,A; 0xB6D1: CLR A; 0xB6D2: MOVX @DPTR,A; 0xB6D3: MOV A,R2; 0xB6D4: ORL 0x3A,A. Переходы CFG: fallthrough → 0xB6D6. Побочные эффекты: чтение DPL(0x82), direct-data-0x3A; запись DPL(0x82), direct-data-0x3A; запись XDATA через вычисляемый DPTR.
25. Блок `BB_B6D6` (0xB6D6..0xB6E2): 0xB6D6: MOV DPTR,#0x71E8; 0xB6D9: MOV A,0x58; 0xB6DB: MOVC A,@A+DPTR; 0xB6DC: MOV 0xF0,A; 0xB6DE: MOV A,R3; 0xB6DF: CJNE A,0xF0,0xB6E2. `BR-013`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB6E2`; иначе, fallthrough → `0xB6E2`. Побочные эффекты: чтение B(0xF0), direct-data-0x58; запись B(0xF0); чтение CODE через MOVC.
26. Блок `BB_B6E2` (0xB6E2..0xB6E4): 0xB6E2: JC 0xB6E6. `BR-014`: условие `CY=1`; если истинно, taken → `0xB6E6`; иначе, fallthrough → `0xB6E4`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
27. Блок `BB_B6E4` (0xB6E4..0xB6E6): 0xB6E4: MOV R3,0xF0. Переходы CFG: fallthrough → 0xB6E6. Побочные эффекты: чтение B(0xF0).
28. Блок `BB_B6E6` (0xB6E6..0xB6F0): 0xB6E6: MOV A,#0xAC; 0xB6E8: ADD A,R1; 0xB6E9: MOV R0,A; 0xB6EA: MOV A,R3; 0xB6EB: MOV @R0,A; 0xB6EC: INC R1; 0xB6ED: CJNE R1,#0x04,0xB6F1. `BR-015`: условие `R1 ≠ #0x04; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB6F1`; иначе, fallthrough → `0xB6F0`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
29. Блок `BB_B6F0` (0xB6F0..0xB6F1): 0xB6F0: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
30. Блок `BB_B6F1` (0xB6F1..0xB6F4): 0xB6F1: LJMP 0xB666. Переходы CFG: jump → 0xB666. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
```
<!-- SEMANTIC:trace:END -->


#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 122/122 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
30 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNB63A-BB_B53B-TAKEN`, `CFG-MOD00_FNB63A-BB_B53B-FALLTHROUGH`, `CFG-MOD00_FNB63A-BB_B54B-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xb63a по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNB63A-BB_B53B-TAKEN`, `CFG-MOD00_FNB63A-BB_B53B-FALLTHROUGH`, `CFG-MOD00_FNB63A-BB_B54B-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:13994-14349`.
- Listing evidence: pinned ASEM listing, lines `36260-36667`, PC `0xB63A`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `122/122` instruction-byte matches.

---
id: SPEC-shared-runtime-011
module: shared-runtime
tier: A-helper
status: reviewed
address_bin: 0xB862
address_listing: 0xB862
source_file: j7es.asm
reference_name: code_B73C
openj7_name: MOD00_FNB862
parent: null
depends_on: []
sfrs: ["B"]
vars: ["direct-data-0x7A", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-011` — общий вычислительный узел 0xB862

- Function ID: `MOD00_FNB862`
- Entry: `0xB862`
- Tier: A-helper
- Complexity: complex
- Status: reviewed
- CFG branch scope: `0xB862..0xB940`
- Входы/выходы машинного профиля: чтение: B(0xF0), SFR-bit-0xE0, SFR-bit-0xE1, SFR-bit-0xE7, direct-data-0x7A; запись: B(0xF0), SFR-bit-0xE0, SFR-bit-0xE1; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAF08.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xB862` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), SFR-bit-0xE0, SFR-bit-0xE1, SFR-bit-0xE7, direct-data-0x7A; запись: B(0xF0), SFR-bit-0xE0, SFR-bit-0xE1; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xAF08. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Проверить разрешение по передаче и режиму `XDATA[0xF952]`, `XDATA[0xFA94].0`. **BR-001:** Если любое условие запрещает коррекцию — taken к шагу 2; иначе fallthrough к шагу 3. Побочные эффекты: читаются режимные данные.
2. Записать ноль в `XDATA[0xF9A0]`; если причина запрета — `XDATA[0xFA94].1`, дополнительно очистить биты 0 и 1 этого байта. Завершить. Побочные эффекты: сбрасывается динамическая поправка и при необходимости её флаги.
3. Проверить `DEV_FLAGS & 0x04`. **BR-002:** Если бит установлен — taken к шагу 10; иначе fallthrough к шагу 4. Побочные эффекты: читается флаг режима.
4. Прочитать `XDATA[0xF94C]`. **BR-003:** Если бит 7 установлен — taken к шагу 5; иначе fallthrough к шагу 7 (ветвь разгона). Побочные эффекты: читается исходная коррекция.
5. В ветви замедления сравнить `XDATA[0xFF46]` с числом циклов `CODE[0x5FFE]`. **BR-004:** Если требуемое число циклов ещё не достигнуто — taken к шагу 2; иначе fallthrough к шагу 6. Побочные эффекты: читается счётчик и порог.
6. Вычислить модуль коррекции за вычетом порога стационарности `CODE[0x5FF3]`, умножить на восемь и коэффициент `CODE[0x60C4]`, ограничить максимумом `CODE[0x60AC]`, затем записать результат в `XDATA[0xF9A0]`. Завершить. Побочные эффекты: формируется ограниченная поправка для ветви замедления.
7. В ветви разгона увеличить `XDATA[0xFF46]` и сравнить с порогом `CODE[0x5FFD]`. **BR-005:** Если порог ещё не достигнут — taken к шагу 2; иначе fallthrough к шагу 8. Побочные эффекты: обновляется счётчик циклов.
8. Вычесть порог стационарности `CODE[0x5FF3]` из текущей величины `XDATA[0xF94C]` с нижней границей ноль; умножить на восемь и коэффициент `CODE[0x7594][XDATA[0xF952]]`, насытить до байта и ограничить значением `CODE[0x5FF4]`. Побочные эффекты: рассчитывается ограниченная поправка ветви разгона.
9. Преобразовать ограниченную величину в отрицательную знаковую поправку и записать её в `XDATA[0xF9A0]`. Побочные эффекты: публикуется результат ветви разгона.
10. Завершить без изменения `XDATA[0xF9A0]`. Побочные эффекты: отсутствуют.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

Трасса оставлена для адресной сверки; Mermaid-схема строится только по семантическому алгоритму выше.

```text
1. Блок `BB_B862` (0xB862..0xB868): 0xB862: MOV DPTR,#0xF952; 0xB865: MOVX A,@DPTR; 0xB866: JZ 0xB86F. `BR-001`: условие `ACC=0`; если истинно, taken → `0xB86F`; иначе, fallthrough → `0xB868`. Побочные эффекты: чтение XDATA через вычисляемый DPTR.
2. Блок `BB_B868` (0xB868..0xB86F): 0xB868: MOV DPTR,#0xFA94; 0xB86B: MOVX A,@DPTR; 0xB86C: JB bit 0xE0,0xB875. `BR-002`: условие `bit 0xE0=1`; если истинно, taken → `0xB875`; иначе, fallthrough → `0xB86F`. Побочные эффекты: чтение SFR-bit-0xE0; чтение XDATA через вычисляемый DPTR.
3. Блок `BB_B86F` (0xB86F..0xB875): 0xB86F: CLR A; 0xB870: MOV DPTR,#0xF9A0; 0xB873: MOVX @DPTR,A; 0xB874: RET . Побочные эффекты: запись XDATA через вычисляемый DPTR.
4. Блок `BB_B875` (0xB875..0xB878): 0xB875: JB bit 0xE1,0xB8E9. `BR-003`: условие `bit 0xE1=1`; если истинно, taken → `0xB8E9`; иначе, fallthrough → `0xB878`. Побочные эффекты: чтение SFR-bit-0xE1.
5. Блок `BB_B878` (0xB878..0xB87E): 0xB878: MOV A,0x7A; 0xB87A: ANL A,#0x04; 0xB87C: JZ 0xB87F. `BR-004`: условие `ACC=0`; если истинно, taken → `0xB87F`; иначе, fallthrough → `0xB87E`. Побочные эффекты: чтение direct-data-0x7A.
6. Блок `BB_B87E` (0xB87E..0xB87F): 0xB87E: RET . Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
7. Блок `BB_B87F` (0xB87F..0xB887): 0xB87F: MOV DPTR,#0xF94C; 0xB882: MOVX A,@DPTR; 0xB883: MOV R0,A; 0xB884: JNB bit 0xE7,0xB8D7. `BR-005`: условие `bit 0xE7=0`; если истинно, taken → `0xB8D7`; иначе, fallthrough → `0xB887`. Побочные эффекты: чтение SFR-bit-0xE7; чтение XDATA через вычисляемый DPTR.
8. Блок `BB_B887` (0xB887..0xB895): 0xB887: MOV DPTR,#0xFF46; 0xB88A: MOVX A,@DPTR; 0xB88B: MOV 0xF0,A; 0xB88D: MOV DPTR,#0x5FFE; 0xB890: CLR A; 0xB891: MOVC A,@A+DPTR; 0xB892: CJNE A,0xF0,0xB895. `BR-006`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB895`; иначе, fallthrough → `0xB895`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR.
9. Блок `BB_B895` (0xB895..0xB897): 0xB895: JNC 0xB89A. `BR-007`: условие `CY=0`; если истинно, taken → `0xB89A`; иначе, fallthrough → `0xB897`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
10. Блок `BB_B897` (0xB897..0xB89A): 0xB897: LJMP 0xB8E9. Переходы CFG: jump → 0xB8E9. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
11. Блок `BB_B89A` (0xB89A..0xB8AA): 0xB89A: MOV DPTR,#0x5FF3; 0xB89D: CLR A; 0xB89E: MOVC A,@A+DPTR; 0xB89F: MOV 0xF0,A; 0xB8A1: MOV A,R0; 0xB8A2: CPL A; 0xB8A3: INC A; 0xB8A4: MOV R0,A; 0xB8A5: CLR C; 0xB8A6: SUBB A,0xF0; 0xB8A8: JNC 0xB8AC. `BR-008`: условие `CY=0`; если истинно, taken → `0xB8AC`; иначе, fallthrough → `0xB8AA`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC.
12. Блок `BB_B8AA` (0xB8AA..0xB8AC): 0xB8AA: MOV R0,#0x00. Переходы CFG: fallthrough → 0xB8AC. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
13. Блок `BB_B8AC` (0xB8AC..0xB8BE): 0xB8AC: MOV A,R0; 0xB8AD: MOV 0xF0,#0x08; 0xB8B0: MUL AB; 0xB8B1: MOV R0,A; 0xB8B2: MOV R1,0xF0; 0xB8B4: MOV DPTR,#0x60C4; 0xB8B7: CLR A; 0xB8B8: MOVC A,@A+DPTR; 0xB8B9: MOV 0xF0,A; 0xB8BB: LCALL 0xAF08. Переходы CFG: fallthrough → 0xB8BE, call → 0xAF08. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC; вызов(ы) 0xAF08.
14. Блок `BB_B8BE` (0xB8BE..0xB8C1): 0xB8BE: MOV A,R1; 0xB8BF: JNZ 0xB8C4. `BR-009`: условие `ACC≠0`; если истинно, taken → `0xB8C4`; иначе, fallthrough → `0xB8C1`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
15. Блок `BB_B8C1` (0xB8C1..0xB8C4): 0xB8C1: MOV A,R0; 0xB8C2: SJMP 0xB8C6. Переходы CFG: jump → 0xB8C6. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
16. Блок `BB_B8C4` (0xB8C4..0xB8C6): 0xB8C4: MOV A,#0xFF. Переходы CFG: fallthrough → 0xB8C6. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
17. Блок `BB_B8C6` (0xB8C6..0xB8D0): 0xB8C6: MOV 0xF0,A; 0xB8C8: MOV DPTR,#0x60AC; 0xB8CB: CLR A; 0xB8CC: MOVC A,@A+DPTR; 0xB8CD: CJNE A,0xF0,0xB8D0. `BR-010`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB8D0`; иначе, fallthrough → `0xB8D0`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC.
18. Блок `BB_B8D0` (0xB8D0..0xB8D2): 0xB8D0: JC 0xB8D4. `BR-011`: условие `CY=1`; если истинно, taken → `0xB8D4`; иначе, fallthrough → `0xB8D2`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
19. Блок `BB_B8D2` (0xB8D2..0xB8D4): 0xB8D2: MOV A,0xF0. Переходы CFG: fallthrough → 0xB8D4. Побочные эффекты: чтение B(0xF0).
20. Блок `BB_B8D4` (0xB8D4..0xB8D7): 0xB8D4: LJMP 0xB93B. Переходы CFG: jump → 0xB93B. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
21. Блок `BB_B8D7` (0xB8D7..0xB8E7): 0xB8D7: MOV DPTR,#0xFF46; 0xB8DA: MOVX A,@DPTR; 0xB8DB: INC A; 0xB8DC: MOVX @DPTR,A; 0xB8DD: MOV 0xF0,A; 0xB8DF: MOV DPTR,#0x5FFD; 0xB8E2: CLR A; 0xB8E3: MOVC A,@A+DPTR; 0xB8E4: CJNE A,0xF0,0xB8E7. `BR-012`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB8E7`; иначе, fallthrough → `0xB8E7`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); запись XDATA через вычисляемый DPTR; чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR.
22. Блок `BB_B8E7` (0xB8E7..0xB8E9): 0xB8E7: JNC 0xB8FB. `BR-013`: условие `CY=0`; если истинно, taken → `0xB8FB`; иначе, fallthrough → `0xB8E9`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
23. Блок `BB_B8E9` (0xB8E9..0xB8FB): 0xB8E9: CLR A; 0xB8EA: MOV DPTR,#0xF9A0; 0xB8ED: MOVX @DPTR,A; 0xB8EE: MOV DPTR,#0xFA94; 0xB8F1: MOVX A,@DPTR; 0xB8F2: CLR bit 0xE0; 0xB8F4: CLR bit 0xE1; 0xB8F6: MOV DPTR,#0xFA94; 0xB8F9: MOVX @DPTR,A; 0xB8FA: RET . Побочные эффекты: запись SFR-bit-0xE0, SFR-bit-0xE1; запись XDATA через вычисляемый DPTR; чтение XDATA через вычисляемый DPTR.
24. Блок `BB_B8FB` (0xB8FB..0xB908): 0xB8FB: MOV DPTR,#0x5FF3; 0xB8FE: CLR A; 0xB8FF: MOVC A,@A+DPTR; 0xB900: MOV 0xF0,A; 0xB902: MOV A,R0; 0xB903: CLR C; 0xB904: SUBB A,0xF0; 0xB906: JNC 0xB90A. `BR-014`: условие `CY=0`; если истинно, taken → `0xB90A`; иначе, fallthrough → `0xB908`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC.
25. Блок `BB_B908` (0xB908..0xB90A): 0xB908: MOV R0,#0x00. Переходы CFG: fallthrough → 0xB90A. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
26. Блок `BB_B90A` (0xB90A..0xB91F): 0xB90A: MOV A,R0; 0xB90B: MOV 0xF0,#0x08; 0xB90E: MUL AB; 0xB90F: MOV R0,A; 0xB910: MOV R1,0xF0; 0xB912: MOV DPTR,#0xF952; 0xB915: MOVX A,@DPTR; 0xB916: MOV DPTR,#0x7594; 0xB919: MOVC A,@A+DPTR; 0xB91A: MOV 0xF0,A; 0xB91C: LCALL 0xAF08. Переходы CFG: fallthrough → 0xB91F, call → 0xAF08. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR; вызов(ы) 0xAF08.
27. Блок `BB_B91F` (0xB91F..0xB922): 0xB91F: MOV A,R1; 0xB920: JNZ 0xB925. `BR-015`: условие `ACC≠0`; если истинно, taken → `0xB925`; иначе, fallthrough → `0xB922`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
28. Блок `BB_B922` (0xB922..0xB925): 0xB922: MOV A,R0; 0xB923: SJMP 0xB927. Переходы CFG: jump → 0xB927. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
29. Блок `BB_B925` (0xB925..0xB927): 0xB925: MOV A,#0xFF. Переходы CFG: fallthrough → 0xB927. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
30. Блок `BB_B927` (0xB927..0xB931): 0xB927: MOV 0xF0,A; 0xB929: MOV DPTR,#0x5FF4; 0xB92C: CLR A; 0xB92D: MOVC A,@A+DPTR; 0xB92E: CJNE A,0xF0,0xB931. `BR-016`: условие `A ≠ 0xF0; CY задаёт беззнаковое сравнение <`; если истинно, taken → `0xB931`; иначе, fallthrough → `0xB931`. Побочные эффекты: чтение B(0xF0); запись B(0xF0); чтение CODE через MOVC.
31. Блок `BB_B931` (0xB931..0xB933): 0xB931: JC 0xB935. `BR-017`: условие `CY=1`; если истинно, taken → `0xB935`; иначе, fallthrough → `0xB933`. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
32. Блок `BB_B933` (0xB933..0xB935): 0xB933: SJMP 0xB937. Переходы CFG: jump → 0xB937. Побочные эффекты: регистры и флаги согласно перечисленным операциям; внешних прямых записей нет.
33. Блок `BB_B935` (0xB935..0xB937): 0xB935: MOV 0xF0,A. Переходы CFG: fallthrough → 0xB937. Побочные эффекты: запись B(0xF0).
34. Блок `BB_B937` (0xB937..0xB93B): 0xB937: MOV A,0xF0; 0xB939: CPL A; 0xB93A: INC A. Переходы CFG: fallthrough → 0xB93B. Побочные эффекты: чтение B(0xF0).
35. Блок `BB_B93B` (0xB93B..0xB940): 0xB93B: MOV DPTR,#0xF9A0; 0xB93E: MOVX @DPTR,A; 0xB93F: RET . Побочные эффекты: запись XDATA через вычисляемый DPTR.
```
<!-- SEMANTIC:trace:END -->


#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 122/122 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
34 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNB862-BB_B862-TAKEN`, `CFG-MOD00_FNB862-BB_B862-FALLTHROUGH`, `CFG-MOD00_FNB862-BB_B868-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xb862 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNB862-BB_B862-TAKEN`, `CFG-MOD00_FNB862-BB_B862-FALLTHROUGH`, `CFG-MOD00_FNB862-BB_B868-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:14656-14830`.
- Listing evidence: pinned ASEM listing, lines `37027-37228`, PC `0xB862`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `122/122` instruction-byte matches.

---
id: SPEC-shared-runtime-012
module: shared-runtime
tier: A-core
status: locked
address_bin: 0xDE49
address_listing: 0xDE49
source_file: j7es.asm
reference_name: code_E924
openj7_name: MOD00_FNDE49
parent: null
depends_on: []
sfrs: ["B"]
vars: ["direct-data-0x52", "direct-data-0x58", "чтение CODE через MOVC"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-012` — общий вычислительный узел 0xDE49

- Function ID: `MOD00_FNDE49`
- Entry: `0xDE49`
- Tier: A-core
- Complexity: medium
- Status: locked
- CFG branch scope: `0xDE49..0xDE58`
- Входы/выходы машинного профиля: чтение: B(0xF0), direct-data-0x52, direct-data-0x58; запись: B(0xF0), IDATA-0x27.bit2; косвенный доступ: чтение CODE через MOVC.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xDE49` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), direct-data-0x52, direct-data-0x58; запись: B(0xF0), IDATA-0x27.bit2; косвенный доступ: чтение CODE через MOVC. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать таблицу CODE от базы `0x6EEF` по индексу `0x58` и сравнить полученный порог со значением `0x52`. Побочные эффекты: таблица и оба входных байта читаются; изменяются `A` и флаг переноса.
2. Установить `IDATA[0x27].2`, если табличное значение меньше входного `0x52`; иначе оставить бит сброшенным. Побочные эффекты: изменяется только `IDATA[0x27].2`; таблица CODE не меняется.
3. Вернуть управление вызывающему коду. Побочные эффекты: результат сравнения остаётся в бите `IDATA[0x27].2`; стековый адрес возврата снимается со стека.
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 8/8 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
3 measured reference-BIN vector(s) связаны с этим item; примеры: `SHARED-MOD00_FNDE49-ENTRY-01`, `SHARED-MOD00_FNDE49-ENTRY-02`, `SHARED-MOD00_FNDE49-ENTRY-03`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xde49 по зафиксированному address/control-flow профилю.

- Vectors ref: `SHARED-MOD00_FNDE49-ENTRY-01`, `SHARED-MOD00_FNDE49-ENTRY-02`, `SHARED-MOD00_FNDE49-ENTRY-03`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:19806-19813`.
- Listing evidence: pinned ASEM listing, lines `46437-46445`, PC `0xDE49`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `8/8` instruction-byte matches.

---
id: SPEC-shared-runtime-013
module: shared-runtime
tier: A-core
status: locked
address_bin: 0xDEFC
address_listing: 0xDEFC
source_file: j7es.asm
reference_name: code_E984
openj7_name: MOD00_FNDEFC
parent: null
depends_on: []
sfrs: ["B"]
vars: ["direct-data-0x57", "direct-data-0x5C", "direct-data-0x60", "direct-data-0x62", "direct-data-0x7A", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-013` — общий вычислительный узел 0xDEFC

- Function ID: `MOD00_FNDEFC`
- Entry: `0xDEFC`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xDEFC..0xDF24`
- Входы/выходы машинного профиля: чтение: B(0xF0), IDATA-0x27.bit1, direct-data-0x57, direct-data-0x5C, direct-data-0x7A; запись: B(0xF0), direct-data-0x60, direct-data-0x62; косвенный доступ: чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xB00A.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xDEFC` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), IDATA-0x27.bit1, direct-data-0x57, direct-data-0x5C, direct-data-0x7A; запись: B(0xF0), direct-data-0x60, direct-data-0x62; косвенный доступ: чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR; вызовы: 0xB00A. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать байт калибровки CODE по адресу `0x5FFF` и сохранить его в рабочем поле `0x60`. `BR-001`: условие `IDATA[0x27].1=1`; taken → `возврат`; fallthrough → `шаг 2`. Побочные эффекты: читаются CODE и флаг; обновляется `0x60`.
2. Проверить бит 2 входного байта `0x7A`. `BR-002`: условие `(0x7A AND 0x04) ≠ 0`; taken → `возврат`; fallthrough → `шаг 3`. Побочные эффекты: читается `0x7A`; RAM/XDATA пока не меняются.
3. Передать `0x57` и `0x5C` табличному помощнику `MOD00_FN_B00A`, используя базу CODE `0x7877`. Побочные эффекты: вызывается связанный вычислительный узел; изменяются его выходные регистры и рабочие флаги.
4. Вычесть значение XDATA `0xF802` из результата помощника и сохранить разность в рабочем поле `0x62`. Побочные эффекты: читается `XDATA[0xF802]`, обновляется поле `0x62`, меняются рабочие регистры и флаги.
5. Вернуть управление вызывающему коду. Побочные эффекты: стековый адрес возврата снимается со стека; таблицы CODE остаются неизменными.
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 20/20 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
4 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNDEFC-BB_DEFC-TAKEN`, `CFG-MOD00_FNDEFC-BB_DEFC-FALLTHROUGH`, `CFG-MOD00_FNDEFC-BB_DF06-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xdefc по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNDEFC-BB_DEFC-TAKEN`, `CFG-MOD00_FNDEFC-BB_DEFC-FALLTHROUGH`, `CFG-MOD00_FNDEFC-BB_DF06-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:19904-19925`.
- Listing evidence: pinned ASEM listing, lines `46624-46646`, PC `0xDEFC`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `20/20` instruction-byte matches.

---
id: SPEC-shared-runtime-014
module: shared-runtime
tier: A-core
status: locked
address_bin: 0xDFC9
address_listing: 0xDFC9
source_file: j7es.asm
reference_name: CE_LAMP_FUNC
openj7_name: MOD00_FNDFC9
parent: null
depends_on: []
sfrs: ["B"]
vars: ["direct-data-0x49", "direct-data-0x55", "запись XDATA через вычисляемый DPTR", "чтение CODE через MOVC", "чтение XDATA через вычисляемый DPTR"]
tables: ["CODE-indirect-read"]
---

### `SPEC-shared-runtime-014` — общий вычислительный узел 0xDFC9

- Function ID: `MOD00_FNDFC9`
- Entry: `0xDFC9`
- Tier: A-core
- Complexity: complex
- Status: locked
- CFG branch scope: `0xDFC9..0xE02F`
- Входы/выходы машинного профиля: чтение: B(0xF0), SFR-bit-0xE7, SFR-bit-0xF6, SFR-bit-0xF7, direct-data-0x49, direct-data-0x55; запись: B(0xF0), IDATA-0x2A.bit0, SFR-bit-0xF7; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0xDFC9` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: B(0xF0), SFR-bit-0xE7, SFR-bit-0xF6, SFR-bit-0xF7, direct-data-0x49, direct-data-0x55; запись: B(0xF0), IDATA-0x2A.bit0, SFR-bit-0xF7; косвенный доступ: запись XDATA через вычисляемый DPTR, чтение CODE через MOVC, чтение XDATA через вычисляемый DPTR. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Прочитать состояние индикации `XDATA[0xF878]`, пороги включения/выключения `CODE[0x5EF6]` и `CODE[0x5EF7]`, а также целевую скорость `XDATA[0xF9A6]`. **BR-001:** Если текущие обороты удовлетворяют условию гистерезиса по целевой скорости и предыдущий флаг `B.7` подтверждает выключение — taken к шагу 3; иначе fallthrough к шагу 2. Побочные эффекты: читаются пороги и предыдущее состояние.
2. Снять флаг `B.7` перед температурной логикой. Побочные эффекты: отменяется прежний режим индикации по оборотам.
3. Сравнить `TWAT` с порогом перегрева `CODE[0x5EF8]`. **BR-002:** Если температура не выше порога — taken к шагу 4; иначе fallthrough к шагу 5. Побочные эффекты: читается температурный порог.
4. При нормальной температуре установить нулевую команду состояния лампы и перейти к шагу 7. Побочные эффекты: индикация перегрева выключена.
5. Если младшие шесть бит состояния `B` ненулевые, уменьшить их счётчик и вывести текущую фазу из `B.6`; иначе выбрать следующую фазу: при `B.6=0` записать `0x68` и установить фазовый флаг, при `B.6=1` записать `0x20` и сбросить его. Побочные эффекты: формируется чередующаяся температурная индикация.
6. При активном условии превышения оборотов установить команду `0x80`; иначе использовать результат температурной ветви. Побочные эффекты: приоритетное состояние по оборотам может заменить фазу перегрева.
7. Записать итоговый байт в `XDATA[0xF878]` и перенести вычисленный фазовый признак в `RAM_2E.0`; завершить. Побочные эффекты: публикуются состояние индикации и фазовый флаг.
<!-- SEMANTIC:algorithm:END -->

<!-- SEMANTIC:trace:BEGIN -->
#### Справочная поблочная трасса (не нормативный алгоритм)

Трасса оставлена для адресной сверки; Mermaid-схема строится только по семантическому алгоритму выше.

```text
1. Блок `BB_DFC9` (0xDFC9..0xDFD7): 0xDFC9: MOV DPTR,#0xF878; 0xDFCC: MOVX A,@DPTR; 0xDFCD: MOV 0xF0,A; 0xDFCF: MOV DPTR,#0x5EF6; 0xDFD2: CLR A; 0xDFD3: MOVC A,@A+DPTR; 0xDFD4: JB bit 0xE7,0xDFF7. `BR-001`: условие `bit 0xE7=1`; если истинно, taken → `0xDFF7`; иначе, fallthrough → `0xDFD7`. Побочные эффекты: чтение SFR-bit-0xE7; запись B(0xF0); чтение CODE через MOVC; чтение XDATA через вычисляемый DPTR.
2. Блок `BB_DFD7` (0xDFD7..0xDFE0): 0xDFD7: MOV R0,A; 0xDFD8: MOV DPTR,#0x5EF7; 0xDFDB: CLR A; 0xDFDC: MOVC A,@A+DPTR; 0xDFDD: JB bit 0xE7,0xDFF7. `BR-002`: условие `bit 0xE7=1`; если истинно, taken → `0xDFF7`; иначе, fallthrough → `0xDFE0`. Побочные эффекты: чтение SFR-bit-0xE7; чтение CODE через MOVC.
3. Блок `BB_DFE0` (0xDFE0..0xDFED): 0xDFE0: MOV R1,A; 0xDFE1: MOV DPTR,#0xF9A6; 0xDFE4: MOVX A,@DPTR; 0xDFE5: CLR C; 0xDFE6: SUBB A,R0; 0xDFE7: MOV R2,A; 0xDFE8: CLR C; 0xDFE9: SUBB A,0x55; 0xDFEB: JC 0xE023. `BR-003`: условие `CY=1`; если истинно, taken → `0xE023`; иначе, fallthrough → `0xDFED`. Побочные эффекты: чтение direct-data-0x55; чтение XDATA через вычисляемый DPTR.
4. Блок `BB_DFED` (0xDFED..0xDFF7): 0xDFED: MOV A,R2; 0xDFEE: CLR C; 0xDFEF: SUBB A,R1; 0xDFF0: CLR C; 0xDFF1: SUBB A,0x55; 0xDFF3: ANL C,bit 0xF7; 0xDFF5: JC 0xE023. `BR-004`: условие `CY=1`; если истинно, taken → `0xE023`; иначе, fallthrough → `0xDFF7`. Побочные эффекты: чтение SFR-bit-0xF7, direct-data-0x55.
5. Блок `BB_DFF7` (0xDFF7..0xE003): 0xDFF7: CLR bit 0xF7; 0xDFF9: MOV DPTR,#0x5EF8; 0xDFFC: CLR A; 0xDFFD: MOVC A,@A+DPTR; 0xDFFE: CLR C; 0xDFFF: SUBB A,0x49; 0xE001: JC 0xE008. `BR-005`: условие `CY=1`; если истинно, taken → `0xE008`; иначе, fallthrough → `0xE003`. Побочные эффекты: чтение direct-data-0x49; запись SFR-bit-0xF7; чтение CODE через MOVC.
6. Блок `BB_E003` (0xE003..0xE008): 0xE003: MOV 0xF0,#0x00; 0xE006: SJMP 0xE026. Переходы CFG: jump → 0xE026. Побочные эффекты: запись B(0xF0).
7. Блок `BB_E008` (0xE008..0xE00E): 0xE008: MOV A,0xF0; 0xE00A: ANL A,#0x3F; 0xE00C: JZ 0xE014. `BR-006`: условие `ACC=0`; если истинно, taken → `0xE014`; иначе, fallthrough → `0xE00E`. Побочные эффекты: чтение B(0xF0).
8. Блок `BB_E00E` (0xE00E..0xE014): 0xE00E: DEC 0xF0; 0xE010: MOV C,bit 0xF6; 0xE012: SJMP 0xE026. Переходы CFG: jump → 0xE026. Побочные эффекты: чтение B(0xF0), SFR-bit-0xF6; запись B(0xF0).
9. Блок `BB_E014` (0xE014..0xE017): 0xE014: JB bit 0xF6,0xE01D. `BR-007`: условие `bit 0xF6=1`; если истинно, taken → `0xE01D`; иначе, fallthrough → `0xE017`. Побочные эффекты: чтение SFR-bit-0xF6.
10. Блок `BB_E017` (0xE017..0xE01D): 0xE017: MOV 0xF0,#0x68; 0xE01A: SETB C; 0xE01B: SJMP 0xE026. Переходы CFG: jump → 0xE026. Побочные эффекты: запись B(0xF0).
11. Блок `BB_E01D` (0xE01D..0xE023): 0xE01D: MOV 0xF0,#0x20; 0xE020: CLR C; 0xE021: SJMP 0xE026. Переходы CFG: jump → 0xE026. Побочные эффекты: запись B(0xF0).
12. Блок `BB_E023` (0xE023..0xE026): 0xE023: MOV 0xF0,#0x80. Переходы CFG: fallthrough → 0xE026. Побочные эффекты: запись B(0xF0).
13. Блок `BB_E026` (0xE026..0xE02F): 0xE026: MOV A,0xF0; 0xE028: MOV DPTR,#0xF878; 0xE02B: MOVX @DPTR,A; 0xE02C: MOV bit 0x70,C; 0xE02E: RET . Побочные эффекты: чтение B(0xF0); запись IDATA-0x2A.bit0; запись XDATA через вычисляемый DPTR.
```
<!-- SEMANTIC:trace:END -->


#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 56/56 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
14 measured reference-BIN vector(s) связаны с этим item; примеры: `CFG-MOD00_FNDFC9-BB_DFC9-TAKEN`, `CFG-MOD00_FNDFC9-BB_DFC9-FALLTHROUGH`, `CFG-MOD00_FNDFC9-BB_DFD7-TAKEN`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Общий вычислительный узел 0xdfc9 по зафиксированному address/control-flow профилю.

- Vectors ref: `CFG-MOD00_FNDFC9-BB_DFC9-TAKEN`, `CFG-MOD00_FNDFC9-BB_DFC9-FALLTHROUGH`, `CFG-MOD00_FNDFC9-BB_DFD7-TAKEN`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:20042-20126`.
- Listing evidence: pinned ASEM listing, lines `46779-46879`, PC `0xDFC9`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `56/56` instruction-byte matches.
