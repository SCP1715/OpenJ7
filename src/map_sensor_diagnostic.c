#include "openj7/map_sensor_watchdog.h"

void openj7_map_sensor_watchdog_tick(uint8_t input_byte,
    uint8_t threshold_0, uint8_t threshold_1,
    openj7_map_sensor_watchdog_state *state)
{
    if (state == 0) {
        return;
    }

    if (input_byte <= threshold_0) {
        if (state->countdown != 0U) {
            --state->countdown;
            return;
        }
        state->condition_latch_a = 1U;
        state->condition_latch_b = 0U;
        return;
    }

    if (input_byte <= threshold_1) {
        state->countdown = 4U;
        state->condition_latch_a = 0U;
        state->condition_latch_b = 0U;
        return;
    }

    if (state->countdown != 0U) {
        --state->countdown;
        return;
    }
    state->condition_latch_a = 0U;
    state->condition_latch_b = 1U;
}
