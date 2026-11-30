# OpenJ7 crank trigger synchronization model

`src/crank_trigger.c` contains a hardware-independent, host-testable
missing-tooth synchronization primitive. It accepts timestamps from a
free-running 16-bit timer; timestamp units are chosen by the future hardware
adapter. Unsigned subtraction handles one timer wrap between consecutive
edges. The caller must guarantee that no more than one timer wrap occurs
between edges.

The profile declares the nominal wheel slot count, missing-tooth count, and a
minimum missing-gap ratio in Q8.8. The measured nominal tooth interval is
updated with a quarter-step filter from non-gap edges. A long interval starts a
candidate reference; synchronization is acquired only when another long
interval follows after exactly `slots_per_revolution - missing_teeth` edge
events. The module reports acquisition, stable synchronization, invalid zero
intervals, and loss of synchronization.

After synchronization, `openj7_crank_trigger_get_tooth_slot()` reports the
nominal wheel slot associated with the latest accepted edge. Slot zero is
defined here as the first physical tooth after the missing-tooth gap; following
physical teeth advance the slot, while the next long gap returns it to zero.
This is only a wheel-relative index and does not define crank angle, TDC, or an
ignition/injection reference point.

Tests synthesize 60-2 and 36-1 interval trains, including 16-bit timer wrap,
slight speed change, invalid profiles, and missing-reference loss. A separate
`crank_n_plus_one` model supports N evenly spaced normal teeth plus an extra
tooth halfway between two normal teeth. It bootstraps the normal interval,
using the upper median of its first four intervals to tolerate one long
idle-gap sample or the pair of half-period samples around the split tooth,
requires a correctly spaced extra-tooth cycle
before sync, reports slots only
at normal-tooth edges, and drops sync when the expected count is wrong. Its
slot accessor explicitly reports `NO_SLOT` on the intervening extra-tooth
edge, avoiding reuse of the previous normal-tooth index. Its
36+1 host tests cover timer wrap, a small speed change, a skipped normal edge,
zero intervals, capture beginning at the split interval, and Q8.8 threshold
arithmetic with a large timer interval. A short interval is less than 192/256
of the tracked normal period; a normal interval longer than 320/256 is treated
as an invalid long edge and loses sync. These are fixed initial software
limits, not calibrated sensor tolerances.

These are algorithm tests only: they do not validate sensor polarity, edge
selection, electrical conditioning, real acceleration behavior, reference-to-
TDC angle, cam phase, RPD triggers, or ignition/injector scheduling. No output
control is connected to these modules. Those details require the applicable
Январь 7.2 board schematic, engine-specific trigger definition, and bench
waveform measurements before being used by a target.

In the inspected `J72_ES_R11_124` netlist, C509 pin 92 (`P3.2`/INT0) has no
connected net. The J7ESA INT0 vector is therefore not sufficient evidence to
wire either this reference ECU's crank input or the new host decoder to INT0.
See [`janvar72-board-evidence.md`](janvar72-board-evidence.md); resolve the
physical board revision and conditioned signal path before hardware capture
is implemented.
