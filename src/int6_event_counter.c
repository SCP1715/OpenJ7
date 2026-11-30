#include "openj7/int6_event_counter.h"

static void resynchronize(openj7_int6_event_counter_result *result)
{
    result->flags_25 |= 0x04U;
    result->flags_26 = (uint8_t)((result->flags_26 | 0x20U) & 0xF3U);
    result->phase = 0U;
    result->compare_enable_clear_mask = 0xF0U;
    result->compare_enable_set_mask = 0xF0U;
    result->port4_set_mask = 0xF0U;
    result->route = OPENJ7_INT6_EVENT_ROUTE_RESYNC;
}

uint8_t openj7_int6_event_counter_step(openj7_int6_event_mode mode,
    uint8_t event_slot, uint8_t dispatch_index, uint8_t rotation_counter,
    uint8_t phase, uint8_t flags_25, uint8_t flags_26, uint8_t flags_27,
    OPENJ7_XDATA_POINTER(openj7_int6_event_counter_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    if (result == 0) {
        return 0U;
    }

    result->route = OPENJ7_INT6_EVENT_ROUTE_INVALID;
    result->event_slot = event_slot;
    result->dispatch_index = dispatch_index;
    result->rotation_counter = rotation_counter;
    result->phase = phase;
    result->flags_25 = flags_25;
    result->flags_22 = 0U;
    result->flags_26 = flags_26;
    result->flags_27 = flags_27;
    result->compare_enable_clear_mask = 0U;
    result->compare_enable_set_mask = 0U;
    result->port1_set_mask = 0U;
    result->port4_set_mask = 0U;
    result->clear_ircon0_5 = 0U;
    result->add_interval_to_compare = 0U;

    if (mode == OPENJ7_INT6_EVENT_MODE_PHASE_FOUR_INIT) {
        result->event_slot = 0U;
        result->dispatch_index = 0U;
        result->route = OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT;
        return 1U;
    }

    if (mode == OPENJ7_INT6_EVENT_MODE_SHARED) {
        result->event_slot = (uint8_t)(event_slot + 1U);
        if (event_slot == 0x39U) {
            result->dispatch_index = 0x1CU;
            result->clear_ircon0_5 = 1U;
            result->add_interval_to_compare = 1U;
        } else {
            result->dispatch_index = 0x1DU;
            result->flags_27 &= (uint8_t)~0x08U;
            result->compare_enable_clear_mask = 0xC0U;
            result->compare_enable_set_mask = 0x40U;
        }
        result->route = OPENJ7_INT6_EVENT_ROUTE_SCHEDULE;
        return 1U;
    }

    if (mode != OPENJ7_INT6_EVENT_MODE_COMPARE) {
        return 0U;
    }

    result->flags_27 = (uint8_t)((flags_27 & 0xF9U)
        | ((flags_27 & 0x04U) >> 1));

    if (event_slot == 0x38U) {
        result->event_slot = 0x39U;
        result->dispatch_index = 0x1BU;
        result->flags_27 |= 0x08U;
        result->compare_enable_clear_mask = 0xC0U;
        result->compare_enable_set_mask = 0x80U;
        result->port1_set_mask = 0x08U;
        result->clear_ircon0_5 = 1U;
        result->add_interval_to_compare = 1U;
        result->route = OPENJ7_INT6_EVENT_ROUTE_SCHEDULE;
        return 1U;
    }

    if (event_slot < 0x38U) {
        result->event_slot = (uint8_t)(event_slot + 1U);
        if (result->event_slot == 0x1EU) {
            result->dispatch_index = 0U;
            result->rotation_counter = (uint8_t)((rotation_counter + 1U)
                & 0x03U);
        } else {
            result->dispatch_index = (result->event_slot < 0x1EU)
                ? result->event_slot
                : (uint8_t)(result->event_slot - 0x1EU);
        }
        result->route = OPENJ7_INT6_EVENT_ROUTE_SCHEDULE;
        return 1U;
    }

    if (event_slot == 0x3BU) {
        result->event_slot = 0U;
        result->dispatch_index = 0U;
        result->route = OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT;
        return 1U;
    }

    resynchronize(result);
    return 1U;
}

uint8_t openj7_int6_event_counter_follow_phase(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_phase_machine_result) phase_step,
    uint8_t event_slot, uint8_t dispatch_index, uint8_t rotation_counter,
    OPENJ7_XDATA_POINTER(openj7_int6_event_counter_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    openj7_int6_event_mode mode;

    if (phase_step == 0 || result == 0) {
        return 0U;
    }

    switch (phase_step->transition) {
    case OPENJ7_INT6_PHASE_TRANSITION_SHARED:
        mode = OPENJ7_INT6_EVENT_MODE_SHARED;
        break;
    case OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_INIT:
        mode = OPENJ7_INT6_EVENT_MODE_PHASE_FOUR_INIT;
        break;
    case OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_COMPARE:
        mode = OPENJ7_INT6_EVENT_MODE_COMPARE;
        break;
    case OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE:
        if (phase_step->decision.entry.path
            != OPENJ7_INT6_PHASE_PATH_ADVANCE) {
            return 0U;
        }
        mode = OPENJ7_INT6_EVENT_MODE_COMPARE;
        break;
    default:
        return 0U;
    }

    /*
     * This is the INT6 hot path. Keep the selected step inline so the
     * 8051 hardware return stack does not grow by another nested call.
     */
    result->route = OPENJ7_INT6_EVENT_ROUTE_INVALID;
    result->event_slot = event_slot;
    result->dispatch_index = dispatch_index;
    result->rotation_counter = rotation_counter;
    result->phase = phase_step->decision.entry.phase;
    result->flags_25 = phase_step->flags_25;
    result->flags_22 = 0U;
    result->flags_26 = phase_step->flags_26;
    result->flags_27 = phase_step->flags_27;
    result->compare_enable_clear_mask = 0U;
    result->compare_enable_set_mask = 0U;
    result->port1_set_mask = 0U;
    result->port4_set_mask = 0U;
    result->clear_ircon0_5 = 0U;
    result->add_interval_to_compare = 0U;

    if (mode == OPENJ7_INT6_EVENT_MODE_PHASE_FOUR_INIT) {
        result->event_slot = 0U;
        result->dispatch_index = 0U;
        result->route = OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT;
        return 1U;
    }

    if (mode == OPENJ7_INT6_EVENT_MODE_SHARED) {
        result->event_slot = (uint8_t)(event_slot + 1U);
        if (event_slot == 0x39U) {
            result->dispatch_index = 0x1CU;
            result->clear_ircon0_5 = 1U;
            result->add_interval_to_compare = 1U;
        } else {
            result->dispatch_index = 0x1DU;
            result->flags_27 &= (uint8_t)~0x08U;
            result->compare_enable_clear_mask = 0xC0U;
            result->compare_enable_set_mask = 0x40U;
        }
        result->route = OPENJ7_INT6_EVENT_ROUTE_SCHEDULE;
        return 1U;
    }

    result->flags_27 = (uint8_t)((phase_step->flags_27 & 0xF9U)
        | ((phase_step->flags_27 & 0x04U) >> 1));
    if (event_slot == 0x38U) {
        result->event_slot = 0x39U;
        result->dispatch_index = 0x1BU;
        result->flags_27 |= 0x08U;
        result->compare_enable_clear_mask = 0xC0U;
        result->compare_enable_set_mask = 0x80U;
        result->port1_set_mask = 0x08U;
        result->clear_ircon0_5 = 1U;
        result->add_interval_to_compare = 1U;
        result->route = OPENJ7_INT6_EVENT_ROUTE_SCHEDULE;
        return 1U;
    }
    if (event_slot < 0x38U) {
        result->event_slot = (uint8_t)(event_slot + 1U);
        if (result->event_slot == 0x1EU) {
            result->dispatch_index = 0U;
            result->rotation_counter = (uint8_t)((rotation_counter + 1U)
                & 0x03U);
        } else {
            result->dispatch_index = (result->event_slot < 0x1EU)
                ? result->event_slot
                : (uint8_t)(result->event_slot - 0x1EU);
        }
        result->route = OPENJ7_INT6_EVENT_ROUTE_SCHEDULE;
        return 1U;
    }
    if (event_slot == 0x3BU) {
        result->event_slot = 0U;
        result->dispatch_index = 0U;
        result->route = OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT;
        return 1U;
    }

    result->flags_25 |= 0x04U;
    result->flags_26 = (uint8_t)((result->flags_26 | 0x20U) & 0xF3U);
    result->phase = 0U;
    result->compare_enable_clear_mask = 0xF0U;
    result->compare_enable_set_mask = 0xF0U;
    result->port4_set_mask = 0xF0U;
    result->route = OPENJ7_INT6_EVENT_ROUTE_RESYNC;
    return 1U;
}

uint8_t openj7_int6_event_counter_reset_input(uint8_t hardware_5,
    uint8_t port1, uint8_t flags_22, uint8_t flags_26,
    uint8_t rotation_counter,
    OPENJ7_XDATA_POINTER(openj7_int6_event_counter_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t port_rotation;
    uint8_t phase_flag;

    if (result == 0) {
        return 0U;
    }

    result->route = OPENJ7_INT6_EVENT_ROUTE_INVALID;
    result->event_slot = 0U;
    result->dispatch_index = 0U;
    result->rotation_counter = rotation_counter;
    result->phase = 0U;
    result->flags_25 = 0U;
    result->flags_22 = flags_22;
    result->flags_26 = flags_26;
    result->flags_27 = 0U;
    result->compare_enable_clear_mask = 0U;
    result->compare_enable_set_mask = 0U;
    result->port1_set_mask = 0U;
    result->port4_set_mask = 0U;
    result->clear_ircon0_5 = 0U;
    result->add_interval_to_compare = 0U;

    if (hardware_5 == 0U) {
        result->rotation_counter = (uint8_t)((rotation_counter + 1U) & 0x02U);
    } else {
        phase_flag = (uint8_t)(flags_26 & 0x01U);
        if (((port1 >> 2) & 0x01U) == phase_flag) {
            result->flags_22 |= 0x10U;
            result->rotation_counter = (uint8_t)((rotation_counter + 1U)
                & 0x02U);
        } else {
            result->flags_22 &= (uint8_t)~0x10U;
            result->flags_26 ^= 0x01U;
            port_rotation = (uint8_t)((port1 << 1) | ((port1 >> 2) & 1U));
            port_rotation = (uint8_t)((port_rotation << 1)
                | (port_rotation >> 7));
            result->rotation_counter = (uint8_t)(port_rotation & 0x02U);
        }
    }

    if (result->rotation_counter == 0U) {
        result->flags_26 |= 0x40U;
    }

    result->route = OPENJ7_INT6_EVENT_ROUTE_SCHEDULE;
    return 1U;
}
