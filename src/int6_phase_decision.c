#include "openj7/int6_phase_recovery.h"

uint8_t openj7_int6_phase_decision_select(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_phase_entry) entry,
    uint16_t interval,
    OPENJ7_XDATA_POINTER(openj7_int6_phase_decision) decision)
    OPENJ7_INT6_BANKED_DEF
{
    if (entry == 0 || decision == 0) {
        return 0U;
    }

    decision->interval_action = OPENJ7_INT6_PHASE_INTERVAL_INVALID;
    if (openj7_int6_phase_entry_select(entry, &decision->entry) == 0U) {
        return 0U;
    }

    if (decision->entry.path != OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK
        && decision->entry.path != OPENJ7_INT6_PHASE_PATH_FOUR_CHECK) {
        return 1U;
    }

    (void)openj7_int6_phase_interval_select(decision->entry.phase,
        decision->entry.compare_delta, interval,
        &decision->interval_action, &decision->entry.phase);
    return 1U;
}
