# MOD11 source and evidence census

Research crosswalk for Phase 1 only. It is not normative implementation text;
source labels and line ranges are retained here for auditability.

## Pinned artifacts

| Artifact | SHA-256 | Used for |
|---|---|---|
| `j7es.asm` | `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` | ADC4 conversion callers, diagnostic transfer call/gate, state merge call order |
| `j7es_out_pin.asm` | `2CBD6F49E5B5592A81AA829B5AC22855B2EF1143241F1F5845392DA99ACD72AB` | three-slot evaluator and serial state publisher |
| `j7es_data_area.asm` | `F4790E5231437668675659348FAD98321295C2097D59E9BD96AB99CA763C8640` | descriptor/default/threshold/table extents |
| supplied M86A CHM | `CCAF374190D130DBB8F419C1085B6D6C77989A00B3F97323A93AFD2CB3231270` | user-confirmed upstream-heater semantic reference only |
| reference BIN/HEX | provenance recorded in `CLONE_SPEC.md` | byte/image comparisons; not a new test in this package |

## Source paths and exact limits

| Path/range | Observation | What it does not prove |
|---|---|---|
| main reset/start `0x1EDF..0x1F0D` | selector-4 sample → table `0x6104` → subtract `0x14` with floor → converted byte published into reset seed locations | physical sensor, heater use, steady cadence |
| main candidate `0x2776..0x27C6` | distinct selector-4 caller converts through the same table and publishes another state; strict comparisons use `0x5FB6` and wrapped byte difference against prior state | that state is heater input, diagnostic, or a particular temperature |
| main dispatch around `0x56F7` | one conditional caller of the diagnostic read routine under an internal bit gate; several diagnostic services follow | service cadence, source of gate, driver response mapping |
| `j7es_out_pin.asm`, evaluator entry through return | scans exactly three descriptors; priority 0→3; zero entries skip without terminating; per-route threshold/map behavior and persistent slot state | identity or periodic schedule of any particular load |
| `j7es_out_pin.asm`, merge/publisher | validity-conditioned state merge, two 16-bit groups, command bytes, pin-write order | external IC acceptance or latched output |
| `j7es.asm`, shared serial-input helper and diagnostic reader near `0xB090..0xB2D3` | reads four bytes, maps pair values into `F9C4..F9C6`, advances pump/fan/heater diagnostic counters, and mask/OR-merges status into `F4CF..F4D1` | external device/channel labels and per-bit DTC names; physical serial polarity/edge and fault stimulus |
| R11/124 netlist and TLE6240GP documentation | candidate XP1.48→OUT13 and XP1.70→OUT4/parallel input route; P5.3/4/5 and P9.7 serial framing candidate | exact board revision installed with the reference image; runtime channel selection/polarity |

## Output-slot oracle details

For each descriptor slot 1..3, a nonzero byte chooses only its first set type
bit. Type 0 uses the configuration-selected gate/coordinate pair and preserves
state inside the deadband; type 1 clamps its row index to 0..5 and compares
RPM against two six-byte vectors, preserving the source carry ambiguity at
equality with the first limit; type 2 indexes the lookup with the runtime
one-dimensional coordinate and publishes bit 3; type 3 builds the rounded
RPM/pressure packed index and publishes bit 4. Types 2 and 3 publish explicit
zero. A threshold hold does not increment the update count. Results merge into
the existing state byte; publication of slot 2 also sets the validity marker.

One literal evaluator caller was found at the main dispatch block beginning
near `0x5A2B`; two conditional paths enter it, while a neighboring reset path
can end in a self-loop. This is static control-flow evidence, not a periodic
100-ms or 1000-ms schedule. The reference image stores `0x01` at descriptor
byte `0x5EF9` while the pinned data-area default is `0x00`; that difference
must remain part of source/image provenance.

CFG binding for the evaluator: source label `OUT_PIN_PROCESS` assembles at
reference-BIN entry `0x4666` as `MOD00_FN4666`; reset-root caller
`MOD00_FNDF24` reaches it at `0x465D`. The function has 23 conditional branch
sites in the selected CFG scope. Forty-six isolated C509-L Keil CLI probes
exercise both local successors at every site; their records and image hashes
are in `probes/auxiliary-output-branch-vectors.generated.json`. Four more
single-step probes at `0x46D2` and `0x46E0` seed equal operands with CY=0/1;
all reach the fall-through instruction and report `PSW=0x01`, so both `CJNE`
instructions clear CY regardless of incoming carry. The first following
`CPL C` therefore takes the set route on equality; the second comparison's
`JNC` takes the clear route on equality. These probes close local equality
semantics only, not natural scheduling, active calibration values,
external-driver response, or pin timing.
The normative split is `SPEC-output-007` for the CFG/function linkage and
`SPEC-output-003` for evaluator semantics.

## Driver serial and diagnostic observations

The output publisher transfers `F0, state-A` and `FF, state-B`, MSB first,
with P5.3 as data, P5.4 as clock and P9.7 as framing. The diagnostic reader is
called when the source scan pulse is set and the caller's inhibit bits are
clear. It shifts four eight-bit results over two CS groups. `DIAG_DEVICE`
decodes the pairs into internal status bytes and per-subsystem counters; the
mainline masks and ORs the resulting status into `F4CF..F4D1`. The normative
pair mapping and `.j7` cycle thresholds are now in `SPEC-output-005`.

The earlier P1.4 high/low simulator contrast was only an injected pin value,
not a firmware observation: no `P1.4` read exists in the pinned source tree.
The emulator also has no qualified DA10 model or board coupling. Firmware
consumption through status bytes is source-proven; external channel/DTC names,
electrical edges and physical fault response are not.

The candidate `P9.1/CC11` parallel-input route to driver `OUT4` remains
unqualified: a P9 latch snapshot cannot represent an alternate timer pin, and
the simulator has no usable PORT9/CC11 VTREG in the cited test setup. Do not
interpret serial traffic alone as a pump command.
