#include "openj7/map_sensor_watchdog.h"

#include <assert.h>

int main(void)
{
    openj7_map_sensor_watchdog_state state = { 2U, 0U, 0U };

    openj7_map_sensor_watchdog_tick(10U, 10U, 20U, &state);
    assert(state.countdown == 1U);
    assert(state.condition_latch_a == 0U && state.condition_latch_b == 0U);
    openj7_map_sensor_watchdog_tick(10U, 10U, 20U, &state);
    assert(state.countdown == 0U);
    assert(state.condition_latch_a == 0U && state.condition_latch_b == 0U);
    openj7_map_sensor_watchdog_tick(10U, 10U, 20U, &state);
    assert(state.condition_latch_a == 1U && state.condition_latch_b == 0U);

    state.countdown = 1U;
    openj7_map_sensor_watchdog_tick(11U, 10U, 20U, &state);
    assert(state.countdown == 4U);
    assert(state.condition_latch_a == 0U && state.condition_latch_b == 0U);

    state.countdown = 2U;
    openj7_map_sensor_watchdog_tick(21U, 10U, 20U, &state);
    assert(state.countdown == 1U);
    assert(state.condition_latch_a == 0U && state.condition_latch_b == 0U);
    openj7_map_sensor_watchdog_tick(21U, 10U, 20U, &state);
    assert(state.countdown == 0U);
    assert(state.condition_latch_a == 0U && state.condition_latch_b == 0U);
    openj7_map_sensor_watchdog_tick(21U, 10U, 20U, &state);
    assert(state.condition_latch_a == 0U && state.condition_latch_b == 1U);

    state.countdown = 3U;
    openj7_map_sensor_watchdog_tick(20U, 10U, 20U, &state);
    assert(state.countdown == 4U);
    assert(state.condition_latch_a == 0U && state.condition_latch_b == 0U);

    openj7_map_sensor_watchdog_tick(0U, 10U, 20U, 0);

    for (unsigned int input = 0U; input <= 0xFFU; ++input) {
        for (unsigned int countdown = 0U; countdown <= 4U; ++countdown) {
            for (unsigned int flags = 0U; flags <= 3U; ++flags) {
                uint8_t expected_countdown = (uint8_t)countdown;
                uint8_t expected_1e = (uint8_t)(flags & 1U);
                uint8_t expected_26 = (uint8_t)((flags >> 1) & 1U);
                openj7_map_sensor_watchdog_state trial = {
                    expected_countdown, expected_1e, expected_26
                };

                if (input <= 64U) {
                    if (expected_countdown != 0U) {
                        --expected_countdown;
                    } else {
                        expected_1e = 1U;
                        expected_26 = 0U;
                    }
                } else if (input <= 192U) {
                    expected_countdown = 4U;
                    expected_1e = 0U;
                    expected_26 = 0U;
                } else if (expected_countdown != 0U) {
                    --expected_countdown;
                } else {
                    expected_1e = 0U;
                    expected_26 = 1U;
                }

                openj7_map_sensor_watchdog_tick((uint8_t)input,
                    64U, 192U, &trial);
                assert(trial.countdown == expected_countdown);
                assert(trial.condition_latch_a == expected_1e);
                assert(trial.condition_latch_b == expected_26);
            }
        }
    }
    return 0;
}
