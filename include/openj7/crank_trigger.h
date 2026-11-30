#ifndef OPENJ7_CRANK_TRIGGER_H
#define OPENJ7_CRANK_TRIGGER_H

#include "openj7/types.h"

typedef enum openj7_crank_trigger_status {
    OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT = 0,
    OPENJ7_CRANK_TRIGGER_CONFIGURED,
    OPENJ7_CRANK_TRIGGER_NEED_BASELINE,
    OPENJ7_CRANK_TRIGGER_UNSYNCED,
    OPENJ7_CRANK_TRIGGER_SYNC_ACQUIRED,
    OPENJ7_CRANK_TRIGGER_SYNCED,
    OPENJ7_CRANK_TRIGGER_SYNC_LOST,
    OPENJ7_CRANK_TRIGGER_INVALID_INTERVAL
} openj7_crank_trigger_status;

typedef enum openj7_crank_wheel_profile {
    OPENJ7_CRANK_WHEEL_60_2 = 1,
    OPENJ7_CRANK_WHEEL_36_1
} openj7_crank_wheel_profile;

typedef struct openj7_crank_trigger_config {
    uint8_t slots_per_revolution;
    uint8_t missing_teeth;
    uint16_t minimum_gap_ratio_q8;
} openj7_crank_trigger_config;

/* Timestamp and interval units are supplied by the timer owner. */
typedef struct openj7_crank_trigger {
    openj7_crank_trigger_config config;
    uint32_t nominal_interval_q8;
    uint16_t last_timestamp;
    uint8_t edges_after_gap;
    uint8_t tooth_slot_index;
    uint8_t initialized;
    uint8_t gap_candidate;
    uint8_t synchronized;
} openj7_crank_trigger;

/* Builds a wheel-only config; engine/cylinder profile is a separate choice. */
openj7_crank_trigger_status openj7_crank_trigger_profile_config(
    openj7_crank_wheel_profile profile, uint16_t minimum_gap_ratio_q8,
    openj7_crank_trigger_config *config);

/* Configure a missing-tooth wheel, e.g. 60-2 or 36-1. */
openj7_crank_trigger_status openj7_crank_trigger_init(
    openj7_crank_trigger *trigger,
    const openj7_crank_trigger_config *config);

/* Feed one crank edge timestamp from a wrapping 16-bit free-running timer. */
openj7_crank_trigger_status openj7_crank_trigger_feed(
    openj7_crank_trigger *trigger, uint16_t timestamp);

/* Returns the synchronized wheel slot for this edge; no TDC angle is implied. */
openj7_crank_trigger_status openj7_crank_trigger_get_tooth_slot(
    const openj7_crank_trigger *trigger, uint8_t *tooth_slot_index);

#endif
