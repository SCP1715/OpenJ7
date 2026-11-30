#ifndef OPENJ7_INT6_EVENT_COUNTER_C509_H
#define OPENJ7_INT6_EVENT_COUNTER_C509_H

#include "openj7/int6_event_counter.h"

/* Applies only schedulable event-counter SFR effects on the C509. */
uint8_t openj7_int6_event_counter_apply_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_counter_result) result,
    uint16_t interval)
    OPENJ7_INT6_BANKED_DECL;

#endif
