#include "openj7/spark_trim.h"

uint8_t spark_trim_apply_if_enabled(uint8_t inhibit,
    uint8_t state_flags, uint8_t selected_value, uint8_t reference_value,
    uint8_t *result)
{
    if (result == 0 || inhibit != 0U || (state_flags & 0x04U) != 0U) {
        return 0U;
    }

    *result = (uint8_t)(selected_value - reference_value);
    return 1U;
}
