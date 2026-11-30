# MOD12 source census

Research-only traceability. This file records addresses and artifact identity
for audit; normative behavior is in `SPEC.md` and
`docs/ram-calibration-spec.md`.

## Pinned source artifacts

| Artifact | SHA-256 | Use |
|---|---|---|
| J7ESA `j7es.asm` | `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` | selector dispatch, startup, RAM lookup call-sites |
| J7ESA `j7es_ram_capture_m.asm` | `9BD40537EE9C53195E870264DF9FD6474D9187F915B5B2407CEB155F8253E6C9` | `0xF832` selector and `0xFE` page substitution macros |
| J7ESA `j7es_ram_capture_f.asm` | `F4DD6B75A2BF593EA42792D658FEAB9764EF8E0E87C799D99566290932C460A3` | selector write helper and conditional compilation |
| J7ESA `j7es_data_area.asm` | `F4790E5231437668675659348FAD98321295C2097D59E9BD96AB99CA763C8640` | tables/default extents and data descriptors |
| C509-L User's Manual PDF copy | `A2D8D51B455E0ECD17917BBE837576781B35E5913F3ADFCD5937C8BF44779E3C` | address-space size and XRAM overlap; local copy `tools/j7es-reference/info/m509.pdf` |
| OpenJ7 RAM model `calibration_ram.c` | `30BB7697DAACBE94E28D5F6F3C77E409CC803B1D63160C8293B2CEA3DB805085` | current one-bank capture/read/write semantics |
| OpenJ7 C509 adapter `calibration_ram_c509.c` | `5D440F9A19591D0CB065185F8CAC0DA36FE6878B69569CE32857C1C4E82CD156` | fixed `0xF400` pool and interrupt gate |
| OpenJ7 public RAM header | `924703FD8ACFA2248B05222B29A782EEC7A70EA0549E560F485A1CB4F536E226` | current limits, map metadata, and API bounds |

Authoritative vendor reference: [Infineon C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf),
Memory Organization, figure 3-1. It defines 3 KiB internal XRAM at
`0xF400..0xFFFF` and states that the region overlaps external data memory.
The exact board/design remains profile-dependent.

## Source-to-contract crosswalk

| Source area | Observation | Contract link | Does not prove |
|---|---|---|---|
| Four capture lookup macro forms | Compare the selector at XDATA `0xF832`; on match substitute high address byte `0xFE`; otherwise continue with CODE table | `SPEC-ram-006` | More than one active table, any map larger than 256 bytes, external wire format |
| Capture selector declarations and dispatch | 21 active selector values in the pinned include closure; one documented selector is commented out; type `0x71` dispatch passes a selector | `SPEC-ram-006`, resources registry | Natural host reachability, reset-started download, OpenJ7 IDs |
| Extended `0x7CF7` and `0x9294` paths | 32×16 and 32×32 ROM readers bypass the one-page RAM path | `SPEC-ram-002`, `SPEC-ram-006` | A legacy RAM reader for those extended sizes |
| pressure base-fill `0x99A7` and `.j7` descriptor crosswalk | 16×16 row-major RPM × pressure lookup; Q4 bilinear weights, `/256` truncation | `SPEC-ram-001`, `SPEC-ram-002` | Physical axis scales, natural RAM selector or natural consumer vector |
| idle crosswalk in `docs/ram-calibration-spec.md` | 39-byte temperature mixture curve, separate moving-idle spark curve, target/start/correction actuator curves | `SPEC-ram-001`, resources roster | A selector for curves without one; active status of unresolved `0x6F9D` candidate |
| C509-L manual, figure 3-1 | 3 KiB internal XRAM from `0xF400`, overlapping external XDATA | `SPEC-ram-002` | Which memory mode/profile a specific ECU uses or what firmware linker reserves |
| OpenJ7 current RAM core | One pool, per-map captured/generation metadata, single-bank in-place writes; startup capture-many rolls back metadata after failure if called quiescent | known prototype delta below | Required two-bank active publication or production latency |
| OpenJ7 C509 adapter | 1024 bytes at `0xF400`; clears global EAL around critical operations; initializes SYSCON | known prototype delta below | Complete memory map, target production path or safe worst-case interrupt latency |

## OpenJ7 implementation observations (non-normative)

The current C509 array reservation is `0xF400..0xF7FF` (1024 bytes). The
scaffold also has live XRAM objects at `0xF9DD..0xF9EB`, `0xF9F0..0xF9F3`, a
context beginning at `0xFB00`, and an IDATA mirror at `0xFF00..0xFF32`.
These are not a complete integrated linker map; no other range is presumed
available by subtraction.

The current core writes edits in-place while interrupts are disabled, with
single-map batches capped at 32 bytes and per-map generation. Its 2D/1D RAM
read wrappers lock only a bounded point-read operation. These are existing
prototype behaviors, not proof of two-bank atomic multi-map publication. The
target contract in `SPEC-ram-003..005` deliberately remains stronger and is a
known implementation gap for the later implementation phase.

## Evidence completion boundary

No reset-started reference-BIN RAM capture/edit/commit session was recorded in
this package. Existing C tests and the C509 smoke validate local primitives,
not the end-to-end J7ESA or OpenJ7 behavior. The vectors listed in
`vectors.json` are unrun acceptance tests. No scenario was promoted.
