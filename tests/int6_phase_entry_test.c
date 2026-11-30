#include "openj7/int6_phase_recovery.h"

#include <stdio.h>

static int check_result(const openj7_int6_phase_entry *entry,
    openj7_int6_phase_path expected_path, uint16_t expected_delta,
    uint16_t expected_previous, uint8_t expected_phase,
    uint8_t expected_flags)
{
    openj7_int6_phase_entry_result result;

    if (openj7_int6_phase_entry_select(entry, &result) == 0U
        || result.path != expected_path
        || result.compare_delta != expected_delta
        || result.previous_compare != expected_previous
        || result.phase != expected_phase
        || result.flags_26 != expected_flags) {
        return 0;
    }
    return 1;
}

int main(void)
{
    openj7_int6_phase_entry entry = {0U, 0U, 0U, 0U, 0U, 0U};
    openj7_int6_phase_decision decision;
    uint16_t current;
    uint16_t phase_value;
    uint8_t phase;

    if (openj7_int6_phase_entry_select(0, 0) != 0U
        || openj7_int6_phase_entry_select(&entry, 0) != 0U
        || openj7_int6_phase_decision_select(0, 100U, &decision) != 0U
        || openj7_int6_phase_decision_select(&entry, 100U, 0) != 0U) {
        fputs("null phase-entry arguments were accepted\n", stderr);
        return 1;
    }

    entry.shared_path_active = 1U;
    entry.phase_gate_active = 0U;
    entry.phase = 4U;
    entry.flags_26 = 0xFFU;
    entry.current_compare = 0x1000U;
    entry.previous_compare = 0xFFF0U;
    if (!check_result(&entry, OPENJ7_INT6_PHASE_PATH_SHARED, 0U,
            0xFFF0U, 4U, 0xFFU)) {
        fputs("shared path did not bypass phase-delta work\n", stderr);
        return 1;
    }

    entry.shared_path_active = 0U;
    if (!check_result(&entry, OPENJ7_INT6_PHASE_PATH_RESYNC, 0x1010U,
            0xFFF0U, 0U, 0xF3U)) {
        fputs("closed phase gate did not select modulo-delta resync\n",
            stderr);
        return 1;
    }

    entry.phase_gate_active = 1U;
    entry.flags_26 = 0x0CU;
    for (phase = 0U; phase < 2U; ++phase) {
        entry.phase = phase;
        for (current = 0U; current < 4U; ++current) {
            entry.current_compare = current;
            uint16_t expected_delta = (uint16_t)(current
                - entry.previous_compare);
            if (!check_result(&entry, OPENJ7_INT6_PHASE_PATH_ADVANCE,
                    expected_delta, current, (uint8_t)(phase + 1U), 0x2CU)) {
                fputs("early phase did not advance and publish CC3\n",
                    stderr);
                return 1;
            }
        }
    }

    entry.phase = 4U;
    entry.current_compare = 0x0001U;
    entry.previous_compare = 0xFFFFU;
    if (!check_result(&entry, OPENJ7_INT6_PHASE_PATH_FOUR_CHECK, 0x0002U,
            0xFFFFU, 4U, 0x0CU)) {
        fputs("phase four did not retain wrapped delta for its check\n",
            stderr);
        return 1;
    }

    for (phase_value = 2U; phase_value < 256U; ++phase_value) {
        if (phase_value == 4U) {
            continue;
        }
        entry.phase = (uint8_t)phase_value;
        if (!check_result(&entry,
                OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK, 0x0002U,
                0xFFFFU, (uint8_t)phase_value, 0x0CU)) {
            fputs("non-early phase did not route to interval analysis\n",
                stderr);
            return 1;
        }
    }

    entry.shared_path_active = 1U;
    entry.phase = 4U;
    if (openj7_int6_phase_decision_select(&entry, 100U, &decision) == 0U
        || decision.entry.path != OPENJ7_INT6_PHASE_PATH_SHARED
        || decision.interval_action != OPENJ7_INT6_PHASE_INTERVAL_INVALID) {
        fputs("shared path did not bypass the interval classifier\n", stderr);
        return 1;
    }

    entry.shared_path_active = 0U;
    entry.previous_compare = 0U;
    entry.current_compare = 150U;
    entry.phase = 2U;
    if (openj7_int6_phase_decision_select(&entry, 100U, &decision) == 0U
        || decision.entry.path != OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK
        || decision.interval_action != OPENJ7_INT6_PHASE_INTERVAL_SET_THREE
        || decision.entry.phase != 3U) {
        fputs("entry decision did not compose the phase-2 interval branch\n",
            stderr);
        return 1;
    }

    entry.current_compare = 250U;
    entry.phase = 3U;
    if (openj7_int6_phase_decision_select(&entry, 100U, &decision) == 0U
        || decision.interval_action != OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR
        || decision.entry.phase != 4U) {
        fputs("entry decision did not compose the phase-3 transition\n",
            stderr);
        return 1;
    }

    entry.current_compare = 150U;
    entry.phase = 4U;
    if (openj7_int6_phase_decision_select(&entry, 100U, &decision) == 0U
        || decision.entry.path != OPENJ7_INT6_PHASE_PATH_FOUR_CHECK
        || decision.interval_action
            != OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE
        || decision.entry.phase != 4U) {
        fputs("entry decision did not compose phase-four compare routing\n",
            stderr);
        return 1;
    }

    entry.current_compare = 151U;
    if (openj7_int6_phase_decision_select(&entry, 100U, &decision) == 0U
        || decision.interval_action != OPENJ7_INT6_PHASE_INTERVAL_RESYNC
        || decision.entry.phase != 0U) {
        fputs("entry decision did not compose phase-four resynchronization\n",
            stderr);
        return 1;
    }

    puts("INT6 phase-entry routing and modulo-delta tests passed");
    return 0;
}
