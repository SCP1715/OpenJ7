#include "openj7/ignition_gear_correction.h"

#include <assert.h>
#include <stdint.h>

static void gear_index_is_limited_to_the_six_entry_map(void)
{
    uint8_t index = 0U;

    assert(OPENJ7_IGNITION_GEAR_INDEX(index, 6U) == 0U);
    index = 5U;
    assert(OPENJ7_IGNITION_GEAR_INDEX(index, 6U) == 5U);
    index = 6U;
    assert(OPENJ7_IGNITION_GEAR_INDEX(index, 6U) == 5U);
    index = UINT8_MAX;
    assert(OPENJ7_IGNITION_GEAR_INDEX(index, 6U) == 5U);
    assert(OPENJ7_IGNITION_GEAR_INDEX(index, 0U) == 0U);
}

static void correction_uses_signed_degree_offset_and_saturates(void)
{
    for (int base = -128; base <= 127; ++base) {
        for (int correction = -10; correction <= 10; ++correction) {
            int expected = base + correction;
            uint8_t actual = 0U;
            if (expected < -128) {
                expected = -128;
            } else if (expected > 127) {
                expected = 127;
            }
            OPENJ7_APPLY_IGNITION_GEAR_CORRECTION(
                (uint8_t)(int8_t)base, (signed char)correction, actual);
            assert((int8_t)actual == expected);
        }
    }
}

int main(void)
{
    gear_index_is_limited_to_the_six_entry_map();
    correction_uses_signed_degree_offset_and_saturates();
    return 0;
}
