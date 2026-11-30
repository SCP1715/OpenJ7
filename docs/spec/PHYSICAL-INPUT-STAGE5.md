# Stage 5 — Physical Input and Hardware Qualification

This register separates physical and board-level qualification from the
software-only Stage 4 bench and source-defined digital contracts in Stage 2.
These are not unresolved software algorithms: firmware behavior is specified
at its observable digital boundary. No voltage, timing, pin function, or
mechanical effect is inferred where the source and pinned `.j7` profile do not
define it.

| Scope | SPEC references | Deferred physical evidence |
|---|---|---|
| Analog sensor transfer | `sensors/SPEC.md`: `SPEC-sensors-005`, `010`, `011`, `013`; `diagnostics/SPEC.md`: `SPEC-diagnostics-027`; `load-fuel/SPEC.md`: `SPEC-load-013`; `injection-ignition/SPEC.md`: `SPEC-ign-005` | Sensor voltage/pressure/temperature transfer functions, tolerances, calibration provenance, and physical units not represented by the pinned source/profile. Digital ADC bytes, thresholds, and integer transformations remain in Stage 2. |
| Crank/ignition hardware correspondence | `crank-sync/SPEC.md`: `SPEC-crank-003`, `004`; `injection-ignition/SPEC.md`: `SPEC-inj-003..004`, `SPEC-ign-005` | Actual active compare bank/RMAP and electrical event/coil correspondence for a particular ECU/BIN/board combination; physical crank waveform and event timing under a running engine. |
| UART and diagnostic ingress | `diagnostics/SPEC.md`: `SPEC-diagnostics-001..013`; `reset-and-startup/SPEC.md`: `SPEC-reset-005`, `007`, `032` | Real baud/clock tolerance, electrical waveform, board-specific pin routing, external tester session, and measured timeout/re-arm latency. Source-defined receive state machines and reset-started simulator evidence remain documented in Stage 2. |
| Reset and periodic timing | `reset-and-startup/SPEC.md`: `SPEC-reset-003`, `005`, `007`, `017`, `018`, `027`, `032`; `sensors/SPEC.md`: `SPEC-sensors-005` | Engine-off/stop stimulus on the installed ECU, real oscillator/timer cadence, physical interrupt latency, and naturally occurring foreground/ISR interleavings. Source ordering and conditional branch semantics remain normative. |
| Output and actuator response | `output-drivers/SPEC.md`: `SPEC-output-003`; `reset-and-startup/SPEC.md`: `SPEC-reset-011`, `030`, `036` | Board/netlist-to-pin identity where not source-defined, output voltage/current under load, relay/valve motion, and external harness response. Digital port-latch and scheduler state are not treated as physical actuation. |
| Calibration scale | `ram-calibration/SPEC.md`; `load-fuel/SPEC.md`; `injection-ignition/SPEC.md` | Physical interpretation and units of raw calibration bytes where `.j7` metadata and consumer arithmetic do not provide a consistent engineering scale. The `0x9074` metadata mismatch is explicitly recorded in `load-fuel/SPEC.md`; its observed Q8 multiplier role is not reinterpreted as mass. |

## Exit evidence

Each row requires a named board/BIN profile and reproducible physical
measurement or an authoritative hardware/calibration document. Until then,
Stage 2 contracts stop at the stated digital input/output boundary. Stage 4
Keil/OLT results do not replace these physical measurements. This file does
not claim those future Stage 5 checks have been performed.
