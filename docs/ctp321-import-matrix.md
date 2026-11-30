# ChipTuningPRO 3.21 import matrix (inventory v0.4)

This is a read-only inventory for the editor's planned CleanRoom migration
input. Counts are file counts observed on 2026-10-20; they are not a promise of
format support. Version 0.4 adds calibration-related corpus file types found
outside the original ten-extension support-package scan.
The legacy corpus stays external and is not a runtime or test dependency.

## Reference corpora

Primary examples requested for this work:
`local CTP 3.21 installation`.
The second local corpus,
`local CTP 3.21 installation`, is useful only as
an independent sample set and must not silently replace the requested corpus.

| Extension | CTP-3.21 FULL | ctp321-full | Current interpretation/support |
| --- | ---: | ---: | --- |
| `.j7` | 9 | 24 | Partial scanner; CTP 3.21 and OpenOLT CTM 1.0 profiles need separate import/export parsers and fixtures; no complete importer/writer yet |
| `.j5` | 56 | 54 | No parser; J5/VS5 families stay separate from J7ESA |
| `.b54` | 11 | 11 | Inventory only; grammar and role unresolved |
| `.m54` | 4 | 4 | Inventory only; grammar and role unresolved |
| `.b7` | 4 | 4 | Inventory only; grammar and role unresolved |
| `.b79` | 4 | 4 | Bosch M7.9.7 package sample named by `Add.ini`; grammar unresolved |
| `.m7` | 4 | 6 | Inventory only; grammar and role unresolved |
| `.m76` | 1 | 2 | Mikas 7.6 package sample named by `Add.ini`; grammar unresolved |
| `.vs5` | 27 | 21 | Inventory only; grammar and role unresolved |
| `.j4` | 1 | 1 | Inventory only; grammar and role unresolved |
| `.gm1` | 1 | not inventoried | CTP CTM container; header identifies «Программные опции»; record grammar unresolved |
| `.cte` | 4 | not inventoried | Standalone text calibration curves; 256 indexed values per sample; binding/units unresolved |
| `.lin` | 1 | not inventoried | CP1251 CTP firmware-to-map link catalog; full parser and binding verification unresolved |

The existing scanner's single-file diagnostic results are summarized below.
“Pairs” means matches from a zero-padding/length heuristic, not decoded map
records or proven address links.

| Extension | Sample | Tagged-string candidates | Heuristic label/ID pairs | Import support |
| --- | --- | ---: | ---: | --- |
| `.j7` | `dm.j7` | 6 | 68 | No complete parser |
| `.j5` | `j5d07t02.j5` | 6 | 50 | No complete parser; family separate |
| `.b54` | `M1v03h25.b54` | 6 | 43 | Scan only |
| `.m54` | `Mik54.m54` | 6 | 8 | Scan only |
| `.b7` | `M7euro3.b7` | 2 | 0 | Scan only; no pair found |
| `.b79` | `B103eq07.b79` | 0 | 0 | No current heuristic matches |
| `.m7` | `MIK7-CARB.m7` | 2 | 13 | Scan only |
| `.m76` | `Mikas-76.m76` | 0 | 0 | No current heuristic matches |
| `.vs5` | `V5v03k22.vs5` | 6 | 45 | Scan only |
| `.j4` | `Janvar4.j4` | 6 | 31 | Scan only |

## Roles stated by the local CTP package notes

The corpus's plain-text `Add.ini` labels several files as optional ECU support
packages. It calls `i203ek34.j7` a Январь-7.2 package that includes maps for
`XXXXdmXX.j7` firmware, `b103eq07.b79` a Bosch M7.9.7 V1500/V1600 package, and
`mikas-76.m76` a Микас 7.6 package for Daewoo Sens. Two `.j5` examples are
described as Январь-5 / VS5-71 maps for an aftermarket MAP-sensor variant and
J5LS tuning software. CTP's bundled history also says Январь-7.2 support was
added in CTP 3.20 as a separately purchased map package. These descriptions
establish that such files are calibration-support inputs, not ECU BIN images,
and give useful family-specific fixture labels. They do not decode the
container grammar, establish that every extension has the same role, or prove
that an arbitrary BIN is a valid match. In particular, do not extend the
`i203ek34.j7` package label to J7ESA solely because both use `.j7`.

## Other calibration-related files in the reference folder

The folder also contains one `.gm1` file (`Gm-isfi.gm1`), four `.cte` files,
and `Ctp.lin`. Its 290 `MapFile=` entries name 112 distinct support-package
files. Unique referenced extensions are `.b54` (11), `.b7` (4), `.b79` (4),
`.gm1` (1), `.j4` (1), `.j5` (52), `.j7` (3), `.m54` (4), `.m7` (4),
`.m76` (1), and `.vs5` (27). This is stronger evidence for the package
extension set than filename counts alone; the `.j5` and `.j7` corpus may
contain unlinked extras. `Gm-isfi.gm1` has the `CTM 03 01 00` prefix and a plausible
short CP1251 header string «Программные опции», but the current tag-03 and
fixed descriptor scans find no records. A separate CP1251 text-run scan does
find labels for programming options, error masks, and diagnostic flags. This
suggests `.gm1` includes configuration/UI metadata, but does not establish how
the values or hierarchy are encoded; it must not be treated as a map grid just
because CTP loads it as a package. `Ctp.lin` identifies itself as a
ChipTuningPRO-3 link file; its `[GM-ISFI-2S]` section points to three firmware
IDs, and each corresponding section names `GM-ISFI.gm1` as its `MapFile`.
This confirms `.gm1` is used as a calibration-support package and `.lin`
provides firmware-to-package associations. It does not decode the `.gm1`
records or prove that firmware IDs alone securely bind an arbitrary BIN.
Keep `.gm1` parsing separate from `.j7`/`.j5`, and use `.lin` only as a
candidate-binding index that still requires BIN/profile validation.
All four `.cte` files are text in one INI-like section `[29E22B9D]`, with the
same CP1251 name «Тарировка ДМРВ» and exactly the indexed decimal keys
`X1`…`X256`, unique and contiguous in every sample. This supports a separate
256-point curve parser, but does not
identify the section ID's integrity semantics, axis meaning, units, scaling,
or ECU/BIN binding. Preserve the source text and values until those meanings
are established; do not invent a Y axis or physical conversion. The install
log's eight-hex-digit checksums match standard CRC-32 of each complete `.cte`
file (`Maf_004`: `6869AA51`, `Maf_037`: `C139DA07`, `Maf_3855`: `A60E8D58`,
`siemens538`: `37923555`). Since `[29E22B9D]` is identical in all four files,
it is not that whole-file CRC; leave its meaning unresolved.

The corpus additionally contains `.abs`, `.bin`, `.eep`, and `.hex` images.
For example, the two `.abs` files are exactly 65,536 bytes and do not have the
`CTM` support-package header. Keep these under firmware/image input analysis,
not the CTP map-description parser. Other installation/runtime files (`.exe`,
`.dll`, `.hlp`, `.cnt`, `.gid`, `.key`, `.ini`, etc.) are outside calibration
import unless evidence shows a user calibration payload. In this corpus,
`Ctp.cnt` is the Windows Help contents index for `CTP.hlp`, not a calibration
catalog. The full folder census found 190 `.bin`, 18 `.eep`, and one `.hex`
alongside the two `.abs` files; these counts are corpus inventory only and do
not assert that each image can be opened or paired by OpenJ7. `Ctp.lin` is a
65,294-byte CP1251 link catalog, not a map payload; it should be parsed only
for package/profile selection and diagnostics.

## Same-size J7 pair observations

These comparisons are byte-difference measurements, not decoded records or
semantic equivalence claims. They help choose repeatable parser-analysis
fixtures while avoiding assumptions based on a filename suffix.

| Pair in primary corpus | Size each | Changed bytes | Changed runs | SHA-256 (left / right) |
| --- | ---: | ---: | ---: | --- |
| `I203ek34.j7` / `I203EK34_f.j7` | 125,916 | 489 | 387 | `7AE2BC092244B4859B8F5925C6E2B6893ED6F05F14016D1FDD12C3539203C765` / `D2C653DB77048B5375C5E4A5D2FB89598405B02615100F2E1E3CEC78693E0F73` |
| `j7es-8cyl.j7` / `j7es-rpd.j7` | 177,721 | 25,224 | 2,407 | `BC1D3A0723F0B10BCE429B6B6B3EB44414BC0EFAAB8AA16B9F620475BC66A460` / `B47A6894DFAD8B9183B1F3A5A94B2B8674D2357A7EE0D7E689A128D25C50445B` |

The J7ES 8-cylinder and RPD descriptions are demonstrably not byte variants
that can be interchanged wholesale: equal file size coexists with extensive
content differences. Treat them as separate firmware-family fixtures. The
meaning of the `_f` suffix and the fields changed in the I203 pair are not
established by this diff.

## Same-stem BIN candidates (not yet verified pairs)

A recursive, case-insensitive basename scan of the same CTP directory found
possible `.bin` counterparts for 7/11 `.b54`, 4/4 `.b79`, 15/56 `.j5`, 2/9
`.j7`, and 6/27 `.vs5` files. No same-stem BIN was present for the sampled
`.b7`, `.j4`, `.m54`, `.m7`, or `.m76` package files. These are only filename
matches: they do not prove that the BIN and support package belong together,
that CTP accepts the pair, or that the BIN is a raw image rather than a
container. For example, same-stem `B103eq07.bin` (224,781 bytes) starts with
`SMS-SoftBschM797`, and `I203EK34.bin` (42,527 bytes) starts with
`SMS-SoftJanvar72`; these are wrappers, not raw 64-KiB code images. The two
`.j7` candidates are `I203ek34` and `I204DM52`; the latter
pair is explicitly not a positive CTPro control because the user observed the
same SD-data error on the package BIN/J7 pair. Keep it out of parser-binding
fixtures until that open failure is independently resolved. J5 candidates
must remain under a J5/Январь-5.1 profile even when their names match BINs.

## Byte-level observations (not a grammar)

The original 121-file, ten-extension support-package sample in the requested
`CTP-3.21 FULL` corpus begins with `CTM 03 01 00`. The first six bytes match
across all ten candidate
extensions. A 22-byte prefix is shared by 120/121 files; the exception is
`I204DM52.j7`, whose bytes at offsets `0x06..0x09` differ. This supports
investigating a shared container layer with variant header fields, but does
not prove that all extensions share record semantics or can be parsed by one
map decoder. Heuristic string discovery also varies: `.b79` and `.m76` yielded
no current candidate matches, while other sampled extensions yielded some.

The first 32 bytes of those 121 files were compared by extension. All 112
non-J7
files have the same observed prefix:
`43 54 4D 03 01 00 0F 51 98 04 00 00 00 00 00 00 00 00 00 00 00 00 18 C8 E4 E5 ED F2 E8 F4 E8 EA`.
Among the nine J7 files, four share that exact 32-byte prefix. Three J7ES/J7ESA
files instead have `13 65 63 75 73 79 73 74 65 6D` at offsets `0x16..0x1F`;
`j7trs_251_map_for_ctp3_21_0923.j7` has a different ten-byte sequence at the
same offsets. `I204DM52.j7` has `1A 85 A3 35` at offsets `0x06..0x09` while
matching the common prefix again from `0x0A`. The identical first-six-byte
signature and highly stable prefix across extensions are strong evidence for
a shared outer container/header family. The byte changes at `0x16..0x1F` and
`0x06..0x09` are recorded as variants only: their meaning, integrity role,
and relationship to extension/family are unknown. A common envelope does not
establish a common record grammar, calibration meaning, or address-binding
rule; each extension still requires its own positive import fixtures.

At offset `0x16`, all 121 files in this original sample also contain a
plausible one-byte-length CP1251 string. All 112 non-J7 files and five J7 files say
«Идентификационные данные» (length 24); three J7ES/J7ESA descriptions contain
`ecusystems.ru` in a 19-byte padded field; `j7trs_251_map_for_ctp3_21_0923.j7`
contains «Информация по карте» (length 19). This stable location and the
sampled text make a one-byte-length string interpretation likely, but the
field's structural role is still not proven. Importantly, the zero candidate
counts for `.b79` and `.m76` in the existing diagnostic table mean only that
the scanner's specific four-byte `03 00 00 00` text pattern was not found;
they do contain the short header string at `0x16`, which the diagnostic tool
can display with `-ShowHeaderString`. That output remains a candidate text
field, not a parsed record.

A second corpus-wide diagnostic scanned every offset for the byte pattern
`03 00 00 00`, treated the following byte as a candidate CP1251 text length,
and counted bounded strings containing Cyrillic without control characters.
Candidate counts by file ranged as follows: `.j7` 5–36, `.j5` 5–6, `.b54` 6,
`.m54` 4–6, `.b7` 2, `.b79` 0, `.m7` 2–8, `.m76` 0, `.vs5` 6, `.j4` 6.
These ranges show that the same low-level text marker is detectable in most
extensions but absent in the current `.b79` and `.m76` examples. The scan is
deliberately permissive and can match coincidental binary sequences; counts
are candidate strings, not records or map counts. In particular, the shared
marker does not justify one common parser without record-boundary fixtures.

The sampled J5 support file `j5d07t02.j5` has six candidate tag-03 text
records, each followed at the same heuristic 64-byte boundary by a tag-04
candidate, just like the inspected J7ESA sample. Its candidate map handles
include `!002-613C-30` and `!004-6064-6066`, while the J7ESA 32x32/16x16 RPM
and pressure records use different leading selectors and `-40` payload IDs.
This supports a layered parser hypothesis: some string/container mechanics
may be shared, but handle interpretation, family binding, and map semantics
must remain profile-specific. It is not proof that every `.j5` or `.j7` file
uses this record shape, and J5 behavior must not be used to fill J7ESA fields.

The existing `tools/inspect-j7.ps1` performs diagnostic string/identifier
scans and is intentionally not a complete J7/J5 parser. It does not decode
addresses or safely produce migrated calibration objects. The importer must
preserve unknown records and report unsupported fields. No format in this
matrix is currently marked as supported for editing or migration.

## Support gates

Before marking an extension as supported, record its firmware family and
version, container/header variants, record grammar, address-binding mechanism,
map shape/axis representation, storage/scaling metadata, and the known
limitations. Add local checked-in fixtures for that format, then verify import
against a matching copied BIN/profile where binding depends on firmware. J7ES,
J7ESA, J5/Январь 5.1, and other families remain separate profiles. Do not
modify source BINs or legacy files during import.
