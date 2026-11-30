#include "openj7/c509_idata_symbols.h"
#include "openj7/int6_runtime_context_c509.h"
#include "openj7/int6_vector_c509.h"
#include "openj7/timer0_event_c509.h"

#if !defined(__SDCC_mcs51)
#error "This full-vector runtime smoke requires SDCC MCS-51"
#endif

__sfr __at (0x81) TEST_SP;
__sfr __at (0x88) TEST_TCON;
__sfr __at (0xC6) TEST_CCL3;
__sfr __at (0xC7) TEST_CCH3;
__sfr __at (0xD8) TEST_ADCON0;
__sfr __at (0xD9) TEST_ADDATH;
__sfr __at (0xDA) TEST_ADDATL;
__sfr __at (0xDC) TEST_ADCON1;

__xdata __at (0xFA00) volatile uint8_t smoke_result[16];
extern volatile __xdata uint8_t OPENJ7_INT6_VECTOR_STATE[4];
static __xdata openj7_int6_event_runtime_input initial_state;
static __idata uint8_t *const idata_bytes = (uint8_t __idata *)0;

static void invoke_int6_vector(void)
{
    __asm
        push 0xD0
        mov 0xD0, #0x18
        mov r4, #0x64
        mov r5, #0x00
        mov r6, #0x05
        mov r7, #0x00
        mov 0xD0, #0x00
        lcall 0x006b
        pop 0xD0
    __endasm;
}

void main(void)
{
    uint8_t index;
    uint8_t stack_start = (uint8_t)(TEST_SP + 1U);
    uint8_t stack_highwater = TEST_SP;
    uint8_t initialized;

    for (index = 0U; index < 8U; ++index) {
        idata_bytes[(uint8_t)(0x10U + index)] =
            (index & 1U) == 0U ? 0xFFU : 0U;
    }
    idata_bytes[0x05U] = 0U;
    idata_bytes[0x22U] = 0U;
    idata_bytes[0x25U] = 0U;
    idata_bytes[0x26U] = 0U;
    idata_bytes[0x27U] = 0U;
    idata_bytes[0x2AU] = 0U;
    idata_bytes[0x30U] = 0U;
    idata_bytes[0x31U] = 0U;
    idata_bytes[0x32U] = 0U;
    idata_bytes[0x33U] = 0U;
    idata_bytes[0x34U] = 0U;
    idata_bytes[0x35U] = 0U;
    idata_bytes[0x3CU] = 0U;
    idata_bytes[0x3DU] = 0U;
    idata_bytes[0x3EU] = 0U;
    idata_bytes[0x3FU] = 0U;
    idata_bytes[0x40U] = 0U;
    idata_bytes[0x41U] = 0U;
    idata_bytes[0x4CU] = 6U;
    idata_bytes[0x4DU] = 0x40U;
    idata_bytes[0x56U] = 0U;
    idata_bytes[0x68U] = 0U;
    idata_bytes[0x7FU] = 0U;
    idata_bytes[0x90U] = 3U;
    idata_bytes[0x72U] = 7U;
    idata_bytes[0x1CU] = 0x64U;
    idata_bytes[0x1DU] = 0U;
    idata_bytes[0x1EU] = 0x05U;
    idata_bytes[0x1FU] = 0U;
    OPENJ7_INT6_FLAGS_BYTE = 0x80U;

    initial_state.phase_entry.previous_compare = 0U;
    initial_state.phase_entry.phase = 0U;
    initial_state.phase_entry.flags_26 = 0U;
    initial_state.phase_entry.phase_gate_active = 1U;
    initial_state.interval = 100U;
    initial_state.event_slot = 0x05U;
    initial_state.dispatch_index = 0U;
    initial_state.rotation_counter = 0U;
    initial_state.flags_22 = 0U;
    initial_state.flags_25 = 0U;
    initial_state.flags_27 = 0U;
    initial_state.hardware_5 = 0U;
    initial_state.port1 = 0U;
    initial_state.output_mode = 3U;
    initial_state.option_0d_5 = 0U;
    initial_state.flag_2a_2 = 0U;
    initial_state.flag_68 = 1U;
    initial_state.base_count = 0x1000U;
    initial_state.event_interval = 0x0200U;
    for (index = 0U; index < 4U; ++index) {
        initial_state.event_indices[index] = 0xFFU;
        initial_state.event_fractions[index] = 0U;
    }

    TEST_CCL3 = 100U;
    TEST_CCH3 = 0U;
    TEST_ADCON0 = 0U;
    TEST_ADDATH = 0x50U;
    TEST_ADDATL = 0U;
    TEST_ADCON1 = 0U;
    TEST_TCON = 0U;
    initialized = openj7_int6_vector_initialize_c509(&initial_state,
        0x0100U, 0U, 1U);
    (void)openj7_timer0_event_c509_set_indices(6U, 7U);

    for (index = stack_start; index != 0U; ++index) {
        idata_bytes[index] = 0xA5U;
    }
    invoke_int6_vector();
    for (index = stack_start; index != 0U; ++index) {
        if (idata_bytes[index] != 0xA5U) {
            stack_highwater = index;
        }
    }

    smoke_result[0] = (uint8_t)(initialized != 0U
        && openj7_int6_live_context_c509.state.event_slot == 0x06U
        && openj7_int6_live_context_c509.state.dispatch_index == 0x06U
        && OPENJ7_INT6_VECTOR_STATE[0] == 0x06U
        && OPENJ7_INT6_VECTOR_STATE[1] == 0x06U);
    smoke_result[1] = stack_highwater;
    smoke_result[2] = TEST_SP;
    smoke_result[3] = OPENJ7_INT6_VECTOR_STATE[0];
    smoke_result[4] = OPENJ7_INT6_VECTOR_STATE[1];
    smoke_result[5] = openj7_int6_live_context_c509.pending_result.phase
        .transition;
    smoke_result[6] = openj7_int6_live_context_c509.pending_result.counter
        .route;
    smoke_result[7] = openj7_int6_live_context_c509.pending_result.has_ccu_plan;
    smoke_result[8] = openj7_int6_live_context_c509.pending_result.counter
        .dispatch_index;
    smoke_result[9] = openj7_int6_live_context_c509.pending;
    smoke_result[10] = openj7_int6_live_context_c509.common_configured;
    smoke_result[11] = openj7_int6_live_context_c509.has_common_state;
    smoke_result[12] = openj7_int6_live_context_c509.knock_adc_timed_out;
    smoke_result[13] = (uint8_t)openj7_int6_live_context_c509.current_compare;
    smoke_result[14] = openj7_int6_live_context_c509.state.phase_entry.phase;
    smoke_result[15] = (uint8_t)openj7_int6_live_context_c509.state
        .phase_entry.previous_compare;
}
