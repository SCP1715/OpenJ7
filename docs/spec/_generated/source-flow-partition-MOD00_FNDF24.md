# Первый проход разбиения `MOD00_FNDF24` по source flow

> Это индекс структуры закреплённого ASM. Название участка и соседние комментарии не заменяют контракт ветви, не доказывают динамическую достижимость и не меняют статус сценариев.

Распределено 737/737 точек; ASEM/BIN byte-match: 737/737. Сопоставление покрывает каждую точку ровно один раз; полный перечень PC и CFG-дуг находится в JSON рядом.

| Source-flow region | Ветвей | Инструкций CFG: exact / bounded | PC-диапазон ветвей | Source lines |
|---|---:|---:|---|---|
| `startup-init` — Инициализация старта и retained state | 46 | 952 / 0 | `0x18E8..0x20A4` | 4548..5673 (46 unique lines) |
| `hip9011-adc-poll` — Опрос завершения ADC HIP9011 | 3 | 17 / 0 | `0x1C16..0x1C1E` | 82..87 (3 unique lines) |
| `idle-preloop` — Предцикловое управление РХХ | 1 | 20 / 0 | `0x20D5..0x20D5` | 5711..5711 (1 unique lines) |
| `rt-output` — Сигнал РТ на P5.1 | 0 | 12 / 0 | `—..—` | macro expansion |
| `hsp-setup` — Подготовка HSP | 0 | 6 / 0 | `—..—` | macro expansion |
| `cycle-entry` — Вход в цикл 20 мс | 1 | 9 / 0 | `0x212D..0x212D` | 5785..5785 (1 unique lines) |
| `launch-control` — Launch: входной gate и временная таблица отсечки | 8 | 39 / 9 | `0x2141..0x2196` | 5801..5853 (8 unique lines) |
| `ram-capture-launch_cutoff` — RAM-захват: режим LAUNCH_CUTOFF | 1 | 0 / 0 | `0x217C..0x217C` | macro expansion |
| `dad-acquisition` — Считывание ДАД и его диагностика | 5 | 21 / 0 | `0x219E..0x21C9` | 5863..5891 (5 unique lines) |
| `knock-engine-state` — Окно детонации, динамический УОЗ и состояние двигателя | 61 | 448 / 1 | `0x21EE..0x251A` | 5915..6498 (61 unique lines) |
| `ram-capture-kgbc` — RAM-захват: режим KGBC | 1 | 0 / 0 | `0x252B..0x252B` | macro expansion |
| `throttle-filling` — ПЦН и динамическая коррекция наполнения по дросселю | 3 | 38 / 0 | `0x2551..0x2580` | 6523..6552 (3 unique lines) |
| `air-charge` — Наполнение, коррекции и purge-переходы | 212 | 1595 / 36 | `0x25B9..0x31C8` | 6584..8664 (212 unique lines) |
| `ram-capture-ktwatuoz` — RAM-захват: режим KTWATUOZ | 1 | 0 / 0 | `0x2E8E..0x2E8E` | macro expansion |
| `ram-capture-ktairuoz` — RAM-захват: режим KTAIRUOZ | 1 | 0 / 0 | `0x2EB0..0x2EB0` | macro expansion |
| `ram-capture-faza` — RAM-захват: режим FAZA | 1 | 0 / 0 | `0x31D0..0x31D0` | macro expansion |
| `injection-phase-idle` — Фаза впрыска и целевые обороты ХХ | 100 | 754 / 50 | `0x31F5..0x3816` | 8683..9693 (100 unique lines) |
| `ram-capture-uoz_xx` — RAM-захват: режим UOZ_XX | 2 | 0 / 0 | `0x337B..0x35C4` | macro expansion |
| `ram-capture-rpm_xx` — RAM-захват: режим RPM_XX | 2 | 0 / 0 | `0x3397..0x3525` | macro expansion |
| `decel-cut-purge` — Торможение топливом и адсорбер | 114 | 669 / 9 | `0x3827..0x3D41` | 9708..10615 (114 unique lines) |
| `ram-capture-tinj` — RAM-захват: режим TINJ | 1 | 0 / 0 | `0x3BDE..0x3BDE` | macro expansion |
| `fuel-ignition-events` — Фаза впрыска и события зажигания | 34 | 246 / 0 | `0x3D5E..0x3F18` | 10640..10964 (34 unique lines) |
| `accessory-outputs` — Кондиционер, вентиляторы и вспомогательные выходы | 64 | 358 / 0 | `0x3F27..0x41C4` | 10981..11471 (64 unique lines) |
| `speed-fuel-lambda` — Расход, скорость и обучение по ДК | 30 | 269 / 0 | `0x4209..0x43BE` | 11518..11837 (30 unique lines) |
| `diagnostic-protocol-stop` — Диагностика, ошибки, протокол и reset | 35 | 344 / 0 | `0x43C3..0x4657` | 11845..12319 (35 unique lines) |
| `reset-memory-device` — Reset: OLT, XDATA и Dallas ID | 10 | 69 / 0 | `0xDF35..0xDFB7` | 19939..20014 (10 unique lines) |

По контексту исходников: 714 branch sites распределены между 16 участками `j7es.asm:4544..12330`; 5866 инструкции CFG имеют уникальную привязку к строкам ASM, ещё 105 ограниченно привязаны к общей области по ближайшим уникальным соседям в пределах 0x100 байт. Не назначены 84 инструкции, включая 11 с неоднозначным совпадением. 10 ветвей — проверки режима RAM-захвата; 3 — опрос ADC HIP9011; 10 — reset/OLT/Dallas ID. `pcs` содержит только branch PCs; `instruction_pcs` — объединение точных и ограниченно выведенных адресов, а `exact_instruction_pcs` и `inferred_instruction_pcs` сохраняют происхождение отдельно. Поле `source_lines` — номера строк ASM, а не индексы строк ASEM-листинга.

Идентификаторы входов: `source_sha256=C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`; `reference_bin_sha256=64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; `crosswalk_sha256=c441625f612879123434c9bc842b023bf9bdc1c309dd0b863f2cc2190b95fba3`.

Нулевая или малочисленная строка не означает отсутствие работы соответствующей подсистемы: учитываются только branch PC, входящие в эту CFG-функцию. PC-диапазон — min/max, а не непрерывный адресный scope.
