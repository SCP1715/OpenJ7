#ifndef OPENJ7_INT6_RUNTIME_CONTEXT_H
#define OPENJ7_INT6_RUNTIME_CONTEXT_H

#include "openj7/int6_event_runtime.h"
#include "openj7/int6_cc1_capture.h"
#include "openj7/int6_capture_window.h"
#include "openj7/int6_common_state.h"
#include "openj7/types.h"

typedef struct openj7_int6_runtime_context {
    openj7_int6_event_runtime_input state;
    openj7_int6_event_runtime_input pending_input;
    openj7_int6_event_runtime_result pending_result;
    openj7_int6_common_state common_state;
    openj7_int6_common_state pending_common_input;
    openj7_int6_common_state pending_common_result;
    openj7_int6_cc1_capture_result pending_capture;
    openj7_int6_capture_window_result pending_window;
    /* Live CC3 snapshot consumed by the next build operation. */
    uint16_t current_compare;
    uint16_t capture_previous_compare;
    uint16_t knock_adc_poll_budget;
    uint8_t ring_pointer;
    uint8_t capture_window_index;
    uint8_t capture_window_limit;
    uint8_t pending;
    uint8_t common_configured;
    uint8_t has_common_state;
    uint8_t has_capture;
    uint8_t has_capture_window;
    uint8_t knock_adc_timed_out;
} openj7_int6_runtime_context;

/* Initializes persistent OpenJ7-owned INT6 state before enabling interrupts. */
uint8_t openj7_int6_runtime_context_init(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) initial_state)
    OPENJ7_INT6_BANKED_DECL;

/* Seeds the CleanRoom model of the subsequent 0x02B4..0x036B path. */
uint8_t openj7_int6_runtime_context_configure_common(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_common_state) initial_state,
    uint16_t capture_previous_compare, uint8_t ring_pointer,
    uint8_t capture_window_index, uint8_t capture_window_limit)
    OPENJ7_INT6_BANKED_DECL;

/* Required before service; sets the bounded ADC wait for the live knock path. */
uint8_t openj7_int6_runtime_context_configure_knock_adc(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context,
    uint16_t poll_budget) OPENJ7_INT6_BANKED_DECL;

/* Prepares a transition from current_compare without publishing its state. */
uint8_t openj7_int6_runtime_context_build(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DECL;

/* Builds/rebuilds the CCU plan from the pending, possibly updated inputs. */
uint8_t openj7_int6_runtime_context_schedule(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DECL;

/* Publishes a previously built transition after hardware application. */
uint8_t openj7_int6_runtime_context_commit(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DECL;

void openj7_int6_runtime_context_discard(
    OPENJ7_XDATA_POINTER(openj7_int6_runtime_context) context)
    OPENJ7_INT6_BANKED_DECL;

#endif
