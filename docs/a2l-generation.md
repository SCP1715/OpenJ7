# OpenJ7 A2L generation

`tools/generate-a2l.ps1` converts a validated OpenJ7 calibration manifest into
an ASAP2 1.7.1 description. It emits scalar curves and two-axis maps, fixed
axis breakpoints, storage types, units, raw-to-physical scaling, record
layouts, and calibration addresses. The input manifest remains the canonical
source; generation first checks its BIN size and SHA-256 with the existing
manifest validator.

The generator requires an explicit `-AddressBase`. Manifest addresses are
BIN byte offsets, while A2L characteristics refer to ECU address-space
locations. The output address is `AddressBase + manifest address`. The base
must come from an established linker/memory map; do not guess it from a BIN
size or from unrelated firmware. The current target flash mapping has not
been verified, so generated A2L files using a synthetic base are test
artifacts, not ECU connection descriptions.

The exporter requires both manifest BIN size and SHA-256, and embeds them
together with the address base in an `OPENJ7_IMAGE` C-style comment at the top
of the A2L. This preserves compatibility with ordinary A2L parsers while
giving the OpenJ7 editor a deterministic BIN identity check.

Example:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\generate-a2l.ps1 `
  -ManifestPath .\build\calibrations.json `
  -BinPath .\build\firmware.bin `
  -OutputPath .\build\firmware.a2l `
  -AddressBase 0x8000
```

The generator currently supports manifest storage types `u8`, `i8`, `u16le`,
`u16be`, `i16le`, and `i16be`. One A2L MODULE has one global byte order, so a
manifest mixing little- and big-endian 16-bit values is rejected. The emitted
`RAT_FUNC` coefficients are inverted from the manifest's `physical = raw *
scale + offset` equation because ASAP2 defines `RAT_FUNC` in the
physical-to-internal direction. Axis breakpoints are represented as fixed
axis lists because schema v1 stores their values inline in the manifest.

This first generator intentionally does not emit XCP/CCP/KWP2000 `IF_DATA`,
flash segments, RAM variables, or a transport description. An A2L file can
describe calibration objects without defining how a measurement/calibration
tool connects to or safely writes the ECU. Those interfaces remain separate
Roadmap work and require verified target memory and protocol details.

The output includes a UTF-8 BOM for non-ASCII calibration labels. Automated
tests cover valid curve/map output, address translation, scaling, axis lists,
BIN identity mismatch, mixed-endian rejection, and identifier collisions.
The ASAM MCD-2 MC page identifies ASAP2/A2L as the calibration-description
format and lists version 1.7.1 as the current release:
[ASAM MCD-2 MC](https://www.asam.net/standards/detail/mcd-2-mc/).

The combined map-format and sidecar contract is tracked in
[`spec/calibration-formats/SPEC.md`](spec/calibration-formats/SPEC.md). That
contract keeps `-j7` and `-a2l` independent and requires both generators to
consume the same validated manifest without modifying the BIN.

## Compiler-bound C509 export

`tools/gen_a2l.py` is the Stage 3 exporter for the current SDCC C509 build. It
does not guess an address base: it resolves all calibration symbols from the
linked `.map` and `calibration_data.sym`, then checks each byte range against
the corresponding `.ihx`. Its A2L addresses therefore describe the compiled
OpenJ7 arrays, not the original J7ESA addresses in the source manifest.

The current OpenJ7 extraction manifest carries axis endpoints and source
handles, but not the linked runtime breakpoint arrays. The exporter uses
`FIX_AXIS_PAR_DIST` from the stored endpoints; non-empty runtime handles are
kept as annotations and must be treated as unresolved display approximations.
No `AXIS_PTS` objects are synthesized because those vectors are absent from
the compiled image. The result contains raw-layout record descriptions,
linear COMPU_METHODs derived from ordinary CTM conversion fields, 159 map
characteristics, 267 scalar characteristics, and scalar measurements. It is a
syntax-checkable test A2L, not a finished calibration/online-connection
description. A vendor parser and CTP 3.21 still need to accept the generated
sidecars.

Run from the repository root after the production SDCC build:

```powershell
python tools/gen_a2l.py
```

The default input is the pinned clean `.j7` in the sibling `ref` directory;
the default linker metadata and `.ihx` come from `build-iter11-clean-prod`.
Override `--template`, `--manifest`, `--link-map`, `--symbols`, `--ihx`, and
`--output` together when exporting another build.
