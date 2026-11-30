#include "openj7/int6_capture_window.h"

uint8_t openj7_int6_capture_window_step(uint8_t compare_low,
    uint8_t compare_high, uint8_t flags_26, uint8_t window_index,
    uint8_t window_limit,
    OPENJ7_XDATA_POINTER(openj7_int6_capture_window_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t next_index;

    if (result == 0) {
        return 0U;
    }

    next_index = (uint8_t)(window_index + 1U);
    if (next_index >= window_limit) {
        next_index = 0U;
    }
    if (window_limit >= 3U) {
        next_index = 1U;
    }

    result->previous_compare_low = compare_low;
    result->previous_compare_high = compare_high;
    result->flags_26 = (uint8_t)(flags_26 | 0x04U);
    result->window_index = next_index;
    return 1U;
}
