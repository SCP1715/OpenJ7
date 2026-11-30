#include "openj7/int6_phase_recovery.h"

#include <stdio.h>

static int expect_step(openj7_int6_phase_entry *entry, uint16_t interval,
    uint8_t flags_25, uint8_t flags_27,
    openj7_int6_phase_transition expected_transition,
    uint8_t expected_phase, uint16_t expected_previous,
    uint8_t expected_flags_26, uint8_t expected_flags_25,
    uint8_t expected_flags_27)
{
    openj7_int6_phase_machine_result result = {0};

    if (openj7_int6_phase_step(entry, interval, flags_25, flags_27, &result)
            == 0U
        || result.transition != expected_transition
        || result.decision.entry.phase != expected_phase
        || result.previous_compare != expected_previous
        || result.flags_26 != expected_flags_26
        || result.flags_25 != expected_flags_25
        || result.flags_27 != expected_flags_27) {
        fprintf(stderr,
            "INT6 phase step mismatch: transition=%u phase=%u "
            "previous=%u flags26=%02X flags25=%02X flags27=%02X\n",
            (unsigned int)result.transition,
            (unsigned int)result.decision.entry.phase,
            (unsigned int)result.previous_compare,
            (unsigned int)result.flags_26, (unsigned int)result.flags_25,
            (unsigned int)result.flags_27);
        return 0;
    }
    return 1;
}

int main(void)
{
    openj7_int6_phase_entry entry = {100U, 10U, 4U, 0x0CU, 1U, 0U};

    if (openj7_int6_phase_step(0, 100U, 0U, 0U, 0) != 0U) {
        fputs("null INT6 phase-step arguments were accepted\n", stderr);
        return 1;
    }

    if (!expect_step(&entry, 100U, 0xA5U, 0x5AU,
            OPENJ7_INT6_PHASE_TRANSITION_SHARED, 4U, 100U,
            0x0CU, 0xA5U, 0x5AU)) {
        return 1;
    }

    entry.shared_path_active = 0U;
    entry.phase_gate_active = 0U;
    if (!expect_step(&entry, 100U, 0xA5U, 0x5AU,
            OPENJ7_INT6_PHASE_TRANSITION_RESYNC, 0U, 10U,
            0x20U, 0xA5U, 0x5AU)) {
        return 1;
    }

    entry.phase_gate_active = 1U;
    entry.phase = 0U;
    entry.current_compare = 150U;
    entry.previous_compare = 0U;
    entry.flags_26 = 0x0CU;
    if (!expect_step(&entry, 100U, 0x11U, 0x22U,
            OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE, 1U, 150U,
            0x2CU, 0x11U, 0x22U)) {
        return 1;
    }

    entry.phase = 2U;
    if (!expect_step(&entry, 100U, 0x11U, 0x22U,
            OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE, 3U, 150U,
            0x2CU, 0x11U, 0x22U)) {
        return 1;
    }

    entry.phase = 2U;
    entry.current_compare = 250U;
    if (!expect_step(&entry, 100U, 0x11U, 0x22U,
            OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE, 2U, 250U,
            0x2CU, 0x11U, 0x22U)) {
        return 1;
    }

    entry.phase = 3U;
    if (!expect_step(&entry, 100U, 0x15U, 0x26U,
            OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_INIT, 4U, 250U,
            0x0CU, 0x11U, 0x20U)) {
        return 1;
    }

    entry.phase = 4U;
    entry.current_compare = 150U;
    entry.previous_compare = 10U;
    if (!expect_step(&entry, 100U, 0x11U, 0x14U,
            OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_COMPARE, 4U, 150U,
            0x0CU, 0x11U, 0x14U)) {
        return 1;
    }

    entry.current_compare = 60U;
    if (!expect_step(&entry, 100U, 0x11U, 0x00U,
            OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE, 4U, 10U,
            0x0CU, 0x11U, 0x04U)) {
        return 1;
    }

    if (!expect_step(&entry, 100U, 0x11U, 0x02U,
            OPENJ7_INT6_PHASE_TRANSITION_RESYNC, 0U, 10U,
            0x20U, 0x15U, 0x02U)) {
        return 1;
    }

    entry.current_compare = 161U;
    if (!expect_step(&entry, 100U, 0x11U, 0x00U,
            OPENJ7_INT6_PHASE_TRANSITION_RESYNC, 0U, 10U,
            0x20U, 0x15U, 0x00U)) {
        return 1;
    }

    entry.phase = 5U;
    if (!expect_step(&entry, 100U, 0x11U, 0x00U,
            OPENJ7_INT6_PHASE_TRANSITION_UNMODELED, 5U, 10U,
            0x0CU, 0x11U, 0x00U)) {
        return 1;
    }

    puts("INT6 phase-state transition tests passed");
    return 0;
}
