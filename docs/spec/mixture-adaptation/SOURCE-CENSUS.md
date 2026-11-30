# MOD09 source census (исследовательский материал)

Нормативный текст использует MOD09 IDs и адреса. Исходные имена ниже нужны
только для воспроизводимости чтения закреплённого LGPL-3 источника; они не
являются именами OpenJ7. Source snapshot: J7ESA v0.4.9, общий код
`j7es.asm` SHA-256
`C263B35CD8E4C8437A5E67756EB8F2078AC4385232B4D9B41298C8A023411024`,
`j7es_lambda_nb.asm` SHA-256
`8A4A2CFC45A94560043095E9F095C2A9ED0D20C43D90825AFE153784AF0D92BA`,
`j7es_lambda_wb.asm` SHA-256
`2C31D20932C38FC403A8ECD268A584820A0EF4B9307393B4CADE2B6AFC85CCE7`.
No reference-BIN vector is claimed by this source census.

| Source location | Research label / source symbol | Normalized contract | Established source fact / limit |
|---|---|---|---|
| `j7es.asm:7369..7391` | `code_3B9F5`, `READ_ADC` | SPEC-mixture-001 | Code-space config bit selects request `0x56` or `0x52`; request result indexes `0x62AC`; looked-up byte is stored at `0xFF40`. Physical pin, sensor identity and scale are not proven. |
| `j7es.asm:10017..10052`, `10098..10131`, `10212..10281` | `code_4E22`, `ALF_1`, `ALF_2` | SPEC-mixture-001 | One open-loop target route combines warm-engine delta, two temperature-indexed lookups, multiply/high-byte correction, then separate target limits. Do not fold this into either feedback state machine. |
| `j7es.asm:9926, 9974..10003` | NB mode gate, `code_4DD7`, `NBL_LEARN` call | SPEC-mixture-002 | `CODE[0x5F01].3=1` jumps around this branch; the call therefore requires the fixed selector bit clear plus threshold `0x63D3`, `0xF810.0`, runtime-zone bit 2, fault/status blockers, and a further startup-state test. The status-bit producers and natural combined reachability are not established. |
| `j7es_lambda_nb.asm:1..108` | `NBL_LEARN`, first-entry/stability path | SPEC-mixture-002 | First entry captures two coordinates and clears associated counters/accumulator. Later calls compare both absolute deltas against `0x60A6`; equality counts as unstable. The stable counter saturates. |
| `j7es_lambda_nb.asm:108..329` | `NBL_LEARN`, state machine/update path | SPEC-mixture-002 | Local state, delay, temperature, signed-step, threshold-counter and mode branches are traceable. Full normalized order and unresolved facts are recorded in `CLONE_SPEC.md`; caller cadence and physical interpretation remain open. |
| `j7es_lambda_nb.asm:330..405` | `NBL_LEARN`, indexed page-cell writer (`code_A790`) | SPEC-mixture-002 | `RAM_6A` selects `XDATA[0xFD00 + index]`; zero `XDATA[0xF85F]` preserves the cell, otherwise bit 7 selects a ±1 cell step with saturation at `0x00/0xFF`. The result and index publish through `0xF88C/0xF88E`; five debugger-seeded reference-BIN cases were measured. |
| `j7es_lambda_nb.asm:411..452` | reset/inhibit path, `CLR_ADAPT_FUEL` call | SPEC-mixture-002, SPEC-adaptation-003 | Two threshold counters have distinct limits (`0x63`, `0x64`); on the qualifying branch the state is cleared and the shared page-clear helper is called. The real-world fault meaning is not assigned. |
| `j7es.asm:10284..10306` | `code_4F38`, `WBL_LEARN` dispatch | SPEC-mixture-003 | Wideband dispatcher is guarded by `CODE[0x5F01].3=1`; listed status bits provide additional blockers. The earlier narrowband branch is selected when the same fixed code bit is clear. |
| `j7es_lambda_wb.asm:1..69` | `WBL_LEARN`, delay servicing | SPEC-mixture-003 | Three fuel-correction pairs, extra-fuel delay, post-cut delay and cycle delay are processed before the update-request test. Decrement units are calls, not calibrated time. |
| `j7es_lambda_wb.asm:72..161` | `WBL_LEARN`, stability/window path | SPEC-mixture-003 | Update request is consumed; state/coordinate and temperature guards can restart the window; stable count saturates and has a calibration threshold. |
| `j7es_lambda_wb.asm:164..279` | `WBL_LEARN`, measurement/update path | SPEC-mixture-003 | `0xFF40` range, byte subtraction direction, absolute per-step limit 4, correction bounds `0x9C..0x64`, query-counter pre-decrement semantics, sensitivity comparison and delayed update are source-defined. Physical AFR scale remains unmeasured. |
| `j7es.asm:10309..10362` | `code_4F50`, `GET_3D_RAM_VALUE` caller | SPEC-adaptation-001 | First Q4 coordinate comes from throttle-like direct state or the selected pressure byte; second is transformed through `0x7208`. It optionally adds signed state, clamps, and publishes the result byte subject to a separate store guard. |
| `j7es.asm:13045..13127` | `GET_3D_RAM_VALUE` | SPEC-adaptation-001 | Row-major 16×16 page reader: integer nibbles form base offset; low nibbles form bilinear weights; result is the high byte of the 16-bit weighted sum, i.e. floor division by 256. Fractional neighbor accesses wrap in the low address byte. |
| `j7es.asm:11743..11829` | `code_566A`, `code_56AD` | SPEC-adaptation-002 | Separate writer derives the maximum of two absolute nibble deltas, scales it with `0x60A7`, adjusts the indexed byte from `0xF88C`, clamps to `0x40..0xC0`, and conditionally folds old/new difference into the signed state. Its accumulator write is additionally gated by `CODE[0x5F01].3=0`; source places it after the earlier NB/WB state-machine callsites. Five debugger-seeded Keil C509-L probes measured the local modulo fold (positive/negative delta, both byte wraps, and zero delta); natural call-path reachability remains untested. See the generated trace linked from `SPEC-adaptation-002`. |
| `j7es.asm:12374..12384` | `CLR_ADAPT_FUEL` | SPEC-adaptation-003 | The helper writes `0x80` exactly 256 times starting at `0xFD00`; this establishes a 256-byte clear, not retained-memory behavior or a general XDATA layout. |
| `j7es.asm:5324..5338` | reset/runtime clear call-site | SPEC-adaptation-003 | One shared-state branch invokes the 256-byte clear and performs an adjacent store. This static call site does not qualify normal mode transition or reset persistence. |

## Cross-module lifetime of IDATA[0x6E]

The generated direct-operand index reports 18 references to the byte: eight
reads and ten writes across the main control file and the narrowband and
wideband modules. This is one shared byte, not three mode-local variables.

| Owner/path | Source references | Byte effect |
|---|---|---|
| Main initialization | j7es.asm:5290 | Clears the accumulator. |
| Narrowband initialization | j7es_lambda_nb.asm:27 | On first state entry, clears the byte while resetting the associated adaptation window, then sets the shared initialized-state bit. This callsite is in the `CODE[0x5F01].3=0` mode branch. |
| Narrowband temperature step | j7es_lambda_nb.asm:185..194, :274, :288, :305, :312, :315 | Adds or subtracts a temperature-indexed signed step; this path tests signed limits at ±0x50 and can clamp/reinitialize through the threshold-counter path. |
| Wideband initialization | j7es_lambda_wb.asm:97..100 | If the shared initialized-state bit is clear, clears the byte and sets that state bit; this path is selected by `CODE[0x5F01].3=1`, mutually exclusive with the mainline NB callsite in one fixed image. |
| Second indexed surface writer | j7es.asm:11815..11821 | When its selector is enabled, the chosen cell is current, and `CODE[0x5F01].3=0`, adds `(old_cell - new_cell) mod 256` to the accumulator. This direct byte addition has no local ±0x50 clamp. |
| Fuel-coefficient consumer | j7es.asm:10328..10342 | When the shared adaptation-state bit is set, adds the signed accumulator to the calculated coefficient and saturates the published result at 0x0F or 0xF0. |
| Narrowband terminal clear | j7es_lambda_nb.asm:411..448 | A qualifying threshold route resets the accumulator and state bit before calling the page-clear helper. |

The two main call sites are j7es.asm:10002 for the narrowband state machine
and :10299 for the wideband state machine. Their enclosing mainline branches
select `CODE[0x5F01].3=0` and `=1`, respectively, so those state-machine calls
are mutually exclusive within a fixed code image. The later `code_566A`
fold of the old/new cell delta into the accumulator is also gated by bit 3 being
clear; the selected WB branch skips that fold. This does not suppress the
surrounding indexed table-cell update, which has separate guards. In the
selected NB branch, `NBL_LEARN` precedes the later fold in source order, but the
state/index guards for the temperature step and cell update have not been shown
jointly reachable in the reference BIN. The signed ±0x50 invariant remains
local to the NB temperature-step path, not a proved lifetime-wide bound: the
later modulo update can still move the same accumulator outside it. Natural
caller cadence and reference-BIN/build identity remain open.

The enclosing main-loop source order also has an indexed adaptation block
(`code_566A`) after speed-index and vehicle-speed diagnostic code. The NB and
WB state-machine calls are alternative early branches, but the later table
update has its own guards and is not selected solely by the NB/WB bit. Only its
fold of the old/new cell delta into `IDATA[0x6E]` is restricted to the
NB-selected value of that bit. The candidate listing's helper call at `0x42E3`
followed by an indexed-writer-shaped block near `0x4333` is consistent with
that late source block, but does not establish source/BIN build identity or
joint runtime reachability of its remaining guards.

## Предел исходного census

Этот перечень фиксирует необходимые прямые блоки по трём хешированным
файлам, но не утверждает, что закрыта вся include/macro closure или все
косвенные writers/readers. В особенности не получены reset-started BIN traces
для естественных call-sites, совместного writer order, реальных температурных
и AFR-шкал, обновления таблицы под конкурентными читателями либо полного
пути до таймера/драйвера форсунки. Любой aggregate/checksum проход по
`0xFD00..0xFEFF` анализируется как отдельный потребитель, а не как основание
изменить геометрию learned-таблицы.
