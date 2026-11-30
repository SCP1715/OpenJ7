# OpenOLT interoperability reference

## Scope and provenance

The editor and protocol roadmap use the public `cmgt/ecusystems` repository as
a technical reference for CTP map records and the OpenOLT client behavior. The
local full clone is
`local ecusystems source tree`,
branch `master`, commit
`389f0364c40521904e787035dd56fe792402b14f` (2018-10-17). The repository root
README is a template, but the repository does include `OltProtocol.doc` and
`OltProtocol.zip` (the ZIP contains a byte-identical copy of that document).
`14230-3n.zip` contains a separate KWP2000 base specification for an older
January/Motronic implementation; it is useful background, not a substitute
for the OpenOLT engineering-protocol description. `KWPTest/protocol.txt`
contains only a BOM, and `OpenOLT/TODO.txt` is an old UI request.

`OltProtocol.doc` is the primary written reference for the engineering
protocol. It describes message framing, online/RAM-mode selection, diagnostic
records, direct actuator control, and arbitrary memory reads/writes. It is
implementation-specific documentation, not proof that every OpenOLT ECU or
firmware revision implements every described service identically. The client
source remains valuable for resolving how the desktop tool uses the documented
services. Where document and client behavior differ, preserve the discrepancy
as an explicit compatibility question rather than silently choosing one
interpretation.

The inspected snapshot has no repository-level `LICENSE` or `COPYING` file.
The nested license under `Crad.Windows.Forms.Actions` applies to that separate
dependency only. Unless separate permission or repository-wide licensing is
established, implement compatibility independently and retain this repository
as an attributed technical reference. Do not copy code into OpenJ7.

## Written engineering-protocol reference

The following are documented in `OltProtocol.doc`; they are not inferred only
from the host implementation:

| Area | Documented behavior | Qualification |
| --- | --- | --- |
| Message framing | Three-byte and four-byte headers are described; the document gives maximum data lengths of 63 and 255 bytes and a one-byte checksum field. | The document itself does not give the checksum formula. J7ESA source and the documented request examples confirm the additive 8-bit frame check below; maximum-length acceptance still needs boundary evidence. |
| Online/RAM-mode request | Request `84 10 F1 30 0F 06 01 CB`; positive response `84 F1 10 70 0F 06 01 0B`. | The document names this `switch to RAM`; it does not specify the complete ECU mode lifecycle or failure recovery. |
| Extended diagnostics | Local identifiers `0x0F` and `0x0E` select long and short records; the document lists fields, byte positions, and several scale formulas. | The document has a separate SMS_v3 record layout. Select by verified ECU/firmware profile; do not assume the variants are interchangeable. |
| Memory read | Service `0x23` reads an XRAM range; the example uses 96 bytes. Reads below `0xF300` are transformed, while `0xF300..0xFFFF` is described as open data. | The text describes an ECU-serial-derived 8-byte key and repeating XOR. The exact address boundary and key acquisition must be checked against the selected client/ECU revision. This payload transform is separate from the frame checksum. |
| Memory write | Service `0x3D` writes XRAM with address, count, payload, and a final one-byte frame check. The document states a maximum write chunk of 111 bytes and describes the payload transform as analogous to reads. | The desktop client chunks writes at 96 bytes and XOR-transforms writes below `0xF400`; the document's read boundary is `0xF300` and its write-transform wording is less precise. These differences remain profile-specific; keep the conservative client limit and exact address behavior qualified. The document's `[CRC]` placeholder does not define a polynomial CRC. |
| Calibration capture | The written protocol document does not define the table-capture identifier or a multi-table transaction. | The single-table capture workflow and `0xFE00` window below come from client/plugin code, not from this protocol document. |

## Host-client behavior observed in the snapshot

### Frame checksum versus memory-payload transform

For J7ESA engineering-protocol frames, the confirmed one-byte frame check is
the low byte of the sum of every frame byte before the check byte:

```text
CS = (sum(frame[0 .. n-1])) mod 256
```

`CHK_MSG` (`j7es.asm:15938-15994`) sums the received bytes preceding the final
byte and accepts when that final byte equals the sum. `CALC_TRT_BUF_CS`
(`j7es.asm:17218-17233`) adds the `RAM_51` response bytes from the buffer at
`XDATA[0xF600...]`, writes the low-byte sum after them, and increments the
response length. The `OltProtocol.doc` examples `82 10 F1 21 0F B3` and
`82 10 F1 21 0E B2` match this rule. No XOR is applied to frame bytes, and the
frame checksum has no temperature input.

The separate memory-data transform in `OltProtocol.doc` is repeating-key XOR,
`out[i] = in[i] XOR key_hash[i mod 8]`; it affects payload bytes only. It is
not a checksum or CRC. The document derives `key_hash` from the first eight
data bytes returned by its memory-read example. No temperature term appears in
either algorithm.

| Area | Client-side behavior visible in source | Evidence limit |
| --- | --- | --- |
| Link startup | Opens serial at 10,400 bit/s, starts communication and a diagnostic session, sends tester-present, and may switch to 38,400 or 57,600 bit/s after session startup. | These are client settings and request bytes, not a measured J7ESA pin waveform or universal adapter requirement. |
| Online/RAM path | Sends a RAM-mode selection request, probes long and short diagnostic requests, then reads RAM at `0xF300` to distinguish its online case. | The read sequence shows client capability checks; it does not prove the ECU's complete loader or calibration semantics. |
| RAM read | Uses service `0x23` with a 16-bit address and byte count. | Exact length/CRC acceptance and range limits still require paired request/response traces. |
| RAM write | Uses service `0x3D` with address, count, payload, and additive 8-bit checksum. Payload is chunked at `0x60` bytes. Writes below `0xF400` are transformed using an ECU-serial-derived buffer; the `0xFE00` calibration window is above this boundary and is sent without that transform. | Preserve this as a client-side compatibility observation; verify exact framing, echo, negative replies, and address effects against a controlled reference. |
| Table capture | A capture-stop request is sent with identifier zero; capture-start uses the record's nonzero capture identifier. The plugin uploads one table's raw bytes to the XDATA window beginning at `0xFE00`, then starts that capture identifier. | The UI/plugin manages one selected table and one `0xFE00` window at a time. This does not establish the ECU's full internal copy/read routing or a multi-table protocol. |
| Live cell update | A changed cell is written at `0xFE00 + cellIndex`; restore re-uploads the saved raw table and restarts capture. | Client code demonstrates its intended interaction, not atomicity or lookup visibility on the ECU. |
| Map extension data | The OLT-specific CTM map header uses version `1.0`. 2D/3D records serialize four opaque bytes where the regular CTP form serializes eight; OLT forms omit the trailing CTP checksum field. Extended conversion metadata carries a capture identifier, a runtime-index type, a palette flag, and five opaque bytes. | Field boundaries are source-derived from this parser/writer; opaque-field meanings and interoperability with CTPro remain to be tested. |

The inspected RAM-table UI converts and writes only storage codes `0` and `1`
as unsigned and signed bytes. It rejects other codes instead of demonstrating
their raw cell width or byte order. In particular, it does not establish the
meaning of code `6`; preserve that metadata byte and treat its cell layout as
unknown until a separate fixture or controlled ECU observation resolves it.

The client recognizes runtime-index categories for RPM/throttle, RPM/fill,
RPM-indexed 32-point tables, temperature, and RPM/pressure variants. These
categories are metadata consumed by the OpenOLT UI. They are not calibration
axis definitions by themselves and do not prove the ECU's sensor scaling.

## OpenJ7 product requirement

Keep three layers separate:

1. **CTP `.j7` interchange:** import and generate supported records through the
   editor's neutral calibration model. Treat ordinary CTP 3.21 and the
   OLT-specific CTM 1.0 metadata variant as explicitly versioned profiles.
   Preserve opaque fields on round trip; reject or report records whose layout
   or firmware binding is not understood. A2L remains OpenJ7's native
   calibration description.
2. **OpenOLT-compatible online client profile:** provide an independently
   authored K-Line transport/protocol option for users of OpenOLT-compatible
   ECUs and adapters. Keep session negotiation, baud changes, RAM reads/writes,
   capture identifiers, checksums, timeouts, and negative replies profile-
   specific. Enable operations only after an ECU identity/capability check.
3. **OpenJ7 native live-calibration protocol:** implement the approved
   two-bank, validation-before-publish contract and the full maximum-set
   requirement. The OpenOLT plugin's single active `0xFE00` table must not
   reduce OpenJ7's requirement to one live map; use a distinct OpenJ7 profile
   or a verified backward-compatible extension where multiple maps are
   needed.

OpenOLT client source alone does not establish server-side RAM-copy behavior,
the protocol's formal specification, a J7ESA/OpenJ7 diagnostic equivalence,
or safe live calibration edits. Before claiming compatibility, validate
byte-exact request/response fixtures, checksum and length boundaries, readback,
capture start/stop, cell updates, timeout/reconnect/reset behavior, and flash
immutability in the qualified C509 emulator. Physical adapter/ECU validation
remains a later gate. Executable-code RAM loading, calibration data capture,
live calibration editing, and flash programming are separate operations.

## Relevant repository areas

- `ECUAdapter/Protocols/OltProtocol.cs` and its request classes: host-side
  transport/session/read/write/capture requests.
- `OpenOltTypes/`: host interfaces and extended map metadata fields.
- `OpenOLT/Firmware/` and `OpenOLT/`: host firmware/map handling.
- `OpenOltPlugins/RamTableManager/`: single-selected-table capture and live
  cell update workflow.
- `CtpMaps/`, `CtpMapEditor/`, and `CtpToOlt/`: CTM map parsing/editing and
  conversion references; see [`j7-format-notes.md`](j7-format-notes.md).
