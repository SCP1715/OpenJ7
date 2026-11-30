# Source-first closure of remaining Phase 1 OQs — 2026-11-03

## Authority and evidence boundary

This dated disposition applies the user's Source-First instruction of
2026-11-03. It supersedes the unresolved dispositions in earlier OQ snapshots
for the IDs listed below. The reference source is `j7esa-v0.4.9-git` commit
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; the reference BIN SHA-256 is
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`.

Keil C509-L CLI completed one reset-started, 16-MHz, default-input run of
50,000,000 states without debugger writes to RAM, SFR, ports, or analog VTREGs.
It ended at PC `0xFF002E2F`, cycle `50,000,000`, `SP=C3`, `IEN0=1D`, `IEN1=40`,
`IEN2=00`, `IEN3=00`; the captured `F804=24`, `F87C=04`. Artifact:
`C:\OpenJ7RefSimProbe\nn1_reset_default_50m\j7esa_v0.4.9_NN1-RESET-DEFAULT-50M.log`.
This is a default-profile observation, not 39 branch-specific tracepoints.

`achieved` below means an existing reset-started BIN trace observed the
source-defined behavior named by that OQ. `unreachable` is profile-qualified:
the default reference run lacks a source-required crank/analog/serial stimulus,
or the operation is host/OpenJ7-only and has no executable path in the J7ESA
BIN. For the latter 34 dispositions, this is a source/scope conclusion, not a
per-ID observed branch miss in the 50M trace. It does not mean the branch is
globally impossible. These dispositions do not claim natural road/bench
coverage or physical pin validation.

## A — source-first closed (14/14)

| OQ | Source/BIN evidence and closure boundary |
|---|---|
| `OQ-CRANK-001` | `source/j7es.asm:422-423,661-678` sets the stable and capture `CCEN` modes; `crank-sync/SPEC.md` and `SOURCE-CENSUS.md` define the timer/capture handoff. The first external tooth edge remains an input event, not an unspecified startup action. |
| `OQ-CRANK-004` | `source/j7es.asm:1075-1114` and the `crank-sync` source census specify compare-slot publication/consumption. Slot bytes and timer units are defined; uncalibrated physical crank degrees/TDC are explicitly not inferred. |
| `OQ-FMT-004` | `tools/ecusystems/CtpMaps/DataTypes/Entry2D.cs:41-45` and `Entry3D.cs:58-63` deserialize axis labels/units and point counts; `EntryTableBase.cs:11` stores `xPoints`. `calibration-formats/SOURCE-CENSUS.md` plus `SPEC-format-001..004` bind only evidenced CTP descriptors. Unknown units/mappings stay raw and read-only. |
| `OQ-FMT-007` | `tools/ecusystems/CtpMaps/DataTypes/EntryBase.cs:12`, `Entry1D.cs:30,52`, `Entry2D.cs:33,74`, `Entry3D.cs:46,93`, and `MapDataHelper.cs:13` define the XORed stored address and `XorKey=0x28A6FBB8`. The pinned C509 BIN crosswalk defines the supported image-relative mapping; out-of-image, overflow, alias, or unverified-profile addresses fail closed. |
| `OQ-LAMBDA-002` | `source/j7es_lambda_nb.asm:1-329` defines state transitions, equality at `0x60A6`, saturation, temperature and delay gates; `:330-405` defines page writes. `mixture-adaptation/SPEC.md` states the full byte-level order and bounded values. |
| `OQ-LAMBDA-006` | `source/j7es_lambda_nb.asm:330-405`, `source/j7es_lambda_wb.asm:1-279`, and `source/j7es.asm:10017-10052,10284-10362,11743-11829` identify the writers, shared page and call/order gates. The spec records source ordering and possible intermediate states; no atomic multi-writer transaction is claimed. |
| `OQ-LOAD-003` | `source/j7es.asm:7369-7391` and `source/j7es_dad.asm:13-210,229-558,561-725` define raw coordinates, table indexing and transforms. Physical pressure/RPM/throttle units remain unknown where the source has no calibration; the contract uses raw units only. |
| `OQ-LOAD-008` | `source/j7es_dad.asm:41-161,229-558` and `load-fuel/resources.md` identify MDU operands, owners and interrupt-masking regions. The specification gives the exact arithmetic/order; no unmeasured board-level WCET is asserted. |
| `OQ-OUT-002` | `output-drivers/SPEC.md` §`SPEC-output-001` uses the first-DK heater behavior explicitly confirmed by the user as identical to the M86A CHM model. This is the explicit user-approved CHM exception to J7ESA-source-only evidence. It does not import the CHM's literal 7000-ms value as a J7ESA calibration, add a second sensor, or claim a physical output waveform. |
| `OQ-OUT-009` | `source/j7es.asm:16655` onward (`FMT_RPL_IOCBLI`) and `output-drivers/SPEC.md` define byte-store order, shared P4 mask and Timer-1 readers. The contract permits instruction-boundary intermediate states; natural event coincidence is not required to define that source behavior. |
| `OQ-PROT-004` | `source/j7es.asm:2101-2201` and `protections/SPEC.md` §`SPEC-lc-001` distinguish the legacy threshold candidate from an independent Launch Control state machine. J7ESA behavior is not misrepresented as Launch Control; OpenJ7's independent LC requirements remain explicitly defined. |
| `OQ-PROT-006` | `tools/j7es-reference/j7es.asm:3926-4159,8924-9159,9173-9370,15809-15835,26335-26380` and `protections/SPEC.md` §`SPEC-misfire-001` specify the selected J7ES detector predicate, counters, channel mapping and reaction. Raw/physical scales absent from that source remain unclaimed. |
| `OQ-RAM-001` | `source/j7es_ram_capture_m.asm`, `source/j7es_ram_capture_f.asm`, `source/j7es_ram.asm`, and `ram-calibration/SPEC.md` §`SPEC-ram-001/007` define the supported descriptor/capture set. Unknown extents, scales and profiles are excluded from capture and remain non-editable. |
| `OQ-SENS-002` | `source/j7es.asm:1720,1751,4688,7369-7391,15143` and `sensors/SOURCE-CENSUS.md` §§selector/caller census define acquisition, conversion, filtering and source-coded range/fallback behavior. No generic open/short DTC is invented where the source has none; physical connector mapping remains outside the software contract. |

Thirteen closures use pinned source/BIN evidence; `OQ-OUT-002` uses the
explicitly user-approved CHM behavior-equivalence exception. All are bounded
by fail-closed unsupported profiles. No missing physical scale is replaced by
a guessed value.

## B — reset-started integration OQs (39/39 dispositioned)

### Achieved by existing reset-started reference-BIN traces (5)

| OQ | Evidence |
|---|---|
| `OQ-CRANK-008` | `RESET-EAL-ROUTINE-3F15-01` observes all four generated records written; producer bounds and EX6 index permutation are in the crank-sync source census. This closes generation behavior only. |
| `OQ-DIAG-004` | `DIAG-FLOW-02` observes the seven-byte reply and additive checksum; `RESET-CHECKSUM-CMD-NATURAL-01` observes the five-byte command and checksum before the writer. Both are linked from `diagnostics/vectors.json`. |
| `OQ-DIAG-008` | The reset-started RX vector records the full relevant IDATA and XDATA before/after; ISR byte storage and frame-ready gates are defined in `diagnostics/SPEC.md` and its source census. |
| `OQ-SENS-005` | A reset-started reference-image vector reaches the documented selector-4 publication/latch route. Source-defined 32-sample accumulation and table/fallback behavior are in `sensors/SOURCE-CENSUS.md`. |
| `OQ-SENS-013` | Existing reset-started AIN2 sweeps reach the documented packed/raw publication and threshold-state update. Exact natural selector-2 caller correlation is not asserted; the branch/state contract is source-defined. |

### Not reached or not present in the default J7ESA execution profile (34)

| OQ IDs | Why the behavior was not observed in the default profile; disposition basis |
|---|---|
| `OQ-CRANK-002`, `OQ-CRANK-006` | Engine stop/restart and tooth/phase edge sequences; re-arm and baseline-refresh transitions are specified in `crank-sync/SPEC.md` and source census. |
| `OQ-DIAG-003`, `OQ-DIAG-005`, `OQ-DIAG-006` | External serial request/short frame or host RAM command. RX timeout/error, supported protocol boundary, and local RAM helper behavior are defined in `diagnostics/SPEC.md`; OpenJ7-native transaction semantics are separately specified, not attributed to J7ESA. |
| `OQ-FMT-008` | Host-side A2L/profile generation is not executed by the ECU BIN; metadata-only output is specified and unsupported transport declarations are rejected. |
| `OQ-IDLE-001`, `OQ-IDLE-002`, `OQ-IDLE-003` | Stable engine-speed/idle and changing load/temperature samples are absent; target, controller and adaptation equations/clamps are source-defined in `start-idle/SPEC.md`. |
| `OQ-LAMBDA-001`, `OQ-LAMBDA-004`, `OQ-LAMBDA-007`, `OQ-LAMBDA-008` | Valid oxygen-sensor feedback, wideband query/delay and/or explicit adaptation-clear mode are absent; gates, state machine, duration consumer and page-clear operation are specified in `mixture-adaptation/SPEC.md` and pinned source. |
| `OQ-LOAD-001`, `OQ-LOAD-004`, `OQ-LOAD-006`, `OQ-LOAD-007` | Engine-synchronous RPM/load and independently changing sensor coordinates are absent; map selection, writers, corrections and duration handoff are specified in `load-fuel/SPEC.md`. |
| `OQ-OUT-003`, `OQ-OUT-005`, `OQ-OUT-007` | ADC4 caller gate/active output slot or external driver-fault serial data is absent; transform, three-slot evaluator and fault-byte consumers are bounded in `output-drivers/SPEC.md`/`SOURCE-CENSUS.md`. |
| `OQ-PROT-002`, `OQ-PROT-003`, `OQ-PROT-005`, `OQ-PROT-008` | Knock samples, crank-derived RPM/phase and misfire-producing event sequence are absent; detector, threshold, global/per-cylinder policy and DTC boundary are specified in `protections/SPEC.md`. |
| `OQ-RAM-003`, `OQ-RAM-004`, `OQ-RAM-005`, `OQ-RAM-006` | The reference J7ESA BIN has no OpenJ7 two-bank transaction or integrated OpenJ7 build; memory budget, consistency, timing and wire-level commands are requirements in `ram-calibration/SPEC.md`, not claimed J7ESA features. |
| `OQ-SENS-003`, `OQ-SENS-004`, `OQ-SENS-007`, `OQ-SENS-008` | ADC peripheral `BSY` phase/selector gate, accumulated sample window, knock event or vehicle-port input is not supplied by the default profile. Source and C509-L register semantics define these branches in `sensors/SPEC.md` and `SOURCE-CENSUS.md`; Keil's inability to seed hardware-owned `BSY` is not treated as a counterexample. |
| `OQ-START-001`, `OQ-START-002` | Crank/start transition and engine-state refresh sequence are absent; both request paths and threshold ordering are specified in `start-idle/SPEC.md` and pinned source. |

The 50M run is not counted as a per-ID branch-hit oracle. “Not reached/not
present” is profile-qualified: for ECU paths, a source-defined external
precondition was not provided; for host/OpenJ7-only operations, the behavior
has no executable path in the J7ESA ECU image. Neither status claims global
impossibility or physical validation. The source contracts remain the
normative Phase-1 behavior descriptions.

## J7-07 — approved Tier-B disposition

At the user's direction of 2026-11-03, `OQ-FMT-001` / `J7-07` moves to Tier B,
accepted-C, target Phase 3 (editor/generator). The checksum algorithm, covered
byte range and initialization remain unknown; this is not proof that checksum
is absent. For Phase 1 reading, preserve the stored `Cs` bytes without
interpreting them. For any changed/new ordinary CTP record, export MUST fail
closed unless its checksum contract has been independently verified. The
writer therefore does not guarantee a valid edited `.j7` file.

## Phase-1 disposition

Active Tier-A OQs: `54 → 0`; A resolved: `14/14` (`13` source/BIN, `1` approved
CHM/user decision); B dispositioned:
`39/39` (`5 achieved`, `27 stimulus-required source-defined contracts`,
`7 MISSING/INCOMPLETE reference-profile Tier-C gaps`); C active: `0`. J7-07 is the separately accepted
Tier-B Phase-3 item. G4 passes under the user's Source-First criterion.

Completeness guard: `2 → 0` after correcting three historical false
`MOD07_FN03` vector attributions using the correction ledger; measured negative
controls remain in the module-level vector set.
The correction IDs are `OQ-DIAG-002-INVALID-CHECKSUM-RESET-01`,
`OQ-DIAG-002-INVALID-HEADER-RESET-01`, and
`OQ-DIAG-002-INVALID-ADDRESS-RESET-01`; the recorded reset-started Keil log
has zero hits at session-dispatch checkpoints `0xCC84` and `0xCD0F`.

## 2026-11-03 final cleanup verification

- The 34 non-observed B-OQs split into `27 STIMULUS-REQUIRED` source-defined
  contracts and `7 MISSING/INCOMPLETE reference-profile` Tier-C gaps. No item
  is called dead code without BIN evidence; the seven IDs and limits are
  listed above and in `KNOWN-GAPS.md`.
- Completeness: `F=178/178`, CFG functions `198/198` linked, guard errors
  `2 → 0`. Historical function-level snapshot claims were removed only after
  verifying the current measured vectors no longer attribute them to
  `MOD07_FN03`; the negative-control evidence remains preserved.
- CHM-prep: `162` structural + `49` explicitly linear = `211/211` effective.
  `diagram_gen.py` generated all `211/211` cohort diagrams; UTF-8 validation
  found no decoding errors.
- Extractor suite: `293/293 PASS`. MkDocs build was not run: `mkdocs` and
  `mkdocs-material` are not installed in the available Python environment.

## Classification of the 34 non-observed B-OQs

The reset-started 50M trace is an aggregate default-profile run, not an
individual tracepoint for every OQ. The classifications below use the pinned
source/CFG and the contract boundary in the cited module specs; “stimulus-
required” means the contract describes the source-defined behavior once its
input/event is supplied. It does not claim natural execution was measured.

### STIMULUS-REQUIRED — 27, source contract closed

| OQ IDs | Required event/input | Contract location |
|---|---|---|
| `OQ-CRANK-002`, `OQ-CRANK-006`, `OQ-START-001`, `OQ-START-002` | Crank edge, stop/re-arm, and start-state sequence | `crank-sync/SPEC.md`, `start-idle/SPEC.md`, pinned source census |
| `OQ-DIAG-003` | Short serial frame/inter-byte timeout | `diagnostics/SPEC.md` `SPEC-diagnostics-001/002`; pinned UART paths |
| `OQ-IDLE-001`, `OQ-IDLE-002`, `OQ-IDLE-003` | Stable RPM and changing load/temperature samples | `start-idle/SPEC.md`; pinned control/update paths |
| `OQ-LAMBDA-001`, `OQ-LAMBDA-004`, `OQ-LAMBDA-007`, `OQ-LAMBDA-008` | Valid narrow-/wideband feedback, delay gate, or explicit clear condition | `mixture-adaptation/SPEC.md`; pinned lambda source |
| `OQ-LOAD-001`, `OQ-LOAD-004`, `OQ-LOAD-006`, `OQ-LOAD-007` | Engine-synchronous RPM/load and changing sensor coordinates | `load-fuel/SPEC.md`; pinned map/correction source |
| `OQ-OUT-003`, `OQ-OUT-005`, `OQ-OUT-007` | ADC4 caller, active output slot, or serial fault input | `output-drivers/SPEC.md` and `SOURCE-CENSUS.md` |
| `OQ-PROT-002`, `OQ-PROT-003`, `OQ-PROT-005`, `OQ-PROT-008` | Knock samples, crank-derived phase/RPM, or misfire event sequence | `protections/SPEC.md`; selected J7ES detector source |
| `OQ-SENS-003`, `OQ-SENS-004`, `OQ-SENS-007`, `OQ-SENS-008` | ADC busy/conversion phase, accumulated samples, knock, or port state | `sensors/SPEC.md` and `SOURCE-CENSUS.md`; C509-L register contract |

### MISSING / NOT PRESENT AS A COMPLETE REFERENCE-BIN CONTRACT — 7, Tier C provenance

These are not declared dead code. They are known profile/feature boundaries:

| OQ | Provenance and recorded boundary |
|---|---|
| `OQ-DIAG-005` | J7ESA has internal UART parser/dispatch paths (`j7es.asm:16126` and source census), but the BIN/source does not establish public Jan 7.2 and SMS_v3 wire-profile identity as two complete protocol contracts. Do not infer those identities from selectors. |
| `OQ-DIAG-006` | J7ESA includes legacy RAM-capture/HSP selectors (`j7es.asm:19042-19118`, `j7es_ram_capture_f.asm`, `j7es_hsp_f.asm`) and a local RAM-write helper; this does not implement/prove OpenJ7's full read/write/commit/abort, atomic two-bank, rollback, and concurrent-reader transaction. That complete target contract is an OpenJ7 feature, not a J7ESA BIN path. |
| `OQ-FMT-008` | A2L generation/address-transport profile is host tooling, not ECU firmware. The reference BIN has no A2L generator path; production linker segments/transport stay explicitly unsupported until the editor/generator phase. |
| `OQ-RAM-003` | No integrated OpenJ7 target linker/high-water image proving the full two-bank memory budget exists in the reference BIN. |
| `OQ-RAM-004` | Atomic OpenJ7 active-bank/generation publication is a new feature and has no reference-BIN implementation path. |
| `OQ-RAM-005` | The OpenJ7 integrated-build real-time budget is not present in J7ESA; a reference-BIN path cannot establish target WCET. |
| `OQ-RAM-006` | Native OpenJ7 wire-level read/write/commit/abort is not a J7ESA command contract. Do not equate the legacy `0x71` helper with this protocol. |

Tier C here is a provenance/disposition label for these seven accepted
reference-image gaps; it does not silently rewrite the CFG tier-assignment.
The 27 stimulus-required contracts and seven explicit gaps exhaust the 34
non-observed IDs (`27 + 7 = 34`); no status is based on calling the 50M run a
per-OQ branch oracle.
