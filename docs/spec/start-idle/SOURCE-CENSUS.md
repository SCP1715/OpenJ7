# MOD08 source census (исследовательский материал)

Нормативный текст использует `MOD08_*` identifiers и аппаратные адреса, а не
firmware labels. Static findings were cross-checked against pinned
`source/j7es.asm` SHA-256
`C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024` and the
RAM declaration file in the same source snapshot. No MOD08 BIN vector is
claimed by this census.

| Блок | Наблюдаемый источник | Контракт | Статический факт / предел |
|---|---|---|---|
| Start fuel selection | `j7es.asm`, участок `0x1DFF..0x1F53`, продолжение `0x20C5..0x224F` | `SPEC-start-001` | Gates `.6/.5` have `RESET_0` set/clear sites; bit `.1` has initialization and RPM-threshold writers. `TWAT` comes from ADC channel 4 via `CODE[0x6104]` or range fallback `CODE[0x7EF7]`; `F887:F888` use the exact `/5` quotient and remainder×51 encoding, `F8AF=min(RPM,31)`, and `F89E` is a saturating event counter. With both `.6/.5` set, the `0x710B` small-feed path applies RPM `0x7132`, throttle `0x7A77`, then coolant correction ID 13 at `0x8C00` using `TWAT_RT`; `MUL_R0R1_B` implements `floor(value*factor/256)`. The `0x7179` large-feed replacement path at `code_1F56` has no ID 13 read. Both lookup routes converge on the common fixed-point path to `FF51:FF52`, `F841:F842`, and compare scheduling. Physical units/profile-specific runtime selection are not inferred. |
| Start exit | `j7es.asm`, участок `0x4536..0x4593`; override handlers `code_E6B5`, `code_E2D3` | `SPEC-start-002` | Gate `IDATA[0x2A].3` is set by reset reinitialization at `0x4369`. While set, internal `RPM_XX` (`direct[0x53]`) is compared unsigned with `.j7` *Обороты полного выхода из режима пуска* (`CODE[0x8A99 + TWAT_RT]`): equality/greater clears bits `.3/.1` and skips table loads; below it, bit `.1` becomes the strict result `RPM_XX < .j7 Обороты начала выхода из режима пуска` (`CODE[0x605A]`), and `XDATA[0xF872]` clears for equality/greater than that fixed threshold. Below the coolant threshold, `DEV_FLAGS` (`direct[0x7A]`) bit 2 is an override marker for `UOZXX_1` (`direct[0x62]`) set/cleared by `code_E6B5`; when clear, `.j7 УОЗ на пуске` (`CODE[0x71A0]`) is loaded. Bit 5 similarly marks the `USSM` (`direct[0x64]`) override set/cleared by `code_E2D3`; when clear, `.j7 Положение РХХ при пуске` (`CODE[0x6AA1]`) is loaded. These are runtime override latches, not `.j7` configuration checkboxes; no physical scale is inferred. |
| Runtime ignition override command | `j7es.asm` listing `0xDAF8..0xDB02`, handler `code_E6B5` at `0xDBC1..0xDBED` | `SPEC-start-002` | Parent dispatch selects `R4=0x4A`. `R3=0` clears `DEV_FLAGS.2` and returns `UOZXX_1`; `R3=1` reads it without mutation; `R3=7` loads the selected `XDATA[0xF706/0xF707]` byte, sets the marker, writes `UOZXX_1`, and returns it. Other selectors set carry; parent failure route supplies status `0x25`. OpenJ7 maps this state contract onto extended command `0x30/0x4A`; the external source transport and meaning of the selector `RAM_2F.7` are not claimed as identical. |
| Reset phase seed | `j7es.asm:5080..5084` | MOD06 `SPEC-inj-004` | `CODE[0x6061]` is copied to `XDATA[0xFF47]` unconditionally in this initialization block. |
| Later phase refresh | `j7es.asm:8295..8302` | MOD06 `SPEC-inj-004` | Direct bit `0x7A.1` set skips the copy; clear performs it. The source alias `DEV_FLAGS` is not used in normative prose. |
| Target caller and regulation | `j7es.asm`, program address `0x4B24..0x4B77` | `SPEC-idle-001..002` | Target min/cap/offset choice precedes four-byte partial-state clear and regulator call; adaptation follows only if `CODE[0x5F00].0` is clear. |
| Adaptation window | Pinned `j7es.asm`; normalized arithmetic is cross-referenced in `CLONE_SPEC.md` | `SPEC-idle-003` | Reset predicates, saturating delay, 128-sample sum, exact equality at count `0x80`, post-count early-return edge, truncated average and table/output gates are source-derived. Natural cadence and units remain unknown. |
| Stepper output | `j7es.asm`, block corresponding to `0x077E..0x0838` | `SPEC-idle-004` | Target/current compare, alternate route, countdown, bounded difference, tracker and P6 two-phase update are identified. Board load is only a candidate mapping. |
| Target surface | `j7es.asm`, routine near `0xAC11..0xAD09` and caller near `0x4CFA` | `SPEC-idle-001` | Surface `0x9E5C`, throttle transform, coolant correction, cap and target publication gate are linked. A separate reconstructed caller at `0x38D6` is not assumed equivalent. |

## Граница свидетельств

For both start rows, the previously listed missing coordinate, gate, threshold,
and table-path producers are now source-mapped. The downstream digital consumer
for start fuel is linked. This census does not claim a reset-started
reference-BIN trace of every profile, calibrated physical units, or board-level
output behavior. Exact calibration labels are cross-referenced from the pinned
`.j7`; the `DEV_FLAGS` bits above are runtime override markers, not editor
checkboxes.
