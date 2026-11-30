#include "openj7/int6_phase_recovery.h"

uint8_t openj7_int6_phase_step(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_phase_entry) entry,
    uint16_t interval, uint8_t flags_25, uint8_t flags_27,
    OPENJ7_XDATA_POINTER(openj7_int6_phase_machine_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    if (entry == 0 || result == 0) {
        return 0U;
    }

    result->transition = OPENJ7_INT6_PHASE_TRANSITION_INVALID;
    result->previous_compare = entry->previous_compare;
    result->flags_26 = entry->flags_26;
    result->flags_25 = flags_25;
    result->flags_27 = flags_27;

    /* Keep the INT6 hot path shallow: C509 has only a small hardware stack. */
    result->decision.interval_action = OPENJ7_INT6_PHASE_INTERVAL_INVALID;
    result->decision.entry.path = OPENJ7_INT6_PHASE_PATH_INVALID;
    result->decision.entry.compare_delta = 0U;
    result->decision.entry.previous_compare = entry->previous_compare;
    result->decision.entry.phase = entry->phase;
    result->decision.entry.flags_26 = entry->flags_26;
    if (entry->shared_path_active != 0U) {
        result->decision.entry.path = OPENJ7_INT6_PHASE_PATH_SHARED;
    } else {
        result->decision.entry.compare_delta =
            (uint16_t)(entry->current_compare - entry->previous_compare);
        if (entry->phase_gate_active == 0U) {
            result->decision.entry.path = OPENJ7_INT6_PHASE_PATH_RESYNC;
            result->decision.entry.phase = 0U;
            result->decision.entry.flags_26 =
                (uint8_t)((entry->flags_26 | 0x20U) & 0xF3U);
        } else if (entry->phase == 4U) {
            result->decision.entry.path =
                OPENJ7_INT6_PHASE_PATH_FOUR_CHECK;
        } else if (entry->phase < 2U) {
            result->decision.entry.path = OPENJ7_INT6_PHASE_PATH_ADVANCE;
            result->decision.entry.phase = (uint8_t)(entry->phase + 1U);
            result->decision.entry.flags_26 |= 0x20U;
            result->decision.entry.previous_compare = entry->current_compare;
        } else {
            result->decision.entry.path =
                OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK;
        }
    }
    if (result->decision.entry.path == OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK
        || result->decision.entry.path == OPENJ7_INT6_PHASE_PATH_FOUR_CHECK) {
        uint8_t phase = result->decision.entry.phase;
        uint16_t compare_delta = result->decision.entry.compare_delta;
        uint16_t doubled_interval;
        uint16_t distance;

        if (phase == 4U) {
            uint16_t half_interval = (uint16_t)(interval / 2U);

            if (compare_delta < interval) {
                uint16_t backward_delta = (uint16_t)(compare_delta - interval);
                uint32_t wrapped_sum = (uint32_t)half_interval
                    + backward_delta;

                result->decision.interval_action = (wrapped_sum <= 0xFFFFUL)
                    ? OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE
                    : OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK;
            } else {
                distance = (uint16_t)(compare_delta - interval);
                if ((uint32_t)distance <= ((interval >= 0x0100U)
                        ? interval : half_interval)) {
                    result->decision.interval_action =
                        OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE;
                } else {
                    result->decision.interval_action =
                        OPENJ7_INT6_PHASE_INTERVAL_RESYNC;
                    result->decision.entry.phase = 0U;
                }
            }
        } else if (phase == 2U || phase == 3U) {
            uint32_t lower_bound;
            uint32_t upper_bound;

            if (interval >= 0x8000U) {
                result->decision.interval_action =
                    OPENJ7_INT6_PHASE_INTERVAL_SET_TWO;
                result->decision.entry.phase = 2U;
            } else {
                doubled_interval = (uint16_t)(interval * 2U);
                distance = (compare_delta >= doubled_interval)
                    ? (uint16_t)(compare_delta - doubled_interval)
                    : (uint16_t)(doubled_interval - compare_delta);
                lower_bound = ((uint32_t)interval + 1UL) / 2UL;
                upper_bound = (interval >= 0x0100U)
                    ? (uint32_t)doubled_interval
                    : (uint32_t)interval + (uint32_t)(interval / 2U);

                if ((uint32_t)distance < lower_bound
                    || (uint32_t)distance > upper_bound) {
                    result->decision.interval_action =
                        OPENJ7_INT6_PHASE_INTERVAL_SET_TWO;
                    result->decision.entry.phase = 2U;
                } else if (compare_delta < doubled_interval) {
                    result->decision.interval_action =
                        OPENJ7_INT6_PHASE_INTERVAL_SET_THREE;
                    result->decision.entry.phase = 3U;
                } else if (phase == 3U) {
                    result->decision.interval_action =
                        OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR;
                    result->decision.entry.phase = 4U;
                } else {
                    result->decision.interval_action =
                        OPENJ7_INT6_PHASE_INTERVAL_SET_TWO;
                    result->decision.entry.phase = 2U;
                }
            }
        }
    }

    switch (result->decision.entry.path) {
    case OPENJ7_INT6_PHASE_PATH_SHARED:
        result->previous_compare = entry->current_compare;
        result->transition = OPENJ7_INT6_PHASE_TRANSITION_SHARED;
        break;
    case OPENJ7_INT6_PHASE_PATH_RESYNC:
        result->flags_26 = result->decision.entry.flags_26;
        result->decision.entry.phase = 0U;
        result->flags_26 = (uint8_t)((result->flags_26 | 0x20U) & 0xF3U);
        result->decision.entry.flags_26 = result->flags_26;
        result->transition = OPENJ7_INT6_PHASE_TRANSITION_RESYNC;
        break;
    case OPENJ7_INT6_PHASE_PATH_ADVANCE:
        result->previous_compare = entry->current_compare;
        result->flags_26 = result->decision.entry.flags_26;
        result->transition = OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE;
        break;
    case OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK:
    case OPENJ7_INT6_PHASE_PATH_FOUR_CHECK:
        switch (result->decision.interval_action) {
        case OPENJ7_INT6_PHASE_INTERVAL_SET_TWO:
        case OPENJ7_INT6_PHASE_INTERVAL_SET_THREE:
            result->previous_compare = entry->current_compare;
            result->flags_26 |= 0x20U;
            result->decision.entry.flags_26 = result->flags_26;
            result->transition = OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE;
            break;
        case OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR:
            result->previous_compare = entry->current_compare;
            result->flags_25 &= (uint8_t)~0x04U;
            result->flags_27 &= (uint8_t)~0x06U;
            result->transition = OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_INIT;
            break;
        case OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE:
            result->previous_compare = entry->current_compare;
            result->transition =
                OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_COMPARE;
            break;
        case OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK:
            if ((result->flags_27 & 0x06U) != 0U) {
                result->flags_25 |= 0x04U;
                result->decision.entry.phase = 0U;
                result->flags_26 = (uint8_t)((result->flags_26 | 0x20U)
                    & 0xF3U);
                result->decision.entry.flags_26 = result->flags_26;
                result->transition = OPENJ7_INT6_PHASE_TRANSITION_RESYNC;
            } else {
                result->flags_27 |= 0x04U;
                result->transition = OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE;
            }
            break;
        case OPENJ7_INT6_PHASE_INTERVAL_RESYNC:
            result->flags_25 |= 0x04U;
            result->decision.entry.phase = 0U;
            result->flags_26 = (uint8_t)((result->flags_26 | 0x20U) & 0xF3U);
            result->decision.entry.flags_26 = result->flags_26;
            result->transition = OPENJ7_INT6_PHASE_TRANSITION_RESYNC;
            break;
        default:
            result->transition = OPENJ7_INT6_PHASE_TRANSITION_UNMODELED;
            break;
        }
        break;
    default:
        result->transition = OPENJ7_INT6_PHASE_TRANSITION_UNMODELED;
        break;
    }
    return 1U;
}
