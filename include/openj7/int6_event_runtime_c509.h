#ifndef OPENJ7_INT6_EVENT_RUNTIME_C509_H
#define OPENJ7_INT6_EVENT_RUNTIME_C509_H

#include "openj7/int6_event_runtime.h"

/* Applies a validated scheduling result to the C509 CC1/CMU peripherals. */
uint8_t openj7_int6_event_runtime_apply_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_result) result,
    uint16_t interval) OPENJ7_INT6_BANKED_DECL;

/* Applies phase/event-counter effects before the common-state path. */
uint8_t openj7_int6_event_runtime_apply_prefix_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_result) result,
    uint16_t interval) OPENJ7_INT6_BANKED_DECL;

/* Applies the post-capture CMU/P4 schedule in reference execution order. */
uint8_t openj7_int6_event_runtime_apply_schedule_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_result) result)
    OPENJ7_INT6_BANKED_DECL;

#endif
