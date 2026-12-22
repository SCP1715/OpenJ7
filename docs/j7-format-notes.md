# `.j7` metadata format investigation

The Phase 1 specification for the future editor reader/writer is now tracked
in [`j7-generator-spec.md`](j7-generator-spec.md). This file remains the
evidence ledger for CTPro map-to-BIN binding and observed user checks; the
generator specification must not turn unresolved binding hypotheses into
format facts.

This note records observed facts for the J7ESA v0.4.9 calibration description
and its editor-only compatibility formats. The format is not yet fully parsed.
A2L is OpenJ7's native calibration description; `.j7` import and explicit
generation/export are separate editor actions and never enter the firmware
build.

## Observations

- The reference file begins with `CTM` followed by byte `0x03`.
- Russian labels are stored as Windows-1251 in at least some records.
- The file contains more than one string representation. For example, the
  label `Поправка ЦН по давлению` is preceded by `03 00 00 00 17`, consistent
  with a tagged string and a big-endian length of 23 bytes. Other early strings
  use a one-byte length. This is not enough to infer the complete object model.
- A `.j7` file contains more than labels: map addresses, dimensions, axis
  descriptors, display ranges, and tree relationships must remain coherent.
- The official product information describes calibration editing and importing,
  but no public `.j7` serialization specification was located.
- The separate `ПО\ctp321-full` corpus contains 24 `.j7` examples; the
  requested `ПО\stp_en\CTP-3.21 FULL` corpus contains 9. All inspected files
  begin with `CTM 03`; several families have different bytes after the common
  six-byte prefix, so those bytes are not yet assigned a meaning. The current
  extension-by-extension counts and parser status are in
  [`ctp321-import-matrix.md`](ctp321-import-matrix.md).
- `I203EK34.j7` and `I203EK34_f.j7` are both 130,977 bytes and differ at 97
  byte positions. One changed record includes the axis label “Цикловое
  наполнение, мг/цикл” versus “Положение дросселя, %”, plus a nearby ASCII
  identifier `!002-613C-30` versus `!002-613C-40`. This proves that an
  axis/mode variant changes more than a display caption; the identifier's
  fields are still not fully decoded.
- In `j7esa_v0.4.9.j7`, a repeated map-label pattern can be recognized
  heuristically: one-byte length, Windows-1251 label (sometimes containing an
  embedded line-feed), zero padding, then a one-byte length and an ASCII ID
  such as `!002-613C-40`. The current diagnostic scanner associates 67
  candidate labels with IDs in that file. This is a useful index, not a
  complete map-record parser; for
  example, `Поправка ЦН по давлению` occurs in a different tagged-string form.
- A second repeated record shape was confirmed in three independent J7 files:
  `I203EK34.j7`, `I204DM52.j7`, and `j7esa_v0.4.9.j7`. For each inspected
  tag-03 Russian label, a 64-byte data block follows the length-prefixed text,
  then a tag-04 field starts at a consistent offset. In most sampled records,
  the block's tail is zero padding. In `Поправка ЦН по давлению`, the tail
  contains non-zero CP1251-looking bytes; its purpose is unresolved, so the
  block should not be described as a simple fixed title buffer. The tag-04
  prefix varies, for example `04 03 65 00` and `04 02 E2 02`; following bytes
  differ between records. This establishes a repeatable boundary, but not the
  meaning of the tag-04 payload or its numeric fields.
- Across those files, the observed four-byte tag-04 prefixes include
  `04 03 65 00`, `04 02 E2 02`, and `04 01 AE 01`. The prefix
  `04 02 E2 02` appears with both `Зона барокоррекции` and
  `Поправка ЦН по давлению`, so it is not enough on its own to identify a
  calibration's meaning or prove its dimensions.
- In the same examples, text such as `Обороты коленвала, об/мин` follows the
  tag-04 area in some records. These look like axis/unit captions, but their
  length-prefix framing and relation to a map descriptor have not yet been
  established. Do not treat the raw tag-04 bytes as decoded address or shape.
- The companion `CTP-3.21 FULL` directory contains exact SHA-256 matches for
  the project's `j7esa_v0.4.9.j7`, `J7ES-8cyl` and `J7ES-RPD` calibration
  files. These are useful as trusted CTPro samples but are not independent
  variants of those project files.
- As a format-only cross-check, `ПО\stp_en\CTP-3.21 FULL` has 56 `.j5` files
  and `ПО\ctp321-full` has 54. The
  inspected files share the `CTM 03` prefix, tagged Windows-1251 strings, and
  candidate ASCII identifiers of the same shape. In the equal-size pair
  `J5V03G21.j5` / `J5V03G21_f.j5`, 49 bytes differ; 46 changed offsets fall
  inside those candidate identifiers, with 46 `-30` suffixes changing to
  `-40`. This supports a shared container/record representation, not shared
  J5/J7 calibration behavior. No J5 axes, addresses, units, or runtime meaning
  are to be copied into J7 metadata.

## Public CTP implementation reference (2026-10-27)

The public `cmgt/ecusystems` repository contains a concrete CTP map reader and
writer in `CtpMaps`, an editor with a bundled `j7es.j7` sample in
`CtpMapEditor`, and a `.j5`/`.j7` to OnlineTuner converter in `CtpToOlt`.
Inspected snapshot: master commit
`389f0364c40521904e787035dd56fe792402b14f`. The implementation is substantially
more informative than the earlier byte-pattern-only observations: it models a
`CTM` header, version-dependent header extension, length-delimited map records,
folders, scalar/1D/2D maps, flags and identity fields; it also exposes address
encoding, numeric storage-type values, conversion metadata, CP1251 fixed-width
strings, and some online-capture fields. The same repository contains an
OpenOLT host client and RAM-table plugin that show a distinct CTM 1.0 map
profile, capture/runtime-index metadata, and client-side RAM read/write and
capture start/stop requests. These are claims of that implementation
and still require validation against additional files and CTPro round trips;
they do not decode the separate firmware-to-cell binding behavior measured
above.

The `ecusystems` snapshot has no repository-level `LICENSE` or `COPYING` file,
and the inspected project metadata does not state a license. A nested
`license.txt` belongs to a separate dependency and does not license the whole
repository. The LGPL-3.0 license in the separate `cmgt/j7esa` repository does
not grant rights to reuse `ecusystems` code. Until a license or permission
covering this repository is established, use it as an attributed technical
reference only; implement any OpenJ7 parser or optional `.j7` generator
independently from a written format description.
This finding does not change A2L as OpenJ7's native calibration-description
format or make CTP serialization a firmware-build dependency. The map format
profile and OpenOLT online protocol are tracked separately in
[`openolt-interoperability.md`](openolt-interoperability.md).

## Earlier `.j7` writer scope decision (superseded)

An earlier roadmap excluded `.j7` generation. On 2026-10-27 the user directed
that the editor support the `.j7` format using `cmgt/j7esa` and
`cmgt/ecusystems` as format references, and later requested a local clone of
`cmgt/ecusystems` plus an OpenOLT compatibility review for the editor. This is
an editor compatibility feature, separate from OpenJ7 firmware builds; A2L
remains the native OpenJ7 calibration-description format. Do not copy unknown
records into firmware or silently discard them during import/export. The `ecusystems` code remains a
technical reference only until a repository-wide license or separate reuse
permission is established; see the reference review above.

## A2L / ASAP2 comparison

ASAM MCD-2 MC (A2L/ASAP2) is a useful reference for how to model calibration
metadata, but it is not evidence that the proprietary `.j7` uses the same
serialization or binding rules. The ASAM model separates concepts that are
currently easy to conflate in a J7 record:

- a calibration object and its ECU address (`CHARACTERISTIC`);
- memory representation and ordering (`RECORD_LAYOUT`);
- axis meaning, storage, and references (`AXIS_DESCR`, `AXIS_PTS`,
  `AXIS_PTS_REF`);
- raw-to-physical conversion and units (`COMPU_METHOD`, `UNIT`);
- display format and limits.

This separation is a good design guide for OpenJ7's source manifest: keep cell
address/layout, axis definitions, and value conversion as distinct properties;
allow axes to be shared or stored separately when the target firmware proves
that is needed. The existing schema-v1 manifest already separates map address,
storage type/stride, X/Y breakpoints, and value scale/offset for the simple
inline-axis maps it supports. It does not yet describe separately stored axes,
computed axes, arbitrary record layouts, or formulas; do not imply that it can
represent those cases.

The comparison also reinforces an important negative result: a human-readable
J7 handle such as `!003-5EF2-5EF4` must not automatically be treated as a
`CHARACTERISTIC` ECU address. In a controlled J7ESA test, replacing it with
`!003-6064-6066` left the rendered map visually unchanged, but a saved
single-cell edit was written at `0x9423` rather than the original-handle
control's `0x92A3`. The handle can therefore affect CTPro's row/axis selection
or write mapping, while neither payload field is proven to be the cell-data
address. The data binding may also depend on CTPro's recognized firmware
profile/code references. A2L's explicit address/layout model therefore
provides a useful target abstraction for OpenJ7, but does not decode the J7
linkage. No local `.a2l` or `.aml` fixture was found in the OpenJ7 workspace;
this comparison is based on the ASAM MCD-2 MC description and wiki.

Reference: [ASAM MCD-2 MC overview](https://www.asam.net/standards/detail/mcd-2-mc/)
and [ASAM MCD-2 MC wiki](https://www.asam.net/standards/detail/mcd-2-mc/wiki/).

The read-only schema-v1 manifest validator is implemented as
`tools/validate-calibration-manifest.ps1`. It checks map dimensions, inline
strictly increasing X/Y breakpoints, storage width, scales, BIN bounds,
optional expected BIN size/SHA-256, and explicitly declared overlays.
`include/openj7_calibration_macros.inc` provides ASEM51 map annotations whose
start/end symbols are resolved from the assembler listing by
`tools/generate-calibration-manifest.ps1`. The annotations emit labels only;
they add no bytes to firmware. The generator writes and validates JSON, but
does not serialize a `.j7` record or infer unannotated maps.

The diagnostic scanner in `tools/inspect-j7.ps1` reports the observed tagged
string pattern and candidate ASCII map identifiers. It can inspect `.j5` files
for serialization comparisons only. It is intentionally not used to write
files.

## Controlled J7ESA map-edit evidence

The matching read-only reference pair is
`j7esa_v0.4.9.bin` / `j7esa_v0.4.9.j7`; the J7 file in the project directory
is byte-identical to the copy in `CTP-3.21 FULL`.

The copied `j7esa_v0.4.9_test.bin` contains two deliberate edits to the
32×32 pressure-correction table:

| BIN offset | Raw value | Displayed value | CTP coordinate |
| --- | ---: | ---: | --- |
| `0x92A3` | `0xC6` | `1.55` | about pressure 200 / 3280 RPM; original-handle write reconfirmed at this cell in `test2` |
| `0x962C` | `0x16` | `0.17` | pressure 956, about 5520 RPM; not revalidated by a write |

The values agree with the confirmed `raw / 128` display conversion and the
row-major 32×32 lookup. Target-code analysis identifies the table's BIN base as
`0x9294`. This establishes a useful BIN-side test oracle, but does not establish
how that address is serialized in `.j7`.

The corresponding visible map descriptor's length-prefixed title field begins
at file offset `0xF9E1`; its CP1251 title text starts at `0xF9E2`. It contains
the title, axis/value captions, and candidate references
`!001-613C-40` and `!003-5EF2-5EF4`. The literal BIN base `0x9294` does not
appear in the `.j7` as either a two-byte little-endian or big-endian value.
An additional scan found no direct 32-bit little-endian or big-endian encoding
of `0x00009294` either. This only excludes those literal encodings; a relative,
indexed, or profile-based link remains possible.
The meanings and relationships of these references to the BIN address remain
unresolved. Do not use the map's title or its `04 02` prefix as a substitute
for a proven address link.

### Controlled handle substitution and cell-write result

In the read-only rendering probe, the map remained visually the same after
substituting `!003-5EF2-5EF4` with `!003-6064-6066`. In a separate disposable
write-test copy, changing the displayed cell from `1.00` to `0.50` at slider
value 200 and approximately 3280 RPM changed BIN byte `0x9423` from `0x80` to
`0x40`; with the original J7 handle, the same edit changed `0x92A3` from
`0x80` to `0x40`. Comparing the two saved results showed only those cell
offsets differed, while the J7 files were unchanged. Both locations lie in
the calibration block beginning at BIN `0x9294`; neither equals the substituted
handle's `0x6064`/`0x6066` fields. This is evidence that the handle affects
which cell/row CTPro writes, not evidence that either handle field is the
calibration base address. The exact row-index transformation and why the
display remains visually unchanged are not yet established. The checksums and
step-by-step record are in
`build/diagnostics/j7-handle-probe-20261020/changed-handle-write-test/README.md`.

A broader raw-address scan checked all 21 unique calibration base addresses
in the J7ESA calibration-address audit. None occurs in the `.j7` as a raw
16-bit little-endian or big-endian value. This supports the model that BIN
table addresses are supplied by a profile/code association or another
non-literal reference mechanism, rather than by straightforward address
fields in each visible map descriptor. It does not rule out transformed,
relative, indexed, or opaque references.

The second candidate reference is a 14-byte ID beginning at J7 offset `0xFB9A`
and has a four-hex-digit suffix (`!003-5EF2-5EF4`); the nearby
`!001-613C-40` is a 12-byte ID at `0xFA9A`. The diagnostic scanner previously
matched only 12-byte IDs and silently truncated the longer reference. Its
pattern now accepts both suffix lengths, with a synthetic regression test.
The long ID is detected but not reliably paired with the map title by the
zero-padding heuristic; its semantics remain unknown.

## Address-shaped J7 handles in the J7ESA BIN

The hexadecimal fields in these two handle strings coincide with valid
J7ESA code-space references, but not with the pressure map's cell-data base:

- `!001-613C-40` occurs 23 times in the J7ESA file. In the BIN, code at
  `0x2465` loads `DPTR=0x613C` and then uses `MOVC A,@A+DPTR`; address `0x613C`
  begins a byte lookup table. The handle is repeated across many calibration
  records, so this is not evidence that it identifies an individual map's
  cell buffer.
- `!003-5EF2-5EF4` occurs twice, following the display metadata for both
  `Коррекция топлива по давлению` and `Поправка ЦН 32х32 по давлению`. BIN
  code at `0xE250` and `0xE260` loads `DPTR=0x5EF2` and `DPTR=0x5EF4`
  respectively, reads adjacent code bytes via `MOVC`, and passes the values
  into a routine. The referenced bytes are not an obvious pair of monotonic
  axis arrays; their exact role is unknown.

This is evidence that at least some address-shaped J7 handles correspond to
firmware-side lookup/parameter data. It does not establish their field
semantics, prove they bind the visible calibration record to its cell buffer,
or explain the editor's use of BIN address `0x9294`. Keep those questions
separate until a controlled edit or a second verified firmware profile maps
one handle field to a specific BIN region.

Further static inspection makes the A2L-style distinction between axis
conversion and cell storage especially relevant:

- The `!001-613C-40` handle follows the visible axis caption on the pressure
  map, whose first input axis is RPM. BIN code at `0x2465` loads
  `DPTR=0x613C`, indexes a code-memory lookup with RAM byte `0x55`, and stores
  the result in RAM byte `0x57`. The J7ESA axis audit traces this path as RPM
  coordinate conversion; the table's 256-byte ROM extent is
  `0x613C..0x623B`, but a single calculation path does not prove all 256
  entries serve one axis. The same address has an RPM-quantization label in
  the related J7ES listing; this is corroboration only, not a source of J7ESA
  behavior.
- The `!003-5EF2-5EF4` handle follows the pressure input-axis metadata. In the
  J7ESA calculation at `0xE250..0xE28F`, firmware reads `0x5EF2..0x5EF3`
  (`0x04B0`) and `0x5EF4` (`0x66`) while converting the pressure value into a
  packed map coordinate. The related J7ES source labels the same addresses as
  DAD minimum and DAD range quantization; J7ESA's own code path and bytes
  confirm their use here, while the J7ES labels are only a cross-check. The
  alternate `!003-6064-6066` occurrence is used by a similar code pattern in a
  different path; its exact map-record association still needs a full parser.
- An independent J7ESA record, `Начальная коррекция времени впрыска ХХ`,
  labels its second input axis as cycle fill and carries
  `!004-6064-6066` at title-relative offset `+0x1B8`. J7ESA code at
  `0x0D82..0x0DA0` reads `0x6064..0x6066` and applies the same minimum / step /
  packed-coordinate pattern; the matching J7ES comments name these values as
  cycle-fill quantization minimum and step. This strongly supports `6064/66`
  as cycle-fill-axis quantization in this path, without importing J7ES runtime
  behavior.

These handles are more plausibly axis-quantization/conversion references than
cell addresses. That is an A2L `AXIS_DESCR`/`AXIS_PTS`-style analogy, not proof
that J7 follows A2L semantics. The successful CTP cell-write probe still
points to the fixed BIN map region `0x9294..0x9693`, not either axis handle.

The surrounding J7 records expose a further repeatable pattern. In both
pressure and throttle correction pairs, the first handle is at title-relative
offset `+0xB8` and points to `0x613C`; the second is at `+0x1B8` and points to
the load-axis-related address pair. The 16×16 pressure record uses
`!002-613C-40` plus `!004-5EF2-5EF4`, while its 32×32 companion uses
`!001-613C-40` plus `!003-5EF2-5EF4`. The throttle pair changes only the RPM
selector `!002`→`!001` between its ordinary and 32×16 records; its second-axis
handle remains `!006-7208`. The underlying address payloads stay the same for
each axis.
This is strong correlation between the leading three-digit fields and the
map-record variant/resolution. Controlled one-field changes now confirm that
these prefixes affect axis rendering: using `!002` on the 32×32 RPM axis
damages its tick labels, while changing the 32-point pressure prefix `!003` to
`!004` collapses the pressure slider range to zero. This supports
dimension-specific axis selectors, but their exact encoding remains unknown.
It also explains why changing an alternate address payload while retaining
`!003` could leave the CTPro record enabled: the axis selector stayed intact.

A combined-prefix diagnostic pair was tested from
`build/diagnostics/j7-handle-probe-20261020/changed-prefix-class/`. Its BIN is
the exact J7ESA reference; its J7 differs only by changing the 32×32 map's
prefixes `!001`→`!002` and `!003`→`!004`, preserving both address payloads.
The map remained visible as a 32×32 surface, but its RPM labels became
incomplete and included zeros. The split probes below identify the effect of
each prefix independently.

A focused CTPro probe was run at
`build/diagnostics/j7-handle-probe-20261020/`: the control BIN/J7 are exact
copies of the J7ESA reference pair; the test BIN is byte-identical, while the
test J7 changes only the address-shaped fields of the `!003` handle on the
pressure-correction map from `5EF2-5EF4` to another existing J7ESA handle,
`6064-6066`. It is a metadata-only diagnostic and must not be flashed. Its
observed result is recorded below.

The user opened the control pair first and the changed-handle pair second.
Both displayed `Поправка ЦН 32х32 по давлению`; the supplied screenshots show
the same axes and visually indistinguishable 3D surface. Replacing this map's
`!003` address-shaped fields therefore does not disable the map or visibly
change its rendering. This argues against those fields being the map-cell
address, but does not prove they are ignored: they may affect an unobserved
conversion detail, or the BIN profile may supply/fall back to the display
behavior. No point was edited or saved in this test.

The subsequent write test used a disposable copy of the changed-handle pair.
The user changed one displayed cell from `1.00` to `0.50` and saved. Compared
with the pristine changed-handle BIN, exactly three bytes differ: map byte
`0x9423` changed from `0x80` to `0x40`, and bytes `0xFFFA` and `0xFFFE` changed
(`1E`→`5E` and `E1`→`A1`, respectively). The J7 file remained byte-identical
to its pre-save test copy. Since `0x9423` is inside the known map region
`0x9294..0x9693` (offset `0x18F`, cell index 399), changing the map's
`!003-5EF2-5EF4` handle to `!003-6064-6066` did not redirect the cell write to
the handle addresses. The two tail-byte roles are still unknown. The screenshot
shows the edited point at 3280 RPM and slider value 197; the write offset is
consistent with row-major cell index 399 if those are the corresponding axis
indices. A matched original-handle control is now recorded below.

The user then repeated the point edit against the original BIN configuration
and original J7 handle, saving as `j7esa_v0.4.9_test2.bin`. This file has the
same size as the reference and exactly three changed bytes: `0x92A3` (`0x80`→
`0x40`) plus `0xFFFA` and `0xFFFE` (tail/checksum fields). Thus the original
`!003-5EF2-5EF4` handle maps the requested point near 3280 RPM / pressure 200
to cell offset `0x0F` (row 0, column 15 under the established row-major layout).
The earlier two-point run also had altered BIN configuration flags, but this
new control confirms that those flags were not required for the `0x92A3` write.

Compare this with the changed-handle write at `0x9423` (offset 399), made near
the same RPM with slider value 197 and `!003-6064-6066`. The changed-handle
test's `.bak` BIN is byte-identical to the original reference; both runs
therefore start with identical firmware and configuration bytes. Comparing
the two saved outputs finds exactly two differing locations: the original
handle run has `0x92A3=0x40` and `0x9423=0x80`, while the substituted-handle
run has `0x92A3=0x80` and `0x9423=0x40`. The tail/checksum bytes are identical.
Thus the handle substitution moves the selected cell write within the same
table; this is direct evidence that the axis payload participates in mapping
the displayed second-axis value to a matrix index, not just in rendering its
label. Under the row-major formula, offset 399 is row 12 / column 15 if the
RPM column remained 15. The slider values differed slightly (about 200 versus
197), so the exact breakpoint/index and quantization function still need to
be decoded. The handle remains an axis-conversion reference, not a map-cell
base.

This behavioral result agrees with the J7ESA code paths: `0xE250..0xE28F`
reads pressure parameters at `0x5EF2` and `0x5EF4` to produce the packed MAP
coordinate, while separate paths at `0xD82..0xD9E` and `0x11C6..0x11E2` read
`0x6064..0x6066` while converting another working value into a packed
coordinate. The substituted handle therefore points CTPro at a different
coordinate transform. This describes J7ESA's observed code; the J7ES comments
at those addresses are corroboration only, not a transfer of J7ES behavior.

This is strong evidence that the `!003` fields are not the pressure map's
cell-data base. Together with the BIN pointer probes, the current best model is
that CTPro obtains the cell address from BIN/profile recognition (or another
as-yet-unidentified J7 field), while the address-shaped handle serves another
purpose such as conversion/parameter lookup. The latter role remains unproven.

## Controlled CTP address-link probe (2026-10-19)

The diagnostic BIN `DO_NOT_FLASH_J7_address_probe.bin` was opened with the
unchanged J7ESA metadata. Its two confirmed `MOV DPTR` operands at BIN offsets
`0xE392..0xE393` and `0xE3AA..0xE3AB` point to `0xA000` instead of `0x9294`;
the 1-KiB table was copied to `0xA000..0xA3FF`, with the corresponding copied
cell set to raw `0xC6` (display `1.55`). CTP retained the map tree entry but
reported “selected calibration is not used in this software.”

A second diagnostic copy preserved the relocated table but restored only those
four pointer bytes from the reference BIN. CTP then rendered the 32×32 map and
the user confirmed the altered cell displayed exactly `0.25`, matching raw
`0x20 / 128` at BIN offset `0x92A3` (`0x9294 + 0x0F`). This controlled
differential strongly indicates that CTP checks whether this calibration is
used against code bytes/references in the BIN; the J7 descriptor alone does
not make the calibration active. It also confirms that the displayed map reads
the table at the original base `0x9294` when those references are restored.

The user then opened both one-reference variants; both maps remained available
and editable. In both variants the altered cell displayed `0.25`, not the
relocated copy's `1.55`. Thus, changing either one `MOV DPTR` operand alone
does not make the calibration unavailable; changing both does. The displayed
value remains tied to the old BIN location while at least one original code
reference remains. This supports a fixed map address plus code-use validation;
the write test below establishes where CTP stores an edited cell.

That write test was completed on a disposable copy of the first one-reference
variant. Changing the displayed cell from `0.25` to `0.50` and saving changed
BIN byte `0x92A3` from `0x20` to `0x40`; the relocated counterpart at `0xA00F`
remained `0xC6`. CTP also changed bytes `0xFFFA`, `0xFFFB`, `0xFFFE`, and
`0xFFFF` (likely integrity fields; their exact roles are not decoded). This
proves the calibration editor writes the fixed original table location even
when one code reference is relocated. It does not yet distinguish whether CTP
gets that location from J7 metadata or from its recognized BIN/code profile.

## J7ES-RPD metadata precedent

The separate J7ES-RPD project notes a successful CTPro display repair for the
3D map “Задержка ведомой свечи”: copying the compatible axis/range tail block
from another RPM × цикловое наполнение map (`+0x2B0..+0x326` relative to that
map record) removed a CTPro 3D-view error. This is evidence that `.j7` stores
per-map display/range metadata and that compatible records can be used as
controlled templates. It does not identify a BIN table address: the change
fixed map rendering, not the map's binding to firmware data. Keep these two
questions separate when investigating the J7ESA pressure-correction map.
As a cross-check, the J7ES-RPD `.j7` also contains no direct 16-bit
little-endian/big-endian occurrence of its documented table base `0x9194`.
This is consistent with addresses being supplied through another link or
profile, but is not proof of which mechanism CTPro uses.

This does **not** yet decode how the J7 serializes the map's BIN address, nor
prove whether CTP follows arbitrary relocated pointers or recognizes expected
firmware code patterns. The `0xA000` result was “unused,” not an observed value
of `1.55`, so do not claim dynamic pointer-following. The one-pointer and
write-location probes are complete. Same-basename BIN/J7 comparison samples
are available for `I203EK34` and `I204DM52`: the BINs are in the CTP-3.21
`Bin-standart/Январь-7.2` directory and their `.j7` files are in `ctp321-full`.
The packaged `I203EK34.bin` and `I204DM52.bin` begin with the ASCII header
`SMS-SoftJanvar72` followed by high-entropy bytes, so they are not directly
usable as raw 8051 code images without understanding that wrapper.

Related 64-KiB files `a203ek34c.bin` and `i204dm52c.bin` look like raw 8051
images (reset vectors begin with `LJMP`). Both contain a code sequence loading
`DPTR=0x9294` then using `MOVC A,@A+DPTR`: at `0x4711` and `0x4A26`
respectively, with matching instruction context. The bytes at `0x9294` in
those images form a 256-byte lookup table, unlike J7ESA's 32×32 map at the same
offset. The `i204dm52c.bin` image contains the embedded identifier
`I204DM52` at `0x6020`, matching the supplied `I204DM52.j7`; an unchanged
diagnostic pair and a marker copy are prepared under
`build/diagnostics/j7-link-control-20261020/` to verify that pairing in CTPro.
Until that manual check, it is evidence that numeric addresses can be
firmware-profile-specific, not proof of the J7ESA map link. The `a203ek34c.bin`
image identifies as `A203EK34` and is not a verified pair for `I203EK34.j7`.
The first CTPro attempt with the marker pair renamed to
`DO_NOT_FLASH_I204DM52.*` failed with an “SD data” error on the `.j7`. The
same error then occurred with the exact basename `I204DM52`. The user was
subsequently asked to open a byte-for-byte copy of the packaged CTP-3.21
`I204DM52.bin` and its same-directory `I204DM52.j7`, under
`build/diagnostics/j7-link-control-20261020/DO_NOT_FLASH-reference-package/`;
the latest screenshot shows that this pair also fails with the same error.
Therefore this is not a usable positive control in the user's CTPro setup, and
the raw/marked I204 probes provide no evidence about map linking. The reason
for CTPro's rejection is unknown; do not infer that the packaged files are
corrupt or that the raw image is a valid match solely from this message.

Stop using I204 for CTPro address-link experiments unless a known-good
I204DM52 pair can first be made to open. Continue static analysis against the
verified J7ESA reference pair, or find a different same-profile BIN/J7 pair
that is confirmed to open in the user's CTPro version before using it as a
control.
Preserve all supplied reference files.

This narrows the next reverse-engineering step: determine the `.j7`-to-BIN
address linkage before implementing a writer. A writer that only clones the
visible descriptor would risk showing the correct labels while editing the
wrong BIN bytes.

## Controlled J7 prefix-class probe (2026-10-20)

To isolate the two leading numeric fields in the 32×32 pressure-correction
descriptor, two diagnostic J7 copies were prepared against the same, unchanged
J7ESA BIN (SHA-256
`64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B`):

- `prefix-first-only`: changed only `!001-613C-40` to `!002-613C-40`.
- `prefix-second-only`: changed only `!003-5EF2-5EF4` to `!004-5EF2-5EF4`.

The user opened both pairs in CTPro. In the first-only pair, the RPM axis
labels stopped forming a valid sequence after the early breakpoints and the
remaining labels rendered as zeros. In the second-only pair, the RPM labels
remained numeric but changed to a sparser/different sequence. The map surface
remained visible in both cases. The user then moved the pressure slider to its
right endpoint: it read `1037` in the first-only pair (where `!003` was
unchanged) and `0` in the second-only pair (where `!003` had been changed to
`!004`).

This controlled test shows that the leading numeric fields are operational
parts of CTPro's descriptor interpretation, not cosmetic text. It also warns
that changing either field to a neighboring value does not safely preserve
axis display. The pressure-slider result specifically establishes that the
`!003` prefix is required for CTPro to produce the pressure-axis range in this
descriptor; changing it to `!004` collapses that range to zero even though the
suffix `5EF2-5EF4` and BIN remain unchanged. Together with the RPM-label
behavior, this confirms the prefix is an active descriptor selector, not a
cosmetic label. It does **not** establish whether `!001`/`!003` encode an axis
ID, calibration class, dimension, or another selector. Keep these exact
prefixes when reconstructing this map; do not infer the full token schema from
this one record.

Cross-record comparison narrows the working interpretation. The 16×16
pressure map `Поправка ЦН по давлению` uses `!002-613C-40` for RPM and
`!004-5EF2-5EF4` for pressure; its 32×32 sibling uses `!001` and `!003` with
the same payload addresses. The 16×16 and 32×16 throttle maps use `!002` and
`!001`, respectively, for RPM while retaining `!006-7208` for throttle. This
pattern, plus the controlled failure when using the 16-class prefixes on the
32×32 pressure map, strongly suggests that at least `!001`/`!002` and
`!003`/`!004` select axis-resolution variants (32-point versus 16-point) for
the corresponding coordinate. Treat that as a high-confidence working model,
not a fully decoded grammar: other prefix values and all field encodings still
need independent validation.

## J7ESA v0.4.5 sibling-image check (static only)

The user-supplied driveable `j7esa_v0.4.5_для езды.bin` contains the same
1-KiB region at `0x9294..0x9693` byte-for-byte as the v0.4.9 reference. Both
images also contain code loading `DPTR=0x9294`: offsets `0x7225`, `0xE367`,
and `0xE37F` in v0.4.5 versus `0x7225`, `0xE392`, and `0xE3A9` in v0.4.9.
This independently corroborates that the table and its base address are
stable across these two J7ESA builds, despite later code references shifting.
No matching v0.4.5 `.j7` was found in the supplied project/CTPro folders, so
this is not a tested BIN/J7 pair and says nothing about CTPro's matching rule.

### Ordinary 16x16 pressure-map control in the second-only pair

The user also opened the ordinary `Поправка ЦН по давлению` map in the
`prefix-second-only` diagnostic pair, where only the 32x32 map's `!003` token
had been changed to `!004`. The ordinary map retained its own expected
`!002-613C-40` / `!004-5EF2-5EF4` descriptor, rendered a valid RPM sequence,
and its pressure slider reached 1010 at the right endpoint. This contrasts
with the 32x32 map in the same pair, whose pressure slider reached 0. Together
with the first-only test, this supports the resolution-selector working model:
the `!002` / `!004` combination works for the ordinary 16x16 record, while the
32x32 record requires `!001` / `!003`. The distinct displayed endpoints
(1010 versus 1037) are observations only; their numerical relationship and
underlying pressure scaling have not been decoded.

## CTPro calibration-use reference probe (2026-11-30)

The two CTP test pairs both omit calibration record 428 and use the same `.j7`
file (504 records, zero parser warnings). The control BIN has `0xFF` at
`0x5FE6`. The probe differs from that control at code offset `0x2167`: the
operand of `MOV DPTR,#0x5F7A` was changed to `0x5FFD`; the BIN footer was then
recalculated. No `.j7` descriptor changed between control and probe.

In the control, CTPro opens `Порог сброса ошибки высокого уровня шума`
(`0x5F7A`, value 364) and reports `Число циклов Д.К. УОЗ на разгоне`
(`0x5FFD`) as unused. In the probe, CTPro reports the former as unused and
opens the latter (value 15). Thus the status follows a binary code reference,
not the descriptor alone and not removal of record 428.

The original OpenJ7 reader for `0x5FFD` is at code offset `0x82EE`; that
reference alone did not make the calibration active. The added reference at
`0x2165` did. A static audit of the other requested calibrations gives
counterexamples to a universal "reader must be before data" rule: inactive
ID 79 has a reader at `0x7EB7` before its table at `0x9054`; inactive ID 216
has a reader at `0x6049` before its table at `0x6F36`; and inactive IDs 117/118
have readers at `0x6D2B`/`0x6D43` before their tables. These references are all
above `0x6000`. Conversely, active 2D maps include readers after their tables,
such as IDs 99/100 at `0xC900`/`0xC8D8`.

The combined evidence points to a bounded or type-specific code-reference
recognizer: the early direct reference at `0x2165` counts, while later native
references do not always count. The CTP folder contains two 26-KB DLLs with
the same exports: `Ctps.dll` (SHA-256
`45ABA069FA531D3082C9CDCE53038A4F510EBDF18E0DB627307AC51B4E6C03`) and the
older `Ctps1.dll` (SHA-256
`1480A1F7EB8DCE687FA709CEAC972348383AF0DE93547932F98F3F8A4801A308`). In
both, `ResolveSpecial` is at RVA `0x4294` and calls the pattern-search helper
at VA `0x40408C`. Its three lower bounds are `0x1000`, `0x0B00`, and `0x0C00`.
The older `Ctps1.dll` upper bounds are respectively `0x5000`, `0x1100`, and
`0x2000`; the installed `Ctps.dll` has these upper bounds widened to `0xFFF0`.
The helper scans for the complete signature before the supplied upper bound.
These are special-axis signature searches and do not reveal the full status
check implementation. However, controlled CTPro checks reported by the user
establish a practical correlation: a calibration is shown as unused when its
reader falls outside the accepted code range. Reader placement within the
known ranges is therefore treated as a compatibility constraint, while the
exact status-check algorithm and 2D-specific recognition paths remain
unresolved. `ResolveAddress` is a different resolver path.
The full 40-record reference-location audit is in
`build-v11-rc2-ctp-use40b-20261130/40-ctp-reader-locations.json`.

For a direct low-address probe, the unchanged `Lambda_Calculate` function is
placed at `0x1000..0x1645` in
`OpenJ7-RC4-CTP-mixture-window-10k.bin`. Its actual pressure-map reference is
at `0x112E` (`0x83BA`) and throttle-map reference at `0x1139` (`0x6953`). Both
locations lie below `0x6000` and precede the tables; they also fit the
previously hypothesized common window `0x1000..0x1C00`. The patched `Ctps.dll`
searches the corresponding `ResolveSpecial` patterns up to `0xFFF0`, while
the older `Ctps1.dll` has a `0x0B00..0x1100` search that ends before the
pressure reference. The installed files alone do not prove which DLL was
loaded by CTPro during the user's earlier check, nor that this resolver search
controls the separate use-status label. The `.j7` records and map data
addresses are unchanged. This is a test image; its status must be checked in
CTPro.

The latest release does not show a mixed-firmware warning; this probe concerns
only individual calibration-use status. Exact global-use branches still need
static confirmation in CTPro.

### Проверка реальных читателей калибровок со скриншотов

Надпись CTPro «не используется» нельзя переводить как «в OpenJ7 нет чтения».
Для калибровок ниже проверены прямые обращения в исходном коде и условия, при
которых они выполняются:

В обоих профилях OJ7R указаны адреса инструкций `MOV DPTR` в BIN.
Номера записей относятся к исходному дереву J7ESA.

| ID | CODE карты | Инструкция | Читатель |
|---|---|---|---|
| 13 | 8C00 | 3880 | Start_Calculate, коррекция пуска (у ХХ одноимённая ID 48) |
| 49 | 8A0C | 23EB | Idle_Calculate, фильтр РХХ |
| 60 | 700B | 0D64 | idle_sample_regulator_stiffness |
| 63 | 5F69 | 25EF | Idle_Calculate, порог отключения P/D по ASM A8A5 |
| 99 | 6953 | 103A | Lambda_Calculate, дроссель |
| 100 | 83BA | 1013 | Lambda_Calculate, давление |
| 109 | A071 | 0D18 | fuel_sample_injector_pressure |
| 116 | 6BC8 | 0B76 | Gtc_Update_GBC_State |
| 176 | F900 | 1D0C | Knock_Reset_Learning |
| 266 | 7BC7 | 3224 | Knock_Process |
| 328 | 6104 | 3659 | Sensor_Get_Coolant_Temperature_Code |
| 436 | 864F | 1BEC | Sensor_Update_Expected_Exhaust_Temp |
| 444 | 98A7 | 1CD1 | Sensor_Read_Exhaust_Temp, 5F00.5 и успешное чтение АЦП 59h |
| 489 | 5F30 | 3A02 | OLT_Init |
| 499 | 7EF7 | 362F | Sensor_Get_Coolant_Temperature_Code при активной ошибке ДТОЖ |

Для A071 сохраняются исходный байт и результат сдвига вправо на три бита.
Связь с множителем A051 не установлена. Для этих результатов и ДТОГ используются
переменные XSEG. Абсолютные адреса J7ESA FAB1/FAB2 и FF3F в OpenJ7 заняты
окнами загрузки драйвера и записи OLT соответственно.

Пользовательские проверки CTPro подтвердили практическую связь статуса
«не используется» с диапазоном адреса читателя. В предыдущей пробе для шести записей
фактические `MOV DPTR` проверены в обоих собранных профилях:

| Запись J7 | Калибровка | Адрес данных | Адрес `MOV DPTR` | Окна Ctps1.dll |
| ---: | --- | ---: | ---: | --- |
| 32 | Состав смеси на ХХ | `0x87E4` | `0x0C49` | `0x0B00..0x1100`, `0x0C00..0x2000` |
| 48 | Коррекция по температуре ОЖ | `0x75A2` | `0x1D4B` | `0x1000..0x5000`, `0x0C00..0x2000` |
| 49 | Коэффициент фильтра | `0x8A0C` | `0x1D3B` | `0x1000..0x5000`, `0x0C00..0x2000` |
| 95 | Коррекция базового состава смеси | `0x6A7A` | `0x0C82` | `0x0B00..0x1100`, `0x0C00..0x2000` |
| 176 | Память обучения детонации | `0xF900` | `0x0EB4` | `0x0B00..0x1100`, `0x0C00..0x2000` |
| 332 | Тарировка ДТВ | `0x6126` | `0x0E46`, `0x0E57` | `0x0B00..0x1100`, `0x0C00..0x2000` |

Все указанные ссылки лежат ниже `0x2000` и попадают как минимум в два
пересекающихся окна `Ctps1.dll`. У установленной `Ctps.dll` верхние границы
этих окон расширены до `0xFFF0`. Таблица описывает размещение, а не заменяет
повторную проверку статусов в CTPro на этих BIN.

Сборщик RC5 запускает `tools/test_calibration_reader_ranges.py` на итоговом BIN.
Проверяются все записи манифеста для профиля с учётом `fixed-layout.json`
и `*.addresses.json`. Для 7470 и 10200 ожидаются 422 записи J7ESA и 3 OpenJ7.
Учитывается хотя бы один достижимый MOV DPTR на физический адрес записи
в разрешённой области. Повторы не увеличивают счётчик. Алиасы с одним
адресом учитываются по ID. Непосредственный MOVX после загрузки DPTR
относится к XDATA. Для виртуальной записи 452 используется адрес младшей
плоскости ДМРВ. Полную сигнатуру ДМРВ дополнительно проверяет gen_j7_fixed.py.

В `*.build.json` сохраняются ожидаемое количество, число записей с читателем
и список адресов. Общие области OpenJ7 [0x0100, 0x5CAE) и [0x9394, 0xFFF0)
выбраны по раскладке кода и проверены на рабочем OJ7C10k. Для шести ID из
таблицы и 336, 434, 463, 464 действуют более узкие окна. На прежних BIN
build-full6 проверка даёт 421/425 и выявляет именно четыре пропуска из CTP.
В новых основных образах Sensors_Init читает 336 и 434 по 0x1586 и 0x15AB,
Diagnostics_Update_Throttle_Monitor читает 463 и 464 по 0x1517 и 0x151D.

Совпадение доступности в DLL и редакторе проверялось пользователем
эмпирически. Полные границы поиска статуса в редакторе не установлены.
Счётчик `ctps1_axis_window_count` отдельно показывает число записей с MOV DPTR
в объединении трёх окон сигнатур осей оригинальной Ctps1.dll. В рабочей
OJ7C10k это 241 из 425, поэтому для общего статуса проверяется покрытие
в областях кода. Окончательное подтверждение требует открытия пары в CTP.

```sh
python tools/test_calibration_reader_ranges.py --expected-count 425 --bin build-ctpcount-10200/OpenJ7-RC5-10200.bin
```

В повторно собранных RC5 профилях 7470 и 10200 проверка нашла читателей по
адресам `0x0D19` (32), `0x2223` (48), `0x23EB` (49), `0x0D52` (95),
`0x0F0C` (176) и `0x0E23`/`0x0E34` (332). Все они находятся внутри
соответствующих окон Ctps1.dll.

### Повторная раскладка OJ7B

В предыдущей таблице ошибочно учтены 48, 49 и 176. По двум сериям
скриншотов проблемными были 11 разных записей. Пороги ДПДЗ повторялись.
Возвращена исходная реализация ХХ. В обоих профилях OJ7B прямые обращения
находятся по следующим смещениям в BIN.

| ID | MOV DPTR |
|---|---|
| 32, 95, 218 | 0x0C49, 0x0C82, 0x0C97 |
| 332 | 0x0E46, 0x0E57 |
| 463, 464 | 0x1547, 0x154D |
| 82, 407, 408 | 0x15BA, 0x1608, 0x160E |
| 243, 215 | 0x1638, 0x16BF |

Статус OJ7B в редакторе пока не подтверждён.
