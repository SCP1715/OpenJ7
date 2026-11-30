#include "openj7/int6_phase_recovery.h"

uint8_t openj7_int6_recover_phase(openj7_int6_phase_state *state)
    OPENJ7_INT6_BANKED_DEF
{
    if (state == 0) {
        return 0U;
    }

    state->phase = 0U;
    state->flags_26 = (uint8_t)((state->flags_26 | 0x20U) & 0xF3U);
    state->compare_enable = (uint8_t)(
        (state->compare_enable & 0x0FU) | 0xF0U);
    state->port4_latch |= 0xF0U;
    return 1U;
}
