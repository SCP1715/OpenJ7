# CTP `.j7` reader/writer specification (Phase 1 scope)

## Статус разделов G3

Общий статус: **7/8 разделов locked; J7-07 принят как Tier B accepted-C,
target Phase 3**. Алгоритм checksum не установлен; обычное редактирование и
создание ordinary-CTP записей остаются fail-closed. Для проверки Stage 3
добавлен отдельный compiler-bound адресный экспорт с сохранением `Cs` как
непроверенного поля; это не гарантирует CTP-совместимость.

| ID | Раздел | Статус | Граница готовности |
| --- | --- | --- | --- |
| J7-01 | Purpose and evidence boundary | locked | Источник, область и пределы доказательств определены. |
| J7-02 | Container and entry framing | locked | CTM 3.1/1.0, границы записей, отклонение неподдерживаемых версий и безопасная передача opaque records. |
| J7-03 | Typed payloads | locked | Описаны наблюдавшиеся поля и консервативная обработка неизвестных кодов. |
| J7-04 | Axes and value conversion | locked | Подтверждён только наблюдавшийся профиль; неизвестные оси и конверсии остаются непрозрачными. |
| J7-05 | Generator behavior and safety requirements | locked | Безопасное чтение/round-trip и отказ при неподтверждённой записи заданы. |
| J7-06 | Required fixture and acceptance matrix | locked | Fixture-набор, обязательные проверки и критерии отказа перечислены; исполнение тестов относится к реализации. |
| J7-07 | Open questions blocking a complete writer | accepted-C, Tier B, Phase 3 | `Cs` меняется между записями; формула и диапазон покрытия неизвестны. Разрешён только экспериментальный Stage 3 address-only export с копированием `Cs`; его CTP-валидность не доказана. |
| J7-08 | Phase 1 source locations reviewed | locked | Рассмотренные области источника перечислены. |

Распоряжение пользователя NN3 от 2026-11-03 задаёт для J7-07 Tier B,
accepted-C, target Phase 3. В разобранном образце `j7esa_v0.4.9.j7` есть 434
записи типов 1–5 с полем `Cs`; значения различны. CtpMaps загружает и сохраняет
`Cs`, но не рассчитывает его. Это не доказывает отсутствия checksum. Phase 1
разрешает безопасное чтение и сохранение исходных байтов `Cs`. Stage 3
добавляет узкое адресное перепривязывание по linker metadata только как
экспериментальный тестовый артефакт; любые прочие изменённые/new
ordinary-CTP записи остаются запрещёнными до проверки формулы.

## J7-01 — Purpose and evidence boundary

This document records a format description for the future OpenJ7 editor
generator. It was derived during Phase 1 from the public
`cmgt/ecusystems` snapshot, master commit
`389f0364c40521904e787035dd56fe792402b14f` (2018-10-17), especially the
`CtpMaps`, `CtpMapEditor`, and `CtpToOlt` projects, and cross-checked against
their bundled `.j7` samples. The source repository is kept at
`tools/ecusystems`.

This is an implementation-derived draft, not an official CTP specification.
The normalized OpenJ7 contract and unresolved acceptance boundaries are in
[`docs/spec/calibration-formats/SPEC.md`](spec/calibration-formats/SPEC.md);
fixture hashes and source census are in that directory as well.
The source repository has no repository-wide license in the inspected
snapshot; the separate J7ESA license does not cover it. Do not copy its code
into OpenJ7. Phase 2 and Phase 3 must use this approved description and
fixtures only; reopening the reference source is reserved for the distinct
post-freeze Phase 4 similarity audit. Do not use this map-format work to infer
J7ESA firmware behavior or to assert that a descriptor address is the BIN cell
address. See [`j7-format-notes.md`](j7-format-notes.md) for the existing CTPro
address-link experiments.

## J7-02 — Container and entry framing

The files examined use the `CTM` signature. A base header is 22 bytes:

| Offset | Width | Meaning |
| ---: | ---: | --- |
| 0 | 3 | ASCII `CTM` |
| 3 | 1 | Major/profile byte |
| 4 | 1 | Minor byte |
| 5 | 1 | Reserved |
| 6 | 4 | Reserved, little-endian byte sequence |
| 10 | 12 | Reserved bytes |

Observed ordinary CTP `.j7` sample header: `CTM 03 01`. The OpenOLT map
profile is `CTM 01 00`. In the reference reader, a major/profile byte of `7`
causes an additional 35 bytes to be skipped before entries. Their meaning is
not established, no usable fixture is present, and the reference writer does
not retain them. OpenJ7 therefore accepts only `CTM 03 01` and `CTM 01 00`;
other versions, including major 7, are rejected before record parsing. This is
the supported-profile boundary, not a claim that the extension was decoded.

Entries follow in file order; no entry count is present in the inspected
layout. Each record begins with a fixed-width name, then a hierarchy level,
type, and payload length:

| Field | Encoding |
| --- | --- |
| Name | one-byte byte-count, then 64 bytes of Windows-1251 text/padding |
| Level | unsigned byte; preserves the tree nesting/order |
| Type | unsigned byte, values below |
| Payload length | unsigned 16-bit little-endian byte count |
| Payload | exactly the declared number of bytes |

All fixed strings in the inspected layout use the same length-prefix plus
fixed-capacity convention. Payload strings have field-specific capacities
(16, 32, or 255 bytes). Validate the declared byte count against capacity and
record bounds; do not reproduce the reference reader's permissive clamping.
The original CTP labels are Windows-1251, not UTF-8. Convert at the editor
boundary and preserve original bytes when possible.

Type values:

| Value | Record kind | Intended contents |
| ---: | --- | --- |
| 0 | Folder | Tree node; preserve its opaque payload and level. |
| 1 | 1D curve | X-axis descriptor plus value-storage/conversion metadata. |
| 2 | 2D surface | X and second-axis descriptors plus value-storage/conversion metadata. |
| 3 | Scalar | Single-value address/storage/conversion metadata. |
| 4 | Flags | Up to eight flag-word address/label groups and bit labels. |
| 5 | Identification | Up to eight address/length/name items. |
| Other | Unknown extension | Preserve the whole record byte-for-byte; do not discard or reinterpret. |

The map file describes calibrations and their links; the actual cell bytes are
read from or written to the associated firmware image. A `.j7` by itself is
not the calibration-value payload and the inspected records do not establish
a cryptographic identity for the BIN. Pairing and firmware-family validation
must therefore be explicit in OpenJ7.

## J7-03 — Typed payloads

All multibyte integers are little-endian. The common payload fields for scalar,
curve, and surface records are: 32-bit comparison identity; 32-bit address
field; profile-dependent opaque prefix; axis/unit/range/storage metadata as
appropriate; a 48-byte conversion block; and, in the ordinary CTP profile, a
16-bit checksum field. Preserve comparison identities across import/export;
the inspected UI treats zero and `0xFFFFFFFF` as unassigned. Its optional
manual checker fills those values using a tick-seeded pseudo-random `uint32`,
while a separate synchronization handler searches for a nonzero match. This
source snapshot does not establish a deterministic/unique serialized-ID
policy, cross-version behavior, or the incomplete handler's apply semantics;
OpenJ7 must keep its own stable identity and preserve the CTP field verbatim.

The ordinary CTP and OpenOLT payload profiles differ:

| Record family | Ordinary CTP opaque bytes before metadata | OpenOLT opaque bytes | Ordinary-only tail |
| --- | ---: | ---: | --- |
| Scalar, curve, surface | 8 | 4 | 16-bit checksum |
| Flags, identification | 8 plus a later 16-byte reserved block | 4 | 16-bit checksum |

When converting ordinary CTP records to the observed OpenOLT profile, the
serialized payload is 6 bytes shorter for scalar/curve/surface records and
22 bytes shorter for flags/identification records. The enclosing payload
length must be adjusted accordingly.

### Checksum handling evidence and writer limit

The inspected `CtpMaps` implementation treats the ordinary-profile 16-bit
tail as an opaque value: each known-record reader loads it, and its paired
writer emits the stored value unchanged. The container writer serializes the
header and records without calculating or validating a checksum. This
establishes the behavior of that reference implementation, not the checksum
rule expected by CTP itself. The checksum coverage and validity conditions
remain unknown.

OpenOLT-profile serializers return before reading or writing that ordinary
tail, so conversion to CTM 1.0 omits it; do not infer that the ordinary
checksum was verified or recalculated during conversion. Until independent
fixtures or an accepted CTPro save establish the algorithm, preserve the
original value only with the unchanged record bytes it belongs to. A new or
modified ordinary record whose checksum may cover changed metadata must fail
generation with a clear diagnostic; never fill the field with zero, copy an
unrelated record's value, or imply that a preserved stale value is valid.
Metadata-only BIN edits do not require changing the `.j7` record and should
leave its serialized bytes untouched.

Record-specific fields:

- **Scalar (type 3):** unit string (16-byte capacity), physical lower/upper
  limits as two IEEE-754 binary64 values, storage type, display precision, and
  the conversion block.
- **1D curve (type 1):** X-axis unit (32), value unit (32), X-axis source
  descriptor (255), point count, an opaque 16-bit field, X start/end, an
  opaque byte, physical lower/upper limits, another opaque byte, storage type,
  three opaque bytes, and the conversion block.
- **2D surface (type 2):** X/value/second-axis units (32 each), X and second-
  axis source descriptors (255 each), X count, opaque 16-bit field, second-
  axis count, X start/end, an opaque byte, physical lower/upper limits,
  another opaque byte, second-axis start/end, an opaque byte, storage type,
  another opaque byte, one profile/mode byte, two opaque bytes, and the
  conversion block.
- **Flags (type 4):** 32-bit comparison identity, eight 32-bit addresses,
  profile-dependent opaque prefix, eight item labels, 64 bit labels arranged
  as eight groups of eight, and ordinary-profile reserved/checksum tail.
- **Identification (type 5):** 32-bit comparison identity, a record label,
  eight 32-bit addresses, profile-dependent opaque prefix, eight byte lengths,
  eight item labels, and ordinary-profile reserved/checksum tail.

For the ordinary profile, the implementation applies XOR mask `0x28A6FBB8` to
the address field of scalar/curve/surface records. For flags and identification
records it applies the mask only to the first address slot; the other seven
slots are serialized unchanged. The OpenOLT profile skips this transform.
Treat this as an observed serialization rule that needs byte-exact fixtures;
implement it as a pure encode/decode transform so saving cannot mutate the
editor's in-memory address values.

The storage-type byte is serialized as an opaque metadata byte. The following
interpretations are the current format hypotheses; only codes 0 and 1 have
cell conversion behavior demonstrated by the inspected OpenOLT client:

| Value | Current interpretation / evidence status |
| ---: | --- |
| 0 | unsigned 8-bit; implemented by the inspected OpenOLT client |
| 1 | signed 8-bit two's complement; implemented by the inspected OpenOLT client |
| 2 | candidate: unsigned 16-bit little-endian; independent cell-layout validation required |
| 3 | candidate: signed 16-bit little-endian; independent cell-layout validation required |
| 4 | candidate: unsigned 16-bit big-endian; independent cell-layout validation required |
| 5 | candidate: signed 16-bit big-endian; independent cell-layout validation required |
| 6 | raw metadata code observed; cell width, byte order, and layout are unverified |

The `CtpMaps` serializer preserves the storage-type byte but does not establish
cell semantics. The inspected OpenOLT RAM-table path converts and updates only
one-byte types 0 and 1; other values are rejected by that client, not decoded
as multi-byte cells. Therefore the 16-bit interpretations for codes 2–5 remain
candidate metadata interpretations, not confirmed live-cell layouts. Code 6
must remain opaque: the earlier “separated-byte 16-bit” description is not
supported by the reviewed implementation and must not be treated as fact.
Preserve every unverified code unchanged and do not advertise it as
live-editable until a matching record and independently observed cell layout
establish its semantics.

## J7-04 — Axes and value conversion

Curve records have one axis; surface records have two. Each axis descriptor is
a string, with a point count and start/end values. An empty descriptor is
interpreted by the inspected OpenOLT reader as a uniform axis from start to
end, with `count` points and two-decimal rounding. Several nonempty descriptors
select firmware-specific runtime axes in that client; they are opaque lookup
keys, not inline breakpoint arrays. Keep the exact string and treat its
resolution as profile-specific. Unknown keys must remain intact and be shown
as unresolved rather than replaced with a guessed linear axis.

For the inspected `CtpMaps`/OpenOLT consumer, the serialized 16-bit `xPoints`
field is a sample count: `Entry2D` reads and writes it unchanged, axis
field is a sample count: `Entry2D` reads and writes it unchanged, and the RAM
capture buffer is initialized with exactly that many values. For an empty
axis-source key, `FirmwareManager.GetAxis` also generates exactly `count`
coordinates; named runtime-axis keys resolve through separate fixed arrays,
whose cardinality must be checked against the descriptor. `xPoints` is not an
interval count with an implicit extra sample. This consumer-level contract is
not proof that a descriptor spans every lookup byte used by a particular
firmware image. For example, the pinned startup profile has an empty-key,
32-value `.j7` record at `0x6104`, while the J7ESA reference source declares
and reads a 33-byte runtime lookup through `0x6124`; keep these extents distinct
until BIN/profile binding is proven.

The same OpenOLT client exposes the following stored-to-physical conversion
for byte storage (let `r` be the signed or unsigned raw value, `p` the physical
value, and `d`, `o2`, `i`, `s`, and `o1` the five serialized binary64
parameters, stored in that order):

- if `i == 0`: `p = (r - o1) * s / d - o2`;
- otherwise: `p = i / (r * d)`.

Its inverse is:

- if `i == 0`: `r = (p + o2) * d / s + o1`;
- otherwise: `r = i / (p * d)`.

The client rounds displayed byte values to two decimals away from zero and
clamps the inverse raw result to the selected byte storage range before
rounding. These equations are a strong implementation-derived candidate, not
yet a verified universal CTP rule. Reject invalid divisors, non-finite values,
zero denominators, and out-of-range metadata; test both directions using
ordinary CTP fixtures before using the equations to author new map records.
Keep physical limits, storage limits, precision, and conversion parameters as
separate fields.

The 48-byte conversion block is exactly five binary64 values followed by an
8-byte extension: capture identifier (1), runtime-axis category (1), palette
symmetry flag (1), and five opaque bytes. The observed category values are 0
unknown, 1 RPM/throttle, 2 RPM/fill, 3 32-point RPM, 4 coolant temperature,
5 RPM/pressure, and 6 32-point RPM/throttle. These labels come from the
OpenOLT profile and are not universal axis definitions. Preserve unknown
category/extension values.

The OpenOLT runtime resolver recognizes these descriptor strings in the
inspected implementation: `!001-613C-40` and `!002-613C-40` select an RPM
axis; `!004-6064-6066` selects a fill-related axis; `!006-7208` selects a
throttle axis; and `!004-5EF2-5EF4` selects a pressure axis. An empty string
requests a uniform axis. This is a profile-specific lookup table, not a
general `.j7` grammar. Other observed handles (including 16/32-point variants)
have distinct CTPro behavior; do not normalize or rewrite their leading tokens
without a matching fixture. The second-axis mode byte and reserved fields are
not fully understood. Preserve them byte-for-byte until a controlled
differential fixture explains them.

## J7-05 — Generator behavior and safety requirements

The eventual editor must generate two explicitly selected profiles:

1. ordinary CTP `.j7` profile (observed version `3.1`); and
2. OpenOLT CTM profile (version `1.0`, shorter opaque prefixes and no
   ordinary-profile checksum tail).

The writer must not silently change profiles, truncate labels, regenerate
unknown fields, or change comparison IDs. It must validate all lengths,
counts, finite numeric fields, supported storage types, address ranges, and
axis cardinalities before writing. Write to a new file atomically; never
overwrite the input `.j7` by default. Byte-exact identity export remains the
default safe mode. A separate OpenJ7 Stage 3 compiler-bound mode may patch only
the 4-byte calibration address from SDCC `.map/.sym` metadata and preserve the
original opaque `Cs` tail. This user-authorized mode is an experimental CTP test
artifact, not a claim that the copied `Cs` remains valid; opening and
save/reopening it in CTP 3.21 is still required. All other metadata edits and
new ordinary records remain rejected while checksum semantics are unknown.

The editor's neutral model must separate map identity/description, BIN binding,
axis source, raw storage layout, physical conversion, and OpenOLT runtime
capture metadata. A `.j7` handle/address-like token is not by itself proof of
the BIN cell base; matching and cell binding remain a separate validated
firmware-profile operation.

For the three explicitly generated OpenJ7 descriptors (firing order and two
sync-tooth scalars), the generator writes an identity integer conversion:
`d=1, o2=0, i=0, s=1, o1=0`, with a zeroed 8-byte extension. Copying the
conversion block from an arbitrary template descriptor previously scaled the
raw values: the firing-order curve used `s=1.4222`, and the crank TDC tooth
scalar used `d=4`. This fixes those displayed values only; the ordinary CTP
`Cs` tail remains unverified, so CTP acceptance is still required.

## J7-06 — Required fixture and acceptance matrix

Use immutable fixtures from the pinned snapshot and user-provided CTPro corpus:

- ordinary `.j7`: `CtpMapEditor/j7es.j7`, both J7ESA v0.4.1 metadata samples,
  `tables.j7`, and the same-basename J7ESA v0.4.9 BIN/J7 pair;
- OpenOLT profile: `OpenOltPlugins/RamTableManager/j7es_v14.4.j7` and any
  other bundled OpenOLT map fixtures;
- retain `.j5` examples as container/format cross-checks only, not as evidence
  of J7 calibration behavior.

Before declaring generation ready, require tests for: exact header/profile
identification and rejection of unsupported versions; every known record type;
byte-exact pass-through and mutation rejection for unknown records; opaque
storage-code preservation (including code 6, without assigning a cell layout);
malformed/truncated lengths; overlong CP1251
strings; address transform; byte-exact identity export; the explicit
compiler-bound address-only mode with opaque `Cs` preservation (until then,
assert rejection of other changed ordinary records);
ordinary-to-OpenOLT length differences; duplicate/unassigned identity IDs;
axis descriptors and counts; conversion forward/inverse boundaries; and
CTPro/OpenOLT opening and save/reopen behavior. Compare generated bytes against
an independently produced fixture where available. A parse/serialize
round-trip against the same implementation is necessary but not sufficient.
For 1D records, include a fixture asserting that `xPoints` controls the exact
axis and captured-value cardinalities, plus a separate firmware-profile test
where the runtime lookup extent differs; neither layer may silently resize the
other.

## J7-07 — Open questions blocking a complete writer (accepted-C, Tier B)

- What checksum algorithm and covered byte range does ordinary CTP require?
  The whole checked-out `cmgt/ecusystems` source snapshot has no `Cs`
  calculation outside the CtpMaps record serializers. `Entry1D.cs` loads/saves
  it at lines 46/66, `Entry2D.cs` at 65/102, `Entry3D.cs` at 87/130,
  `FlagsEntry.cs` at 56/87, and `IdentEntry.cs` at 51/76. CtpMapEditor and
  CtpToOlt have no `Cs` use. This establishes preservation by these serializers,
  not absence of a checksum in the unavailable CTPro writer.
- Which opaque header, record-prefix, reserved-tail, and surface-mode bytes may
  be safely initialized for new records?
- Which axis descriptor keys and BIN/profile mappings are valid for each J7
  family, and which arrays are inline, referenced, or synthesized?
- What additional CTP version variants use the 35-byte header extension?
- Do the candidate 16-bit storage interpretations match CTPro cell access?
  What, if anything, is the raw-cell layout associated with code 6?
- What exact firmware/profile logic binds a map description to an editable BIN
  table, and which integrity fields are updated after BIN edits? The observed
  OpenJ7 C509 64-KiB BIN identity fields and save-finalization tail are specified
  in the separate OpenJ7 Studio project and [`ctp-identification-ranges.md`](ctp-identification-ranges.md). This is a
  profile-specific BIN rule; it does not establish the ordinary `.j7` `Cs`
  algorithm or resolve CTP's mixed-firmware warning.

Until these are answered, the feature is a reader/round-trip workstream with a
guarded partial writer, not a universal `.j7` generator.

### Phase 1 disposition

- Status: Tier B, accepted-C by the user on 2026-11-03; target Phase 3
  (editor/generator).
- The checksum algorithm, covered range and initialization remain unknown.
  The sample and source audits do not prove checksum absence; the ECU firmware
  BIN is not the host `.j7` writer.
- Phase-1 read behavior: preserve the stored `Cs` bytes without interpreting
  them. Stage 3 adds a narrow compiler-bound address-only test export at the
  user's direction; it copies `Cs` and does not guarantee CTP acceptance. All
  general edits/new ordinary records remain fail-closed until checksum
  semantics are verified.
- The tested byte-sum/XOR/CRC candidates and OpenOLT `SWDigest` are unrelated
  evidence and do not resolve ordinary CTP `Cs`.

## J7-08 — Phase 1 source locations reviewed

- `tools/ecusystems/CtpMaps/`: container, record, and profile serializers.
- `tools/ecusystems/CtpMapEditor/`: map tree, record inspection, and save
  profile selection.
- `tools/ecusystems/CtpToOlt/`: ordinary CTP input to OpenOLT-profile output.
- `tools/ecusystems/OpenOLT/Firmware/` and
  `tools/ecusystems/OpenOltPlugins/RamTableManager/`: axis resolution,
  conversion and online capture behavior, used only to understand the
  associated map metadata.
- Exact `xPoints` consumer path: `CtpMaps/DataTypes/Entry2D.cs`,
  `OpenOLT/Firmware/FirmwareManager.cs`, and
  `OpenOltPlugins/RamTableManager/CaptureManager.cs`.
