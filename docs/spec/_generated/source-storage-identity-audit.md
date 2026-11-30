# Объединённый индекс физических ячеек IDATA

> Статическая адресная сводка direct byte/bit, `@Ri`, reset-clear и RAM response lists; не граф времени жизни.

Reference BIN SHA-256: `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`.
Direct IDATA storage cells: 120; direct-bit bytes: 16 
(742 bit references); fixed indirect runtime sites: 119.
Startup-clear sites kept separate: 2; response lists: 
6 lists / 7 calls / 
72 target memberships across 38 addresses.
Addresses with more than one non-initialization access class: 41.

## Пересечения классов доступа

| IDATA byte | Direct byte refs | Direct bit refs / bits | Fixed `@Ri` sites | Response lists | Direct/indirect CFG roots |
|---:|---:|---|---:|---|---|
| `0x20` | 1 | 21 / .0: 5, .1: 4, .2: 2, .3: 1, .4: 4, .5: 4, .6: 1 | 0 | 0xBB7B, 0xBBAA | reset, vector:0x0003, vector:0x001B, vector:0x006B |
| `0x21` | 1 | 21 / .0: 7, .1: 1, .2: 1, .3: 1, .4: 5, .5: 3, .6: 1, .7: 2 | 0 | 0xBB7B, 0xBBAA | reset, vector:0x0003, vector:0x001B, vector:0x006B |
| `0x22` | 4 | 23 / .0: 1, .1: 1, .3: 4, .4: 4, .5: 5, .6: 8 | 0 | — | reset, vector:0x001B, vector:0x006B |
| `0x23` | 4 | 48 / .0: 5, .2: 4, .3: 5, .4: 5, .5: 12, .6: 13, .7: 4 | 0 | 0xBB1E, 0xBB7B | reset, vector:0x0003 |
| `0x24` | 4 | 47 / .0: 4, .2: 4, .3: 5, .4: 5, .5: 12, .6: 13, .7: 4 | 0 | 0xBB1E, 0xBB7B | reset, vector:0x0003 |
| `0x25` | 4 | 31 / .0: 4, .2: 3, .3: 6, .4: 3, .5: 3, .6: 9, .7: 3 | 0 | 0xBB1E, 0xBB7B | reset, vector:0x0003, vector:0x006B |
| `0x2A` | 0 | 66 / .0: 8, .1: 5, .2: 5, .3: 14, .4: 6, .5: 4, .6: 22, .7: 2 | 0 | 0xBAD0 | reset, vector:0x0003, vector:0x001B, vector:0x006B |
| `0x2B` | 0 | 87 / .0: 13, .1: 27, .2: 3, .3: 11, .4: 14, .5: 8, .6: 4, .7: 7 | 0 | 0xBB1E, 0xBB7B, 0xBBAA | reset, vector:0x0003 |
| `0x2C` | 0 | 43 / .0: 3, .1: 4, .2: 11, .3: 3, .5: 8, .6: 4, .7: 10 | 0 | 0xBB1E, 0xBB63, 0xBB7B, 0xBBAA | reset, vector:0x0003 |
| `0x2D` | 1 | 21 / .5: 8, .6: 10, .7: 3 | 0 | 0xBAD0 | reset, vector:0x0003 |
| `0x2E` | 1 | 29 / .0: 10, .1: 3, .2: 3, .3: 5, .4: 2, .5: 2, .6: 2, .7: 2 | 0 | — | reset |
| `0x38` | 6 | 0 / — | 0 | 0xBB1E, 0xBB63 | reset, vector:0x0003, vector:0x006B |
| `0x39` | 6 | 0 / — | 0 | 0xBB1E, 0xBB63 | reset, vector:0x0003, vector:0x006B |
| `0x49` | 39 | 0 / — | 0 | 0xBB1E, 0xBB63, 0xBB7B, 0xBBAA | reset, vector:0x0003 |
| `0x4C` | 3 | 0 / — | 0 | 0xBB1E | reset, vector:0x006B |
| `0x4D` | 2 | 0 / — | 0 | 0xBB1E | reset, vector:0x006B |
| `0x4E` | 46 | 0 / — | 0 | 0xBAD0 | reset, vector:0x0003 |
| `0x52` | 25 | 0 / — | 0 | 0xBB1E, 0xBB63, 0xBB7B, 0xBBAA | reset, vector:0x0003 |
| `0x53` | 22 | 0 / — | 0 | 0xBB1E, 0xBB7B, 0xBBAA | reset |
| `0x55` | 16 | 0 / — | 0 | 0xBB1E, 0xBB7B, 0xBBAA | reset, vector:0x0003 |
| `0x57` | 35 | 0 / — | 0 | 0xBAD0 | reset, vector:0x0003 |
| `0x59` | 8 | 0 / — | 0 | 0xBAD0 | reset, vector:0x0003, vector:0x006B |
| `0x5B` | 6 | 0 / — | 0 | 0xBB1E, 0xBB7B | reset |
| `0x5C` | 10 | 0 / — | 0 | 0xBAD0 | reset, vector:0x0003 |
| `0x5E` | 8 | 0 / — | 0 | 0xBAD0 | reset |
| `0x5F` | 9 | 0 / — | 0 | 0xBB1E | reset, vector:0x0003 |
| `0x61` | 8 | 0 / — | 0 | 0xBB1E, 0xBB63, 0xBB7B, 0xBBAA | reset, vector:0x0003, vector:0x006B |
| `0x62` | 24 | 0 / — | 0 | 0xBB1E, 0xBB63 | reset |
| `0x64` | 32 | 0 / — | 0 | 0xBB1E, 0xBB7B | reset, vector:0x001B |
| `0x65` | 24 | 0 / — | 0 | 0xBB1E, 0xBB7B, 0xBBAA | reset, vector:0x0003, vector:0x001B |
| `0x6B` | 17 | 0 / — | 0 | 0xBAD0 | reset |
| `0x6D` | 15 | 0 / — | 0 | 0xBAD0 | reset |
| `0x6F` | 12 | 0 / — | 0 | 0xBB1E, 0xBB7B, 0xBBAA | reset, vector:0x0003 |
| `0x73` | 2 | 0 / — | 2 | — | reset, vector:0x0023 |
| `0x74` | 4 | 0 / — | 0 | 0xBAD0, 0xBB1E, 0xBBCE | vector:0x0003, vector:0x006B |
| `0x75` | 4 | 0 / — | 0 | 0xBAD0 | vector:0x0003, vector:0x006B |
| `0x93` | 0 | 0 / — | 6 | 0xBB1E | reset |
| `0xAC` | 0 | 0 / — | 11 | 0xBB1E | reset |
| `0xAD` | 0 | 0 / — | 11 | 0xBB1E | reset |
| `0xAE` | 0 | 0 / — | 10 | 0xBB1E | reset |
| `0xAF` | 0 | 0 / — | 10 | 0xBB1E | reset |

## Пересечения классов

- `direct-bit+response-list-target`: 9 byte addresses
- `direct-byte+direct-bit`: 8 byte addresses
- `direct-byte+fixed-indirect-runtime`: 1 byte addresses
- `direct-byte+response-list-target`: 30 byte addresses
- `fixed-indirect-runtime+response-list-target`: 5 byte addresses

## Ограничения

- Совпадение storage address объединяет режимы доступа, но не доказывает общую семантику значения, lifetime, порядок или гонку.
- Прямые адреса 0x80..0xFF оставлены в SFR-пространстве; они не объединяются с верхней IDATA.
- Caller-selected response lists сведены только по BIN-проверенным целевым адресам; естественный выбор списка и факт сериализации этим не доказаны.
- Битовые ссылки группируются с содержащим их байтом, но маски/поля остаются отдельными и не считаются whole-byte доступами.
- Стартап-очистка записана отдельным классом и не считается runtime producer/consumer.
- Корневые контексты CFG — статическая достижимость, не хронология и не одновременное исполнение.
- Регистр-операнды, вычисляемые адреса вне проверенных ranges и аппаратные эффекты портов не входят в этот address census.

Полный per-address инвентарь, sites, roots и вызовы response lists находятся в JSON.
