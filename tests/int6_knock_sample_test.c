#include "openj7/int6_knock_sample.h"

#include <assert.h>

int main(void)
{
    openj7_int6_knock_sample_result result;

    assert(openj7_int6_knock_sample_step(5U, 1U, 0x20U, 0x44U,
        0x80U, 0x10U, 0U, &result) != 0U);
    assert(result.adc_started == 0U && result.flags_28 == 0x20U
        && result.knock_low == 0x44U);

    assert(openj7_int6_knock_sample_step(6U, 0U, 0x20U, 0x44U,
        0x80U, 0x10U, 0U, &result) != 0U);
    assert(result.adc_started == 0U && result.flags_28 == 0x20U
        && result.knock_low == 0x44U);

    assert(openj7_int6_knock_sample_step(6U, 1U, 0x20U, 0x44U,
        0x80U, 0x10U, 0U, &result) != 0U);
    assert(result.adc_started == 1U && result.adc_channel == 7U
        && result.adc_low == 0U && result.flags_28 == 0x28U
        && result.knock_low == 0x70U && result.carry_out == 0U);

    assert(openj7_int6_knock_sample_step(6U, 1U, 0xFFU, 0x44U,
        0x10U, 0x10U, 1U, &result) != 0U);
    assert(result.flags_28 == 0xFFU && result.knock_low == 0U
        && result.carry_out == 1U);

    assert(openj7_int6_knock_sample_step(6U, 1U, 0U, 0x44U,
        0xFFU, 0xFFU, 1U, &result) != 0U);
    assert(result.knock_low == 0U && result.carry_out == 1U);
    assert(openj7_int6_knock_sample_step(6U, 1U, 0U, 0U,
        0U, 0U, 0U, 0) == 0U);

    return 0;
}
