# Ресурсы синхронизации и планировщика — MOD04

R/W обозначают операции прошивки, а не debugger-read. Владение ограничено
путями, описанными в SPEC.md; полный image-wide alias/call audit не завершён.

## SFR и биты

| Ресурс | Доступ | Владелец | Подтверждение / граница |
|---|---|---|---|
| PRSC | RW | SPEC-crank-001 | Timer 2 prescaler setup; семейный номинал Январь 7.2 `fOSC=16 MHz` подтверждён; допуск/фактическая частота экземпляра и pairing платы с BIN не измерены |
| T2CON | RW | SPEC-crank-001, 004 | Timer 2 mode/control; compare mode affects peripheral output |
| CTCON | RW | SPEC-crank-001 | Timer 2 capture/control configuration |
| TL2, TH2 | RW | SPEC-crank-001 | Timer 2 counter; rollover cadence depends on fOSC |
| CCL3, CCH3 | R/W | SPEC-crank-001, 002, 004 | CC3 capture/current base; read by ISR and compared/updated through capture hardware |
| CCEN[7:6] | RW | SPEC-crank-001, 002, 004, 005 | Channel 3 capture/compare selection; 01 is rising-edge capture per C509-L manual |
| CCEN[7:4] | RW | SPEC-crank-002, 004, 005 | Re-sync mask and compare enables; bank/map ownership matters |
| CC1EN | RW | SPEC-crank-002, 004, 005 | Compare interrupt/output enables in examined routes; channel mapping unresolved |
| CMEN | RW | SPEC-crank-004, 005 | Compare match enables in normal RMAP=0 bank; stop helper clears this bank only |
| IEN0.7 / EAL | RW | SPEC-crank-001 | Global interrupt gate used in configured dispatch test |
| IEN1.5 / EX6 | RW | SPEC-crank-001, 005 | INT6 source enable; runtime stop and re-arm operations are source-visible |
| IRCON0.IEX6 | R/W by hardware/ISR | SPEC-crank-001 | Request status observed cleared on vectoring; peripheral lifecycle not fully traced |
| SYSCON.RMAP | RW | SPEC-crank-004, 005 | Determines mapped SFR bank; dynamic stop test has not captured every bank |
| P1.3 | R | SPEC-crank-001 | C509-L multifunction capture/INT6 pin in the simulator; connector identity unqualified |
| P1.2 | R | SPEC-crank-004 | One special slot branch input; physical role unknown |
| P4 | RW | SPEC-crank-002, 004, 005 | Resync/compare latch writes observed; electrical driver effect unqualified |

## Общие переменные состояния

| ID | Адрес/объект | Доступ | Владелец | Описание |
|---|---|---|---|---|
| MOD04_VAR01 | IDATA[0x05] | RW | SPEC-crank-002 | Raw phase state; not degrees or cylinder number |
| MOD04_VAR02 | bank-3 IDATA[0x1A..0x1B] | RW | SPEC-crank-001, 002 | Previous CC3 capture |
| MOD04_VAR03 | bank-3 IDATA[0x18..0x19] | RW | SPEC-crank-002 | Current unsigned modulo-16-bit capture delta |
| MOD04_VAR04 | bank-3 IDATA[0x1C..0x1D] | RW | SPEC-crank-002 | Prior-event interval baseline |
| MOD04_VAR05 | bit address 0x31.1 | R | SPEC-crank-002 | Phase-classifier gate |
| MOD04_VAR06 | bit address 0x3B | R | SPEC-crank-002, 004 | Entry path that bypasses the initial delta/classifier prefix |
| MOD04_VAR07 | bit address 0x35 | RW | SPEC-crank-002, 004 | Raw marker consumed/set on selected synchronization routes |
| MOD04_VAR08 | bank-3 IDATA[0x1E] | RW | SPEC-crank-004 | Event slot / local counter input on examined path |
| MOD04_VAR09 | bank-3 IDATA[0x1F] | RW | SPEC-crank-004 | Dispatch state on examined path |
| MOD04_VAR10 | IDATA[0x10..0x17] | RW | SPEC-crank-003, 004 | Four published raw event pairs. Source repeats one fixed-point compare transform for all four pairs; pairs `0x12/0x13` and `0x16/0x17` also require bit `0x2A.2` clear. Consumer/output dispatch remains pair- and mode-dependent; no physical units assigned |
| MOD04_VAR11 | IDATA[0x80..0x8F] | RW | SPEC-crank-003 | Producer writes four records across all 16 bytes; the known snapshot-copy path consumes only the first eight |
| MOD04_VAR12 | IDATA[0x40] | RW | SPEC-crank-004 | Modulo-four raw counter used at slot wrap |
| MOD04_VAR13 | bit addresses 0x32, 0x33, 0x34, 0x37, 0x3A, 0x3D, 0x3E, 0x47 | R/W | SPEC-crank-002, 004 | Phase/event guard and tracking bits; individual physical meanings are not assigned |
| MOD04_VAR14 | bit addresses 0x25.2, 0x27.1, 0x27.2, 0x2A.2, 0x30, 0x58, 0x93, 0xC5 | R/W | SPEC-crank-002, 004 | Branch and event flags observed in the classifier/scheduler |
| MOD04_VAR15 | IDATA[0x59] and indirect source window | R/W | SPEC-crank-003 | Source-side publication/clear state; full pointer alias ownership remains open |
| MOD04_VAR16 | XDATA[0xF873] | RW | SPEC-crank-002, 004 | Gate/count shared with a deferred event path; all writers and natural cadence are not closed |

## Межмодульное состояние

| ID | Адрес/объект | Доступ в MOD04 | Контракт-владелец | Связь и граница |
|---|---|---|---|---|
| MOD06_VAR27 | direct byte 0x62 | R | SPEC-ign-001, 002 | Вход поправки при построении event records; writers УОЗ/ХХ перечислены в `../injection-ignition/SOURCE-CENSUS.md`; естественный порядок и физическая шкала неизвестны |

## Таблицы и константы

| ID | Адрес/объект | Тип | Владелец | Граница |
|---|---|---|---|---|
| MOD04_TBL01 | CODE[0x605D] | «Коррекция задержки УОЗ при 10240 об/мин»; 1-byte factor | SPEC-crank-003 | Source reads the factor, multiplies it by the upstream byte at direct address `0x54`, takes the high product byte and adds direct byte `0x62` to form the event parameter |
| MOD04_TBL02 | CODE[0x606F] | 1-byte threshold; observed value 0x03 | SPEC-crank-002, 004 | Applies to one gate-arm path; not a universal crank threshold |

## Ограничения

- Не объявлять bank-3, IDATA[0x10..0x17], IDATA[0x80..0x8F], compare SFRs
  или XDATA[0xF873] свободными для других функций/RAM capture.
- Debugger-seeded значения не доказывают, что штатный профиль создаёт
  соответствующее состояние.
- C509-L SFR-режимы берутся из руководства Infineon; это не подтверждает
  распиновку конкретной версии Январь 7.2.
- На текущем этапе не доказаны полный active-bank граф, все indirect aliases,
  worst-case ISR cycles/stack и безопасные электрические уровни.

Аппаратный справочник: Infineon, C509-L User's Manual, разделы 6.3.1.1,
6.3.4.1 и таблицы INT6/interrupt priority:
https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
