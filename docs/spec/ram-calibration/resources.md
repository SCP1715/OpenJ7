# Ресурсы MOD12: RAM-калибровки и A2L

В этом реестре сохранены нейтральные resource IDs. Они не являются адресными
именами или runtime ID. CODE-адреса показывают происхождение candidate map и
не разрешают использовать их без BIN/profile binding.

## Данные и карты

| Ресурс | Диапазон/форма | Байты | Ограничение |
|---|---|---:|---|
| `MOD12_TBL01` | CODE `0x75EF..0x76EE`, 16×16×1 | 256 | Базовое наполнение по throttle-derived coordinate |
| `MOD12_TBL02` | CODE `0x99A7..0x9AA6`, 16×16×1 | 256 | Базовое наполнение по pressure; нет legacy capture selector |
| `MOD12_TBL03` | CODE `0x7CF7`, 16×16×1; расширенная геометрия 32×16 | 256/512 | Correction surface; при legacy lookup захват ограничен 16×16 |
| `MOD12_TBL04` | CODE `0x9294`, 16×16×1; расширенная геометрия 32×32 | 256/1024 | Correction surface; 32×32 legacy RAM reader не подтверждён |
| `MOD12_TBL05` | CODE `0x6DC8`, 16×16×1 candidate | 256 | Spark by throttle; descriptor/physical axes сверить |
| `MOD12_TBL06` | CODE `0x6AC8`, 16×16×1 candidate | 256 | Spark by pressure; descriptor/physical axes сверить |
| `MOD12_TBL07` | CODE `0x6953`, 16×16×1 candidate | 256 | Mixture target by throttle |
| `MOD12_TBL08` | CODE `0x83BA`, 16×16×1 candidate | 256 | Mixture target by pressure |
| `MOD12_TBL09` | CODE `0x6F7D`, 16×16×1 candidate | 256 | Base idle spark; distinct from extra curves |
| `MOD12_TBL10` | CODE `0x9E5C`, 16×16×1 candidate | 256 | Desired idle actuator position |
| `MOD12_TBL11` | CODE `0x87E4..0x880A`, 39×1×1 | 39 | Idle mixture vs temperature; no active legacy selector |
| `MOD12_TBL12` | CODE `0x780F..0x782E`, 32×1×1 | 32 | Moving-idle spark candidate; no active legacy selector |
| `MOD12_TBL13` | CODE `0xA2D8..0xA2F7`, 32×1×1 | 32 | Forward idle actuator characteristic |
| `MOD12_TBL14` | CODE `0x700B..0x710A`, 16×16×1 | 256 | Exact `.j7` name: «Жесткость регулятора частоты вращения»; axes are RPM and cyclic filling (mg/cycle), cells are correction coefficients. The idle controller reads one byte by the precomputed `RPM_GBC_3D_RT` index; the physical breakpoint arrays are referenced by separate `.j7` axis records. |
| `MOD12_TBL15` | CODE `0x6AA1`, 39×1 candidate | 39 | Start-position idle actuator curve |
| `MOD12_TBL16` | CODE `0x75A2..0x75C8`, 39×1×1 | 39 | Exact `.j7` name: «Коррекция по температуре ОЖ»; axis −40…150 °C, cell unit «Поправка, шагов». Active idle-position path indexes by `TWAT_RT`, adds the byte to the desired-position map and caps it at `CODE[0x6082]`. The assembly data comment says air flow (kg/h), but `.j7` metadata and the active consumer support the step correction; treat the assembly comment as stale. |
| `MOD12_TBL17` | CODE `0x6F9D..0x6FC3`, 39×1×1 | 39 | Exact `.j7` name: «Коррекция УОЗ на ХХ»; axis −40…150 °C, cell unit crank degrees. Active `GET_UOZ_XX` macro reads it by `TWAT_RT` at two call sites and subtracts the byte from the idle spark curve at `0x6F7D`. |
| `MOD12_TBL18` | CODE `0x6EC8..0x6EEE`, 39×1×1 | 39 | Exact `.j7` name: «Коррекция УОЗ по температуре ОЖ»; axis −40…150 °C, cell unit crank degrees. Active direct lookup by `TWAT_RT`; when the air-temperature correction gate is set, its byte is added modulo 256 to the lookup from `0x84BA`. |
| `MOD12_TBL19` | CODE `0x84BA..0x84E0`, 39×1×1 | 39 | Exact `.j7` name: «Коррекция УОЗ по температуре воздуха»; axis −40…150 °C, cell unit crank degrees. Active direct lookup by the saved coordinate at `XDATA[0xF931]`; conditionally summed with the coolant correction. |
| `MOD12_TBL20` | CODE `0x8E2A..0x8F29`, 16×16×1 | 256 | Exact `.j7` name: «Начальная коррекция времени впрыска ХХ»; axes RPM × cyclic filling (mg/cycle), cells correction coefficient. `GET_3D_VALUE` bilinearly interpolates the byte surface; result is clamped to `0x0F..0xF0` (default is `0x80`) and consumed as a Q8 multiplier: `floor(P*(cell+128)/256)`, saturating on the positive-add path at `0xFFFF`. `.j7` links the physical axes to separate calibration records. |

Candidate identities above are cross-linked to MOD05, MOD08, MOD09 and the
legacy capture inventory in `docs/ram-calibration-spec.md`. The `TBD` entries
are deliberately not capture-enabled. The full user-required map set also
includes BЦН/ПЦН, UOZ, AFR and idle settings; these may share shapes but
must not share IDs or conversions unless their descriptors prove they are the
same object.

## Target address reservations in the current scaffold

| Resource | Address/range | Current source evidence | Status |
|---|---|---|---|
| `MOD12_VAR01` | C509-L internal XRAM `0xF400..0xFFFF` | Vendor memory map | Capacity 3072 bytes, overlaps external XDATA |
| `MOD12_VAR02` | `0xF400..0xF7FF` | C509 pool adapter | 1024-byte single-bank reservation |
| `MOD12_VAR03` | `0xF9DD..0xF9EB` | CC1 capture adapter | Fixed live object area in current scaffold |
| `MOD12_VAR04` | `0xF9F0..0xF9F3` | vector adapter state | Fixed live object area in current scaffold |
| `MOD12_VAR05` | starts `0xFB00` | C509 event runtime context | Extent must come from target layout |
| `MOD12_VAR06` | `0xFF00..0xFF32` | IDATA mirror | Fixed live object area in current scaffold |

These rows are not the complete linker map and do not imply the remaining
address ranges are free. The C509 profile is default; an extra-RAM profile is
only legal under a separately selected, board/revision-backed compile-time
profile.

## Neutral interface/state IDs

| ID range | Meaning |
|---|---|
| `MOD12_FN01..03` | descriptor validation, aggregate planner, source capture |
| `MOD12_FN04..05` | stable snapshot read and candidate-bank transaction |
| `MOD12_FN06..07` | publication/rollback and A2L binding validation |
| `MOD12_VAR07..12` | map ID, geometry, cell representation, profile identity, BIN digest, descriptor revision |
| `MOD12_VAR13..18` | bank selector, active generation, staging transaction, CRC, state/validity, memory profile |
| `MOD12_VAR19..25` | source range, cell offset, axis metadata, pool allocation, reader snapshot, transaction result, error class |

<!-- BEGIN AUTO-RESOURCE-INVENTORY -->

<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->

## Автоматическая инвентаризация ресурсов

| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |
|---|---|---|---|---|---|
| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |

Нераспределённых CFG-функций: **148**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.

<!-- END AUTO-RESOURCE-INVENTORY -->
