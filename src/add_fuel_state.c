#include "openj7/transient_fuel_state.h"

void openj7_transient_fuel_state_clear(openj7_transient_fuel_state *state)
{
    if (state == 0) {
        return;
    }
    state->state_byte_0 = 0U;
    state->state_byte_1 = 0U;
    state->state_byte_2 = 0U;
    state->state_byte_3 = 0U;
    state->state_byte_4 = 0U;
}
