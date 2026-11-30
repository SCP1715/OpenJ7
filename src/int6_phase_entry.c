#include "openj7/int6_phase_recovery.h"

uint8_t openj7_int6_phase_entry_select(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_phase_entry) entry,
    OPENJ7_XDATA_POINTER(openj7_int6_phase_entry_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    if (entry == 0 || result == 0) {
        return 0U;
    }

    result->path = OPENJ7_INT6_PHASE_PATH_INVALID;
    result->compare_delta = 0U;
    result->previous_compare = entry->previous_compare;
    result->phase = entry->phase;
    result->flags_26 = entry->flags_26;

    if (entry->shared_path_active != 0U) {
        result->path = OPENJ7_INT6_PHASE_PATH_SHARED;
        return 1U;
    }

    result->compare_delta = (uint16_t)(entry->current_compare
        - entry->previous_compare);

    if (entry->phase_gate_active == 0U) {
        result->path = OPENJ7_INT6_PHASE_PATH_RESYNC;
        result->phase = 0U;
        result->flags_26 = (uint8_t)((entry->flags_26 | 0x20U) & 0xF3U);
        return 1U;
    }

    if (entry->phase == 4U) {
        result->path = OPENJ7_INT6_PHASE_PATH_FOUR_CHECK;
        return 1U;
    }

    if (entry->phase < 2U) {
        result->path = OPENJ7_INT6_PHASE_PATH_ADVANCE;
        result->phase = (uint8_t)(entry->phase + 1U);
        result->flags_26 |= 0x20U;
        result->previous_compare = entry->current_compare;
        return 1U;
    }

    result->path = OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK;
    return 1U;
}

