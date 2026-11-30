#ifndef OPENJ7_INT6_IGNITION_SLOT_C509_H
#define OPENJ7_INT6_IGNITION_SLOT_C509_H

#include "openj7/types.h"
#include "openj7/int6_event_runtime.h"

/* Applies the observed R7==8 slot update using the live IDATA table. */
uint8_t openj7_int6_ignition_slot_apply_c509(uint8_t event_index)
    OPENJ7_INT6_BANKED_DECL;

/* Snapshots RAM_10..RAM_17 after ordered slot/common-state writes. */
uint8_t openj7_int6_ignition_slot_read_scheduler_inputs_c509(
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_input) input)
    OPENJ7_INT6_BANKED_DECL;

#endif
