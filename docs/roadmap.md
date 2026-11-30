# OpenJ7 development roadmap

## Текущий статус этапов — 2026-11-03

- Этап 1 (исследование и спецификация): **CLOSED** по распоряжению NN1–NN3.
  G4 пройден: активных Tier-A OQ нет; 14 вопросов resolved source-first
  (13 source/BIN, 1 пользовательски подтверждённая CHM-эквивалентность),
  39 B-OQ dispositioned: 5 achieved, 27 stimulus-required, 7 MISSING/
  INCOMPLETE Tier-C reference-profile gaps.
- J7-07 принят как Tier B accepted-C на Этап 3; пока checksum не подтверждён,
  экспорт изменённых/new ordinary `.j7` записей работает fail-closed.
- Completeness guard: `2→0` после Ledger-based исправления трёх ошибочных
  function-level snapshot attributions; negative controls сохранены module-level.
- Проверки: `F=178/178`, linkage `198/198`, extractor `293/293 PASS`;
  CHM-prep `162 structural + 49 linear = 211/211`, диаграммы `211/211`.
- MkDocs/CHM build не запускался: Python environment не содержит `mkdocs` и
  `mkdocs-material`; Stage 2 ещё не начат.
- Следующий deliverable — Этап 2: заморозка и аудит нормативного текста,
  CHM-prep и выпуск OpenJ7.chm. Это не утверждает, что CHM уже собран.
- Evidence и ограничения: `docs/spec/oq-source-first-closures-2026-11-03.md`.

## Goal

Develop OpenJ7 as a clean-room ECU software and calibration-tool project in
stages: derive calibration metadata from OpenJ7 source, generate A2L and a
validated editor manifest, build a Jan 7.2 diagnostic Android APK before the
project-specific calibration editor, implement runtime-editable RAM
calibrations, reach bench-test readiness, and then add configuration and
simulation tools. A2L is the calibration-description format
for OpenJ7; `.j7` is not a firmware-build format. The editor will support
legacy ChipTuningPRO 3.21 calibration descriptions as separate editor inputs
and outputs: import them into OpenJ7's neutral model, generate/export `.j7`
descriptions where supported, and migrate supported records to A2L. These
formats are metadata sidecars, not firmware code or BIN dependencies. The
build interface treats `-j7` and `-a2l` as independent conditional-build
flags consumed by the compiler/build driver: when present, the build pipeline
generates the matching `.j7` or A2L sidecar; when absent, it skips that
generator. Both flags generate both sidecars, and neither generates either.
This is conditional output generation in the build process, not firmware
preprocessor code or a firmware feature switch. The flags must not alter BIN
bytes; each sidecar must identify and validate against the exact BIN build.
Treat ordinary CTP 3.21 `.j7` and the OpenOLT-specific CTM 1.0 map profile as
versioned variants, preserving unknown extension bytes. Add a separately
identified OpenOLT-compatible online protocol profile beside J7ESA and native
OpenJ7 profiles; OpenOLT map-file compatibility and online protocol
compatibility are distinct deliverables. The `cmgt/ecusystems` snapshot is a
format and client-side technical reference. During Phase 1, derive a dedicated
`.j7` reader/writer specification from `CtpMaps`, `CtpMapEditor`, and
`CtpToOlt`; see [`j7-generator-spec.md`](j7-generator-spec.md) and
[`openolt-interoperability.md`](openolt-interoperability.md). The map-format
reference does not by itself specify a normative ECU-server contract.
ChipTuningPRO and WinOLS are not release dependencies. This roadmap does not
claim readiness for installation in a vehicle.

Original OpenJ7 firmware, editor, and generator sources must use the
component-specific copyright headers in
[`source-copyright.md`](source-copyright.md). The firmware core uses the exact
J7ESA attribution shown there; independently developed clean-room editor and
generator components use their own component names and must not claim J7ESA
derivation.

## Working principles

- Keep J7ES, J7ESA, 8-cylinder, RPD, and future engine profiles distinct.
- Keep source BIN/J7 references immutable; experiments use diagnostic copies.
- Record evidence, unknowns, and acceptance results for each milestone.
- Do not treat a successful compile, CTP open, or software simulation alone as
  proof of correct ECU behavior.
- Bench-test outputs on dummy loads. No engine testing until electrical,
  timing, fault-handling, and calibration checks are complete.
- Keep host-model builds distinct from ECU firmware; never label one as the
  other in the editor.
- Select Январь 7.2 hardware variants through explicit compile-time OpenJ7
  feature profiles, not board labels or runtime silk-screen detection. The
  owner-confirmed 11183, 21074 and 21114/8-valve requirements are recorded in
  [`docs/spec/board-profile-requirements.md`](spec/board-profile-requirements.md).
- Use separate, explicit J7ESA and OpenJ7 protocol implementations for
  diagnostics and volatile RAM mode. OpenJ7's RAM-calibration mode copies
  calibration tables from non-volatile storage into RAM at startup; runtime
  control logic reads the active values from RAM, allowing a connected editor
  to inspect and change them while the ECU is running. RAM edits are volatile
  and do not change flash unless a separate, explicit save operation is
  designed and invoked.

## Milestones

### 1. Generate calibration metadata and A2L

Derive each calibration's address, storage type, dimensions, axes, units, and
raw-to-physical conversion from the OpenJ7 implementation and build outputs.
Generate a compact editor manifest from source-level declarations, then let
the compiler/build driver conditionally emit sidecars from that shared
metadata. Presence of `-a2l` invokes the A2L generator; presence of `-j7`
invokes the ordinary CTP `.j7` generator for records supported by its validated
profile. Either flag can be used alone; both invoke both generators; without
either flag, neither sidecar is emitted. These flags select build outputs, not
C/C++ preprocessor branches or firmware features. Keep BIN bytes identical
regardless of flag selection, and bind each emitted description to the exact
image by size and SHA-256. Optional legacy import/migration remains under the
editor milestone.

**Acceptance:** generated metadata resolves to the expected BIN bytes; axis
values and conversion formulas agree with their source implementation; the
generator rejects missing symbols, invalid layouts, and out-of-range maps.

### 2. Bring OpenJ7 to bench-test readiness

The current host model and compiler smoke tests are not a complete C509 target.
Complete the target build/link configuration, startup, memory map, vectors,
interrupts, C509 SFR/peripheral access, and hardware abstraction. Establish
worst-case timing and memory budgets for the crank interrupt and output
scheduling. Keep hardware-specific pin mappings explicit and traceable.

The C509 INT6 runtime chain has a dedicated Keil LARGE-model link-map probe
(`tools/build-keil-int6-runtime-link.ps1`). It now assembles and links the
actual A51 INT6 vector at code address `0x006B`, the C509 vector dispatcher,
and the knock-window startup dependencies. The probe rejects unresolved
symbols and verifies that the vector occupies the expected absolute code
region. The live flag byte at IDATA `0x28` is declared once and shared by the
Timer0, CC1 capture, and ignition-slot paths; these names refer to the same
physical byte, not separate storage. The current LARGE-model map reports
32.1 bytes DATA, 797 bytes XDATA, and 18,426 bytes CODE; it places `?STACK` at
IDATA `0xC4` and confirms the capture ring at XDATA `0xF9DD..0xF9EB`. Keil C51
Evaluation's 0x800-byte code limit prevents ABS/HEX emission for this
diagnostic target. The map is useful for memory-layout and symbol-resolution
checks only: it does not prove ISR runtime behavior, worst-case stack depth,
timing, or bench readiness.

The separate Keil smoke image now links a project-owned reset entry that copies
upper IDATA `0x91..0xC3` to the reserved XDATA shadow before initializing the
small-data region and C stack. Its build script checks the absolute shadow
range and stack placement. This is a link/map regression gate only; reset-time
execution, complete vector coverage, and stack-depth bounds remain open.

Increment completed: CleanRoom C models now include the confirmed J7ESA
16×16, 32×16, and 32×32 packed-coordinate table readers, with host tests and
Keil C51/SDCC compile-smoke coverage. The RAM-backed lookup adapters read the
four active cells in one calibration-bank transaction. These are isolated
lookup primitives, not a complete port of J7ESA's fuel/ignition control flow;
their call sites, target timing, and sensor/output integration remain pending.
The confirmed byte-pair interpolation routine at `0xB08E` is also modeled,
including its asymmetric integer rounding and RAM-backed read path. Callers
at `0x1F67` and `0x283E` derive its index/fraction by dividing internal byte
`0x49` by five, capping the quotient at 36, and multiplying the remainder by
51. The routine at `0xE290` samples the code-byte curve at `0x84E1` from those
coordinates in XDATA `0xF887`/`0xF888` and stores the result at `0xF87B`; the
raw input and curve meanings remain unknown. The packed
32-point curve lookup at `0xAFE2` is modeled separately with its floor-rounded
result and active-RAM access. Exact low-level arithmetic helpers have also
been moved into isolated C functions with boundary tests; this does not attach
unproven application meanings to their callers. The recovered 16×8 Q8
multiplication paths now preserve the target's signed/unsigned truncation
behavior.
The confirmed `0xAF91` unsigned byte divide-by-eight helper is modeled and
exhaustively checked over all 256 input values.
The byte-exact shared helper at `0xAFB6` now saturates signed 16-bit values to
signed 8-bit bounds, with all 65,536 input bit patterns tested.
Shared exact byte-clamp, word min/max, and wrapping-negation helpers at
`0xAECA`, `0xAEDB`, `0xAEF0`, `0xAEFC`, and `0xAF37` are also represented with
boundary tests.
The confirmed `0xE57B` MAP-diagnostic countdown and status-bit transitions
are modeled separately from pressure acquisition and fault-code naming.
The high-confidence `0xE778` idle-ignition correction calculation is now a
pure model using explicit raw inputs and calibration bytes, with tests for
signed scaling, threshold behavior, mode selection, saturation, and bounds;
all 65,536 signed-byte-input/scale pairs are checked against an independent
integer reference calculation.
The post-lookup Q8 blend stage from `0xAC11` is modeled with wrap, cap, and
scale behavior; its upstream lookup and physical setpoint meaning remain
unresolved.
The recovered additive-fuel reset helper at `0xB993` is also represented as
an isolated state operation, without assuming physical address mapping.
The step-5 lookup at `0xB07B` is now ported with its index cap, 51-step
fraction, target rounding, and RAM-backed two-point read; the host test checks
all 256 byte inputs against an independent integer reference.
The pressure-map axis stage at `0xE250..0xE278` is now isolated as well: it
subtracts the calibrated origin, shifts by three, multiplies by the scale byte,
and saturates the packed coordinate at `0xF0`. Its host test exhausts all
16-bit deltas and scale-byte values; both Keil C51 and SDCC compile the module.
The earlier timer-capture and pressure-signal conversion feeding this stage
remain separate and are not yet ported.
The AFR map-selection branch at `0xDE58` is also modeled and exhaustively
tested over both load modes and every profile-byte value. It records the
special `0xFE32` lookup choice separately from ordinary map addresses; the
special `0xB0AA` reader now has a callback-based 16×16 packed bilinear path
that preserves its full 8.8 weighted sum, plus a C509 XDATA callback matching
the reader's page-local address wrap. Memory-map ownership and connection into
the live AFR call path remain outstanding.
The ignition map-selection and post-lookup arithmetic branches at `0xDE9E`
are now modeled as separate pure operations. Tests exhaust the profile byte,
map/reference values, and the exact `0x5A`/`0x6B` result-selection condition;
table-lookup integration remains open.
The emergency ignition path at `0xDEFC` now has a separately tested gate and
wrapping result operation; its table sampling and caller flags remain outside
that helper.
The countdown-state tail of the RPM fuel-cutoff routine at `0xDFC9` is now
modeled for all prior-byte and `0xF6` combinations; RPM threshold and timer
window checks remain outstanding.
The initial two-map weighting stage of base cycle-fill at `0xE02F` is ported
and exhaustively tested for every pair of map bytes. Its reader form samples
the two 16×16 maps at packed-X coordinates `0x65` and `0x55` using a shared
packed-Y input. An active-RAM adapter returns separate generations for both
map reads; cross-map snapshot consistency is not guaranteed. The upstream
sensor-to-axis producer is split into index derivation and coordinate
conversion, with calibration reads between the calls. It samples code curve
`0x6104`, derives the capped step-five correction coordinates, applies
`0xF827`/`0x6068`/`0x606A` load scaling, then reads packed Y from `0x7208`.
All 65,536 raw input pairs pass the host reference test. Host and C509/uCsim
tests compose the producer with active-RAM table reads sequentially. Separate
C509 watermarks show sensor-index and coordinate conversion at `0x7F`; the
active-RAM calculation fell from `0xED` to `0xC1` after removing a redundant
wrapper/arguments, reusing an accumulator, and bypassing the 16x16 dispatch
wrapper. The full exercised smoke peaks at `0xDA` with the 16-byte upper-IDATA
guard intact. Its runtime image uses SDCC's linked default stack (`SP=0x20`
before `main`, `0x22` at the cycle-fill call), not the separate reset-probe
image's `SP=0xC3`; both cycle-call SP values are now checked. This remains
emulator evidence, not the final firmware's startup/interrupt stack budget.
It is not yet called from a live ECU cycle or fed by the C509 ADC driver.
Temperature,
atmospheric, and subsequent additive corrections still need separate models.
The next branch at `0xE067`
is represented by `openj7_cycle_fill_apply_mode_gain()`: when raw bit
`0x04` is set it adds `0x80` to byte `0xF8AA`, multiplies the resulting 16-bit
factor by the weighted sum through the C509 MDU, and returns product bits
9..24; otherwise it returns the weighted sum. The MDU operand/result byte
order is documented by the C509-L manual and matches the observed register
access sequence. The continuation through `0xE0BF` now composes this result
with interpolation of the two-byte curve at `0x63AC` using index/fraction
inputs `0xF887/0xF888`, followed by multiplication and extraction of product
bits 8..23. The composed reader API is failure-atomic; tests exhaust all
reachable weighted sums against all multiplier values and check both mode
branches, curve offsets, and read failures. The flag's application meaning,
active calibration source, analog input acquisition, and runtime call path
remain unresolved. The following `0xE0C0..0xE10D` ratio branch is also isolated: it
uses the `0x5F02.2` gate, rejects either raw inhibit bit `0x1E`/`0x26`, then
multiplies by little-endian `RAM_48:RAM_47`, divides by `10000`, and stores the
quotient low word. Host tests exercise all 65,536 possible ratios at
representative base values and verify the bypass gates. The ratio producer and
its application meaning are not yet established, and neither stage is wired
to a live calculation loop.
The signed byte-delta Q8 blend arithmetic at `0xE2A5` is now an isolated helper
with exhaustive endpoint/factor tests, and the two byte blends are composed
in a separately tested cycle-fill stage. Its map lookup inputs, flags, and
hardware register arithmetic remain unfinished.
The common recovered arithmetic helpers now have exhaustive checks for the
unsigned/signed Q8 multiply paths and for all 16-bit shift/doubling inputs.
The bit-`0x47`-clear event-period branch at J7ESA `0x31E5..0x3218` now has a
dedicated CleanRoom helper composing saturating doubling and unsigned Q8
multiplication; all 16-bit base intervals × 8-bit correction values are
checked. The bit-set branch is distinct: it skips the `0x7BC7` interval and
`0xF8BA..0xF8BB` path, so it is not modeled as a neutral correction. Both
branches' full table/caller integration remains separate work. The CC1
register and event-plan adapters described below cover part of the handler,
but are not yet called from its reconstructed interrupt context.
The exact INT6 listing shows mutually exclusive Timer0 and P1.5/knock paths.
When bit address `0x47` (`RAM_28.7`) is clear, `R7` is compared with runtime
start/stop index bytes at internal RAM `0x4C` and `0x72`; a match starts or
stops Timer0, and stop copies `TL0`/`TH0` to IDATA `0x74`/`0x75`. This branch
does not write P1.5. When `RAM_28.7` is set, the handler instead sets P1.5 at
the start index and clears it at the stop index; at event index 6 it starts
the ADC sequence at `0x0453..0x046A`. The prior `0x03E2..0x03FF` Timer0 and
`0x0400` ADC address/gating description was incorrect. A C509 event router now
selects these mutually exclusive paths from `RAM_28.7`, uses live `0x4C`/`0x72`
indices, applies P1.5 set-before-clear behavior in the set-bit path, and starts
the knock ADC path at index 6. The bounded ADC result is published to IDATA
`0x74`/`0x75`; timeout leaves the knock result unpublished while retaining the
observed flag set. SDCC/uCsim checks both routes, timer capture, P1.5 behavior,
and successful ADC publication. This router is still not called from a
production INT6 ISR, and physical timing/electrical behavior remain
unvalidated.
The runtime producer for `RAM_4C`/`RAM_72` is now modeled separately. At the
observed call site the reference reads `0x65D3` and `0x65F3` using the byte in
`RAM_58` as the curve index, clamps each value to `0x1D`, then rotates its index
by eleven slots modulo thirty. `openj7_knock_window_prepare()` performs those
ordered reads through an explicit callback and publishes both indices only
after both reads succeed.
The preceding observed conversion is now composed as well: `RAM_55` indexes
the byte table at `0x613C`, then the target's `ADD #4`, `SWAP`, `RL`, and
`ANL #0x1F` sequence derives `RAM_58`. The new host path exhausts all 256
lookup-byte values and verifies that failures in any of the three reads leave
the published result untouched. The call site and live producer are not yet
integrated into an OpenJ7 runtime loop.
Host tests exhaust all byte values and verify failure leaves the result
untouched; SDCC and Keil compile-smoke checks cover the target ABI. The C509
adapter accepts the two acquired curve bytes and atomically publishes the
transformed Timer0 indices. Its direct code-space reader obtains `0x613C`,
derives the curve index, reads `0x65D3`/`0x65F3`, and then publishes. The
dedicated SDCC/uCsim image links an explicit CRT, verifies reset vector `0x0000`
and `SP=0xC3`, and exercises that exact code-space path using synthetic bytes
placed at those addresses. The transform and Timer0 publication pass. This
does not test a physical M29F200 bank/window, production startup, or a live
`RAM_55` producer, and it is not a worst-case stack measurement.
The separate CC1 adapter writes the reference ISR's mapped compare channels
4–7 by temporarily setting `SYSCON.RMAP` (bit 4), clearing and restoring each
channel's enable bit, and writing high then low bytes. It briefly saves and
disables global interrupts around the mapped-SFR window, restores the original
RMAP and interrupt-enable states, and leaves `DPSEL` untouched; DPSEL selects
a data pointer and does not select the mapped SFR bank. This register mapping is documented in the
[Infineon C509-L data sheet, §4](https://www.infineon.com/assets/row/public/documents/10/57/infineon-d509-ds-v09-96-en.pdf?fileId=db3a304412b407950112b41a61ff2a6c).
Both C509 smoke toolchains compile and link it;
the compare-value calculation now independently models the observed sequence
at `0x0478..0x04A5`: 16-bit interval doubling with wrap, unsigned byte
fraction multiplication, extraction of the Q8-scaled interval, and addition
to the base count. Host tests exhaust every interval/fraction pair.
The CCU event planner now compares the live event index against the runtime
event bytes `RAM_10/12/14/16`, consumes matching fractions from `RAM_11/13/15/17`,
and retains all four branch results in listing order (including coincident
runtime indices). It models the `RAM_90` output-mode selection, `Options.5`,
the `RAM_2A.2` gate, and `RAM_68`-dependent P4.4..P4.7 set/clear operations.
The `RAM_14` branch is asymmetric: with `Options.5` set it only permits mode 2
to program channel 5; with the option clear, mode 0 selects channel 6 and mode
2 selects channel 5. It never schedules both channels. Each ordered action
contains up to two compare writes; the C509 adapter applies
the writes and P4 changes in that order. Host tests use non-default runtime
indices and exercise collisions, gates, channels, fractions, and pin masks.
The SDCC runtime smoke image executes the C509 register adapter under the
generic 8051 simulator; a focused runtime check verifies channel validation
and preservation of both `SYSCON.RMAP` and EAL for previously mapped and
unmapped states. The generic simulator has no C509 mapped-SFR model, so this is
not evidence that hardware register-bank selection or compare timing works.
Raw ISR state acquisition, remaining branches, and interrupt-context
integration are still open.
The observed INT6 phase-tracking prefix, resynchronization branch, and event-slot
wrap now have a raw-state CleanRoom contract in
[`int6-handler-contract.md`](int6-handler-contract.md); this is a specification,
not a completed port. Its gate-closed reset effects are now an isolated C model
that resets the phase byte, updates the observed flags, and computes CCEN/P4
mask results. Exhaustive host tests cover all byte-valued inputs. A C509 adapter
now applies the state update and writes the observed CMEN/P4 masks while
temporarily selecting the standard SFR map and restoring RMAP/EAL. Keil C51 and
SDCC compile and link it; uCsim checks both prior RMAP/EAL states but cannot
model the C509's mapped SFR semantics. The application state uses OpenJ7-owned
C storage rather than occupying the reference firmware's register-bank byte
addresses. A pure entry router additionally models shared-path bypass, modulo
CC3 delta, gate-closed reset selection, phase 0/1 advance, the separate phase-4
route, and entry to interval analysis for other phases. Host tests cover delta
wraparound and every phase-byte value; SDCC and Keil C51 compile/link the helper.
A separate interval classifier now handles the phase 2/3 acceptance window,
phase 3-to-4 transition, phase-4 compare/tracking/resync routes, and boundaries
where interval width changes the comparison. Its host tests cover the window
edges, zero interval, and 16-bit doubling overflow; the SDCC runtime smoke also
executes representative phase-3 and phase-4 outcomes in the generic 8051
simulator, and Keil compiles it outside the 2-KiB evaluation-link image. A
coordinator now composes entry routing and interval classification, with host
tests for the phase 2-to-3 and 3-to-4 transitions and phase-4 outcomes. A
phase-state step now applies the confirmed previous-CC3, phase, and raw flags
updates and returns a routing action for shared handling, resynchronization,
CCU scheduling, phase-4 initialization, or phase-4 compare handling. The SDCC
simulator runs the composed early-phase step; host tests cover the modeled
transitions, and Keil compiles the state machine separately. Peripheral writes,
An event-counter model now consumes the shared and phase-4 handoff actions and
models the observed `R6/R7` steps, `0x38/0x39` compare handling, `0x1E` wrap,
`0x3B` reset/input handoff, and resynchronization masks. Host tests cover the
boundaries and phase-to-event compositions; SDCC executes the phase-4 compare
handoff and Keil compiles the module. A separate C509 adapter now applies the
schedulable masks to CCEN/P1.3, adds the interval to CC3, and clears IRCON0.5.
It also accepts the state-only phase-four reset route and applies the observed
resynchronization sequence to mapped CMEN/P4 while preserving RMAP and EAL;
unsupported mask combinations are rejected before touching hardware. Keil and
SDCC compile/link checks and the SDCC register smoke pass, but the generic
simulator cannot validate C509 mapped-SFR behavior. A new composed event-runtime
API now takes an explicit
phase/event snapshot through the counter and CCU plan builder; its C509 adapter
prevalidates and applies one supported scheduling route across CC3/CCEN/IRCON,
CM4..CM7, and P4. Host tests cover phase advance, shared-path no-match, reset,
and compare-value calculation. Keil C51 and SDCC compile the composition, and
the SDCC software-vector smoke executes the full phase-to-CC3/CM4/P4 path. The
composed API itself consumes an explicit snapshot; the stateful C509 wrapper
described next supplies the live capture and retains the modeled state.
A persistent XDATA context now retains the phase/event state and caller-seeded
scheduling inputs. Its bank-3 C509 service reads live `CCH3:CCL3` and prepares
the phase/event transition. It applies event-counter effects, then common-state
and CC1 capture operations, then ignition-slot and Timer0/P1.5/knock effects;
only after those stages does it rebuild the CMU plan from live
event-index/fraction bytes, apply compare outputs, and commit state. ADC polling
has a bounded budget that must be configured before service; timeout is
recorded without suppressing remaining ignition scheduling. The software-
vector smoke still covers only its prior controlled path and does not exercise
this complete composition. A Keil LARGE-model map probe links the full service
chain, but the Evaluation image limit prevents ABS/HEX emission. Runtime stack
and timing are not yet bounded. This remains partial live INT6 integration,
not a production handler: base-count/event-interval calibration inputs and
hardware `Hardware.5` still need application producers; other interrupts and
production startup remain outstanding. The generic 8051 simulator does not verify C509 mapped-SFR or
external-interrupt behavior.
The target context now has an explicit live-state refresh API. It copies the
documented IDATA fields (phase, flags, common-state bytes, and scheduler
inputs), samples P1.2/TCON, and preserves the OpenJ7-owned event counters and
calibrated timing inputs. A separate startup helper seeds the
common-state snapshot without asking the caller to duplicate those IDATA
fields. The service invokes the refresh before planning. `Hardware.5` remains
an explicit startup input because its physical source is unresolved. Target
compilation, integration execution, and validation of the field mapping remain
pending; this does not turn the path into a production ISR.
The knock-window initializer now also exposes a direct code-space entry point:
it reuses the validated address/index transform and atomically publishes the
Timer0 indices from the currently selected code bank. Startup still must
establish a stable flash window before calling it; M29F200 bank selection is
not implemented here.
The pure event-runtime API now separates phase/event preparation from CMU
planning. A host test changes a runtime event value between these stages and
confirms that the later plan uses the updated value. The ignition-slot
publication helper maps the model's four consecutive bytes into the correct
event-index/fraction pairs, and the same test composes that update before
planning. The C509 context now stages transition preparation, inserts the
slot-8 and Timer0/knock routes, then snapshots `RAM_10..RAM_17` and plans from
those live bytes. Host tests cover the staged state API; SDCC and Keil compile
the touched adapters, and the Keil LARGE-model map probe confirms no unresolved
symbols or DATA overflow. The full combined C509 service path is not yet
exercised in uCsim: SDCC `--stack-auto` needs more than the remaining internal
stack window for this nested C path. The map is not a worst-case stack
measurement; runtime and timing verification remain required.

A focused C509 smoke now exercises the ordered slot-8 writes, snapshots the
resulting `RAM_10..RAM_17` pairs, and feeds those live bytes into the CCU event
planner. It passes in uCsim when compiled with SDCC's large model and without
`--stack-auto`; the test checks all six result flags and confirms that the
hardware stack pointer returns to the configured `0xC3`. The same nested path
overflows the simulator's internal stack with `--stack-auto`, so that compiler
mode is excluded for this path. This remains a focused model/adapter test, not
the full runtime-context call or a measured worst-case C509 interrupt stack
bound; Keil C51 linking and physical-target validation remain outstanding.
The P1.2/`Hardware.5` input branch after `0x3B` now
has a pure model and host/runtime coverage. The common-state transformer now
covers `0x02B4..0x02F6`, including buffered-state transfer, modulo-4 rotation
delta, capture-index advancement, and Timer1/flag effects. Its C509 adapter
executes the transform and applies the observed `TCON.1` Timer0-start effect,
preserving the previous global-interrupt-enable state; SDCC runtime simulation
checks the register effect and Keil C51 compiles the adapter. This still takes
an explicit state snapshot and does not acquire or publish live ISR state. A
separate model covers the `0x034F..0x036B` CC3 snapshot and window-index
rollover. A CC1 capture planner models the guarded modulo-16-bit CC3 delta and
the reference ring addresses. The OpenJ7 C509 adapter now stores captures only
in the XDATA ring at `0xF9DD..0xF9EA` and its pointer at `0xF9EB`; it no longer
duplicates data into IDATA `0xB0..0xBE`, removing that legacy overlap from the
target storage design. Its bank-3 C509 path now reads live `CCH3:CCL3`, computes
the modulo delta against an explicit previous-capture value, and appends it to
the XDATA ring. SDCC software-vector smoke confirms the live-register read
and wraparound write. The current composed software-vector path reaches
upper-IDATA `0xDA`; the script separately records pre-vector `0x80` and
enforces a 16-byte top-of-IDATA wrap guard. This is not a production worst-case
budget and does not include every ISR branch or nested interrupt scenario.
The target must measure the full ISR path and retain stack headroom before
integration. A probe moving
SDCC's reentrant stack to XRAM at `0xF900` left the default hardware return
stack spanning `0x21..0xFF`; that option alone does not resolve the overlap.
The `0x036C..0x03E0` ignition-slot model covers event-index latching, slot-8
flags, lookup-byte address rotation, odd/even destination bank, and optional
launch-offset wrapping. Its C509 adapter now fetches the lookup bytes through
indirect IDATA, calls the pure model using a static XDATA workspace, and applies
the IDATA/TCON writes; the workspace is intentionally non-reentrant. SDCC/uCsim
exercises the lookup/output writes and the four-pair scheduler snapshot, and
guards the top 16 IDATA bytes `0xF0..0xFF` against stack writes; Keil C51
compiles the adapter. It is composed into the runtime-context service, but the
combined path still needs target-stack validation and full ISR-order testing. A
separate pure model covers the gated `0x0453..0x046A` knock-ADC
sample arithmetic; the observed equal-index compare clears carry before
`SUBB`, so the C509 adapter supplies carry-in zero. It compiles under SDCC
and Keil and has host boundary tests.
A C509 adapter now selects ADC channel 7, starts a conversion through the
observed `ADCON1`/`ADDATL` sequence, waits with a caller-supplied finite poll
budget, and feeds `ADDATH` into the pure model. SDCC simulation checks the SFR
sequence using a preloaded ADC result and verifies fail-closed behavior when
the ADC is already busy; Keil C51 compiles the adapter. This does not emulate
the C509 ADC or prove conversion timing, and the poll budget is not yet
calibrated in machine cycles. Live state acquisition, Timer0/knock branch
integration, and production-vector integration remain unimplemented.
The bit-clear subpath now connects its confirmed raw coordinate inputs to
readers for `0x7208`, `0x9BC7`, and `0x7BC7`; tests verify lookup addresses,
read order, output publication on failure, and even interval indexing. The
event-period reader still uses an injected callback, and no timer-ISR call
site exists yet. A compiler-specific C509 code-space reader is present and
builds under Keil/SDCC, but host builds fail closed; it does not establish
M29F200 bank/window behavior and is not yet selected by startup.

The C509 RAM-calibration adapter now reserves 1 KiB of the processor's
internal XRAM at `0xF400..0xF7FF`, within the documented `0xF400..0xFFFF`
internal-XRAM range ([Infineon C509-L User's Manual, §3](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf)). During reset initialization it sets `SYSCON` to zero,
matching the reference reset path before any `MOVX` access; it then initializes
the generic calibration bank and protects bounded edits by saving/disabling/
restoring the global interrupt-enable bit. Both Keil C51 and SDCC compile the
adapter, and the SDCC symbol file verifies the base address. An SDCC
`__sdcc_external_startup` hook now disables EAL and writes `SYSCON=0` before
global XDATA initialization; the runtime test observes both that state and a
nonzero initialized XDATA marker before calling the calibration adapter. This
is a deliberate OpenJ7 memory reservation, not a claim that the range is free
in the J7ESA firmware; the complete target linker map must preserve it and
account for the remaining internal XRAM, stack, and runtime state. A separate
SDCC runtime image now links ordinary XDATA at `0xF800` and runs the early-startup
hook and C509 adapter under the generic 8051 simulator; it verifies
pre-initialization `SYSCON`/EAL setup, initialized XDATA, capture, edit/readback,
unchanged defaults, and the fixed `0xF400` pool. It also calls the Timer0 C509
adapter through its observed event-index start/capture branches, checking
`TMOD=0x15`, timer stop, and low/high capture-byte order. This validates the
adapter path on generic 8051 SFRs, not the C509's internal-XRAM overlay,
paged-SFR behavior, external T0 input, or complete INT6 interrupt integration.
Interrupt-off latency for 32-byte transactions remains to be measured before
live control-loop use.

**Acceptance:** reproducible target HEX/BIN build, linker/map report, automated
host tests, static checks, documented interrupt/timing budgets, and tests of
each output on safe dummy loads. This milestone means ready for controlled
bench work, not ready for a running engine.

### 3. Verify calibration-model round trips

Test each supported calibration type in the host calibration model using
matching BIN and generated metadata. Check value scaling, axis labels,
coordinates, interpolation, serialization/reload behavior, and that unrelated
BIN bytes remain unchanged. Validate A2L syntax independently; import in
WinOLS/CTP is optional and does not block the project. This is model-level
validation, not creation of the calibration-editor application.

**Acceptance:** repeatable tests for 1D and 2D maps, boundary cells, signed and
unsigned storage, endianness, scaling, interpolation, and untouched regions.
Add exchange-bundle export/import tests that validate BIN identity and map
layout, show a cell diff, and write only to a new output copy after explicit
confirmation.

### 4. Add selectable engine and trigger configurations

Separate engine/output profiles from crank-trigger decoding. Engine profiles
include 4-cylinder, 8-cylinder, and RPD behavior; trigger profiles include
60-2, 36-1, and 36+1. Do not assume that an engine profile and a trigger
pattern are the same configuration dimension. The proposed 30-tooth patterns
are out of the initial scope.

Expose build-time compiler options through the editor's **Создать** wizard,
for example `--rpd` and
`--trigger=60-2`, with a clearly documented default profile. Validate
combinations and generate the corresponding build configuration and
calibration metadata. For each trigger profile, specify tooth pattern, sensor
type and polarity, edge, reference tooth/angle, synchronization and
loss-of-sync behavior. Calibrate the crank reference point and cam-sensor
offset explicitly. Engine behavior and trigger decoding remain independently
testable modules even when selected together at compile time.

**Acceptance:** waveform fixtures and automated tests for sync acquisition,
phase, missing/extra teeth, cranking, speed transitions, and loss/recovery of
sync; output-event timing checked for every supported engine/trigger pair.

### 5. Develop a Jan 7.2 diagnostic Android APK before the calibration editor

Build an Android APK for Январь 7.2 diagnostics with both the standard Январь
7.2 diagnostic protocol and SMS_v3 support. Before committing to a standalone
application architecture, investigate whether the required ECU support can be
delivered as a documented OpenDiag module/plugin or supported external ECU
definition, so the project can reuse OpenDiag's existing application and
transport UI instead of recreating it. Verify the actual extension mechanism,
protocol access, distribution terms, and support for both protocols from
authoritative OpenDiag documentation or its maintainers. The [public OpenDiag
Mobile feature list](https://opendiag.pro/android) includes Январь 7.2 E2, but
does not by itself establish a public plugin API. Record a go/no-go decision
and its evidence; if no supported integration route exists, proceed with the
planned standalone APK. Do not depend on private interfaces or reverse-engineer
the OpenDiag application.

**Acceptance:** a documented OpenDiag integration feasibility decision; an
Android APK that connects through a supported K-Line adapter, identifies the
ECU, and performs the agreed standard-protocol and SMS_v3 diagnostic
operations; and protocol tests against a simulator or controlled test setup.
The APK is a prerequisite to starting the calibration-editor application.

### 6. Build a CleanRoom calibration editor

Create a local native Windows C++17/Qt application (not a browser-based product)
that reads a validated BIN and OpenJ7-generated calibration metadata, then
supports map display, point editing, undo/redo, and safe save/reopen. Implement two orthogonal 2D views of
a 3D map: the X/Z slice at a selected Y, and the Y/Z slice at a selected X.
Add point interpolation along Y in the second view, preserving the same
underlying surface values and axis/index mapping as the X/Z view. Here Z is the
cell value; it is not a third map axis.

**Acceptance:** a Russian-localized C++ executable and editing/round-trip tests on copied BIN fixtures, with
address bounds checks, change preview, undo/redo, and proof that untouched
calibration regions remain unchanged.

Implement import/migration support for calibration-support packages used by
ChipTuningPRO 3.21. The versioned inventory and parser
status matrix is [`ctp321-import-matrix.md`](ctp321-import-matrix.md). The
primary reference corpus is
`local CTP 3.21 installation`.
The scope is the complete set of calibration/map inputs required to work with
CTP 3.21 examples in that corpus, not only extensions already decoded or the
first formats named in a task. The editor must identify known package, curve,
and firmware-link inputs during import and report unsupported or unrelated
files instead of silently skipping them. New calibration-related formats
found in the reference corpus must be added to the versioned matrix and parser
plan before support is claimed. The corpus currently contains candidate
description formats `.j7`, `.j5`, `.b54`,
`.m54`, `.b7`, `.b79`, `.m7`, `.m76`, `.vs5`, `.j4`, and `.gm1`, plus
standalone calibration curves in `.cte`, with `.lin` catalogs as optional
firmware-to-package binding inputs; counts are recorded in the matrix. The
second local `ctp321-full` corpus is an independent cross-check. Firmware and
EEPROM images such as `.bin`, `.abs`, `.eep`, and `.hex` are separate image
inputs, not map-description packages. Inspect each format's actual role and
grammar before claiming support. Import supported records into the editor's
neutral calibration model, then allow migration to A2L plus the validated
OpenJ7 manifest. Require the matching BIN/profile where the
format relies on firmware-specific address binding. Preserve unknown records
and report unsupported fields instead of silently dropping or guessing them.
Keep J7ES, J7ESA, Январь 5.1/J5, and other firmware families separated; J5
samples may guide parser structure only and must not establish J7ESA behavior.
The editor must not modify the source BIN or input description during import.
For `.j7`, add export/generation from the neutral model as well as import; keep
unknown records and fields intact when round-tripping, and report when a
record cannot be safely generated rather than guessing its binding or layout.

Use the public format references `cmgt/j7esa` and `cmgt/ecusystems` for `.j7`
support, including the OpenOLT-specific CTM 1.0 map profile and its capture
metadata. The Phase 1 output for the future writer is
[`j7-generator-spec.md`](j7-generator-spec.md), based specifically on
`tools/ecusystems/CtpMaps`, `tools/ecusystems/CtpMapEditor`, and
`tools/ecusystems/CtpToOlt`, with OpenOLT firmware/plugin code used only to
interpret the associated axis, conversion, and capture metadata. Do not carry
reference implementation code or identifiers into the clean-room firmware;
the editor backend is also implemented from the approved format description
unless separate reuse rights for `ecusystems` are established. The pinned
J7ESA snapshot is
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f` (LGPL-3.0); the inspected
`ecusystems` snapshot is `389f0364c40521904e787035dd56fe792402b14f` and
contains the relevant `CtpMaps`, `CtpMapEditor`, and `CtpToOlt` projects. The
J7ESA license does not cover the separate `ecusystems` repository, which has
no repository-level license in that snapshot. Therefore, treat both as
format references and write the OpenJ7 format backend independently unless
separate permission/licensing for `ecusystems` code is established. Keep this
editor-format work separate from the firmware CleanRoom implementation and
do not carry reference-source code or identifiers into firmware or its
behavior specification.

Parser implementation sequence: first freeze and review the Phase 1
`j7-generator-spec.md` against ordinary CTP and OpenOLT fixtures; then
implement the bounded text `.lin` link
catalog and `.cte` indexed curve readers, keeping unverified binding/units
explicitly unknown; next build a shared CTM envelope reader that preserves
unrecognized records byte-for-byte; then implement and validate ordinary CTP
and OpenOLT CTM `.j7` reader/writer profiles independently against pinned
format references and CTPro/OpenOLT fixtures, including byte-exact round trips,
unknown-field preservation, and profile-specific lengths/checksum behavior;
then
add family-specific CTP record decoders for `.j5`, `.b54`, `.m54`, `.b7`, `.b79`, `.m7`, `.m76`,
`.vs5`, `.j4`, and `.gm1`. A common `CTM` prefix is not a license to share
extension-specific semantics. Enable BIN-bound migration only after each
format has its own positive fixture and matching-family/profile checks.

**Acceptance:** corpus inventory with a versioned parser-support matrix;
fixture-backed parser and migration tests for every claimed format; correct
map identity, dimensions, axis metadata, storage type, address binding, and
conversion where supported; explicit diagnostics for unknown/incomplete
records and unsupported files; and round-trip validation against copied
matching BIN/description pairs. The named `.j7`, `.j5`, `.b54`, and every other
calibration format established by the corpus matrix must each have an explicit
support status; recognition by extension alone is not support. Tests must use
checked-in local fixtures, not depend on the reference corpus path being
present at runtime.

The editor also needs a **Создать** workflow for selecting a firmware family
and build configuration. It may invoke firmware compilation only after the
corresponding real C509 target and profile options exist; the current host
calibration-model target is not firmware. Editor requirements for K-Line, RAM mode, wideband, and bench integration are maintained in the separate OpenJ7 Studio project.

The editor must also open verified dual-bank BIN packages with two independent
calibration trees, accept either two bank-specific A2Ls or an explicitly
selected shared A2L, compare corresponding map halves, and split a supported
combined BIN back into its original two BINs. Package boundaries must come
from a verified profile/layout, never an unvalidated size guess.

### 7. Add K-Line diagnostics and runtime RAM calibrations

Add a K-Line transport layer with separate, explicitly identified J7ESA and
OpenJ7 protocol implementations. Begin with ECU identification, supported
diagnostic values, and fault-code read/clear operations. For OpenJ7, implement
a firmware RAM-calibration layer: copy declared calibration blocks from
non-volatile memory into RAM during startup, route runtime calibration reads
through the active RAM image, and expose a verified read/write protocol so the
editor can inspect and change those values while the ECU is running. This is
distinct from uploading executable code into RAM. RAM edits must not silently
rewrite flash and are lost on reset unless the user explicitly invokes a
separately designed persistent-save operation.

Make live updates safe for concurrent control-loop reads: validate address
ranges, dimensions, raw value limits, and calibration identity; prevent
partially applied multi-byte or multi-cell updates (for example with a staging
buffer and atomic block swap or a bounded critical section); report the active
calibration revision; and define recovery for disconnect, timeout, reset, and
interrupted writes. Verify the ECU identity and every transfer. Do not reuse
or assume undocumented protocol steps across firmware families.

The repository contains `OltProtocol.doc` (also duplicated byte-for-byte in
`OltProtocol.zip`), which documents the OpenOLT engineering-protocol framing,
online/RAM-mode request, extended diagnostics, actuator control, and arbitrary
memory reads/writes. `14230-3n.zip` is a separate older KWP2000 base reference.
The OpenOLT client/plugin adds evidence for how the documented services are
used for single-table capture, but neither source defines the complete server
contract for every ECU revision. Keep the document/client discrepancies
(including write chunk size and transformation boundaries) explicit and
qualify them with fixtures or controlled traces. Use separate J7ESA,
OpenOLT-compatible, and native OpenJ7 protocol profiles; do not let the
reference plugin's single `0xFE00` table window reduce OpenJ7's multi-map/two-
bank capacity requirement. Use simulated adapters for host tests and
known-working ECUs on a controlled bench for protocol validation. Keep
executable RAM loading, live RAM-calibration editing, and flash programming as
three explicitly separate operations in both firmware and UI.

**Acceptance:** tested adapter discovery/connect/disconnect, ECU identity and
diagnostic reads; readback of startup-copied calibration blocks; live edits
verified in the ECU's active RAM image and observed by the running control
logic; proof that flash is unchanged by RAM edits; reset restores calibration
defaults from non-volatile memory; explicit persistent-save tests if that
separate feature is implemented. Failed or interrupted operations leave a
documented recovery path.

### 8. Add wideband lambda support

Add controller-specific inputs for the selected wideband lambda hardware.
Represent the connection, transfer curve, units, timestamp, validity, and
staleness explicitly. Make readings available to diagnostics and the future
bench without conflating lambda with AFR or assuming a fuel stoichiometric
ratio.

**Acceptance:** simulated and hardware tests cover valid readings, calibration,
disconnect, timeout, invalid sensor state, and stale-data indication. Exact
controller models and interface details are required before adding a hardware
driver.

### 9. Build the PC “brain in a box” test bench

Execution of the actual C509 BIN in a software emulator on the PC is mandatory.
Split the work into these cooperating levels:

1. An instruction-level C509 emulator that loads and executes the exact BIN,
   with the required timers, interrupts, ports, ADC and other used peripherals.
   A generic 8051 core alone is insufficient; model only C509 features used by
   the firmware, but validate their instruction timing and event ordering.
2. A sensor/plant harness that supplies crank/cam waveforms and controllable
   sensor readings to the emulated ECU and observes its outputs. A lightweight
   host model may additionally accelerate unit and scenario tests, but does
   not replace execution of the actual BIN.
3. Bench comparison against available working firmware and the physical ECU,
   using a documented hardware setup and safe dummy loads. Preserve the known-
   working firmware as a read-only baseline and record its identity and
   configuration for every comparison.

Provide controllable sensor inputs and faults, including wideband lambda,
crank/cam signal generation,
ignition-angle measurement, injector pulse-width measurement, and error
display/logging. Compare simulator outputs against independent expected
timelines and bench measurements. Use current-limited interfaces and dummy
loads for ECU outputs.

**Acceptance:** reproducible scenarios for normal operation, edge cases, and
sensor/output faults; timing tolerances documented; known differences between
the host model, C509 emulator, and physical ECU recorded. The emulator must
successfully run at least one known-working BIN before it is used to validate
an OpenJ7 BIN. The software emulator and a physical
controller-in-the-loop bench are separate validation levels.

The editor is the future bench front end. Reuse the same ECU/configuration and
sensor abstractions, but show simulated and physical K-Line sessions as
separate modes. Add concrete adapter and wideband-controller drivers only
after their exact models and host interfaces are selected.

## Immediate next work

The manifest can now be exported as an ASAP2 1.7.1 A2L file by
`tools/generate-a2l.ps1`. It validates the matching BIN and requires an
explicit ECU address base; the real external-flash mapping and independent
ASAP2 checker validation remain outstanding. The exporter currently consumes
the manifest rather than deriving metadata directly from C declarations.
The ASEM51 annotations and listing-to-JSON generator are legacy tooling and
are not prerequisites for OpenJ7 firmware or editor builds. A host-testable
RAM calibration pool now captures maps once and applies fully received
1..4-byte point edits atomically; `writev` can commit up to 32 staged bytes
across eight non-overlapping regions under one critical section/revision.
Target interrupt latency for this batch remains unmeasured. Its initial
cell-data budget
is 1 KiB: one 32x32 byte map or four 16x16 byte maps. Host tests exercise both
limits; the source compiles in Keil C51 and SDCC smoke checks. The pool is not
yet initialized from a C509 startup path or a bank-aware calibration catalog.
Host-testable grid and curve adapters now read active cells in one critical
section for bilinear and linear lookup; they are not yet called by an engine
control loop.
A map can declare a nonvolatile-source callback; the C509 code-space reader now
implements it for bounded copies from the currently selected 64 KiB bank, and
host tests verify fail-closed behavior without changing the destination. Keil
C51 and SDCC both compile the callback. It does not select or lock the physical
bank and has not yet been connected to startup; callers must keep `P6.0` stable
for the full copy. The board netlist now supports a two-bank 128 KiB byte-mode
layout, but physical-board identity, runtime bank-state synchronization, and
read behavior on hardware remain unverified.
An isolated missing-tooth synchronizer has synthetic host tests for 60-2 and
36-1 profiles, timer wrap, speed variation, and sync loss. A separate host-only
decoder for N regular teeth plus a midpoint extra tooth (including the proposed
36+1 profile) now has synthetic synchronization/loss tests and a four-sample
upper-median bootstrap that tolerates one long idle gap or the split-tooth+half-interval pair; its slot API
marks the intervening extra-tooth edge as having no normal slot. It is not
selected by a target build or validated against a real sensor waveform. Sensor
edges/polarity, reference angle, RPD profiles, cam phase, target timer hookup,
and output scheduling remain unimplemented or unvalidated on a bench.
The J7ESA compatibility model now decodes the `0x30` service frame and applies
the recovered `I`..`N`, `0x09`..`0x0D`, `0x0F`, `0x41`/`0x42`, and `q`/`r` state effects. The
baud-reload math is host-tested, and an isolated C509 SFR configurator
compiles with Keil C51. A minimal SFR-only image links to HEX, but the
installed evaluation linker is limited to 2 KiB of code and this is not an
OpenJ7 target; IRQ enabling remains separate until vectors and handlers exist.
The `q` command is confirmed to write the shared `0xF832` runtime lookup
selector, but selector names/application meaning and the `r` request's external
purpose/reply remain unknown. Remaining `0x30` subcommands and the OpenJ7
calibration-write protocol are incomplete. A local
`J72_ES_R11_124` Январь 7.2 schematic/netlist now maps C509 P3.0/RxD and
P3.1/TxD through a TLE6258 to connector XP1 pin 71; see
[`janvar72-board-evidence.md`](janvar72-board-evidence.md). This is a
revision-specific schematic path, not confirmation of a physical ECU's
revision or nominal baud. The `0x41`/`0x42` state mutations are host-modeled, but their
observed `0x87/0x70` reply is withheld because one checksummed byte is
stale/unspecified in the recovered path.

The implementation priority is: ПЦН by throttle and pressure; БЦН by throttle
and pressure; УОЗ and АЛФ by throttle and pressure; then idle mixture, ignition
angle, РХХ-position interpolators, angle interpolators, desired РХХ position,
and related idle calibrations. This is an implementation order, not a capture
priority or whitelist. At runtime the ECU may capture any supported selection
of declared maps that fits the verified on-chip RAM budget. Account for actual
cell widths, dimensions, metadata, control state, stack, and interpolation
workspace when calculating fit; the examples of one 32×32 or four 16×16 maps
are byte-map illustrations, not the final target capacity.

Firmware logic derived from J7ESA must be independently implemented from a
written behavioral specification and verified observations. Do not copy
disassembled code or binary routines. Use J7ESA evidence to recover concrete
SFR/peripheral use, pin roles, and communication framing; record confidence
and unresolved details before implementing each interface. The J5 schematic
in the reference folder is not a Январь 7.2 schematic and must not be used to
assign Январь 7.2 connector pins. A host-testable RAM pool does not prove
behavioral equivalence or target fit. The C509-L manual reports 3 KiB of
on-chip XRAM; external RAM is not part of the current hardware assumption.
Budget the calibration pool, runtime state, stack, and interpolation workspace
against the linker map. The `J72_ES_R11_124` netlist resolves the earlier
`BYTE#`/`A16` uncertainty: DD3 pins 47 (`BYTE#`) and 48 (`A16`) are on GND.
Together with the C509 `P6.0`-to-flash-`A15` connection, this supports a
candidate 128 KiB byte-mode layout addressable as two 64 KiB banks. The J7ESA
image toggles C509 SFR `P6.0` in several routines, consistent with that bank
select. The complete address mapping, executable/calibration bank roles,
matching physical board revision, and safe write behavior are still
unverified; do not implement Flash writes from this evidence alone. See
`janvar72-board-evidence.md` for the corrected netlist evidence and instruction
addresses. Host-testable code now covers the observed J7ESA frame
header/length/checksum behavior, `0x83/0x7F` and `0x84/0x70` response shapes,
the extended `I`..`N` byte read/acknowledge/write operations, and a separate
`0xEE`-prefixed auxiliary byte mode. The latter is not yet established as a
general extended diagnostic protocol: its trigger and application meaning
remain unresolved. The `q` selector's names/application meaning and the `r`
request's external purpose/reply remain unknown. This
code is not a K-Line driver or complete command implementation. The UART
register setup and C509-L baud formula are now recorded; the board oscillator
frequency, physical ECU revision, K-Line initialization timing, and bench
waveform remain unconfirmed. Next finish the
remaining command audit, then establish the SAF-C509 startup, linker map, vectors,
flash reads, and minimal hardware abstraction. Route calibration reads
through the pool only after the target memory budget is verified. Earlier
`.j7`/CTP experiments remain archived evidence only.

Trigger-input mapping now has a strong, not yet hardware-confirmed candidate.
The `J72_ES_R11_124` netlist routes XP1.79 through 22 kΩ to C509 P1.2/INT5; the
reference BIN byte at C509 INT5 vector `0x0063` is `RETI`; the `LJMP 0x0105`
is at INT6 vector `0x006B`. The SAF-C509-L manual maps INT6 to P1.3. A direct
byte check therefore corrects the earlier INT5 attribution. The ISR reads CC3
timing registers, updates an event index/state, starts/stops and samples Timer
0, and schedules multiple compare registers before `RETI`; its span is
`0x0105..0x061C` (about 1.3 KiB). The board maps P1.3 through net `P13` to R38
and DA1 pin 6, while XP1.79 reaches P1.2/INT5 and has no active ISR in this
reference. The gated P3.4/T0 path is a separate timing input candidate. Their
physical roles and fitted ECU revision remain unconfirmed. The ISR has not yet
been ported. Its full `0x0105..0x061C` instruction range is now exported from
the supplied BIN and byte-checked; the behavioral reconstruction and C509
integration remain open. P3.2/INT0 is unconnected. Keep host trigger decoding separate
until the INT6/T0 paths are ported/tested and the fitted ECU revision confirms
their connections. See `janvar72-board-evidence.md` for the evidence limits.
`janvar72-board-evidence.md` for the netlist mapping and evidence limits.

### Archived J7/CTP reverse-engineering evidence

A controlled CTP edit confirms the
J7ESA 32×32 pressure map at `0x9294` through two changed cells, but that address
is not present literally in the visible `.j7` descriptor. The descriptor's
axis/reference handles are not yet decoded as address links. A code-pointer
probe with unchanged J7 metadata showed that CTP marks the map unused when its
two `MOV DPTR` references are changed from `0x9294` to `0xA000`; restoring only
those four operand bytes restores the map and the changed cell reads `0.25`.
Moving either pointer alone leaves the map editable; in both cases it still
shows `0.25`. Saving an edited point from a one-pointer variant changed BIN
byte `0x92A3` (`0x20`→`0x40`) while the relocated copy at `0xA00F` stayed `0xC6`.
CTP also rewrote four tail bytes. This proves the map editor writes the fixed
original location and that CTP checks code use, but it does not distinguish
whether the address comes from J7 or a recognized BIN profile. Same-basename
`I203EK34` and `I204DM52` BIN/J7 samples were found, but those packaged BINs
begin with an `SMS-SoftJanvar72` wrapper and cannot be disassembled as raw
8051 images. A 64-KiB `i204dm52c.bin` raw image contains the internal ID
`I204DM52` and references `0x9294` as a 256-byte lookup table, but its pairing
with `I204DM52.j7` is unverified. CTPro rejected both the diagnostic raw pair
and a byte-for-byte copy of the packaged I204 pair with the same SD-data error;
discard those attempts as address-link evidence. Do not infer a J7ESA map link
from the shared numeric address. Continue static analysis against J7ESA and
require a separately confirmed, openable same-profile pair before another
cross-firmware CTP probe. A J7ESA-only test changed the pressure map's
`!003-5EF2-5EF4` handle to the already present `!003-6064-6066`; the map still
opened and its axes/surface appeared unchanged. The user then edited one cell
from `1.00` to `0.50` and saved a disposable copy. CTPro changed BIN byte
`0x9423` (`0x80`→`0x40`) inside the known map region `0x9294..0x9693`; the
changed J7 remained unchanged. This is strong evidence that `!003` does not
hold the map-cell address. The user then repeated the point edit with the
original BIN flags and original J7, producing `j7esa_v0.4.9_test2.bin`; it
changed `0x92A3` (`0x80`→`0x40`) plus the two tail/checksum bytes. The
substituted-handle run's pre-save BIN is byte-identical to the reference, and
comparing saved outputs leaves only the edited cell at `0x92A3` versus
`0x9423`; tail/checksum bytes match. This directly confirms that the
second-axis payload participates in coordinate-to-cell indexing, not just
display. Slider readouts were about 200 versus 197, so exact breakpoints and
row mapping remain to be decoded. The cell-data base is independently
confirmed as `0x9294`; the BIN/profile binding mechanism is still open.
Complete coordinate mapping and CTP round-trip checks before emitting new map
records.

The A2L/ASAP2 format is the selected calibration-description format for
OpenJ7, not merely a design reference. Its useful lesson is to
keep a calibration's memory address/layout, axes, and raw-to-physical
conversion separate in OpenJ7's manifest. The current schema-v1 already does
this for inline axes and linear scale/offset, but is not yet general enough for
shared/stored/computed axes or arbitrary record layouts. This conceptual model
does not decode `.j7`: the observed `!003` handle still does not behave like a
cell address, and the actual CTPro BIN-binding mechanism remains unknown. No
local A2L/AML samples were found in the OpenJ7 workspace. See the A2L comparison
in `j7-format-notes.md` and the official [ASAM MCD-2 MC overview](https://www.asam.net/standards/detail/mcd-2-mc/).

Static disassembly plus the J7ESA axis audit now distinguish these handles
from cell storage. `!001-613C-40` is associated with the map's first (RPM)
input axis; target code indexes a lookup at `0x613C`, traced in the J7ESA audit
as RPM-coordinate conversion. `!003-5EF2-5EF4` follows the pressure-axis
metadata; target code at `0xE250..0xE28F` uses those bytes while converting
pressure into a packed map coordinate. J7ES source comments corroborate the
same addresses as DAD quantization constants, but are not used to transfer
J7ES behavior. These are axis-conversion references, not the cell address. The
J7ESA idle-injection correction record also pairs its cycle-fill second axis
with `!004-6064-6066`; target code reads `0x6064..0x6066` through the same
minimum/step/coordinate pattern, matching the J7ES data comments for GBC
quantization. The combined-class diagnostic pair opened, but rendered an
incomplete RPM label sequence. Follow-up single-prefix tests showed that
`!001`→`!002` damages RPM labels, while `!003`→`!004` collapses the pressure
slider maximum from 1037 to 0. Together with the 16×16/32×32 descriptor pairs,
this supports separate resolution selectors for the two axes. The exact token
grammar remains open; see `j7-format-notes.md` for the controlled evidence
and limits.

The 16×16 and larger-grid J7 records also share a stable descriptor layout:
their first coordinate handle sits at title-relative `+0xB8`, and the second
at `+0x1B8`. The pressure pair changes prefixes `!002`/`!004` to `!001`/`!003`
when switching to the larger-grid record. In the throttle pair, only the RPM
prefix changes `!002`→`!001`; the throttle handle stays `!006-7208`. The
underlying coordinate-reference addresses are preserved. This is supported by
single-prefix CTPro probes on the 32×32 pressure map: changing `!001` to `!002`
damaged the RPM tick labels but preserved a pressure-slider endpoint of 1037;
changing `!003` to `!004` collapsed that endpoint to 0. The correctly paired
selectors for this 32×32 descriptor are therefore `!001` (first/RPM axis) and
`!003` (second/pressure axis); the `!002`/`!004` pair is not interchangeable
here. This strongly supports the hypothesis that these prefixes select
dimension-specific axis metadata, although it does not decode their general
schema or prove that every `!001`…`!004` occurrence follows the same rule.

The handle payload addresses remain axis-conversion references, not the
map-cell base. A change to the pressure payload alone preserved map display
and did not redirect an edited cell. The map data base is separately
confirmed as BIN `0x9294`. Keep axis metadata, cell address, and cell scaling
as independent fields in OpenJ7's manifest; do not serialize undocumented J7
prefixes as if they were BIN addresses.

The user then confirmed that the ordinary 16x16 pressure map in the
second-only pair still has a valid RPM axis and reaches pressure-slider value
1010. This map keeps its `!002` / `!004` selectors, whereas the 32x32 map in
that same pair has the deliberately altered `!004` selector and reaches 0.
This is a useful within-pair control for the dimension-specific selector
hypothesis; 1010 and 1037 remain raw UI endpoint observations, not decoded
physical pressure values.
