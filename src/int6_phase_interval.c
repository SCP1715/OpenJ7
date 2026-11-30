#include "openj7/int6_phase_recovery.h"

uint8_t openj7_int6_phase_interval_select(uint8_t phase,
    uint16_t compare_delta, uint16_t interval,
    OPENJ7_XDATA_POINTER(openj7_int6_phase_interval_action) action,
    OPENJ7_XDATA_POINTER(uint8_t) result_phase)
    OPENJ7_INT6_BANKED_DEF
{
    uint16_t doubled_interval;
    uint16_t distance;
    uint32_t lower_bound;
    uint32_t upper_bound;

    if (action == 0 || result_phase == 0) {
        return 0U;
    }

    *action = OPENJ7_INT6_PHASE_INTERVAL_INVALID;
    *result_phase = phase;

    if (phase == 4U) {
        uint16_t half_interval = (uint16_t)(interval / 2U);

        if (compare_delta < interval) {
            uint16_t backward_delta = (uint16_t)(compare_delta - interval);
            uint32_t wrapped_sum = (uint32_t)half_interval + backward_delta;

            if (wrapped_sum <= 0xFFFFUL) {
                *action = OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE;
            } else {
                *action = OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK;
            }
            return 1U;
        }

        distance = (uint16_t)(compare_delta - interval);
        upper_bound = (interval >= 0x0100U)
            ? interval : half_interval;
        if ((uint32_t)distance <= upper_bound) {
            *action = OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE;
        } else {
            *action = OPENJ7_INT6_PHASE_INTERVAL_RESYNC;
            *result_phase = 0U;
        }
        return 1U;
    }

    if (phase != 2U && phase != 3U) {
        return 0U;
    }

    if (interval >= 0x8000U) {
        *action = OPENJ7_INT6_PHASE_INTERVAL_SET_TWO;
        *result_phase = 2U;
        return 1U;
    }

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
        *action = OPENJ7_INT6_PHASE_INTERVAL_SET_TWO;
        *result_phase = 2U;
    } else if (compare_delta < doubled_interval) {
        *action = OPENJ7_INT6_PHASE_INTERVAL_SET_THREE;
        *result_phase = 3U;
    } else if (phase == 3U) {
        *action = OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR;
        *result_phase = 4U;
    } else {
        *action = OPENJ7_INT6_PHASE_INTERVAL_SET_TWO;
        *result_phase = 2U;
    }
    return 1U;
}
