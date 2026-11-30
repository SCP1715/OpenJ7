#include "openj7/int6_cc1_capture.h"

uint8_t openj7_int6_cc1_capture_plan(uint8_t event_slot, uint8_t flags_26,
    uint16_t compare_value, uint16_t previous_compare, uint8_t ring_pointer,
    openj7_int6_cc1_capture_result *result)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t next_pointer;
    uint16_t ring_offset;

    if (result == 0 || event_slot != 0U || (flags_26 & 0x04U) == 0U
        || ring_pointer < 0xB0U || ring_pointer >= 0xBEU
        || (ring_pointer & 1U) != 0U) {
        return 0U;
    }

    next_pointer = (uint8_t)(ring_pointer + 2U);
    if (next_pointer >= 0xBEU) {
        next_pointer = 0xB0U;
    }

    ring_offset = (uint16_t)(next_pointer - 0xB0U);
    result->compare_delta = (uint16_t)(compare_value - previous_compare);
    result->ring_pointer = next_pointer;
    result->internal_ring_address = next_pointer;
    result->internal_pointer_address = 0xBEU;
    result->ring_address = (uint16_t)(0xF9DDU + ring_offset);
    result->ring_pointer_address = 0xF9EBU;
    result->data_low = (uint8_t)result->compare_delta;
    result->data_high = (uint8_t)(result->compare_delta >> 8);
    result->flags_28_set_mask = 0x40U;
    return 1U;
}
