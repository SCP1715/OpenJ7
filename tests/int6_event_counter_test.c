#include "openj7/int6_event_counter.h"

#include <stdio.h>

static int expect(openj7_int6_event_mode mode, uint8_t slot,
    uint8_t rotation, uint8_t phase, uint8_t flags_25, uint8_t flags_26,
    uint8_t flags_27, openj7_int6_event_route route, uint8_t next_slot,
    uint8_t dispatch, uint8_t next_rotation, uint8_t next_phase,
    uint8_t next_flags_25, uint8_t next_flags_26, uint8_t next_flags_27,
    uint8_t ccen_clear, uint8_t ccen_set, uint8_t p1_set,
    uint8_t clear_ircon, uint8_t add_interval)
{
    openj7_int6_event_counter_result result = {0};

    if (openj7_int6_event_counter_step(mode, slot, 0xA5U, rotation, phase,
            flags_25, flags_26, flags_27, &result) == 0U
        || result.route != route || result.event_slot != next_slot
        || result.dispatch_index != dispatch
        || result.rotation_counter != next_rotation
        || result.phase != next_phase || result.flags_25 != next_flags_25
        || result.flags_26 != next_flags_26 || result.flags_27 != next_flags_27
        || result.compare_enable_clear_mask != ccen_clear
        || result.compare_enable_set_mask != ccen_set
        || result.port1_set_mask != p1_set
        || result.clear_ircon0_5 != clear_ircon
        || result.add_interval_to_compare != add_interval) {
        fprintf(stderr,
            "event counter mismatch: mode=%u slot=%02X route=%u "
            "next=%02X/%02X flags=%02X/%02X/%02X\n",
            (unsigned int)mode, (unsigned int)slot,
            (unsigned int)result.route, (unsigned int)result.event_slot,
            (unsigned int)result.dispatch_index,
            (unsigned int)result.flags_25, (unsigned int)result.flags_26,
            (unsigned int)result.flags_27);
        return 0;
    }
    return 1;
}

int main(void)
{
    openj7_int6_event_counter_result event_result;
    openj7_int6_phase_entry phase_entry = {160U, 10U, 4U, 0U, 0U, 1U};
    openj7_int6_phase_machine_result phase_result;

    if (openj7_int6_event_counter_step(OPENJ7_INT6_EVENT_MODE_COMPARE,
            0U, 0U, 0U, 0U, 0U, 0U, 0U, 0) != 0U) {
        fputs("null event-counter result was accepted\n", stderr);
        return 1;
    }

    if (openj7_int6_event_counter_reset_input(0U, 0U, 0x00U,
            0x00U, 0U, &event_result) == 0U
        || event_result.rotation_counter != 0U
        || (event_result.flags_26 & 0x40U) == 0U) {
        fputs("hardware-absent reset-input branch mismatch\n", stderr);
        return 1;
    }
    if (openj7_int6_event_counter_reset_input(1U, 0x04U, 0x00U,
            0x01U, 2U, &event_result) == 0U
        || (event_result.flags_22 & 0x10U) == 0U
        || (event_result.flags_26 & 0x01U) == 0U
        || event_result.rotation_counter != 2U) {
        fputs("matching input-polarity branch mismatch\n", stderr);
        return 1;
    }
    if (openj7_int6_event_counter_reset_input(1U, 0x00U, 0x10U,
            0x01U, 3U, &event_result) == 0U
        || (event_result.flags_22 & 0x10U) != 0U
        || (event_result.flags_26 & 0x01U) != 0U
        || event_result.rotation_counter != 0U
        || (event_result.flags_26 & 0x40U) == 0U) {
        fputs("input-polarity mismatch branch mismatch\n", stderr);
        return 1;
    }

    if (!expect(OPENJ7_INT6_EVENT_MODE_COMPARE, 0x1DU, 2U, 3U,
            0U, 0U, 0xA5U, OPENJ7_INT6_EVENT_ROUTE_SCHEDULE,
            0x1EU, 0U, 3U, 3U, 0U, 0U, 0xA3U,
            0U, 0U, 0U, 0U, 0U)
        || !expect(OPENJ7_INT6_EVENT_MODE_COMPARE, 0x1EU, 1U, 3U,
            0U, 0U, 0U, OPENJ7_INT6_EVENT_ROUTE_SCHEDULE,
            0x1FU, 1U, 1U, 3U, 0U, 0U, 0U,
            0U, 0U, 0U, 0U, 0U)
        || !expect(OPENJ7_INT6_EVENT_MODE_COMPARE, 0x37U, 1U, 3U,
            0U, 0U, 0U, OPENJ7_INT6_EVENT_ROUTE_SCHEDULE,
            0x38U, 0x1AU, 1U, 3U, 0U, 0U, 0U,
            0U, 0U, 0U, 0U, 0U)) {
        return 1;
    }

    if (!expect(OPENJ7_INT6_EVENT_MODE_COMPARE, 0x38U, 1U, 4U,
            0U, 0U, 0x04U, OPENJ7_INT6_EVENT_ROUTE_SCHEDULE,
            0x39U, 0x1BU, 1U, 4U, 0U, 0U, 0x0AU,
            0xC0U, 0x80U, 0x08U, 1U, 1U)
        || !expect(OPENJ7_INT6_EVENT_MODE_COMPARE, 0x3BU, 0U, 4U,
            0U, 0U, 0x06U, OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT,
            0U, 0U, 0U, 4U, 0U, 0U, 0x02U,
            0U, 0U, 0U, 0U, 0U)
        || !expect(OPENJ7_INT6_EVENT_MODE_COMPARE, 0x39U, 0U, 4U,
            0x11U, 0x0CU, 0x00U, OPENJ7_INT6_EVENT_ROUTE_RESYNC,
            0x39U, 0xA5U, 0U, 0U, 0x15U, 0x20U, 0x00U,
            0xF0U, 0xF0U, 0U, 0U, 0U)) {
        return 1;
    }

    if (!expect(OPENJ7_INT6_EVENT_MODE_SHARED, 0x39U, 2U, 1U,
            0U, 0U, 0x08U, OPENJ7_INT6_EVENT_ROUTE_SCHEDULE,
            0x3AU, 0x1CU, 2U, 1U, 0U, 0U, 0x08U,
            0U, 0U, 0U, 1U, 1U)
        || !expect(OPENJ7_INT6_EVENT_MODE_SHARED, 0x38U, 2U, 1U,
            0U, 0U, 0x08U, OPENJ7_INT6_EVENT_ROUTE_SCHEDULE,
            0x39U, 0x1DU, 2U, 1U, 0U, 0U, 0x00U,
            0xC0U, 0x40U, 0U, 0U, 0U)
        || !expect(OPENJ7_INT6_EVENT_MODE_PHASE_FOUR_INIT, 0x38U, 3U, 4U,
            0x12U, 0x24U, 0x48U, OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT,
            0U, 0U, 3U, 4U, 0x12U, 0x24U, 0x48U,
            0U, 0U, 0U, 0U, 0U)) {
        return 1;
    }

    if (openj7_int6_phase_step(&phase_entry, 100U, 0U, 0x04U,
            &phase_result) == 0U
        || phase_result.transition
            != OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_COMPARE
        || openj7_int6_event_counter_follow_phase(&phase_result, 0x38U,
            0U, 1U, &event_result) == 0U
        || event_result.route != OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        || event_result.event_slot != 0x39U
        || event_result.dispatch_index != 0x1BU
        || event_result.flags_27 != 0x0AU) {
        fputs("phase-four compare route did not reach event counter\n",
            stderr);
        return 1;
    }

    phase_entry.current_compare = 1U;
    phase_entry.previous_compare = 0xFFFFU;
    phase_entry.phase = 0U;
    phase_entry.flags_26 = 0x0CU;
    if (openj7_int6_phase_step(&phase_entry, 100U, 0U, 0U,
            &phase_result) == 0U
        || phase_result.transition != OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE
        || phase_result.decision.entry.path != OPENJ7_INT6_PHASE_PATH_ADVANCE
        || openj7_int6_event_counter_follow_phase(&phase_result, 0x38U,
            0U, 0U, &event_result) == 0U
        || event_result.route != OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        || event_result.event_slot != 0x39U
        || event_result.dispatch_index != 0x1BU
        || event_result.compare_enable_clear_mask != 0xC0U
        || event_result.compare_enable_set_mask != 0x80U
        || event_result.port1_set_mask != 0x08U
        || event_result.clear_ircon0_5 == 0U
        || event_result.add_interval_to_compare == 0U) {
        fputs("phase-advance path did not schedule event slot 0x38\n",
            stderr);
        return 1;
    }

    phase_result.transition = OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE;
    phase_result.decision.entry.path = OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK;
    if (openj7_int6_event_counter_follow_phase(&phase_result, 0x38U,
            0U, 0U, &event_result) != 0U) {
        fputs("unverified schedule path was accepted by event counter\n",
            stderr);
        return 1;
    }

    phase_entry.shared_path_active = 1U;
    if (openj7_int6_phase_step(&phase_entry, 100U, 0U, 0x04U,
            &phase_result) == 0U
        || phase_result.transition != OPENJ7_INT6_PHASE_TRANSITION_SHARED
        || openj7_int6_event_counter_follow_phase(&phase_result, 0x39U,
            0U, 1U, &event_result) == 0U
        || event_result.route != OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        || event_result.event_slot != 0x3AU
        || event_result.dispatch_index != 0x1CU
        || event_result.add_interval_to_compare == 0U
        || event_result.clear_ircon0_5 == 0U) {
        fputs("shared phase route did not reach event counter\n", stderr);
        return 1;
    }

    phase_entry.shared_path_active = 0U;
    phase_entry.phase = 3U;
    phase_entry.current_compare = 250U;
    phase_entry.previous_compare = 0U;
    if (openj7_int6_phase_step(&phase_entry, 100U, 0x04U, 0x06U,
            &phase_result) == 0U
        || phase_result.transition
            != OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_INIT
        || openj7_int6_event_counter_follow_phase(&phase_result, 0x38U,
            0x1BU, 1U, &event_result) == 0U
        || event_result.route != OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT
        || event_result.event_slot != 0U
        || event_result.dispatch_index != 0U
        || event_result.rotation_counter != 1U) {
        fputs("phase-four initialization did not reset event counters\n",
            stderr);
        return 1;
    }

    puts("INT6 event-counter and handoff tests passed");
    return 0;
}
