# J7ESA interface evidence for OpenJ7

This is a clean-room behavioral record, not copied firmware code. It uses the
J7ESA v0.4.9 disassembly/decompilation in
`build/diagnostics/j7esa-v0.4.9-reconstructed/analysis/` and its symbolic
reconstruction in `source/modules/j7esa_ghidra_functions.asm`. The evidence is
specific to J7ESA. J7ES and Январь 5.1 material is not substituted for J7ESA
behavior or Январь 7.2 board wiring.

## ECU and memory boundary

- OpenJ7 targets the Январь 7.2 ECU with an SAF-C509-LM and external Flash.
- The available local scan under `tools/j7es-reference/info/Схема Я5/` is a
  Январь 5.1 board schematic. It does not establish Январь 7.2 connector pins,
  external-memory wiring, or output stages.
- The current board assumption is no external RAM. The C509-L family has
  on-chip XRAM; firmware linker placement must reserve RAM for the live map
  pool, control state, stack, and transient work. The C509-L manual's Normal
  Mode memory map places on-chip XRAM at `0xF400..0xFFFF` (3 KiB). J7ESA
  accesses such as `MOVX` at `0xF700` are consistent with internal XRAM and do
  not imply a fitted external SRAM. Январь 7.2 board wiring still needs its
  own schematic for pin-level confirmation.

## Calibration lookup behavior transferred to OpenJ7

Static analysis of the J7ESA lookup routines at `0xB00A`, `0xADD4`,
`0xAE05`, `0xAFE2`, and `0xB08E` is represented by separate CleanRoom C
functions in `src/table_lookup.c` and `src/byte_interpolation.c`. The three
2D routines use bilinear four-byte weighting and return the high byte of the
sum divided by 256. Their packed-coordinate layouts differ: 16×16 uses a
4-bit index/fraction per axis; 32×16 and 32×32 use a 5-bit index and 3-bit
fraction for X, and the 32×32 path uses the same encoding for Y. The 32×16
reader instead takes Y index/fraction from the high/low nibbles. The `0xAFE2`
1D lookup uses a 5/3-bit packed coordinate and truncates its weighted sum;
`0xB08E` uses an 8-bit fraction and has asymmetric positive/negative
rounding. The `0xB07B` helper divides its input by five, caps the point index
at 36, converts the remainder to a fraction by multiplying by 51, then uses
the `0xB08E` operation on the table at `0x8C27`. The target-specific
implementation is deliberately kept apart from the generic axis-based Q16.16
interpolation API.

The small arithmetic routines independently rechecked against the J7ESA image
are represented in `src/math_primitives.c`: wrapping 16-bit add/subtract,
saturating 16-bit doubling, a logical 16-bit right shift, the confirmed
unsigned byte divide-by-eight at `0xAF91`, and an 8-bit two's-complement
absolute-value operation. The exact shared overlay at `0xAFB6` is modeled as
signed 16-to-8 saturation; the conversion is exhaustively checked for every
16-bit input pattern. Exact shared overlays at `0xAECA` and `0xAEDB` implement
unsigned and signed byte clamps, `0xAEF0` and `0xAEFC` select unsigned 16-bit
minimum and maximum, and `0xAF37` performs wrapping 16-bit negation. Unsigned
and signed 16×8 Q8 multiply variants are also covered. These helpers are
verified as target-address overlays; high-level consumers remain unidentified
unless stated in the calibration/variable ledgers.

The byte-exact J7ESA helper at `0xB993` clears one bit-addressed RAM flag
(`0x5D`) and four XRAM bytes (`0xF97B`, `0xF97A`, `0xFA94`, `0xFA96`). A
pointer-based state reset model is included, but it is not wired to a physical
memory backend or promoted to an OpenJ7 application-level fuel feature.

The confirmed `0xE57B` MAP diagnostic is modeled as an isolated state tick in
`src/map_sensor_diagnostic.c`. It reads the compared byte at `0xF80C`,
compares it with the two code-table bytes at `0x5EF0..0x5EF1`, and updates the
countdown at `0xF99E`. Once the countdown expires, it selects status bits
`0x1E` or `0x26` according to which comparison branch was active; values in
the interval between the two thresholds reset the countdown to four and clear
both bits. The model deliberately leaves the thresholds' units and the two
status bits' higher-level diagnostic names unresolved, and does not include
the caller's pressure acquisition/filtering path.

The high-confidence idle-ignition correction routine at `0xE778` is modeled
in `src/idle_spark_correction.c`. It preserves the signed-byte input at
`0x6D` unless its magnitude is below the byte at `0x6095`, applies the target's
multiply-by-eight and mode-selected (`0x6094`/`0x6093`) signed Q8 scaling,
saturates through the recovered `0xAFB6` helper, clamps with the signed
limits at `0x6096..0x6097`, and returns the value written to `0xFAB0`. The
model exposes raw calibration bytes and the selector as arguments; no physical
unit or user-facing calibration name is inferred beyond the recovered
function's idle-ignition role.
The reference BIN stores raw bytes `49 2B 03 FC 14` at `0x6093..0x6097`; a
fixture test uses these actual limits/scales and verifies threshold equality,
negative fixed-point rounding, mode selection, and output clamping.

The arithmetic stage of the high-confidence `0xAC11` path is modeled in
`src/q8_setpoint_blend.c`: it wraps the map-plus-mode-base byte sum, applies
the table-provided upper cap, blends the target with the previous 16-bit Q8
accumulator using the recovered byte scale, and stores with 16-bit wrap. The
map reader/selector preceding this stage and the setpoint's physical meaning
remain unresolved; tests exercise the blend contract without naming the
controlled quantity.

The 16×16 routine is used by 21 call sites; selected 32×16 and 32×32 paths
are chosen by configuration bits for overlapping map storage (including
`0x7CF7` and `0x9294`). This C increment implements the lookup arithmetic and
RAM-backed four-cell reads but does not yet reproduce each caller's coordinate
preparation, mode selection, or subsequent fixed-point/control calculation.
Host tests cover packed decoding, boundary rejection, rounding, and active-RAM
visibility; Keil C51 and SDCC currently compile-smoke the new primitives.
That is not a complete ECU-control port or proof of cycle-time suitability.

## J7ESA serial/K-Line observations

The recovered J7ESA reset/peripheral initialization sets `P0=0xFF`,
`P1=0x1C`, `P2=0x00`, and `P3=0x39`. These are observed latch values, not a
complete connector pin map. The code configures serial handling at `0xBFD6`
with `S0CON=0x40` (mode 1, 8-bit UART), `PCON=0x80` (`SMOD=1`),
`ADCON0=0xC0` (`BD=1`), `S0RELH:S0RELL=0x03:0xD0` (`S0REL=0x3D0`), and
enables `REN0` and the serial interrupt. Startup also writes `PRSC=0xD5`, so
the `S0P` divide-by-2 setting is active. An earlier reconstruction labeled
the values `0x34` and `0x2C` as `SADDR`/`SADEN`; that interpretation is
withdrawn. The C509-L SFR map identifies direct addresses `0xA9`/`0xB9` as
`IP0`/`IP1` and does not list `SADDR`/`SADEN`. More importantly, protocol
address/command temporaries are accessed by `MOV @R0`/`MOV A,@R0` (indirect
internal-RAM addressing), which is distinct from direct SFR instructions.
Do not treat those software temporaries as UART address registers or as
hardware SFR setup.
With these divider bits, the baud formula is
`fOSC / (64 * (1024 - S0REL))`; `S0REL=0x3D0` therefore reduces to
`fOSC / 3072`. A host-testable helper computes a nearest reload from an
oscillator/baud pair, and returns `0x3D0` for 16 MHz / 5208 baud. The owner
confirms a nominal 16 MHz crystal on all Январь 7.2 units; use this family
nominal for calculations, not as a per-board frequency measurement. Physical
baud and oscillator tolerance remain unverified. The receive interrupt
handler at `0xCB05` reads `S0BUF` after clearing `RI0`; the transmit handler at
`0xCB8D` writes
response bytes to `S0BUF` after `TI0`. A later inspection of the local
`J72_ES_R11_124` schematic now supplies a board-revision-specific candidate
transceiver path; see [`janvar72-board-evidence.md`](janvar72-board-evidence.md).
It does not establish that a physical ECU has this revision.

The framed receive logic stages bytes at XRAM address `0xF700`. Expected frame
length is derived from the first byte and, for length-zero forms, a later
header byte. The frame validator checks byte 1 for `0x10`, bits 7..6 of byte 0
for `10b`, and compares the trailing byte against the 8-bit additive sum of
the preceding frame bytes. `0xCBFE` dispatches parsed commands; the standard
dispatcher recognizes command bytes including `0x10`, `0x11`, `0x14`,
`0x18`, `0x20`, `0x21`, `0x23`, `0x30`, `0x3B`, `0x3E`, `0x81`, and `0x82`.
An observed status response is seven bytes:
`83 <address> 10 7F <command> <status> <checksum>`.
An additional response path emits eight bytes:
`84 <address> 10 70 <command> <operation> <result> <checksum>`; the recovered
handler places those three bytes in that order, and the checksum routine adds
all seven preceding bytes modulo 256. For extended commands `I` through `N`,
operation `0` returns the current byte and clears its pending-update flag;
operation `1` returns it without clearing; operation `7` copies the request
byte into the value, sets its pending flag, and returns the new value. The
six mapped values are internal byte `0x61`, internal byte `0x62`, XRAM `0xF88F`,
XRAM `0xFF47`, internal byte `0x6F`, and internal byte `0x49`, respectively.
Their semantic names are not established. Command `q` stores its operation
byte in XRAM `0xF832`. This byte is read directly at 24 sites in the recovered
image; 21 distinct call-site comparisons test values `0x01..0x0F` and
`0x11..0x16`, selecting different branches in calibration lookup paths. This
confirms that `q` writes a shared runtime mode/lookup selector, but does not
identify the caller-facing names or semantics of those selector values.
Command `r` with operation `1` sets bit 7 of internal byte `0x91`; the main
loop consumes this request and transitions into the state-gated `0xEE` receive
path described below. These state effects are implemented in the host model.
Their response status/value semantics remain unmapped, so the model returns a
state-only result instead of fabricating a response packet.

The same `0x30` dispatcher has additional stateful subcommands which are not
yet fully implemented. Static control-flow analysis shows that `0x01`..`0x04`
modify timer/output-control bits and high flags; `0x05`/`0x06` modify high
flags and paired state bits. Subcommands `0x09`..`0x0D` update internal state
and boolean inputs. For `0x09`..`0x0C`, the input byte is selected from
`0xF706` or `0xF707` according to bit `0x7F`; the host model accepts the
already-decoded logical input and does not model that transport-mode selector.
Subcommand `0x09` has confirmed operations `0`, `1`, and `6`:
operation `0` clears bit 3 of internal byte `0x79` and returns bit 3 of XRAM
byte `0xF9A7`; operation `1` returns that XRAM bit without changing the
internal byte; operation `6` sets bit 3 of `0x79`, sets internal bit address
`0x73` from the boolean request payload, and returns that boolean. It uses the
standard eight-byte response. The same mapping is established for `0x0A`
(flag bit 0 of `0x79`, status bit 4 of `0xF9A7`, output bit `0x70`), `0x0B`
(flag bit 2, status bit 5, output bit `0x72`), and `0x0C` (flag bit 1,
status from bit address `0x41`, output bit `0x71`). Each supports operations
`0`, `1`, and `6` with the standard eight-byte response. Subcommand `0x0D`
has confirmed operations
`0`, `1`, and `6`:
operation `0` clears internal bit 2 of byte `0x7B`; operation `1` reads
whether XRAM byte `0xF806` is nonzero; operation `6` sets that internal bit,
stores `0` or `0x40` in `0xF806` depending on whether its payload is zero,
and returns the resulting boolean. It uses the standard eight-byte response.
Subcommand `0x0F` has confirmed operations `0`, `1`, and `6`:
operation `0` sets bit `0xB2`; operation `1` writes the inverse of bit `0xB2`
to bit `0xE0` and returns that bit; operation `6` normalizes its payload to a
boolean in the accumulator, copies that value to the modeled `0xE0` bit, sets
bit `0xB2` to its inverse, and returns the boolean. Address `0xE0` is the
accumulator's bit 0 in the C509 SFR map, so the host model only tracks these
observed command-local effects; it does not model all intervening CPU
accumulator writes. The command uses the standard eight-byte `0x84/0x70`
response. These bit-level observations do not establish the application
meaning or hardware safety of changing bit `0xB2`. For `0x41`,
operations `0` and `1` are accepted; operation `0` clears bit 5 of the
auxiliary pending byte and operation `7` copies its request payload to internal
byte `0x64` and sets that pending bit. For `0x42`, the corresponding pending
bit is bit 6 and operation `7` writes its payload to XRAM `0xF849`. Both
subcommands build an `0x87/0x70` reply containing internal bytes `0x64` and
`0x65` and a selected status byte (`0x53`, or `0x55` when `0x53 == 0xFF`).
The builder sets its transmit length to ten data bytes and then appends the
checksum, so the full response is eleven bytes. It does not write response
byte 9 before checksumming it; that byte is stale/unspecified in the recovered
path and must not be fabricated as zero. The application-level meaning of
these fields remains unknown. OpenJ7's host model tracks the confirmed
`0x09`..`0x0D` and `0x0F` subsets (`0x0E` remains unknown),
`0x41`, and `0x42` state effects. It emits the recovered response for `0x0F`,
but returns state-only for `0x41`/`0x42` rather than fabricating their stale
response byte. `0x01`..`0x08` can affect timer/output/control state, so they
remain deferred until their callers, response fields, and safe-bench behavior
are separately verified.
Address-level effects are recorded in the reconstructed analysis without
assigning unproven names.

There is also a distinct state-gated receive path that may be related to the
user-reported extended diagnostic mode, but the recovered evidence does not
yet establish that it is a general extended diagnostic protocol. After a
command handler sets bit 7 of `DAT_INTMEM_91`, the main loop transfers that
request into state `_6_7`. When the serial transmitter is idle (`_f_0`) and
that state is active, the receive ISR ignores bytes until `0xEE`; the next
byte `0x88` exits the special state, while any other next byte is stored at
`0xF88F` and raises bit 3 of `DAT_INTMEM_7A`. The main loop later adds that
stored byte to `DAT_INTMEM_62`. This is a confirmed auxiliary escaped-byte
path, not yet a complete command/response protocol. Its command trigger,
application meaning, timing, and relationship to any named J7ESA extended
diagnostic protocol remain to be mapped.

OpenJ7 implements these evidence-backed pieces in host-testable modules: the
framed parser, both standard response builders, the `I`..`N` operations over
explicit state slots, state effects for `q`, `r`, `0x09`..`0x0D`, `0x0F`,
`0x41`, and `0x42`, and
dispatch of the observed `0x30` service frame. The `0x41`/`0x42` dispatch
intentionally withholds a reply because its recovered frame includes an
uninitialized/stale byte. A received frame can be explicitly aborted by its
transport owner after an inter-byte timeout. The separate `EE`-prefixed
auxiliary byte parser remains gated by its caller, matching the firmware's
surrounding state checks. These pieces are not
connected to a C509 UART/K-Line transceiver or OpenJ7's live-calibration
command set.

The C509 UART is the source of truth for serial peripheral configuration. The
baud formula and register behavior follow the [Infineon C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf),
section 6.5.1.3. An isolated C509-specific configurator now writes the
observed UART mode, `SMOD`, baud divider, `BD`, `S0P`, and receiver-enable
settings from a caller-supplied 10-bit reload value, and marks TX idle as in
the recovered startup path. It does not choose a nominal baud or enable the
serial IRQ; IRQ enable is a separate call that must wait until vectors and
handlers exist. Keil compiles this source against `REG509.H`. The smoke script
also links a tiny SFR-only C509 image and emits Intel HEX; this checks the
compiler/linker/converter path, not an OpenJ7 firmware target. The installed
Keil evaluation linker is restricted to `0x800` code bytes. OpenJ7 core
modules remain separately compiled and are not linked into a complete image.
The inspected Январь 7.2 schematic revision maps P3.0/RxD and P3.1/TxD through
a TLE6258 to XP1 pin 71; this candidate mapping and its limitations are
recorded in [`janvar72-board-evidence.md`](janvar72-board-evidence.md). Match
the actual hardware revision before assigning connector pins or enabling the
driver. Do not infer Январь 7.2 wiring from the Январь 5.1 scan.

The C509-L memory organization and XRAM mapping are documented in the
[Infineon C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf),
sections 3.4.2 and 3.4.6. Use this memory map when defining target linker
segments; do not treat `0xF400..0xFFFF` as free space without accounting for
runtime globals, stack, and the RAM calibration pool.

The pressure-map coordinate stage at J7ESA `0xE250..0xE278` is modeled in
`src/pressure_axis_coordinate.c`. It subtracts the axis origin from the scaled
pressure word, maps underflow to zero, shifts the delta right by three,
multiplies by the one-byte coordinate scale using the target's low-16-bit
product, then caps the coordinate at `0xF0`. The preceding capture and sensor
conversion path is not part of this API; its input units remain unspecified.

The branch at J7ESA `0xDE58` is represented by `src/afr_map_selection.c`.
With pressure mode selected, profile byte `0x11` chooses the special lookup
window `0xFE32`, while other values choose map `0x83BA`. In throttle mode,
profile byte `0x08` chooses `0xFE32`, while other values choose map `0x6953`.
The target's `0xB0AA` special lookup implementation and the wider semantics
of the profile byte are intentionally outside this selection function.
The `0xB0AA` path is a 16×16 packed bilinear reader over the selected XDATA
window. Unlike the normalized `0xB00A` reader, it returns the full 16-bit
weighted sum (an 8.8 result). The shared map reader now exposes that form and
is exhaustively tested across all legal packed coordinates. The target fixes
`DPH=0xFE` and replaces `DPL` with `0x32 + cell_offset` modulo 256; this
page-local addressing is implemented by the C509 XDATA callback in
`src/map16_window.c` and covered by an address-wrap host test. The
callback assumes the target's `0xFE00` XDATA page is readable; overall
memory-map and live-table ownership still need integration checks.

The ignition branch at `0xDE9E` has separate selector codes: pressure `0x12`
selects the special XDATA reader and otherwise uses `0x6AC8`; throttle `0x05`
selects the special reader and otherwise uses `0x6DC8`. Its post-lookup byte
is either the selected map value or the wrapping difference from the value at
`0xF802`: it subtracts when bit `0x5A` is set or byte `0x6B` is zero, and
otherwise keeps the map byte. Exhaustive tests cover all byte values and both
branches; the value's physical interpretation remains unassigned.

The emergency-advance routine at `0xDEFC` skips the lookup when bit `0x59` is
set or RAM byte `0x7A` has bit `0x04`; otherwise it stores the wrapping byte
difference between the lookup result at `0x7877` and the reference at
`0xF802` into `0x62`. `src/spark_trim.c` models the verified
gate and arithmetic only; lookup coordinates and surrounding state are not
embedded in this helper.

The final RPM-cutoff state transition at `0xE008..0xE02E` is isolated in
`src/byte_step.c`. A nonzero low-six-bit counter decrements while
preserving the target's carry output from bit `0xF6`; an empty counter chooses
`0x20` or `0x68` with the corresponding carry state. Threshold checks and
timer-window detection before this transition remain outside the module.

Another direct `0xB08E` call site occurs at `0xE290..0xE2A4`: it passes the
bytes at `0xF887` and `0xF888` as the lower curve index and 8-bit fraction,
uses the byte curve beginning at code address `0x84E1`, and writes the sampled
byte to XDATA `0xF87B`. Two callers (`0x1F67` and `0x283E`) derive those
coordinates from internal byte `0x49`: divide by five, cap the quotient at
36, and multiply the remainder by 51. For inputs whose quotient exceeds 36,
the fraction still comes from the original remainder, so the highest sampled
pair can include cells 36 and 37. The raw input's application meaning is
unknown. This is an address- and data-flow observation only; the curve's
application meaning remains unresolved. The existing
`openj7_calibration_ram_curve_step5_sample()` models the same quotient cap,
remainder scaling, and active-RAM two-cell lookup; the lower-level
`openj7_calibration_ram_byte_curve_sample()` models the direct index/fraction
read and confirmed target rounding. Neither is connected to a complete
control path.

The initial cycle-fill map combination at `0xE02F` is represented by
`src/cycle_fill.c`. The target multiplies the `0x75EF` result by 32
and the `0x76EF` result by 8, then adds the 16-bit products. All 65,536 input
pairs are checked. Its caller sets packed X to `0x65` for the `0x76EF` map and
`0x55` for the `0x75EF` map while using the same packed Y coordinate from the
`0x7208` conversion table. `openj7_cycle_fill_read_weighted_maps()` samples
both maps through independent readers and applies those exact X coordinates;
`openj7_calibration_ram_cycle_fill_map_sum()` provides the corresponding
active-RAM path and reports each map's generation. The producer of packed Y,
IAT scaling, and later corrections are not included. The two reads are
separate transactions, not an atomic snapshot across both map identities.
The upstream sensor-to-axis calculation immediately before this lookup is now
modeled as two foreground calls. `openj7_cycle_fill_coordinates_from_inputs()`
derives the code-table position `raw >> 3`, curve fraction `(raw << 5)`, and
load index from the `0xF827` zero, `0x6068` scale, and `0x606A` cap. The caller
fetches the two `0x6104` curve bytes and packed-Y byte from `0x7208`, then
`openj7_cycle_fill_coordinates_from_samples()` subtracts `0x14` with a zero floor
and derives the `0xF887/0xF888` step-five pair (index capped at 36, fraction
still based on the pre-cap remainder). Splitting lookup from conversion keeps
the code-memory read outside the conversion call and removes one nested
callback frame from the 8051 stack. Tests exhaust all 65,536 raw-input pairs
against the recovered formulas and separately exercise table-read failures.
The host and C509/uCsim smoke compose these sequential operations with the
captured 16x16 maps. Per-stage C509 watermarks show sensor-index derivation
and coordinate conversion at `0x7F`; the active-RAM calculation fell from
`0xED` to `0xC1` after removing its redundant wrapper/arguments, reusing the
accumulator, and bypassing the 16x16 dispatch wrapper. The combined smoke's
largest upper-IDATA mark is `0xDA` across all exercised paths, with the
16-byte top guard intact. Important: this runtime smoke uses SDCC's linked
default stack (`SP=0x20` before `main`, `0x22` in the cycle-fill caller), not
the separate reset-probe image's reference `SP=0xC3`. Both SP values are now
read and checked around the cycle-fill calls. This is emulator evidence, not
yet a live ECU cycle or the final firmware startup/interrupt stack budget.
This is still not a live ECU caller: the C509 ADC register sequence, runtime
sensor constants, and M29F200 bank ownership need integration.
The next branch at `0xE067` is now modeled too: when bit `0x04` is set, it
multiplies the weighted sum by the 16-bit value `F8AA + 0x80`, retaining the
carry from that byte addition, then takes product bits 9..24. This follows the
C509 MDU's documented 16×16 operand write order and its result-byte read order
at `MD0..MD3`; exhaustive tests cover every pair of input map bytes and every
multiplier byte. With the branch clear, the weighted sum passes unchanged.
The next observed stage interpolates the curve at `0x63AC` from index/fraction
inputs `0xF887/0xF888`, multiplies the adjusted sum by that byte, and stores
the product's middle two bytes. `openj7_cycle_fill_calculate_base()` now
composes both map reads, the conditional MDU-equivalent scaling, curve
interpolation, and that final multiply; it only publishes the output after all
reads succeed. The gate's application meaning, packed-Y producer, active
source maps, and runtime call path remain separate work. The following
`0xE0C0..0xE10D` branch now has a pure model as well: if table-control bit 2 is
set and the raw bits at bit addresses `0x1E` and `0x26` are both clear, it
multiplies the base-fill word by `RAM_48:RAM_47`, divides by `10000`, and keeps
the quotient low word. Its tests cover every 16-bit ratio across representative
base-fill boundaries, all three gate conditions, and low-word truncation.
This does not identify the branch's application meaning or its live input
producer.
The byte-delta multiply/add branches at `0xE2A5` also use a Q8 factor and the
high byte of the absolute endpoint difference, adding for an ascending pair
and subtracting for a descending pair. `openj7_blend_byte_delta_floor()` models
this operation, exhaustively checked for all endpoint/factor triples.
`openj7_cycle_fill_blend_enrichment()` composes the two uses: `0xF87B` toward
`0xF93B` by the selected map byte, then `0xF99B` toward that first result by
the `0x5F07` scale byte. Four endpoint combinations cover every pair of factor
values in the host test. The surrounding map selection, caller flag, full
correction chain, and C509 hardware arithmetic remain outside that stage.

On the bit-`0x47`-clear branch, event-period preparation at
`0x31E5..0x3218` reads an RPM-indexed 16-bit base interval from code table
`0x7BC7`, obtains a Q7 correction from the 16×16 lookup at `0x9BC7`, then
applies two confirmed arithmetic stages: saturating 16-bit doubling (`0xAF3F`)
followed by unsigned Q8 multiplication (`0xAF08`). Since the multiply's Q8
factor is applied after doubling, `0x80` is neutral absent doubling saturation
and truncation. The result is stored at `0xF8BA..0xF8BB`; a separate event
interrupt later transfers it to CCU compare registers. When bit `0x47` is set,
the caller sets `R2` to `0x80` but skips both the `0x7BC7` base lookup and the
`0xF8BA..0xF8BB` write; it follows a distinct calculation starting from
`0xF934` and code table `0x8F2A`. Thus `0x80` is not a neutral correction to
the same base-interval path. `openj7_scale_event_interval()` models only the
bit-clear branch's arithmetic composition and is exhaustively checked for
every 16-bit base and 8-bit correction. It does not yet perform the table
lookups, index selection, timer programming, or channel scheduling.

The bit-clear event-period branch is now composed in
`src/event_period.c`. Its caller inputs remain explicit raw bytes: the packed
RPM coordinate (`R2`), coordinate-curve index (`0x52`), and interval-table
index (`0x54`). It reads one coordinate from `0x7208`, samples the correction
map at `0x9BC7`, rounds the interval-table index down to an even byte offset in
`0x7BC7`, reads the low/high byte pair, and applies the isolated arithmetic
helper. Host tests verify read order, addresses, packed-cell offsets, even
indexing, and that read failures do not publish a partial period. The module
is not called by a timer ISR and still lacks a physically validated flash
reader. `src/c509_code_read.c` supplies a C509/SDCC code-address-space callback
used by that interface. Its host build deliberately fails closed and has a
test proving it leaves caller output untouched. Keil C51 and SDCC compile the
target implementation. This confirms compiler support for code-space reads,
not the physical M29F200 bank/window mapping; the callback is not yet enabled
in a firmware startup or timer path.

## Implementation rules

- Implement recovered behavior as independent OpenJ7 code from a written
  specification; do not copy reconstructed assembly or binary routines.
- Keep J7ESA compatibility transport separate from OpenJ7's own RAM-edit
  protocol. Reusing an electrical/UART setup does not imply reusing
  undocumented command semantics.
- Keep uncertain values out of production pin/baud constants. Add a value
  only after tying it to target code, an applicable Январь 7.2 schematic, or a
  controlled measurement, and record the evidence.
- Before connecting the state machine to C509 interrupts, add host tests for
  lengths, checksums, escape transitions, command dispatch, timeouts, and
  malformed input.
