# Timer / compare / capture — спецификация, этап 1

## Границы модуля

Реестр CFG-функций находится в `timer-roster.json`; здесь добавляются только
контракты, которые ранее не были полностью учтены в reset-and-startup.
Инвентарь покрывает timer vector roots, прямых владельцев timer SFR и вызовы
Timer-1 по call graph. 11 из 13 функций уже имеют полный контракт в
`reset-and-startup/SPEC.md`; этот модуль не дублирует и не пересчитывает их.

---
id: SPEC-timer-001
module: timer
tier: A-core
status: locked
address_bin: 0xD8C9
address_listing: 0xD8C9
source_file: source/j7es.asm
reference_name: code_E3DC
openj7_name: MOD00_FND8C9
parent: null
depends_on: []
sfrs: [S0RELL, DPSEL]
vars: []
tables: []
---
### `SPEC-timer-001` — запись периода Timer 1 и переход к инициализации очереди

- Function ID: `MOD00_FND8C9`
- CFG Functions: `MOD00_FND8C9`
- Entry: `0xD8C9`
- Tier: A-core
- Status: locked
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:18645–18649`, pinned snapshot `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst`, PC `0xD8C9`, bytes `78 A8 76 D0 86 AA 02 BF FA`
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, `0xD8C9..0xD8D1 = 78 A8 76 D0 86 AA 02 BF FA`
- SFR/биты: `S0RELL` — запись; `DPSEL` не меняется
- Переменные: `R0`, indirect `IDATA[0xA8]`, `MOD00_VAR7E` не читается
- Таблицы: —
- Вызовы: tail jump в `MOD00_FNBFFA`
- CFG branch scope: `0xD8C9..0xD8D2` (условных ветвей нет)
- Vectors ref: `TIMER-RELOAD-D8C9-DPSEL-00`, `TIMER-RELOAD-D8C9-DPSEL-03`, `TIMER-RELOAD-D8C9-DPSEL-0F`
- Vector profile: три debugger-entry-seeded пробы; natural vectors: 0

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->На входе управление передано на `0xD8C9`. Функция записывает константу `0xD0` во временный indirect byte `IDATA[0xA8]`, затем тем же значением загружает `S0RELL`. `DPSEL` сохраняется, поскольку код его не записывает. После записи управление передаётся без нового стекового кадра в инициализатор `MOD00_FNBFFA`. Никакая единица физического времени из байта `0xD0` сама по себе не выводится; делитель и частота внешнего тактового сигнала принадлежат вызывающему timer-профилю.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Выбрать ячейку внутренней памяти `0xA8` как рабочую. Побочные эффекты: изменяется только `R0` активного банка.
2. Записать `0xD0` в выбранную ячейку `IDATA[0xA8]`. Побочные эффекты: обновляется один временный байт внутренней памяти.
3. Передать значение `IDATA[0xA8]` в `S0RELL`. Побочные эффекты: `S0RELL` становится `0xD0`; `DPSEL` и общая RAM не меняются.
4. Передать управление `MOD00_FNBFFA` без создания дополнительного кадра возврата. Побочные эффекты: меняется PC; стек не увеличивается.

Функция не содержит условных переходов.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Контракт начинается только после передачи управления на entry `0xD8C9`. Вызвавшая сторона должна обеспечить допустимость перезаписи `S0RELL`; текущая функция не проверяет активность UART/Timer 1 и не сохраняет предыдущее значение reload.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->В BIN это небольшой reload-setter, а не расчёт периода из частоты: значение `0xD0` зашито константой. Связанный переход ведёт в общий `MOD00_FNBFFA`; описание его shared-state writer не означает доказанную атомарность относительно ISR или естественную достижимость данного вызова.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Все три пробы были выполнены в Keil C509-L CLI на hash-pinned reference BIN. CPU запускался с debugger-seeded PC; начальный `DPSEL` различался. Во всех пробах PC остановился на tail jump `0xD8CF` за 4 Keil states; `IDATA[0xA8]=0xD0`, `S0RELL=0xD0`, начальный `DPSEL` сохранился. Keil states не трактуются как физическое время.

| ID | Начальный DPSEL | IDATA[0xA8] | S0RELL | Наблюдаемый PC |
|---|---:|---:|---:|---:|
| `TIMER-RELOAD-D8C9-DPSEL-00` | `0x00` | `0xD0` | `0xD0` | `0xD8CF` |
| `TIMER-RELOAD-D8C9-DPSEL-03` | `0x03` | `0xD0` | `0xD0` | `0xD8CF` |
| `TIMER-RELOAD-D8C9-DPSEL-0F` | `0x0F` | `0xD0` | `0xD0` | `0xD8CF` |

Прямой старт и debugger state writes проверяют локальный эффект, но не естественный Timer-1 call path или длительность периода.<!-- SEMANTIC:vectors:END -->

#### user_summary
Задаёт фиксированную перезагрузку Timer 1 и передаёт управление настройке очереди; сам период по времени не вычисляет.

---

---
id: SPEC-timer-002
module: timer
tier: A-core
status: locked
address_bin: 0xBFFA
address_listing: 0xBFFA
source_file: source/j7es.asm
reference_name: INIT_RSV_BUF
openj7_name: MOD00_FNBFFA
parent: null
depends_on: []
sfrs: [DPSEL, SP, DPL, DPH]
vars: [MOD00_VAR7E]
tables: []
---
### `SPEC-timer-002` — очистка счётчика очереди и выбор DPTR6

- Function ID: `MOD00_FNBFFA`
- CFG Functions: `MOD00_FNBFFA`
- Entry: `0xBFFA`
- Tier: A-core
- Status: locked
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:15165–15173`, pinned snapshot `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`
- Listing evidence: `docs/spec/_generated/asem-candidate.lst`, PC `0xBFFA`, bytes `E4 F5 7E C0 92 75 92 06 90 F7 00 D0 92 22`
- BIN evidence: `j7esa_v0.4.9.bin`, SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, `0xBFFA..0xC007 = E4 F5 7E C0 92 75 92 06 90 F7 00 D0 92 22`
- SFR/биты: `DPSEL` — read/write; `DPL/DPH` банка 6 — запись; `SP` — стековый эффект
- Переменные: `MOD00_VAR7E` (`IDATA[0x7E]`) — запись нуля
- Таблицы: —
- Вызовы: —
- CFG branch scope: `0xBFFA..0xC008` (условных ветвей нет)
- Vectors ref: `TIMER-QUEUE-INIT-BFFA-RESTORE-00`, `TIMER-QUEUE-INIT-BFFA-RESTORE-03`, `TIMER-QUEUE-INIT-BFFA-RESTORE-0F`, `TIMER-QUEUE-INIT-BFFA-DPTR6-F700`
- Vector profile: четыре debugger-entry-seeded пробы; natural vectors: 0

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->На входе выполняется очистка `IDATA[0x7E]`, затем сохраняется `DPSEL`, выбирается банк указателей 6 и в `DPTR6` записывается `0xF700`. Перед возвратом восстанавливается исходный `DPSEL`; пара `DPTR6` остаётся установленной. Один byte push/pop балансирует стек, а обычный `RET` снимает адрес возврата. `A` становится нулём. Это контракт локальных записей функции: очередность вызовов, shared-state precedence и конкурентное чтение `IDATA[0x7E]` остаются отдельным вопросом `OQ-RESET-019`, принятого в Tier B.<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Обнулить `IDATA[0x7E]`, общий счётчик-маркер `MOD00_VAR7E`. Побочные эффекты: рабочий `A` становится нулём; остальные данные не меняются.
2. Сохранить исходное значение `DPSEL` в стеке. Побочные эффекты: `SP` увеличивается на один, сохранённый байт остаётся доступен для восстановления.
3. Выбрать банк указателей данных номер 6. Побочные эффекты: последующие операции с `DPTR` адресуют выбранный банк.
4. Установить `DPTR6=0xF700`. Побочные эффекты: `DPL6=0x00`, `DPH6=0xF7`; другие банки `DPTR` не меняются.
5. Восстановить исходное значение `DPSEL` из стека. Побочные эффекты: `DPSEL` возвращается к входному значению, `SP` — к входному значению.
6. Вернуть управление вызывающему коду. Побочные эффекты: PC получает адрес возврата; два байта адреса снимаются со стека.

Функция не содержит условных переходов.<!-- SEMANTIC:algorithm:END -->

#### Условия вызова
<!-- SEMANTIC:conditions:BEGIN -->Входной стек должен содержать допустимый адрес возврата, как при обычном вызове. Код не проверяет состояние владельца очереди, наличие pending TX или другую функцию, использующую `IDATA[0x7E]`; локальная запись не задаёт межконтекстный приоритет.<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->`MOD00_FNBFFA` вызывается из нескольких контекстов, поэтому его локальный алгоритм не тождествен timer-only state machine. По принятой границе этапа 1 этот пункт фиксирует byte/DPTR/stack postconditions; lifetime и precedence для общей ячейки остаются deferred в `OQ-RESET-019`.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->Три исполнения остановлены на `0xC007` после восстановления `DPSEL`, но до `RET`: при начальном `DPSEL=0x00/0x03/0x0F` измерены соответственно те же восстановленные значения, `IDATA[0x7E]=0`, `SP=0x07`. Отдельная проба остановлена на `0xC005` после выбора банка 6 и записи DPTR: `DPSEL=0x06`, `DPL=0x00`, `DPH=0xF7`, `IDATA[0x7E]=0`, `SP=0x08`. Все 4 результата получены Keil C509-L CLI на hash-pinned reference BIN; вход PC, DPSEL и начальное RAM были debugger-seeded.

| ID | Checkpoint | Вход DPSEL | Выход DPSEL | IDATA[0x7E] | SP | DPH:DPL |
|---|---:|---:|---:|---:|---:|---:|
| `TIMER-QUEUE-INIT-BFFA-RESTORE-00` | `0xC007` | `0x00` | `0x00` | `0x00` | `0x07` | `0x00:0x00` |
| `TIMER-QUEUE-INIT-BFFA-RESTORE-03` | `0xC007` | `0x03` | `0x03` | `0x00` | `0x07` | `0x00:0x00` |
| `TIMER-QUEUE-INIT-BFFA-RESTORE-0F` | `0xC007` | `0x0F` | `0x0F` | `0x00` | `0x07` | `0x00:0x00` |
| `TIMER-QUEUE-INIT-BFFA-DPTR6-F700` | `0xC005` | `0x03` | `0x06` | `0x00` | `0x08` | `0xF7:0x00` |

Пробы подтверждают локальные снимки выбранных полей, а не естественную частоту Timer-1, физическую очередь или отсутствие inter-context race.<!-- SEMANTIC:vectors:END -->

#### user_summary
Сбрасывает общий байт состояния очереди и временно выбирает DPTR6 для буфера, сохраняя и восстанавливая `DPSEL`.
