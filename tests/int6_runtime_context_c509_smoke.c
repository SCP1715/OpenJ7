#include "openj7/c509_idata_symbols.h"
#include "openj7/int6_runtime_context_c509.h"
#include "openj7/timer0_event_c509.h"

__sfr __at (0x81) SP;
__sfr __at (0x88) TCON;
__sfr __at (0xC6) CCL3;
__sfr __at (0xC7) CCH3;
__sfr __at (0xD8) ADCON0;
__sfr __at (0xD9) ADDATH;
__sfr __at (0xDA) ADDATL;
__sfr __at (0xDC) ADCON1;
__sbit __at (0x95) P1_5;

static __xdata openj7_int6_runtime_context runtime_context;
static __xdata openj7_int6_event_runtime_input initial_input;
static __xdata openj7_int6_common_state common_seed;
__xdata __at (0xF400) volatile uint8_t smoke_result[15];

static uint8_t __idata *const idata_bytes = (uint8_t __idata *)0;

void main(void)
{
    uint8_t index;
    uint8_t stack_start = SP;
    uint8_t stack_highwater = SP;

    /* Preserve the return address and compiler prologue already on stack. */
    for (index = (uint8_t)(stack_start + 1U); index != 0U; ++index) {
        idata_bytes[index] = 0xA5U;
    }
    for (index = 0U; index < 8U; ++index) {
        idata_bytes[(uint8_t)(0x10U + index)] = 0xFFU;
    }
    OPENJ7_INT6_FLAGS_BYTE = 0x80U;
    idata_bytes[0x4CU] = 6U;
    idata_bytes[0x72U] = 7U;
    idata_bytes[0x4DU] = 0x40U;

    initial_input.phase_entry.previous_compare = 0U;
    initial_input.phase_entry.phase = 0U;
    initial_input.phase_entry.phase_gate_active = 1U;
    initial_input.interval = 100U;
    initial_input.event_slot = 5U;
    initial_input.event_indices[0] = 0xFFU;
    initial_input.event_indices[1] = 0xFFU;
    initial_input.event_indices[2] = 0xFFU;
    initial_input.event_indices[3] = 0xFFU;
    initial_input.output_mode = 3U;
    initial_input.flag_68 = 1U;
    initial_input.base_count = 0x1000U;
    initial_input.event_interval = 0x0200U;

    CCL3 = 100U;
    CCH3 = 0U;
    ADCON0 = 0U;
    ADDATH = 0x50U;
    ADDATL = 0xFFU;
    ADCON1 = 0U;
    P1_5 = 0U;

    smoke_result[0] = openj7_int6_runtime_context_init(&runtime_context,
        &initial_input);
    smoke_result[1] = openj7_int6_runtime_context_configure_common(
        &runtime_context, &common_seed, 0U, 0xB0U, 0U, 4U);
    smoke_result[2] = openj7_int6_runtime_context_configure_knock_adc(
        &runtime_context, 0x0100U);

    /* Measure the service call independently of setup-time stack use. */
    stack_start = SP;
    stack_highwater = SP;
    for (index = (uint8_t)(stack_start + 1U); index != 0U; ++index) {
        idata_bytes[index] = 0xA5U;
    }
    smoke_result[3] = openj7_int6_runtime_context_service_c509(
        &runtime_context);
    smoke_result[4] = runtime_context.knock_adc_timed_out;
    smoke_result[5] = OPENJ7_INT6_FLAGS_BYTE;
    smoke_result[6] = runtime_context.state.event_slot;
    smoke_result[7] = runtime_context.state.dispatch_index;
    smoke_result[8] = P1_5;
    smoke_result[9] = ADCON1;

    for (index = (uint8_t)(stack_start + 1U); index != 0U; ++index) {
        if (idata_bytes[index] != 0xA5U) {
            stack_highwater = index;
        }
    }
    smoke_result[10] = stack_highwater;
    smoke_result[11] = SP;
    smoke_result[12] = ADDATH;
    smoke_result[13] = ADDATL;
    smoke_result[14] = TCON;
}
