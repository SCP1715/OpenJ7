# MOD10 source census (исследовательский материал)

Исходные имена и ссылки в этом файле сохранены только для аудита источника.
Нормативный текст использует MOD10 IDs, адреса и описания поведения.

| Референс | SHA-256 | Область |
|---|---|---|
| Pinned J7ESA v0.4.9 `source/j7es.asm` | `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` | knock path; global cutoff and secondary-threshold producer |
| User-selected J7ES `tools/j7es-reference/j7es.asm` | `158ADDCB5180C08C8EAC430D87B48C646C7AABBCBBFD4AB6D4BA238DBC06606C` | selected independent misfire algorithm |

Debugger-seeded event-publisher/update-routine checks are recorded separately in
`../_generated/knock-correction-reference-vectors.generated.json`; they exercise
local state transitions only, not natural reset-root reachability or physical
cylinder/output behavior.

| Source site | Raw source label / source crosswalk | Normalized contract | Source-visible finding / evidence boundary |
|---|---|---|---|
| J7ESA `j7es.asm`, calibration-selected paths summarized in `CLONE_SPEC.md` section “J7ESA knock-control source specification” | `HIP9011`, `READ_CURRENT_KNOCK_ADC`, `KNOCK_CORR_UOZ*` | SPEC-protect-001 | Selector `CODE[0x5F00].7` chooses HIP9011/ADC or external Timer-0 counter; selected acquisition feeds per-channel noise/threshold and correction state. No board fit, natural caller chain or measured ignition output is proven. |

## Indexed correction bytes `IDATA[0xAC..0xAF]`

The source/listing/BIN crosswalk maps the update-only caller to `0x3AC0` and
the other caller to `0x3ABB`; both instructions match the pinned reference
image and dispatch to byte-verified entries `0xB516` and `0xB63A`. The
four-element event-mask table at `CODE[0x5EE0..0x5EE3]` is `01 02 04 08` in
the reference BIN. Its bits select entries, not confirmed cylinder numbers.

The indirect-owner report maps the accesses at `j7es.asm:10072,10081` to the
gated mixture-target consumer, and the accesses at `:13983,:14012,:14039,
:14189,:14220,:14240,:14342` to the two correction update functions. Each
source statement has an active ASEM address whose instruction bytes match the
reference BIN; the four-byte targets are `0xAC..0xAF` and the functions are
reset-root candidates. The enclosing caller's selector, the use of
`XDATA[0xF86B+i]`, `F953/F954`, the secondary state at
`XDATA[0xF900 + XDATA[0xF932] + 12*i]`, and `XDATA[0xF955+i]` are documented in
`SPEC-protect-001`.

The error/noise fallback copies the same minimum of `CODE[0x60B4]` and the
RPM-indexed `CODE[0x71E8+RPM_RT_32]` into all four bytes. This is a source/BIN
state transition, not proof of natural invocation, physical cylinder mapping,
correction units, or downstream ignition/fuel effect. The local `EAL` window
protects event-mask consumption only; it does not make the full four-byte
publication atomic.

The event producer in EX0 reads `RAM_43`, selects `CODE[0x5EE0+i]`, and at BIN
PC `0x0AB9` executes the one-instruction byte operation `ORL IDATA[0x71],A`
(`42 71`). Each foreground consumer clears `EAL`, loads `IDATA[0x71]`, computes
`old & ~M_i`, stores the byte, then sets `EAL` (`0xB580..0xB58A` in the
extended-state path; `0xB674..0xB67E` in the correction-only path). The masks
are consumed one at a time; the critical section prevents EX0 from modifying
the byte during that read/modify/write. Repeated same-mask EX0 events before
consumption coalesce, while a new event after re-enable can leave the bit set
for a later loop. This is source/BIN ordering evidence, not a measured natural
event cadence.
| J7ESA `j7es.asm`, event/scheduler blocks around reference addresses `0x08F1..0x09FB` and knock conversion around `0xB678..0xB7xx` | knock-state and correction producers | SPEC-protect-001 | Two correction variants, per-channel state, three noise-state limit routes, scheduled-event and target-mixture consumers are crosswalked in `CLONE_SPEC.md`. Timer/angle units and physical effect remain open. |
| J7ESA `j7es.asm`, reference range `0x2101..0x2201` | initialization and candidate threshold dispatch | SPEC-cut-001, SPEC-lc-001 | `CODE[0x605C]` seeds both global threshold bytes; source gates and bounded candidate-table selection update the secondary slot. The candidate is capped by the primary threshold. |
| J7ESA `j7es.asm`, reference range `0x1347..0x14EB` | shared global cut decision | SPEC-cut-001 | Compares the operating byte with primary/secondary thresholds and reaches a shared state/duration-pair route. It is not a verified per-cylinder physical output event. |
| J7ESA `j7es.asm`, reference range `0x20BF..0x21CF`; `CLONE_SPEC.md` source-derived LC section | secondary threshold/candidate producer | SPEC-lc-001 | Source-visible candidate depends on `XDATA[0xF8AE]`, `CODE[0x6075]`, bounded index, table/page selector and unsigned minimum. State bit is shared with normal transitions; a standalone LC arming/release automaton is not established. |
| J7ESA table/profile crosswalk, `CLONE_SPEC.md` over-rev/LC contract | user-confirmed global mode; OpenJ7 scope requirement | SPEC-cut-scope-001 | Global is compatibility default. Two independent OpenJ7 scope controls and global fallback are explicit user requirements, not J7ESA-derived per-cylinder behavior. |
| J7ES `j7es.asm:8924..9068` | `code_339D..code_346F`, stable predicate/counter path | SPEC-misfire-001 | Seven low-bit eligibility predicates are assembled from RPM window, two stability values, a normalized runtime value and post-start state. `FA75` increments with saturation only when all seven predicates hold; otherwise it clears and the inhibit marker is set. Release compares count strictly greater than `CODE[0x5FDB]`. |
| J7ES `j7es.asm:9071..9126` | `code_346F..code_34B8`, sampling mask | SPEC-misfire-001 | Six independent sample predicates are packed in low six bits of `FAA0`; bit 7 is set only when all six are true. Their code-space bounds and carries are separately documented; engineering units remain unqualified. |
| J7ES `j7es.asm:9127..9159` | `CODE[0x9BC7]` normalizer and lane gate | SPEC-misfire-001 | RPM/filling lookup result is published to `F8CE`; lane gate is `FA81 AND (FA0B OR FA1F)`; subsequent source branches split by channel selector. |
| J7ES `j7es.asm:3926..4033` | four selector-to-lane handlers | SPEC-misfire-001 | Selector values 0..3 add the common increment to 16-bit lane pairs at `F8CC`, `F8CA`, `F8C8`, `F8C6` respectively, subject to matching mask bit. This descending storage order does not establish cylinder order. |
| J7ES `j7es.asm:4034..4159` | `code_159E..code_1651`, batch aggregation | SPEC-misfire-001 | Qualified lane updates advance `FA78`; wrap leads to copying/summing four lanes, saturating the 16-bit raw aggregate, clearing lanes and marking aggregate validity. Global and quarter aggregates remain separate values. |
| J7ES `j7es.asm:9173..9370` and `:15809..15835` | threshold stages, persistence and decay | SPEC-misfire-001 | Raw aggregate and per-lane sums feed separate thresholds/counters. A quarter aggregate is separately truncated; status updates and low-activity decay are separate routes. No physical lane attribution or natural cadence is measured. |
| J7ES reset/initialization block `j7es.asm:7000..7245` and reset helper `:26335..26380` | detector state setup / reset path | SPEC-misfire-001 | Detector counters, masks, event lanes and work states are initialized in source. Caller/reset guard reachability and reset-vs-retained state have not been exercised as a whole. |
| J7ESA event/status crosswalk, `CLONE_SPEC.md` `MISFIRE-REPORT-01`, `MISFIRE-EXPIRY-01`, `MISFIRE-MANAGER-01`, `MISFIRE-EVENT-STATUS-02` | generic diagnostic event list / expiry machinery | SPEC-misfire-002 | Seeded event/status/timer tests corroborate local serialization/expiry helpers only. The natural producer and any specific misfire reaction remain unknown; source mask at slots 60..63 contributes no event bits in the pinned image. |

## Допущения, которые не подтверждены

- J7ES lane, selector, compare-event index and physical cylinder are distinct
  identifiers until a verified wiring/scheduler mapping exists.
- The user's all-cylinder J7ESA fuel-cut statement does not specify the
  detector's misfire reaction.
- The per-cylinder OpenJ7 cutoff is independently designed and must not be
  attributed to J7ESA or copied from M86A.
- The M86A cluster/DSP detector is only an experimental comparison candidate;
  its thresholds and state machine are not an OpenJ7 default.
- Source-derived arithmetic examples are not simulator tests. J7ESA BIN is
  not an oracle for the different J7ES misfire detector.
