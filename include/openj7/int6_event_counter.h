#ifndef OPENJ7_INT6_EVENT_COUNTER_H
#define OPENJ7_INT6_EVENT_COUNTER_H

#include "openj7/int6_phase_recovery.h"

typedef enum openj7_int6_event_mode {
    OPENJ7_INT6_EVENT_MODE_INVALID = 0,
    OPENJ7_INT6_EVENT_MODE_COMPARE = 1,
    OPENJ7_INT6_EVENT_MODE_SHARED = 2,
    OPENJ7_INT6_EVENT_MODE_PHASE_FOUR_INIT = 3
} openj7_int6_event_mode;

typedef enum openj7_int6_event_route {
    OPENJ7_INT6_EVENT_ROUTE_INVALID = 0,
    OPENJ7_INT6_EVENT_ROUTE_SCHEDULE = 1,
    OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT = 2,
    OPENJ7_INT6_EVENT_ROUTE_RESYNC = 3
} openj7_int6_event_route;

typedef struct openj7_int6_event_counter_result {
    openj7_int6_event_route route;
    uint8_t event_slot;
    uint8_t dispatch_index;
    uint8_t rotation_counter;
    uint8_t phase;
    uint8_t flags_25;
    uint8_t flags_22;
    uint8_t flags_26;
    uint8_t flags_27;
    uint8_t compare_enable_clear_mask;
    uint8_t compare_enable_set_mask;
    uint8_t port1_set_mask;
    uint8_t port4_set_mask;
    uint8_t clear_ircon0_5;
    uint8_t add_interval_to_compare;
} openj7_int6_event_counter_result;

/* Models the R6/R7 event-counter branches following INT6 phase routing. */
uint8_t openj7_int6_event_counter_step(openj7_int6_event_mode mode,
    uint8_t event_slot, uint8_t dispatch_index, uint8_t rotation_counter,
    uint8_t phase, uint8_t flags_25, uint8_t flags_26, uint8_t flags_27,
    OPENJ7_XDATA_POINTER(openj7_int6_event_counter_result) result)
    OPENJ7_INT6_BANKED_DECL;

/* Routes modeled phase-machine actions into the matching event-counter path. */
uint8_t openj7_int6_event_counter_follow_phase(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_phase_machine_result) phase_step,
    uint8_t event_slot, uint8_t dispatch_index, uint8_t rotation_counter,
    OPENJ7_XDATA_POINTER(openj7_int6_event_counter_result) result)
    OPENJ7_INT6_BANKED_DECL;

/* Models the input-polarity branch reached after the 0x3B counter reset. */
uint8_t openj7_int6_event_counter_reset_input(uint8_t hardware_5,
    uint8_t port1, uint8_t flags_22, uint8_t flags_26,
    uint8_t rotation_counter,
    OPENJ7_XDATA_POINTER(openj7_int6_event_counter_result) result)
    OPENJ7_INT6_BANKED_DECL;

#endif
