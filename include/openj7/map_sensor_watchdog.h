#ifndef OPENJ7_MAP_SENSOR_WATCHDOG_H
#define OPENJ7_MAP_SENSOR_WATCHDOG_H

#include "openj7/types.h"

typedef struct openj7_map_sensor_watchdog_state {
    uint8_t countdown;
    uint8_t condition_latch_a;
    uint8_t condition_latch_b;
} openj7_map_sensor_watchdog_state;

void openj7_map_sensor_watchdog_tick(uint8_t input_value,
    uint8_t lower_threshold, uint8_t upper_threshold,
    openj7_map_sensor_watchdog_state *state);

#endif
