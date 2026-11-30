#ifndef OPENJ7_INT6_CAPTURE_WINDOW_H
#define OPENJ7_INT6_CAPTURE_WINDOW_H

#include "openj7/types.h"

typedef struct openj7_int6_capture_window_result {
    uint8_t previous_compare_low;
    uint8_t previous_compare_high;
    uint8_t flags_26;
    uint8_t window_index;
} openj7_int6_capture_window_result;

/* Models the 0x034F..0x036B compare snapshot and window-index update. */
uint8_t openj7_int6_capture_window_step(uint8_t compare_low,
    uint8_t compare_high, uint8_t flags_26, uint8_t window_index,
    uint8_t window_limit,
    OPENJ7_XDATA_POINTER(openj7_int6_capture_window_result) result)
    OPENJ7_INT6_BANKED_DECL;

#endif
