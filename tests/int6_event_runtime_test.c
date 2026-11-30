#include "openj7/int6_event_runtime.h"

#include <assert.h>

int main(void)
{
    openj7_int6_event_runtime_input input = {0};
    openj7_int6_event_runtime_result result;
    openj7_int6_ignition_slot_result ignition_slot = {0};

    input.phase_entry.current_compare = 100U;
    input.phase_entry.previous_compare = 0U;
    input.phase_entry.phase = 0U;
    input.phase_entry.flags_26 = 0U;
    input.phase_entry.phase_gate_active = 1U;
    input.interval = 100U;
    input.event_slot = 0x38U;
    input.event_indices[0] = 0x1BU;
    input.event_indices[1] = 0xFFU;
    input.event_indices[2] = 0xFFU;
    input.event_indices[3] = 0xFFU;
    input.event_fractions[0] = 0x80U;
    input.output_mode = 3U;
    input.flag_68 = 1U;
    input.base_count = 0x1000U;
    input.event_interval = 0x0200U;

    assert(openj7_int6_event_runtime_step(&input, &result) != 0U);
    assert(result.phase.transition == OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE);
    assert(result.phase.decision.entry.phase == 1U);
    assert(result.counter.route == OPENJ7_INT6_EVENT_ROUTE_SCHEDULE);
    assert(result.counter.event_slot == 0x39U);
    assert(result.counter.dispatch_index == 0x1BU);
    assert(result.has_ccu_plan != 0U);
    assert(result.ccu_plan.action_count == 1U);
    assert(result.ccu_plan.actions[0].write_count == 1U);
    assert(result.ccu_plan.actions[0].writes[0].channel == 4U);
    assert(result.ccu_plan.actions[0].writes[0].compare_value == 0x1200U);
    assert(result.ccu_plan.actions[0].port4_clear_mask == 0x10U);

    input.event_indices[0] = 0xFFU;
    assert(openj7_int6_event_runtime_prepare(&input, &result) != 0U);
    assert(result.counter.dispatch_index == 0x1BU);
    assert(result.has_ccu_plan == 0U);
    assert(openj7_int6_event_runtime_schedule(&input, &result) != 0U);
    assert(result.has_ccu_plan != 0U);
    assert(result.ccu_plan.action_count == 0U);
    input.event_indices[0] = 0x1BU;
    assert(openj7_int6_event_runtime_schedule(&input, &result) != 0U);
    assert(result.ccu_plan.action_count == 1U);

    input.phase_entry.current_compare = 100U;
    input.phase_entry.previous_compare = 0U;
    input.phase_entry.phase = 0U;
    input.phase_entry.shared_path_active = 0U;
    input.event_slot = 7U;
    input.event_indices[0] = 0xFFU;
    input.event_indices[1] = 0xFFU;
    input.event_indices[2] = 0xFFU;
    input.event_indices[3] = 0xFFU;
    assert(openj7_int6_event_runtime_prepare(&input, &result) != 0U);
    assert(result.counter.dispatch_index == 8U);
    ignition_slot.lookup_performed = 1U;
    ignition_slot.destination_base = 0x10U;
    ignition_slot.ignition_values[0] = 8U;
    ignition_slot.ignition_values[1] = 0x80U;
    ignition_slot.ignition_values[2] = 0x1BU;
    ignition_slot.ignition_values[3] = 0x40U;
    assert(openj7_int6_event_runtime_apply_ignition_slot(&input,
        &ignition_slot) != 0U);
    assert(openj7_int6_event_runtime_schedule(&input, &result) != 0U);
    assert(result.ccu_plan.action_count == 1U);
    assert(result.ccu_plan.actions[0].writes[0].channel == 4U);
    assert(result.ccu_plan.actions[0].writes[0].compare_value == 0x1200U);

    ignition_slot.destination_base = 0x13U;
    assert(openj7_int6_event_runtime_apply_ignition_slot(&input,
        &ignition_slot) == 0U);

    input.phase_entry.shared_path_active = 1U;
    input.event_slot = 0x10U;
    input.dispatch_index = 0U;
    assert(openj7_int6_event_runtime_step(&input, &result) != 0U);
    assert(result.phase.transition == OPENJ7_INT6_PHASE_TRANSITION_SHARED);
    assert(result.counter.route == OPENJ7_INT6_EVENT_ROUTE_SCHEDULE);
    assert(result.counter.event_slot == 0x11U);
    assert(result.has_ccu_plan != 0U);
    assert(result.ccu_plan.action_count == 0U);

    input.phase_entry.shared_path_active = 0U;
    input.phase_entry.phase_gate_active = 0U;
    assert(openj7_int6_event_runtime_step(&input, &result) != 0U);
    assert(result.phase.transition == OPENJ7_INT6_PHASE_TRANSITION_RESYNC);
    assert(result.counter.route == OPENJ7_INT6_EVENT_ROUTE_INVALID);
    assert(result.has_ccu_plan == 0U);

    assert(openj7_int6_event_runtime_step(0, &result) == 0U);
    assert(openj7_int6_event_runtime_step(&input, 0) == 0U);
    return 0;
}
