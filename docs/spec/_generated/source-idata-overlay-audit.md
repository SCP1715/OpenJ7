# Сведение прямых IDATA-ячеек и косвенных переходов

> Статическое объединение address inventories; не временной граф выполнения.

Reference BIN SHA-256: `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`.
Direct lower-IDATA cells: 120; cells with indirect runtime sites: 1; cross-root R/W candidates: 1.
Upper direct cells kept separate: 0; dynamic pointer-list sites kept separate: 1.
Same-instruction direct/@Ri data transfers: 17.

| IDATA byte | Direct source symbols | Direct refs / roots | Indirect sites / roots | Cross-root R/W candidate |
|---:|---|---|---|---|
| `0x73` | `RAM_73` | 2 / vector:0x0023 | 2 / reset | yes |

## Переносы между операндами одной инструкции

| Source site | Direction | Direct byte | Indirect target | Roots |
|---|---|---:|---:|---|
| `j7es.asm:874` | `direct-to-indirect` | `0x40` (`RAM_40`) | `0x90..0x90` | vector:0x006B |
| `j7es.asm:915` | `indirect-to-direct` | `0x11` (`RAM_11`) | `0x80..0x8f` | vector:0x006B |
| `j7es.asm:930` | `indirect-to-direct` | `0x13` (`RAM_13`) | `0x80..0x8f` | vector:0x006B |
| `j7es.asm:948` | `indirect-to-direct` | `0x15` (`RAM_15`) | `0x80..0x8f` | vector:0x006B |
| `j7es.asm:963` | `indirect-to-direct` | `0x17` (`RAM_17`) | `0x80..0x8f` | vector:0x006B |
| `j7es.asm:1904` | `direct-to-indirect` | `0x0A` (`RAM_A`) | `0xa0..0xa7` | vector:0x0003 |
| `j7es.asm:1906` | `direct-to-indirect` | `0x0B` (`RAM_B`) | `0xa0..0xa7` | vector:0x0003 |
| `j7es.asm:8369` | `indirect-to-direct` | `0x14` (`RAM_14`) | `0x80..0x80` | reset |
| `j7es.asm:8371` | `indirect-to-direct` | `0x15` (`RAM_15`) | `0x81..0x81` | reset |
| `j7es.asm:8373` | `indirect-to-direct` | `0x16` (`RAM_16`) | `0x82..0x82` | reset |
| `j7es.asm:8375` | `indirect-to-direct` | `0x17` (`RAM_17`) | `0x83..0x83` | reset |
| `j7es.asm:8377` | `indirect-to-direct` | `0x10` (`RAM_10`) | `0x84..0x84` | reset |
| `j7es.asm:8379` | `indirect-to-direct` | `0x11` (`RAM_11`) | `0x85..0x85` | reset |
| `j7es.asm:8381` | `indirect-to-direct` | `0x12` (`RAM_12`) | `0x86..0x86` | reset |
| `j7es.asm:8383` | `indirect-to-direct` | `0x13` (`RAM_13`) | `0x87..0x87` | reset |
| `j7es.asm:10959` | `direct-to-indirect` | `0x03` (`RAM_3`) | `0x80..0x8f` | reset |
| `j7es.asm:10961` | `direct-to-indirect` | `0x01` (`RAM_1`) | `0x80..0x8f` | reset |

## Ограничения

- Одинаковый lower-IDATA byte address подтверждает физическую адресную идентичность, но не lifetime, хронологию, естественную достижимость или гонку.
- Прямые адреса 0x80..0xFF не объединяются с upper IDATA: direct addressing в этом диапазоне выбирает SFR.
- Сериализатор с caller-selected CODE lists сохранён отдельно; его широкий target range не трактуется как фиксированный runtime alias.
- Битовые алиасы, операнды register-mode и аппаратные SFR не объединяются этим byte-level отчётом.
- Same-instruction direct/@Ri copy edges report explicit data movement only; they do not establish value-generation continuity or lifetime.
- Root contexts — статическая достижимость CFG; reset root содержит foreground loop и не означает только startup.
- Пересечение root-contexts — кандидат на анализ, не доказательство совместного выполнения.

Детали каждой инструкции, target range, root и byte-verified PC находятся в JSON.
