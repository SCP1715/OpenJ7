#include "openj7/int6_phase_recovery.h"

#include <stdio.h>

static int expect(uint8_t phase, uint16_t delta, uint16_t interval,
    openj7_int6_phase_interval_action action, uint8_t result_phase)
{
    openj7_int6_phase_interval_result result;

    if (openj7_int6_phase_interval_select(phase, delta, interval,
            &result.action, &result.phase)
            == 0U
        || result.action != action || result.phase != result_phase) {
        fprintf(stderr,
            "phase interval mismatch: phase=%u delta=%u interval=%u "
            "action=%u result-phase=%u\n",
            (unsigned int)phase, (unsigned int)delta,
            (unsigned int)interval, (unsigned int)result.action,
            (unsigned int)result.phase);
        return 0;
    }
    return 1;
}

int main(void)
{
    openj7_int6_phase_interval_result result;

    if (openj7_int6_phase_interval_select(2U, 0U, 100U, 0, 0) != 0U) {
        fputs("null phase-interval result was accepted\n", stderr);
        return 1;
    }

    if (!expect(2U, 49U, 100U, OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)
        || !expect(2U, 50U, 100U, OPENJ7_INT6_PHASE_INTERVAL_SET_THREE, 3U)
        || !expect(2U, 150U, 100U, OPENJ7_INT6_PHASE_INTERVAL_SET_THREE, 3U)
        || !expect(2U, 151U, 100U, OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)
        || !expect(2U, 250U, 100U, OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)
        || !expect(3U, 250U, 100U, OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR, 4U)
        || !expect(3U, 351U, 100U, OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)) {
        return 1;
    }

    if (!expect(2U, 152U, 101U,
            OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)
        || !expect(2U, 151U, 101U,
            OPENJ7_INT6_PHASE_INTERVAL_SET_THREE, 3U)
        || !expect(3U, 353U, 101U,
            OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR, 4U)
        || !expect(3U, 354U, 101U,
            OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)) {
        return 1;
    }

    if (!expect(2U, 450U, 300U, OPENJ7_INT6_PHASE_INTERVAL_SET_THREE, 3U)
        || !expect(3U, 1200U, 300U, OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR, 4U)
        || !expect(3U, 1201U, 300U, OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)
        || !expect(3U, 0U, 0x8000U, OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)
        || !expect(3U, 0U, 0U, OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR, 4U)) {
        return 1;
    }

    if (!expect(2U, 0xFFFFU, 0x7FFFU,
            OPENJ7_INT6_PHASE_INTERVAL_SET_TWO, 2U)
        || !expect(4U, 0x7FFFU, 0xFFFFU,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE, 4U)
        || !expect(4U, 0x8000U, 0xFFFFU,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK, 4U)) {
        return 1;
    }

    if (!expect(4U, 49U, 100U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE, 4U)
        || !expect(4U, 50U, 100U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK, 4U)
        || !expect(4U, 99U, 100U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK, 4U)
        || !expect(4U, 100U, 100U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE, 4U)
        || !expect(4U, 150U, 100U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE, 4U)
        || !expect(4U, 151U, 100U,
            OPENJ7_INT6_PHASE_INTERVAL_RESYNC, 0U)) {
        return 1;
    }

    if (!expect(4U, 50U, 101U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE, 4U)
        || !expect(4U, 51U, 101U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK, 4U)
        || !expect(4U, 151U, 101U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE, 4U)
        || !expect(4U, 152U, 101U,
            OPENJ7_INT6_PHASE_INTERVAL_RESYNC, 0U)) {
        return 1;
    }

    if (!expect(4U, 149U, 300U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE, 4U)
        || !expect(4U, 150U, 300U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK, 4U)
        || !expect(4U, 600U, 300U,
            OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE, 4U)
        || !expect(4U, 601U, 300U,
            OPENJ7_INT6_PHASE_INTERVAL_RESYNC, 0U)
        || openj7_int6_phase_interval_select(1U, 100U, 100U,
            &result.action, &result.phase)
            != 0U
        || result.action != OPENJ7_INT6_PHASE_INTERVAL_INVALID) {
        return 1;
    }

    puts("INT6 interval and phase-boundary tests passed");
    return 0;
}
