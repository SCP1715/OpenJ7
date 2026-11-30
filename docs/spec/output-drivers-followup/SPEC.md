# Output drivers — дополнение

---
id: SPEC-output-followup-001
module: output-drivers-followup
tier: A-core
status: locked
address_bin: 0x49D1
address_listing: 0x49D1
source_file: j7es_etm.asm
reference_name: CALC_ETM_OPEN_RATIO
openj7_name: MOD00_FN49D1
parent: null
depends_on: []
sfrs: []
vars: ["direct-data-0x65", "direct-data-0x66"]
tables: []
---

### `SPEC-output-followup-001` — короткий расчётный переход 0x49D1

- Function ID: `MOD00_FN49D1`
- Entry: `0x49D1`
- Tier: A-core
- Complexity: medium
- Status: locked
- CFG branch scope: `0x49D1..0x49DC`
- Входы/выходы машинного профиля: чтение: direct-data-0x65; запись: direct-data-0x66; вызовы: 0xB06C.

#### Контракт
<!-- SEMANTIC:contract:BEGIN -->
При входе в `0x49D1` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: чтение: direct-data-0x65; запись: direct-data-0x66; вызовы: 0xB06C. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.
<!-- SEMANTIC:contract:END -->

#### Алгоритм
<!-- SEMANTIC:algorithm:BEGIN -->
1. Взять упакованную координату из RAM[0x65] и базу двумерной карты CODE[0xA338]. Выполнить lookup через функцию GET_2D_MAP_VALUE_I44. Побочные эффекты: карта только читается; вычисленное значение возвращается в рабочем аккумуляторе.
2. Сохранить результат lookup в RAM[0x66] и вернуть управление. Побочные эффекты: изменяется только RAM[0x66].
<!-- SEMANTIC:algorithm:END -->

#### Условия и границы подтверждения
<!-- SEMANTIC:conditions:BEGIN -->
Машинная цепочка source→ASEM listing→reference BIN byte-exact: 5/5 инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.
<!-- SEMANTIC:conditions:END -->

#### Примечания
<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->

#### Векторы
<!-- SEMANTIC:vectors:BEGIN -->
3 measured reference-BIN vector(s) связаны с этим item; примеры: `OUTFOLLOW-MOD00_FN49D1-ENTRY-01`, `OUTFOLLOW-MOD00_FN49D1-ENTRY-02`, `OUTFOLLOW-MOD00_FN49D1-ENTRY-03`.
<!-- SEMANTIC:vectors:END -->

#### user_summary
Короткий расчётный переход 0x49d1 по зафиксированному address/control-flow профилю.

- Vectors ref: `OUTFOLLOW-MOD00_FN49D1-ENTRY-01`, `OUTFOLLOW-MOD00_FN49D1-ENTRY-02`, `OUTFOLLOW-MOD00_FN49D1-ENTRY-03`
- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:4-9`.
- Listing evidence: pinned ASEM listing, lines `17196-17201`, PC `0x49D1`; byte-exact chain.
- BIN evidence: SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `source-linkage-batch.json` confirms `5/5` instruction-byte matches.

## Итог follow-up roster

`MOD00_FN49DC` закрыт каноническим item `SPEC-ff-49DC` в
`docs/spec/output-drivers/SPEC.md`; второй item здесь намеренно не создаётся.
Pinned CFG/ASEM показывает 9 условных branch-инструкций; прежние 25 были
ambiguous source matches в crosswalk. Все 9 taken и 9 fallthrough исходов
совпали (`18/18`). Follow-up roster: `2/2`
closed, `0` pending, `0` draft. Векторы seeded и подтверждают локальные CFG
переходы, не естественную достижимость или внешний драйверный протокол.
