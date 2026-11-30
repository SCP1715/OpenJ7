#include "openj7/int6_event_runtime.h"

uint8_t openj7_int6_event_runtime_prepare(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) volatile
        saved_input = input;
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_result) volatile
        saved_result = result;

    if (saved_input == 0 || saved_result == 0) {
        return 0U;
    }

    saved_result->has_ccu_plan = 0U;
    saved_result->counter.route = OPENJ7_INT6_EVENT_ROUTE_INVALID;
    if (openj7_int6_phase_step(&saved_input->phase_entry,
            saved_input->interval, saved_input->flags_25,
            saved_input->flags_27, &saved_result->phase) == 0U) {
        return 0U;
    }

    if (openj7_int6_event_counter_follow_phase(&saved_result->phase,
            saved_input->event_slot, saved_input->dispatch_index,
            saved_input->rotation_counter, &saved_result->counter) == 0U) {
        return 1U;
    }

    if (saved_result->counter.route == OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT) {
        if (openj7_int6_event_counter_reset_input(saved_input->hardware_5,
                saved_input->port1, saved_input->flags_22,
                saved_result->phase.flags_26,
                saved_result->counter.rotation_counter,
                &saved_result->counter) == 0U) {
            return 0U;
        }
    }

    return 1U;
}

uint8_t openj7_int6_event_runtime_schedule(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    if (input == 0 || result == 0) {
        return 0U;
    }

    result->has_ccu_plan = 0U;
    if (result->counter.route != OPENJ7_INT6_EVENT_ROUTE_SCHEDULE) {
        return 1U;
    }

    if (openj7_ccu_event_plan_build(result->counter.dispatch_index,
            input->event_indices, input->output_mode, input->option_0d_5,
            input->flag_2a_2, input->flag_68, input->base_count,
            input->event_interval, input->event_fractions,
            &result->ccu_plan) == 0U) {
        return 0U;
    }
    result->has_ccu_plan = 1U;
    return 1U;
}

uint8_t openj7_int6_event_runtime_apply_ignition_slot(
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_input) input,
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_ignition_slot_result) slot)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t first_index;

    if (input == 0 || slot == 0 || slot->lookup_performed == 0U) {
        return 0U;
    }
    if (slot->destination_base == 0x10U) {
        first_index = 0U;
    } else if (slot->destination_base == 0x14U) {
        first_index = 2U;
    } else {
        return 0U;
    }

    input->event_indices[first_index] = slot->ignition_values[0];
    input->event_fractions[first_index] = slot->ignition_values[1];
    input->event_indices[(uint8_t)(first_index + 1U)] =
        slot->ignition_values[2];
    input->event_fractions[(uint8_t)(first_index + 1U)] =
        slot->ignition_values[3];
    return 1U;
}

uint8_t openj7_int6_event_runtime_step(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    if (openj7_int6_event_runtime_prepare(input, result) == 0U) {
        return 0U;
    }
    return openj7_int6_event_runtime_schedule(input, result);
}
