# Source census: MOD02 reset, startup, memory and tasks

## Pinned boundary

Static crosswalk is against `cmgt/j7esa` v0.4.9, commit
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`, under the repository's
LGPL-3.0 license. SHA-256 values pin the local source bytes; they do not prove
that this source revision or its build options produced the reference BIN.
The root includes an external `C509.MCU` file that is absent from the pinned
repository; any local substitute used for assembly is a separate artifact.

## Owner-confirmed Январь 7.2 hardware profile

The user confirmed that all Январь 7.2 controllers use a nominal 16-MHz quartz
resonator. Treat `fOSC=16 MHz` as a target hardware input for the Январь 7.2
profile, not as a frequency inferred from J7ESA source. Simulator vectors still
record their own configured clock, and simulator state counts are not physical
time or an oscillator measurement.

The available upstream history was inspected through the pinned commit. The
`j7es.asm` source tree first appears in `8d9a1a6`; preceding commits provide no
alternate assembly revision, build profile, or reference-image provenance that
explains vector `0x0013`. Reset-started EX1 probes on both supplied 64-KiB BINs
confirm that a P3.3 falling edge reaches `0x0013`, executes `RETI`, and returns
to `0x08E9` without a sampled P4/CMEN/compare-enable change. Thus behavior is
specified for both supplied images; source-to-image provenance remains
unresolved.

### ASEM-resolved source/reference-BIN crosswalk

The earlier [numeric-suffix screen](../_generated/source-bin-label-audit.md)
treated `code_XXXX` as an address. That premise was false: `XXXX` is part of a
symbolic label, and the emitted PC is recorded separately by the assembler.
The old report is retained as history and must not be used for address mapping.

The reproducible [ASEM image audit](../_generated/source-image-audit.md)
assembles the pinned source with ASEM-51 V1.3 and reads actual PCs from its
listing. Inputs are pinned by SHA-256: `j7es.asm`
`C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`,
`ASEMW.EXE`
`E847C0B13DF55596C77119D340CF9C7E7AE766054415373459B9875F6EE80509`, and
the local `C509.MCU` include
`D3C260F346934C5C86D5042435C421A2ECCB2C684D42EDBF07688B23DD19ED81`. The
reference BIN SHA-256 remains
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`.

The active listing contains 1,585 `code_XXXX` labels; at all 1,585 actual PCs,
the first three candidate bytes match the reference BIN. For example,
`code_4A10` resolves to `0x35F5` (bytes `20 62 0D`), not to `0x4A10`.
Across the reference-BIN reachable disassembly, 17,098 of 17,099 instruction
rows (32,151 of 32,152 bytes) match exactly. The sole instruction-byte
difference is the C509-L slot at `0x0013`: ASEM emits the source `LJMP IE1_0`,
whereas the reference BIN contains `RETI`; the full image comparison identifies
the corresponding three-byte vector difference.

For the temperature-mixture helper, the source label `code_B027` resolves in
the active ASEM listing to emitted PC `0xB1CF` (the label suffix is not an
address). The whole emitted interval `0xB1CF..0xB237` is 105/105 bytes equal to
the reference BIN; the source call at `j7es.asm:9810` is emitted at the
reference callsite `0x38B8`. This exact local source/image crosswalk supports
`SPEC-reset-052` without treating a numeric label suffix as a binary address.
Five reset-started direct-entry Keil C509-L probes at `CLOCK(16000000)` matched
their expected XDATA results, and eight separate instruction-edge probes
matched both outcomes of the four conditional branches. The latter seed the
branch flag at the instruction and do not establish natural reachability of
each full helper path.

The generated ASEM HEX is 65,536 bytes: 59,796 equal and 5,740 different from
the reference image, in 226 spans. A generated per-byte listing crosswalk now
attributes all 5,740 differences: 5,730 bytes originate in `DB` directives,
7 in `DW`, and 3 in the source `LJMP` at the EX1 vector (`0x0013..0x0015`),
where the reference BIN has `RETI` at the vector entry. The 5,737 data bytes
are fully traceable to assembler source rows, but why those values differ from
the reference (data revision, build option, or other provenance) is not
established. The address-by-address map, including candidate/reference bytes,
source line, label and directive, is in the
[`source-image-audit.json`](../_generated/source-image-audit.json) field
`source_emission_classification.difference_source_map`.
This closes structural source-origin classification, not historical
toolchain/configuration provenance or the semantic meaning of every table.
Main-loop scope decomposition can proceed from listing PCs; data/profile
provenance remains an open question.

The generated [reset-root branch crosswalk](../_generated/source-branch-crosswalk-MOD00_FNDF24.md)
links all 737 conditional sites of `MOD00_FNDF24` to a source statement and the
nearest active symbol using the actual ASEM PC; all 737 decision instructions
match the corresponding reference-BIN bytes. Exact lookup in the source tree
finds one physical ASM line for 709 sites, multiple identical-line candidates
for 18, and no literal line for 10. Those 10 are ASEM-generated local `??NNNN`
branch labels inside RAM-capture mode guards; the immediately preceding
`XRL A,#CAPTURE_*_MODE` identifies the selected capture mode. The ASEM line
index in the report is a listing index after macro/include expansion, not a
physical line number in an ASM file.

The reset-root source-flow partition assigns every PC exactly once, and the
current `spec_completeness_check.py` report finds formal SPEC scope and measured
local successor evidence for 737/737 branch sites and 1,365/1,365 conditional
CFG edges. This is address/edge coverage, not proof of whole-system reachability
or a completed behavioral contract. `SPEC-reset-004`, `006`, `017`, and
`025..032` are locked only within their declared bounded source-defined slices;
`SPEC-reset-007` and cross-contract integration remain open. No lock here
asserts whole-system safety or physical qualification. Preserve that distinction
when reading older addenda below: branch inventory, formal scope, measured
local outcomes, and end-to-end subsystem closure are separate measures.

### Named RAM operands to CFG-owner candidates

The generated [source/CFG RAM-owner audit](../_generated/source-ram-owner-audit.md)
joins named direct operands and macro-expanded references from the pinned source
xref to the ASEM listing, CFG instruction owners, and reference-BIN bytes. The
audit indexes 120 storage-byte candidates and 1,801 references: 1,763 direct
references and 38 macro-expansion references. Of these, 1,790 have one CFG
owner (1,752 direct and all 38 macro references); nine direct references remain
multi-function because their byte-matched instruction address is reachable in
multiple overlapping CFG function contexts. Direct candidates are now also
checked against the reference disassembler's direct address and read/write role,
so a same-symbol operand with the opposite access direction is not conflated.
Two further direct instructions have exact
ASEM/reference-BIN byte equality at `0xC03D` and `0xD495`, but those addresses
have no instruction owner in the reachable CFG. Thus 1,799 references have at
least one byte-verified owner candidate, but only 1,790 have a unique owner.
These are CFG-coverage gaps, not byte mismatches; no macro-expanded reference
remains unmapped. The ASEM listing parser handles
include-file ordinals and inline labels. The source xref preserves the enclosing
label across a macro call and records the macro definition's explicit entry
label. For the 19 macro references whose emitted body is relocated from the call
site, the audit maps the expanded statement only after matching that
definition-entry label, instruction text, and reference-BIN bytes. Where an
assembler-local label interrupts direct-reference context, 15 direct references
are mapped only after an exact statement/byte match restricted to the CFG
function owning the source label. Sixty-nine directly addressed lower-`IDATA`
bytes in `0x00..0x7F` have references from both reset-root and interrupt-root
functions. All 69 have a static writer-to-reader root pairing: 63 reset-writer
to interrupt-reader, 33 interrupt-writer to reset-reader, with 27 cells present
in both direction counts. Read/write roots are listed separately in the report.
The `0x00..0x1F` bytes physically occupy the register-bank region, but a direct
operand addresses its fixed byte; `PSW.RS` selects a bank only when an
instruction uses register-mode `R0..R7`. This audit does not merge those
register-mode aliases into the direct-byte rows. This is an address-owner index,
not proof that the listed functions execute, that the references are naturally
reachable, or that a storage byte has one live value for the whole run. The
addressing distinction follows C509-L User's Manual §§3.2–3.3
([official PDF](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf))
and the direct operand encodings byte-matched in the pinned listing/BIN.
This corrects the prior 60-cell aggregate, which excluded direct `0x00..0x1F`
operands under an incorrect PSW-bank assumption; `R0..R7` register aliases are
still not merged without their actual selected bank.

`IDATA[0x10..0x17]` is a concrete cross-root direct-byte case. On the EX6 path,
`MOD00_FN0105` writes the event-8 lookup result to one of the two four-byte
groups at PCs `0x03EC..0x0429`; the bounded local behavior is in
[`SPEC-reset-040`](SPEC.md). On the `MOD00_FNDF24` mainline path, gate
`DEV_FLAGS & 0x04` selects a sequential copy from indirect `IDATA[0x80..0x87]`
to those same fixed direct bytes at `0x2FDC..0x2FF1`, then clears
`IDATA[0x59]` at `0x2FF3`. The indirect-target and direct-owner audits match all
eight source statements to the pinned listing/BIN. The copy has no local EAL
mask. Mainline copies `IDATA[0x80..0x83]` to `[0x14..0x17]` first, then
`IDATA[0x84..0x87]` to `[0x10..0x13]`. EX6 event index 8 chooses
`[0x10..0x13]` when `IDATA[0x43].0=1`, else `[0x14..0x17]`, and performs four
sequential stores. If an accepted EX6 writes the group while mainline is
mid-copy of that same group, the resumed copy overwrites the not-yet-written
suffix, permitting an ISR-prefix/mainline-suffix result. An EX6 update before
the group's first mainline store is fully overwritten; one after its last
mainline store remains whole. An update to the still-pending other group is
fully overwritten when mainline reaches it. These are source-order outcomes,
not measured natural interleavings. Inherited EAL state, natural EX6 admission,
generation identity and downstream effect remain unresolved in
`SPEC-reset-007` and `OQ-RESET-008`.

The generated owner traversal follows both direct calls and tail-jump edges.
The pinned CFG contains 198 functions: the reset root reaches 167, the union of
19 interrupt/vector roots reaches 51, 20 functions are shared, 147 are reset-
only, 31 are vector-only, and none is outside all roots. Here “reset root” is
the combined `MOD00_FNDF24` startup/mainline function, not a boot-only trace;
these counts describe static graph membership and do not establish runtime
chronology or interrupt overlap. This correction matters for
`INIT_RSV_BUF` (`MOD00_FNBFFA`): the Timer-1 path through `code_E3DC` reaches it
by tail jump, so its `RAM_7E` writer now carries both reset and vector
`0x001B` contexts. The corresponding read/write pairing remains a candidate,
not proof that the producer and consumer naturally overlap.

The report only covers named operands represented in the source-xref. Numeric
addresses, computed and indirect aliases, upper-IDATA interpretation, temporal
lifetime, call/interrupt overlap, EAL atomicity, execution ordering, and natural
reference-BIN paths remain outside its proof. In particular, a missing join is
not automatically evidence that a source path is inactive, and a mapped root
context is static CFG reachability rather than a measured runtime path. Keep
these limits explicit while continuing `OQ-RESET-008`; do not promote a
behavioral contract or scenario based on this report alone.

The cross-root candidates with the clearest source-level producer/consumer
roles are summarized in the [OQ-RESET-008 runtime-byte addendum](../OPEN-QUESTIONS.md#oq-reset-008-addendum-cross-root-ownership-of-runtime-bytes--2026-10-31): phase bytes `0x3D..0x3F`, compare interval high byte `0x45`, DAD pair `0x47..0x48`, temperature selector `0x4E`, injection correction `0x4F`, the RPM tuple `0x54/0x55/0x57/0x58`, launch-angle offset `0x59`, filling coordinates `0x5C/0x5D/0x5F`, temperature override `0x61`, ignition-cut cadence bytes `0x68/0x69`, and knock-event mask `0x71`. Their roles are source-derived; the referenced reset/interrupt root pairings do not by themselves establish natural overlap, coherent multi-byte reads, or runtime ordering. Exception: `0x71` byte-level publication/consumption and its `EAL` window are now crosswalked in the [knock-event mask handoff addendum](../OPEN-QUESTIONS.md#oq-reset-008-addendum-knock-event-mask-handoff--2026-10-31); natural cadence remains open. Package 2 remains open on the complete lifecycle graph.

The filling-coordinate crosswalk now identifies a concrete, conditional
reset-root consumer span: the NB-learning eligibility lookup reads
`RPM_GBC_3D_RT` at BIN PC `0x39BB`; its eligible branch calls `NBL_LEARN` at
`0x39E1`, whose initialization arm reads `GBC_RT_32` at `0xA5BF`. No local EAL
mask spans these operations, so an admitted EX0 can separate the reads when
interrupts are enabled. This is source/BIN instruction-order evidence only;
natural admission and learning effect remain unmeasured. See `SPEC-reset-007`
and `OQ-RESET-008`.

The conditional ordering was also exercised with debugger-seeded TCON state in
Keil C509-L. The checkpoint after the gate (`0x39C1`) retained `IDATA[0x5F]=0`
and `IDATA[0x5D]=1`; after forcing EX0, the pre-store `NBL_LEARN` checkpoint
(`0xA5C1`) observed `IDATA[0x5F]=4`, `IDATA[0x5D]=0`, and `ACC=0`. Both PCs and
all eight checkpoint assertions matched in
`RESET-GBC-EX0-BETWEEN-NB-GATE-AND-SNAPSHOT-SEEDED-01`. This is a local seeded
reference-image test, not natural startup reachability or a physical edge
measurement.

One conditional interleave for the DAD pair is now instruction-resolved. The
reset-root `BOOST_CONTROL` call maps to BIN `0x3C0A`; its low/high loads map to
`0xE5E0/0xE5E4`. EX0's selected branches call `CALC_DAD_VALUE`, whose common
writer stores the pair at `0xE1EB/0xE1ED`. If EX0 is accepted after the low load
and reaches that writer, resumed foreground arithmetic can use old-low/new-high.
This is source/BIN-backed feasibility only; natural admission and downstream
effect remain unmeasured.

### First source-flow partition

The follow-on [partition report](../_generated/source-flow-partition-MOD00_FNDF24.md)
assigns every branch PC exactly once by physical source context: 714 points fall
within 16 source-line sections of the reset/main-cycle body, 10 are generated
RAM-capture mode guards, three belong to HIP9011 ADC polling, and 10 belong to
the reset/OLT/Dallas-ID path. All 737 remain byte-matched to the reference BIN.
The ranges are a navigation taxonomy, not semantic contracts. The formal
scope/local-outcome audit now covers all 737 sites. `SPEC-reset-017` and
`SPEC-reset-025..032` are locked only within their explicitly bounded
source-defined digital slices; cross-contract lifecycle and whole reset-root
behavior remain incomplete. The
`SPEC-reset-020` reset/OLT/Dallas-ID contract remains bounded: its measured
local branch outcomes do not establish the full copy transaction, electrical
behavior, or whole reset-root lifecycle.

The same report now carries a separate source map for the 6,055 CFG
instructions in `MOD00_FNDF24`: 5,866 have one physical ASM-line match; 105
additional instructions are assigned only by a bounded neighbor rule (the
nearest exact matches are within 0x100 bytes and belong to the same source
region); 84 remain unassigned, including 11 ambiguous matches. Branch scope
continues to use only the exact 737 branch PCs. For the `SPEC-reset-027` branch
PC envelope, the instruction scope contains 754 exact and 50 bounded
instructions; all 252 resource-access PCs in that envelope are represented,
including the ordinary `SUBB A,RPM_XX` at `0x33AD` before branch `0x33AF`.
Bounded assignments are navigation/resource-scope evidence only, not exact
source-line attribution, runtime reachability, or semantic closure.

### Build-toolchain evidence

The pinned GitHub tree at commit `8d9a1a6` contains assembly sources, one `.j7`
map and a RAM map, but no C source, project/workspace, CI recipe, build script,
linker map/listing or assembler-version record. “Compiler” is therefore not the
right attribution target for this repository: the unknown step is the
assembler and its build configuration. `j7es.asm` uses `$NOMOD51`, `$INCLUDE`
and `CSEG`, and includes `C509.MCU`, which is absent from the pinned tree. A
local ASEM-51 V1.3 candidate emits the crosswalk summarized above; its 65,536-
byte image differs from the reference at 5,740 offsets, so the successful
instruction crosswalk does not identify ASEM as the release assembler. Keil
A51 8.2.7.0 is installed locally, which proves availability only. A limited
ASCII-marker search of the reference image found no `KEIL`, `A51`, `ASEM`,
`C51`, `SDCC` or `IAR` signature; absence of these strings is not toolchain
identification. Another assembler is viable in principle for this hand-written
assembly, but cannot be selected as a faithful replacement without the missing
device include/build profile and reproducible source-to-image comparison.
Preserve original assembler provenance as unknown; keep it separate from
behavioral closure.

## C509-L interrupt-vector map and CFG root correction

The root set is the C509-L device table, not a generic 8-byte 8051 vector
stride. Infineon's [C509-L Data Sheet, Table 13, p. 59](https://www.infineon.com/assets/row/public/documents/10/57/infineon-d509-ds-v09-96-en.pdf?fileId=db3a304412b407950112b41a61ff2a6c)
lists 19 interrupt sources at these addresses; reset at `0x0000` is additional:

| Address | C509-L interrupt source |
|---:|---|
| `0x0003` | External interrupt 0 |
| `0x000B` | Timer 0 overflow |
| `0x0013` | External interrupt 1 |
| `0x001B` | Timer 1 overflow |
| `0x0023` | Serial channel 0 |
| `0x002B` | Timer 2 overflow / external reload |
| `0x0043` | A/D converter |
| `0x004B` | External interrupt 2 |
| `0x0053` | External interrupt 3 |
| `0x005B` | External interrupt 4 |
| `0x0063` | External interrupt 5 |
| `0x006B` | External interrupt 6 |
| `0x0083` | Serial channel 1 |
| `0x0093` | Timer-2 compare match, CM0–CM7 |
| `0x009B` | Compare Timer overflow |
| `0x00A3` | COMSET compare match |
| `0x00AB` | COMCLR compare match |
| `0x00D3` | Compare/capture event, CC10–CC17 |
| `0x00DB` | Compare Timer 1 overflow |

### Source-to-image vector crosswalk

The pinned source declares the following vector stubs in `j7es.asm`; the BIN
column is decoded from the pinned 64-KiB reference image. This is an explicit
comparison, not proof that this source snapshot built that image.

| Slot | Source symbol and entry | Pinned reference-BIN instruction(s) |
|---:|---|---|
| `0x0000` | `RESET` → `RESET_0` | `LJMP 0xDF24` |
| `0x0003` | `IE0` → `IE0_0` | `LJMP 0x08F1` |
| `0x000B` | `TF0` → `RETI` | `RETI` |
| `0x0013` | `IE1` → `IE1_0` | `RETI` |
| `0x001B` | `TF1` → `TF1_0` | `LJMP 0x061D` |
| `0x0023` | `RI0_TI0` → `RI0_TI0_0` | `LJMP 0xCB05` |
| `0x002B` | `TF2_EXF2` → `RETI` | `RETI` |
| `0x0043` | `IADC` → `RETI` | `RETI` |
| `0x004B` | `IEX2` → `RETI` | `RETI` |
| `0x0053` | `IEX3` → `RETI` | `RETI` |
| `0x005B` | `IEX4` → `RETI` | `RETI` |
| `0x0063` | `IEX5` → `RETI` | `RETI` |
| `0x006B` | `IEX6` → `IEX6_0` | `LJMP 0x0105` |
| `0x0083` | `RI1_TI1` → `RETI` | `RETI` |
| `0x0093` | `ICMP0_ICMP7` → `ICMP0_ICMP7_0` | `LJMP 0xB9A7` |
| `0x009B` | `CTF` → `RETI` | `RETI` |
| `0x00A3` | `ICS` → `ICS_0` | `LJMP 0x4A6C` |
| `0x00AB` | `ICR` → `RETI` | `RETI` |
| `0x00D3` | `ICC10_ICC17` → `RETI` | `RETI` |
| `0x00DB` | `CT1F` → increment `RAM_78`, then `RETI` | `INC 0x78`; `RETI` at `0x00DD` |

The `IE1` row is a confirmed source/image difference: source declares a jump to
`IE1_0`, but the BIN contains `RETI` at `0x0013`, also observed in the bounded
reset-started EX1 probe. Keep the runtime image behavior and source-derived
expectation separate until image provenance is established. `FIRMWARE_VERSION`
is emitted in the gap before the `0x0043` vector; it does not create another
interrupt root.

For the stack comparison specifically, the pinned source body `IE1_0` has four
conditional P4.4–P4.7/CMEN updates and terminates in `RETI`; it contains no
`PUSH`, `LCALL`, or `ACALL`. Its source-side contribution is therefore just the
two-byte hardware return frame. EX1 is C509-L priority level 3, where the
reference-BIN stack audit's larger root is EX6 at 6 bytes including its frame.
Replacing the BIN's empty EX1 vector with this source handler does not increase
the 51-byte priority-sum candidate for this pinned source/profile. This narrows
the stack impact of the known vector mismatch, but does not establish complete
source/BIN build provenance or target high-water.

The previous extractor incorrectly added `0x0033` and `0x003B` by applying a
generic MCS-51 vector list. Neither address is a C509-L vector. In the pinned
reference BIN `0x0030..0x003B` contains the version string `j7esa_v0.4.9`;
byte `0x73` at `0x0033` is its ASCII `s`, not an interrupt instruction. The
decoder had consequently called that byte `JMP @A+DPTR` and generated a false
`MOD00_FN0033`/EX2 root; `0x003B` was another false root inside the same data
region. The actual EX2 vector is `0x004B`, where the reference image contains
`RETI`. `mcs51.py` and `cfg.py` now share the C509-L Table 13 root list, and a
regression test prevents restoring the generic-gap roots.

After this correction the pinned BIN disassembly has 17,099 reachable
instruction rows and 198 inferred functions, versus the former incorrect
16,276/187 index. The prior stack report's sole “incomplete EX2 computed jump”
was this data-byte misclassification; the current direct-CFG report has no
incomplete functions under the corrected roots. This corrects static coverage
and does not establish that every enabled source is naturally asserted, that
the reference BIN came from the pinned source, or that a CFG stack candidate
is a path-feasible runtime maximum.

### Reset-root branch inventory

The generated [`branch-inventory-MOD00_FNDF24.md`](../_generated/branch-inventory-MOD00_FNDF24.md)
indexes all 737 conditional branch sites in the reset-root function; its CFG
contains 1,426 basic blocks and 6,055 instruction rows. The current completeness
report confirms explicit SPEC scope and measured local successor evidence for
737/737 branch sites and 1,365/1,365 conditional successor edges. The assigned
source contexts include initialization, retained-state recovery, the main-loop
regions, Launch, diagnostics, and the reset/OLT/Dallas-ID route. This closes
the former scope gap, but not every branch's full system-level effect or
cross-contract lifecycle. `SPEC-reset-017` and `SPEC-reset-025..032` have
bounded digital contracts; local branch probes and their locked status must not
be read as whole-scenario proof.

## Early reset memory test and CODE-to-XDATA pass

The macro-expanded ASEM listing maps reset entry `RESET_0` to `0xDF24` in this
single pinned-source expansion (listing SHA-256
`D8D7B2E208DD212C9126FA2FCFF742B431ED0529F9D690009427ABA30E60336D`). Its
instruction sequence is:

| Listing address | Operation | Source-derived effect |
|---|---|---|
| `0xDF24..0xDF2C` | `CLR EAL`; `MOV SP,#0xC3`; `MOV SYSCON,#0`; `SETB P3.2` | Close global interrupts, initialize the stack, map C509-L internal XRAM, and set the P3.2 latch before the test. |
| `0xDF2E..0xDF35` | `DPTR=0x0006`; write/read `0x55`; compare | A failed readback branches directly to `NO_OLT` at `0xDF75`. |
| `0xDF38..0xDF3D` | Increment DPTR to `0x0007`; write/read `0xAA`; compare | A failed second readback takes the same bypass. |
| `0xDF40..0xDF42` | Read `IP0`; test bit 6 (`WDTS`) | A set cause bit bypasses the copy even if both readbacks matched. |
| `0xDF54..0xDF65` | For each `DPTR`, `MOVC A,@A+DPTR`; `MOVX @DPTR,A`; if `DPL=0`, set `WDT` and `SWDT`; increment DPTR and compare DPH with `0xF4` | Copies `CODE[0x0000..0xF3FF]` to XDATA at identical addresses. The watchdog pair executes after the write at the first byte of each 256-byte page, including `0x0000`; there are `0xF4` (244) such pairs in one complete pass. After `0xF3FF`, DPTR becomes `0xF400` and the loop exits. |
| `0xDF68..0xDF70` | Read P6; test bit 0; on set clear it and jump to `0xDF54` | A sampled `P6.0=1` requests another complete pass; this is a loop, not a one-repeat limit. |
| `0xDF72..0xDF75` | On sampled `P6.0=0`, set its latch and continue at `NO_OLT` | Finish the copy route and enter ordinary startup. |

The range length is `0xF400` = 62,464 bytes. The listing establishes the
software tests and port-bit branch but does not establish what external device,
electrical state, bus timing, or P6 readback behavior exists on a fitted board.
`RESET-COPY-01..04` exercise the reference BIN in the C509-L simulator: the
default route completes one pass, and a debugger-seeded high P6.0 causes one
repeat that exits on the following low sample. They do not prove that hardware
produces those states or that the external memory is populated. Listing
addresses are a source-build hypothesis; the reference-BIN traces remain the
separate authority for the two supplied images.

`RESET-WDTS-GATE-01` provides a separate forced-watchdog-reset branch trace.
After debugger-forcing PC to `0x4627` with `PE_SWD=1`, the reference BIN reaches
the WDTS test at `0xDF40` with `IP0=0x40`, `DPTR=0x0007`; the next breakpoint is
the no-copy continuation at `0xDF75`, not the copy-loop start/endpoint. A later
startup checkpoint samples `IP0=0x34`. This confirms the WDTS gate and a later
cause-bit clear for this simulator profile, not natural terminal-loop reach,
board timing, physical external memory, or OWD behavior.

`RESET-OWDS-IGNORE-01` starts at reset, stops at `0xDF40` with `IP0=0`,
`DPTR=7`, then debugger-seeds only `IP0.7=1`. The reference BIN proceeds to
`0xDF6A` with `DPTR=0xF400`, not the no-copy continuation. Together the two
forced-cause vectors show that this image's early gate tests `IP0.6/WDTS` and
does not branch on `IP0.7/OWDS`; they do not establish natural OWD generation or
hardware cause-bit retention.

## Compile-time conditional inventory

The 22 available active `.asm`/`.a51`/`.inc` files in the pinned source tree
contain ten active conditional directives, all in the RAM-capture support pair:

| Source location | Guard | Fixed value / effect in this source snapshot |
|---|---|---|
| `j7es_ram_capture_m.asm:1`, `:44–49`, `:80–84`, `:96–100`, `:113–117` | `RAM_CAPTURE_SUPPORT` | The symbol is defined as `1` at line 1. Its four guarded read macros therefore assemble both the runtime RAM-overlay route and the unconditional ROM fallback. |
| `j7es_ram_capture_f.asm:2–6` | `IFDEF RAM_CAPTURE_SUPPORT` | The definition is present before this included routine file; the guarded write of the requested capture mode is included. |

No other active conditional directives were found in those 22 supplied source
files after stripping semicolon comments. The root's external `C509.MCU` include
is absent from the upstream snapshot, so this inventory does not make claims
about directives inside an external substitute. The ASEM listing used for the
address-level stack census is already macro-expanded; its hash is recorded in
the SPEC header. Thus macro-choice uncertainty is removed for this pinned
source configuration, but not for a different source build or for either
reference BIN whose build provenance is unknown. Runtime selection between a
captured map and its ROM fallback remains governed by the mode value and is
not a compile-time branch.

## C509-L XRAM mapping and board memory population

The pinned root writes the whole `SYSCON` register with zero at source lines
4557, 4646, 8089, and 19933. Its only other writes are `ORL #0x40`, `ORL #0x10`,
and `ANL #0xEF` at lines 4686, 4741, and 4744; all preserve bit 0. The
[C509-L User's Manual, §§3.4 and 4.4](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf)
identifies `SYSCON` at `0xB1` and defines `XMAP0=0` as enabling the on-chip
3-KiB XRAM window `0xF400..0xFFFF`; `XMAP0=1` sends those `MOVX` accesses to the
external bus. Therefore every source write leaves the upper XDATA window mapped
to internal XRAM in this pinned source profile. The reset-started `RESET-COPY-01`
vector independently records `SYSCON=0` at the end of the copy loop. The manual
states that reset leaves XRAM contents unchanged while power remains applied, whereas
power-up contents are undefined. This resolves the silicon-level warm-reset
retention rule; it does not establish that every ECU uses the same C509 profile.

The inspected R11/124 P-CAD export (`J72_ES_R11_124.net`, SHA-256
`4FFF19842191201AFB0ADE80E9474DF4EAB9119B7EE46C946BCADABCB6D6DAF5`) lists
DD1 SAF C509-LM, DD2 74HC573, DD3 AM29F200BB-90EI, DD4 24LC04, and logic
devices DD5..DD7. It lists no separate SRAM component. The supplied archive has
an exported netlist only for R11/124, so this is evidence for that drawing,
not a claim about every board revision. The simulator's full `0x0000..0xF3FF`
copy/readback result therefore must not be read as proof of fitted external
SRAM: that low XDATA interval uses the external data bus, distinct from the
internal `0xF400..0xFFFF` XRAM.

The same netlist connects DD1 `XTAL1`/pin 13 to `NET00118` and `XTAL2`/pin 12
to `NET00119`; both nets meet crystal BQ1 and capacitors C103/C104, each marked
`22p`. BQ1 is identified as `SMU5_CRYSTAL`, but the exported component has no
frequency/value field. The user confirms that a quartz crystal rated `16 MHz`
is fitted to every Январь 7.2 ECU; HC-49S is typical, not asserted for every
revision. Use `fOSC=16 MHz` as the family-wide nominal profile. Crystal
tolerance and the actual oscillation frequency of an individual unit have not
been measured. The missing BQ1 value in the checked R11/124 export limits direct
schematic verification but does not leave the family-wide crystal rating
unresolved; the reference BIN is not yet tied to a specific physical board.
The P-CAD drawing itself confirms only the crystal network. DD1 `/RESET`/pin 73 is listed
on `VCC`. P9.3/pin 77 exists in the MCU symbol and component pin table, but no
net in the exported netlist contains `(node "DD1" "77")`. This is absence of a
connection in this export, not proof about a fitted board or another revision;
it does not identify a PE/SWD source or qualify the physical 1-Wire route.

| Source file | SHA-256 | Contract use |
|---|---|---|
| `source/j7es.asm` | `C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` | Reset/vector dispatch, startup route, watchdog and Timer-1/main-loop paths; vector `0x0013` source/BIN discrepancy remains explicit. |
| `source/j7es_macros.asm` | `3413F14C36630CDDE268668FA4A235F1076B1D24A619714A3ED2B1076F09B0A6` | Initialization and shared operation macros invoked from startup paths; expansion effects are tracked in the source-contract registry. |
| `source/j7es_ram.asm` | `64E9BFA97F99B0B578BC483F6C4B620B9601DD02FF5351B45582E5F663D358AD` | Internal/external memory declarations and source-visible state extents. |
| `source/j7es_data_area.asm` | `F4790E5231437668675659348FAD98321295C2097D59E9BD96AB99CA763C8640` | Configuration/data-area declarations and retained-state annotations. |

## Root include closure and compile-time gates

The pinned `source/j7es.asm` has 22 direct `$INCLUDE` directives. Twenty-one
included files are present in this snapshot; `C509.MCU` is absent and remains
an external assembly dependency. The table records the complete textual include
closure in source order, not a claim that every module executes during startup.
Hashes are SHA-256 of the pinned file bytes.

| Include line | File | SHA-256 | Package-2 relevance |
|---:|---|---|---|
| 4 | `C509.MCU` | unavailable | Required SFR/device declarations; absent from upstream snapshot. |
| 5 | `j7es_const.asm` | `395DB5744290416B56AA5711129EA74237E579FB0F200715E088BFD8082EB039` | Constants and configuration symbols referenced by startup. |
| 6 | `j7es_macros.asm` | `3413F14C36630CDDE268668FA4A235F1076B1D24A619714A3ED2B1076F09B0A6` | Expanded startup, watchdog, memory, and foreground operations. |
| 7 | `j7es_ram.asm` | `64E9BFA97F99B0B578BC483F6C4B620B9601DD02FF5351B45582E5F663D358AD` | Internal/external state declarations and aliases. |
| 8 | `j7es_calibr.asm` | `07C3657E65B9F213064D3A56D9698F859B04C34A0FAB84DDF953ED0C9A88B449` | Calibration/configuration symbols consumed by initialized tasks. |
| 9 | `j7es_ram_capture_m.asm` | `9BD40537EE9C53195E870264DF9FD6474D9187F915B5B2407CEB155F8253E6C9` | Defines `RAM_CAPTURE_SUPPORT=1`; gates RAM-map access macros. |
| 10 | `j7es_hip9011_m.asm` | `C03865AF80FCBA66F62F797E21AA690F7B4C857E410980FEB88267A21BA1B430` | Macro definitions for the knock-interface paths. |
| 11 | `j7es_hsp_m.asm` | `8C852AD84A4817D18F32E575E748D923D5682BBA7772541C21B56D60696C59DC` | Macro definitions for HSP/serial service paths. |
| 12335 | `j7es_out_pin.asm` | `2CBD6F49E5B5592A81AA829B5AC22855B2EF1143241F1F5845392DA99ACD72AB` | Output helpers included after the main source body. |
| 12336 | `j7es_hip9011_f.asm` | `8274176D87BA61615621E6388966D00E985E1AFF80C12C7FF8E0E831ABCEC0EF` | Knock-processing routines. |
| 12337 | `j7es_lambda_wb.asm` | `2C31D20932C38FC403A8ECD268A584820A0EF4B9307393B4CADE2B6AFC85CCE7` | Wideband lambda routines. |
| 12338 | `j7es_etm.asm` | `EC405589B07C79E6F51D56719BDF6FE1C99BA5257345BC670348F172D245AE02` | ETM routines called by later tasks. |
| 12341 | `j7es_data_area.asm` | `F4790E5231437668675659348FAD98321295C2097D59E9BD96AB99CA763C8640` | Retained markers and checksum data-area definitions. |
| 12343 | `j7es_lambda_nb.asm` | `8A4A2CFC45A94560043095E9F095C2A9ED0D20C43D90825AFE153784AF0D92BA` | Narrowband lambda routines. |
| 12344 | `j7es_idling.asm` | `92E7F49A38CD8A37A6BE0F2D1B5C251172781D88538B44BAFB32C3894EE4140A` | Idle-control routines called by later tasks. |
| 12346 | `j7es_map_f.asm` | `BBE7F436F7B7BC46393A2EEC77C5DC0AAB33B19D589B5A6DDA059754E83854B6` | Map readers and interpolation helpers. |
| 20131 | `j7es_table_gbc.asm` | `C67E63A7FF51DBFB1EB6A78AA83EF04E35D4A46C02571FFA079635DC87626579` | GBC table routines called by later tasks. |
| 20132 | `j7es_dad.asm` | `589BC2FC347901766188AC06C97506389848637289FFA7055EC26CA995ED91C3` | Pressure/air-charge routines. |
| 20133 | `j7es_boost_control.asm` | `3D3D433D7367F61FE02622E7F06EBF37E04179269C449AB8FF565D4DD3AFA1A5` | Boost-control routines. |
| 20134 | `j7es_ram_capture_f.asm` | `F4DD6B75A2BF593EA42792D658FEAB9764EF8E0E87C799D99566290932C460A3` | Conditional capture selector publication and runtime helpers. |
| 20135 | `j7es_funcs.asm` | `8EFDD5182141AC460FE086ADEE3D034825A1FB7BE61EE7A53D6679F8927F4DFA` | Shared routines, including startup/reset support. |
| 20136 | `j7es_hsp_f.asm` | `DADD4712B8344E902992B6E1391B602B54F2EC6777C118294FFDC3EBC2793CDB` | HSP/diagnostic protocol routines. |

The only active assembler conditional directives found in the pinned `.asm`
files are four `IF RAM_CAPTURE_SUPPORT` blocks in
`j7es_ram_capture_m.asm` and one `IFDEF RAM_CAPTURE_SUPPORT` block in
`j7es_ram_capture_f.asm`. The former defines the symbol to `1` before those
includes are expanded, so this source snapshot selects their capture-enabled
arms. This establishes one source-level option state; it does not establish the
build options or provenance of the reference BIN. Commented-out examples are
not active conditional paths.

## Indirect-IDATA operand census

A comment-stripped scan of the 22 included assembly files found 122 active
`@R0`/`@R1` operand sites before macro expansion: 107 in `j7es.asm`, 12 in
`j7es_hsp_m.asm`, two in `j7es_hsp_f.asm`, and one in `j7es_funcs.asm`.
This counts source operand sites, not emitted instructions or runtime paths.

The stack-adjacent subset contains six explicit pointer dereference sites:
three increments at source lines 1806, 1808, and 1810 use `0xC0`, `0xC1`, and
`0xC2`; three foreground exchanges at lines 11615, 11623, and 11634 use the
same three addresses. These addresses are below startup `SP=0xC3`; the six
sites are data accesses, not stack pushes, and are not the complete set of
literal pointer origins in the source.

A conservative straight-line lexical pass associates 87 of the 122 operand
sites with a preceding literal `MOV R0/R1,#immediate` in the same source block,
following only explicit `INC/DEC R0/R1`. The pass stops at labels, assembler
directives, control-flow/call instructions, unknown mnemonics, explicit
R0/R1 writes, and PSW/register-bank changes. The locally associated address
counts are:

| IDATA range | Sites | Relation to initial SP |
|---|---:|---|
| `0x73` | 1 | Below `SP=0xC3` |
| `0x80..0xBF` | 80 | Below `SP=0xC3` |
| `0xC0..0xC2` | 6 | Below `SP=0xC3`; stack-adjacent subset above |
| `0xC3..0xFF` | 0 | None found by this local-origin pass |

The remaining 35 sites were then classified by source control-flow/loop traces
or, for one lookup helper, by the exact reference-BIN data profile:

| Source sites | Count | Derived IDATA target(s) | Basis and boundary |
|---|---:|---|---|
| `j7es.asm:902,915,917,930,935,948,950,963` | 8 | `0x80..0x8F` | `RAM_40` is initialized in the startup clear and its writers constrain it to `0..3`; `RAM_43` copies it. The bit transform selects base `0x80`, `0x84`, `0x88`, or `0x8C`, with reads through base `+3`. |
| `j7es.asm:1086,1229` | 2 | `0x90` | Both branch targets retain the immediately preceding `MOV R1,#0x90`. |
| `j7es.asm:1403` | 1 | `0x92` | Conditional branch from the `R0=0x92` read reaches this site without rewriting R0. |
| `j7es.asm:1904,1906` | 2 | `0xA0..0xA7` | `RAM_43` is `0..3`; rotate-left produces `0,2,4,6`, added to base `0xA0`, then the second store uses `+1`. |
| `j7es.asm:4630` | 1 | `0xAB` | The reset path retains `R0=0xAB` from the preceding sentinel read. |
| `j7es.asm:4658,4665` | 2 | `0x01..0x2C`, `0x2E..0xFF` | Startup clear loops. The second traverses the later stack-address interval, but `EAL` is cleared at `:4644` and remains clear; neither loop contains a call or push. |
| `j7es.asm:10072,10081,10866,13983,14012,14039,14189,14220,14240,14342` | 10 | `0xAC..0xAF` | Four-element RAM arrays: literal base/loop bounds or `R1=0..3`; the lookup path derives `R1=0xAC..0xAF` from the `0x80,0x84,0x88,0x8C` loop. |
| `j7es.asm:10955,10957,10959,10961` | 4 | `0x80..0x8F` | `R0` starts at `0x80`, each pass writes four bytes, and the loop exits at `0x90`. |
| `j7es.asm:12214` | 1 | `0x91` | `R0=0x91` is set immediately before the read/conditional update. |
| `j7es.asm:15338` | 1 | `0x20..0xAF` | The source helper dereferences bytes from six caller-supplied CODE tables (`0xBB1E` twice; `0xBB63`, `0xBB7B`, `0xBBAA`, `0xBBCE`, `0xBAD0`). In pinned reference BIN SHA-256 `64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`, each list terminates with zero and all nonzero entries are below `0xC3`. This is profile-specific BIN evidence, not a source-wide table guarantee. |
| `j7es.asm:15972` | 1 | `0x73` | The `R0=0x73` pointer is preserved along the `JC` path to the read. |
| `j7es_hsp_m.asm:42,54` | 2 | `0xB0..0xB5` / `0xB2..0xB4` | The macro sets `R0=0xB0`, increments through the first span, then resets to `0xB2` for a three-iteration loop. |

The table above accounts for all 35 sites outside the narrow straight-line
pass. Both startup IDATA-clear loops run with EAL cleared at `:4644`; neither
contains a call or push. Later, individual `IEN0` bits are set at `:5657..5659`.
The statement that global EAL remains clear until common enable `:5772` needs a
control-flow qualification: conditional callsite `:5677` enters
`SET_START_PSM`, whose body sets EAL at source line `:26899` (listing address
`0xADB7`) before returning to the common path. Apart from the two startup clear
loops, traced targets are below `SP=0xC3`. The source-site census is now address-classified for this
snapshot; it is not a post-macro-expansion call/lifetime proof. In particular, the
reference-BIN table result does not establish values for another calibration
profile, and the census does not establish simultaneous stack high-water,
ordinary data aliasing, or absence of wrap. The separate ISR crosswalk below
resolves R0 preservation for the pinned source configuration only.

The startup instruction crosswalk narrows interrupt overlap for this stack
audit. `CLR EAL` at listing address `0x18E4` precedes both startup routes. The
early route writes `SP=0xC3` at `0x18FB` before its first `LCALL` at `0x193A`;
the bypass route reaches the common setup and writes SP at `0x197C` before its
later calls. The claim that EAL remains clear until `0x212B` was incorrect:
after enabling EX0/ET1/EX1 at `0x208E..0x2092`, the conditional gate at
`0x2094..0x20A4` calls `SET_START_PSM` at `0x20A6` when
`XDATA[0xF8C2] != 0x55` and (`RAM_22.6` or `XDATA[0xF9C2].1`) is set. That
routine executes `SETB EAL` at `0xADB7`, so an interrupt can overlap startup
before the later common enable at `0x212B`. The `LCALL` return address remains
at `0xC4..0xC5` (`SP=0xC5`) when EAL is set; the helper has no earlier `PUSH`
or nested call. An accepted interrupt adds its two-byte hardware frame to reach
`SP=0xC7` before handler software saves. This is only the base overlap, not
total ISR depth. `SET_START_PSM` then polls `USSM == PSM` with both watchdog
controls serviced, loads a temperature-indexed `USSM` target, and polls again.
It returns without clearing EAL, and the reset mainline to `0x212B` contains no
EAL clear; the early route therefore has global interrupts enabled through
both waits and intervening startup work, except for ISR critical sections.
`RET` pops the startup call frame back to `SP=0xC3`. The reset-started
reference-BIN trace `STARTUP-EAL-01` confirms this route in the default-input
C509-L profile without debugger state writes: at `0x20A6` it samples
`F8C2=0x00`, `F9C2=0x02`, `IDATA[0xAB]=0x00`, `SP=0xC3`, and `IEN0=0x1D`; at
`0xADB9` it samples `SP=0xC5`, `IEN0=0x9D`. The first observed vector is EX0 at
`0x0003`, where `SP=0xC7`, `IEN0=0xDD`, and `IDATA[0xC4..0xC7]` is
`A9 20 BB AD`. The saved addresses reconstruct the startup call return at
`0x20A9` and interrupted PC `0xADBB`; the EX0 therefore interrupts the helper
loop between `SETB WDT` (`0xADB9`) and `SETB SWDT` (`0xADBB`) with the startup
call frame live. `TCON=0x45` and `P3=0x39` were sampled only at vector entry, so
the preceding P3.2 transition and event cause are not known. This demonstrates
one reset-started simulator route, not the event's physical cause or general
interrupt behavior. The exact synchronous startup maximum is not isolated; the
20-byte direct-call ceiling does not itself bound a combined startup-plus-ISR
path. Runtime upper-IDATA lifetime and complete stack bound remain open.

The source-contract registry also records a `108 B` composition
(`20 + 4×(20+2)`). It applies the same 20-byte synchronous ceiling
independently to foreground and each of four interrupt contexts, then adds one
two-byte hardware frame per interrupt. The separately reported `67 B`
composition uses selected root-specific local contributions and four hardware
frames. These are different accounting scopes, not competing measured values:
the 108-byte expression is a deliberately loose unconstrained composition,
while the 67-byte expression is a narrower candidate whose path coverage has
not been proven. Neither is a path-sensitive maximum until call depth, EAL
windows, priority-compatible pending sources, startup overlap, macro expansion,
and IDATA lifetimes are joined without double-counting. Do not treat either
number as evidence that runtime stack wraps or as a safety certificate.

The repeatable `stack_audit.py` pass records a separate static result in
`docs/spec/_generated/stack-audit.json`, pinned to CFG SHA-256
`6DA1EF2B5EDDB1E1DF1D4F2A9FF2ADAFD59FFF5CACBFDFDB59400928D4E474EC` and
disassembly SHA-256
`ECCD6938EE82ED29AD2FE8D2091E6B0BAA2E74F7D7147D1625FF22653651B8A2`.
Across 17,099 decoded instruction rows and 198 inferred functions under the
documented C509-L vector roots, the largest
modeled reset-root direct-CFG candidate is 13 bytes at `0xC04D`; EX0 is 13
bytes including its hardware return frame, and Timer 1 is 11 bytes including
its frame. No function is marked incomplete, and no direct recursion or
positive-SP cycle is reported. A follow-up over the same generated CFG finds
`computed_control_flow=false` for all 198 functions and no decoded
`JMP @A+DPTR` in the 17,099 instruction rows. Therefore no computed edge was
observed inside this discovered direct-root graph; the generic limitation
about unresolved computed transfers applies only to code/targets outside that
discovered graph. This 13-byte root value is image-specific; branch feasibility
is not proven. The prior 20-byte source estimate is a coarse source-side
ceiling, not a complete assembled-image stack model. A reproducible
source-compiled CFG audit and its comparison with the reference-BIN model
follow below. The 20-byte estimate conservatively sums all `PUSH` sites along a
six-call chain, even mutually exclusive branches; the 13-byte result is the
maximum candidate within the reference-BIN direct CFG. These are different
accounting scopes, not runtime maxima. The instruction-by-instruction
source/listing/BIN body crosswalk remains open. Schema v2 of the
audit additionally takes the maximum completed ISR root at each configured
priority level from `SPEC-reset-006` and adds them to the reset-root candidate:
`13 + max(13,2,2,2,2) + max(8,6,2) + max(11,2,2,2) + max(2,5,2,2,2,2,6)
= 51 B`. The values include each selected ISR's two-byte vector frame. This
deliberately permits mutually incompatible branch and EAL-window maxima to
coexist; it is an image/profile-specific conservative CFG sum, not a measured
runtime stack watermark or a source/target guarantee. The source-side 20-byte
ceiling, exact source/BIN instruction coverage and live IDATA ownership remain
open. The same report finds
three direct SP writes in the listing;
each is the literal initialization `MOV 0x81,#0xC3`, consistent with the
separate source scan.

### Source-compiled stack candidate and reference comparison

`tools/spec-extract/source_stack_audit.py` assembles the full pinned source
closure and C509 device include with ASEM-51, requires a complete 64-KiB HEX,
then constructs the same reset/interrupt-root CFG and applies `stack_audit.py`.
The generated record is `docs/spec/_generated/source-stack-audit.json`.
Source-tree SHA-256 is
`C0E6FBD7D277A5E3A9BBF411B381671630E04FE83B37DFBC51262C43C24A6935`
(24 files); candidate image SHA-256 is
`F7AC941767E57A7B8762F1D7DA69B69958CBF5825917068315EDFE2C7C515A67`.
It contains 17,116 reachable instruction rows, 198 functions and all 20 vector
roots; no function is incomplete or recursive and no positive-SP cycle exists.
The same configured priority sum is 51 B (reset 13 B; four ISR levels 13/8/11/6
B), leaving 9 B in the 60-byte window beginning above `SP=0xC3`.

The machine comparison with the hash-pinned reference-BIN audit finds identical
stack peaks for all 197 common function IDs, identical peaks for all 20 named
roots, and an identical 51-B priority sum. The only root-entry difference is
EX1 (`0xBA42` in the assembled source candidate versus `0x0013` in the BIN);
each path contributes a two-byte hardware frame and neither has software pushes
or calls. Thus the former source-to-BIN stack-depth gap is closed for these two
exact analyzed images and the documented CFG model. It does not establish
whole-image identity, feasible execution, physical interrupt admission, runtime
high-water on an ECU, or the lifetime/ownership map of upper IDATA. The 51-B
result is a conservative static candidate, not a target safety certificate.

The audit now fails closed if a CFG instruction address has no decoded row or a
tail-call has no analyzed function entry; either condition marks the owning
function and its root incomplete. The priority-sum completeness flag also
requires at least one inventoried SP write, requires every such write to be
the literal `MOV 0x81,#0xC3`, and requires that write to occur in the reset-root
function, matching the assumed starting stack profile. New regression cases
cover missing instruction rows, unresolved tail calls, an unsupported SP write,
and a literal initialization outside the reset root. Both pinned analyses
currently have 198/198 complete functions, zero unresolved instruction rows or
tail-call targets, and three literal SP writes to `0xC3`; their 51-B candidates
are therefore complete only within this static CFG/profile model. This does not
turn the candidate into a measured runtime watermark or board-level safety
guarantee.

The reset-root candidate's six nested direct-call edges are now cross-checked
at their instruction bytes against both the ASEM listing above and the pinned
BIN disassembly:

| Reference-BIN site | Bytes | Target |
|---|---|---|
| `0x45B2` | `12 CB FE` | `0xCBFE` |
| `0xCC22` | `12 CC 84` | `0xCC84` |
| `0xCCC1` | `12 CE 75` | `0xCE75` |
| `0xCE7D` | `12 D1 1A` | `0xD11A` |
| `0xD174` | `12 D4 23` | `0xD423` |
| `0xD447` | `12 C0 49` | `0xC049` |

All six `LCALL` encodings and direct targets match at the same addresses. At
the reported peak, BIN `0xC04D` is `PUSH 0x92` (`C0 92`); the ASEM listing has
the same bytes and operation at that address. The CFG candidate therefore
composes six live return addresses plus this one explicit saved byte:
`6×2+1=13` bytes. This anchors the call-edge chain and peak instruction, not
every instruction in the six function bodies, branch feasibility, the
source-side sum of mutually exclusive `PUSH` sites, or combined interrupt
depth. Thus the byte-level crosswalk narrows the source/image gap but does not
turn either 13 B or 20 B into a runtime maximum.

A source-wide scan finds exactly three active `MOV SP,#SP_VALUE` sites in the
included ASM snapshot: the `RESET_0` entry (`j7es.asm:19931–19932`), its early
initialization branch (`:4558`), and the common initialization convergence
(`:4644–4645`). `SP_VALUE` is `0xC3`; the entry clears `EAL` before the first
assignment, all paths restore the same value, and no later runtime code writes
SP. This closes dynamic stack-pointer reassignment for the pinned snapshot, not
maximum simultaneous stack depth, wrap avoidance, or profile-specific macro
expansion.

The same listing gives the source-side enable order: priority bytes are written
at `0x1A6E/0x1A71`; `INIT_S0` is called at `0x1A74` and sets `ES0` at
`0xBFF7` while `EAL=0`. Earlier, `A=0` at `0x19D2` is carried through writes
to `S0CON` and `TCON` at `0x1A19/0x1A1B`, clearing RI/TI and `IE0/IE1/TF0/TF1`
on this route; `IT1/IT0` are then set for edge-triggered external inputs.
`IEN3=0` is written at `0x1A36`. Startup clears the Timer-1 scheduler latch at
`0x2080`, loads and starts Timer 1, then sets `IEN0.0/.3/.2` (EX0/ET1/EX1) at
`0x208E..0x2092`. Before the later `CODE[0x5F00].0` COMSET/CC4EN choice, the
`0x2094..0x20A6` gate can call `SET_START_PSM`; that routine sets EAL at
`0xADB7`, creating a conditional early startup interrupt window. The
`CODE[0x5F00].0` branch then selects either a COMSET path that sets `IEN2.4`
at `0x20F7` or an alternate `CC4EN` setup; both rejoin before EX6 at `0x2129`
and the later common EAL enable at `0x212B`. The pinned reference HEX
`j7esa_reference.hex` (SHA-256
`E4BB92E8B7D09486CEFEAA3F4BCE2DF4970BAE14DBFBFA687F5561997DC8E920`) has
`12 AD AB` at `0x20A6` and `D2 AF` at `0xADB7`. Reset-started trace
`STARTUP-EAL-01` now confirms those bytes execute on the invalid-sentinel route
in the default-input C509-L profile: `F8C2=0`, `F9C2=2`, and `IDATA[0xAB]=0`
at the call gate; the first observed vector is EX0 (`0x0003`) during the helper
loop, with stack-resume PC `0xADBB`. The earlier natural reference-BIN
checkpoint `IEN0=0x9D` remains consistent with the final IEN0 enabled-bit set
but does not establish exact listing/BIN startup identity. The trace does not
capture the preceding P3.2 transition, physical event cause, checksum-mismatch
route, or compare/capture pending-state behavior on a fitted ECU.

`STARTUP-EAL-STACK-01` continues this default-input reset path without debugger
data writes. The reference BIN reaches `PC=0x08F1` with `SP=0xC7`, then
`PC=0x0900` with `SP=0xCD` after the six `IE0_0` entry pushes (PSW, ACC, B,
DPSEL, DPL, DPH). `IDATA[0xC8..0xCD]` is `C0 D7 03 00 0A F8` at that stop.
This observes 10 occupied bytes above reset `SP=0xC3` on one real startup/EX0
path (the startup LCALL frame, hardware frame, and EX0 saves); it is a path
checkpoint, not a high-water result. INI/log hashes are recorded in
`vectors.json`.

The separate reset-started probes `RESET-STACK-C04D-NATURAL-10M-CAP-01` and
`RESET-STACK-C04D-NATURAL-50M-CAP-01` use no debugger RAM/SFR/port/analog writes.
The first ends at 10,000,000 states (`PC=0xFF00ADBD`, `SP=0xC5`,
`DPTR=0xF80A`, `IDATA[0x64..0x65]=00 7F`); the extended 50,000,000-state
endpoint repeats across all 20 captured fields (`PC=0xFF002E2F`, `SP=0xC3`,
`DPTR=0xF804`, `IDATA[0x64..0x65]=58 58`). The `0xC04D` breakpoint is not
reached before either cap. These are bounded default-input endpoints, not a
continuous high-water scan or proof that the candidate is unreachable under
other routes. Measured records and hashes are in [`vectors.json`](vectors.json);
the extended probe definition is
[`probes/reset-stack-c04d-natural-50m-cap-scenario.json`](probes/reset-stack-c04d-natural-50m-cap-scenario.json).

The generated `RESET-STACK-ALL-GROWTH-50M-01` probe adds one non-halting
tracepoint to each decoded direct-call target, each post-`PUSH` instruction,
every listed vector slot and audited root entry/peak, and each post-write
instruction for the three literal `SP=0xC3` assignments. The 300 addresses are
derived from the pinned `disasm.lst` and `stack-audit.json`, whose BIN/disassembly
hashes are checked by `stack_probe_gen.py`. With reset start and no debugger
RAM/SFR/port/analog writes, Keil recorded 197,006 events across 62 reached
addresses. The maximum observed `SP` was `0xD1` at `PC=0x062C`,
`STATES=30,864,346`, after the Timer-1 handler's sixth software `PUSH`. In the
same event sequence, foreground was at `PC=0x00DFBD`, `SP=0xC9`; the Timer-1
vector entry at `0x001B` observed `SP=0xCB` after its hardware frame, followed
by six software increments through `SP=0xD1`. This is 14 bytes above the
initialized `SP=0xC3` for this bounded default-input profile. Its 50M endpoint
matches the existing control snapshot. The compact vector record stores the
event count, reached-point counts, SP extrema and full-log SHA-256; the raw Keil
log remains the event-level evidence. This scan excludes unresolved computed
jumps and does not bound compatible nesting under other inputs/builds or fitted
board behavior. The 51-byte static sum remains a conservative candidate, not a
measurement of this profile or a board safety certificate.

A second reset-started 50M all-growth run, `RESET-STACK-ALL-GROWTH-AIN0-5V-50M-01`,
used the separate Keil VTREG stimulus `AIN0=5.0 V`, without debugger writes.
Across 118,245 events at 66 reached tracepoint IDs, it independently observed
the same peak `SP=0xD1` at `PC=0x062C`, after the Timer-1 handler's sixth
software `PUSH`, at `STATES=30,513,800`. Its 20 recorded endpoint fields match
the existing AIN0 control vector exactly. This is a second bounded simulator
profile, not a calibrated battery stimulus or a global stack bound; the AIN0
signal-to-board mapping, other input/build paths, unresolved computed jumps,
nested IRQ combinations, and physical margin remain unqualified. Its compact
summary and raw-log SHA-256 are recorded in `vectors.json`.

The timed signal probe `RESET-EX6-P1.3-TIMER1-NEST-PROLOGUE-50M-01` starts at
reset, uses AIN0=5.0 V, initializes only port latch P1 to `0xFF`, and does not
seed RAM or interrupt SFRs. The P1.3 low-high signal is scheduled at Keil
`STATES=23,738,169`, matching the independent all-growth tracepoint at
`PC=0x062C` (`SP=0xCB`, `IEN1=0x60`). Keil reports `twatch(n)` as a delay of `n`
CPU states ([µVision predefined-function reference](https://www.keil.com/support/man/docs/uv4cl/uv4cl_df_predeffunct.htm)); the schedule aligns simulator runs and is not ECU wall time. At
`STATES=23,738,186` the C509-L accepts EX6 at `PC=0x006B`, `SP=0xCD`; the saved
return bytes `IDATA[0xCC..0xCD]=58 06` decode as `0x0658`, a Timer-1 branch
target from `DJNZ` at `0x0647`. After clearing the vector-entry breakpoint,
the same run reaches `PC=0x0110`, after the four EX6 register saves, at
`SP=0xD1`. Thus one simulator-timed EX6 preemption of the active Timer-1 path
reaches 14 bytes above reset `SP=0xC3`. This is not natural crank-event timing,
board wiring, an exhaustive event phase sweep, the deeper `0x06B6` call path,
or a global stack bound. The two earlier low-high timing trials instead left
`IEX6` pending while `IEN1=0x40`; EX6 was accepted at the first foreground
boundary with return address `0x2130`, not nested in Timer 1. Checkpoint values
and log hashes are preserved in `vectors.json`.

The companion `RESET-POWER-QUAL-NATURAL-50M-CAP-01` captures the same
reset/default-input endpoint with more state: `PC=0xFF002E2F`,
`IDATA[0x64..0x65]=58 58`, `XDATA[0xF804]=0x24`, `XDATA[0xF87C]=0x04`,
`R3=0x13` and `R4=0x64`. The source/image label crosswalk maps `code_4287` to
BIN `0x2E2F`; the three loop bytes are `DC FE DB` in both candidate and
reference image. In source, the voltage gate increments `F804` on the low-ADC
branch and increments `F87C` after each `0x32`-observation batch; the captured
counters are consistent with repeated power qualification, not normal
foreground admission. This profile does not qualify the simulator's default
analog value as a real battery voltage or convert the counter to wall time. The vector is in
[`vectors.json`](vectors.json), with input at
[`probes/reset-power-qual-natural-50m-scenario.json`](probes/reset-power-qual-natural-50m-scenario.json).

An alternate reset-started simulator profile sets only Keil VTREG `AIN0=5.0 V`
and runs without debugger RAM/SFR/port writes. In repeated
`RESET-TIMER-LATCH-AIN0-5V-SAMPLE-01`, the reference BIN reaches `PC=0x2130`
after 23,735,788 reported states, immediately before `CLR bit 0x48`; the
snapshot has `IDATA[0x29]=0x01`, `IDATA[0x46]=0x0B`, and `SP=0xC3`. Bytes at
`0x212D` are `30 48 FD` (`JNB bit 0x48,0x212D`), and bytes at `0x2130` are
`C2 48` (`CLR bit 0x48`). The pinned `TF1_0` source maps the timer service to
`DJNZ RAM_46`, reload `RAM_46=0x14`, then `SETB RAM_29.0`; together these data
support one natural Timer-1 latch release in this Keil VTREG profile. Repeated
50M and 500M snapshots end back at `0x212D` with `RAM_29.0` clear; the 500M run
does not reach the monitored `0xC04D` candidate. These are selected simulator
endpoints, not a physical voltage mapping, all-path reachability proof, or
continuous stack watermark. Probe inputs, repeated measurements, and hashes
are recorded in [`vectors.json`](vectors.json).

The reset-started same-session vector `RESET-TIMER-LATCH-AIN0-5V-WRITER-CONSUMER-01`
adds three matched stops without debugger data writes: `0x064F` after the
Timer-1 `SETB` has `IDATA[0x29]=1`; foreground `0x2130` before `CLR bit 0x48`
still has `1`; and `0x2132`, after the two-byte `CLR`, has `0`. Their reported
Keil `STATES` are 18,519,986; 23,735,788; and 23,735,789. The first stop's
breakpoint is removed after its snapshot to avoid a recurring ISR recapture.
This proves one simulated producer-to-clear sequence for the pinned image and
AIN0 profile only; it does not identify a physical input or provide wall time.

The full EX0 CFG function `MOD00_FN08F1` is now cross-referenced against the
pinned source and ASEM-51 V1.3 listing: all 163 conditional branch sites have
matching instruction bytes. The listing maps 157 sites to unique physical ASM
lines; four are ambiguous and two have no literal physical-line match after
macro expansion. The [crosswalk report](../_generated/source-branch-crosswalk-MOD00_FN08F1.md)
is a navigation/provenance index only: it does not establish branch behavior,
dynamic coverage, or a complete EX0 contract.

At the first early EAL point, startup has enabled UART0 `ES0` and EX0/ET1/EX1;
the conditional COMSET enable (`IEN2.4`, `0x20F7`) and EX6 (`0x2129`) occur
later in the same mainline, while EAL remains set. `STARTUP-EAL-01` observes
one EX0 entry during the live helper call and `STARTUP-EAL-STACK-01` reaches the
end of its six-save prologue at `SP=0xCD`. The debugger-forced
`STARTUP-EAL-NEST-01` additionally reaches EX0 → UART0 → Timer 1 → EX1 vectors
in order, with observed `SP=C7/CA/CC/CE`. Thus the four distinct configured
priority levels can nest in this reference-image simulator when the respective
request flags are explicitly seeded. At UART0 vector entry, the trace records
`SP=0xCA`, `IDATA[0xC8]=0xC0`, and `IDATA[0xC9..0xCA]=0x08F3`; these bytes join
the first EX0 `PUSH PSW` at `0x08F1` to the UART0 interrupt return frame. Two
single-step checkpoints through the UART vector `LJMP` and RI0 branch keep SP at
`0xCA`. EX1 briefly reaches `SP=0xCE` (11 bytes above reset `SP=0xC3`) and then
returns. Timer 1 resumes at `SP=0xCC`; its six software prologue saves reach
`SP=0xD2` (15 bytes) at `PC=0x062C`. At that later checkpoint the EX1 frame is
no longer live: depth composes the two-byte startup call, EX0 hardware frame,
one EX0 prologue save, UART0 and Timer-1 hardware frames, and six Timer-1 saves.
This is one debugger-forced reference-image path observed only through that
prologue, not natural request coincidence, physical event timing, the complete
remaining handler path, or total stack high-water; other calls, natural EAL
windows, and shared-IDATA lifetimes still have to be joined.

Three reset-started forced traces extend that specific path. At Timer-1
`PC=0x0647`, `STARTUP-EAL-CALL-01` seeds the divider/protocol gates and reaches
the `0x06B6` call with `SP=0xD2`; `LCALL` reaches `0xD8C9`/`SP=0xD4`, and the
temporary `DPSEL` save in `INIT_RSV_BUF` reaches `PC=0xBFFF`/`SP=0xD5`, or 18
bytes above reset `SP=0xC3`. At that point `IEN1=0x40` leaves EX6 disabled.
`STARTUP-EAL-EX6-01` then debugger-seeds `IRCON0=0x25` and `IEN1=0x60` with EAL
set; the simulator accepts EX6 at vector `0x006B` (`SP=0xD7`) and reaches
`PC=0x0110` after its four saves at `SP=0xDB`, 24 bytes above reset SP. This
confirms one forced combined path and the source-predicted EX6 frame in the
simulator. It does not establish natural EX6 enable/request timing, the
remainder of the handler, an overall high-water, or a fitted-board margin.

The priority relation further constrains the *shape* of any legal nested path.
For configured levels 0–3, an active level can be preempted only by a strictly
higher one: EX0 → UART0/COMSET → Timer 1/ECT1 → EX1/EX6 is the longest possible
level chain. Same-level alternatives cannot nest each other, so multiple
pending requests within one level do not add another interrupt frame before
the active handler returns. Four accepted interrupts contribute exactly four
two-byte hardware PC frames (eight bytes), independent of software saves.
The C509-L within-level polling order for the six groups is listed in
`SPEC-reset-006`; it resolves arbitration order only when same-level requests
are simultaneous and does not show that those requests occur together here.
At the early startup helper, the caller's two-byte `LCALL` remains live, so
that frame-only conditional composition would be ten bytes above reset `SP`
(`SP=0xCD`). This narrows the priority-compatible upper shape; it still does
not establish that every source is enabled/reachable at the required EAL
window or bound the additional handler/callee stack and IDATA alias lifetimes.

### Runtime ISR register-bank ownership for indirect pointers

The pinned source has only three runtime whole-byte writes selecting a
register bank: `IEX6_0` selects bank 3 (`PSW=0x18`, `j7es.asm:432–439`),
`TF1_0` selects bank 0 (`PSW=0`, `:1325–1332`), and `IE0_0` selects bank 1
(`PSW=8`, `:1835–1843`). The two startup writes of `PSW=0` occur before
interrupt enable. No other included ASM file writes the register-bank selector.

| Interrupt route | Source-side R0 behavior | Cross-context result |
|---|---|---|
| External 0, `IE0_0` | Saves/restores PSW and selects bank 1. Its indirect accesses use bank-1 R0; it does not save that register. | Enabled EX0 is the lowest priority. Higher-priority Timer 1 uses bank 0 and saves/restores bank-0 R0; EX6 uses bank 3. UART0 may preempt it but its receive/transmit path and expanded `HSP_RI0_TI0` macro do not reference R0. |
| Timer 1, `TF1_0` | Selects bank 0, pushes `RAM_0` (fixed bank-0 R0) before the body, uses register-mode R0 as the PWM compare byte and then as an indirect pointer to increment `IDATA[0xC0..0xC2]` (`j7es.asm:1788–1810`), and restores the saved byte at `:1818` before restoring PSW and `RETI`. It may re-enable global interrupts inside the body. | Preserves the interrupted bank-0 R0 while using that same physical byte as ISR scratch. This direct save/restore does not make the distinct `0xC0..0xC2` counter publication atomic. Higher-priority EX6 uses bank 3; UART/COMSET paths do not reference R0. |
| External 6, `IEX6_0` | Selects bank 3 and uses R0. `HSP_SEND_MSG` expands at `j7es.asm:777` and addresses `0xB0..0xB5`; the handler restores PSW before `RETI` but does not save bank-3 R0. | The pinned source has no other bank-3 selector. EX6 is priority 3 and does not set EAL in its handler, so bank 3 is private to this non-nesting ISR in this source snapshot. |
| UART0, `RI0_TI0_0` | Saves/restores PSW; neither the receive/transmit body (`j7es.asm:15789–15931`) nor expanded `HSP_RI0_TI0` (`j7es_hsp_m.asm:107–126`) uses R0. | Inherits the interrupted bank but leaves R0 unchanged on ordinary and HSP branches. |
| External 1, compare/capture, COMSET, and remaining vectors | `IE1_0`, `ICMP0_ICMP7_0`, `ICS_0`, and `CT1F` do not access R0; unused vector stubs return directly. | These enabled/conditional routes do not alter any bank's R0. The reference BIN's vector `0x0013` is `RETI`, unlike the source `IE1_0` route; either observed route is R0-neutral. |

The source-level stack arithmetic now distinguishes ISR entry frames from
additional synchronous calls. `TF1_0` pushes six bytes (`PSW`, `ACC`, `B`,
`DPL`, `DPH`, bank-0 `R0`), in addition to the C509's two-byte interrupt
return frame. On the conditional route at listing address `0x06B6`, EAL has
already been re-enabled; `LCALL code_E3DC` retains its two-byte return address,
and `code_E3DC` tail-jumps to `INIT_RSV_BUF`, which temporarily pushes `DPSEL`.
That Timer-1 call path reaches 11 occupied stack bytes (`SP=0xCE` from the
initialized `0xC3`) before returning from `INIT_RSV_BUF`. It is a separate
source-derived path floor; the forced four-level trace reaches 15 bytes by a
different composition and stops before this later call. Neither result proves
the total maximum with nested interrupts or their joint reachability. The
8-byte figures for the listed EAL-masked windows
are the six entry saves plus the hardware frame; they do not include the
separately stated call-path extension. Do not add the same entry frame twice
when combining bounds.

At the Timer-1 path's enabled-interrupt point, priority level 3 EX6 may
preempt level 2 Timer 1 if an enabled EX6 request is pending. `IEX6_0` adds
four explicit saves (`PSW`, `ACC`, `B`, `DPSEL`) and the two-byte hardware
frame. If it arrives after the `DPSEL` push in `INIT_RSV_BUF`, the combined
source-level occupancy is 17 bytes from the reset `SP=0xC3` (`SP=0xD4`). EX6
does not re-enable EAL, so this branch does not nest another enabled ISR.
This is a priority- and instruction-consistent conditional path, not evidence
that the event occurs naturally in the reference BIN, nor a complete stack
maximum; the interrupted foreground depth and other nested/call paths remain
to be composed.

The combined forced trace `STARTUP-EAL-EX6-01` now observes this EX6 prologue
after the live startup, EX0/UART0/Timer-1 cascade, Timer-1 call frame, and
`DPSEL` save: `SP=0xD7` at EX6 vector entry and `SP=0xDB` after four software
saves. The measurement is conditional on debugger-enabling EX6 and setting its
request at `PC=0xBFFF`; reset-started Timer 1 had EX6 disabled at `0x06B6`.
Therefore 24 bytes is an observed forced-path depth, not a natural or global
stack bound. No deeper interrupt is added by the EX6 handler itself because it
does not re-enable EAL.

`STARTUP-EAL-EX6-02` follows reset startup through `PC=0x212B` without debugger
changes to `IEN1`; the reference image has `IEN1=0x60` there, so EX6 is already
enabled before the instruction that sets common `EAL`. The trace then seeds the
Timer-1 request/branch gates, reaches the `0x06B6` call and `INIT_RSV_BUF`, and
sets `IRCON0=0x65` at `PC=0xBFFF` to preserve existing flags while forcing
`IEX6`. The simulator accepts EX6 at `0x006B` with `SP=0xD0` and reaches
`PC=0x0110`, `SP=0xD4` after four saves (17 bytes above reset `SP=0xC3`). Thus
EX6 enable at the later startup checkpoint is image-observed, whereas timer
admission gates and the pending EX6 request remain debugger-forced. This is a
shallower path than the artificial enable/request trace at 24 bytes and does
not prove natural event coincidence, complete ISR depth, or global high-water.

The pinned source body/chunk for `IEX6_0` (`j7es.asm:402..1318`) contains
exactly four `PUSH` instructions (`PSW`, `ACC`, `B`, `DPSEL`) and their
four reverse-order `POP` instructions; it has no `LCALL/ACALL` and does not
set `EAL`. Its local stack contribution is therefore exactly six bytes per
accepted EX6 entry: the two-byte hardware PC frame plus four software saves,
with no source-level call frame or higher-priority nesting from this handler.
This closes the EX6 handler's own source stack contract, not caller/foreground
composition, earlier nested frames, other handler paths, or global high-water.

### Emitted global-interrupt state writers

A machine-row scan of the hash-pinned ASEM listing recorded in `SPEC.md` finds
28 emitted `SETB EAL` instructions in this single build profile. Thirteen are
inside the two counted interrupt-handler spans: Timer 1 at `0x0645`, `0x0873`,
and `0x08B0`; EX0 at `0x0CC6`, `0x161B`, `0x163E`, `0x1661`, `0x1684`, `0x16FE`,
`0x1806`, `0x182A`, `0x184E`, and `0x1872`. Startup enables global interrupts
at `0x212B`. The remaining fourteen emitted sites are `0x2218`, `0x22E3`,
`0x2330`, `0x30EE`, `0x3DED`, `0x3F15`, `0x4A69`, `0xAB86`, `0xAD21`, `0xAD6F`,
`0xADB7`, `0xB29D`, `0xB58A`, and `0xB67E`.

Two additional sets target the same bit by its alias: `SETB IEN0.7` at `0xE12B`
and `0xE460`, each paired with `CLR IEN0.7` at `0xE124` and `0xE459`. The listing
has 32 `CLR EAL` sites at `0x062C`, `0x0860`, `0x089A`, `0x0CBF`, `0x1615`,
`0x1638`, `0x165B`, `0x167E`, `0x16F8`, `0x1800`, `0x1824`, `0x1848`, `0x186C`,
`0x18E4`, `0x197A`, `0x2212`, `0x22DD`, `0x232A`, `0x2DB8`, `0x30E1`, `0x3DE6`,
`0x3F09`, `0x45F1`, `0x4A5C`, `0xAB7E`, `0xAD1A`, `0xAD5F`, `0xB299`, `0xB580`,
`0xB674`, `0xDD89`, and `0xDF24`; including the two alias clears there are 34
constant clears. `ReadByteDS2401` saves EAL into `PSW.1` at `0xDD7E`, clears it
at `0xDD89`, then restores the saved bit using `MOV EAL,C` at `0xDDA3`. The
instruction scan found no byte-wide write to `IEN0`/`IE` in this expansion.

This closes the direct writer-instruction census for that exact expansion, not
runtime reachability, state restoration through all callers, each site's
enclosing caller depth, or legal pending-source nesting. Those still need to be
joined with the call graph and priority/enable state before any total stack bound
can be claimed.

### First instruction after interrupt-enable writes

The C509-L manual's interrupt-polling rule (§7.4) blocks vectoring during a
write to `IEN0` and requires at least one further instruction to execute before
the pending interrupt is accepted. The address+length crosswalk for this
listing resolves that first instruction for all 30 constant global-enable sets
(`SETB EAL` and its `SETB IEN0.7` alias) and the saved-state restore at
`0xDDA3` (`MOV EAL,C`):

| Enable write site(s) | First instruction after the write |
|---|---|
| Timer 1: `0x0645`, `0x0873`, `0x08B0` | `0x0647 DJNZ RAM_46,code_5E4`; `0x0875 MOV A,B`; `0x08B2 JB Hardware.1,code_pwm` respectively |
| EX0: `0x0CC6` | `0x0CC8 MOV MD0,A` |
| EX0: `0x161B`, `0x163E`, `0x1661`, `0x1684`, `0x16FE`, `0x1806`, `0x182A`, `0x184E`, `0x1872` | `MOV A,CCL1` at the immediately following address for each site |
| Common startup: `0x212B` | `0x212D JNB RAM_29.0,code_2CDE` |
| Other `SETB EAL`: `0x2218`, `0x22E3`, `0x2330`, `0x30EE`, `0x3DED`, `0x3F15`, `0x4A69`, `0xAB86`, `0xAD21`, `0xAD6F`, `0xADB7`, `0xB29D`, `0xB58A`, `0xB67E` | Respectively: `MOV DPTR,#6088h`; `MOV A,R2`; `MOV A,R2`; `MOV A,CCL1`; `MOV DPTR,#0F9A0h`; `INC R0`; `RET`; `MOV DPTR,#0FF43h`; `MOV DPTR,#0F9C1h`; `SETB WDT`; `SETB WDT`; `JNC code_B125`; `MOV A,B`; `MOV A,B` |
| Alias sets: `0xE12B`, `0xE460` (`SETB IEN0.7`) | `MOV MD0,R0` at the immediately following address for each site |
| Saved-state restore: `0xDDA3` (`MOV EAL,C`) | `0xDDA5 MOV C,ACC.7` |

None of these first post-write instructions is a `PUSH` or `LCALL`. This rules
out an *additional* stack frame created by the mandatory one-instruction
acceptance delay itself; it does not remove caller frames already live at the
enable site, nor bound stack use later in the enabled interval. At `0xADB7`, the
following `SETB WDT` is consistent with the reset-started EX0 trace's interrupted
PC `0xADBB`. This is an instruction-order result for the pinned expansion, not a
nesting or high-water proof.

The address spans from each interrupt-handler enable write to its next `CLR EAL`
or `RETI` were also scanned for direct stack-growing instructions. Counts below
are machine-code call sites in the contiguous span, not calls proven to execute
on one path; conditional branches can skip sites. The direct callee bodies for
the EX0 and Timer-1 sites are now separately cross-checked below; interrupt
nesting and whole-handler live depth remain to be composed.

| Handler span with `EAL=1` | `LCALL`/`ACALL` sites | Direct `PUSH` sites in span |
|---|---:|---:|
| Timer 1 `0x0645..0x0860` | 1 (`0x06B6`) | 0 |
| Timer 1 `0x0873..0x089A` | 0 | 0 |
| Timer 1 `0x08B0..0x08F0` | 0 | 0 |
| EX0 `0x0CC6..0x1615` | 83 | 0 |
| EX0 `0x161B..0x1638` | 0 | 0 |
| EX0 `0x163E..0x165B` | 0 | 0 |
| EX0 `0x1661..0x167E` | 0 | 0 |
| EX0 `0x1684..0x16F8` | 2 | 0 |
| EX0 `0x16FE..0x1800` | 6 | 0 |
| EX0 `0x1806..0x1824` | 0 | 0 |
| EX0 `0x182A..0x1848` | 0 | 0 |
| EX0 `0x184E..0x186C` | 0 | 0 |
| EX0 `0x1872..0x18E3` | 1 (`0x18C1`) | 0 |

The EX0 span's 83 machine-call sites consist of 81 lines rendered by ASEM as
`lcall` and two rendered as `call` (`0x0FB9` and `0x0FC1`); all encode opcode
`0x12` (`LCALL`). The distinct EX0 direct targets are `ABS_ACC`,
`ADD_R0R1_R2R3`, `CALC_DAD_ADD_FIELD`, `code_AD70`, `code_ADA2`,
`DIV_R0R1_2`, `DIV_R0R1_4`, `DIV_R0R1_8`, `GET_2D_INTERPOLATION`,
`GET_2D_VALUE`, `GET_3D_RAM_VALUE`, `GET_3D_VALUE`, `MIN_R1R0_R3R2`,
`MUL_ABSR0R1_B`, `MUL_R0R1_2`, `MUL_R0R1_B`, and `SUB_R0R1_R2R3`.

| Direct target | Sites in `0x0CC6..0x1615` |
|---|---:|
| `ABS_ACC` | 1 |
| `ADD_R0R1_R2R3` | 12 |
| `CALC_DAD_ADD_FIELD` | 1 |
| `code_AD70` | 6 |
| `code_ADA2` | 2 |
| `DIV_R0R1_2` | 2 |
| `DIV_R0R1_4` | 1 |
| `DIV_R0R1_8` | 2 |
| `GET_2D_INTERPOLATION` | 3 |
| `GET_2D_VALUE` | 1 |
| `GET_3D_RAM_VALUE` | 1 |
| `GET_3D_VALUE` | 3 |
| `MIN_R1R0_R3R2` | 1 |
| `MUL_ABSR0R1_B` | 1 |
| `MUL_R0R1_2` | 4 |
| `MUL_R0R1_B` | 31 |
| `SUB_R0R1_R2R3` | 11 |
| **Total** | **83** |

In the pinned listing, these callees are leaves except `CALC_DAD_ADD_FIELD`,
which has five alternative calls to leaf `MUL_R0R1_B` and no direct `PUSH`.
Thus its maximum synchronous call growth from an EX0 call site is four bytes
(two nested return addresses), added to the stack already live at that call
site; this is a local callee-chain bound, not a bound on compatible interrupt
nesting or total high-water.

The Timer-1 call at `0x06B6` targets `code_E3DC`, which tail-jumps to
`INIT_RSV_BUF`. That routine pushes `DPSEL` once and returns through the
existing `LCALL` frame, for three bytes of local synchronous stack growth on
top of the Timer-1 entry frame.
Neither local result includes a higher-priority interrupt arriving during the
enabled interval, nor proves that any particular branch is naturally reached.

### Routine-body EAL paths at `0x3DED` and `0x3F15`

The preceding foreground enable at `0x3DED` remains active through the
post-enable segment `0x3DEF..0x3F09`. Its 155 emitted instruction rows have
forward branch targets within the segment, four direct call sites
(`0x3E0C`, `0x3E1A`, `0x3E4D`, `0x3E6B`), no direct `PUSH`, and the closing
`CLR EAL` at `0x3F09`. The callees `GET_3D_VALUE`, `DIV_R0R1_2`,
`MUL_R0R1_B`, and `code_AD03` are leaf routines in this pinned source: none
contains another call or push. Thus each call contributes at most its own
two-byte return address, not a sum of four simultaneously live frames. This
is only the synchronous local call-depth result; interrupts can arrive while
EAL is enabled, and their nested frames are not included.

The `SETB EAL` at `0x3F15` is inside a repeated calculation path, not a short
standalone critical section. After the enable, `INC R0` and `CJNE R0,#90h`
branch through `0x3F1D` (`LJMP code_5234`) back to `0x3E88` while the row count
is incomplete. All branch labels in that loop resolve inside `0x3E88..0x3F09`;
that emitted interval contains 77 instruction rows, with 59–73 executed
instructions on its forward-only paths through `CLR EAL` at `0x3F09`. It has
no direct `LCALL`, `ACALL`, or `PUSH`. `R0` starts at `0x80` (`0x3E86`) and
advances by four for each four-byte write group, so the loop processes four
groups before reaching `0x90`. For each of the three nonterminal groups, the
EAL-enabled route from `0x3F15` through `0x3F1D` and back to `0x3F09` executes
62–76 instructions and adds no direct synchronous call/save bytes. These are
instruction counts, not C509 state cycles or wall time; pending interrupts and
the foreground caller remain live concerns.

After the fourth write group, when `R0` reaches `0x90`, the branch falls through
to `0x3F20` with EAL still set and enters the continuation. Do not treat the
next numerically located `CLR EAL` at `0x45F1` as the only possible boundary:
a hash-pinned listing CFG pass now finds a second possible first-clear site at
`0x2212`. Calls were modeled as returning and their bodies were not traversed,
so this pass narrows the route without proving call termination, callee stack
effects, natural reachability, or interrupt composition.

### Reset-started observation of the `0x3F15` loop

Scenario `tools/spec-extract/examples/eal-routine-loop-3f15.json` runs the
reference BIN from reset with configured `fOSC=16 MHz` and no debugger data
writes. The accepted Keil project explicitly contains `CLOCK(16000000)`; its
SHA-256 is recorded in the linked vector. Keil CLI (`-j0 -d -tSimulator`)
reached all four `0x3F15` checkpoints and the `0x3F20` exit checkpoint; all
five expected-PC and state snapshots matched. An earlier stored trace pointed
at a 12-MHz project despite the scenario metadata; this corrected 16-MHz run
supersedes that provenance, with identical observed checkpoints. The reference
BIN SHA-256 is
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`; the
project, INI and log hashes and complete observations are preserved by
`RESET-EAL-ROUTINE-3F15-01` in `vectors.json` and
`../_generated/eal-routine-3f15-vectors.generated.json`.

| Checkpoint | Keil STATES | `SP` | `IEN0` | `R0` | State of `IDATA[0x80..0x8F]` |
|---|---:|---:|---:|---:|---|
| 1: `0x3F15` | 23,737,726 | `0xC3` | `0x1D` | `0x83` | `2D CB 2F F5`, remainder zero |
| 2: `0x3F15` | 23,737,830 | `0xC3` | `0x1D` | `0x87` | first two four-byte groups written |
| 3: `0x3F15` | 23,737,933 | `0xC3` | `0x1D` | `0x8B` | first three groups written |
| 4: `0x3F15` | 23,738,037 | `0xC3` | `0x1D` | `0x8F` | all four groups written |
| Exit: `0x3F20` | 23,738,043 | `0xC3` | `0x9D` | `0x90` | `2D CB 2F F5 0F CB 11 F5` repeated twice |

The four loop rows are therefore observed in natural reset order; approximate
Keil-state deltas between successive enable sites are `104`, `103`, and `104`.
`SP` never rises above its initialized `0xC3` in this trace. It closes natural
reachability and local loop stack growth only, not the aggregate stack bound.

### Debugger-forced EX0 during the routine-body EAL window

`RESET-EAL-ROUTINE-EX0-NEST-01` repeats the same reset-started route on the
project with `CLOCK(16000000)`, then writes `TCON=0x47` after observing
`TCON=0x45` at the first `0x3F15` checkpoint. Relative to that measured value,
the debugger action changes only pending flag `IE0`; it does not seed `PC`,
`SP`, interrupt priorities, or the saved return address. Keil then reaches
EX0 vector `0x0003`, handler `0x08F1`, prologue end `0x0900`, and the next
`0x3F15` checkpoint after `RETI`; all six expected state snapshots match.

At vector entry, `SP` advances from `0xC3` to `0xC5` and stack bytes
`I:0xC4..0xC5 = 0x18,0x3F` encode return address `0x3F18`. The handler prologue
raises `SP` to `0xCB`, six additional bytes; the observed peak for this single
forced EX0 route is therefore eight bytes above the initialized `0xC3`.
`RETI` returns to the routine with `SP=0xC3` and `IEN0=0x1D`. This is a
simulator test with a debugger-written pending flag, not evidence that this
interrupt is naturally generated in that window, nor a nested-ISR or aggregate
stack-high-water bound. Full snapshots and project/trace hashes are linked by
`RESET-EAL-ROUTINE-EX0-NEST-01` in `vectors.json` and
`../_generated/eal-routine-ex0-nest-vectors.generated.json`.

### Completion-route census from `0x3F20`

The input is the ASEM-51 V1.3 listing
`C:\OpenJ7RefSimProbe\asem-source-audit-20261028\j7es.lst`, SHA-256
`D8D7B2E208DD212C9126FA2FCFF742B431ED0529F9D690009427ABA30E60336D`.
The parser includes both ordinary listing rows and macro-expanded rows (the
latter use listing prefixes such as `7459+ 2`); omitting those rows creates
false control-flow gaps. From `0x3F20`, an intraprocedural may-reachability pass
finds 1,049 unique instruction addresses on routes stopping at a first-clear
site, with possible first `CLR EAL` sites at `0x2212` and `0x45F1`. It resolves
the direct branches in the listing and treats each `LCALL`/`ACALL` as a return edge; it
does not follow callee instructions or model indirect control transfers.

Within that caller-only graph there are 33 direct call sites, five `PUSH`
sites, and five `POP` sites. The path-state pass finds at most two bytes of local
explicit saves (at `0x4522`) and at most one outstanding two-byte caller return
frame (at `0x3F66`); no modeled path overlaps an in-body save with an outstanding
call frame, and no modeled `POP` underflows. These are disjoint caller-side
observations, not a combined stack bound: callees, inherited frames, interrupts,
and paths outside this listing profile remain excluded. The separate 20-byte
conservative direct-call estimate is not replaced by, nor added to, these local
figures.

One reachable call, `LCALL DIAG_SSM` at `0x43D1`, enters the source routine that
temporarily executes `CLR EAL` then `SETB EAL` while sampling the pending flag
`RAM_27.7`; the routine reenables EAL before its return. This identifies an
additional brief mask/re-enable point on the completion continuation, but does
not establish that its condition is naturally reached or bound the interval
against interrupts. The two possible first-clear sites and this callee window
are retained as separate CFG facts; neither is a cycle, deadline, or whole-stack
result.

The direct callee depth for the counted EX0 and Timer-1 sites is now bounded for
this listing profile. Remaining stack work is to establish live depth at every
eligible enable point, compatible interrupt nesting, caller/startup overlap,
macro-profile variation, and upper-IDATA lifetimes. Other enabled spans add no
direct call or push before their next mask/return. The 83 EX0 sites are not
claimed to execute in one pass, and the aggregate stack bound remains open.

This closes the register-bank/ISR-preservation subquestion for indirect-pointer
setup/use in the pinned source configuration: foreground code uses bank 0, EX0
uses bank 1, EX6 uses bank 3, and Timer 1 explicitly preserves bank-0 R0. The
source-local indirect-writer result above is therefore not defeated by an ISR
changing the active pointer register. This is a static source result, not an
assertion that the pinned source produced the reference BIN. Ordinary call
reachability, macro-expanded lifetime/stack bounds for other build profiles,
data-table variability, the remaining shared-state readers/writers, and natural
BIN reachability remain open.

## Direct-IDATA operand census at the stack boundary

A complementary comment-stripped scan of all 22 pinned `.asm` files checked
13,040 instruction rows for numeric operands that address direct data memory.
It found no such operand in `0xC4..0xFF`. Immediate literals, branch/call
targets, and `DB` table contents were excluded from this direct-data test. The
only source `EQU` value in this numeric range is
`RAM_CAPTURE_HI_ADDR=0xFE`; its sole instruction use loads it immediately into
`DPH` to form an XDATA address, so it is not an IDATA alias. `SP` is separately
assigned only the value `0xC3` at the three reset sites already listed above.

Combined with the 122-site `@R0/@R1` crosswalk, all runtime indirect-IDATA
targets in this pinned source resolve below the initial stack pointer. The
only intentional traversal of `0xC4..0xFF` is the startup clear loop; it runs
with `EAL=0` and contains no call or push before runtime stack use. This closes
the source-side question of ordinary data aliases into the active stack window
for this snapshot. It does not identify the reference BIN's source build, add
an emulator-observed maximum, or prove the live CALL/PUSH/interrupt high-water;
the 67-byte and 108-byte compositions remain unqualified bounds.

The address census is now reproducible through
[`source_indirect_audit.py`](../../../tools/spec-extract/source_indirect_audit.py);
its machine-readable and rendered results are
[`source-indirect-idata-audit.json`](../_generated/source-indirect-idata-audit.json)
and [`.md`](../_generated/source-indirect-idata-audit.md). It enumerates all
122 active `@R0/@R1` sites in the 22-file closure: 87 targets follow from a
same-block immediate load plus byte-sized `INC`/`DEC`, and 35 require explicit
reviewed source-flow ranges. No site remains unresolved. The one stack-window
overlap is the startup zero-fill at `j7es.asm:4665`; it executes with EAL clear
before runtime stack use. The audit keeps `MOVX @Ri` in XDATA and pins input
source hashes. Its overrides are explicit evidence-bearing judgments, not
automatically inferred runtime ranges; the output does not prove natural BIN
reachability, IDATA lifetimes, or a stack high-water.

The complementary
[`source_indirect_owner_audit.py`](../../../tools/spec-extract/source_indirect_owner_audit.py)
matches non-macro sites by active source-label context and full instruction,
then requires ASEM-candidate and raw reference-BIN byte equality before
reporting a CFG owner. Macro sites are mapped only when the complete ordered
instruction body matches an active ASEM expansion. For the same 122-site
census, 120 sites have a unique function owner, including all 12 indirect
operands from the single active HSP macro expansion. One site at
`j7es.asm:14012` has two overlapping reset-root CFG candidates (`0xB553`), and
`j7es.asm:17685` is byte-verified at `0xD487` but has no owner in the current
CFG. The direct named-RAM audit has two further ownerless sites:
`j7es.asm:15232` (`RAM_51`, `0xC03D`) in `SET_RPL_XRAM_`, and
`j7es.asm:17697` (`RAM_51`, `0xD495`) in the same `code_DEBF` response helper.
The pinned source contains no active direct call-site for `SET_RPL_XRAM_` or
`code_DEBF`; the `code_DEBF` xref text is an assembler comment, not a call.
The four sites are byte-verified at their candidate/reference offsets. The
`0xB553` store has two candidate CFG function owners, both in the reset root;
the other three sites have no owner in the current root CFG. A dedicated
helper-boundary audit source/BIN-matches `SET_RPL_XRAM_` and `code_DEBF`, finds
no direct caller, numeric entry, computed `JMP @A+DPTR`, or valid
instruction-boundary transfer into either helper, and identifies the apparent
offset-scan transfers as operand bytes. These helper sites are therefore
excluded from the pinned source/reference-image profile's normative runtime
dataflow; retain the raw sites and caveat for other images or non-source entry
mechanisms. This does not resolve unrelated shared-byte lifetimes or natural
event ordering. Their audit status is summarized in `OQ-RESET-008`. The generated
[`source-indirect-owner-audit.json`](../_generated/source-indirect-owner-audit.json)
and [`.md`](../_generated/source-indirect-owner-audit.md) record per-site
function and reset/interrupt-root candidates. Root totals count site/context
associations, not unique sites; the one ambiguous site may contribute to more
than one function. This associates the mapped sites with reset (83), EX0 (2),
Timer 1 (11), and EX6 (25) root contexts. These owner links do not prove actual
calls, temporal overlap, a live data lifetime, or natural execution of the
reference BIN. The two ownerless direct-RAM references above are counted
separately by `source-ram-owner-audit`; they are not additional `@R0/@R1` sites.

The same report initially showed 37 IDATA bytes with cross-root reader/writer
pairs. Review identified two classes that do not represent runtime data
handoffs: the two startup zero-fill loops (`code_25F2`/`code_25F8`) and the
generic `SET_RPL_RAM_PTR` response serializer (`code_C2AD`), whose source list
selects an address to copy into a reply. The owner audit now tags these sites
separately and excludes them from the runtime handoff cross-product while
retaining them in the per-site index. This leaves 23 address candidates:
reset-write/EX6-read at `0x80..0x8F`, mixed-root accesses at `0x91..0x92`,
reset-write/Timer-1-read at `0xA8`, reset-init-write/EX6-read at `0xB5`, and
Timer-1-write/reset-read at `0xC0..0xC2`. These are still candidates derived
from access roles and root membership, not a count of open conflicts or proof
of natural reachability. Source lifecycle analysis now resolves the `0xB5`
candidate: startup copies `CODE[0x5F30]` before EX6 is enabled, and the EX6
telemetry path reads it as a threshold; `FLAGS_INIT` refreshes the same byte
from foreground. Its byte coherence/lifetime is closed for the pinned profile.
The `0x80..0x8F` lifecycle is now also source-resolved: the foreground producer
publishes each four-byte row with EAL masked, and the EX6 consumer reads one
selected row after that critical section. The exact sequence at ASEM
`PC=0x3F09..0x3F15` matches the reference BIN; the 16-byte array is not one
atomic transaction. The `0xC0..0xC2` writer/consumer boundary is separately
defined as independent Timer-1 byte increments and foreground per-byte `XCH`
snapshots in `SPEC-reset-005/007`. The broader upper-IDATA lifecycle gap in
this inventory is now `0x91..0x92`: their protocol/response state transitions
still need a complete producer, consumer, reset, and recovery crosswalk.
For `0xA8`, ordinary-response producer-before-consumer ordering is source-
resolved in the addendum below and in `OQ-RESET-008`; remaining questions are
which command/value naturally selects each divisor and how HSP/cleanup and
physical UART behavior interact with that ordinary path. See
[`SPEC-reset-007`](SPEC.md) for the source/BIN lifetime contracts and
[`SPEC-diagnostics-007`](../diagnostics/SPEC.md) for the `0xB5` threshold
consumer; physical scale and natural HSP activation remain open.

## Timer 1 secondary foreground flag

The pinned listing explicitly references bit `0x3F` as `RAM_27.7`, equivalent
to `IDATA[0x27].7`. In the Timer-1 path, `RAM_67` at `0x077D..0x0782` gates
entry to the `USSM−PSM` comparison at `0x0784`: it is decremented, and control
returns early only if the decremented value remains nonzero. At zero, the
comparison clamps signed overflow to `0x7F` or `0x80` and reaches
`SETB RAM_27.7` at `0x07B6` for a nonzero result.
The foreground sequence at `0xB299..0xB2A1` masks `EAL` around the bit sample,
transfers it to carry, reenables interrupts, then conditionally clears the bit.
This is not `MOD02_VAR07` / bit `0x48` (`IDATA[0x29].0`), the scheduler-release
latch.

The reset-root caller reaches `DIAG_SSM` at BIN PC `0x43D1` only when
`RAM_29.1=0` and `CODE[0x5F00].0=0`. The callee then requires
`CODE[0x5FEE] < RAM_4B`, `RAM_2A.6=1`, and not `(P6.7=1 AND P6.6=1)`.
In the pinned reference BIN, `CODE[0x5F00]=0x16`, `CODE[0x5FEE]=0x6D`, and
`CODE[0x5FB7]=0x0A`; startup clears `XDATA[0xF9CE]`. When an inner gate fails,
the routine resets that counter and clears status bit `XDATA[0xF9C2].4`, but
does not consume `RAM_27.7`. On a qualifying call with the sampled bit set, it
clears the latch, increments `XDATA[0xF9CE]` modulo 256, and sets status bit
`.4` when the resulting count is at least ten. A successful below-threshold
call does not clear `.4`; the gate-failing branch does. This is the local
`DIAG_SSM` lifecycle only: other `XDATA[0xF9C2]` writers are not collapsed into
this contract.

There is no critical section spanning the sample and clear: raw BIN bytes are
`C2 AF` (`CLR EAL`) at `0xB299`, `A2 3F` (`MOV C,bit`) at `0xB29B`, `D2 AF`
(`SETB EAL`) at `0xB29D`, then `C2 3F` (`CLR bit`) at `0xB2A1` on the taken
route. `TIMER1-08` forces the Timer-1 publisher at `0x07B6` between the sample
and clear and observes the new set erased by the later foreground clear. This
proves that local interleave in the simulator; it is not evidence of its
natural cadence or of physical output behavior.

`TIMER1-07` replays the foreground sample/clear window with the prior bit set,
`TF1` pending, `EAL` masked, and `USSM/PSM=1/0`. Its step sequence proves that
Timer 1 vectors after `JNC` at `0xB29F` and returns to the foreground `CLR` at
`0xB2A1`; because the flag began set, this trace cannot prove a new ISR set.
`TIMER1-08` adds a diagnostic-only debugger clear at vector `0x001B` to
distinguish the later publisher: with `RAM_67=0`, the simulator reaches
`0x07B6` while the bit is clear, executes `SETB`, returns to `0xB2A1` with it
set, then the foreground clears it. This is evidence for a local lost-update
interleaving, not a naturally occurring debugger clear. Forced PC and RAM
state, the countdown bypass, natural branch/call reachability, event frequency,
physical latency, full stack context, and downstream flag purpose remain
unqualified.

### Timer-1 scheduler latch owner crosswalk (`MOD02_VAR07`)

The active source has five direct references to the scheduler bit `RAM_29.0`
(bit address `0x48`, `IDATA[0x29].0`) and three to its divider `RAM_46`:

| Source site | Access | Owner/order |
|---|---|---|
| `j7es.asm:5650–5654` | Write `RAM_46=0x14`, clear `RAM_29.0`, load `TL1=0xCB`/`TH1=0xFA`, set `TR1`. Общая конфигурация задаёт `TMOD=0x15`, `PRSC=0xD5`. | Startup prepares the 20-hit divider and removes a stale pending request before enabling `ET1`; global interrupts are enabled later in common setup. Initial load `0xFACB` is 1,333 timer counts to overflow. |
| `j7es.asm:1334–1352` | Stop Timer 1; if `TH1=0`, add `0xCB` to current `TL1` and carry to `0xFA`; if `TH1!=0`, force `TL1=0xFF` before that addition. Restart timer, then `DJNZ RAM_46`; on zero reload `0x14` and set `RAM_29.0`. | The zero-high-byte route preserves the low-byte residual at overflow. The nonzero-high-byte route yields base reload `0xFBCA` (1,078 counts). Timer-1 ISR is the only runtime setter and emits one pending bit every 20 serviced hits. A set bit does not count further expiries. |
| `j7es.asm:1354–1358` | On divider rollover, read `RAM_4A`; skip zero, otherwise increment and skip the store if the increment wraps to zero. | This leaves zero unchanged and saturates `0xFF`; each stored increment follows one group of 20 serviced Timer-1 hits. `SPEC-reset-005` derives the conditional nominal count scale; physical elapsed-time units are not assigned. |
| `j7es.asm:5785–5786` | Mainline waits while the bit is clear, then clears it. | This is the scheduler admission point. Test and clear are adjacent but not atomic; an intervening Timer-1 set is merged into the pass being entered. |
| `j7es.asm:12316–12322` | Read `XDATA[0xF9C2]`, clear its bit 0, conditionally restore bit 0 from `RAM_29.0`, write the byte back. | Ordinary-tail mirror only; this path does not clear the scheduler latch. If Timer 1 sets the latch after the branch sampled it, the XDATA mirror may lag one pass, but the pending latch remains set for the next wait. |

The nominal Timer-1 scale follows the C509-L clock path, not the simulator's
`STATES`: the manual gives Timer 0/1 a base input of `fOSC/6` and `PRSC`
`T1P1:T1P0=01` a further divide-by-2. With the user-confirmed family nominal
`fOSC=16 MHz`, one Timer-1 count is therefore `0.75 µs`. Startup load
`0xFACB` is 1,333 counts to overflow (`999.75 µs` of running-counter time).
On the normal `TH1=0` ISR route, if `r` counts elapse after overflow before
the timer is stopped, adding that residual to the `0xFACB` reload leaves
`1,333-r` counts after restart; active counting remains phase-compensated.
Timer 1 is stopped only from `CLR TR1` through `SETB TR1` in the reload update;
the remainder of the ISR runs with the timer started. Using the C500 instruction
cycle table, counting from completion of `CLR TR1` through completion of
`SETB TR1`, gives 10 machine cycles on the normal `TH1=0` route:
`MOV A,TH1` (1) + taken `JZ` (2) + the seven shared instructions through
`SETB TR1` (7). The `TH1!=0` recovery route adds `MOV TL1,#0FFh` (2) after
the non-taken `JZ`, for 12 cycles total. At the family nominal these spans are
3.75 µs and 4.5 µs of CPU time, respectively. They bound the source instruction
sequence only; they are not measurements of timer/prescaler phase,
interrupt-entry latency, or the complete release interval. Thus this arithmetic
does not establish wall-time cadence: from startup through the twentieth
overflow, the nominal active-count budget is `19.995 ms`, while wall time also
includes the stopped reload windows; the latch is published later within the
twentieth ISR. An overflow that becomes pending while an ISR/priority window
delays Timer-1 admission can be serviced later and select the `TH1!=0` recovery
route. Its base `0xFBCA` is 1,078 counts (`808.5 µs`) from the next
restart, not a complete scheduler period. The clock derivation is documented
in `SPEC-reset-005`; individual oscillator tolerance and the total
event-to-event wall-time on an ECU remain unmeasured. Instruction timings are
from the [Infineon C500 Architecture and Instruction Set manual, Table 4-3](https://www.keil.com/dd/docs/datashts/infineon/c500_aism.pdf);
timer-clock derivation is from the [C509-L User's Manual, §§6.2.1 and 6.2.3](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf).

At that same 20-hit divider rollover, `RAM_4A` is unchanged at zero, increments
when nonzero, and saturates at `0xFF`. Its Launch-limit consumer selects
`floor(RAM_4A/8)`, so the index is quantized in eight-count buckets. A complete
bucket is nominally `159.96 ms` of active timer count on the repeated
phase-preserving `TH1=0` path; it is not a wall-time duration or a calibrated
physical time unit. The initial counter value and late-entry/ISR-stopped time
affect when the next bucket boundary occurs.

The source xref scan finds no other active direct reader/writer for this latch
or divider; a commented-out `RAM_29.0` expression is not executable. This
closes their direct source ownership for the pinned snapshot, not natural
reference-BIN reachability, timer elapsed-time bounds, the exact coalescing rate
under load, or the other shared state touched by the pass.

### Bit-level and whole-byte alias audit for `IDATA[0x26]`

The generated source-operand census contains 36 named `RAM_26.n` references:
34 direct operands and two macro-template operands. All 36 map to distinct
reference-BIN instruction PCs with matching bytes; no source or decoded direct
instruction accesses `IDATA[0x26]` as a whole byte. The indirect-IDATA audit
contains two ranges covering `0x26`: the reset clear at `j7es.asm:4658` writes
zero through `0x01..0x2C`, and `SET_RPL_RAM_PTR` at `:15338` reads through a
data pointer. Its six pinned-BIN zero-terminated selection lists at
`0xBB7B`, `0xBBAA`, `0xBBCE`, `0xBB1E`, `0xBB63`, and `0xBAD0` contain no
`0x26` byte. Therefore the startup clear is the only identified whole-byte or
indirect access to this storage cell in the pinned profile. It establishes
zero initialization without collapsing the eight independent bit-level
runtime roles or proving their natural lifetimes.

### Bit-level source crosswalk for `IDATA[0x29]`

The generated direct-operand census for the 22 pinned ASM inputs contains 65
named references to `RAM_29.n`: 44 reads and 21 writes. The byte is
bit-addressable at `0x48..0x4F`. The complete direct bit-reference inventory is:

| Bit / address | Direct writes (source lines) | Direct reads (source lines) | What the source proves |
|---|---|---|---|
| `RAM_29.0` / `0x48` | `j7es.asm:1352, 5651, 5786` | `j7es.asm:5785, 12319` | Timer-1 scheduler release; startup and foreground clear it; ordinary tail mirrors it to `XDATA[0xF9C2].0`. Detailed ordering is above. |
| `RAM_29.1` / `0x49` | `j7es.asm:7849, 7866` | `j7es.asm:6405, 7484, 7543, 7604, 7706, 7925, 7934, 8234, 8578, 10229, 11291, 11713, 11845, 11950, 12045`; `j7es_idling.asm:507` | Cleared at the periodic-stage entry, then set when `XDATA[0xF804]` reaches 50 (`0x32`); it gates work later in the pass. The count is pass-path based, not a qualified wall-time. |
| `RAM_29.2` / `0x4A` | `j7es.asm:7850, 7918` | `j7es.asm:9848, 11471, 12080` | Cleared at the same entry, then set when `XDATA[0xF805]` reaches 60 (`0x3C`); the source comment calls the stage once per second. Neither exact wall-time nor all downstream meanings follow from that comment. This bit is distinct from byte counter `IDATA[0x4A]`. |
| `RAM_29.3` / `0x4B` | `j7es.asm:7275` | `j7es.asm:2594, 10435, 13282` | Startup clears the backing byte; the only later writer in the pinned source/BIN crosswalk is this `SETB` after `code_B967`. The complete direct-byte/decoded-BIN and indirect-pointer audit found no runtime whole-byte or pointer writer and no software clear, so the bit remains set until the next startup clear. Readers are independent gates in the EX0 path and two foreground paths; their physical meanings and natural cadence are not inferred. |
| `RAM_29.4` / `0x4C` | `j7es.asm:6601, 6621` | `j7es.asm:2289, 6588, 6609, 6685, 7947, 8002, 8315, 11835` | Set after the battery-voltage path's calibrated shutdown delay `CODE[0x5FF1]`; cleared on the alternate/recovery path with its timer reset. Other consumers include separate load/state branches and cannot be treated as one predicate. |
| `RAM_29.5` / bit address `0x4D` (`IDATA[0x49].5`) | `j7es.asm:7951, 7973, 13902` | `j7es.asm:7946, 8200, 11836, 12119` | In the visible ignition-state route it is cleared when the delayed state is inactive and set after the `CODE[0x60AA]` threshold leads to `ENG_STOP`; shared helper `code_B304` also clears it. Later consumers gate ordinary/stop-related branches. This bit address is distinct from byte address `IDATA[0x4D]` (`BASE_KNOCK`). |
| `RAM_29.6` / `0x4E` | `j7es.asm:8214, 9089, 9106, 9158, 9186, 13901` | `j7es.asm:9140` | Gates the staged heater-control sequence. The branches set/clear it alongside `XDATA[0xF9A8].4`, `XDATA[0xF810].1`, and on/off-delay counters; helper `code_B304` clears it. Physical output and source-to-image identity are separate questions. |
| `RAM_29.7` / `0x4F` | `j7es.asm:9007, 9044` | `j7es.asm:7437, 7705, 7862, 8029, 8996, 9067, 9994` | Set by coolant-temperature / accumulated-air-mass thresholds in the source-commented dew-point section; consumed by fuel/load and heater-related guards. The inventory does not establish a fitted sensor or physical dew-point behavior. |

This is a direct named-operand crosswalk, not by itself a proof of complete byte
ownership. A separate decoded-reference-BIN cross-check distinguishes bit
addresses from byte addresses: all 65 decoded bit accesses in `0x48..0x4F`
match the 65 named source references, and no decoded byte access addresses
`IDATA[0x29]`. The indirect-IDATA audit resolves all 122 `@R0/@R1` sites; two
target ranges include `0x29`. One is the startup `MOV @R0,#0` loop at
`j7es.asm:4658`, bounded to `0x01..0x2C`, so it initializes this byte to zero.
The other is a read in `SET_RPL_RAM_PTR` at `j7es.asm:15338`; its six source
call-site tables (`0xBB7B`, `0xBBAA`, `0xBBCE`, `0xBB1E`, `0xBB63`, `0xBAD0`)
are zero-terminated and contain no `0x29` byte in the pinned reference BIN.
Thus the startup clear is the only identified indirect access to this byte in
the pinned profile; no unaccounted whole-byte or runtime pointer writer was
found. The only writer of `.3` after startup is its `SETB` at
`j7es.asm:7275`; no software clear was found, so the source lifecycle is
initialized-zero then set-sticky until the next execution of startup clear.
For `.1..7`, the table records source-derived local roles, not proof of one
global byte meaning, runtime lifetime, or natural reachability. Bit `0x48`
retains its separate scheduler contract.

### Bit-level source crosswalk for `IDATA[0x2F]`

The same generated census contains 107 named references to `RAM_2F.n`:
55 reads and 52 writes. Bit addresses are `0x78..0x7F`. Four references in
`j7es_hsp_m.asm` are macro-template operands; they are listed as source
definitions, not counted as four independently executed operations. The
pinned-source direct inventory is:

| Bit / address | Direct writes (source lines) | Direct reads (source lines) | Local source contract |
|---|---|---|---|
| `RAM_2F.0` / `0x78` | `j7es.asm:15154, 15204, 15918`; HSP macro `j7es_hsp_m.asm:91` | `j7es.asm:15900`; HSP macro `j7es_hsp_m.asm:110` | `INIT_S0` sets the bit; `START_RPL` clears it; UART0 transmit completion sets it when the queued byte count reaches zero. UART0 transmit uses it to skip or continue sending. The active polarity is consistent with “transmit queue idle” when set. |
| `RAM_2F.1` / `0x79` | `j7es.asm:1408, 15811, 15920` | `j7es.asm:1361, 1381, 12202` | Timer 1 uses it to select a separate protocol-timing branch; UART receive clears it at a receive boundary, TX completion sets it, and the reset-command path tests it. It is a protocol/session gate, not a scheduler tick. |
| `RAM_2F.2` / `0x7A` | `j7es.asm:1370, 15866, 15884` | `j7es.asm:15822` | UART RX parsing sets the bit after the header/length calculation; clears occur at expected-length completion and Timer-1 receive-timeout handling. It distinguishes receive-parser phases. |
| `RAM_2F.3` / `0x7B` | `j7es.asm:1371, 15203, 15886, 16114`; HSP macro `j7es_hsp_m.asm:90` | `j7es.asm:1363, 1377, 12187` | Set on a complete-length receive and on the Timer-1 timeout route; cleared at reply/receive initialization and `CLR_MSG`. Timer 1 and reset dispatch test it as a pending-message/timeout state. |
| `RAM_2F.4` / `0x7C` | `j7es.asm:15205, 16095, 16255, 16291, 16357, 16388, 16415, 16476, 16531, 16553, 16647, 16805, 16842, 16869, 16878, 16921, 17322, 18768, 18879`; HSP macro `j7es_hsp_m.asm:92` | `j7es.asm:12188` | Cleared when `START_RPL` initializes transmit state and set by response-building paths. The reset-command path checks it before continuing; the complete set of ordinary response consumers remains part of diagnostic dispatch. |
| `RAM_2F.5` / `0x7D` | `j7es.asm:1409, 16250, 16281` | `j7es.asm:16060, 16249, 16272, 16301, 16367, 16398, 16425, 16486, 16541, 16563, 16658, 16815, 16851, 17287, 18675, 18778` | Set/clear sites bracket a protocol mode exchange; Timer 1 clears it on its terminal state path, and command/reply handlers use it as a shared mode gate. The xref identifies sites, not a universal meaning across every command handler. |
| `RAM_2F.6` / `0x7E` | `j7es.asm:1410, 16322, 16368, 16426, 16487, 16542, 16564, 16664, 16816, 16852, 18680, 18783` | `j7es.asm:16302` | Timer 1 clears it on the terminal protocol-timing path; response handlers set it at command-specific transitions and one handler tests it with `.5`. Treat it as a protocol substate, not a global Boolean mode. |
| `RAM_2F.7` / `0x7F` | `j7es.asm:15853, 15858` | `j7es.asm:16005, 16303, 16427, 16488, 16565, 16665, 16818, 16853, 17059, 17821, 17984, 18057, 18130, 18193, 18254, 18317, 18434, 18484, 18606, 18682, 18785, 19168, 19220, 19267, 19316, 19366, 19414, 19461` | RX header parsing chooses set/clear from the decoded length/format fields; downstream `FMT_RPL*` handlers read the selector to choose response bytes/offsets. Specific command format still depends on the matching handler. |

This source-local map resolves the named direct accesses and the RX/TX
publication boundaries for the pinned snapshot. A decoded-reference-BIN audit
finds 107 bit operations at `0x78..0x7F`, matching all 107 named source
references, and no byte-mode access to `IDATA[0x2F]`. Of 122 source indirect
IDATA sites, the startup zero-fill at `j7es.asm:4665` covers `0x2F`; the only
other range that covers it is the read-only `SET_RPL_RAM_PTR` helper. Its six
zero-terminated reference-BIN tables contain no `0x2F` entry. Thus the startup
zero-fill is the only identified indirect access to this byte in the pinned
profile, and it initializes all eight protocol bits to zero. This closes the
direct/indirect alias inventory for this byte, not handler reachability,
atomicity or runtime lifetime across UART, Timer 1, foreground and diagnostic
dispatch. Vector counts for the named bits are not execution counts.

Timer reload arithmetic is independently source- and reference-image checked.
With `TH1=0`, the handler's 16-bit operation is
`(0xFA00 + TL1_in + 0x00CB) mod 0x10000`, including carry into the high byte.
With `TH1!=0`, `TL1` is first set to `0xFF`, producing base reload `0xFBCA`;
`TIMER1-CADENCE-01` forced input `0x0120` observes `0xFBCC` at `0x0647` after
two timer increments; this is indexed as `TIMER1-10` in `vectors.json`. Its reset-started branch observes the natural zero-high
path and confirms one scheduler release after 20 serviced entries. The
That forced branch used a 12-MHz simulator project, not the family nominal
16-MHz profile; timer-active counts also exclude the ISR interval while
`TR1=0`. Neither observation establishes a wall-time period or deadline.

The remaining work is to expand active macros for each supported build
configuration and join the classified operands with call depth,
interrupt-enable windows, and data lifetimes. Register-bank/R0 preservation is
resolved for the pinned source configuration by the crosswalk above; this
source-site census is still not a stack-safety result.

## Retained-checksum owner crosswalk

The pinned root source resolves the software-side snapshot path; simulator
evidence now confirms one reset-started default-input route, but not its vehicle
lifecycle or the board's power-fail timing:

- Source lines 4781–4812 read and sum XDATA[0xFD00..0xFEFF] and
  XDATA[0xF4D2..0xF511], read the stored little-endian pair at 0xF8FE..0xF8FF,
  compare it, and set or clear direct bit 0x16. The 0xF8C2 == 0x55 branch
  bypasses this check; a second startup flag gate is also present.
- Source lines 8021–8070 and 12241–12279 contain two separate sum-publication
  paths. Each initializes the accumulator to one, traverses the same 256-byte
  and 64-byte windows, then stores low/high bytes at 0xF8FE/0xF8FF. The latter
  follows engine-stop handling and writes 0x55 to XDATA[0xF9B0] before the
  watchdog terminal sequence.
- The error-processing region around source lines 11952–12100 also reads and
  modifies entries while walking the 64-byte 0xF4D2..0xF511 window. Therefore
  this checksum input is runtime-mutable; it is not a fixed configuration
  block. The 0xFD00..0xFEFF page has separate learned-surface writers and
  clear behavior documented in MOD09.

This establishes the source-defined readers, writers, ranges, byte order, and
checksum-result bit. The exhaustive direct reader/writer fan-out for bit `0x16`
is listed in “Source-side consumer flow for `MOD02_VAR05`” below; its application
meaning is intentionally not guessed. The C509-L manual defines reset retention
for upper-window internal XRAM while power remains applied, and undefined
contents after power-up. Source and simulator evidence do not establish which
snapshot writer completes during a real vehicle shutdown or the physical
power-fail timing.

The two publication paths are not identical before the shared sum loop. The
power/engine-off path calls the 64-byte pre-pass at source line 8038; its helper
at lines 13948–13962 reads `0xF4D2..0xF511`, preserves each byte whose bit 7 is
set, and writes zero to each byte whose bit 7 is clear. The checksum therefore
uses the post-pass contents and this writer has an in-place side effect. The
startup recovery path at lines 5364–5374 calls the same helper, then clears
`0xF4D8` and `0xF518` and samples bit 7 of `0xF4D6`. The command-reset path does
not call this helper at its joined publication point after disabling
interrupts. `RESET-CHECKSUM-NORM-01` observes the same bit-7 transformation
for eight debugger-seeded bytes on the reset-started first-writer branch. It
does not independently map the helper address in the BIN, verify all 64
positions there, or exercise the startup-recovery call site; source/BIN identity
remains open.

### Startup mutations of retained checksum operands

The pinned reset path has two additional, distinct writes later in startup,
after the retained-checksum branch (which is bypassed by marker `0x55`):

| Source site | Gate and exact write | Scope |
|---|---|---|
| `j7es.asm:5330–5340`, helper `:12374–12384` | If `RAM_22.5 OR XDATA[0xF9C2].1 OR RAM_22.6` is true, the helper initializes `R0=0`, `A=0x80`, and writes once before each `DJNZ R0`. The 256 iterations cover exactly `XDATA[0xFD00..0xFDFF]`; on return `A` is still `0x80`, which the caller writes to `XDATA[0xF97F]`. | This is the lower half of the 512-byte `0xFD00..0xFEFF` checksum input. `0xFE00..0xFEFF` is not touched by this helper. These writes cannot affect a comparison already completed in the current startup pass. |
| `j7es.asm:5342–5362` | The next gate zero-fills `XDATA[0xF4D2..0xF511]` when `RAM_22.5 OR XDATA[0xF9C2].1 OR RAM_22.6` is true, or when all three are clear and `CODE[0x60DE].0` is zero. `B=0x40` makes exactly 64 writes; the path then calls `code_DAD4`. | This is full zero-fill, distinct from the 64-byte writer pre-pass that preserves bit-7-set bytes. It cannot affect a comparison already completed in the current startup pass. |

These source sites resolve the startup-side ranges and branch conditions. They do
not establish that this exact source expansion is present in the reference BIN,
nor do they prove the physical board's XRAM contents or power-off retention.

A search across the pinned `.asm` files finds eight direct `DPTR=#0F4D2h`
initializations, all in `j7es.asm`. Besides the checksum reader sites at lines
4796, 8055 and 12264, the write-capable routes are:

| Source sites | Caller/context | Operation on the 64-byte range |
|---|---|---|
| `5355` | Guarded startup block | Full zero-fill after the retained-state branch; exact gate is above. |
| `11959`, `12062` | Error-processing loops | Read/modify/write path with conditional cell updates, lookup transfer and zeroing; indexed over 64 entries. |
| `13951` | `code_B345` | Per-byte read; preserve bit-7-set cells and write zero to the rest. |
| `17022` | `code_DA23` cleanup | Full zero-fill; the routine is called when `XDATA[0xF704]` is zero or its increment wraps to zero. |

This inventory closes literal-base references, not every possible computed
pointer alias. It confirms that `0xF4D2..0xF511` is mutable state shared by
startup recovery, checksum publication, error handling and cleanup; it cannot
be modeled as an immutable table without additional call-path qualification.

The fixed loops give a source-instruction count, not a timing bound. The main
sum loop executes 10 instruction rows for each of 512 bytes and 9 rows for each
of the final 64 bytes: 5,696 loop-body instruction executions. The helper has 64
iterations; each uses four instruction rows when bit 7 is set and six when the
byte is zeroed, so its body is bounded by 387 executions including setup and
`RET` (excluding the caller's `LCALL`). The first writer's combined bounded
loops therefore account for at most 6,083 instruction executions, before
counting caller setup, checksum stores, the subsequent ADC path, and any other
masked work. The commanded-reset sum path has the 5,696 sum-loop executions
without this helper. These counts do not convert to C509 cycles and do not
close the maximum EAL-off duration or watchdog margin.

### Checksum-pair writer entry conditions

| Writer path | Source/listing gate | Publication and exit |
|---|---|---|
| Power/engine-off route | In `j7es.asm` around lines 8000–8078 (`0x2DA1..0x2DB8`), if `RAM_29.4=1`, the route increments `XDATA[0xF87C]` and compares the byte with `CODE[0x60C9]`; reaching/eclipsing the threshold enters the snapshot path. If that timer gate is not yet met, control checks battery ADC against `CODE[0x60CA]`: `READ_ADC >= threshold` enters the snapshot, while a lower value branches to `0x42E0`. The surrounding engine-off state route includes `ENG_STOP`. | At `0x2DB8` interrupts are disabled; the code refreshes WDT, sums `0xFD00..0xFEFF` and `0xF4D2..0xF511` from initial value 1, then writes the little-endian result at `0xF8FE..0xF8FF`. Subsequent code returns to voltage monitoring/shutdown flow; the physical power-fail timeline is not established. |
| Commanded reset route | `j7es.asm` lines 12199–12279 (`0x45CE..0x462E`): after `RAM_2F.1` admits the request, `RAM_91.5` selects the reset path. If `RAM_2A.6` is set, the maximum idle-air position calibration is loaded from `CODE[0x6082]`; source default is 127 steps, while the reference image contains 154. The loop refreshes WDT every 6 machine cycles while `PSM != USSM`; it has no local timeout/cancel branch and exits only on equality, then stores the reached software position and calls `ENG_STOP`. Both branches join `0x45F1`. | The joined path disables interrupts, writes `0x55` to `XDATA[0xF9B0]`, computes the same initial-1 sum and stores low/high bytes at `0xF8FE..0xF8FF`. It then selects `WDTREL=0x7F`, refreshes once and loops at `0x462E` without another refresh. |

The power/engine-off writer was also exercised with a seeded reference-BIN
entry: after reset-started execution, the debugger set `PC=0x2DB8` and stopped
at `0x2E04`. The simulator observed `WDTREL=0x80` and checksum bytes `01 80` at
`0xF8FE..0xF8FF`. This does not establish the route's timer/ADC/engine-off
gates, natural cadence, internal-XRAM behavior through a physical power-fail,
or fitted-board shutdown timing; the run is registered as `RESET-CHECKSUM-04`
in `vectors.json`.

The reset-started reference-BIN vector `RESET-CHECKSUM-POWER-01` reaches the
same first writer without debugger state writes. At `0x2DB8`, `RAM_29.4` is set
(`IDATA[0x29]=0x38`), `XDATA[0xF87C]` equals the code threshold `0x78`,
`F8C2=0x55`, and `F9C2=0x02`; at `0x2E04`, the writer has published `0x8001`
and selected `WDTREL=0x80`. It then takes the observed low-ADC branch at
`0x2E19` (`IDATA[0x00]=0x1A`, `ACC=0`). This establishes reset-started
reachability only under Keil's default input and XDATA model. It does not show
that the observed route corresponds to an actual engine-off or power-fail event,
nor does it establish timing or memory retention on a fitted ECU.

The source specifies two distinct software publication contexts and their local
gates. Reset-started `RESET-CHECKSUM-POWER-01` reaches the first context, but
does not prove that it corresponds to ordinary vehicle shutdown. The new
`RESET-CHECKSUM-CMD-NATURAL-01` reaches the second context from the session-open
and active-session reset command without PC/RAM/SFR/port seeds: after the
`0x45BF` selection stop is released, execution reaches `0x45F1`, publishes
`0xF9B0=0x55` and checksum bytes `FE 82` by `0x462E`, selects `WDTREL=0x7F`, and
then reaches WDTS reset dispatch `0xDF40` (`IP0=0x40`). At the writer entry,
`IDATA[0x2F]=0x23` has admission bit 1 set; SLOG captured the preceding
five-byte sequence `81 F1 10 51 D3`, whose final byte matches the sum of the
first four modulo 256. This closes reset-started route reachability and the
simulator-profile completion/admission gate for this image, not its external
protocol identity or physical transmission. The published `0x82FE` depends on
the simulator-default XDATA contents and does not identify a data version.
Neither snapshot's physical trigger/shutdown correspondence nor completion
before actual supply loss is established. Warm-reset retention of internal
XRAM is specified by the C509-L manual; persistence after power loss is not
guaranteed. Shutdown timing requires a qualified target profile.

### Commanded-reset request byte and UART admission

The foreground command-dispatch block at `code_59A5` is reached only when
`RAM_2F.1` is set. It reads IDATA byte `0x91`; if bit 7 is set, it clears only
that bit, writes the byte back, and sets `RAM_26.7`. It then tests bit 5 to
select the reset path. The reset branch itself is source-complete after this
gate: `RAM_2A.6` selects either the stepper-position wait plus `ENG_STOP` or the
direct path into `code_59D5`, where EAL is cleared and the retained-state marker
and checksum are published.

The source identifies the bit-5 producer in the command dispatcher: valid
message command byte `0x11` reaches `code_D750`. The related session and
transport steps are:

| Source path | Effect on `IDATA[0x91]` or admission state | Boundary of evidence |
|---|---|---|
| UART0 receive/transmit ISR | First received byte (`RAM_7E=0`) clears `RAM_2F.1`; transmit completion (`RAM_51=0`) sets it. | This makes `.1` a communication-completion/admission gate, not proof that the received payload requested reset. |
| Command `0x81` (`code_D697`) | If `RAM_2F.5=0`, sets the session bit and copies the response sequence rooted at CODE `0x8056` through `SET_RPL_ROM`; if already set, calls `CLR_MSG`. | The branch is exercised from a debugger-seeded `FMT_RPL` entry by `WDT-CMD-01`; UART frame parsing and a natural serial exchange remain untested. |
| `CHK_MSG` / `PROC_MSG` | `CHK_MSG` writes `0`, `0x01`, `0x02`, `0x04`, or `0x08` to `IDATA[0x91]`; `PROC_MSG` tests that result, copies request fields to `IDATA[0xA9..0xAA]`, and selects error or reply formatting. | These source paths do not set bit 5 in the byte they write/read here. They do not prove that a reset request is one of the serial payload fields. |
| Command `0x11` (`FMT_RPL` → `code_D750`) | With `RAM_2F.5=1`, copies response data rooted at CODE `0x8077` and ORs `0x20` into `IDATA[0x91]`; with `.5=0`, selects CODE `0x80A5` without setting the reset bit. Both paths mark response pending with `RAM_2F.4=1`. | `WDT-CMD-01` measures both session-active and inactive branches from a debugger-seeded `FMT_RPL` entry. It does not exercise framing, natural UART receive, response completion, mainline admission or the complete reset sequence. |
| Timer-1-side timeout cleanup (`code_66A`) | Clears `RAM_7C` and writes zero to `IDATA[0x91]` after clearing communication flags. | This is another clear, not a producer of bit 5. |
| `CLR_MSG` | Clears `IDATA[0x91]` before re-enabling UART0 receive. | This is a message-state reset. |
| Reset-dispatch normalization (`code_59A5`) | Clears bit 7 and writes the remaining byte back; bit 5 is preserved for the subsequent branch. | This is a consumer/update, not an origin for bit 5. |

#### Instruction-boundary interaction of `IDATA[0x91..0x92]`

The Timer-1 handler clears EAL at entry and re-enables it at `j7es.asm:1348`;
the `IDATA[0x92]` completion path at `:1389–1398` therefore admits the
priority-3 EX6 handler between its individual instructions. EX6 expands
`HSP_SEND_MSG` and may seed `IDATA[0x92]=2` at `j7es_hsp_m.asm:85–86`; the
separate HSP command path ORs bit 7 into `IDATA[0x91]` at
`j7es_hsp_f.asm:9–13`.

| Interruption window | Source-defined outcome | Evidence limit |
|---|---|---|
| Timer 1 increments `IDATA[0x92]` to 1 and loads that value into A (`j7es.asm:1390–1391`); EX6 seeds the byte to 2 before Timer 1 executes `XRL A,#1` (`:1392`). | Timer 1 compares the saved A value of 1, so it still takes the `==1` arm: copies the UART shadow into `S0RELL`, clears `IDATA[0x91]`, and sets `REN0`, while the current counter is already 2. If EX6 runs before the Timer-1 load, the compare instead sees 2 and skips that arm. | Both orders are instruction- and priority-consistent. Whether the EX6/HSP gate naturally reaches this window is unmeasured. |
| The foreground HSP request path ORs bit 7 before response transmission (`j7es_hsp_f.asm:9–13`). After TX completion, Timer 1 may clear `0x91` on its first re-arm transition; foreground `code_59A5` later reads the byte while `RAM_2F.1=1`. | If Timer 1 clears before the foreground read, the pending HSP request is absent. If Timer 1 interrupts after `code_59A5` loads the byte into ACC, foreground continues using that snapshot; it can set `RAM_26.7` and its later bit-5 test still uses the pre-clear ACC. | Both paths require the TX-complete gate and are source-compatible, but natural ordering and downstream effect are unmeasured. |
| `code_D750` ORs bit 5 during ordinary received-frame formatting (`j7es.asm:16402–16405`). | In that ordinary path the first RX byte has cleared `RAM_2F.1`, while Timer 1's re-arm and `>=0xFA` clear paths require `.1=1`; therefore those Timer-1 clears are gated off during this writer. | Do not treat the command-`0x11` update as a concurrent Timer-1 read/modify/write race in the ordinary receive path. Exceptional callers remain separate. |

`CHK_MSG`'s final `MOV @R0,A` and the Timer-1 direct clear are each a single
byte instruction, so they are ordered as one whole-byte write or the other;
the source does not show a partially written status byte. The stale foreground
snapshot applies specifically to the later `code_59A5` dispatch read, not to
the command-`0x11` formatter. These interactions are added to the shared-state
contract without promoting a runtime scenario.

Reference-BIN vector `WDT-CMD-01` starts from reset, then debugger-seeds the
handler state and forces PC to `FMT_RPL=0xCC84`; it observes the `0x81` session
branch, `0x11` reset branch with and without a session, and their resulting
`IDATA[0x2F]`/`IDATA[0x91]` values. This verifies producer logic locally but not
natural packet ingress. The source-visible root framing and checksum predicates
are specified in `docs/diagnostic-protocol-spec.md`. Reset-started
`DIAG-FLOW-02` plus `RESET-CHECKSUM-CMD-NATURAL-01` now observe session-open
(`0x81`), active-session reset selection (`0x11`), a five-byte simulator SLOG
sequence with a matching additive checksum, admission bit 1 set at writer
entry, and the subsequent checksum/watchdog tail. This does not identify which
external protocol profile uses the parser, establish baud/wire timing, or
qualify a physical UART/ECU. Natural negative controls, close/reconnect and
other diagnostic paths remain untested; do not conflate this reference-image
route with a verified standard or extended diagnostic profile.

The paired `DIAG-RX-00`/`DIAG-RX-01` ingress controls refine that boundary. From
the reset-started `0xFF002E2F` checkpoint, `IEN0=0x1D` leaves an injected byte
pending (`S0CON=0x55`, `S0IN=0x84`, receive count zero). Debugger-setting only
EAL then allows `84 10 F1 81 00 00 00 06` to populate
`XDATA[0xF700..0xF707]` and stop RX at count eight (`S0CON=0x44`). This frame
satisfies the pinned source's fixed-eight-byte header/length/checksum
predicates: the first seven bytes sum to `0x06`, equal to the final byte.
In `DIAG-RX-02`, reference HEX bytes `30 48 FD` at code offset `0x212D` confirm
the binary `JNB IDATA[0x29].0` latch wait-gate. After a debugger-seeded latch,
Keil records no stop at that gate over another 10,000,000 simulator steps; the
final samples are `IDATA[0x29]=0x39`, `PC=0xFF002E2F`, `RAM_2F=0x09`,
`IDATA[0x91]=0`, and no serial output. PC/latch were not continuously traced,
so the endpoint does not rule out intermediate execution or latch
clear-and-republish. The foreground, `CHK_MSG`, and `FMT_RPL` addresses used
in `DIAG-RX-00/01` came from a source listing and have not been mapped to these
functions in this BIN; their no-hit is not evidence of skipped parser paths.
The `DIAG-RX-00..02` candidate remains unclassified. `DIAG-FLOW-02` and the
follow-up `RESET-CHECKSUM-CMD-NATURAL-01` demonstrate one reset-started path
through session-open, active-session reset selection, the `0x45F1` writer,
checksum publication at `0x462E`, and WDTS reset dispatch without debugger-
seeded RAM/SFR/PC. The five-byte SLOG sequence before writer has an additive
checksum, and `IDATA[0x2F].1` is set at writer entry. This closes completion/
admission only in the tested image/simulator profile; external protocol
identity, wire timing, natural negative controls, close/reconnect, and physical
reset cause remain unproven.

A reset-started Keil C509-L run of the hash-pinned reference BIN was then used
to inspect the commanded-reset terminal tail. After 10,000,000 simulator steps,
the debugger forced `PC=0x45F1` and stopped at `0x462E`. The observed values were
`XDATA[0xF9B0]=0x55`, `XDATA[0xF8FE]=0x01`, `XDATA[0xF8FF]=0x80`, and
`WDTREL=0x7F`. Continuing for 10,000 simulator steps without another refresh
produced the Keil watchdog-reset message at reset-vector `PC=0x0000`, `IP0=0x40`.
This is direct evidence for the seeded terminal tail only: forcing the PC skips
the request gates, stepper wait and `ENG_STOP`; the simulator's post-reset
`XDATA[0xF9B0]=0x00` is in the upper C509-L XRAM window and does not qualify
hardware retention behavior for that on-chip window. Hashes and full
trace are recorded as `WDT-04` in `vectors.json`.

A separate gate-path trace set `IDATA[0x2F]=0x02` (direct bit `0x79`),
`IDATA[0x91]=0x20`, and `IDATA[0x2A]=0x00` (direct bit `0x56` clear), then
forced `PC=0x45BF`. Execution reached `0x45F1` and then the same terminal loop at
`0x462E`; this is the debugger-seeded no-stepper route (`WDT-05`).

`WDT-06` repeats the gate with `IDATA[0x2A]=0x40` and initial `PSM=0x99`.
After reset-started execution reaches `0x2E2F`, forced dispatch at `0x45BF`
reaches the wait loop at `0x45E2` with `USSM=0x9A`, `PSM=0x99`, and
`WDTREL=0x80`. Setting only `PSM=0x9A` at that breakpoint allows the reference
BIN to leave the loop, pass the position store and `ENG_STOP` call, reach the
joined tail at `0x45F1`, and enter `0x462E` with marker `0x55`, checksum `0x8001`,
and `WDTREL=0x7F`. This validates that seeded software branch on the supplied
image, not natural command ingress or physical stepper movement. The source
repository's `source/j7es_data_area.asm` (commit
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`, SHA-256
`F4790E5231437668675659348FAD98321295C2097D59E9BD96AB99CA763C8640`, line
419) labels `CODE[0x6082]` as maximum idle-air-control position in steps and
sets a default of `0x7F` (127). The calibrated reference HEX contains `0x9A`
(154), which the BIN loads as `USSM`; this is a source-default/reference-image
calibration difference, not evidence of a control-code mismatch. Neither value
proves physical actuator travel or calibration identity in other images. Both
traces are registered in `vectors.json`.

### Watchdog reload and refresh-site census

A text scan of all 22 `.asm`/`.a51` files in the pinned source snapshot finds
five direct `WDTREL` stores (three `0x80`, one `0xE2`, one `0x7F`) and sixteen
adjacent `SETB WDT` / `SETB SWDT` pairs; no direct `CLR WDT` or `CLR SWDT`
instruction was found. This is an instruction-site census, not a maximum-time
proof or a claim about unexpanded assembler macros.

The actual PCs of the 16 pairs in the pinned ASEM listing are
`18F4/18F6`, `1976/1978`, `208A/208C`, `2132/2134`, `2DCF/2DD1`,
`2E33/2E35`, `2E82/2E84`, `45DE/45E0`, `462A/462C`, `AD26/AD28`,
`AD71/AD73`, `ADB9/ADBB`, `ADCA/ADCC`, `DF5E/DF60`, `DF75/DF77`, and
`DFA8/DFAA` (WDT PC / SWDT PC). At every pair, the four bytes are
`D2 AE D2 BE` in the ASEM HEX and the pinned reference BIN; all 16 sites were
checked at these physical addresses. This is a local instruction-byte
crosswalk, not proof that the complete ASEM image produced the reference BIN,
that a particular compile-time profile is selected, or that every site is
naturally reachable. The global comparison and pinned BIN identity are recorded
in [`source-image-audit.md`](../_generated/source-image-audit.md).

The same all-source scan finds one direct `PRSC` write,
`MOV PRSC,#0xD5` at `j7es.asm:4731`, in the common startup route after
reset-cause selection. No second direct `PRSC` writer appears in the pinned
source files. The write follows the common `WDTREL=0xE2` and `WDT/SWDT` enable
sequence at lines 4641–4643. The C509-L manual lists reset value `0xD5` for
`PRSC` (p. 6-22), matching the source write; this resolves the prescaler for
the hardware-reset boundary. The watchdog chapter also gives reset
`WDTREL=0x00`: with `PRSC.7/WDTP=1` this selects `fOSC/24` until software
changes `WDTREL.7/WPSEL`. If PE/SWD enables hardware start, the manual's default
timeout is 49.1 ms at the family nominal `fOSC=16 MHz`; otherwise the source first software-starts after
loading `WDTREL=0x80`, except the WDTS route where the watchdog is already
active and the common `0xE2` refresh follows. The board's PE/SWD strap and
reference-BIN correspondence remain unqualified.

| Source site | Control-flow role established from source |
|---|---|
| `j7es.asm` 4554–4556 (`code_2496`) | When `IP0.6` is clear, early reset initialization writes `WDTREL=0x80` and sets WDT/SWDT. The set-cause branch at `code_2483` jumps around this block. |
| `j7es.asm` 4641–4643 (`code_25D2`) | Convergence point writes `WDTREL=0xE2` and sets WDT/SWDT on both reset-cause routes. |
| `j7es.asm` 5655–5656 | Startup checkpoint after Timer 1 starts and before interrupt enables are completed. |
| `j7es.asm` 5788–5789 (`code_2CDE`) | Mainline refresh after the pending 20-ms event is accepted and cleared, before the guarded task sequence. |
| `j7es.asm` 8035–8037 (`code_41E9`), 8106–8107 (`code_4287`), 8156–8158 (`code_42DA`) | Power/engine-off route: selects `0x80` before retained-state summation, refreshes around the delay/voltage polling loop, and refreshes on every pass through a terminal self-loop. The loop does not rely on watchdog expiry to leave itself. |
| `j7es.asm` 12228, 12231–12232 (`code_59C2`) | Commanded-reset path selects `0x80` and refreshes while waiting for `PSM==USSM`. |
| `j7es.asm` 12284–12286 and following `code_5A29` | Selects `0x7F` and performs the final WDT/SWDT sequence; the subsequent terminal loop has no direct refresh site. |
| `j7es.asm` 19963–19964 (`code_EA05`) | External XDATA copy refreshes when the post-write `DPL` check is zero: at the initial low-byte page and again after each wrap. |
| `j7es.asm` 19978–19979 (`NO_OLT`) | One refresh follows the OLT/external-memory route before serial-ID source selection. |
| `j7es.asm` 20004–20005 (`READ_DALLAS_SN` caller) | The reset-started one-wire route refreshes after return. For `CODE[0x5F03].6=0`, the full source gap from the preceding `NO_OLT` pair is conservatively bounded at 18,776 machine cycles; see the cycle bound below. |
| `j7es_idling.asm` 934–935 (`code_AC2B`), 985–986 (`code_AC76`), 1035–1036 (`code_ACBE`), 1045–1046 (`code_ACCF`) | Four stepper-control wait/update loops refresh WDT/SWDT before their local position/voltage checks or spin conditions. |

Two of the stepper wait/update loops also call `READ_ADC` with `B=0` before
their repeat condition. Counting the source instructions from completion of
one `SETB SWDT` through the next pair, the repeated path is at most `33+N`
instructions for the position/voltage update loop and `21+N` for the follow-up
loop; `N` is the number of busy-flag polls in that single ADC conversion. With
the C509-L `ADCON1=0` conversion profile (`fOSC≤8 MHz`), reserve `N≤6` and
charge two machine cycles to every instruction: the interrupt-free, no-retry
body ceilings are therefore 78 and 54 machine cycles. These are conditional
loop-body envelopes, not complete watchdog-gap bounds. Both callers enter with
global interrupts enabled, and `READ_ADC` restarts conversion when its retry
bit is set; an admitted ISR can add time or request another conversion. No
source-level maximum for those concurrent retries is established, so the full
feed gap remains open.

The source-derived ordinary-path topology is therefore not simply “one feed per
20-ms pass”: long helper loops have additional refresh sites, while the
foreground tasks between them still need a worst-case execution bound. The
source does not give wall-time bounds for ADC, external-memory or stepper waits.
The reset-started WDT-02 snapshot also samples only endpoints, so its later
`WDTREL=0x80` value is not assigned to any one of these source stores.

### Source-cycle subtotal for the low-voltage watchdog refresh

At `j7es.asm:8035–8107` (`0x41E9..0x4287`), the source first refreshes with
`WDTREL=0x80`, normalizes 64 bytes, sums 512 bytes from `0xFD00..0xFEFF` and
64 bytes from `0xF4D2..0xF511`, then calls `READ_ADC` once with `B=0`. On the
low-voltage branch it reaches `0x4283`, loads `R3=0x69` and `R4=0`, then executes
the paired delay loop. Each `DJNZ R4` from the initial zero value requires 256
decrements to return to zero; the outer `DJNZ R3` repeats this inner cycle 105
times. Thus the loop contains `105×256 + 105 = 26,985` `DJNZ` instructions.
The Infineon C500 instruction-set manual assigns two machine cycles to
`DJNZ Rn,rel`; the C509-L manual defines six oscillator periods per machine
cycle. The exact CPU subtotal is therefore 53,970 machine cycles, or
20.23875 ms at the family nominal `fOSC=16 MHz`, before the following two refresh
instructions. The value is source-derived arithmetic, not a Keil wall-time
measurement; the complete conditional low-voltage-path bound is calculated
below.

The call's source path clears `RAM_28.3`, writes caller `B=0` to `ADCON1`,
starts one conversion through `ADDATL`, waits on `ADCON0.4`, and returns without
taking the retry branch. C509-L documentation says `ADCON1=0` selects
`fADC=fOSC/4` and requires `fADC≤2 MHz`, so this setup is within the stated ADC
clock limit only for `fOSC≤8 MHz`. The owner confirms a nominal 16-MHz crystal
on all January 7.2 ECUs; therefore the nominal family profile gives
`fADC=4 MHz`, outside that specified limit. The `N≤6` conversion-poll timing
below is conditional on a clock-valid ADC profile and is not a
datasheet-qualified timing bound for the confirmed 16-MHz ECU profile. It
closes the source control-flow path only; conversion behavior and watchdog
margin under the out-of-limit nominal configuration require separate
qualification. The exact oscillator tolerance of an individual unit is not
measured. For a clock-valid profile the C509-L ADC timing table assigns eight
machine cycles to this `ADCON1=0` conversion; the instruction-cycle budget
conservatively reserves six two-cycle `JB` polls. Counting the complete
low-voltage path from the first
`SWDT` to the next gives
`711 + 6,660 + 771 + (28 + 2N) + 4 + 17 + 53,970 + 2 = 62,163 + 2N`
machine cycles. Here `N≤6`, so this specific source path is bounded by 62,175
machine cycles. With `PRSC=0xD5`, `WDTREL=0x80`, the nominal reload window is
`32,764×64 = 2,096,896` machine cycles; the conditional path consumes less than
2.97% of it. This closes one source-derived low-voltage interval only. No
supplied schematic or qualified target measurement establishes the fitted
oscillator frequency, and source-to-reference-BIN identity plus other feed
paths remain unresolved.

References: [C509-L User's Manual, CPU/ADC/watchdog chapters](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf);
[C500 Architecture and Instruction Set Manual](https://www.keil.com/dd/docs/datashts/infineon/c500_aism.pdf).

### Source-cycle bound for external-copy watchdog feeds

The reset-entry route `code_EA02..code_EA20` copies `CODE[0x0000..0xF3FF]` to
the same lower XDATA addresses. `SYSCON.XMAP0=0` leaves this range on the
external data bus; C509-L defines `MOVX` as a two-machine-cycle instruction.
At each page's first byte (`DPL=0`), after the `MOVX` write, the source executes
`SETB WDT` and `SETB SWDT`. A complete 62,464-byte pass therefore contains
`0xF4` = 244 page-feed pairs.

Between page feeds, the tail after the preceding `SWDT` is `INC DPTR` (2),
`MOV A,DPH` (1), and `CJNE` (2): five cycles. Each of the next 255 ordinary
bytes takes 13 cycles (`CLR A` 1, `MOVC` 2, `MOVX` 2, `MOV A,DPL` 1, `JNZ` 2,
`INC DPTR` 2, `MOV A,DPH` 1, `CJNE` 2). The next page's first byte takes ten
cycles through the refresh pair (`CLR A` 1, `MOVC` 2, `MOVX` 2, `MOV A,DPL` 1,
not-taken `JNZ` 2, `SETB WDT` 1, `SETB SWDT` 1). Thus each full-page interval is
`5 + 255×13 + 10 = 3,330` machine cycles.

On the final page, `0xF3FF` increments DPTR to `0xF400` and leaves the copy
loop. If P6.0 selects exit, `MOV A,P6`/`JNB`/`ORL P6` plus the `NO_OLT` refresh
make a 3,327-cycle gap from the preceding page pair. If P6.0 selects repeat,
the clear/short-jump/`MOV DPTR,#0` and first-byte boundary refresh make the gap
3,339 cycles. This is less than 2.55% of the reset-default `WDTREL=0x00`,
`PRSC=0xD5` window (`32,764×4 = 131,056` machine cycles). These counts use
documented C509/C500 instruction timings and do not imply that the external
memory path is naturally selected, that the board contains the expected
device, or that this source route matches the reference BIN. The actual clock,
physical bus profile and all other watchdog intervals remain separate.

### Source-cycle bound for the reset one-wire watchdog gap

In the pinned assembly, `RESET_0` clears `EAL` before the external-memory
probe/copy and keeps it clear through `NO_OLT`, `READ_DALLAS_SN`, and the
following watchdog pair; there is no intervening `SETB EAL`. Thus this
reset-started interval has no ISR extension in the source path. When
`CODE[0x5F03].6=0`, execution calls `ReadDS2401`; when it is one, the alternate
eight-byte CODE-to-XDATA copy path is shorter.

The reader's worst successful presence path is finite: the first poll reaches
the second phase after at most 21 samples, the second phase reaches its success
delay after at most 90 samples, and both consecutive delay loops are bounded
even though the second starts with accumulator zero. `TestDS2401` therefore
executes at most 1,640 instructions on this route, including its return. The
command sender is at most 744 instructions; each of eight byte reads is at
most 868 instructions; and `ReadDS2401`'s own call/setup/loop/CRC-return path
is at most 52 instructions. The caller contributes six instructions between
the `NO_OLT` feed and reader entry, followed by the next two refresh
instructions. Using the conservative C500/C509 ceiling of two machine cycles
per executed instruction gives `(1,640 + 744 + 8×868 + 52 + 6 + 2)×2 =
18,776` machine cycles from completion of `SETB SWDT` at `0xDF77` through
completion of the next `SETB SWDT` at `0xDFAA`.

The reset-default `WDTREL=0x00`, `PRSC=0xD5` window is 131,056 machine cycles;
the bounded route is at most 14.33% of that nominal window (7.041 ms at the
family nominal `fOSC=16 MHz`). The count is intentionally coarse and source-derived:
it does not prove that a compatible device is fitted, that the hardware route
is naturally selected, or that the pinned source matches the reference BIN.
The source-level route is bounded for every sampled pin sequence because both
polls have finite counters; electrical timing/ROM-ID validity remain separate.

After the caller's `SWDT` at `0xDFAA`, the CRC-reject cleanup can zero eight
bytes before reset dispatch. Counting its conditional branch, setup, eight
`MOVX`/pointer/decrement iterations, jump, reset-cause gate, and either the
`WDTREL=0x80` or `WDTREL=0xE2` pair gives a conservative ceiling of 72 machine
cycles to the next refresh. When `CODE[0x5F03].6=1`, reset instead copies the
eight-byte serial-ID payload from CODE; that alternate route, cleanup, and
reset-cause dispatch take at most 164 machine cycles from `0xDF77` to the
next watchdog pair. Both counts charge two cycles to every instruction.

### Source-cycle bound for early common reset initialization

On the ordinary reset-cause route (`IP0.6=0`), `code_2496` starts the watchdog
with `WDTREL=0x80` at `0x18F4/0x18F6`. The next pair is the common
`WDTREL=0xE2` refresh at `0x1976/0x1978`. A coarse static ceiling for the
intervening path is 54,102 machine cycles. It charges two cycles to each of the
61 instruction rows in `0x18F8..0x1978` (thus covering either branch of the
configuration marker check), all 40 static instruction rows in
`SET_START_FW_VARIANT`, and both fixed `DELAY` calls. Each `DELAY` initializes
`R3=0x34` and `R4=0xFF`; because the inner loop does not reload `R4`, it runs
`255 + 51×256 = 13,311` times, plus 52 outer `DJNZ` instructions. The 13,363
total `DJNZ` executions make the two calls cost at most
53,464 cycles when every executed instruction is charged two cycles.
`SET_OUT_PIN_STATE` is conservatively charged as all 50 static rows plus four
fixed 8-bit `code_EA81` calls (42 executed instructions each), or 436 cycles.
Adding the startup rows, variant routine, and delay calls yields 54,102 cycles.

The 54,102-cycle path is 2.59% of the `WDTREL=0x80`, `PRSC=0xD5` reload
window of 2,096,896 machine cycles. At the family nominal `fOSC=16 MHz`, the
path is 20.28825 ms and the full nominal window is 786.336 ms (six oscillator
periods per C509 machine cycle). If `IP0.6=1`, reset skips this early
initialization and reaches the common `0xE2` pair directly. These
source bounds close the reset-entry feed intervals through common startup for
this pinned route only; they do not establish source/reference-BIN identity,
fitted external-memory behavior, actual oscillator timing on a particular ECU,
or runtime foreground margin.

### Cycle bounds for unconditional watchdog polling loops

Four source loops have a fixed local refresh cadence when their repeat branch is
taken. The cycle count is from the completion of one `SETB SWDT` to the
completion of the next pair:

| Source loop | Repeating body after `SWDT` | Gap to next `SWDT` | Limit |
|---|---|---:|---|
| `code_59C2` | `MOV A,PSM`; `XRL A,USSM`; `JNZ`; `SETB WDT`; `SETB SWDT` | 6 cycles | Commanded-reset wait only; equality exits to a different path. |
| `code_ACBE` | `MOV A,USSM`; `CJNE A,PSM`; `SETB WDT`; `SETB SWDT` | 5 cycles | Stepper position wait only; completion continues into table/position work. |
| `code_ACCF` | `MOV A,USSM`; `CJNE A,PSM`; `SETB WDT`; `SETB SWDT` | 5 cycles | Second stepper position wait only; completion returns. |
| `code_42DA` | `SJMP`; `SETB WDT`; `SETB SWDT` | 4 cycles | Terminal engine-off loop; it remains in the loop by design. |

The count uses one-cycle register/bit operations, two-cycle conditional/short
jumps, and the branch-taken instruction cost from the C500 timing table. It does
not bound the non-looping exit paths, `READ_ADC`-containing stepper loops,
`ENG_STOP`, or the complete foreground pass. The separate `code_5A29` reset
terminal loop intentionally has no refresh and uses `WDTREL=0x7F` to await
watchdog reset.

### Commanded-reset checksum-tail cycle bound

From listing address `0x45F1` through completion of the `SETB SWDT` at `0x462C`,
the source path has a fixed 7,450-machine-cycle body on the C509 timing model:

| Segment | Cycle calculation | Cycles |
|---|---:|---:|
| `CLR EAL`, marker write, sum initialization | `1 + 1 + 2 + 2 + 1 + 1 + 2` | 10 |
| Sum `XDATA[0xFD00..0xFEFF]` | `512 × 13` | 6,656 |
| Configure second range and sum `0xF4D2..0xF511` | `1 + 2 + 64 × 12` | 771 |
| Store low/high checksum bytes | `2 + 1 + 2 + 1 + 1 + 2` | 9 |
| Set terminal reload and refresh | `2 + 1 + 1` | 4 |
| **Total** |  | **7,450** |

The first loop exits after reading through `0xFEFF` and observing `DPH=0xFF`;
the second executes exactly 64 iterations. Neither loop contains a watchdog
refresh or a call. The path begins only after the prior stepper/`ENG_STOP`
branches have joined at `0x45F1`, so this is not an end-to-end command latency
or a bound from the preceding watchdog feed. `WDTREL=0x7F` with reset-default
`PRSC=0xD5` selects 252 watchdog ticks at `fOSC/24` (1,008 machine cycles,
378 µs at the family nominal `fOSC=16 MHz`); the following `SJMP` loop contains no further
refresh and intentionally awaits reset. `WDT-04` observes the final checksum
pair and reload value on the reference BIN, but its PC-forced entry and simulator
reset message do not establish physical timing. Reset-started
`DIAG-FLOW-02` plus `RESET-CHECKSUM-CMD-NATURAL-01` establishes one natural
internal command/reset route through the checksum writer for the tested image
profile, but not physical ingress, watchdog timing, or a board reset margin.

For the active-stepper command-reset branch, the loop at `0x45DE..0x45E6`
refreshes every six machine cycles. After the final pair at `0x45E0`, the
`PSM==USSM` exit, position publication at `0x45E8..0x45ED`, and fixed `ENG_STOP`
callee add 64 instruction cycles before the `0x45F1` tail; its body is 53 cycles
in the pinned listing, including its internal helper call. Therefore the
uninterrupted path from the last wait-loop `SETB SWDT` to the terminal
`SETB SWDT` at `0x462C` is 7,514 cycles. Compared with the conditional
`WDTREL=0x80` window, this is 0.3583%. This instruction sum excludes any accepted
ISR before `CLR EAL` at `0x45F1`, and it does not cover the no-stepper branch's
prior feed age or time before the last loop refresh. It is not a system or
hardware watchdog-margin proof.

### Direct-symbol access census for `MOD02_VAR05`

The direct-bit alias is `RAM_22.6` = bit address `0x16` = `IDATA[0x22].6`.
The pinned source has these symbol-level accesses:

| Access class | Source site | Effect / route |
|---|---|---|
| Set or clear | `j7es.asm`, lines 4819/4824; listing `0x1ABD/0x1AC1` | Startup checksum comparison sets the bit on mismatch and clears it on match. |
| Clear | `j7es_idling.asm`, line 694, `ADAPT_SSM`; listing `0xAC03` | The sole source call site is `j7es.asm:9571`, gated by `CODE[0x5F00].0=0`. Calls with `DEV_FLAGS.5=1` return immediately; earlier function exits can also bypass the tail. If execution reaches `code_ABEA`, unsigned `RPM_XX - XDATA[0xF847]` with no borrow (`RPM_XX >= threshold`) goes to `CLR_ADAPT_SSM` without clearing this bit. Borrow (`RPM_XX < threshold`) sets `XDATA[0xFF57].0`, clears `RAM_2C.2` and this bit, then falls through to clear `XDATA[0xF851..0xF855]`. |
| Whole-byte initialization | `j7es.asm`, lines 4596/16936; listing `0x193E/0xD054` | `RAM_22` is assigned zero on the common startup initialization path and in `code_DA23`; either assignment clears bit 6 together with the other byte flags. |
| Direct tests | `j7es.asm`, lines 5317/5334/5346, 5671, 7284; listing `0x1E7E/0x1E98/0x1EAB/0x20A0/0x29A7` | Startup recovery/initialization branches and a later gated runtime route sample the bit. The first three sites pair it with other retained-state bits; the later routes have distinct call contexts. |
| Whole-byte snapshot | `j7es.asm`, line 11432; listing `0x4184` and following mask path | The complete `RAM_22` byte is copied into `RAM_5B`, then modified by threshold/configuration masks; bit 6 can therefore flow into a later mask result. |

This is a direct-symbol census, not a complete lifetime proof. A source-wide
literal-operand search for bit address `0x16` (`16h`) and direct byte address
`0x22` (`22h`) found no additional active direct instructions. The following
subsections classify indirect destinations and pinned-source R0 preservation;
ordinary call reachability/order and the eventual consumer of the masked
`RAM_5B` value remain part of the broader shared-state contract. This census
also does not make the normal writer/clear lifecycle or natural reachability of
these XDATA objects complete in the reference BIN.

The runtime clear is a one-instruction bit operation on the foreground path,
not a byte-wide update; no local `CLR EAL` surrounds it. Its source predicate is
now explicit in `SPEC-reset-007`. This closes the source-defined clear condition
and ordering only; no reset-started vector reaches this exact runtime tail, so
its natural occurrence and effect on downstream behavior remain unmeasured.

### Source-side consumer flow for `MOD02_VAR05`

All direct `RAM_22.6` references in the pinned ASM snapshot are covered by the
writer/reader census above. Their source-side control effects are:

| Route | Condition involving bit `0x16` | Source-side consequence |
|---|---|---|
| Startup retained-state recovery (`j7es.asm:5313–5362`) | In the first gate, `RAM_22.6=1` contributes to the only fall-through case when `RAM_22.5=0` and `XDATA[0xF9C2].1=1`; in the next gate, `RAM_22.6=1` alone is sufficient for the combined predicate. | First fall-through sets `RAM_2C.2` and clears `XDATA[0xF9BF]`. The next gate calls `CLR_ADAPT_FUEL` when the combined predicate is true. The third repeated predicate routes to zero `XDATA[0xF4D2..0xF511]` and call `code_DAD4` when any of `RAM_22.5`, `XDATA[0xF9C2].1`, or `RAM_22.6` is set. |
| Startup set-position gate (`j7es.asm:5663–5677`) | Only after `XDATA[0xF8C2] != 0x55`, `RAM_22.6 OR XDATA[0xF9C2].1` is tested. Earlier reset code zeroes `RAM_22` and `F9C2`; a failed `IDATA[0xAB] == 0xA5` sentinel check sets `F9C2.1`, while the later startup checksum path sets or clears `RAM_22.6` from the retained-range checksum comparison. | Either mismatch can make the later set-position gate true at source level. Reset-started `STARTUP-EAL-01` confirms the invalid-sentinel route with `F8C2=0`, `F9C2=2`, and `IDATA[0xAB]=0`. `RESET-CHECKSUM-EAL-01` seeds only `IDATA[0xAB]=0xA5`; under simulator-default XDATA the checksum path sets `RAM_22.6` while `F9C2.1=0`, and execution reaches the same early-EAL gate. `RESET-CHECKSUM-MATCH-01` seeds a stored checksum of `0x0001` and the valid sentinel; it observes `RAM_22.6=0`, bypasses the early helper and reaches the common EAL instruction. These paired checksum tests do not establish natural writer lifecycle or real retained XDATA. All three routes first observe EX0 at `0x0003`; the checksum-mismatch route enters inside `SET_START_PSM` at `SP=0xC7`, while the matched route enters after common EAL at `SP=0xC5`. None identifies the physical P3.2 event cause or qualifies other board/build profiles. |
| Periodic routine (`j7es.asm:7280–7353`) | `RAM_22.6=1` is one of the ordered early-exit conditions, after option, `RAM_2A.3`, and `RAM_26.6` checks. | The body that reads ADC and updates `XDATA[0xF9B1..0xF9B5]` is skipped; the common exit clears `XDATA[0xF9B5]`. This records a gate effect, not the physical meaning of the routine. |
| Masked state publication (`j7es.asm:11432–11450`, `11860–11868`) | `RAM_22` is copied to `RAM_5B`, bit 4 may be cleared by two separate conditions, then the byte is ANDed with `CODE[0x60DA]`. | The resulting bits are ORed into `XDATA[0xF4CA]`; therefore status bit 6 reaches that byte only if `CODE[0x60DA].6=1`. |

The table closes the direct source-reference fan-out for this bit in the pinned
snapshot, but not natural execution of each branch in the reference BIN, the
meaning of the affected application state, or the reset lifecycle of these
values. Upper-window XRAM reset retention is hardware-defined; other profiles
and the power-loss lifecycle remain separate compatibility questions.

### Bit-ownership matrix for `IDATA[0x22]`

The generated [`source-bit-xref.md`](../_generated/source-bit-xref.md) contains
all named bit operands and whole-byte operands for this byte. It records 27
named-symbol references: 23 bit operands and four byte operands. The table
below adds source semantics; it does not rename these bits as independent
application-level flags.

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0` (`0x10`) | `j7es.asm:11422` sets it only on the `RPM_XX > CODE[0x605A]` path when `XDATA[0xF98B] + carry(RAM_25.2) >= 0x0A`. `j7es.asm:11473` clears it only when `RAM_29.2` is set; both whole-byte zero stores also clear it. | No named-bit read exists. The full byte is copied to `RAM_5B` at `:11432`, masked by `CODE[0x60DA]`, then can be ORed into `XDATA[0xF4CA]` at `:11863–11868`. | The downstream mask determines whether this bit is published; the counter's semantic owner and full lifecycle are not inferred here. |
| `1` (`0x11`) | `j7es.asm:1825` sets it at the end of the Timer-1 ISR only if `TF1` is still set after the register-restore sequence. Whole-byte zero stores clear it. | No named-bit read or bit-specific clear exists. It can flow through the whole-byte `RAM_22→RAM_5B` snapshot and later masks. | This records the source's final `TF1` sample, not measured interrupt coalescing or a proven pending-event lifetime. |
| `2` (`0x12`) | No named-bit writer exists in the pinned-source xref. The byte stores assign zero; the only nonzero byte RMW is `ANL RAM_22,#0xFE`, which preserves this bit. | No named-bit reader exists. | After the source's initialization clear, no source setter or behavior for this bit was found; indirect-destination and literal-address scans are bounded to this source snapshot. |
| `3` (`0x13`) | `DIAG_DEVICE` (`j7es.asm:13837–13857`) increments `XDATA[0xF9C0]`; when it is at least `CODE[0x5F99]`, it sets the bit. If `XDATA[0xF9CB]&3 == 3`, it clears the bit and resets the counter. | At `:9099` and `:9179`, a set bit bypasses the branch that sets `XDATA[0xF9A8].4`. | The source establishes a timed diagnostic gate, but not a physical heater condition or a wall-clock period. |
| `4` (`0x14`) | At `j7es.asm:731–755`, when `Hardware.5=1`, the bit is set if `P1.2 == RAM_26.0` and cleared otherwise. When `Hardware.5=0`, this block leaves the previous value unchanged. | `FLAGS_INIT` (`j7es_funcs.asm:85–95`) uses it in the output-selection gate for `B.5`/`P9.6`; `j7es.asm:9816–9818` copies it into `XDATA[0xFF53].0`. | The source provides the predicate and these consumers; it does not identify the physical meaning of the input pair. |
| `5` (`0x15`) | Startup sets it at `j7es.asm:4751–4758` when `IP0.6=1` and `XDATA[0xF9B0] != 0x55`. The foreground counter's `0x3C` rollover clears it at `:7911–7919` (the source comment labels this path “once per second”). | Read at `:5315`, `:5332`, and `:5344` as part of retained-state recovery predicates involving `XDATA[0xF9C2].1` and bit 6; see the consumer table above. | The `IP0` cause is kept as a raw bit condition; no hardware reset-cause label is inferred. |
| `6` (`0x16`) | Checksum comparison sets or clears it; `ADAPT_SSM` can clear it. | Its startup and runtime consumers are fully enumerated in the preceding `MOD02_VAR05` crosswalk. | Remains the mapped `MOD02_VAR05` bit; natural lifetime and BIN/source identity remain open. |
| `7` (`0x17`) | No named-bit writer exists in the pinned-source xref. The byte stores assign zero; `ANL RAM_22,#0xFE` preserves it. | No named-bit reader exists. | After initialization clear, no source setter or behavior for this bit was found in the pinned source snapshot. |

The four direct whole-byte operands are `MOV RAM_22,A` with `A=0` at
`j7es.asm:4596` and `:16936`, the byte snapshot at `:11432`, and the
bit-0-only clear `ANL RAM_22,#0xFE` at `:11473`. This closes the pinned-source
direct-bit writer/reader inventory for this byte. It does not close call
reachability, runtime scheduling, all indirect/address aliases in other build
profiles, or reference-BIN equivalence.

### Paired sensor/status bytes `IDATA[0x23..0x24]`

The generated [`source-bit-xref.md`](../_generated/source-bit-xref.md) indexes
both bytes and their whole-byte aliases. The pinned source has 52 references to
`RAM_23` (48 bit operands, four byte operands) and 51 to `RAM_24` (47 bit
operands, four byte operands). Both whole-byte initializers write zero; later
whole-byte masks come from `CODE[0x60DB]`/`CODE[0x60DC]`, and the masked values
are merged into `XDATA[0xF4CB]`/`0xF4CC`. Bit 1 has no named direct operand in
either byte; no source setter was found after initialization. These are paired
status slots, not proof that every pair is updated atomically.

| Pair | Pinned-source classification and writer | Consumers / shared-state consequence | Boundaries |
|---|---|---|---|
| `.0` | `RAM_23.0` is the low-voltage-range latch (`R1 < CODE[0x60BA]`); `RAM_24.0` is the high-range latch (`R1 >= CODE[0x60BB]`). The foreground source counts each side through `XDATA[0xF9C3]` against `CODE[0x5FAF]`; an in-range sample clears both and the counter. | Each set latch prevents re-counting its corresponding range route; `RAM_23.0` also gates a later control path at `j7es.asm:8434`. | The source comment calls the threshold a number of cycles; it does not establish a physical time. The low branch also has a `RAM_29.4` gate. |
| `.2` | `RAM_23.2` denotes below-range intake-air-sensor voltage (`R1 < CODE[0x60B6]`); `RAM_24.2` denotes the upper branch (`R1 >= CODE[0x60B7]`). The check is delayed by `XDATA[0xF8AC]` versus `CODE[0x60B8]`; valid input clears both, while either fault branch selects fallback `CODE[0x60B9]`. | `j7es_out_pin.asm:41–43` combines the pair before its temperature/output branch. | The timeout is calibrated in seconds by source annotation; board sensor voltage and electrical thresholds remain profile-dependent. |
| `.3` | `RAM_23.3` marks the below-minimum coolant-sensor ADC route (`R1 < CODE[0x60B1]`); `RAM_24.3` marks the upper route (`R1 >= CODE[0x60B2]`). The valid range performs the `CODE[0x6104]` conversion and clears both. Fault paths select the runtime fallback lookup rooted at `CODE[0x7EF7]`. | The pair selects the fallback branch in `j7es_out_pin.asm:33–35` and gates the coolant/fan-control route at `j7es.asm:11067–11069`. | The source's `XDATA[0xF9C9]` stability gate and fallback-time index are separate from these range bits; physical sensor behavior is not emulated by the source xref. |
| `.4` | Oxygen-sensor input range: `RAM_23.4` latches the low side when `R0 <= CODE[0x60D5]`; `RAM_24.4` latches the high side when `R0 > CODE[0x60D6]`. `XDATA[0xF8C3]` and path-specific `CODE[0x5F90]`/`0x5FA1`/`0x5FA2` thresholds qualify the diagnostic; the valid range clears both latches and the counter. | The pair participates in mixture-learning eligibility at `j7es.asm:9986–9995` and in the ordered fault gates at `:10285–10290`. | The code has separate operating-condition gates for the two paths; the thresholds and elapsed-count meanings are not interchangeable. |
| `.5` | Throttle-sensor voltage range: `RAM_23.5` is set for `R1 < CODE[0x606B]`; `RAM_24.5` for `R1 >= CODE[0x606C]`. Independent low/high counters `XDATA[0xF995]`/`0xF996` qualify the result against `CODE[0x5FF2]`; an in-range sample clears both flags and counters. | The pair gates the selected load-calculation path at `j7es.asm:2232–2235`, `:2360–2363`, and is grouped with the air-meter range flags at `:9911–9915` and `:10285–10290`. | The diagnostic routine is cadence-gated in the foreground. The source comparison is exact; physical voltage units depend on the calibrated ADC path. |
| `.6` | Air-meter/pressure-sensor range state is shared between the airflow calculation (`j7es.asm:2311–2334`, `:2453–2458`) and DAD monitor (`j7es_dad.asm:732–780`). The DAD path uses `CODE[0x5EF0]`/`0x5EF1` and a four-step `XDATA[0xF99E]` qualification; its valid route clears both flags and reloads the counter. | `j7es_table_gbc.asm:96–102` and `j7es.asm:2461–2475`, `:9911–9915`, `:10285–10290` use the pair in table selection, fallback, or gating. | These are selected-profile signals with distinct source tests; do not reduce the shared pair to one universal ADC threshold. |
| `.7` | Knock/noise monitor state: `RAM_23.7` is the low-noise-error latch and `RAM_24.7` the high-noise-error latch. `DIAG_DD_NOISE_ERROR` compares the 16-bit value at `XDATA[0xF934..0xF935]` with separate activation/reset calibrations (`CODE[0x5F64..0x5F67]`, `0x5F78..0x5F7A`). | Both are consumed by `KNOCK_CORR_UOZ` and `KNOCK_CORR_UOZ_AND_LEARN` (`j7es.asm:13988–13991`, `:14225–14229`) before the correction/learning path applies the noise limit at `CODE[0x60B4]`. | The two hysteresis paths and their calibrations remain distinct; these flags do not by themselves establish a cylinder misfire or a knock event. |
| `.1` | No named direct bit read/write operand in either byte; both byte initializers set it clear, and the `ANL` masks cannot set it. | No source consumer identified. | No functional role is assigned in the pinned-source profile. |

This crosswalk classifies source behavior and several downstream uses, but it
does not establish that all writers execute in each profile, that the reference
BIN has this source provenance, or that paired-bit updates are atomic with
respect to every interrupt. Exact operand locations remain in the generated
bit index; the tables above intentionally retain only the semantic joins.

### Event and control-state byte `IDATA[0x26]`

The generated [`source-bit-xref.md`](../_generated/source-bit-xref.md) finds
36 direct named-bit operands for `RAM_26` across `j7es.asm`,
`j7es_hsp_m.asm`, `j7es_lambda_nb.asm`, and `j7es_lambda_wb.asm`; it finds no
whole-byte operand. The startup indirect clear covers address `0x26` before
the normal interrupt-enabled path. The per-bit source joins are:

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0` (`0x30`) | In `IEX6_0` (`j7es.asm:731–755`), only when `Hardware.5=1`, the sampled `P1.2` state is compared with the remembered bit. A mismatch clears `RAM_22.4` and complements this bit; a match sets `RAM_22.4`. When `Hardware.5=0`, this block leaves the bit unchanged. | It is the remembered comparison state for the `RAM_22.4` predicate; the event path also updates `RAM_40` and may set bit 6. | This describes the source predicate, not the physical meaning or polarity of the board input. |
| `1` (`0x31`) | `code_B304` sets it immediately before enabling `EX6`; `code_B334` disables `EX6` and clears it. The `IEX6_0` handler tests it. A separate foreground recovery branch sets it when `XDATA[0xF873]` reaches `CODE[0x606F]`; startup/stop branches at `:6019` and `:8275` clear it. | In `IEX6_0`, clear takes the non-active cleanup branch; set permits the capture/event-processing path. | The source has multiple lifecycle writers, so the bit is not reducible to a mirror of `EX6`; natural call order and source/reference-BIN identity remain open. |
| `2` (`0x32`) | `IEX6_0` clears it on the handler reset/re-arm paths at `:659` and `:769`; after storing the current `CCL3:CCH3` sample in `RAM_36:RAM_37`, it sets the bit at `:835`. | At `:821`, a set bit permits subtraction of the previous captured timer value and publication of the delta to `RAM_38:RAM_39`, followed by `RAM_28.6`. | This is a source-side “prior sample available” interpretation; capture cadence and timer-to-angle conversion are separate contracts. |
| `3` (`0x33`) | Set with bit 4 after the capture-event fields are prepared at `:808–809`; cleared with bit 2 on the reset/re-arm paths at `:660` and `:770`. | The `HSP_SEND_MSG` expansion tests it before transferring the accumulated `RAM_30..RAM_32`/`RAM_56` group into the prior-group fields and clearing the accumulators (`:786–800`). | The listing establishes the conditional handoff, not its natural frequency or external message visibility. |
| `4` (`0x34`) | Set at `IEX6_0:808` alongside bit 3. | `JBC RAM_26.4` at `:784` consumes and clears it before the handler compares the current event index with `RAM_3C`. | This is a one-shot branch gate in the capture/event path; it is not a complete event queue contract. |
| `5` (`0x35`) | Set at `IEX6_0:452`, `:585`, and `:765`, on the observed handler/event paths. | `JBC RAM_26.5` at `:6003` consumes and clears it in foreground logic. The set path services the `XDATA[0xF873]` recovery counter and can restore bit 1 at `CODE[0x606F]`; the clear path advances `RAM_5A`, and at `0x16` enters the engine-state reset/stop branch that clears bits 1 and 7. | The source supports an interrupt-to-foreground activity handshake; exact event reachability and the meaning of the `0x16` threshold on a target remain open. |
| `6` (`0x36`) | Set by `IEX6_0:762` when the masked `RAM_40` event state is zero. `j7es_lambda_wb.asm:73` also clears it. | The 1-second foreground maintenance path skips while it is set (`j7es.asm:7283`); the narrowband lambda path tests it, updates event/history counters, and consumes it with `JBC` (`j7es_lambda_nb.asm:33,91,104`). The wideband lambda path tests it before applying its delayed correction and clear (`j7es_lambda_wb.asm:67,73`). | This is shared state across capture, foreground, and lambda paths. It does not prove atomicity or that both lambda profiles are active together. |
| `7` (`0x37`) | Internal command dispatcher `PROC_MSG_IOLI_NEW_CODES` selects `PROC_MSG_IOLI_HSP` when `R4=0x72`; the helper sets `IDATA[0x91].7` only for `R3=1` and otherwise returns carry set without a write (`j7es.asm:19042–19120`, `j7es_hsp_f.asm:4–18`; reference BIN `0xDADE`, helper `0xE853..0xE861`). Consumer `code_59A5` at ASEM/BIN PC `0x45BF` reads the request only with `RAM_2F.1=1`, clears bit 7 and sets `RAM_26.7`; stop/reset paths at `:6020` and `:13891` clear the active bit. The HSP receive macro also clears it when `S0BUF == 0x88` (`j7es_hsp_m.asm:133`). | `code_D480` tests it to route UART receive handling (`j7es.asm:15799`); `HSP_SEND_MSG` tests it before its transmit-timing path (`j7es_hsp_m.asm:39`). | Nine local probes: three helper cases `R3=1/0/2`, three parent-fragment cases at `0xDB46` with `R4=0x72` and arguments `R3=1/0/2`, and three consumer cases at `0x45BF` (acceptance, completion gate closed, request bit absent). Parent `R3=0/2` both reach `0xDB53` with `IDATA[0x91]` unchanged; `R3=1` reaches `0xDB50` with the request bit set. The consumer clears request bit 7 and sets `RAM_26.7` only in the accepted case. Outer request/frame parsing, natural response-complete/Timer-1 ordering, HSP event selection, framing and external protocol identity remain unqualified. |

This is a direct-operand ownership matrix, not a complete shared-memory
lifetime proof. The generated index retains every operand site. Whole-byte and
computed-address aliases outside the direct inventory, macro expansion across
all profiles, ISR/foreground collision behavior, natural reachability, and
reference-BIN provenance remain separate audit items; no scenario is promoted
by this source crosswalk.

<a id="ram_26-5-event-latch-lifecycle"></a>

### Lifecycle `RAM_26.5` — EX6 activity latch

For the pinned source/BIN pair, startup zero-fills `IDATA[0x26]` in the
`0x01..0x2C` indirect clear. The only runtime setters of bit 5 are the three
EX6 paths at source lines `452`, `585`, and `765`; the generated owner join maps
them to BIN PCs `0x0122`, `0x01D8`, and `0x02B9`. Raw reference-BIN bytes at all
three sites are `D2 35` (`SETB bit 0x35`, i.e. `IDATA[0x26].5`). No separate
software clear was found. The sole runtime consumer is the reset/mainline
`JBC RAM_26.5,code_2E29` at source line `6003`, BIN PC `0x225F`, verified as
`10 35 52`; its not-taken continuation is `0x2262` and its taken branch is
`0x22B4`.

The bit is a coalescing pending latch: any number of EX6 sets before one
foreground consume still represent one pending state, not an event count.
`JBC` tests and clears in one instruction, so an interrupt is admitted only
before or after that operation, never between its test and clear. A set bit
branches to `code_2E29`: if stop-state `RAM_2B.0` is active and `RAM_5A` is
below `0x0B`, `XDATA[0xF873]` is incremented unless it is already `0xFF`; when
the resulting value is at least `CODE[0x606F]`, the code restores
`RAM_26.1` and clears `RAM_2B.0`. The set-bit path then resets `RAM_5A` and
continues without the ordinary age increment. With no pending bit, the code
increments `RAM_5A` and mirrors nonzero results to `XDATA[0xFA95]`; when
`RAM_2B.0=0` and the count reaches `0x16`, it enters the stop-state path,
clears `RAM_26.1`/`.7`, and zeros the runtime fields listed at source
`6020..6040`. These are source counters, not calibrated durations.

The reset-started pulse/control pair
`RESET-EX6-HSP-QUEUE-PUBLISH-01` and
`RESET-EX6-HSP-QUEUE-PUBLISH-CONTROL-01` reaches the first-foreground checkpoint
`0x2130` with `IDATA[0x26]=0x20` after the P1.3 pulse, versus `0x00` without
the pulse. It proves a pending bit at that checkpoint in this simulator
profile, but stops before the consumer at `0x225F`; it does not qualify the
natural recovery threshold, stop transition, event cadence, physical pin
mapping, or the meaning of this latch on other images. The input scenarios and
measured snapshots are retained in the module `vectors.json`; statuses are
unchanged.

### Multi-context state byte `IDATA[0x27]`

The pinned bit index finds 38 named direct operands for `RAM_27` and no
whole-byte operand. Its startup clear occurs in the same indirect range that
covers `0x27`. Exact sites are in the generated index; the semantic joins are:

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0` (`0x38`) | `code_19FF` and `code_ACD9` clear the flag. In the film-model arithmetic path, underflow and zero-result branches clear it; the opposite subtraction branch sets it. | Selects `R4` versus `R5` temperature-derived coefficient and selects the subtractive versus additive update of `XDATA[0xF83F]`; the result also determines the subsequent `XDATA[0xF83D]` update. | The source ties these uses to film-coefficient calculations, but the byte-scale arithmetic, natural call conditions and reference-BIN equivalence remain separate contracts. |
| `1` (`0x39`) | Cleared with bit 2 at `code_1C3`; at `code_250`, receives the prior value of bit 2. | `code_1E7` tests it together with bit 2 before choosing the capture interval path. | Source establishes a two-stage capture-state handshake with bit 2, not the complete tooth/synchronization state machine. |
| `2` (`0x3A`) | Cleared at `code_1C3`; `code_1E7` sets it only if both bits 1 and 2 are clear. `code_250` copies it into bit 1 then clears it. | The same `code_1E7` pair-test routes to the alternate interval path when either stage is already set. | The source-visible set/copy/clear sequence is explicit; natural interrupt cadence and reset interaction remain open. |
| `3` (`0x3B`) | `code_250` sets it when `R6==0x38`; `code_100` clears it on the other tested `R6` path. | At the start of `IEX6_0`, the set bit selects the `code_E0` capture branch, which updates `CCL3:CCH3`, clears `IRCON0.5`, advances `R6`, and schedules the next compare. | This is a capture-sequencing selector in the pinned source, not proof of a particular crank pattern or natural reachability. |
| `4` (`0x3C`) | In the Timer-1 path, low `P3.5` sets the bit. When `P3.5` is high, `JBC` consumes it and increments the three-byte counter at `IDATA[0xC0..0xC2]`. | It makes the source count a low-to-high sampled transition once per armed state; `P5.2` is toggled earlier in this path. | Sampling cadence, pin wiring/polarity and counter meaning are not established by the source operand alone. |
| `5` (`0x3D`) | `READ_DIAG_DA10` stores carry from the bounded arithmetic check: with `Options.5=1` it remains clear; otherwise it is set exactly when the computed byte is below `0x0E`. | `IEX6_0:code_382` copies it into `RAM_2A.2` before setting the compare-event gate. | This records the exact source predicate and propagation; no physical diagnosis is inferred from the symbolic routine name. |
| `6` (`0x3E`) | `FLAGS_INIT` loads `CODE[0x5F01].2` into the bit. | Four capture-phase paths test it before adding `LAUNCH_UOZ_OFFSET` to their angle byte and clamp the result at `0x3C`; this is a direct launch-offset enable gate. | This does not specify the complete Launch Control state machine or resolve compile/runtime profile selection. |
| `7` (`0x3F`) | Timer-1 path `code_7B6` sets it. In `DIAG_SSM`, the foreground reads it with `EAL` masked and clears it after taking a pending event. | A consumed event advances `XDATA[0xF9CE]` and can set `XDATA[0xF9C2].4` once the `CODE[0x5FB7]` period threshold is met. | This identifies a timer-to-diagnostic event latch; pin conditions and the physical actuator/diagnostic interpretation remain unresolved. |

The table joins source operands and direct consumers only. It does not prove
that the launch-offset calibration gate, film path, capture path and diagnostic
path are simultaneously selected, nor that every source branch occurs in the
reference BIN. No scenario is promoted by this crosswalk.

Whole-byte/indirect aliasing was separately checked for this cell. All 38
named direct-bit references map to 38 unique reference-BIN PCs with matching
instruction bytes; there is no byte-mode access to `IDATA[0x27]`. Of 122
indirect-IDATA sites, only startup clear at `j7es.asm:4658` (`0x01..0x2C`)
and the read-only `SET_RPL_RAM_PTR` site at `:15338` have target ranges that
include it. The six zero-terminated reference-BIN lists at `0xBB7B`, `0xBBAA`,
`0xBBCE`, `0xBB1E`, `0xBB63`, and `0xBAD0` exclude `0x27`; startup clear is the
only identified whole-byte/indirect access in the pinned profile. This closes
alias/init boundaries only; the capture, Launch-offset and diagnostic roles
still have independent writers/readers and cross-context lifetimes.

### Foreground consumer of sampled `P3.5` counters `IDATA[0xC0..0xC2]`

The startup clear range `0x2E..0xFF` initializes all three bytes before the
normal interrupt-enabled path. In the Timer-1 tail, a low sample of `P3.5` arms
`IDATA[0x27].4`; a later high sample consumes that bit and performs three
separate `INC @R0` operations over `0xC0`, `0xC1`, and `0xC2` (source lines
1805–1810). Each byte wraps modulo 256 independently; there is no carry chain,
so this is not a 24-bit counter.

A foreground path at source lines 11603–11634 increments `XDATA[0xF8AD]` and
compares it first with the quotient formed from `CODE[0x5F63] / 3`, then with
direct bytes `IDATA[0x00]` and `IDATA[0x01]`. On the respective equality paths
it exchanges zero with `IDATA[0xC0]`, `[0xC1]`, or `[0xC2]`; the prior counter
byte is returned in A and stored to `XDATA[0xF8AE]`. The `IDATA[0xC2]` path also
clears `XDATA[0xF8AD]`. The source computes a half-value and preserves the
original `CODE[0x5F63]` value in register operands before these comparisons;
this census does not equate those banked registers with direct bytes 0/1
without a caller-bank proof.

The source-level interleaving is bounded by the instruction and priority model.
Each Timer-1 `INC @R0` and each foreground `XCH A,@R0` is a single-byte
instruction. The priority-2 Timer-1 ISR completes before foreground resumes;
therefore a sampled edge before the selected `XCH` is included in that snapshot,
while an edge after it remains in the live counter for a later snapshot. The
three increments execute in one ISR, and no EX6-root operand accesses these
bytes, so foreground cannot observe a partially updated three-byte group. If
Timer 1 runs after `XCH` but before `XDATA[0xF8AE]` is published, that output is
the earlier snapshot while the live counter already contains the later edge;
this is a defined interval boundary, not a lost increment. These facts do not
establish foreground cadence, selected-sample meaning, physical identity of
`P3.5`, or source/reference-BIN equivalence. The three bytes remain below
initial `SP=0xC3`; their use as data does not establish a stack watermark.

The debugger-seeded C509-L probe `TIMER1-COUNTER-ROLLOVER-08CC-SEEDED` starts
at the Timer-1 tail with `IDATA[0x27]=0x10`, `P3=0x20`, `PSW=0`, and counter
bytes `FE FF 7F`. At the `0x08DF` breakpoint, the measured bytes are `FF 00 80`,
the armed byte is zero, and the PC is `0xFF0008DF` (12 Keil STATES). This
confirms independent wrap in the reference BIN for the seeded instruction path;
the SFR write is not an electrical pin stimulus and does not prove natural
Timer-1 entry or physical `P3.5` behavior. The trace and its hashes are recorded
in the module vector ledger.

Three additional debugger-seeded reference-BIN probes start at the individual
foreground exchange blocks and stop after publication to `XDATA[0xF8AE]`.
`FOREGROUND-C0-XCH-PUBLISH-SEEDED` and `FOREGROUND-C1-XCH-PUBLISH-SEEDED`
replace only their selected counter with zero, publish the old byte, and leave
`XDATA[0xF8AD]` unchanged. `FOREGROUND-C2-XCH-PUBLISH-SEEDED` starts before its
clear sequence and observes both `XDATA[0xF8AD]=0` and the old `IDATA[0xC2]`
value in `XDATA[0xF8AE]`. Expected snapshots are checked by `vecgen.py`; all
three passed. These local probes do not establish which branch is naturally
selected or how often foreground runs; source instruction and priority analysis
above supplies bounded concurrency behavior but is not a runtime timing
measurement.

Three selector probes enter the pinned BIN at the foreground calculation
starting at `0x4282`, with `PSW=0` and the firmware's `CODE[0x5F63]=0x1E`.
Seeding `XDATA[0xF8AD]` to 9, 14, or 29 makes its incremented value 10, 15, or
30, respectively; the measured path clears `IDATA[0xC0]`, `[0xC1]`, or `[0xC2]`
and publishes the former byte to `XDATA[0xF8AE]`. The C2 path also resets
`XDATA[0xF8AD]`; C0/C1 retain the incremented value. All three expected-state
checks pass. CFG places `0x4282` in reset-rooted foreground function
`MOD00_FNDF24`; the source register-bank crosswalk establishes foreground bank
0, startup's `PSW=0` precedes interrupt enable, and enabled ISR paths preserve
the interrupted bank on return. Thus, under the pinned source configuration,
the direct comparisons against `IDATA[0x00]/[0x01]` alias bank-0 `R0/R1`.
The debugger seed matches that bank. Separate reset-started default-input
vectors with no debugger RAM/SFR/port writes reach `0x4282` at 3,524,254 Keil
STATES and the first natural C0 selection at `0x42BA` after 3,753,744 STATES;
the latter observes `XDATA[0xF8AD]=10`, `PSW=0x02`, `R0=0xC0` and the expected
zero counter/publication. This confirms natural reachability and the first C0
outcome in this C509-L simulator profile; STATES are not ECU wall time. At the
first entry, `IDATA[0x27].4` is clear and all three counters are zero. The
observed `P3=0x39` is simulator SFR state, not an electrical pin measurement.
`R0` is reused as the selected counter address before the branch snapshot, so
its final value is not the earlier half-value used in the compare.

Two additional no-match vectors stop at `0x42E0`, before the following speed
branch: starting `XDATA[0xF8AD]` at 30 yields 31, and starting at `0xFF` wraps
to zero. Both runs preserve all three counters and a seeded `XDATA[0xF8AE]`
sentinel, confirming that unmatched selector values do not consume or publish a
counter in this local BIN path.

### Shared interrupt, conversion and control byte `IDATA[0x28]`

The pinned source index finds 59 direct named-bit operands for `RAM_28` across
the root, HIP9011 and boost-control sources; it finds no whole-byte operand.
Startup's indirect clear covers address `0x28`. This byte joins multiple
asynchronous paths, so the matrix records each observed writer/consumer pair
without assuming that every feature is active together:

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0` (`0x40`) | `IEX6_0:code_2ED` sets it before setting `TCON.1`. | `IE0_0:code_1651` consumes it with `JBC`; if present, it enters the pending-event branch before continuing the interrupt work. | The listing establishes an EX6-to-IE0 event handoff, not its natural event rate or complete scheduling contract. |
| `1` (`0x41`) | The fan-control routine selects `CODE[0x60C8]` (on threshold) while clear and `CODE[0x60C7]` (off threshold) while set, compares `TWAT`, then stores the resulting comparator state at `:11135`. | The state controls hysteresis on the fan route and contributes to the following `XDATA[0xF9A7].7` publication; another branch copies it to a small control result at `code_E219`. | This is the source-side threshold/state relation; fan wiring, physical temperature scale and relay output are not proved here. |
| `2` (`0x42`) | `IEX6_0:code_382` sets it before setting `TCON.1`. | `IE0_0` tests then clears it at `:1844–1850`; when `RAM_28.7` is also enabled, the selected branch programs the HIP9011 filter before returning to the common event path. | The cross-context flag is a source-visible event selector; natural coincidence and SPI waveform are separate evidence. |
| `3` (`0x43`) | Both inline Timer-1 ADC branches set it after accepting a sample; the EX0 knock macro sets it before its channel-7 conversion; the EX0 throttle event path sets it after the generic ADC helper returns. | The generic helper, selector-2 helper, and both Timer-1 branches clear before conversion and use `JBC` after the result read to consume an invalidation and restart. The knock macro does not consume the bit itself. | One shared, one-bit sample-invalidation handshake, not a conversion counter or universal ADC state machine. The cross-context transition table below records the source-visible roles; natural collision/retry timing and indirect aliases remain open. |
| `4` (`0x44`) | `IE0_0` sets it at its common completion tail (`:2471`). Arithmetic callers clear it before using `MD0..MD5`; they test or consume it after reading the result, with the boost-control path using `JBC`. | A set latch redirects the caller into its repeat path; observed callers include the DAD stop calculation, 16-bit arithmetic in engine/ignition/fuel paths, speed-index calculation and boost control. | Source proves the shared interrupt-to-caller retry handshake. Whether every retry is specifically caused by accelerator-register interference, and its worst-case latency, need hardware/runtime qualification. |
| `5` (`0x45`) | `code_549A` stores the carry from `CJNE CODE[0x60E0],RPM_1`; on the pinned 8051 semantics it is set strictly when `RPM_1 > CODE[0x60E0]`. `code_AC0E` clears it on the idle-control path. | Gates stepper scheduling, a high-RPM load/fuel path, and oxygen-sensor learning (`code_77E`, `code_17BA`, `code_1BD6`, `code_565E`); it also affects selected throttle-correction branches. | The threshold's source comment associates it with disabling knock control; consumers reuse the predicate. Exact calibrated RPM, call cadence and complete behavior stay with their subsystem contracts. |
| `6` (`0x46`) | `IEX6_0:code_310` sets it when a prior captured `CCL3:CCH3` baseline exists and the new delta is published to `RAM_38:RAM_39`. | `code_2E90` consumes it with `JBC`, then snapshots the delta under a short `EAL` mask and uses it in the following calculation. | This is a capture-delta availability handoff; it does not close the consumer's full call/reachability or unit conversion. |
| `7` (`0x47`) | `FLAGS_INIT` loads `CODE[0x5F00].7`; the adjacent source comment labels the option HIP9011. | Gates HIP9011 filter setup and the `DIAG_DD_NOISE_ERROR` route; that diagnostic also folds the bit into its existing carry-qualified decision. | This is a configuration-derived source flag. The selected hardware population/profile and reference-BIN identity remain unconfirmed. |

Because bits 0/2 are interrupt-event selectors and bits 3/4 are shared retry
latches, this byte participates in several cross-context protocols rather than
being a homogeneous status word. This matrix does not close atomicity, all
enabled call graphs, external pin/driver timing, or source-to-image provenance;
no scenario is promoted.

The capture-delta handoff uses bit 6 together with the adjacent pair
`IDATA[0x38..0x39]`. In EX6, `code_310` stores the low/high unsigned modular
delta at BIN `0x0388/0x038D`, then sets `RAM_28.6` at `0x038F`; the first
capture instead seeds `RAM_36:RAM_37`. The foreground consumer claims the bit
with `JBC` at `0x2324` and, on that route, disables `EAL` before loading both
delta bytes at `0x232C/0x232E`. Three other direct pair readers also surround
both loads with `EAL=0` (`0x0CC1/0x0CC3`, `0xE45B/0xE45D`,
`0xE126/0xE128`), so the pinned source excludes EX6 tearing those snapshots.
The claim-to-mask gap is different: an admitted EX6 can replace the pair and
re-set the handoff bit before the foreground snapshot, leaving the bit pending
after the current pass has consumed the new pair. This permits a repeated
consumer pass conditionally; no natural overlap has been measured. The
`ENG_STOP` zero stores at `0x2288/0x228A` are sequential and have no local
`CLR EAL`; EX6 admission and baseline-gate state at that specific point remain
unresolved. Four isolated Keil C509-L probes establish only the local baseline
and modulo-subtraction results; see `../_generated/capture-delta-pair-vectors.generated.json`
and `SPEC-reset-007`.

The whole-byte alias audit finds 59 named direct-bit references at 59 unique
reference-BIN PCs and no byte-mode direct operation for `IDATA[0x28]`. Its only
indirect target ranges are startup clear `0x01..0x2C` and read-only
`SET_RPL_RAM_PTR`; none of the six pinned-BIN selector tables contains `0x28`.
Startup clear is the only identified whole-byte/indirect access to this cell.
This closes alias/init boundaries, not natural collision or retry timing.

#### ADC sample-invalidation handshake for `IDATA[0x28].3`

The pinned-source direct-bit xref lists the complete named-operand set for this
bit. Its role depends on which acquisition context is active; the same bit is
not a per-channel busy flag or a count of missed samples.

| Acquisition context | Before conversion | After result read | Cross-context effect |
|---|---|---|---|
| Timer-1 inline branch, `j7es.asm:1713–1724` | Clears the latch, selects the configured ADC mode, starts a conversion and polls `ADCON0.4`. | Reads the result; `JBC` clears and restarts if invalidated. A clean result sets the latch before accumulation/publication. | A completed interrupt-side sample leaves a marker for a suspended lower-priority conversion. The forced priority-nesting trace establishes the configured EX0 → UART0 → Timer-1 → EX1 nesting order; it does not inject ADC overlap. |
| Timer-1 alternate branch, `j7es.asm:1744–1754` | Same clear/start/poll sequence with `ADCON1=3`. | Same `JBC` retry; clean result sets the latch before lookup/publication. | Same handoff role; the accumulator format and selector differ from the first branch. |
| Generic ADC helper, `j7es.asm:12353–12369` | Clears the latch, copies caller `B` to `ADCON1`, starts with `ADDATL=0`, then polls `ADCON0.4`. | Reads `ADDATH`; `JBC` clears and restarts, otherwise returns the byte. It does not set the latch on return. | Used by foreground callers and by the EX0 throttle event routine. A Timer-1 conversion that runs over a suspended helper can make the resumed helper discard its pre-interrupt result. |
| Selector-2 acquisition helper, `j7es.asm:19521–19546` | Clears the latch, selects `ADCON1=2`, starts and polls `BSY`. | Reads both ADC bytes; `JBC` clears/restarts, otherwise packs the sample and returns. It does not set the latch on acceptance. | A consumer of invalidation while running in foreground; its direct BIN route and natural overlap are not established. |
| EX0 knock macro, `j7es_hip9011_m.asm:2–27`, expanded at `j7es.asm:1008` | On its selector match, sets the latch before starting `ADCON1=7`; waits for completion and computes the knock sample. | The macro has no local `JBC` consumer and leaves the set bit for the interrupted context. | Signals that a lower-priority conversion may have been displaced by this event-side acquisition. The forced vector does not measure an overlapping ADC transfer. |
| EX0 throttle event path, `j7es.asm:19743–19751` | Calls the generic helper, which performs its own clear/start/poll/retry loop. | Sets the latch immediately after the helper returns, before the event routine continues. | Propagates an event-side conversion to a suspended lower-priority caller; the branch is source-visible but its natural input/event cadence is unmeasured. |

The symbol suffixes in this table are not BIN addresses. The ASEM-51 listing
resolves the relevant source labels to actual PCs (`j7es.lst` SHA-256
`D8D7B2E208DD212C9126FA2FCFF742B431ED0529F9D690009427ABA30E60336D`):

| Source label / operation | Actual ASEM PC | Reference-BIN instruction |
|---|---:|---|
| `code_A5A2` / generic-helper entry | `0xAE85` | `MOV ADCON1,B`; helper latch clear immediately precedes at `0xAE83` |
| `code_A5A8` / generic-helper busy wait | `0xAE8B` | `JB ADCON0.4,0xAE8B`; result `JBC RAM_28.3,0xAE85` at `0xAE90` |
| `code_E7C6` / selector-2 entry | `0xDCD7` | `CLR RAM_28.3`; `MOV ADCON1,#2` at `0xDCD9` |
| `code_E7CE` / selector-2 busy wait | `0xDCDF` | `JB BSY,0xDCDF`; result `JBC RAM_28.3,0xDCD9` at `0xDCE7` |
| `code_E8CF` / EX0 throttle event routine | `0xDDF4` | `MOV DPTR,#0xF98C`; the post-helper `SETB RAM_28.3` is at `0xDE00` |
| EX0 knock macro expansion | `0x0456` | `SETB RAM_28.3` before `ADCON1=7` |

At these actual addresses the pinned reference BIN has matching bytes and
decoded instructions; this is consistent with the full ASEM image audit, which
resolves 1,585/1,585 active labels to matching three-byte anchors. The older
numeric-suffix report was not an address map and must not be used to claim that
these helper routines are absent from the BIN. Eight measured single-step
vectors for the generic/selector-2 clear-and-retry helpers and EX0 producer
instructions are listed in `sensors/SPEC.md`; they confirm local transitions,
not a natural ADC overlap or maximum retry count.

#### Family-clock consequence of the ADC selector values

The C509-L manual maps `ADCON1.ADCL0` to bit 7 and `ADCL1` to bit 3;
`ADCL1:ADCL0 = 00/01/10/11` selects `fOSC/4`, `/8`, `/16`, or `/32`, and
requires `fADC <= 2 MHz` (manual §6.6.3, Figure 6-48; see the
[official manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf)).
At the user-confirmed family nominal `fOSC=16 MHz`, only `/8`, `/16`, and `/32`
satisfy that limit.
This conversion-clock decode does not infer the selected analog pin or qualify
sample-source impedance.

The pinned source has 20 static call sites to `READ_ADC`. Their caller values
and conversion-clock selections are:

| `B` written by caller | Source call sites | `ADCL1:ADCL0` | C509-L divider | At 16 MHz |
|---|---|---:|---:|---|
| `0x00` | `j7es.asm:5512,6577,7989,8078,8113`; `j7es_idling.asm:964,994,1011` | `00` | `/4` | `4 MHz`, over limit |
| `0x01` | `j7es.asm:5475,6788,19748` | `00` | `/4` | `4 MHz`, over limit |
| `0x03` | `j7es.asm:5600,7304`; `j7es.asm:5883` when selector bit is clear | `00` | `/4` | `4 MHz`, over limit |
| `0x04` | `j7es.asm:5380,6565` | `00` | `/4` | `4 MHz`, over limit |
| `0x05` | `j7es.asm:5883` when selector bit is set | `00` | `/4` | `4 MHz`, over limit |
| `0x06` | `j7es.asm:11197` | `00` | `/4` | `4 MHz`, over limit |
| `0x08` | `j7es.asm:6571` | `10` | `/16` | `1 MHz`, within limit |
| `0x52` or `0x56` | `j7es.asm:7385`, selected by the adjacent configuration gate | `00` | `/4` | `4 MHz`, over limit |
| `0x59` | `j7es.asm:7363` | `10` | `/16` | `1 MHz`, within limit |

Thus 18 of the 20 call sites select `/4`; the two remaining sites select
`/16`. Other source conversion starts also select `/4`: Timer-1's configured
`0x53/0x55` pair (`j7es.asm:1716`), its fixed `0x03` branch (`:1747`), the
selector-2 helper's `0x02` (`:19525`), and both HIP9011 macro writes of `0x07`
(`j7es_hip9011_m.asm:6,78`). Reset's `ADCON1←0` initialization likewise
selects `/4` if a conversion subsequently starts without a prescaled rewrite.
No pinned-source conversion start identified in this census selects `/8` or
`/32`.

This is a source configuration finding, not proof that an ADC conversion fails:
the actual ECU silicon/profile has not been matched to C509-L, and simulator
repeatability does not establish analog accuracy. It does mean that the common
`/4` paths at 16 MHz—and even at the 12-MHz Keil project setting (`3 MHz`)—are
outside the C509-L manual's stated conversion-clock limit. Keil results remain
useful for digital control-flow and register-transition checks, but cannot
qualify ADC result accuracy or physical conversion time for those settings.
The prior `N≤6` busy-poll allowance for `ADCON1=0` remains conditional on an
ADC-valid clock profile; it is not a valid timing bound for the confirmed
16-MHz `/4` setting. The choice to preserve the legacy register values versus
change them for a qualified target is deliberately not made by this census.
The manual's shaded clock-combination warning and source values are recorded
for later sensor/target qualification.

The latch is level-like and coalescing: repeated `SETB` operations do not count
events. The acquisition paths that implement clear-and-retry semantics clear a
previously pending value before starting their own conversion; the EX0 knock
macro is an event-side producer and does not do that clear. The test-and-clear
is one instruction, but the entire ADC transaction is not protected by a
critical section. The pinned
source therefore defines the local retry branches and the intended nested
handoff shape; it does not prove a maximum number of retries, absence of every
clear/set ordering race through indirect aliases, or natural BIN/ECU collision
frequency. These limitations remain under `OQ-RESET-008` and
`OQ-SENS-013`; no scenario status is inferred from this static crosswalk.

### Start, operating-mode and injection-state byte `IDATA[0x2A]`

The generated index finds 66 direct named-bit operands for `RAM_2A` and no
whole-byte operand. The startup indirect clear covers `0x2A`. Several bits
form a start-to-running state group, while others feed injection selection or
capture-event logic; they are not one interchangeable mode flag.

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0` (`0x50`) | Set on fuel-calculation paths at `code_1F3B`/`code_20B1`; another branch copies `XDATA[0xFF53].0` into it at `code_20BD`. | Selects a half-duration branch and a paired-operation addition (`CODE[0x60D9]`), and is copied into bit 2 of the injector-sequence selector before `CODE[0xA558]` lookup. | The flag is a dynamic injection-calculation selector. Its physical injector pairing and natural writer order are not established by these direct references. |
| `1` (`0x51`) | Set during startup initialization (`:5325`, `:8279`); the start-exit routine later stores the carry from `RPM_XX − CODE[0x605A]` and clears it when the full-exit threshold path is taken. | The start-fueling branch at `:3568` uses it to admit the higher-pulse segment; the startup logic also consumes it while maintaining the `XDATA[0xF829]` start-period counter. | This is a start-threshold state, distinct from bit 3's full-exit state. Calibrated RPM and real startup timing remain separate items. |
| `2` (`0x52`) | `IEX6_0:code_382` copies `RAM_27.5` into the bit. | Capture-event compare paths use it to select whether the calculated channel/event compare is enabled and to restore the saved `IEN2.2` state. | Source proves propagation of the DA10 predicate into capture scheduling, not its physical meaning. |
| `3` (`0x53`) | Set during startup/stop re-entry at `:5310` and `:8277`; cleared at `code_455F` once `RPM_XX` reaches the temperature-indexed full-start-exit threshold. | Gates startup versus running branches across Timer-1, IEX6, foreground fuel/load and periodic paths; the reset/stop path uses it to choose the associated state transition. | This is a broad source-side start-mode latch; no claim is made that the listed consumers are active in every configuration. |
| `4` (`0x54`) | Set with bit 3 on startup/stop entry; cleared by the full-exit branch and consumed by `JBC` at `code_4B24`. | Selects a one-shot start/recovery branch in the idle-to-operating transition and is also tested when selecting throttle-position targets. | The exact purpose of the one-shot branch is left at its observed control-flow effect; no independent application-level meaning is assigned. |
| `5` (`0x55`) | Set with bit 6 at `code_45AA` on the start-entry path; cleared at `code_4CD7` and `code_4EEB` on the transition-to-operation paths. | Together with bit 6, selects the startup-specific fuel branch at `code_1DFF`, which computes the small/large start quantity before common fuel processing. | This is an entry/transition state pair in the source; natural transition cadence and reference-image equivalence remain open. |
| `6` (`0x56`) | Cleared on the stop/reinitialization branch at `code_4369`; set at `code_45AA`, `code_4CD7`, and `code_4EEB` when start/operating processing is entered. | Gates Timer-1 output servicing, load/fuel and sensor diagnostics, the `DIAG_SSM` route, commanded-reset stepper wait, selected diagnostic commands, and one reply format (`:689`, `:3C49`, `:59B0`, `:B0E7`, `:D8CC..D900`, `FMT_RPL_WDBLI`). | This is a broad operating-state gate with multiple consumers. Exact lifecycle, natural transitions, and protocol-visible error semantics need separate call-graph and BIN evidence. |
| `7` (`0x57`) | Set at `code_4F04` when `XDATA[0xF890]` is zero on the associated transition branch. | `code_20B0` combines it with `Hardware.5` and `Options.7` to choose whether the fuel calculation copies `XDATA[0xFF53].0` or forces the paired-mode selector. | The source closes only this gate equation; the calibration/runtime meaning of `F890` and hardware profile are not inferred. |

The source shows interacting start and running modes but does not prove their
natural transition sequence or that the reference BIN has the same gates.
Whole-byte/computed aliases, event order across Timer-1 and EX6, and natural
protocol reachability remain open; this crosswalk does not promote scenarios.

The separate alias check finds 66 named direct-bit references mapped to 66
unique reference-BIN PCs and no byte-mode direct access to `IDATA[0x2A]`. The
startup clear initializes the byte to zero. `SET_RPL_RAM_PTR` is the only other
indirect path whose range includes it; among its six pinned-BIN selector lists,
only the list at `0xBAD0` contains `0x2A`. That is a potential read-only
whole-byte response-serialization alias, not a writer. The list's natural
selection remains protocol-dependent. In 8051 bit space, bit address `0x51`
still names `IDATA[0x2A].1`, not byte address `IDATA[0x51]`.

### Operating-mode, cutoff and adaptation byte `IDATA[0x2B]`

The generated direct index finds 87 named bit operands for `RAM_2B` and no
whole-byte operand. The startup indirect zero-fill covers this address. This
byte mixes engine-state, operating-mode, fuel-cut, knock, purge and lambda
adaptation state; the bit-level source joins are:

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0` (`0x58`) | Set during startup entry and after the foreground missing-event counter reaches `0x16`; cleared after the recovery timer `XDATA[0xF873]` reaches `CODE[0x606F]`. | Gates DAD/engine processing and boost control. The boost source comment explicitly classifies set as the engine-off inhibit. `SET_FW_VARIANT` also conditions the `Options`/`CODE[0x5F03]` firmware-variant write. | This is a stop/recovery gate, not a direct engine-speed measurement; natural stall/recovery transition and board meaning stay open. |
| `1` (`0x59`) | Runtime set/clear transitions surround the throttle-target comparison against closed/open tables `CODE[0x8AC0]`/`0x8AE0`; reset initialization clears it. | Selects the open-throttle target branch and is snapshotted into `RAM_2C.1`. It is reused by ignition, fuel, idle-transition, diagnostics and wideband-delay paths; when cleared, the closed-throttle/idle route is selected. | The source provides threshold transitions and consumers, but the physical throttle calibration and all call-order interactions require the throttle/idle contracts. |
| `2` (`0x5A`) | `code_E924` stores carry from `CODE[0x6EEF] − THR_CODE` at the `RPM_RT_32` index; therefore it is set strictly when `THR_CODE > threshold`. | `code_E971` uses the bit to select the throttle-related ignition-correction branch. | This is a table-derived angle-correction gate, not a generic “throttle active” flag. Axis scale and correction ordering are specified separately. |
| `3` (`0x5B`) | The source updates it from the RPM comparator at `code_4819` using separate `CODE[0x60E9]`/`CODE[0x60EA]` thresholds according to its prior state; transition paths at `code_4CD7` set it and `code_4EEB` clear it. | Selects fuel-injection enable/disable behavior and the fuel-cut versus running exhaust-temperature lookup (`code_B6E5`). | It is a fuel-cut hysteresis/state gate in this source profile; exact natural entry/exit timing and output recovery remain separate contracts. |
| `4` (`0x5C`) | Set by the NB learning initializer and the WB learning path; cleared by startup/operating resets and by source fault/eligibility branches. | `NBL_LEARN` branches on it before initialization/update; WB handling tests it to select the delay/restart path. It is also cleared when oxygen-sensor or related adaptation prerequisites fail. | This is shared NB/WB adaptation lifecycle state, not proof both implementations are compiled or active together. |
| `5` (`0x5D`) | `code_45B1` updates it from the RPM/filling-indexed `CODE[0x63D3]` zone bits and its previous value; startup/adaptation-reset helpers clear it. | Gates the knock-correction enrichment branch and the temperature/noise-qualified knock-control/learning route; also adjusts the bounded knock-related timer/threshold calculation at `code_525A`. | This records the calibrated-zone state and its consumers; it does not establish a physical knock event or cylinder identity. |
| `6` (`0x5E`) | Set in the hardware-present startup path; cleared when the purge interval expires; set again on the hot-purge rearm route. | Selects cold/hot adsorber-purge timer and duty calculation; `Hardware.1`, `Hardware.0`, temperature and `RAM_7B` gates surround its reads. The completed purge path clears the shared adaptation state bit 4. | This is a purge-cycle state latch under hardware/configuration gates; the fitted valve, driver polarity and external emissions hardware remain unconfirmed. |
| `7` (`0x5F`) | Cleared at startup; `NBL_LEARN` sets it after the temperature/configuration eligibility checks; a separate learning/reset route clears it. | Stops the NB learning body after the latch is set, participates in the WB threshold/restart decision, and gates one adsorber branch. | It is a cross-subsystem learning/eligibility latch; its complete lifetime and intended sharing across narrowband/wideband profiles remain open. |

The generated direct index has no whole-byte operand for this cell, but the
separate `OLT_DIAG_REQUEST` pointer lists at `0xBB1E`, `0xBB7B` and `0xBBAA`
contain address `0x2B`. The generated `_generated/ram-pointer-table-audit.md`
resolves seven literal helper calls to six unique lists and byte-matches each
source list against the pinned BIN. Their request handlers pass the lists to
`SET_RPL_RAM_PTR`, which copies each listed byte into the response buffer. The
startup zero-fill initializes the byte before runtime writers; a diagnostic
response can therefore expose its current composite state, not just one named
bit. Natural command routing, cross-context atomicity, feature-profile
selection, transition ordering and reference-BIN provenance remain open; no
scenario status is promoted.

### State snapshots and lambda hysteresis byte `IDATA[0x2C]`

The generated direct index contains 43 named bit operands for `RAM_2C`, with no
whole-byte operand. The startup zero-fill range `0x01..0x2C` clears this byte.
Seven bits have direct references; bit 4 has none in the index, which does not
prove that the bit is semantically unused. Source writers and consumers join as
follows:

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0` (`0x60`) | In the EX0/IE0 calculation path, the `CODE[0x5FAA]` stationary-GBC threshold is compared with `XDATA[0xF9BD]`. One branch retains the old bit; the other subtracts the prior two-byte `XDATA[0xF9BA..0xF9BB]` value from the current intermediate and updates the bit from carry only when the difference is nonzero. | The retained/new carry selects the branch toward `code_1B1A` versus the ordinary `code_1A97` film-calculation continuation. | The table comment identifies the calibration as stationary GBC for suppressing film calculations. Exact carry interpretation across the helper, physical stationary-state meaning and natural ISR reachability remain unverified. |
| `1` (`0x61`) | `FLAGS_INIT` copies `RAM_2B.1` into this bit using a separate bit read/write. | `REG_IDLE` and its idle-control consumers select the open-throttle/operating versus closed-throttle/idle route. | This is a snapshot at each `FLAGS_INIT` call, not an atomic pair with bit 3 or proof that both routes are reached in one pass. |
| `2` (`0x62`) | Set at `code_27EB`, conditionally set in startup recovery, and set by `code_B304`; cleared after the elapsed `XDATA[0xF9D4]` reaches `CODE[0x60D8]` or by the low-RPM `ADAPT_SSM` branch. | Gates a zone-table bit in `XDATA[0xF933]`, temperature/learning and heater-diagnostic paths, plus throttle/RPM transition branches. | A shared start/operating-transition gate is the narrow source-level description; its lifecycle combines distinct callers and cannot be reduced to one timer or one feature. |
| `3` (`0x63`) | `FLAGS_INIT` copies `RAM_2B.5` into this bit. | `KNOCK_CORR_UOZ` and `KNOCK_CORR_UOZ_AND_LEARN` branch on the copied state before their indexed knock-correction work. | It snapshots the source's knock-zone state; it does not encode knock-event detection or cylinder identity. |
| `4` (`0x64`) | No direct named-bit writer or reader was found by the generated index; the startup clear range includes the byte. | No direct named-bit consumer in the pinned source index. | Computed aliases, macro effects or external observation are not ruled out by the direct-operand scan. |
| `5` (`0x65`) | Cleared at knock-processing entry; the knock correction routines can set it. The later foreground path ORs it with `XDATA[0xF9B6].0` and stores the result back to both latch state and the XDATA status byte. | A set latch raises indication bits in `XDATA[0xF4C9]` and contributes to the knock-status publication in `XDATA[0xF9B6]`. | This is a knock-event/indication latch in the pinned path, not proof that a physical knock event or a particular cylinder was detected. |
| `6` (`0x66`) | Narrowband control sets it at `code_A6DA` and clears it at `code_A6F0`. | Selects the NB transition/delay branch; the branches publish distinct state codes to `XDATA[0xF883]`, reset direction-specific delay state, and select `CODE[0x890B]` versus `CODE[0x880B]`. | It is an NB phase latch in this source path. It does not prove concurrent NB/WB execution or define wall-time for either delay table. |
| `7` (`0x67`) | The NB path selects one of two calibrated switching thresholds according to the previous state and hardware variant, compares the adjusted ADC value, then stores the inverted carry. The WB path stores carry from `AFR − ALF_2`. | NB learning uses the bit to initialize/reset accumulated correction and choose add/subtract direction; WB uses it to add or subtract the bounded correction step. | This is a shared lambda comparison/polarity state with profile-specific writers. The sources do not prove that NB and WB writers are simultaneously active; voltage/AFR physical scales remain separate contracts. |

This closes direct ownership and the immediate named-bit consumers only. The
byte combines EX0 calculation state, an idle-mode snapshot, knock state and
lambda-control state; those roles must not be merged into one lifecycle. The
read-only `OLT_DIAG_REQUEST` pointer lists at `0xBB1E`, `0xBB63`, `0xBB7B` and
`0xBBAA` also contain address `0x2C`; the generated source/BIN audit confirms
these memberships and exact byte equality. Their handlers use
`SET_RPL_RAM_PTR` to copy the complete byte to the response buffer. Startup
zero-fills it before runtime writers. Macro expansion, cross-context races,
natural call order, enabled feature profile and reference-BIN identity remain
open. No scenario status is promoted.

### Crank, sensor-diagnostic and learning-state byte `IDATA[0x25]`

The generated index finds 35 named-bit operands and four whole-byte operands
for `RAM_25`. Startup/command reset clears the byte; the main foreground path
also applies the configuration mask `CODE[0x60DD]`, and diagnostic publication
uses `RAM_25 & CODE[0x60DD]` in `XDATA[0xF4CD]`. Thus the named state bits are
not equivalent to an unfiltered diagnostic byte. Direct roles are:

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0` (`0x28`) | `DIAG_DD` compares the calculated noise level with the RPM-indexed minimum `CODE[0x77EF]`. Above threshold, `XDATA[0xF985]` increments and the bit sets on counter wrap; below threshold the counter decrements and the bit clears when it is already zero. | `KNOCK_CORR_UOZ` and `KNOCK_CORR_UOZ_AND_LEARN` OR this bit with the two knock-noise error bits; when any is set, spark retard is bounded by `CODE[0x60B4]` and the normal per-cylinder correction path is bypassed. | This is a noise-level diagnostic/degraded-knock-path latch, not proof of a knock event. Its counter cadence and physical noise scale remain separate contracts. |
| `1` (`0x29`) | No direct named-bit writer or reader was found in the generated index. Whole-byte initialization and `CODE[0x60DD]` masking can still change it. | No direct named-bit consumer is identified. | Direct-index absence does not prove the bit is unused or reserved. |
| `2` (`0x2A`) | Crank/capture interval checks set it when the compared event spacing enters the `code_23B` recovery branch; a later `RAM_5==3` event-sequence path clears it. | The foreground startup-exit path adds the bit into `XDATA[0xF98B]`; reaching `0x0A` sets `RAM_22.0`. | The source supports an event-spacing anomaly contribution to a bounded startup counter, but not the intended diagnostic name, natural triggering rate or physical wheel profile. |
| `3` (`0x2B`) | Cleared after the configured heater-readiness wait; set by the oxygen-sensor heater inactivity timer and by a separate temperature/status-qualified branch. | Gates the heater control/pause branch and is ORed with other sensor/adaptation status bits to inhibit narrowband learning and enter alternate lambda handling. | The source identifies the associated calibration as oxygen-sensor-heater timing, but exact hardware driver polarity and fault-lamp mapping are not proven here. |
| `4` (`0x2C`) | Set when the narrowband direction-specific timer `XDATA[0xF8A6]` reaches `0x63`; the path then clears `RAM_2B.4` and calls `CLR_ADAPT_FUEL`. | Combined with `.3` and `.5` as a gate before narrowband learning and the fallback wideband-learning entry. | This is a timed lambda-control abort/status bit in this path; it is not independently identified as a sensor failure. |
| `5` (`0x2D`) | Set when the other narrowband timer `XDATA[0xF89F]` reaches `0x64`; it shares the adaptation-clear and fuel-adaptation-reset tail with bit 4. | Combined with `.3` and `.4` in the same foreground lambda-learning gates. | It is a second timed lambda-control abort/status bit; source does not establish that both timer branches can be active together. |
| `6` (`0x2E`) | The DSA diagnostic clears it when the movement flag `RAM_2D.5` is set; otherwise, under `Options.4`, it checks RPM and GBC operating-point gates and sets it after the `CODE[0x60F4]` interval. | When set it suppresses the GBC idle-to-load correction and blocks the Launch/PXX fuel-cut qualification branches that otherwise require speed-sensor state. | The surrounding source labels the routine DSA diagnostics. Vehicle-speed thresholds, timer wall-time and the exact external sensor/board path still require validation. |
| `7` (`0x2F`) | The idle adaptation routine sets it after `TWAT >= CODE[0x608A]`, vehicle speed `XDATA[0xF8AE]==0`, absolute `DELTA_RPM_XX >= 0x14` and the `XDATA[0xF986]` counter reaches `0x0C`; failed prerequisites and the transition-to-working-mode path clear it, with the latter also resetting that counter. | No direct named-bit reader was found. As part of the whole-byte state it is subject to `CODE[0x60DD]` masking and may appear in the `XDATA[0xF4CD]` diagnostic publication. | The writer-side qualification is idle/stationary, but the bit's diagnostic identity and intended downstream consumer are not established. Counter period and natural mode-transition ordering remain unresolved. |

Whole-byte access is limited in the generated index to reset clears, the
`CODE[0x60DD]` retention mask, and the masked diagnostic-byte publication. The
byte-level joins clarify adjacent state but do not close indirect/computed
aliases, status-mask calibration meaning, feature coactivity, physical sensor
qualification or reference-BIN identity. No scenario status is promoted.

### Vehicle-motion and air-conditioning byte `IDATA[0x2D]`

The generated index finds 21 named bit operands for `RAM_2D` and one
read/modify/write whole-byte operand. At source line 4652, the common
initialization path applies `RAM_2D &= 0x1F` before zero-filling `0x01..0x2C`
and `0x2E..0xFF`: bits 5–7 are cleared there, while bits 0–4 are retained.
Reference BIN bytes `53 2D 1F` at PC `0x198E` match that instruction. No direct
named-bit operands for bits 0–4 were found, so their retained state must not be
silently normalized.

The `OLT_DIAG_REQUEST` source table at `0xBAD0` includes `RAM_2D`; the generated
table audit confirms this membership and pinned BIN bytes `4E 57 5E 2A 6D 6B
2D 59 5C 74 75 00`. In the command-`0x0D`
path (`code_E596`), the firmware passes `0xBAD0` to `SET_RPL_RAM_PTR`. That
helper reads each listed `IDATA` byte and copies it to the response buffer, so
this is a whole-byte read alias and bits 0–4 can be included in that response.
This proves the serializer path, not that a particular diagnostic session
reaches it or that the retained low bits have a defined semantic value.

| Bit | Pinned-source writer and condition | Direct consumer / propagated effect | Boundary |
|---|---|---|---|
| `0..4` (`0x68..0x6C`) | No direct named-bit writer or reader appears in the generated index. The common initialization mask preserves these five low bits. | No named-bit consumer is identified; the `OLT_DIAG_REQUEST` whole-byte serializer can copy `IDATA[0x2D]`, including these bits. | Their source/retention meaning and reset seed remain open; preservation is not evidence that the prior values are valid. |
| `5` (`0x6D`) | `code_5612` stores the borrow from `threshold − XDATA[0xF8AE]`. If previously clear, the threshold is `CODE[0x60F1]` and the bit sets only when speed is strictly above it. If previously set, `CODE[0x60F0]` is used and the bit remains set only while speed is strictly above the lower threshold; equality clears it. | It is consumed as the vehicle-moving state by DSA diagnosis, GBC idle-to-load correction, idle-speed minimum selection, and idle adaptation. A moving state clears the DSA fault latch `RAM_25.6`. | The code explicitly labels the two calibrations as upper/lower vehicle-speed thresholds. The physical speed input, units at the ECU boundary and calibration values remain separate questions. |
| `6` (`0x6E`) | Set at the air-conditioning re-enable branch `code_5484`; cleared at `code_5415` on the speed/continuous-operation exit path. | Selects A/C-related idle-speed reduction/minimum, chooses the A/C transient correction coefficient, and enters the A/C compressor/fan compensation branch. | This is an A/C compensation state in source, not proof of compressor command or fitted wiring. Exact joint guards and the continuous-time counter's wall-time remain open. |
| `7` (`0x6F`) | When the `CODE[0x5EF9].4` A/C fan feature is enabled, previous state selects `CODE[0x71C4]` versus `CODE[0x71C5]` for the coolant-temperature comparison. The delayed result updates this bit. | The state selects the hysteresis threshold and gates an A/C idle-speed adjustment; the result is also copied into `XDATA[0xF9A8].7`. | The source proves a calibrated thermal state and software mirror, not a particular electrical fan output or its polarity. |

These direct joins do not close retained low-bit semantics, computed aliases,
source-to-BIN identity, sensor scaling or physical A/C/fan actuation. No scenario
status is promoted.

### Mixed output/diagnostic state byte `IDATA[0x2E]`

The generated index records 29 named-bit operands and one whole-byte read for
`RAM_2E` (30 references total: 6 reads and 24 writes). Startup's indirect clear
includes `0x2E`; later common initialization and reset helper also set bit 0.
The only direct whole-byte reader is `MOV A,RAM_2E` at source `code_DFF1`, BIN
PC `0xD4E9` (`E5 2E`); it immediately applies `ANL A,#0xF0` (`54 F0`) and rejects
a new low-nibble output-test setup when any upper-nibble state is active. None
of the six pinned `OLT_DIAG_REQUEST` pointer lists contains `0x2E`, as confirmed
by the generated source/BIN table audit; the generic indirect-copy helper alone
does not prove that a list selects this byte. The byte is not one uniform state:
low bits feed normal output-control paths, while the upper nibble is a
diagnostic-output-test guard/state.

| Bit | Source writers and direct consumers | Bounded interpretation / unresolved boundary |
|---|---|---|
| `.0` (`0x70`) | Set during common initialization and reset helper; updated by the foreground CE-lamp path and `CE_LAMP_FUNC`; read back before publication to `XDATA[0xF9A7].4`. Diagnostic command handler `code_E184` can also set/clear it while probing that output. | Mixed CE-lamp/output-test state, not a dedicated fault bit. The source maps the software mirror to `F9A7.4`; fitted lamp wiring, polarity and source/BIN identity remain unverified. |
| `.1` (`0x71`) | Diagnostic command handler `code_E20A` sets/clears it. With `RAM_79.1` enabled, the fan routine selects this bit instead of the temperature/delay branch, then publishes the selected state through `RAM_28.1`, `XDATA[0xF8BF]` and `XDATA[0xF9A7].7`. | Source-defined fan override/state path. It does not establish the board's physical fan driver or electrical polarity. |
| `.2` (`0x72`) | Diagnostic command handler `code_E1C7` sets/clears it. With `RAM_79.2` enabled, the A/C-control routine branches on this bit rather than continuing its ordinary qualification path. | A/C override gate/state; the exact actuator meaning of the selected branch and physical compressor wiring are not established by the RAM crosswalk. |
| `.3` (`0x73`) | Cleared when the output-test dispatcher initializes the fuel-pump test path; `code_E249` also sets/clears it. The running/pump-control branches consult it under `RAM_79.3` and set or clear `XDATA[0xF9A7].3`. | Source-defined fuel-pump output state/override. Other pump timing and injector gates remain separate; pin mapping and physical polarity are not inferred. |
| `.4` (`0x74`) | Set/cleared by output-test selector `R4=1`, alongside writes to `P4.2`. | Per-probe state used in the upper-nibble overlap guard; its armed/result polarity is not uniquely established by this crosswalk. |
| `.5` (`0x75`) | Set/cleared by selector `R4=2`, alongside writes to `P4.1`. | Same bounded test-state interpretation; electrical mapping is only the source's P4 latch, not a board connector claim. |
| `.6` (`0x76`) | Set/cleared by selector `R4=3`, alongside writes to `P4.0`. | Same bounded test-state interpretation. |
| `.7` (`0x77`) | Set/cleared by selector `R4=4`, alongside writes to `P4.3`. | Same bounded test-state interpretation. |

The whole-byte consumer at `code_DFF1` masks `RAM_2E` with `0xF0`; any set upper
bit takes the diagnostic response/error continuation instead of admitting the
next low-nibble output-test setup. The selected probe reads `XDATA[0xF706]` or
`[0xF707]` according to `RAM_2F.7`; the return path also checks `RAM_2A.6`.
This is a source-level overlap guard, not proof of command reachability,
electrical readback semantics, simultaneous test behavior or a complete
diagnostic protocol. No scenario status is promoted.

The direct-site anchors are `j7es.asm:5295,12135–12174,16932,18102–18148,
20041–20125` for `.0`; `11062,18228–18272` for `.1`;
`11147,18165–18211` for `.2`; `8222,8410,17783,18289–18335` for `.3`;
and `17773–17919` for the upper-nibble set/clear and shared guard.

### Ordered service regions of Timer-1 ISR `TF1_0`

The pinned source and static CFG divide `TF1_0` into seven ordered service
regions. The generated
[`branch-inventory-MOD00_FN061D.md`](../_generated/branch-inventory-MOD00_FN061D.md)
lists every conditional CFG edge and its decoded instruction; the inventory is
structural evidence only, not a behavioral pass or a claim that every gate is
naturally reached.

| CFG region | Source anchor | Conditional edges | Source-visible responsibility and gate |
|---|---|---:|---|
| `0x061D..0x0658` | `j7es.asm:1325–1359` | 4 | Stop/reload/restart Timer 1; decrement/reload the 20-entry divider; set the foreground pending bit on divider expiry; increment the bounded Launch-age byte only on that expiry. |
| `0x0658..0x06BB` | `j7es.asm:1360–1439` | 9 | Branch between command/reset timing and ordinary receive handling; the active receive-timeout gate requires `RAM_2F.1=0`, `REN0=1`, and `RAM_2F.3=0`, then tests `RAM_78>=0x28`. The reply-completion path counts to exact equality `0x14`, advances `IDATA[0x92]`, rearms receive on its first transition, and performs the `>=0xFA` cleanup path. The `0x069C` exit and call at `0x06B6` remain in this protocol region. |
| `0x06BB..0x0718` | `j7es.asm:1440–1480` | 12 | Service the upper output group selected by `RAM_7C[5:4]`, unless `RAM_2A.6` masks this region; timer bytes at `XDATA[0xF960..0xF962]` gate writes to `P4.4..P4.7`. Their electrical function and calibration meaning belong to output-driver contracts. |
| `0x0718..0x0772` | `j7es.asm:1481–1550` | 9 | Service the lower output group selected by `RAM_7C[3:0]`, under the same `RAM_2A.6` outer gate; `XDATA[0xF95D..0xF95F]`, `CMEN` and `P4.0..P4.3` control the timed transitions. |
| `0x0772..0x0837` | `j7es.asm:1551–1697` | 19 | Stepper-idle control: `RAM_28.5` and the ROM mode bit can bypass ordinary position stepping; remaining gates handle delay `RAM_67`, signed `USSM−PSM`, the `RAM_66` ramp bounds, speed lookup `CODE[0x6137]`, direction `CODE[0x60CD]`, and phase outputs on `P6`. |
| `0x0837..0x08AB` | `j7es.asm:1698–1778` | 8 | Skip sampling if the incremented `RAM_32` wraps. `Options.0` selects raw ADC accumulation (with carry into `RAM_56`) or calibrated 16-bit accumulation; `RAM_28.3` arbitrates the conversion handshake and the multi-byte sums are updated with the source's EAL critical sections. |
| `0x08AB..0x08F1` | `j7es.asm:1779–1828` | 6 | Hardware-option bits gate the `P5.2` PWM update; the `P3.5` transition path updates three indirect counters once per edge. The epilogue restores saved registers and sets `RAM_22.1` only if `TF1` is pending before `RETI`. |

The regions account for `4+9+12+9+19+8+6=67` explicit conditional CFG
edges, matching `MOD00_FN061D`. Isolated instruction probes cover all 67 branch
sites: 8 probes for the early scheduler region, 18 for UART, 24 for upper
outputs, 18 for lower outputs, 38 for the stepper region, 14 for the ADC
region's non-loop edges, two additional single-step probes for the ADC
busy-wait self-loops, and 12 for the ISR tail (134 total). Both outcomes were
observed at all 67 sites. To exercise the loop-taken edges without mistaking an initial
breakpoint for execution, the simulator starts ADC conversion through
`ADCON1`/`ADDATL`, single-steps once, and captures the unchanged branch PC with
`ADCON0=0x13`. These debugger-seeded snapshots confirm individual
reference-image branch PCs only; they do not establish natural reachability,
full stateful behavior, physical interrupt timing, output polarity, or
interaction with foreground/shared-state owners. Contracts `SPEC-reset-005`
and `SPEC-reset-010..015` describe these ordered inline regions without
inferring hardware meaning from adjacency. Shared-state ownership and physical
output functions remain cross-linked to their owning contracts and hardware
profile.

### Timer-1 ADC accumulator and EX6 snapshot handoff `IDATA[0x30..0x32]`

The generated cross-reference contains six direct accesses each to `RAM_30`
and `RAM_31`, and five to `RAM_32`; all are in `j7es.asm`. Their lifetime is a
two-context sample group, with `RAM_56` as an additional carry byte on one
configuration path and `RAM_34/35/33/7F` as the published snapshot.

| Stage | Source operation | Ownership and boundary |
|---|---|---|
| Timer-1 sample, `Options.0=1` (`j7es.asm:1698–1740`) | At `code_84B`, raw `ADDATL` adds into low byte `RAM_30`; `ADDATH` plus carry adds into `RAM_31`; final carry adds into `RAM_56`. `RAM_32` increments. `EAL` is cleared before the multi-byte update and set again after it. | Source-defined 24-bit modulo accumulator `RAM_56:RAM_31:RAM_30` plus an 8-bit sample count. There is no explicit saturation or count-overflow branch at these stores. |
| Timer-1 sample, `Options.0=0` (`j7es.asm:1747–1776`) | At `code_87E`, `ADDATH` indexes the two-byte `CODE[0xA358]`/`CODE[0xA458]` conversion. The converted pair is added to `RAM_31:RAM_30` with `EAL` clear. A carry skips the pair stores and `RAM_32` increment; otherwise both are committed and count increments. | This is a distinct calibrated 16-bit accumulation path. The rejected-overflow sample is not counted; no dynamic evidence establishes its frequency. |
| EX6 handoff (`j7es.asm:776–795`) | In `IEX6_0`, after the `HSP_SEND_MSG` macro call, `R7==RAM_3C` and `RAM_26.3=1` admit the snapshot unless `JBC RAM_26.4` takes its bypass. The handler copies `RAM_30/31/32/56` to `RAM_34/35/33/7F`, then zeros `RAM_30/31/32/56`. | The snapshot boundary is event/gate-selected, not proven to occur at a fixed sample count. The macro itself does not directly reference these accumulator bytes; its source adjacency is not ownership. |
| Later consumers (`j7es.asm:2257–2288`; `j7es_dad.asm:32–46`) | The IE0 processing path tests `RAM_33` before using the 16-bit snapshot and count in its MDU path; the DAD helper `code_EBC3` separately consumes `RAM_34/35/7F` when count is nonzero. | Mode selection determines which conversion consumes the group. Exact cadence, full arithmetic/output contract and reference-BIN correspondence remain in the sensor/fill contracts. |

Keep the direct byte `IDATA[0x7F]` distinct from numeric bit-address `0x7F`,
which the bit crosswalk maps to `IDATA[0x2F].7` (`RAM_2F.7`, the RX/TX format
selector). The former is the snapshot's additional accumulator byte; the latter
is protocol state. The byte/bit collision is listed in
[`source-bit-xref.md`](../_generated/source-bit-xref.md).

The configured C509-L priority relation places EX6 above Timer 1. Combined with
the Timer-1 `EAL` critical section, this excludes an EX6 snapshot of a
partially-updated Timer-1 sum in the pinned source profile; Timer 1 also cannot
preempt the higher-priority EX6 copy/clear sequence. It does not prove exact
source/BIN identity, event coalescing while EX6 is active, natural snapshot
frequency, macro expansion reachability or physical sample timing. No scenario
status is promoted.

### Indirect destination aliases for the status byte

A separate write-destination scan of the same 22 `.asm`/`.a51` files found 51
write-capable indirect IDATA instructions; all use `@R0`, with no `@R1`
destination. The startup zero-fill loop over `0x01..0x2C` is the only indirect
destination range that includes `IDATA[0x22]`, and it runs before global
interrupts are enabled. The second startup clear range is `0x2E..0xFF`, which
also excludes `0x22`. Other runtime destinations resolve to fixed or bounded
ranges outside that byte: `0x80..0x93`, `0xA0..0xAF`, `0xB0..0xB5`, and
`0xC0..0xC2`. The only data-derived index in this writer set is the two-byte
write at `j7es.asm:1904/1906`: `RAM_43` is copied from `RAM_40`; its source
updates constrain it to `0..3`, so the destination is `0xA0..0xA7`.

Under the local source dataflow, no non-initialization indirect destination
resolves to `IDATA[0x22]`. The register-bank/ISR crosswalk below closes the
pointer-preservation subquestion for this pinned source configuration, so its
enabled ISRs do not turn another indirect destination into a write to
`IDATA[0x22]`. Direct checksum set/clear and `ADAPT_SSM` clear sites remain as
listed above. This is not a claim about reference-BIN identity, other build
profiles, natural call reachability, or the complete lifetime/downstream-reader
graph.

### Shared Launch-age state (`IDATA[0x4A]`)

The symbol is declared as `RAM_4A` at `j7es_ram.asm:74`; the pinned
`ram_map.txt:35` comment labels it as a 20-ms interval counter after Launch
entry/movement. Its active source-side ownership is:

| Source site | Access and effect |
|---|---|
| `j7es.asm:5761`, `:8289` | Common startup and the reinitialization route at `code_4369` clear the counter. |
| `j7es.asm:5811–5845` | Foreground Launch-limit logic reads it. When `Options.4=1` and `RAM_25.6=0`, speed above `CODE[0x6075]` arms zero to one; subsequent values select `CODE[0x7AA7]` at `floor(RAM_4A/8)`. Speed at/below the threshold clears the counter and selects table element zero. `RAM_4A=0xFF` bypasses that table and uses the primary `XDATA[0xF9A6]` limit. The chosen table value is capped by `F9A6` and published to `F9B7`; with the outer gate inactive, the counter is cleared and the primary limit is used. |
| `j7es.asm:1350–1358` | Timer-1 ISR decrements `RAM_46`; only when that reaches zero does it reload `0x14`, set the foreground pending latch, and inspect `RAM_4A`. A zero value remains zero; `1..0xFE` increments by one; `0xFF` remains saturated because the increment wraps and is not written back. Therefore one counter increment is coupled to every twentieth serviced Timer-1 interrupt, not every raw interrupt. |

This closes the pinned-source writer/reader ownership for this byte and
explains the earlier forced-stall observation of repeated `0x4A` increments.
Three debugger-seeded reference-BIN vectors now measure the local Timer-1
transition at `0x064F..0x0658`: `0x00` remains zero, `0xFE` reaches `0xFF`, and
`0xFF` remains saturated. The snapshots are in `vectors.json` under
`RESET-TF1-LAUNCH-ELAPSED-*`; they confirm the arithmetic boundary only, not
natural interrupt cadence or Launch entry.
One additional checkpoint probe sets `TF1` after foreground reads zero at
`0x2165` and stops first inside Timer 1 at `0x0658`, then after foreground
resumes at `0x216F`. The ISR leaves `RAM_4A=0`; the resumed foreground increments
it once to `1`. Thus this forced interleave does not double-count the first
zero-to-one arm. It is not evidence for natural interrupt frequency or all
reset/reinitialization paths.
The source comment's “20 ms” label is not an independent wall-time guarantee.
The source/manual nominal calculation resolves the normal phase-preserving
interval: 1,333 Timer-1 counts at
`0.75 µs/count`, or `999.75 µs` of active counting; every 20 serviced entries
therefore provide `19.995 ms` nominal active-count time per `RAM_4A` increment.
The source's rounded “20 ms” comment is consistent with this arithmetic, but
the exact wall interval includes the short `TR1=0` reload windows and can change
on a late-entry route. Eight-count table buckets are nominally `159.96 ms` of
active timer count, and arm-at-one to saturated `0xFF` takes 254 such updates
(`5.07873 s` active-count basis) only if the ordinary route repeats without a
counter reset. This still gives no physical hold time or Launch-table time axis;
runtime reachability remains a separate `MOD10` question. See
[`SPEC-reset-016`](SPEC.md#spec-reset-016--возрастной-счётчик-и-вторичный-порог-launch)
and [`SPEC-reset-005`](SPEC.md#spec-reset-005--перезагрузка-timer-1-и-публикация-scheduler-запроса).

### Shared protocol timing byte (`IDATA[0x78]`)

`RAM_78` is declared at `j7es_ram.asm:120`. The full pinned-source xref splits
its use across compare-timer, Timer-1, UART, foreground reply, and HSP paths;
these are separate gates over one byte, not a single independently running
timer:

| Source site | Access and gate |
|---|---|
| `RESET_0` startup clear loop, `IDATA[0x2E..0xFF]` | Indirect initialization clears `IDATA[0x78]` before runtime interrupt service. |
| `j7es.asm:394` | Compare Timer 1 overflow ISR increments the byte once per serviced overflow. |
| `j7es.asm:1361–1373` | Unless command/reset gate `RAM_2F.1` is set, Timer 1 samples it while `REN0=1` and receive-complete `RAM_2F.3=0`; at `>=0x28`, it disables receive, masks `IEN3.3`, clears `RAM_2F.2`, sets `RAM_2F.3`, and resets `RAM_78`. |
| `j7es.asm:1376–1398` | With `RAM_2F.1=0` and `RAM_2F.3=1`, Timer 1 increments it. With `RAM_2F.1` set, a separate Timer-1 path increments it and checks for `0x14`; equality resets the byte and advances `IDATA[0x92]`, with one branch reloading the serial divider and re-enabling receive. Four debugger-seeded reference-BIN vectors confirm the local `0x13→0` transition, the `0→1` re-arm transfer into `S0RELL`, the `1→2` non-first arm, and the `0xF9→0xFA` cleanup boundary; see [`vectors.json`](vectors.json). A separate reset-started 16-MHz UART0 trace reaches the HSP selector with `R3=1/R4=0x72` and publishes `IDATA[0x91].7`; see [`DIAG-HSP-01`](../diagnostics/vectors.json). This does not measure natural TX completion or physical serial timing. |
| `j7es.asm:15206`, `:15807`, `:15885`, `:15919`; `j7es_hsp_m.asm:93`, `:123` | START_RPL, UART receive/length completion, transmit completion, and HSP receive handling each clear the byte at their own protocol boundary. |
| `j7es.asm:17193–17201` | Foreground `SEND_RPL` reads the same byte: values below `8` return; values `8..0x32` restart reply setup; values `>=0x33` enter a different continuation. |

The source-level ownership/gates are now enumerated. Reset-started Keil runs
observe CT1 vector entry and counter increments, plus timeout in one detailed
command stream; an alternate query schedule produces a different gate state at
a comparable `T` count. Thus script-independent compare-timer/Timer-1 overlap,
natural protocol reachability across profiles, and target wall-time are not
established. In particular, the `0x28`, `0x14`,
`8`, and `0x33` thresholds belong to distinct branches and must not be merged
into one timeout constant. See diagnostic `OQ-DIAG-007` for the unresolved CT1
measurement.

The instruction-level cross-context consequences are narrower than the open
hardware questions:

| Context | Operation on `IDATA[0x78]` | Boundary / concurrency consequence |
|---|---|---|
| CT1 overflow ISR (`j7es.asm:393–395`) | One byte `INC`; natural 8-bit wrap follows instruction semantics if the vector is admitted. | Group 4, priority level 2. A pending CT1 request cannot preempt an already-running Timer-1 ISR at the same level; source/manual ECT1 mapping agrees, while request timing and arbitration in the observed service window remain in `OQ-DIAG-007`. |
| Timer-1 ISR (`j7es.asm:1361–1408`) | When `RAM_2F.1=0`, the receive gate reads the byte only with `REN0=1` and `RAM_2F.3=0`; `>=0x28` disables receive, masks `IEN3.3`, changes protocol flags and writes zero. A separate `RAM_2F.3` branch increments it. When `RAM_2F.1=1`, it increments and tests equality to `0x14`; equality writes zero and advances `IDATA[0x92]`. | CT1 overflow shares Timer-1's group/priority, so it does not interrupt this handler mid-sequence. Same-level simultaneous arbitration selects Timer 1 before CT1 per C509-L manual. This is not a measurement of pending-event coincidence. |
| UART0 receive (`j7es.asm:15801–15808`, `:15881–15886`) | Ordinary receive path clears the byte on entry; completed-length path clears it and sets `RAM_2F.3`. | CT1 is higher priority and may be accepted inside the UART handler only where global interrupts are enabled; each direct clear is a single instruction. The HSP branch uses its own macro path. |
| UART0 transmit completion (`j7es.asm:15917–15920`) | Writes zero, then sets `RAM_2F.1`. | These are two separate instructions; no source evidence establishes a CT1 event at this boundary in the reference BIN. |
| Reply setup / foreground (`j7es.asm:15197–15208`, `:17192–17208`) | `START_RPL` clears the byte; `SEND_RPL` reads once for `<8`, then reads again for `<0x33` and selects reply setup or the alternate continuation. | Exact one-increment crossing: first read `0x32` passes `SUBB #8`; an accepted CT1 ISR (`INC IDATA[0x78]`) before the second `MOV` makes the next read `0x33`; `SUBB #0x33` then yields zero and `JNC` selects `code_DBCE → code_DC28`, bypassing `START_RPL`/`INIT_RSV_BUF`. Stable `0x32` selects reply setup; stable `0x33` selects the alternate path. `RESET-RAM78-CT1-PENDING-SECOND-READ-01` confirms this forced ordering in Keil; natural CT1 overflow phase and collision likelihood remain unmeasured. |
| HSP paths (`j7es_hsp_m.asm:85–95`, `:115–126`) | HSP setup and the receive prefix each clear the byte. | Separate protocol boundaries; they do not establish a distinct hardware clock. |

All source-level `RAM_78` decisions must therefore be interpreted together with
`RAM_2F`, `REN0`, and interrupt admission. A zero write intentionally starts a
new local interval; it is not an atomic “consume all elapsed time” operation.
The static census does not establish CT1 enablement, natural UART/HSP ingress,
or wall-clock duration in the reference image.

The specific `SEND_RPL` threshold interleaving is now measured with a reset-started
Keil reference-BIN run. At `PC=0xD1E6`, after the successful `0x32 >= 8`
comparison and before the branch to the second read, a PC-synchronized `SIGNAL`
sets `CT1CON=0x4B` and `IEN3=0x08`. The simulator accepts vector `0x00DB` with
`RAM_78=0x32`, executes the one-byte `INC` (`PC=0x00DD`, `RAM_78=0x33`), returns,
and the second read selects `PC=0xD1F7`; the matched no-pending control with
`RAM_78=0x32` selects `0xD1EF`. Thus the source-derived interleaving is
instruction- and simulator-confirmed for one forced request, replacing the
previous statement that CT1 admission in this window was wholly unobserved.
Because the flag/gate are asserted by a simulator signal, natural CT1 phase,
frequency, runtime collision likelihood, and physical timing remain open. The
input and exact snapshots are
[`ram78-ct1-pending-at-second-read-scenario.json`](probes/ram78-ct1-pending-at-second-read-scenario.json)
and [`vectors.json`](vectors.json).

### Whole-source global-interrupt gate census

A case-insensitive scan of the five included assembly units finds 32 direct
`CLR EAL` and 28 direct `SETB EAL` instructions: 28/23 in `j7es.asm`, 1/1 in
`j7es_etm.asm`, and 3/4 in `j7es_idling.asm`. `j7es_dad.asm` and
`j7es_table_gbc.asm` each add one `CLR IEN0.7` and one `SETB IEN0.7`, bringing
the global-enable bit-write totals to 34 clears and 30 sets. This reconciles
the earlier ASEM-listing census. No whole-byte `MOV IEN0/IE` store appears in
the active source text. The one-wire reader also saves the prior EAL bit in
`PSW.1` and restores it with `MOV EAL,C` (`j7es.asm:19653–19678`); it is not
equivalent to an unconditional `SETB EAL`. The census is syntactic: it does not
by itself prove each instruction's dynamic reachability in the reference BIN.

| Source sites | Source-derived scope | Relevance / unresolved boundary |
|---|---|---|
| `j7es.asm:19931`, `4546`, `4644`, `5772`; `j7es_idling.asm:1032` | Reset starts with EAL clear. The startup fault/reset branches keep it clear; the common setup later sets EAL after configuring the main interrupt sources. A separately reached `SET_START_PSM` entry also sets EAL. | Source ordering is defined, but the supplied BIN's source provenance and every startup route into the enable point are not inferred from the source candidate. |
| `j7es.asm:8023–8085` | The retained-state checksum route clears EAL before examining state, sums `XDATA[0xFD00..0xFEFF]` and `0xF4D2..0xF511`, publishes the pair at `0xF8FE..0xF8FF`, then performs the ADC gate. | This is a long source-level masked interval containing loops and calls, not a short atomic update. Exact BIN reachability, elapsed time, and which branch reaches the later common enable remain separate evidence questions. |
| `j7es.asm:12242` | The commanded-reset tail clears EAL before publishing the reset marker and retained checksum. | `RESET-CHECKSUM-CMD-NATURAL-01` reaches the tail from reset-started UART VTREG input, with completion/admission bit set at writer entry; physical UART timing, external protocol identity, other image profiles and hardware reset margin remain open under `OQ-RESET-003/004`. |
| `j7es.asm:1334–1348` | Timer-1 ISR stops/reloads Timer 1 with EAL clear, then sets EAL before the divider and event-latch work that follows. | The exact short interval is static; nested-interrupt and full ISR stack composition are not thereby bounded. |
| `j7es.asm:1726–1736`, `1761–1777`, `2539–2542`; `j7es_dad.asm:512–515`; `j7es_table_gbc.asm:150–153` | EAL gates protect multi-byte accumulator updates and two-byte MDU operand snapshots; the MDU programming and sample publication occur after EAL is set again. | The shared values are now localized, but callers, other aliases and overlap with ISR writers still need the complete ownership graph. |
| `j7es.asm:4091–4457` (nine repeated windows), `8511–8519` | Compare-output setup masks EAL across a P4/P5 edge and `CCL1` write, then sets EAL before reading the timer value and programming the compare deadline. | The repeated source pattern is enumerated; source/image equivalence, interrupt latency and simultaneous-edge arbitration are not established. |
| `j7es.asm:5947–5950`, `6082–6085`, `6132–6135`, `10748–10751`, `10954–10962`, `13466–13468`, `14048–14053`, `14249–14254`; `j7es_etm.asm:112–127`; `j7es_idling.asm:595–598`, `926–929`, `974–982` | Short masked snapshots/publications around shared byte pairs, indirect-table writes, event comparison and paired idle-state updates. | Each site is present in the cross-context inventory; the census does not assert that the intervals are mutually exclusive or provide a global maximum interrupt-off duration. |
| `j7es.asm:19653–19678` | The one-wire bit reader stores the entry EAL value in `PSW.1`, masks interrupts while sampling P9, and restores the saved bit through `MOV EAL,C`. | This path preserves prior EAL state in source; synthetic SFR-read tests do not validate pin timing or electrical behavior. |

Direct `SETB EAL` and `SETB IEN0.7` sites unconditionally enable global
interrupts; they do not restore a caller's previous state unless the source
explicitly saved and restores that bit. The census therefore narrows the stack/latency review but
does not close path-sensitive reachability, call/ISR overlap, worst-case masked
duration, whole-byte `IEN0` aliases, or runtime high-water (`OQ-RESET-005`,
`OQ-RESET-008`).

### Автоматический перекрёстный индекс RAM-символов

`tools/spec-extract/source_xref.py` построил машинный индекс по всем 22 ASM-
файлам закреплённого дерева `j7esa-v0.4.9-git` (commit
`8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`) и `j7es_ram.asm`; входные SHA-256, строки ссылок,
наблюдаемые операнды и эвристические классы доступа сохранены в
`docs/spec/_generated/source-xref.json`. Проход распознал 16 547 строк с
мнемониками, 565 строк внутри macro-блоков и ссылки на 121 RAM-символ. Для
быстрой проверки ключевых общих байтов индекс находит `RAM_22` в трёх файлах
(27 ссылок), `RAM_29` в двух (65), `RAM_2F` в двух (107), `RAM_78` в двух
(15); это подтверждает, что байтовые алиасы выходят за границу одного
подмодуля и заслуживают отдельного owner/lifetime join.

Дополнительный проход расширяет именованные ссылки внутри известных вызовов
макросов: найдено 38 обращений в 11 точках вызова, включая вложенные цепочки;
для каждого сохранены файл, строка и метка вызывающего кода, цепочка макросов,
определение и развернутая инструкция. Результат находится в поле
`macro_expansion_references` того же JSON и в разделе
«Ссылки в контексте вызовов макросов» отчёта
`docs/spec/_generated/source-bit-xref.md`.

Отдельная read-only проверка адресного включения трактует суффикс меток
`code_XXXX` как hex-адрес и сопоставляет его с блоками сгенерированного CFG
контрольного BIN. Десять точек вызова (30 ссылок) попадают в пять функций CFG:
`MOD00_FN0105` (`code_2CE`, `code_407`), `MOD00_FNDF24` (`code_1CC6`,
`code_27EA`, `code_42E0`, `code_45E2`), `MOD00_FN4735` (`code_476F`,
`code_478A`), `MOD00_FN49DC` (`code_49DD`) и `MOD00_FNA817` (`code_A9E7`).
Для `code_C5B4` (8 ссылок) содержащая функция в этом CFG не найдена. Это
только подсказка по совпадению адресных диапазонов: известное расхождение
source/BIN не позволяет считать результат идентичностью функций или
доказательством исполнения.

Индекс остаётся средством навигации, а не доказательством: раскрытие не
выбирает compile-time ветви `IF/ELSE`, не разрешает вычисляемые адреса и
алиасы, не связывает переходы с фактическими путями и не определяет
динамическую достижимость. Поэтому его R/W-классы и счётчики нельзя
автоматически превращать в нормативный контракт. Ручные таблицы выше
остаются семантической сверкой; полный cross-context owner/lifetime graph
(`OQ-RESET-008`) не закрыт и его статус не понижен.

## Contract crosswalk

| Contract | Source behavior described | Remaining implementation-relevant gap |
|---|---|---|
| `SPEC-reset-001..002` | Reset/vector selection, early external-memory check and conditional copy route. | `RESET-COPY-01` observes the reset-started default-input endpoint; `RESET-COPY-02` debugger-seeds P6.0 and reaches a second endpoint; `RESET-COPY-03` compares all 62,464 bytes after the default pass; `RESET-COPY-04` compares all 62,464 bytes after repeat against both CODE and first-pass XDATA; `RESET-MEMTEST-01` forces both signature-readback comparisons to fail and observes the no-copy branch. `RESET-WDTS-GATE-01` reaches the WDTS gate after both signature checks in a forced-watchdog-reset profile and takes the no-copy continuation. `RESET-INT1-REFBIN-01` and `RESET-INT1-TEST2-01` confirm reset-started P3.3/EX1 acceptance, one-instruction `RETI` at `0x0013`, and return to `0x08E9` on the two supplied images; `STARTUP-EAL-NEST-01` separately reaches the EX1 slot from a debugger-seeded interrupt cascade. These vectors link the one-instruction BIN CFG routine `MOD00_FN0013` to the bounded reviewed contract; the remaining source/BIN provenance gap is not a behavior ambiguity for these images. External `C509.MCU` is absent from the upstream snapshot, and fitted RAM/readback behavior remains unestablished. |
| `SPEC-reset-003..004` | Startup marker/checksum consumer, two source-side checksum publication paths, common initialization and watchdog service/reset paths. | `RESET-CHECKSUM-POWER-01` reaches the first power/engine-off writer from reset without debugger state writes under Keil's default-input profile; `RESET-CHECKSUM-04` separately seeds that writer. `WDT-04` observes the seeded command-reset terminal tail; `WDT-05/06` execute both command-gate stepper alternatives from debugger-seeded state; `WDT-CMD-01` isolates `0x81`/`0x11` producer branches from a debugger-seeded handler entry. `DIAG-FLOW-02` plus `RESET-CHECKSUM-CMD-NATURAL-01` demonstrate one reset-started internal `0x81`→response/checksum→active `0x11`→command-writer→WDTS-reset route without debugger-seeded RAM/SFR in the selected image/simulator profile. The latter reaches `0x45F1` and `0x462E`, publishes `F9B0=0x55` and checksum bytes `FE 82`, and observes `IDATA[0x2F].1` set at writer entry; the preceding five-byte SLOG sequence has a valid additive checksum. This establishes command-writer reachability and a model-level completion/admission gate only for this image/profile. It does not identify an external protocol, prove physical UART timing or response completion on a vehicle, or close the separate power/engine-off writer lifecycle. Physical shutdown cause/timing, physical stepper movement/scale, foreground worst-case margin, physical clock, complete shared writer/reader graph, fitted lower external-bus memory behavior and power-loss persistence remain open. Upper-window C509-L XRAM mapping and warm-reset retention are specified; this does not promise power-loss persistence. |
| `SPEC-reset-005..006` | Timer-1 event latch, foreground wait/clear order and interrupt configuration/entry. | TIMER1-05 records 101 Timer-1-path increments of debugger-seeded shared byte `0x4A` with the latch held only under debugger-forced PC stall; TIMER1-06 records two approximate no-crank pass-body cycle intervals; TIMER1-07/08 fix a seeded local vector/publish/clear ordering; startup priority levels are statically resolved from C509-L IP bits. One reset-started 50M all-growth scan measures a 14-byte stack high-water in its default-input profile; natural coalescing under long work, worst-case deadline, natural collision arbitration and the global stack bound remain open. |
| `SPEC-reset-007..008` | RAM/stack declarations and one-wire ROM-ID read, CRC decision, and caller cleanup/preservation paths. | Paired reset-started `RESET-ROMID-VALID-SYNTHETIC-01` / `RESET-ROMID-CRC-REJECT-01` differ only in the final ROM byte (`E9`/`E8`): reference BIN produces carry clear/preserves all eight bytes versus carry set/clears all eight bytes through the read-triggered SFR fixture. A physically timed/fitted-device transaction, P9.3 board wiring, full IDATA lifetimes, and a global stack budget remain unverified. |

### Nominal ignition compare time base

The pinned source startup writes `PRSC=0xD5`, `T2CON=0x85`, and `CMSEL=0`
(`j7es.asm`, `code_25D2`, lines 4731–4745). C509-L User's Manual §§6.3.1 and
6.3.4.4 define these fields as Timer 2 internal clock at `fOSC/24`, with
CM0–CM7 assigned to Timer 2 in compare mode 1. Applying the user-confirmed
family nominal `fOSC=16 MHz` gives a **nominal 1.5-µs tick** and a 98.304-ms
16-bit wrap. The dwell-table byte `t` is converted in `code_51A8..code_51C5`
to `floor(21*t/2)` ticks; thus the nominal timer interval is
`floor(21*t/2) × 1.5 µs`. This resolves the source-selected clock divisor and
raw-tick-to-nominal-time conversion, not table calibration units, interrupt
delivery/cadence, output wiring, or the measured oscillator of a fitted ECU.
Reference: [Infineon C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf).

The dwell delta's shared IDATA publication is sequential and not protected as
a pair. The phase-pair critical section earlier in the same foreground path
ends before `code_51A8`; `EAL` is then set and remains set through the stores at
`j7es.asm:10785–10786`. `GET_3D_VALUE` and `DIV_R0R1_2` do not modify `EAL`.
The pinned source/BIN crosswalk maps `MOV RAM_44,R0` to PC `0x3E1D` and the
immediately following `MOV RAM_45,R1` to `0x3E1F`. The first instruction is
two machine cycles; the next instruction boundary therefore exposes new low
and old high bytes while interrupts remain globally enabled. If the `0x0093`
compare request is pending and otherwise admissible at that boundary, the ISR
can consume the mixed LE16 delta. This establishes a source-permitted
interleaving, not that a natural compare event occurs in the window. The C509-L
manual identifies `0x0093` as the CM0–CM7 compare-match vector and documents
its interrupt enable/priority controls; the instruction timing follows the
[C500 AISM instruction table](https://www.keil.com/dd/docs/datashts/infineon/c500_aism.pdf).

The same manual states that COMSET/COMCLR are always associated with Timer 2
(§6.3.3.3); the local writer `MOD00_FN4A6C` therefore schedules its
`XDATA[0xF8A2..0xF8A5]` deltas in the same nominal tick domain. At 16 MHz, the
phase-0/2 additions correspond to `LE16(XDATA[0xF8A2..0xF8A3]) × 1.5 µs` and
`LE16(XDATA[0xF8A4..0xF8A5]) × 1.5 µs`; fixed phase increments `0x0028` are
nominally `60 µs`. This is a count-to-time conversion, not natural IRQ cadence
or a physical P5 signal measurement.

### Compare-mode P5 output route in the R11/124 schematic

The source checks `CODE[0x5F00].0` at `code_25D2` (`j7es.asm`, lines
5708–5742). With bit 0 clear, it writes `CC4EN=0x98`; the source comment
identifies compare mode 2 with CC4 additional outputs on `P5.0` and `P5.1`.
With bit 0 set, it prepares `COMSET`, clears the `P5.1`/`P5.2` port latches,
then writes `CC4EN=0x80`; the source comment says this branch enables compare
interrupt generation without output signals on P5. The reference BIN has
`CODE[0x5F00]=0x16`, so its first branch selects the output-capable `0x98`
configuration; the later observed `CC4EN=0x99` readback is not treated as a
separate branch selection.

The apparent `CC4EN=0x98` write / `0x99` later readback is explained by the
register definition rather than an inferred second firmware write. The C509-L
manual places `COCOEN0` at bit 3 and `COMO` at bit 0, and states that setting
`COCOEN0` automatically sets `COMO`. Thus the `0x98` write has `COCOEN0=1` and
`COMO=0`; the peripheral's automatic `COMO` update produces `0x99`. The
`COCON2:0` field in `0x98` is `001`, selecting additional output pins P5.0
through P5.1. This explains the later readback without requiring a source write
between the checkpoints; it does not prove any natural output waveform.

C509-L User's Manual Table 1-1 assigns P5.0–P5.7 to the concurrent/set-reset
compare lines; §6.3.3.3 describes compare-mode-2 output behavior on port 5. In
the inspected R11/124 P-CAD netlist, C509 `P5.0` (`DD1` pin 44) is net `P50`
and reaches DA10 `TLE6240G` pin 6 (`IN1`); `P5.1` (`DD1` pin 43) is net `P51`
and reaches DA10 pin 7 (`IN2`). DA10 `OUT1` reaches connector `XP1.8`, and
`OUT2` reaches `XP1.10`. The schematic establishes an electrical path for this
revision only; it does not identify the firmware-level function of those
connector pins, prove that the reference BIN belongs to this board, or establish
the physical compare waveform. See the [board-evidence crosswalk](../../janvar72-board-evidence.md)
and its hashed `J72_ES_R11_124.net` artifact. Manual:
[Infineon C509-L User's Manual](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf).

Reference-BIN observations are separately indexed in `vectors.json` (36
vectors, including full-window comparisons of default and debugger-seeded repeat
passes, reset-started and seeded checksum-writer tests, seeded command-reset
paths, one no-crank cycle-counter vector, the isolated Timer-1 flag race, and
reset-started ROM-ID failure and synthetic CRC-accepted routes); none
is an OpenJ7 implementation pass. The
source-claim / emulator-claim distinction and snapshot hashes are preserved in
`SPEC.md` and `docs/source-contract-registry.md`.

## Shared output-override byte IDATA[0x79]

The pinned RAM map assigns IDATA[0x79] to RAM_79. The source RAM audit maps
19 operand sites: five reads, eleven read-modify-writes, and three whole-byte
writes. The whole-byte stores are the Timer-1 protocol-timeout clear at source
line 1412 / reference-BIN PC 0x06AB and conditional response-handler clears at
source lines 16274/16370 / PCs 0xCD2E/0xCDAA. Startup's IDATA clear loop also
initializes this byte to zero. The reset/interrupt-root crosswalk marks the
Timer-1-to-foreground writer/reader handoff; it does not imply a measured
timeout duration.

| Mask | Mainline consumer | Service-state relation | Effect boundary |
|---|---|---|---|
| 0x01 | CE-lamp path at source line 12115 | Uses IDATA[0x2E].0 when set; otherwise runs the ordinary diagnostic/countdown logic. The common tail publishes the selected state to XDATA[0xF9A7].4. | Internal status publication only; the later output descriptor/pin path is separate. |
| 0x02 | Fan path at source line 11059 | Uses IDATA[0x2E].1 instead of the normal temperature hysteresis; publishes the state to IDATA[0x28].1 and XDATA[0xF9A7].7, and writes mask 0x02 to XDATA[0xF8BF]. | This is a requested logical output state, not a measured fan pin level. |
| 0x04 | A/C path at source line 11144 | Selects IDATA[0x2E].2 and bypasses the ordinary branch's temperature/voltage gates; see the bounded state path in SPEC-reset-030. | Does not itself prove compressor-driver state or electrical polarity. |
| 0x08 | Pre-start fuel-pump path at source line 8219 | Selects IDATA[0x2E].3 instead of the normal elapsed pre-start timer comparison; the local branch sets or clears XDATA[0xF9A7].3. | Internal status only; hardware output publication is specified separately. |

The bit-specific handlers at source labels code_E184, code_E20A, code_E1C7,
and code_E249 clear a corresponding mask for R3=0, query local state for
R3=1, and for R3=6 set the mask and Booleanize the selected service byte from
XDATA[0xF706] or [0xF707], chosen by RAM_2F.7, into the corresponding
IDATA[0x2E] bit. The R3/RAM_2F selectors are internal handler inputs; this
mapping does not assign external request bytes. A separate output-handler
route can also clear or set mask 0x08 while changing RAM_2E/P4 state.

These are separate byte/bit publications: a handler sets RAM_79 before it
updates the selected RAM_2E bit, without one critical section spanning both.
If Timer 1 takes its protocol-timeout clear in that interval, it clears the
mask byte while the interrupted handler may later finish writing RAM_2E. The
foreground output consumer resumes only after the handler returns, so it then
sees the final gate/value pair, which can intentionally or incidentally omit
the requested override. This is a source-permitted ordering, not a naturally
observed service transaction or a proven physical output effect. Exact
reachability, payload meaning, timeout wall time and output-driver behavior
remain open.

## Purge override byte IDATA[0x7B]

The source RAM audit maps nine direct IDATA[0x7B] references: four mainline
reads, two read-modify-writes in the service handler, and three whole-byte
writes shared with the Timer-1 protocol-timeout and response-helper clears.
Startup's IDATA zero-fill initializes the byte. Only mask 0x04 is read in the
pinned source flow.

When Hardware.1 enables the purge-control branch, a clear mask bit permits the
ordinary temperature/state gates, timer updates, and indexed lookup at
CODE[0x746D] from RPM_RT/GBC_RT. A set mask bit skips the corresponding normal
table/duty updates to XDATA[0xF806]. This is a raw internal command byte, not a
measured valve or output-pin state.

The service handler at code_E38F clears mask 0x04 for R3=0 and reads whether
XDATA[0xF806] is nonzero for R3=0/1. For R3=6 it sets the mask, reads
XDATA[0xF706] or [0xF707] according to RAM_2F.7, then writes 0 to F806 for a
zero selector byte or 0x40 for a nonzero byte. Clearing the mask does not
restore or clear F806 in that handler; the normal mainline path may replace it
on a later eligible pass.

The mask store precedes the selector read and F806 publication, with no
critical section spanning them. If Timer 1 takes its timeout clear after the
mask store, the handler can resume and write F806 while the mask remains
cleared. This is a source-permitted split publication, not a measured service
transaction. Natural request/timeout ordering, selector meaning, expiry
duration, calibrated scale, physical actuator path and electrical output
remain open.

## Direct runtime override byte IDATA[0x7A]

The pinned source declares the direct byte DEV_FLAGS at
j7es_ram.asm:122 (with RAM_7A as a second byte alias). The generated direct
DEV_FLAGS census contains 46 references: 27 reads, 16 read-modify-writes, and
three whole-byte writes. The HSP macro has one additional operand spelled
RAM_7A, so the combined source RAM audit contains 47 references to this
physical byte. It is not the bit-address alias RAM_2F.2 at bit address 0x7A:
that bit belongs to byte IDATA[0x2F], while this section concerns the direct
byte at IDATA[0x7A].

The byte is cleared by startup's IDATA zero-fill and by three whole-byte stores
at j7es.asm:1413, :16275, and :16371 (reference-BIN PCs 0x06AD, 0xCD30,
and 0xCDAC). The first is a Timer-1 protocol-timeout path; the latter two are
conditional response-handler clears. Each bit has a paired service-path
clear/set operation. For set requests, the handler selects XDATA[0xF706] or
XDATA[0xF707] according to the separate response-format selector RAM_2F.7;
that selector is not a field in IDATA[0x7A]. Bit 3 also has a non-service
writer in the UART0 HSP macro, described below.

| Bit | Paired service handler and value target | Normal-path readers | Source-local override effect |
|---|---|---|---|
| 0 | code_E688; value to ALF_2 | j7es.asm:10277 | A set bit skips the ordinary ALF_2 update from ALF_1 at code_4F2C. |
| 1 | code_E714; value to XDATA[0xFF47] | j7es.asm:8295, :8662 | A set bit skips the CODE[0x6061] seed and the later indexed CAPTURE_FAZA_MODE refresh of XDATA[0xFF47]. |
| 2 | code_E6B5; value to UOZXX_1 | j7es.asm:8358, :8592, :8656, :8924, :8951, :9592, :9706, :9732, :10437, :14672, :19909; j7es_idling.asm:174 | The listed branches skip their local ignition-angle recomputation/replacement and retain the supplied UOZXX_1 at that point. This does not suppress every later angle adjustment. |
| 3 | code_E6E2; value to XDATA[0xF88F]; UART0 HSP macro also sets this bit | j7es.asm:10403 | XDATA[0xF88F] is added to UOZXX_1 only when bits 2 and 3 are both set; bit 3 alone does not enter that addition. |
| 4 | code_E741; value to IDATA[0x6F] | j7es.asm:10358 | A set bit skips publication of the calculated injection-duration correction coefficient to IDATA[0x6F]. Its other consumers apply the byte in fuel-duration arithmetic. |
| 5 | code_E2D3; value to USSM | j7es.asm:8602, :8885; j7es_idling.asm:208, :456, :542, :773, :840 | The set bit skips the listed mapped or idle-regulator replacements of USSM. Other writes to USSM are not thereby proven absent. |
| 6 | code_E306; value to XDATA[0xF849] | j7es.asm:9193, :9272 | A set bit uses the supplied XDATA[0xF849] base idle target instead of the indexed target calculation and suppresses the listed in-motion temperature offset. Later target corrections remain separate. |
| 7 | code_E76E; value to TWAT | j7es.asm:6843 | At the 32-round sensor-window boundary, a set bit bypasses selector-4 sum conversion; the common tail and later selector consumers still run. |

For handler selectors, R3=0 clears the corresponding bit, R3=1 takes the
handler's read/current-value route, and R3=7 loads the selected service byte and
sets the bit. The bit-5 and bit-6 handlers return zero on their R3=1 route rather
than returning the held value; this is a local reply detail, not evidence about
the externally visible protocol frame.

The HSP UART0 macro is an additional writer of bit 3, not a service-selector
alias. With RAM_26.7 set, its first receive phase accepts 0xEE into the
RAM_7E handshake; on the following phase it clears RAM_7E before inspecting
S0BUF. Byte 0x88 clears RAM_26.7 and exits without clearing bit 3. Any other
byte is first stored at XDATA[0xF88F], then the macro executes
ORL RAM_7A,#08h. The read-modify-write sets bit 3 while preserving the other
bits in IDATA[0x7A]. Since the foreground angle path adds XDATA[0xF88F] only
when bits 2 and 3 are both set, the HSP writer can satisfy the bit-3 half of
that gate; this does not establish that the path occurs naturally or prove an
external angle/output effect. The foreground cannot run until the UART ISR
returns, so on this path the F88F byte store precedes publication of bit 3.

The Timer-1 whole-byte clear at 0x06AD is reached from the protocol-timeout
branch after the gated RAM_78 interval reaches 0x14 and the counter at
IDATA[0x92] is not its special value 1 and is at least 0xFA. It clears all
eight bits together with RAM_79, RAM_7B, RAM_7C and protocol gates, then
reinitializes the receive buffer. This is a bounded source-defined expiration
path for service and HSP-set override bits; it does not give the selector
payloads physical units or establish a wall-clock duration. The two response
helper stores at 0xCD30 and 0xCDAC remain conditional on RAM_2F.5 and their
respective internal dispatch branches.

The table establishes direct source conditions and local effects only. The
payload scales/units, natural command reachability, interactions with unguarded
writers, physical signal mapping, reference-BIN identity, and exact
actuator/angle consequences remain open. It does not promote any scenario or
close the package-2 shared-state contract.

## Shared transmission count `IDATA[0x51]`

The pinned RAM map assigns the direct byte at IDATA `0x51` to `RAM_51`. The
generated source xref finds 37 references in the main source and one HSP macro
template reference; direct source ownership resolves into a producer and
consumer handshake rather than an isolated scratch byte:

Address-class warning: direct byte `IDATA[0x51]` (`RAM_51`) is not the bit
address `0x51`. In 8051 bit-address space, bit address `0x51` is
`IDATA[0x2A].1` (`RAM_2A.1`), the start-threshold flag with five source
references listed in the generated [bit xref](../_generated/source-bit-xref.md).
The same numeral therefore names two distinct storage locations and must not
be merged when reconciling byte-level queue state with named-bit ownership.
The generated bit xref now emits a global numeric-collision table for all
referenced direct-byte/bit-address pairs, so this warning is not a one-off
manual exception.

| Context | Source operation | Contract boundary |
|---|---|---|
| Startup | The ordinary IDATA clear of `0x2E..0xFF` clears `0x51` before runtime interrupt service. | Initialization only; later producers publish new lengths. |
| UART0/buffer startup (`j7es.asm:15139–15158`, reference function `MOD00_FNBFD6`) | Programs `S0CON`, `PCON`, `ADCON0`, and serial reload registers; clears `IDATA[0x7E]`, `[0x51]`, `[0x92]`, `[0x93]`; sets DPTR6=`0xF700`, DPTR7=`0xF600`; sets `IDATA[0x2F].0`, `REN0`, and `ES0`. The reset-root caller is at `0x1A74`, after `PRSC=0xD5`. | This does not erase either XDATA payload area. `IDATA[0xA8]` is written indirectly and is separate from direct SFR `IEN0`; only `IEN0.4` is set. Under the owner-confirmed 16-MHz crystal profile and pinned `S0REL=0x3D0`, C509-L settings imply 10,416.7 bit/s by the manual formula; this is derived, not a measured line rate. See `SPEC-reset-055`. |
| Shared queue initializer | `MOD00_FNC008` clears direct `IDATA[0x51]` and indirect `IDATA[0x92]`, selects DPTR7, writes base `0xF600`, then restores the previous `DPSEL`. Three seeded reference-BIN probes select prior banks 0, 5, and 7 and observe both counters cleared, DPTR7 set, and the original selection restored. | This does not erase payload bytes or establish when any of the 18 caller edges invokes the helper relative to RX/TX events. Direct SFR `DPSEL` and indirect `IDATA[0x92]` are distinct storage despite the shared numeric address. See `SPEC-reset-054`. |
| Ordinary reply builder (`j7es.asm:15180`, `:15219–15397`) | Buffer initialization zeros the byte. The XRAM/ROM/IDATA-pointer append helpers increment it once per emitted byte. | The count uses 8-bit byte arithmetic; the helpers contain no saturation or explicit overflow check. |
| Reply checksum (`j7es.asm:17218–17232`) | The routine copies the count to `R3`, sums that many bytes from XDATA `0xF600`, writes the sum at the current end, then increments the count. | If called with a zero count, `DJNZ R3` wraps and performs 256 iterations. The required nonzero precondition must be established by every caller before this can be treated as a normal checksum contract. |
| Ordinary transmit start (`j7es.asm:15197–15208`) | Sets the stream pointer to XDATA `0xF600`, resets receive/pending state and raises `TI0`; it does not assign the count. | It consumes the count previously produced by the formatter. |
| UART0 transmit ISR (`j7es.asm:15902–15920`) | A nonzero count sends the byte at `@DPTR` through `S0BUF`, advances the pointer and decrements the count. At zero it marks the queue empty, clears the protocol interval, and marks TX complete. | This is the runtime consumer shared with reply formatting. The complete ordinary formatter-to-TX lifetime and all caller gates remain to be joined. |
| HSP telemetry producer (inline macro at `j7es.asm:777`; template `j7es_hsp_m.asm:1–95`) | In the EX6 path, the producer prepares telemetry, sets the count to nine, sets `DPTR` to XDATA `0xF8D0`, then raises `TI0`. | EX6 is configured at priority level 3 and UART0 at level 1 in this source profile. UART0 therefore cannot preempt the active EX6 handler; this orders HSP count publication before UART service in the configured priority model. |

This source-derived handshake gives `MOD02_VAR09` the provisional meaning
“queued transmit-byte count / remaining-byte count” across the builder and UART
ISR. It does not prove that the reference BIN implements the pinned source
sequence: existing `WDT-CMD-01` samples the byte but does not capture its byte
stream, while `DIAG-FLOW-02` records only a bounded diagnostic session. The
indirect IDATA aliases not covered by the direct-operand xref, all
producer/consumer interleavings, natural TX-complete publication, and
source-to-image identity remain open. Do not treat
the count as an independent diagnostic timeout or as proof of successful wire
transmission.

Three additional Keil CLI reference-BIN probes enter the HSP serializer at
`PC=0x02C4` with debugger-seeded state. They establish that the accumulator
comparison accepts equality (`A=1`, `IDATA[0xB5]=1`), rejects a below-threshold
value (`A=1`, threshold `2`) without publishing, and that clearing `RAM_26.7`
suppresses publication while interval accumulation still updates. The equality
case publishes count nine and the expected packet; the two suppressed cases
preserve the prior queue/payload. Expected snapshots are hash-linked in
`vectors.json` under `RESET-HSP-PACKET-PUBLISH-THRESHOLD-*`. These local tests
do not prove natural gate activation, cadence, ordering with ordinary UART
traffic or wire output.

Three Keil C509-L probes bound the interrupt evidence. The isolated
`RESET-EX6-P1.3-REQUEST-MASKED-01` drives simulated P1.3 low then high while
EX6 is locally enabled and global interrupt admission is masked; its measured
snapshot has `IRCON=0x20`, confirming a pending EX6 request. In the paired
reset-started run `RESET-EX6-P1.3-REQUEST-ADMISSION-01`, whose signal script
uses `twatch(3521353)`, stops at vector `0x006B` (`IEX6`); the matched
no-pulse control `RESET-EX6-P1.3-REQUEST-ADMISSION-CONTROL-01` stops at the
first-foreground breakpoint `0x2130`. Both snapshots have `IEN0=0x9D`,
`IEN1=0x60`, and `IRCON=0x41`. This paired result confirms EX6 vector admission
for that simulator stimulus and reset-started state. It does not establish
physical timing, recurring cadence, HSP-path selection, completion of the ISR,
or any `RAM_51` producer/consumer interleaving; the shared-count contract and
package status remain open.

The follow-up queue-publication pair sets breakpoints at `0x0333` (the
instruction after the source/BIN `MOV RAM_51,#9`) and the first-foreground
boundary `0x2130`. With the same scheduled P1.3 pulse, execution reaches
`0x2130` with `IDATA[0x26]=0x20` and `RAM_51=0`; the no-pulse control reaches
`0x2130` with `IDATA[0x26]=0` and `RAM_51=0`. Neither run reaches the queue-count
publication breakpoint before that boundary. This is a bounded observation
for this reset-started state, not proof that the HSP publication branch is
unreachable under an enabled/active profile or later event sequence.

The debugger-seeded follow-up `RESET-EX6-PIN-DURING-UART-01` targets the UART0
TX prologue at `PC=0xCB95` with `SP=0xC5`, a synthetic return frame, and
`RAM_51=1`. Its Keil signal script now runs after the PC/state setup. A P1.3
falling edge is admitted at EX6 vector `0x006B`; the measured snapshot has
`SP=0xC9`, `RAM_51=1`, and the hardware return address `0xCB99` at the stack
frame. The interrupted UART path had completed its first two prologue pushes
and had not yet executed `MOV A,RAM_51` at `0xCB9D`. This proves local
preemption of seeded UART code in this C509-L model, not a natural UART/HSP
overlap, execution of the HSP producer, any count/pointer collision point, or
wire output. The earlier run of this probe is superseded: the adapter emitted
its signal before `PC` setup, so that run did not test the intended overlap.

### Direct checksum-caller audit

The pinned `j7es.asm` contains 18 direct calls to the checksum helper. Their
final input lengths are bounded below 256 for the pinned source and reference
image (SHA-256
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`). The
lengths below combine immediate counter assignments, fixed pointer-table
terminators and, where used, ROM-string terminators in that image. The count
helpers themselves have no saturation check; the bounds are caller-specific:

| Caller class | Direct source callsites | Positive-count basis |
|---|---|---|
| Fixed count, no append | `code_DEBF`, `code_E2A8`, `code_E377`, `code_E49F`, `code_E79B` | Final counts are 5, 7, 10, 7, and 7. |
| Fixed count plus terminated pointer records | `FMT_RPL_RLI_ASS`, `FMT_RPL_RLI_EOL`, `code_DCF8`, `code_DD3C` | Final counts are 42, 33, 17, and 31, respectively, using the pinned image's code-table terminators. |
| Fixed count plus terminated ROM records | `FMT_RPL_RLI_BSN`, `FMT_RPL_RLI_ESN`, `FMT_RPL_RLI_MD`, `FMT_RPL_REI_VIN`, `FMT_RPL_REI_RSC` | Final counts are 18, 14, 10, 32, and 22. |
| Fixed count plus pointer records | `code_E5CB` | Its three callers enter after a base count of 6; the selected record set yields 22, 57, or 107 bytes. |
| Variable error-list response | `code_DBE3` | Direct writers clear the counter or increment it at most 64 times in the fixed scan; `5+3*n` therefore yields 5..197, assuming no indirect IDATA alias writes. |
| Variable memory-read response | `code_E3F3` → `code_E415` | The accepted request length is 1..0x77 and the count is length + 5, yielding 6..124. |
| ROM-string identity response | `FMT_RPL_REI_` | Its parent zeros the count; terminated strings at the selected ROM addresses sum to 87 bytes in the pinned image. |

Thus every direct source call has a positive final count in this source/image
pair, with maximum 197; the claim does not cover indirect entry aliases,
different image contents or every runtime producer/consumer interleaving.

The `code_DBE3` path also has a separate zero-item edge: after `R2=0`,
`ORL A,#80h` makes its following `JZ` unreachable, so `COPY_XRAM` receives a
zero `DJNZ` counter and performs 256 iterations. The checksum count still stays
positive at 5 for that source path; whether the reference BIN reaches this edge
and the resulting copy destination effects remain unverified. The direct
caller audit does not settle formatter/TX overlap, response-buffer lifetime,
or natural byte-stream behavior.

For the special response branch at `j7es.asm:17239–17279`, the count source is
`IDATA[0x93]`: direct writers clear it or increment it at most once per entry
in a 64-entry scan, so the direct-source path yields 5 through 197
(`3*n+5`). The bound assumes no indirect alias writes; complete
caller-to-producer ordering and reference-BIN reachability have not been ruled
out.

## UART message, response and receive-rearm state

The `RAM_2F` state bits and `RAM_78` timing byte form a source-visible lifecycle
around the shared transmit count; this is separate from the external protocol
meaning of each command:

| Boundary | Pinned-source transition | Scope / unresolved point |
|---|---|---|
| First received byte (ordinary RX parser) | When the receive count is zero, the ordinary UART parser clears `RAM_2F.1`, sets `IEN3.3`, stores the byte, and advances the receive count. | The HSP macro takes a separate RX branch. `IEN3.3` is recorded only as the paired source gate; its hardware-level meaning is not inferred here. |
| Completed frame or receive timeout (ordinary RX parser) | The UART completion branch disables `REN0` and `IEN3.3`, clears the expected-length state `RAM_2F.2`, zeros `RAM_78`, and sets `RAM_2F.3`. The Timer-1 receive-timeout branch does the same after `RAM_78` reaches `0x28` while `REN0=1`, `RAM_2F.3=0`, and `RAM_2F.1=0`. | The `0x28` threshold is a source counter value, not a calibrated elapsed time. The timeout's natural cadence and any malformed-frame side effects remain unverified. |
| Validation and formatting | With `RAM_2F.3=1`, foreground checks the frame and dispatches it. A formatter can set `RAM_2F.4`; ordinary dispatch then calls the response-start gate. | Request validation, command-specific response bytes and protocol compatibility belong to MOD07; this crosswalk only records shared-state ordering. |
| Response start | For `RAM_78` in `[0x08,0x32]`, the ordinary start gate initializes the XDATA transmit pointer, clears `RAM_2F.3`, `.0`, and `.4`, zeros `RAM_78`, and raises `TI0`; it does not modify `REN0`. A `RAM_78 < 0x08` call returns without starting through this branch. | The `>=0x33` alternate path and all direct callers outside this ordinary gate are separate branches. No whole-frame wire trace is implied. |
| TX complete and receive re-arm (ordinary mode) | When `RAM_51` reaches zero, the UART TX branch sets queue-empty `.0`, zeros `RAM_78`, and sets completion `.1`. Thereafter the Timer-1 response-state branch counts to `0x14`; on equality it clears `RAM_78`, increments `IDATA[0x92]`, and, when that byte becomes `1`, loads `S0RELL` from `IDATA[0xA8]`, clears `IDATA[0x91]`, and sets `REN0`. A first subsequent ordinary-parser byte clears `.1` and reasserts `IEN3.3`. | These are source counter thresholds, not wall-clock guarantees. The later `IDATA[0x92] >= 0xFA` cleanup clears `.1`, `.5`, `.6` and associated state, calls a separate helper, then sets `REN0`; the helper's full effects and natural occurrence remain outside this bounded transition. |

This joins the direct response-builder, UART consumer and mainline receive-rearm
branches for the pinned source snapshot. It does not settle indirect aliases,
interrupt/foreground overlap outside the explicit priority windows, alternate
formatter callers, source-to-reference-image identity, or naturally observed
receive/transmit byte streams. No protocol timing in milliseconds is derived
unconditionally from `RAM_78` or the `0x28`/`0x14`/`0xFA` thresholds; a
conditional CT1 hardware scale is derived below and in `SPEC.md`.

#### Ordinary request-to-response receive lockout

The ordinary-mode source path supplies a static exclusion for a second
ordinary request arriving while the first ordinary reply is still active:

| Transition | Source evidence | Consequence within this path |
|---|---|---|
| Begin ordinary frame | `RI0_TI0_0` enters the ordinary parser only when `RAM_26.7=0`; on the first byte it clears `RAM_2F.1` and receives while `REN0=1`. | A completed frame is represented by `RAM_2F.3`; this row does not cover HSP-mode RX. |
| Close receive before dispatch | UART completion (`j7es.asm:15881–15887`) and Timer-1 timeout (`:1361–1373`) clear `REN0` before setting the frame-ready state `RAM_2F.3`. | The ordinary request handler runs with receive disabled. |
| Build/start ordinary reply | Mainline (`:12187–12195`) calls `PROC_MSG`/`FMT_RPL`, then the `.4` response gate calls `SEND_RPL`; `START_RPL` clears `.3`, `.0`, `.4` and raises `TI0` but does not set `REN0` (`:15197–15208`). | The ordinary TX consumer owns the published count while the next ordinary frame cannot begin through `REN0`. |
| Re-arm after TX | UART sets `RAM_2F.1` only after `RAM_51` reaches zero (`:15907–15920`); Timer 1 sets `REN0` only after the `.1` response delay reaches `0x14` (`:1381–1398`). | In this normal-mode cycle, the next ordinary parser admission follows TX completion, not an active ordinary response. |

This closes the ordinary-request-to-ordinary-response overlap for the traced
normal-mode receive cycle, conditional on the source's mode and state gates. It
does not close cross-mode writers: HSP publication independently sets `REN0`
and replaces the shared count/pointer, and cleanup or mode-transition paths
must be checked against a live queue. The separate EX6-vs-UART0 race above
therefore remains; neither natural overlap nor a wire trace is claimed.

#### `SEND_RPL` threshold instruction window

The pinned ASEM listing resolves `SEND_RPL` to PC `0xD1E1`. In the reference
BIN, the first comparison ends at `0xD1E6`, the second `MOV A,RAM_78` is at
`0xD1E8`, the ordinary `START_RPL` call is at `0xD1EF`, and the `JNC` target is
`0xD1F7`. The source labels `code_DBCE` and `code_DBD1` resolve to `0xD1F7` and
`0xD1FA`; their suffixes must not be treated as physical addresses.

The measured reference-BIN probes confirm the two stable branch outcomes and
one debugger-forced change after the first comparison: `0x32` reaches `0xD1EF`,
`0x33` reaches `0xD1F7`, and forced `0x32→0x33` at `0xD1E8` reaches `0xD1F7`.
This demonstrates the consequence of the inter-instruction value change, not
that CT1F was accepted there. The exact trace and inputs are retained in
[`ram78-response-window-vectors.generated.json`](../_generated/ram78-response-window-vectors.generated.json)
and [`ram78-response-window-probes.json`](../_generated/ram78-response-window-probes.json).
Natural interrupt admission and collision frequency remain under
`OQ-RESET-008`; no scenario status is inferred.

The reset-started trace `RESET-RAM78-SEND-RPL-NATURAL-WINDOW-01` adds one
unseeded UART0 candidate-frame path with non-halting callbacks at CT1 `0x00DB`,
Timer-1 `0x061D`, and `SEND_RPL` PCs `0xD1E1`, `0xD1E3`, `0xD1E8`. It reaches
`0xD1E1` with `IDATA[0x78]=0xBD`, `RAM_2F=0x39`, and `IEN3=0`; the value and
`IEN3` remain unchanged at `0xD1E3` and `0xD1E8`. The preceding Timer-1 callback
observed `0xBC`; no CT1 or Timer-1 callback occurs between the two read
boundaries in this run. The selected branch reaches `0xD1F7` and matches the
expected PC. Thus the completed-frame path measured here has CT1 disabled, but
the trace does not exercise `0x32→0x33`, exclude a Timer-1 interleaving in other
phases, or establish a universal race-free guarantee. The reference BIN and
the full run metadata are in `vectors.json`; input and tracepoint declarations
are in `probes/ram78-send-rpl-natural-window.json`.

A separate measured control changed only `serial0_input.initial_delay` from
`10,000,000` to `10,001,512` Keil states. Early CT1 tracepoints moved by
`1,890` observed states, but the Timer-1 trace sequence remained at the same
observed state values; `SEND_RPL` still entered at `23,768,750`, with reads at
`23,768,751` and `23,768,755`, and the selected branch remained `0xD1F7`.
This did not shift Timer-1 into the read gap and is not a second-phase collision
test. Its result is retained as a negative control, not as evidence against
another phase or state. See
[`ram78-send-rpl-phase-plus-1512.json`](probes/ram78-send-rpl-phase-plus-1512.json),
[`vectors.json`](vectors.json), and
[`ram78-send-rpl-phase-plus-1512-result.json`](../_generated/ram78-send-rpl-phase-plus-1512-result.json).

Two further reset-started runs reach both sides of the threshold under the same
candidate UART0 byte sequence, with no debugger RAM/SFR/port writes. For the
same `AIN0=5.0 V` simulator VTREG and `18,525,950`-state initial delay,
`IDATA[0x78]` is `0x32` at `0xD1E1`, `0xD1E3`,
and `0xD1E8`; the preceding Timer-1 tracepoint sees `0x31`, and execution
reaches `0xD1EF`. At delay `18,523,845`, those samples are `0x33`, the preceding
Timer-1 tracepoint sees `0x32`, and execution reaches `0xD1F7`. `IEN3=0` in both
profiles and neither has a Timer-1 entry between the reads. The Timer-1
tracepoint is at ISR entry; `RAM_2F=0x39` selects the source branch with
`RAM_2F.3=1` and `.1=0`, which increments `RAM_78` later in the same handler
(`j7es.asm:1376–1398`). Thus the observed pre-/post-increment pairs
`0x31→0x32` and `0x32→0x33` are completed before foreground `SEND_RPL`, not
inside its read gap. The observations establish reachability of each stable
value/branch in the specified simulator profile only; they do not observe the
`0x32→0x33` update in the read gap or qualify a physical UART. Probe
inputs/results are
[`count-32`](probes/ram78-send-rpl-count-32.json),
[`count-33`](probes/ram78-send-rpl-count-33.json), and the corresponding
generated result JSON files.

#### CT1 startup reload and conditional time scale

At `j7es.asm:4736–4744`, startup clears `IEN3`, writes `CT1CON=0x43`, sets
`SYSCON.RMAP` for the mapped CT1 reload registers, writes high/low reload bytes
`0xFE/0x0C`, then clears `RMAP`. The corresponding reference-BIN instructions
match at `PC=0x1A36..0x1A4B`. The C509-L manual says the first low-byte write
starts the free-running compare timer and a rollover reloads the programmed
value. With `CT1P=1` and `CLK12..10=011`, the input is `fOSC/16`; the reload
distance is `0x10000-0xFE0C=500` timer ticks. Thus one ideal overflow period is
`8000/fOSC` seconds, conditional on that hardware configuration. For the
user-confirmed Январь 7.2 family nominal `fOSC=16 MHz`, this is a calculated
`0.5 ms`, not a measured ECU period. The earlier 12-MHz Keil project setting is
only a simulator-profile parameter and does not replace the family nominal.
The nominal alone does not identify the PRSC/CLK configuration or establish the
exact board/reference-BIN pairing. Whether the simulator's timer model matches
hardware, and how many pending overflows are accepted under masking/coalescence,
remain unresolved. See
[`C509-L User's Manual, §§6.3.2.1–6.3.2.2`](https://www.infineon.com/assets/row/public/documents/10/53/m509.pdf)
and `OQ-RESET-008`.

### High-speed telemetry transmit pointer

The EX6 telemetry macro has a source-complete data-pointer-bank handoff for its
fixed nine-byte packet:

1. Its last packet-field writes select DPTR bank 7. No later instruction in the
   macro changes `DPSEL` before it loads `DPTR=0xF8D0`, publishes
   `RAM_51=9`, and raises `TI0`.
2. The macro then selects bank 5 before returning from EX6. In the pinned
   interrupt-priority profile, EX6 is priority 3 and UART0 is priority 1, so
   UART0 cannot preempt the macro between pointer/count publication and this
   bank restore.
3. The UART0 transmit branch saves `DPSEL`, selects bank 7, reads `@DPTR`,
   advances that selected pointer and decrements `RAM_51`; it restores the
   saved bank afterward. The ISR itself therefore advances the telemetry
   pointer on each transmit service while the count is nonzero.

This resolves the source-level handoff and the UART ISR's selected-bank access
for this macro and priority profile, but not uninterrupted packet continuity:
ordinary routines also select bank 7 (including transmit-buffer initialization
at `j7es.asm:15180–15190`), so they can change that bank's DPTR between UART
services. Whether any such
writer is reachable during an active HSP packet is not established. The analysis
also does not prove that the reference BIN contains this sequence, that all nine
bytes are observed in order on a wire, or that HSP and ordinary formatters
cannot collide through the shared count/queue state.

#### Higher-priority publication is not serialized against UART0

`HSP_SEND_MSG` is expanded inside `IEX6_0` at `j7es.asm:776–777`. On the
successful telemetry branch, `j7es_hsp_m.asm:85–96` writes the fixed count 9,
selects the bank-7 packet pointer `0xF8D0`, clears `RAM_2F.0`, and raises
`TI0`. Its local divider/threshold gate does not test the previous `RAM_51` or
the queue-idle bit. `RI0_TI0_TR` at `j7es.asm:15892–15931` consumes and decrements
that same count while advancing bank-7 `DPTR`. Neither this UART transmit body
nor the `IEX6_0` function chunk clears `EAL`; with EX6 enabled above UART0,
the higher-priority handler is therefore permitted to arrive during the active
UART ISR.

Do not treat the pinned image's `Hardware.5=0` as a guard that disables this
producer. The byte-matched ASEM/BIN crosswalk resolves the `code_299` test at
`PC=0x0293`: its taken and fall-through paths converge at `PC=0x02B1` and then
reach the `HSP_SEND_MSG` expansion at `PC=0x02C4`. Inside the macro, the modulo-3
gate is at `0x02CB`, the HSP-request gate at `0x02E7`, and the delta-threshold
comparison at `0x02EB..0x02F0`. Thus the configuration byte alone does not rule
out a count/pointer replacement in this image. The crosswalk is indexed in
[`iex6-source-branch-crosswalk.md`](../_generated/iex6-source-branch-crosswalk.md);
natural admission of the complete telemetry branch while UART0 is active
remains unobserved.

If the HSP send branch is accepted at that point, it replaces the live count and
bank-7 pointer without an atomic queue handoff. The saved/restored `ACC` and
`PSW` in `IEX6_0` preserve the UART's in-flight branch state across the nested
handler. The following instruction-boundary consequences are therefore
source-derived:

| UART0 interruption point | Effect after EX6 returns |
|---|---|
| After `MOV A,RAM_51`, before `JZ` | `JZ` still tests the old count. If it was zero, UART takes the old queue-complete branch, sets queue-idle/completion after HSP cleared idle, and the next TX service can skip because `.0` is set. If it was nonzero, UART continues with the new bank-7 pointer and new count. |
| After the nonzero `JZ`, before `MOVX A,@DPTR` | UART reads from the newly published HSP pointer, then advances it and decrements the new count; any unsent ordinary suffix is abandoned. |
| After `MOVX A,@DPTR`, before `MOV S0BUF,A` | EX6 preserves the already-loaded ordinary byte in `ACC`; UART writes that byte after return, then advances the now-reset HSP pointer and decrements the HSP count. This can yield an ordinary byte followed by a truncated HSP packet. |
| After `DEC RAM_51` | The HSP publication replaces the decremented value with nine; the current ordinary byte may already have been sent, but the next service starts from the HSP pointer. |

Seven isolated Keil C509-L probes now exercise the reference-BIN instruction
fragments without claiming natural reachability. The seeded serializer entry at
`0x02C4` with `R7=0`, `RAM_26.7=1`, old accumulator `0x0000`, `R2:R3=0x0110`,
and threshold byte `IDATA[0xB5]=0` passes the modulo-3 and threshold tests. At
`0x0333`, after the count store, `RAM_51=9`, `IDATA[0xB0..0xB5]` is
`10 01 00 00 00 00`, and `XDATA[0xF8D0..0xF8D8]` is
`A5 5A 01 10 01 AA DD BB CC`. At `0x0346`, after the remaining stores,
`DPSEL=5`, `S0CON=0x12`, `RAM_2F=0xE6`, and `RAM_78=0`. A matched seeded
control with `R7=1` reaches `0x0346` without changing the sentinel count,
accumulator, packet, or UART control value.

The separate UART consumer probe starts at `0xCB9D` with a synthetic post-
prologue stack and bank-7 pointer at `0xF8D0`; it reaches `0xCBB3` with
`RAM_51=8`, `DPSEL=7`, and bank-7 `DPTR=0xF8D1`. Four additional probes inject
the modeled HSP count/pointer after the UART's old-count load, after its
nonzero-branch decision, after `MOVX`, or after `DEC`. They respectively
observe stale-zero completion with new `RAM_51=9`; resumed consumption from
the new queue (`RAM_51=8`, pointer `0xF8D1`); preservation of the already-loaded
old byte in `ACC` while the newly published queue advances to count 8/pointer
`0xF8D1`; and a new count 9/pointer `0xF8D0` surviving to ISR return. These are
debugger-seeded state injections at instruction checkpoints, not EX6 execution
or proof of natural interleaving. Keil's `S0BUF` readback is zero at the
consumer checkpoint, so none of these probes establishes a byte on the serial
wire. Input and measured records are
[`hsp-packet-publication-instruction-probes.json`](probes/hsp-packet-publication-instruction-probes.json)
and [`hsp-uart-boundary-interleave-probes.json`](probes/hsp-uart-boundary-interleave-probes.json),
with `vectors.json` IDs `RESET-HSP-PACKET-PUBLISH-DIVISIBLE-01`,
`RESET-HSP-PACKET-PUBLISH-DIVIDER-CONTROL-01`, and
`RESET-HSP-UART-CONSUMER-FIRST-BYTE-01`, plus
`RESET-HSP-UART-INTERLEAVE-AFTER-ZERO-COUNT-LOAD-01`,
`RESET-HSP-UART-INTERLEAVE-AFTER-NONZERO-JZ-01`,
`RESET-HSP-UART-INTERLEAVE-AFTER-MOVX-01`, and
`RESET-HSP-UART-INTERLEAVE-AFTER-DEC-01`. The four local fragment consequences
now match the injected reference-BIN observations; natural EX6/HSP publication
inside an active UART ISR, scheduler reachability, full packet TX, and physical
wire output remain unproved.

This is a source-level non-exclusion/race finding for the pinned source and
priority profile, not proof of natural reference-BIN overlap or an observed wire
trace. Whether event cadence or configuration keeps the gates mutually
exclusive remains open; no scenario status is promoted.

### Timer-1 reset-started interval series

Vector `TIMER1-11` runs from reset without debugger-seeded timer or scheduler
state and records 20 natural Timer-1 ISR entries at `0x061D`, followed by the
release checkpoint at `0x064F`. The simulator's approximate `STATES` counter
advances by 1342 or 1343 between successive entries; `RAM_46` descends from
`0x14` to `0x01`, then the release latch is set and the divider reloads to
`0x14`. This is a reset-started observation of one C509-L Keil profile, not a
physical period measurement. It does not establish the fitted oscillator,
long-load coalescing, foreground maximum duration, or watchdog/deadline margin.

### CFG linkage for the reset one-wire reader

The ASEM listing resolves the one-wire source routines to actual PCs; the CFG
assigns the corresponding internal IDs `MOD00_FNDCF9` (entry `0xDCF9`, presence
test), `MOD00_FNDD48` (`0xDD48`, command sender), `MOD00_FNDD7B` (`0xDD7B`, byte
reader), and `MOD00_FNDDC2` (`0xDDC2`, eight-byte reader/CRC caller). These four
functions now share the bounded `SPEC-reset-008` semantic scope. Keil branch
probes cover 9, 3, 4, and 4 CFG branch sites respectively; taken and
fall-through successors matched all 40/40 observed PCs. This validates
instruction-level branch routing in the reference BIN only. Presence timing,
external P9.3 stimulus, device identity, and reset-started physical transaction
remain outside this evidence.

### Checksum writer crosswalk update — 2026-10-30

`RESET-CHECKSUM-POWER-01` and `RESET-CHECKSUM-CMD-NATURAL-01` observe two
different reset-started checksum-writer routes in the selected simulator
profiles. The first publishes `0x8001`; the active-session command route
publishes `0x82FE` before watchdog reset dispatch. Therefore the earlier
cross-contract note that the separate power/engine-off writer lifecycle is not
closed refers to its physical trigger/timing and retained-data semantics, not
to internal simulator reachability. Neither trace establishes power-loss
persistence or the fitted board's shutdown behavior.

### Mode-selected ownership of direct bytes `IDATA[0x64..0x67]` — 2026-10-30

The hash-pinned direct operand xref has 32 references to `USSM` (14 reads,
18 writes), 24 to `PSM` (16 reads, 2 read-modify-writes, 6 writes), 17 to
`RAM_66` (10 reads, 7 writes), and 8 to `RAM_67` (2 reads, 3
read-modify-writes, 3 writes). Sources span reset/main, idle, DAD, GBC, and ETM
assembly. These are direct byte symbols at IDATA `0x64..0x67`; identically
numbered bit addresses are `IDATA[0x2C].4..7`, separate storage as shown in the
generated global byte/bit collision table.

The source crosswalk resolves the apparent `RAM_66/67` overlap by the profile
gate `CODE[0x5F00].0`. In the Timer-1 handler, `RAM_28.5` first permits the
position-control region; if bit 0 is set, the handler copies `USSM` to `PSM`
and jumps around the stepper code that reads or writes `RAM_66/67`. With bit 0
clear, the ordinary branch uses `RAM_67` as a countdown and `RAM_66` as the
signed one-step ramp, then derives the next delay from `CODE[0x6137]`. Startup
sets `IEN2.4` only on the bit-0-set COMSET setup branch. The `ICS_0` handler
selects compare pairs from `XDATA[0xF8A2..0xF8A5]` for `RAM_67` states 0/2,
uses the fixed `0x28` increment on states 1/3, and advances the state with
`(RAM_67+1)&3`. The gated ETM foreground path calls `CALC_ETM_OPEN_RATIO` to
map the current `PSM` through `0xA338` into `RAM_66`, then
`CALC_ETM_PWM_PARAM` consumes that mapped value and publishes timing/compare
parameters. The pinned reference image's `CODE[0x5F00]` byte is `0x16`, so the
ETM/COMSET branch is not selected in that image; its source semantics are not
therefore a reference-BIN observation.

The pinned image's vector `0x0093` separately dispatches to the compare-match
handler at `0xB9A7`. Its bounded local behavior is recorded in
[`SPEC-reset-037`](SPEC.md):
the routine snapshots `IRCON1`, scans CM4–CM7 in order, adds `IDATA[0x44..0x45]`
to at most one eligible compare register, acknowledges the selected high flag,
and updates `CMEN`/`P4`. Keil tests establish only the forced handler path and
branch outcomes, not natural interrupt delivery or a physical output waveform.

`USSM/PSM` remain cross-context values: startup seeds them, multiple
foreground procedures publish or adjust `USSM`, Timer 1 changes `PSM`, and the
ETM map samples `PSM` before its helper call. The direct census does not prove
all writer call gates, freshness/ordering at the update boundary, indirect
aliases, or the physical unit/actuator. It closes only the direct source-level
profile reuse of bytes `0x66/0x67`; it is not a global lifetime or concurrency
proof and does not promote any scenario.

### Indirect upper-IDATA/SFR numeric alias `0xA8` — 2026-10-31

The pinned source uses indirect `@R0` at `0xA8` as a RAM shadow while separately
accessing the direct SFR `S0RELL`, also numbered `0xA8`. Initial UART setup
stores `0xD0` into each distinct space and sets `S0RELH=0x03`. Two reset-root
branches publish `0xF3` or `0xF7` only to indirect IDATA; a recovery path stores
`0xD0` into the shadow and then copies it into direct `S0RELL`. In Timer 1, a
state transition at the byte counter in `IDATA[0x92]` copies the current shadow
to `S0RELL`, clears `IDATA[0x91]`, and enables `REN0`. In the ordinary request
path, the first received byte clears `RAM_2F.1`, the foreground formats the
response and publishes any selected shadow value, TX completion sets `.1`, and
only then can Timer 1 advance this response-state branch. This establishes
source-level producer-before-consumer order for that flow. The pinned `0x81`
handler writes `0xF3` only when the active-session and response-idle gates pass
and its raw secondary selector is `0x26`; selector `0x39` writes `0xF7`. The
selector is sourced from `XDATA[0xF706]` or `[0xF705]` according to
`RAM_2F.7`; the command byte is read from `[0xF705]` or `[0xF704]` in the same
respective modes. Other selectors or failed gates do not make either store.
These are raw source conditions, not semantic command names or proof those
values arrive naturally. Each shadow update and read is one byte operation, so
the consumer receives an old or new complete byte, not a torn value. HSP or
cleanup interaction and actual UART line timing remain open. Preserve the
distinction between direct SFR and indirect IDATA in `SPEC-reset-007` and the
diagnostics module. With source-fixed `S0RELH=0x03`, `SMOD=BD=S0P=1` and the
user-confirmed 16-MHz nominal, the C509-L formula yields calculated rates of
38,461.5 bit/s (`S0RELL=0xF3`), 55,555.6 bit/s (`0xF7`), and 10,416.7 bit/s
(`0xD0`). These are nominal calculations, not measured ECU line rates; see
`SPEC-reset-007`/`SPEC-reset-055` and C509-L User's Manual §6.5.1.

### Upper-IDATA four-record handoff — 2026-10-31

The pinned-source producer initializes its indirect pointer to `0x80`, advances
it by four after each group, and exits at `0x90`; it therefore writes exactly
four four-byte records into `IDATA[0x80..0x8F]`. `CLR EAL` precedes the four
stores and `SETB EAL` follows them, but the previous global-enable state is not
saved. Each record is protected from ISR interleaving; the 16-byte window is
not one atomic publication. The natural reset-started 16-MHz trace
`RESET-EAL-ROUTINE-3F15-01` records all four groups and their state transitions
in the earlier 3F15 section above.

The EX6-side selector byte is source-bounded to 0–3: its counter is advanced
with `AND 3`, an alternate writer masks it with `AND 2`, startup clears it, and
the consumer selector receives that byte. After bit-1 inversion and two
`RL A` operations, the resulting record starts are `0x88`, `0x8C`, `0x80`,
`0x84` for selector values 0, 1, 2, 3. Selector bit 0 chooses whether the
four-byte consumer destination is `IDATA[0x14..0x17]` or
`IDATA[0x10..0x13]`; the first and third source bytes may receive a separately
gated launch correction. At reference address `0x03BC`, the EX6 path tests the
current event index for 8; at `0x03BF`, it copies the current selector into
`IDATA[0x43]`, then derives the record base and reads the selected bytes in the
same top-priority, non-reentrant handler. Selector changes for that event occur
before this snapshot; foreground cannot run between snapshot and record read.
This closes the per-event selector-consistency question, but not whether all
four selector values naturally occur or consume the newest published
generation. Cross-pass ordering and physical record scale remain open under
`OQ-RESET-008` and `OQ-CRANK-008`.

The adjacent ignition-record producer also indexes the coefficient data at
`CODE[0x5ED0]`. The source initializer defines 12 conversion bytes at
`0x5ED0..0x5EDB`, four zero bytes at `0x5EDC..0x5EDF`, then begins the
cylinder-mask array at `0x5EE0`. The pinned reference BIN hash
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B` has the
same bytes over `0x5ED0..0x5EE5`: `80 8B 95 A0 AB B5 C0 CB D5 E0 EB F5 00 00
00 00 01 02 04 08 10 20`. In `j7es.asm:10834..10931`, the input to `DIV AB`
by 6 is the high byte of `R0*0x7B`, so it is at most `0x7A`; the source helper
clamps it to a lower bound selected as `0x06` or `0x0E` by `Options.5` and an
upper bound of `0xAE`. The upper clamp cannot activate for this byte product.
Division leaves a remainder `0..5`, which is doubled into `F801`, giving the
arithmetic set `{0,2,4,6,8,10}`. Natural occurrence of every member is not
established. The later `DIV AB` by 12 yields `r=0..11`. At `0x3EE5`, `CLR C`
followed by `SUBB A,B` computes `r-F801`; the borrow branch at `0x3EE7` adds
`0x0C` at `0x3EE9`. The first index is therefore `(r-F801) mod 12`, always
`0..11`; the second lookup uses raw `r`, also `0..11`. Both `MOVC` instructions
access only `CODE[0x5ED0..0x5EDB]`. Although the pinned image places four zero
bytes at `0x5EDC..0x5EDF` and the cylinder-mask table at `0x5EE0`, this path
does not read those neighboring bytes. The modulo-12 bound follows from the
instruction sequence and divisor; natural `r/F801` distribution remains
unmeasured in `SPEC-reset-029`. Four debugger-seeded Keil C509-L probes
measured modulo-12 cases `(r,F801,index)=(11,10,1),(0,2,10),(9,10,11),
(10,10,0)` and matched the coefficient bytes `0x8B,0xEB,0xF5,0x80` in all
four expected snapshots. They qualify this local MOVC slice, not natural
producer reachability or the runtime distribution of its inputs.

### RAM-response list routing and byte-copy boundary — 2026-10-31

The `FMT_RPL_RDBLI` dispatcher selects its selector byte from XDATA `0xF704`
or `0xF705` according to `RAM_2F.7`; with `RAM_2F.5` clear it takes a separate
ROM response path. In the RAM path, selector values `1`, `2`, and `3` call
formatters that use IDATA lists at `0xBB7B`, `0xBBAA`, and `0xBBCE`. The
additional-parameter formatter routes `0x0F` to `0xBB1E`, `0x0E` to `0xBB63`,
and `0x0D` to both `0xBB1E` and `0xBAD0`, in that order. This connects all
seven literal `SET_RPL_RAM_PTR` call sites to selector branches; the six unique
lists and their source/BIN bytes are recorded in
[`ram-pointer-table-audit.md`](../_generated/ram-pointer-table-audit.md).

`SET_RPL_RAM_PTR` walks the NUL-terminated list, reads each listed byte using
`MOV A,@R0`, writes the sampled byte to the response XDATA buffer, and advances
the output count. The helper does not mask EAL around the complete list. Thus
single-byte reads are ordered and individually sampled, while a multi-byte
response is not a coherent snapshot if an eligible interrupt changes a listed
state between reads. These are source-level routing and interleaving bounds;
they do not establish natural selector reachability, external request
admission, wire transmission, or semantic ownership of every returned byte.
Source ranges: `j7es.asm:15327–15351`, `16561–16633`, `17334–17468`,
`18954–19014`.

### Ordinary UART RX command-byte routing into RAM serializers — 2026-10-31

This entry records only the byte-index bridge not covered by the broader
receive/reply state tables above. After `INIT_RSV_BUF` sets the ordinary
receive pointer to `XDATA[0xF700]`, the RI path stores bytes and derives
`RAM_2F.7` from the header class. `PROC_MSG` copies `XDATA[0xF702]` into
`IDATA[0xA9]`, then copies `XDATA[0xF703]` into `IDATA[0xAA]` when `.7=0`, or
`XDATA[0xF704]` when `.7=1`. `FMT_RPL` dispatches on `IDATA[0xAA]`: value
`0x21` calls `FMT_RPL_RDBLI`. That formatter then selects its list index from
`XDATA[0xF704]` when `.7=0`, or `XDATA[0xF705]` when `.7=1`. The three-byte
ASEM label entries at `code_D56F`, `code_D576`, and `code_D580` match the
reference BIN; the called dispatcher entry at `0xCC84` is also observed by the
reset-started diagnostic trace. Thus the first saved field at `0xF702` is not
the byte compared against `0x21`. This links the receive-buffer layout to the
RAM-table crosswalk without assigning public wire-level field names or proving
natural admission of this specific frame. The broader RX/TX gates and re-arm
thresholds remain documented in the earlier tables and `SPEC-reset-010`.

Source ranges: `j7es.asm:15165–15173`, `15789–15887`, `15938–16031`,
`16126–16136`, `16561–16648`.

### `RAM_7E`: shared ordinary-RX count and HSP handshake phase — 2026-10-31

The owner crosswalk resolves the ordinary direct sites and the active HSP macro
as references to the same byte, not separate storage. In ordinary UART0 RX,
`INIT_RSV_BUF` writes zero at `j7es.asm:15168`; the ISR reads it before accepting
the next byte (`:15809`), increments it after storing `S0BUF` (`:15818–15821`),
and uses it in the expected-length checks (`:15823`, `:15843`, `:15875`). The
foreground `CHK_MSG` length check reads it at `:15961–15964`. A pre-existing
count of `0x80` takes the ISR completion branch before another `S0BUF` read.

At the UART0 entry, `RAM_26.7=1` selects `HSP_RI0_TI0` instead. In that macro,
`RAM_2F.0` gates the handshake; `RAM_7E=0` waits for `S0BUF=0xEE` and advances
the phase to one, while a nonzero phase is cleared before consuming the next
byte. That next byte `0x88` clears the HSP mode bit; other values are written to
`XDATA[0xF88F]` and set `RAM_7A.3`. The macro's source operands are in
`j7es_hsp_m.asm:115,120,130,148`, expanded at the callsite
`j7es.asm:15784`. The generated crosswalk marks these as active macro-expansion
candidates and assigns their definition to the UART0 ISR; candidate PCs are
not promoted to a unique instruction address.

`INIT_RSV_BUF` also has source-ordered gates around its callers: startup invokes
it before setting `REN0`/`ES0` (`j7es.asm:15149–15156`); the ordinary RX-complete
path clears `REN0` before setting frame-ready `.3` (`:15881–15887`), and the
foreground loop processes `.3` before its cleanup/reply paths; the Timer-1
re-arm path calls `code_E3DC` then sets `REN0` after return (`:1418–1419`,
`:18645–18650`). With the pinned priority profile, UART0 is below Timer 1, so
UART0 does not preempt that active Timer-1 re-arm. These boundaries establish
the local source state sequence, not natural HSP transition cadence, complete
wire traffic, or every possible cross-context DPTR-bank interaction.

In the corrected CFG-root report the initializer's direct byte write is
reachable from reset/mainline and Timer-1 vector `0x001B`; ordinary/HSP byte
consumers are in the UART0 vector `0x0023`, while the `CHK_MSG` read is reset-
root. The root association is static reachability only. The same `RAM_7E`
value cannot be interpreted as an ordinary frame length when the HSP gate is
active. Package 2 and `SPEC-reset-007` remain partial/draft; no scenario status
is promoted.

### `RAM_7D`: mainline-to-EX6 event-index handoff — 2026-10-31

The reset-root writer at `j7es.asm:10844` stores an unsigned quotient produced
by `code_AD03` followed by `DIV AB` with divisor 6; the raw quotient is first
written to `XDATA[0xF800]`, while the published `RAM_7D` is capped at 7. EX6
reads the byte at `:891` only after its `R7=8` event and computes
`RAM_42=0x18-RAM_7D`; later EX6 event comparisons consume `RAM_42`. Thus the
bounded value selects a subsequent event index in the inclusive range 17–24;
this does not supply a physical angle or time scale.

The generated owner report maps the byte writer to reset/mainline and its reader
to vector `0x006B` (EX6). Unlike the adjacent `RAM_4C/RAM_72` pair, this scalar
store has no local EAL-off publication window. Since `MOV RAM_7D,A` is one
instruction, a boundary read can observe an old or new complete byte, not a
torn byte; natural ordering of the mainline update against event `R7=8` remains
unresolved. Keep byte `IDATA[0x7D]` distinct from bit-address `0x7D`, which the
bit crosswalk assigns to `RAM_2F.5` (`IDATA[0x2F].5`). Source ranges:
`j7es.asm:891–892`, `10820–10844`; owner roots in
[`source-ram-owner-audit.md`](../_generated/source-ram-owner-audit.md) and the
numeric bit alias in [`source-bit-xref.md`](../_generated/source-bit-xref.md).

### `RAM_7C`: P4 timer-mask producers, consumers, and publication boundary — 2026-10-31

The owner audit joins all 38 direct references to one `IDATA[0x7C]` byte. The
Timer-1 consumer uses bits 0–3 for the lower P4 compare group and bits 4–5 for
the upper group; `SPEC-reset-011/012` specify those local service transitions.
The foreground `FMT_RPL_IOCBLI` path at `j7es.asm:16655–16725` is a producer:
under its active-session branch it loads an operation/selector pair from
`XDATA[0xF704..0xF706]` according to `RAM_2F.7`, then dispatches selectors 1–4
to `code_DFAC`, 5 to `code_E0D4`, and 6 to `code_E12C`. The first helper can
clear the low nibble, query a selected P4 latch, or set one low mask bit; the
two upper helpers similarly query/clear/set bit 4 or bit 5. Their mode-6 paths
also update `CMEN`, P4 latch state, and associated timer XDATA; exact branch
order remains in the source-linked helper code rather than being assigned
public command names here.

Mask publication and its associated timer/latch stores are separate
instructions. These helpers contain no local `EAL=0` region around the whole
sequence. If they run with Timer 1 enabled, the ISR may therefore run after a
mask bit changes but before the foreground helper finishes updating associated
timer/port state. The audit establishes a source-permitted boundary, not that
this interleave occurs naturally or causes an external pulse. Other whole-byte
clear paths include Timer-1 protocol timeout (`code_66A`), output quiescence
(`code_B334`), selected reply/reset helpers (`code_D6AE`, `code_D728`), and
state initialization (`code_DA23`). `code_DA23` clears its associated state on
its own callers; none of these paths alone establishes a universal hardware
reset or board-safe state. Source/BIN addresses and ownership are in
[`source-ram-owner-audit.md`](../_generated/source-ram-owner-audit.md);
source ranges are `j7es.asm:1402–1419, 13934–13941, 16270–16282,
16365–16389, 16445–16454, 16655–16725, 16930–17029, 17706–18023`.

### EX6 counter handoff: `IDATA[0x68..0x69]` and `XDATA[0xFA9B].0`

Source/BIN owner matching maps reset/reinitialization writes of `0x68/0x69`
to `0x2115/0x2118` and `0x2F49/0x2F4C`. Each pair is sequential: `0x68=0xFF`
precedes `0x69=0xFF`; the source/BIN match does not prove `EAL=0` across both
stores on every reinitialization entry. With EX6 at priority level 3 and EX0 at
level 0 (`SPEC-reset-006`), EX0 cannot preempt EX6, but an enabled EX6 may
interrupt a foreground reinitialization between the two stores. Whether the
`0x2F49/0x2F4C` path is reachable with `EAL=1`, and the resulting mixed-state
effect, remain unverified. The EX0 producer writes `0x69` at
`0x136C` (the unsigned `XDATA[0xF9B7]-RPM` result) or `0x13A1` (zero on
borrow). EX6 updates `0x68` at `0x0397`, reads the threshold at `0x039C`, may
set `XDATA[0xFA9B].0` through the byte read/OR/write sequence at
`0x03A3..0x03A9`, and applies the `h>=3` rearm at `0x03AA..0x03B1`. Later
EX6 compare paths read `0x68` to select P4-latch operations. These are distinct
one-byte/direct and XDATA roles; the shared request bit is not owned solely by
this counter block. The EX0 threshold update cannot race inside EX6 by priority;
the foreground reinitialization pair still has an unresolved preemption window.

Four debugger-seeded reference-BIN vectors confirm the local state transition:
`c1=(c+1) mod 256`; the request bit is ORed when `c1>h`; afterward `c=1` for
`h>=3`, otherwise `c` remains the incremented value or 0 on threshold crossing.
The reset sentinel `c=h=0xFF` wraps the counter to 0 without requesting the bit,
then rearms it to 1. This closes a bounded arithmetic contract, not natural EX6
cadence, the threshold's physical units, preemption between foreground reset
stores, interleaving with other writers of `XDATA[0xFA9B]`, or any
actuator/output interpretation. See
[`SPEC-reset-044`](SPEC.md#spec-reset-044--счётчик-порога-ex6-и-публикация-общего-запроса)
and the generated vectors.

The byte-level owner set is broader than the EX6 counter: the reference-BIN
crosswalk has an additional set at `0x1397..0x139D`, whole-byte zeroing at
`0x1D26..0x1D29`, and the mainline wideband-history consumer reached by
`0x3B70 → 0x4882`. That consumer loads `XDATA[0xFA9B]` at `0x48B9`, tests bit 0,
clears it in the accumulator, then stores the stale-derived byte at `0x48BE`.
The EX6 setter can therefore be overwritten if accepted after the consumer's
load but before its store; source structure alone does not prove that timing.

One debugger-seeded Keil C509-L probe starts at `0x48BC` with `IRCON.5` pending
and records the clear-store checkpoint `0x48BF` before the EX6 entry checkpoint
`0x0105`; it did not place EX6 between the consumer load and store. This is one
simulator scheduling result, not a proof that the interleave is impossible on
the ECU. See
[`fa9b-wbl-clear-ircon-seeded.generated.json`](../_generated/fa9b-wbl-clear-ircon-seeded.generated.json)
and its stimulus in `probes/fa9b-wbl-clear-ex6-interleave-scenario.json`.

### Публикация пары маркеров окна детонации `IDATA[0x4C]/[0x72]`

Reset/mainline читает таблицы фаз `CODE[0x65D3]` и `CODE[0x65F3]` по
`RPM_RT_32`, сохраняет сырые байты в `XDATA[0xF946]` и `[0xF947]`, каждый
результат ограничивает сверху `0x1D` и преобразует вычитанием `0x0B` с
циклическим диапазоном 30 значений. В reference BIN обе записи IDATA побайтно
сопоставлены: `RAM_72` (`0x2214`, `8A 72`) затем `RAM_4C` (`0x2216`,
`88 4C`). Они обрамлены `CLR EAL` (`0x2212`) и `SETB EAL` (`0x2218`). EX6
читает `RAM_4C` при сравнении текущего event index `R7` (`0x042F`, `0x0449`)
и `RAM_72` при `0x043C`/`0x044E`: первая граница запускает Timer 0 либо
выставляет `P1.5`, вторая останавливает Timer 0 и публикует `KNOCK_LO/HI`
либо сбрасывает `P1.5`.

Поскольку `EAL=0` на обеих записях, EX6 не может прочитать смесь старого и
нового значений этой пары из данного участка публикации; запрос, ожидающий
разрешения, может обработаться после `SETB EAL`. Это закрывает только
межбайтовую когерентность данного source/BIN пути. Естественное взаимное
расположение lookup, смены оборотов и event index, а также корректность
физического knock-окна здесь не выводятся. Если оба вычисленных marker-а
равны, EX6 выполняет обе проверки в одном проходе и в порядке
`RAM_4C` → `RAM_72`; код не содержит distinct-index guard. Контракт
потребителя находится в [`SPEC-reset-041`](SPEC.md#spec-reset-041--knock-acquisition-тахометр-и-первая-compare-группа).

### `IDATA[0x6A]`: индекс записи обучения — 2026-10-31

В pinned source/reference BIN direct-owner census содержит пять инструкций для
`RAM_6A`: stores из `RPM_THR_3D_RT` (`j7es.asm:6551`, `0x257D`) и из
`XDATA[0xF88D]` под `CODE[0x5F01].5` (`:6556`, `0x2587`), сравнение с
текущим индексом (`:11816`, `0x43A5`), а также чтения в NB-ветви
(`j7es_lambda_nb.asm:361,389`, `0xA7A5,0xA7C6`). Все пять references
принадлежат reset-root; generated owner-аудит не находит для этого байта
прямого ISR-root handoff. Stores — однобайтовые, значит отдельное чтение не
получает torn byte.

NB-ветвь загружает байт в `DPL` при `DPH=0xFD` и обращается к
`XDATA[0xFD00 + RAM_6A]`. При ненулевой коррекции из `XDATA[0xF85F]`
выбранная ячейка меняется на один шаг с насыщением на границах `0x00/0xFF`;
затем результат публикуется в `XDATA[0xF88C]`, индекс — в `0xF88E`,
`0xF889` очищается. Соседний проход при совпадении `R0==RAM_6A` и закрытом
`CODE[0x5F01].3` накапливает `R2-B` в `RAM_6E` по модулю 256. Эти утверждения
описывают только локальную арифметику и source-visible routing: owner-report
сохраняет два CFG-контекста (`0x4882`/`0xA5B6`) для lambda helper blocks,
а естественная активация, физические единицы и корреляция координат остаются
не подтверждены. Адресная семантика сведена в [`SPEC-reset-007`](SPEC.md#spec-reset-007--idata-xram-и-stack-budget); не трактовать `RAM_6A`
как ISR-публикацию или утверждение, что `@R0/@R1`-аудит покрывает XDATA через
DPTR.

### Upper indirect-IDATA address inventory — 2026-10-31

The 122 `@R0/@R1` source sites now have resolved target addresses/ranges and a
source/listing/reference-BIN owner result. The runtime subset covers
`IDATA[0x80..0x93]`, `[0xA0..0xB5]`, and `[0xC0..0xC2]`. The bounded empty
gaps `[0x94..0x9F]` and `[0xB6..0xBF]` receive the startup zero-fill but have no
fixed runtime `@Ri` target in this source census. The generic response
serializer is a separate code-table indirection: the generated pointer-table
audit resolves all 7 helper call-sites to 6 literal lists, confirms every
source/BIN list byte, and finds no listed IDATA address in the active stack
window `0xC4..0xFF` (`SP` starts at `0xC3`; the maximum listed address is
`0xAF`). This bounds the pinned response lists, not any out-of-profile or
unresolved dynamic pointer source; the helper still reads each selected byte
separately and does not publish an atomic snapshot.

The separate indirect-owner audit assigns 120 of the 122 operand sites to a
unique CFG function, retains one site with overlapping CFG owners, and records
one byte-verified site without a CFG owner. Its static root intersection
reports 23 possible cross-root handoff addresses; the complete site/root pairs
are in [`source-indirect-owner-audit.md`](../_generated/source-indirect-owner-audit.md).
These are address-level candidates only: reset/ISR root overlap does not prove
that a particular write precedes a read, that the contexts overlap in time, or
that a stored value remains live until consumption.

| Range | Pinned source access | Roots and disposition |
|---|---|---|
| `0x80..0x8F` | Four four-byte records; mainline publishes them inside a short `EAL=0` window, EX6 reads records, and reset also copies the first eight bytes into named state | Reset and EX6; record/copy contract is in `SPEC-reset-007`. Cross-pass generation and natural fill timing remain open. |
| `0x90` | One EX6-root write and its EX6-root reads | Single-root transient state; its broader semantic consumer is not inferred from the address alone. |
| `0x91..0x92` | Protocol status and response-state bytes | Reset, Timer 1, and EX6 root intersections; command/HSP local transitions are in `SPEC-reset-007` and the diagnostics module. `DIAG-FLOW-02` naturally reaches one ordinary `0x11` internal route and observes `0x91=0x20`. Reset-started `DIAG-HSP-01/02/03` additionally reaches the accepted `0x72` selector, constructs and drains one eight-byte candidate reply, then observes `0x91=0` and receive enable restored in the Keil VTREG model. In `DIAG-HSP-03`, `0x92=0xFA` is observed at TX-complete and at a later no-input checkpoint; `0xA8=S0RELL=0xD0` at the reply/TX checkpoints. This is one route's terminal snapshot, not a complete transition/re-arm proof. External protocol identity, physical TX completion, exact ISR/re-arm sequence, natural inter-context ordering, and the wider `0x92` lifecycle remain open. |
| `0x93` | Reset-root counter/list-length state | Covered by the bounded diagnostics-list contract; does not establish natural detector cadence. |
| `0x94..0x9F` | No fixed runtime `@Ri` target; startup clear only | Excluded from the fixed source operand set; generic response-list selection remains a separate dynamic read. |
| `0xA0..0xA7` | EX0 writes two-byte values into one of four indexed slots | No fixed algorithmic `@Ri` reader is present in the pinned runtime target set; the immediate path separately publishes the working pair to `RAM_8/RAM_9` and `XDATA[0xFF41..0xFF42]`. Do not assign a later consumer without a matching selector path. |
| `0xA8` | UART divider shadow, read by Timer 1 and written by reset/mainline | Cross-root source order is bounded in `OQ-RESET-008`; wire timing remains unmeasured. |
| `0xA9..0xAA` | Diagnostic dispatch and reply-list selectors | Reset-root parser/formatter state; direct SFR addresses remain separate. The source/BIN command route is described in the diagnostics contract. |
| `0xAB` | Retained-marker/sentinel state | Startup and sensor terminal paths; physical reset retention remains a board-level question. |
| `0xAC..0xAF` | Four per-index knock-correction bytes, cleared, read, incremented/decremented, and capped by the correction routines | Reset-root state. The four indices are not identified as physical cylinders by this address evidence; algorithm details belong to `SPEC-protect-001`. |
| `0xB0..0xB4` | HSP event/sample/delta packet state | EX6 macro expansion; packet cadence and physical time scale remain open. |
| `0xB5` | `FLAGS_INIT` copies `CODE[0x5F30]` into this byte during reset and repeats the same one-byte store after each foreground scheduler admission; EX6 HSP reads it | Reset initialization precedes the only EX6 enable. Later EX6 admission may occur before or after the store, but both values are the same code byte. This closes source-level byte coherence for this cell; physical interval/scale remains open. |
| `0xB6..0xBF` | No fixed runtime `@Ri` target; startup clear only | Excluded from the fixed source operand set; generic response-list selection remains separate. |
| `0xC0..0xC2` | Three independent sampled-input counters | Timer-1 writer and reset-root exchange; full byte semantics are in `SPEC-reset-005/007`. These bytes are below `SP=0xC3`. |

Для `IDATA[0x92]` отдельно проверен возможный непрямой читатель
`SET_RPL_RAM_PTR`. Все семь вызовов используют шесть списков CODE (`0xBAD0`,
`0xBB1E` дважды, `0xBB63`, `0xBB7B`, `0xBBAA`, `0xBBCE`); байты каждого списка
совпадают с reference BIN. Ни один target не равен `0x92`, хотя адрес входит в
общий диапазон непрямой IDATA. Это исключает serializer alias для этих вызовов,
но не меняет открытый вопрос о естественном Timer-1 re-arm и взаимодействии с
HSP writers. Косвенный `IDATA[0x92]` также не является прямым `DPSEL@0x92`.

In the pinned source image, the only startup indirect range extending above the
stack base is the zero-fill `0x2E..0xFF`, performed with interrupts disabled
before runtime stack use. The stack window begins above initialized `SP=0xC3`;
`0xC0..0xC2` are ordinary counter data, not stack pushes. This closes static
target classification for this snapshot, not concurrent lifetime, natural
reachability, or a measured stack high-water.

### `IDATA[0xB5]` calibration-threshold lifetime

The reset/foreground helper `FLAGS_INIT` reads one byte from `CODE[0x5F30]`,
sets `R0=0xB5`, and stores `A` through `@R0` (`j7es_funcs.asm:51–55`). The
source/listing/reference-BIN owner crosswalk maps the store to `PC=0xE7CC`,
`MOD00_FNE7C5`, with byte verification. Its reset-root call at
`j7es.asm:4851` precedes the only `SETB EX6` (`:5771`); the ordinary scheduler
path calls the same helper after latch admission (`:5796`). The active EX6 HSP
macro reads `B` from `@R0` at `j7es_hsp_m.asm:42`, mapped to `PC=0x02EB`,
`MOD00_FN0105`, vector root `0x006B`.

Thus the first EX6 consumer is ordered after initialization. Later foreground
calls rewrite the same CODE byte, not a computed or changing runtime value.
The single-byte store cannot expose a torn threshold; if EX6 preempts around
that instruction, the value before and after it is identical. This closes the
cross-root lifetime/coherence question for `IDATA[0xB5]` in the pinned profile.
It does not establish the unit or physical meaning of `CODE[0x5F30]`, HSP
cadence, or an external signal interval.

### Cross-root publication of `MOD00_VAR20` and `MOD00_VAR21`

In `j7es_funcs.asm:58–61`, the reset/foreground initializer reads
`CODE[0x6051]` and publishes it to `MOD00_VAR20` with one direct-byte store;
the source/ASEM/reference-BIN owner audit matches that store at candidate PC
`0xE7D2`. In `:69–99`, it loads `CODE[0x6052]`, replaces bit 0 with
`CODE[0x5F02].0`, derives bit 5 from `MOD00_VAR20.5`, `MOD00_VAR22.4`, and
`CODE[0x5F00].1` only when `MOD00_VAR20.5=1`, changes `P9.6`, then publishes
the full byte to `MOD00_VAR21` in one store matched at candidate PC `0xE80B`.
The pinned reference BIN has `CODE[0x6051]=0x19`, `CODE[0x6052]=0x52`, and
`CODE[0x5F02]=0x00`. Thus `MOD00_VAR20.5=0` takes the alternate branch: it
does not read/use `MOD00_VAR22.4` or `CODE[0x5F00].1`, forces bit 5 to one,
clears `P9.6`, and publishes `MOD00_VAR21=0x52` on every invocation.

The reset call at `j7es.asm:4851` precedes the first global `SETB EAL` at
`:5772`. The recurring call at `:5796` follows scheduler-latch admission and
runs with interrupts enabled; the helper has no local `CLR EAL`. Thus an
eligible ISR can observe the old complete `MOD00_VAR21` before its final store
or the new complete byte afterward. `MOD00_VAR20` is reloaded from the same
CODE byte on each call, so its value does not change across this handoff.
In the pinned BIN, both old and new recurring values are `0x52`; therefore the
store is coherent but does not switch the value observed by a preempting ISR.
`P9.6` is cleared before the store on every call, so the source ordering alone
does not create a runtime output/software-value mismatch in this image. The
alternate `MOD00_VAR20.5=1` branch can be data-dependent in another image but
is not qualified here. No vector measures an ISR admitted at the exact helper
window; board routing and the physical meaning of `P9.6` remain unresolved.
Startup zero-fill is a separate pre-initializer write, not a recurring runtime
writer.

### Lower-IDATA direct/indirect overlay and instruction transfers — 2026-11-01

The generated [`source-idata-overlay-audit`](../_generated/source-idata-overlay-audit.md)
joins the direct lower-IDATA byte inventory with fixed `@R0/@R1` target ranges.
Of 120 direct byte addresses, only `IDATA[0x73]` also has fixed indirect
runtime accesses in this pinned profile: two indirect reads under the reset
root, while the direct inventory has one read and one write under vector root
`0x0023`. The address match alone is only a cross-root candidate. Source/CFG
control flow resolves this instance: the ordinary UART0 ISR publishes the
expected receive length, stops and masks RX before setting frame-ready
`RAM_2F.3`, and the gated foreground parser then reads that same byte through
`@R0`. The Timer-1 timeout path also disables/masks RX before setting the same
ready flag, so timeout validation consumes a stable expected-length value too.
The exact source/BIN sites and scope are recorded in `SPEC-reset-007`. The
startup clear is listed separately and is not counted as a runtime alias.

The same report identifies 17 explicit same-instruction transfers between a
named direct byte operand and an `@Ri` operand. These are data-movement edges,
not proof that the indirect destination/source is the later consumer of the
same semantic value. Direct addresses `0x80..0xFF` remain excluded because
direct addressing there selects SFR; caller-selected response-list reads also
remain separate from fixed runtime target ranges. The report inherits source,
listing, CFG-owner, and reference-BIN evidence from the two input audits, but
does not establish value lifetime, natural scheduling, or race behavior.

### Unified IDATA storage-identity index — 2026-11-01

The generated [`source-storage-identity-audit`](../_generated/source-storage-identity-audit.md)
reconciles direct byte and bit references (including macro-expanded owner
records), fixed indirect-IDATA ranges, the two startup-clear sites, and exact
targets in the BIN-verified RAM response lists. The input gates require the
same 22-file ASM closure and reference-BIN hash; all six list bodies must
match source and BIN, and all seven caller sites must resolve.

Pinned-snapshot inventory: 742 direct-bit references cover 16 lower-IDATA
bytes; eight of those bytes also have whole-byte direct references. The
indirect audit contributes 119 fixed runtime sites; startup clear remains a
separate initialization class. Six response lists at seven call sites provide
72 target memberships across 38 unique IDATA addresses. The union has 41
addresses with more than one non-initialization class: 8 byte+bit, 1
direct-byte+fixed-indirect, 30 direct-byte+response-list, 9 bit+response-list,
and 5 fixed-indirect+response-list intersections (categories overlap).
`IDATA[0x73]` is the sole direct-byte/fixed-indirect runtime intersection and
its expected-length producer/consumer order is source-closed above. The other
overlaps are address membership only; in particular, response-list inclusion
does not prove the command selects or serializes that field. Direct addresses
`0x80..0xFF` remain SFR and never alias upper IDATA in this index.

This completes the static storage-identity join for these input classes, not
the shared-value lifetime/precedence graph. CFG root intersections do not
prove simultaneous execution; bit membership does not turn a bit update into a
whole-byte update; and dynamic register-mode/computed-pointer behavior is not
inferred. Full per-address provenance is in
`docs/spec/_generated/source-storage-identity-audit.json`.

The static identity join for `IDATA[0x20..0x21]` finds one direct whole-byte
store instruction and 21 bit-read references per byte, with no direct bit-store
instruction. These are source-site counts, not dynamic invocation counts.
`FLAGS_INIT` is called at reset (`j7es.asm:4851`) and after each admitted
foreground scheduler release (`:5796`), so both store instructions execute
repeatedly. `Hardware` is reloaded each time from the same `CODE[0x6051]` byte;
the pinned BIN's `CODE[0x6051]=0x19` fixes `Hardware.5=0`, and
`CODE[0x6052]=0x52`/`CODE[0x5F02].0=0` make every published `Options` byte
`0x52`. This branch bypasses the `RAM_22.4` and `CODE[0x5F00].1` predicate.
The repeated whole-byte store is coherent and equal-valued; although `P9.6` is
cleared before it, no runtime old/new mismatch exists for this pinned profile.
The data-dependent `Hardware.5=1` path is a source-defined alternate, not
qualified behavior of this BIN. Reset's initial zero-fill is a pre-first-call
state, not proof of a general read-only-after-initialization contract.

In contrast, `IDATA[0x22..0x25]` are mutable whole-byte/bit overlays. The reset
path first clears EAL and then clears the four bytes at reference-BIN PCs
`0x193E`, `0x1940`, `0x1942`, and `0x1944`. A separate helper `code_DA23`,
called from two selector branches in `code_D76F`, clears the same bytes at
`0xD054`, `0xD056`, `0xD058`, and `0xD05C`; neither caller path nor helper
locally changes EAL. The foreground route reaches `code_D76F` only after
frame-ready/no-pending-TX handling, `CHK_MSG` success, and `PROC_MSG` dispatch
to `FMT_RPL` request byte `0x14`; `code_D76F` additionally requires
`RAM_2F.5=1`. It reads the selector from `XDATA[0xF704]` or `[0xF705]`
according to `RAM_2F.7`; only `0x00` or `0xFF` selects the clear. Thus its four stores have source-visible inter-instruction
boundaries, but whether an enabled interrupt observes them depends on the
inherited EAL state. In the alternate source branch `Hardware.5=1`, EX6 can
update `RAM_22.4` before or after the `RAM_22` zero-store at `0xD054`: an earlier
update is erased by that store, while a later update can persist because this
sequence does not write `RAM_22` again. In pinned reference BIN the EX6 writer
gate is false (`Hardware.5=0`), so this conditional ordering is not active.
This is a source-order consequence, not a measured natural overlap. The owner
index also finds byte read/modify/write sites
and multiple bit writers across mainline and event/control roots. It does not
establish natural selector reachability, temporal coincidence, or the exact
consumer value after an interleaved event; those are not inferred from shared
addresses alone.

<a id="idata-22-25-writer-mask-crosswalk"></a>

## IDATA 22-25 writer/mask crosswalk

The source RAM owner audit and unified storage-identity audit were joined for
`IDATA[0x22..0x25]`. All named direct references map to a CFG owner; the unified
identity rows have no fixed indirect runtime targets for these four bytes.
The full writer-function sets are:

| Byte | Direct-bit/direct-byte writer functions in the audit |
|---|---|
| `0x22` | `MOD00_FN0105`, `MOD00_FN061D`, `MOD00_FNAAC9`, `MOD00_FNB2CB`, `MOD00_FND04E`, `MOD00_FNDF24` |
| `0x23` | `MOD00_FN08F1`, `MOD00_FNB6F4`, `MOD00_FND04E`, `MOD00_FNDF24`, `MOD00_FNE57B` |
| `0x24` | `MOD00_FN08F1`, `MOD00_FNB6F4`, `MOD00_FND04E`, `MOD00_FNDF24`, `MOD00_FNE57B` |
| `0x25` | `MOD00_FN0105`, `MOD00_FNA5B6`, `MOD00_FNAAC9`, `MOD00_FNB765`, `MOD00_FND04E`, `MOD00_FNDF24` |

`MOD00_FND04E` is the whole-byte cleanup helper `code_DA23`. The reset-root
whole-byte clears are `0x193E/0x1940/0x1942/0x1944` after `CLR EAL`. The second
whole-byte clear is four separate instructions at `0xD054/0xD056/0xD058/0xD05C`
(`F5 22`, `F5 23`, `F5 24`, `F5 25` in the pinned reference BIN); there is no
local EAL mask in the helper.

The foreground `code_54D1` mask block has three direct byte RMWs. Reference BIN
bytes at `CODE[0x60DB..0x60DD]` are `6D 6D C1`, and the instructions are:

| PC | Operation | Pinned mask / effect |
|---|---|---|
| `0x41A6` | `ANL RAM_23,A` (`52 23`) | `0x6D`: clear bits 7, 4, 1 |
| `0x41AD` | `ANL RAM_24,A` (`52 24`) | `0x6D`: clear bits 7, 4, 1 |
| `0x41B4` | `ANL RAM_25,A` (`52 25`) | `0xC1`: clear bits 5..1 |
| `0x41C9` | Conditional `ANL RAM_22,A` (`52 22`) with `A=0xFE` | Reached only when `RAM_29.2=1`; clear bit 0 |

The preceding `CODE[0x60DA]=0xE1` masks the snapshot `RAM_5B` copied from
`RAM_22`; it is not an `IDATA[0x22]` store. This distinction matters for
precedence analysis.

The interrupt-rooted writes are a smaller, exact subset of the complete owner
sets above. Their opcodes were independently checked at the listed PCs in the
SHA-pinned reference BIN (`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`):

| Root / CFG writer | Cell and bit | PCs and bytes |
|---|---|---|
| Timer 1 vector `0x001B`, `MOD00_FN061D` | `RAM_22.1` | `0x08EE: D2 11` (`SETB`) |
| EX6 vector `0x006B`, `MOD00_FN0105` | `RAM_22.4` | `0x02A4: D2 14` (`SETB`); `0x02AB: C2 14` (`CLR`) |
| EX6 vector `0x006B`, `MOD00_FN0105` | `RAM_25.2` | `0x01C4: C2 2A` (`CLR`); `0x0231: D2 2A` (`SETB`) |
| EX0 vector `0x0003`, `MOD00_FN08F1` | `RAM_23.6` | `0x0B6E/0x0B7B: 92 1E` (`MOV bit,C`); `0x0B8F: C2 1E` (`CLR`) |
| EX0 vector `0x0003`, `MOD00_FN08F1` | `RAM_24.6` | `0x0B7D: C2 26` (`CLR`); `0x0C3E: 92 26` (`MOV bit,C`); `0x0C42: C2 26` (`CLR`) |
| EX0 vector `0x0003`, `MOD00_FNB6F4` | `RAM_23.7` / `RAM_24.7` | `0xB762: 92 1F`; `0xB72F: 92 27` (`MOV bit,C`) |

The mainline wideband lambda writer `MOD00_FNE57B` shares bit 6 with EX0:
`RAM_23.6` is written at `0xE592/0xE5A9/0xE5B4` (`D2 1E`, `C2 1E`,
`C2 1E`); `RAM_24.6` is written at `0xE594/0xE5AB/0xE5B6` (`C2 26`,
`D2 26`, `C2 26`). The masks `0x6D` retain these bit-6 values. As with other
single bit writes, if EX0 is admitted between mainline bit instructions, their
source order—not a multi-byte atomicity assumption—determines the last writer.

Consequences bounded by source order: the `0x6D` masks clear EX0 bits
`RAM_23.7/RAM_24.7` if the event precedes the corresponding mask, while
preserving bit 6; the `0xC1` mask clears `RAM_25.2` if its EX6 write precedes
the mask. The conditional `0xFE` mask affects only `RAM_22.0`; it does not clear
the Timer-1 `RAM_22.1` or EX6 `RAM_22.4`. A later bit writer can restore any
field not subsequently changed. In pinned BIN, `Hardware.5=0`, so the EX6
`RAM_22.4` writer gate requiring `Hardware.5=1` is inactive. `code_DA23`'s full
byte stores dominate any earlier event bits for that byte; a later admitted
event may write the already-cleared byte again.

This closes the static source/BIN writer inventory and instruction-level
precedence for these four cells. It does not prove the natural arrival of the
internal selector route, inherited `EAL` at a naturally reached cleanup, actual
interrupt admission in those windows, or a particular final runtime value.
