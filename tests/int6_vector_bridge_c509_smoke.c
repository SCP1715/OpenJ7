#include "openj7/int6_vector_c509.h"
#include "openj7/int6_runtime_context_c509.h"
#include "openj7/knock_window_c509.h"
#include "openj7/timer0_event_c509.h"

#if !defined(__SDCC_mcs51)
#error "This bridge smoke test requires SDCC MCS-51"
#endif

__sfr __at (0x81) TEST_SP;
__sfr __at (0x88) TEST_TCON;
__sfr __at (0xC6) TEST_CCL3;
__sfr __at (0xC7) TEST_CCH3;

__xdata __at (0xFA00) volatile uint8_t test_result[9];
static __xdata openj7_int6_event_runtime_input initial_state;
static __idata uint8_t *const idata_bytes = (uint8_t __idata *)0;

static void invoke_int6_vector(void)
{
    __asm
        lcall 0x006b
    __endasm;
}

uint8_t openj7_int6_runtime_context_init(
    __xdata openj7_int6_runtime_context *context,
    __xdata const openj7_int6_event_runtime_input *state) __using(3)
{
    context->state.interval = state->interval;
    context->state.event_slot = state->event_slot;
    context->state.dispatch_index = state->dispatch_index;
    context->state.hardware_5 = state->hardware_5;
    context->pending = 0U;
    context->common_configured = 0U;
    context->knock_adc_poll_budget = 0U;
    return 1U;
}

uint8_t openj7_int6_runtime_context_configure_common_live_c509(
    __xdata openj7_int6_runtime_context *context,
    uint16_t previous_compare, uint8_t ring_pointer,
    uint8_t window_index, uint8_t window_limit) __using(3)
{
    (void)context;
    (void)previous_compare;
    (void)ring_pointer;
    (void)window_index;
    return (uint8_t)(window_limit != 0U);
}

uint8_t openj7_int6_runtime_context_configure_knock_adc(
    __xdata openj7_int6_runtime_context *context,
    uint16_t poll_budget) __using(3)
{
    context->knock_adc_poll_budget = poll_budget;
    return (uint8_t)(poll_budget != 0U);
}

uint8_t openj7_int6_runtime_context_service_c509(
    __xdata openj7_int6_runtime_context *context) __using(3)
{
    test_result[1] = (uint8_t)context->state.interval;
    test_result[2] = (uint8_t)(context->state.interval >> 8);
    test_result[3] = context->state.event_slot;
    test_result[4] = context->state.dispatch_index;
    context->state.event_slot++;
    context->state.dispatch_index = 0x1BU;
    return 1U;
}

void openj7_timer0_event_c509_initialize(void)
{
}

uint8_t openj7_knock_window_initialize_code_c509(uint8_t table_index)
{
    (void)table_index;
    return 1U;
}

void main(void)
{
    uint8_t initialized;

    initial_state.interval = 1U;
    initial_state.event_slot = 0U;
    initial_state.dispatch_index = 0U;
    initial_state.hardware_5 = 0U;
    idata_bytes[0x1EU] = 0x38U;
    idata_bytes[0x1FU] = 0U;
    idata_bytes[0x55U] = 0U;
    TEST_CCL3 = 0U;
    TEST_CCH3 = 0U;
    initialized = openj7_int6_vector_initialize_c509(&initial_state,
        1U, 0U, 1U);
    test_result[0] = initialized;

    idata_bytes[0x1CU] = 0x64U;
    idata_bytes[0x1DU] = 0U;
    idata_bytes[0x1EU] = 0x38U;
    idata_bytes[0x1FU] = 0U;
    invoke_int6_vector();
    test_result[5] = idata_bytes[0x1CU];
    test_result[6] = idata_bytes[0x1DU];
    test_result[7] = idata_bytes[0x1EU];
    test_result[8] = idata_bytes[0x1FU];
}
