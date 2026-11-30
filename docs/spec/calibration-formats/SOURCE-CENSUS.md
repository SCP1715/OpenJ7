# MOD13 source and fixture census

Research traceability only. Normative format boundaries are in `SPEC.md` and
`docs/j7-generator-spec.md`; firmware behavior is out of scope.

## Pinned repository and code artifacts

The local `tools/ecusystems` checkout resolves to commit
`389f0364c40521904e787035dd56fe792402b14f`. Its working tree was clean during
this census. The inspected `CtpMaps`, `CtpMapEditor`, `CtpToOlt`, OpenOLT map,
and RAM-table manager files are format/client references; no source code was
copied into this specification.

| Artifact | SHA-256 | Observation used |
|---|---|---|
| `CtpMaps/CtpMap.cs` | `C786AE862A25AA0096733CC7D36804D51AE1C761AC6E327AC4FE52C0803485A4` | 22-byte header, optional 35-byte skip for major 7, profile 1.0 selection and EOF record loop |
| `CtpMaps/DataTypes/MapDataHelper.cs` | `135212B2FBD070AE9FB63E1581ABB999A9A6079C80E901733C5A54D8052EF4E0` | CP1251, fixed-capacity strings, LE integers, XOR mask and binary64 helpers |
| `CtpMaps/DataTypes/MapEntry.cs` | `A3C0829581B932F7AB94FA0091A2661CBD8C93507D273F2FB60DCE11D1225DD5` | name/level/type/length framing and known type dispatch |
| `CtpMaps/DataTypes/MapFactory.cs` | `0707CE4880952B86482E3F9FE3A34F3ACB4FE85585DE4B7ECA842E26AE2C5851` | whole-file record writer; does not calculate record checksum |
| `CtpMaps/DataTypes/Entry1D.cs` | `DC563FC4FEF99B50780D92459D5F8CBB376D4DE0663154403E4221E7A2D600BA` | scalar payload profile, address transform, conversion and checksum tail |
| `CtpMaps/DataTypes/Entry2D.cs` | `7E8DDFBC1C11115DE19D602D9EE3E83B998AE4268C6A6D87AB4EF9D060AD4BE0` | 1D curve record payload fields |
| `CtpMaps/DataTypes/Entry3D.cs` | `7702DA540727660D26535883BC1809005E1C33EB74E6E06A2CC0B7A107911956` | 2D surface fields, extra axis and mode bytes |
| `CtpMaps/DataTypes/FlagsEntry.cs` | `65D8A62D88EDE53CB93A30C45BD180CC7923E996E10F7F7CE9C1F43D663FF33F` | eight address slots, flag labels, first-slot XOR and ordinary tail |
| `CtpMaps/DataTypes/IdentEntry.cs` | `E285D933A4683BC513256EC84869BF2DC308156C069501C036DBFAB1DE5F762D` | eight address/length/name slots, first-slot XOR and ordinary tail |
| `CtpMaps/DataTypes/ConvertInfo.cs` | `632AD16B6BA30AD1A73C0C2C28F742E9BB1F26839EF3A5AA6E9E9B43928699E7` | five binary64 conversion parameters and extension block |
| `CtpToOlt/Program.cs` | `6414ED447E59FD1E609912C2A9763CD27736B2DA53709B52E876D9BB61944871` | UI profile conversion route accepts `.j5` and `.j7`; not evidence of `.b54` |
| `OpenOLT/Map/FirmwareMap.cs` | `8107C4C3D4C9F96EA0096B226D455E21EE3ABA008328EC327C3424F4BC0263B0` | firmware-specific axis and calibration-cell access behavior |
| `OpenOLT/Map/Table.cs` | `27F9DBA3AD832BC6B3A12E501D296FDEB84B49C3DC14E46E98B17B8BC05B1EB4` | byte-cell decode/update restrictions and conversion use |
| `OpenOltPlugins/RamTableManager/RamTableControl.cs` | `4B01D2DA86A0C2D178838DA804FCDA1DDFAC0C05E0C39E31E406A4A1F8CFB226` | one selected RAM-table flow, not a full map-file writer contract |

The checked-out `ecusystems` tree has no root `LICENSE`/`COPYING` file; three
projects carry only a 2012 assembly-copyright attribute. The user's direction
authorizes these repositories as format references. This local evidence alone
does not establish a license grant for copying/reusing their implementation
code; unless a separate grant is verified, Phase 3 should implement from the
frozen format specification rather than copy reference routines. The LGPLv3
license of the separate J7ESA repository does not extend to `ecusystems`.

## Differential fixture observation

The paired v0.4.1 maps have the same 501 ordered names, hierarchy levels and
type codes. Their per-record payload sizes differ by 6 bytes for types 1, 2,
and 3, and by 22 bytes for types 4 and 5; folder type 0 is unchanged. This
matches the profile-specific prefix/tail sizes in `SPEC-format-005`. No
checksum bytes were validated or recalculated, and the pair is not proof of a
CTPro-produced new-record save.

## Implementation safety observations

The reference writer toggles the XOR address field on its mutable object before
serializing. Reusing that behavior directly would make successive saves
non-idempotent. The OpenJ7 contract therefore calls for pure conversion on
copies/serialized fields. The reference string writer pads from character
count in one helper, so it is not a safe byte-count implementation for every
input encoding. The reference reader also clamps encoded string length rather
than rejecting it. These permissive behaviors are not accepted as OpenJ7
validation behavior.

The ordinary checksum is only loaded/stored. The reference `.j7` profile
writer allocates a fixed 1-MiB work buffer and writes the result; this is not a
bounded-allocation or atomic-output contract. OpenJ7 must validate total size
before allocation and write via a temporary file/atomic replace. The profile
1.0 writer omits the ordinary checksum/reserved tails; omission is not
validation.

`MapEntry.Read` dispatches known entry classes; for an unknown type the
reference reader skips the declared payload and leaves a default model object.
The corresponding writer's default branch advances its pointer without
serializing that payload. This is evidence that a model-level unknown-record
round trip is unsafe, not evidence that unknown records can be normalized.
OpenJ7's bounded contract therefore keeps complete raw bytes and permits only
unchanged byte-for-byte pass-through; if preservation cannot be guaranteed,
export fails. The reference reader's major-7 path similarly skips 35 bytes,
while the model/writer do not retain that extension, so OpenJ7 rejects major 7.

The source `EntryBase.Const_type` comment defines the metadata enum as `0`
unsigned byte, `1` signed byte, `2` unsigned LE word, `3` signed LE word, `4`
unsigned BE word, `5` signed BE word, and `6` unsigned separated word
(`Tarrirovka DMRV`). This documents the field's declared codes, but does not
prove byte layout of every BIN cell or a generic CTP serialization. The
supplied corpus has no examples of codes 4 or 5; OpenJ7 keeps codes 2..6 raw
for generic CTP handling. For the J7ESA runtime representation of the type-6
DMRV tariff, see the source-derived two-plane reconstruction in `SPEC.md`.

## A2L source boundary

`docs/a2l-generation.md` and `tools/generate-a2l.ps1` describe the current
manifest-driven exporter. It requires exact BIN length/SHA-256 and explicit
`AddressBase`; a synthetic base is test-only until target memory mapping is
proven. The output is a separate `.a2l` file and does not require changing BIN.
No transport `IF_DATA`, live RAM pointer or ECU-specific online interface is
claimed by the current A2L generator.

## Comparison-ID source finding

| Source file | SHA-256 | Finding |
|---|---|---|
| `tools/ecusystems/CtpMaps/CtpMap.cs` | `C786AE862A25AA0096733CC7D36804D51AE1C761AC6E327AC4FE52C0803485A4` | `CheckCompareId` fills only IDs equal to zero or `0xFFFFFFFF`; it seeds a .NET pseudo-random generator from `DateTime.Now.Ticks`, casts the result to `uint32`, and leaves any other existing ID untouched. |
| `tools/ecusystems/CtpMapEditor/MainForm.cs` | `99C227270756AB31E3CE84EC2C9C0AC09D5A8FC4BE312DD23BD6C9968839E184` | The UI calls that checker from a separate button. The synchronization handler selects the first nonzero matching ID; the inspected handler contains no subsequent copy/apply logic. The ordinary SaveMap path does not call the checker. |

This narrows the code-snapshot behavior but does not establish the serialized
format's required ID policy, collision handling, interoperability with other
CTPro versions, or whether the truncated synchronization handler is complete.
The inspected `cmgt/ecusystems` snapshot has no repository-wide license file;
this is a documentation-only source crosswalk and no reference code is copied.
