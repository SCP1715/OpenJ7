#include "openj7/int6_runtime_context.h"

#include <stdio.h>

int main(void)
{
    openj7_int6_runtime_context context = {0};
    openj7_int6_runtime_context capture_context = {0};
    openj7_int6_event_runtime_input initial = {0};
    openj7_int6_event_runtime_input capture_initial = {0};
    openj7_int6_common_state common_initial = {0};

    initial.phase_entry.previous_compare = 0U;
    initial.phase_entry.phase = 0U;
    initial.phase_entry.phase_gate_active = 1U;
    initial.interval = 100U;
    initial.event_slot = 0x38U;
    initial.event_indices[0] = 0x1BU;
    initial.event_indices[1] = 0xFFU;
    initial.event_indices[2] = 0xFFU;
    initial.event_indices[3] = 0xFFU;
    initial.event_fractions[0] = 0x80U;
    initial.output_mode = 3U;
    initial.flag_68 = 1U;
    initial.base_count = 0x1000U;
    initial.event_interval = 0x0200U;

    context.knock_adc_poll_budget = 0x0200U;
    context.knock_adc_timed_out = 1U;
    context.has_capture = 1U;
    context.has_capture_window = 1U;
    if (openj7_int6_runtime_context_init(0, &initial) != 0U
        || openj7_int6_runtime_context_init(&context, 0) != 0U
        || openj7_int6_runtime_context_init(&context, &initial) == 0U
        || context.knock_adc_poll_budget != 0U
        || context.knock_adc_timed_out != 0U
        || context.has_capture != 0U
        || context.has_capture_window != 0U) {
        fputs("INT6 runtime context initialization failed\n", stderr);
        return 1;
    }
    if (openj7_int6_runtime_context_configure_common(&context,
            &common_initial, 0U, 0xB0U, 0U, 1U) == 0U) {
        fputs("INT6 common runtime context configuration failed\n", stderr);
        return 1;
    }
    if (openj7_int6_runtime_context_configure_knock_adc(0, 1U) != 0U
        || openj7_int6_runtime_context_configure_knock_adc(&context, 0U) != 0U
        || openj7_int6_runtime_context_configure_knock_adc(&context,
            0x0100U) == 0U
        || context.knock_adc_poll_budget != 0x0100U) {
        fputs("INT6 knock ADC timeout configuration failed\n", stderr);
        return 1;
    }

    context.current_compare = 100U;
    if (openj7_int6_runtime_context_build(&context) == 0U
        || context.pending_result.has_ccu_plan != 0U
        || openj7_int6_runtime_context_schedule(0) != 0U
        || openj7_int6_runtime_context_schedule(&context) == 0U
        || context.pending == 0U
        || context.pending_result.has_ccu_plan == 0U
        || context.pending_result.counter.event_slot != 0x39U
        || context.state.phase_entry.previous_compare != 0U
        || context.state.event_slot != 0x38U) {
        fputs("INT6 pending transition was not isolated from state\n", stderr);
        return 1;
    }
    if (openj7_int6_runtime_context_configure_knock_adc(&context, 1U) != 0U) {
        fputs("INT6 knock ADC configuration changed while pending\n", stderr);
        return 1;
    }
    context.current_compare = 101U;
    if (openj7_int6_runtime_context_build(&context) != 0U) {
        fputs("INT6 pending context accepted a second transition\n", stderr);
        return 1;
    }

    if (openj7_int6_runtime_context_commit(&context) == 0U
        || context.pending != 0U
        || context.state.phase_entry.previous_compare != 100U
        || context.state.phase_entry.phase != 1U
        || context.state.event_slot != 0x39U
        || context.state.dispatch_index != 0x1BU) {
        fputs("INT6 runtime transition commit failed\n", stderr);
        return 1;
    }

    context.state.phase_entry.phase = 3U;
    context.state.phase_entry.previous_compare = 100U;
    context.state.event_slot = 0x37U;
    context.current_compare = 350U;
    if (openj7_int6_runtime_context_build(&context) == 0U
        || openj7_int6_runtime_context_schedule(&context) == 0U
        || context.pending_result.phase.transition
            != OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_INIT
        || context.pending_result.counter.route
            != OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        || context.pending_result.counter.event_slot != 0U
        || openj7_int6_runtime_context_commit(&context) == 0U
        || context.state.phase_entry.phase != 0U
        || context.state.event_slot != 0U
        || context.state.dispatch_index != 0U) {
        fputs("INT6 phase-four input reset was not committed\n", stderr);
        return 1;
    }

    context.state.phase_entry.phase = 4U;
    context.state.phase_entry.previous_compare = 100U;
    context.state.flags_27 = 0U;
    context.state.event_slot = 0x3AU;
    context.current_compare = 160U;
    if (openj7_int6_runtime_context_build(&context) == 0U
        || context.pending_result.counter.route
            != OPENJ7_INT6_EVENT_ROUTE_INVALID
        || context.pending_result.phase.transition
            != OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE
        || openj7_int6_runtime_context_commit(&context) == 0U
        || context.state.flags_27 != 0x04U
        || context.state.phase_entry.previous_compare != 100U) {
        fputs("INT6 tracking-only transition commit failed\n", stderr);
        return 1;
    }

    context.current_compare = 100U;
    if (openj7_int6_runtime_context_build(&context) == 0U) {
        fputs("INT6 runtime transition discard failed\n", stderr);
        return 1;
    }
    openj7_int6_runtime_context_discard(&context);
    if (context.pending != 0U
        || openj7_int6_runtime_context_commit(&context) != 0U) {
        fputs("INT6 discarded transition remained committable\n", stderr);
        return 1;
    }

    capture_initial.phase_entry.previous_compare = 100U;
    capture_initial.phase_entry.flags_26 = 0x04U;
    capture_initial.phase_entry.phase_gate_active = 1U;
    capture_initial.interval = 0x0100U;
    capture_initial.event_slot = 0x1DU;
    if (openj7_int6_runtime_context_init(&capture_context,
            &capture_initial) == 0U
        || openj7_int6_runtime_context_configure_common(&capture_context,
            &common_initial, 150U, 0xB0U, 0U, 4U) == 0U) {
        fputs("INT6 capture context setup failed\n", stderr);
        return 1;
    }
    capture_context.current_compare = 200U;
    if (openj7_int6_runtime_context_build(&capture_context) == 0U
        || openj7_int6_runtime_context_schedule(&capture_context) == 0U
        || capture_context.pending_result.counter.dispatch_index != 0U
        || capture_context.has_common_state == 0U
        || capture_context.has_capture == 0U
        || capture_context.pending_capture.compare_delta != 50U
        || capture_context.pending_capture.ring_address != 0xF9DFU
        || capture_context.has_capture_window == 0U
        || openj7_int6_runtime_context_commit(&capture_context) == 0U
        || capture_context.ring_pointer != 0xB2U
        || capture_context.capture_previous_compare != 200U
        || capture_context.capture_window_index != 1U) {
        fprintf(stderr, "INT6 common/capture/window composition failed: "
            "pending=%u route=%u dispatch=%u common=%u capture=%u "
            "delta=%u ring=%04X window=%u ptr=%02X previous=%04X "
            "index=%u\n", capture_context.pending,
            capture_context.pending_result.counter.route,
            capture_context.pending_result.counter.dispatch_index,
            capture_context.has_common_state, capture_context.has_capture,
            capture_context.pending_capture.compare_delta,
            capture_context.pending_capture.ring_address,
            capture_context.has_capture_window, capture_context.ring_pointer,
            capture_context.capture_previous_compare,
            capture_context.capture_window_index);
        return 1;
    }

    puts("INT6 persistent runtime context tests passed");
    return 0;
}
