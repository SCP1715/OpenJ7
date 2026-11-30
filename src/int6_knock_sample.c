#include "openj7/int6_knock_sample.h"

uint8_t openj7_int6_knock_sample_step(uint8_t event_index,
    uint8_t knock_path_enabled, uint8_t flags_28, uint8_t knock_low,
    uint8_t adc_high, uint8_t base_knock, uint8_t carry_in,
    openj7_int6_knock_sample_result *result) OPENJ7_INT6_BANKED_DEF
{
    uint16_t subtrahend;
    uint16_t difference;

    if (result == 0) {
        return 0U;
    }

    result->flags_28 = flags_28;
    result->knock_low = knock_low;
    result->adc_channel = 7U;
    result->adc_low = 0U;
    result->adc_started = 0U;
    result->carry_out = carry_in != 0U ? 1U : 0U;

    if (knock_path_enabled == 0U || event_index != 6U) {
        return 1U;
    }

    result->flags_28 |= 0x08U;
    result->adc_started = 1U;

    /* SUBB uses the incoming carry as an additional borrow. */
    subtrahend = (uint16_t)base_knock
        + (uint16_t)(carry_in != 0U ? 1U : 0U);
    if ((uint16_t)adc_high < subtrahend) {
        result->knock_low = 0U;
        result->carry_out = 1U;
    } else {
        difference = (uint16_t)adc_high - subtrahend;
        result->knock_low = (uint8_t)difference;
        result->carry_out = 0U;
    }

    return 1U;
}
