#ifndef OPENJ7_TRANSIENT_FUEL_STATE_H
#define OPENJ7_TRANSIENT_FUEL_STATE_H

#include "openj7/types.h"

typedef struct openj7_transient_fuel_state {
    uint8_t state_byte_0;
    uint8_t state_byte_1;
    uint8_t state_byte_2;
    uint8_t state_byte_3;
    uint8_t state_byte_4;
} openj7_transient_fuel_state;

void openj7_transient_fuel_state_clear(openj7_transient_fuel_state *state);

#endif
