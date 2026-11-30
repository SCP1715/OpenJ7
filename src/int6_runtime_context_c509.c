#include "openj7/int6_runtime_context_c509.h"

#include "openj7/int6_event_runtime_c509.h"
#include "openj7/int6_cc1_capture_c509.h"
#include "openj7/int6_common_state_c509.h"
#include "openj7/int6_ignition_slot_c509.h"
#include "openj7/int6_phase_recovery_c509.h"
#include "openj7/c509_idata_symbols.h"
#include "openj7/timer0_event_c509.h"

#if defined(__C51__)
#include <REG509.H>
#elif defined(__SDCC_mcs51)
__sfr __at (0xC6) CCL3;
__sfr __at (0xC7) CCH3;
__sfr __at (0x88) TCON;
#else
#error "int6_runtime_context_c509 requires Keil C51 or SDCC MCS-51"
#endif

#if defined(__C51__)
static volatile unsigned char idata *const runtime_idata =
    (volatile unsigned char idata *)0U;
sbit OPENJ7_P1_2 = P1 ^ 2;
#else
static volatile __idata uint8_t *const runtime_idata =
    (volatile __idata uint8_t *)0U;
__sbit __at (0x92) OPENJ7_P1_2;
#endif

static void read_live_common_state(
    OPENJ7_XDATA_POINTER(openj7_int6_common_state) common_state)
    OPENJ7_INT6_BANKED_DEF
{
    common_state->ram_30 = runtime_idata[0x30U];
    common_state->ram_31 = runtime_idata[0x31U];
    common_state->ram_32 = runtime_idata[0x32U];
    common_state->ram_33 = runtime_idata[0x33U];
    common_state->ram_34 = runtime_idata[0x34U];
    common_state->ram_35 = runtime_idata[0x35U];
    common_state->ram_3C = runtime_idata[0x3CU];
    common_state->ram_3D = runtime_idata[0x3DU];
    common_state->ram_3E = runtime_idata[0x3EU];
    common_state->ram_3F = runtime_idata[0x3FU];
    common_state->ram_40 = runtime_idata[0x40U];
    common_state->ram_41 = runtime_idata[0x41U];
    common_state->ram_56 = runtime_idata[0x56U];
    common_state->ram_7F = runtime_idata[0x7FU];
    common_state->timer_control = TCON;
}

uint8_t openj7_int6_runtime_context_configure_common_live_c509(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    uint16_t capture_previous_compare, uint8_t ring_pointer,
    uint8_t capture_window_index, uint8_t capture_window_limit)
    OPENJ7_INT6_BANKED_DEF
{
    if (context == 0 || context->pending != 0U
        || context->common_configured != 0U
        || ring_pointer < 0xB0U || ring_pointer >= 0xBEU
        || (ring_pointer & 1U) != 0U || capture_window_limit == 0U) {
        return 0U;
    }

    read_live_common_state(&context->common_state);
    context->common_state.flags_26 = runtime_idata[0x26U];
    context->common_state.flags_28 = OPENJ7_INT6_FLAGS_BYTE;
    context->capture_previous_compare = capture_previous_compare;
    context->ring_pointer = ring_pointer;
    context->capture_window_index = capture_window_index;
    context->capture_window_limit = capture_window_limit;
    context->common_configured = 1U;
    return 1U;
}

uint8_t openj7_int6_runtime_context_refresh_live_c509(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    uint8_t hardware_5) OPENJ7_INT6_BANKED_DEF
{
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_input) input;
    OPENJ7_XDATA_POINTER(openj7_int6_common_state) common_state;

    if (context == 0 || context->pending != 0U || hardware_5 > 1U
        || context->common_configured == 0U) {
        return 0U;
    }

    input = &context->state;
    common_state = &context->common_state;
    input->phase_entry.phase = runtime_idata[0x05U];
    input->rotation_counter = runtime_idata[0x40U];
    input->flags_22 = runtime_idata[0x22U];
    input->flags_25 = runtime_idata[0x25U];
    input->phase_entry.flags_26 = runtime_idata[0x26U];
    input->flags_27 = runtime_idata[0x27U];
    input->hardware_5 = hardware_5;
    input->port1 = OPENJ7_P1_2;
    input->output_mode = runtime_idata[0x90U];
    input->flag_2a_2 = (uint8_t)(runtime_idata[0x2AU] & 0x04U);
    input->flag_68 = runtime_idata[0x68U];
    common_state->flags_26 = input->phase_entry.flags_26;
    common_state->flags_28 = OPENJ7_INT6_FLAGS_BYTE;
    read_live_common_state(common_state);
    return 1U;
}

uint8_t openj7_int6_runtime_context_service_c509(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DEF
{
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) volatile saved_context =
        context;
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_result) volatile result;

    if (saved_context == 0 || saved_context->knock_adc_poll_budget == 0U) {
        return 0U;
    }
    if (saved_context->pending != 0U ||
        saved_context->common_configured == 0U ||
        saved_context->state.hardware_5 > 1U) {
        return 0U;
    }

    /* Inline the hot refresh path to save a hardware-stack return address. */
    saved_context->state.phase_entry.phase = runtime_idata[0x05U];
    saved_context->state.rotation_counter = runtime_idata[0x40U];
    saved_context->state.flags_22 = runtime_idata[0x22U];
    saved_context->state.flags_25 = runtime_idata[0x25U];
    saved_context->state.phase_entry.flags_26 = runtime_idata[0x26U];
    saved_context->state.flags_27 = runtime_idata[0x27U];
    saved_context->state.port1 = OPENJ7_P1_2;
    saved_context->state.output_mode = runtime_idata[0x90U];
    saved_context->state.flag_2a_2 =
        (uint8_t)(runtime_idata[0x2AU] & 0x04U);
    saved_context->state.flag_68 = runtime_idata[0x68U];
    saved_context->common_state.flags_26 =
        saved_context->state.phase_entry.flags_26;
    saved_context->common_state.flags_28 = OPENJ7_INT6_FLAGS_BYTE;
    read_live_common_state(&saved_context->common_state);

    saved_context->knock_adc_timed_out = 0U;

    saved_context->current_compare =
        (uint16_t)(((uint16_t)CCH3 << 8) | CCL3);
    if (openj7_int6_runtime_context_build(saved_context) == 0U) {
        return 0U;
    }

    result = &saved_context->pending_result;
    if (result->phase.transition == OPENJ7_INT6_PHASE_TRANSITION_RESYNC
        && result->counter.route == OPENJ7_INT6_EVENT_ROUTE_INVALID) {
        openj7_int6_phase_state phase_state;

        phase_state.phase = result->phase.decision.entry.phase;
        phase_state.flags_26 = result->phase.flags_26;
        phase_state.compare_enable = 0U;
        phase_state.port4_latch = 0U;
        if (openj7_int6_recover_phase_c509(&phase_state) == 0U) {
            openj7_int6_runtime_context_discard(saved_context);
            return 0U;
        }
        result->phase.decision.entry.phase = phase_state.phase;
        result->phase.flags_26 = phase_state.flags_26;
    } else if (result->counter.route != OPENJ7_INT6_EVENT_ROUTE_INVALID) {
        if (openj7_int6_event_runtime_apply_prefix_c509(result,
                saved_context->state.interval) == 0U) {
            openj7_int6_runtime_context_discard(saved_context);
            return 0U;
        }
    }

    if (saved_context->has_common_state != 0U) {
        if (openj7_int6_common_state_step_c509(
                &saved_context->pending_common_input,
                &saved_context->pending_common_result) == 0U) {
            openj7_int6_runtime_context_discard(saved_context);
            return 0U;
        }
        if (saved_context->has_capture != 0U
            && openj7_int6_cc1_capture_apply_c509(
                &saved_context->pending_capture) == 0U) {
            openj7_int6_runtime_context_discard(saved_context);
            return 0U;
        }
    }

    if (result->counter.route == OPENJ7_INT6_EVENT_ROUTE_SCHEDULE) {
        if (result->counter.dispatch_index == 8U
            && openj7_int6_ignition_slot_apply_c509(8U) == 0U) {
            openj7_int6_runtime_context_discard(saved_context);
            return 0U;
        }
        if (openj7_int6_event_route_c509_dispatch(
                result->counter.dispatch_index,
                saved_context->knock_adc_poll_budget, 0)
            == OPENJ7_INT6_ROUTE_ERROR) {
            /* ADC timeout must not suppress the remaining ignition schedule. */
            saved_context->knock_adc_timed_out = 1U;
        }
        if (openj7_int6_ignition_slot_read_scheduler_inputs_c509(
                (OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_input))
                    &saved_context->pending_input) == 0U
            || openj7_int6_runtime_context_schedule(saved_context) == 0U
            || openj7_int6_event_runtime_apply_schedule_c509(result) == 0U) {
            openj7_int6_runtime_context_discard(saved_context);
            return 0U;
        }
    }

    if (openj7_int6_runtime_context_commit(saved_context) == 0U) {
        openj7_int6_runtime_context_discard(saved_context);
        return 0U;
    }
    return 1U;
}
