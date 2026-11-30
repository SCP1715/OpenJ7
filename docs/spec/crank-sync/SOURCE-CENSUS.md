# Source census: MOD04 crank synchronization and event scheduling

## Pinned boundary

Static crosswalk is against `cmgt/j7esa` v0.4.9, commit
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f` (LGPL-3.0). These hashes identify
the analyzed local files; they are not proof of reference-BIN build
provenance or fitted-board behavior. The root source includes an external
`C509.MCU` definition absent from the pinned snapshot; a local substitute is
not silently treated as upstream source.

| Source file | SHA-256 | Contract use |
|---|---|---|
| `source/j7es.asm` | `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` | Timer/capture initialization, interrupt dispatch and selected event/control call paths. |
| `source/j7es_macros.asm` | `3413F14C36630CDDE268668FA4A235F1076B1D24A619714A3ED2B1076F09B0A6` | Shared low-level operations used by state and event paths. |
| `source/j7es_ram.asm` | `64E9BFA97F99B0B578BC483F6C4B620B9601DD02FF5351B45582E5F663D358AD` | Capture history, event-slot and shared-state declarations. |
| `source/j7es_data_area.asm` | `F4790E5231437668675659348FAD98321295C2097D59E9BD96AB99CA763C8640` | Source-annotated state/configuration locations referenced by the contracts. |
| `source/j7es_const.asm` | `395DB5744290416B56AA5711129EA74237E579FB0F200715E088BFD8082EB039` | Timer/configuration constants and source-side table references. |
| `source/j7es_calibr.asm` | `07C3657E65B9F213064D3A56D9698F859B04C34A0FAB84DDF953ED0C9A88B449` | Calibration declarations referenced by event preparation; physical scales remain separate. |
| `source/j7es_out_pin.asm` | `2CBD6F49E5B5592A81AA829B5AC22855B2EF1143241F1F5845392DA99ACD72AB` | Output selection/compare publication boundary; no pin or cylinder identity is inferred. |

## Contract crosswalk

| Contract | Source behavior described | Remaining implementation-relevant gap |
|---|---|---|
| `SPEC-crank-001` | Timer 2/CC3 configuration and capture/interrupt entry. | Clock is not matched to a physical board; connector and sensor identity remain open. |
| `SPEC-crank-002` | Modulo-16 capture delta, interval classification, phase-window branches and baseline updates. | Physical wheel profile, natural stop/recovery and absolute angle/TDC mapping remain open. |
| `SPEC-crank-003..004` | Event-pair creation/publication, slot matching and compare-register writes. The MOD06 producer writes all four 4-byte records; the known slot-publication path copies only the first two. `SPEC-crank-003` consumes shared direct byte `0x62` (`MOD06_VAR27`); its exact-symbol writer census is in the MOD06 source census. Source repeats one fixed-point compare calculation for pairs `0x10/0x11`, `0x12/0x13`, `0x14/0x15`, `0x16/0x17`; the latter two pair-matches require bit `0x2A.2` clear. For each, it computes `R3:R2 + floor(((2*P mod 65536)*fraction)/256) mod 65536`, where `P=R5:R4` and `R3:R2` was loaded from CC3 by the event path. Pair/mode dispatch targets compare channels 4/7 or 6/5. | Natural caller conditions, complete dynamic boundary coverage, scheduler consumers of records 3–4, active bank/channel-to-driver/cylinder mapping, writer precedence for `0x62` and real-time margins remain open. |
| `SPEC-crank-005` | Source-visible `ENG_STOP`/`code_B304` callers and side effects, including cleared versus retained compare state. | Logic is documented; reset-started stop/restart and the first natural post-rearm capture/compare remain an unrun dynamic scenario. Active RMAP/bank, electrical level, and channel-to-device mapping remain separate. |

## Direct-resource owner scope audit

`scope-audit.json` records the reproducible union of CFG read/write owners for
the crank-sync SFR/bit set listed in `resources.md`: 22 A-core direct-owner
candidates. Seven form the confirmed minimum—five crank-specific new
functions and the reset/timer-overlap interfaces `MOD00_FN0105` and
`MOD00_FNDF24`. The other 15 remain candidates because generic `IEN0`, `P1`,
and `P4` access can belong to unrelated paths. This direct-owner set is not an
exact module total: it can over-include shared-resource users and omit
transitive callers that do not access the selected registers themselves.
The exact roster remains open until those 15 candidates and call-graph edges
are semantically classified.

Eighteen reference-BIN vectors in `vectors.json` distinguish reset-started
capture, seeded ISR boundaries, synthetic transitions, slot selection and
compare writers. They are evidence only for the listed simulator snapshots;
they do not close the end-to-end crank-to-output scenario or prove a physical
wheel profile. The event-record arithmetic reads shared byte `0x62`, whose
known exact-symbol writers belong to the ignition/idle state paths rather than
to a single MOD04 producer. This is a source-level interface only: it does not
establish which writer wins in a natural cycle, when the event builder runs,
or the byte's physical angle scale. See `docs/phase1-cross-contract-matrix.md`
for joins to injection and ignition.
