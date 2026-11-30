#include "openj7/int6_vector_c509.h"

#include "openj7/int6_runtime_context_c509.h"
#include "openj7/timer0_event_c509.h"

#if defined(__C51__)
#include <REG509.H>
xdata openj7_int6_runtime_context openj7_int6_live_context_c509;
volatile unsigned char xdata OPENJ7_INT6_VECTOR_STATE[4];
#define OPENJ7_VECTOR_EAL EAL
#elif defined(__SDCC_mcs51)
__xdata __at (0xFB00) openj7_int6_runtime_context
    openj7_int6_live_context_c509;
__xdata __at (0xF9F0) volatile uint8_t OPENJ7_INT6_VECTOR_STATE[4];
__sbit __at (0xAF) OPENJ7_VECTOR_EAL;
#else
#error "int6_vector_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_int6_vector_initialize_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) initial_state,
    uint16_t knock_adc_poll_budget, uint8_t hardware_5,
    uint8_t capture_window_limit)
{
    uint8_t previous_eal = (uint8_t)OPENJ7_VECTOR_EAL;
    uint8_t initialized = 0U;

    OPENJ7_VECTOR_EAL = 0U;
    if (initial_state != 0 && knock_adc_poll_budget != 0U
        && hardware_5 <= 1U && capture_window_limit != 0U
        && openj7_int6_runtime_context_init(
            &openj7_int6_live_context_c509, initial_state) != 0U
        && openj7_int6_runtime_context_configure_common_live_c509(
            &openj7_int6_live_context_c509,
            initial_state->phase_entry.previous_compare,
            0xB0U, 0U, capture_window_limit) != 0U
        && openj7_int6_runtime_context_configure_knock_adc(
            &openj7_int6_live_context_c509,
            knock_adc_poll_budget) != 0U) {
        openj7_int6_live_context_c509.state.hardware_5 = hardware_5;
        OPENJ7_INT6_VECTOR_STATE[0] = initial_state->event_slot;
        OPENJ7_INT6_VECTOR_STATE[1] = initial_state->dispatch_index;
        OPENJ7_INT6_VECTOR_STATE[2] = (uint8_t)initial_state->interval;
        OPENJ7_INT6_VECTOR_STATE[3] =
            (uint8_t)(initial_state->interval >> 8);
        openj7_timer0_event_c509_initialize();
        initialized = 1U;
    }
    OPENJ7_VECTOR_EAL = previous_eal;
    return initialized;
}

void openj7_int6_vector_dispatch_c509(void) OPENJ7_INT6_BANKED_DEF
{
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context =
        &openj7_int6_live_context_c509;
    uint8_t service_ok;

    context->state.event_slot = OPENJ7_INT6_VECTOR_STATE[0];
    context->state.dispatch_index = OPENJ7_INT6_VECTOR_STATE[1];
    context->state.interval = (uint16_t)(
        ((uint16_t)OPENJ7_INT6_VECTOR_STATE[3] << 8)
        | OPENJ7_INT6_VECTOR_STATE[2]);

    service_ok = openj7_int6_runtime_context_service_c509(context);
    if (service_ok == 0U) {
        return;
    }
    OPENJ7_INT6_VECTOR_STATE[0] = context->state.event_slot;
    OPENJ7_INT6_VECTOR_STATE[1] = context->state.dispatch_index;
    OPENJ7_INT6_VECTOR_STATE[2] = (uint8_t)context->state.interval;
    OPENJ7_INT6_VECTOR_STATE[3] = (uint8_t)(context->state.interval >> 8);
}

#if defined(__SDCC_mcs51)
void openj7_int6_vector_isr_c509(void) OPENJ7_INT6_NAKED_VECTOR
{
    __asm
        ljmp _openj7_int6_vector_entry
    __endasm;
}
#endif
