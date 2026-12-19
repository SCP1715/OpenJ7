# Январь 7.2 board evidence: serial/K-Line path

## Owner-confirmed family profile rule — 2026-11-03

The project owner states that board silk-screen/revision does not select
firmware behavior and that the Январь 7.2 boards are compatible except for
explicit feature variants: ECU 11183 selects a separate algorithm profile;
ECU 21074 lacks the knock channel and phase sensor; 8-valve ECU 21114 has two
ignition keys. These are build-profile requirements, not findings derived from
the R11/124 netlist. No board photo or silk-screen request is needed to define
them. OpenJ7 flag names and compile constraints are specified in
[`docs/spec/board-profile-requirements.md`](spec/board-profile-requirements.md).

This owner decision removes board-revision identification as a specification
blocker. It does not convert source-derived signal routes or physical
electrical behavior into measured facts; the hash-pinned schematic evidence
below remains explicitly scoped to R11/124.

## ECU 11183 / CTP “ЭБУ Калина” flag crosswalk — 2026-11-03

The user confirms that the CTP option `ЭБУ Калина (реле вентилятора и БН)`
selects ECU 11183; the supplied screenshot shows it checked. In
`CTP-3.21 FULL/j7esa_v0.4.9.j7`, the `Флаги комплектации` entry stores this
label as bit 2 of the configuration byte at `0x5F00` (flag record at file
offset `0x603`). Thus OpenJ7's `OPENJ7_CFG_ECU_11183` maps to
`CODE[0x5F00].2=1`. The map SHA-256 is
`88E8F2EBCCF6F3A3A7DAC9C69E1D1B8E0192DE4B10D4F59CB1E77B4F71F27383`.

The pinned ASM has three effects of bit 2, none of which selects the starter:

- Reset initialization `j7es.asm:6507-6525` reads `CODE[0x5F00].2` and writes
  `F9A7=0x5F` in both branches, while `F9A8` is `0x6F` when set and `0x4F`
  when clear (listing PC `0x1915..0x1934`). Only bit 5 of the second byte
  differs.
- Output publisher `j7es_out_pin.asm:157-167` (`code_EA42`; listing around
  `0x4758..0x4768`) conditionally copies `F9A7.3` into `F9A8.5`. The bytes are
  shifted MSB-first by `code_EA81` (`j7es.asm:29595-29605`). For a TLE6240GP,
  whose first/second data bytes control channels 1–8/9–16, this is a logical
  channel-state copy OUT5 → OUT11, not a move: the source bit in OUT5 remains
  set. The channel grouping is described in the
  [Infineon TLE6240GP datasheet](https://www.infineon.com/assets/row/public/documents/non-assigned/49/infineon-tle6240gp-datasheet-en.pdf).
- Pump-relay diagnostic code `code_B21A` / `code_B240` (`j7es.asm:18643-18694`,
  BIN `0xB3BF` and `0xB3F8`) chooses `F9CB[3:2]` when the bit is set, otherwise
  it uses `R4[7:6]`; this is a diagnostic-source selection, not a proven
  physical input-pin reroute.

The current source's starter paths instead clear `F9A7.6` in `code_2FE9`
(`j7es.asm:8304-8310`, BIN `0x24A8`) and set it in `code_3781`
(`j7es.asm:9636-9641`, BIN `0x25DC`). Neither path tests `CODE[0x5F00].2`.
Therefore the «ЭБУ Калина» bit is not evidence for selecting a starter output
channel. The C selector previously added on that assumption has been removed.

On the R11/124 netlist, OUT5 connects to XP1.31 and OUT11 to XP1.27; that is
only the R11/124 board crosswalk, not proof of the 11183 board's internal
channel wiring. Thus the ASM establishes a channel-state copy, while exact
connector destinations for that profile still require its matching board
schematic/netlist. Do not reinterpret the copy as a universal physical-pin
assignment.

## Source and scope

The local reference archive contains a P-CAD design and exported netlist for
`J72_ES_R11_124`. The netlist header identifies P-CAD 2001 Schematic and a
timestamp of 2009-06-17. The source archive is at
`../../../tools/j7es-reference/info/Схема Я7/Схема Я7.zip` relative to the
OpenJ7 root and is kept outside the firmware tree. For this analysis it was
extracted to the temporary build directory
`build-verification-current/janvar7-schematic-inspect`.

Hashes of the inspected extracted files:

- `J72_ES_R11_124.sch`: `D0A982D7C35CE924AD3A85B7396BB7CDE7A18EE03499425D2B4DAA7A85A3BB89`
- `J72_ES_R11_124.net`: `4FFF19842191201AFB0ADE80E9474DF4EAB9119B7EE46C946BCADABCB6D6DAF5`

This is evidence for the depicted board design only. It does not prove that a
particular ECU has this revision, that the connector numbering matches a
vehicle harness, or that every Январь 7.2 variant uses the same circuit.

The same archived R11/124 netlist identifies `BQ1` as symbol/reference
`SMU5_CRYSTAL_1` with pattern `SMQ_CRYSTAL`, but its component record has no
nominal-frequency value. Separately, the project owner confirms that a nominal
16 MHz crystal is fitted on all Январь 7.2 units; the family baseline therefore
uses `fOSC=16 MHz`. This owner-confirmed family fact is not derived from the
netlist and does not establish a particular ECU's oscillator tolerance, actual
frequency, or clock-to-image pairing. Keep timing calculations at 16 MHz
identified as nominal calculations, not measurements of a board.

A targeted inspection of all seven supplied `.sch` revisions
(`J72_ES_R11.sch`, `J72_ES_R11_114.sch`, `J72_ES_R11_124.sch`,
`J72_ES_R11_22.sch`, `J72_ES_R11_67-12.sch`, `J72_ES_R11_82.sch`, and
`J72_ES_R11_ICT.sch`) finds the same `BQ1` crystal component record and no
nominal-frequency value in that record. The wider schematic set does not
independently encode the nominal value. The family-wide nominal is owner-
confirmed as 16 MHz; matching a specific board to the reference BIN and
measuring actual oscillator deviation remain separate questions.

An inventory of the complete supplied `Схема Я7.zip` found three PCB files,
seven schematic revisions, one backup schematic, and only the R11/124 exported
netlist. The archive contains no bill of materials or oscillator frequency
annotation; the other schematic revisions have no accompanying exported
netlist in this archive. This exhausts the locally supplied board package, not
all possible Январь 7.2 board revisions or a physical ECU.

## R11/124 one-wire ROM-ID pin check

The exported netlist's C509-L component pin table identifies `DD1` pin 77 as
`P9.3`, but no net membership entry names `(node "DD1" "77")`, and the export
contains no `P93` net. In this R11/124 design export, the firmware's source-side
one-wire pin therefore has no demonstrated external route. This is negative
connectivity evidence for this drawing only: it does not prove that all
Январь 7.2 variants leave the pin open, nor does it identify whether the
reference BIN actually enables the one-wire configuration. The remaining six
schematic revisions have no exported netlists in the supplied archive, so
their P9.3 routes cannot be inferred from R11/124.

The result is reproducible against the inspected netlist SHA-256
`4FFF19842191201AFB0ADE80E9474DF4EAB9119B7EE46C946BCADABCB6D6DAF5`.
Consequently, a successful ROM-ID emulator waveform would validate only the
software branch; it would not establish fitted-device compatibility or a
usable physical one-wire path on the depicted board. `SPEC-reset-008` and
`OQ-RESET-001` retain that distinction.

## R11/124 ADC-input and adjacent P7 route crosswalk

The C509-L ADC input-selection table maps AN0–AN7 to P7.0, P7.1, P7.2,
P7.3, P7.2, P7.3, P7.4, and P7.5 respectively; AN8–AN14 map to P8.0–P8.6.
The exported R11/124 netlist gives these board-specific connections:

| ADC input | C509 pad / DD1 pin | R11/124 netlist path |
| --- | --- | --- |
| AN0 | P7.0 / 87 | P70 has C82 to GND and R1 (22 kΩ) to NET00000; NET00000 connects through R2 (24.9 kΩ) to KL15/XP1.13 and through R3 (6.81 kΩ) to GND. Divider ratio at NET00000 is approximately 0.2148. |
| AN1 | P7.1 / 86 | R4 (22 kΩ) connects P71 to XP1.16; C83 is on the MCU-side net. |
| AN2 / AN4 | P7.2 / 85 | R6 (22 kΩ) connects P72 to XP1.18; C84 is on the MCU-side net. |
| AN3 / AN5 | P7.3 / 84 | R9 (22 kΩ) connects P73 to XP1.37; C85 is on the MCU-side net. |
| AN6 | P7.4 / 83 | R11 (22 kΩ) connects P74 to XP1.39; C86 is on the MCU-side net. |
| AN7 | P7.5 / 82 | P75 connects only to R4=C90 (22 kΩ) and that resistor's other pin is GND; no XP1 connector node appears. |
| AN8 | P8.0 / 57 | R13 (22 kΩ) connects P80 to XP1.40; C87 is on the MCU-side net. |
| AN9 | P8.1 / 58 | P81 connects through R4=C88 (22 kΩ) to GND; no XP1 connector node appears. |
| AN10 | P8.2 / 59 | P82 net contains only the MCU pin. |
| AN11 | P8.3 / 60 | P83 net contains only the MCU pin. |
| AN12 | P8.4 / 51 | P84 connects through R4=C94 (22 kΩ) to GND; no XP1 connector node appears. |
| AN13 | P8.5 / 52 | No net node or external route is listed for this pin. |
| AN14 | P8.6 / 53 | P86 net contains only the MCU pin. |

For AN0, the netlist also connects C509-L `VAREF` (DD1 pin 78) to `R39`
(10 kΩ) and `C105` (0.1 µF); the other side of `R39` is on `VS`, which also
connects to DA4 pin 3. The DA4 component record identifies a TLE4264G, a fixed
5 V regulator. This is evidence for a filtered, nominal-5 V reference path in
the drawing, not a measurement of the voltage at `VAREF`. See the
[TLE4264G datasheet](https://www.infineon.com/assets/row/public/documents/10/49/infineon-tle4264g-datasheet-en.pdf).

Combining the nominal divider ratio `6.81/(24.9+6.81) = 0.21475875` with an
ideal `VAREF=5.0 V`, `VAGND=0 V` model gives `raw ≈ floor(256 × 0.21475875 ×
VBAT / 5.0)` for the firmware's `ADDATH` byte. Under those assumptions only,
the reference-BIN validity transition at raw `0x3D` corresponds to about
5.55 V battery voltage, and the excluded raw code `0xAE` begins at about
15.82 V; raw `0xAD` spans approximately 15.73–15.82 V. The ADC is 10-bit and
the firmware reads its high byte; the manual gives the allowed reference/input
ranges and converter error, so these ideal calculations do not include ADC
error, resistor tolerance, reference loading, filtering, wiring drop, or board
revision/BIN mismatch. They are a plausibility cross-check, not a confirmed
calibration scale or vehicle measurement.

The table is electrical connectivity for the depicted R11/124 design, not a
signal-name or ECU-software assignment. The C509 ADC input mapping comes from
the [C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf),
ADC input-selection table. AN7 is pulled toward ground in this schematic rather
than routed to an external sensor connector. Adjacent P7.6 is not an ADC input
in the manual table; it has a separate R26/C93 route to XP1.75. P7.7 has no
other net node in this export. No XP1 pin is assigned a sensor name here, and
none of these connections proves that a particular ECU matches R11/124 or that
the physical pin voltage was measured. The mapping does not establish coolant,
oxygen, or vehicle-speed equivalence with any M86A CHM topic. The inspected
netlist SHA-256 is
`4FFF19842191201AFB0ADE80E9474DF4EAB9119B7EE46C946BCADABCB6D6DAF5`.

## R11/124 data-memory population and C509-L XRAM

The exported component inventory lists DD1 `SAF C509-LM`, DD2 `74HC573`, DD3
`AM29F200BB-90EI`, DD4 `24LC04`, and logic devices DD5..DD7. There is no
separate SRAM component in the R11/124 export. This is limited to the supplied
R11/124 drawing: the other six archived schematic revisions have no exported
netlist, so their memory population is not established. The inspected netlist
hash is recorded above.

For DD4, the R11/124 netlist connects C509 `P5.6` to EEPROM pin 6 (`SCL`) and
`P5.7` to pin 5 (`SDA`); resistor `R41` is 4.7 kOhm from the SDA net to `+5V`.
The C509-L manual describes P5 as quasi-bidirectional: writing a one releases a
pin to its internal pull-up/input state, while writing zero drives it low.
This is suitable for bit-banged I2C SDA semantics, but the actual SDA/SCL edges
and their timing have not been measured on a powered board. The 24LC04 protocol
uses byte/page writes and ACK polling; it is not the parallel JEDEC protocol of
DD3. Sources: [C509-L manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf),
[24LC04B data sheet](https://ww1.microchip.com/downloads/en/DeviceDoc/21708H.pdf).

The pinned J7ESA listing does not contain an EEPROM transaction on these nets:
reset writes `P5=0xBF` at `0x190A`, later writes `P5=0x20` at `0x19C0`, and the
read at `0x4642` snapshots the whole port into XDATA. There is no P5.6 clock
sequence or P5.7 ACK sampling in the listing. The source-derived DTC contract
also describes only volatile XDATA state. Consequently, no original 512-byte
EEPROM allocation, DTC record format, adaptation format, or EEPROM CRC can be
reconstructed from this J7ESA ASM. Do not write an OpenJ7 layout over the
device until an explicit layout is approved or a matching firmware format is
provided.

[The C509-L User's Manual, §§3.4 and 4.4](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf) defines 3 KiB of on-chip XRAM at `0xF400..0xFFFF`,
overlapping the upper external-XDATA addresses. `SYSCON.XMAP0=0` enables this
internal window; when disabled, `MOVX` in that range uses the external data
bus. Pinned J7ESA startup writes `SYSCON=0`, and the reset-started copy vector
observes that value before normal initialization. The manual says reset does
not alter XRAM contents while power remains applied; after power-up contents
are undefined. Therefore the MOD02 checksum, marker, and startup-flag objects
in the upper window are volatile warm-reset state, not data in the external
flash or the schematic's serial EEPROM.

The conditional copy window `0x0000..0xF3FF` is a different, external data-bus
region. Full Keil memory exports validate the simulator's transfer only; they
do not establish a discrete SRAM on R11/124. Do not count the simulator's
62,464-byte copy area as fitted ECU RAM or as available RAM-capture capacity.

## Serial transceiver connections in the netlist

The design identifies `DD1` as `SAF C509-LM` and `DA9` as `TLE6258`. The
component symbol names DA9 pins `RXK`, `ENN`, `VDD`, `TX`, `GND`, `K`, and
`VBAT`. The exported netlist gives these connections:

| Net | Connected pins | Evidence-supported interpretation |
| --- | --- | --- |
| `P30` | DD1 pin 90, DA9 pin 1 (`RXK`) | C509 P3.0/RxD path to transceiver receive input |
| `P31` | DD1 pin 91, DA9 pin 4 (`TX`) | C509 P3.1/TxD path to transceiver transmit input |
| `71` | DA9 pin 6 (`K`), XP1 pin 71 | K-line signal reaches schematic connector XP1 pin 71 |
| `GND` | DA9 pins 2 (`ENN`) and 5 (`GND`) | Enable pin is connected to the net named GND in this design |
| `+5` | DA9 pin 3 (`VDD`) | Transceiver logic supply |
| `+12` | DA9 pin 7 (`VBAT`) | Transceiver battery supply |

The same netlist also maps other MCU connections to driver IC pins. These are
useful hardware-abstraction evidence, but are kept as component-pin mappings
instead of assigning ECU functions that have not been matched to J7ESA runtime
behavior:

| C509 net | Driver pin(s) in this design |
| --- | --- |
| `P40` / `P41` / `P42` / `P43` | DA10 `TLE6240G` IN9 / IN10 / IN11 / IN12 |
| `P50` / `P51` / `P52` / `P91` | DA10 `TLE6240G` IN1 / IN2 / IN3 / IN4 |
| `P53` / `P54` / `P55` | DA10 `TLE6240G` SI / CLK / SO |
| `P61` / `P62` | DA8 `TLE4729G` PH1 / PH2 |
| `P65` | DA8 `TLE4729G` I10, I11, I20, I21 (tied on this net) |
| `P66` / `P67` | DA8 `TLE4729G` ER2 / ER1 |

Infineon identifies the TLE4729G as a two-phase stepper-motor driver with two
bipolar full bridges. Its datasheet defines `PH1`/`PH2` as phase-direction
inputs, four `IXX` inputs as phase-current controls, and `ER1`/`ER2` as error
outputs. The R11/124 netlist ties all four current-control inputs to `P6.5`,
so this drawing exposes one shared MCU control for those inputs; the datasheet
table permits only the all-low or all-high current-control combinations under
that wiring. This establishes a stepper-driver interface on the depicted board,
not that DA8 drives an idle-air valve or that J7ESA configures these pins in any
particular way. Source: [Infineon TLE4729G data sheet](https://www.infineon.com/dgdl/Infineon-TLE4729G-DS-v01_00-EN.pdf?fileId=5546d46259d9a4bf015a846b425e74d4).

The C509-L manual assigns `P6.1/P6.2` secondary functions `RXD1/TXD1` and
states that a secondary function operates when its port latch is set. Those
same schematic nets feed the DA8 phase inputs. UART1 use therefore requires
explicit pin/latch interaction analysis (especially for the TXD1 output) before
enabling it in firmware; the board netlist and manual alone do not establish
whether J7ESA enables that interface. Source: [C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf).

The C509 component pin table identifies pin 92 as `P3.2` (the C509-L's `INT0`
input per the [Infineon manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf)),
but pin 92 has no `(node "DD1" "92")` entry in the exported
`J72_ES_R11_124.net` netlist. Therefore this schematic revision does
not establish a board signal on INT0. The J7ESA image does have an INT0 vector
handler at `0x0003`, but that fact alone cannot identify the physical sensor
or justify assigning this input to the crank sensor. Keep the 36+1 host
decoder disconnected from physical pins until a matching board revision and
signal path are established.

The DA8 outputs Q22/Q21/Q12/Q11 connect to XP1 pins 64/65/66/67,
respectively. Selected DA10 outputs similarly run directly to connector nets:
OUT10→XP1.6, OUT9→XP1.7, OUT1→XP1.8, OUT2→XP1.10, OUT11→XP1.27,
OUT3→XP1.46, OUT12→XP1.47, OUT13→XP1.48, OUT14→XP1.49, OUT7→XP1.50,
OUT8→XP1.68, OUT6→XP1.69, OUT4→XP1.70, and OUT16→XP1.11 through a
jumper. The netlist proves only electrical connectivity; the firmware meaning,
active polarity, and safe output state still require code evidence and bench
verification.

## Check-engine lamp on XP1.31

The connector references identify XP1 pin 31 as the Check Engine / MIL output,
active low ([AutoSoftos pinout](https://autosoftos.com/stati/3264-raspinovka-pinov-jebu-janvar-72.html),
[alternate pinout table](https://1xmatch.com/avtotachki/raspinovka-yanvar-7-2/)).
The R11/124 netlist provides a board-specific route: net `31` contains XP1.31,
VD4 pin 2 and C31 pin 1; net `NET00025` contains DA10 pin 22 and VD4 pin 1.
The TLE6240GP pin table names DA10 pin 22 as OUT5. Thus this revision has a
dedicated electrical path XP1.31 ↔ VD4 ↔ DA10 OUT5; it does not share the
starter's OUT7 path. OUT5 is serial-controlled, not one of the parallel PWM
inputs. TLE6240GP data bit `n` controls channel `n+1`. The datasheet's example
data byte `0x91` turns on channels 1, 5 and 8, confirming bit 0 → channel 1,
bit 4 → channel 5, and bit 7 → channel 8. The pinned J7ESA ASM stores the
check-engine-lamp state in `F9A7.4` at `code_58EE`; this is the correct OUT5
bit and matches the R11/124 route to XP1.31. The earlier conclusion that the
ASM bit and schematic disagreed reversed the bit/channel mapping.

### Starter output mapping correction — 2026-12-19

The earlier mapping of `F9A7.6` to DA10 OUT2 was incorrect. J7ESA sets and
clears this bit in the starter paths (`code_3781`, `code_2FE9`, and the stop
path); the output publisher sends `F9A7` unchanged after command `0xF0`.
Under the TLE6240GP data-bit mapping, bit 6 drives OUT7. The R11/124 netlist
connects DA10 pin 32 (OUT7) to XP1.50, and the Январь 7.2 connector references
identify XP1.50 as the additional starter-relay output. Thus the source ASM,
OpenJ7's `0x40` mask, and the schematic agree; the apparent conflict came
from interpreting MSB-first serial transfer as channel numbering.

The same netlist maps OUT2 to XP1.10. That is a different output and is not
the starter route. The user confirms the supplied schematic variants use the
same starter connection. The netlist proves electrical routing for R11/124;
it does not replace checking the fitted ECU and harness if their behavior is
in question.

This assignment follows the exported R11/124 netlist, the user-supplied
schematic, and standard Январь 7.2 connector references. The pinout establishes
the expected circuit route, not the electrical health or waveform of a
particular fitted ECU.

## Conditional injector-channel crosswalk

The R11/124 board netlist routes C509 `P4.0..P4.3` through DA10 inputs
`IN9..IN12` to connector pins `XP1.7`, `XP1.6`, `XP1.27`, and `XP1.47`,
respectively. A separate Январь 7.2 connector-reference table assigns these
four connector pins to injectors 3, 2, 1, and 4, respectively; it identifies
pins 6/7/27/47 as injector outputs and describes them as active-low. Combining
the two references gives this **conditional hardware crosswalk**:

| C509 port | DA10 path | Connector pin | Connector-reference function |
| --- | --- | ---: | --- |
| `P4.0` | `IN9` → `OUT9` | `XP1.7` | Injector 3 control |
| `P4.1` | `IN10` → `OUT10` | `XP1.6` | Injector 2 control |
| `P4.2` | `IN11` → `OUT11` | `XP1.27` | Injector 1 control |
| `P4.3` | `IN12` → `OUT12` | `XP1.47` | Injector 4 control |

This crosswalk joins two evidence sources rather than proving the installed
board/vehicle variant: the schematic is revision R11/124, while the connector
table describes Январь 7.2 16-valve/21124 pin functions. It does not establish
that the user's ECU and harness match both references, which DA10 channels
J7ESA actually switches at runtime, pulse timing/width, or the electrical
polarity at the injector under load. Verify the fitted board and observe each
channel independently before using this mapping as a bench wiring contract.
Connector reference: [Январь 7.2 pinout table](https://1xmatch.com/avtotachki/raspinovka-yanvar-7-2/), entries for pins 1–7 and 27–47.

## Conditional ignition-channel crosswalk

The R11/124 netlist also traces C509 `P4.4..P4.7` through four sections of
`DD7` (`74AHC14PW`), series resistors `R91..R94`, and the input-side nodes of
switches `VT1..VT4`. The switched nodes terminate at `XP1.5`, `XP1.1`,
`XP1.2`, and `XP1.4`, respectively. The Январь 7.2 16-valve/21124 connector
reference assigns those four pins to ignition coils 1, 2, 3, and 4:

| C509 port | Schematic path | Connector pin | Connector-reference function |
| --- | --- | ---: | --- |
| `P4.4` | `DD7.1→2`, `R91`, `VT1` | `XP1.5` | Coil 1 |
| `P4.5` | `DD7.3→4`, `R92`, `VT2` | `XP1.1` | Coil 2 |
| `P4.6` | `DD7.5→6`, `R93`, `VT3` | `XP1.2` | Coil 3 |
| `P4.7` | `DD7.9→8`, `R94`, `VT4` | `XP1.4` | Coil 4 |

As with the injector crosswalk, this combines R11/124 netlist connectivity with
a separate controller-connector reference. It does not verify that a fitted
ECU and harness match the depicted revision or the 21124 assignment. Inverter
and switch presence also mean port-latch state cannot by itself be translated
to coil primary current or spark timing. Runtime channel selection, dwell,
discharge timing, polarity under load, and safe reset behavior remain unknown;
capture all four outputs before treating this as an ignition bench contract.
Connector reference: [Январь 7.2 pinout table](https://1xmatch.com/avtotachki/raspinovka-yanvar-7-2/), entries for pins 1–5.

The schematic names `DD3` as `AM29F200BB-90EI` and `DD2` as `74HC573`.
This establishes the part named by this drawing, not that the fitted part on a
user's ECU has the same suffix or manufacturer. The exported component pin
table and netlist give a coherent *candidate* address/data path when read using
the flash's `DQ15/A-1` byte-mode pin function: C509 `P0.0..P0.7` drive
`AD0..AD7`; the `74HC573` captures them on `ALE`, with `Q0..Q7` on `A00..A07`;
flash `DQ0..DQ7` share `AD0..AD7`; flash `DQ15/A-1` is on `A00`, flash `A0` is
on `A01`, and flash `A1..A7` continue through `A02..A08`. C509 `P2.0..P2.7`
drive `A08..A15`; those nets reach flash `A7..A14`, while C509 `P6.0` reaches
flash `A15`. Thus the netlist is consistent with 8-bit byte addressing where
`A-1` is the least significant address bit and `P6.0` supplies the next bank
bit. The C509 manual and the [Am29F200B data sheet](https://www.batronix.com/files/Datenblaetter/29__/AM29F200B-neu.pdf)
describe the external bus and flash mode pins respectively; the inference above
is from their pin functions plus this board netlist, not a verified memory
driver or runtime bank-selection trace.

The exported netlist does resolve two previously misread pins: both DD3 pin 47
(`BYTE#`) and pin 48 (`A16`) occur on the `GND` net (netlist lines 6227–6389).
The AM29F200B pinout identifies these as the byte/word select and highest
address input. If this netlist matches the fitted board, `BYTE#` low selects
byte mode and `A16` is held low, leaving 128 KiB addressable through
`A-1..A15`. This corrects the earlier claim that the pins had no net entries.

The address path therefore supports a plausible two-bank 64 KiB layout:
C509 `P6.0` is connected to flash `A15`, while the 16-bit external address bus
feeds flash `A-1..A14` with the byte-mode offset described above. The reference
J7ESA image also writes SFR `0xFA` (C509 `P6`) at `0xDF45`, `0xDF6D`, `0xDF72`,
`0xE842`, and `0xE84B`; several of these instructions set or clear bit 0, which
is consistent with selecting the flash `A15` bank. This is independent firmware
evidence for bank switching, but the callers and full read/write semantics have
not yet been resolved, so it is not sufficient to implement a production
flash driver or to assign the two BIN halves to physical banks.

The reference-BIN reset path narrows the boot-time state: the C509 manual says
P0..P6 port latches reset to `0xFF`. If the external-RAM/OLT copy path is taken,
the code selects `P6.0=0` while copying the code window, then sets `P6.0=1`
before jumping to `0x18E4`; if that path is skipped, the reset latch remains
high. The BIN's two decoded paths therefore enter `0x18E4` with the `P6.0`
latch high, assuming the manual's reset value and the matching schematic. This
is a static control-flow inference, not a simulator trace or proof of the
physical flash bank selected. It still does not prove how a programmer maps a
64-KiB BIN into the physical 128-KiB device, nor does it establish the runtime
mode-switch and calibration-bank contents.

The same netlist maps C509 `P6.4` (DD1 pin 50) through resistor `R22` to
connector XP1 pin 57. In the reference image, the routine at `0xE815` reads
`P6`, extracts bit 4, compares it with XDATA `0xF843`, and can change `P6.0`.
This makes XP1 pin 57 a plausible mode-select input paired with the flash-bank
select, but the connector's external circuit, active level, and precise
state-to-bank mapping have not been verified. Keep those meanings as
hypotheses, not board-profile behavior, until the original drawing and a
matching physical ECU are checked.

The user-provided dual-mode example supplies an independent packaging check:
`двухрежимка.bin` is exactly 131,072 bytes and is byte-for-byte the
concatenation of `Для езды.bin` followed by `Для езды lpg.bin`. The first input
has SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`,
matching the reference J7ESA BIN; the second has SHA-256
`C787EBFE977EE13973DE54D48FE85DEA97B94C2ADECCB3A31FCEA46689C1066F`.
Comparing those 64 KiB inputs finds 378 differing byte positions in eight
contiguous ranges (`0x6953..0x6A79`, `0x6EC8..0x6EEE`, `0x802F..0x8032`,
`0xA580..0xA59E`, `0xBE9F..0xBEA2`, `0xBEA6`, `0xFFFA..0xFFFB`, and
`0xFFFE..0xFFFF`). This confirms the package order and that the two inputs are
closely related images; it does not by itself prove how a programmer places
the halves in the physical flash or what each changed region means.
The bank-transition routine bytes at `0xE80F..0xE852`, its caller/return path
at `0x4651..0x4666`, and the reset-side routine range `0xDF45..0xDF75` are
identical in both inputs. Thus the observed selector code continues through
the bank change with matching instructions in both halves; this does not yet
prove that every runtime PC reached after selection is safe in both images.

`PSEN` reaches `~OE`, `~WE` reaches C509 `P6.3`, and the drawing's chip-enable
net is present. The schematic/netlist now gives a much stronger candidate
layout, but the actual fitted ECU revision, chip suffix, address-window
mapping, executable-vs-calibration bank convention, and safe flash-write
behavior still require confirmation against the original drawing and hardware.
Keep all flash operations read-only until those points are resolved.

The pin-function names above come from the DA9 symbol in the P-CAD schematic;
net connectivity comes from its exported `.net` file. C509 serial register,
baud-divider, and framing behavior must still follow the C509-L manual and the
J7ESA firmware observations. The schematic does not establish the ECU's
oscillator frequency or a safe nominal baud by itself.

## Trigger-related input paths and INT5/INT6 candidates

The `J72_ES_R11_124` netlist maps a more promising candidate than the basic
8051 INT0 pin:

| MCU pin | Schematic path | What is established | What is not established |
| --- | --- | --- | --- |
| P1.2 / INT5, DD1 pin 7 | Through R30 (22 kΩ) to XP1 pin 79; C95 (10 nF) connects the MCU-side net to GND | XP1.79 reaches a C509 external-interrupt input through a series resistor and capacitor | Connector function and fitted-board match still need confirmation |
| P1.3 / INT6, DD1 pin 6 | Net `P13` connects DD1 pin 6, R38 pin 1, and DA1 pin 6 | P1.3/INT6 reaches the depicted analog-component path | The signal source/function and fitted-board match remain unconfirmed |
| P3.2 / INT0, DD1 pin 92 | No net entry for DD1 pin 92 | This drawing does not connect INT0 | Do not assign the J7ESA INT0 vector to a crank or cam sensor on this board revision |
| P3.3 / INT1, DD1 pin 93 | DD7 pin 10, the output of one `74AHC14PW` inverter; its input pin 9 is net `P47` from MCU P4.7 through R86 | There is an inverter-shaped P4.7-to-P3.3 path | No INT1 vector is present in the inspected J7ESA vector table, and the signal's external source/function is not identified |
| P3.4 / T0, DD1 pin 94 | DD6 pin 4, output of `74V1T00C`; its inputs connect to DD5 pins 5 and 8, one of which is driven by the XP1.19 conditioning path | P3.4 receives a gated signal from the `74HC74PW` network; the J7ESA INT6 handler starts/stops Timer 0 and reads TL0/TH0 | Knock-signal counting is a board-supported candidate; exact signal/edge meaning, active window, and fitted-board match remain unconfirmed |

The SAF-C509-L manual assigns INT5 to P1.2/vector `0x0063` and INT6 to
P1.3/vector `0x006B`. The reference BIN has `RETI` (`0x32`) at `0x0063`, while
`0x006B..0x006D` contains `LJMP 0x0105`. Thus the active handler is vectored by
INT6, not INT5; the earlier INT5 attribution was an address-reading error.
The existing Ghidra function export omitted this vector trampoline and its
target. A direct disassembly of the reference bytes shows the handler spans
`0x0105..0x061C` and ends in `RETI`. It saves/restores context, reads the C509
CC3 registers (`CCL3`/`CCH3`), updates an event index/state, uses Timer 0 and
calibration/state data, and programs multiple compare registers. The handler
is about 1.3 KiB and has not been ported. In the exact reference BIN, addresses
`0x0432`/`0x0439` clear/set bit address `0x8C` (`TR0`); Timer 0 is stopped again
at `0x043F`, and its `TL0`/`TH0` values are copied to runtime state. The exact
65,536-byte BIN has SHA-256
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`. The
adjacent reconstructed-tree `build/reference/j7es.lst` is not corroboration for
this image: its paired `j7es.bin` has SHA-256
`0401263D351FEC09D162DAC6032C560DF2F617EA48352B48F608CC402A2B11B4` and has
different bytes at `0x0432` (`60 14`, versus `C2 8C` in v0.4.9). Combined
with `TMOD=0x15`, this proves the reference uses P3.4/T0 as an externally
clocked counter during the INT6 handler; the role of the sampled count is not
resolved by that fact alone. The board now provides a candidate knock-signal
path to this same counter input, so do not interpret the P3.4 count as a crank
tooth count without further evidence. P1.3/INT6 is the handler-trigger
candidate; P3.4/T0 is a separately sampled counter input. XP1.79
reaches P1.2/INT5, whose reference vector is only `RETI`; do not treat XP1.79
as the source for this handler. Physical signal roles and fitted-board match
remain unconfirmed; do not enable a board mapping until validated against the
ECU revision.

The reference image initializes `TMOD` to `0x15`, configuring Timer 0 as an
external 16-bit counter and Timer 1 as a 16-bit timer under the standard
C509-compatible layout. The INT6 handler explicitly starts, stops, clears,
and samples Timer 0. This corrects the earlier incomplete static search that
had missed those operations in the unexported handler. Keep the host decoder
disconnected from physical pins until the relevant function of both P1.3 and
P3.4 is verified against the fitted ECU revision and reference behavior.

## Knock-sensor input candidate

The R11/124 netlist connects XP1 pin 19 to an analog conditioning network
containing R42/R43 and C114/C115/C123/C124/C139, then amplifier DA3. DA3
output pin 7 connects to DD5 pin 2, the D input of one half of the 74HC74.
DD5 pin 11 (the other half's clock input) connects to C509 DD1 pin 99
(`P1.6`). DD5 outputs also feed DD6 pins 1 and 2; DD6 is identified as
74V1T00C, and its output pin 4 connects to C509 P3.4/T0 (DD1 pin 94). The
netlist therefore traces a board-specific candidate path from XP1.19 through
analog conditioning, a flip-flop/logic stage, and into the MCU's T0 input.
This is a topology observation, not proof of signal polarity, frequency
window, detector thresholds, or the ECU's fitted revision. The schematic
labels include knock-sensor A/B input names, but the exported connectivity
alone does not establish that both labels are electrically equivalent or how
firmware consumes the resulting logic.

The same netlist records these component values in the analog candidate path:

| Reference | Exported value | Notes |
| --- | --- | --- |
| R42 | `47k` | Component value as written in the design export |
| R43 | `150k` | Component value as written in the design export |
| R45 | `2k05` | Component value as written in the design export |
| C114, C115 | `1n8` each | Component values as written in the design export |
| C123, C139 | `0.1` each | Units are not included in the exported value field |
| C124 | `10.0` | Units are not included in the exported value field |

These entries narrow a future schematic-level stimulus model, but are not a
complete analog transfer function: exact node roles, fitted tolerances, board
population, and an independently validated simulator model remain unknown.

For the C509-L, P1.6 also has the alternate CLKOUT function. The manual says
that the alternate function requires the corresponding port latch to be set.
The archived reference-simulator port snapshot reports `P1=0x1C` at
`T=10000000`, with bit 6 low. This single sampled state makes an active P1.6
CLKOUT less likely at that checkpoint, but does not rule out later state
changes or establish how the external knock circuit is used. Earlier draft
claims about the reference image's P1 initialization and bit writes came from
an adjacent J7ES Version 17.7 listing and are excluded: that listing is not
byte-matched to J7ESA v0.4.9. No analog knock stimulus has been correlated
with a J7ESA output. Snapshot artifacts:
`C:\OpenJ7RefSimProbe\vector-scenarios\port-startup-snapshot.log`
(SHA-256 `B6C4CCD0A1BED7C5D71D0AC75FA492ADDCAAD27D74AE89FD0BC07E5B49828BFB`)
and `.ini` (SHA-256
`F21E9480BC42A736D965EB8B7DE66B5D309521346C5D70BF9A5F0F430AD51D1DDF`).
Do not derive thresholds or implement a P1.6-based detector from this
schematic alone. Source: [Infineon C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf).

## Implementation boundary

This evidence is enough to define board-revision-specific pin/driver mappings
for future hardware work: serial receive on P3.0, transmit on P3.1, K-line on
XP1 pin 71 through DA9, and the listed actuator-driver component pins. Keep
them behind an explicit
`J72_ES_R11_124` board profile; do not apply it to unspecified Январь 7.2
hardware without matching the physical revision. Before connecting an ECU,
confirm the physical board/revision and K-line behavior on a current-limited
bench. This note does not enable TX, configure a baud, implement K-Line
initialization timing, or make the host-model images flashable.

## Output-driver datasheet crosswalk for R11/124

The exported netlist identifies DA10 as TLE6240G, DA8 as TLE4729G, DD7 as
74AHC14PW, and VT1..VT4 as BTS2140-1B. The manufacturer document available for
the DA10 family is TLE6240GP; confirm the installed package/suffix from board
marking before applying variant-specific ratings. Treat this crosswalk as
specific to the hash-pinned R11/124 export, not as a universal Январь 7.2 bill
of materials.

The TLE6240GP datasheet describes a 16-channel open-drain low-side switch.
For its serial path, CS low admits transfer, SI is sampled on falling SCLK,
and the rising CS edge transfers the serial word to the output buffers. The
serial data bits are high-active; the separate parallel inputs have configurable
polarity and must not be assigned that same polarity without checking the
programmed mode. As a low-side stage, an enabled output sinks current and pulls
its output node low for a compatible load. The published maximum on/off delay is up to 12 µs under the
datasheet's specified test conditions; this is driver response, not the
firmware's dwell or compare interval. See the
[Infineon TLE6240GP datasheet](https://www.infineon.com/dgdl/Infineon-TLE6240GP-DS-v03_03-en.pdf?fileId=db3a304412b407950112b426974b39f1).

The TLE4729G datasheet defines PH1/PH2 phase-direction controls and four
current-program inputs. Its all-four-low state is inhibit. Since the inspected
schematic ties those four inputs to P6.5, the R11/124 drawing exposes one shared
MCU control for that group. This identifies the IC interface; it does not
prove a fitted idle valve or its vehicle harness. See the
[Infineon TLE4729G datasheet](https://www.infineon.com/dgdl/Infineon-TLE4729G-DS-v01_00-EN.pdf?fileId=5546d46259d9a4bf015a846b425e74d4).

For ignition, C509 P4.4..P4.7 pass through DD7 and R91..R94 to VT1..VT4.
TI's 74AHC14 function table defines DD7's logical inversion. The board export
labels VT1..VT4 BTS2140-1B; Infineon support describes BTS2140-1B as a
discontinued ignition IGBT and says a complete datasheet is unavailable.
Therefore the digital inversion is documentable, but do not infer this IGBT's
gate threshold, exact propagation delay, clamp behavior, or coil-current
waveform. The latter belongs in the phase-4 hardware check. Sources:
[TI SN74AHC14 datasheet](https://www.ti.com/lit/ds/symlink/sn74ahc14.pdf),
[Infineon BTS2140-1B support statement](https://community.infineon.com/t5/IGBT/BTS2140-1B-pecifications-Datsheet/td-p/772336).

The R11/124 knock candidate circuit is identified in the netlist: XP1.19
through R42/R43 and C114/C115/C123/C124/C139 reaches DA3 MC33204D, then DD5/DD6
logic and C509 P3.4/T0. onsemi's family datasheet identifies MC33204 as a quad
rail-to-rail op amp; it does not provide this board's complete analog transfer
curve. See the
[onsemi MC33204 family datasheet](https://www.onsemi.com/pdf/datasheet/mc33201-d.pdf).

## Connector routing cross-check against J72_SE_R11.pdf

This separate schematic was supplied for the user's ECU modification. Its
connector and component routes are kept distinct from the R11/124 netlist
above; they should not be combined into one assumed board revision.
The local 81-pin contact-assignment table independently labels XP1.8 as the
tachometer output, XP1.15/34 as crank-sensor contacts A/B, XP1.29 as the
optional second-fan output, and XP1.59 as the vehicle-speed input. Those labels
confirm connector function; the schematic supplies the internal board route.

| Signal | Route shown in J72_SE_R11.pdf | OpenJ7 cross-check |
|---|---|---|
| Auxiliary fan | XP1.29 → R69 (0 Ω) → DA10 OUT16; DA10 OUT1 routes to XP1.8, the tachometer contact | `fan.c` now publishes the auxiliary-fan request on high-bank bit 7 (`F9A8.7`, OUT16), not low-bank bit 0 (OUT1) |
| Vehicle speed | XP1.59 → R24 (22 kΩ) → C509 P3.5; C92 filters the input node | Timer-1 samples P3.5 and passes the level to `Sensors_VSS_Timer1_ISR()` |
| Crank position | XP1.15/34 → DA1 (TA8025F) input/conditioning network; DA1 pin 6 output `P13` → C509 P1.3/CC3 | `sensors.c` configures P1.3 as capture input and uses CC3; XP1.34 is part of the conditioner route, not a second MCU digital input |
| MAP option | XP1.37 → R9 → P7.3; XP1.55 → R19 → P7.5 | `Sensor_Read_MAP()` mirrors J7ESA's bit-4 selection of ADC request 3/5 |

The ADC selector-to-pad mapping remains a documentation conflict: the C509-L
selector table assigns AN5 to P7.3, while its pinout labels P7.5 as AN5. The
OpenJ7 branch now sends the same ADCON1 values as J7ESA, but actual selection
of P7.5 by request 5 requires measurement on the fitted ECU.
