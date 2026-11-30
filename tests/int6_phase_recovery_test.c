#include "openj7/int6_phase_recovery.h"

#include <assert.h>

int main(void)
{
    uint16_t value;
    uint16_t flag;
    openj7_int6_phase_state state;

    assert(openj7_int6_recover_phase(0) == 0U);

    for (value = 0U; value <= 0xFFU; ++value) {
        state.phase = (uint8_t)value;
        state.flags_26 = (uint8_t)value;
        state.compare_enable = (uint8_t)value;
        state.port4_latch = (uint8_t)value;
        assert(openj7_int6_recover_phase(&state) == 1U);
        assert(state.phase == 0U);
        assert(state.flags_26 == (uint8_t)((value | 0x20U) & 0xF3U));
        assert(state.compare_enable == (uint8_t)((value & 0x0FU) | 0xF0U));
        assert(state.port4_latch == (uint8_t)(value | 0xF0U));
    }

    for (flag = 0U; flag <= 0xFFU; ++flag) {
        for (value = 0U; value <= 0xFFU; ++value) {
            state.phase = (uint8_t)flag;
            state.flags_26 = (uint8_t)flag;
            state.compare_enable = (uint8_t)value;
            state.port4_latch = (uint8_t)value;
            assert(openj7_int6_recover_phase(&state) == 1U);
            assert(state.flags_26 == (uint8_t)((flag | 0x20U) & 0xF3U));
            assert(state.compare_enable == (uint8_t)((value & 0x0FU) | 0xF0U));
            assert(state.port4_latch == (uint8_t)(value | 0xF0U));
        }
    }

    return 0;
}
