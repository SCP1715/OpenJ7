# Нерешённые вопросы спецификации

Текущий статус для NN1–NN3 см. в последнем source-first disposition:
[`oq-source-first-closures-2026-11-03.md`](oq-source-first-closures-2026-11-03.md).
Он supersedes более ранние строки `OPEN`/`PARTIAL` для перечисленных там OQ;
эти строки сохранены как история первоначальной недостающей проверки.


Реестр ведётся по обязательству реализации, а не по наличию похожей строки в
исходнике. Приоритет поведения — J7ESA, кроме явно заданных пользователем
исключений. Ни один вопрос ниже нельзя закрывать предположением из M86A.

## Журнал обращений к вспомогательному reconstructed-материалу

- 2026-10-31: из каталога OpenJ7 по ошибке выполнен рекурсивный `rg` с корнем
  `..`, который захватил соседний `j7esa-reconstruction` и вывел строки
  восстановленного листинга для поиска `code_C25E`/`code_DEBF`. Этот вывод
  исключён из доказательной базы и не используется для описания поведения.
  Последующий анализ ведётся по закреплённому Git-исходнику J7ESA, его
  воспроизводимому ASEM-листингу и BIN. Других намеренных обращений к
  reconstructed в рамках этой проверки не было.

Профиль тактирования: пользователь прямо подтвердил, что кварц с номиналом
`16 MHz` установлен во всех ЭБУ Январь 7.2. Типичный выводной корпус — HC-49S;
это не утверждение, что такой корпус применён на каждой ревизии. Базовый
профиль семейства использует `fOSC=16 MHz`; допуск кварца и фактическая частота
генерации конкретного экземпляра не измерялись. Публичный
форумный отчёт об измерении одного ЭБУ независимо согласуется с этим номиналом,
но не является основанием для семейного охвата: [измерение кварца на Январь
7.2](https://otomotiv-forum.com/threads/zavalil-blok-yanvar-7-2-po-neopytnosti.37082/).
Экспорт схемы R11/124 не содержит частоты BQ1, что ограничивает прямую
схемную проверку, но не отменяет подтверждённое пользователем наличие кварца
16 MHz на всех блоках семейства.
Официальный datasheet C509-L задаёт режимы и ограничения самого MCU, а не
комплектацию платы: [Infineon C509-L datasheet](https://www.infineon.com/assets/row/public/documents/10/57/infineon-d509-ds-v09-96-en.pdf?fileId=db3a304412b407950112b41a61ff2a6c).
Открытыми остаются привязка конкретной ревизии R11/124 к reference BIN,
фактические допуски/частота экземпляра и измерения аппаратных интервалов;
номинал 16 MHz для семейства к нерешённым вопросам не относится.

Correction to the startup portion of `OQ-RESET-005`: after enabling UART0
`ES0` at `0xBFF7` and `EX0/ET1/EX1`, source/listing gate `0x2094..0x20A4` calls
`SET_START_PSM` at `0x20A6` when `XDATA[0xF8C2] != 0x55` and (`RAM_22.6` or
`XDATA[0xF9C2].1`) is set. Earlier reset checks can produce either state bit:
invalid `IDATA[0xAB]` sentinel sets `F9C2.1`, while a retained-range checksum
mismatch sets `RAM_22.6`. The reset-started reference-BIN trace
`STARTUP-EAL-01` now confirms the route in Keil's C509-L default-input profile
without debugger state writes: at `0x20A6`, `F8C2=0x00`, `F9C2=0x02`,
`IDATA[0xAB]=0x00`, `SP=0xC3`, and `IEN0=0x1D`; at `0xADB9`, immediately after
the helper's `SETB EAL`, `SP=0xC5` and `IEN0=0x9D`. The first observed vector is
EX0 at `0x0003` with `SP=0xC7`, `IEN0=0xDD`, and stack bytes
`IDATA[0xC4..0xC7]=A9 20 BB AD`. They reconstruct caller return `0x20A9` and
interrupted PC `0xADBB`, proving that this EX0 entry occurs inside the active
`SET_START_PSM` loop between its WDT and SWDT service instructions. The result
establishes startup/ISR overlap for this simulator route, not the physical cause
of the P3.2 event or a general nesting maximum; `TCON=0x45` and `P3=0x39` were
sampled only at vector entry.

The separate checksum route is now also exercised by reset-started vector
`RESET-CHECKSUM-EAL-01`: at `PC=0x1951` the only debugger write is
`IDATA[0xAB]=0xA5`; the simulator's default XDATA state leaves the marker at
zero and produces `RAM_22.6=1` at the checksum branch while `F9C2.1=0`. It then
reaches the same `0x20A6` call and EX0-overlapping helper path. This isolates
the consumer gate from the invalid-sentinel case, but does not prove a natural
retained checksum, a preceding checksum writer, real XRAM retention, physical
interrupt cause, or a general stack maximum.

The complementary `RESET-CHECKSUM-MATCH-01` run seeds sentinel `0xA5` and
stored checksum `0x0001` while leaving the summed ranges untouched. It observes
the match branch at `0x1AC1` with `RAM_22.6=0`, bypasses the early helper at
`0x20A6`, and reaches the common `SETB EAL` at `0x212B` with `SP=0xC3` and
`IEN0=0x1D`. The first observed EX0 entry is then at `SP=0xC5`; stack bytes
`2D 21` reconstruct return PC `0x212D`, so this run does not include the live
startup-helper call frame present in the mismatch route. Both checksum probes
are controlled consumer-branch tests, not evidence that the real ECU naturally
publishes or retains the matching sum.

`SET_START_PSM` polls `USSM == PSM` twice, with a temperature-indexed `USSM`
update between the waits; it returns without clearing EAL, and the reset
mainline has no clear before common startup `0x212B`. Thus the early route opens
interrupts across startup work, apart from critical sections in any servicing
ISR. The source and pinned reference image contain the route bytes
(`12 AD AB` at `0x20A6`, `D2 AF` at `0xADB7`; reference HEX SHA-256
`E4BB92E8B7D09486CEFEAA3F4BCE2DF4970BAE14DBFBFA687F5561997DC8E920`). The
20-byte synchronous direct-call ceiling is only the foreground call-chain
component. The separate complete-CFG/priority audit gives a conditional
51-byte envelope for the pinned source/BIN profile. A reset-started 50M-state
Keil all-growth scan has now measured one default-input profile at `SP=0xD1`
(14 bytes above `0xC3`); it does not prove the global runtime maximum or validate
another board/build. Compare/capture pending state, configuration-specific
expansion and shared-state lifetimes remain unresolved.
An independent reset-started 50M all-growth scan with Keil `AIN0=5.0 V` also
observed `SP=0xD1` at the same Timer-1 instruction; its 20 endpoint fields match
the separate AIN0 control snapshot. The second observation narrows variation
between these two simulator profiles only; it does not close the global bound.
The source-wide `SP` scan finds exactly three assignments, all in `RESET_0` and
all loading `SP_VALUE=0xC3`; no runtime reassignment is present. This closes
pointer relocation, not the synchronous/nested stack high-water bound.

Further stack-path refinement: at the conditional Timer-1 call path `0x06B6`,
the local source depth is 11 bytes including the hardware frame (`SP=0xCE`).
With an enabled EX6 request pending while EAL is set, the priority profile
allows a nested EX6 frame and four register saves, reaching 17 bytes total
(`SP=0xD4`); EX6 does not re-enable EAL. This source-derived conditional path
is not a natural reference-BIN vector. The natural 50M scan `RESET-STACK-ALL-GROWTH-50M-01`
observes one bounded profile maximum of 14 bytes above initialized SP, but does
not resolve the deeper `0x06B6` call path or global worst case. A separate
reset-started, simulator-timed P1.3 pulse is accepted inside Timer-1: the
interrupted return address is `0x0658`, and after EX6's four saves the measured
`SP` is `0xD1` (14 bytes above `0xC3`). This confirms one timed nested path only;
it does not validate natural event cadence, every nesting window, or the global
high-water. The earlier 67-byte aggregate is
superseded by the reproducible 51-byte conservative priority-level envelope
for the pinned source/BIN profile; 67/108 B are not current alternative bounds.
The actual global runtime maximum and board applicability remain unmeasured.

Listing follow-up: a machine-code-row scan of the exact ASEM listing hash in
`docs/spec/reset-and-startup/SPEC.md` finds 28 emitted `SETB EAL` sites: 3 in
Timer 1, 10 in EX0, the later common startup enable at `0x212B`, and 14 further
routine-body sites (`0x2218`, `0x22E3`, `0x2330`, `0x30EE`, `0x3DED`, `0x3F15`, `0x4A69`,
`0xAB86`, `0xAD21`, `0xAD6F`, `0xADB7`, `0xB29D`, `0xB58A`, `0xB67E`). This
closes the named `SETB EAL` inventory for that build profile. Two more sets use
the bit alias `IEN0.7` (`0xE12B`, `0xE460`); a full state-writer census also
records 34 constant clears and a saved-state restore via `MOV EAL,C` at `0xDDA3`.
The `0xADB7` site is the conditional early startup enable described above. This
inventory alone does not establish natural reachability or caller depth. A
separate direct-CFG/priority audit gives a conditional 51-byte envelope for the
pinned profile; two reset-started 50M all-growth profiles and one timed nested
P1.3/EX6 profile observe at most `SP=0xD1` (14 bytes above `0xC3`). OQ-RESET-005
remains open for IDATA lifetimes, global stack bound, and board/build
applicability. The
separate
compile-time audit fixes the only source-tree macro value (`RAM_CAPTURE_SUPPORT=1`)
for the pinned source snapshot, but does not prove reference-BIN build provenance.

Address/length follow-up now identifies the mandatory post-write instruction at
all 30 `SETB EAL`/`SETB IEN0.7` sites and the `MOV EAL,C` restore. None of those
first instructions is a `PUSH` or `LCALL`, so the C509-L one-instruction
acceptance delay does not itself add a frame. This narrows one boundary only;
the separate 51-byte conditional envelope combines the pinned CFG and priority
maxima. One bounded reset-started profile now has an observed high-water; the
global runtime high-water and target margin remain unresolved.

The EAL-enabled address spans in Timer 1 and EX0 are now scanned separately:
the longest single contiguous span contains 83 EX0 machine `LCALL` sites (81
listed as `lcall`, two as `call`, all encoded as opcode `0x12`);
the other EX0 windows contain 0, 1, 2, or 6 call sites, and the Timer-1 windows
contain one call at `0x06B6` or none. No enabled span has a direct `PUSH` site.
The EX0 direct-callee audit bounds local synchronous growth to four bytes on
the deepest identified chain (`CALC_DAD_ADD_FIELD` → `MUL_R0R1_B`); the Timer-1
call reaches `INIT_RSV_BUF` through a tail jump and reaches three bytes including
its `DPSEL` push, in addition to the ISR entry frame. These local bounds exclude
nested higher-priority handlers.
The counts remain syntactic, not path execution counts. These local depth bounds
are supporting components, not replacements for the separate 51-byte
conditional static envelope. Natural reachability, full IDATA lifetimes,
measured runtime high-water and target margin remain open.

The C509-L priority mapping resolves `IP1=0x2C`/`IP0=0x34` statically:
enabled EX0 is level 0, UART0 and conditional COMSET level 1, Timer 1 and
conditional ECT1 level 2, and EX1/EX6 level 3. The maximum legal priority chain
is therefore one active handler per level; same-level sources cannot nest one
another. Four interrupt entries contribute at most eight hardware return-frame
bytes, or ten bytes including the still-live startup `LCALL` on the early EAL
route. This is only a priority-compatible frame count, not a path-sensitive
trace; the separate 51-byte envelope conservatively sums per-level maxima for
the pinned profile. Source enable/reachability and EAL windows still govern
whether that maximum occurs, while software saves/calls and live IDATA are
accounted only within the declared static scope. `TIMER1-07` establishes the forced local
sample→vector→foreground-clear order for the distinct bit `0x3F`; `TIMER1-08`
additionally isolates its ISR publisher using `RAM_67=0` and a debugger-only
flag clear. Natural entry and branch conditions, active-event collision
patterns, natural nesting and measured runtime stack high-water remain
unresolved. The separate 51-byte conditional static envelope covers the
pinned CFG and priority profile, but is not a runtime measurement. The C509-L
manual fixes the within-level polling order; which same-level requests can
naturally coincide on the supported image is still unmeasured.

Addendum to `OQ-RESET-003`/`OQ-RESET-008`: the direct-symbol census for
`MOD02_VAR05` maps bit `0x16` to `RAM_22.6` (`IDATA[0x22].6`) and enumerates
the checksum writer, `ADAPT_SSM` runtime clear, whole-byte zeroing sites,
direct tests and `RAM_22→RAM_5B` snapshot. A 51-site indirect-destination scan
finds no source-local pointer origin to this byte outside startup zero-fill;
the follow-on ISR crosswalk closes R0 preservation for the pinned source
configuration: foreground uses bank 0, EX0 bank 1, EX6 bank 3, and Timer 1
saves/restores bank-0 R0. Enabled ISR paths therefore do not redirect another
runtime indirect store to `IDATA[0x22]`. The generated bit index and semantic
matrix now enumerate direct writer/reader conditions for all eight bits,
including the no-setter result for bits 2 and 7; whole-byte writes and the
snapshot are included separately. This closes the pinned-source direct-operand
inventory, not natural reference-BIN reachability, physical meaning, other
build profiles, call order, full value lifetimes, or downstream consumers.
Details are in `docs/spec/reset-and-startup/SOURCE-CENSUS.md` and
`docs/spec/_generated/source-bit-xref.md`.

Lifecycle refinement for `MOD02_VAR05`: the sole `ADAPT_SSM` call is gated by
`CODE[0x5F00].0=0`; the routine's early returns can bypass the clear. Only when
execution reaches its final unsigned `RPM_XX` versus `XDATA[0xF847]` comparison
and finds `RPM_XX < threshold` does it clear `RAM_22.6`, after setting
`XDATA[0xFF57].0` and clearing `RAM_2C.2`. Equality or a greater RPM skips this
bit clear. This source predicate and store order are now in `SPEC-reset-007`;
the known startup propagation is through `CODE[0x60DA]` into the OR-accumulated
`XDATA[0xF4CA]` bit 6, and `code_DA23` can clear `XDATA[0xF4CA..0xF4D1]`.
Natural runtime arrival at the `ADAPT_SSM` tail, threshold units, semantic
meaning/external consumer of the status byte, and source/reference-BIN identity
remain open. No scenario status changes.

The same generated index now classifies `IDATA[0x23..0x24]`: 103 direct named
references, paired low/high range and noise states for the battery, intake and
coolant temperatures, first oxygen sensor, throttle, shared airflow/pressure
path, and knock-noise checks. Whole-byte initialization and mask/publication
aliases are separated from bit writers. This narrows the source ownership map;
sensor-specific contracts, natural BIN path coverage, runtime profile selection,
atomicity across all interrupt contexts, and physical signal meaning remain
open under `OQ-RESET-008`.

The same direct-operand index now classifies all 36 named bit references in
`IDATA[0x26]`: EX6 enable/activity and capture state, the foreground
capture-to-recovery handoff, the shared NB/WB lambda event gate, and the
high-speed-protocol request/receive gate. This narrows static ownership only;
macro/profile aliasing, natural reachability, simultaneous context access,
reference-BIN provenance, and the broader shared-state lifetime graph remain
open under `OQ-RESET-008`. No scenario state changes from this source-only map.

The direct bit map also covers all 38 `RAM_27` operands: film-model update
direction, the two-stage capture handshake and phase selector, a Timer-1
sampled-input counter latch, the `READ_DIAG_DA10` carry predicate, the
`LAUNCH_UOZ_OFFSET` enable, and a Timer-1-to-`DIAG_SSM` event latch. This is
not a natural-scheduling or profile-compatibility proof; the shared-state
lifetime graph and reference-image equivalence remain open under
`OQ-RESET-008`.

`RAM_28` adds 59 direct references across EX6/IE0 event handoff, ADC retry,
shared interrupt-to-caller retry, RPM-threshold, fan-hysteresis and HIP9011
configuration paths. These owners are now separately classified in reset
`SOURCE-CENSUS.md`. Cross-context race behavior, complete call reachability,
hardware qualification and reference-BIN provenance remain open under
`OQ-RESET-008`.

The `IDATA[0x2A]` map now distinguishes 66 direct bit references: startup and
full-exit state, a startup-fuel selector, capture-event propagation, the broad
operating-state gate, and the conditional fuel-pair selector. The source
crosswalk does not prove a natural start→run transition sequence, joint feature
activation, or the reference BIN's provenance. Those call/lifetime and
profile questions remain open under `OQ-RESET-008`.

The 87 direct `RAM_2B` references are now classified into distinct stop/recovery,
throttle-mode, ignition-threshold, fuel-cut, NB/WB adaptation, knock-zone,
adsorber-purge and learning-latch roles. The crosswalk records direct source
writers and consumers without merging these algorithms. Generated
`ram-pointer-table-audit.json` confirms that the `OLT_DIAG_REQUEST` lists at
`0xBB1E`, `0xBB7B` and `0xBBAA` byte-match the reference BIN and serialize the
whole byte through `SET_RPL_RAM_PTR`; startup zero-fills it before runtime
writers. Actual command reachability, profile selection, natural state-transition
order and cross-context lifetimes remain open under `OQ-RESET-008`.

The same source census now spells out both checksum-pair publication gates:
the power/engine-off route's `RAM_29.4`/`F87C` timer gate and `READ_ADC` versus
`CODE[0x60CA]`, plus the commanded-reset route through `RAM_2F.1`/`RAM_91.5`
and optional stepper wait. These close source control-flow questions only;
natural reference-image reachability and shutdown timing remain open. C509-L
internal XRAM is volatile: its contents are undefined after power-up, so the
specification does not assume checksum persistence across power loss.

Stack-analysis addendum for `OQ-RESET-005`: the generated direct-CFG audit
reports 13 bytes for the modeled reset-root candidate, 13 bytes for EX0
including its vector frame, and 11 bytes for Timer 1 including its frame. It
covers 17,099 decoded instructions / 198 inferred functions after the C509-L
vector-root correction. Infineon Table 13 places EX2 at `0x004B`; `0x0033` and
`0x003B` are not C509-L vector slots, and `0x0033` in this BIN is the ASCII `s`
inside `j7esa_v0.4.9`, not a computed EX2 jump. The previous incomplete-root
finding was therefore an indexing error, not an unresolved real EX2 handler.
The corrected direct-CFG report has no incomplete functions. These figures do not compose
interrupt nesting and are not feasible-path or runtime bounds. The 20-byte
ASEM estimate sums every `PUSH` site in a six-call chain, including mutually
exclusive branches, while the 13-byte report models stack deltas along
reference-BIN CFG paths. All six call instructions on the reported reset-root
candidate and its peak `PUSH` at `0xC04D` match the ASEM listing byte-for-byte;
the candidate is six return frames plus that one saved byte (`13 B`). The
crosswalk is recorded in `SOURCE-CENSUS.md`. This anchors call edges and the
peak instruction, not all function-body instructions or feasible branch
combinations. Preserve both figures until the full path and interrupt
composition are closed. The disassembly also has three
literal `SP=0xC3` writes, consistent with the pinned-source scan. The generated artifact and
method limitations are recorded in reset `SPEC.md` and `SOURCE-CENSUS.md`.

Follow-up for `OQ-RESET-005`: the same 198-function direct-root CFG has
`computed_control_flow=false` in every function, and no decoded
`JMP @A+DPTR` appears among its 17,099 instruction rows. This removes a known
computed-jump edge from the current reference-image stack model; it does not
close priority-compatible nesting, the shared mainline/ISR high-water,
source-to-image equivalence, or target stack margin.

The regenerated priority-level sum now combines the 13-byte reset-root maximum
with the largest complete ISR root at each configured C509-L level:
`13 + 13 (EX0) + 8 (UART0) + 11 (Timer 1) + 6 (EX6) = 51 B`. The modeled
window from `SP=0xC3` to `0xFF` is 60 B, leaving a 9-byte static candidate
margin for this reference BIN/profile. The sum deliberately combines
independently maximal branches and enable windows; it narrows the image-only
CFG estimate but does not qualify source/BIN identity, runtime high-water,
IDATA ownership or physical-target safety.

New reset-started vector `RESET-EAL-ROUTINE-3F15-01` resolves natural
reachability and local stack growth for the four-group `0x3F15` loop: all four
enable sites and the `0x3F20` exit were observed with `SP=0xC3`, no debugger
state writes, and all expected snapshots matched. The accepted trace is linked
to a Keil project whose target clock is explicitly `CLOCK(16000000)`; it
supersedes an earlier trace that had been associated with a 12-MHz project.
It does not exercise a natural interrupt during those windows. A separate
debugger-forced EX0 probe at the first enable observes a two-byte hardware
frame plus six-byte handler prologue (`SP: 0xC3→0xCB→0xC3`) and successful
`RETI`; the pending `IE0` flag is injected by changing `TCON=0x45` to `0x47`.
This bounds only that single ISR route in the simulator. OQ-RESET-005 remains
open for natural interrupt admission, composing the continuation/callees and
other eligible EAL windows with priority-compatible ISR depth, shared IDATA
lifetimes, and target stack margin.

Scope clarification for the upper-IDATA item in `OQ-RESET-005`: the pinned
source-side ordinary-overlay question is already closed by the complete
13,040-row direct-operand scan and all-122-site `@R0/@R1` crosswalk in
`SOURCE-CENSUS.md`. Runtime indirect targets are below `SP=0xC3`; the sole
`0xC4..0xFF` traversal is the EAL-disabled startup clear loop before runtime
stack use. Remaining uncertainty is whether the examined source/profile matches
the reference BIN and whether the static image candidate reflects the fitted
target; this is not an unexamined source alias in the pinned snapshot.

Reproducibility addendum (2026-10-31): `source_indirect_audit.py` now reruns
the complete `@R0/@R1` census against the 22-file pinned ASM closure and checks
the reviewed address ranges listed in its override manifest. The generated
report has 122 sites: 87 local literal targets, 35 reviewed-flow targets, zero
unresolved targets, and one startup-clear overlap with `0xC4..0xFF`. Three
regression tests cover 8-bit pointer wrap, label-boundary invalidation, and
classification of `MOVX` as XDATA. This makes the source-side address result
repeatable; the runtime lifetime and stack-high-water portions of this OQ stay
open.

The RAM-response serializer obtains IDATA targets indirectly from CODE lists,
so those targets are not part of the 122 `@R0/@R1` source operands above.
`ram_pointer_table_audit.py` now checks that path explicitly: all 7 helper
call-sites resolve to 6 NUL-terminated lists, every list matches the pinned
BIN, and the maximum listed address is `0xAF`; none reaches the active stack
window `0xC4..0xFF`. A regression test injects a synthetic `0xC4` entry and
confirms that the audit reports the overlap. This closes the response-list /
stack alias question for the pinned static call-sites only; it does not
establish atomicity of the returned snapshot, natural request reachability, or
behavior of another image or dynamic pointer source. Generated evidence is in
`docs/spec/_generated/ram-pointer-table-audit.md`.

Stack-specific comparison also examined the known source/BIN difference at
vector `0x0013`: pinned-source `IE1_0` has no `PUSH` or subroutine calls and
ends in `RETI`, so its 2-byte frame is below the 6-byte EX6 maximum at the same
priority level. This particular vector discrepancy does not enlarge the
51-byte static candidate; source/BIN identity elsewhere and target stack
high-water remain open.

### OQ-RESET-005 addendum: source-compiled stack comparison — 2026-10-31

`source_stack_audit.py` now compiles the pinned 24-file source closure into a
complete 64-KiB ASEM candidate, analyzes all 198 direct-CFG functions and 20
roots, and compares the result with the reference-BIN stack audit. Both produce
the same conservative 51-byte priority sum and 9-byte headroom; all 197 common
function IDs have identical peak depths, as do all 20 named roots. The only
root entry difference is EX1 (`0xBA42` source candidate vs `0x0013` reference
BIN), with two-byte hardware frames and no extra software stack use on either
path. This closes the specific source-build-vs-reference stack-depth mismatch
under the recorded CFG model; it does not close whole-image provenance, natural
interrupt admission, runtime high-water on an ECU, or the upper-IDATA
ownership/lifetime map. The generated inputs and hashes are in
`docs/spec/_generated/source-stack-audit.json`; the package and `SPEC-reset-007`
remain `PARTIAL`/`draft` until those separate contracts are resolved.

### OQ-RESET-005 addendum: bounded reset-started stack observation — 2026-11-01

`RESET-STACK-C04D-NATURAL-10M-CAP-01` records a reset-started,
no-debugger-write Keil C509-L run bounded at 10,000,000 CPU states, ending at
`PC=0xFF00ADBD`, `SP=0xC5`, `DPTR=0xF80A`, `IDATA[0x64..0x65]=00 7F`.
`RESET-STACK-C04D-NATURAL-50M-CAP-01` extends the same default-input profile to
50,000,000 states and repeats the endpoint: all 20 captured fields match,
including `PC=0xFF002E2F`, `SP=0xC3`, `DPTR=0xF804`, and
`IDATA[0x64..0x65]=58 58`. The candidate peak instruction at `0xC04D` was not
reached before either cap. This narrows one simulator route only: terminal
samples are not a continuous stack watermark and capped runs do not prove
global unreachability. Runtime high-water, alternate inputs/interrupt
admission, board margin, and shared-IDATA lifetimes remain open; no scenario
status is promoted. Measured records are in
`docs/spec/reset-and-startup/vectors.json`; the 50-million probe definition is
`docs/spec/reset-and-startup/probes/reset-stack-c04d-natural-50m-cap-scenario.json`.

### OQ-RESET-004 addendum: reset-started power-qualification endpoint — 2026-11-01

The companion measured vector `RESET-POWER-QUAL-NATURAL-50M-CAP-01` samples the
50-million-state reset-started default-input run at `PC=0xFF002E2F`, with
`XDATA[0xF804]=0x24`, `XDATA[0xF87C]=0x04`, and `IDATA[0x64]=0x58`. The
source/BIN crosswalk identifies this PC as the delay loop at `code_4287`; these
counters are consistent with the reset power-qualification retry path and show
why this default-input run does not test later foreground/stack paths. The
simulator's analog default is not a qualified battery voltage or ADC profile;
hardware threshold, wall-time and board behavior remain open. No scenario status
is promoted. The vector and input are recorded in
`docs/spec/reset-and-startup/vectors.json` and
`docs/spec/reset-and-startup/probes/reset-power-qual-natural-50m-scenario.json`.

### OQ-RESET-005 addendum: analog-stimulated Timer-1 latch route — 2026-11-01

With reset-started Keil VTREG `AIN0=5.0 V` and no debugger RAM/SFR/port writes,
the reference BIN reaches `PC=0x2130` before its `CLR bit 0x48` after
23,735,788 reported states. `IDATA[0x29]=0x01` and `SP=0xC3`; the preceding
`JNB bit 0x48` self-loop and the pinned Timer-1 `RAM_46` countdown/reload/latch
writer establish this selected simulator route. Repeating the checkpoint
matched all 19 captured fields and the trace-log hash. A separate 500M-state
profile repeated at `PC=0x212D` with the latch clear and did not reach `0xC04D`;
this is consistent with returning to the periodic wait, not a global
unreachability or stack-high-water proof. AIN0 is not a calibrated voltage or
identified physical pin. `SPEC-reset-007` and the package remain `draft` /
`PARTIAL`; scenario status is unchanged.

| ID | Module | Вопрос/недостающее свидетельство | Блокирует (tier) | Риск | План закрытия | Целевой этап |
|---|---|---|---|---|---|---|
| `OQ-DIAG-001` | `MOD07` | `DIAG-RX-02` остаётся неклассифицированным: endpoint `IDATA[0x29]=0x39`, `PC=0xFF002E2F` не раскрывает промежуточные переходы. `DIAG-FLOW-02` и `RESET-CHECKSUM-CMD-NATURAL-01` без debugger seed RAM/SFR показывают reset-started `0x81` session-open, затем активный `0x11` и естественное достижение checksum/watchdog tail; перед writer SLOG содержит пять байтов `81 F1 10 51 D3` с совпадающей суммой, а `IDATA[0x2F].1=1` на `0x45F1`. Это подтверждает completion/admission в одном reference-BIN/Keil-профиле, но не внешний протокол, физические интервалы, отрицательные кадры, чтение/запись или close/reconnect | Tier A: публичный диагностический контракт | high | Сохранить измеренный маршрут как ограниченный естественный reference-BIN oracle; снять close/reconnect и negative controls, определить соответствие публичному wire-профилю и измерить физические интервалы отдельно. Не считать VTREG byte arrival физическим UART timing | 1 |
| `OQ-DIAG-002` | `MOD07` | CLOSED 2026-11-03: парные reset-started Keil vectors меняют по одному поле заголовка, адреса и checksum; только valid control достигает `MOD00_FNCC84`/`0xCD0F` | Closed Tier A: invalid-frame admission boundary | closed with evidence | `OQ-DIAG-002-VALID-CHECKSUM-RESET-CONTROL-01` (2 tracepoints); `OQ-DIAG-002-INVALID-{HEADER,ADDRESS,CHECKSUM}-RESET-01` (0 tracepoints каждый) в `diagnostics/vectors.json`; все четыре использовали тот же BIN/project/VTREG schedule, без debugger RAM/SFR/port writes. Это только reference-BIN/Keil профиль, не физический UART timing и не wire-standard identification | 1 |
| `OQ-DIAG-003` | `MOD07` | Короткий кадр не достигает ветви «получено меньше объявленного»: естественная достижимость и timeout не установлены | Tier A: ошибка длины и таймаут | high | Проверить границу входного таймера и естественное восстановление; если недостижимо — зафиксировать доказательство и безопасное поведение | 1 |
| `OQ-DIAG-004` | `MOD07` | `DIAG-FLOW-02` фиксирует естественный в этом simulator profile ответ `83 F1 10 C1 6B 8F 3F` с совпадающей additive checksum. Новый `RESET-CHECKSUM-CMD-NATURAL-01` до writer отдельно фиксирует пятибайтовую последовательность `81 F1 10 51 D3`; сумма первых четырёх равна последнему байту `0xD3`, а `IDATA[0x2F].1` установлен на `0x45F1`. Два `00` в более позднем полном SLOG после reset не классифицированы. Внешнее значение ответа, другие ветви и wire timing не подтверждены | Tier A: ответы и совместимость клиента | high | Сопоставить оба выхода с ветвью/состоянием, снять close/reconnect и естественные negative controls; измерить inter-byte/wire timing отдельно от VTREG и установить профиль клиента по отдельному wire-oracle | 1 |
| `OQ-DIAG-005` | `MOD07` | Стандартный протокол Январь 7.2 и SMS_v3 не сведены к отдельным wire-контрактам с ошибками и восстановлением | Tier A: диагностика ПК/адаптера | high | Инвентаризировать доступные профили в источниках и получить отдельные reset-started пары/отрицательные тесты | 1 |
| `OQ-DIAG-006` | `MOD07` | Нет полной команды чтения/записи калибровки через RAM/OpenOLT, атомарности, конкурентного чтения и отката | Tier A: RAM-калибровки | high | Снять чтение, запись, сброс, чтение во время записи и отказ транзакции на BIN | 1 |

| `OQ-DIAG-007` | `MOD07` | Источник задаёт `CT1CON=0x43`/reload `0xFE0C`; C509-L manual согласует `ECT1=IEN3.3`, а mapped-SFR не содержит живого CT1 counter (CT1REL — только reload). Reset-started Keil-векторы `DIAG-INTERBYTE-02` наблюдают вход в `0x00DB` и инкремент; детальные скрипты `05/06` доходят до `0x28` и один из них фиксирует локальное отключение RX, но вариант `07` с иной частотой EVAL-запросов остаётся включённым на сопоставимых 46 000 шагах и позднее принимает второй байт. В edge-повторе `08` после наблюдённого timeout второй байт остаётся pending без продвижения RX-счётчика/буфера на окне 6 000 шагов. Replay `09` повторяет старые редкие измерения без расхождений в 72 EVAL-парах. Результат зависит от точного Keil command stream; физическая cadence, переносимая симуляторная задержка, полный re-arm, обслуживание внутри `SEND_RPL` и соответствие BIN установленной плате открыты | Tier A: CT1 progression and RX timeout/re-arm | high | Сохранить каждый command stream раздельно и не смешивать T-шаги со wall-time; выяснить причину расхождения на тех же бинарнике/проекте с идентичным расписанием запросов, затем получить matched ECU/плату для физического интервала и восстановления RX | 1 |
| `OQ-DIAG-008` | `MOD07` | Один reset-started RX-вектор содержит полный IDATA и заданный диапазон XDATA до/после; остальные RX/TX-сценарии не имеют таких снимков и ни один не фиксирует точный PC/циклы ISR для каждого byte-event | Tier A: полное закрытие ISR-контрактов | high | Расширить снимки на граничные RX/TX-сценарии и отдельно зафиксировать вход/выход ISR и timing в симуляторе | 1 |
| `OQ-DIAG-009` | `MOD07` | Дополнительный периодический телеметрийный путь: триггер, масштаб полей, checksum, интервал и парный ответ | Tier B: дополнительная телеметрия | med | Снять три и более периодических вызова с временными точками и TX | 3 |
| `OQ-DIAG-010` | `MOD07` | Физическая проверка выводов UART0, частоты генератора и фактической скорости линии относится к конкретной плате; цифровой UART-контракт прошивки описывается отдельно по source/BIN | Stage 5: аппаратная валидация, не блокирует логическую спецификацию Stage 2 | deferred | Stage 4 проверяет цифровой UART-путь в Keil Emulator; на Stage 5 сверить схему платы и измерить электрические уровни/скорость. Не выводить физические параметры из Keil timing | 3 |
| `OQ-DIAG-011` | `MOD07` | Сопоставление некоторых аппаратных регистров между моделями/ревизиями требует таблицы по конкретной схеме платы | Tier C: аппаратные варианты | low | Сопоставить только используемые SFR с выбранной ревизией; отразить неопределённость | 1 |
| `OQ-DIAG-013` | `MOD07` | CLOSED: source/BIN замыкает цифровую логику selector `0x72` → `MOD00_FNE853` → `MOD07_VAR20.bit7` → foreground gate `IDATA[0x2F].1` → `MOD07_VAR16.bit7` → альтернативная UART-ветвь. `DIAG-HSP-01..03` reset-started подтверждают setter/ответ для одного candidate-frame профиля; потребительские set/negative branches подтверждены отдельными seeded BIN probes. Естественное прохождение foreground handoff в одной сессии не доказано; назначение candidate bytes публичному протоколу и физические timing/baud не определяются этой логикой | Closed by source/BIN: внутренний цифровой контракт; публичный protocol identity и физическая квалификация не утверждаются | closed | `SPEC-diagnostics-009`; `j7es.asm:19042..19120, 12201..12215`; `j7es_hsp_f.asm:4..17`; listing PCs `DB4B`/`E853`; reset-started `DIAG-HSP-01..03`; seeded `RESET-HSP-MODE-CONSUME-*` | 1 |

### `OQ-DIAG-006` addendum: локальный RAM-write helper — 2026-11-01

`SPEC-diagnostics-010` теперь фиксирует локальный helper `MOD00_FNE727` (R3→XDATA `0xF832`) и byte-matched caller gate: `PROC_MSG_IOLI_NEW_CODES` вызывает его при внутреннем `R4=0x71` по `0xDB3E`, не изменяя R3 на этом маршруте. Есть три debugger-seeded reference-BIN vectors. Это не закрывает внешний ingress/командный формат RAM/OpenOLT, чтение, атомарность при работающем расчёте, rollback, естественную достижимость и отрицательные транзакции. `OQ-DIAG-006` остаётся Tier A и открытым; статус сценариев не повышен.

| `OQ-RESET-001` | `MOD02` | Reset-started synthetic `rwatch` path now checks both CRC branches with paired fixture: `01 23 45 67 89 AB CD E9` reaches cleanup with `PSW.C=0` and preserves all bytes; changing only `E9→E8` gives `PSW.C=1`, after which the caller clears all eight bytes before dispatch. Alternating stream yields `AA` and is also cleared. Forced probes confirm `D:0xF9=0x00/0x08` → `A=0x00/0x08` and `PSW.C=0/1`. This closes software CRC decision and caller cleanup at synthetic SFR-sample level, but not timed physical response. In the hash-pinned R11/124 netlist, P9.3/DD1 pin 77 is declared but absent from all net nodes; DD1 `/RESET`/pin 73 is on VCC. This export therefore does not establish a P9.3 signal route; fitted wiring, pull-up, ROM command compatibility, timing and other board revisions are unconfirmed | Tier A: reset/device compatibility | high | If matched board is available: check P9.3 presence/polarity, ROM command and signal intervals with a real compatible device; otherwise retain hardware mapping as explicit blocker and do not present SFR probe as electrical verification. Do not conflate 1-Wire with OpenOLT | 1 |
| `OQ-RESET-002` | `MOD02` | Для обоих предоставленных образов программное ветвление задано: `WDTS` (`IP0.6`) пропускает copy, а `OWDS` (`IP0.7`) не выбирается этим gate и очищается позднее полной записью `IP0`. `RESET-WDTS-GATE-01` проверяет WDTS после forced timeout; `RESET-OWDS-IGNORE-01` задаёт только OWDS и достигает copy endpoint. `DIAG-FLOW-02` дополнительно наблюдает `IP0=0x40` после естественного для симулятора active-session reset route и `IP0=0x34` после startup. Не установлены физический источник/удержание OWD на конкретной ревизии и наличие внешней XDATA памяти на плате; это не меняет описанный программный контракт точных образов | Tier C: аппаратная генерация reset-cause/внешняя память | med | Сохранить точное поведение reference BIN как нормативное; при стендовой квалификации определить fitted memory, PE/SWD stimulus и generation/clear OWD cause bit. Не переносить Keil VTREG/forced-timeout как электрический факт | 3 |
| `OQ-RESET-003` | `MOD02` | C509-L manual и source/BIN crosswalk определяют внутреннюю 3-КиБ XRAM `0xF400..0xFFFF` и её warm-reset/power-up границу; R11/124 не содержит отдельной SRAM. Reset-started `RESET-CHECKSUM-POWER-01` достигает первого writer и публикует `0x8001`; `RESET-CHECKSUM-CMD-NATURAL-01` без debugger seed проходит `0x81` → `0x11` → `0x45F1` → `0x462E`, публикует `F9B0=0x55`, checksum `0x82FE`, `WDTREL=0x7F` и доходит до WDTS reset dispatch `0xDF40/IP0=0x40`. В writer entry `IDATA[0x2F].1=1`; preceding five-byte SLOG `81 F1 10 51 D3` имеет совпадающую checksum. Это закрывает естественную reset-started достижимость второго writer и completion/admission gate только в конкретном BIN/Keil-profile; не определяет внешний wire protocol, физический timing или данные после power-up. Незакрытыми остаются естественные negative controls, close/reconnect, значение/version checksum data, downstream semantics, фактический power-fail trigger/timing, power-loss persistence и другие платы | Tier A: retained state/recovery | high | Сохранить route как измеренную границу simulator-profile; сопоставить data writers/readers и downstream semantics, не трактовать upper XDATA как NVM; проверить отрицательные/повторные сессии отдельно и квалифицировать power-fail timing/другие board profiles только на matched target | 1 |
| `OQ-RESET-004` | `MOD02` | All-source census closes five `WDTREL` stores (`0x80/0xE2/0x7F`), the single `PRSC=0xD5` write, and all 16 direct `WDT/SWDT` refresh pairs. The C509-L manual gives reset values `PRSC=0xD5` and `WDTREL=0x00`, plus PE/SWD hardware-start behavior; source software-start and WDTS paths are statically distinguished. Six hash-linked `WDT-01..06` vectors cover reload checkpoints, WDTS reset in C509-L, and seeded/forced software-reset tails; the new `RESET-CHECKSUM-CMD-NATURAL-01` independently reaches the command tail from reset through active-session UART VTREG input, observes `0x45F1→0x462E`, checksum `0x82FE`, `WDTREL=0x7F`, and WDTS dispatch at `0xDF40/IP0=0x40` without PC/RAM/SFR/port seeds. This is a simulator/image route, not physical timeout or margin evidence. A separate reset-started pair at `0xFF001C3D` asserts `IEN0=0x10`, `IEN1=0x40`, and `WDTREL=0xE2`; under the manual bit map this records `SWDT` start set and `WDT` refresh request clear in the selected default profile, not a timeout or margin measurement. Pinned-source cycle bounds now cover the low-voltage interval `0x41E9→0x4287` (≤62,175 cycles, <2.97% of `WDTREL=0x80`, only with the ADC-valid `fOSC≤8 MHz` profile), external-copy page-feed gap (≤3,339 cycles, <2.55% of reset-default window), reset one-wire acquisition (≤18,776 cycles, <14.33% of reset-default window), alternate CODE-ID copy/reset dispatch (≤164 cycles), and early initialization from `WDTREL=0x80` to `0xE2` (≤54,102 cycles, <2.59%). The baseline Январь 7.2 profile now uses `fOSC=16 MHz` per the user's family-wide confirmation; one public repair report independently corroborates a 16-MHz measurement on a single unit, and the C509-L datasheet specifies 16-MHz clock operation. The R11/124 netlist itself leaves BQ1's frequency/value blank, and exact board/reference-BIN pairing remains unverified. `ADCON1=0` selects `fADC=fOSC/4=4 MHz`, above the C509-L manual's 2-MHz ADC conversion-clock limit; timing derived from the `fOSC≤8 MHz` ADC-valid profile therefore does not qualify the baseline Январь 7.2 configuration. Repeat bodies in `code_59C2`, `code_ACBE`, `code_ACCF`, and `code_42DA` are locally bounded at 6/5/5/4 machine cycles, respectively; these bounds do not cover every exit path, ADC/`ENG_STOP` work, or the foreground pass. External-device presence/selection and overall source-to-image provenance remain unverified; all 16 refresh pairs have a byte-verified local crosswalk at actual ASEM PCs. Still open: board PE/SWD profile/natural startup mode, other feed intervals and exit paths, ADC conversion timing/results at nominal 16 MHz, and whole-system watchdog margin | Tier A: watchdog safety | high | Qualify PE/SWD/reset-start mode and overall source-to-image provenance; resolve the ADC clock/timing issue at nominal 16 MHz; bound remaining feed/exit paths under the selected C509 profile; then measure timeout and margin on a known-clock target | 1 |
| `OQ-RESET-005` | `MOD02` | CLOSED 2026-11-01: Tier-A статический контракт глубины стека и адресной изоляции RAM закрыт для закреплённых source/BIN-профилей. Открытые lifetime/precedence других shared-state переменных вынесены в `OQ-RESET-008/019`; решение 2026-11-02 переводит child `OQ-RESET-019` в Tier B на этап 2. Доказательства и ограничения записаны в closure addendum ниже. | Закрытый Tier A: stack/address isolation | low | Повторять только при изменении BIN, исходников или модели приоритетов. Runtime stack high-water/deadline отдельно ведётся как Tier B `OQ-RESET-016`; fitted-board applicability — как Tier C `OQ-RESET-017`; shared-state lifecycle — stage-2 Tier B `OQ-RESET-019`, `OQ-RESET-008` остаётся parent link. | 1 |
| `OQ-RESET-006` | `MOD02` | Exact reset-vector behavior is now reviewed for both supplied 64-KiB images: both enter `0x0013`, execute `RETI`, return to `0x08E9`, and retain sampled P4/compare-enable values. The second image differs from the primary BIN at only three offsets. Pinned source and one ASEM-51 expansion emit a different slot body; upstream history has no alternate source/build profile that explains it. The source-to-image provenance is unresolved, but the implementation contract for the two supplied binaries is unambiguous and recorded separately | Tier C: provenance beyond pinned BIN profile | low | Preserve the tested reference-BIN behavior. Reopen only if another target image/build profile is added; do not generalize this item to other variants | 3 |
| `OQ-RESET-007` | `MOD02` | CLOSED 2026-11-01 for the Tier-A software contract: startup setup, Timer-1 divider/reload and release, one-bit latch, foreground wait/admission/clear, `IDATA[0x4A]` consumer, and pre-/post-clear ISR interleavings are source-mapped and cross-checked against reference-BIN vectors `TIMER1-02`, `TIMER1-03`, `TIMER1-04`, `TIMER1-CADENCE-01`, and `TIMER1-11`. Residual natural cadence, lost-release frequency under workload, whole-pass duration and deadline are separated into Tier B `OQ-RESET-016`; no wall-time guarantee is inferred. | Tier A: scheduler/shared-state semantics | closed (software facet) | Reopen only if the pinned source/BIN contract changes or contradictory evidence appears. Keep runtime timing in `OQ-RESET-016` and fitted-board/clock applicability in `OQ-RESET-017`. | 1 |
| `OQ-RESET-008` | `MOD02` | Decomposed 2026-11-02 into the flat 69-row cell ledger `OQ-RESET-019` ([`shared-state-unresolved-cells.md`](reset-and-startup/shared-state-unresolved-cells.md)). Each row names the storage cell, aliases, mapped readers/writers, roots/handoff, and unresolved reset/init, lifetime, precedence, and transition facets. The parent is a tracking link, not an independent open item; these are ownership candidates, not 69 proven races. Prior source/BIN crosswalks remain valid but do not close the per-cell contracts. | Parent tracking link; child `OQ-RESET-019` is Tier B | documentation risk accepted by user for stage 2 | No separate closure required at package-2 exit; retain cross-reference and audit all `PARTIAL` scenarios after exit | 1 |
| `OQ-RESET-009` | `MOD02` | CLOSED for the package-2 software gate on 2026-11-02: the reset-root `MOD00_FNDF24` has 737/737 source-flow branch sites and 1,365/1,365 conditional edges scoped and measured; its eight sub-items are reviewed. `MOD00_FN08F1` and `MOD00_FNCB05` are reviewed with function-specific contracts, numbered algorithms, source/listing/BIN evidence, and 326/42 measured outcomes. This is local reference-image coverage, not whole-system natural reachability. Shared-state lifecycle remains separately accepted Tier B under `OQ-RESET-019`; natural IRQ gaps remain Tier B under `OQ-RESET-018`. | Closed Tier-A package gate | closed; residual risks tracked separately | Reopen only if pinned source/BIN evidence contradicts these contracts. `OQ-LINK-001` semantic linkage was closed 2026-11-03 after reaching 198/198; this does not change reset exit or the independent `0x0013` provenance record. The all-`PARTIAL` scenario audit is recorded in `scenario-status-audit-2026-10-28.md`; no scenario status is promoted by package closure alone. | 1 |
| `OQ-RESET-010` | `MOD02` | The pinned GitHub tree at `8d9a1a6` is hand-written assembly with no C source or build metadata; `C509.MCU` is missing. ASEM-51 V1.3 is used for a research crosswalk, but its 65,536-byte output differs from the reference at 5,740 offsets. Local Keil A51 8.2.7.0 is available; neither tool is tied to the release BIN. The assembler/build profile is unknown (not a C-compiler question). | Tier C: build provenance, not a firmware behavior contract | low | Keep toolchain provenance unknown. Another assembler is technically viable for this assembly, but accept it only after obtaining the device include/profile and reproducing the reference image or a byte-explained equivalent. Do not infer the original assembler from generic opcodes, syntax compatibility, or local installation. | 1 |
| `OQ-RESET-012` | `MOD02` | The source-defined marker-match path is bounded and locked in `SPEC-reset-019`: it skips local `R0=0xAB` and sentinel read, then executes `IDATA[R0]←0`. The C509-L User's Manual §4.4.4 (p. 4-15) documents XRAM retention across RESET while supply remains; §5.1 (p. 5-2) documents internal-RAM retention; the datasheet gives reset `PSW=00H` (bank 0). New unseeded-startup Keil sequence reaches marker publication (`F8C2=55`, `IDATA[0]=80`), issues commanded RESET, observes both retained at post-reset PC `1935`, and follows the marker-match branch to `1968`. A companion run captures `IDATA[0x80]=00`; a separate run seeds only that byte to `FF` after XRAM mapping and observes `FF→00` at the indirect store. This closes normal startup software prehistory and the dynamic R0 target for the reference BIN/Keil C509-L profile. Still unresolved: whether the fitted ECU's actual reset source and board-level supply sequence preserve the same state and reach this route. Simulator RESET is not a physical ECU test. Sources: [C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf), [C509-L datasheet, PSW reset value](https://www.infineon.com/assets/row/public/documents/10/57/infineon-d509-ds-v09-96-en.pdf?fileId=db3a304412b407950112b41a61ff2a6c) | Tier C: fitted-board reset/power applicability | medium | Keep the question open only for the physical ECU reset/power route; do not treat debugger sentinel injection as natural data. Validate against the exact ECU revision if hardware becomes available | 3 |
| `OQ-RESET-013` | `MOD02` | `SPEC-reset-036` specifies the reference-BIN compare-set ISR's four-phase arithmetic and output-bit writes; four full handler tests and four isolated probes close local behavior. The source/manual crosswalk now resolves Timer 2 to `fOSC/24`, nominally 1.5 µs/tick at the user-confirmed 16-MHz family clock. R11/124 netlist maps P5.1/P5.2 through TLE6240G IN2/IN3 and OUT2/OUT3 to XP1.10/XP1.46. Still open: natural `ICS` request generation/cadence and admission, actual pin waveform, connector-function confirmation, and fitted-board/reference-BIN pairing | Tier A: compare-set event and output integration | high | Validate natural IRQ/cadence in a matching simulator peripheral profile; verify the R11/124 route and signal function against the actual target/harness before treating it as an output contract. Keep forced-vector vectors separate from natural hardware evidence | 1 |
| `OQ-RESET-014` | `MOD02` | `SPEC-reset-037` specifies the bounded software path that acknowledges `IRCON1.4..7`, guards P4.4..P4.7, updates CM4..CM7 from the shared 16-bit dwell delta and chooses at most one channel in priority order. The producer and raw-to-nominal scale are now linked to the dwell lookup and Timer 2 `fOSC/24` basis. The R11/124 board crosswalk routes P4.4..P4.7 through DD7/R91..R94/VT1..VT4 to XP1.5/1/2/4; a separate 21124 connector table labels them coils 1–4. Still open: natural `0x0093` delivery/admission, pending-bit and pin timing, calibration-unit interpretation, spark/output behavior under load, and fitted-board/BIN matching | Tier A: compare-match event integration and output scheduling | high | Validate natural compare event/cadence in a matching simulator profile; verify board revision, harness pins, polarity, timing and safe state on an identified target. Keep debugger-forced ISR frames separate from natural IRQ/board evidence | 1 |

### OQ-RESET-014 addendum: reset-started interval publication — 2026-10-31

`RESET-NATURAL-COMPARE-INTERVAL-PUBLISH-01` reaches reference-BIN PCs
`0x3E1D` and `0x3E21` from reset with no RAM/SFR/port/analog debugger writes.
At the first checkpoint, bank-0 `R0:R1=0x03A6` while
`IDATA[0x44..0x45]=0`; after the adjacent low/high stores the pair is `0x03A6`.
Both snapshots show `IEN2=0` and `IRCON1=0`. This measures one natural
foreground publication in the Keil C509-L default-input profile at configured
`CLOCK(16000000)`; the four `STATES` between checkpoints are not wall time.
It does not establish natural compare-request coincidence/admission, dwell
calibration units, output timing, or ECU behavior. The mixed-generation read
remains a source-permitted window, not an observed event; no scenario status is
promoted and `OQ-RESET-014` remains open.

`RESET-NATURAL-COMPARE-INTERVAL-REPEAT-01` then observes two consecutive
producer passes in one reset-started, no-write session. Both publish `0x03A6`;
the pair remains `0x03A6` at the next entry. The approximate `STATES` delta
between the first publication and next entry is 29,191, not a wall-time value.
Across all four checkpoints `IEN2=0`, `IRCON1=0`, `CMEN=0`, `P4=0xFF`,
`T2CON=0x85`, and CM4–CM7 are zero. This confirms repeatability only in the
default no-crank simulator path. It does not establish compare-match timing,
event admission, the configured producer's dwell units, or ECU behavior; the
question remains open and no scenario status is promoted.

`RESET-NATURAL-COMPARE-INTERVAL-OUTPUTS-01` captures one point in that same
profile: `RPM_RT=0`, `XDATA[0xF978]=0x55`, lookup result
`XDATA[0xF84D]=0x59`, and `IDATA[0x44..0x45]=0x03A6`, consistent with
`floor(21×0x59/2)=934`. At `PC=0x3E21`, after the two IDATA stores,
`XDATA[0xFF58..0xFF59]` is still zero; by the next entry it contains `0x03A6`.
This measures separate publication of the RAM mirror for this trace. It does
not establish general lookup scaling, compare coincidence or ECU timing, so
the open question and scenario status remain unchanged.

Update to `OQ-RESET-005`: forced `STARTUP-EAL-NEST-01` reaches
EX0→UART0→Timer 1→EX1 in the reference-image simulator after debugger-seeding
RI0/TF1/IE1 and records vector-entry `SP=C7/CA/CC/CE`. EX1 transiently reaches
11 bytes above reset `C3`; after its return, Timer 1 resumes and six software
saves reach `SP=D2` (15 bytes) at `PC=0x062C`. UART0-vector stack bytes and
single-step checkpoints identify the earlier extra byte as EX0's first
`PUSH PSW` at `0x08F1`. The trace ends at the Timer-1 prologue: later calls,
EAL-enabled branches and nesting were not measured. This closes simulator
admission for one forced four-level sequence and documents one 15-byte
checkpoint, not natural event coincidence or the system stack maximum. Other
source/call/ISR paths, IDATA lifetimes, and target margin remain open.

Package-2 addendum (2026-10-29): the pinned active-source text census now
indexes 34 direct global-enable clears and 30 sets (including `EAL` and
`IEN0.7` aliases) across five included assembly units, plus the one-wire
reader's saved-bit restore. It distinguishes the long startup checksum mask, timer/ADC work,
compare-output windows and shared-state snapshots. This closes the direct
instruction inventory only; it does not prove the reference BIN follows these
paths, resolve whole-byte `IEN0` aliases, calculate an interrupt-off bound, or
finish the shared-state/call-stack graph. `OQ-RESET-005` and `OQ-RESET-008`
remain open.

Package-2 addendum (2026-10-31): the generated
[source/CFG RAM-owner audit](reset-and-startup/SOURCE-CENSUS.md#named-ram-operands-to-cfg-owner-candidates)
joins named operands to ASEM listing instructions and CFG owners only when the
reference-BIN instruction bytes match. It indexes 120 storage-byte candidates
and 1,801 named references: 1,763 direct and 38 macro-expanded references.
Exactly 1,790 have one CFG owner (1,752 direct and all 38 macro-expanded); nine
direct references remain ambiguous among candidate functions. Two further
direct instructions have exact ASEM/reference-BIN byte equality at `0xC03D` and
`0xD495`, but these PCs have no instruction owner in the reachable CFG. Thus
1,799 references have at least one byte-verified CFG candidate, while 1,790 have
a unique owner; the two residuals are CFG-coverage gaps, not byte mismatches. No
macro reference remains unmapped. Parsing
handles include-file ordinals, inline labels, and explicit macro-definition
entry labels. For 19 relocated macro bodies, mapping requires a matching
definition-entry label, expanded instruction, and reference-BIN bytes. For 15
direct references where an assembler-local label interrupts the source-label
context, function mapping remains restricted to the CFG function owning that
source label and requires exact statement and reference-byte matching.
Sixty-nine directly addressed lower-IDATA bytes (`0x00..0x7F`) have references
from both reset-root and interrupt-root functions. Direct operands in
`0x00..0x1F` address fixed bytes in the register-bank region; `PSW.RS` selects a
bank only for `R0..R7` register-mode operands, which this direct-operand audit
does not merge as aliases. All 69 cells have a static writer-to-reader root
pairing: 63 reset-writer/interrupt-reader and 33 interrupt-writer/reset-reader
(27 appear in both counts). Reader and writer roots are kept separate. This
narrows the static owner census but does not establish natural execution,
computed/indirect aliases, value lifetime, event overlap, atomicity, or runtime
ordering. These totals supersede the earlier 60-cell report: it incorrectly
excluded direct operands in `0x00..0x1F` on the assumption that `PSW.RS` changes
their direct byte address. The artifact is
[`source-ram-owner-audit.md`](_generated/source-ram-owner-audit.md);
`OQ-RESET-008` remains open and no scenario status changes. The detailed
site-by-site dispositions are recorded in the dated addenda below.

| `OQ-SENS-001` | `MOD03` | CLOSED 2026-11-03 for board-profile selection: user confirms no per-board silk-screen/revision matching is required; 21074 disables knock/phase inputs, and supported variants use build-time flags in `board-profile-requirements.md`. The R11/124 selector/net crosswalk remains schematic-specific and does not assign unverified vehicle sensors to connector pins | Closed Tier A: feature-profile selection | closed by user decision and documented profile matrix | No board photo or silk-screen is required. Stage 4 exercises digital input paths in Keil; actual transfer functions and fitted pin-level electrical behavior are Stage 5 qualification, not a board-variant specification blocker | 1 |
| `OQ-SENS-002` | `MOD03` | Нет полного обязательного input→raw→converted/filtered→validity/DTC→fallback/output contract; open/short/recovery behavior is not demonstrated | Tier A: signal validity and safe fallback | high | For each in-scope input, capture reset-started boundary, open/short and recovery traces with full relevant RAM/SFR/ports; follow each consumer and replacement value | 1 |
| `OQ-SENS-003` | `MOD03` | The C509-L manual confirms `BSY` is `ADCON0.4`, set at sample-phase start and cleared at conversion-phase completion; no natural trace bounds source busy-wait duration, and `fOSC`/prescaler-dependent wall time, event-time bit `0x43` producer timing, interrupt interaction and retry bound remain unresolved | Tier A: conversion liveness and ISR ownership | high | For each naturally reachable path, capture ADC start/completion and every `0x43` writer; exercise allowed interrupt timing and retry/no-retry branch behavior in C509-L, then bound the software loop count separately from the clock-dependent peripheral conversion time | 1 |
| `OQ-SENS-004` | `MOD03` | Source fixes the selector-1-triggered `F812==0x20` barrier, consumer gates/order and post-consumer sum clear; reset does not explicitly initialize this XDATA block, while natural cadence and reset-memory state are not established | Tier A: periodic acquisition semantics | high | Compare a reference reset with controlled nonzero `F812`/sum seeds against the naturally initialized simulator/target; capture two consecutive windows, gate states, timer events and the memory state before first acquisition | 1 |
| `OQ-SENS-005` | `MOD03` | Source now fixes the natural 32-sample selector-4 mean, coolant-table conversion, range/fallback branch and strict `F9C9` predicate; one reset-started profile reaches publication/latch. Full cadence, range boundary/recovery, all consumers of resulting `TWAT`, and any computed/generic `F9C8` reader remain open; source table annotation does not establish the fitted physical input | Tier A: accumulated measurement and consumer | high | On the reference image, vary selector-4 raw input across one complete window and `F873` around `CODE[0x60B5]`; hit lower/equal/upper raw boundaries, both fallback branches and valid recovery. Record `TWAT/F9C8`, range flags, `F9C9`, downstream consumers, and natural elapsed-time cadence; search/qualify computed or generic readers | 1 |
| `OQ-SENS-006` | `MOD03` | Wideband branch's 256-byte ADC request/table path is source-visible, but physical input, units and end-to-end `0xFF40` correction are unmeasured | Tier A: wideband correction input | high | Run the enabled reference profile from reset and follow measured AIN stimulus through raw sample, all table outputs, consumer, and correction; establish the physical input/profile separately | 1 |
| `OQ-SENS-007` | `MOD03` | ADC7 baseline clamp is measured only in an enabled test profile; its event-time residual conversion, natural cadence, lane identity and knock consumer are not joined | Tier A: knock-sample acquisition | high | In a supported profile, trace baseline initialization and each natural selector-6 event through residual pair, detector state and event consumer; compare default and enabled images | 1 |
| `OQ-SENS-008` | `MOD03` | Gated port snapshot writes P5 into `XDATA[0xF8B6]`, but the natural gate, diagnostic selector and downstream reader are not established; vehicle-speed input remains unlinked | Tier A: vehicle-state snapshot contract | high | Qualify gate producer and dispatcher selector from reset, trace the generic record consumer and separately test any P7.6 edge/counter path without assuming CHM semantics | 1 |
| `OQ-SENS-009` | `MOD03` | Selector-`0x59` branch is source-visible, but natural gate activation, physical input and downstream consumer of `XDATA[0xFF3F]` are unverified | Tier A: conditional auxiliary-input path | high | Capture a reset-started supported profile with the gate both closed and naturally open; measure the ADC input, table publication and every reader/effect of `0xFF3F` | 1 |
| `OQ-SENS-010` | `MOD03` | Pinned source fixes the reset sample, average `floor((sum+16)/32)`, adaptation order before range qualification, `max-min<=2`/strict-decrease gates, one-count mirror recovery, saturating low/high counters with persistence across direction changes and strict `>20` latches, fallback routing, and event-time `F98C` write suppression. One natural reset-started reference-BIN trace (`SENS-THROTTLE-RESET-LOW-BASELINE-01`) confirms the lower-valid-boundary average `0x0A` and joint `F827/F8B2=0x0B` update; all other throttle branches and fitted-sensor mapping remain unqualified | Tier A: throttle signal validity and fallback | high | Add reset-started and recurring-window vectors for reset raw values below/equal/above baseline and range; adaptation at/either side of width 2 and mirror equality; invalid average adaptation; raw average `09/0A/F9/FA`; counter 20/21, direction changes and saturation; baseline reset and normal/fallback outputs; event-time raw boundaries and unchanged `F98C` on rejection. Follow the resulting internal code into its consumer and keep physical connector/DTC mapping separate | 1 |
| `OQ-SENS-011` | `MOD03` | Source separates filtered diagnostics/`F978`, six-call raw qualification (`FA8D`/`RAM_29.4`), main stop/recovery sequence (`RAM_29.5`, `F87C`, `F804`, `60AA/60C9/A2B1`) and `PSM`/`F9C1` helper; local inequalities/state effects are mapped. The reference BIN fixes the `A2B1..A2D5` 37-byte read and both direct index writers clamp `direct[0x4E]` to `0..36`. Still absent: natural boundary vectors for each route, physical ADC transfer function/polarity, call cadence and elapsed-time proof, engineering axis/time unit for the indexed threshold table, output-to-board mapping and a reset-started lifecycle join among these paths | Tier A: supply input and stop/recovery state machines | high | On the exact reference image, separately capture reset and each reachable caller with raw selector-0 values `19/1A/1B`; prove filter boundaries `3C/3D/AD/AE`, 19th/20th debounce, and RPM `< / = / > 13`; then trace `FA8D` through calls 5/6/recovery, `F87C` across 60AA/60C9 and the `F804` 50-sample grouping, confirm all 37 indexed bytes against the pinned BIN and capture natural `direct[0x4E]` sequence, trace every `F9C1`/`PSM` read-write, `IDATA[0xAB]` and output register changes. Repeat only on a revision-matched board with measured analog scale, cadence and pin/net evidence before assigning volts, seconds or output meaning | 1 |
| `OQ-SENS-012` | `MOD03` | CLOSED 2026-11-03 for board-variant selection: the 21074 profile disables the absent phase-sensor input; other supported profiles select the applicable path at build time. Source defines the selector-3 recurrence, threshold, 51-pass latch and `F9C2` writes; only software reachability of an enabled profile remains Stage 4, while analog qualification is Stage 5 | Closed Tier A: phase-input feature selection; Stage-5 analog validation separate | closed for variant logic; no Tier-A OQ remains | Do not infer a phase sensor on 21074 or require a board photo. Stage 4 may validate raw threshold reachability/cadence in Keil on a profile that enables this input; Stage 5 qualifies the physical analog path. This does not reopen the build-time selection contract | 1 |
| `OQ-SENS-013` | `MOD03` | Matched-checkpoint reset-started reference-image sweeps correlate simulator AIN2 with `F5FF`/`FAA8`/`F811`; a second sweep co-drives aliased AIN2/AIN4. Source now specifies the conditional selector-2 caller, packed/raw forms, modulo half-step update, `F964` publication and threshold-state equation. The complete direct `RAM_28.3` role map is cross-referenced under `OQ-RESET-008`: generic/selector-2/Timer-1 paths consume invalidations; Timer-1, EX0 knock and EX0 throttle paths publish them. ASEM resolves the source helper labels to actual BIN PCs; eight single-step vectors cover clear/JBC and the two EX0 producer instructions. Natural collision/retry and correlation of the reset-started AIN sweep to this exact selector-2 caller remain unobserved. Still open: dynamic caller/path correlation, full ADC completion transaction, physical input, threshold scale and final consumer | Tier A: separate ADC conversion and state update | high | Correlate reset-started BIN path to selector-2 source call; capture `BSY`, both ADC bytes, `F5FF/FAA8/F811/F964`, all `RAM_28.3` set/check points and retry/no-retry branches; test threshold equalities and previous-state selection, then map input to a revision-matched analog schematic and identify the final table/output consumer | 1 |
| `OQ-CRANK-001` | `MOD04` | Reset-started profile does not yet prove the natural path that changes CCEN from the stable-startup value to the capture configuration, nor the first accepted edge/baseline for the supported ECU profile | Tier A: crank capture initialization | high | Capture CCEN, Timer 2, IEN0/IEN1, IRCON0, bank-3 bytes and phase from reset through first naturally delivered edge on a revision matched to the image | 1 |
| `OQ-CRANK-002` | `MOD04` | Stop/re-arm helper effects are source-derived only; retained phase/capture/interval, CMEN and compare values have not been observed across a natural engine stop/restart | Tier A: safe loss/recovery behavior | high | Find the natural stop and re-arm callers, then capture before/after state and first post-rearm event without assigning a physical output absent pin evidence | 1 |
| `OQ-CRANK-003` | `MOD04` | No supported tooth/wheel profile or reference-image-to-board revision is established; synthetic P1.3 pulses do not define crank or cam input timing | Tier A: supported synchronization stimulus | high | Match exact board and binary provenance, trace the conditioned input through safe simulator stimuli and obtain a justified supported input profile | 1 |
| `OQ-CRANK-004` | `MOD04` | Raw phase states and four slot pairs have no calibrated phase→angle/TDC conversion or complete natural producer→consumer lineage | Tier A: angle/event contract | high | Join natural interval/state transitions to record generation, slot publication and scheduler reads with independent input perturbations; retain unknown units until proven | 1 |
| `OQ-CRANK-005` | `MOD04` | Source repeats the exact compare formula for all four pair slots; 20 seeded reference-BIN vectors cover five arithmetic boundaries on each route, and eight more cover both `Options.5` destinations, valid/invalid `IDATA[0x90]` values and `0x2A.2` blocking for the gated pairs. Active compare bank, channel-to-cylinder/connector mapping and loaded electrical effect remain incomplete | Tier A: ignition/injection event outputs | high | Capture active RMAP/compare bank on a profile-matched natural run; correlate each compare event to verified board nets/driver outputs and safe load response | 1 |
| `OQ-CRANK-006` | `MOD04` | Source shows multiple interval-baseline refresh routes but not every route's natural execution or post-refresh behavior | Tier A: phase/resynchronization transitions | high | Use reset-started controlled natural sequences to reach each refresh route and record CC3, delta, old/new baseline, phase and slot at every transition | 1 |
| `OQ-CRANK-007` | `MOD04` | Timer 2 overflow/wrap behavior is only described in counts. The family nominal is `fOSC=16 MHz` by owner confirmation, but unit tolerance/actual frequency, exact board-to-image pairing and physical cadence are unmeasured | Tier A: timer event timing | high | Derive the nominal period from the C509-L clock formula at 16 MHz; test wrap and interrupt latency in the matching simulator profile, then measure a safe captured period on the matched board if implementation requires tighter physical timing | 1 |
| `OQ-CRANK-008` | `MOD04` | Exact-symbol writes to shared direct byte `0x62` are inventoried; route `0x3BFC..0x3DF7` has a final explicit write at `0x3D56`, but natural writer precedence/call order remains unresolved. For the separate upper-IDATA buffer, source analysis bounds the producer to four records of four bytes, proves the EX6 index permutation and its two four-byte destinations, and the reset-started `RESET-EAL-ROUTINE-3F15-01` trace observes all four records being written. Still open are natural EX6 consumption of each index relative to publication, generation coherence across the full buffer, and the physical meaning/scale of record bytes | Tier A: parameter generation/publication | high | Record reset/mainline and EX6 ordering across the inter-record EAL windows; exercise each selector on the reference BIN and compare the consumer outputs with independently varied producer inputs; keep byte-`0x62` precedence as a separate measured question | 1 |
| `OQ-LOAD-001` | `MOD05` | Source задаёт selector, coordinate bytes и RAM-overlay predicate для двух базовых карт, но естественная конфигурация reference BIN и natural caller inputs не подтверждены | Tier A: выбор базовой карты | high | Сопоставить BIN/descriptor profile и configuration byte, затем снять reset-started оба естественных selector-маршрута с координатами и результатом чтения; отдельно проверить `XDATA[0xF832]` | 1 |
| `OQ-LOAD-002` | `MOD05` | CLOSED 2026-11-03: pressure-map helper `MOD00_FNB00A` по адресу `0xB00A`, таблица `MOD05_TBL03` (`CODE 0x99A7..0x9AA6`), row-major 16×16, Q4 bilinear `/256`; измерены независимые x/y доли, смешанная сумма и последняя валидная interpolation позиция | Closed Tier A: pressure base-fill lookup | closed with evidence | Шесть reference-BIN vectors `OQ-LOAD-002-PRESSURE-{EXACT,X-FRACTION,Y-FRACTION,BILINEAR,MAX-EXACT,MAX-INTERPOLATED}-01` в `docs/spec/load-fuel/vectors.json`; все snapshot checks совпали. Natural selector/caller остаются отдельными `OQ-LOAD-001/004`, физические шкалы — `OQ-LOAD-003` | 1 |
| `OQ-LOAD-003` | `MOD05` | Физические шкалы и порядок осей throttle-derived/pressure/RPM, `IDATA[0x55]` и `IDATA[0x65]` не установлены; `.j7` labels не заменяют измерение runtime-кода | Tier A: координаты и калибровочные единицы | high | Сопоставить descriptor и source addresses, затем выполнить reset-started single-input sweeps на BIN; внешние единицы оставить неизвестными без board/profile calibration | 1 |
| `OQ-LOAD-004` | `MOD05` | Несколько producer-путей публикуют `XDATA[0xF82E..0xF82F]`; естественный writer precedence и same-cycle связь с fuel consumer неизвестны | Tier A: load-to-fuel dataflow | high | Снять reset-started writer timestamps/value, затем независимо возмутить выбранную base-map ячейку и один producer-state и проследить значение до duration consumer | 1 |
| `OQ-LOAD-005` | `MOD05` | CLOSED 2026-11-03: all three reference readers now have measured exact/fractional/interpolated vectors plus last-safe four-neighbor accesses; Q4 weighted sums use floor(`/256`) | Closed Tier A: interpolation arithmetic and read bounds | closed with evidence | `MOD00_FNB00A` six 16×16 vectors in `load-fuel/vectors.json`; `MOD00_FNADD4` five 32×16 vectors including `OQ-LOAD-005-32X16-LAST-SAFE-INTERPOLATION-01` ending at `CODE 0x7EF6`; `MOD00_FNAE05` six 32×32 vectors including `OQ-LOAD-005-32X32-LAST-SAFE-INTERPOLATION-01` ending at diagnostic window `CODE 0x6503`. Every expected snapshot/branch check matches. Caller coordinate validity and physical units remain in OQ-LOAD-001/003 | 1 |
| `OQ-LOAD-006` | `MOD05` | Естественные gates и lifetime throttle-history, transient enrichment/leaning, pressure addition и температурного filter state не сведены в один цикл | Tier A: transient and temperature corrections | high | От reset фиксировать предыдущее/текущее состояние, selector bits, все входные пары и выходные пары на одном профиле; менять по одному фактору | 1 |
| `OQ-LOAD-007` | `MOD05` | Выбранная карта/поправки ещё не связаны динамической трассой с рассчитанной длительностью впрыска, compare event и физическим выходом | Tier A: fuel request consumer | high | Соединить `MOD05` producer capture с пакетом MOD06 на reset-started profile; независимо менять map cell и downstream gates, не приписывая байту карты единицы топлива | 1 |
| `OQ-LOAD-008` | `MOD05` | Владение MDU-регистрами `MD0..MD5`, окна отключения прерываний, interrupt interference и worst-case execution time для умножений/делений не полностью аудированы | Tier A: arithmetic integrity and schedulability | high | Составить общий ISR/mainline read-write/live-range matrix, измерить критические окна и максимальное число состояний на ветвях C509-L; затем сопоставить с watchdog/deadline из MOD02 | 1 |
| `OQ-INJ-001` | `MOD06` | CLOSED source-first 2026-11-11: `IE0 → IE0_0` пересчитывает/ограничивает `F837`, выбирает `FAA3/FAA4`, применяет transient-пары в установленном порядке и публикует `FF51..FF52 → F841..F842`; все прямые обращения `F837` в pinned `.asm` инвентаризированы | Закрыт по исходнику: вычислительный маршрут и границы ветвей; атомарность snapshot общих transient-пар не заявляется | closed (logic) | Сверка: `injection-ignition/SOURCE-CENSUS.md`, “Source-first closure of the MOD06 consumer path”; software cadence и compare events проверяются в Stage 4, электрическое действие выходов — в Stage 5. Это не блокирует локальный контракт | 2 |
| `OQ-INJ-002` | `MOD06` | Source oracle определяет `floor(16P/12) mod 65536`, но операция не измерена на BIN; наследуемый `RMAP`, активная compare bank и фактический low-byte preload требуют подтверждения модели | Accepted Tier B: compare handoff probe, этап 2 (решение пользователя 2026-11-03) | medium | На этапе 2 проверить граничные `P` и снять MDU, CMEN, RMAP, CCL1/CCH1; не выводить аппаратный output из локального расчёта | 2 |
| `OQ-INJ-003` | `MOD06` | CLOSED source-first 2026-11-11 for firmware logic: normal/selective `IE0_0` routes, common `RESET_0` route, direct `ENG_STOP` callers and ADC-gated `code_B304` effects/caller mapped; the `code_D098` IDA xref is not a call in the current listing | Закрыта полнота source-defined routes и локальных side effects; естественный первый compare после re-arm остаётся отдельным E2E-сценарием Stage 4; каналы остаются scheduler indices | closed (logic) | Доказательства: `injection-ignition/SPEC.md` (`SPEC-inj-003..004`), `crank-sync/SPEC.md` (`SPEC-crank-005`) и `SOURCE-CENSUS.md`; physical pin/driver qualification — отдельная граница Stage 5 | 2 |
| `OQ-IGN-001` | `MOD06` | Нормальная/аварийная карты, idle correction и dwell selection не связаны reset-started трассой с фазовыми слотами; градусы, время и channel→coil не квалифицированы | Accepted Tier B: ignition integration, этап 2 (решение пользователя 2026-11-03) | medium | На этапе 2 захватить map/correction/dwell/crank→slot→compare route; оставлять байтовые/счётные единицы до калибровки | 2 |
| `OQ-START-001` | `MOD08` | CLOSED source-first 2026-11-11: оба порядка lookup и writers gates `.6/.5/.1` прослежены; `TWAT` получает ADC4→`CODE[0x6104]` либо range fallback `CODE[0x7EF7]`; `F887:F888` формируются как `min(36,floor(TWAT/5))` и `(TWAT mod 5)×51`, `F8AF=min(RPM,31)`, `F89E` — saturating counter; обе ветви связаны через `IE0_0:0x20C5` с `FF51:FF52`, `F841:F842` и compare scheduling | Tier A: source-defined start-fuel dataflow | closed (logic) | Доказательства: `start-idle/SPEC.md`, `start-idle/SOURCE-CENSUS.md`, pinned `source/j7es.asm`; reset-started проверка естественного выбора профиля и физическая калибровка остаются отдельной валидацией, не блокером спецификации | 1 |
| `OQ-START-002` | `MOD08` | CLOSED source-first 2026-11-11: reset sets gate `.3`; `RPM_XX` is compared with `.j7` *Обороты полного выхода из режима пуска* (`0x8A99 + TWAT_RT`), then with *Обороты начала выхода из режима пуска* (`0x605A`); reaching the coolant threshold clears `.3/.1` and skips table loads. Below it, `.j7` *УОЗ на пуске* (`0x71A0`) and *Положение РХХ при пуске* (`0x6AA1`) are independently loaded unless runtime override markers `DEV_FLAGS.2` / `DEV_FLAGS.5` preserve explicit `UOZXX_1` / `USSM` values | Tier A: start-to-run transition logic | closed (logic) | Evidence: `start-idle/SPEC.md`, `SOURCE-CENSUS.md`, pinned `source/j7es.asm` (`0x4369`, `0x4536..0x4593`, `code_E6B5`, `code_E2D3`) and hash-verified `.j7` crosswalk. Remaining calibration scale/output mapping is explicitly not inferred | 1 |
| `OQ-IDLE-001` | `MOD08` | Target surface, corrections и caller bounds source-mapped, но текущая natural caller на образе не доказана; один reconstructed caller не считается эквивалентным | Tier A: idle target | high | Найти reset-started caller на закреплённом BIN, раздельно изменить target cell, throttle/coolant coordinates и bounds; проверить значение до и после фильтра в приводном пути | 1 |
| `OQ-IDLE-002` | `MOD08` | Регуляторные numeric intermediates, retained-state precedence и выходные clamps не имеют reference-BIN vectors | Tier A: idle controller | high | Выполнить seeded byte-level boundary matrix по обоим state branches, deadband, integral pair, coefficient indexes, lower-air gate/sign early return и clamp priorities | 1 |
| `OQ-IDLE-003` | `MOD08` | `XDATA[0xFF48]` остаётся raw sample без подтверждённой физической шкалы/producer; естественная cadence adaptation и 0x80 retained-window boundary не наблюдались | Tier A: idle adaptation | high | Сначала трассировать natural writer/caller; затем измерить 127/128/129 и wrap cases при постоянных/изменяемых samples, включая gate set exactly at equality | 1 |
| `OQ-IDLE-004` | `MOD08` | P6.1/P6.2 фазы связаны только с кандидатной схемной цепью; точная ревизия платы, драйверная нагрузка, полярность и интервал шага не квалифицированы | Tier A: idle actuator | high | Сопоставить BIN с ревизией платы и компонентом драйвера; затем сопоставить каждый заданный шаг/interval с pin trace на безопасной нагрузке | 1 |
| `OQ-LAMBDA-001` | `MOD09` | Узкополосный call-site gate документирован по исходнику, но активный профиль, естественное достижение совместной маски и поведение каждого blocker на BIN не квалифицированы | Tier A: feedback enable | high | С reset отдельно менять входы, пороги и status producers; снять каждую граничную пару и результат диспетчеризации без debugger-seeding внутренних state | 1 |
| `OQ-LAMBDA-002` | `MOD09` | Узкополосный автомат имеет точный source-state порядок, но `0x60A6` equality, насыщение, temperature/delay переходы и оба направления не имеют численных BIN-векторов | Tier A: narrowband learner | high | Получить reset-started baseline; варьировать обе координаты на пороге ±1, каждый delay, температуру и оба направления; записать всю страницу, счётчики и accumulator до/после | 1 |
| `OQ-LAMBDA-003` | `MOD09` | ADC request `0x56/0x52` и lookup `0x62AC→0xFF40` source-visible, но физическая AIN-привязка, input scale и active firmware configuration неизвестны | Tier A: wideband input identity | high | Сверить точный BIN/profile, затем вести известный безопасный AIN sweep через raw result, все lookup boundaries, `0xFF40` и его consumers; board revision подтвердить отдельно | 1 |
| `OQ-LAMBDA-004` | `MOD09` | Wideband counter pre-decrement и signed correction bounds source-defined, но call cadence, `0xF883` timing, sensitivity threshold и естественный delayed update не измерены | Tier A: wideband state machine | high | На reference BIN пройти граничные пары `0x09/0x0A/0xEF/0xF0`, target error `0/1/4/5`, `0x9C/0x64`, query count `1/0` и оба delay selectors с reset-started trace | 1 |
| `OQ-LAMBDA-005` | `MOD09` | CLOSED 2026-11-03: общий 16×16 Q4 reader проверен на странице `XDATA[0xFD00..0xFDFF]`; измерены последний внутристраничный fractional origin `0xEF/0xEF`, точная конечная ячейка `0xF0/0xF0` и дробный верхний ввод `0xFF/0xFF` с modulo-256 low-byte wrap | Closed Tier A: learned-map reader arithmetic/boundary | closed with evidence | Три measured Keil vectors `OQ-LAMBDA-005-16X16-LAST-INPAGE-INTERPOLATION-01`, `...LAST-CELL-EXACT-01`, `...FRACTIONAL-LOWBYTE-WRAP-01` в `load-fuel/vectors.json`; суммарные значения, адреса, SYSCON и снимки совпали. Это direct-entry seeded helper evidence, не natural coordinate generation/physical scale evidence | 1 |
| `OQ-LAMBDA-006` | `MOD09` | Узкополосный, delayed wideband и `0xF889` writer изменяют общий page; относительный порядок, contention и согласованность читателя с конкурентной публикацией неизвестны | Tier A: shared learned-page ownership | high | Снять все естественные writer timestamps/indices/old-new values на одном профиле, затем проверить reader во время каждого commit и при пересечении writers | 1 |
| `OQ-LAMBDA-007` | `MOD09` | `IDATA[0x6F]` статически входит в длительность топлива, но map→correction→duration→scheduled compare непрерывно на BIN не прослежен | Tier A: feedback-to-output chain | high | Независимо изменить одну learned cell и один downstream gate на reset-started профиле; снять consumer operands, duration pair, compare event и безопасный физический выход | 1 |
| `OQ-LAMBDA-008` | `MOD09` | Page clear helper пишет 256 нейтральных байтов, но естественные clear causes, reset retention и ownership граница с `0xFE00` не квалифицированы | Tier A: learned-state lifetime | high | Наблюдать каждую естественную clear call-site и reset/mode-transition lifecycle на exact image; проверить все 256 bytes и selector/capture window независимо | 1 |

## Package-2 Tier split for Stage 1

Disposition update, 2026-11-01: the Tier-A software facets of `OQ-RESET-003`
and `OQ-RESET-004` are closed for the pinned source/reference-BIN contract.
Physical power/clock/deadline questions remain deferred; no scenario status is
promoted. Command negatives and reconnect behavior stay in diagnostic OQs.

For Stage-1 exit, this explicit facet map supersedes the broad legacy tier
labels in the older OQ rows; parent rows remain open until their Tier-A facet
is closed. The new OQs below hold only non-blocking timing/hardware risks.

| Parent OQ | Tier-A remainder blocking package 2 | Deferred facet |
|---|---|---|
| `OQ-RESET-001` | None: both software CRC outcomes and caller cleanup are already documented; remaining question is physical device/pin compatibility. | Tier C hardware applicability; accepted below. |
| `OQ-RESET-003` | None for package 2: source-defined marker, sentinel, checksum readers/writers, recovery mutations, reset routes, and direct status-bit consumers are specified in `SPEC-reset-003` and `SOURCE-CENSUS.md`; reset-started BIN vectors cover checksum outcomes and both writer routes. | Real shutdown/power-fail timing, loss-of-power retention, and fitted-board applicability → Tier C `OQ-RESET-017`. Negative/invalid command frames and close/reconnect → diagnostic OQs `OQ-DIAG-001/002/004`; semantic source→listing→BIN SPEC linkage was closed as `OQ-LINK-001` on 2026-11-03. The single byte/provenance difference at `0x0013` remains separate. |
| `OQ-RESET-004` | None: the five `WDTREL` stores, all 16 refresh pairs, and their reset, scheduler, external-copy, ROM-ID, engine-off, stepper and terminal routes/guards are crosswalked in `SPEC-reset-004` and `SOURCE-CENSUS.md`; the conditional retry paths are described without inventing a finite bound. | Watchdog margin, ADC/retry runtime interval and target deadline → Tier B `OQ-RESET-015`; board/clock qualification → Tier C `OQ-RESET-017`. |
| `OQ-RESET-005` | None for package 2: the pinned source/reference-BIN static stack and IDATA-target audit is complete (198 functions/20 roots; 51/60-byte conservative stack candidate; all 122 indirect sites have a byte-verified target, with overlapping and rootless contexts classified). Shared-state value lifetimes and precedence remain Tier A under `OQ-RESET-008`. | Runtime stack high-water/natural cadence/deadline → Tier B `OQ-RESET-016`; fitted-board pairing → Tier C `OQ-RESET-017`. |
| `OQ-RESET-007` | None: Tier-A scheduler release/admission software semantics are closed for the pinned reference profile; closure evidence follows this table. | Natural cadence, coalescing rate under workload and deadline → Tier B `OQ-RESET-016`; fitted-board clock → Tier C `OQ-RESET-017`. |
| `OQ-RESET-008` | Parent tracking link only: its 69-cell child is `OQ-RESET-019`, now Tier B accepted for stage 2. Not an independent package-2 open item. | Keep the cross-reference; per-cell lifecycle/precedence audit is scheduled for stage 2 under `OQ-RESET-019`. |
| `OQ-RESET-009` | Closed package-2 software gate; eight `MOD00_FNDF24` source-flow sub-items, `MOD00_FN08F1`, and `MOD00_FNCB05` are reviewed. Shared-state and natural-IRQ residuals are not part of this closure. | Reopen only on contradictory pinned-profile evidence; `OQ-LINK-001` semantic linkage has since closed and was never a reset-exit condition. |
| `OQ-RESET-013`, `OQ-RESET-014` | None for the already locked local software handler contracts. | Natural event cadence → `OQ-RESET-016`; fitted output routing → `OQ-RESET-017`. |

| New OQ ID | Tier | Scope and cross-reference | Closure evidence |
|---|---|---|---|
| `OQ-RESET-015` | Tier B | Watchdog service intervals, whole-pass deadline and margin on a known-clock target; does not reopen source-defined feed/reset logic in `OQ-RESET-004`. | Target-known clock profile plus event-to-event/timeout trace under declared workload; Keil STATES alone are insufficient. |
| `OQ-RESET-016` | Tier B | Runtime stack high-water, natural Timer-1 cadence/coalescing and late-entry incidence, event-to-event wall-time, and end-to-end deadline under workload; static CFG/software semantics remain in `OQ-RESET-005/007/008/013/014`. | Runtime stack and event trace on a qualified profile; report maximum workload and nesting assumptions. |
| `OQ-RESET-017` | Tier C; board-identity facet closed by user 2026-11-03 | Board silk-screen/revision is not a firmware selector. Owner-confirmed feature variants are build-time profiles in `board-profile-requirements.md`; no per-unit photo or revision match is required for the specification. | Residual oscillator tolerance, physical signal levels/timing and output qualification are Stage-5 checks, not unanswered board-variant logic. Stage 4 may exercise digital timing/state transitions in Keil; do not present simulator results as physical measurements or Tier-A specification blockers. |
| `OQ-RESET-018` | Tier B, риск принят для документационной классификации | Естественная reset-started IRQ-достижимость остаётся <3 измеренных natural-векторов у 18/22 A-core функций: `MOD00_FN000B`, `MOD00_FN002B`, `MOD00_FN0043`, `MOD00_FN004B`, `MOD00_FN0053`, `MOD00_FN005B`, `MOD00_FN0063`, `MOD00_FN0083`, `MOD00_FN009B`, `MOD00_FN00AB`, `MOD00_FN00D3`, `MOD00_FN0105`, `MOD00_FN08F1`, `MOD00_FN4A6C`, `MOD00_FNAE94`, `MOD00_FNB1CF`, `MOD00_FNB9A7`, `MOD00_FNCB05`. Все 22/22 A-core теперь имеют ≥3 измеренных вектора; у `MOD00_FN08F1` и `MOD00_FNCB05` добавлено по 3 `entry_seeded`, что не доказывает natural IRQ reachability. | Выбран вариант (в): 4/22 с ≥3 natural могут быть `locked` при выполнении остальных gates; остальные 18/22 с <3 natural и ≥3 measured — `reviewed`, gap переносится на этап 2. Не заявлять natural coverage. Принятие риска по прямому запросу пользователя, 2026-11-02; риск: естественная IRQ-достижимость непроверена; целевой этап — 2. Не является hardware/safety/release approval. См. `DECISIONS.md`. |
| `OQ-RESET-019` | Tier B; `accepted_by: user`; `accepted_via: согласие с разделением reset на 4 подпакета (2026-11-02)`; `target_stage: 2` | Плоский перечень всех 69 reset/interrupt cross-root cells, с mapped reader/writer function IDs, aliases, roots and handoff directions, находится в [`shared-state-unresolved-cells.md`](reset-and-startup/shared-state-unresolved-cells.md). Для каждой строки остаются reset/init value, lifetime, writer precedence и переходные состояния; 118 distinct owner functions are the union of IDs, not 118 proven races. | `что_именно_принято`: «shared-state lifecycle/precedence 69 cells отложены до этапа 2; на этапе 1 покрытие init/main-loop считается достаточным для reviewed-статуса reset». `ограничение`: review статус reset НЕ означает проверку гонок/переходов shared-state. Риск принят только для документационного scope, не является hardware/safety/release approval. На этапе 2 дать per-cell source→CFG→listing→reference-BIN evidence либо обосновать исключение; статическое владение не доказывает естественную частоту/гонку. |
| `OQ-RESET-020` | Tier B, риск принят пользователем для этапа 2 | Восстановлен один измеренный reset-started record `RESET-STACK-C04D-AIN0-5V-400M-CAP-01` в `reset-and-startup/vectors.json`: он повышает текущий natural-счётчик `MOD00_FNDF24` `55→56`. Совпадение этого ID с одним из прежних отсутствующих IDs не доказуемо без manifests за `22:00`/`23:26`. После восстановления текущая арифметическая разница к историческим агрегатам составляет `41` (`MOD00_FN0105`: `23→0`, `MOD00_FN061D`: `26→8`, `MOD00_FNDF24`: `56→56`); первые два ID-набора остаются неидентифицированы. Доказательств duplicate-recipient mapping нет; заявлять удаление именно 41 canonical IDs нельзя. | Принятие риска: пользователь прямо разрешил в запросе о vector snapshot записать невосстановимый остаток как Tier B на этап 2; дата фиксации `2026-11-02`. Риск: natural-векторы этих трёх функций и их historical ID membership недоказуемы. Цель этапа 2 — повторно собрать natural reference-BIN vectors и вести ID manifests. Это документационный перенос, не hardware/safety/release approval. |

`OQ-RESET-009` scope decision (2026-11-02): отдельной непокрытой reset→mainline
границы кроме shared-state групп нет. `MOD00_FNDF24` — reset-root/foreground
владелец в тех же 69 cross-root IDATA cells; список функций, читателей,
писателей и interrupt roots остаётся в linked owner matrix. Ранее этот остаток
считался Tier A под `OQ-RESET-008`; решением 2026-11-02 он переведён в P4 /
`OQ-RESET-019` Tier B на этап 2, с явным принятием документационного риска.
Физический тайминг/natural IRQ остаётся отдельно в `OQ-RESET-016/018`, а board
applicability — в `OQ-RESET-017`.

`OQ-RESET-008/009` конкретизация на 2026-11-02: unresolved per-cell список
разложен в подмодуль `OQ-RESET-019` — 69 строк с адресом, aliases,
читателями/писателями CFG, root/handoff и явными незакрытыми facets; по
решению пользователя от 2026-11-02 это Tier B на этап 2; см.
[`shared-state-unresolved-cells.md`](reset-and-startup/shared-state-unresolved-cells.md).
118 owner IDs — объединение участников, а не 118 доказанных гонок. Для каждой
строки нужны reset/init, lifetime, precedence, transitions и source→CFG→listing→
reference-BIN evidence на этапе 2. `OQ-RESET-008` теперь только parent tracking link;
`MOD00_FNDF24`-строки входят в тот же перечень. Natural timing, physical time
и board applicability отдельно остаются Tier B/C, а не подменяют software
lifecycle proof.

`OQ-RESET-018` принят как Tier-B документированный риск (решение 2026-11-02):
выбран вариант (в). Принявший: Codex по прямому запросу пользователя выбрать
один из трёх вариантов; риск: естественная IRQ-достижимость у 18/22 A-core не
подтверждена; целевой этап проверки — этап 2. 4/22 с ≥3 natural могут быть
locked при выполнении остальных gates; 16/22 с <3 natural и ≥3 reset-started
seeded относятся к reviewed по этому natural-gap решению. `MOD00_FN08F1` имеет
3 entry-seeded вектора; `MOD00_FNCB05` имеет эти 3 плюс 42 measured outcomes
по 21 CFG branch site. Natural IRQ reachability обоих остаётся неподтверждённой;
общий счёт A-core — 22/22 с ≥3 measured vectors. `FNCB05` теперь закрыт по P2
контрактом `SPEC-reset-056`; `FN08F1` остаётся pending. Это принятие относится
только к документационному плану, не к safety/release.

`OQ-RESET-007` closure (2026-11-01): the software release/admission contract is
fully specified in `SPEC-reset-005`. `TIMER1-02` and reset-started
`TIMER1-CADENCE-01`/`TIMER1-11` establish the release path and serviced-hit
divider in the reference simulator profile; `TIMER1-03` checks an interrupt
between wait-test and clear, and `TIMER1-04` checks a release after clear.
Together with the source/listing/BIN instruction crosswalk, these settle the
Tier-A state transitions without asserting natural elapsed-time bounds. The
remaining cadence/coalescing/deadline questions are tracked only by
`OQ-RESET-016` and are explicitly accepted as Stage-1 documentation risks
below; fitted-clock applicability remains `OQ-RESET-017`.

`OQ-RESET-005` scope decision (2026-11-01): close only its Tier-A static
stack/address-isolation facet. The complete CFG comparison covers 198
functions and 20 roots in both pinned source candidate and reference BIN; both
produce the same conservative 51-byte priority-sum candidate in the 60-byte
window starting after `SP=0xC3`. The 122 indirect IDATA sites have verified
target bytes; the overlapping owner and source-only rootless helper are not
misreported as unknown runtime targets. This is not a runtime stack maximum or
board safety result. Keep shared-state value lifetimes/precedence open as Tier A
in `OQ-RESET-008`; runtime high-water remains Tier B in `OQ-RESET-016`, and
board applicability remains Tier C in `OQ-RESET-017`. `SPEC-reset-007` stays
`draft` until its remaining RAM-lifecycle contracts are complete. No scenario
status is promoted by this scope split.

## Post-package Tier-A stage gate

| OQ ID | Tier | Scope | Exit evidence |
|---|---|---|---|
| `OQ-LINK-001` | CLOSED for semantic-linkage scope, 2026-11-03 | Automated source-line → ASEM listing-PC → reference-BIN address chain and normative semantic SPEC linkage both cover `198/198` CFG functions. | The final 16 contracts raised linkage `182/198→198/198`; `spec_completeness_check.py` reports 0 errors. Keep machine-chain and normative-link counts separate: only `197/198` functions are byte-exact. Physical source matches remain 12,695 unique, 4,219 ambiguous, 448 unmatched. At `MOD00_FN0013/0x0013`, the source/listing candidate is `LJMP IE1_0`, while the reference BIN's `RETI` was confirmed on a reset-started interrupt trace. This is a known profile/build difference, not equivalence; OpenJ7's normative source-derived choice follows the user's J7ESA-source-first rule. Why the published source and reference BIN differ remains under Tier-C build-provenance `OQ-RESET-010`. |
| `OQ-SENSORS-001` | Tier B integration risk, accepted for package review by user (2026-11-03) | The function-level Tier-A contract for `MOD00_FNDDF4` is closed and locked as `SPEC-ff-DDF4`: all 8 taken/fallthrough outcomes for four conditional edges are measured; the source/listing/BIN instruction chain is byte-exact `49/49`. | The user's instruction “DDF4 in KNOWN-GAPS; Sensors reviewed; proceed to crank-sync” accepts module review without asserting natural caller reachability. The older `1/3`/incomplete-branch note is stale. Natural EX0 caller path and end-to-end throttle-state consumption remain unverified integration evidence for Stage 2; seeded probes do not prove them. |

## Stage-1 deferral and risk acceptance

The following Tier-C reset/startup questions are explicitly accepted as
out-of-scope risks for the Stage-1 specification exit only; the unresolved
facts remain open and must not be presented as target-qualified behavior:

| OQ ID | Accepted Stage-1 risk | Boundary retained |
|---|---|---|
| `OQ-RESET-001` | Physical ROM device, P9.3 route/polarity and real signal intervals are not established. | The source/BIN CRC and cleanup contract is separate; do not claim electrical compatibility. |
| `OQ-RESET-002` | Physical reset-cause generation and fitted external-memory applicability are unverified. | Keep reference-BIN software behavior normative; do not claim a board route or fitted-memory profile. |
| `OQ-RESET-006` | Provenance/behavior outside the two pinned BIN images is unverified. | Scope claims to hashes and profiles actually examined. |
| `OQ-RESET-010` | Historical toolchain/build provenance is unknown. | No compiler identity claim; a future build must independently reproduce or explain image differences. |
| `OQ-RESET-012` | Physical power/reset and retained-state behavior on a fitted revision is unverified. | Keep debugger-seeded paths separate from physical reset/power evidence. |
| `OQ-RESET-015` | Whole-system watchdog margin is not measured for a fitted target. | Not a Stage-1 behavior blocker; never present the source-cycle estimate as target validation. |
| `OQ-RESET-016` | Runtime stack high-water and natural Timer-1 cadence/coalescing/deadline margins are not measured on hardware, including the residual runtime questions split from closed Tier-A `OQ-RESET-007`. | The source-defined latch and release transitions are specified; static bounds and observed simulator profiles remain conditional and do not establish wall-time or a fitted-target guarantee. |
| `OQ-RESET-017` | Board identity/variant selection closed 2026-11-03; physical signal routing remains unverified. | Documentation scope only; no safety, hardware, or release approval. |
| `OQ-RESET-018` | Естественная IRQ-достижимость 18/22 reset A-core не подтверждена; 16 имеют ≥3 reset-started seeded vectors, `MOD00_FN08F1` и `MOD00_FNCB05` имеют по 3 entry-seeded vectors, не подтверждающих natural path. Все 22/22 имеют ≥3 measured vectors. | Решение 2026-11-02 выбрало вариант (в): natural-gap остаётся Tier B на этап 2; не требуется закрыть natural vectors до перехода к другому модулю. Естественная достижимость не заявляется; P1/P2 function closure остаётся отдельным gate. См. принятое поле риска выше и `DECISIONS.md`. |

This acceptance is limited to documentation-stage scope; it is not safety,
hardware, or release approval. Compound Tier-A records (including
`OQ-RESET-004` and `OQ-RESET-005`) remain Tier A until their mandatory
software contracts are closed or their non-blocking timing/hardware facets
are split into separately identified Tier-B/C questions with evidence.

## Не принимать за закрытие

- Source-oracle кадр не равен кадру, отправленному референсным BIN.
- Seeded XDATA ветвь не доказывает, что нормальная сессия может создать это
  состояние.
- Приём нескольких байтов в VTREG не доказывает стандартную семантику
  Январь 7.2, SMS_v3 или OpenOLT.
- Reset recovery не доказывает восстановление после timeout или корректное
  закрытие сессии.
- Совпадение по документации M86A не подменяет J7ESA-оракул.

## Пакет 9: вопросы защитных реакций

| ID | Module | Нерешённый контракт | Tier A artifact | Priority | Как получить доказательство | Phase |
|---|---|---|---|---|---|---:|
| `OQ-PROT-001` | `MOD10` | CLOSED 2026-11-03 for board-variant selection: user confirms 21074 has no populated knock channel, so that profile disables knock acquisition/handling; other variants are explicit build-time profiles, not inferred from silkscreen. Software threshold behavior remains a Stage-4 test; physical analog qualification is Stage 5 | Closed Tier A: knock feature selection; Stage-5 analog qualification separate | closed for variant logic; no Tier-A OQ remains | Do not request a board revision/photo. Keep knock code disabled for 21074; Stage 4 exercises thresholds in Keil for enabled profiles; Stage 5 measures the physical analog path | 1 |
| `OQ-PROT-002` | `MOD10` | Шумовой фильтр и пределы коррекции детонации описаны по исходнику, но естественная cadence, смысл per-channel selector и непрерывная цепочка correction→spark event не измерены | Tier A: knock response | high | Снять reset-started низко-/высокошумовые и пороговые случаи; проследить correction до event record и compare scheduler, независимо подтвердив карту выхода | 1 |
| `OQ-PROT-003` | `MOD10` | Сравнение глобального порога over-rev описано, но его естественный producer, активный профиль, поведение на равенстве, release и загруженные fuel/ignition outputs не квалифицированы | Tier A: over-rev action | high | На точном BIN безопасно пройти RPM threshold ±1; записать producer state, cut request, duration/compare, release/hysteresis и физические выходы | 1 |
| `OQ-PROT-004` | `MOD10` | В J7ESA виден общий legacy threshold candidate, но не отдельная машина Launch Control; условия arming, limit и exit для OpenJ7 остаются требованием проекта | Tier A: Launch Control | high | Не смешивать legacy evidence с OpenJ7; зафиксировать допустимые trigger/exit inputs и проверить отдельную state machine на boundary/abort vectors | 1 |
| `OQ-PROT-005` | `MOD10` | Независимые global/per-cylinder flags заданы как требование, но phase validity, event→cylinder mapping, runtime feasibility и arbitration одновременно активных запросов не доказаны на C509 | Tier A: cutoff scope | high | Сначала подтвердить event→driver mapping и CPU/RAM budget; затем проверить четыре комбинации scope, stale phase, overlap, fallback и release order | 1 |
| `OQ-PROT-006` | `MOD10` | Predicate и арифметика J7ES-детектора проиндексированы, но reset-started eligibility/sample cadence, physical scales и численные threshold transitions не имеют reference-BIN vectors | Tier A: misfire detector core | high | Выполнить source-oracle boundary matrix, затем reset-started sweep RPM/load/temperature/counters/lookup/threshold на точном профиле; помечать seeded и natural отдельно | 1 |
| `OQ-PROT-007` | `MOD10` | CLOSED 2026-11-03 for board channel-count selection: the 21114 eight-valve profile has two ignition keys and uses `OPENJ7_CFG_IGNITION_CHANNELS=2`; 21074 knock/phase absence is handled by its input flags. Source-level detector lanes remain distinct from claims about a fitted coil waveform | Closed Tier A: board-variant channel selection | closed for variant logic; physical output validation separate | Compile and publish only the configured channel count; do not require silk-screen identity or infer four-key output on the 21114 eight-valve profile | 1 |
| `OQ-PROT-008` | `MOD10` | Общая J7ESA DTC-сериализация и expiry существуют, но естественный producer детектора, соответствие цилиндру и fuel/ignition reaction не установлены | Tier A: J7ESA misfire diagnostic boundary | high | Найти естественных writers indexed status slots и все downstream consumers под контролируемыми fault stimuli; не выводить детектор из таблицы кодов | 1 |

## Пакет 10: вопросы нагревателя и вспомогательных выходов

| ID | Module | Нерешённый контракт | Tier A artifact | Priority | Как получить доказательство | Phase |
|---|---|---|---|---|---|---:|
| `OQ-OUT-001` | `MOD11` | CLOSED 2026-11-03 for specification profile selection: board silk-screen/revision is not a firmware selector and the user-confirmed variants are explicit compile-time feature profiles. R11/124 connector crosswalk is conditional schematic evidence only, not a claim about every physical harness | Closed Tier A: board-profile requirement | closed by user decision and bounded schematic evidence | Do not request a revision label/photo. Stage 4 checks digital event selection; electrical pin/net/output qualification is a separate Stage-5 task and does not reopen variant selection | 1 |
| `OQ-OUT-002` | `MOD11` | Пользователь подтвердил семантическое совпадение upstream-нагревателя, но J7ESA переходы, таймер, ветви напряжения/сопротивления и PWM/request scale не сверены | Tier A: heater state machine | high | По exact BIN пройти reset-started режимы и границы собственных калибровок; записать state/timer/request и не использовать CHM 7000 ms как expected J7ESA value | 1 |
| `OQ-OUT-003` | `MOD11` | Два selector-4 преобразования и публикации описаны отдельно, но физический вход, caller cadence, indirect readers и связь с heater/DTC consumers неизвестны | Tier A: ADC4 ownership and consumer chain | high | Для обоих natural caller routes вести input, raw/interpolated bytes, writer timestamps, computed-pointer readers и downstream state на reset-started профиле | 1 |
| `OQ-OUT-005` | `MOD11` | Есть один статический caller evaluator и условная вторая публикация, но natural entry cadence и соответствие CHM execution groups не доказаны | Tier A: auxiliary scheduling | high | От reset записать каждое достижение dispatcher/evaluator, ветви входа, slot inputs, transfer timestamps и отношения между pre/post публикациями | 1 |
| `OQ-OUT-006` | `MOD11` | Source-level data/clock/select sequence видна, но точная CS framing, драйверная фиксация кадров и итоговое состояние каналов не измерены | Tier A: output driver transaction | high | На совпадающей плате/модели снять pin-level waveform, декодировать обе группы и независимо наблюдать latch/output под безопасной нагрузкой | 1 |
| `OQ-OUT-007` | `MOD11` | CLOSED 2026-11-11 для firmware-логики: `READ_DIAG_DA10` декодирует четыре serial-байта в `F9C4..F9C6`, счетчики и `RAM_22.3`; маски `CODE[0x5FB0..0x5FB2]` объединяют признаки в статусные байты `F4CF..F4D1`. Номера/имена внешних каналов и DTC по отдельным битам не выводятся; `P1.4` в pinned source не читается | Closed: source decode, gates, counters and status-byte consumers documented | source analysis of pinned `j7es.asm` and `.j7`; no source-level output shutdown path found | Stage 4 records software serial traces; Stage 5 identifies physical serial-pair/driver labeling. Do not treat `P1.4` as firmware input without new source evidence | 1 |
| `OQ-OUT-008` | `MOD11` | P9.1/CC11→OUT4/XP1.70 — условная схемная цепь; alternate-function enable, relay state, prime timing и полярность не установлены | Tier A: pump relay output | high | Подтвердить точную ревизию, CC1 bank/mode/enable, waveform at pin, driver IN4/OUT4 and safe relay-load voltage during startup/stop | 1 |
| `OQ-OUT-009` | `MOD11` | `FMT_RPL_IOCBLI` меняет `IDATA[0x7C]` до завершения связанных timer/port stores; Timer 1 потребляет ту же маску. Локального запрета прерываний вокруг всей последовательности нет, но естественное окно и его результат ещё не измерены | Tier A: P4 mask-to-timer publication | high | На точном reference BIN трассировать командный helper и Timer-1 admission по границе каждого store; затем проверить P4/compare state на совпадающем безопасном стенде. Сохранять debugger-forced interleave отдельно от естественного пути | 1 |
| `OQ-OUT-010` | `MOD11` | RESOLVED 2026-11-03: отдельное тело не найдено; `SPEC-output-013` намеренно закрывает только наблюдаемое поведение BIN (`0x47CE..0x4824`), без source/listing provenance и без семантики caller/protocol | Tier A: bounded BIN-only CFG contract | closed | Сверены 87 байтов и шесть entry-seeded probes; дальнейшее установление source body не требуется для этого ограниченного контракта. Caller cadence, назначение protocol и физическая линия остаются вне разрешённого результата и не утверждаются | 1 |

## Пакет 12: RAM-калибровки и A2L

| ID | Module | Нерешённый контракт | Tier A artifact | Priority | Как получить доказательство | Phase |
|---|---|---|---|---|---|---:|
| `OQ-RAM-001` | `MOD12` | Набор всех обязательных calibration descriptors не сведен к exact target BIN/profile: часть осей, cell formats, extents и raw-to-physical scales остаётся TBD | Tier A: descriptor manifest | high | Для каждого включаемого map ID сверить CTP/J7 descriptor, source extent и потребителей; подтвердить shape/type/axis order/scale, иначе явно оставить объект вне capture set | 1 |
| `OQ-RAM-002` | `MOD12` | Для pinned J7ESA/C509-L profile startup writes `SYSCON=0`, selecting the 3-KiB internal XRAM window `0xF400..0xFFFF`; R11/124 export lists no discrete SRAM. Full board/BIN identity and all consumers of external XDATA `0x0000..0xF3FF` remain unqualified | Tier A: memory profile | high | Preserve the pinned memory profile in MOD02; for RAM-mode capacity, inventory every upper-XRAM consumer and confirm the fitted MCU/board revision before budgeting the runtime-reserved bytes | 1 |
| `OQ-RAM-003` | `MOD12` | Для полного firmware integration нет linker/high-water таблицы со всеми fixed XRAM objects, overlay, main/ISR stack и диагностическими буферами; текущий 1024-byte pool не доказывает доступность двух 1024-byte banks | Tier A: full target RAM budget | high | Собрать integrated target image; экспортировать map по сегментам и stack high-water/margin; fail build на любом overlap/overflow; проверить 2048-byte payload вместе с runtime reserves | 1 |
| `OQ-RAM-004` | `MOD12` | Атомарная смена bank/generation и согласованное чтение нескольких ячеек/карт не измерены на C509; current prototype edits active bytes in-place | Tier A: reader/writer consistency | high | На C509 target зафиксировать interleaving read/commit/reset, все поколение/байты и EAL/interrupt states; доказать единый snapshot и rollback без длинного IRQ-off участка | 1 |
| `OQ-RAM-005` | `MOD12` | Worst-case cycles/latency для capture, четырехточечного lookup, batch write и bank publication не измерены при конкурирующих ISR/control deadlines | Tier A: real-time budget | high | Снять cycle/interrupt traces на полном target build при максимальных map sizes, UART load и предусмотренной вложенности; сравнить с доказанными deadlines каждого consumer | 1 |
| `OQ-RAM-006` | `MOD12` | Полная команда RAM read/write/commit/abort/reset и её ошибки не имеет завершённого byte-level контракта для native OpenJ7 и OpenOLT compatibility; существующая internal J7ESA пара не является естественной сессией | Tier A: wire-level edit contract | high | Закрыть MOD07 profiles отдельно; для каждого снять валидный/ошибочный reset-started запрос, ответ, timeout, reconnect и verify active bytes/generation around commit | 1 |
| `OQ-RAM-007` | `MOD12` | Дополнительная RAM предусмотрена только как условная сборка, но нет matched board/revision, decode/wait-state characterization и fail-safe для отсутствующего/неисправного устройства | Tier A: optional extra-RAM profile | high | Получить подтверждённую схему и fitted hardware, измерить address decode/timing/failure behavior; default profile остаётся on-chip до этого доказательства | 1 |

## Пакет 13: формат карт `.j7` и sidecar-генерация

| ID | Module | Нерешённый контракт | Tier A artifact | Priority | Как получить доказательство | Phase |
|---|---|---|---|---|---|---:|
| `OQ-FMT-001` | `MOD13` | Tier B accepted-C по распоряжению пользователя NN3 2026-11-03: в 434 разобранных записях `Cs` меняется; формула и покрытие неизвестны | Tier B: ordinary CTP checksum; target Stage 3 | accepted-C | Исходные байты `Cs` читаются/сохраняются; создание или изменение записи запрещено fail-closed до независимой проверки формулы. Это не доказательство отсутствия checksum | 1 |
| `OQ-FMT-002` | `MOD13` | CLOSED 2026-11-03: OpenJ7 profile boundary is CTM 3.1/1.0; major 7 is rejected, since the reference reader skips 35 bytes but its model/writer do not retain them and no corpus fixture establishes their meaning | Closed Tier A: supported-version boundary | closed with evidence | Source crosswalk `calibration-formats/SOURCE-CENSUS.md` records the reader skip and writer limitation; `SPEC-format-001` now requires rejection before record parsing. No claim is made about the unknown major-7 extension bytes | 1 |
| `OQ-FMT-003` | `MOD13` | CLOSED 2026-11-03: OpenJ7 does not synthesize or edit opaque/unknown records; only complete unchanged raw records may pass through, otherwise export fails closed | Closed Tier A: safe record-writer boundary | closed with evidence | `MapEntry.cs` unknown dispatch and `MapFactory.cs` writer behavior are hash-pinned in `calibration-formats/SOURCE-CENSUS.md`; `SPEC-format-001/003` define raw-byte preservation and rejection, avoiding inferred initialization of opaque tails | 1 |
| `OQ-FMT-004` | `MOD13` | Индексы осей, их физические единицы/шкалы и связь с конкретными firmware tables не образуют проверенный manifest для всех карт | Tier A: axis binding manifest | high | Для каждого поддерживаемого target map связать descriptor, BIN extent, оси и runtime consumer; подтвердить эталонным A2L/измерениями, неизвестное оставить raw и read-only | 1 |
| `OQ-FMT-005` | `MOD13` | CLOSED 2026-11-03 for metadata contract: source `EntryBase.Const_type` defines codes 0..6; corpus has no 4/5 samples and no independent 16-bit cell fixture, so OpenJ7 keeps 2..6 raw and disables numeric editing/conversion until byte-level evidence exists | Closed Tier A: metadata storage-code enum and fail-closed decode boundary | closed with evidence | Exact source enum and census are recorded in `calibration-formats/SOURCE-CENSUS.md`; `SPEC-format-004` documents meanings without claiming BIN decoding. This closes the code-table contract, not the cell layouts for codes 2..6 | 1 |
| `OQ-FMT-006` | `MOD13` | CLOSED 2026-11-03: CTP `Comp_id` is not a stable OpenJ7 identity; source assigns pseudo-random IDs only on an explicit UI action, and the sample corpus contains duplicate IDs | Closed Tier A: stable map identity policy | closed with evidence | `SOURCE-CENSUS.md` pins `CheckCompareId` and first-match UI behavior; the 76-file corpus census found 4 zero IDs and 49 duplicate excess IDs in 12 files. OpenJ7 stores an independent stable ID and rejects ambiguous CTP-ID synchronization; it does not claim to reproduce the incomplete reference sync handler | 1 |
| `OQ-FMT-007` | `MOD13` | Связь абсолютных target addresses с BIN offsets и address-space base не подтверждена для точного C509 image/linker profile | Tier A: target address map | high | Сверить точный BIN, linker/map output и профиль сборки; покрыть адреса за пределами образа, alias, overlap и overflow негативными тестами до доступа к ячейкам | 1 |
| `OQ-FMT-008` | `MOD13` | Для A2L неизвестен production address profile; текущий генератор намеренно не описывает XCP/CCP/KWP `IF_DATA`, flash segments или RAM transport | Tier A: A2L target profile | high | Зафиксировать базу адреса/сегменты из linker map и выбрать отдельный подтверждённый transport profile; sidecar без этих данных должен явно оставаться metadata-only | 1 |
| `OQ-FMT-009` | `MOD13` | CLOSED 2026-11-03 for supplied CTP 3.21 corpus: 76 files (`.j7` 9, `.j5` 56, `.b54` 11) all parse as `CTM` 3.1, 26,596 records total; two over-width string warnings are retained in the audit | Closed Tier A: bounded corpus format-family inventory | closed with evidence | Read-only parser census is in `ARCHIVE/reports/oq-resolution-audit-2026-11-03.md`; the extension is not authoritative, signature/profile is. This does not claim support for unsampled “other” formats or a safe writer for them | 1 |

### OQ-RESET-005 addendum: forced Timer-1 call and EX6 continuation (2026-10-29)

`STARTUP-EAL-CALL-01` extends the reset-started forced cascade through Timer-1
call `0x06B6` to `SP=0xD5` (18 bytes above reset `SP=0xC3`). The reset-started
state at that point has `IEN1=0x40`, with EX6 disabled. In
`STARTUP-EAL-EX6-01`, debugger writes `IRCON0=0x25` and `IEN1=0x60` after the
temporary `DPSEL` save; EX6 is accepted at vector `0x006B` and its four saves
reach `SP=0xDB` (24 bytes). This is the deepest currently observed forced
checkpoint, not natural early-startup EX6 reachability, remaining-handler or
foreground composition, target margin, or a path-sensitive runtime maximum.
The earlier 67/108-byte compositions used incomplete accounting scopes and
are superseded by the 51-byte conditional static envelope documented above;
runtime high-water, upper-IDATA lifetime and board budget remain open.
`STARTUP-EAL-EX6-02` adds a reset-started observation of `IEN1=0x60`
at `PC=0x212B` without debugger modification, so EX6 enable is established by
that startup checkpoint. The same trace still forces Timer-1 gates and the
`IEX6` request; it reaches only `SP=0xD4` (17 bytes) after the EX6 prologue and
does not establish natural request coincidence or change the open global
high-water / upper-IDATA lifetime questions.

Source review of the complete `IEX6_0` chunk (`j7es.asm:402..1318`) closes
its local stack contribution at six bytes per accepted EX6 entry: one
two-byte hardware frame plus four software saves; there are no calls or EAL
re-enable in that handler body. The global high-water and upper-IDATA lifetime
remain unresolved because caller, foreground and other nested-handler frames
have not been path-composed.

### OQ-RESET-005 addendum: direct-IDATA stack-boundary alias scan (2026-10-29)

A comment-stripped census of the 22 pinned assembly files examined 13,040
instruction rows and found no numeric direct-data operand in `0xC4..0xFF`.
The sole `EQU` constant in that interval is `RAM_CAPTURE_HI_ADDR=0xFE`, used
only as an immediate `DPH` value for an XDATA address. Combined with the
existing 122-site `@R0/@R1` classification, the source shows no ordinary
runtime data alias into the active stack window; the startup clear is the only
traversal and executes with EAL masked before any call or push. This closes
that source-side overlay subquestion, not the reference-BIN/source mapping,
stack high-water, or remaining shared lifetimes below `0xC4`. The question and
package remain open pending full path composition and evidence for the target
profile.

### MOD02 addendum: retained-checksum pre-pass (2026-10-29)

Pinned-source review resolves one previously omitted side effect: the
power/engine-off checksum writer first walks all 64 bytes at
`0xF4D2..0xF511`, preserving bytes with bit 7 set and zeroing the rest; it
then sums the modified range. Startup recovery calls the same helper before
clearing two additional bytes and sampling `0xF4D6.7`. The commanded-reset
writer does not make that call at its checksum join. `RESET-CHECKSUM-NORM-01`
observes the same transformation for eight seeded bytes on the reset-started
first-writer branch. That vector does not map the helper address in the BIN,
verify all 64 positions there, or exercise the startup-recovery call site;
source-to-image identity and the natural data lifecycle remain open under
`OQ-RESET-003`.

Pinned-source follow-up closes the startup-side byte effects that are separate
from that pre-sum normalization: later in startup, after the retained-state
branch (which can bypass the comparison), a guarded helper writes `0x80` to
exactly `XDATA[0xFD00..0xFDFF]` and the caller writes `0x80` to
`XDATA[0xF97F]`; a second guarded loop can zero all 64 bytes
`XDATA[0xF4D2..0xF511]`. Their gates and source line ranges are in the MOD02
source census. These writes mutate later checksum inputs but do not resolve
which source build matches the reference BIN, natural reset/shutdown lifecycle,
or retention after power removal.

The same census finds eight direct source initializations of the `0xF4D2`
window: three checksum reads and five write-capable contexts (startup zero-fill,
two error-processing loops, bit-7 normalization, and conditional cleanup).
Computed pointer aliases and complete producer/consumer lifetimes remain open;
the checksum surface must not be treated as immutable calibration data.

### OQ-RESET-004 addendum: commanded-reset checksum tail (2026-10-29)

The pinned source/listing bounds the body from the command-reset join at
`0x45F1` through final `SETB SWDT` at `0x462C` to 7,450 C509 machine cycles.
The 512-byte and 64-byte checksum loops contribute 6,656 and 768 cycles,
respectively; neither refreshes the watchdog. The path then selects
`WDTREL=0x7F`, services once, and enters a no-refresh loop whose nominal
reset window is 1,008 machine cycles (378 µs at family nominal `fOSC=16 MHz`). Existing
`WDT-04` confirms the reference BIN's terminal checksum/reload state and
simulator reset after debugger-forced entry. This closes only the fixed tail
arithmetic: time spent receiving the command, waiting for stepper motion,
running `ENG_STOP`, and the age of the prior watchdog feed remain unresolved.
The family crystal nominal is user-confirmed, but the oscillator frequency and
reset interval of a particular board have not been measured.

For the active-stepper branch only, the six-cycle refresh loop at `0x45DE`
provides a known preceding feed. From the last pair at `0x45E0`, the equal
position exit, fixed `ENG_STOP`, and terminal checksum body take 7,514
uninterrupted source machine cycles to the next pair at `0x462C` (0.3583% of
the nominal `WDTREL=0x80` window). This excludes an accepted ISR before the
`CLR EAL` at `0x45F1`; it does not qualify the no-stepper branch, the actual
oscillator interval of a particular board, or the whole-engine deadline. No
runtime margin claim is made.

`WDT-06` now exercises both seeded gate alternatives on the reference BIN.
With `IDATA[0x2A]=0x40`, `IDATA[0x2F]=0x02`, `IDATA[0x91]=0x20`, and initial
`PSM=0x99`, the run reaches the active wait with `USSM=0x9A`; after a debugger
write aligning PSM to `0x9A`, it reaches the common tail after the position
store/`ENG_STOP` call. This proves selected image control flow, not natural
command admission, physical motion, or the source-derived cycle bound. The
value difference at `CODE[0x6082]` is classified by the source comment: it is
maximum idle-air-control position in steps, with source default `0x7F` (127)
versus reference-image calibration `0x9A` (154). This resolves the byte
difference for these artifacts, but not calibration identity across builds or
physical actuator travel.

Source control flow also has no local timeout or cancel branch inside this
wait: it keeps refreshing WDT every six machine cycles until the software
position bytes compare equal. This is an unbounded wait at source level, not a
physical-motion guarantee; natural command entry and whether the position
state tracks the actuator remain unverified.

`DIAG-FLOW-02` narrows the natural-ingress question for one reference-BIN
simulator profile: after reset-started `0x81` and a matching-checksum response,
an active-session `0x11` reaches reset dispatch at `0xDF40` with `IP0=0x40`,
followed by startup at `0x212D` with `IP0=0x34`. No debugger-seeded RAM/SFR
state was used. This is not a physical OWD test and does not establish reset
latency, prior-watchdog age, response completion, actual oscillator timing on a
particular ECU, or global service margin; package 2 remains `PARTIAL`.

### OQ-RESET-007 addendum: Timer 1 reload contract

The nominal Timer-1 time base is now resolved independently of simulator
`STATES`: C509-L Timer 0/1 uses `fOSC/6`, `PRSC.T1P1:T1P0=01` divides by 2,
and the user-confirmed 16-MHz family nominal yields `0.75 µs/count`. Initial
`0xFACB` is 1,333 counts (`999.75 µs`) of running-counter time. The normal
low-byte reload preserves phase; the source-cycle table bounds the span from
`CLR TR1` completion to `SETB TR1` completion at 10 machine cycles (`3.75 µs`)
for `TH1=0`, and 12 (`4.5 µs`) for `TH1!=0`; the post-reload ISR tail advances
Timer 1. These are nominal CPU-sequence times, not measured timer/prescaler
transitions or complete interrupt-to-interrupt wall-time. Thus the former
summary phrase “exact hardware time scale” means
the fitted unit's actual frequency/wall time, which is still unmeasured; it
does not mean the nominal register-to-time conversion is unknown.
The same 20-hit branch leaves `RAM_4A=0` unchanged, increments nonzero values,
and saturates at `0xFF`. Since Launch-limit reads `floor(RAM_4A/8)`, an eight-
increment bucket corresponds to `159.96 ms` of nominal active timer count only
on the repeated phase-preserving low-byte path. This narrows its count scale,
not a wall-time/Launch physical unit; initial bucket phase, ISR-stopped time,
and late-entry recovery remain variable.

The source/manual crosswalk now fixes the timer configuration and arithmetic:
`TMOD=0x15`, `PRSC=0xD5`, initial `TH1:TL1=0xFACB` (1,333 counts to overflow),
and one release bit per 20 serviced Timer-1 entries. In the recurring ISR,
`TH1=0` preserves the low-byte residual by adding `0x00CB` to the live
`TH1:TL1`; `TH1!=0` forces `TL1=0xFF` and produces base reload `0xFBCA`
(1,078 counts). `TIMER1-CADENCE-01` confirms the natural low-byte route and 20-hit
release in the reference BIN; `TIMER1-10` records the forced `TH1:TL1=0x0120`
path and `0xFBCC` at
`0x0647`, two timer increments past the base reload. The simulator result does
not qualify oscillator frequency, timer-stopped ISR time, natural late-entry
frequency, loaded-pass coalescing, or deadline/watchdog margin. A new
reset-started `TIMER1-11` series observes 20 consecutive ISR entries: 19
inter-entry deltas are 18×1343 and 1×1342 approximate Keil `STATES`; the divider
is `0x14..0x01`, and the twentieth service publishes the latch and reloads
`RAM_46=0x14`. The run uses a project configured for 16 MHz, but this counter is
not converted to physical time. The source/manual nominal count scale is now
known, but simulator cadence is characterized for this run only; actual
wall-time, fitted oscillator, loaded coalescing, foreground worst-case and
watchdog/deadline margin remain unresolved. This narrows the software contract
only; `OQ-RESET-007` and package 2 remain open.

#### Timer-1 latch same-session handoff evidence

`RESET-TIMER-LATCH-AIN0-5V-WRITER-CONSUMER-01` now captures the complete local
sequence in one reset-started Keil run: Timer-1 publishes `IDATA[0x29].0` at
`0x064F`, foreground reads the set latch immediately before its `CLR` at
`0x2130`, and the following instruction boundary `0x2132` observes it clear.
The first observation breakpoint is removed after its snapshot to prevent the
periodic ISR from taking that checkpoint again. No RAM/SFR/port debugger writes
are used. This closes only this producer-to-clear route for the pinned image
under simulator VTREG `AIN0=5.0 V`; it does not resolve oscillator tolerance,
physical AIN0/battery mapping, loaded scheduler timing, global shared-state
precedence, stack high-water or watchdog margin. See
[`reset-and-startup/vectors.json`](reset-and-startup/vectors.json) and
[`writer-consumer scenario`](reset-and-startup/probes/reset-timer-latch-ain0-5v-writer-consumer-scenario.json).

### OQ-RESET-008 addendum: `IDATA[0x2C]` direct-bit ownership

The 43 direct `RAM_2C` operands now have a per-bit writer/consumer crosswalk.
The source confirms that `RAM_2C.1` and `.3` are separate snapshots of
`RAM_2B.1` and `.5`; `.0` participates in the stationary-GBC/film branch;
`.2` gates multiple start/operating, learning and diagnostic paths; `.5` is a
knock indication latch; `.6` selects an NB transition/delay phase; and `.7` is
written from NB switching hysteresis or WB `AFR − ALF_2` comparison and then
controls correction direction. This narrows direct ownership, not runtime
coactivity or lifecycle. Generated `ram-pointer-table-audit.json` confirms that
the `OLT_DIAG_REQUEST` lists at `0xBB1E`, `0xBB63`, `0xBB7B` and `0xBBAA`
byte-match the reference BIN and serialize the whole byte through
`SET_RPL_RAM_PTR`; startup zero-fills it before runtime writers. Actual command
reachability, natural caller order, feature selection, race behavior, physical
signal scaling and reference-BIN provenance remain unresolved; package 2 stays
`PARTIAL` and no scenario status changes.

### OQ-RESET-008 addendum: `IDATA[0x25]` bit and byte-mask ownership

The source index has 35 named-bit and four whole-byte `RAM_25` operands. The
crosswalk now distinguishes knock-noise degraded-control latch, crank event-
spacing contribution to startup state, oxygen-sensor-heater diagnostic state,
two timed lambda-control abort bits, DSA diagnostic latch and a writer-only
idle/stationary qualification bit. `CODE[0x60DD]` both masks the live byte and
selects the portion published in `XDATA[0xF4CD]`; bits 1 and 7 lack direct
named-bit readers. These joins do not settle bit 7's diagnostic identity, mask
calibration meaning, computed aliases, natural event frequency, feature
coactivity or physical sensor wiring. Package 2 remains
`PARTIAL`; scenario statuses are unchanged.

### OQ-RESET-008 addendum: `IDATA[0x2D]` retained and A/C state

The source index identifies `RAM_2D.5` as a two-threshold vehicle-motion
hysteresis (`CODE[0x60F1]` set threshold, `CODE[0x60F0]` clear threshold),
`RAM_2D.6` as an A/C compensation state, and `.7` as an A/C thermal state
mirrored to `XDATA[0xF9A8].7`. Startup masks the byte with `0x1F`, clearing only
bits 5–7 and preserving bits 0–4; the latter have no direct named-bit operands.
Generated `ram-pointer-table-audit.json` byte-matches the six lists and shows
`RAM_2D` in the `OLT_DIAG_REQUEST` list at `0xBAD0`; command `0x0D` passes this
list to `SET_RPL_RAM_PTR`, which copies the whole byte into the response buffer.
Thus low-bit contents may be exposed by that serializer even though their
meaning and startup seed are unknown.
Physical speed/fan/compressor wiring, low-bit aliases, reset-seed behavior,
calibration scales and reference-BIN identity remain open. Package 2 stays
`PARTIAL`; no scenario is promoted.

### OQ-RESET-008 addendum: `IDATA[0x2E]` output and diagnostic state

The indexed source has 29 named-bit operands plus one whole-byte read for
`RAM_2E`. The crosswalk separates CE-lamp state/publication (`.0`), fan,
A/C-control and fuel-pump override branches (`.1..3`, gated by `RAM_79`), and
the four upper-bit P4 diagnostic-test states (`.4..7`). The only whole-byte
read is BIN PC `0xD4E9` (`E5 2E 54 F0`): the byte is masked to its upper nibble,
and a new low-nibble test setup is rejected while any upper-bit state is set.
Startup clears the byte, and the generated source/BIN table audit confirms
that none of the six `OLT_DIAG_REQUEST` lists includes it. This narrows source
ownership only: command ingress, test-result polarity,
P4 board wiring, output electrical levels, feature coactivity and reference-BIN
identity remain open. No scenario status changes; package 2 remains `PARTIAL`.

### OQ-RESET-008 addendum: Timer-1 sample sums and EX6 handoff

The source crosswalk separates the Timer-1 accumulator `RAM_30/31/56` and byte
count `RAM_32` from the event-gated EX6 snapshot `RAM_34/35/7F` plus `RAM_33`.
The two `Options.0` branches use different input arithmetic; the `EAL` window
and configured interrupt priorities prevent a partial Timer-1 update from
being copied by EX6 in the pinned source profile. Natural handoff cadence,
sample-count wrap, event coalescing/loss while EX6 is active, downstream mode
selection and source/BIN identity remain open. No scenario status changes;
package 2 stays `PARTIAL`.

### OQ-RESET-008 addendum: shared runtime override byte IDATA[0x7A]

The direct-byte crosswalk now joins all 46 named references (27 reads, 16
read-modify-writes and three whole-byte writes) to eight paired service setters
and their local consumers. It separates the direct byte at IDATA[0x7A] from the
UART parser bit RAM_2F.2, which merely has the same numeric bit address.
Source-visible overrides cover a lambda-correction value, the phase byte at
XDATA[0xFF47], an ignition-angle byte plus its gated extra term, the
injection-duration coefficient, an idle-air target, the base idle target at
XDATA[0xF849], and the selector-4 sensor-window conversion.

This closes the direct source-reference inventory, not the runtime contract:
service-payload units, natural command reachability, shared value lifetimes,
unguarded writers, physical signal meaning and selected-image identity remain
open. No scenario was promoted; package 2 remains PARTIAL.

### OQ-RESET-008 addendum: HSP writer and expiration of override bit 3 — 2026-10-31

The source RAM audit reveals one additional RAM_7A access beyond the 46
DEV_FLAGS operands: UART0's HSP_RI0_TI0 macro. When RAM_26.7 is active, the
first receive phase accepts 0xEE; on the following phase the handler clears
RAM_7E, reads S0BUF, and either exits on 0x88 or stores the byte to
XDATA[0xF88F] before ORL RAM_7A,#08h. Thus HSP sets the same direct
IDATA[0x7A].3 as the service handler. The 0x88 mode-exit path clears
RAM_26.7 only; it does not clear bit 3. A mainline consumer adds
XDATA[0xF88F] to the intermediate angle only when bits 2 and 3 are both set.
The UART ISR completes before foreground resumes, so this HSP path orders the
value store before its bit-3 publication; no natural activation or physical
angle effect is inferred.

All-bit expiration is also bounded more precisely. Timer 1 reaches its
whole-byte clear after the gated RAM_78 interval reaches 0x14, when
IDATA[0x92] is not 1 and is at least 0xFA; it clears IDATA[0x7A] with
other protocol state before receive-buffer reinitialization. Two additional
whole-byte clears are in conditional response helpers, at reference-BIN PCs
0xCD30 and 0xCDAC. The exact expiry duration, service-frame admission and
external meaning remain open. This resolves one source-level writer and one
bounded reset/expiration route, not all data lifetimes; no scenario is promoted
and package 2 remains PARTIAL.

### OQ-RESET-008 addendum: RAM_79 output-override lifetime — 2026-10-31

The pinned RAM/CFG crosswalk gives 19 direct RAM_79 operand sites (5 reads,
11 read-modify-writes and 3 whole-byte writes). Bits 0–3 gate the logical CE
lamp, fan, A/C and pre-start pump paths through IDATA[0x2E]; their local
consumers and status publications are now summarized in SPEC-reset-007,
SPEC-reset-030 and SOURCE-CENSUS.md. The bit-specific R3=6 setters first set a
mask, then read the selector-chosen service byte and update the matching
IDATA[0x2E] bit, without one EAL-off region spanning both. The Timer-1
protocol-timeout route can preempt this sequence and clear the byte after the
mask store but before the value-bit update. The resumed consumer then sees a
cleared gate and a newly written state bit. This is a source-permitted
interleave only; no natural service/timeout overlap or external output effect
was observed. Selector-to-wire mapping, timeout wall time and hardware
publisher/driver behavior remain open. No scenario is promoted; package 2
remains PARTIAL.

### OQ-RESET-008 addendum: purge override IDATA[0x7B] — 2026-10-31

The nine direct IDATA[0x7B] sites map one runtime mask, 0x04, to the
Hardware.1 purge-control branch. With the mask clear, the branch can update
the cold-temperature, purge-interval and indexed RPM/filling-calculation
paths. With the mask set, selected writes to XDATA[0xF806] are skipped. The
code_E38F service handler's R3=6 path sets the mask, then writes F806 as
either 0 or 0x40 from the selected XDATA[0xF706/0xF707] byte; R3=0 clears the
mask but does not clear F806. An eligible future mainline pass may replace the
value.

Because Timer 1's protocol-timeout clear can preempt between the mask store
and F806 store, the source allows the handler to return with a cleared mask
and a newly written F806 value. Natural overlap, external selector mapping,
timeout wall time, F806 scale and the physical purge-driver path remain open.
No scenario is promoted; package 2 remains PARTIAL.

### OQ-RESET-008 addendum: cross-module correction accumulator IDATA[0x6E]

The direct source census contains 18 operands across the main, narrowband and
wideband modules. The narrowband temperature-step branch applies a signed
±0x50 clamp, but the second indexed surface writer separately adds
(old_cell - new_cell) modulo 256 without a local clamp. The shared coefficient
consumer later saturates its published result to 0x0F/0xF0; this does not bound
the intermediate accumulator. Both learning modules have a first-entry path
that clears the shared byte under the same initialized-state flag.

The complete call order, narrowband/wideband coactivity, lifetime-wide numeric
range, natural cadence and reference-image identity remain open. Existing
scenario statuses are unchanged; package 2 remains PARTIAL.

### OQ-RESET-008 addendum: shared transmit count `IDATA[0x51]`

The source census now distinguishes the ordinary reply builder from the UART0
transmit consumer. Reply append helpers increment the byte count; the checksum
helper iterates that many bytes and appends one more. A zero count at that
checksum entry is not a no-op: the eight-bit `DJNZ` loop performs 256 reads.
The inline HSP producer in EX6 publishes a fixed count of nine after clearing
`RAM_2F.3/.0/.4` and `RAM_78`, then enables `REN0` and `TI0`; the configured EX6
priority is above UART0, so the UART consumer cannot preempt this producer.
The pinned image's `Hardware.5=0` does not by itself disable this producer:
the byte-matched crosswalk resolves the `code_299` test at `PC=0x0293` and both
outcomes converge at `0x02B1` before the macro call at `0x02C4`. Publication
has its own modulo-3 (`0x02CB`), HSP-request (`0x02E7`), and delta-threshold
(`0x02EB..0x02F0`) gates. The complete telemetry branch has not been shown to
be naturally reachable in the pinned reference-BIN profile; see
[`iex6-source-branch-crosswalk.md`](_generated/iex6-source-branch-crosswalk.md).

All 18 direct checksum callsites are now bounded for the pinned source/reference
image pair. Fixed code-table and ROM terminators give final appended lengths
below 256; the variable paths yield 5..197 and 6..124. The largest direct count
is 197. This closes the direct-call nonzero precondition for that image pair.
Indirect IDATA aliases, different image contents and reference-BIN path
reachability remain open.

The source audit identifies a permitted overlap: when its telemetry gate
qualifies during UART0 transmission, higher-priority EX6 can replace `RAM_51`
and the bank-7 pointer; neither ISR clears `EAL`, and the publisher has no
queue-idle check. This is static non-exclusion, not proof of a natural collision.
The source crosswalk now enumerates four UART instruction-boundary outcomes,
including stale-zero completion after HSP has published a new count of nine.
The ordinary-mode source cycle now excludes a second ordinary request while
its current reply is active: RX is disabled before dispatch and only re-armed
after the TX-complete flag and Timer-1 delay. Still open are ordinary-builder
reachability through exceptional cleanup or mode transitions, natural
reference-BIN observation of the byte stream/TX-complete state, and whether
intended event cadence or configuration prevents the HSP overlap.
The source-level HSP pointer handoff is now traced: EX6
leaves the packet pointer in bank 7, restores bank 5 before return, and the
lower-priority UART0 ISR selects/advances bank 7 while saving and restoring the
caller selector. But other procedures also use bank 7, and non-interference
between UART services is unproven. This does not prove reference-BIN identity or
on-wire packet order.
For `code_DBE3`, source also makes the post-`ORL A,#80h` zero branch unreachable;
an item count of zero consequently enters `COPY_XRAM` with `R2=0` and its
`DJNZ` counter runs 256 iterations, although the checksum count remains 5.
Reference-BIN reachability and the resulting destination effects remain open.
The shared-state crosswalk now also joins first-byte receive, frame completion,
the `0x28` Timer-1 receive-timeout threshold, ordinary response-start gating,
TX-complete publication and the source-level receive re-arm at `0x14`; the
separate `0xFA` cleanup branch is recorded. These are source-counter thresholds,
not elapsed time. Re-reading both the C509-L IEN3 bitfield table and the §7.1
interrupt diagram corrects the prior bit-alignment error: both place
`ECT1=IEN3.3`, matching the source's `ORL #0x08`/`ANL #0xF7`. The `SEND_RPL`
`0x32→0x33` interleaving is therefore a valid conditional source state-machine
case when CT1 actually overflows and the interrupt is admitted; its occurrence
inside this exact `SEND_RPL` window was not observed. Separate reset-started
Keil vectors do observe CT1-vector entry and increments, but the timeout state
varies with EVAL/checkpoint partitioning: a detailed stream reaches the local
`0x28` reaction, while an alternate stream remains enabled at a comparable
`T` count. A second byte remains pending after timeout in one bounded edge
replay. Physical cadence, script-independent timeout latency, alternate response
paths, command-level wire behavior, HSP/ordinary queue collision and
source/BIN-to-board identity remain open. The source census is not grounds to
promote a scenario; package 2 remains PARTIAL.

The generated bit xref now enumerates equal numeric values across direct-byte
and 8051 bit-address spaces. In particular, byte `IDATA[0x51]` (`RAM_51`) and
bit address `0x51` (`IDATA[0x2A].1`, `RAM_2A.1`) are distinct storage locations;
the former is the UART/HSP count and the latter is the startup-threshold flag.
This resolves the notation collision, not the remaining computed/indirect RAM
aliases or cross-context lifetime questions.
The ordinary-mode receive lockout now provides a source-level exclusion for a
second ordinary request until the current ordinary TX reaches its completion
and re-arm gates. HSP publication and exceptional cleanup/mode transitions can
still write the shared queue state; natural exclusion, event ordering and wire
behavior remain unverified.

### OQ-RESET-008 addendum: sampled-input counters `IDATA[0xC0..0xC2]`

The direct source graph is now joined across contexts. Startup clears
`0xC0..0xC2`; Timer 1 independently increments the three bytes after an armed
low-to-high `P3.5` sample; foreground conditionally exchanges one selected
byte with zero and publishes its previous value through `XDATA[0xF8AE]`.
These are three modulo-256 counters, not a carry-linked 24-bit counter. The
foreground branch compares its incremented `XDATA[0xF8AD]` against a quotient
from `CODE[0x5F63]` and direct bytes `IDATA[0x00]/[0x01]`: for `N=CODE[0x5F63]`,
the ordered checkpoints are `floor(N/3)→C0`, `floor(N/2)→C1`, and `N→C2`,
with only C2 resetting `F8AD`; the reference image has `N=0x1E`, hence
10/15/30. CFG maps this code to
reset-rooted `MOD00_FNDF24`; the source register-bank census establishes bank 0
for foreground, with startup `PSW=0` before interrupts and enabled ISRs
restoring the interrupted bank. Therefore the direct bytes alias bank-0
`R0/R1` at these comparisons in the pinned source configuration. The three
selector vectors confirm the local outcomes with an explicit bank-0 seed.
Reset-started default-input vectors with no RAM/SFR/port writes naturally reach
selector entry `0x4282` at 3,524,254 Keil STATES and the C0 decision checkpoint
at `PC=0x42BA` after 3,753,744 STATES (`XDATA[0xF8AD]=10`,
`XDATA[0xF8AE]=0`, `PSW=0x02`). The breakpoint is before `XCH`, so this closes
natural reachability for that local path in the selected C509-L simulator
profile, not ECU wall time or all profiles. Source-level Timer-1/foreground
ordering is bounded: one ISR increment or one `XCH` is the byte-level snapshot
point, so a pulse is either returned now or remains in the counter for the next
snapshot. The three counters update together inside Timer 1, and no EX6-root
access splits that group for foreground. Physical input mapping, natural C1/C2
selection, wall-time cadence and source/BIN identity remain open. No scenario
status changes and package 2 remains PARTIAL.

The seeded instruction-level BIN vector `TIMER1-COUNTER-ROLLOVER-08CC-SEEDED`
observes `FE FF 7F → FF 00 80` at `0xFF0008DF` and confirms that the armed bit
is consumed. Thus the independent byte-wrap behavior is now measured in both
the pinned source and this BIN path. It does not resolve natural Timer-1 entry,
external pin timing, foreground cadence, interrupt interleaving, or source/BIN
identity; the broader scenario remains partial.

The three local consumer vectors `FOREGROUND-C0-XCH-PUBLISH-SEEDED`,
`FOREGROUND-C1-XCH-PUBLISH-SEEDED`, and `FOREGROUND-C2-XCH-PUBLISH-SEEDED`
also pass their explicit snapshot assertions. They confirm per-branch exchange
and publication, including the C2-only clear of `XDATA[0xF8AD]`; they bypass
the selector comparisons and do not by themselves prove natural foreground
cadence or measure the source-derived atomic ordering against Timer 1.

The selector vectors `FOREGROUND-SELECT-C0-SEEDED`, `FOREGROUND-SELECT-C1-SEEDED`,
and `FOREGROUND-SELECT-C2-SEEDED` pass from the calculation entry at `0x4282`
with the pinned BIN's table byte `CODE[0x5F63]=0x1E` and explicit bank 0. The
seeded counter values exercise all three local comparison outcomes and match
the expected cleared byte/publication. The source crosswalk independently
establishes bank 0 for this reset-rooted foreground function, resolving the
direct-byte alias question for the pinned configuration. Reset-started vectors
`FOREGROUND-SELECT-NATURAL-ENTRY-01` and
`FOREGROUND-SELECT-NATURAL-BRANCH-01` confirm the selector entry and first C0
outcome under the simulator's default-input profile with no debugger state
writes. They do not qualify ECU wall time, natural C1/C2 events, or alternate
hardware profiles.

`FOREGROUND-SELECT-NO-MATCH-SEEDED` and
`FOREGROUND-SELECT-WRAP-NO-MATCH-SEEDED` also pass: unmatched 31 and the
`0xFF→0` increment leave C0/C1/C2 and the publication sentinel untouched at
the selector exit. This qualifies local fall-through and counter-byte wrap,
not the subsequent speed branch or natural scheduler timing.

### OQ-SENS-005 addendum: direct `TWAT` operand census — 2026-10-30

The hash-pinned source cross-reference now inventories 39 direct `TWAT` operand
sites: 35 reads and 4 writes across five ASM files. This closes the lexical
direct-reference count, not the semantic list of natural consumers. Call-site
reachability/cadence, final output effects, computed/generic `F9C8` reads, and
the fitted physical sensor remain open; OQ-SENS-005 and package 3 stay `PARTIAL`.

### OQ-RESET-009 addendum: source-flow partition — 2026-10-30

The reset-root branch inventory now has a reproducible first source-flow
partition: 714 branch points map into 16 physical source sections of the
startup/main-cycle body; 10 are macro-expanded RAM-capture guards, three are
HIP9011 ADC-polling branches, and 10 belong to the reset/OLT/Dallas-ID path.
The generated report records each PC and CFG edge, and all 737 decision
instructions still match the reference BIN byte-for-byte. At the time of this
entry the navigation/partitioning problem was resolved but 729 branch points
still lacked a dedicated semantic contract. Guards, state effects, transitions,
caller context and expected oracle results remained to be documented. No
scenario or package status changes; package 2 remains
`PARTIAL`, and the planned all-`PARTIAL` scenario audit remains deferred until
package 2 closes.

### OQ-RESET-009 addendum: idle and adaptation handoffs — 2026-10-30

`SPEC-reset-027` now distinguishes the startup phase candidate, the active idle
target/caller, idle regulator and adapter, NB adaptation, WB adaptation, and
the downstream injector/ignition event contracts. It records the exact
partial idle-state clear before regulator invocation, the `CODE[0x5F00].0`
adapter gate, the NB target byte, and the separate WB selector. The matrix
prevents a desired idle byte from being treated as physical stepper movement,
and a compare value from being treated as a measured ignition/injection event.

The 200 local branch outcomes do not prove natural invocation, cadence,
long-run state ownership, or physical output phase. `SPEC-reset-027` remains
`draft`; scenario statuses are unchanged, package 2 remains PARTIAL, and the
all-PARTIAL audit is still deferred.

### OQ-RESET-009 addendum: Launch setpoint producer — 2026-10-30

`SPEC-reset-016` now covers the Launch region's nine CFG branch sites and has
26 measured, debugger-seeded Keil C509-L vectors: 18 branch probes and eight
whole-block input/output scenarios. Every branch successor PC and every
expected snapshot matches. The two `CJNE` instructions whose
taken/fall-through edges share a PC also retain distinct observed carry states.
The whole-block cases exercise disabled/inhibit bypass, threshold equality and
greater-than, initial counter publication, table indexing, base clamp,
`0xFF` bypass, and RAM-capture lookup. Source-derived behavior now fixes the
raw speed gate, timer saturation, `counter >> 3` table index, 32-byte lookup
and minimum with the base cutoff byte. `TIMER1-09-reset-started-foreground-stage-order`
also reaches PC `0x219E` from reset with no RAM/SFR/port writes, but captures
only scheduler markers and divider state; it proves default no-crank
reachability, not active Launch state or calculation output. Timing against
physical vehicle speed, engineering-unit scale, and the downstream injector
response remain unresolved. The item remains draft, and package 2 remains
`PARTIAL`; no scenario status changed.

### OQ-RESET-009 addendum: Launch consumer linkage — 2026-10-30

The source-visible consumer for `XDATA[0xF9B7]` is now linked from
`SPEC-reset-016` to `SPEC-cut-001`. The ASEM/BIN listing path compares the
secondary threshold with `RPM`; an exceeded threshold sets shared cut state,
selects zero-index launch-angle offset, clears the two published duration
pairs, and enters the common cut route. At or below the threshold it computes
the byte difference and uses `CODE[0x5F16]` only for differences `0..6`.
These are source/static address-map semantics, not a measured reset-started
consumer trace or proof of physical injector cessation. Producer/consumer
timing, recovery and electrical output remain open; no scenario status changed.

### OQ-RESET-009 addendum: startup sensor and initial-state segment — 2026-10-30

`SPEC-reset-017` scopes 29 reset-root branches in the source-mapped initial
sensor/control-state segment (`0x1C3D..0x20A5`); CFG cross-check confirms all
29 belong to `startup-init` and none to the separately classified HIP9011
poll. The source-derived contract records the ADC 4 coolant path, ADC 1
throttle seed, ADC 0 battery-voltage range/fallback and quantization, optional
ADC 3 sample, temperature-indexed startup mixture/cold-start values, purge
selection, Timer-1 setup, and the start-position branch. Fifty-eight
debugger-seeded Keil C509-L instruction probes all ran via headless CLI and
matched their expected successor PCs; they do not verify calculated output
values or natural sensor behavior. Reset-started output probes with no
debugger state writes reach the first foreground boundary (`PC=0x2130`) and
record `F80B=0`, `T=F99B=F9C7=0xD7`, `F887=0x24`, `F888=0`, and `F87B=0x6B`.
The added `STARTUP-POSITION-SEQUENCE-20261030` captures the position gate and
the later boundary in one run: `F8C2=0`, `F9C2=0x02` at `0x20A6`, then
`F8C2=0x55` and `IDATA[0x64..0x65]=0x58/0x58` at `0x2130`. Thus the final
marker is not the earlier branch input, and the default simulator route
completes the active synchronization helper. `STARTUP-EAL-01` separately
observes EX0 inside that wait-loop. These are Keil-profile results, not a
physical input scale or board result. Any earlier statement that
`SPEC-reset-017` was locked is superseded. The item remains draft; package 2
stays PARTIAL and no scenario status changed.
Package 2 stays `PARTIAL`; the requested audit of all 43 `PARTIAL` scenarios
remains deferred until package 2 closes.

### OQ-RESET-009 addendum: reset-started initial marker seed — 2026-10-31

`STARTUP-RETAINED-MARKER-MATCH-SEED-20261031` starts from RESET, then seeds
`XDATA[0xF8C2]=0x55` and `XDATA[0xF9C2]=0x02` before executing firmware. At
`0x20A6` the marker is already zero; the first foreground boundary `0x2130`
matches the default route's observed `F845/F846=0x80/0x05` and
`IDATA[0x64..0x65]=0x58/0x58`. This narrows the reference-simulator result:
initially seeded marker state does not survive to that later gate in this
profile. The value is debugger-injected after RESET, so this does not establish
hardware XRAM retention, startup behavior on a matched ECU, or the separately
debugger-injected marker-match branch at `0x1957`. `SPEC-reset-017` remains
draft; no scenario status is promoted.

### OQ-RESET-009 addendum: startup ADC boundaries at family clock — 2026-10-31

The four AIN0 boundary inputs from the earlier 12-MHz Keil C509-L series were
repeated from RESET with the simulator configured to 16 MHz and no debugger
RAM/SFR/port writes. All reach `PC=0x2130` and reproduce the same raw byte and
startup result: `0x3C→F978=0x55/I_0050=0x80`,
`0x3D→0x07/0xFF`, `0xAD→0xD4/0x24`, and `0xAE→0x55/0x80`. The measured
vectors are `STARTUP-SUPPLY-RAW-*-16MHZ-20261031`; outputs are also recorded at
`F80D/F951`. This establishes repeatability only in the selected Keil model.
At the confirmed family clock, startup's `ADCON1=0` selects a 4-MHz ADC
conversion clock, above the C509-L manual's 2-MHz limit; simulator agreement
does not validate silicon accuracy or a physical sensor scale. No physical
input identity is inferred. `SPEC-reset-017` remains draft and no scenario
status is promoted.

### OQ-RESET-009 addendum: compare setup and first foreground admission — 2026-10-30

`SPEC-reset-018` adds the two CFG branch sites at `0x20D5` (compare-mode bit)
and `0x212D` (pending-latch gate), with both successor outcomes measured for
each site. Two reset-started Keil sequences without debugger state writes reach
`0x20D5`, `0x212D`, and `0x2130`; one additionally captures the exact default
branch path through `0x20FC`. The reference snapshot has `CODE[0x5F00]=0x16`,
`CODE[0x605C]=0xFF`, `IDATA[0x29].0=1` before the gate, and compare readback
`CC4EN=0x99` at admission. Thus the default profile falls through to the first
foreground pass without observing a zero-latch wait iteration. The measured
`CYCLE` values are Keil-specific and are not physical elapsed time. The
alternate compare configuration, natural wait-loop iteration, electrical
compare outputs, and board timing remain open.

The existing `TIMER1-09-reset-started-foreground-stage-order` vector provides
the end-to-end continuation of this gate: it samples the pending latch set at
`0x2130`, clear at admission `0x213E`, then visits `0x219E → 0x21D6 → 0x42E3
→ 0x4663` on the first default no-crank pass. It records PC, approximate Keil
STATES, latch, and divider only; it does not establish physical time or the
calculated outputs of those stages.

After this scope, four SPEC items cover 48/737 reset-root branch sites; 689
remain outside semantic sub-spec-items. Coverage audit: 292 rows, 2 locked,
28 with at least three reference-BIN vectors, and 681/681 referenced trace
files hash-verified; the evidence gate still fails. The completeness checker
remains open with 2,427 findings and 195/198 CFG functions lacking
module-semantic linkage. No scenario status changed; package 2 remains
`PARTIAL`, so the audit of all 43 `PARTIAL` scenarios is still deferred.

### OQ-RESET-009 addendum: early reset prologue — 2026-10-30

`SPEC-reset-019` records the source-derived reset-status split, ordinary
initialization, IDATA clear ranges, retained-marker/checksum gate, XDATA clear
windows, initial knock-threshold publication, and the `RAM_28.7` gate for
`HIP9011_INIT`. The two `DJNZ R0/R2` instructions are now supported by the
branch-probe generator; four test assertions cover taken/fall-through seeds in
the reset register bank. Keil CLI measured all 34 local successors for the 17
sites in `0x18E4..0x1C15`; every expected PC matched. They remain seeded
instruction probes, not natural system paths. Two sites overlap SPEC-reset-003
and are not counted twice. Five scopes cover 63/737 distinct reset-root sites;
674 remain outside. Coverage is 293 rows (2 locked; 29 with at least three
reference vectors), with 749/749 trace files hash-verified and no structural
count/ID/JSON/UTF-8 errors. The evidence gate fails; completeness reports 2,428
findings and 195/198 CFG functions without module-semantic linkage. All 47
extraction tests pass. Scenario totals/statuses are unchanged; package 2 stays
`PARTIAL`, and the requested review of all 43 `PARTIAL` scenarios remains
deferred until package 2 closes.

### OQ-RESET-009 addendum: reset-prologue completion checkpoint — 2026-10-30

Added reset-started reference-BIN vectors at the common continuation `0xFF001C3D` after the optional HIP9011 branch. The baseline and asserted memory runs use no debugger RAM/SFR/port writes and match all 17 expected PC/IDATA/XDATA fields. A separate asserted run matches PC and 14 named SFR values; the watchdog-state pair separately matches `PC`, `IEN0=0x10`, `IEN1=0x40`, and `WDTREL=0xE2`, recording the selected profile's SWDT-start and WDT-refresh-flag state. The selected default-input route reaches the checkpoint at 872,061 Keil STATES; this is simulator-profile evidence only, not alternate marker behavior, physical pin levels, fitted-board timing, or RAM retention after power loss. `SPEC-reset-019` now has 41 vectors (34 local branch outcomes and seven reset-started records across two checkpoints). Coverage audit: 293 rows, 2 locked, 29 with at least three reference vectors, 763/763 trace files hash-verified, and no structural count/ID/JSON/UTF-8 errors. The evidence gate still fails; completeness remains 2,428 findings / 195 of 198 CFG functions without module-semantic linkage. All 47 extraction tests pass. Scenario statuses are unchanged; package 2 remains `PARTIAL`, so the audit of all 43 `PARTIAL` scenarios remains deferred until package 2 closes.

### OQ-RESET-004 addendum: natural watchdog register sequence — 2026-10-30

Two reset-started Keil records without RAM/SFR/port seeds cover nine ordered
points from the early watchdog setup through `PC=0xFF001C3D`. The first
measured vector records the state; its asserted repeat matches all nine PCs,
cycle-counter samples, and `IEN0`/`IEN1`/`WDTREL` values. In this default
profile, the early `0x80` reload precedes the common `0xE2` reload; the WDT
refresh bit is observed set after each corresponding instruction, while the
SWDT bit remains set at the sampled points. This is a repeatability check on
one pinned image/project, not an independent binary or hardware validation.
The WDTS-selected alternate path, physical watchdog behavior and measured ECU
timing remain open. No scenario status changed; package 2 remains `PARTIAL`.

### OQ-RESET-004 addendum: complete source ADC prescaler census — 2026-10-31

The source census now decodes every pinned `READ_ADC` caller value and the
other conversion-start sites against the C509-L `ADCON1` bit map. Of 20
`READ_ADC` call sites, 18 select `fOSC/4`; only `B=0x08` and `B=0x59` select
`fOSC/16`. Timer-1 values `0x53/0x55`, fixed values `0x03`/`0x02`, HIP9011
`0x07`, and reset's zero initialization also select `/4`. At the confirmed
16-MHz January 7.2 family nominal, `/4` is 4 MHz, twice the C509-L manual's
2-MHz maximum; at the 12-MHz Keil project setting it is 3 MHz and still outside
that limit. The complete value/site table and bit decode are in
[`SOURCE-CENSUS.md`](reset-and-startup/SOURCE-CENSUS.md#family-clock-consequence-of-the-adc-selector-values).

This establishes the programmed source settings only. It does not prove the
fitted ECU uses this exact C509-L ADC profile or that out-of-limit conversions
fail. Keil vectors continue to establish digital control flow, not analog
accuracy or physical conversion time. The `N≤6` watchdog-poll allowance for
`ADCON1=0` is valid only under an ADC-clock-valid profile and must not be used
as the 16-MHz hardware timing bound. Whether a future OpenJ7 target should
preserve these legacy register values or select a datasheet-valid divider
remains a design decision; no behavior or scenario status is changed here.

### OQ-RESET-004/005 addendum: foreground refresh boundary — 2026-10-30

The reset-started foreground trace now samples nine consecutive instruction
boundaries from scheduler admission `0x2130` through return from the first task
initializer at `0x2141`. The pending latch is set at admission and clear at
`0x2132`; `IEN0` changes `0x9D→0xDD` across the WDT set at `0x2132`, remains
`0xDD` at `0x2136`, and reads `0x9D` at `0x2138`. The pinned BIN has no
explicit `IEN0` write in the intervening instructions. An asserted reset-start
repeat matches every captured PC, simulator cycle, latch, and selected SFR.
This is Keil-profile evidence compatible with the manual's two-instruction
refresh mechanism, not a silicon-level self-clear or physical timing proof.
`IEN1=0x60` was already set before this pair. No scenario status changed;
package 2 remains `PARTIAL`.

### OQ-RESET-005/006/007 addendum: natural Timer-1 stack window — 2026-10-30

The reset-started `TIMER1-11` series now has a full IDATA stack-window baseline
and an asserted repeat. All 20 entries at `0x061D` report `SP=0xC7`; the
caller frame is `A9 20`, and the interrupted-PC bytes are `B9 AD` for entries
1–16 then `BB AD` for entries 17–20. At release publication `0x064F`, both runs
match `SP=0xCD`, `PSW=0`, `IEN0=0x9D`, and `IDATA[0xC3..0xCD]`. This establishes
a 10-byte observed depth above reset `SP=0xC3` for this one Keil profile and
confirms a natural Timer-1 interrupt while the startup call frame is live. It
does not establish an all-path high-water, nested interrupt combination,
physical stack margin, or board behavior. No scenario status changed; package 2
remains `PARTIAL`.

### OQ-RESET-010..015 addendum: Timer-1 service-region contracts — 2026-10-30

Added six Tier-A subcontracts for the inline UART/timeout path, upper and lower
P4 timer groups, idle-stepper service, ADC accumulation, and PWM/P3.5/ISR tail.
Their exact branch-block scopes partition all 67 conditional blocks in
`MOD00_FN061D`; each of the 67 now has reference-BIN vectors for both local
successors (ADC polling loops retain their single-step treatment). This closes
the scope-index gap, not whole stateful paths: natural UART timeouts, output
driver behavior, stepper motion, ADC timing and hardware pin meaning remain
unverified. The six contracts stay `draft`; no scenario status changed.

Coverage integrity remains 293 rows, 2 locked, 31 with at least three
reference vectors, 0 structural count/ID/JSON/UTF-8 errors and 799/799 trace
files hash-verified; the Tier-A evidence gate remains FAIL. Completeness now
reports 2,433 findings and 195/198 CFG functions without semantic linkage; the
total rose from 2,428 as the six new draft Tier-A items became checker-visible.
All 49 extractor tests pass. Package 2 remains `PARTIAL`.

### [SUPERSEDED] OQ-RESET-009 addendum: ordered reset-root execution map — 2026-10-30

`SPEC-reset-005` expands the coarse pass table into an ordered crosswalk of all
branch-bearing regions of `MOD00_FNDF24`, including the main-loop work groups,
RAM-capture guards, HIP9011 startup poll and reset/device route. The source-flow
ledger assigns all 737 CFG branch PCs exactly once and matches them to the
pinned reference BIN (737/737). A separate rerun of the semantic-scope checker
shows 658/737 sites formally scoped and locally covered; 79 remain outside
anchored module spec-items. The earlier figure of 63/737 is superseded. The
table-only overview rows `SPEC-reset-016..024` are not recognized as detailed
spec-items. The region table resolves source ownership/order only, not all
branch semantics or natural execution. Scenario ledger remains unchanged;
package 2 remains `PARTIAL`, and the full `PARTIAL` acceptance audit remains
deferred until package 2 closes.

The checker now writes exact `unscoped_branch_sites` into
[`spec-completeness.json`](_generated/spec-completeness.json), along with a
candidate `spec_item` only when an existing vector has the same function and
instruction PC. All 79 currently unscoped PCs have such a candidate; none is
unmatched. This is recovery evidence, not formal contract coverage. PC
`0x217C` is tagged by existing vectors for both `SPEC-reset-016` and
`SPEC-reset-024`; source-flow ownership identifies it as a RAM-capture guard,
so final scope ownership must be normalized to the capture contract.

### OQ-RESET-004 addendum: conditional bounds for ADC stepper repeats — 2026-10-30

The two stepper wait/update loops that call the shared ADC helper with `B=0`
now have interrupt-free, no-retry source envelopes: at most `33+N` and `21+N`
instructions from one completed `SWDT` feed to the next feed on the repeating
branch. For a C509-L-valid `fOSC≤8 MHz` profile, `N≤6`; charging two machine
cycles to each instruction gives 78/54 cycles. This does not bound an exit
path, admitted ISR time, or additional conversion retries: both callers leave
global interrupts enabled, and `READ_ADC` can restart if `RAM_28.3` is raised.
The source census has not proven a maximum for that concurrent retry count, so
the watchdog safety contract remains `PARTIAL`; no scenario status changes.

### OQ-RESET-008 addendum: shared ADC invalidation latch `IDATA[0x28].3`

The pinned direct-operand census resolves the source roles of the one-bit
retry latch: generic and selector-2 acquisition helpers plus both inline
Timer-1 ADC branches clear before conversion and use `JBC` after reading the
result; accepted Timer-1 samples set the bit again. The EX0 knock macro sets it
before its own ADC, while the EX0 throttle event path sets it after the generic
helper returns. The configured forced nesting path places Timer 1 inside EX0,
so the source shape permits Timer 1 to invalidate a suspended EX0 conversion;
the existing trace does not inject or observe this ADC overlap.

Correction: the earlier numeric-suffix screen was mistakenly read as an
address map. Its `code_XXXX` suffix is a symbol name, not a physical PC, and the
report itself is superseded by the ASEM crosswalk. The pinned ASEM listing maps
`code_A5A2/A5A8` to `0xAE85/0xAE8B`, `code_E7C6/E7C8/E7CE` to
`0xDCD7/0xDCD9/0xDCDF`, and `code_E8CF` to `0xDDF4`; at those actual PCs the
reference BIN contains the matching code. Eight measured single-step vectors
now verify the generic and selector-2 helper clear/JBC branches and the two EX0
producer instructions. Together with the two Timer-1 latch-set probes at
`0x085D`/`0x088D`, this establishes local instruction behavior only; it does
not establish natural ADC overlap, a maximum retry count, source/release
provenance, all-path atomicity, or absence of indirect aliases. Keep the
watchdog deadline and cross-context scenario `PARTIAL`; do not promote these
isolated probes to a whole-transaction scenario result.

### OQ-RESET-008 addendum: one-wire ROM CFG linkage — 2026-10-30

The ASEM listing and generated CFG crosswalk bind the ROM transaction to four
entry points: `MOD00_FNDCF9` (presence/reset polling), `MOD00_FNDD48` (command
bits), `MOD00_FNDD7B` (one-byte read), and `MOD00_FNDDC2` (eight-byte assembly
and CRC). `SPEC-reset-008` now explicitly links those functions. A single
multi-function `branch_probe_gen.py` invocation generated 40 measured Keil
vectors for 20 branch sites: both successor PCs matched in all 40/40 probes.
The helper is covered by a regression test; the extractor suite passes 50/50.
The probes seed individual instructions and do not establish a natural timed
P9.3 waveform, fitted device compatibility, or successful physical transaction.
The module item remains `draft` until the hardware-facing assumptions are
resolved; no scenario status was promoted.

### OQ-RESET-009 addendum: reset device/OpenOLT branch contract — 2026-10-30

`SPEC-reset-020` now covers the reset device path at `0xDF24..0xDFB8`: XDATA
signature probing, the `IP0.6` gate, CODE-to-XDATA copy loop, repeat decision,
and ROM-ID source selection. All 10 branch sites have two debugger-seeded
successor checks; Keil measured 20/20 expected PCs. The copy algorithm and its
watchdog service points are source-derived, not measured as a full `0xF400`
byte transaction. The ROM-ID output buffer has a known memory-command consumer,
but its transfer protocol remains in `OQ-DIAG-006`. This bounded contract is
`locked`; it does not close physical RAM/port assumptions or the remaining
reset-root behavior.

### [SUPERSEDED] OQ-RESET-009 correction: branch-scope accounting — 2026-10-30

The eight new inline slices `SPEC-reset-025..032` scope 650 mainline branch
sites of `MOD00_FNDF24`; a headless Keil batch measured 1,300 local outcomes
with expected successors. The earlier claim that 87 other sites had formal
spec scopes was incorrect: the checker recognizes only 8 early sites in
`SPEC-reset-002/003`, so the verified total is 658/737 and 79 sites remain
outside anchored module contracts. Although the source-flow ledger assigns all
737 PCs to a source region and the all-Tier-A sweep exercised them, that does
not create module-level semantic coverage. The raw sweep is kept under
`docs/spec/_generated/`; its standard `CFG-*` IDs collide with existing module
IDs and are not merged into module vectors. The draft items remain draft until
guards, effects and cross-contract behavior are specified. Scenario statuses
are unchanged; package 2 remains PARTIAL.

### [SUPERSEDED] OQ-RESET-009 update: formal reset scope coverage — 2026-10-30

The previously unscoped branch PCs now have checker-visible contracts in
`SPEC-reset-016..024`. The current audit reports 737/737 reset-root branch sites
formally scoped and locally covered, plus 1,365/1,365 conditional successor
edges. This does not resolve the remaining draft semantics: `SPEC-reset-017`
and `SPEC-reset-025..032` still need contract-level closure; `018`, `019`,
`023`, and `024` are locked within their own boundaries. `OQ-RESET-012` now tracks
 only physical reset/power applicability; the reference-BIN/Keil startup, marker
 retention and natural bank-0 R0 target are measured. CFG-wide semantic linkage is still
only 7/198 functions, the completeness checker still fails, and the scenario
ledger remains 13 PASS / 43 PARTIAL / 51 OPEN / 15 other. The requested audit of
all PARTIAL scenarios stays deferred until package 2 closes.

### [RESOLVED] OQ-RESET-011 — ADC-busy self-loop oracle for HIP9011 — 2026-10-30

`SPEC-reset-021` describes the `ADCON0.4` polling loop and subsequent unsigned
clamp. The initial direct debugger write `ADCON0=0x10` did not persist through
the Keil peripheral model and remains excluded as a failed probe. The ambiguity
was resolved with a reference-BIN segment that begins before ADC setup: starting
at `0x1C10` executes the conversion-setup writes, the first stop captures
`D:0xD8=0x17`, and one poll returns to `PC=0x1C16`. A separate run reaches
`0x1C19` after the conversion completes; an idle-seeded control reaches that
address in two Keil states. The paired runs only establish the simulator path
and local branch behavior, not an ECU wall-time bound or analog input scale.
All six branch outcomes in this contract now have measured vectors, so the item
is locked for the bounded source-derived behavior. The original debugger-seed
mismatch remains preserved in the generated report, not in the accepted vector
journal. No scenario status is promoted by this resolution.

### OQ-SENS-003 addendum: full Tier-A ADC-busy seed audit — 2026-10-30

The all-function isolated branch sweep exercised 1,855 Tier-A branch PCs and
3,710 expected outcomes. Exactly six outcomes did not reach their requested PC:
the taken side of the `JB BSY,self` polls at `0x045E`, `0x0852`, `0x0885`,
`0xAE8B`, `0xDCDF`, and `0x1C16`. Each attempt debugger-wrote `ADCON0=0x10`;
the Keil C509-L peripheral model did not preserve the hardware-owned `BSY`
state, so these are rejected seeds, not accepted counterexamples to the source
condition. The `0x1C16` case is independently resolved by OQ-RESET-011's
ADC-started segment. The other five seed failures remain excluded from the
accepted vector journal; a natural ADC-started trace is required only where a
separate contract needs that specific polling edge. Of the 3,710 outcomes,
3,704 matched and remain in the generated sweep report. They were not merged
into module vectors: the standard `CFG-*` identifiers collide with 1,645
existing module records, so the temporary unassigned aggregate was removed.
This instruction-level sweep does not change the 122-scenario ledger or close
OQ-SENS-003's timing, interrupt, retry, physical-input, and failure/recovery
questions.

### OQ-RESET-009 addendum: startup charge-temperature and position sync — 2026-10-30

Source review completed the missing digital effects in `SPEC-reset-017` without
promoting its status. The reset path converts coolant temperature into the
independent `F887/F888` coordinate, interpolates the charge-temperature table
to `F87B` with branch-specific integer rounding, and computes the startup
injector-voltage map result in `IDATA[0x50]`. It then distinguishes the
retained-marker/start-position branches and records their state handshake,
watchdog servicing and publication order. The startup-charge table is 39 bytes
(`0x84E1..0x8507`). The initial description of the injector-map `0xFF`
endpoint refers only to the generic helper input: the later scalar-boundary
audit below establishes that ordinary startup arithmetic in the reference BIN
does not reach `q=0xFF` or read `0x71E8` through that map.

Two reset-started Keil C509-L measurements with no debugger state writes reach
`PC=0xFF002130`. They record `F80B=0`, `F99B=F9C7=0xD7`, `F887=0x24`,
`F888=0`, `I[0x49]=0xD7`, `F87B=0x6B`; the position snapshot additionally
records `F8C2=0x55`, `F9C1/F9C2=0/2`, `IDATA[0x22]=0`,
`IDATA[0x64..0x65]=0x58/0x58`, and `F845/F846=0x80/0x05`. The new two-checkpoint
reset-started vector `STARTUP-POSITION-SEQUENCE-20261030` captures the gate and
the later foreground boundary in the same 12 MHz Keil run, with no debugger
state writes: at `0x20A6`, `F8C2=0`, `F9C2=0x02`, `IDATA[0x22]=0`; at `0x2130`,
`F8C2=0x55`, and `IDATA[0x64]=IDATA[0x65]=0x58`. This proves that the final
marker value was written after the gate and that the default profile completes
the helper before foreground release. The separate `STARTUP-EAL-01` reset
trace also reaches the helper and observes EX0 inside its active wait-loop
without debugger state writes. `RESET-CHECKSUM-EAL-01` separately exercises
the `RAM_22.6` gate with a debugger-seeded sentinel; it is not a natural
retained-checksum case. The marker-match route from actual retained state,
physical stepper movement, wait duration on the target clock, calibration
lifecycle and system-level scenario coverage remain open. `SPEC-reset-017`
stays draft.
No scenario status changed; package 2 remains PARTIAL and the all-43-PARTIAL
audit is still deferred.

### OQ-RESET-009 addendum: knock/RPM and diagnostic runtime tail — 2026-10-30

Source review expanded `SPEC-reset-025` from a generic mainline description to
the exact knock-window publication, carry-sensitive `CJNE` gates, dynamic
correction, engine-state transition, divider outputs, bounded signed delta,
RPM coordinates and starter timer checks. Cross-contract extents now establish
that `CODE[0x613C..0x623B]` has 256 bytes and the three starter maps each have
39 bytes while their temperature index is `0..36`. The scope still does not
prove natural sensor timing, active-output wiring or the physical scale.

`SPEC-reset-032` now specifies the eight accumulated error masks, 64-entry
counter/status passes, CE publication, pending-message gates, high-speed
request, optional stepper parking, watchdog-reset checksum and non-reset
output-refresh path. Its checksum accumulator starts at `0x0001`; the two
local arithmetic examples are source-derived, not emulator outcomes. The 61
and 35 branch sites retain their measured local successor evidence (122 and
70 outcomes); neither item has a natural whole-flow stimulus. Both items stay
`draft`, no scenario status changes, package 2 remains PARTIAL, and the audit
of all 43 PARTIAL scenarios remains deferred until package 2 closes.

### OQ-RESET-009 addendum: load/correction integration map — 2026-10-30

`SPEC-reset-026` now separates the independent source selectors for base
throttle/pressure fill, 32×16 throttle correction, 32×32 pressure correction,
the optional `IDATA[0x20].4` modifier, and the temperature-weight surfaces.
It links each choice to its owning `SPEC-load-*` contract and distinguishes
the preceding `SPEC-reset-023` throttle-fill/dynamic-correction prelude from
the following 212-branch mainline slice. The contract explicitly avoids
promoting byte coordinates or intermediate pairs to physical air mass or final
injection duration, and records that `F82E/F82F`, `F808/F809` and `F869/F86A`
have multiple observed writers/readers.

This is a source-derived dependency and ownership map, not a natural
sensor→injection trace. The item stays `draft`: selector combinations,
competing-writer precedence, physical axis scales, and end-to-end consumption
remain open. The 424 local branch-outcome rows are unchanged, no scenario
status is promoted, package 2 remains PARTIAL, and the all-PARTIAL audit stays
deferred until that package closes.

### OQ-RESET-009 addendum: fuel-cut and purge map metadata — 2026-10-30

The pinned sample profile `j7esa_v0.4.9.j7` (SHA-256
`51B99AA1BAA609BD5BBD9EFA78E92366E9D6926A08D624DCFEEEBEBB2B4BFCD9`)
identifies `0x6F36` as a 32-point RPM-to-seconds map, `0x6FC4` as a
32-point RPM-to-crank-angle map, `0x8AC0`/`0x8AE0` as 32-byte throttle-percent
maps, and `0x746D` as a 16×16 purge map with RPM and mg/cycle axes. This is
metadata for that `.j7` file, not a proof that every BIN uses the same bytes or
scales. In particular, the source increments the `0x6F36`-seeded counter once
per foreground pass, so seconds cannot be derived until its cadence is known;
the scalar threshold records do not supply extracted units, and the numeric
meaning/output-driver mapping of `0x746D` remains unresolved. No scenario status
is promoted; reset-and-startup remains partial and the all-`PARTIAL` audit stays
deferred until the package closes.

### OQ-RESET-009 addendum: speed/RPM index table metadata — 2026-10-30

The same pinned `.j7` profile describes `CODE[0x9E3C]` as a 32-point
one-dimensional map: X is `(SPEED/RPM)*640`, Y is `Индекс`, and the descriptor
range is 0..24.21875. The reset-mainline source uses this table to transform a
bounded speed/RPM-derived index into `XDATA[0xF952]`. This resolves the table's
declared role in the sample profile, not the physical speed-sensor scale,
sampled-pulse cadence, BIN-to-map identity for other profiles, or the natural
reachability of the complete consumer chain. No scenario status is promoted.

### OQ-RESET-009 addendum: event, load-output and CE scalar labels — 2026-10-30

The pinned `.j7` profile supplies descriptive labels for the scalar inputs used
by `SPEC-reset-029`, `SPEC-reset-030` and `SPEC-reset-032`; the per-address
crosswalk is recorded in those contracts. These records identify declared
purpose in this calibration profile, but do not provide extracted physical
scale factors, prove identity with every BIN, or resolve competing-source
selection. Duplicate fan-threshold labels at `0x60C7/0x71C4` and
`0x60C8/0x71C5` remain separate addresses until the runtime selector is
established. No scenario status is promoted.

### OQ-RESET-009 addendum: startup `.j7` profile crosswalk — 2026-10-30

The pinned sample `.j7` classifies seven reset-startup CODE lookups as 1D maps
and 24 referenced values as independent one-byte scalar records; the exact
addresses, sample-profile labels, point counts and current contract owners are
recorded in `docs/spec/reset-and-startup/resources.md`. Error-mask addresses
`0x60DA..0x60DD` and equipment-flag address `0x60DE` are address entries in
flag records, not maps or scalars. This corrects the earlier undifferentiated
“tables” inventory without asserting physical scales or profile identity for
other BINs.

The source lookup extent is resolved: `j7es_data_area.asm` declares 33 bytes at
`0x6104..0x6124`, and the raw-ADC lookup uses byte 32 at `v=0xFF`. The exact
reference BIN (`j7esa_v0.4.9.bin`, SHA-256
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`) has
`0x17` at `0x6123` and `0x0A` at `0x6124`. The generic `.j7` count semantics are
also resolved for the inspected client: `CtpMaps.Entry2D` serializes `xPoints`
as a 16-bit count, `FirmwareManager.GetAxis` returns that many axis values,
and `RamTableManager.CaptureManager` allocates exactly that many captured
samples. Thus the sample descriptor's `x_points=32` means 32 editor/capture
values, not 32 intervals plus an implicit endpoint. The unresolved question is
whether this `.j7` is bound to the exact reference BIN/profile and why its
32-value descriptor is one byte shorter than the source-defined runtime lookup.
An audit of all seven startup maps finds this is the only extent mismatch: the
other six counts (39, 16, 32, 39, 39, 39) match the pinned source inventory,
including the 39-byte `0x84E1` row in `source/ram_map.txt`. Keep both extents
explicit; do not infer a resize or silently truncate either.

The `0x71E8` adjacency is not reached by the ordinary correction lookup in
that reference BIN. Bytes `CODE[0x60BA..0x60BF]=3D AE 39 EA 0D 68` make the
accepted input range `0x3D..0xAD` and fallback `0x68`; applying the source
scale yields maximum `q=0xD4` for admitted raw input and `q=0x55` for fallback.
The largest pair is therefore `0x71E5/0x71E6`. The `.j7` independently
describes `0x71E8` as the start of a 32-point knock-angle map; never concatenate
it with the 16-point `0x71D8` map. A changed calibration profile may have
different limits, while BIN-to-`.j7` pairing remains unproven.

An exploratory Keil edge run attempting to set `AIN0`/`AIN4` at time zero
produced no snapshot and no nonempty simulator log; it is not evidence and did
not alter scenario status. The runtime endpoint conclusion comes from the
pinned source declaration and exact BIN bytes; CTP metadata cardinality comes
from the inspected parser/consumer path. No scenario status is promoted.

The R11/124 netlist maps AN0/P7.0 to a nominal 0.21475875 KL15 divider and
shows VAREF filtered from the `VS` rail through R39/C105; the drawing connects
`VS` to DA4 (TLE4264G), nominally 5 V. Under an ideal 5 V reference, zero
VAGND, and no tolerance/loading/error, BIN validity codes `0x3D..0xAD`
correspond approximately to battery voltage `5.55..15.82 V`. This is a
conditional board plausibility estimate, not an established BIN/board pairing
or measured sensor scale. Keep actual VAREF, component tolerance, and reference
image identity open; the detailed crosswalk is in
[`janvar72-board-evidence.md`](../janvar72-board-evidence.md).

### OQ-RESET-009 addendum: full valid-raw interpolation sweep — 2026-10-30

An exhaustive integer check against the exact reference BIN evaluated every
accepted channel-0 raw byte (`0x3D..0xAD`, 113 inputs) through the documented
voltage scaling and `0x71D8` lookup. The resulting `q` is nondecreasing from
`0x07` to `0xD4`; `IDATA[0x50]` is nonincreasing from `0xFF` to `0x24`. The
16-byte lookup itself is nonincreasing. This is a reproducible static oracle,
not a simulator trace or proof of natural ADC timing/physical scale. Keep the
runtime edge-input and BIN/board pairing questions open; no scenario status is
promoted. See `SPEC-reset-017` for the exact table bytes and boundary vectors.

### OQ-RESET-008 addendum: Timer-1 sample group / EX6 publication — 2026-10-30

The shared sample group is now joined across its two pinned-source owners in
`SPEC-reset-014`: Timer 1 accumulates either a 24-bit raw sum or a calibrated
16-bit sum, with an 8-bit accepted-sample count; EX6 conditionally publishes
the group to `IDATA[0x34..0x35]`, `0x33`, and `0x7F`, then clears the source
accumulators. Under the startup priority profile, EX6 outranks Timer 1, and the
Timer-1 multi-byte update masks `EAL`; this excludes a torn read for this owner
pair in that source profile. Direct operand counts and source gates are in the
source census. Natural publication cadence, exact source/reference-BIN
identity, selected runtime option, full consumer formulas, and aliases or
lifetimes elsewhere in RAM remain unresolved. This is source-contract progress,
not a simulator result; scenario statuses and package-2 status are unchanged.

### OQ-RESET-008 addendum: mode-selected reuse of `IDATA[0x64..0x67]` — 2026-10-30

The pinned direct-operand crosswalk now joins the owners of
`MOD00_VAR64..67` across startup, Timer 1, foreground calculations and
other modules. It records 32/24/17/8 direct references respectively and
separates those byte addresses from the numerically colliding bit addresses
`IDATA[0x2C].4..7`. `CODE[0x5F00].0` selects different roles for the latter two
cells: the set branch makes Timer 1 copy the requested position to the current
position and bypass the step-state/delay path; startup configures COMSET on that
branch, where its interrupt advances the compare state modulo four, while a
gated foreground path stores a mapped result in the step-state cell. The clear
branch uses the cells for the step ramp and delay. The selected reference BIN
has `CODE[0x5F00]=0x16`, so its observed profile does not exercise the alternate
COMSET route. This conditional reuse narrows the RAM ownership question, but
does not prove source/BIN identity, natural COMSET delivery, all writer
lifetimes, computed aliases, physical units, or stack/deadline safety. No
scenario status changes; reset-and-startup remains `PARTIAL`.

### OQ-RESET-008 addendum: RAM references expanded at macro call-sites — 2026-10-30

The source cross-reference now expands known macro calls, including nested
calls, and reports 38 named RAM references at 11 call-sites. Each row retains
the caller file, line and code label, macro chain, macro definition and
expanded instruction; inspect `source-xref.json` and `source-bit-xref.md`.
This closes the earlier tooling gap for statically named references inside
recognized macro invocations, not the shared-state contract itself. The
expander lists both compile-time `IF/ELSE` branches without selecting a build
profile. A separate address-containment check maps ten call-sites (30
references) into five reference-BIN CFG functions and leaves `code_C5B4` (8
references) without a containing function. Because source/BIN identity is not
established, these are navigation candidates, not owner links. Computed address
aliases, source-to-BIN function identity, natural reachability, writer
lifetimes, update precedence and whole-byte overlap remain unresolved. No
scenario status changes; reset-and-startup remains `PARTIAL`.

### OQ-RESET-008 addendum: `SEND_RPL` threshold window probes — 2026-10-30

Three Keil instruction probes now record the local `RAM_78` threshold behavior
against the reference BIN (`SHA-256 64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`).
Starting at the verified `SEND_RPL` entry `0xD1E1`, a debugger-seeded value
`0x32` reaches the `START_RPL` call at `0xD1EF`; `0x33` reaches the alternative
branch at `0xD1F7`. A third probe stops at `0xD1E8` after the first comparison,
then changes `IDATA[0x78]` from `0x32` to `0x33` through a debugger action; the
next observed PC is `0xD1F7`. The pinned ASEM listing maps source label
`code_DBCE` to PC `0xD1F7` and `code_DBD1` to `0xD1FA`; those numeric suffixes
are labels, not BIN addresses. Raw input and measured snapshots are retained in
[`ram78-response-window-probes.json`](_generated/ram78-response-window-probes.json)
and [`ram78-response-window-vectors.generated.json`](_generated/ram78-response-window-vectors.generated.json).
These are debugger-seeded branch checks, not a CT1 interrupt inside the tested
`SEND_RPL` instruction window. Separate reset-started vectors
`DIAG-INTERBYTE-02..04` now observe CT1 admission and `IDATA[0x78]` changes in
Keil, but do not establish the specific foreground interleaving or collision
frequency. No scenario status changes; reset-and-startup remains `PARTIAL`.

The startup register writes are byte-matched in the reference BIN at
`PC=0x1A36..0x1A4B`. Together with the C509-L manual they narrow the conditional
time scale: `CT1CON=0x43`, `RMAP`-selected reload `0xFE0C`, and the manual
prescaler map give 500 ticks at `fOSC/16`, or `8000/fOSC` seconds per ideal
overflow. The user confirms a family-wide `16 MHz` nominal crystal for Январь
7.2, so the ideal period is `0.5 ms`; 39–40 serviced intervals would be about
`19.5–20 ms`. The separate 12 MHz Keil project setting is not the ECU clock.
Crystal tolerance for a particular board, accepted CT1F cadence, threshold
response, and physical timeout remain unmeasured. The formula is recorded in
`reset-and-startup/SPEC.md` and `reset-and-startup/SOURCE-CENSUS.md`; simulator
admission does not qualify those quantities or promote any scenario.

### OQ-RESET-009 addendum: reset-started ADC0 boundary measurements — 2026-10-30

Four Keil C509-L runs now exercise `AIN0=1.18/1.20/3.40/3.42 V` from reset,
with `AIN4=5.0 V` held as a separate simulator input and no debugger RAM, SFR,
or port writes. Each reaches `PC=0x2130`; observed raw ADC0 is
`0x3C/0x3D/0xAD/0xAE`, with matching `F978` and `IDATA[0x50]` pairs
`(0x55,0x80)/(0x07,0xFF)/(0xD4,0x24)/(0x55,0x80)`. This upgrades these four
boundary points from static calculations to measured simulator traces only.
All 3,629 referenced traces pass SHA-256 verification. The AIN voltages are
VTREG stimuli, not calibrated ECU input voltages; BIN/board identity, physical
sensor scale, natural ADC cadence, and end-to-end calibration consumers remain
open. No scenario status is promoted; reset-and-startup remains `PARTIAL`.

### OQ-RESET-009 addendum: CE state-machine contract — 2026-10-30

`SPEC-reset-032` now records the source-defined caller gates, delayed-publication
path, knock timer override, RPM hysteresis and temperature-state sequence for
the internal CE request. The modulo-256 threshold arithmetic, strict comparison
boundaries and state bytes `0x80`, `0x20`, and `0x68` are explicit; the five
calibration bytes are cross-checked against the exact reference BIN. This closes
the missing algorithm description, not its runtime evidence: no vector matrix
yet exercises every threshold transition, output polarity/pin mapping is
unknown, and no natural fault/message or running-engine stop trace exists.
`SPEC-reset-032` remains draft, scenario statuses are unchanged, and
reset-and-startup remains `PARTIAL`.

### OQ-RESET-009 addendum: error-list bounds and XDATA alias — 2026-10-30

`SPEC-reset-032` defines the eight masked OR-accumulators, the 64-index
event/status/decay passes, active-error predicate, and internal error-list
builder. Static instruction review shows four successive writes per emitted
element, but the next element overwrites the prior zero terminator: the effective
layout is three bytes `[code_hi, code_lo, status]` per entry and one trailing
zero. With the 64-index loop bound, the largest list occupies
`XDATA[0xF400..0xF4C0]`; it does not intersect knock counter `0xF4C9`, masks
`0xF4CA..0xF4D1`, or the counter array beginning `0xF4D2`. The call order
(`0x4553` decay, `0x4556` list builder, `0x4559` CE logic and `0x4578` knock
counter read) therefore does not produce the previously suspected overwrite.

The first synthetic 64-status run is retained as [input](reset-and-startup/probes/error-list-overlay-64.json)
and [original output](_generated/error-list-overlay-64-result.json), but its
staged Keil project selected DLL model `-p517A` and omitted C509-L CPU extensions;
that zero-count observation was a configuration artifact and is not an oracle.
The adapter now stages C509-L simulator projects with `MOD517DP/MOD517AU` and
the `-p509` DLL model, without modifying the source project. The corrected run
is recorded in [raw output](_generated/error-list-overlay-64-c509profile-result.json):
after reset naturally reaches `0x4556`, debugger-seeded `XDATA[0xF512..0xF551]`
causes 64 entries; at `0xC155`, `IDATA[0x93]=64`, `DPSEL=0`, and `DPTR0=0xF552`.
All 193 bytes `XDATA[0xF400..0xF4C0]` match the reference BIN's 64 code pairs,
seeded statuses, and terminal zero exactly. This validates only the local helper
under the corrected simulator profile; natural co-occurrence of all statuses,
full state lifecycle, transport semantics, and remaining Tier-A paths remain
open. The contract stays draft; no scenario status changes.

### OQ-RESET-008 addendum: cross-root ownership of runtime bytes — 2026-10-31

The generated RAM-owner crosswalk's remaining family of handoff candidates is
now reviewed against the pinned source statements. This resolves the visible
producer/consumer roles for these named bytes, but not their natural scheduling
or complete live ranges:

| IDATA | Source role and root contexts | Remaining lifecycle question |
|---|---|---|
| `0x20/0x21` (`MOD00_VAR20/MOD00_VAR21`) | Reset and each admitted foreground scheduler pass call the initializer. It reloads `MOD00_VAR20` from `CODE[0x6051]`; `MOD00_VAR21` is rebuilt from `CODE[0x6052]`, `CODE[0x5F02].0`, and the documented bit-5 predicate, then committed as one byte. In pinned `j7esa_v0.4.9.bin`, `CODE[0x6051]=0x19`, `CODE[0x6052]=0x52`, and `CODE[0x5F02]=0`, so `Hardware.5=0` bypasses the `RAM_22.4` predicate and every call publishes `0x52`. The matched store candidates are `0xE7D2` and `0xE80B`. Startup call precedes global interrupt enable; recurring call is unmasked. | Each byte store is coherent. In this BIN the old and new `MOD00_VAR21` values are both `0x52`, so a preempting ISR sees no value transition; `P9.6` is cleared before the store on every call. The alternate `Hardware.5=1` branch is not qualified for this image. Natural ISR timing in the helper and physical output effect remain unmeasured. See `SPEC-reset-007` and `SOURCE-CENSUS.md`. |
| `0x10..0x17` (`RAM_10..RAM_17`) | EX6 event index 8 writes one selected four-byte phase group through fixed direct operands (`0x03EC..0x0429`; `SPEC-reset-040`): `IDATA[0x43].0=1` selects `[0x10..0x13]`, zero selects `[0x14..0x17]`. When `DEV_FLAGS & 0x04` is set, reset/mainline `MOD00_FNDF24` copies indirect `IDATA[0x80..0x87]` over all eight bytes in order `[0x14..0x17]`, then `[0x10..0x13]` (`0x2FDC..0x2FF1`) and clears `IDATA[0x59]` at `0x2FF3`. All direct/indirect source sites match the pinned listing/BIN. The copy has no local EAL mask; it inherits interrupt-enable state. | Source order determines the conditional outcome if EX6 is admitted. If it writes the group currently midway through the copy, its four ISR stores complete first, then the resumed mainline overwrites the not-yet-copied suffix: the final group can mix the ISR prefix with the mainline suffix. If EX6 writes the group before its first mainline store, the subsequent four-byte copy replaces the whole ISR update; if it runs after that group’s last store, its full update remains. Writing the other group while that group is still pending is likewise overwritten later. These are instruction-order consequences, not observed natural interleavings. Mainline-gate/EX6 overlap, natural admission, generation identity and downstream effect remain unmeasured; existing `SPEC-reset-040` vectors cover local EX6 outcomes, not the cross-root interleave. See `SPEC-reset-007` and the source crosswalk. |
| `0x3D..0x3F` (`RAM_3D..RAM_3F`, with `0x3C` as the adjacent active byte) | Reset seeds active/shadow phase bytes from `CODE[0x5FF8..0x5FF9]`; the foreground phase path recalculates `0x3E/0x3F` and brackets those two stores with `CLR EAL`/`SETB EAL`. EX6 reads the phase state and copies shadow bytes into the active pair. The foreground injection-phase calculation also reads the pair. | The interrupt-masked publication of `0x3E/0x3F` is explicit, but the complete producer/EX6/foreground event order and physical angle scale are not established here. See the crank/injection contracts. |
| `0x38..0x39` (`RAM_38:RAM_39`, baseline `RAM_36:RAM_37`) | EX6 uses the first capture only to seed the baseline. Later captures publish the unsigned modulo-`2^16` delta low byte then high byte (`0x0388/0x038D`) and set `RAM_28.6` afterward (`0x038F`). Four measured reference-BIN probes verify baseline-only, positive, borrow-propagation and 16-bit-wrap cases. Foreground `JBC RAM_28.6` at `0x2324` claims the handoff and snapshots both bytes with `EAL=0`; DAD/GBC readers likewise mask the pair loads. | A new EX6 between the claim and `CLR EAL` can publish a new pair and leave the flag set while the current pass snapshots that pair, permitting repeated processing on a later pass. `ENG_STOP` clears the bytes sequentially (`0x2288/0x228A`) without a local EAL mask; whether EX6 can be admitted there with the baseline gate active is unresolved. Natural event cadence, physical units and downstream consequence remain under the crank/fuel contracts. See `SPEC-reset-007` and `SPEC-reset-040`. |
| `0x45` (`RAM_45`, paired with `0x44`) | Foreground writes the converted interval low byte at PC `0x3E1D`, then high byte at `0x3E1F`; `EAL` remains set and there is no intervening instruction. The `0x0093` compare ISR reads both bytes and adds the LE16 value to one `CM4..CM7` register. Thus an eligible pending IRQ admitted at the boundary after the low-byte store can consume new-low/old-high. | This mixed-generation read is source-permitted but has not been observed in a natural trace. Actual request timing/admission, compare clock scale and output effect remain open under `OQ-RESET-014`; do not infer a reproduced race from forced-handler tests. |
| `0x47..0x48` (`PRESS_LO/PRESS_HI`) | The shared DAD helper stores a two-byte pressure result low byte then high byte, mirrors it to diagnostic `XDATA[0xF876..0xF877]`, and updates the filtered pair at `XDATA[0xF896..0xF897]`. Reset-root `BOOST_CONTROL` reads low at BIN `PC=0xE5E0` and high at `0xE5E4`; EX0 can call the same DAD writer, whose stores map to `0xE1EB/0xE1ED`. | If EX0 is accepted after the foreground low read and its gated DAD path reaches both stores, the resumed foreground subtraction can combine old-low/new-high. This is a conditional source-permitted interleave, not a naturally observed event. EX0 admission/gates, natural order, physical pressure scale and any output consequence remain open. |
| `0x4E` (`TWAT_RT`) | The two reset-root writers and their exact `/5`, `+3` versus `+2`, modulo-256, and `0x24` clamp formulas are recorded in `reset-and-startup/SPEC.md`; the selector is one byte, distinct from `TWAT` at `0x49`. Reset and EX0 paths use it to select temperature-dependent constants/tables. | A selector store cannot tear, but temperature and selector are not published as a versioned pair. Freshness at each consumer, any natural cross-generation observation, and physical temperature conversion remain unresolved under the sensor contract. |
| `0x4F` (`RAM_4F`) | Foreground stores the selected/interpolated initial injection-time correction, or `0x80` on the alternate route. The EX0 injection-duration path consumes it in the multiply/conditional-add sequence. | Source ownership is joined; correction scale, natural producer-before-consumer order and profile-specific eligibility remain in the fuel contracts. |
| `0x50` (`RAM_50`) | Reset computes the injector-voltage map byte from normalized `F978` and `CODE[0x71D8..]` at `PC=0x200E` before enabling EX0 at `0x208E`; later mainline refreshes it at `0x26D8` and mirrors to `F850`. EX0 reads the byte at `0x1592`/`0x17B5`; mainline also reads it at `0x30AA`. Each publication is one byte, so the EX0 reader sees an old or new complete value, not a torn one. | Local source/BIN ownership and startup-before-EX0 order are bounded; which generation a naturally interleaved EX0 consumes, map scale, and update cadence remain unmeasured. See `SPEC-reset-007`, `SPEC-reset-017/026`, and the injection contract. |
| `0x54`, `0x55`, `0x57`, `0x58` (`RPM_1`, `RPM`, `RPM_RT`, `RPM_RT_32`) | Reset initializes all four bytes before EX0 enable; mainline republishes them in that order as individual byte stores, and `ENG_STOP` clears them individually. EX0 readers use the raw RPM and derived lookup coordinates. The update path has no local `CLR EAL` around the group. | An EX0 admitted between mainline publication or stop-clear stores may observe a mixed-generation tuple, though no natural occurrence or actuator consequence has been measured. Do not mistake the separate `F8AF` clamp for a clamp of `IDATA[0x55]`; units, lookup semantics and natural timing stay with the crank/fuel contracts. See `SPEC-reset-007`. |
| `0x59` | EX0 computes a correction from `XDATA[0xF9B7]−IDATA[0x55]`, writes the result or zero to `IDATA[0x69]`, then publishes `IDATA[0x59]` from `CODE[0x5F16..0x5F1C]` (values 6…0 for differences 0…6, otherwise zero); a reset-root path also clears `0x59`. EX6 reads `0x59` only under `IDATA[0x27].6` and applies it to selected angle bytes. | EX6 outranks EX0 and sees a stable whole byte for its active handler. If admitted between the two EX0 stores, it could see the new `0x69` with the previous `0x59`; no natural occurrence or same-event effect is established. The angle scale and cadence remain open. See `SPEC-reset-007` and `SPEC-reset-040`. |
| `0x5C`, `0x5D`, `0x5F` (`GBC_RT`, `GBC_RT_32`, `RPM_GBC_3D_RT`) | EX0 quantizes the current filling value and sequentially publishes the three lookup coordinates. Reset-root fuel/map consumers and lambda/learning paths read them. | A concrete source-permitted cross-publication path is now identified: the narrowband-learning gate reads `0x5F` before calling `NBL_LEARN`, whose initialization arm snapshots `0x5D`. Whether EX0 naturally lands in that interval, how often the guarded arm is selected in the reference profile, and the update cadence remain unmeasured; value units and map contracts stay with `MOD05`/mixture. |
| `0x61` | Reset seeds the byte from the temperature-indexed table before EX0 enable. Mainline copies the current calculated value only while bit 0 of `IDATA[0x7A]` is clear. An internal selector reads the selected `XDATA[0xF706/0xF707]`, sets that bit, then publishes the byte; clearing the bit does not itself restore the calculated value. EX0, EX6 and mixture-control paths read the byte. | The byte is published atomically, but the override bit and target are separate stores, so an EX0 between them can use the old complete target. Natural diagnostic route/order, update cadence and physical target scale remain unverified. The dispatcher selector is not identified here as a wire-level command. See `SPEC-reset-007`, the sensor and mixture contracts, and the direct-byte override crosswalk in `SOURCE-CENSUS.md`. |
| `0xA8` | Indirect `IDATA[0xA8]` is a UART-divisor shadow. It is distinct from direct SFR `IEN0@0xA8`; `S0RELL` is a third location at direct address `0xAA`. Reset initializes the shadow and `S0RELL` to `0xD0`; in the pinned `0x81` handler, active-session/response-idle gates plus raw secondary selector `0x26` write `0xF3`, and selector `0x39` writes `0xF7`. The selector comes from `XDATA[0xF706]` when `RAM_2F.7=1`, otherwise `[0xF705]`; command-byte location shifts from `[0xF705]` to `[0xF704]` in the same way. Recovery restores `0xD0`. In ordinary source flow, first RX clears `RAM_2F.1`, response formatting publishes the shadow, TX completion sets `.1`, and Timer 1 later copies it to `S0RELL` when the response counter reaches 1. Three seeded `SPEC-reset-055` vectors distinguish indirect IDATA from direct `IEN0` and measure the initializer. | Static selector-to-divisor conditions and ordinary producer-before-consumer order are source-defined. Natural ingress of either raw selector, meaning of the selector bytes, resulting UART cadence/wire behavior, and HSP/cleanup interactions remain unmeasured. Keep direct SFR and indirect IDATA separate. |
| `0x80..0x8F` | Reset-root fills four consecutive four-byte records from `0x80` through `0x8F`; each four-byte store group is bracketed by `CLR EAL`/`SETB EAL`. EX6 copies selector state from a 0–3 counter and maps it to record starts `0x88`, `0x8C`, `0x80`, `0x84`, then copies the selected four bytes into one of two four-byte destinations. For event index 8, selector snapshot and selected-record read occur in one non-reentrant EX6 path; current-event selector updates precede the snapshot. Four Keil CLI probes seed selectors 0–3 with distinct source bytes and confirm each full four-byte mapping on the reference BIN; the reset-started trace separately observes all four producer writes. | One event uses a consistent selector and a complete record. The whole buffer is not atomic: natural selector/event order relative to the four inter-record windows, whether adjacent records belong to different fill passes, and whether all selector values occur naturally remain unmeasured. Record-unit interpretation remains with the calibration/crank contracts. |
| `0x69` (`RAM_69`) | EX0 derives this byte from `XDATA[0xF9B7]−IDATA[0x55]` (zero on borrow); the same difference selects `IDATA[0x59]` from `CODE[0x5F16..0x5F1C]` for values 0–6, zero for values ≥7, and the first table byte on borrow. Reset initializes it on startup/alternate paths. The foreground ignition-cut section compares it with the incrementing `RAM_68` cadence and sets the cut-request bit in `XDATA[0xFA9B]`. | This is a source-defined shared numeric input to the counter threshold and launch-angle-offset paths, not proof that both consumers naturally run together. Natural call cadence, threshold meaning in physical units, launch gate eligibility and event-to-output effects remain open. See `SPEC-reset-044` and the `0x59` row. |
| `0x71` (`RAM_71`) | EX0 publishes one selected mask with a single `ORL IDATA[0x71],A` instruction; each foreground consumer clears only its selected bit within a short `EAL=0` read/modify/write. Repeated same-mask events coalesce; a later accepted EX0 may republish after `EAL` is restored. | Producer/consumer order and byte-level preservation are source/BIN-resolved; natural event cadence, gate eligibility and downstream ignition effect remain in the knock contract. |

#### Сверка остальных cross-root кандидатов RAM-аудита

Generated `source-ram-owner-audit.json` marks 69 byte cells as reset/interrupt
handoff candidates; this is a conservative static owner index, not a claim that
all candidates share one live value in the selected BIN. Candidates not
expanded as separate rows above are already scoped elsewhere: `IDATA[0x00]`
(`RAM_0`) is saved, reused by Timer 1 through bank-0 `R0` as a PWM value and
pointer to `IDATA[0xC0..0xC2]`, then restored by the ISR epilogue. That is
temporary-register preservation plus separate counter updates, not publication
of a new foreground value at address `0x00`; `IDATA[0x2B]` is split into 87 bit-specific roles
in the earlier crosswalk; byte `IDATA[0x4D]` (`MOD03_VAR22`) is the reset/EX6
baseline path in `SPEC-sensors-007`; its reset writer, EX6 reader, selector-6
carry behavior and zero-floored unsigned-difference result are now source/BIN
crosswalked. Its sensor-side residual uses `MOD03_VAR23`; the residual pair's
physical RAM alias remains open. This byte is distinct from bit address
`0x4D` (`RAM_29.5`,
`IDATA[0x49].5`). Natural event reachability/cadence and hardware mapping remain
open.
`IDATA[0x66]` is the mutually profile-gated stepper/compare state in
`SPEC-reset-007`; `IDATA[0x79]` is the four-mask output override described in
the addendum below; and `IDATA[0x7E]` has ordinary-RX and HSP meanings in its
mode-dependent lifetime addendum. Their source ownership is accounted for,
but each retains its stated profile, natural-order or hardware limits.

For `PRESS_LO/PRESS_HI`, `SPEC-reset-007` now records the exact source order:
IDATA and diagnostic-XDATA publication are low-byte then high-byte; the
filtered XDATA pair is read low/high and written high/low; subsequent direct
consumers read the IDATA bytes separately. No local `EAL` mask surrounds these
two-byte sequences. An interrupt between byte operations could therefore
expose a mixed-generation pair, but this is a conditional source-level
possibility, not a naturally observed event or a proven runtime defect. Natural
admission and producer/consumer order remain open.

The static call/site crosswalk now resolves one specific reset/EX0 case:
reset-root calls `BOOST_CONTROL` at source line 10401 (BIN call `0x3C0A`), whose
two pressure loads are at `0xE5E0` and `0xE5E4`; EX0 calls `CALC_DAD_VALUE` at
source lines 2244 or 2251, and the common writer stores low/high at
`0xE1EB/0xE1ED`. An accepted EX0 between the mainline loads can therefore
replace both bytes while the low byte is already held by the foreground
calculation. This only establishes instruction-level feasibility under the
writer gates; it does not establish that the interrupt naturally lands in the
window or that the mixed result changes an actuator command. The physical
scale and complete consumer/output chain remain unresolved.

For the internal pair at `IDATA[0x3C..0x3F]`, `SPEC-reset-007` separates active
`0x3C/0x3D` from shadow `0x3E/0x3F`: reset seeds both pairs, mainline publishes
the shadow pair inside an EAL-off window, and EX6 consumes the previous active
pair before copying the shadow bytes into it. The active-pair stores are
sequential, so a mainline reader spanning an admitted EX6 could combine
generations; this remains conditional until a natural reader/EX6 trace proves
reachability. These bytes are not the distinct crank-classifier phase at
`MOD04_VAR01`.

For `IDATA[0x4F]`, `SPEC-reset-007` closes the source-side byte coherence
question: the reset-root writer has two complete outcomes (lookup result or
`0x80`), EX0 is the only cross-root consumer and reads twice during one handler
activation. The byte store is indivisible and the interrupted mainline cannot
rewrite it while EX0 runs, so the activation sees one complete old/new value.
Which generation is current at a natural engine event remains open.

For the `IDATA[0x44..0x45]` compare interval, the same contract now records the
foreground low/high stores, the prior `SETB EAL`, the unmasked interval between
the two byte stores, and the compare ISR's low/high read before adding the value
to `CM4..CM7`. A mixed-generation read is statically possible if the compare
request is admitted in that window; no natural coincidence has been measured.
See `SPEC-reset-007` and retain the downstream timing question under
`OQ-RESET-014`.

For the three EX0-owned coordinates `IDATA[0x5C]`, `[0x5D]`, and `[0x5F]`,
`SPEC-reset-007` now records branch-local publication order and derivation:
`GBC_RT`, then `GBC_RT_32` from that value, then `RPM_GBC_3D_RT` from
`GBC_RT`/`RPM_RT`. This is one ordered EX0 update, but mainline reads of separate
members are not a versioned tuple. A source-permitted consumer path spanning
`0x5F` and `0x5D` is identified below; no natural mixed-publication trace has
been observed. Startup validity and cadence also remain open; no scenario state
changes.

One specific consumer path narrows that question. In reset-root
`code_4DD7`, the branch reads `RPM_GBC_3D_RT` at source line 9983 / reference
BIN PC `0x39BB`, uses the resulting table bit as an eligibility gate, then
reaches `lcall NBL_LEARN` at source line 10002 / BIN PC `0x39E1` on the
eligible branch. When `NBL_LEARN` enters its initialization arm
(`RAM_2B.4=0`), it snapshots `RPM_RT_32` and then `GBC_RT_32` into
`XDATA[0xF85C..0xF85D]` at source lines 3–8 / BIN PC `0xA5BF` for the latter
read. No local EAL-masked section spans the gate-to-call-to-snapshot sequence.
Therefore, if EAL is enabled and EX0 is admitted after the `0x5F` read but
before the `0x5D` read, one mainline learning pass can use a gate derived from
the earlier coordinate publication and snapshot the later `0x5D` value. This
establishes a source-permitted cross-publication path, not natural event timing,
proof that the guarded arm is naturally selected in the reference profile, or
a measured adaptation effect. The `RAM_2B.4=1` route has its own later
conditional `GBC_RT_32` read at source line 53 / BIN PC `0xA607` and remains
subject to the same interrupt-admission caveat.

The forced interleave was exercised in Keil C509-L against the pinned BIN by
`RESET-GBC-EX0-BETWEEN-NB-GATE-AND-SNAPSHOT-SEEDED-01`. Both requested stops
matched (`0x39C1` after the old-coordinate gate and `0xA5C1` before the
initializer stores the new sample). At the first stop the snapshot was
`IDATA[0x5F]=0`, `IDATA[0x5D]=1`, `ACC=4`; after the debugger set `TCON=0x03`,
the second snapshot was `IDATA[0x5F]=4`, `IDATA[0x5D]=0`, `ACC=0`. All eight
selected expectations across the two checkpoints matched. The vector is
debugger-seeded, including its PC, RAM, SFR and EX0 request; it verifies the
local reference-image interleave but does not prove that reset naturally
reaches this guarded NB-learning path or that a physical edge arrives in this
window. Evidence is in
`reset-and-startup/vectors.json` and
`_generated/fill-coordinate-ex0-interleave-vectors.generated.json`.

These entries are static source/CFG ownership evidence, not proof that the
reset-root and interrupt-root paths naturally overlap. Byte-sized accesses do
not make a multi-byte value coherent: in particular, the pressure pair and
`0x44..0x45` compare interval must not be specified as atomic snapshots without
additional evidence, and `0x5C/0x5D/0x5F` is not a generation-tagged tuple for a
reader that straddles EX0. Conversely, the explicit `EAL` windows above only
protect their stated stores/updates. The package remains `PARTIAL`; no scenario
is promoted by this crosswalk addendum.

Indirect-site owner follow-up (2026-10-31): the generated
`source-indirect-owner-audit.{json,md}` now joins the 122 address-resolved
`@R0/@R1` sites to the ASEM candidate, raw reference BIN, CFG function, and
reset/interrupt roots. The active HSP macro body is matched as a complete
ordered sequence of 73 instructions, so all 12 of its indirect operands now
have CFG owners in the EX6 root context. Overall, 120 sites have one
byte-verified owner and one site is explicitly shared by two reset-root
function contexts. The remaining byte-verified site (`0xD487`, `j7es.asm:17685`)
has no CFG owner; later source/BIN review established that it is inside the
same unreferenced `code_DEBF` helper as `0xD495`, and it is excluded from the
pinned profile's normative runtime-reader set. Root-context counts are reset
83, EX0 2, Timer 1 11, and EX6 25; the ambiguous site may contribute to more
than one function association. Thus no unresolved indirect-owner gap remains
for the pinned runtime profile. Lifecycle/order and natural-reachability
questions remain: the owner graph does not prove event overlap or complete
producer/consumer lifetimes. `OQ-RESET-008` and package 2 remain open, with no
scenario status change.

The same report originally exposed 37 IDATA address candidates whose indirect
reader and writer roots differ. Review separated startup zero-fill and the
generic `SET_RPL_RAM_PTR` diagnostic-response serializer from runtime data
handoffs. The remaining 23 byte candidates form five groups: reset-write/EX6-read
`0x80..0x8F`, mixed-root accesses at `0x91..0x92`, reset-write/Timer-1-read
`0xA8`, startup-init-write/EX6-read `0xB5`, and Timer-1-write/reset-read
`0xC0..0xC2`. Their source-level producers, consumers, addressing and local
transaction boundaries are now described in the owning module specifications
and focused addenda (including `SPEC-reset-007` and `SPEC-diagnostics-007`).
Thus these are no longer 23 unclassified aliases. The unresolved
part is dynamic: natural event order/cadence, cross-pass freshness and any
multi-byte coherence not guaranteed by the explicit source critical sections.
The cross-root census itself still does not prove which value is live at a
specific natural event or whether a producer ran first.
For `0xB5`, startup completes the `CODE[0x5F30]` copy before enabling EX6;
foreground repeats the same single-byte copy, so an EX6 interleave can observe
only a complete value sourced from that same code address. This closes the
source-level init/order/torn-byte question, not runtime BIN/profile pairing.
The `0xB5` natural gate/cadence and physical interval remain open. For ordinary
UART responses, the `0xA8` shadow-to-`S0RELL` producer-before-consumer order is
source-defined; selector-specific nominal bit rates are calculated in
`SPEC-reset-007` from the pinned divisors and C509-L formula. Which selector
arrives naturally and the physical line rate/bit timing remain open. HSP/cleanup
paths are not covered by that ordinary-flow result.
The `0x80..0x8F` buffer now has a source-derived four-slot
address and critical-section contract in `SPEC-reset-007`; only within-record
atomicity and the natural fill trace are closed. Cross-pass freshness and
selector/event order remain open. Package 2 is still `PARTIAL`.

### OQ-RESET-008 addendum: protocol bytes `IDATA[0x91..0x92]` — 2026-10-31

The source crosswalk distinguishes the overloaded status byte from the
response-state counter. Startup clears both. `CHK_MSG` replaces `0x91` with one
of `0`, `1`, `2`, `4`, or `8`; command `0x11` can OR bit 5, the HSP command path
can OR bit 7, and foreground dispatch consumes bit 7 into `RAM_26.7` before
testing bit 5. `CLR_MSG`, the first response-rearm transition, and the `>=0xFA`
cleanup can clear `0x91`.

The local HSP command selector and foreground consumer are now exact in source
and nine reference-BIN probes: three direct helper entries, three executions
of the parent dispatch fragment, and three consumer cases. The full ASEM label
map resolves the consumer label to actual reference-BIN PC `0x45BF`; the
numeric label suffix is not an address. `PROC_MSG_IOLI_NEW_CODES` dispatches
internal selector `R4=0x72` to
`PROC_MSG_IOLI_HSP`; the helper ORs bit 7 into `IDATA[0x91]` only when `R3==1`,
returning carry clear. For all other `R3` values it sets carry and leaves the
byte unchanged. Direct seeded cases `R3=1/0/2` observed `0x25→0xA5` on
acceptance and unchanged `0x25` on both controls. Parent-fragment cases confirm
that `R4=0x72` with `R3=1` reaches the accepted continuation at `0xDB50`, while
`R3=0` and `R3=2` route to `0xDB53` with the byte unchanged. At the consumer, an accepted
`IDATA[0x91]=0xA5` is consumed as `0x25` and sets `IDATA[0x26]=0xA5` from initial
`0x25`; a closed completion gate and a missing request bit preserve the active
mode byte. This closes the local helper predicate, byte preservation, internal
parent dispatch and consumer operation; it does not establish outer request/frame
parsing, natural TX-completion/re-arm ordering, or physical HSP traffic. Inputs are in
[`hsp-mode-request-instruction-probes.json`](reset-and-startup/probes/hsp-mode-request-instruction-probes.json)
and [`hsp-mode-dispatch-instruction-probes.json`](reset-and-startup/probes/hsp-mode-dispatch-instruction-probes.json),
[`hsp-mode-consumer-instruction-probes.json`](reset-and-startup/probes/hsp-mode-consumer-instruction-probes.json);
measured vectors are in `reset-and-startup/vectors.json`.

The broader phrase "outer request/frame parsing" applies specifically to the
HSP selector `R4=0x72`, not to every writer of `IDATA[0x91]`. The reset-started
`DIAG-FLOW-02-reset-started-session-reset-and-watchdog-cause` trace separately
delivers candidate session-open `0x81` and ordinary `0x11` frames without
debugger RAM/SFR seeds; the latter reaches reference-BIN PC `0x45BF` with
`IDATA[0x91]=0x20`. This confirms one natural internal ordinary-command route
in that simulator/image profile. It does not establish the external protocol
identity, physical UART timing, or natural ingress of the HSP `0x72` selector;
the exact stimulus and limits are recorded in the
[`DIAG-FLOW-02` vector](diagnostics/vectors.json).

The source now resolves several races to exact instruction order rather than
leaving them as a generic shared-byte concern:

- Timer 1 re-enables EAL at `j7es.asm:1348`, before the `IDATA[0x92]` path at
  `:1389–1398`. If the counter was incremented to 1 and loaded into A, a
  priority-3 EX6 HSP event can seed the memory byte to 2 before Timer 1 compares
  the saved A with 1. Timer 1 can then take the `==1` rearm arm while the
  current byte is 2. If EX6 runs before the load, the arm is skipped.
- The foreground HSP request path ORs bit 7 before response transmission.
  Once TX completion sets `RAM_2F.1`, Timer 1's first
  re-arm may clear `0x91`; foreground `code_59A5` later consumes it under the
  same `.1` gate. A clear before its read removes the request; a Timer-1
  interrupt after the load leaves foreground with its saved ACC value, which
  can still set `RAM_26.7` and feed the subsequent bit-5 test. Natural ordering
  and downstream effect remain unmeasured.
- This stale-snapshot case is specific to `code_59A5`. The ordinary command
  `0x11` bit-5 OR in `code_D750` occurs while formatting a received frame, after
  the first RX byte cleared `RAM_2F.1`; the Timer-1 re-arm and cleanup clear
  paths both require `.1=1`, so they are gated off during that ordinary writer.
  `CHK_MSG`'s direct store and Timer-1's direct clear are individually
  single-byte instructions; whichever executes last supplies the whole byte.

`IDATA[0x92]` is not exclusively a counter: startup and `INIT_TRT_BUF` write
zero, the HSP path seeds `2`, and Timer 1 increments it only when
`RAM_2F.1=1` and the response-completion subcounter reaches exact equality
`0x14`. The incremented value `1` copies the UART divisor shadow to `S0RELL`,
clears `0x91`, and re-enables receive; values from `0xFA` enter cleanup, which
resets the divisor shadow but does not itself clear `0x92`. These source-level
interleavings are now bounded. The six pinned `SET_RPL_RAM_PTR` lists at seven
call sites are byte-matched to BIN and none contains target `0x92`; the generic
RAM-response serializer is therefore excluded as an additional reader in this
profile. This does not establish the reset-started `0→1` re-arm route. The
reset-started `DIAG-FLOW-02` probe establishes
one ordinary `0x11` ingress/bit-5 route, but does not show response completion
reaching the exact `0x14` re-arm gate, the resulting `IDATA[0x92]=1` transition,
or the `IDATA[0xA8]`→`S0RELL` update. Natural reset-started ingress of the
tested HSP selector candidate is now confirmed by `DIAG-HSP-01`; its external
service identity and full ordinary/HSP lifecycle remain open, as do physical
wire timing and recovery. No scenario status changes; package 2 remains
`PARTIAL`.

### `OQ-RESET-008` addendum: exclude generic serializer read of `IDATA[0x92]` — 2026-11-01

The complete response-list audit resolves a potential alias, not the remaining
state-machine question. All seven `SET_RPL_RAM_PTR` call sites resolve to six
zero-terminated CODE lists; each list's bytes match the pinned reference BIN,
and none contains `0x92`. Thus this serializer cannot read indirect
`IDATA[0x92]` in the audited profile. It is distinct from direct SFR `DPSEL@0x92`.
The exact Timer-1 `0→1` re-arm path, HSP/Timer-1 natural ordering and fitted-board
timing remain open; no scenario or package status is promoted.

### OQ-RESET-009 addendum: foreground learning and stop/reset contracts — 2026-10-31

`SPEC-reset-031` now connects the reset-root consumer to the three sampled
speed counters, speed-byte publication, motion hysteresis, the speed/RPM map,
DSA qualification, and gated learned-page updates. The exact raw arithmetic and
state gates are recorded, while physical speed scale, pulse cadence, shared
MDU ownership, full-page natural reachability, and the downstream meaning of
`XDATA[0xF874..0xF875]` remain unresolved. No physical fuel-consumption unit is
assigned to that raw pair.

`SPEC-reset-032` now separates diagnostic-state accumulation/list layout, CE
state publication, command-stop gate, output refresh, and watchdog-reset tail.
The reset-started `RESET-CHECKSUM-CMD-NATURAL-01` and isolated `WDT-05/06`
are cited for their limited model coverage; they do not prove a running-engine
stop, physical UART timing, or driver polarity. Error-state transition vectors,
complete protocol lifecycle, target-side watchdog margin, and natural stop
outputs remain open. Neither contract promotes a scenario or closes package 2.

### OQ-RESET-009 correction: bounded startup contract locked — 2026-10-31

The user reconfirmed that a nominal 16 MHz crystal is fitted on **all**
Январь 7.2 units. `janvar72-board-evidence.md` and `SPEC-reset-017` treat this
as a family-wide owner-confirmed hardware fact, not an inference from the
sampled schematic. `SPEC-reset-017` is now `locked` for its source-defined
digital startup slice: ADC-byte routing, exact table arithmetic, initialized
state, feature gates, and transition to the first foreground boundary are
specified and linked to the existing local/reset-started vectors. This does
not close physical sensor transfer functions, board↔BIN matching, retained
state ownership, nor the C509-L ADC clock-limit discrepancy at `ADCON1=0`.
Those remain explicit questions; scenario statuses are unchanged and package 2
remains `PARTIAL`.

This correction supersedes the older summary-table sentence that labels
`SPEC-reset-017` draft: the bounded digital contracts `SPEC-reset-016..024` are
now all `locked`.

### OQ-RESET-009 correction: bounded mainline contracts — 2026-10-31

`SPEC-reset-025..032` are now `locked` only for their declared source-defined
digital CFG slices: byte arithmetic, branch decisions, raw-state transitions,
and publication effects described by each contract. The eight items retain
their separate responsibilities and cross-links; no physical units, natural
cadence, global writer precedence, hardware output level, diagnostic wire
behavior, or end-to-end engine behavior is inferred from these local contracts.
The `MOD00_FNDF24` branch audit already verifies all 737/737 scoped branch sites
and 1,365/1,365 conditional edges; each item has at least three reference-BIN
vectors. These are local contract vectors, not scenario acceptance.

This bounded lock does not close `OQ-RESET-008/009`, shared-RAM lifetimes,
watchdog/stack safety, sensor/calibration/profile binding, or any of the
cross-module consumers named in the contracts. No scenario status is promoted;
package 2 remains `PARTIAL`, and the promised audit of all `PARTIAL` scenarios
still begins only after the package exit criteria are met.

### OQ-RESET-004/006 bounded source contracts — 2026-10-31

`SPEC-reset-004` is now `locked` for the source-defined watchdog refresh/reload
register policy and the described software reset-tail sequence. The remaining
watchdog question is not register semantics: it is a finite worst-case service
interval across every natural call path, including retry/poll behavior and
interrupt load, plus hardware reset ingress and target margin. `SPEC-reset-006`
is now `locked` for the `IP1=0x2C` / `IP0=0x34` priority-bit interpretation and
C509-L within-level arbitration. Natural simultaneous request ordering,
source/BIN EX1-vector applicability, physical IRQ wiring and full nested stack
high-water remain open under `OQ-RESET-006/008` and `SPEC-reset-007`.

These bounded locks do not close watchdog/interrupt safety for a running ECU,
do not imply target-board qualification, and do not promote any scenario.

### OQ-RESET-008 addendum: remaining direct `RAM_51` owner gaps — 2026-10-31

The generated source/RAM crosswalk is pinned to J7ESA v0.4.9 source SHA-256
`C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` and the
reference BIN recorded in its manifest. It leaves two direct `RAM_51` sites
without a function owner in the 198-function reset/interrupt-root CFG:

| Reference BIN PC | Source site | Local operation | Current evidence boundary |
|---|---|---|---|
| `0xC03D` | `j7es.asm`, `SET_RPL_XRAM` | A NUL-terminated XRAM-to-response copy loop increments `RAM_51` for each copied byte. | The 22-file pinned-source scan finds only this helper definition: no direct call, numeric entry reference, or computed `JMP @A+DPTR` in the source. The source-built 22-byte routine matches the reference BIN byte-for-byte at `0xC02F..0xC044`; an all-offset decoder scan found only its internal loop/exit transfers into that interval, and root-CFG has no owner. For this pinned source/reference-image profile, exclude it from the normative runtime chain as an unreferenced source helper; retain the audit note for other image variants or a non-source entry mechanism. The used `SET_RPL_XRAM_PTR` and `SET_RPL_XRAM_W_PTR` helpers are separate routines. |
| `0xD495` | `j7es.asm`, `code_DEBF` | A five-byte response prefix is written and `RAM_51` is set to `5` before checksum calculation. | The source-built 37-byte routine matches the reference BIN byte-for-byte at `0xD479..0xD49D`. An over-inclusive all-offset decoder scan initially produced apparent transfers into the routine, but ASEM source listing plus matching BIN bytes establish that these are operand bytes: `0xD470..0xD471` belong to `MOV DPTR,#0xBEDC`; `0xD784`/`0xD792` are the immediate `0x81` in `MOV R3,#0x81` before `MOV R4,#0x25/#0x35`. Thus no valid direct call/branch entry into this routine was identified; it has no root-CFG owner and no explicit source caller. Keep the disassembly cross-reference comments to `code_DEE4`/`code_DF0C` as navigation-only evidence, not a proven command path. |

Keep both sites visible in the RAM/TX audit, but do not treat either as a
confirmed live producer. For the pinned source/reference-image profile, both
helpers have exact local source/BIN byte matches and no valid direct entry at
the corresponding instruction boundaries; the apparent `AJMP` decodes are
operand bytes. Exclude these two helper writes from the normative reachable
runtime contract, while retaining the disassembly comments as unresolved
navigation-only evidence and preserving the image-variant caveat. This closes
these two `RAM_51` root-owner exceptions only; other shared bytes, lifetimes,
and stack questions keep `SPEC-reset-007` `draft`. No scenario status changes.

### OQ-RESET-008 addendum: exact multi-context RAM instruction owners — 2026-10-31

The nine references reported as `multi-function-ambiguous` are not nine missing
instruction mappings. Each has one byte-verified source statement and one
reference-BIN PC, but that instruction is included in two overlapping CFG
function contexts. The candidate owner sets and rooted contexts are explicit:

| RAM reference(s) | Source / reference BIN PC | CFG candidate entries and shared instruction range | Root contexts |
|---|---|---|---|
| `RAM_6A` read (`j7es_lambda_nb.asm:361`) | `0xA7A5` | `0x4882` / `0xA5B6`; overlapping blocks cover `0xA7A2..0xA7AC` | reset |
| `RAM_6A` read (`j7es_lambda_nb.asm:389`) and `RAM_2B.7` write (`:401`) | `0xA7C6`, `0xA7D9` | `0x4882` / `0xA5B6`; shared blocks `0xA7C1..0xA7D8` and `0xA7D9..0xA7DA` | reset |
| `PRESS_LO`/`PRESS_HI` writes (`j7es_dad.asm:102-103`), reads (`:136`, `:138`), and `RPM_RT` read (`:202`) | `0xE1EB`, `0xE1ED`, `0xE217`, `0xE21D`, `0xE282` | `0xE156` / `0xE164`; shared blocks `0xE1EB..0xE20A`, `0xE211..0xE25C`, and `0xE278..0xE28F` | reset and `vector:0x0003` |
| `RPM_RT_32` read (`j7es.asm:13999`) | `0xB545` | `0xB516` / `0xB63A`; shared block `0xB53B..0xB54A` | reset |

The ranges above are inclusive instruction addresses. Thus address-level
source/BIN attribution and the finite CFG owner sets are known; choosing one
entry function as the sole owner would discard a real overlapping context and
is not justified by this audit. The two unmapped `RAM_51` references are
separate cases and remain excluded from the pinned profile's normative runtime
writer set as described above. This resolves the classification of all nine
ambiguous rows, not their shared-state lifetimes, writer precedence, or natural
interrupt/foreground ordering. `OQ-RESET-008` and `SPEC-reset-007` remain open;
no scenario status changes.

For the two `RAM_6A` lambda reads in that table, direct semantics are now
cross-referenced without choosing one overlapping CFG entry as the sole owner.
The source/BIN instructions use the byte as an index into `XDATA[0xFD00..0xFDFF]`
and publish that index alongside the local NB update; the separate comparison
at `0x43A5` gates a byte accumulation into `RAM_6E`. The owner inventory places
all five direct `RAM_6A` references in the reset root, so this byte itself is
not a direct ISR handoff in the pinned profile. This does not resolve the
overlapping CFG ownership, natural call/cadence, calibration meaning, or the
broader lifecycle of adjacent learning state. See `SPEC-reset-007` and its
source census for the bounded contract.

### OQ-RESET-008 addendum: indirect site inside orphaned reply helper — 2026-10-31

The only byte-verified `@R0/@R1` site without a root-CFG owner is
`j7es.asm:17685`, `MOV A,@R0` at reference-BIN `0xD487`, with source-local
target `IDATA[0xA9]`. It lies inside `code_DEBF` (`0xD479..0xD49D`), whose
37-byte source-built body matches the reference BIN byte-for-byte. The exact
helper-boundary audit finds no direct caller, numeric entry, computed
`JMP @A+DPTR`, or valid instruction-boundary transfer into this routine in the
pinned source/image profile. The apparent offset-scan transfers described in
the preceding `RAM_51` addendum decode as operand bytes. Therefore `0xD487` is
kept in the raw 122-site inventory but excluded, together with the helper's
`0xD495` writer, from the pinned profile's normative root-reachable IDATA
readers/writers. Do not promote it to a guessed CFG owner; retain the caveat
for other images or non-source entry mechanisms.

This resolves the last indirect-owner exception for the pinned profile
(120 unique owners, one explicitly overlapping owner set, one excluded
orphan helper). It does not prove natural event order or close every shared-byte
lifetime. The 23 cross-root byte candidates are classified by source role in
the separate handoff inventory above; their remaining timing, freshness and
coherence limits stay explicit there. No scenario status changes;
`SPEC-reset-007` and package 2 remain open.

### OQ-RESET-008 addendum: reset-started HSP publication probe — 2026-10-31

The follow-up pair `RESET-EX6-HSP-QUEUE-PUBLISH-01` /
`RESET-EX6-HSP-QUEUE-PUBLISH-CONTROL-01` stops either at the first-foreground
boundary `0x2130` or at the HSP count-publication successor breakpoint `0x0333`.
Both measured runs reach `0x2130`, not `0x0333`; `RAM_51` remains zero. The
pulse run has `IDATA[0x26]=0x20`, while the no-pulse control has `0x00`. This
does not show the HSP publish branch executing in the tested startup state,
but it cannot exclude configurations or later event sequences that make the
branch active. It adds no scenario pass and does not resolve the static
UART/HSP interleaving or shared-buffer lifetime.

### OQ-RESET-008 addendum: seeded EX6 preemption during UART TX — 2026-10-31

The local probe `RESET-EX6-PIN-DURING-UART-01` starts at reference-BIN
`0xCB95`, before the UART0 TX prologue, with debugger-seeded `SP=0xC5`, a
synthetic return frame, `RAM_51=1`, and the pinned EX6 enable/priority profile.
After the emulator-adapter ordering fix, a P1.3 falling edge reaches vector
`0x006B`; the snapshot has `SP=0xC9`, `RAM_51=1`, `IRCON=0`, and saved return
PC `0xCB99`. Thus the simulator accepted EX6 after the first two UART prologue
pushes and before the UART code reads/decrements `RAM_51`. The test is
debugger-seeded and does not execute the HSP producer or any queue-race window;
it proves neither natural event overlap nor transmitted bytes. The prior run
of this probe is superseded because the adapter had scheduled its timed signal
before the debugger-seeded PC command. The runner now schedules timed stimuli
after `start_pc` and state writes; a regression test covers both seeded and
reset-started command order. The full tooling suite passes 169/169 tests. No
scenario status changes; `SPEC-reset-007` remains `draft` and package 2 remains
`PARTIAL`.

### OQ-RESET-008 addendum: isolated HSP producer and UART consumer — 2026-10-31

Seven measured Keil C509-L probes on the hash-pinned reference BIN separate
the HSP producer, its modulo-3 reject control, one UART consumer step, and four
debugger-injected UART instruction-boundary consequences. The
producer probe starts directly at `0x02C4` with debugger-seeded bank-3 registers,
threshold state, and packet sentinels. With `R7=0`, it forms
`A5 5A 01 10 01 AA DD BB CC`, publishes count 9, selects bank-7 pointer
`0xF8D0`, clears `RAM_2F.0`, and arms `REN0/TI0`; the paired `R7=1` run leaves
the sentinels untouched. The consumer probe separately starts at `0xCB9D` and
reaches `0xCBB3` with count 8 and bank-7 pointer `0xF8D1`. Its `S0BUF` readback
is zero and is not treated as wire evidence.

All expected snapshots and both producer checkpoints matched. These instruction
probes establish the local serializer and consumer state transitions in the
reference image, but not natural EX6 selection, a live producer/consumer race,
the natural occurrence of the four interrupt-boundary outcomes, complete packet
TX, or physical UART output. The new probes validate seeded local consequences:
stale-zero completion, consumption from a replaced pointer, preservation of a
loaded ACC byte across the injected update, and survival of a count/pointer
published after DEC. They do not execute EX6 inside the UART ISR. No scenario
status is promoted; `SPEC-reset-007` stays `draft` and
package 2 stays `PARTIAL`. The inputs are in
[`hsp-packet-publication-instruction-probes.json`](reset-and-startup/probes/hsp-packet-publication-instruction-probes.json),
[`hsp-uart-boundary-interleave-probes.json`](reset-and-startup/probes/hsp-uart-boundary-interleave-probes.json),
with measured IDs in `reset-and-startup/vectors.json`.

### OQ-RESET-008 addendum: EX6 request and admission probes — 2026-10-31

The isolated reference-BIN Keil C509-L vector
`RESET-EX6-P1.3-REQUEST-MASKED-01` drives simulated P1.3 low then high with
`IEN1=0x40` and `IEN0=0`; its snapshot is `IRCON=0x20`, `P1=0xFF`, confirming
the request latch under masked admission. A paired reset-started run,
`RESET-EX6-P1.3-REQUEST-ADMISSION-01`, whose signal script uses
`twatch(3521353)`, stops at the EX6 vector `0x006B`. The matched
no-pulse control `RESET-EX6-P1.3-REQUEST-ADMISSION-CONTROL-01` stops instead at
the first-foreground breakpoint `0x2130`. Both snapshots show `IEN0=0x9D`,
`IEN1=0x60`, and `IRCON=0x41`. Thus the pulse is associated with EX6 vector
admission in this simulator/reset-started probe pair. The `twatch` delay and
Keil state counter are not measurements of physical ECU time.

This does not establish recurring EX6 cadence, the HSP macro's selected path,
ISR completion, UART service, or any overlap between the HSP producer and UART
consumer of `RAM_51`. Those writer/consumer ordering and lifetime questions
remain open. No scenario status changes; `SPEC-reset-007` and package 2 remain
open.

### OQ-RESET-008 addendum: complete direct/indirect ownership check for `IDATA[0x29]` — 2026-10-31

The 65 named `RAM_29.n` references (44 reads, 21 writes) were checked against
decoded reference-BIN instruction metadata, preserving the distinction
between bit and byte addresses. All 65 are bit operations at `0x48..0x4F`; no
decoded byte-mode operand addresses `IDATA[0x29]`. The indirect-IDATA inventory
has two target ranges that include this byte: startup's `MOV @R0,#0` loop at
`j7es.asm:4658` writes the range `0x01..0x2C`, and therefore initializes
`IDATA[0x29]` to zero; `SET_RPL_RAM_PTR` at `j7es.asm:15338` reads indirectly.
Its six source call-site lists (`0xBB7B`, `0xBBAA`, `0xBBCE`, `0xBB1E`,
`0xBB63`, `0xBAD0`) are zero-terminated and contain no `0x29` byte in the
pinned reference BIN. Thus the startup clear is the only identified indirect
access to this byte in the pinned profile. After startup, `.3` has one writer
(`SETB`, `j7es.asm:7275`) and no discovered clear, so it remains set until the
next execution of that startup clear. This closes alias/init ownership for
`IDATA[0x29]`, not the other shared bytes, event timing, or complete lifetimes
in `OQ-RESET-008`. No scenario status changes; `SPEC-reset-007` remains `draft`
and package 2 remains `PARTIAL`.

The same distinction was applied to the adjacent protocol byte `IDATA[0x2F]`.
All 107 named bit references match decoded BIN bit operations at `0x78..0x7F`;
there are no byte-mode direct accesses to `0x2F`. Startup's second indirect
zero-fill loop covers `0x2E..0xFF`, so it clears the complete byte before the
normal protocol cycle. The only other indirect target range covering `0x2F` is
the read-only `SET_RPL_RAM_PTR`; none of its six zero-terminated lists in the
pinned BIN contains `0x2F`. No unaccounted whole-byte or pointer writer was
found for this byte. This closes alias/init ownership, but not RX/TX event
ordering, active-buffer lifetime, or natural diagnostic reachability. No
scenario status changes; package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: HSP serializer gate boundaries

Three Keil CLI reference-BIN vectors now cover equality at the accumulator
threshold, a value below it, and `RAM_26.7=0`. Equality publishes the packet;
below-threshold and disabled-mode cases preserve the prior queue/payload. These
debugger-seeded checks resolve local gate semantics only; natural EX6 reachability,
cadence, interaction with ordinary UART traffic, complete response timing and
wire-level output remain open.

The adjacent `IDATA[0x26]` alias boundary is also narrowed: its 36 named
bit-level references match distinct reference-BIN PCs; there are no whole-byte
direct operations, and the only matching indirect reader's six tables exclude
`0x26`. Startup clears the byte to zero. This does not close cross-context
lifetime/meaning of the eight runtime bits or natural EX6/HSP reachability.

The adjacent synchronization/launch byte `IDATA[0x27]` has the same bounded
alias result: all 38 bit operands map to distinct BIN PCs, no direct byte access
exists, and pointer tables exclude it. Startup initializes it to zero. This
does not resolve natural capture cadence, Launch-offset admission, or shared
bit lifetimes across Timer 1, EX6, foreground and diagnostic paths.

The alias audit extends to adjacent state: `IDATA[0x28]` has no byte-mode
access and is absent from all response pointer tables; `IDATA[0x2A]` has no
direct byte access but is included in the `0xBAD0` response list, so a
read-only serializer alias exists. Natural selection of that response remains
open; the byte/bit-address distinction for `0x51` is explicit.

### `OQ-RESET-008` addendum: ordinary UART command-byte routing

Correction to the initial field mapping: `PROC_MSG` copies `XDATA[0xF702]` to
`IDATA[0xA9]`; it copies the dispatch byte from `XDATA[0xF703]` to
`IDATA[0xAA]` when `RAM_2F.7=0`, or from `XDATA[0xF704]` when `.7=1`.
`FMT_RPL` compares `IDATA[0xAA]` with `0x21` and calls `FMT_RPL_RDBLI` on a
match. The formatter reads the following table selector from `XDATA[0xF704]`
or `XDATA[0xF705]`, respectively. The source-label instruction prefixes for
the copy/dispatch path match the reference BIN, and the called entry `0xCC84`
is observed in the reset-started trace. Thus `0xF702` is not the compared
dispatch byte. The selector-to-table mapping is recorded in the adjacent
addendum below. This remains source/BIN byte routing, not a public-protocol
interpretation. Natural admission of each frame class, exact cross-context
lifetimes, HSP reachability, reference-BIN/wire correspondence, UART
pin/timing, natural RX re-arm and successful physical delivery remain open; no
scenario is promoted and package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: selector routing and non-atomic RAM serialization

The full static selector crosswalk is now recorded in `SPEC-reset-007` and
`SOURCE-CENSUS.md`: `FMT_RPL_RDBLI` selects `0xBB7B`/`0xBBAA`/`0xBBCE` for
selector values `1`/`2`/`3`; the additional-parameter branch selects `0xBB1E`
for `0x0F`, `0xBB63` for `0x0E`, and `0xBB1E` followed by `0xBAD0` for
`0x0D`. The byte lists are source/BIN matched by the generated
`ram-pointer-table-audit` (`7/7` calls, six unique tables). The helper samples
one IDATA byte per iteration without masking EAL for the entire list, so a
response can mix generations if a listed state changes between iterations.
Still open: natural reachability and provenance of `XDATA[0xF704..0xF705]`,
command admission, exact concurrent writers for each selected byte, and
end-to-end response delivery. This resolves static table routing, not runtime
protocol coverage; no scenario is promoted and package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: tail-call-aware RAM root audit — 2026-10-31

The generated RAM-owner audit previously propagated root context over direct
calls but omitted the CFG's three tail-jump edges. The traversal and its
regression test now include both. For the pinned 198-function graph, the reset
root reaches 167 functions and the union of 19 interrupt/vector roots reaches
51; 20 functions are shared, 147 are reset-only, 31 are vector-only, and none
is unrooted. This is static CFG membership, not chronology: reset root
`MOD00_FNDF24` includes the foreground loop. The corrected mapping restores
Timer-1 root `0x001B` on `INIT_RSV_BUF` (`RAM_7E` writer) through the tail path
from `code_E3DC`. It does not establish a natural producer/reader overlap,
byte lifetime, or interrupt timing. The aggregate 60 cross-root candidate
cells is unchanged; only the context attached to the affected writer is
corrected. No scenario status is promoted; `SPEC-reset-007` and package 2
remain open.

### `OQ-RESET-008` addendum: mode-dependent `RAM_7E` lifetime — 2026-10-31

The corrected owner report exposes a concrete shared-byte case. Ordinary UART0
RX uses `RAM_7E` as its received-byte count; `CHK_MSG` later reads that count
against `RAM_73`. The active HSP macro uses the same byte as a two-step
handshake phase (`0` waits for `0xEE`; nonzero is cleared before the next byte,
where `0x88` exits the mode and other values are stored at `XDATA[0xF88F]`).
`RAM_26.7` selects between these meanings at the UART0 entry. The count therefore
cannot be specified as one mode-independent lifetime or as a unique payload
length.

Local source ordering constrains the ordinary reinitialization routes: startup
initializes the pointer/counter before enabling `REN0/ES0`; the completed-frame
branch disables `REN0` before publishing `.3`; foreground processing is gated
by `.3`; and Timer-1 invokes the initializer through `code_E3DC` before
re-enabling `REN0`. Under the pinned interrupt-priority profile UART0 cannot
preempt an accepted Timer-1 ISR. This supports those explicit local orderings,
but not natural arrival cadence, every mode-transition interleave, full DPTR
bank coherence, or wire-level protocol behavior. The macro expansion's
definition/owner is mapped, while its repeated candidate PCs are not unique
instruction attribution.

`SPEC-reset-007` now records the mode-dependent byte roles and explicit local
gates; a reset-started candidate HSP selector ingress is separately confirmed,
but this does not close `OQ-RESET-008`, prove natural HSP/ordinary mode
succession, or qualify target-board behavior.
Existing seeded HSP probes remain local branch checks, not full-frame acceptance
scenarios. No scenario status is promoted; package 2 stays `PARTIAL`.

### `OQ-RESET-008` addendum: bounded `RAM_7D` event-index handoff — 2026-10-31

The reset/mainline producer and EX6 reader are now joined for `IDATA[0x7D]`:
`code_AD03` output is divided unsigned by six, the quotient is mirrored to
`XDATA[0xF800]`, and the direct byte is capped at seven. On EX6 event `R7=8`,
the consumer derives `RAM_42=0x18-RAM_7D`, yielding event index 17–24. The
source-level arithmetic and byte/bit address distinction are recorded in
`SPEC-reset-041` and `SOURCE-CENSUS.md`; bit-address `0x7D` remains
`RAM_2F.5`, not the direct byte `IDATA[0x7D]`.

The one-byte store is indivisible, but no local EAL mask protects its freshness
against EX6. Static roots establish producer/consumer reachability, not whether
the producer naturally updates before the `R7=8` event or which generation is
consumed. This closes the source arithmetic/ownership gap only; no scenario is
promoted and `OQ-RESET-008`/package 2 remain open/`PARTIAL`.

### `OQ-RESET-013/014` correction: nominal Timer-2 scale — 2026-10-31

The clock-basis clause in the table entries is now resolved at the source/manual
level. Startup writes `PRSC=0xD5`, `T2CON=0x85`, and `CMSEL=0`; the C509-L
register map and prescaler table select Timer 2 at `fOSC/24` and route CM0–CM7
to Timer 2. COMSET/COMCLR are also Timer-2 based. With the user-confirmed
`fOSC=16 MHz` family nominal, the Timer-2 tick is nominally `1.5 µs` and the
16-bit counter wraps every `98.304 ms`.

This correction supersedes the clock-basis clauses in the summary rows for
`OQ-RESET-013/014`; their remaining open conditions below are still active.

For `OQ-RESET-014`, the source producer is `delta=floor(21*t/2)`, where `t`
comes from `GET_3D_VALUE` using `CODE[0x9194]` or `CODE[0x8B00]`. The nominal
interval is therefore `floor(21*t/2) × 1.5 µs`. This closes clock selection and
raw-tick conversion, but not calibration units, natural compare delivery or
cadence, ISR admission/interleaving, integration with `SPEC-reset-036`, physical
pin routing, or fitted-board frequency. Those residual questions remain open;
no scenario is promoted by this source/manual derivation.

### `OQ-RESET-008` addendum: upper indirect-IDATA coverage — 2026-10-31

The pinned source/listing/BIN crosswalk resolves the target address or range
for all 122 `@R0/@R1` sites and maps 120 to one CFG function, one to overlapping
reset-root CFG candidates, and one byte-matched orphan helper that has no
runtime root in the pinned profile. Fixed runtime targets in the upper IDATA
window are `0x80..0x93`, `0xA0..0xB5`, and `0xC0..0xC2`; gaps `0x94..0x9F` and
`0xB6..0xBF` are only reached by startup zero-fill in this fixed-operand
census. The caller-selected response serializer remains a separate dynamic
read and is not treated as an operational algorithm consumer.

The reset-root state `IDATA[0xAC..0xAF]` is now classified as four indexed
correction bytes, with initialization, event/recovery updates, RPM caps, and
downstream consumers specified in `docs/spec/protections/SPEC.md` and source
evidence retained in `docs/spec/protections/SOURCE-CENSUS.md`. The indices are
not assigned to physical cylinders from the memory layout. Thus the static
target/alias inventory is no longer the missing part of `SPEC-reset-007`;
remaining Tier-A gaps are complete source-defined lifetimes and inter-context
precedence where producers/readers span functions or interrupts, natural event
ordering, cross-module consumer closure, and the stated stack/runtime timing
qualifications. No scenario is promoted by this source census, and package 2
remains `PARTIAL`.

### `OQ-RESET-009` addendum: ignition-record coefficient-table index — 2026-10-31

The `SPEC-reset-029` audit separates the two `MOVC` operands at `CODE[0x5ED0]`.
For the producer threshold `h=XDATA[0xF801]`, the source-derived arithmetic
domain is `{0,2,4,6,8,10}`: its input is the high byte of `R0*0x7B` (maximum
`0x7A`), the helper applies a lower bound of `0x06`/`0x0E` selected by
`Options.5`, an upper bound of `0xAE`, divides by six, and doubles the
remainder. The upper clamp cannot activate for this product. This proves the
byte-domain, not natural occurrence of each value.

After `DIV AB` by 12, remainder `r` is in `0..11`. At `0x3EE5`, `CLR C` and
`SUBB A,B` compute `r-h`; only on borrow does `0x3EE9` add `0x0C`. The first
`MOVC` index is therefore `(r-h) mod 12`, always `0..11`. The second `MOVC`
uses the unadjusted `r`, also `0..11`. Both accesses stay within
`CODE[0x5ED0..0x5EDB]`; the adjacent zero bytes `0x5EDC..0x5EDF` and cylinder
masks beginning at `0x5EE0` are not read by this path. The local address bound
is resolved statically; no out-of-range access or associated Tier-A blocker
remains.

Four debugger-seeded Keil boundary scenarios in
`reset-and-startup/probes/ignition-table-index-boundary-scenarios.json` now
pass 4/4 expected snapshots. Inputs `(r,h,index)` are
`(11,10,1),(0,2,10),(9,10,11),(10,10,0)`; the corresponding measured
coefficient bytes are `0x8B,0xEB,0xF5,0x80`. These probes isolate the MOVC path
and do not establish natural producer reachability. The 34 branch-site outcomes
remain a separate control-flow measure. Natural distribution of `r/h`,
producer reachability and end-to-end crank/event timing remain open, but none is
a blocker to the statically proven local table bound. No top-level scenario is
promoted; package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: knock-event mask handoff — 2026-10-31

The fixed source/BIN crosswalk identifies one EX0 writer and two reset-root
consumers of `IDATA[0x71]`. EX0 performs `ORL IDATA[0x71],A` at BIN `0x0AB9`
(`42 71`), after selecting one of four masks from `CODE[0x5EE0..0x5EE3]`.
Each consumer clears `EAL`, reads the byte, removes only its selected mask,
writes the remaining byte, and restores `EAL` (`0xB580..0xB58A` or
`0xB674..0xB67E`). Therefore distinct pending bits survive this read/modify/write;
repeated same-mask events before consumption coalesce, and an event accepted
after `EAL` is restored can set the bit again. The local simulator vector
[`KNOCK-MASK-OR-PUBLISH-01`](./_generated/knock-correction-reference-vectors.generated.json)
measures preservation of an unrelated pending bit (`0x80 | 0x01 = 0x81`).
This resolves byte-level operation and critical-section precedence, not natural
event cadence, repeated-event count, eligibility gates or downstream ignition.
No scenario is promoted; package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: knock-window marker pair — 2026-10-31

The reset/mainline producer and EX6 consumer of `IDATA[0x4C]`/`[0x72]` are
now joined at source/BIN instruction level. The two lookup results are
normalized independently, then published with `EAL` cleared across both byte
stores; the EX6 comparisons consume the first marker before the second. Thus
the torn-pair hypothesis is excluded for this writer, and equal indices have
defined sequential behavior. Natural producer/event ordering, lookup
eligibility/cadence, knock-window validity and physical signal meaning remain
open. This closes one bounded lifetime/precedence item only: OQ-RESET-008 and
package 2 remain open/`PARTIAL`; no scenario status changes.

### `OQ-RESET-008` addendum: EX6 threshold-counter transition — 2026-10-31

The bounded block `0x0397..0x03B4` now has a locked local contract and four
measured Keil reference-BIN vectors: below threshold, crossing `h=3`, crossing
`h=2`, and `0xFF` sentinel wrap. The confirmed transition is
`c1=(c+1) mod 256`; set `XDATA[0xFA9B].0` and zero the counter only when
`c1>h`; afterward set the counter to 1 whenever `h>=3`. Reset/reinitialization
seeds both bytes to `0xFF` with sequential stores (`0x68`, then `0x69`); EX0
publishes the byte difference from `XDATA[0xF9B7]` to `RPM`, or zero on
unsigned borrow. Priority configuration rules out EX0 preempting EX6 (levels
0 and 3 respectively), but does not rule out EX6 preempting a foreground
reinitialization between the stores. The exact EAL state/reachability of that
path and the effect of a mixed counter/threshold snapshot remain open. The
local arithmetic is closed, not natural event cadence, threshold units,
read/modify/write interleaving of `XDATA[0xFA9B]`, or the downstream output
meaning. OQ-RESET-008 and package 2 remain open/`PARTIAL`; no scenario status
was promoted.

### `OQ-RESET-008` addendum: shared `XDATA[0xFA9B].0` lifecycle — 2026-10-31

The source/BIN census now joins EX6's set at `0x03A3..0x03A9`, another set at
`0x1397..0x139D`, reset's whole-byte zero at `0x1D26..0x1D29`, and the
mainline wideband consumer at `0x48B9..0x48BE` (caller `0x3B70 → 0x4882`).
The consumer's read/test/clear/store is not protected as one atomic operation;
an EX6 set accepted after its read and before its store could be lost. The
debugger-seeded Keil probe with `IRCON.5` pending observed the store at `0x48BF`
before EX6 entry at `0x0105`, so it did not reproduce that interleave. This
single scheduler result does not resolve natural reachability or ECU timing.
The consumer's branch meaning remains documented in `SPEC-mixture-003`; no
scenario status is promoted and package 2 stays `PARTIAL`.

### `OQ-RESET-008` addendum: `IDATA[0xB5]` lifetime — 2026-10-31

The reset-root `FLAGS_INIT` invocation stores `CODE[0x5F30]` at
`IDATA[0xB5]` before EX6 is enabled. The scheduler invokes the same helper
after each admitted foreground pass; its HSP consumer is in EX6. Since every
store copies the same code byte and is one byte wide, preemption around the
store cannot expose a mixed or torn value. The source/BIN PC and root crosswalk
is recorded in `reset-and-startup/SOURCE-CENSUS.md`. This cell is resolved and
removed from the unresolved cross-root lifetime set. The calibration's
physical scale and HSP wall-time remain open. Other RAM lifetimes in
`OQ-RESET-008` and package 2 also remain open.

### `OQ-PROT-002` addendum: indexed knock correction state — 2026-10-31

The source/BIN correction-state contract now specifies both caller-selected
variants, four event masks, the event latch, per-index count/recovery rules,
the optional secondary state and countdown, the RPM/global cap, and the
noise/error fallback for `IDATA[0xAC..0xAF]`. Five correction-state vectors and
one EX0 event-mask-publisher vector, all debugger-seeded Keil C509-L reference-BIN
vectors
([generated snapshots and hashes](./_generated/knock-correction-reference-vectors.generated.json))
cover event-mask publication, event increment, recovery decrement, secondary
state update, secondary recovery-countdown rollover, and noise-cap fallback.
The vectors corrected one source-level ambiguity: `C_i` and `L_i` are compared
against each other; when `L_i >= C_i`, the routine copies `L_i` into `C_i`,
and `IDATA[0x03]` is not the countdown threshold. ASEM
instruction mapping and raw reference-BIN bytes agree at both call sites and
update-function entries; the event masks are `1,2,4,8`. This closes the local
arithmetic examples, not natural eligibility/cadence, unit conversion,
index-to-cylinder mapping, event-to-spark path, mixture-consumer timing, or
physical output response. `KNOCK-01` remains `PARTIAL`; no scenario status is
promoted.

### [RESOLVED] OQ-OUT-004 — равенство RPM-порогов evaluator — 2026-10-31

Четыре изолированных одношаговых Keil C509-L вектора для pinned reference
BIN проверили `CJNE` по адресу `0x46D2` (верхняя граница) и `0x46E0`
(нижняя граница), при `A=B=0x45` и входном CY как 0, так и 1. Во всех
случаях следующая PC — fall-through (`0x46D5`/`0x46E3`), `PSW=0x01`, то
есть CY очищен независимо от исходного флага. Сопоставление с соседними
инструкциями устанавливает результат: верхнее равенство проходит через
`CPL C` и выбирает установку слота; нижнее равенство выбирает `JNC` и
очистку. SPEC и source census фиксируют эти локальные границы. Полный
reset-started проход, реальные калибровочные пределы и естественная cadence
не проверялись и остаются вне закрытой части этого вопроса; `MOD11-SRC-03/04`
и `MOD11-DYN-08` остаются непроигранными, сценарии не повышаются.

### `OQ-RESET-008` addendum: Launch-age byte boundary — 2026-10-31

Three debugger-seeded Keil C509-L vectors on the pinned reference BIN stop at
the Timer-1 counter successor `0x0658` after entering at `0x064F`. They confirm
the saturating `IDATA[0x4A]` transition for `0x00`, `0xFE`, and `0xFF`:
`0x00→0x00`, `0xFE→0xFF`, and `0xFF→0xFF`. A fourth forced-interleave probe
sets `TF1` after foreground has loaded a zero snapshot at `0x2165`; Timer 1
leaves the shared byte at zero, and the resumed foreground reaches `0x216F`
with exactly one arm increment (`IDATA[0x4A]=1`). This rules out a duplicate
increment for that specific instruction ordering. The source/BIN owner map and
cross-context role are described in `reset-and-startup/SOURCE-CENSUS.md`, and
the Launch lookup contract is `SPEC-reset-016`. These probes do not establish
natural Timer-1 cadence, Launch admission, interleaving frequency, all reset/
reinitialization orderings, or vehicle hold time. No scenario status is
promoted; `SPEC-reset-007` remains `draft` and package 2 remains `PARTIAL`.

### `OQ-RESET-005/008` addendum: upper-IDATA record publication — 2026-11-01

The 23 indirect upper-IDATA cross-root addresses are a static candidate
inventory, not 23 unresolved races. For `IDATA[0x80..0x8F]`, the foreground
writer publishes four-byte rows under `CLR EAL` and sets EAL after the fourth
store; the EX6 consumer selects and reads one four-byte row. The writer's
instruction sequence at ASEM PC `0x3F09..0x3F15` matches the pinned reference
BIN byte-for-byte. This closes the source-defined torn-row question, not
generation coherence across the full 16-byte array or natural event overlap.
The `0xB5` startup/EX6 lifecycle and `0xC0..0xC2` per-byte Timer-1/foreground
snapshot are also scoped in the source census and SPEC. The broader upper-IDATA
lifecycle remains open for `0x91..0x92`. For `0xA8`, ordinary-response
producer-before-consumer order is source-defined; open items are natural
command/value selection, the separate HSP/cleanup paths, and physical UART
timing. Lower/direct RAM aliases, event timing, physical stack high-water and
board qualification also remain open. No scenario status changes; package 2
remains `PARTIAL`.

### `OQ-RESET-008` addendum: seeded UART response-state boundaries — 2026-11-01

Four debugger-seeded Keil C509-L vectors on the reference BIN now measure the
local Timer-1 region at `0x067B..0x06BB`: the response counter advances to
`0x13` without completion; exact `0x14` equality advances `IDATA[0x92]` from
0 to 1 and transfers `IDATA[0xA8]` (`0xF3`) into `S0RELL`; a starting state of
1 advances to 2 without that transfer; and `0xF9→0xFA` executes the cleanup
arm. All four snapshots matched their expected values in a 16-MHz simulator
project. The probes seed PC and state, so they close only these local BIN
transitions. Natural HSP `0x72` ingress, natural TX completion/re-arm,
inter-context timing, serial wire timing, and connection recovery remain
unmeasured. No scenario status is promoted; package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: natural HSP selector ingress — 2026-11-01

The 16-MHz reset-started Keil C509-L vector `DIAG-HSP-01` now sends a candidate
session-open frame followed by `84 10 F1 30 72 01 00 28`, without debugger
RAM/SFR seeds. It reaches `0xFF00DB46` with `R3=1`, `R4=0x72`,
`IDATA[0xAA]=0x30`, and `IDATA[0x91]=0`; the accepted continuation at
`0xFF00DB50` has `IDATA[0x91]=0x80`. This closes natural simulator ingress and
the selector's accepted local path for this byte sequence, not public service
identity or physical wire behavior. No HSP response/completion is captured;
ordinary TX re-arm, inter-context timing, full mode succession, and recovery
remain open. No scenario status is promoted; package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: candidate selector reply and VTREG drain — 2026-11-01

`DIAG-HSP-02` repeats the same reset-started 16-MHz session and selector input
without debugger RAM/SFR seeds. At `0xFF00DCD6`, `XDATA[0xF600..0xF607]` is
`84 F1 10 70 72 01 00 68`, `IDATA[0x51]=8`, and `S0CON=0x44`. The complete
eight-byte reply then appears in the Keil `S0OUT` VTREG log; its final byte
matches the low byte of the sum (`0x68`). At `0xFF00212D` after 10,000,000
simulator steps, `IDATA[0x51]=0`, `S0CON=0x54`, and `IDATA[0x91]=0`; those
values remain at a second no-input checkpoint. This supersedes the earlier
ingress addendum's statement that no response was captured, but only for this
candidate reference-image path. It does not establish the service's external
identity, physical UART/K-Line timing, the exact TX-completion ISR, natural
Timer-1 re-arm, full HSP exchange/recovery, or board applicability. No scenario
status is promoted; package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: post-TX `IDATA[0x92]` observation — 2026-11-01

`DIAG-HSP-03` repeats the reset-started candidate route without debugger
RAM/SFR seeds and adds `IDATA[0x92]`, `IDATA[0xA8]`, and `S0RELL` to the
checkpoints. The candidate reply is again fully captured in `S0OUT`. At
`PC=0xFF00212D`, after TX completion, `IDATA[0x51]=0`, `S0CON=0x54`,
`IDATA[0x91]=0`, `IDATA[0x92]=0xFA`, and `IDATA[0xA8]=S0RELL=0xD0`; `0x92`
remains `0xFA` after a further 10,000,000 simulator steps without input. This
narrows the terminal snapshot for this one route, but does not identify every
transition that led to `0xFA`, prove generic Timer-1 re-arm, or measure a
physical serial event. The archived INI and trace hashes are in
`docs/spec/diagnostics/vectors.json`. No scenario status changes; package 2
remains `PARTIAL`.

### `OQ-RESET-008` addendum: lower-IDATA overlay census — 2026-11-01

The generated join of the direct-RAM and indirect-IDATA owner audits finds one
fixed lower-IDATA address shared by the two access modes: `IDATA[0x73]`. Its
direct accesses belong to vector root `0x0023`; its two fixed indirect accesses
are reset-root reads. Source/CFG control flow resolves this candidate as the
ordinary UART0 expected-length handoff: the ISR publishes the length, disables
and masks RX, then sets frame-ready; the gated foreground parser reads the same
byte through `@R0`. Timer-1 timeout follows the same stop-before-ready ordering,
so validation sees a stable length even on the incomplete-buffer path. The
source/BIN sites and scope are documented in `reset-and-startup/SPEC.md`.
A separate instruction-level pass records 17 explicit direct-byte↔`@Ri` data
transfers elsewhere; those edges alone do not prove later consumption or
lifetime. Upper direct addresses (`0x80..0xFF`, SFR space) and caller-selected
response-list reads are deliberately not merged into this byte-address join.
The generated report and exact sites are in
`docs/spec/_generated/source-idata-overlay-audit.md`. No scenario status
changes; `SPEC-reset-007` remains `draft` for its other unresolved contracts,
and package 2 remains `PARTIAL`.

### `OQ-RESET-008` addendum: unified IDATA storage identity — 2026-11-01

The generated storage index now joins the existing source/CFG/BIN-verified
direct byte and bit references (including macro-expanded references), all
fixed indirect-IDATA target ranges, and exact target memberships from six
response lists at seven resolved call sites. The pinned snapshot contains 742
bit references across 16 bytes, 119 fixed indirect runtime sites, 72
BIN-matched list memberships across 38 addresses, and 41 addresses with more
than one non-initialization access class. These counts are an inventory, not
41 races: startup clear is separate, bit accesses retain their bit masks, and
response-list membership does not prove selection or transmission. The
ordinary-RX `IDATA[0x73]` handoff has a source-defined stable producer/consumer
order. The same audit records one static full-byte store site and 21 bit-read
sites per `Hardware` (`IDATA[0x20]`) and `Options` (`IDATA[0x21]`); that lexical
count does not mean the initializer runs once. `FLAGS_INIT` is called both at
reset and after each admitted foreground release. Correction for the pinned
reference BIN: `CODE[0x6051]=0x19`, `CODE[0x6052]=0x52`, and `CODE[0x5F02]=0`,
so `Hardware.5=0` bypasses `RAM_22.4` and the initializer publishes `Options=0x52`
on every call. The earlier generic live-`RAM_22.4` description was incorrect
for this image; it describes only an unqualified alternate branch. The
cross-root publication order is specified in `SPEC-reset-007`, but the repeated
equal byte means no recurring old/new value transition in this BIN. The master
register now records the completed identity join.
Remaining work is semantic lifetime/precedence review of other overlapping
classes; 41 multi-class addresses are not 41 race findings. Full rows and exact
list memberships are in `docs/spec/_generated/source-storage-identity-audit.md`.
No scenario status changes; `SPEC-reset-007` remains `draft` and package 2
remains `PARTIAL`.

The joined index narrows one remaining mutable group without closing its
lifetime contract: `IDATA[0x22..0x25]` is cleared under `EAL=0` in reset, but a
second four-byte clear at `code_DA23` inherits `EAL` and is not an atomic group.
Its source route requires frame-ready, no pending TX, `CHK_MSG` success, request
byte `0x14`, `RAM_2F.5=1`, and selector `0x00` or `0xFF` from the
`RAM_2F.7`-selected XDATA field; this is internal routing, not an externally
assigned service identity. The
source/BIN order is fixed; natural selector reachability with interrupts enabled
and precedence against individual bit/event writers remain unmeasured.
For the alternate source profile `Hardware.5=1`, an EX6 update of `RAM_22.4`
before the `RAM_22` store at `0xD054` is erased by that store; one after it can
persist because this helper does not write `RAM_22` again. In the pinned BIN,
`Hardware.5=0`, so the EX6 writer is gated off and this collision is not active.
This establishes a conditional source-order result only, not a naturally
observed collision.

### `OQ-RESET-008` addendum: `IDATA[0x22..0x25]` writer precedence

The previously open *static writer/precedence inventory* is now resolved for
the pinned source/BIN pair. The audit maps every named direct writer, finds no
fixed indirect runtime target to these bytes, and identifies Timer-1, EX6 and
EX0 bit-writers plus the mainline wideband writer of `RAM_23.6/RAM_24.6`.
Reference-BIN bytes confirm their instruction PCs. The `code_54D1` masks are
`0x6D/0x6D/0xC1` for `RAM_23/24/25`; `CODE[0x60DA]=0xE1` is applied to the
`RAM_5B` snapshot, not `RAM_22`. A conditional `0xFE` mask at `0x41C9` clears
only `RAM_22.0`. `code_DA23` separately performs four ordered whole-byte zero
stores without changing EAL. Per-field consequences when an IRQ precedes or
follows each instruction are specified in
[`SPEC-reset-007` addendum](reset-and-startup/SPEC-reset-007-IDATA-22-25.md) and
the [source crosswalk](reset-and-startup/SOURCE-CENSUS.md#idata-22-25-writer-mask-crosswalk).

This closes only the static source/BIN owner and ordering contract. Natural
reachability of the selector route, inherited EAL on that route, actual IRQ
coincidence and the runtime final values remain unmeasured. No scenario status
is promoted; `SPEC-reset-007` remains `draft` for its other open contracts and
package 2 remains `PARTIAL`.

### OQ-RESET-008 addendum: `IDATA[0x26].5` activity-latch lifecycle

The pinned-source owner gap for `RAM_26.5` is closed: startup clears the byte;
the only runtime writers are three EX6 `SETB` instructions at verified BIN PCs
`0x0122`, `0x01D8`, and `0x02B9`; the only runtime consumer is the mainline
`JBC` at `0x225F`. The bit therefore coalesces any EX6 events serviced before
one foreground consume; it is not a per-event counter. Because test-and-clear
is a single instruction, a later EX6 set remains pending for the next pass.
The branch effects on the recovery counter `XDATA[0xF873]`, age counter
`RAM_5A`, stop-state `RAM_2B.0`, and `RAM_26.1/.7` are recorded in
[`SPEC-reset-007`](reset-and-startup/SPEC.md) and the
[source crosswalk](reset-and-startup/SOURCE-CENSUS.md#ram_26-5-event-latch-lifecycle).

The reset-started pulse/control pair observes `IDATA[0x26]=0x20` versus
`0x00` at the first foreground boundary `0x2130`, but neither run reaches the
`JBC` consumer. Natural consume cadence, recovery/stop threshold behavior,
coincidence with other EX6 work, fitted-board signal meaning, and other-image
behavior remain open. No scenario status is promoted; `SPEC-reset-007` and
package 2 remain `draft`/`PARTIAL`.

### OQ-RESET-008 addendum: Timer-1 / `DIAG_SSM` latch `IDATA[0x27].7`

The local source/BIN lifecycle is now joined to its caller gates. Timer 1 sets
`RAM_27.7` at `0x07B6` after the `RAM_67` countdown and a nonzero bounded
`USSM−PSM` result. The reset-root caller reaches `DIAG_SSM` only with
`RAM_29.1=0` and `CODE[0x5F00].0=0`; the callee additionally requires
`CODE[0x5FEE] < RAM_4B`, `RAM_2A.6=1`, and not both `P6.7` and `P6.6` high.
Pinned-BIN constants are `0x16`, `0x6D`, and `0x0A` at `CODE[0x5F00]`,
`[0x5FEE]`, and `[0x5FB7]`, respectively. A qualifying consume that brings
`XDATA[0xF9CE]` to ten sets `XDATA[0xF9C2].4`; an internal gate failure resets
`XDATA[0xF9CE]` and clears that status, without consuming the pending bit.

The sample/clear gap is confirmed by `TIMER1-08`: after the foreground samples
the pending bit and reenables `EAL`, a forced Timer-1 vector sets it at
`0x07B6`, then the resumed foreground clear at `0xB2A1` erases that new set.
This is a bounded debugger-seeded lost-update vector, not natural cadence.
Open items remain natural reachability of all caller gates, target/event
frequency and physical input meaning, plus lifetime interactions with the
other `XDATA[0xF9C2]` writers. No scenario status is promoted; package 2 remains
`PARTIAL`.

### OQ-RESET-008 addendum: `SEND_RPL` phase-offset negative control — 2026-11-01

The reset-started candidate-frame probe was repeated with the UART0 initial
`T` delay increased from `10,000,000` to `10,001,512`. Early CT1 tracepoints
moved, while the observed Timer-1 states and all `SEND_RPL` sample points stayed
at the same values as the baseline. Both runs read `IDATA[0x78]=0xBD` and reach
`0xD1F7`; neither places a Timer-1 entry inside the two-read window. The second
run is a negative control showing that this particular input-delay change did
not phase-shift the target window. It is not evidence that other phases cannot
interleave, and it does not exercise the threshold transition `0x32→0x33`.
The probe, merged vector, and run record are linked from
[`SPEC-reset-007`](reset-and-startup/SPEC.md) and the
[source census](reset-and-startup/SOURCE-CENSUS.md). `OQ-RESET-008` remains open;
no scenario status or package status changes.

### OQ-RESET-008 addendum: stable reset-started values `0x32` and `0x33` — 2026-11-01

Two more reset-started Keil runs, with the same candidate UART0 bytes,
`AIN0=5.0 V` simulator VTREG, and no debugger RAM/SFR/port writes, reach the
threshold values separately. At initial delay `18,525,950`, `IDATA[0x78]` is
`0x32` on entry to `SEND_RPL` and at both
read boundaries; the preceding Timer-1 entry saw `0x31`, and the selected path
reaches `0xD1EF`. At delay `18,523,845`, the three reads observe stable `0x33`,
the preceding Timer-1 entry saw `0x32`, and the path reaches `0xD1F7`. The
Timer-1 tracepoint is at ISR entry: `RAM_2F=0x39` selects the source increment
branch, so each observed `0x31→0x32` / `0x32→0x33` pair completes within that
handler before foreground `SEND_RPL`. `IEN3=0` in both runs, and neither
records a Timer-1 entry between the reads. This
establishes both branch-side values under these simulator stimuli, not the
`0x32→0x33` interleaving inside the read window, its frequency, or physical UART
behavior. `OQ-RESET-008` stays open; no scenario or package status is promoted.
Details and artifacts are in [`SPEC-reset-007`](reset-and-startup/SPEC.md).

### OQ-RESET-008 addendum: forced CT1 crossing inside `SEND_RPL` — 2026-11-01

This supersedes the earlier statement that CT1 admission in the two-read
window was unmeasured. A reset-started Keil reference-BIN run retains the
`0x32` candidate-frame profile and uses a PC-synchronized `SIGNAL` at
`PC=0xD1E6` to set `CT1CON=0x4B` and `IEN3=0x08`. The simulator enters CT1F at
`0x00DB` with `IDATA[0x78]=0x32`, executes the increment at `0x00DD` to `0x33`,
then returns to the foreground and reaches the alternate `0xD1F7` branch. The
no-pending `0x32` control reaches `0xD1EF`. This confirms the forced
instruction-order interleaving and its branch consequence in this simulator
profile; it does not show natural CT1 overflow phase, collision frequency, or
physical UART/ECU timing. The scenario and measured checkpoints are
[`ram78-ct1-pending-at-second-read-scenario.json`](reset-and-startup/probes/ram78-ct1-pending-at-second-read-scenario.json)
and [`vectors.json`](reset-and-startup/vectors.json). Natural event timing and
the broader shared-state/lifetime inventory remain open; no package or scenario
status is promoted.

### OQ-RESET-020: vector-profile snapshot refresh — 2026-11-02

`vector_profile_snapshot.py` regenerated the A-core profile snapshot at
`2026-11-01T22:10:24.733981Z` after detecting that the prior snapshot's reset
vectors hash no longer matched the current file. The ID delta is exactly
`MOD00_FNDF24/reset_started +1/−0`:
`RESET-STACK-C04D-AIN0-5V-400M-CAP-01`. Current `vectors.json` SHA-256 is
`F0DCE38678FC486FD9299E5D2A614D5B203CF4E083906882232595BBA5B0B2CF`.
This refresh reconciles profile bookkeeping; it is not a new simulator run and
does not establish which historical missing ID it may replace.

### OQ-LOAD-FUEL-001: indirect calibration producers/consumers — accepted Tier B

- Status: accepted Tier B; does not block the reviewed exit of the 16-function
  load-fuel core.
- Accepted by: user, request X1, 2026-11-02.
- Risk accepted: indirect producers/consumers and the exact total load-fuel
  function set have not been exhaustively established.
- Scope boundary: `SPEC-load-001..005` remain draft; the exit applies only to
  the 16 identified CFG-function contracts in `load-fuel-roster.json`.
- Follow-up: reconcile indirect ownership if needed during later integration;
  do not silently expand the completed Stage-1 core roster.

### OQ-J7-001: ordinary CTP writer checksum and opaque-field profile — open

- Status: OPEN. The user's MM3 instruction on 2026-11-03 explicitly revoked
  the previous accepted-C disposition; no checksum risk is accepted.
- Canonical question: `OQ-FMT-001`; the duplicate `OQ-J7-001` is not another
  ledger ID.
- The single unique local CTM sample has 434 typed records with `Cs`; values
  vary by type (74/28/166/3/2 distinct values). The second inspected `.j7`
  file has the same SHA-256 and is not independent evidence.
- CtpMaps source only loads/stores `Cs`; it does not calculate it. This does
  not prove checksum absence or explain the closed CTPro writer.
- No risk is accepted and no later-stage deferral is recorded. Changed/new
  ordinary records remain fail-closed while J7-07 is open.

### 2026-11-03 Tier-A resolution audit

The previous `89 active` report was reconciled against ledger status: its
89-ID roster included pre-closed `OQ-RESET-007` and omitted pre-closed
`OQ-OUT-010`, so the actual active baseline was `88` (A `23`, B `40`, C `25`).
Route is assigned by the hardest unresolved evidence, not by module. Current
status: A `8/23` closed, B `1/40` closed, C `0/25` closed; `79` active. No
risk is accepted and no item is deferred to a later stage.

**A — source/BIN/isolated probe route (baseline 23; 8 closed, 15 active):**
`OQ-CRANK-001`, `OQ-CRANK-004`, `OQ-FMT-001`, `OQ-FMT-002`,
`OQ-FMT-003`, `OQ-FMT-004`, `OQ-FMT-005`, `OQ-FMT-006`, `OQ-FMT-007`,
`OQ-FMT-009`, `OQ-LAMBDA-002`, `OQ-LAMBDA-005`, `OQ-LAMBDA-006`,
`OQ-LOAD-002`, `OQ-LOAD-003`, `OQ-LOAD-005`, `OQ-LOAD-008`,
`OQ-OUT-002`, `OQ-OUT-009`, `OQ-PROT-004`, `OQ-PROT-006`, `OQ-RAM-001`,
`OQ-SENS-002`.

**B — reset-started integration route (baseline 40; 1 closed, 39 active):**
`OQ-CRANK-002`, `OQ-CRANK-006`, `OQ-CRANK-008`, `OQ-DIAG-002`,
`OQ-DIAG-003`, `OQ-DIAG-004`, `OQ-DIAG-005`, `OQ-DIAG-006`,
`OQ-DIAG-008`, `OQ-FMT-008`, `OQ-IDLE-001`, `OQ-IDLE-002`, `OQ-IDLE-003`,
`OQ-LAMBDA-001`, `OQ-LAMBDA-004`, `OQ-LAMBDA-007`, `OQ-LAMBDA-008`,
`OQ-LOAD-001`, `OQ-LOAD-004`, `OQ-LOAD-006`, `OQ-LOAD-007`, `OQ-OUT-003`,
`OQ-OUT-005`, `OQ-OUT-007`, `OQ-PROT-002`, `OQ-PROT-003`, `OQ-PROT-005`,
`OQ-PROT-008`, `OQ-RAM-003`, `OQ-RAM-004`, `OQ-RAM-005`, `OQ-RAM-006`,
`OQ-SENS-003`, `OQ-SENS-004`, `OQ-SENS-005`, `OQ-SENS-007`, `OQ-SENS-008`,
`OQ-SENS-013`, `OQ-START-001`, `OQ-START-002`.

`OQ-DIAG-002` is the single closed member of the 40-ID baseline, not part
of the 39 active B-OQs. Its invalid-frame boundary was already recorded as
closed in the MOD07 table; the current MM1 Keil batch is only a revalidation.

**C — matched ECU/electrical measurement route (baseline 25; all active):**
`OQ-CRANK-003`, `OQ-CRANK-005`, `OQ-CRANK-007`, `OQ-DIAG-001`,
`OQ-DIAG-007`, `OQ-IDLE-004`, `OQ-LAMBDA-003`, `OQ-OUT-001`,
`OQ-OUT-006`, `OQ-OUT-008`, `OQ-PROT-001`, `OQ-PROT-007`, `OQ-RAM-002`,
`OQ-RAM-007`, `OQ-RESET-001`, `OQ-RESET-003`, `OQ-RESET-004`,
`OQ-RESET-013`, `OQ-RESET-014`, `OQ-SENS-001`, `OQ-SENS-006`,
`OQ-SENS-009`, `OQ-SENS-010`, `OQ-SENS-011`, `OQ-SENS-012`.

The 25 C questions require identified board/BIN revisions plus pin-level
voltage/waveform, calibrated stimulus, or real-driver measurements; mocks and
Keil VTREGs cannot prove these electrical properties. Evidence log and
closure boundaries: [`ARCHIVE/reports/oq-resolution-audit-2026-11-03.md`](ARCHIVE/reports/oq-resolution-audit-2026-11-03.md).
The duplicate `OQ-J7-001` maps to canonical `OQ-FMT-001` and is not a separate
ledger ID.

### 2026-11-03 MM3 correction: checksum risk acceptance revoked

The user's latest instruction supersedes the LL3 accepted-C disposition.
`OQ-FMT-001` is OPEN again and counts as active Tier A. The sample check found
434 variable `Cs` values, so the proposed proof that checksum is absent because
the field is constant does not hold. No checksum formula was found in CtpMaps;
the host writer's computation remains unverified. No OQ is closed by this
correction.

The MM3 source census was widened to the checked-out `tools/ecusystems` tree:
all five `Cs` writers in `CtpMaps` serialize the stored word, and no
`Cs` calculation/use appears in `CtpMapEditor` or `CtpToOlt`. The OpenOLT
`SWDigest` CRC path is a separate field and format. This still cannot prove
that checksum is absent from CTPro's unavailable writer; `OQ-FMT-001` remains
open without risk acceptance.

A second corpus probe paired `I203ek34.j7` and `I203EK34.bin` by basename
(association not independently established). Among 316 in-image table extents,
none matched the stored `Cs` under the tested byte-sum/XOR or common CRC-16
variants over table bytes. This excludes those candidate calculations for
that sample only; it does not prove checksum absence or close the OQ.

### 2026-11-03 C-OQ reassessment — authoritative status override

The prior 25-item C route classified every item as needing matched physical
measurements. That classification is superseded by
[`ARCHIVE/reports/c-oq-reassessment-2026-11-03.md`](ARCHIVE/reports/c-oq-reassessment-2026-11-03.md):
18 C-OQs are CLOSED at the bounded logic/schematic level; `OQ-DIAG-001` and
`OQ-DIAG-007` have CLOSED protocol contracts and a read-only K-line probe ready,
but no physical response has been received; five software analog/timing
stimulus validations are reserved for Stage 4, with electrical measurements
reserved for Stage 5. No simulator/mock result is represented as a physical
PASS. Board temperature drift is not an OQ: the user confirms there is
no board-temperature sensor. These 25 no longer count as Stage-1 Tier-A OQs;
other open Tier-A entries still block G4.

### 2026-11-03 owner-confirmed board-profile override

The user confirmed that board silk-screen/revision must not be requested to
choose firmware behavior: all Январь 7.2 boards are compatible except for the
explicit compile-time variants in [`board-profile-requirements.md`](board-profile-requirements.md).
This closes the board-identity/variant-selection facet of `OQ-RESET-017` and
the matching variant facets referenced by `OQ-SENS-001`, `OQ-PROT-001/007`,
`OQ-SENS-012`, and `OQ-OUT-001`. It does not close unrelated algorithm
contracts, calibrated signal behavior, pin-level electrical measurements, or
the five software Stage-4 validations. In particular, the 11183 build flag is recorded,
but each 11183-specific algorithm difference still needs an individual
contract; no difference is guessed from the flag name.

### 2026-11-03 explicit variant disposition (LL1)

The user further confirmed that board identity is irrelevant except for the
11183 algorithm profile, 21074's absent knock/phase inputs, and the 21114
eight-valve two-key ignition layout. Those selection facets are CLOSED by
firmware-profile requirements; no silk-screen, photo, or extra schematic is a
prerequisite. Names in `board-profile-requirements.md` are specification
macros, not a claim that the build system already implements them. The 11183
profile is recorded, but its algorithm deltas remain unresolved until each
affected contract identifies the branch and behavior; no difference is
guessed from the flag name. Software analog/timing stimulus validation remains
separate in Stage 4; physical signal validation belongs to Stage 5. Neither
counts as an active Tier-A board-variant question.

### 2026-11-03 11183 / “ЭБУ Калина” flag evidence follow-up

This follow-up supersedes the then-current note above that the 11183 behavior
was not identified. The user confirms that CTP's `ЭБУ Калина (реле
вентилятора и БН)` option is the 11183 profile. The CTP 3.21 map
`j7esa_v0.4.9.j7` identifies it as `CODE[0x5F00].2`.

The flag's defined digital effects are covered by `SPEC-reset-019`
(`0xF9A8` startup output mask), `SPEC-output-010` (`0xF9A7.3` to
`0xF9A8.5` conditional publication), and `SPEC-diagnostics-034`
(pump-relay diagnostic input-mask selection and `0xF9C6` fault publication).
Thus the 11183 selection/behavior facet has no unresolved Phase-1 question;
relay polarity and waveform are simulated digitally in Stage 4 and measured
physically in Stage 5.

### 2026-11-03 final cleanup — superseding B-OQ disposition

- The 34 B-OQs without individual hits in the default reset profile are
  classified as `27 STIMULUS-REQUIRED` source-defined contracts plus `7
  MISSING/INCOMPLETE reference-profile` Tier-C gaps. IDs, stimulus, and limits
  are enumerated in `oq-source-first-closures-2026-11-03.md` and `KNOWN-GAPS.md`.
- “Stimulus-required” means the behavior is specified for the source-defined
  input/event; it does not claim natural execution was measured. The seven
  missing/incomplete cases are not called dead code absent BIN evidence.
- Current verification: G4 PASSED; `F=178/178`, linkage `198/198`, guard
  errors `2→0`; J7-07 remains accepted Tier B for Stage 3; `0x0013` remains
  the documented Tier-C source/BIN provenance difference.
- CHM-prep is `162` structural + `49` explicitly linear = `211/211` effective;
  diagram generator produced all `211/211` cohort files. Extractor suite:
  `293/293 PASS`.

### 2026-11-03 final Phase-1 disposition (NN1–NN3)

This dated disposition supersedes earlier `OPEN`/`PARTIAL` status text and
the later historical `OQ-J7-001` reopening note for this Phase-1 decision.
The source-first audit is the current evidence index:
[`oq-source-first-closures-2026-11-03.md`](oq-source-first-closures-2026-11-03.md).

- Active Tier-A OQs: `54 → 0`; G4 passes under the user's Source-First exit rule.
- A: `14/14` resolved; 13 use pinned source/BIN evidence and `OQ-OUT-002`
  uses the user's explicitly confirmed CHM behavior-equivalence exception.
- B: `39/39` dispositioned: 5 have existing reset-started trace evidence;
  34 were not reached or have no path in the default J7ESA execution profile.
  The single 50M default run is not represented as 39 per-ID branch traces.
- `OQ-FMT-001` / `J7-07`: accepted-C, Tier B, target Stage 3 by NN3;
  checksum algorithm/range unknown. Modified/new ordinary CTP records fail
  closed until independently verified. This is not evidence checksum is absent.
- Completeness guard still has two `MOD07_FN03` vector-snapshot attribution
  findings. Stage 1 is closed by the OQ criterion; `guard=0` is not claimed.

### 2026-11-11 completeness and coverage-parser audit

- A fresh read-only run of `spec_completeness_check.py` reports `198/198`
  CFG functions linked, `F=178/178`, `293` function-linked module SPEC blocks,
  and `0` guard errors. This supersedes the historical two-error count above.
- A separate audit found that `coverage_gen.py` ignored the six supplemental
  `MOD10` rows because `protections/SPEC.md` uses a four-column summary table.
  The parser now includes those IDs. The full coverage registry is `299` rows:
  `178 locked`, `115 reviewed`, `6 draft`.
- The six `MOD10` rows remain `draft`; the generator fix only repairs the
  denominator and does not claim that their behavioral contracts are complete.
  The guard's `293` count remains the function-linked subset, not the full
  coverage registry.

### 2026-11-11 MOD08 start-fuel source-first closure

This supersedes `OQ-START-001` and `OQ-START-002` in the historical
2026-11-03 active-B list.
Pinned-source review now identifies the writers and gates for
`IDATA[0x2A].6/.5/.1`, the two temperature-coordinate producers, the exact
`F887:F888` quotient/remainder encoding, the `F8AF` RPM index, the saturating
`F89E` counter, and both lookup branches through the common `IE0_0` fixed-point
consumer and compare scheduler. `SPEC-start-001` is source-complete for this
digital behavior; `OQ-START-001` and `OQ-START-002` are closed (logic). The
start-exit trace records its reset setter, both threshold outcomes, state
writes, runtime override setters/clearers and calibration loads. Calibration
labels are verified against the hash-matched `.j7` crosswalk. No claim is made
about a reset-started trace of every profile, calibrated physical units, or
board output.

