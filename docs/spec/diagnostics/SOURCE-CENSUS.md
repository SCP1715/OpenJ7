# MOD07 source census and profile boundary

Research index for Phase 1. The normative contracts are in `SPEC.md`; this
file records where source behavior was checked and what remains unproven.
The pinned files below are the licensed J7ESA v0.4.9 snapshot. This census
does not equate its internal records with a public January 7.2 standard.

## Pinned source artifacts

| File | SHA-256 | Role in this module |
|---|---|---|
| `j7es.asm` | `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` | UART0 initialization, RX/TX service, block validation, dispatcher, error/response builders, timeout/recovery and optional telemetry/control paths |
| `j7es_data_area.asm` | `F4790E5231437668675659348FAD98321295C2097D59E9BD96AB99CA763C8640` | Source-side buffers, selectors, constants and indexed records referenced by the message paths |
| `j7es_macros.asm` | `3413F14C36630CDDE268668FA4A235F1076B1D24A619714A3ED2B1076F09B0A6` | Included UART sentinel handler expansion used at the conditional ISR route |
| Reference image | `E4BB92E8B7D09486CEFEAA3F4BCE2DF4970BAE14DBFBFA687F5561997DC8E920` | Simulator observations in `vectors.json`; it does not provide a complete wire-profile oracle |

Hardware reference: [C509-L User's Manual, edition 11.97
(Infineon-hosted PDF)](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf),
sections 6.3.2, 6.3.6.2, 7.1 and 7.2. The manual documents S0CON/REN0/RI0,
compare-timer-1 control/reload, and `ECT1=IEN3.3`; it does not qualify a
specific vehicle-board revision.

Line numbers are relative to the pinned source files and are navigation aids;
address claims are retained separately from measured BIN results.

## Source-to-contract index

| Source location | Source-level behavior | Normalized contract | Evidence limit |
|---|---|---|---|
| `j7es.asm:15139..15156`, `4723..4744`, `5652..5659` | startup configures UART0, standard Timer 1 and compare timer 1 (`0x43`, reload `0xFE0C`), then enables RX | `SPEC-diagnostics-008` | reload/clock decode depends on the C509-L register map; simulator readback is not a physical-clock measurement |
| `j7es.asm:15789..15886` | RX handler checks and clears `RI0`, resets the gap counter, sets bit 3 of `IEN3` with `ORL #08`, stores payload and clears the same bit with `ANL #F7` on expected block completion | `SPEC-diagnostics-001`, `002` | C509-L manual identifies this bit as `ECT1`; setting the local source gate does not prove timer progression or CPU admission |
| `j7es.asm:388..395` | compare-timer-1 overflow vector increments the gap counter if the CPU admits this interrupt | `SPEC-diagnostics-002` | Reset-started Keil vectors observe entry at `0x00DB` and a subsequent counter increment; wall-time cadence is unknown, and different checkpoint/query streams do not yield equivalent states at comparable `T` counts |
| `j7es.asm:1325..1373` | ordinary Timer 1 service checks the gap counter against `0x28`, clears `REN0` and `IEN3.3`, and sets completion state | `SPEC-diagnostics-002` | `DIAG-INTERBYTE-05/06` observe the local timeout transition in their detailed scripts; `DIAG-INTERBYTE-07` remains enabled at the comparable 46,000-step checkpoint. `DIAG-INTERBYTE-08` observes no second-byte acceptance after timeout through a bounded simulator window. Script-independent latency and general re-arm remain unresolved |
| `j7es.asm:15892..15927` | TX service drains prepared buffer and toggles service state | `SPEC-diagnostics-006` | seeded vectors do not prove a natural external command/session |
| `j7es.asm:15938..15998` (`CHK_MSG`) | first-error order: type `01`, header class `02`, short count `04`, modulo-256 sum mismatch `08` | `SPEC-diagnostics-003` | normal receiver waits for the declared boundary; short-count reachability is not established |
| `j7es.asm:16000..16037` (`PROC_MSG`) | copies target/selector fields, invokes error handling or response formatter | `SPEC-diagnostics-004`, `005` | dispatcher gate and command producer remain unqualified on a natural session |
| `j7es.asm:16038..16110` (error handling) | codes `01/02` clean/re-arm; codes `04/08` may construct seven-byte records only when internal gate is open | `SPEC-diagnostics-003..005` | expected records are source-oracles until natural TX is captured |
| `j7es.asm:16111..16119` | recovery clears `IEN3.3`, resets receive buffer and sets `REN0` | `SPEC-diagnostics-002`, `004` | source write is `ANL #0xF7`; it clears the same `ECT1` gate set by RX |
| `j7es.asm:16126` (`FMT_RPL`) | command-specific builder dispatch, including internal selectors `81/82` | `SPEC-diagnostics-004`, `005` | one valid source-to-document RAM-mode candidate is not proof of all commands |
| `j7es.asm:19042..19109` (`PROC_MSG_IOLI_NEW_CODES`), `j7es_ram_capture_f.asm:1..8` | internal `R4=0x71` branch calls the `R3→XDATA[0xF832]` helper at BIN/listing `0xDB3E` (`12 E7 27`); the caller's `JC` is not taken after the helper clears CY | `SPEC-diagnostics-010` | byte-matched static dispatch only; it does not establish natural session ingress, public opcode identity, or the external origin of R3 |
| `j7es.asm:17192` (`SEND_RPL`) | prepared response length and bytes are passed to TX state machine | `SPEC-diagnostics-005`, `006` | queue construction and emitted line timing are not fully observed |
| `j7es.asm:19042..19120` (`PROC_MSG_IOLI_NEW_CODES`) and `j7es_hsp_f.asm:4..17` (`PROC_MSG_IOLI_HSP`); foreground consumer `j7es.asm:12201..12215`; source-expanded ISR at `0xCAC7` | Selector `0x72` calls helper; when `R3=1`, helper sets `IDATA[0x91].7` (`MOD07_VAR20`) preserving other bits. On completed foreground pass, `IDATA[0x2F].1` gates transfer of that request to `IDATA[0x26].7` (`MOD07_VAR16`), which selects the alternate UART branch | `SPEC-diagnostics-009` | Reset-started `DIAG-HSP-01..03` naturally exercise the setter/selector response for one candidate byte sequence; its checkpoint has `IDATA[0x2F].1=0`. Consumer set/negative branches are local debugger-seeded BIN checks. Public service identity, natural consumer handoff, physical UART timing and board applicability are not established |
| `j7es_funcs.asm:50..55`, calls at `j7es.asm:4851` and `5796` | `FLAGS_INIT` copies `CODE[0x5F30]` into `IDATA[0xB5]`; startup completes the copy before enabling EX6 and foreground repeats the same one-byte copy | `SPEC-diagnostics-007` | Startup read-before-init is excluded for this route; foreground EX6 interleaving sees one complete byte, and both old/new values come from the same code address. Runtime BIN/profile pairing and wall-time scale remain open |
| `j7es_hsp_m.asm:1..89`, expansion in EX6 at `j7es.asm:777` | The macro gates on event-index modulo 3, updates a sample baseline and 16-bit delta accumulator, then compares the accumulator high byte with `IDATA[0xB5]` when `IDATA[0x26].7` is set; at/above threshold it publishes interval count and accumulator bytes into a nine-byte TX candidate | `SPEC-diagnostics-007` | Byte-level source order is defined; natural activation, threshold units, call spacing, remaining packet fields/checksum and physical timing are not established |

### `IEN3` source/manual reconciliation

The pinned source closure has five textual `IEN3` operations: one zero
initialization, one `ORL #0x08`, and three `ANL #0xF7` clears. In the C509-L
manual, §6.3.6.2 gives reset pattern `XXXX00XX` and positions `ECT1` at bit 3
and `ECC1` at bit 2; the §7.1 interrupt-structure figure independently labels
the CT1 overflow gate `IEN3.3`. Thus the RX write sets the documented `ECT1`
gate and the completion/recovery writes clear it. The source/manual mapping is
consistent. The seeded reference-BIN snapshot `IEN3=0x08` agrees with ECT1 set.
The earlier seeded endpoint probe saw no net `RAM_78` change after 1,045,000
Keil T-steps, but reset-started vectors `DIAG-INTERBYTE-02..04` now observe
entry to BIN vector `0x00DB`, the subsequent `RAM_78` increment, and additional
counter-state changes during reset-started UART stimuli. The breakpoint run
shows `RAM_78=0` before the vector body and `1` at the next vector stop; a
separate unpaused full-frame run preserves the natural VTREG route. These are
Keil-model observations, not physical timing. The C509-L manual §3.5 lists mapped SFRs (`CC10..CC17`,
`CT1REL`, `CC1EN`, `CAFR`) but no live CT1-counter SFR; §6.3.2.1 identifies
`CT1RELL/CT1RELH` as reload only. Thus a mapped-SFR readback of the current CT1
count is unavailable, and the previous proposed measurement method was
incorrect. Natural CT1 admission, vector entry and a subsequent counter
increment are observed. One detailed reset-started command stream reaches
`0x28`, then observes `REN0` disabled, `IEN3.3` cleared, `RAM_2F.3` set and the
counter reset. An alternate EVAL/checkpoint partition instead reports `0x2C`
with RX still enabled at a comparable cumulative Keil `T` count, and later
accepts another byte. The difference is not isolated; do not interpret those
steps as elapsed hardware time or treat the transition as script-independent.
When the detailed edge stream is replayed and a second byte is injected after
its observed timeout, the byte remains pending and the receive count/buffer do
not advance through the sampled 6,000-step window. This bounds only that local
simulator route, not a general re-arm contract, physical cadence, target
timeout, or admission in the specific `SEND_RPL` instruction window. This is a
timing/integration evidence gap, not an IEN3 bit-map conflict. The exact
command streams, snapshots and hashes are recorded in `vectors.json` as
`DIAG-INTERBYTE-05..09`.

The exact code-address map and full byte/field formulas remain in
`docs/diagnostic-protocol-spec.md` and the corresponding clauses in
`SPEC.md`; do not infer numeric instruction addresses from source line numbers.

### Reference-image address qualification for RX probes

For the hash-pinned reference HEX used by `DIAG-RX-00..02`
(`E4BB92E8B7D09486CEFEAA3F4BCE2DF4970BAE14DBFBFA687F5561997DC8E920`),
source-derived function addresses are not accepted as BIN breakpoints until
their opcode/branch context is independently matched. The scheduler candidate
is directly supported: code offset `0x212D` contains `30 48 FD`, decoding as
`JNB bit 0x48,rel -3`; bit address `0x48` aliases `IDATA[0x29].0`, so this BIN
loops there while the release latch is clear. Other offsets used by the RX
probe have not been validated as the named functions:

| Candidate address | Bytes in reference HEX | Qualification |
|---:|---|---|
| `0x212D` | `30 48 FD` | Confirmed latch-test self-loop for this image. |
| `0x2CDE` | `04 F0 89` | Does not match the source listing's `JNB` loop at that same offset. |
| `0x58F5` | `00 00 00 00 00 00` | Not a verified foreground-handler entry in this image. |
| `0xD519` | `08 43 7C 04 53 F6` | Function identity not verified. |
| `0xCC84` | `78 AA E6 FC 64 21` | CFG entry `MOD00_FNCC84`; reset-started `DIAG-FLOW-02` observes this entry and an internal checkpoint at `0xCD0F`. The source listing's `FMT_RPL` label is an address candidate, not proof that this binary was built from that source expansion. |

Consequently, a no-hit at `0x212D` is a bounded observation about the verified
latch gate, and no-hits at `0x58F5/0xD519` do not prove that foreground/parser
paths were skipped. The separate reset-started `DIAG-FLOW-02` does hit
`MOD00_FNCC84`; this does not change what the earlier latch-probe no-hit means.
The endpoint `PC` and latch
snapshots also do not exclude intermediate execution or clear-and-republish.

## Four protocols that must remain separate

| Profile | Phase-1 evidence | Phase-1 status | Required closure evidence |
|---|---|---|---|
| Standard January 7.2 diagnostic | Product target is approved; current source review does not define a complete public request/response profile | `OPEN` | exact reset-started init/request/positive/negative/reconnect trace, electrical interface, time gaps, checksum and timing |
| J7ESA v0.4.9 internal UART message path | source parser/dispatcher/builders and 31 BIN vectors; `DIAG-FLOW-02` observes the `0x81` and `0x11` reset route, `DIAG-HSP-01/02/03` one selector-candidate/response path, and three new seeded vectors the local RAM-write helper only | `PARTIAL` | close/reconnect path, negative controls, full ISR snapshots and timer semantics; establish profile identity only from independent documentation, not from the candidate bytes |
| OpenOLT, SMS OLT v1 / K-Line | External OpenOLT client source (`OltProtocol.cs`, `JRequest.cs`, request classes and `RamTableManager`) defines a concrete session sequence, RAM reads/writes and single-table capture workflow. It contains no separate identity/capability packet. | `PARTIAL` | response vectors from target J7ES/J7ESA, exact identity data semantics, positive/negative response bodies, device-side timeout/reconnect behavior, capture-ID map and OpenJ7 table publication |
| SMS_v3 | Separate candidate profile; it is not interchangeable with the OpenOLT SMS OLT v1 client or the J7ESA internal UART parser. | `OPEN` | independent SMS_v3 wire specification and paired target traces |
| OpenJ7 native RAM protocol | multi-map live editing is a product requirement; package 12 defines the memory/publication contract | `PARTIAL` | separate byte-level command specification and target-state tests; do not reuse the one-window legacy capture as multi-map identity |

The source/document pair
`84 10 F1 30 0F 06 01 CB` → `84 F1 10 70 0F 06 01 0B` matches for the
documented OpenOLT RAM-mode example when the internal gate and ordinary field
layout are already active. It is a conditional source-to-document crosswalk,
not a passing natural UART vector. The source's parser acceptance and response
builder do not establish physical K-Line timing, public protocol identity,
all OpenOLT commands, or SMS_v3 field scales.

### OpenOLT SMS OLT v1 client workflow and table writes

The external OpenOLT source tree under `tools/ecusystems` was checked directly.
`OltProtocol.cs` opens 10400 baud, 8N1 with 100 ms read/write timeouts, sends
`81 10 F1 81 03`, selects one of three diagnostic-session requests, sends
TesterPresent `82 10 F1 3E 01 C2`, and probes J7ES diagnostic data with
`82 10 F1 21 0D B1` before falling back to `82 10 F1 21 0F B3`. Its online
test sends RAM-mode, long/short diagnostic probes (`...21 0F B3` and
`...21 0E B2`) and reads `F300/8`. Identity is read later from `F3F8/8`,
`F6F8/8` and `00C0/16`; there is no separate identity or capability packet.
Capability is inferred from which probes succeed.

`JRequest.TestReply()` checks the positive response envelope (header bit,
length, first result byte not `0x7F`, and additive checksum when enabled),
while `TestRequestEcho()` requires the reply stream to contain the request.
These are client-side checks, not captured target ECU response vectors. The
client's 100 ms serial timeout is known; an ECU-side timeout or automatic
reconnect policy is not implemented in this client path.

The client table editor has two distinct writes: stage bytes, then apply the
selected capture. It first stops the previous capture with
`83 10 F1 30 71 00 checksum`, writes raw table bytes to the staging window
`0xFE00` using `WriteRamRequest` frames
`80 10 F1 (N+5) 3D 00 addrHi addrLo N data[N] checksum`, in chunks up to
`0x60` bytes, then sends `83 10 F1 30 71 captureId checksum`. The long-frame
length is `N+5` payload bytes after its four-byte header; the final checksum
is the low byte of the sum of all preceding frame bytes. The capture ID comes
from external map metadata (`ExInfo.CaptureRamId`). The OpenOLT `tables.map`
from client repository commit `c5712e9f4f85ffe68677658afb56c80738826c5c`
supplies 16 IDs for matching J7ESA tables. They are recorded in
`docs/spec/_generated/openolt_capture_ram_ids.json`; `tools/gen_j7.py` writes
the IDs into ExInfo byte 0 for matching CTM 3.1 records. The generated
`build-iter29-flash/openj7_iter29_metadata.j7` was byte-checked at all 16
reported offsets. Cell edits write to `0xFE00 + index`. For addresses below
`0xF400`, the client XOR-transforms data using its ECU-serial-derived buffer.
This is volatile staging/application, not a Flash-save operation.

The OpenOLT editor enables this feature only when its firmware parser finds
the `j7es` signature, accepts the version, and the image byte at offset
`0x0007` equals `1` (`J7esFlags.IsRamCaptureSupport`). In the audited OpenJ7
Intel HEX image, address `0x0007` is `0xFF`, and the `6A 37 65 73` byte
sequence is absent from the entire 64-KiB image. Therefore the current image
does not advertise table capture to this client. Do not set the feature marker
until the device
has a working capture-ID map and runtime publication path.

OpenJ7 still has no production `captureId → runtime map` registry and its C
calibration readers use ROM tables unless explicitly routed through the
separate OpenJ7-native calibration-bank API. Therefore the metadata crosswalk
does not by itself enable online editing. The `src/olt.c` parser now handles
long-frame `0x80` length and `0x3D` service offsets, permits 96-byte chunks,
guards writes to `0xFE00..0xFEFF`, returns RAM-read status `0x63`, and gates
read/write through the common session state. No firmware capability marker is
advertised because transactional runtime map publication is not implemented.
The exact positive/negative target response vectors for long write,
capture start/stop and session transitions are unavailable; the implementation
is based on client source and has not been verified by a TX/RX trace. A raw
write to `0xFE00` alone is not a table edit, and this remains separate from
persistent Flash storage.

## Measurement inventory and non-claims

`docs/spec/diagnostics/vectors.json` contains 31 reference-image emulator
vectors. They cover specific receive lengths, selected UART state transitions,
seeded TX bytes, reset-started S0IN-pending and paced-buffer cases, the
conditional branch, and three debugger-seeded direct-entry checks of the local
RAM-write helper; they do not constitute complete protocol sessions.
Source-derived expected records are not counted as BIN vectors. `DIAG-FLOW-02`
records one natural reset-started command sequence and observed output bytes;
the second output sequence remains uninterpreted and external wire timing is
absent. It does not prove a complete public request/response profile.

Do not infer from the current evidence that:

- J7ESA's parser is the standard January 7.2 diagnostic protocol;
- an internal selector or code-table entry is an externally specified opcode;
- a VTREG byte arrival proves a real K-Line adapter, baud or line timing;
- an OpenOLT command works on all January 7.2/J7ESA software variants;
- one-page RAM capture is an atomic multi-map RAM calibration service; or
- the special `EE` branch is physical high-speed UART without its producer,
  clock configuration and pin-level trace.
