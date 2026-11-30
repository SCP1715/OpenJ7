#ifndef OPENJ7_INT6_PHASE_RECOVERY_H
#define OPENJ7_INT6_PHASE_RECOVERY_H

#include "openj7/types.h"

typedef struct openj7_int6_phase_state {
    uint8_t phase;
    uint8_t flags_26;
    uint8_t compare_enable;
    uint8_t port4_latch;
} openj7_int6_phase_state;

typedef enum openj7_int6_phase_path {
    OPENJ7_INT6_PHASE_PATH_INVALID = 0,
    OPENJ7_INT6_PHASE_PATH_SHARED = 1,
    OPENJ7_INT6_PHASE_PATH_RESYNC = 2,
    OPENJ7_INT6_PHASE_PATH_ADVANCE = 3,
    OPENJ7_INT6_PHASE_PATH_FOUR_CHECK = 4,
    OPENJ7_INT6_PHASE_PATH_INTERVAL_CHECK = 5
} openj7_int6_phase_path;

typedef struct openj7_int6_phase_entry {
    uint16_t current_compare;
    uint16_t previous_compare;
    uint8_t phase;
    uint8_t flags_26;
    uint8_t shared_path_active;
    uint8_t phase_gate_active;
} openj7_int6_phase_entry;

typedef struct openj7_int6_phase_entry_result {
    openj7_int6_phase_path path;
    uint16_t compare_delta;
    uint16_t previous_compare;
    uint8_t phase;
    uint8_t flags_26;
} openj7_int6_phase_entry_result;

typedef enum openj7_int6_phase_interval_action {
    OPENJ7_INT6_PHASE_INTERVAL_INVALID = 0,
    OPENJ7_INT6_PHASE_INTERVAL_SET_TWO = 1,
    OPENJ7_INT6_PHASE_INTERVAL_SET_THREE = 2,
    OPENJ7_INT6_PHASE_INTERVAL_SET_FOUR = 3,
    OPENJ7_INT6_PHASE_INTERVAL_FOUR_COMPARE = 4,
    OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK = 5,
    OPENJ7_INT6_PHASE_INTERVAL_RESYNC = 6
} openj7_int6_phase_interval_action;

typedef struct openj7_int6_phase_interval_result {
    openj7_int6_phase_interval_action action;
    uint8_t phase;
} openj7_int6_phase_interval_result;

typedef struct openj7_int6_phase_decision {
    openj7_int6_phase_entry_result entry;
    openj7_int6_phase_interval_action interval_action;
} openj7_int6_phase_decision;

typedef enum openj7_int6_phase_transition {
    OPENJ7_INT6_PHASE_TRANSITION_INVALID = 0,
    OPENJ7_INT6_PHASE_TRANSITION_UNMODELED = 1,
    OPENJ7_INT6_PHASE_TRANSITION_SHARED = 2,
    OPENJ7_INT6_PHASE_TRANSITION_RESYNC = 3,
    OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE = 4,
    OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_INIT = 5,
    OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_COMPARE = 6
} openj7_int6_phase_transition;

typedef struct openj7_int6_phase_machine_result {
    openj7_int6_phase_decision decision;
    openj7_int6_phase_transition transition;
    uint16_t previous_compare;
    uint8_t flags_26;
    uint8_t flags_25;
    uint8_t flags_27;
} openj7_int6_phase_machine_result;

/* Applies the observed INT6 phase-reset effects after the phase gate fails. */
uint8_t openj7_int6_recover_phase(openj7_int6_phase_state *state)
    OPENJ7_INT6_BANKED_DECL;

/* Models entry routing before interval-dependent phase analysis. */
uint8_t openj7_int6_phase_entry_select(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_phase_entry) entry,
    OPENJ7_XDATA_POINTER(openj7_int6_phase_entry_result) result)
    OPENJ7_INT6_BANKED_DECL;

/* Classifies the interval-dependent branches for raw phase states 2, 3, 4. */
uint8_t openj7_int6_phase_interval_select(uint8_t phase,
    uint16_t compare_delta, uint16_t interval,
    OPENJ7_XDATA_POINTER(openj7_int6_phase_interval_action) action,
    OPENJ7_XDATA_POINTER(uint8_t) result_phase)
    OPENJ7_INT6_BANKED_DECL;

/* Composes entry routing with interval-dependent phase decisions. */
uint8_t openj7_int6_phase_decision_select(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_phase_entry) entry,
    uint16_t interval, OPENJ7_XDATA_POINTER(openj7_int6_phase_decision) decision)
    OPENJ7_INT6_BANKED_DECL;

/* Applies observed phase-state effects without touching peripheral registers. */
uint8_t openj7_int6_phase_step(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_phase_entry) entry,
    uint16_t interval, uint8_t flags_25, uint8_t flags_27,
    OPENJ7_XDATA_POINTER(openj7_int6_phase_machine_result) result)
    OPENJ7_INT6_BANKED_DECL;

#endif
