#include "openj7/int6_runtime_context.h"

uint8_t openj7_int6_runtime_context_init(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) initial_state)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t index;

    if (context == 0 || initial_state == 0) {
        return 0U;
    }

    for (index = 0U; index < sizeof(context->state); ++index) {
        ((OPENJ7_XDATA_POINTER(uint8_t))&context->state)[index] =
            ((OPENJ7_XDATA_CONST_POINTER(uint8_t))initial_state)[index];
    }
    context->pending = 0U;
    context->common_configured = 0U;
    context->has_common_state = 0U;
    context->has_capture = 0U;
    context->has_capture_window = 0U;
    context->knock_adc_poll_budget = 0U;
    context->knock_adc_timed_out = 0U;
    return 1U;
}

uint8_t openj7_int6_runtime_context_configure_common(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_common_state) initial_state,
    uint16_t capture_previous_compare, uint8_t ring_pointer,
    uint8_t capture_window_index, uint8_t capture_window_limit)
    OPENJ7_INT6_BANKED_DEF
{
    if (context == 0 || initial_state == 0 || context->pending != 0U
        || ring_pointer < 0xB0U || ring_pointer >= 0xBEU
        || (ring_pointer & 1U) != 0U || capture_window_limit == 0U) {
        return 0U;
    }

    context->common_state = *initial_state;
    context->capture_previous_compare = capture_previous_compare;
    context->ring_pointer = ring_pointer;
    context->capture_window_index = capture_window_index;
    context->capture_window_limit = capture_window_limit;
    context->common_configured = 1U;
    return 1U;
}

uint8_t openj7_int6_runtime_context_configure_knock_adc(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    uint16_t poll_budget) OPENJ7_INT6_BANKED_DEF
{
    if (context == 0 || context->pending != 0U || poll_budget == 0U) {
        return 0U;
    }
    context->knock_adc_poll_budget = poll_budget;
    context->knock_adc_timed_out = 0U;
    return 1U;
}

uint8_t openj7_int6_runtime_context_build(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DEF
{
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) volatile saved_context =
        context;
    OPENJ7_XDATA_POINTER(openj7_int6_event_counter_result) volatile counter;

    if (saved_context == 0 || saved_context->pending != 0U) {
        return 0U;
    }

    saved_context->has_common_state = 0U;
    saved_context->has_capture = 0U;
    saved_context->has_capture_window = 0U;
    saved_context->pending_input = saved_context->state;
    saved_context->pending_input.phase_entry.current_compare =
        saved_context->current_compare;

    /* Inline event_runtime_prepare to keep the 8051 call stack shallow. */
    saved_context->pending_result.has_ccu_plan = 0U;
    saved_context->pending_result.counter.route =
        OPENJ7_INT6_EVENT_ROUTE_INVALID;
    if (openj7_int6_phase_step(&saved_context->pending_input.phase_entry,
            saved_context->pending_input.interval,
            saved_context->pending_input.flags_25,
            saved_context->pending_input.flags_27,
            &saved_context->pending_result.phase) == 0U) {
        return 0U;
    }
    if (openj7_int6_event_counter_follow_phase(
            &saved_context->pending_result.phase,
            saved_context->pending_input.event_slot,
            saved_context->pending_input.dispatch_index,
            saved_context->pending_input.rotation_counter,
            &saved_context->pending_result.counter) != 0U
        && saved_context->pending_result.counter.route
            == OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT
        && openj7_int6_event_counter_reset_input(
            saved_context->pending_input.hardware_5,
            saved_context->pending_input.port1,
            saved_context->pending_input.flags_22,
            saved_context->pending_result.phase.flags_26,
            saved_context->pending_result.counter.rotation_counter,
            &saved_context->pending_result.counter) == 0U) {
        return 0U;
    }

    if (saved_context->pending_result.phase.transition
            == OPENJ7_INT6_PHASE_TRANSITION_UNMODELED
        || saved_context->pending_result.phase.transition
            == OPENJ7_INT6_PHASE_TRANSITION_INVALID) {
        return 0U;
    }

    if (saved_context->pending_result.counter.route
        == OPENJ7_INT6_EVENT_ROUTE_SCHEDULE) {
        counter = &saved_context->pending_result.counter;

        if (saved_context->common_configured == 0U) {
            return 0U;
        }
        saved_context->pending_common_input = saved_context->common_state;
        saved_context->pending_common_input.r5 =
            (uint8_t)(saved_context->state.interval >> 8);
        saved_context->pending_common_input.r7 = counter->dispatch_index;
        saved_context->pending_common_input.flags_26 = counter->flags_26;
        if (openj7_int6_common_state_step(
                &saved_context->pending_common_input,
                &saved_context->pending_common_result) == 0U) {
            return 0U;
        }
        saved_context->has_common_state = 1U;

        if (saved_context->pending_common_result.r7 == 0U) {
            if ((saved_context->pending_common_result.flags_26 & 0x04U)
                != 0U) {
                if (openj7_int6_cc1_capture_plan(0U,
                        saved_context->pending_common_result.flags_26,
                        saved_context->current_compare,
                        saved_context->capture_previous_compare,
                        saved_context->ring_pointer,
                        &saved_context->pending_capture)
                    == 0U) {
                    saved_context->has_common_state = 0U;
                    return 0U;
                }
                saved_context->has_capture = 1U;
                saved_context->pending_common_result.flags_28 |= 0x40U;
            }

            if (openj7_int6_capture_window_step(
                    (uint8_t)saved_context->current_compare,
                    (uint8_t)(saved_context->current_compare >> 8),
                    saved_context->pending_common_result.flags_26,
                    saved_context->capture_window_index,
                    saved_context->capture_window_limit,
                    &saved_context->pending_window) == 0U) {
                saved_context->has_common_state = 0U;
                saved_context->has_capture = 0U;
                return 0U;
            }
            saved_context->has_capture_window = 1U;
        }
    }

    saved_context->pending = 1U;
    return 1U;
}

uint8_t openj7_int6_runtime_context_schedule(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DEF
{
    if (context == 0 || context->pending == 0U) {
        return 0U;
    }
    return openj7_int6_event_runtime_schedule(&context->pending_input,
        &context->pending_result);
}

uint8_t openj7_int6_runtime_context_commit(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DEF
{
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_result) result;

    if (context == 0 || context->pending == 0U) {
        return 0U;
    }

    result = &context->pending_result;
    context->state.phase_entry.previous_compare =
        result->phase.previous_compare;
    context->state.phase_entry.phase = result->phase.decision.entry.phase;
    context->state.phase_entry.flags_26 = result->phase.flags_26;
    context->state.flags_25 = result->phase.flags_25;
    context->state.flags_27 = result->phase.flags_27;

    if (result->counter.route != OPENJ7_INT6_EVENT_ROUTE_INVALID) {
        context->state.phase_entry.phase = result->counter.phase;
        context->state.event_slot = result->counter.event_slot;
        context->state.dispatch_index = result->counter.dispatch_index;
        context->state.rotation_counter = result->counter.rotation_counter;
        context->state.flags_22 = result->counter.flags_22;
        context->state.flags_25 = result->counter.flags_25;
        context->state.phase_entry.flags_26 = result->counter.flags_26;
        context->state.flags_27 = result->counter.flags_27;
    }

    if (context->has_common_state != 0U) {
        context->common_state = context->pending_common_result;
        context->state.phase_entry.flags_26 =
            context->pending_common_result.flags_26;
    }
    if (context->has_capture != 0U) {
        context->ring_pointer = context->pending_capture.ring_pointer;
    }
    if (context->has_capture_window != 0U) {
        context->capture_previous_compare =
            context->pending_window.previous_compare_low
            | ((uint16_t)context->pending_window.previous_compare_high << 8);
        context->common_state.flags_26 = context->pending_window.flags_26;
        context->capture_window_index = context->pending_window.window_index;
        context->state.phase_entry.flags_26 = context->pending_window.flags_26;
    }

    context->pending = 0U;
    context->has_common_state = 0U;
    context->has_capture = 0U;
    context->has_capture_window = 0U;
    return 1U;
}

void openj7_int6_runtime_context_discard(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DEF
{
    if (context != 0) {
        context->pending = 0U;
        context->has_common_state = 0U;
        context->has_capture = 0U;
        context->has_capture_window = 0U;
    }
}
