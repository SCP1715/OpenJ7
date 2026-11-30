#include "openj7/transient_fuel_state.h"

#include <assert.h>

int main(void)
{
    openj7_transient_fuel_state state = {1U, 2U, 3U, 4U, 5U};

    openj7_transient_fuel_state_clear(&state);
    assert(state.state_byte_0 == 0U);
    assert(state.state_byte_1 == 0U);
    assert(state.state_byte_2 == 0U);
    assert(state.state_byte_3 == 0U);
    assert(state.state_byte_4 == 0U);
    openj7_transient_fuel_state_clear(0);
    return 0;
}
