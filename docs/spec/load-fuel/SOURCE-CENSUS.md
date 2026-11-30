# Source census: MOD05 filling and fuel request

## Pinned boundary

Static crosswalk is against `cmgt/j7esa` v0.4.9, commit
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f` (LGPL-3.0). The listed hashes pin
the analyzed files, not the firmware build that emitted the reference BIN.
The root assembly also includes an external `C509.MCU` file absent from the
pinned snapshot; a local substitute used by a reproduction build is distinct.

| Source file | SHA-256 | Contract use |
|---|---|---|
| `source/j7es.asm` | `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` | Call paths and configuration gates selecting filling/correction routes. |
| `source/j7es_map_f.asm` | `BBE7F436F7B7BC46393A2EEC77C5DC0AAB33B19D589B5A6DDA059754E83854B6` | Map coordinate and interpolation routines used by load/fuel calculations. |
| `source/j7es_table_gbc.asm` | `C67E63A7FF51DBFB1EB6A78AA83EF04E35D4A46C02571FFA079635DC87626579` | Filling-map reads, correction surfaces and intermediate-pair arithmetic. |
| `source/j7es_dad.asm` | `589BC2FC347901766188AC06C97506389848637289FFA7055EC26CA995ED91C3` | Pressure/load acquisition, conversion and state passed to pressure-indexed calculations. |
| `source/j7es_calibr.asm` | `07C3657E65B9F213064D3A56D9698F859B04C34A0FAB84DDF953ED0C9A88B449` | Map and correction calibration declarations; descriptor-to-BIN and engineering units remain separate questions. |
| `source/j7es_const.asm` | `395DB5744290416B56AA5711129EA74237E579FB0F200715E088BFD8082EB039` | Fixed constants and source table declarations consumed by calculation paths. |
| `source/j7es_macros.asm` | `3413F14C36630CDDE268668FA4A235F1076B1D24A619714A3ED2B1076F09B0A6` | Shared interpolation/arithmetic expansions used by callers. |
| `source/j7es_ram_capture_m.asm` | `9BD40537EE9C53195E870264DF9FD6474D9187F915B5B2407CEB155F8253E6C9` | RAM/code lookup substitution families; one-page selector and skipped large-map readers are recorded separately. |
| `source/j7es_ram_capture_f.asm` | `F4DD6B75A2BF593EA42792D658FEAB9764EF8E0E87C799D99566290932C460A3` | Conditional capture-service inclusion and profile-specific lookup path. |

The source pass for `SPEC-load-002` traced the transient throttle branches in
`source/j7es.asm:3043..3332` and the shared arithmetic helpers
`MUL_R0R1_B` / `DIV_R0R1_2` / `DIV_R0R1_4` at `:12533..12549` and
`:12686..12731`. The throttle delta selects direction/dead-zone handling, but
`XDATA[0xF8AB]` stores the previous low byte of the base-fill result; the
positive/negative candidate is a difference between current and saved base
results, not a second throttle delta. The shared gate is set at
`source/j7es.asm:5492` when `CODE[0x60E0] < RPM_1`; the configured threshold is
the `.j7` item “Обороты отключения контроля детонации”. `0x6054` and `0x5F74`
both have the exact `.j7` label “Зона нечувствительности по дросселю”, while
`0x5F75` has only a source-comment label and remains unresolved in the `.j7`
crosswalk. `CODE[0x8393]` is selected by coolant index and capture mode 6; the
exact `.j7` name is “Экстраполирующий коэффициент пересчета GBC для
обогащения”, and its descriptor has 39 points over a coolant-temperature
axis from −40 to 150 °C.

The separate acceleration consumer is traced in `source/j7es.asm:4285..4360`
and `source/j7es_funcs.asm:FLAGS_INIT`. `CODE[0x6052].6` is the exact UI label
“Асинхронное обогащение при ускорении”; it gates consumption of the two
16-bit states `XDATA[0xF97B..0xF97C]` and `XDATA[0xF981..0xF982]`. The local
integer transform up to `XDATA[0xF993..0xF994]` is now recorded in
`SPEC-reset-061`; its static multiplier uses the macro
`source/j7es_macros.asm:38..53`. This proves a local numerical route, not the
physical units of the states or final event timing. The consumer at source
labels `code_22EF..code_234A` lies outside the focused measured-vector slice
`0x1696..0x18D2`; the existing 46 records do not provide branch coverage for
that consumer.

The source-level request and configuration route is now cross-linked as well.
`FLAGS_INIT` copies `CODE[0x5F02].0` into the runtime `Options.0` gate
(`j7es_funcs.asm:69–99`); its exact `.j7` label is “Работать без ДМРВ (ДАД или
по дросселю)”. The crank/event path sets the one-shot fuel-request latch at
`j7es.asm:797–809`; `code_1651` consumes and clears that latch before entering
the calculation route (`:2222–2225`). With the no-MAF option clear, control
continues through the MAF route. With it set, the source tests the two throttle
validity states, may refresh the normalized throttle value through
`code_E8CF`, then selects the pressure/table helper sequence from
`CODE[0x5F02].1/.2` (`:2228–2253`). The latter selector labels are respectively
“Рассчитывать наполнение по таблице БЦН (дроссельный режим)” and
“Барометрическая коррекция дроссельного режима”; the documented call sequence
is kept distinct from an interpretation that these flags always replace one
surface with another.

The transient consumer input is also sourced from a concrete caller. In the
same `IE0_0` event path, `code_1BDF` selects the throttle base surface
`CODE[0x75EF]` or pressure base surface `CODE[0x99A7]` according to
`CODE[0x5F02].5` (“Таблица БЦН по давлению”; `j7es.asm:3043–3068`). It compares
the selected base byte with the prior base value, applies the direction- and
dead-zone-specific state updates, and reaches `code_1D96`; only when
`Options.0` is set does that path call `CALC_DAD_ADD_FIELD` before publishing
the additive transient sum (`:3336–3395`). The later fuel-request stage adds
the retained opening-throttle and pressure pairs, subtracts the closing-throttle
pair, and floors an underflowed result at zero (`:3863–3893`). Thus the
configuration-selected digital caller route and data dependencies are source
specified; physical sensor transfer functions and event timing are outside
this source contract.

The shared opening-enrichment word also has a foreground transition writer.
`RESET_0:code_4A7B` stores `XDATA[0xF97B]` and then `[0xF97C]`
(`source/j7es.asm:9394..9433`). EX0 is enabled at `:5657` and global interrupts
are enabled before the periodic mainline loop at `:5771..5772`. A later
foreground block clears `EAL` at `:8023`, but restores it at `:8519` before
the control-flow region containing `code_4A7B`; no new disable occurs before
the two-byte store. The EX0 state-update path later reads the retained pair
low then high before calculating and storing its next value (`:3182..3197`).
Thus an EX0 entry between the foreground stores can make this prior-state read
combine bytes from different publications. Conversely, the foreground
`code_2DAB` reader at `:5962..5975` reads the throttle and pressure words
without a shared snapshot while EX0 can update them. This is a source-proven
bytewise interleaving window, not evidence that a particular natural event
hit the window. `CLR_VARS_IDLE_to_OPER` also clears only the low byte of the
throttle word (`j7es.asm:14908..14920`); the high byte remains whatever it
was. The contract therefore must not promise atomic 16-bit publication or a
zero word after that partial clear.

For `SPEC-mixture-001`, the source block at `source/j7es.asm:10100..10131`
establishes a knock-addend subtraction with a zero floor; on underflow it skips
the following catalyst-temperature test. Otherwise it stores the intermediate
byte, checks the catalyst threshold, and conditionally subtracts the second
byte correction with its own zero floor. The separate ADC calibration path at
`:7356..7367` writes `XDATA[0xFF3F]`, whereas catalyst logic reads
`XDATA[0xF895]`; a unique producer join is not established by direct-address
cross-reference.

## Contract crosswalk

| Contract | Source behavior described | Remaining implementation-relevant gap |
|---|---|---|
| `SPEC-load-001..002` | Base throttle/pressure surface choice and helper-call selection are source-linked at `source/j7es.asm:2228–2253` and `:3043–3068`; `.j7` selector gates and the one-shot event caller are listed above. | The pinned image has `CODE[0x5F02]=0`, so its default path does not exercise the no-MAF branch. Physical axis scales and any table-name ambiguity not resolved by the `.j7` crosswalk remain separate from the source-defined branch logic. |
| `SPEC-load-003` | Separate coefficient-correction surfaces, intermediate pairs and correction order. | Full producer/consumer ownership and image-specific profile/gate selection remain open. |
| `SPEC-load-004` | Packed-coordinate quantization, lower bound, multiplier and truncation/cap behavior. | Physical units and end-to-end fuel-duration consumer are not inferred from the quantized byte alone. |
| `SPEC-load-005` | Temperature-derived state and table path used by filling. | Physical signal identity, startup/runtime producer precedence and downstream units remain open. |
| `SPEC-load-015` | Pressure-delta thresholds, retained correction arithmetic, table-factor selection, and pressure-pair publication at `source/j7es_dad.asm:561–725`; called from the event path when `Options.0` (`CODE[0x5F02].0`) is set at `source/j7es.asm:3336–3339`. | Seven seeded state probes and ten measured CFG edge outcomes match the reference BIN. The pinned image has this gate clear; the `0xA560..0xA57F` RPM-factor span is confirmed by `.j7` as «Коэффициент топлива по оборотам» (`MOD05_TBL12`, `name-crosswalk.md`). Its lookup role is source-proven; physical breakpoint values and natural profile activation are separate from this call proof. |
| `SPEC-load-016` | Route-bit selection, ADC pressure conversion, signed Q8 filter, pressure quantization, and packed pressure/RPM coordinate at `source/j7es_dad.asm:13–210`; source caller gates and helper order at `source/j7es.asm:2228–2253`. | Six direct seeded outcomes and 16 conditional successor edges match; all `168/168` instruction bytes are source/listing/BIN exact. The pinned image has the no-MAF gate clear. Physical input scaling, `D[0x52]`/surface index bounds and table-axis profile remain outside the verified source data. |
| `SPEC-load-017` | Temperature coefficient selection, pressure-volume scaling, throttle/pressure surfaces, additive and coolant corrections, retained filtering and RPM-dependent output at `source/j7es_dad.asm:229–558`. | Six seeded direct outcomes and `20/20` conditional edges match; all `272/272` instruction bytes match the pinned listing/reference BIN. Natural config selection, captured-map full-output behavior, zero-denominator behavior, producer bounds and physical units remain open. `code_AED3` at `0x8C27` prepares the index/fraction and falls through to the table reader, which consumes the 39-byte charge-temperature curve. |

The vectors in `vectors.json` are reference-BIN traces or local table
overrides, not OpenJ7 passes. `SPEC-load-016` adds six seeded state probes and
16 branch edges; `SPEC-load-015` adds seven seeded state probes and ten branch
edges. The call gates and alternate helper routes are source-defined, while
the pinned image's `CODE[0x5F02]=0` does not naturally enter the no-MAF route.
This distinguishes a known profile predicate from measured runtime frequency.
Pressure-map profile binding and the final injection-duration/driver join
remain outside this module's proof. For the higher-level join, see
`docs/phase1-cross-contract-matrix.md` and MOD06 injection/ignition contracts.

`SPEC-load-017` resolves the local CFG arithmetic without assigning physical
units to calibration bytes. The reference image has `CODE[0x5F02]=0`; the
alternate coefficient/map branches were exercised as instruction-edge probes,
not as full-output tests for each alternate option profile. Captured modes 4 and
`0x13` still require end-to-end XDATA map fixtures and capacity/bounds evidence.
