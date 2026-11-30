# Production compare-output route

The default Makefile profile enables `CCU_OUTPUTS=1`,
`OPENJ7_SCHEDULER_ENABLE=1`, and `BOARD_J72_ES_R11_124`. Ignition mode is
selected at runtime from J7ESA option 2111 (`CODE[0x5F00].1`, `Options.5`);
these modes apply to the piston-engine profile. In the production loop,
`Fuel_Calculate()` and `Ignition_Calculate()` publish their compare deadlines;
`HAL_Schedule_Events()` arms the output events and `HAL_Compare_Service()`
services their edges.

| Logical output | C509 compare | C509 pin | R11/124 crosswalk |
| --- | --- | --- | --- |
| Injector 1 | CM2 | P4.2 | DA10 IN11/OUT11, XP1.27 |
| Injector 2 | CM1 | P4.1 | DA10 IN10/OUT10, XP1.6 |
| Injector 3 | CM0 | P4.0 | DA10 IN9/OUT9, XP1.7 |
| Injector 4 | CM3 | P4.3 | DA10 IN12/OUT12, XP1.47 |
| Ignition pair 1/4 | CM4 + CM7 | P4.4 + P4.7 | Coils 1 and 4 |
| Ignition pair 2/3 | CM5 + CM6 | P4.5 + P4.6 | Coils 2 and 3 |
| Individual coil 1 | CM4 | P4.4 | Selected by firing-order slot after phase sync |
| Individual coil 2 | CM5 | P4.5 | Selected by firing-order slot after phase sync |
| Individual coil 3 | CM6 | P4.6 | Selected by firing-order slot after phase sync |
| Individual coil 4 | CM7 | P4.7 | Selected by firing-order slot after phase sync |

When option 2111 is set, OpenJ7 selects the paired dwell map and arms the
paired outputs CM4/CM7 and CM5/CM6. When clear, it selects the individual
dwell map and arms one cylinder after phase synchronization; before phase sync
it retains a paired fallback. Injector channels CM0..CM3 are routed
independently of the ignition option. This documents the production software route;
it is not a claim that output polarity, dwell, pulse width, or the installed
board revision has been measured under electrical load. The board crosswalk
is conditional on R11/124; see `docs/janvar72-board-evidence.md`.

The `ROTARY_ENGINE=1` profile arms CM4–CM7 from crank captures. The two
rotor references are a half revolution apart. The rotary role map selects
the leads and trailing sparks, and the stock dwell map supplies charge
duration. Each scheduled compare pair holds a charge-start deadline and an
absolute spark deadline in Timer 2 ticks. [Rotary calibration](../../../README.md#двухроторный-профиль-зажигания)

Source references: `src/main.c` production loop;
`src/fuel.c` injector deadline publication;
`src/ignition.c` ignition deadline publication;
`src/hal.c` compare scheduler;
`j7es.asm` injector route around lines 4090..4162 and paired-coil routes
around lines 1075..1311. C509-L compare outputs CM0..CM7 map to P4.0..P4.7
in the Infineon manual, table 6-5.

## ROM/RAM measurement

The production build with runtime coil-mode selection occupies 65,251 /
65,536 bytes in the Intel HEX occupancy check, leaving 285 bytes. Linker
`.mem` reports 65,342 bytes in its ROM/EPROM/FLASH range; the difference is
sparse address space. XDATA is 1,744 / 3,072 bytes and the SDCC stack report
reserves 190 bytes.

The compare-event descriptor no longer stores separate channel-mask,
pin-mask, and active-level copies: C509 compare channel `n` controls `P4.n`,
so the output mask is derived from the channel number. Uninitialized event
state relies on the SDCC startup XDATA clear before `main`; `HAL_Compare_Init`
then assigns the fixed channel crosswalk. The linker CSEG decreased from
0xB6D8 to 0xB467 (625 bytes); CONST remains 0x48D5. `calibration_data.rel`
SHA-256 is unchanged across production, bench, and OLT test builds.
