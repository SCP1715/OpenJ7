# INT6 handler reconstruction contract

This note records an independent behavioral specification for the next
OpenJ7 INT6 implementation step. It describes observed inputs, state changes,
and hardware writes only; it does not assign physical meanings to unnamed
state bytes or claim that the J7ESA handler has been ported.

Behavioral evidence is the supplied J7ESA v0.4.9 BIN, directly decoded at the
interrupt vector and handler entry. The vector at `0x006B` transfers to
`0x0105`. The nearby `build/reference/j7es.lst` file is a J7ES comparison
listing only; it is not treated as authority for J7ESA behavior. The behavior
below is a CleanRoom interpretation of the J7ESA BIN bytes and existing
evidence notes; reconstructed assembly is not an implementation source.

The previously missing entry range `0x0105..0x061C` has now been exported
directly from the supplied BIN with `tools/ghidra/Export8051Range.java`. The
listing contains 689 decoded instructions; every emitted instruction byte was
compared to the BIN at its address, with zero mismatches. The generated record
is `build-ghidra-int6-decomp/int6-reference-decompiled.txt`; its appended
Ghidra pseudocode is analysis evidence only. The binary SHA-256 matches the
reconstruction project's reference copy. This closes the disassembly-coverage
gap, not the behavioral-model or porting gap.

## Entry and phase-tracking prefix

At entry, the handler saves PSW, ACC, and B, selects register bank 3, then
checks internal bit `0x3B`. If set, it enters the shared scheduling path at
`0x00E0`. Otherwise it reads the 16-bit CC3 compare value (`CCL3:CCH3`) and
subtracts the prior compare value in `R3:R2`, low byte first. The modulo-16-bit
delta is retained as `R1:R0`.

If internal bit `0x31.1` is clear, the handler sets bit `0x35` and enters the
resynchronization path at `0x022E`; that path resets the phase byte at `0x05`,
clears bits `0x32` and `0x33`, masks CCEN to its low nibble, sets P4's high
nibble, then enables CCEN's high nibble before continuing.

When bit `0x31.1` is set, the handler compares the modulo delta with the
current interval in `R5:R4`, using half-interval checks and carry-sensitive
branches. Depending on the existing phase byte at `0x05`, this either advances
phase state, saves the latest CC3 value into `R3:R2`, or takes the same
resynchronization path. These comparisons are unsigned 16-bit operations with
wrap; reducing them to a signed timestamp comparison would not preserve the
observed behavior. The precise physical interpretation of the half-period
checks is not established.

The host model now separates the interval-dependent branch classification
from the earlier entry router. For phases 2 and 3 it measures the unsigned
distance from twice the interval, rejects intervals whose doubling overflows,
and preserves the distinct upper bound seen when the interval's high byte is
nonzero. The accepted window advances phase 2 to 3 only on the pre-double side;
on the post-double side it advances phase 3 to 4, while phase 2 returns to 2.
For phase 4, the model distinguishes the compare-event route, the tracking
route, and resynchronization using the observed carry boundaries. These are
raw branch outcomes, not a claim about physical crank angle. Host tests cover
both sides of each window boundary, high- and low-byte interval cases, zero,
and the doubling-overflow boundary. The SDCC C509 RAM smoke links and executes
representative phase-3 and phase-4 outcomes under the generic 8051 simulator;
Keil C51 compiles the classifier separately to keep it outside the 2-KiB
evaluation-link image. This classifier is not yet called by an ISR or by the
C509 SFR adapter.

## Event and compare path

The handler maintains event slot `R6` and a derived dispatch value `R7`.
Confirmed cases include:

| Raw condition | Observed operation |
| --- | --- |
| `R6 == 0x38` on the phase-advance path | Add `R5:R4` to CC3; enable CCEN bit 7; set P1.3; clear `IRCON0.5`; increment `R6`; set `R7=0x1B` |
| `R6 == 0x39` in the shared path | Add `R5:R4` to CC3; clear `IRCON0.5`; increment `R6`; set `R7=0x1C` |
| `R6 != 0x39` in that shared path | Clear bit `0x3B`; set CCEN bit 6 while clearing bits 6-7 first; increment `R6`; set `R7=0x1D` |
| `R6` advances through the observed regular range | Derive `R7` from the slot; at `0x1E`, wrap the slot and increment the 2-bit counter at `0x40` |
| `R6 == 0x3B` | Reset `R6` and `R7` to zero and run the P1.2/input-state branch |

A pure event-counter model now follows the phase-step handoff for the shared,
phase-4 initialization, and phase-4 compare paths. It covers the `0x38` special
event, regular `R6` advancement and `0x1E` rotation, `0x3B` input-branch
handoff, adjacent-slot resynchronization, and the shared `0x39` compare update.
Its result reports next `R6/R7`, selected raw flag changes, compare-enable
masks, P1.3 set, IRCON0.5 clear, and whether CC3 must add the interval. The
C509 adapter applies the scheduling effects and also accepts the state-only
phase-four reset route. For the narrowly validated resynchronization result it
selects the standard SFR map, applies the CMEN/P4 masks, then restores RMAP and
EAL. Generic simulation checks register writes and preservation but cannot
validate the C509 mapped-SFR behavior. The phase-advance
`PATH_ADVANCE` handoff now reaches the compare event model; other `SCHEDULE`
paths are rejected until their routing is evidenced. The SDCC software-vector
smoke executes this phase-to-event-to-SFR chain for `R6=0x38` and checks the
resulting register state, bank-3 register preservation, `RETI`, and the IDATA
ring after return. This is not a hardware interrupt edge or mapped-SFR
validation. The reset/input model
now also covers the `Hardware.5` gate, P1.2 versus the stored phase bit, the
`RAM_40` update, and conditional `RAM_22.4`/`RAM_26.6` changes. That pure
input-state operation does not itself apply peripheral resynchronization.
Host tests
exercise the slot boundaries and handoffs; SDCC's generic 8051 runtime smoke
checks register-level arithmetic, and Keil C51 compiles the adapter separately
from the restricted link image. This does not validate C509 mapped peripherals
or confirm end-to-end ISR behavior. A further pure model covers the common
state prefix from `0x02B4` through `0x02F6`: interval-dependent flag clearing,
the `R7`/`RAM_3C` gate, optional buffered-byte transfer, modulo-4 rotation
delta, Timer1 control, and capture-index advancement. It is still a state
transform only; a second model handles the `0x034F..0x036B` compare snapshot,
window rollover, and flag update. A CC1 capture planner now models the guarded
`0x02F9..0x034D` modulo-16-bit delta and ring-buffer destination/pointer
updates, returning the `0xF9DD` data address and `0xF9EB` pointer location
instead of writing memory. Odd input pointers are rejected because the
observed pointer advances in two-byte entries. The J7ESA listing mirrors this
ring in IDATA `0xB0..0xBD` and XRAM `0xF9DD..0xF9EA`; OpenJ7's C509 adapter now
uses XRAM as the sole ring storage and updates only the XRAM pointer at
`0xF9EB`, avoiding the legacy IDATA stack overlap. Its live C509 entry reads
`CCH3:CCL3`, computes the modulo delta from a caller-provided prior capture,
and applies the validated XDATA write. It also sets `RAM_28.6` and restores
EAL. SDCC's generic simulator checks the live-register read, a wraparound
write, rejects an invalid plan, and checks both enabled and disabled EAL
states. A persistent XDATA runtime context now retains phase, previous CC3,
event counters, flags, and caller-seeded scheduling inputs. The bank-3 C509
service reads live CC3 and builds the phase/event/CMU plan. Its current local
ordering applies event-counter effects first, then common-state and CC1 capture
operations, then CMU/P4 schedule writes, and commits persistent state last.
Resynchronization is applied as its own branch. The reference handler places
the Timer0/P1.5/knock route at `0x042B..0x046E`, before later scheduling work.
The C509 context service now applies the ignition-slot operation and dispatches
this Timer0/P1.5/knock route before rebuilding the CCU plan from the live
event-index/fraction bytes. Its ADC poll budget must be configured before the
service is entered; an ADC timeout is recorded but does not suppress the
remaining ignition scheduling. This advances the modeled ordering, but does
not complete the handler or make it a production ISR. The C509 smoke checks
the hardware adapters separately, while the software-vector path checks
selected SFR effects and committed state. The context now refreshes the
evidenced live state before each service: phase/flags, common IDATA fields,
scheduler pairs, P1.2, and TCON. OpenJ7 event counters remain in persistent
context rather than being sampled from register-bank storage inside a C
function. Startup can also seed the common
state directly from IDATA. `Hardware.5` and base-count/event-interval
calibrations remain caller-supplied because their runtime sources are not
established. The
vector bridge now snapshots bank-3 `R5:R4` on entry as the live interval,
passes it into the runtime context, and restores `R4:R5` before `RETI`; the
focused SDCC bridge fixture supplies a stub service boundary and checks the
captured interval, updated event registers, and restoration of `R4:R7`. It
does not execute the full runtime context; the full SDCC vector smoke still
overflows its internal return stack before reaching its assertions. This path
is still pending target integration and field-by-field validation. Full ISR
context handling and production-vector integration remain incomplete. The
event-runtime model now exposes separate prepare and schedule calls, so a
caller can insert ordered ISR stages before constructing compare actions. The
slot-publication helper maps its four consecutive bytes back to the two
event-index/fraction pairs at the selected RAM_10/12 or RAM_14/16 bank; a host
test composes this update between preparation and schedule planning. The
context service now uses separate prepare/schedule stages and inserts both the
ignition-slot update and Timer0/knock route before final schedule planning. The
`0x036C..0x03E0`
ignition-slot model now covers event-index
latching, slot-8 phase flags, the `0x18-RAM_7D` update, rotated lookup-byte
address, odd/even destination bank, and optional launch-offset wrapping. It
takes the four lookup bytes as inputs and does not yet read the live RAM table.
The C509 adapter now reads the four bytes from indirect IDATA, passes them
through a static XDATA workspace to the bank-3 pure model, then applies the
modeled IDATA and TCON writes. The static workspace makes this adapter
non-reentrant; it is intended for the single INT6 execution context. The SDCC
uCsim smoke checks both the lookup/destination path and the indirect IDATA
`0x90` write and guards the upper 16 IDATA bytes `0xF0..0xFF` against stack
writes. Keil C51 compiles the adapter. These isolated tests do not establish
complete ISR ordering, interrupt-nesting safety, or production-vector
integration.

The phase-tracking schedule tail at `0x05A2..0x05BD` programs the normal CMU
compare bank, not the RMAP-selected CC1 bank: it disables/reloads/enables CM6,
sets P4.6, then does the same for CM5/P4.5. A dedicated C509 adapter now
performs that pair while forcing `SYSCON.RMAP=0`, masking/restoring EAL, and
restoring the caller's RMAP bit. This is separate from
`openj7_ccu_compare_c509_*`, whose writes target CC1 channels with RMAP set.
The SDCC runtime smoke checks the CM5/CM6 bytes, enables, and P4 outputs with
RMAP initially clear, then separately checks restoration of RMAP=1 and EAL=0.
Keil compiles the adapter. The simulator does not model the alternate mapped
SFR bank or real compare timing, and this adapter is not yet called by a
production ISR.

The CC1 adapter now uses only the XDATA ring, so its target storage no longer
overlaps the hardware stack. SDCC's map declares a hardware-stack area from
`0x21` through `0xFF`; that linker reservation is not a measurement of runtime
stack depth. The C509 runtime smoke now fills a canary across all upper IDATA
`0x80..0xFF`, executes its current startup/RAM/Timer0/compare/INT6 model, CC1
adapter, and composed event-runtime path, then measures the highest modified
byte. In the generic 8051 simulator the current path reaches `0xC6`; the smoke
enforces a 16-byte minimum guard below the IDATA wrap boundary at `0xFF`. This
is a smoke-path watermark, not a bound for production ISR context, other call
paths, interrupt nesting, or the physical C509. The production ISR must still
be measured before use. An SDCC `--xstack` probe places paged XSTACK at
`0xF900` but still uses the hardware stack for return addresses and interrupt
pushes; it does not replace a measured worst-case hardware-stack budget.

The common path beginning at `0x02B4` updates additional raw state, Timer1
control, buffered data, and the CC1 event schedules. Its state-update prefix
through `0x02F6` now has a pure model; later CC1 scheduling and ISR context
save/restore are still not integrated.

The post-slot compare scheduler now consumes the live event index and raw
runtime arrays `RAM_10/12/14/16` plus adjacent fraction bytes `RAM_11/13/15/17`;
the four event indices are not fixed constants. It evaluates all four
comparisons in listing order and therefore preserves multiple matches. Its
ordered output actions include the per-pair channel choices, `RAM_90` mode,
`Options.5`, the `RAM_2A.2` gate, and the `RAM_68`-controlled P4.4..P4.7
changes. The `RAM_14`/channels 6-5 branch is not symmetric with the first
branch: `Options.5` set permits only mode 2/channel 5; with the option clear,
mode 0 selects channel 6 and mode 2 selects channel 5. It never schedules both
channels. The C509 adapter validates a whole plan before writing compare
registers and applies each P4 change after that action's compare writes.
Host tests exercise non-default and coincident runtime event values. This is
still a standalone planner/adapter pair: live ISR state acquisition, register
bank ownership, and execution under the real INT6 timing budget are unproven.

The compiler-specific INT6 declaration is now centralized as
`OPENJ7_INT6_ISR`: vector 13 with register bank 3 for both SDCC and Keil C51.
The minimal target smoke handler uses this declaration; SDCC emits the vector
at `0x006B`, and both target compiler checks accept the bank-qualified
declaration. The generic simulator now executes an `LCALL 0x006B`, verifies
that the probe ISR runs once, and returns through `RETI`. This exercises vector
dispatch and the generated ISR prologue/epilogue, but it is a software call,
not an emulated external interrupt edge. It does not validate C509 CCU state,
context completeness, or timing.

The target phase-to-event chain (`phase_step`, decision, entry, interval,
event counter, and C509 event adapter) is called from the bank-3 vector probe.
The tested case uses the documented `PATH_ADVANCE`/`R6=0x38` route and verifies
the modeled compare SFR effects. This remains a controlled software invocation;
it does not reproduce live register acquisition or the full handler context.

The phase, event-counter, and C509 event-adapter functions on this tested
chain now have an explicit bank-3 ABI. The probe ISR saves bank-3 `R7` to the
hardware stack, calls the phase-to-event chain, then restores it. The smoke
verifies the modeled transition, compare-register updates, preserved `R7`,
ISR return, and continued bank-0 execution in uCsim; Keil C51 compiles the
bank-qualified definitions. This checks the ABI for this chain only; other
scheduler modules, live-state acquisition, complete ISR context, and timing
remain unproven.

`openj7_int6_event_runtime_step` now composes the phase decision, event-counter
transition, and CCU event-plan builder for the supported scheduling route. Its
C509 apply adapter prevalidates the full plan, then applies the CC3/CCEN/IRCON
event-counter effects and the ordered CMU/P4 actions. Host tests cover a
phase-advance event through to a computed CM4 compare, the shared-path no-match
case, and the phase-gate reset result. The bank-3 software vector smoke also
executes this composed path and checks CC3, CCEN, IRCON, CM4, P4, and EAL in
uCsim; both Keil C51 and SDCC compile the new adapters. This still consumes an
explicit input snapshot rather than acquiring live ECU state, and does not
replace the production INT6 handler, complete phase/resynchronization output
integration, or real-target timing validation.

## Knock ADC path

The observed `0x0453..0x046A` path is modeled as a pure step. It runs only when
the raw `RAM_28.7` gate is set and event index `R7` equals 6, then sets
`RAM_28.3`, selects ADC channel 7, clears `ADDATL`, and computes the low knock
byte as `ADDATH - BASE_KNOCK`, saturating a borrow to zero. The equal-index
`CJNE` clears carry, and the intervening `SETB`, `MOV`, and `JB` operations do
not change it before `SUBB`; the target path therefore supplies carry-in zero.
The pure arithmetic helper retains explicit carry input for boundary testing,
while the C509 adapter now supplies zero. It starts conversion before polling
the ADC busy bit, matching the observed register order. OpenJ7 bounds that wait
with a caller-supplied poll budget and leaves the result unpublished on
timeout. Host tests cover gate/index skips and subtraction boundaries; the
SDCC/uCsim smoke checks channel/trigger writes and stuck-busy timeout behavior.
That simulator cannot validate C509 ADC timing or conversion results. The new
event router dispatches between the mutually exclusive Timer0 and P1.5/knock
paths and publishes successful ADC results, but it is not yet called by a
production ISR. The full SDCC/uCsim smoke executes both router branches after
moving its route-test stack to `SP=0xC3` and seeding IDATA indices `0x4C/0x72`
immediately beforehand. This ordering is test-fixture-specific: the earlier
composed smoke path uses the default IDATA stack and overwrites those low-IDATA
bytes. The host suite (44 tests), full C509 SDCC runtime smoke, and Keil C51
compile smoke all pass; none proves production ISR integration or physical
timing.

## Implementation constraints

- Keep a CleanRoom C model parameterized by raw register/state inputs; do not
  copy or transliterate the reconstructed instruction sequence.
- Preserve modulo-16-bit arithmetic, branch order, and the distinction between
  the resynchronization and phase-tracking paths.
- Do not enable the handler against physical P1.3/T0 signals until the fitted
  board revision and signal roles are confirmed. The schematic establishes
  connectivity candidates, not the sensor waveform or reference angle.
- Before target integration, add host tests for boundary deltas around zero,
  wraparound, interval half-points, each phase state, slot wrap, and all
  branches that update CCEN/P4/P1.3/IRCON0.5. Then test the C509 SFR adapter
  separately; generic 8051 simulation cannot validate paged CCU registers or
  external T0 counting.

The first CleanRoom C function models the gate-closed reset effects: phase
reset, bit updates, and the observed CMEN/P4 masks. A compiler-specific C509
adapter now updates OpenJ7-owned state and performs those SFR writes while
preserving `SYSCON.RMAP` and EAL; its SDCC runtime test checks both prior map
states. A separate pure entry router now covers shared-path bypass, modulo
CC3 delta calculation, the closed-gate resynchronization effect, phase 0/1
advance, the distinct phase-4 route, and routing the remaining phases to the
interval-analysis branch. A second pure function now models the interval
windows and phase 2/3/4 branch outcomes, including the carry-sensitive
boundaries. A small coordinator composes entry routing and interval
classification and returns the resulting raw phase/action without touching
hardware state. Host tests cover phase 2->3, 3->4, phase-4 outcomes, and the
shared-path bypass. SDCC's runtime smoke links and executes the coordinator on
the early-phase path; Keil C51 compiles the interval model without adding it
to the evaluation-limited link image. A pure phase-step wrapper now applies
the confirmed phase, previous-CC3, and RAM-flag updates and identifies the
handoff route; tests cover shared, reset, scheduler, phase-4 initialization,
compare, and tracking outcomes. SDCC executes the wrapper on a representative
early-phase input, and Keil C51 compiles it separately from the restricted
link image. It still does not read or write target RAM directly. The C state is deliberately not placed
at reference address `0x05`, which
aliases register-bank-0 `R5` and would collide with ordinary C compiler
register allocation unless the full program reserved that bank. Host tests
exercise wraparound, phase routing, and interval boundaries. Both target
compilers accept the helper, but the generic 8051 simulator does not model mapped
C509 SFRs, so it cannot verify the actual peripheral bank. Wiring the pure
phase step to live target state, applying its resynchronization/CCU outputs,
ISR context-save/restore, and production-vector integration are still absent;
no stand-testable OpenJ7 BIN exists yet.
