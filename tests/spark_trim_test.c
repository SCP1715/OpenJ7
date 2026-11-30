#include "openj7/spark_trim.h"

#include <assert.h>

int main(void)
{
    uint8_t output = 0xA5U;
    assert(spark_trim_apply_if_enabled(0U, 0U, 20U, 5U,
        &output) == 1U);
    assert(output == 15U);
    assert(spark_trim_apply_if_enabled(1U, 0U, 20U, 5U,
        &output) == 0U);
    assert(output == 15U);
    assert(spark_trim_apply_if_enabled(0U, 0x04U, 20U, 5U,
        &output) == 0U);
    assert(output == 15U);
    assert(spark_trim_apply_if_enabled(0U, 0U, 20U, 5U,
        0) == 0U);

    for (unsigned int map = 0U; map <= 0xFFU; ++map) {
        for (unsigned int reference = 0U; reference <= 0xFFU; ++reference) {
            uint8_t actual = 0U;
            assert(spark_trim_apply_if_enabled(0U, 0U,
                (uint8_t)map, (uint8_t)reference, &actual) == 1U);
            assert(actual == (uint8_t)(map - reference));
        }
    }

    for (unsigned int inhibit = 0U; inhibit <= 1U; ++inhibit) {
        for (unsigned int flags = 0U; flags <= 0xFFU; ++flags) {
            uint8_t actual = 0x5AU;
            uint8_t updated = (uint8_t)(inhibit == 0U
                && (flags & 0x04U) == 0U);
            assert(spark_trim_apply_if_enabled((uint8_t)inhibit,
                (uint8_t)flags, 0U, 0U, &actual) == updated);
            assert(actual == (updated != 0U ? 0U : 0x5AU));
        }
    }
    return 0;
}
