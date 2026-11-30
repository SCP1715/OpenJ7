#ifndef OPENJ7_INT6_RUNTIME_CONTEXT_C509_H
#define OPENJ7_INT6_RUNTIME_CONTEXT_C509_H

#include "openj7/int6_runtime_context.h"

/*
 * Reads live CC3, applies the currently modeled subset of one transition,
 * then commits its context. Caller-supplied state remains incomplete; this is
 * not yet a production INT6 handler. Uses the reference bank-3 C ABI.
 */
uint8_t openj7_int6_runtime_context_service_c509(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DECL;

/* Refreshes the proven RAM/register inputs before INT6 transition planning.
 * hardware_5 is supplied by startup because its physical source is not yet
 * established. Base-count and event-interval calibration values remain
 * seeded by the caller; the live phase interval is supplied by the vector.
 */
uint8_t openj7_int6_runtime_context_refresh_live_c509(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    uint8_t hardware_5) OPENJ7_INT6_BANKED_DECL;

/* Seeds the common-state model from live IDATA before interrupts are enabled. */
uint8_t openj7_int6_runtime_context_configure_common_live_c509(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    uint16_t capture_previous_compare, uint8_t ring_pointer,
    uint8_t capture_window_index, uint8_t capture_window_limit)
    OPENJ7_INT6_BANKED_DECL;

#endif
