#ifndef OPENJ7_INT6_IGNITION_SLOT_H
#define OPENJ7_INT6_IGNITION_SLOT_H

#include "openj7/types.h"

typedef struct openj7_int6_ignition_slot_result {
    uint8_t ram_42;
    uint8_t ram_43;
    uint8_t ram_90;
    uint8_t flags_2A;
    uint8_t flags_28;
    uint8_t timer_control;
    uint8_t lookup_address;
    uint8_t destination_base;
    uint8_t ignition_values[4];
    uint8_t ram_90_written;
    uint8_t lookup_performed;
} openj7_int6_ignition_slot_result;

typedef struct openj7_int6_ignition_slot_input {
    uint8_t lookup_values[4];
    uint8_t event_index;
    uint8_t previous_event_index;
    uint8_t rotation_counter;
    uint8_t ram_90;
    uint8_t ram_7D;
    uint8_t flags_27;
    uint8_t flags_2A;
    uint8_t flags_28;
    uint8_t timer_control;
    uint8_t launch_offset;
    uint8_t lookup_values_valid;
} openj7_int6_ignition_slot_input;

/* Models the 0x036C..0x03E0 event-index and ignition-slot selection. */
uint8_t openj7_int6_ignition_slot_step(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_ignition_slot_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_ignition_slot_result) result)
    OPENJ7_INT6_BANKED_DECL;

#endif
