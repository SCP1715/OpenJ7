#ifndef OPENJ7_INT6_EVENT_RUNTIME_H
#define OPENJ7_INT6_EVENT_RUNTIME_H

#include "openj7/ccu_event_schedule.h"
#include "openj7/int6_event_counter.h"
#include "openj7/int6_ignition_slot.h"
#include "openj7/types.h"

typedef struct openj7_int6_event_runtime_input {
    openj7_int6_phase_entry phase_entry;
    uint16_t interval;
    uint8_t flags_25;
    uint8_t flags_27;
    uint8_t event_slot;
    uint8_t dispatch_index;
    uint8_t rotation_counter;
    uint8_t flags_22;
    uint8_t hardware_5;
    uint8_t port1;
    uint8_t event_indices[4];
    uint8_t event_fractions[4];
    uint8_t output_mode;
    uint8_t option_0d_5;
    uint8_t flag_2a_2;
    uint8_t flag_68;
    uint16_t base_count;
    uint16_t event_interval;
} openj7_int6_event_runtime_input;

typedef struct openj7_int6_event_runtime_result {
    openj7_int6_phase_machine_result phase;
    openj7_int6_event_counter_result counter;
    openj7_ccu_event_plan ccu_plan;
    uint8_t has_ccu_plan;
} openj7_int6_event_runtime_result;

/* Resolves phase and event state, leaving CMU planning for a later stage. */
uint8_t openj7_int6_event_runtime_prepare(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_result) result)
    OPENJ7_INT6_BANKED_DECL;

/* Builds the CMU plan from the supplied (possibly updated) runtime inputs. */
uint8_t openj7_int6_event_runtime_schedule(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_result) result)
    OPENJ7_INT6_BANKED_DECL;

/* Publishes a slot's four RAM_10..RAM_17 bytes to scheduler inputs. */
uint8_t openj7_int6_event_runtime_apply_ignition_slot(
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_input) input,
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_ignition_slot_result) slot)
    OPENJ7_INT6_BANKED_DECL;

/* Composes one phase decision through the matching event and CMU plan. */
uint8_t openj7_int6_event_runtime_step(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_result) result)
    OPENJ7_INT6_BANKED_DECL;

#endif
