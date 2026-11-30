#ifndef OPENJ7_INT6_CC1_CAPTURE_C509_H
#define OPENJ7_INT6_CC1_CAPTURE_C509_H

#include "openj7/int6_cc1_capture.h"

/* Applies a validated CC1 capture to the OpenJ7-owned C509 XDATA ring. */
uint8_t openj7_int6_cc1_capture_apply_c509(
    const openj7_int6_cc1_capture_result *result) OPENJ7_INT6_BANKED_DECL;

/* Acquires the live CC3 capture, plans the delta, and appends it to XDATA. */
uint8_t openj7_int6_cc1_capture_live_c509(uint8_t event_slot,
    uint8_t flags_26, uint16_t previous_compare, uint8_t ring_pointer,
    openj7_int6_cc1_capture_result *result) OPENJ7_INT6_BANKED_DECL;

#endif
