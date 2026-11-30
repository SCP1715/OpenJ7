#ifndef OPENJ7_INT6_CC1_CAPTURE_H
#define OPENJ7_INT6_CC1_CAPTURE_H

#include "openj7/types.h"

typedef struct openj7_int6_cc1_capture_result {
    uint16_t compare_delta;
    uint8_t ring_pointer;
    uint8_t internal_ring_address;
    uint8_t internal_pointer_address;
    uint16_t ring_address;
    uint16_t ring_pointer_address;
    uint8_t data_low;
    uint8_t data_high;
    uint8_t flags_28_set_mask;
} openj7_int6_cc1_capture_result;

/* Models the guarded CC1 delta/ring-buffer writes at 0x02F9..0x034D. */
uint8_t openj7_int6_cc1_capture_plan(uint8_t event_slot, uint8_t flags_26,
    uint16_t compare_value, uint16_t previous_compare, uint8_t ring_pointer,
    openj7_int6_cc1_capture_result *result)
    OPENJ7_INT6_BANKED_DECL;

#endif
