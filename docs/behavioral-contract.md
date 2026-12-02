# J7ESA behavior contract: initial C host-model scope

This is an independent requirements record, not a translation of the
reconstructed assembly. It distinguishes confirmed calibration observations
from behavior that is not yet specified.

## Confirmed calibration observations

- The J7ESA BIN and its matching `.j7` calibration description are a paired
  reference. Do not substitute J7ES metadata for J7ESA.
- CTPro presents 16x16 and larger map views. At least some map descriptions
  share data addresses and are selected by configuration mode.
- The confirmed 32x32 pressure-correction view uses RPM and absolute pressure.
  Its displayed coefficient corresponds to the raw byte divided by 128; the
  controlled edit was used to verify this scale.
- The `.j7` provides editor names, axes, units, and display parameters. These
  alone do not prove runtime conversion or call-site behavior.
- Some code-read tables have no editable descriptor in the supplied `.j7`.
  Their names, units, and editable UI representation must not be inferred from
  similarly named J7ES maps.

## Implemented host-model contract

- Grid descriptors hold pointers to caller-owned axes and row-major cells
  (`row * columns + column`), keeping the descriptor small. This is the model's
  chosen in-memory representation, not a claim about BIN layout or target ROM
  mapping.
- Axes are unsigned 16-bit breakpoints and must be strictly increasing.
- Inputs outside an axis use endpoint clamping.
- Interpolation is bilinear; fractional results, scale, offset, and output use
  signed Q16.16 fixed-point arithmetic.
- Raw values are converted using an explicit Q16.16 scale and offset supplied
  by the caller. No implicit conversion is applied to generic maps.
- Conversion is rejected if its intermediate values could overflow the
  documented safe Q16.16 range.
- Only the confirmed 32x32 pressure-correction decoder applies `raw / 128`,
  represented as `raw * 512` in Q16.16.
- The generic 1D curve sampler uses the same explicit scale/offset, axis
  validation, endpoint clamping, and linear interpolation. It is a reusable
  mathematical primitive; no particular J7ESA runtime curve has yet been
  mapped to it.
- Separate 16×16, 32×16, and 32×32 J7ESA lookup paths model the confirmed
  routines at `0xB00A`, `0xADD4`, and `0xAE05`. The 16×16 reader uses a 4-bit
  index and 1/16 fraction in each coordinate nibble. The wide readers decode
  the target's 5-bit index plus 3-bit fraction for X; 32×32 uses that encoding
  for Y too, while 32×16 uses Y's high/low nibbles for index/fraction. Each
  combines four row-major byte cells with bilinear weights and returns the
  high byte of the weighted sum (truncation after division by 256). These
  target-compatible paths are separate from the generic Q16.16 grid sampler.
  RAM-backed wrappers read the four cells in one bank transaction, so live
  edits affect subsequent lookup results. Fractional coordinates beyond a
  table's final row/column are rejected rather than reading outside it.
- The byte-pair interpolation primitive models the confirmed routine at
  `0xB08E`: a 0..255 interval fraction, positive-delta round-to-nearest with
  half-up behavior, and negative-delta truncation toward the lower endpoint.
  The differing branches are retained rather than normalized to symmetric
  rounding. Its RAM curve wrapper reads both adjacent active bytes in one
  bank transaction. The separate 32-point packed curve reader models
  `0xAFE2`, where a 5-bit index and 3-bit fraction select adjacent cells and
  interpolation truncates the weighted byte sum after division by 256.
- The step-5 curve helper at `0xB07B` divides its input by five, caps the
  quotient at 36, scales the remainder by 51, and passes that pair through the
  confirmed `0xB08E` interpolator. Its RAM adapter reads only the selected two
  points; a 38-byte minimum prevents the capped fractional case from crossing
  the declared map boundary.
- Confirmed J7ESA arithmetic helpers are modeled separately: wrapping 16-bit
  add/subtract, saturating 16-bit doubling, logical divide-by-two, unsigned
  byte divide-by-eight (`0xAF91`), and the byte two's-complement absolute-value
  operation. The shared byte-exact conversion at `0xAFB6` saturates a signed
  16-bit two's-complement value to signed 8-bit bounds. Shared byte-exact
  overlays at `0xAECA`/`0xAEDB` clamp unsigned/signed bytes, `0xAEF0`/`0xAEFC`
  select unsigned 16-bit minimum/maximum, and `0xAF37` performs wrapping
  16-bit negation. The signed byte clamp expects a negative lower bound and a
  nonnegative upper bound. The 16×8 Q8 multiply helpers preserve unsigned
  truncation and signed floor behavior from the recovered routines. These
  primitives do not assign semantics to their higher-level call sites.
- The recovered J7ESA helper at `0xB993` clears bit-addressed state slot
  `0x5D` and XRAM bytes `0xF97B`, `0xF97A`, `0xFA94`, and `0xFA96`. OpenJ7
  models the reset over explicit state fields without binding these addresses
  to an unverified target memory driver.
- The `0xE57B` MAP-diagnostic tick compares the byte at `0xF80C`
  against code bytes `0x5EF0` and `0x5EF1`. It decrements the `0xF99E`
  countdown in either out-of-range branch, latches status bits `0x1E`/`0x26`
  when the countdown expires, and reloads the countdown to four while
  clearing both bits in the interval between the thresholds. The isolated
  model receives that input byte and thresholds as inputs; it does not
  claim their physical units or bind the status bits to a named fault code.
- The confirmed idle-ignition correction path at `0xE778` treats direct byte
  `0x6D` as a signed delta, zeros it only when its magnitude is below the
  threshold at `0x6095`, multiplies it by eight, then applies the scale at
  `0x6094` or `0x6093` according to selector bit `0xE7`. The target's signed
  fixed-point product is saturated to a byte, clamped by the signed bounds at
  `0x6096..0x6097`, and written to `0xFAB0`. The pure model keeps these raw
  inputs explicit and does not assign physical units to the delta or output.
- The post-lookup stage in `0xAC11` adds the map byte to the mode-indexed base
  byte with 8-bit wrap, caps that target, then updates the stored 16-bit Q8
  value as `previous * uint8(0 - scale) / 256 + target * scale`; the negated
  scale wraps to one byte and the final sum wraps to 16 bits, matching target
  instructions. The map-selection/lookup stage
  and physical meaning of this mode-dependent setpoint remain outside this
  primitive.
- The OpenJ7 RAM-bank primitive catalogs maps by ID and captures requested
  raw cell bytes into one caller-owned RAM pool. The initial planning budget is
  1024 bytes: one 32x32 byte map or four 16x16 byte maps, before runtime state
  and metadata.
- A map capture copies its full default cell payload once, either from a
  caller-owned defaults pointer or through a map-specific nonvolatile-source
  reader callback. Failed reads do not publish the map or advance the
  used-pool boundary; a failed reader may have dirtied that unallocated pool
  tail, which a later capture must overwrite. The callback may be backed by a
  future verified external-Flash adapter. Reads copy at most 32 requested
  bytes under caller-provided short
  critical-section hooks and return a per-map generation.
- A single live point write is limited to 1..4 bytes. `writev` can atomically
  commit up to eight non-overlapping regions, 32 bytes total, under one
  critical section; one batch increments map generation once. The caller must
  serialize writers and stage/validate the full edit before calling either
  API. Writes never touch non-volatile storage. The bounded batch has host
  tests, but its interrupt latency has not been measured on C509 and it is not
  yet called from a live control loop.
- A 2D control-loop sample can read its four active RAM-map corner cells with
  one `readv` transaction/critical section, then uses the same bilinear
  interpolator as ROM-backed host samples. The sample returns the map
  generation observed with those cells; uncaptured maps fail instead of
  silently falling back to defaults.
- A 1D control-loop sample similarly reads its two active RAM points in one
  critical section and uses the same linear interpolator, returning the
  generation observed with those values.
- The bank is a host-testable storage abstraction. It does not yet establish
  that a particular C509 memory segment can address the defaults/buffers or
  that the selected maps fit the target RAM budget.
- The crank-trigger module tracks a free-running 16-bit timestamp and detects
  repeated missing-tooth gaps after the configured number of physical edges.
  Its Q8.8 gap threshold and wheel dimensions are caller-provided. Tests cover
  synthetic 60-2 and 36-1 pulse trains, one timer wrap between edges, modest
  speed change, and loss of synchronization. This establishes only the
  software algorithm; it is not wired to a target timer or sensor.
- `openj7_pressure_axis_coordinate()` reproduces the isolated pressure-axis
  scaling stage at `0xE250..0xE278`: subtract the calibrated axis origin,
  return zero on underflow, shift the unsigned delta right by three, multiply
  by the calibration byte as Q8 (`MUL_R0R1_B` returns the product's high
  byte), and cap the resulting coordinate at `0xF0`. The implementation uses
  a 32-bit intermediate so the multiply does not wrap before the Q8 shift. Its
  input is the upstream scaled pressure word; the preceding capture and
  sensor-conversion stage is not yet represented by this API.
- `openj7_select_air_fuel_map()` reproduces the map-address branch at `0xDE58`.
  Given the already-decoded pressure/throttle mode bit and the profile byte, it
  selects `0x83BA`, `0x6953`, or the special-reader window at `0xFE32`. It does
  not itself perform either map lookup or infer the profile byte's broader
  meaning.
- The special reader called by that branch at `0xB0AA` uses a 16×16 packed
  coordinate and returns the unnormalized 8.8 bilinear weighted sum. The
  callback-based `openj7_table16_weighted_sum_packed_with_reader()` preserves
  that return width instead of dropping its fractional byte. The C509
  callback fixes `DPH=0xFE` and performs page-local `DPL` addressing.
- The ignition map branch at `0xDE9E` is modeled separately: it selects the
  pressure/throttle map or special reader from the load mode and profile byte,
  then represents the final byte subtraction as an explicit post-lookup step.
- The emergency-ignition branch at `0xDEFC` now models its two gate conditions
  and the map-minus-reference byte result. It leaves the output untouched when
  inhibited; the map lookup and caller-state source remain separate inputs.
- The state tail at `0xE008..0xE02E` has an independent RPM-cutoff transition
  model. It captures the countdown and `0xF6` carry behavior only, not the
  upstream RPM-window or calibration checks.
- The base cycle-fill path at `0xE02F` combines its two map bytes as
  `8 * value[0x76EF] + 32 * value[0x75EF]` before later corrections. This
  weighted sum is isolated. `openj7_cycle_fill_read_weighted_maps()` also
  samples the two 16×16 inputs with the target's fixed packed-X coordinates
  (`0x65` and `0x55`) and caller-supplied shared packed-Y coordinate. The
  RAM-backed `openj7_calibration_ram_cycle_fill_map_sum()` reads the active
  copies and returns each map's generation separately; the two map reads are
  not one atomic cross-map snapshot. The source of Y, temperature scaling, and
  downstream maps remain separate stages. When raw bit `0x04` is set, the
  following target path adds `0x80` to byte `0xF8AA` (preserving carry as a
  high byte), multiplies that 16-bit factor by the weighted sum in the C509
  MDU, then takes product bits 9..24. `openj7_cycle_fill_apply_mode_gain`
  models this branch; with bit `0x04` clear the weighted sum passes through.
  The path then interpolates two bytes from code table `0x63AC` using index
  and fraction inputs from `0xF887/0xF888`, multiplies the adjusted sum by
  that factor, and retains product bits 8..23. The composed
  `openj7_cycle_fill_calculate_base()` models the read order, interpolation,
  and result publication. The exact upstream meaning of the flag, multiplier,
  coordinates, and correction curve is not assigned by this arithmetic
  contract. At `0xE0C0..0xE10D`, another branch runs only when bit `0x04` of
  the `0x5F02` control byte is set and bit 6 is clear in both raw state bytes
  corresponding to bit addresses `0x1E` and `0x26`. It multiplies the current
  16-bit fill by the little-endian word `RAM_48:RAM_47`, divides by `10000`,
  and stores the quotient's low 16 bits; otherwise the fill passes through.
  `openj7_cycle_fill_apply_runtime_scale()` models these raw gates and target
  truncation without interpreting the flags' application meanings.
- `openj7_blend_byte_delta_floor()` reproduces the signed endpoint-delta
  multiply-and-add operation observed twice in the byte arithmetic at
  `0xE2A5`: scale the absolute byte difference by a Q8 factor with floor
  truncation, then add or subtract it from the starting byte with 8-bit wrap.
  `openj7_cycle_fill_blend_enrichment()` composes the two observed operations using
  values corresponding to XDATA `0xF87B`, `0xF93B`, and `0xF99B`; it does not
  include selected table lookups, caller flags, or later hardware arithmetic.

## Not specified or not implemented

- Runtime selection rules for every overlapping map and exact configuration
  flag semantics.
- Sensor pin assignments, ADC acquisition timing, signal conditioning, and
  fault thresholds for a replacement controller.
- Physical trigger semantics for 36+1 and RPD patterns, cam phase, sensor
  polarity/edge, reference-to-TDC offset, crank/cam phase synchronization,
  ignition scheduling, dwell, injection scheduling, and interrupt-latency
  limits.
- Exact engineering conversions for most map cells and axis breakpoints.
- C509 linker memory layout, SFR addresses, startup and interrupt vectors,
  output polarity, safe states, electrical limits, and watchdog policy.
- The final set of calibration blocks captured together at runtime and their
  aggregate size. Map selection is dynamic within the verified on-chip RAM
  budget; the planned map list defines implementation order, not capture
  priority. The C509-L manual reports 3 KiB on-chip XRAM; the initial RAM
  calibration pool reserves 1 KiB, subject to a target linker-map budget.
- Target-specific atomic buffer placement and control-loop access paths for
  RAM-resident calibrations.
- Whether a physical ECU matches the inspected `J72_ES_R11_124` design and
  its exact connector wiring. That schematic/netlist maps C509 P3.0/RxD and
  P3.1/TxD through a TLE6258 to connector XP1 pin 71; see
  [`janvar72-board-evidence.md`](janvar72-board-evidence.md). Confirm the
  hardware revision and electrical behavior before enabling a driver. The
  available J5 schematic is not applicable for Январь 7.2 pin assignments.
  J7ESA's recovered SFR accesses and serial protocol remain the behavioral
  reference; see [`j7esa-interface-evidence.md`](j7esa-interface-evidence.md).
- Required compatibility level: behavioral similarity, diagnostics,
  telemetry, or another independently defined acceptance criterion.

The current SDCC build is only a generic MCS-51 compiler smoke test. It does not
model C509 peripherals or drive hardware and must not be treated as flashable
ECU firmware.
